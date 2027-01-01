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

# The build must refuse a theorem that rests on a new axiom, whether it is public
# or private. Each trial adds one such theorem to a copy of Main.lean.
trial_dir=$(mktemp -d)
for decl in "theorem BooleanKernel.trialClaim" "private theorem BooleanKernel.trialHidden"; do
  name="${decl##* }"
  awk -v decl="$decl" '/^open Lean in$/ {
    print "axiom trialAssumption : True"
    print decl " : True := trialAssumption"
  } { print }' lean/Main.lean > "$trial_dir/Trial.lean"
  if (cd lean && lake env lean "$trial_dir/Trial.lean") > "$trial_dir/trial.log" 2>&1; then
    echo "The Lean audit accepted $name, which rests on a new axiom." >&2
    exit 1
  fi
  grep -qF "unapproved dependency trialAssumption in $name" "$trial_dir/trial.log" || {
    echo "The trial for $name failed for another reason:" >&2
    cat "$trial_dir/trial.log" >&2
    exit 1
  }
done
rm -rf "$trial_dir"
python3 -B tools/sop_gate.py --latex
python3 -B tools/build_pages.py --outdir _site

echo "Verified the manifest, programs, example, Lean build, paper and diagram."
