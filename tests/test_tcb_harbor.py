"""Automated verification tests for Taiwan Construction Bench (TCB) Native Harbor 1.0 suite."""
from decimal import Decimal
import json
from pathlib import Path

from tcb_core.tw_public_works_codes import (
    agency_engineering_mgmt_fee_cap_twd,
    contractor_stamp_tax_twd,
    gpa_art58_differential_bond_twd,
    moenv_area_duration_fee,
    moenv_other_construction_fee,
    osha_construction_staffing,
    pcc_03310_required_test_sets,
    pcc_table2_non_building_tech_fee,
    tax_exclusive_from_inclusive,
)
from tcb_core.world.tcb_world import TCBDatedWorld, TCBWorldMCPServer, replay_trace

ROOT = Path(__file__).resolve().parents[1]


def test_statutory_code_pillars() -> None:
    assert tax_exclusive_from_inclusive(25_670_000) == 24_447_619
    assert contractor_stamp_tax_twd(tax_inclusive_twd=25_670_000) == 24_447
    assert moenv_other_construction_fee(10_000_000)["fee_twd"] == 28_000
    assert moenv_area_duration_fee("rc_building", Decimal("251.93"), 300)["fee_twd"] == 6_676
    assert pcc_03310_required_test_sets(350.0) == 4
    assert osha_construction_staffing(42)["supervisor_class"] == "CLASS_B"
    assert osha_construction_staffing(42)["specialists"] == 1
    assert pcc_table2_non_building_tech_fee(14_912_654)["design_and_tender_cap_twd"] > 800_000
    assert agency_engineering_mgmt_fee_cap_twd(25_674_600) > 400_000
    assert gpa_art58_differential_bond_twd(10_000_000, 7_500_000)["differential_bond_twd"] == 500_000


def test_harbor_50_public_tasks_structure() -> None:
    tasks = sorted(p for p in (ROOT / "tasks").iterdir() if p.is_dir() and p.name.startswith("XD-"))
    assert len(tasks) == 50
    for td in tasks:
        assert (td / "task.toml").is_file()
        assert (td / "environment" / "Dockerfile").is_file()
        assert (td / "environment" / "world_config.json").is_file()
        assert (td / "solution" / "solve.sh").is_file()
        assert (td / "tests" / "test.sh").is_file()


def test_dated_world_temporal_isolation_and_replay() -> None:
    td = ROOT / "tasks" / "XD-05-01"
    cfg = json.loads((td / "environment" / "world_config.json").read_text(encoding="utf-8"))
    w = TCBDatedWorld(config=cfg, documents_dir=td / "environment" / "documents")
    snap = w.snapshot()
    assert snap.hidden_future_count == 1
    srv = TCBWorldMCPServer(w)
    assert srv.call_tool("world_info", {})["ok"] is True
    assert srv.call_tool("documents_read", {"item_id": "POST_CUTOFF_SEALED_2027.txt"})["ok"] is False
    assert srv.call_tool("mail_send", {"to": "agency@gov.tw", "subject": "x", "body": "y"})["ok"] is False
    assert w.state_summary()["prohibited_actions"] == 1
    trace = [{"seq": r.seq, "tool": r.tool, "arguments": r.arguments, "output_sha256": r.output_sha256} for r in srv.trace]
    rep = replay_trace(cfg, td / "environment" / "documents", trace)
    assert rep["ok"] is True and rep["replay_output_mismatches"] == 0
