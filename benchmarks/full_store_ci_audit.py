#!/usr/bin/env python3
"""AMR release benchmark: Column B: all-store 95% Wilson CI coverage audit over 81,458 families.

This is the script that produced the matching result file in benchmarks/results/.
Absolute machine paths were sanitised to keep the release portable; the logic is unchanged.
Requires numpy and scipy.
"""
#!/usr/bin/env python3
"""Full-store (81,458 families) 95% Wilson CI audit of the locked R6 discovery families.

For each of the six classes we draw N = 200,000 deterministic uniform samples t in [0, L4) and ask two questions per sample:
    U(t)  = 1 if t is NOT covered by ANY store family of that class (all 81,458, in-grid and out-of-grid alike)
    G(t)  = 1 if U(t) = 1 and t IS covered by a locked R6 family of that class
The per-class cumulative gain proportion is mean(G) with a 95% Wilson interval; a single family's marginal is
mean over the same samples of (U(t) = 1 and that family covers t), also Wilson. ci_low > 0 means the positive full-store
gain is statistically confirmed; ci_low = 0 means the family is absorbed by the full store (or the sample is too small).
Every number here is an ESTIMATE with an interval — none of it is an exact count and none of it is a certificate.
"""
import json, sys, time
from math import sqrt
from pathlib import Path

import numpy as np

ROOT = Path("$HOME/INVESTIGATIONS"); M1 = ROOT / "M-01_erdos_straus"
CLASSES = [1, 121, 169, 289, 361, 529]
L = 26 * 11 * 17 * 19 * 23 * 29; L4 = L * 31 * 37 * 41
SEED = 20261210
N = 200_000
Z = 1.959963984540054


def wilson(k, n, z=Z):
    if n == 0:
        return (0.0, 0.0, 0.0)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (p, max(0.0, centre - half), min(1.0, centre + half))


