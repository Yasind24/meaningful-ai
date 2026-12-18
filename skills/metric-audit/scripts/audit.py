#!/usr/bin/env python3
"""Probe-based checks for an evaluation metric. Standard library only.

  audit.py separation probes.jsonl [--json]
      probes.jsonl: one {"group": str, "score": number} per line; must include group "real".
  audit.py copies outputs.txt train.txt [--n 8] [--chars] [--json]
      One item per line, or JSONL with a "text" field.
"""
import argparse
import json
import sys
from collections import defaultdict

# Groups a sound metric should score BELOW real (flag when AUROC vs real >= threshold).
# Groups that should not BEAT real (flag when they score higher on average).
NOT_ABOVE_REAL = {"padding", "copy", "self", "position"}
LOW_FLAG = 0.35


def auroc(fake, real):
    """P(fake score > real score), ties count half. 0 = perfectly separated, 0.5 = coin flip."""
    if not fake or not real:
        return None
    wins = 0.0
    for f in fake:
        for r in real:
            if f > r:
                wins += 1
            elif f == r:
                wins += 0.5
    return wins / (len(fake) * len(real))


def separation(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[str(row["group"])].append(float(row["score"]))
    if "real" not in groups:
        raise ValueError('probes need a "real" group of known-good examples')
    real = groups["real"]
    real_mean = sum(real) / len(real)
    report = {"real": {"n": len(real), "mean": real_mean}, "groups": {}, "flags": []}
    for name, scores in sorted(groups.items()):
        if name == "real":
            continue
        mean = sum(scores) / len(scores)
        a = auroc(scores, real)
        entry = {"n": len(scores), "mean": mean, "auroc_vs_real": a}
        if name in NOT_ABOVE_REAL:
            bad = mean > real_mean
            why = f"{name} scores higher than real on average ({mean:.3g} vs {real_mean:.3g})"
        else:
            bad = a >= LOW_FLAG
            why = f"{name} is not separated from real (AUROC {a:.2f}, want < {LOW_FLAG})"
        entry["flagged"] = bad
        if bad:
            report["flags"].append(why)
        if len(scores) < 20:
            entry["note"] = "fewer than 20 probes; rough"
        report["groups"][name] = entry
    if len(real) < 20:
        report["real"]["note"] = "fewer than 20 probes; rough"
    report["verdict_hint"] = "misleading" if report["flags"] else "no cheap fake fooled it"
    return report


def _units(text, chars):
    return list(text) if chars else text.split()


def _ngrams(units, n):
    return {tuple(units[i:i + n]) for i in range(len(units) - n + 1)}


def copies(outputs, train, n=8, chars=False):
    norm = lambda s: " ".join(s.split())
    train_exact = {norm(t) for t in train}
    train_grams = set()
    for t in train:
        train_grams |= _ngrams(_units(norm(t), chars), n)
    exact, overlap, examples = 0, 0, []
    for o in outputs:
        o_n = norm(o)
        if o_n in train_exact:
            exact += 1
            overlap += 1
            if len(examples) < 3:
                examples.append({"kind": "exact", "text": o_n[:200]})
            continue
        if _ngrams(_units(o_n, chars), n) & train_grams:
            overlap += 1
            if len(examples) < 3:
                examples.append({"kind": f"shares a {n}-{'char' if chars else 'word'} run", "text": o_n[:200]})
    total = len(outputs)
    return {
        "outputs": total,
        "exact_copies": exact,
        "exact_rate": exact / total if total else 0.0,
        "overlap": overlap,
        "overlap_rate": overlap / total if total else 0.0,
        "n": n,
        "unit": "char" if chars else "word",
        "examples": examples,
    }


def read_items(path):
    items = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            if line.lstrip().startswith("{"):
                try:
                    obj = json.loads(line)
                    items.append(obj["text"] if isinstance(obj, dict) and "text" in obj else line)
                    continue
                except json.JSONDecodeError:
                    pass
            items.append(line)
    return items


def read_jsonl(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def print_separation(r):
    print(f"real: n={r['real']['n']} mean={r['real']['mean']:.3g}")
    for name, g in r["groups"].items():
        a = "n/a" if g["auroc_vs_real"] is None else f"{g['auroc_vs_real']:.2f}"
        mark = "  <-- FLAG" if g["flagged"] else ""
        print(f"{name}: n={g['n']} mean={g['mean']:.3g} auroc_vs_real={a}{mark}")
    print()
    for f in r["flags"]:
        print("FLAG:", f)
    print("verdict hint:", r["verdict_hint"])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("separation")
    s.add_argument("probes")
    s.add_argument("--json", action="store_true")
    c = sub.add_parser("copies")
    c.add_argument("outputs")
    c.add_argument("train")
    c.add_argument("--n", type=int, default=8)
    c.add_argument("--chars", action="store_true", help="count n characters instead of n words")
    c.add_argument("--json", action="store_true")
    a = p.parse_args(argv)

    if a.cmd == "separation":
        r = separation(read_jsonl(a.probes))
        print(json.dumps(r, indent=2)) if a.json else print_separation(r)
        return 1 if r["flags"] else 0
    r = copies(read_items(a.outputs), read_items(a.train), n=a.n, chars=a.chars)
    if a.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        print(f"outputs: {r['outputs']}")
        print(f"exact copies: {r['exact_copies']} ({r['exact_rate']:.0%})")
        print(f"share a {r['n']}-{r['unit']} run with training: {r['overlap']} ({r['overlap_rate']:.0%})")
        for e in r["examples"]:
            print(f"  [{e['kind']}] {e['text']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
