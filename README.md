# Evidence-Locked Autonomous Mathematical Discovery (AMR release 401)

[![verify](https://github.com/gurpreetsingh5523-source/amr-formal-discovery-401/actions/workflows/verify.yml/badge.svg)](https://github.com/gurpreetsingh5523-source/amr-formal-discovery-401/actions/workflows/verify.yml)
![Lean](https://img.shields.io/badge/Lean-4.36.0-blue)
![certificates](https://img.shields.io/badge/Lean%20certificates-355%2F355%20pass-brightgreen)
![locked](https://img.shields.io/badge/SHA--256%20locked-401%2F401-brightgreen)
![sorry](https://img.shields.io/badge/sorry%20%2F%20axioms-0-brightgreen)
[![Dataset](https://img.shields.io/badge/%F0%9F%A4%97%20dataset-amr--formal--discovery--401-yellow)](https://huggingface.co/datasets/Nam-toon-studio/amr-formal-discovery-401)
[![License](https://img.shields.io/badge/license-Apache--2.0%20%2B%20CC--BY--4.0-lightgrey)](LICENSE)

This repository is a provenance-locked research release. Every quantitative claim below is backed by a file in this
tree whose SHA-256 digest is pinned in `manifests/AMR_PHASE0_INVENTORY.json`, and every formal claim is a standalone
Lean 4.36.0 proof that compiles with the core library only: no Mathlib, no `sorry`, no custom axioms.

Author: **Gurpreet Singh Dhillon** (NamToonStudio). The release was produced by an autonomous research loop that was required to record negative and inconclusive
results with the same discipline as positive ones. It contains 401 locked artifacts (355 standalone Lean 4.36.0 files:
354 Erdos-Straus polynomial-family certificates plus 1 Schur `S(5) >= 160` witness file), a dual-scope coverage ledger
for the Erdos-Straus conjecture, DRAT-verified `S(4) <= 44` unsatisfiability, and eleven equal-mass three-body
periodic orbits verified numerically at 30-digit working precision to closure `<= 4.61e-13`.

## Verification status of this exact tree

```
[1/3] SHA-256 integrity of the locked manifest   artifacts 401, PASS 401, FAIL 0
[2/3] Lean kernel compile of every certificate   compiled 355 (354 Erdos-Straus family + 1 Schur S(5)>=160 witness), PASS 355, FAIL 0
[3/3] Sorry / axiom audit                        scanned 355, clean 355, flagged 0
wall clock 82 s -> RESULT: PASS
```

Reproduce it with `bash scripts/verify_all_401.sh` (see below). The full log of that run is in `verify_run.log`.

## Headline results

| Area | Statement | Evidence class | Path |
|---|---|---|---|
| Erdos-Straus families | 354 standalone Lean 4.36.0 polynomial-family certificates (349 wave-gain + 5 early R6 single-family), 0 errors, 0 sorry, 0 axioms | exact kernel proof | `lean/AMR_Certificates/` |
| Locked artifact set | 401 artifacts (355 Lean files: 354 ES + 1 Schur witness), 401 distinct SHA-256 digests, 0 mismatches | integrity check | `manifests/AMR_PHASE0_INVENTORY.json` |
| Coverage, in-grid (Column A) | 13,336,154,490,768 of 6*L4 = 17,385,729,344,412 cells (76.7075% exact), valid only for base-store moduli dividing `L4 = 2,897,621,557,402` | exact, scoped | `locked_artifacts/M-01_erdos_straus/evidence/20261207T214246_final_6class_L4_exact.json` |
| Coverage, all-store (Column B) | 450,754,009,470 cells = 2.5927% of `6*L4`, stratified 95% CI [2.5643%, 2.6210%] (conservative union bound [2.5303%, 2.6569%]; 15.5560% of 1*L4) | Monte Carlo estimate | `benchmarks/results/full_store_ci_audit_v3.json` |
| Family ledger | 299 statistically confirmed + 53 absorbed, 352 receipt-audited families | estimate with explicit zeros | same receipt |
| Schur `S(4) <= 44` | no 4-colouring of `1..45` is Schur-free; DRAT proof accepted by `drat-trim` (exit 0) | exact unsat proof | locked receipt in the manifest |
| Schur `S(5) >= 160` | 5-colouring witness of `1..160` (`M02_Schur_max.lean`), 6400 triples audited, kernel-checked in Lean 4.36.0; upper bound `S(5) <= 160` cites Heule (2018) | exact lower-bound kernel proof | `lean/AMR_Certificates/M02_Schur_max.lean` |
| Three-body orbits | 11 distinct equal-mass planar periodic orbits verified numerically at dps 30 to closure 7.67e-16 ... 4.61e-13 (not interval-arithmetic existence proofs) | 30-digit numerical verification | locked receipts in the manifest |
| Benchmarks | R5 hypothesis acceptance 0/100 -> 100/100; R6 key-first arm 9 verified distinct moduli vs 7 verified | controlled comparison | `benchmarks/results/` |

The two coverage columns are never mixed. Column A is exact but only inside the accepted in-grid family set;
Column B is a Monte Carlo estimate over all 81,458 store families with `N = 200,000` samples per class and seed
`20261210`. An append-only scope amendment labels every historical in-grid figure, and no earlier number was
retracted or rewritten.

## What this release does not claim

- No claim about the Erdos-Straus conjecture as a global statement. Coverage percentages are coverage of a specific
  finite grid, or statistical estimates over a specific finite store of 81,458 families.
- No claim that the certified families are new to the literature. They are absent from this project's own store;
  no literature review is part of this release.
- No unequal-mass three-body orbit is certified. Eight formulations were measured, all are recorded as
  inconclusive, and zero initial-condition files were written.
- No artifact depends on a language model for its validity. Every artifact is the output of deterministic local
  computation, and the full verification needs only Python 3 and the pinned Lean toolchain.

## One-command verification

```bash
git clone https://github.com/gurpreetsingh5523-source/amr-formal-discovery-401.git
cd amr-formal-discovery-401
bash scripts/verify_all_401.sh          # exit code 0 means every step passed
```

The script performs three steps and stops at the first failure:

1. Recomputes the SHA-256 digest of all 401 locked artifacts under `locked_artifacts/` and compares them with the manifest.
2. Compiles every certificate under `lean/AMR_Certificates/` with a standalone Lean 4.36.0 binary.
3. Re-reads each certificate with comments stripped and fails if any `sorry` or `axiom` token appears.

Set `LEAN_BIN` if the toolchain is not on `PATH`. The pinned toolchain is `leanprover/lean4:v4.36.0`
(`lean/lean-toolchain`); `lean/lakefile.lean` builds the whole certificate library with zero dependencies.

## Dataset

The certificates, the dual-scope ledger, the scheduler trace and the full 81,458-family base store are also published
as a Hugging Face dataset with a viewer for each file:
[Nam-toon-studio/amr-formal-discovery-401](https://huggingface.co/datasets/Nam-toon-studio/amr-formal-discovery-401).

## Layout

```
lean/lean-toolchain                       pinned toolchain, leanprover/lean4:v4.36.0
lean/lakefile.lean                        Mathlib-free Lake package, zero external dependencies
lean/AMR_Certificates/                    355 standalone Lean 4.36.0 certificates
lean/auxiliary/                           5 shared or probe files, kept for completeness, not part of the certified set
locked_artifacts/                         byte-identical copies of all 401 locked artifacts, paths preserved
manifests/AMR_PHASE0_INVENTORY.json       401 entries with SHA-256, byte count and lock mode
manifests/AMR_hypothesis_registry.jsonl   append-only hypothesis registry
manifests/AMR_r4_scheduler_trace.jsonl    autonomous scheduler trace, one record per cycle
benchmarks/r5_mutation_benchmark.py       R5 failure-informed hypothesis benchmark
benchmarks/r6_keyfirst_benchmark.py       R6 key-first discovery benchmark
benchmarks/full_store_ci_audit.py         Column B all-store 95% Wilson CI audit
benchmarks/results/                       the receipts those scripts produced
diagnostics_m03/                          the eight measured three-body formulations and the multiplier annex
paper/main.tex, paper/references.bib      the accompanying preprint
scripts/verify_all_401.sh                 one-command verification
.github/workflows/verify.yml              CI that runs the same verification
```

## The single open frontier item

`H-2026-1208-M01-NEW-PRIME` remains open: whether a modulus carrying a prime outside
`{2, 11, 13, 17, 19, 23, 29, 31, 37, 41}` is a productive route to new coverage, which would require an
extended-grid evaluator. Two partial attempts are on record as inconclusive: primes 47 and 53 each returned
0 positive families out of 360 unique keys. The question is genuinely unanswered, so it is documented as open
rather than closed on absent evidence.

## Diagnostics worth reading

`diagnostics_m03/20261210T_newton_multiplier_annex.json` records the decisive negative result of the three-body
work. The constrained stationary system is full rank (387/387 at N = 32, 771/771 at N = 64) and well conditioned
(1.4e4 ... 9.1e4), and Newton reaches residual 1.2e-12 ... 8.9e-12, yet the scale-constraint Lagrange multiplier is
non-zero (-2.586428e-03, -7.909765e-04, +4.399892e-04) while both symmetry multipliers are zero to about 1e-13, and
doubling N leaves the exact shooting closure unchanged (0.2996 -> 0.3005 and 0.3496 -> 0.3429). These stationary
points are therefore off-shell branches of the constrained functional, not orbits. Six green numerical diagnostics
certify nothing on their own; only shooting closure under the locked verifier does.

## Licence and citation

Code is Apache-2.0; Lean certificates and datasets are CC-BY-4.0. See `LICENSE` and `CITATION.cff`.
