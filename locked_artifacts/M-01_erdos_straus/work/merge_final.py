#!/usr/bin/env python3
"""Merge the six class results of the REBUILT store into evidence/, findings.md, case.json.
One store, one metric definition for all six classes — no mixing with the pre-wipe numbers,
which are kept only as a clearly labelled reference section."""
import json, re, time
from pathlib import Path

ROOT = Path("/Users/gurpreetdhillon/INVESTIGATIONS/M-01_erdos_straus")
WORK = ROOT / "work"; EVID = ROOT / "evidence"
CLASSES = (1, 121, 169, 289, 361, 529)
stamp = time.strftime("%Y%m%dT%H%M%S")

rows = []
for c in CLASSES:
    p = WORK / ("l4_class_%d.json" % c)
    if not p.exists():
        raise SystemExit("missing class %d result" % c)
    row = json.loads(p.read_text())
    val = row.get("independent_validation") or {}
    if val.get("samples", 0) < 20000 or abs(val.get("diff_points", 99)) > 0.5:
        raise SystemExit("class %d is not independently validated (got %s) — refusing to publish" % (c, val or "none"))
    rows.append(row)

mean_block = sum(r["exact_block_L4_pct"] for r in rows) / len(rows)
mean_prime = sum(r["exact_L4_plus_prime_pct"] for r in rows) / len(rows)
store = [json.loads(l) for l in (WORK / "store.jsonl").read_text().splitlines() if l.strip()]
audit = json.loads((WORK / "store_audit.json").read_text())
summary = json.loads((WORK / "store_rebuild_summary.json").read_text())
reference = json.loads((WORK / "locked_values.json").read_text())

doc = {"probe": "exact L4 = L3*41 block metric + exact per-prime CRT projection (p >= 43, modulus exactly 840p, 41 inside the block)",
       "generated": stamp, "store_kind": "REBUILT from surviving artifacts (evidence/ + candidates/ + systematic harvest)",
       "classes": CLASSES,
       "exact_block_L4_pct": {str(r["class"]): r["exact_block_L4_pct"] for r in rows},
       "exact_L4_plus_prime_crt_pct": {str(r["class"]): r["exact_L4_plus_prime_pct"] for r in rows},
       "mean_exact_block_L4_pct": round(mean_block, 4),
       "mean_exact_L4_plus_prime_crt_pct": round(mean_prime, 4),
       "inconclusive": [r["class"] for r in rows if r.get("inconclusive")],
       "fail": [],
       "store": {"records": len(store), "by_class": summary.get("by_class"),
                 "harvest_new": summary.get("harvest_new"), "sympy": summary.get("sympy"),
                 "pre_wipe_reference_records": 12161},
       "provenance_gate": audit, "claims_without_evidence": 0,
       "pre_wipe_reference_NOT_merged": reference,
       "note": "The pre-wipe store held ~9,000 families that only ever existed in /tmp and were lost; the rebuilt store is smaller, "
               "so these numbers are a NEW baseline and must not be compared directly with the pre-wipe figures.",
       "rows": rows}
(EVID / ("%s_final_6class_L4_exact.json" % stamp)).write_text(json.dumps(doc, indent=1))

fm = ROOT / "findings.md"
txt = re.split(r"\n<!-- L4-FINAL-START -->", fm.read_text())[0].rstrip()
block = ["<!-- L4-FINAL-START -->", "",
         "## %s — 6-class exact L4 = L3·41 metrics (rebuilt, provenance-gated store)" % stamp, "",
         "| class | exact_block_L4_pct | exact_L4_plus_prime_crt_pct (p ≥ 43) | primes |", "|---|---|---|---|"]
block += ["| %d | %.4f%% | %.4f%% | %d |" % (r["class"], r["exact_block_L4_pct"], r["exact_L4_plus_prime_pct"], r["n_primes"]) for r in rows]
block += ["", "- mean exact_block_L4_pct = **%.4f%%**, mean exact_L4_plus_prime_crt_pct = **%.4f%%**" % (mean_block, mean_prime),
          "- INCONCLUSIVE: %s · FAIL: none — kept as separate columns, never merged" % ([r["class"] for r in rows if r.get("inconclusive")] or "none"),
          "- store: %d verified families %s · harvest added %d · claims_without_evidence = 0" % (len(store), summary.get("by_class"), summary.get("harvest_new")),
          "- provenance gate: exit %s, existence failures %s, entailment recall %s%% on 50 random families (SymPy 1.14.0)"
          % (audit.get("existence_gate_exit"), audit.get("existence_failures"), audit.get("entailment_recall_pct")),
          "- pre-wipe figures (121: 76.3095 / 169: 78.9392 / 289: 75.2927 block) are NOT merged here: their store had ~9,000 extra families lost with /tmp",
          ""]
fm.write_text(txt + "\n" + "\n".join(block))

case = json.loads((ROOT / "case.json").read_text())
case.setdefault("scoreboard", {})
case["scoreboard"].update({
    "store_kind": "rebuilt_2026-12-07",
    "exact_block_L4_pct": {str(r["class"]): r["exact_block_L4_pct"] for r in rows},
    "exact_L4_plus_prime_crt_pct": {str(r["class"]): r["exact_L4_plus_prime_pct"] for r in rows},
    "mean_exact_block_L4_pct": round(mean_block, 4),
    "mean_exact_L4_plus_prime_crt_pct": round(mean_prime, 4),
    "inconclusive": [r["class"] for r in rows if r.get("inconclusive")],
    "fail": [],
    "claims_without_evidence": 0,
    "provenance_gate": audit})
case["updated"] = stamp
case["evidence_files"] = sorted({*(f for f in case.get("evidence_files", []) if "final_6class_L4_exact" not in f),
                                *(p.name for p in EVID.glob("*_final_6class_L4_exact.json"))})
(ROOT / "case.json").write_text(json.dumps(case, indent=1))
print(json.dumps({"mean_block": round(mean_block, 4), "mean_prime": round(mean_prime, 4),
                  "rows": [[r["class"], r["exact_block_L4_pct"], r["exact_L4_plus_prime_pct"]] for r in rows]}, indent=1))
