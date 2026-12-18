#!/usr/bin/env python3
"""Turn scored AI use cases into verdicts. Standard library only.

  triage.py use_cases.json [--md] [--json]

The file holds one use case object or a list of them:
{
  "name": "Transformer failure prediction",
  "gates": {"needs_ai": true, "data_access": true, "error_tolerable": true},
  "scores": {
    "value":       {"score": 4, "evidence": "outages cost ..."},
    "data":        {"score": 3, "evidence": "assumed"},
    ...
  }
}
A score can also be a bare number, which counts as assumed.
"""
import argparse
import json
import sys

DIMENSIONS = ["value", "data", "feasibility", "risk", "adoption"]
GATES = {
    "needs_ai": ("Not AI", "a simpler non-AI approach would get most of the value"),
    "data_access": ("Stop", "the data is not collected or cannot be used for this"),
    "error_tolerable": ("Stop", "wrong answers could cause harm and nobody checks them"),
}
ORDER = {"Build": 0, "Pilot": 1, "Fix first": 2, "Not AI": 3, "Stop": 4}
NEXT = {
    "value": "size the benefit with the budget holder: which number moves, and by how much",
    "data": "have the data owner pull a real sample and check coverage, quality and history",
    "feasibility": "run a two-week technical spike on the hardest part",
    "risk": "name the human check and the worst wrong answer, and design the control",
    "adoption": "sit with three future users and test the workflow on paper",
}


def _parse_score(raw):
    if isinstance(raw, dict):
        score, evidence = raw.get("score"), str(raw.get("evidence", "")).strip()
    else:
        score, evidence = raw, ""
    if not isinstance(score, (int, float)) or not 1 <= score <= 5:
        raise ValueError(f"score must be a number from 1 to 5, got {score!r}")
    assumed = evidence == "" or evidence.lower() == "assumed"
    return int(round(score)), evidence, assumed


def triage(case):
    name = case.get("name", "unnamed")
    gates = case.get("gates", {})
    for gate, (verdict, why) in GATES.items():
        if gates.get(gate) is False:
            return {"name": name, "verdict": verdict, "reason": f"gate '{gate}' failed: {why}",
                    "total": None, "weakest": None, "assumed": [], "next_step": None}
    missing_gates = [g for g in GATES if g not in gates]

    scores, assumed = {}, []
    for dim in DIMENSIONS:
        if dim not in case.get("scores", {}):
            raise ValueError(f"{name}: missing score for '{dim}'")
        s, _, a = _parse_score(case["scores"][dim])
        scores[dim] = s
        if a:
            assumed.append(dim)
    total = sum(scores.values())
    low = min(scores.values())
    weakest = [d for d in DIMENSIONS if scores[d] == low]

    focus = weakest[0]
    if low == 1 or scores["data"] == 2:
        focus = "data" if scores["data"] <= 2 else weakest[0]
        verdict, reason = "Fix first", f"{focus} scores {scores[focus]}; fix that before spending on models"
    elif low >= 3 and total >= 19 and len(assumed) <= 1:
        verdict, reason = "Build", f"every dimension is 3+ and the total is {total}/25"
    elif total >= 13:
        bits = []
        if low == 2:
            bits.append(f"{', '.join(weakest)} at 2")
        if len(assumed) > 1:
            bits.append(f"{len(assumed)} scores assumed")
            if low >= 3:
                focus = assumed[0]
        if total < 19:
            bits.append(f"total {total}/25")
        verdict, reason = "Pilot", "promising but " + "; ".join(bits)
    else:
        verdict, reason = "Fix first", f"total is only {total}/25"

    result = {"name": name, "verdict": verdict, "reason": reason, "total": total, "scores": scores,
              "weakest": weakest, "assumed": assumed, "next_step": NEXT[focus]}
    if missing_gates:
        result["unanswered_gates"] = missing_gates
    return result


def rank(results):
    def key(r):
        lowest = min(r["scores"].values()) if r.get("scores") else 0
        return (ORDER[r["verdict"]], -(r["total"] or 0), -lowest, len(r["assumed"]))
    return sorted(results, key=key)


def to_markdown(results):
    lines = ["| # | Use case | Verdict | Total | Weakest | Assumed | Next step |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    for i, r in enumerate(results, 1):
        total = "" if r["total"] is None else f"{r['total']}/25"
        weakest = ", ".join(r["weakest"] or []) or "-"
        assumed = ", ".join(r["assumed"]) or "-"
        nxt = r["next_step"] or r["reason"]
        lines.append(f"| {i} | {r['name']} | {r['verdict']} | {total} | {weakest} | {assumed} | {nxt} |")
    return "\n".join(lines)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("path")
    p.add_argument("--md", action="store_true", help="print a ranked markdown table")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    with open(a.path, encoding="utf-8") as fh:
        data = json.load(fh)
    cases = data if isinstance(data, list) else [data]
    results = rank([triage(c) for c in cases])
    if a.json:
        print(json.dumps(results, indent=2))
    elif a.md:
        print(to_markdown(results))
    else:
        for r in results:
            print(f"{r['name']}: {r['verdict']} ({r['reason']})")
            if r["assumed"]:
                print(f"  assumed: {', '.join(r['assumed'])}")
            if r.get("unanswered_gates"):
                print(f"  gates not answered: {', '.join(r['unanswered_gates'])}")
            if r["next_step"]:
                print(f"  next: {r['next_step']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
