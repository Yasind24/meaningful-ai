#!/usr/bin/env python3
"""Check whether a table or a folder of documents is ready to feed an AI system. Standard library only.

  profile_data.py table data.csv [--key COL] [--target COL] [--time COL] [--as-of YYYY-MM-DD] [--json]
  profile_data.py docs  folder/  [--json]

Every check gets GREEN, AMBER or RED with the number behind it. Nothing is uploaded anywhere.
"""
import argparse
import csv
import hashlib
import json
import os
import re
import sys
import time
from collections import Counter
from datetime import datetime

PII_PATTERNS = {
    "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "phone": re.compile(r"(?<!\d)(?:\+?\d{1,3}[ -]?)?(?:\d[ -]?){9,11}\d(?!\d)"),
    "card": re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"),
    "ip": re.compile(r"(?<!\d)(?:\d{1,3}\.){3}\d{1,3}(?!\d)"),
}
NULLS = {"", "na", "n/a", "null", "none", "nan", "-", "?"}
DATE_FORMATS = ["%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y", "%Y/%m/%d"]
TEXT_EXT = {".txt", ".md", ".csv", ".json", ".html", ".htm", ".xml", ".log", ".rst"}


def luhn(digits):
    total, alt = 0, False
    for ch in reversed(digits):
        d = int(ch)
        if alt:
            d = d * 2 - 9 if d > 4 else d * 2
        total += d
        alt = not alt
    return total % 10 == 0


def pii_kinds(value):
    kinds = set()
    if PII_PATTERNS["email"].search(value):
        kinds.add("email")
    for m in PII_PATTERNS["card"].finditer(value):
        digits = re.sub(r"\D", "", m.group())
        if 13 <= len(digits) <= 19 and luhn(digits):
            kinds.add("card")
    if "card" not in kinds and PII_PATTERNS["phone"].search(value):
        kinds.add("phone")
    for m in PII_PATTERNS["ip"].finditer(value):
        if all(0 <= int(p) <= 255 for p in m.group().split(".")):
            kinds.add("ip")
    return kinds


def parse_date(value):
    v = value.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(v[:19], fmt)
        except ValueError:
            continue
    return None


def guess_type(values):
    vals = [v for v in values if v.strip().lower() not in NULLS][:500]
    if not vals:
        return "empty"
    def is_num(v):
        try:
            float(v.replace(",", ""))
            return True
        except ValueError:
            return False
    if sum(is_num(v) for v in vals) >= 0.95 * len(vals):
        return "number"
    if sum(parse_date(v) is not None for v in vals) >= 0.95 * len(vals):
        return "date"
    return "text"


def rag(value, amber, red, higher_is_worse=True):
    if higher_is_worse:
        return "RED" if value >= red else "AMBER" if value >= amber else "GREEN"
    return "RED" if value <= red else "AMBER" if value <= amber else "GREEN"


