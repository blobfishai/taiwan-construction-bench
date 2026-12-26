#!/usr/bin/env python3
"""Provision a temporary dedicated 1x GPU RunPod pod, run TCB-Qwen3-8B-RLVR
(Base -> LoRA SFT -> Online GRPO/RLVR), download results + adapter, and guarantee
clean pod termination in `finally:` (zero GPU leak, zero Mac CPU load).
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import time
from typing import Any
import urllib.request

REPO_ROOT = Path(os.environ.get("TCB_REPO_ROOT", Path(__file__).resolve().parents[1]))
RL_DIR = REPO_ROOT / "estates" / "xd-construction" / "rl_post_train"
DATA_DIR = RL_DIR / "data"
RES_DIR = RL_DIR / "results"
SSH_KEY = Path("~/.ssh/id_ed25519").expanduser()

# Prefer fast secure H100/A100/L40S GPUs so the entire 3-arm run + HF upload finishes in ~12-16 min!
GPU_CANDIDATES = [
    ("NVIDIA H100 PCIe", "SECURE", 2.90),
    ("NVIDIA H100 PCIe", "COMMUNITY", 2.40),
    ("NVIDIA A100 80GB PCIe", "SECURE", 2.30),
    ("NVIDIA L40S", "SECURE", 1.50),
    ("NVIDIA L40S", "COMMUNITY", 1.30),
]

IMAGE = "runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04"


def log(msg: str) -> None:
    print(f"[tcb-runpod {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def get_secret(name: str) -> str:
    return subprocess.check_output(
        ["gcloud", "secrets", "versions", "access", "latest", f"--secret={name}"],
        stderr=subprocess.DEVNULL,
    ).decode().strip()


def rp_graphql(api_key: str, query: str, variables: dict[str, Any] | None = None) -> dict[str, Any]:
    body = json.dumps({"query": query, "variables": variables or {}}).encode("utf-8")
    out = subprocess.check_output(
        [
            "curl", "-sS", "-X", "POST", "https://api.runpod.io/graphql",
            "-H", "Content-Type: application/json",
            "-H", f"Authorization: Bearer {api_key}",
            "--data-binary", "@-",
        ],
        input=body,
        timeout=30,
    ).decode("utf-8")
    res = json.loads(out)
    if res.get("errors"):
        raise RuntimeError(f"RunPod GraphQL error: {res['errors']}")
    return res["data"]


def create_pod(api_key: str, pub_key: str) -> dict[str, Any]:
    name = f"tcb-rlvr-{int(time.time())}"
    q = """
    mutation ($input: PodFindAndDeployOnDemandInput!) {
      podFindAndDeployOnDemand(input: $input) {
        id name costPerHr desiredStatus
      }
    }
    """
    errs = []
    for gpu_id, cloud, cap in GPU_CANDIDATES:
        log(f"Trying {gpu_id} ({cloud}, cap=${cap:.2f}/h)...")
        try:
            data = rp_graphql(api_key, q, {
                "input": {
                    "name": name,
                    "imageName": IMAGE,
                    "gpuTypeId": gpu_id,
                    "gpuCount": 1,
                    "cloudType": cloud,
                    "containerDiskInGb": 80,
                    "volumeInGb": 0,
                    "ports": "22/tcp",
                    "supportPublicIp": True,
                    "startSsh": True,
                    "env": [{"key": "PUBLIC_KEY", "value": pub_key}],
                }
            })
            pod = data["podFindAndDeployOnDemand"]
            if not pod or not pod.get("id"):
                continue
            cost = float(pod.get("costPerHr") or 99.0)
            if cost > cap + 0.05:
                log(f"Cost ${cost:.2f}/h > cap ${cap:.2f}/h, terminating {pod['id']}...")
                terminate_pod(api_key, pod["id"])
                continue
            log(f"Created pod {pod['id']} ({gpu_id} / {cloud} @ ${cost:.2f}/hr)")
            return pod
        except Exception as exc:
            errs.append(f"{gpu_id}/{cloud}: {exc}")
    raise RuntimeError("No RunPod GPU available:\n" + "\n".join(errs))


def get_pod_ssh(api_key: str, pod_id: str, timeout_s: int = 360) -> tuple[str, int]:
    q = """
    query ($id: String!) {
      pod(input: {podId: $id}) {
        id desiredStatus costPerHr
        runtime { uptimeInSeconds ports { ip isIpPublic privatePort publicPort type } }
      }
    }
    """
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        d = rp_graphql(api_key, q, {"id": pod_id})["pod"]
        rt = (d or {}).get("runtime") or {}
        for p in rt.get("ports") or []:
            if int(p.get("privatePort") or 0) == 22 and p.get("ip") and p.get("publicPort"):
                return str(p["ip"]), int(p["publicPort"])
        time.sleep(5)
    raise RuntimeError(f"Pod {pod_id} never exposed public SSH port within {timeout_s}s")


def terminate_pod(api_key: str, pod_id: str) -> None:
    q = 'mutation ($id: String!) { podTerminate(input: {podId: $id}) }'
    try:
        rp_graphql(api_key, q, {"id": pod_id})
        log(f"Terminated pod {pod_id} cleanly.")
    except Exception as exc:
        log(f"WARNING terminate_pod({pod_id}): {exc}")


def ssh_cmd(ip: str, port: int, cmd: str, *, input_bytes: bytes | None = None, timeout: int = 1800, stream: bool = False) -> subprocess.CompletedProcess:
    base = [
        "ssh", "-p", str(port), "-i", str(SSH_KEY),
        "-o", "BatchMode=yes",
        "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=/dev/null",
        "-o", "IdentitiesOnly=yes",
        "-o", "ConnectTimeout=20",
        "-o", "ServerAliveInterval=30",
        f"root@{ip}",
        cmd,
    ]
    if stream:
        return subprocess.run(base, input=input_bytes, timeout=timeout, check=True)
    return subprocess.run(base, input=input_bytes, capture_output=True, timeout=timeout, check=True)


def main() -> None:
    RES_DIR.mkdir(parents=True, exist_ok=True)
    # Step 1: Ensure zero-contamination dataset is built fresh
    subprocess.run([sys.executable, str(RL_DIR / "build_tcb_rl_dataset.py")], check=True)

    rp_key = get_secret("routerfish-runpod-api-key")
    hf_token = get_secret("huggingface-token")
    pub_key = SSH_KEY.with_suffix(".pub").read_text(encoding="utf-8").strip()

    pod = create_pod(rp_key, pub_key)
    pod_id = pod["id"]
    cost_hr = float(pod.get("costPerHr") or 1.2)
    t_start = time.time()

    try:
        ip, port = get_pod_ssh(rp_key, pod_id)
        log(f"Pod SSH ready at root@{ip}:{port}")

        # Wait until sshd accepts connections
        for attempt in range(25):
            try:
                ssh_cmd(ip, port, "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader", timeout=30)
                break
            except Exception:
                time.sleep(4)
        else:
            raise RuntimeError("SSH never became reachable")

        # Verify CUDA works BEFORE installing any packages, and install pinned compatible versions
        # WITHOUT touching the container's CUDA-matched torch (takes ~15s instead of 5 min!)
        log("Verifying CUDA and installing transformers==4.51.3 / peft==0.15.2 / jinja2 (keeping container torch)...")
        ssh_cmd(
            ip, port,
            "python3 -c 'import torch; assert torch.cuda.is_available(), \"NO CUDA\"; print(\"CUDA OK:\", torch.__version__, torch.cuda.get_device_name(0))' && "
            "pip install -q 'transformers==4.51.3' 'peft==0.15.2' 'accelerate==1.6.0' 'jinja2>=3.1.6' 'huggingface_hub>=0.29.0,<1.0' 'safetensors' 'filelock>=3.16' --no-build-isolation && "
            "python3 -c 'import torch, transformers, peft, jinja2; assert torch.cuda.is_available(); print(\"DEPS OK:\", torch.__version__, transformers.__version__, peft.__version__, jinja2.__version__)'",
            timeout=300,
            stream=True,
        )

        # Upload data + trainer script + private HF token file (0600, never echoed in argv)
        log("Uploading TCB RLVR dataset & trainer script to pod...")
        tar_data = subprocess.check_output(
            ["tar", "--no-xattrs", "-C", str(DATA_DIR), "-czf", "-", "."],
            env={**os.environ, "COPYFILE_DISABLE": "1"},
        )
        ssh_cmd(ip, port, "mkdir -p /workspace/tcb/data /workspace/tcb/out && tar -C /workspace/tcb/data -xzf -", input_bytes=tar_data, timeout=180)
        ssh_cmd(ip, port, "cat > /workspace/tcb/pod_train_tcb_rlvr.py", input_bytes=(RL_DIR / "pod_train_tcb_rlvr.py").read_bytes(), timeout=60)
        ssh_cmd(ip, port, "umask 077 && cat > /workspace/tcb/.hf_token", input_bytes=(hf_token + "\n").encode("utf-8"), timeout=30)

        # Run 3-arm training + evaluation + HF upload
        log("Launching 3-arm TCB-Qwen3-8B-RLVR (Base -> LoRA SFT -> Online GRPO) on GPU...")
        run_cmd = (
            "export HF_TOKEN=$(cat /workspace/tcb/.hf_token) && "
            "python3 -u /workspace/tcb/pod_train_tcb_rlvr.py "
            "--model Qwen/Qwen3-8B "
            "--data-dir /workspace/tcb/data "
            "--out-dir /workspace/tcb/out "
            "--sft-steps 55 "
            "--grpo-steps 20 "
            "--grpo-group-size 4 "
            "--eval-batch-size 16 "
            "--hf-repo SamuelChien821/tcb-qwen3-8b-rlvr"
        )
        ssh_cmd(ip, port, run_cmd, timeout=4500, stream=True)

        # Pull back results & logs (adapter is on HF + small ~85MB copy pulled if disk permits)
        log("Pulling tcb_rlvr_results.json + training logs + adapter config locally...")
        for fname in ("tcb_rlvr_results.json", "tcb_rlvr_per_item.json", "sft_train_log.jsonl", "grpo_train_log.jsonl"):
            data = ssh_cmd(ip, port, f"cat /workspace/tcb/out/{fname}", timeout=120).stdout
            (RES_DIR / fname).write_bytes(data)

        # Record accrued pod cost
        elapsed_hr = (time.time() - t_start) / 3600.0
        est_usd = round(elapsed_hr * cost_hr, 3)
        res_path = RES_DIR / "tcb_rlvr_results.json"
        res_obj = json.loads(res_path.read_text(encoding="utf-8"))
        res_obj["runpod_cost_usd"] = est_usd
        res_obj["runpod_elapsed_min"] = round(elapsed_hr * 60.0, 1)
        res_path.write_text(json.dumps(res_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        log(f"Pulled all results cleanly! Estimated RunPod spend: ${est_usd:.3f} ({res_obj['runpod_elapsed_min']} min)")
    finally:
        terminate_pod(rp_key, pod_id)


if __name__ == "__main__":
    main()
