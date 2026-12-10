#!/usr/bin/env python3
"""Deterministic verifier for parametric Erdős–Straus identities.

A candidate family is a claim:  for n = m*k + r and k >= k_min,
    1/x(k) + 1/y(k) + 1/z(k) = 4/n.
The verifier decides it THREE ways, in this order, and reports all three:
  1. exact symbolic identity  — SymPy simplifies 1/x + 1/y + 1/z - 4/(m*k+r) to 0;
  2. integrality and positivity — for every k in [k_min, k_min+k_check) x, y, z are positive integers
     and the sum equals 4/n exactly as a fraction;
  3. counterexample search — if the identity is false, the SMALLEST k that breaks it is reported.

Verdict rules (pre-registered in case.json, not moved afterwards):
  SURVIVED     symbolic 0 AND all sampled k integral, positive, exact
  FALSIFIED    either the symbolics differ or a concrete k breaks it (artifact = that k)
  INCONCLUSIVE no candidate family supplied, or SymPy is unavailable so no proof exists

Output: exactly one JSON line on stdout (the runner records it with a sha256 of this file).
"""
import json, sys
from fractions import Fraction
from pathlib import Path

# --- interpreter / engine guard (added 2026-12-06) -----------------------------------------------
# These scripts must never run under an interpreter that lacks sympy/z3: the fallbacks used to fail in a
# way that looked like a mathematical verdict (M-01 printed FALSIFIED for 128 valid families because the
# fractions-only path raised inside a bare except). Fail loudly at import time instead.
import os as _os, sys as _sys

_VENV_PY = _os.path.expanduser("~/.hermes/venvs/investigations/bin/python")
_REQUIRED_MODULES = ['sympy']
_missing = []
for _mod in _REQUIRED_MODULES:
    try:
        __import__(_mod)
    except ImportError:
        _missing.append(_mod)
if _missing:
    raise RuntimeError(
        "%s needs %s, which %s does not provide. Run it with %s — never with system python."
        % (_os.path.basename(__file__), _missing, _sys.executable, _VENV_PY))
if "investigations" not in _sys.executable:
    _sys.stderr.write("[warning] %s: running under %s (engine modules present, but the pinned interpreter is %s)\n"
                      % (_os.path.basename(__file__), _sys.executable, _VENV_PY))
# ------------------------------------------------------------------------------------------------


try:
    import sympy as sp
    ENGINE = f"sympy {sp.__version__}"
except Exception:
    sp = None
    ENGINE = "fractions-only (no sympy)"


def one(cand: dict, kmax: int) -> dict:
    m, r = int(cand["m"]), int(cand["r"])
    xs, ys, zs = cand.get("x"), cand.get("y"), cand.get("z")
    out = {"candidate": cand.get("id", "?"), "m": m, "r": r, "engine": ENGINE,
           "family": {"x": xs, "y": ys, "z": zs}, "symbolic_ok": None, "k_min": int(cand.get("k_min", 1))}
    if not (xs and ys and zs):
        return {**out, "verdict": "INCONCLUSIVE", "measured": 0, "threshold": 1,
                "detail": "no candidate family supplied yet — nothing exists to falsify"}
    k = sp.Symbol("k") if sp else None
    n = m * k + r if sp else None
    # ---- 1) exact symbolic identity ----
    if sp:
        try:
            e = sp.simplify(1 / sp.sympify(xs) + 1 / sp.sympify(ys) + 1 / sp.sympify(zs) - 4 / n)
            out["symbolic_ok"] = (e == 0)
            out["symbolic_residual"] = str(e)[:120]
        except Exception as ex:
            out["symbolic_ok"] = False
            out["symbolic_residual"] = f"error: {type(ex).__name__}: {str(ex)[:90]}"
    # ---- 2) integrality / positivity over sampled k, and 3) smallest counterexample ----
    kmin = int(cand.get("k_min", 1))
    bad, checked = None, 0
    for kv in range(kmin, kmin + kmax):
        try:
            x = sp.sympify(xs).subs(k, kv) if sp else None
            y = sp.sympify(ys).subs(k, kv) if sp else None
            z = sp.sympify(zs).subs(k, kv) if sp else None
            nv = m * kv + r
            if nv <= 0:
                bad = (kv, "n is not positive"); break
            xv, yv, zv = sp.Rational(x), sp.Rational(y), sp.Rational(z)
            if any(v.q != 1 for v in (xv, yv, zv)):
                bad = (kv, f"non-integer term x={xv} y={yv} z={zv}"); break
            if any(v.p <= 0 for v in (xv, yv, zv)):
                bad = (kv, "non-positive term"); break
            s = Fraction(xv.p, xv.q) ** -1 + Fraction(yv.p, yv.q) ** -1 + Fraction(zv.p, zv.q) ** -1
            if s != Fraction(4, nv):
                bad = (kv, f"sum {s} != 4/{nv}"); break
            checked += 1
        except Exception as ex:
            bad = (kv, f"{type(ex).__name__}: {str(ex)[:80]}"); break
    out["k_checked"] = checked
    if bad:
        return {**out, "verdict": "FALSIFIED", "measured": bad[0], "threshold": int(cand.get("k_min", 1)),
                "detail": f"counterexample at k={bad[0]}: {bad[1]}"}
    if out["symbolic_ok"] is True:
        return {**out, "verdict": "SURVIVED", "measured": checked, "threshold": kmax,
                "detail": f"symbolic residual 0 and {checked} consecutive k are positive integers with exact 4/n"}
    if out["symbolic_ok"] is False:
        return {**out, "verdict": "FALSIFIED", "measured": 0, "threshold": 1,
                "detail": f"symbolic residual {out.get('symbolic_residual', '')[:110]}"}
    return {**out, "verdict": "INCONCLUSIVE", "measured": checked, "threshold": kmax,
            "detail": "no symbolic engine: sampled k pass but there is no proof, only evidence"}


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("candidate")
    ap.add_argument("--kmax", type=int, default=200)
    a = ap.parse_args()
    cand = json.loads(Path(a.candidate).read_text(encoding="utf-8"))
    print(json.dumps(one(cand, a.kmax), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
