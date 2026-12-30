#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

# Verify the inputs and run the programs before requiring build tools.
# The same local checks work in a downloaded archive with no Git index.
python3 -B tools/check_manifest.py
python3 -B tools/check_tex_parity.py --run
python3 -B examples/worked_run.py

for tool in lake tectonic; do
  command -v "$tool" >/dev/null || { echo "Required tool missing: $tool" >&2; exit 1; }
done
(cd lean && lake build && lake exe check)
python3 -B tools/sop_gate.py --latex
python3 -B tools/build_pages.py --outdir _site

echo "Verified the manifest, programs, example, Lean build, paper and diagram."
