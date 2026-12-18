#!/usr/bin/env python3
"""Pick the cheapest model that is good enough, from a small bake-off and a price sheet. Standard library only.

  pick.py results.jsonl prices.json --requests-per-day N [--bar 0.9] [--p95-ms 3000] [--json]

results.jsonl: one line per (model, test case) run:
  {"model": "m", "case": "c1", "pass": true, "input_tokens": 900, "output_tokens": 150, "latency_ms": 820}
prices.json:
  {"as_of": "YYYY-MM-DD", "source": "...", "currency": "USD",
   "models": {"m": {"input_per_mtok": 1.0, "output_per_mtok": 5.0}}}

A model qualifies when the lower end of its 95% pass-rate interval clears --bar
(and its p95 latency is under --p95-ms, if given). The cheapest qualifying model wins.
"""
import argparse
import json
import math
import sys
from collections import defaultdict


def wilson(passes, n, z=1.96):
    """95% Wilson score interval for a pass rate."""
    if n == 0:
        return (0.0, 0.0)
    p = passes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def percentile(values, q):
    if not values:
        return None
    s = sorted(values)
    k = (len(s) - 1) * q
    lo, hi = math.floor(k), math.ceil(k)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def summarise(rows, prices, requests_per_day, bar=0.9, p95_ms=None):
    by_model = defaultdict(list)
    for r in rows:
        by_model[r["model"]].append(r)
    table = prices.get("models", {})
    out = []
    for model, runs in by_model.items():
        n = len(runs)
        passes = sum(bool(r["pass"]) for r in runs)
        lo, hi = wilson(passes, n)
        in_tok = sum(r.get("input_tokens", 0) for r in runs) / n
        out_tok = sum(r.get("output_tokens", 0) for r in runs) / n
        lat = [r["latency_ms"] for r in runs if r.get("latency_ms") is not None]
        p95 = percentile(lat, 0.95)
        entry = {"model": model, "cases": n, "passes": passes, "pass_rate": passes / n,
                 "ci_low": lo, "ci_high": hi, "avg_input_tokens": in_tok, "avg_output_tokens": out_tok,
                 "p95_latency_ms": p95}
        price = table.get(model)
        if price:
            per_req = (in_tok * price["input_per_mtok"] + out_tok * price["output_per_mtok"]) / 1e6
            entry["cost_per_request"] = per_req
            entry["cost_per_month"] = per_req * requests_per_day * 30
        else:
            entry["cost_per_request"] = entry["cost_per_month"] = None
        reasons = []
        if lo < bar:
            reasons.append(f"pass rate could be as low as {lo:.0%} (bar {bar:.0%})")
        if p95_ms is not None and p95 is not None and p95 > p95_ms:
            reasons.append(f"p95 latency {p95:.0f} ms over {p95_ms:g} ms")
        if not price:
            reasons.append("no price in the price sheet")
        entry["qualifies"] = not reasons
        entry["why_not"] = reasons
        if n < 30:
            entry["note"] = f"only {n} cases; interval is wide"
        out.append(entry)

    out.sort(key=lambda e: (not e["qualifies"], e["cost_per_month"] if e["cost_per_month"] is not None else float("inf"),
                            -e["pass_rate"]))
    winner = next((e for e in out if e["qualifies"]), None)
    best = max(out, key=lambda e: e["pass_rate"]) if out else None
    rec = {"pick": winner["model"] if winner else None, "as_of": prices.get("as_of"),
           "currency": prices.get("currency", "USD"), "models": out}
    if winner and best and best["model"] != winner["model"] and best.get("cost_per_month") and winner["cost_per_month"]:
        rec["vs_best"] = {"best": best["model"], "best_pass_rate": best["pass_rate"],
                          "saving_per_month": best["cost_per_month"] - winner["cost_per_month"],
                          "overlapping_intervals": winner["ci_high"] >= best["ci_low"]}
    if not winner:
        rec["advice"] = "no model clears the bar: improve the prompt, add retrieval or examples, lower the bar with the owner's agreement, or add more test cases"
    return rec


def print_report(r, bar):
    cur = r["currency"]
    print(f"prices as of {r['as_of'] or 'UNKNOWN (check before trusting costs)'}; bar {bar:.0%}")
    print(f"{'model':24} {'pass':>9} {'95% CI':>13} {'p95 ms':>8} {'per month':>12}  status")
    for e in r["models"]:
        ci = f"{e['ci_low']:.0%}-{e['ci_high']:.0%}"
        p95 = "-" if e["p95_latency_ms"] is None else f"{e['p95_latency_ms']:.0f}"
        cost = "-" if e["cost_per_month"] is None else f"{e['cost_per_month']:,.0f} {cur}"
        status = "ok" if e["qualifies"] else "; ".join(e["why_not"])
        print(f"{e['model']:24} {e['passes']:>4}/{e['cases']:<4} {ci:>13} {p95:>8} {cost:>12}  {status}")
    print()
    if r["pick"]:
        print("pick:", r["pick"])
        vs = r.get("vs_best")
        if vs:
            same = "statistically indistinguishable from" if vs["overlapping_intervals"] else "measurably below"
            print(f"  {same} {vs['best']} ({vs['best_pass_rate']:.0%}), saving {vs['saving_per_month']:,.0f} {cur}/month")
    else:
        print("pick: none.", r["advice"])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("results")
    p.add_argument("prices")
    p.add_argument("--requests-per-day", type=float, required=True)
    p.add_argument("--bar", type=float, default=0.9, help="minimum acceptable pass rate (0-1)")
    p.add_argument("--p95-ms", type=float, default=None)
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    with open(a.results, encoding="utf-8") as fh:
        rows = [json.loads(l) for l in fh if l.strip()]
    with open(a.prices, encoding="utf-8") as fh:
        prices = json.load(fh)
    r = summarise(rows, prices, a.requests_per_day, bar=a.bar, p95_ms=a.p95_ms)
    print(json.dumps(r, indent=2)) if a.json else print_report(r, a.bar)
    return 0 if r["pick"] else 2


if __name__ == "__main__":
    sys.exit(main())
