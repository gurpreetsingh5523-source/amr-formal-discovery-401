#!/usr/bin/env bash
# AMR release verification.
#   1. SHA-256 integrity of every locked artifact listed in manifests/AMR_PHASE0_INVENTORY.json
#   2. Standalone Lean 4.36.0 kernel compile of every certificate under lean/AMR_Certificates/
#   3. Audit that no compiled certificate mentions `sorry` or `axiom` outside comments
# Exit code 0 means every step passed. Nothing here touches the network.
set -u

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LEAN_BIN="${LEAN_BIN:-lean}"
START=$(date +%s)

echo "AMR release verification"
echo "repository root : $ROOT"
echo "lean binary     : $(command -v "$LEAN_BIN" 2>/dev/null || echo 'not found (set LEAN_BIN)')"
echo

echo "[1/3] SHA-256 integrity of the locked manifest"
python3 - "$ROOT" <<'PY'
import hashlib, json, sys
from pathlib import Path

root = Path(sys.argv[1])
manifest = json.loads((root / "manifests" / "AMR_PHASE0_INVENTORY.json").read_text())["phase1_lock"]["manifest"]
ok, failed = 0, []
for item in manifest:
    target = root / "locked_artifacts" / item["path"]
    if not target.exists():
        failed.append((item["path"], "missing file"))
        continue
    if hashlib.sha256(target.read_bytes()).hexdigest() != item["sha256"]:
        failed.append((item["path"], "digest mismatch"))
        continue
    ok += 1
print(f"  artifacts in manifest : {len(manifest)}")
print(f"  PASS                  : {ok}")
print(f"  FAIL                  : {len(failed)}")
for name, why in failed[:10]:
    print(f"  FAILED {name}: {why}")
sys.exit(0 if not failed else 1)
PY
HASH_RC=$?
if [ "$HASH_RC" -ne 0 ]; then
  echo "  hash verification FAILED - stopping before any Lean work"
  exit 1
fi
echo

echo "[2/3] Lean kernel compile of every certificate"
CERT_DIR="$ROOT/lean/AMR_Certificates"
TOTAL=0; PASSED=0; ES_COUNT=0; SCHUR_COUNT=0
FAILED_LIST=""
for f in "$CERT_DIR"/*.lean; do
  TOTAL=$((TOTAL + 1))
  base="$(basename "$f")"
  if [[ "$base" == M02_Schur* ]]; then
    SCHUR_COUNT=$((SCHUR_COUNT + 1))
  else
    ES_COUNT=$((ES_COUNT + 1))
  fi
  if "$LEAN_BIN" "$f" > /dev/null 2>&1; then
    PASSED=$((PASSED + 1))
  else
    FAILED_LIST="$FAILED_LIST\n  FAILED $base"
  fi
done
printf "  lean files compiled   : %s (%s Erdos-Straus family + %s Schur S(5)>=160 witness)\n" "$TOTAL" "$ES_COUNT" "$SCHUR_COUNT"
printf "  PASS                  : %s\n" "$PASSED"
printf "  FAIL                  : %s\n" "$((TOTAL - PASSED))"
if [ -n "$FAILED_LIST" ]; then printf "%b\n" "$FAILED_LIST"; fi
echo

echo "[3/3] Sorry / axiom audit"
python3 - "$CERT_DIR" <<'PY'
import re, sys
from pathlib import Path

cert_dir = Path(sys.argv[1])
files = sorted(cert_dir.glob("*.lean"))
bad = []
for path in files:
    text = path.read_text()
    text = re.sub(r"/-.*?-/", " ", text, flags=re.S)
    text = "\n".join(line.split("--")[0] for line in text.splitlines())
    hits = re.findall(r"\b(sorry|axiom)\b", text)
    if hits:
        bad.append((path.name, sorted(set(hits))))
print(f"  files scanned : {len(files)}")
print(f"  clean         : {len(files) - len(bad)}")
print(f"  flagged       : {len(bad)}")
for name, hits in bad[:10]:
    print(f"  FLAGGED {name}: {hits}")
sys.exit(0 if not bad else 1)
PY
AUDIT_RC=$?

END=$(date +%s)
echo
echo "wall clock: $((END - START)) s"
if [ "$HASH_RC" -eq 0 ] && [ "$PASSED" -eq "$TOTAL" ] && [ "$AUDIT_RC" -eq 0 ]; then
  echo "RESULT: PASS - all locked hashes verified and every certificate compiled cleanly"
  exit 0
fi
echo "RESULT: FAIL - see the individual sections above"
exit 1
