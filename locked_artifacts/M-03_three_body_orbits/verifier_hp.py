#!/usr/bin/env python3
"""M-03 verifier v3 — high-precision (mpmath, arbitrary precision) certificate.

The double-precision instrument (v1 at rtol 1e-13, v2 at rtol 1e-14) bottoms out at ~1e-12 .. 1e-11 of its own
integration error for these orbits, which is the same size as the 1e-12 gate. v3 integrates the SAME initial
condition in 30-digit arithmetic, so the measured closure is the genuine distance of the double-precision IC from
periodicity and the instrument error is ~1e-28. The gate stays < 1e-12 for closure, energy and angular momentum.

Usage: python3 verifier_hp.py --ic ic.json [--dps 30] [--out receipt.json]
Exit 0 = CERTIFIED, 1 = FAILED, 2 = harness error.
"""
import argparse, hashlib, json, sys, time
from pathlib import Path

import mpmath as mp

VERIFIER_VERSION = "m03-3.0.0"


def f(t, y):
    # y[0:6] = positions, y[6:12] = velocities, masses and G = 1
    out = list(y[6:12])
    for i in range(3):
        ax = mp.mpf(0); ay = mp.mpf(0)
        for j in range(3):
            if i == j:
                continue
            dx = y[2 * j] - y[2 * i]; dy = y[2 * j + 1] - y[2 * i + 1]
            r = mp.sqrt(dx * dx + dy * dy)
            r3 = r * r * r
            ax += dx / r3; ay += dy / r3
        out.append(ax); out.append(ay)
    return out


def energy(y):
    ke = sum(0.5 * (y[6 + 2 * i] ** 2 + y[7 + 2 * i] ** 2) for i in range(3))
    pe = mp.mpf(0)
    for i in range(3):
        for j in range(i + 1, 3):
            dx = y[2 * j] - y[2 * i]; dy = y[2 * j + 1] - y[2 * i + 1]
            pe -= 1 / mp.sqrt(dx * dx + dy * dy)
    return ke + pe


def angular(y):
    return sum(y[2 * i] * y[7 + 2 * i] - y[2 * i + 1] * y[6 + 2 * i] for i in range(3))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ic", required=True)
    ap.add_argument("--dps", type=int, default=30)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    mp.mp.dps = a.dps
    ic = json.loads(Path(a.ic).read_text())
    y0 = [mp.mpf(str(v)) for row in ic["x"] for v in row] + [mp.mpf(str(v)) for row in ic["v"] for v in row]
    T = mp.mpf(str(ic["T"]))
    t0 = time.time()
    sol = mp.odefun(f, 0, y0, tol=mp.mpf(10) ** (-(a.dps - 5)))
    yT = sol(T)
    closure = max(abs(yT[i] - y0[i]) for i in range(12))
    dE = abs(energy(yT) - energy(y0)); dL = abs(angular(yT) - angular(y0))
    gate = mp.mpf("1e-12")
    ok = closure < gate and dE < gate and dL < gate
    res = {"name": ic.get("name"), "verdict": "CERTIFIED" if ok else "FAILED", "gate": "1e-12",
           "verifier_version": VERIFIER_VERSION, "dps": a.dps, "T": ic["T"],
           "closure": float(closure), "energy_drift": float(dE), "angular_momentum_drift": float(dL),
           "seconds": round(time.time() - t0, 2),
           "raw_return_sha256": hashlib.sha256(str([closure, dE, dL]).encode()).hexdigest(),
           "source_file_line": "%s:1" % a.ic}
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