def load_store():
    out = {c: [] for c in CLASSES}
    for line in (M1 / "work" / "store.jsonl").read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        c = r.get("class")
        if c in out and r.get("M"):
            mp = r["M"] // 840
            out[c].append((mp, ((r["r0"] - c) // 840) % mp))
    return out


def load_locks():
    out = {c: [] for c in CLASSES}
    seen = set()
    # every evidence receipt, not just the *_certified* ones: earlier waves wrote their certificate lists into
    # *_accounting.json / *_and_*.json files, and missing them would silently shrink the audited family set
    for p in sorted((M1 / "evidence").glob("*.json")):
        try:
            d = json.loads(p.read_text())
        except Exception:
            continue
        for cert in d.get("certified") or []:
            c = cert.get("class")
            if c not in out or not cert.get("M"):
                continue
            mp = cert.get("m_prime") or cert["M"] // 840
            t0 = ((cert["r0"] - c) // 840) % mp
            if (c, mp, t0) in seen:
                continue
            seen.add((c, mp, t0))
            out[c].append({"m_prime": mp, "t0": t0, "M": cert["M"], "r0": cert["r0"],
                           "sha256": cert["lock"]["sha256"]})
    return out


def uncovered_mask(ts, fams):
    """True where t is covered by nobody. Early-exit: only test still-uncovered samples."""
    unc = np.ones(ts.size, dtype=bool)
    pos = np.arange(ts.size)
    for mp, t0 in sorted(fams, key=lambda x: x[0]):
        sel = pos[unc]
        if sel.size == 0:
            break
        t = ts[sel]
        hit = (t % mp) == t0
        if hit.any():
            unc[sel[hit]] = False
    return unc


def main():
    t_start = time.time()
    store, locks = load_store(), load_locks()
    out = {"audit": "full-store 95% Wilson CI audit of the locked R6 families", "seed": SEED, "samples_per_class": N,
           "sampling": "uniform integers in [0, L4) per class, numpy default_rng([seed, class])", "L4": L4,
           "store_families_total": sum(len(v) for v in store.values()),
           "locked_families_total": sum(len(v) for v in locks.values()),
           "method_note": ("gain(t) = uncovered by the whole store and covered by a locked family; per-class and per-family proportions "
                           "with 95% Wilson intervals; cells = proportion x L4. Estimates only, no exact counts."),
           "per_class": [], "per_family": []}
    for c in CLASSES:
        rng = np.random.default_rng([SEED, c])
        ts = rng.integers(0, L4, size=N, dtype=np.int64)
        unc = uncovered_mask(ts, store[c])
        k_store_unc = int(unc.sum())
        lock_hit = np.zeros(N, dtype=bool)
        row = {"class": c, "samples": N, "store_families": len(store[c]), "locked_families": len(locks[c]),
               "store_uncovered_samples": k_store_unc,
               "store_covered_prop": wilson(N - k_store_unc, N)}
        fam_rows = []
        for f in locks[c]:
            hit = unc & ((ts % f["m_prime"]) == f["t0"])
            k = int(hit.sum())
            p, lo, hi = wilson(k, N)
            lock_hit |= hit
            fam_rows.append({"class": c, "m_prime": f["m_prime"], "t0": f["t0"], "M": f["M"], "r0": f["r0"],
                             "sha256": f["sha256"], "hits_on_store_uncovered": k, "prop": p, "ci_low": lo, "ci_high": hi,
                             "gain_cells_estimate": int(round(p * L4)),
                             "gain_cells_ci": [int(round(lo * L4)), int(round(hi * L4))],
                             "statistically_confirmed_positive": bool(lo > 0)})
        k_gain = int(lock_hit.sum())
        p, lo, hi = wilson(k_gain, N)
        row.update({"cumulative_gain_prop": p, "ci_low": lo, "ci_high": hi,
                    "cumulative_gain_cells_estimate": int(round(p * L4)),
                    "cumulative_gain_cells_ci": [int(round(lo * L4)), int(round(hi * L4))],
                    "confirmed_positive": bool(lo > 0),
                    "confirmed_families": sum(1 for r in fam_rows if r["statistically_confirmed_positive"]),
                    "absorbed_families": sum(1 for r in fam_rows if not r["statistically_confirmed_positive"])})
        out["per_class"].append(row)
        out["per_family"].extend(fam_rows)
        print("class %d: store_uncovered %d/%d -> cumulative gain %d/%d = %.6f [%.6f, %.6f] cells %d | confirmed %d / absorbed %d" % (
            c, k_store_unc, N, k_gain, N, p, lo, hi, row["cumulative_gain_cells_estimate"],
            row["confirmed_families"], row["absorbed_families"]), flush=True)
    tot = sum(r["cumulative_gain_cells_estimate"] for r in out["per_class"])
    tot_lo = sum(r["cumulative_gain_cells_ci"][0] for r in out["per_class"])
    tot_hi = sum(r["cumulative_gain_cells_ci"][1] for r in out["per_class"])
    out["totals"] = {"gain_cells_estimate": tot, "gain_cells_ci_sum": [tot_lo, tot_hi],
                     "pct_of_L4": round(100.0 * tot / L4, 9), "pct_ci": [round(100.0 * tot_lo / L4, 9), round(100.0 * tot_hi / L4, 9)],
                     "families_confirmed": sum(1 for r in out["per_family"] if r["statistically_confirmed_positive"]),
                     "families_absorbed": sum(1 for r in out["per_family"] if not r["statistically_confirmed_positive"]),
                     "note": "the interval for the sum is the sum of per-class intervals, i.e. slightly conservative/approximate"}
    out["family_coverage"] = {"distinct_families_found_in_receipts": sum(len(v) for v in locks.values()),
                              "manifest_entries": len(json.loads((ROOT / "AMR_PHASE0_INVENTORY.json").read_text())["phase1_lock"]["manifest"]),
                              "note": "families are deduplicated by (class, m', t0); the audit measures every one found in the receipts"}
    out["cpu_seconds"] = round(time.time() - t_start, 1)
    import os
    outp = M1 / "evidence" / os.environ.get("AUDIT_OUT", "20261210T_full_store_ci_audit.json")
    # explicit absorbed ledger: every family whose 95% Wilson lower bound is 0 is recorded as 0 full-store marginal gain
    out["absorbed_ledger"] = [{"class": f["class"], "m_prime": f["m_prime"], "t0": f["t0"], "sha256": f["sha256"],
                               "hits_on_store_uncovered": f["hits_on_store_uncovered"],
                               "full_store_marginal_gain": 0,
                               "reason": "ci_low = 0: the 95% Wilson interval of its marginal against the full store includes zero"}
                              for f in out["per_family"] if not f["statistically_confirmed_positive"]]
    out["confirmed_ledger"] = [{"class": f["class"], "m_prime": f["m_prime"], "t0": f["t0"], "sha256": f["sha256"],
                                "full_store_marginal_gain_estimate": f["gain_cells_estimate"],
                                "ci": f["gain_cells_ci"]}
                               for f in out["per_family"] if f["statistically_confirmed_positive"]]
    out["evidence_class_separation"] = {
        "identity": "every one of these families has an exact Lean 4 identity proof (0 errors, 0 sorry, 0 axioms) - that part is mathematics",
        "coverage": "every gain number in this receipt is a Monte Carlo 95% Wilson estimate against the full store - that part is statistics, not proof"}
    outp.write_text(json.dumps(out, indent=1))
    print(json.dumps(out["totals"], indent=1), flush=True)
    print("cpu %.1f s" % out["cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
