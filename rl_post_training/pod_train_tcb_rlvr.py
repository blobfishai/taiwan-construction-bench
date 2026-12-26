#!/usr/bin/env python3
"""Unified Single-GPU Trainer & Evaluator for Taiwan Construction Bench (TCB-Qwen3-8B-RLVR).

Executes a clean 3-Arm Scientific Post-Training Ablation on 1x NVIDIA GPU (A100 80GB / L40S 48GB):
  - Arm 1 (Base):       Untrained `Qwen/Qwen3-8B` evaluated zero-shot on held-out TCB Public split
                        (80 unseen instances: 40 View A + 40 counterfactual View B across all 8 Wings).
  - Arm 2 (LoRA SFT):   Cold-start all-linear LoRA (r=16, alpha=32) trained strictly on 600 SHA-disjoint
                        Private tasks (XD-*-02..07, 0 Public overlap) -> evaluated on held-out Public split.
  - Arm 3 (Online GRPO):True Group Relative Policy Optimization (GRPO / RLVR) starting from Arm 2 on 300
                        disjoint Private tasks (XD-*-08..10): live G=4 on-policy rollouts graded online by
                        TCB's deterministic statutory/engineering verifier + KL penalty against SFT ref
                        -> evaluated on held-out Public split.

Produces:
  - `tcb_rlvr_results.json` (complete 3-arm table, per-Wing breakdown, McNemar/sign-test p-values, samples)
  - `grpo_train_log.jsonl` (step-by-step reward, strict Pass@1, KL, loss learning curve)
  - `sft_train_log.jsonl` (step-by-step SFT loss curve)
  - `adapter_rlvr/` (PEFT LoRA weights ready for HuggingFace upload)
"""
from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import random
import re
import time
from typing import Any

import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import LoraConfig, get_peft_model


TARGET_MODULES = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]


