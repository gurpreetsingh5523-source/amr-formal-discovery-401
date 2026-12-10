#!/usr/bin/env python3
"""Standalone strict auditor for k-colouring Schur witnesses (M-02).

Canonical 1-indexed form: witness is a list of length n+1 with witness[0] == 0 and
witness[v] in 0..k-1 giving the colour of vertex v, for v = 1..n.
PASS means: for every 1 <= a <= b with a + b <= n, the triple (a, b, a+b) is NOT monochromatic.

Usage:
  python3 audit_schur.py --file witness.json [--key n144] --n 144 --k 5
  python3 audit_schur.py --from-zero-indexed witness.json --key n144 --n 144 --k 5
Exit code 0 = PASS, 1 = FAIL, 2 = malformed input.
"""
import argparse, hashlib, json, sys
from pathlib import Path


def audit(witness, n, k):
    problems = []
    if not isinstance(witness, list):
        return {"ok": False, "malformed": "witness is not a list"}
    if len(witness) != n + 1:
        problems.append("length %d != n+1 (%d)" % (len(witness), n + 1))
    if not witness or witness[0] != 0:
        problems.append("witness[0] != 0 (vertex 0 must be a silent sentinel)")
    bad = sorted({c for c in witness if not isinstance(c, int) or c < 0 or c > k - 1})
    if bad:
        problems.append("colours outside 0..%d: %s" % (k - 1, bad[:5]))
    if problems:
        return {"ok": False, "problems": problems}
    mono = []
    for a in range(1, n + 1):
        for b in range(a, n + 1):
            c = a + b
            if c > n:
                break
            if witness[a] == witness[b] == witness[c]:
                mono.append([a, b, c])
                if len(mono) >= 10:
                    break
        if len(mono) >= 10:
            break
    return {"ok": not mono, "monochromatic_triples": mono[:10],
            "triples_checked": sum(1 for a in range(1, n + 1) for b in range(a, n + 1) if a + b <= n),
            "colours_used": sorted(set(witness[1:n + 1])), "n": n, "k": k,
            "sha256": hashlib.sha256(json.dumps(witness).encode()).hexdigest()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--key", default=None, help="dict key holding the witness (e.g. n144)")
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--from-zero-indexed", action="store_true",
                    help="input holds colours of vertices 1..n only; prepend the sentinel 0")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    raw = json.loads(Path(a.file).read_text())
    w = raw[a.key] if a.key else raw
    if a.from_zero_indexed:
        w = [0] + list(w)
    res = audit(w, a.n, a.k)
    res["source"] = a.file
    res["verdict"] = "PASS" if res.get("ok") else ("MALFORMED" if res.get("malformed") else "FAIL")
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
    sys.exit(0 if res.get("ok") else (2 if res.get("malformed") or res.get("problems") else 1))


if __name__ == "__main__":
    main()
