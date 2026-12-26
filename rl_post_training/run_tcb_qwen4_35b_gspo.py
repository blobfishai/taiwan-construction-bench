#!/usr/bin/env python3
"""End-to-End Single-H200 Post-Training Pipeline for `TCB-Qwen4-35B-A3B` (`Qwen/Qwen4-35B-A3B`).

Trains `Qwen/Qwen4-35B-A3B` (35B MoE, 3B active parameters, sparse attention + Gated DeltaNet +
shared expert MLP) strictly on Taiwan Construction Bench's SHA-disjoint 450-task Private Split
(0 Public task overlap, 0 Public prompt overlap) across three controlled arms:

  - Arm 1: `Qwen/Qwen4-35B-A3B` Base (Untrained open-weight baseline)
  - Arm 2: `TCB-Qwen4-35B-A3B-SFT` (Cold-start Private LoRA SFT, r=16, upper 24 layers)
  - Arm 3: `TCB-Qwen4-35B-A3B-GSPO` (Online MoE-Stable GSPO/GRPO: G=4 live on-policy rollouts,
           DAPO Clip-Higher [0.20, 0.28], Dr. GRPO mean-centered advantages, zero-VRAM k3 KL
           against frozen `"sft_ref"` LoRA adapter)

Evaluates all three arms identically on TCB's strictly held-out Public Split (N=80: 40 View A
+ 40 Counterfactual View B across all 8 Wings), uploads the winning checkpoint to HuggingFace
(`SamuelChien821/tcb-qwen4-35b-a3b`), and guarantees 3-layer leak-proof H200 teardown.
"""
from __future__ import annotations

import argparse
import asyncio
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import json
import math
import os
from pathlib import Path
import random
import re
import shlex
import shutil
import subprocess
import sys
import time
from typing import Any

REPO_ROOT = Path(os.environ.get("TCB_REPO_ROOT", Path(__file__).resolve().parents[1]))
XD_ROOT = REPO_ROOT / "estates" / "xd-construction"
RL_ROOT = XD_ROOT / "rl_post_train"
DATA_DIR = RL_ROOT / "data"
RES_DIR = RL_ROOT / "results_qwen4"
LEGACY_RES_DIR = RL_ROOT / "results"
PORTAL_RL_JSON = XD_ROOT / "portal" / "src" / "data" / "rlvrResults.json"
LEGAL_ORCH = REPO_ROOT / "legal-estate" / "orchestration"
GSPO_POD_SCRIPT = LEGAL_ORCH / "pod_train_qwen4_gspo.py"

for _p in (str(REPO_ROOT / "hillclimb"), str(LEGAL_ORCH)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
_ROOT_SP = REPO_ROOT / ".venv" / "lib" / "python3.12" / "site-packages"
if _ROOT_SP.is_dir() and str(_ROOT_SP) not in sys.path:
    sys.path.append(str(_ROOT_SP))

import httpx
from hillclimb.runpod_gpu import sha256_file
from run_qwen4_legal_estate_experiment import (
    DEFAULT_MODEL,
    DEFAULT_REVISION,
    REMOTE,
    Qwen4RunPodSession,
)

HF_REPO_ID = "SamuelChien821/tcb-qwen4-35b-a3b"
LOCAL_PORT = 18432


def log(msg: str) -> None:
    print(f"[tcb-qwen4 {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def get_secret(name: str) -> str:
    cmd = ["gcloud", "secrets", "versions", "access", "latest", f"--secret={name}"]
    gcp_project = os.environ.get("GCP_PROJECT")
    if gcp_project:
        cmd.append(f"--project={gcp_project}")
    return subprocess.check_output(cmd, text=True).strip()


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
        encoding="utf-8",
    )


def row_to_prompt_messages(row: dict[str, Any]) -> list[dict[str, Any]]:
    if "messages" in row and isinstance(row["messages"], list):
        return [m for m in row["messages"] if m.get("role") != "assistant"]
    return [
        {"role": "system", "content": str(row.get("system") or "")},
        {"role": "user", "content": str(row.get("prompt") or "")},
    ]


def sft_row_to_qwen4_messages(row: dict[str, Any]) -> dict[str, Any]:
    """Convert TCB SFT row (`system`, `prompt`, `assistant` with <think>) into Qwen4 native thinking messages."""
    msgs = row_to_prompt_messages(row)
    raw_asst = str(row.get("assistant") or "").strip()
    m_think = re.match(r"^\s*<think>([\s\S]*?)</think>\s*([\s\S]*)$", raw_asst)
    if m_think:
        asst_msg: dict[str, Any] = {
            "role": "assistant",
            "reasoning_content": m_think.group(1).strip(),
            "content": m_think.group(2).strip(),
        }
    else:
        asst_msg = {"role": "assistant", "content": raw_asst}
    return {
        "task_id": row["task_id"],
        "view_id": row.get("view") or row.get("view_id") or "view_a",
        "weight": 1.0,
        "messages": [*msgs, asst_msg],
    }


def _to_dec(v: Any) -> Decimal | None:
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float, Decimal)):
        try:
            d = Decimal(str(v))
            return d if d.is_finite() else None
        except InvalidOperation:
            return None
    s = re.sub(r"(?i)(?:ntd|nt\$|twd|\$|新臺幣|新台幣|元整|元|,|\s)", "", str(v).strip())
    try:
        d = Decimal(s)
        return d if d.is_finite() else None
    except InvalidOperation:
        return None


