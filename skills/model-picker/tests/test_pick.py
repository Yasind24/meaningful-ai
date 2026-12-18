"""Tests for scripts/pick.py. Run with: python -m pytest skills/model-picker/tests"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "pick.py"
sys.path.insert(0, str(SCRIPT.parent))
import pick  # noqa: E402

PRICES = {"as_of": "2026-01-01", "models": {
    "big": {"input_per_mtok": 10, "output_per_mtok": 30},
    "small": {"input_per_mtok": 1, "output_per_mtok": 3}}}


def runs(model, passes, n, latency=500):
    return [{"model": model, "case": f"c{i}", "pass": i < passes, "input_tokens": 1000,
             "output_tokens": 100, "latency_ms": latency} for i in range(n)]


def test_wilson_known_values():
    lo, hi = pick.wilson(9, 10)
    assert 0.59 < lo < 0.60 and 0.98 < hi < 0.99
    assert pick.wilson(0, 0) == (0.0, 0.0)


def test_cost_per_month():
    r = pick.summarise(runs("small", 50, 50), PRICES, requests_per_day=1000, bar=0.5)
    m = r["models"][0]
    # (1000 * 1 + 100 * 3) / 1e6 = 0.0013 per request
    assert abs(m["cost_per_request"] - 0.0013) < 1e-12
    assert abs(m["cost_per_month"] - 0.0013 * 1000 * 30) < 1e-9


def test_cheapest_qualifying_model_wins():
    r = pick.summarise(runs("big", 100, 100) + runs("small", 98, 100), PRICES, 1000, bar=0.9)
    assert r["pick"] == "small"
    assert r["vs_best"]["best"] == "big"
    assert r["vs_best"]["overlapping_intervals"]


def test_lucky_small_sample_does_not_qualify():
    r = pick.summarise(runs("small", 10, 10) + runs("big", 100, 100), PRICES, 1000, bar=0.9)
    assert r["pick"] == "big"
    small = next(m for m in r["models"] if m["model"] == "small")
    assert "note" in small and not small["qualifies"]


def test_latency_limit():
    r = pick.summarise(runs("small", 100, 100, latency=5000) + runs("big", 100, 100), PRICES, 1000,
                       bar=0.9, p95_ms=3000)
    assert r["pick"] == "big"


def test_missing_price_never_wins():
    r = pick.summarise(runs("mystery", 100, 100), PRICES, 1000, bar=0.9)
    assert r["pick"] is None and "advice" in r


def test_example_picks_medium():
    out = subprocess.run([sys.executable, str(SCRIPT), str(ROOT / "examples" / "email-routing-results.jsonl"),
                          str(ROOT / "examples" / "prices-illustrative.json"), "--requests-per-day", "20000",
                          "--bar", "0.85", "--p95-ms", "3000"], capture_output=True, text=True)
    assert out.returncode == 0
    assert "pick: medium-model" in out.stdout