def profile_table(rows, header, key=None, target=None, time_col=None, now=None):
    now = now or datetime.now()
    n = len(rows)
    checks, columns = [], {}
    if n == 0:
        return {"rows": 0, "checks": [{"check": "rows", "status": "RED", "detail": "table is empty"}], "columns": {}}

    checks.append({"check": "rows", "status": rag(n, 1000, 100, higher_is_worse=False),
                   "detail": f"{n} rows"})

    dupes = n - len({tuple(r) for r in rows})
    checks.append({"check": "duplicate rows", "status": rag(dupes / n, 0.01, 0.05),
                   "detail": f"{dupes} exact duplicate rows ({dupes / n:.1%})"})

    pii_cols = {}
    for i, col in enumerate(header):
        vals = [r[i] if i < len(r) else "" for r in rows]
        nulls = sum(v.strip().lower() in NULLS for v in vals)
        non_null = [v for v in vals if v.strip().lower() not in NULLS]
        distinct = len(set(non_null))
        kinds = Counter()
        for v in non_null[:2000]:
            kinds.update(pii_kinds(v))
        sample = min(len(non_null), 2000) or 1
        pii = {k: c / sample for k, c in kinds.items() if c / sample >= 0.05}
        if re.search(r"(^|_)(name|surname|address|dob|birth|aadhaar|pan|ssn|passport)(_|$)", col.lower()):
            pii.setdefault("by column name", 1.0)
        columns[col] = {"type": guess_type(vals), "null_rate": nulls / n, "distinct": distinct}
        if pii:
            columns[col]["pii"] = sorted(pii)
            pii_cols[col] = sorted(pii)
        if distinct == 1 and n > 1:
            columns[col]["note"] = "constant"

    worst_null = max(columns.items(), key=lambda kv: kv[1]["null_rate"])
    checks.append({"check": "missing values", "status": rag(worst_null[1]["null_rate"], 0.2, 0.5),
                   "detail": f"worst column '{worst_null[0]}' is {worst_null[1]['null_rate']:.0%} empty"})
    constant = [c for c, v in columns.items() if v.get("note") == "constant"]
    if constant:
        checks.append({"check": "constant columns", "status": "AMBER",
                       "detail": f"{', '.join(constant)} {'holds' if len(constant) == 1 else 'hold'} a single value"})
    checks.append({"check": "personal data", "status": "RED" if pii_cols else "GREEN",
                   "detail": "; ".join(f"{c}: {', '.join(k)}" for c, k in pii_cols.items()) or "no obvious PII found"})

    if key:
        i = header.index(key)
        keys = [r[i] for r in rows if i < len(r)]
        missing = sum(k.strip().lower() in NULLS for k in keys)
        dup_keys = len(keys) - len(set(keys))
        bad = (dup_keys + missing) / n
        checks.append({"check": f"key '{key}'", "status": rag(bad, 0.001, 0.01),
                       "detail": f"{dup_keys} duplicate and {missing} empty keys"})

    if target:
        i = header.index(target)
        labels = Counter(r[i] for r in rows if i < len(r) and r[i].strip().lower() not in NULLS)
        unlabelled = n - sum(labels.values())
        detail = f"{len(labels)} classes, {unlabelled} rows unlabelled ({unlabelled / n:.0%})"
        status = rag(unlabelled / n, 0.1, 0.5)
        if 1 < len(labels) <= 50:
            minority = min(labels.values()) / sum(labels.values())
            detail += f"; smallest class {minority:.1%} (always-majority baseline {max(labels.values()) / sum(labels.values()):.0%})"
            if minority < 0.01:
                status = "RED"
            elif minority < 0.05 and status == "GREEN":
                status = "AMBER"
        elif len(labels) <= 1:
            status = "RED"
            detail += "; nothing to learn from a single class"
        checks.append({"check": f"target '{target}'", "status": status, "detail": detail})

    if time_col:
        i = header.index(time_col)
        dates = [d for d in (parse_date(r[i]) for r in rows if i < len(r)) if d]
        if not dates:
            checks.append({"check": f"time '{time_col}'", "status": "RED", "detail": "no parseable dates"})
        else:
            first, last = min(dates), max(dates)
            span_days = (last - first).days
            age_days = (now - last).days
            status = "RED" if age_days > 90 or span_days < 90 else "AMBER" if age_days > 7 or span_days < 365 else "GREEN"
            checks.append({"check": f"time '{time_col}'", "status": status,
                           "detail": f"{first:%Y-%m-%d} to {last:%Y-%m-%d} ({span_days} days of history, "
                                     f"newest is {age_days} days old; {len(dates)}/{n} parseable)"})

    return {"rows": n, "columns": columns, "checks": checks, "overall": overall(checks)}


def overall(checks):
    statuses = {c["status"] for c in checks}
    return "RED" if "RED" in statuses else "AMBER" if "AMBER" in statuses else "GREEN"


