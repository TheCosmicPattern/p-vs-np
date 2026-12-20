#!/usr/bin/env python3
"""tools/check_tex_parity.py -- Check arxiv_submission/anc/ exact byte parity and TeX structure."""
from __future__ import annotations

if not __debug__:
    raise SystemExit("Refuse optimized Python: all checks must remain active.")

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
DAG = json.loads((ROOT / "docs" / "governance" / "THEOREM_DAG.json").read_text(encoding="utf-8"))


def main() -> int:
    tex_path = ROOT / DAG["paper"]
    text = tex_path.read_text(encoding="utf-8")
    assert text.count(r"\end{document}") == 1, "TeX must have a unique \\end{document}"
    tail = text.split(r"\end{document}", 1)[1].strip()
    assert not tail, f"Trailing text after \\end{{document}}: {tail[:80]!r}"

    anc_dir = ROOT / "arxiv_submission" / "anc"
    anc_files = sorted(p for p in anc_dir.glob("*.py"))
    sources = {f.name for f in (ROOT / "explore/verification").glob("*.py")}
    assert sources == {f.name for f in anc_files}, "Companion file sets differ"
    assert anc_files, "arxiv_submission/anc/ must contain at least one companion verifier"
    for anc in anc_files:
        src = ROOT / "explore" / "verification" / anc.name
        assert src.exists(), f"Ancillary {anc.name} has no matching explore/verification/{anc.name}"
        assert anc.read_bytes() == src.read_bytes(), f"Byte mismatch between anc/{anc.name} and explore/verification/{anc.name}"
    print(f"TEX PARITY PASS: unique \\end{{document}}, {len(anc_files)} exact ancillary byte copy/copies.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
