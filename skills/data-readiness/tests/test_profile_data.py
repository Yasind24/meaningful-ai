"""Tests for scripts/profile_data.py. Run with: python -m pytest skills/data-readiness/tests"""
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "profile_data.py"
sys.path.insert(0, str(SCRIPT.parent))
import profile_data as pd  # noqa: E402


def status(report, prefix):
    return next(c["status"] for c in report["checks"] if c["check"].startswith(prefix))


def test_pii_detection():
    assert pd.pii_kinds("write to a.b@example.org") == {"email"}
    assert "card" in pd.pii_kinds("card 4111 1111 1111 1111")
    assert "card" not in pd.pii_kinds("order 1234 5678 9012 3456")  # fails Luhn
    assert "ip" in pd.pii_kinds("from 10.0.0.12")
    assert "ip" not in pd.pii_kinds("version 999.1.1.1")
    assert pd.pii_kinds("kwh 431.5") == set()


def test_clean_table_is_green():
    header = ["id", "value", "label", "when"]
    rows = [[str(i), str(i * 2), "yes" if i % 5 == 0 else "no", f"{2024 + i % 2}-{(i % 12) + 1:02d}-15"] for i in range(2000)]
    rows.append(["2000", "1", "no", "2025-12-30"])
    r = pd.profile_table(rows, header, key="id", target="label", time_col="when", now=datetime(2026, 1, 2))
    assert r["overall"] == "GREEN", r["checks"]


def test_problems_are_flagged():
    header = ["id", "email", "label"]
    rows = [["1", "a@x.com", "yes"], ["1", "b@x.com", ""], ["2", "", ""]] * 10
    r = pd.profile_table(rows, header, key="id", target="label")
    assert status(r, "rows") == "RED"
    assert status(r, "duplicate rows") == "RED"
    assert status(r, "personal data") == "RED"
    assert status(r, "key") == "RED"
    assert r["columns"]["email"]["pii"] == ["email"]


def test_single_class_target_is_red():
    rows = [[str(i), "no"] for i in range(200)]
    r = pd.profile_table(rows, ["id", "label"], target="label")
    assert status(r, "target") == "RED"


def test_pii_by_column_name():
    rows = [[str(i), "Asha"] for i in range(50)]
    r = pd.profile_table(rows, ["id", "customer_name"])
    assert "by column name" in r["columns"]["customer_name"]["pii"]


def test_empty_table():
    assert pd.profile_table([], ["a"])["checks"][0]["status"] == "RED"


def test_docs(tmp_path):
    (tmp_path / "a.txt").write_text("The refund policy allows thirty days for returns.")
    (tmp_path / "b.txt").write_text("The refund  policy allows thirty days for returns.")
    (tmp_path / "c.md").write_text("tbd")
    (tmp_path / "d.pdf").write_bytes(b"%PDF-1.4")
    (tmp_path / "e.txt").write_text("Contact ops@example.com for help with meter faults.")
    r = pd.profile_docs(str(tmp_path))
    assert r["files"] == 5
    assert status(r, "duplicates") == "RED"
    assert status(r, "formats") == "AMBER"
    assert status(r, "personal data") == "RED"


def test_example_matches_writeup():
    out = subprocess.run([sys.executable, str(SCRIPT), "table", str(ROOT / "examples" / "meter_customers.csv"),
                          "--key", "customer_id", "--target", "churned", "--time", "bill_month",
                          "--as-of", "2026-12-18", "--json"], capture_output=True, text=True, check=True)
    r = json.loads(out.stdout)
    assert r["overall"] == "RED"
    assert status(r, "time") == "RED"
    assert status(r, "personal data") == "RED"
    assert r["rows"] == 402