def profile_docs(folder, now=None):
    now = now or time.time()
    files, hashes, empty, unreadable, pii_files, ages, sizes = 0, Counter(), 0, 0, Counter(), [], []
    other_ext = Counter()
    for root, _, names in os.walk(folder):
        for name in names:
            path = os.path.join(root, name)
            ext = os.path.splitext(name)[1].lower()
            files += 1
            ages.append((now - os.path.getmtime(path)) / 86400)
            if ext not in TEXT_EXT:
                other_ext[ext or "(none)"] += 1
                continue
            try:
                with open(path, encoding="utf-8") as fh:
                    text = fh.read()
            except (UnicodeDecodeError, OSError):
                unreadable += 1
                continue
            norm = " ".join(text.split())
            sizes.append(len(norm))
            if len(norm) < 20:
                empty += 1
            hashes[hashlib.sha1(norm.lower().encode()).hexdigest()] += 1
            for k in pii_kinds(text[:200000]):
                pii_files[k] += 1
    text_files = sum(hashes.values())
    dupes = sum(c - 1 for c in hashes.values() if c > 1)
    checks = [{"check": "files", "status": rag(files, 50, 5, higher_is_worse=False), "detail": f"{files} files, {text_files} readable as text"}]
    if other_ext:
        checks.append({"check": "formats needing extraction", "status": "AMBER",
                       "detail": ", ".join(f"{e}: {c}" for e, c in other_ext.most_common()) + " (PDF, Office or scans need text extraction first)"})
    if unreadable:
        checks.append({"check": "unreadable", "status": "AMBER", "detail": f"{unreadable} text files not UTF-8"})
    if text_files:
        checks.append({"check": "duplicates", "status": rag(dupes / text_files, 0.05, 0.2),
                       "detail": f"{dupes} exact duplicate documents ({dupes / text_files:.0%})"})
        checks.append({"check": "empty or near-empty", "status": rag(empty / text_files, 0.05, 0.2),
                       "detail": f"{empty} documents under 20 characters"})
    checks.append({"check": "personal data", "status": "RED" if pii_files else "GREEN",
                   "detail": ", ".join(f"{k} in {c} files" for k, c in pii_files.items()) or "no obvious PII found"})
    if ages:
        old = sum(a > 730 for a in ages) / len(ages)
        checks.append({"check": "staleness", "status": rag(old, 0.25, 0.5),
                       "detail": f"{old:.0%} of files last changed over 2 years ago (file dates, not content dates)"})
    return {"files": files, "checks": checks, "overall": overall(checks)}


def print_report(r):
    for c in r["checks"]:
        print(f"[{c['status']:5}] {c['check']}: {c['detail']}")
    if "columns" in r and r["columns"]:
        print()
        print("columns:")
        for name, c in r["columns"].items():
            extra = f" pii={','.join(c['pii'])}" if "pii" in c else ""
            print(f"  {name}: {c['type']}, {c['null_rate']:.0%} empty, {c['distinct']} distinct{extra}")
    print()
    print("overall:", r["overall"])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("table")
    t.add_argument("path")
    t.add_argument("--key")
    t.add_argument("--target")
    t.add_argument("--time")
    t.add_argument("--delimiter", default=None)
    t.add_argument("--as-of", help="date to measure freshness from, YYYY-MM-DD (default: today)")
    t.add_argument("--json", action="store_true")
    d = sub.add_parser("docs")
    d.add_argument("path")
    d.add_argument("--json", action="store_true")
    a = p.parse_args(argv)

    if a.cmd == "table":
        with open(a.path, newline="", encoding="utf-8-sig") as fh:
            sample = fh.read(65536)
            fh.seek(0)
            delim = a.delimiter or csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
            reader = csv.reader(fh, delimiter=delim)
            header = next(reader)
            rows = list(reader)
        for col in (a.key, a.target, a.time):
            if col and col not in header:
                p.error(f"column '{col}' not in header: {', '.join(header)}")
        now = datetime.strptime(a.as_of, "%Y-%m-%d") if a.as_of else None
        r = profile_table(rows, header, key=a.key, target=a.target, time_col=a.time, now=now)
    else:
        r = profile_docs(a.path)
    print(json.dumps(r, indent=2, default=str)) if a.json else print_report(r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
