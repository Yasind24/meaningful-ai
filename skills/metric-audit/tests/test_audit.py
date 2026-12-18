"""Tests for scripts/audit.py. Run with: python -m pytest skills/metric-audit/tests"""
import json
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "audit.py"
sys.path.insert(0, str(SCRIPT.parent))
import audit  # noqa: E402


def test_auroc_extremes():
    assert audit.auroc([0, 0], [1, 1]) == 0.0
    assert audit.auroc([1, 1], [0, 0]) == 1.0
    assert audit.auroc([0.5], [0.5]) == 0.5


def test_sound_metric_has_no_flags():
    rows = [{"group": "real", "score": 0.9}] * 20 + [{"group": "random", "score": 0.1}] * 20
    rows += [{"group": "padding", "score": 0.85}] * 20
    r = audit.separation(rows)
    assert r["flags"] == []
    assert r["groups"]["random"]["auroc_vs_real"] == 0.0


def test_unseparated_group_is_flagged():
    rows = [{"group": "real", "score": s} for s in (0.6, 0.7, 0.8)]
    rows += [{"group": "trivial", "score": s} for s in (0.7, 0.8, 0.9)]
    r = audit.separation(rows)
    assert r["groups"]["trivial"]["flagged"]
    assert "note" in r["groups"]["trivial"]  # under 20 probes


def test_padding_beating_real_is_flagged():
    rows = [{"group": "real", "score": 0.7}] * 5 + [{"group": "padding", "score": 0.9}] * 5
    assert audit.separation(rows)["groups"]["padding"]["flagged"]


def test_missing_real_group_raises():
    try:
        audit.separation([{"group": "random", "score": 1}])
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def test_copies_exact_and_overlap():
    train = ["the quick brown fox jumps over the lazy dog", "a b c d e f g h i j"]
    outputs = [
        "the quick brown fox jumps over the lazy dog",  # exact
        "x y the quick brown fox jumps over z",  # shares 5 words
        "something entirely new here",
    ]
    r = audit.copies(outputs, train, n=5)
    assert r["exact_copies"] == 1
    assert r["overlap"] == 2
    assert abs(r["overlap_rate"] - 2 / 3) < 1e-9


def test_copies_whitespace_insensitive_and_chars():
    r = audit.copies(["hello   world"], ["hello world"], n=3, chars=True)
    assert r["exact_copies"] == 1


def test_cli_separation_exit_code(tmp_path):
    p = tmp_path / "probes.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in [
        {"group": "real", "score": 1}, {"group": "random", "score": 1}]))
    out = subprocess.run([sys.executable, str(SCRIPT), "separation", str(p)], capture_output=True, text=True)
    assert out.returncode == 1
    assert "FLAG" in out.stdout


def test_cli_copies_reads_jsonl(tmp_path):
    o = tmp_path / "o.jsonl"
    t = tmp_path / "t.txt"
    o.write_text(json.dumps({"text": "one two three four"}) + "\n")
    t.write_text("one two three four\n")
    out = subprocess.run([sys.executable, str(SCRIPT), "copies", str(o), str(t), "--n", "2", "--json"],
                         capture_output=True, text=True)
    assert json.loads(out.stdout)["exact_copies"] == 1
