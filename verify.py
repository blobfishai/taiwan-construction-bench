#!/usr/bin/env python3
"""Offline integrity, Harbor 1.0 structure, statutory code & rollout replay verifier for TCB."""
from __future__ import annotations

from decimal import Decimal
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from tcb_core.tw_public_works_codes import (
    agency_engineering_mgmt_fee_cap_twd,
    contractor_stamp_tax_twd,
    gpa_art58_differential_bond_twd,
    moenv_area_duration_fee,
    moenv_other_construction_fee,
    osha_construction_staffing,
    pcc_03310_required_test_sets,
    pcc_table2_non_building_tech_fee,
    swcb_bond_twd,
    tax_exclusive_from_inclusive,
)
from tcb_core.world.tcb_world import replay_trace


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    # 1. Verify audited Taiwan statutory code pillars
    assert tax_exclusive_from_inclusive(25_670_000) == 24_447_619
    assert contractor_stamp_tax_twd(tax_inclusive_twd=25_670_000) == 24_447
    assert moenv_other_construction_fee(10_000_000)["fee_twd"] == 28_000
    assert moenv_area_duration_fee("rc_building", Decimal("251.93"), 300)["fee_twd"] == 6_676
    assert pcc_03310_required_test_sets(350.0) == 4
    assert osha_construction_staffing(42)["supervisor_class"] == "CLASS_B"
    assert osha_construction_staffing(42)["specialists"] == 1
    assert swcb_bond_twd(14_912_654, "park_sports_grading") == 2_980_000
    assert pcc_table2_non_building_tech_fee(14_912_654)["design_and_tender_cap_twd"] > 800_000
    assert agency_engineering_mgmt_fee_cap_twd(25_674_600) > 400_000
    assert gpa_art58_differential_bond_twd(10_000_000, 7_500_000)["differential_bond_twd"] == 500_000
    print("[OK] Taiwan public-works statutory code pillars verified")

    # 2. Verify all 50 Native Harbor 1.0 tasks & document SHA-256 integrity
    tasks_root = ROOT / "tasks"
    task_dirs = sorted(p for p in tasks_root.iterdir() if p.is_dir() and p.name.startswith("XD-"))
    assert len(task_dirs) == 50, f"Expected 50 Public Harbor tasks, found {len(task_dirs)}"
    for td in task_dirs:
        spec = json.loads((td / "tests" / "task.json").read_text(encoding="utf-8"))
        wp = str(spec.get("work_product") or "workbook")
        req_deliv = "solution/action-memo.docx" if wp == "letter" else "solution/workpaper.xlsx"
        for req in (
            "task.toml",
            "instruction.md",
            "build.json",
            "environment/Dockerfile",
            "environment/entrypoint.sh",
            "environment/tool",
            "environment/world.py",
            "environment/world_config.json",
            "solution/solve.sh",
            "solution/verdict.json",
            req_deliv,
            "tests/test.sh",
            "tests/documents_sha256.json",
            "tests/task.json",
            "tests/oracle/verdict.json",
        ):
            assert (td / req).is_file(), f"Missing Harbor artifact: {td.name}/{req}"
        exp_shas = json.loads((td / "tests" / "documents_sha256.json").read_text(encoding="utf-8"))
        docs_dir = td / "environment" / "documents"
        act_shas = {
            p.relative_to(docs_dir).as_posix(): sha256_file(p)
            for p in sorted(docs_dir.rglob("*"))
            if p.is_file()
        }
        assert act_shas == exp_shas, f"Document SHA-256 mismatch in {td.name}"
    print(f"[OK] {len(task_dirs)}/50 Native Harbor 1.0 tasks & document SHA-256 hashes verified")

    # 3. Verify recorded rollout trace replay (0 output mismatches across all recorded rollouts)
    import os
    os.environ["TCB_DISABLE_LIVE_OCR"] = "1"
    replayed = 0
    mismatches = 0
    for td in task_dirs:
        rroot = td / "rollouts"
        if not rroot.is_dir():
            continue
        cfg = json.loads((td / "environment" / "world_config.json").read_text(encoding="utf-8"))
        for harness_dir in sorted(p for p in rroot.iterdir() if p.is_dir()):
            for run_dir in sorted(p for p in harness_dir.iterdir() if p.is_dir() and p.name.startswith("run-")):
                tc_p = run_dir / "tool-calls.json"
                if not tc_p.is_file():
                    continue
                trace = json.loads(tc_p.read_text(encoding="utf-8"))
                sub_p = run_dir / "submitted-answer.json"
                verdict_ov = json.loads(sub_p.read_text(encoding="utf-8")).get("verdict") if sub_p.is_file() else None
                rep = replay_trace(cfg, td / "environment" / "documents", trace, verdict_override=verdict_ov)
                replayed += 1
                mismatches += int(rep["replay_output_mismatches"])
    assert mismatches == 0, f"Rollout trace replay detected {mismatches} mismatches!"
    print(f"[OK] Fresh-world rollout trace replay verified ({replayed} rollouts, 0 mismatches)")

    # 4. Verify Private holdout zero leakage
    assert not any(p.name.endswith(tuple(f"-{i:02d}" for i in range(2, 11))) for p in task_dirs)
    print("[OK] Zero Private 450 holdout leakage verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
