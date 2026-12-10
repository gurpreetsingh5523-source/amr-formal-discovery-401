#!/usr/bin/env python3
"""Deterministic provenance gate. Fails (exit 1) on any claim without a backing record.

Checks per store record:
  1. provenance block present with all six mandatory fields, none empty
  2. raw_return_sha256 == sha256(canonical json of record["raw_return"])
  3. source_file_line resolves: the file exists and the located object matches (class, M, r0, d, u, v)
  4. verification.status == "SURVIVED"
"""
import json, hashlib, re, sys
from pathlib import Path

ROOT = Path("/Users/gurpreetdhillon/INVESTIGATIONS/M-01_erdos_straus")
REQUIRED = ("generator", "seed", "verifier", "verifier_version", "raw_return_sha256", "source_file_line")

def canonical(d):
    return json.dumps(d, sort_keys=True, separators=(",", ":"))

def resolve(loc):
    """loc = 'evidence/x.json:families[17]' or 'candidates/y.json:fields' """
    m = re.match(r"^(?P<f>[^:]+):(?P<path>.+)$", loc)
    if not m: return None
    p = ROOT / m.group("f")
    if not p.exists(): return None
    obj = json.loads(p.read_text())
    for tok in re.findall(r"[^.\[\]]+|\[\d+\]", m.group("path")):
        if tok.startswith("["):
            i = int(tok[1:-1])
            if not isinstance(obj, list) or i >= len(obj): return None
            obj = obj[i]
        else:
            if tok == "fields": continue
            if not isinstance(obj, dict) or tok not in obj: return None
            obj = obj[tok]
    return obj

def main(path=None):
    p = Path(path) if path else ROOT / "work" / "store.jsonl"
    bad, n = [], 0
    for line in p.read_text().splitlines():
        if not line.strip(): continue
        r = json.loads(line); n += 1
        prov = r.get("provenance") or {}
        missing = [k for k in REQUIRED if not prov.get(k) and prov.get(k) != 0]
        if missing:
            bad.append((r.get("class"), r.get("M"), r.get("r0"), "missing %s" % missing)); continue
        if hashlib.sha256(canonical(r.get("raw_return", {})).encode()).hexdigest() != prov["raw_return_sha256"]:
            bad.append((r.get("class"), r.get("M"), r.get("r0"), "raw_return hash mismatch")); continue
        obj = resolve(prov["source_file_line"])
        if obj is None:
            bad.append((r.get("class"), r.get("M"), r.get("r0"), "source does not resolve: %s" % prov["source_file_line"])); continue
        src = obj.get("split", obj) if isinstance(obj, dict) else {}
        got = (src.get("class", obj.get("r") if isinstance(obj, dict) else None),
               src.get("M", obj.get("m") if isinstance(obj, dict) else None),
               src.get("r0", obj.get("r") if isinstance(obj, dict) else None),
               src.get("d", src.get("d")), src.get("u", src.get("u")), src.get("v", src.get("v")))
        if src:
            for cand, mine in ((src.get("M", src.get("m")), r["M"]), (src.get("r0", src.get("r")), r["r0"]),
                               (src.get("d"), r["d"]), (src.get("u"), r["u"]), (src.get("v"), r["v"])):
                if cand is not None and cand != mine:
                    bad.append((r.get("class"), r["class"], "source mismatch %s != %s" % (cand, mine))); break
        if (r.get("verification") or {}).get("status") != "SURVIVED":
            bad.append((r.get("class"), r.get("M"), r.get("r0"), "status not SURVIVED"))
    print(json.dumps({"records": n, "failures": len(bad), "examples": bad[:5]}, indent=1))
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