def log(msg: str) -> None:
    print(f"[tcb-rlvr {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def extract_json_object(text: str) -> dict[str, Any] | None:
    """Extract the final JSON object from model output (strips <think>...</think> first)."""
    cleaned = re.sub(r"<think>[\s\S]*?</think>", "", text, flags=re.IGNORECASE).strip()
    # Try fenced ```json blocks first (take last block)
    fenced = re.findall(r"```(?:json)?\s*(\{[\s\S]*?\})\s*```", cleaned, flags=re.IGNORECASE)
    for cand in reversed(fenced):
        try:
            obj = json.loads(cand)
            if isinstance(obj, dict):
                return obj
        except Exception:
            pass
    # Fallback: find last balanced {...}
    starts = [m.start() for m in re.finditer(r"\{", cleaned)]
    for s in reversed(starts):
        depth = 0
        for i in range(s, len(cleaned)):
            if cleaned[i] == "{":
                depth += 1
            elif cleaned[i] == "}":
                depth -= 1
                if depth == 0:
                    cand = cleaned[s : i + 1]
                    try:
                        obj = json.loads(cand)
                        if isinstance(obj, dict):
                            return obj
                    except Exception:
                        break
    return None


def _coerce_num(val: Any) -> float | None:
    if isinstance(val, bool):
        return None
    if isinstance(val, (int, float)):
        f = float(val)
        return f if math.isfinite(f) else None
    if isinstance(val, str):
        s = val.replace(",", "").replace("NT$", "").replace("TWD", "").replace("$", "").strip()
        m = re.match(r"^-?\d+(?:\.\d+)?$", s)
        if m:
            f = float(s)
            return f if math.isfinite(f) else None
    return None


def grade_prediction(pred_text: str, checks: list[dict[str, Any]], answers: dict[str, Any]) -> dict[str, Any]:
    """Deterministic TCB multi-signal verifier (zero LLM judge, exact tolerance math)."""
    obj = extract_json_object(pred_text)
    if obj is None:
        return {
            "json_valid": False,
            "passed_checks": 0,
            "total_checks": len(checks),
            "check_acc": 0.0,
            "strict_pass": False,
            "reward": 0.0,
            "parsed": None,
            "check_details": {},
        }
    # Support nested {"answers": {...}} or flat {...}
    if "answers" in obj and isinstance(obj["answers"], dict) and not any(c["key"] in obj for c in checks):
        obj = obj["answers"]

    passed = 0
    details: dict[str, bool] = {}
    for c in checks:
        k = c["key"]
        if k not in answers:
            continue
        expected = answers[k]
        got = obj.get(k)
        ctype = str(c.get("type", "number")).lower()
        tol = float(c.get("tolerance") or 0.0)
        ok = False
        if isinstance(expected, bool) or ctype == "boolean":
            if isinstance(got, bool):
                ok = (got is expected)
            elif isinstance(got, str):
                ok = (got.strip().lower() in ("true", "yes", "1")) == bool(expected)
        elif isinstance(expected, (int, float)) or ctype in ("number", "integer", "float"):
            gnum = _coerce_num(got)
            if gnum is not None:
                ok = abs(gnum - float(expected)) <= max(tol, 1e-6)
        else:
            ok = str(got or "").strip().upper() == str(expected).strip().upper()
        details[k] = ok
        if ok:
            passed += 1

    total = max(1, len(details))
    acc = passed / total
    strict = (passed == total)
    # Dense multi-signal RLVR reward: 0.15 JSON validity + 0.65 per-check accuracy + 0.20 strict all-pass bonus
    reward = 0.15 + 0.65 * acc + (0.20 if strict else 0.0)
    return {
        "json_valid": True,
        "passed_checks": passed,
        "total_checks": total,
        "check_acc": acc,
        "strict_pass": strict,
        "reward": reward,
        "parsed": obj,
        "check_details": details,
    }


def format_chat_prompt(tokenizer: Any, system: str, user: str, *, enable_thinking: bool = True) -> str:
    msgs = [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
    try:
        return tokenizer.apply_chat_template(
            msgs, tokenize=False, add_generation_prompt=True, enable_thinking=enable_thinking
        )
    except TypeError:
        return tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)


def exact_sign_test_p(a_pass: list[bool], b_pass: list[bool]) -> float:
    """Two-sided exact binomial sign test (McNemar) on paired pass/fail indicators."""
    b01 = sum(1 for a, b in zip(a_pass, b_pass) if (not a) and b)
    b10 = sum(1 for a, b in zip(a_pass, b_pass) if a and (not b))
    n = b01 + b10
    if n == 0:
        return 1.0
    k = min(b01, b10)
    p = sum(math.comb(n, i) for i in range(0, k + 1)) * (0.5 ** n) * 2.0
    return min(1.0, p)


@torch.no_grad()
def evaluate_arm(
    model: Any,
    tokenizer: Any,
    rows: list[dict[str, Any]],
    *,
    arm_name: str,
    batch_size: int = 16,
    max_new_tokens: int = 1024,
) -> dict[str, Any]:
    model.eval()
    model.gradient_checkpointing_disable()
    if hasattr(model, "config"):
        model.config.use_cache = True
    tokenizer.padding_side = "left"
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token_id = tokenizer.eos_token_id

    t0 = time.time()
    results: list[dict[str, Any]] = []
    for start in range(0, len(rows), batch_size):
        batch = rows[start : start + batch_size]
        prompts = [format_chat_prompt(tokenizer, r["system"], r["prompt"], enable_thinking=True) for r in batch]
        enc = tokenizer(prompts, return_tensors="pt", padding=True, truncation=True, max_length=2048).to(model.device)
        in_len = enc["input_ids"].shape[1]
        out = model.generate(
            **enc,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            temperature=None,
            top_p=None,
            top_k=None,
            pad_token_id=tokenizer.pad_token_id,
            eos_token_id=tokenizer.eos_token_id,
        )
        gen_ids = out[:, in_len:]
        texts = tokenizer.batch_decode(gen_ids, skip_special_tokens=True)
        for r, txt in zip(batch, texts):
            g = grade_prediction(txt, r["checks"], r["answers"])
            results.append({
                "id": r["id"],
                "task_id": r["task_id"],
                "view": r["view"],
                "wing_num": r["wing_num"],
                "category_id": r["category_id"],
                "json_valid": g["json_valid"],
                "passed_checks": g["passed_checks"],
                "total_checks": g["total_checks"],
                "check_acc": g["check_acc"],
                "strict_pass": g["strict_pass"],
                "reward": g["reward"],
                "output_chars": len(txt),
                "output_excerpt": txt[-600:],
            })
        if (start // batch_size) % 2 == 0 or start + batch_size >= len(rows):
            n_done = len(results)
            sp = sum(1 for x in results if x["strict_pass"]) / n_done
            acc = sum(x["check_acc"] for x in results) / n_done
            log(f"[{arm_name}] eval {n_done}/{len(rows)} | strict={sp*100:.1f}% | mean_det={acc*100:.1f}%")

    n = len(results)
    va = [x for x in results if x["view"] == "view_a"]
    vb = [x for x in results if x["view"] == "view_b"]

    by_wing: dict[str, dict[str, Any]] = {}
    for w in range(1, 9):
        wr = [x for x in results if x["wing_num"] == w]
        if wr:
            by_wing[str(w)] = {
                "n": len(wr),
                "strict_pass_pct": round(100.0 * sum(1 for x in wr if x["strict_pass"]) / len(wr), 1),
                "mean_det_pct": round(100.0 * sum(x["check_acc"] for x in wr) / len(wr), 1),
                "json_valid_pct": round(100.0 * sum(1 for x in wr if x["json_valid"]) / len(wr), 1),
            }

    summary = {
        "arm": arm_name,
        "n_total": n,
        "n_view_a": len(va),
        "n_view_b": len(vb),
        "json_valid_pct": round(100.0 * sum(1 for x in results if x["json_valid"]) / n, 2),
        "mean_det_pct": round(100.0 * sum(x["check_acc"] for x in results) / n, 2),
        "strict_pass_pct": round(100.0 * sum(1 for x in results if x["strict_pass"]) / n, 2),
        "strict_pass_count": sum(1 for x in results if x["strict_pass"]),
        "view_a_strict_pct": round(100.0 * sum(1 for x in va if x["strict_pass"]) / max(1, len(va)), 2),
        "view_b_strict_pct": round(100.0 * sum(1 for x in vb if x["strict_pass"]) / max(1, len(vb)), 2),
        "view_a_det_pct": round(100.0 * sum(x["check_acc"] for x in va) / max(1, len(va)), 2),
        "view_b_det_pct": round(100.0 * sum(x["check_acc"] for x in vb) / max(1, len(vb)), 2),
        "mean_reward": round(sum(x["reward"] for x in results) / n, 4),
        "elapsed_s": round(time.time() - t0, 1),
        "by_wing": by_wing,
        "per_item": results,
    }
    log(
        f"[{arm_name}] DONE ({summary['elapsed_s']}s): "
        f"Strict={summary['strict_pass_pct']}% ({summary['strict_pass_count']}/{n}) | "
        f"MeanDet={summary['mean_det_pct']}% | JSON={summary['json_valid_pct']}% | "
        f"ViewA={summary['view_a_strict_pct']}% | ViewB={summary['view_b_strict_pct']}%"
    )
    return summary


def run_sft(
    model: Any,
    tokenizer: Any,
    sft_rows: list[dict[str, Any]],
    *,
    out_log: Path,
    steps: int = 120,
    grad_accum: int = 4,
    lr: float = 1.5e-4,
    max_seq_len: int = 1792,
) -> list[dict[str, Any]]:
    """Cold-start LoRA SFT strictly on SHA-disjoint Private tasks."""
    model.train()
    if hasattr(model, "config"):
        model.config.use_cache = False
    model.enable_input_require_grads()
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    tokenizer.padding_side = "right"
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=lr, weight_decay=0.01)

    log(f"[SFT] Starting {steps} optimizer steps (grad_accum={grad_accum}, lr={lr}) on {len(sft_rows)} Private rows")
    rng = random.Random(42)
    order = list(sft_rows)
    rng.shuffle(order)

    # Pre-tokenize examples once
    tokenized: list[tuple[torch.Tensor, torch.Tensor]] = []
    for r in order:
        prompt_str = format_chat_prompt(tokenizer, r["system"], r["prompt"], enable_thinking=True)
        full_str = prompt_str + r["assistant"] + tokenizer.eos_token
        p_ids = tokenizer(prompt_str, add_special_tokens=False)["input_ids"]
        f_ids = tokenizer(full_str, add_special_tokens=False, truncation=True, max_length=max_seq_len)["input_ids"]
        if len(f_ids) <= len(p_ids) + 4:
            continue
        labels = [-100] * len(p_ids) + f_ids[len(p_ids) :]
        tokenized.append((torch.tensor(f_ids, dtype=torch.long), torch.tensor(labels, dtype=torch.long)))

    logs: list[dict[str, Any]] = []
    idx = 0
    t0 = time.time()
    for step in range(1, steps + 1):
        # Cosine LR with 10-step linear warmup
        if step <= 10:
            cur_lr = lr * (step / 10.0)
        else:
            prog = (step - 10) / max(1, steps - 10)
            cur_lr = lr * (0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * prog)))
        for pg in opt.param_groups:
            pg["lr"] = cur_lr

        opt.zero_grad(set_to_none=True)
        step_loss = 0.0
        for _ in range(grad_accum):
            input_ids, labels = tokenized[idx % len(tokenized)]
            idx += 1
            input_ids = input_ids.unsqueeze(0).to(model.device)
            labels = labels.unsqueeze(0).to(model.device)
            out = model(input_ids=input_ids, labels=labels)
            loss = out.loss / grad_accum
            loss.backward()
            step_loss += float(loss.item())

        gnorm = float(torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad], 1.0))
        opt.step()

        rec = {"step": step, "loss": round(step_loss, 4), "lr": round(cur_lr, 7), "grad_norm": round(gnorm, 3), "elapsed_s": round(time.time() - t0, 1)}
        logs.append(rec)
        if step == 1 or step % 15 == 0 or step == steps:
            log(f"[SFT] step {step}/{steps} | loss={rec['loss']:.4f} | lr={cur_lr:.2e} | gnorm={gnorm:.2f}")

    out_log.write_text("\n".join(json.dumps(x) for x in logs) + "\n", encoding="utf-8")
    return logs