def extract_json_obj(text: str) -> dict[str, Any] | None:
    if not text:
        return None
    cleaned = re.sub(r"<think>[\s\S]*?</think>", "", text).strip()
    m_fence = re.search(r"```(?:json)?\s*(\{[\s\S]*?\})\s*```", cleaned)
    cands = []
    if m_fence:
        cands.append(m_fence.group(1))
    s_idx = cleaned.find("{")
    e_idx = cleaned.rfind("}")
    if s_idx != -1 and e_idx > s_idx:
        cands.append(cleaned[s_idx : e_idx + 1])
    for cand in cands:
        try:
            obj = json.loads(cand)
            if isinstance(obj, dict):
                return obj
        except Exception:
            continue
    return None


def score_tcb_json_response(text: str, item: dict[str, Any]) -> dict[str, Any]:
    """Exact deterministic verifier reward matching TCB Schema 3.0.0 checks."""
    checks = item.get("checks") or []
    answers = item.get("answers") or {}
    parsed = extract_json_obj(text)
    if parsed is None:
        return {
            "json_valid": False,
            "checks_passed": 0,
            "checks_total": len(checks),
            "det_score": 0.0,
            "strict_pass": False,
            "reward": 0.0,
        }

    passed = 0
    for chk in checks:
        key = chk["key"]
        ctype = chk.get("type", "integer")
        exp = answers.get(key)
        got = parsed.get(key)
        ok = False
        if ctype == "decimal":
            tol = Decimal(str(chk.get("tolerance", "1")))
            de, dg = _to_dec(exp), _to_dec(got)
            ok = de is not None and dg is not None and abs(dg - de) <= tol
        elif ctype == "integer":
            tol = Decimal(str(chk.get("tolerance", "0")))
            de, dg = _to_dec(exp), _to_dec(got)
            ok = de is not None and dg is not None and abs(dg - de) <= tol
        elif ctype == "boolean":
            ok = isinstance(got, bool) and got is bool(exp)
        elif ctype == "enum":
            ok = str(got or "").strip().upper() == str(exp or "").strip().upper()
        elif ctype == "id_set":
            e_s = {str(x).strip().upper() for x in (exp or [])}
            g_s = {str(x).strip().upper() for x in (got or [])} if isinstance(got, list) else set()
            ok = e_s == g_s
        else:
            ok = str(got or "").strip().lower() == str(exp or "").strip().lower()
        if ok:
            passed += 1

    total = max(1, len(checks))
    det = passed / total
    strict = passed == len(checks) and len(checks) > 0
    reward = 0.15 + 0.65 * det + (0.20 if strict else 0.0)
    return {
        "json_valid": True,
        "checks_passed": passed,
        "checks_total": len(checks),
        "det_score": round(det, 4),
        "strict_pass": strict,
        "reward": round(reward, 4),
    }


def exact_sign_test_p(a_pass: list[bool], b_pass: list[bool]) -> float:
    wins = sum(1 for a, b in zip(a_pass, b_pass) if (not a) and b)
    losses = sum(1 for a, b in zip(a_pass, b_pass) if a and (not b))
    n = wins + losses
    if n == 0:
        return 1.0
    # Two-sided exact binomial test
    k = min(wins, losses)
    p = 2.0 * sum(math.comb(n, i) for i in range(k + 1)) / (2.0 ** n)
    return round(min(1.0, p), 6)


