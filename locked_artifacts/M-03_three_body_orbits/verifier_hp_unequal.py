#!/usr/bin/env python3
"""M-03 verifier v4 — 30-digit certificate for THREE-BODY ORBITS WITH ARBITRARY MASSES.

Same gate and same instrument as verifier_hp.py (v3), extended so the masses are per-IC instead of all ones:
  closure = max_i |X_i(T) - X_i(0)| < 1e-12
  |E(T) - E(0)| < 1e-12 and |L(T) - L(0)| < 1e-12, with
  E = sum 1/2 m_i |v_i|^2 - sum_{i<j} m_i m_j / r_ij ,  L = sum m_i (x_i vy_i - y_i vx_i)
G = 1 throughout. v3 is left untouched and locked; this file is a separate instrument for the unequal-mass frontier.

Usage: python3 verifier_hp_unequal.py --ic ic.json [--dps 30] [--out receipt.json]
Exit 0 = CERTIFIED, 1 = FAILED, 2 = harness error.
"""
import argparse, hashlib, json, sys, time
from pathlib import Path

import mpmath as mp

VERIFIER_VERSION = "m03-4.0.0-unequal"


def make_f(m):
    def f(t, y):
        out = list(y[6:12])
        for i in range(3):
            ax = mp.mpf(0); ay = mp.mpf(0)
            for j in range(3):
                if i == j:
                    continue
                dx = y[2 * j] - y[2 * i]; dy = y[2 * j + 1] - y[2 * i + 1]
                r = mp.sqrt(dx * dx + dy * dy)
                r3 = r * r * r
                ax += m[j] * dx / r3; ay += m[j] * dy / r3
            out.append(ax); out.append(ay)
        return out
    return f


def energy(y, m):
    ke = sum(mp.mpf("0.5") * m[i] * (y[6 + 2 * i] ** 2 + y[7 + 2 * i] ** 2) for i in range(3))
    pe = mp.mpf(0)
    for i in range(3):
        for j in range(i + 1, 3):
            dx = y[2 * j] - y[2 * i]; dy = y[2 * j + 1] - y[2 * i + 1]
            pe -= m[i] * m[j] / mp.sqrt(dx * dx + dy * dy)
    return ke + pe


def angular(y, m):
    return sum(m[i] * (y[2 * i] * y[7 + 2 * i] - y[2 * i + 1] * y[6 + 2 * i]) for i in range(3))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ic", required=True)
    ap.add_argument("--dps", type=int, default=30)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    mp.mp.dps = a.dps
    ic = json.loads(Path(a.ic).read_text())
    m = [mp.mpf(str(x)) for x in ic.get("masses", [1, 1, 1])]
    if len(m) != 3:
        print(json.dumps({"error": "ic.masses must have 3 entries"})); sys.exit(2)
    y0 = [mp.mpf(str(v)) for row in ic["x"] for v in row] + [mp.mpf(str(v)) for row in ic["v"] for v in row]
    T = mp.mpf(str(ic["T"]))
    t0 = time.time()
    sol = mp.odefun(make_f(m), 0, y0, tol=mp.mpf(10) ** (-(a.dps - 5)))
    yT = sol(T)
    closure = max(abs(yT[i] - y0[i]) for i in range(12))
    dE = abs(energy(yT, m) - energy(y0, m)); dL = abs(angular(yT, m) - angular(y0, m))
    gate = mp.mpf("1e-12")
    ok = closure < gate and dE < gate and dL < gate
    res = {"name": ic.get("name"), "masses": [float(x) for x in m], "verdict": "CERTIFIED" if ok else "FAILED",
           "gate": "1e-12", "verifier": "verifier_hp_unequal.py", "verifier_version": VERIFIER_VERSION,
           "dps": a.dps, "T": ic["T"], "closure": float(closure), "energy_drift": float(dE),
           "angular_momentum_drift": float(dL), "seconds": round(time.time() - t0, 2),
           "raw_return_sha256": hashlib.sha256(str([closure, dE, dL]).encode()).hexdigest(),
           "source_file_line": "%s:1" % a.ic}
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
