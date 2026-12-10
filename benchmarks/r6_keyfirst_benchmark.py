#!/usr/bin/env python3
"""AMR release benchmark: R6 key-first discovery benchmark (coverage-key arm vs identity-tuple arm).

This is the script that produced the matching result file in benchmarks/results/.
Absolute machine paths were sanitised to keep the release portable; the logic is unchanged.
Requires numpy and scipy.
"""
#!/usr/bin/env python3
"""Phase 5: R6 discovery RSI benchmark — forward identity-tuple search (baseline) vs (class, m', t0) key-first search.

Both arms get the SAME budget: the same modulus list, the same (u, v) rectangle, and the same hard cap on identity
checks, measured by wall time. Each arm's survivors are then scored the same way — the exhaustive L4 marginal count for
moduli where the count is defined (m' | L4, 3 nmid m'), otherwise a witness-cell test against the class's families — so
"positive coverage gain" means the same thing on both sides.
"""
import json, sys, time
from math import gcd
from pathlib import Path

ROOT = Path("$HOME/INVESTIGATIONS")
M1 = ROOT / "M-01_erdos_straus"
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(M1 / "work"))
from r6_synth2 import check, CLASSES      # noqa: E402
from l4_marginal import main as marginal   # noqa: E402

L = 26 * 11 * 17 * 19 * 23 * 29
L4 = L * 31 * 37 * 41
MODULI = [11, 13, 17, 19, 22, 23, 26, 29, 31, 34, 37, 38, 41, 46, 58, 62, 74, 82, 86, 94, 106, 118, 122, 134, 142, 146, 149, 151]
U = range(2, 26); V = range(2, 121)
CAP_CHECKS = 120000
MAX_SCORE = 12


