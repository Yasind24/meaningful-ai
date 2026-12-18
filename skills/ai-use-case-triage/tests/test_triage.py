"""Tests for scripts/triage.py. Run with: python -m pytest skills/ai-use-case-triage/tests"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "triage.py"
sys.path.insert(0, str(SCRIPT.parent))
import triage  # noqa: E402

GATES_OK = {"needs_ai": True, "data_access": True, "error_tolerable": True}


def case(scores, gates=GATES_OK, evidence="checked"):
    return {"name": "t", "gates": gates,
            "scores": {d: {"score": s, "evidence": evidence} for d, s in zip(triage.DIMENSIONS, scores)}}


def test_build():
    assert triage.triage(case([4, 4, 4, 4, 3]))["verdict"] == "Build"


def test_not_ai_gate_wins_over_scores():
    r = triage.triage(case([5, 5, 5, 5, 5], gates={**GATES_OK, "needs_ai": False}))
    assert r["verdict"] == "Not AI"


@pytest.mark.parametrize("gate", ["data_access", "error_tolerable"])
def test_stop_gates(gate):
    assert triage.triage(case([5] * 5, gates={**GATES_OK, gate: False}))["verdict"] == "Stop"


def test_data_two_means_fix_first():
    r = triage.triage(case([5, 2, 5, 5, 5]))
    assert r["verdict"] == "Fix first"
    assert "data" in r["reason"]


def test_any_one_means_fix_first():
    r = triage.triage(case([5, 4, 5, 5, 1]))
    assert r["verdict"] == "Fix first"
    assert r["weakest"] == ["adoption"]


def test_many_assumed_scores_downgrade_build_to_pilot():
    r = triage.triage(case([4, 4, 4, 4, 4], evidence="assumed"))
    assert r["verdict"] == "Pilot"
    assert len(r["assumed"]) == 5


def test_bare_number_counts_as_assumed():
    c = case([4, 4, 4, 4, 4])
    c["scores"]["value"] = 4
    assert triage.triage(c)["assumed"] == ["value"]


def test_low_total_is_fix_first():
    assert triage.triage(case([2, 3, 2, 2, 2]))["verdict"] == "Fix first"


def test_unanswered_gates_reported():
    r = triage.triage(case([4] * 5, gates={}))
    assert set(r["unanswered_gates"]) == set(triage.GATES)


def test_bad_score_raises():
    with pytest.raises(ValueError):
        triage.triage(case([6, 4, 4, 4, 4]))


def test_example_file_ranks_as_documented():
    data = json.loads((ROOT / "examples" / "utility-use-cases.json").read_text())
    verdicts = [r["verdict"] for r in triage.rank([triage.triage(c) for c in data])]
    assert verdicts == ["Build", "Fix first", "Not AI"]


def test_cli_markdown():
    out = subprocess.run([sys.executable, str(SCRIPT), str(ROOT / "examples" / "utility-use-cases.json"), "--md"],
                         capture_output=True, text=True, check=True)
    assert out.stdout.startswith("| # | Use case")