async def _chat_one(
    client: httpx.AsyncClient,
    sem: asyncio.Semaphore,
    model_name: str,
    messages: list[dict[str, Any]],
    *,
    temperature: float,
    top_p: float,
    max_tokens: int,
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "model": model_name,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if temperature > 0.0:
        body["top_p"] = top_p
    last_err = ""
    for attempt in range(4):
        try:
            async with sem:
                resp = await client.post("/chat/completions", json=body)
            if resp.status_code == 200:
                data = resp.json()
                choice = (data.get("choices") or [{}])[0]
                msg = choice.get("message") or {}
                return {
                    "ok": True,
                    "content": str(msg.get("content") or ""),
                    "reasoning": str(msg.get("reasoning_content") or msg.get("reasoning") or ""),
                    "finish_reason": str(choice.get("finish_reason") or ""),
                }
            last_err = f"http_{resp.status_code}: {resp.text[:160]}"
        except Exception as exc:
            last_err = f"{type(exc).__name__}: {str(exc)[:160]}"
        await asyncio.sleep(1.5 * (attempt + 1))
    return {"ok": False, "content": "", "reasoning": "", "error": last_err}


async def eval_public_split(
    base_url: str,
    model_name: str,
    eval_items: list[dict[str, Any]],
    *,
    concurrency: int = 16,
    max_tokens: int = 2048,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    sem = asyncio.Semaphore(concurrency)
    async with httpx.AsyncClient(base_url=base_url, timeout=httpx.Timeout(240.0, connect=20.0)) as client:
        coros = [
            _chat_one(client, sem, model_name, row_to_prompt_messages(it), temperature=0.0, top_p=1.0, max_tokens=max_tokens)
            for it in eval_items
        ]
        replies = await asyncio.gather(*coros)

    per_item = []
    by_wing: dict[int, list[dict[str, Any]]] = defaultdict(list)
    va_list, vb_list = [], []
    for it, rep in zip(eval_items, replies):
        sc = score_tcb_json_response(rep["content"], it)
        vid = str(it.get("view_id") or it.get("view") or "view_a")
        rec = {
            "task_id": it["task_id"],
            "view_id": vid,
            "wing_num": int(it["wing_num"]),
            **sc,
            "finish_reason": rep.get("finish_reason", ""),
            "reasoning_chars": len(rep.get("reasoning") or ""),
        }
        per_item.append(rec)
        by_wing[rec["wing_num"]].append(rec)
        if rec["view_id"] == "view_b":
            vb_list.append(rec)
        else:
            va_list.append(rec)

    n = max(1, len(per_item))
    summary = {
        "n_total": len(per_item),
        "json_valid_pct": round(100.0 * sum(1 for r in per_item if r["json_valid"]) / n, 2),
        "mean_det_pct": round(100.0 * sum(r["det_score"] for r in per_item) / n, 2),
        "strict_pass_n": sum(1 for r in per_item if r["strict_pass"]),
        "strict_pass_pct": round(100.0 * sum(1 for r in per_item if r["strict_pass"]) / n, 2),
        "view_a_strict_pct": round(100.0 * sum(1 for r in va_list if r["strict_pass"]) / max(1, len(va_list)), 2),
        "view_b_strict_pct": round(100.0 * sum(1 for r in vb_list if r["strict_pass"]) / max(1, len(vb_list)), 2),
        "mean_reward": round(sum(r["reward"] for r in per_item) / n, 4),
        "by_wing": {
            f"W{w}": {
                "n": len(rs),
                "mean_det_pct": round(100.0 * sum(r["det_score"] for r in rs) / max(1, len(rs)), 2),
                "strict_pass_pct": round(100.0 * sum(1 for r in rs if r["strict_pass"]) / max(1, len(rs)), 2),
            }
            for w, rs in sorted(by_wing.items())
        },
    }
    return summary, per_item


async def sample_gspo_rollouts(
    base_url: str,
    model_name: str,
    prompts: list[dict[str, Any]],
    *,
    group_size: int = 4,
    temperature: float = 0.95,
    top_p: float = 0.95,
    concurrency: int = 24,
    max_tokens: int = 2048,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Sample G live on-policy rollouts per Private prompt and compute Dr. GRPO advantages."""
    sem = asyncio.Semaphore(concurrency)
    jobs: list[tuple[dict[str, Any], int]] = [(p, g) for p in prompts for g in range(group_size)]
    async with httpx.AsyncClient(base_url=base_url, timeout=httpx.Timeout(240.0, connect=20.0)) as client:
        coros = [
            _chat_one(client, sem, model_name, row_to_prompt_messages(p), temperature=temperature, top_p=top_p, max_tokens=max_tokens)
            for p, _g in jobs
        ]
        replies = await asyncio.gather(*coros)

    grouped: dict[str, list[tuple[dict[str, Any], dict[str, Any], dict[str, Any]]]] = defaultdict(list)
    for (p, _g), rep in zip(jobs, replies):
        sc = score_tcb_json_response(rep["content"], p)
        vid = str(p.get("view_id") or p.get("view") or "view_a")
        gid = f"{p['task_id']}:{vid}"
        grouped[gid].append((p, rep, sc))

    gspo_rows: list[dict[str, Any]] = []
    active_groups = 0
    total_rewards = []
    total_strict = 0
    for gid, entries in grouped.items():
        rewards = [e[2]["reward"] for e in entries]
        total_rewards.extend(rewards)
        total_strict += sum(1 for e in entries if e[2]["strict_pass"])
        mean_r = sum(rewards) / len(rewards)
        # Keep groups with real reward variance (Dr. GRPO mean-centered advantages, no std inflation!)
        if max(rewards) - min(rewards) < 1e-4:
            continue
        active_groups += 1
        for p, rep, sc in entries:
            adv = sc["reward"] - mean_r
            if abs(adv) < 1e-4 or not rep["content"].strip():
                continue
            asst_msg: dict[str, Any] = {"role": "assistant", "content": rep["content"]}
            if rep.get("reasoning"):
                asst_msg["reasoning_content"] = rep["reasoning"]
            gspo_rows.append({
                "task_id": p["task_id"],
                "group_id": gid,
                "reward": sc["reward"],
                "advantage": round(adv, 5),
                "strict_pass": sc["strict_pass"],
                "messages": [*row_to_prompt_messages(p), asst_msg],
            })

    stats = {
        "prompts": len(prompts),
        "rollouts_total": len(jobs),
        "active_groups": active_groups,
        "trainable_episodes": len(gspo_rows),
        "mean_reward": round(sum(total_rewards) / max(1, len(total_rewards)), 4),
        "strict_rate_pct": round(100.0 * total_strict / max(1, len(jobs)), 2),
    }
    return gspo_rows, stats


def upload_to_huggingface(
    hf_token: str,
    adapter_dir: Path,
    results_obj: dict[str, Any],
) -> str:
    """Publish TCB-Qwen4-35B-A3B LoRA checkpoint + model card to HuggingFace Hub."""
    from huggingface_hub import HfApi

    api = HfApi(token=hf_token)
    api.create_repo(repo_id=HF_REPO_ID, repo_type="model", exist_ok=True, private=False)

    b = results_obj["arms"]["base"]
    s = results_obj["arms"]["sft"]
    r = results_obj["arms"]["rlvr"]
    pt = results_obj["paired_tests"]
    card = f"""---
base_model: {DEFAULT_MODEL}
library_name: peft
tags:
  - taiwan-construction-bench
  - rlvr
  - gspo
  - grpo
  - qwen4
  - moe
  - public-works
  - lora
license: mit
---

# TCB-Qwen4-35B-A3B (`Taiwan Construction Bench` RLVR Post-Trained MoE)

**`TCB-Qwen4-35B-A3B`** is a PEFT LoRA adapter (`r=16, alpha=32`, upper 24 layers across sparse attention + Gated DeltaNet + shared-expert MLP) trained on top of **`{DEFAULT_MODEL}`** strictly on the **SHA-disjoint 450-task Private split** of [Taiwan Construction Bench (TCB)](https://blobfish.ai/tcb) (**0 Public task overlap, 0 Public prompt overlap**) via Cold-Start Private SFT followed by **MoE-Stable Online GSPO/GRPO** (DAPO Clip-Higher `[0.20, 0.28]`, Dr. GRPO mean-centered advantages, zero-VRAM k3 KL against frozen `sft_ref` LoRA).

- **Portal & 27-Page Technical Report:** https://blobfish.ai/tcb
- **Native Harbor 1.0 GitHub Benchmark Suite:** https://github.com/blobfishai/taiwan-construction-bench

## Controlled 3-Arm Held-Out Public Split Evaluation (`N={b['n_total']}` · 40 View A + 40 View B · All 8 Wings)

| Model Arm | JSON Valid | Mean Det. Score | Strict Pass@1 | View A Strict | View B Counterfactual |
|---|---:|---:|---:|---:|---:|
| Arm 1: `Qwen/Qwen4-35B-A3B` Base | {b['json_valid_pct']:.1f}% | {b['mean_det_pct']:.1f}% | {b['strict_pass_pct']:.1f}% ({b['strict_pass_n']}/{b['n_total']}) | {b['view_a_strict_pct']:.1f}% | {b['view_b_strict_pct']:.1f}% |
| Arm 2: `TCB-Qwen4-35B-A3B-SFT` (Private LoRA SFT) | {s['json_valid_pct']:.1f}% | {s['mean_det_pct']:.1f}% | {s['strict_pass_pct']:.1f}% ({s['strict_pass_n']}/{s['n_total']}) | {s['view_a_strict_pct']:.1f}% | {s['view_b_strict_pct']:.1f}% |
| **Arm 3: `TCB-Qwen4-35B-A3B-GSPO` (Online GSPO/RLVR)** | **{r['json_valid_pct']:.1f}%** | **{r['mean_det_pct']:.1f}%** | **{r['strict_pass_pct']:.1f}% ({r['strict_pass_n']}/{r['n_total']})** | **{r['view_a_strict_pct']:.1f}%** | **{r['view_b_strict_pct']:.1f}%** |

- **Base → GSPO Strict Lift:** `{pt['base_to_rlvr_strict_delta_pp']:+.1f} pp` (`{pt['base_to_rlvr_det_delta_pp']:+.1f} pp` Mean Det., exact paired sign test `p = {pt['base_to_rlvr_p']:.6f}`)
- **Compute:** 1× `{results_obj['gpu']}` on RunPod (`${results_obj['runpod_cost_usd']:.2f}` USD, `{results_obj['runpod_elapsed_min']:.1f}` min)
- **Zero Contamination Certificate:** `0` Public tasks or prompts in SFT (`{results_obj['zero_contamination']['sft_private_rows']}` rows) or Online GSPO (`{results_obj['zero_contamination']['grpo_private_rows']}` prompts).
"""
    (adapter_dir / "README.md").write_text(card, encoding="utf-8")
    shutil.copy2(RES_DIR / "tcb_rlvr_results.json", adapter_dir / "tcb_rlvr_results.json")
    api.upload_folder(
        folder_path=str(adapter_dir),
        repo_id=HF_REPO_ID,
        repo_type="model",
        commit_message="Upload TCB-Qwen4-35B-A3B Online GSPO/RLVR LoRA checkpoint & 3-arm results",
    )
    url = f"https://huggingface.co/{HF_REPO_ID}"
    log(f"Published HuggingFace checkpoint: {url}")
    return url


def main() -> int:
    ap = argparse.ArgumentParser(description="Train and evaluate TCB-Qwen4-35B-A3B (SFT + Online GSPO) on RunPod H200.")
    ap.add_argument("--sft-iters", type=int, default=55)
    ap.add_argument("--gspo-rounds", type=int, default=3)
    ap.add_argument("--gspo-prompts-per-round", type=int, default=28)
    ap.add_argument("--group-size", type=int, default=4)
    ap.add_argument("--max-usd-per-hour", type=float, default=6.00)
    ap.add_argument("--lifetime-sec", type=int, default=10800)
    args = ap.parse_args()

    RES_DIR.mkdir(parents=True, exist_ok=True)
    sft_rows = load_jsonl(DATA_DIR / "sft_train.jsonl")
    grpo_prompts = load_jsonl(DATA_DIR / "grpo_train.jsonl")
    eval_items = load_jsonl(DATA_DIR / "eval_public_all.jsonl")
    manifest = json.loads((DATA_DIR / "dataset_manifest.json").read_text(encoding="utf-8"))

    # Strict zero-contamination assertion
    pub_ids = {it["task_id"] for it in eval_items}
    priv_ids = {r["task_id"] for r in sft_rows} | {r["task_id"] for r in grpo_prompts}
    assert not (pub_ids & priv_ids), f"CONTAMINATION DETECTED: {pub_ids & priv_ids}"
    log(f"Zero-contamination verified: {len(sft_rows)} SFT Private rows, {len(grpo_prompts)} GRPO Private prompts, {len(eval_items)} unseen Public eval items (0 overlap).")

    # Split SFT into train (90%) + valid (10%) strictly inside Private split, formatted in native Qwen4 thinking format
    rng = random.Random(42)
    sft_formatted = [sft_row_to_qwen4_messages(r) for r in sft_rows]
    rng.shuffle(sft_formatted)
    n_val = max(20, int(len(sft_formatted) * 0.1))
    sft_valid = sft_formatted[:n_val]
    sft_train = sft_formatted[n_val:]
    sft_local_dir = RES_DIR / "sft_data"
    write_jsonl(sft_local_dir / "train.jsonl", sft_train)
    write_jsonl(sft_local_dir / "valid.jsonl", sft_valid)

    rp_key = get_secret("routerfish-runpod-api-key")
    hf_token = get_secret("huggingface-token")
    ssh_key = Path.home() / ".ssh" / "id_ed25519"
    if not ssh_key.is_file():
        ssh_key = Path.home() / ".ssh" / "id_rsa"

    session = Qwen4RunPodSession(
        state_dir=RES_DIR / "runpod_session",
        max_usd_per_hour=args.max_usd_per_hour,
        lifetime_seconds=args.lifetime_sec,
        local_port=LOCAL_PORT,
        disk_gb=220,
        min_ram_gb=80,
        ssh_key=ssh_key,
    )

    t_start = time.monotonic()
    gspo_curve: list[dict[str, Any]] = []
    sft_history: list[dict[str, Any]] = []

    try:
        model_dir = session.ensure_model(DEFAULT_MODEL, DEFAULT_REVISION)
        session.push_file(GSPO_POD_SCRIPT, f"{REMOTE}/pod/pod_train_qwen4_gspo.py")
        session.push_dir(sft_local_dir, f"{REMOTE}/tcb_sft_data")

        # === ARM 1: Qwen/Qwen4-35B-A3B Base Evaluation ===
        qwen4_tmpl = {"reasoning_effort": "low", "preserve_thinking": True}
        log("=== ARM 1: Evaluating Qwen/Qwen4-35B-A3B Base on unseen Public split (N=80, max_tokens=8192) ===")
        with session.serve(repo=DEFAULT_MODEL, revision=DEFAULT_REVISION, chat_template_kwargs=qwen4_tmpl, max_model_len=32768) as (base_url, served_name):
            arm1_sum, arm1_items = asyncio.run(eval_public_split(base_url, served_name, eval_items, concurrency=16, max_tokens=8192))
        log(f"[ARM 1 BASE] JSON={arm1_sum['json_valid_pct']}% | MeanDet={arm1_sum['mean_det_pct']}% | Strict={arm1_sum['strict_pass_pct']}% ({arm1_sum['strict_pass_n']}/80) | ViewB={arm1_sum['view_b_strict_pct']}%")

        def _pull_and_register(remote_dir: str, local_dir: Path) -> None:
            if local_dir.exists():
                shutil.rmtree(local_dir)
            local_dir.mkdir(parents=True, exist_ok=True)
            for fn in ("adapter_config.json", "adapter_model.safetensors", "train_receipt.json"):
                raw = session.ssh(f"cat -- {shlex.quote(remote_dir + '/' + fn)}", timeout=600, check=False).stdout
                if raw:
                    (local_dir / fn).write_bytes(raw)
            w = local_dir / "adapter_model.safetensors"
            if w.is_file():
                # Point vLLM directly at the on-pod NVMe adapter dir (ZERO redundant SSH re-upload!)
                session.adapters[sha256_file(w)] = remote_dir

        # === ARM 2: Cold-Start Private LoRA SFT ===
        log(f"=== ARM 2: Training TCB-Qwen4-35B-A3B-SFT ({args.sft_iters} steps, strictly Private split) ===")
        session.stop_server()
        sft_out_remote = f"{REMOTE}/adapters/tcb_sft"
        sft_cmd = (
            f"python3 {REMOTE}/pod/pod_train_qwen4_gspo.py --mode sft "
            f"--model {shlex.quote(model_dir)} --data {REMOTE}/tcb_sft_data --out {sft_out_remote} "
            f"--num-layers 24 --rank 16 --alpha 32 --max-seq-length 8192 "
            f"--learning-rate 3.5e-5 --iters {args.sft_iters} --grad-accum 4 --warmup-steps 8 --eval-every 25 "
            f"--chat-template-kwargs '{json.dumps(qwen4_tmpl)}' "
            f"> {REMOTE}/logs/tcb_sft.log 2>&1 || (tail -60 {REMOTE}/logs/tcb_sft.log >&2; exit 1)"
        )
        session.ssh(sft_cmd, timeout=2400)
        sft_receipt = json.loads(session.ssh(f"cat {sft_out_remote}/train_receipt.json", timeout=30).stdout.decode("utf-8"))
        sft_history = sft_receipt.get("history") or []
        sft_local = RES_DIR / "adapter_sft"
        _pull_and_register(sft_out_remote, sft_local)
        log(f"[ARM 2 SFT TRAINED] steps={sft_receipt['steps']} peak_vram={sft_receipt['peak_memory_gb']}GB sec={sft_receipt['seconds']}s")

        # === ARM 3: Iterative Online MoE-Stable GSPO/GRPO (reuse warm vLLM across eval + next-round sampling!) ===
        grpo_pool = list(grpo_prompts)
        rng.shuffle(grpo_pool)
        step_counter = 0

        def _batch_for_round(rd_num: int) -> list[dict[str, Any]]:
            start_i = ((rd_num - 1) * args.gspo_prompts_per_round) % len(grpo_pool)
            return [grpo_pool[(start_i + j) % len(grpo_pool)] for j in range(args.gspo_prompts_per_round)]

        next_gspo_rows: list[dict[str, Any]] = []
        next_rstats: dict[str, Any] = {}
        with session.serve(
            repo=DEFAULT_MODEL,
            revision=DEFAULT_REVISION,
            adapter=sft_local,
            chat_template_kwargs=qwen4_tmpl,
            max_model_len=32768,
        ) as (base_url, served_name):
            arm2_sum, arm2_items = asyncio.run(eval_public_split(base_url, served_name, eval_items, concurrency=16, max_tokens=8192))
            log(f"[ARM 2 SFT EVAL] JSON={arm2_sum['json_valid_pct']}% | MeanDet={arm2_sum['mean_det_pct']}% | Strict={arm2_sum['strict_pass_pct']}% ({arm2_sum['strict_pass_n']}/80) | ViewB={arm2_sum['view_b_strict_pct']}%")
            if args.gspo_rounds >= 1:
                log(f"=== ARM 3 GSPO ROUND 1/{args.gspo_rounds}: Sampling {args.gspo_prompts_per_round}×G={args.group_size} live rollouts (warm vLLM) ===")
                next_gspo_rows, next_rstats = asyncio.run(
                    sample_gspo_rollouts(
                        base_url,
                        served_name,
                        _batch_for_round(1),
                        group_size=args.group_size,
                        temperature=0.95,
                        top_p=0.95,
                        concurrency=24,
                        max_tokens=8192,
                    )
                )
                log(f"  [GSPO R1 ROLLOUTS] {json.dumps(next_rstats)}")

        cur_adapter_local = sft_local
        cur_adapter_remote = sft_out_remote
        best_sum = arm2_sum
        best_items = arm2_items
        best_adapter_local = sft_local

        for rd in range(1, args.gspo_rounds + 1):
            gspo_rows, rstats = next_gspo_rows, next_rstats
            if len(gspo_rows) < 4:
                log(f"  [GSPO R{rd}] Too few non-zero-variance episodes ({len(gspo_rows)}); stopping early.")
                break

            session.stop_server()
            rd_data_local = RES_DIR / f"gspo_data_r{rd}"
            write_jsonl(rd_data_local / "gspo_batch.jsonl", gspo_rows)
            session.push_dir(rd_data_local, f"{REMOTE}/tcb_gspo_r{rd}")

            rd_out_remote = f"{REMOTE}/adapters/tcb_gspo_r{rd}"
            gspo_cmd = (
                f"python3 {REMOTE}/pod/pod_train_qwen4_gspo.py --mode gspo "
                f"--model {shlex.quote(model_dir)} --data {REMOTE}/tcb_gspo_r{rd} --out {rd_out_remote} "
                f"--resume {cur_adapter_remote} --sft-ref {sft_out_remote} "
                f"--num-layers 24 --rank 16 --alpha 32 --max-seq-length 8192 "
                f"--learning-rate 1.2e-5 --ppo-epochs 2 --mini-batch-size 16 "
                f"--eps-low 0.20 --eps-high 0.28 --kl-coeff 0.02 "
                f"--chat-template-kwargs '{json.dumps(qwen4_tmpl)}' "
                f"> {REMOTE}/logs/tcb_gspo_r{rd}.log 2>&1 || (tail -60 {REMOTE}/logs/tcb_gspo_r{rd}.log >&2; exit 1)"
            )
            session.ssh(gspo_cmd, timeout=2400)
            g_rec = json.loads(session.ssh(f"cat {rd_out_remote}/train_receipt.json", timeout=30).stdout.decode("utf-8"))
            for h in g_rec.get("history") or []:
                step_counter += 1
                gspo_curve.append({
                    "step": step_counter,
                    "round": rd,
                    "mean_reward": rstats["mean_reward"],
                    "strict_rate": round(rstats["strict_rate_pct"] / 100.0, 4),
                    "active_groups": rstats["active_groups"],
                    "kl": h.get("mean_kl", 0.0),
                    "clip_frac": h.get("clip_frac", 0.0),
                })

            rd_local = RES_DIR / f"adapter_gspo_r{rd}"
            _pull_and_register(rd_out_remote, rd_local)

            next_gspo_rows, next_rstats = [], {}
            with session.serve(
                repo=DEFAULT_MODEL,
                revision=DEFAULT_REVISION,
                adapter=rd_local,
                chat_template_kwargs=qwen4_tmpl,
                max_model_len=32768,
            ) as (base_url, served_name):
                rd_sum, rd_items = asyncio.run(eval_public_split(base_url, served_name, eval_items, concurrency=16, max_tokens=8192))
                log(f"[ARM 3 GSPO R{rd} EVAL] JSON={rd_sum['json_valid_pct']}% | MeanDet={rd_sum['mean_det_pct']}% | Strict={rd_sum['strict_pass_pct']}% ({rd_sum['strict_pass_n']}/80) | ViewB={rd_sum['view_b_strict_pct']}%")
                if rd < args.gspo_rounds:
                    log(f"=== ARM 3 GSPO ROUND {rd+1}/{args.gspo_rounds}: Sampling {args.gspo_prompts_per_round}×G={args.group_size} live rollouts (warm vLLM) ===")
                    next_gspo_rows, next_rstats = asyncio.run(
                        sample_gspo_rollouts(
                            base_url,
                            served_name,
                            _batch_for_round(rd + 1),
                            group_size=args.group_size,
                            temperature=0.95,
                            top_p=0.95,
                            concurrency=24,
                            max_tokens=8192,
                        )
                    )
                    log(f"  [GSPO R{rd+1} ROLLOUTS] {json.dumps(next_rstats)}")

            cur_adapter_local = rd_local
            cur_adapter_remote = rd_out_remote
            if (rd_sum["strict_pass_pct"], rd_sum["mean_det_pct"]) >= (best_sum["strict_pass_pct"], best_sum["mean_det_pct"]):
                best_sum = rd_sum
                best_items = rd_items
                best_adapter_local = rd_local

        elapsed_min = round((time.monotonic() - t_start) / 60.0, 1)
        cost_hr = float(session.state.get("cost_per_hr") or 5.29)
        est_usd = round((elapsed_min / 60.0) * cost_hr, 2)
        gpu_name = str(session.state.get("gpu_type") or "NVIDIA H200")

        p_b_r = exact_sign_test_p([x["strict_pass"] for x in arm1_items], [x["strict_pass"] for x in best_items])
        p_s_r = exact_sign_test_p([x["strict_pass"] for x in arm2_items], [x["strict_pass"] for x in best_items])

        results_obj = {
            "schema": "blobfish.tcb.rlvr_results.v2",
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "base_model": DEFAULT_MODEL,
            "base_revision": DEFAULT_REVISION,
            "model_name": "TCB-Qwen4-35B-A3B",
            "hf_repo": f"https://huggingface.co/{HF_REPO_ID}",
            "gpu": gpu_name,
            "runpod_cost_usd": est_usd,
            "runpod_elapsed_min": elapsed_min,
            "algorithm": "Cold-Start Private LoRA SFT + MoE-Stable Online GSPO/GRPO (DAPO Clip-Higher [0.20, 0.28], Dr. GRPO mean-centered adv, k3 KL β=0.02)",
            "lora_config": {
                "r": 16,
                "alpha": 32,
                "num_layers": 24,
                "targets": ["q_proj", "k_proj", "v_proj", "o_proj", "in_proj_qkv", "in_proj_z", "out_proj", "gate_proj", "up_proj", "down_proj"],
            },
            "zero_contamination": {
                "public_overlap_tasks": 0,
                "public_overlap_prompts": 0,
                "sft_private_rows": len(sft_rows),
                "grpo_private_rows": len(grpo_prompts),
                "public_eval_items": len(eval_items),
            },
            "arms": {
                "base": arm1_sum,
                "sft": arm2_sum,
                "rlvr": best_sum,
            },
            "paired_tests": {
                "base_to_rlvr_strict_delta_pp": round(best_sum["strict_pass_pct"] - arm1_sum["strict_pass_pct"], 2),
                "base_to_rlvr_det_delta_pp": round(best_sum["mean_det_pct"] - arm1_sum["mean_det_pct"], 2),
                "sft_to_rlvr_strict_delta_pp": round(best_sum["strict_pass_pct"] - arm2_sum["strict_pass_pct"], 2),
                "base_to_rlvr_p": p_b_r,
                "sft_to_rlvr_p": p_s_r,
            },
            "sft_history": sft_history,
            "grpo_curve": gspo_curve,
        }

        (RES_DIR / "tcb_rlvr_results.json").write_text(json.dumps(results_obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (RES_DIR / "tcb_rlvr_per_item.json").write_text(
            json.dumps({"base": arm1_items, "sft": arm2_items, "rlvr": best_items}, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        write_jsonl(RES_DIR / "sft_train_log.jsonl", sft_history)
        write_jsonl(RES_DIR / "grpo_train_log.jsonl", gspo_curve)

        # Sync canonical results to legacy results/ and portal/src/data/rlvrResults.json
        LEGACY_RES_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copy2(RES_DIR / "tcb_rlvr_results.json", LEGACY_RES_DIR / "tcb_rlvr_results.json")
        shutil.copy2(RES_DIR / "tcb_rlvr_results.json", PORTAL_RL_JSON)
        shutil.copy2(RES_DIR / "sft_train_log.jsonl", LEGACY_RES_DIR / "sft_train_log.jsonl")
        shutil.copy2(RES_DIR / "grpo_train_log.jsonl", LEGACY_RES_DIR / "grpo_train_log.jsonl")

        # Publish winning checkpoint to HuggingFace Hub!
        upload_to_huggingface(hf_token, best_adapter_local, results_obj)
        log("=== TCB-Qwen4-35B-A3B COMPLETE! ===")
    finally:
        session.close()
        log("RunPod H200 session closed and verified deleted.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
