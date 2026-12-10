#!/usr/bin/env python3
"""Independent check of the L4 sweep by random sampling the CRT grid.

Ground truth per sample: t4 is covered iff some family has t4 % m' == t0  (nothing else, no layers, no shortcuts).
Grouped by m' so each sample costs one dict lookup per distinct modulus.
"""
import json, random, sys
from pathlib import Path

BASE = 840
L = 26 * 11 * 17 * 19 * 23 * 29
L4 = L * 31 * 37 * 41
ROOT = Path("/Users/gurpreetdhillon/INVESTIGATIONS/M-01_erdos_straus")
WORK = ROOT / "work"
N = int(sys.argv[2]) if len(sys.argv) > 2 else 200000


def signatures(C, recs):
    by_m = {}
    for r in recs:
        if r["class"] != C:
            continue
        mp = r["m_prime"]
        if L4 % mp:
            continue
        by_m.setdefault(mp, set()).add(((r["r0"] - C) // BASE) % mp)
    return by_m


def main(C):
    recs = [json.loads(l) for l in (WORK / "store.jsonl").read_text().splitlines() if l.strip()]
    by_m = signatures(C, recs)
    random.seed(12345)
    hit = 0
    items = list(by_m.items())
    for _ in range(N):
        t = random.randrange(L4)
        for mp, ts in items:
            if (t % mp) in ts:
                hit += 1
                break
    sampled = 100.0 * hit / N
    doc = json.loads((WORK / ("l4_class_%d.json" % C)).read_text())
    reported = 100.0 * (1 - doc["uncovered_L4"])
    doc["independent_validation"] = {"sampled_block_pct": round(sampled, 3), "samples": N,
                                     "diff_points": round(reported - sampled, 3),
                                     "distinct_moduli": len(by_m)}
    (WORK / ("l4_class_%d.json" % C)).write_text(json.dumps(doc, indent=1))
    print(json.dumps({"class": C, "sampled_block_pct": round(sampled, 3), "reported_block_pct": round(reported, 3),
                      "diff_points": round(reported - sampled, 3), "samples": N,
                      "distinct_moduli": len(by_m)}, indent=1))


if __name__ == "__main__":
    main(int(sys.argv[1]))