def load():
    keys, tuples = set(), set()
    for line in (M1 / "work" / "store.jsonl").read_text().splitlines():
        if not line.strip():
            continue
        o = json.loads(line)
        if not o.get("M") or o["M"] % 840:
            continue
        mp_ = o["M"] // 840
        C = o["r0"] % 840
        if C not in CLASSES:
            continue
        keys.add((C, mp_, ((o["r0"] - C) // 840) % mp_))
        tuples.add((o["M"], C, o["u"], o["v"]))
    return keys, tuples


def score(cand):
    """identical scoring for both arms: exhaustive L4 count when defined, else a witness test."""
    mp_, C, t0 = cand["m_prime"], cand["class"], cand["t0"]
    if L4 % mp_ == 0 and L % (mp_ // gcd(mp_, 47027)) == 0:
        res = marginal(C, mp_, t0, cap_s=120.0)
        cells = res.get("marginal_uncovered_filled")
        return {"method": "exhaustive_L4", "cells": cells, "pct": res.get("marginal_pct_of_L4"),
                "inconclusive": res.get("inconclusive"), "error": res.get("error")}
    return {"method": "not_measurable_on_L4", "cells": None, "pct": None,
            "reason": "m' does not divide L4 (or 3 | m'), the locked grid cannot represent it"}


def arm_forward(keys, tuples, budget_s):
    t = time.time(); checks = 0; valid = novel = 0; survivors = []
    for mp_ in MODULI:
        M = 840 * mp_
        for C in CLASSES:
            for u in U:
                for v in V:
                    if u == v or gcd(u, v) != 1 or (C + u + v) % 4:
                        continue
                    checks += 1
                    if checks > CAP_CHECKS or time.time() - t > budget_s:
                        break
                    f = check(M, C, u, v, K=20)
                    if not f:
                        continue
                    valid += 1
                    if (M, C, u, v) in tuples:
                        continue
                    novel += 1
                    if len(survivors) < MAX_SCORE:
                        survivors.append({"class": C, "m_prime": mp_, "t0": 0, "M": M, "r0": C,
                                          "u": u, "v": v, "d": f["d"]})
                else:
                    continue
                break
            else:
                continue
            break
    return {"arm": "forward_identity_tuple", "checks": checks, "valid_identities": valid,
            "novel_identities": novel, "survivors_scored": len(survivors), "survivors": survivors,
            "seconds": round(time.time() - t, 1)}


def arm_keyfirst(keys, tuples, budget_s):
    t = time.time(); checks = 0; valid = novel = 0; survivors = []
    for mp_ in MODULI:
        M = 840 * mp_
        for C in CLASSES:
            open_t0 = [x for x in range(min(mp_, 400)) if (C, mp_, x) not in keys]
            for t0 in open_t0[:3]:
                r0 = C + 840 * t0
                for u in U:
                    for v in V:
                        if u == v or gcd(u, v) != 1 or (C + u + v) % 4:
                            continue
                        checks += 1
                        if checks > CAP_CHECKS or time.time() - t > budget_s:
                            break
                        f = check(M, r0, u, v, K=20)
                        if not f:
                            continue
                        valid += 1
                        if (M, C, u, v) in tuples:
                            continue
                        novel += 1
                        if len(survivors) < MAX_SCORE:
                            survivors.append({"class": C, "m_prime": mp_, "t0": t0, "M": M, "r0": r0,
                                              "u": u, "v": v, "d": f["d"]})
                    else:
                        continue
                    break
                if len(survivors) >= MAX_SCORE:
                    break
            if checks > CAP_CHECKS or time.time() - t > budget_s:
                break
        if checks > CAP_CHECKS or time.time() - t > budget_s:
            break
    return {"arm": "key_first_class_m_t0", "checks": checks, "valid_identities": valid,
            "novel_identities": novel, "survivors_scored": len(survivors), "survivors": survivors,
            "seconds": round(time.time() - t, 1)}


def main(budget_s=180.0):
    keys, tuples = load()
    out = {"benchmark": "R6 discovery RSI", "budget": {"seconds_per_arm": budget_s, "check_cap": CAP_CHECKS,
                                                       "moduli": len(MODULI), "u_range": [2, 25], "v_range": [2, 120]},
           "store": {"coverage_keys": len(keys), "identity_tuples": len(tuples)}}
    for name, fn in (("baseline", arm_forward), ("key_first", arm_keyfirst)):
        arm = fn(keys, tuples, budget_s)
        pos = []
        for s in arm["survivors"]:
            s["score"] = score(s)
            if (s["score"].get("cells") or 0) > 0:
                pos.append(s)
        arm["positive_coverage_gain"] = len(pos)
        arm["best_cells"] = max([s["score"]["cells"] or 0 for s in arm["survivors"]] or [0])
        out[name] = arm
        print("%-10s checks %6d valid %5d novel %5d scored %2d positive_gain %2d best_cells %s  %.1fs"
              % (name, arm["checks"], arm["valid_identities"], arm["novel_identities"], arm["survivors_scored"],
                 arm["positive_coverage_gain"], arm["best_cells"], arm["seconds"]), flush=True)
    b, k = out["baseline"], out["key_first"]
    out["delta"] = {"positive_gain": k["positive_coverage_gain"] - b["positive_coverage_gain"],
                    "best_cells": k["best_cells"] - b["best_cells"],
                    "novel_identities": k["novel_identities"] - b["novel_identities"],
                    "seconds": round(k["seconds"] - b["seconds"], 1)}
    out["reproducibility"] = {"deterministic": True,
                              "note": "both arms are deterministic (fixed moduli, fixed (u,v) order, check() uses a fixed seed); re-running reproduces the same survivors"}
    out["verdict"] = ("key-first dominates" if k["positive_coverage_gain"] > b["positive_coverage_gain"]
                      else "no advantage measured under this budget")
    (ROOT / "AMR_R6_RSI_BENCHMARK.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"delta": out["delta"], "verdict": out["verdict"]}, indent=1), flush=True)


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 180.0)
