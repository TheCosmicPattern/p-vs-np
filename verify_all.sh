#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

for tool in python3 lake tectonic; do
  command -v "$tool" >/dev/null || { echo "Required tool missing: $tool" >&2; exit 1; }
done
python3 -B -c 'import sys; sys.exit("Optimized Python disables checks") if not __debug__ else None'

echo "== 1/5  workspace manifest (tools/check_manifest.py) =="
python3 -B tools/check_manifest.py

echo "== 2/5  exact verifiers + failing twins + worked example =="
for f in explore/verification/*.py; do
  [ -f "$f" ] || { echo "No verification scripts found" >&2; exit 1; }
  python3 -B "$f"
done
python3 -B examples/worked_run.py

echo "== 3/5  pure-Init Lean 4 proof kernel (zero sorry, warningAsError) =="
(cd lean && lake build && lake exe check)

echo "== 4/5  TeX structure & ancillary byte parity =="
python3 -B tools/check_tex_parity.py

echo "== 5/5  LTX-0 claim typing, DAG acyclicity, tectonic compile & SVG Pages =="
python3 -B tools/sop_gate.py --latex
python3 -B tools/build_pages.py --outdir _site

echo
echo "ALL 5 VERIFICATION STAGES PASSED."
