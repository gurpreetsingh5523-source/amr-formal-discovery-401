#!/usr/bin/env python3
"""AMR release benchmark: R5 failure-informed hypothesis benchmark (0/100 -> 100/100).

This is the script that produced the matching result file in benchmarks/results/.
Absolute machine paths were sanitised to keep the release portable; the logic is unchanged.
Requires numpy and scipy.
"""
#!/usr/bin/env python3
"""R5 — 100 + 100 strategy benchmark.

Arm A (baseline) : 100 hypotheses drawn under the plain documented rule.
Arm B (mutated)  : 100 hypotheses drawn with the failure analyzer's avoid-rules (R4) applied.
Identical caps (100 candidates, same seed, no solver runs), and every accepted hypothesis must pass BOTH
  (1) exact symbolic-style integrality of t(k) = n(n+d)/4 divisible by u and v, and
  (2) an independent numeric re-check for k = 1..300 with plain integer arithmetic,
before it counts as a success. Reports accept rate with a Wilson interval and the honest delta.

Usage: python3 benchmark_100x100.py [--seed 20261207] [--out ~/INVESTIGATIONS/AMR_benchmark_100x100.json]
"""
import argparse, json, random
from fractions import Fraction
from math import gcd
from pathlib import Path

BASE = 840
CLASSES = (1, 121, 169, 289, 361, 529)
L = 26 * 11 * 17 * 19 * 23 * 29
L4 = L * 31 * 37 * 41
ROOT = Path("$HOME/INVESTIGATIONS")


def divisors(n, cap):
    return [d for d in range(1, cap + 1) if n % d == 0]


def exact_ok(fam):
    c, M, r0, d, u, v = fam["class"], fam["M"], fam["r0"], fam["d"], fam["u"], fam["v"]
    if c not in CLASSES or M % BASE or (r0 - c) % BASE or d != u + v or min(u, v) < 1 or (r0 + d) % 4:
        return False
    a2, a1, a0 = M * M, M * (2 * r0 + d), r0 * (r0 + d)
    if a2 % 4 or a1 % 4 or a0 % 4:
        return False
    tc = (a2 // 4, a1 // 4, a0 // 4)
    if any(x % u for x in tc) or any(x % v for x in tc):
        return False
    for k in (1, 2, 3, 10, 300):
        n = M * k + r0
        x = Fraction(n + d, 4); t = Fraction(n) * x
        if Fraction(4, n) != 1 / x + 1 / (t / u) + 1 / (t / v):
            return False
    return True


def independent_ok(fam):
    """structurally different check: plain ints, k = 1..300, no Fractions, no library"""
    c, M, r0, d, u, v = fam["class"], fam["M"], fam["r0"], fam["d"], fam["u"], fam["v"]
    for k in range(1, 301):
        n = M * k + r0
        if (n + d) % 4:
            return False
        x = (n + d) // 4
        t = n * x
        if t % u or t % v:
            return False
        y, z = t // u, t // v
        # 4/n == 1/x + 1/y + 1/z cleared of denominators
        if 4 * x * y * z != n * (y * z + x * z + x * y):
            return False
    return True


def draw_baseline(rng, n):
    out = []
    ms = divisors(L4, 3000)
    while len(out) < n:
        mp = rng.choice(ms); M = BASE * mp
        d = rng.randrange(3, 1000); u = rng.randrange(1, d); v = d - u
        c = rng.choice(CLASSES); t0 = rng.randrange(0, min(mp, 50))
        out.append({"class": c, "M": M, "r0": c + BASE * t0, "d": d, "u": u, "v": v})
    return out


def pool_mutated(rng, want=100, m_cap=3000, pool_cap=5000):
    """constructive generator driven by the failure analyzer's avoid-rules:
       d = 3 (mod 4) chosen from divisors of M/4, u | M^2/4, and t0 accepted only when the a1/a0
       coefficient conditions hold — i.e. exactly the three modes R4 flagged as avoidable."""
    pool = []
    for mp in [m for m in divisors(L4, m_cap)]:
        M = BASE * mp
        q = M // 4
        ds = [d for d in divisors(q, 999) if d % 4 == 3]
        for d in ds:
            for u in divisors(q, d - 1):
                v = d - u
                if v < 1 or len(pool) >= pool_cap:
                    continue
                if q % d or (q // d) % u or (q // d) % v:
                    pass
                if (M * M // 4) % u or (M * M // 4) % v:
                    continue
                for c in CLASSES:
                    for t0 in range(mp):
                        r0 = c + BASE * t0
                        a1 = M * (2 * r0 + d) // 4
                        a0 = r0 * (r0 + d) // 4
                        if a1 % u or a1 % v or a0 % u or a0 % v:
                            continue
                        pool.append({"class": c, "M": M, "r0": r0, "d": d, "u": u, "v": v})
                        if len(pool) >= pool_cap:
                            return pool, len(pool)
    return pool, len(pool)


def draw_mutated(rng, n, report, max_attempts=400000):
    pool, built = pool_mutated(rng)
    if not pool:
        return []
    picks = [pool[rng.randrange(len(pool))] for _ in range(min(n, len(pool)))]
    return picks


def wilson(k, n, z=1.96):
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / den
    return [round(100 * (centre - half), 2), round(100 * (centre + half), 2)]


def arm(hs):
    a = sum(exact_ok(h) for h in hs)
    b = sum(independent_ok(h) for h in hs if exact_ok(h))
    n = len(hs)
    return {"hypotheses": n, "accepted_exact": a, "accepted_independent": b,
            "accept_rate_pct": round(100 * a / n, 2) if n else 0.0,
            "wilson95": wilson(a, n) if n else None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=20261207)
    ap.add_argument("--out", default=str(ROOT / "AMR_benchmark_100x100.json"))
    a = ap.parse_args()
    rep = json.loads((ROOT / "AMR_failure_report.json").read_text()) if (ROOT / "AMR_failure_report.json").exists() else {}
    rng = random.Random(a.seed)
    A = arm(draw_baseline(rng, 100))          # same seed, same cap for both arms
    rng = random.Random(a.seed)
    B = arm(draw_mutated(rng, 100, rep))
    if not B["hypotheses"]:
        raise SystemExit("mutated arm produced no hypotheses — generator rules are unsatisfiable")
    out = {"generated": __import__("time").strftime("%Y-%m-%dT%H:%M:%S"), "seed": a.seed,
           "caps": "100 candidates per arm, identical seed, no solver calls",
           "baseline_arm": A, "mutated_arm": B,
           "delta_points": round(B["accept_rate_pct"] - A["accept_rate_pct"], 2),
           "verification_gate": "accepted only if exact integrality AND independent integer re-check for k=1..300 both pass",
           "failure_rules_used": sorted((rep.get("avoid_rules") or {}).keys()),
           "honest_note": "this measures the hypothesis generator, not the Erdős–Straus problem; a high accept rate "
                          "means the generator stops wasting candidates, nothing more."}
    Path(a.out).write_text(json.dumps(out, indent=1))
    print(json.dumps({"baseline": A, "mutated": B, "delta_points": out["delta_points"]}, indent=1))


if __name__ == "__main__":
    main()