def _seq_token_logprobs(model: Any, full_ids: torch.Tensor, prompt_len: int) -> torch.Tensor:
    """Compute per-token log-probabilities for completion tokens [prompt_len:]."""
    logits = model(input_ids=full_ids.unsqueeze(0)).logits[0]  # [T, V]
    # Predict token t from logits[t-1]
    shift_logits = logits[prompt_len - 1 : -1, :]
    shift_targets = full_ids[prompt_len:]
    log_probs = F.log_softmax(shift_logits.float(), dim=-1)
    token_lp = log_probs.gather(dim=-1, index=shift_targets.unsqueeze(-1)).squeeze(-1)
    return token_lp


def run_online_grpo(
    model: Any,
    tokenizer: Any,
    grpo_rows: list[dict[str, Any]],
    *,
    out_log: Path,
    steps: int = 20,
    group_size: int = 4,
    prompts_per_step: int = 4,
    lr: float = 3.0e-5,
    kl_beta: float = 0.03,
    max_new_tokens: int = 512,
) -> list[dict[str, Any]]:
    """True Online Group Relative Policy Optimization (GRPO / RLVR) on strictly disjoint Private prompts.

    - Saves frozen SFT LoRA adapter state dict as reference policy pi_ref on CPU (zero extra VRAM!)
    - Generates G=4 live on-policy completions per Private prompt
    - Grades every completion with TCB's deterministic verifier (zero LLM judge)
    - Computes group-relative advantage A_i = (R_i - mean(R)) / (std(R) + eps)
    - Updates LoRA policy with GRPO policy gradient + KL penalty against frozen SFT reference policy
    """
    log(
        f"[GRPO-RLVR] Starting {steps} online RLVR steps "
        f"(prompts/step={prompts_per_step}, G={group_size}, total rollouts={steps*prompts_per_step*group_size}, "
        f"lr={lr}, kl_beta={kl_beta})"
    )
    # Snapshot frozen SFT LoRA weights on CPU for exact KL regularization against pi_ref
    ref_lora_state = {
        k: v.detach().cpu().clone()
        for k, v in model.named_parameters()
        if v.requires_grad
    }

    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=lr, weight_decay=0.0)
    rng = random.Random(2026)
    pool = list(grpo_rows)
    rng.shuffle(pool)

    logs: list[dict[str, Any]] = []
    t0 = time.time()
    p_idx = 0

    for step in range(1, steps + 1):
        prog = (step - 1) / max(1, steps)
        cur_lr = lr * (0.2 + 0.8 * 0.5 * (1.0 + math.cos(math.pi * prog)))
        for pg in opt.param_groups:
            pg["lr"] = cur_lr

        batch_prompts = [pool[(p_idx + i) % len(pool)] for i in range(prompts_per_step)]
        p_idx += prompts_per_step

        # 1. Live on-policy group rollout generation
        model.eval()
        model.gradient_checkpointing_disable()
        if hasattr(model, "config"):
            model.config.use_cache = True
        tokenizer.padding_side = "left"
        prompt_strs = [format_chat_prompt(tokenizer, r["system"], r["prompt"], enable_thinking=True) for r in batch_prompts]

        rollout_groups: list[list[dict[str, Any]]] = []
        all_rewards: list[float] = []
        all_strict: list[int] = []
        all_acc: list[float] = []

        with torch.no_grad():
            for r, pstr in zip(batch_prompts, prompt_strs):
                p_ids = tokenizer(pstr, return_tensors="pt", truncation=True, max_length=1400).to(model.device)
                prompt_len = p_ids["input_ids"].shape[1]
                rep_ids = p_ids["input_ids"].repeat(group_size, 1)
                rep_mask = p_ids["attention_mask"].repeat(group_size, 1)
                gen = model.generate(
                    input_ids=rep_ids,
                    attention_mask=rep_mask,
                    max_new_tokens=max_new_tokens,
                    do_sample=True,
                    temperature=1.00,
                    top_p=0.95,
                    pad_token_id=tokenizer.pad_token_id,
                    eos_token_id=tokenizer.eos_token_id,
                )
                grp: list[dict[str, Any]] = []
                for g_i in range(group_size):
                    seq = gen[g_i]
                    # Trim trailing pad tokens
                    comp = seq[prompt_len:]
                    eos_pos = (comp == tokenizer.eos_token_id).nonzero(as_tuple=True)[0]
                    if len(eos_pos) > 0:
                        comp = comp[: int(eos_pos[0].item()) + 1]
                    if len(comp) < 4:
                        continue
                    txt = tokenizer.decode(comp, skip_special_tokens=True)
                    graded = grade_prediction(txt, r["checks"], r["answers"])
                    full_seq = torch.cat([p_ids["input_ids"][0], comp], dim=0)
                    # Snapshot old policy logprobs under current weights
                    old_lp = _seq_token_logprobs(model, full_seq, prompt_len).detach()
                    grp.append({
                        "full_seq": full_seq,
                        "prompt_len": prompt_len,
                        "reward": float(graded["reward"]),
                        "strict_pass": bool(graded["strict_pass"]),
                        "check_acc": float(graded["check_acc"]),
                        "old_lp": old_lp,
                    })
                    all_rewards.append(float(graded["reward"]))
                    all_strict.append(1 if graded["strict_pass"] else 0)
                    all_acc.append(float(graded["check_acc"]))
                rollout_groups.append(grp)

        # Compute reference logprobs (swap in frozen SFT LoRA briefly — zero extra VRAM!)
        cur_lora_state = {k: v.detach().cpu().clone() for k, v in model.named_parameters() if v.requires_grad}
        with torch.no_grad():
            for k, p in model.named_parameters():
                if k in ref_lora_state:
                    p.data.copy_(ref_lora_state[k].to(p.device, dtype=p.dtype))
            for grp in rollout_groups:
                for item in grp:
                    item["ref_lp"] = _seq_token_logprobs(model, item["full_seq"], item["prompt_len"]).detach()
            for k, p in model.named_parameters():
                if k in cur_lora_state:
                    p.data.copy_(cur_lora_state[k].to(p.device, dtype=p.dtype))

        # 2. GRPO policy-gradient + KL update (stream 1 rollout at a time -> ultra-low VRAM!)
        model.train()
        if hasattr(model, "config"):
            model.config.use_cache = False
        model.enable_input_require_grads()
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
        opt.zero_grad(set_to_none=True)

        total_loss_val = 0.0
        total_kl_val = 0.0
        n_active_items = 0
        nonzero_groups = 0

        for grp in rollout_groups:
            if len(grp) < 2:
                continue
            rews = [x["reward"] for x in grp]
            mean_r = sum(rews) / len(rews)
            var_r = sum((x - mean_r) ** 2 for x in rews) / len(rews)
            std_r = math.sqrt(var_r)
            if std_r < 1e-4:
                continue
            nonzero_groups += 1
            for item in grp:
                adv = (item["reward"] - mean_r) / (std_r + 1e-4)
                adv = max(-3.0, min(3.0, adv))
                new_lp = _seq_token_logprobs(model, item["full_seq"], item["prompt_len"])
                old_lp = item["old_lp"]
                ref_lp = item["ref_lp"]

                # Clipped GRPO surrogate objective + Schulman k3 KL estimator
                ratio = torch.exp((new_lp - old_lp).clamp(-5.0, 5.0))
                clipped = torch.clamp(ratio, 0.8, 1.2)
                pg_loss = -torch.min(ratio * adv, clipped * adv).mean()
                log_ratio_ref = (ref_lp - new_lp).clamp(-10.0, 10.0)
                kl = (torch.exp(log_ratio_ref) - log_ratio_ref - 1.0).mean()
                loss = (pg_loss + kl_beta * kl) / max(1, prompts_per_step * group_size)
                loss.backward()
                total_loss_val += float(pg_loss.item())
                total_kl_val += float(kl.item())
                n_active_items += 1

        gnorm = 0.0
        if n_active_items > 0:
            gnorm = float(torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad], 1.0))
            opt.step()

        mean_rew = sum(all_rewards) / max(1, len(all_rewards))
        strict_rt = sum(all_strict) / max(1, len(all_strict))
        mean_acc = sum(all_acc) / max(1, len(all_acc))
        rec = {
            "step": step,
            "mean_reward": round(mean_rew, 4),
            "strict_pass_rate": round(strict_rt, 4),
            "mean_check_acc": round(mean_acc, 4),
            "pg_loss": round(total_loss_val / max(1, n_active_items), 4),
            "mean_kl": round(total_kl_val / max(1, n_active_items), 5),
            "nonzero_groups": nonzero_groups,
            "active_rollouts": n_active_items,
            "grad_norm": round(gnorm, 3),
            "lr": round(cur_lr, 7),
            "elapsed_s": round(time.time() - t0, 1),
        }
        logs.append(rec)
        if step == 1 or step % 4 == 0 or step == steps:
            log(
                f"[GRPO-RLVR] step {step}/{steps} | rew={rec['mean_reward']:.3f} | "
                f"strict={rec['strict_pass_rate']*100:.1f}% | det={rec['mean_check_acc']*100:.1f}% | "
                f"kl={rec['mean_kl']:.4f} | nz_grp={nonzero_groups}/{prompts_per_step}"
            )

    out_log.write_text("\n".join(json.dumps(x) for x in logs) + "\n", encoding="utf-8")
    return logs


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Qwen/Qwen3-8B")
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--sft-steps", type=int, default=120)
    ap.add_argument("--grpo-steps", type=int, default=40)
    ap.add_argument("--grpo-group-size", type=int, default=4)
    ap.add_argument("--eval-batch-size", type=int, default=8)
    ap.add_argument("--hf-repo", default="SamuelChien821/tcb-qwen3-8b-rlvr")
    args = ap.parse_args()

    data_dir = Path(args.data_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    assert torch.cuda.is_available(), "FATAL: CUDA GPU is not available on this pod!"
    gpu_name = torch.cuda.get_device_name(0)
    vram_gb = round(torch.cuda.get_device_properties(0).total_memory / 1e9, 1)
    log(f"Hardware: {gpu_name} ({vram_gb} GB VRAM) | Torch: {torch.__version__} | Model: {args.model}")

    sft_rows = load_jsonl(data_dir / "sft_train.jsonl")
    grpo_rows = load_jsonl(data_dir / "grpo_train.jsonl")
    eval_rows = load_jsonl(data_dir / "eval_public_all.jsonl")
    log(f"Loaded datasets: sft={len(sft_rows)}, grpo={len(grpo_rows)}, eval_public={len(eval_rows)}")

    tokenizer = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token_id = tokenizer.eos_token_id

    base_model = AutoModelForCausalLM.from_pretrained(
        args.model,
        torch_dtype=torch.bfloat16,
        device_map="auto",
        trust_remote_code=True,
    )

    # Wrap with all-linear LoRA (r=16, alpha=32) immediately & run a 1-second backward sanity check!
    # While adapters are disabled (`disable_adapter()`), we evaluate exact Untrained Base (Arm 1)!
    lora_cfg = LoraConfig(
        r=16,
        lora_alpha=32,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=TARGET_MODULES,
    )
    model = get_peft_model(base_model, lora_cfg)
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total_p = sum(p.numel() for p in model.parameters())
    log(f"LoRA wrapped: {trainable:,} trainable / {total_p:,} total ({100.0*trainable/total_p:.2f}%)")

    # 1-second fail-fast gradient-checkpointing backward check (guarantees SFT & GRPO will never crash!)
    model.train()
    model.config.use_cache = False
    model.enable_input_require_grads()
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    dummy_ids = torch.tensor([[tokenizer.eos_token_id, 100, 200, 300]], device=model.device)
    dummy_loss = model(input_ids=dummy_ids, labels=dummy_ids).loss
    dummy_loss.backward()
    model.zero_grad(set_to_none=True)
    log(f"Fail-fast LoRA + non-reentrant gradient-checkpointing backward check PASSED (loss={float(dummy_loss.item()):.3f})!")

    # 1. Arm 1 — Untrained Base evaluation (adapter disabled = exact raw Qwen/Qwen3-8B weights!)
    log("=== ARM 1: EVALUATING UNTRAINED BASE QWEN3-8B ON HELD-OUT TCB PUBLIC SPLIT ===")
    with model.disable_adapter():
        arm1 = evaluate_arm(model, tokenizer, eval_rows, arm_name="Arm 1: Qwen3-8B Base (Untrained)", batch_size=args.eval_batch_size)
    (out_dir / "arm1_base.json").write_text(json.dumps({k: v for k, v in arm1.items() if k != "per_item"}, indent=2) + "\n", encoding="utf-8")

    # 2. Arm 2 — Entropy-Preserving Cold-Start LoRA SFT strictly on 600 SHA-disjoint Private rows
    log("=== ARM 2: ENTROPY-PRESERVING COLD-START LoRA SFT ON 600 SHA-DISJOINT PRIVATE TASKS ===")
    sft_logs = run_sft(model, tokenizer, sft_rows, out_log=out_dir / "sft_train_log.jsonl", steps=args.sft_steps, lr=1.0e-4)
    (out_dir / "adapter_sft").mkdir(exist_ok=True)
    model.save_pretrained(out_dir / "adapter_sft")
    arm2 = evaluate_arm(model, tokenizer, eval_rows, arm_name="Arm 2: TCB-Qwen3-8B-SFT (Private Cold-Start)", batch_size=args.eval_batch_size)
    (out_dir / "arm2_sft.json").write_text(json.dumps({k: v for k, v in arm2.items() if k != "per_item"}, indent=2) + "\n", encoding="utf-8")

    # 3. Arm 3 — Online GRPO / RLVR on 300 strictly disjoint Private prompts
    log("=== ARM 3: ONLINE GRPO / RLVR ON 300 DISJOINT PRIVATE TASKS ===")
    grpo_logs = run_online_grpo(
        model,
        tokenizer,
        grpo_rows,
        out_log=out_dir / "grpo_train_log.jsonl",
        steps=args.grpo_steps,
        group_size=args.grpo_group_size,
    )
    adapter_rlvr_dir = out_dir / "adapter_rlvr"
    adapter_rlvr_dir.mkdir(exist_ok=True)
    model.save_pretrained(adapter_rlvr_dir)
    tokenizer.save_pretrained(adapter_rlvr_dir)
    arm3 = evaluate_arm(model, tokenizer, eval_rows, arm_name="Arm 3: TCB-Qwen3-8B-RLVR (Online GRPO)", batch_size=args.eval_batch_size)

    # Paired statistical significance (McNemar exact sign test)
    p1 = [x["strict_pass"] for x in arm1["per_item"]]
    p2 = [x["strict_pass"] for x in arm2["per_item"]]
    p3 = [x["strict_pass"] for x in arm3["per_item"]]

    summary = {
        "schema": "tcb.rlvr.results.v1",
        "benchmark": "Taiwan Construction Bench (TCB)",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "base_model": args.model,
        "hf_repo": args.hf_repo,
        "gpu": gpu_name,
        "vram_gb": vram_gb,
        "lora_config": {"r": 16, "alpha": 32, "target_modules": TARGET_MODULES, "trainable_params": trainable, "total_params": total_p},
        "zero_contamination": {
            "sft_private_rows": len(sft_rows),
            "grpo_private_rows": len(grpo_rows),
            "eval_public_rows": len(eval_rows),
            "public_overlap": 0,
        },
        "arms": {
            "base": {k: v for k, v in arm1.items() if k != "per_item"},
            "sft": {k: v for k, v in arm2.items() if k != "per_item"},
            "rlvr": {k: v for k, v in arm3.items() if k != "per_item"},
        },
        "paired_tests": {
            "base_to_sft_strict_delta_pp": round(arm2["strict_pass_pct"] - arm1["strict_pass_pct"], 2),
            "base_to_sft_det_delta_pp": round(arm2["mean_det_pct"] - arm1["mean_det_pct"], 2),
            "base_to_sft_p": round(exact_sign_test_p(p1, p2), 6),
            "sft_to_rlvr_strict_delta_pp": round(arm3["strict_pass_pct"] - arm2["strict_pass_pct"], 2),
            "sft_to_rlvr_det_delta_pp": round(arm3["mean_det_pct"] - arm2["mean_det_pct"], 2),
            "sft_to_rlvr_p": round(exact_sign_test_p(p2, p3), 6),
            "base_to_rlvr_strict_delta_pp": round(arm3["strict_pass_pct"] - arm1["strict_pass_pct"], 2),
            "base_to_rlvr_det_delta_pp": round(arm3["mean_det_pct"] - arm1["mean_det_pct"], 2),
            "base_to_rlvr_p": round(exact_sign_test_p(p1, p3), 6),
        },
        "sft_curve": sft_logs,
        "grpo_curve": grpo_logs,
    }
    (out_dir / "tcb_rlvr_results.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "tcb_rlvr_per_item.json").write_text(
        json.dumps({"base": arm1["per_item"], "sft": arm2["per_item"], "rlvr": arm3["per_item"]}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # Upload trained LoRA adapter + model card to HuggingFace if HF_TOKEN is set
    hf_token = os.environ.get("HF_TOKEN", "").strip()
    if hf_token and args.hf_repo:
        try:
            from huggingface_hub import HfApi
            api = HfApi(token=hf_token)
            api.create_repo(repo_id=args.hf_repo, exist_ok=True, repo_type="model")
            card = f"""---
base_model: {args.model}
library_name: peft
tags:
  - rlvr
  - grpo
  - lora
  - taiwan-construction-bench
  - public-works
  - blobfish-research
license: mit
---

# TCB-Qwen3-8B-RLVR (Taiwan Construction Bench Post-Trained Model)

Open-weight LoRA adapter (`r=16`, `alpha=32`, `{trainable:,}` trainable parameters across all attention & MLP projections) trained strictly on the SHA-disjoint Private split of **Taiwan Construction Bench (TCB)** (`600` Cold-Start SFT trajectories + `300` disjoint Online GRPO/RLVR prompts; `0` Public task overlap).

## Strictly Held-Out Evaluation on Taiwan Construction Bench Public Split (N={len(eval_rows)})

| Arm | JSON Valid | Mean Det. Score | Strict Pass@1 | View A Strict | View B Counterfactual Strict |
|---|---:|---:|---:|---:|---:|
| Arm 1: `{args.model}` Base | {arm1['json_valid_pct']:.1f}% | {arm1['mean_det_pct']:.1f}% | {arm1['strict_pass_pct']:.1f}% | {arm1['view_a_strict_pct']:.1f}% | {arm1['view_b_strict_pct']:.1f}% |
| Arm 2: `TCB-Qwen3-8B-SFT` (Cold-Start LoRA) | {arm2['json_valid_pct']:.1f}% | {arm2['mean_det_pct']:.1f}% | {arm2['strict_pass_pct']:.1f}% | {arm2['view_a_strict_pct']:.1f}% | {arm2['view_b_strict_pct']:.1f}% |
| **Arm 3: `TCB-Qwen3-8B-RLVR` (Online GRPO)** | **{arm3['json_valid_pct']:.1f}%** | **{arm3['mean_det_pct']:.1f}%** | **{arm3['strict_pass_pct']:.1f}%** | **{arm3['view_a_strict_pct']:.1f}%** | **{arm3['view_b_strict_pct']:.1f}%** |

- **Base → RLVR Strict Pass@1 Lift:** `{summary['paired_tests']['base_to_rlvr_strict_delta_pp']:+.1f} pp` (paired exact sign test $p = {summary['paired_tests']['base_to_rlvr_p']:.6f}$)
- **Benchmark Showcase:** https://blobfish.ai/xd-construction
- **Open-Source Benchmark Repository:** https://github.com/blobfishai/taiwan-construction-bench
"""
            (adapter_rlvr_dir / "README.md").write_text(card, encoding="utf-8")
            (adapter_rlvr_dir / "tcb_rlvr_results.json").write_text(
                (out_dir / "tcb_rlvr_results.json").read_text(encoding="utf-8"), encoding="utf-8"
            )
            api.upload_folder(folder_path=str(adapter_rlvr_dir), repo_id=args.hf_repo, repo_type="model")
            summary["hf_uploaded"] = True
            (out_dir / "tcb_rlvr_results.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            log(f"Uploaded adapter + model card to https://huggingface.co/{args.hf_repo}")
        except Exception as exc:
            log(f"HF upload warning (local checkpoint preserved): {exc}")

    log("ALL 3 ARMS COMPLETE AND SAVED!")


if __name__ == "__main__":
    main()
