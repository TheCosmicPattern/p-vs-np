#!/usr/bin/env python3
"""tools/sop_gate.py -- LTX-0 claim-typing gate, DAG acyclicity, and live tectonic compile (<= 1.0pt overfull)."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
DAG_PATH = ROOT / "docs" / "governance" / "THEOREM_DAG.json"


def check_acyclic(all_deps: dict[str, list[str]]) -> None:
    visiting: set[str] = set()
    visited: set[str] = set()

    def dfs(node: str) -> None:
        if node in visiting:
            raise AssertionError(f"Cycle detected in THEOREM_DAG.json at {node}")
        if node in visited:
            return
        visiting.add(node)
        for dep in all_deps.get(node, []):
            assert dep in all_deps, f"Unknown dependency {dep!r} referenced by {node!r}"
            dfs(dep)
        visiting.remove(node)
        visited.add(node)

    for k in all_deps:
        dfs(k)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--latex", action="store_true")
    args = parser.parse_args()

    dag = json.loads(DAG_PATH.read_text(encoding="utf-8"))
    tex_path = ROOT / dag["paper"]
    text = tex_path.read_text(encoding="utf-8")

    nodes = dag.get("nodes", {})
    opn = dag.get("open", {})
    all_deps: dict[str, list[str]] = {}
    for k, meta in nodes.items():
        all_deps[k] = list(meta.get("deps", []))
    for k, meta in opn.items():
        all_deps[k] = list(meta.get("deps", []))
    check_acyclic(all_deps)

    # LTX-0 & LTX-1: check every node & open label exists with matching % \uses{} and honest standing
    for k, meta in nodes.items():
        label_pat = rf"\\label\{{{re.escape(k)}\}}"
        m = re.search(label_pat, text)
        assert m, f"LTX-0 FAIL: missing \\label{{{k}}} in {tex_path.name}"
        window = text[max(0, m.start() - 260):m.end() + 40]
        standing = meta["standing"].lower()
        assert standing in window.lower(), f"LTX-0 FAIL: standing {standing!r} not declared near \\label{{{k}}}"
        um = re.search(r"%\s*\\uses\{([^}]*)\}", window)
        assert um, f"LTX-1 FAIL: missing % \\uses{{...}} above \\label{{{k}}}"
        tex_deps = [d.strip() for d in um.group(1).split(",") if d.strip()]
        assert sorted(tex_deps) == sorted(meta.get("deps", [])), (
            f"LTX-1 FAIL: \\uses{{{tex_deps}}} != DAG deps {meta.get('deps', [])} for {k}"
        )

    for k, meta in opn.items():
        label_pat = rf"\\label\{{{re.escape(k)}\}}"
        m = re.search(label_pat, text)
        assert m, f"LTX-0 FAIL: open target \\label{{{k}}} missing in {tex_path.name}"
        window = text[max(0, m.start() - 260):m.end() + 40]
        assert "open" in window.lower(), f"LTX-0 FAIL: open target {k} must be explicitly marked Open"
        assert "unconditional" not in window.lower(), f"LTX-0 FAIL: open target {k} must not claim Unconditional"
        um = re.search(r"%\s*\\uses\{([^}]*)\}", window)
        assert um, f"LTX-1 FAIL: missing % \\uses{{...}} above open target \\label{{{k}}}"
        tex_deps = [d.strip() for d in um.group(1).split(",") if d.strip()]
        assert sorted(tex_deps) == sorted(meta.get("deps", [])), (
            f"LTX-1 FAIL: \\uses{{{tex_deps}}} != DAG deps {meta.get('deps', [])} for {k}"
        )

    print(f"LTX-0/1 PASS: {len(nodes)} proved/measured/conditional + {len(opn)} open node(s) verified acyclic & typed.")

    if args.latex:
        tectonic = shutil.which("tectonic")
        if not tectonic:
            print("LTX-4 SKIP: tectonic not found on PATH.")
            return 0
        with tempfile.TemporaryDirectory() as td:
            res = subprocess.run(
                [tectonic, "--outdir", td, str(tex_path)],
                capture_output=True,
                text=True,
                check=False,
            )
            combined = res.stdout + "\n" + res.stderr
            if res.returncode != 0:
                print(combined, file=sys.stderr)
                return res.returncode
            assert "Undefined reference" not in combined and "There were undefined references" not in combined, (
                f"LTX-4 FAIL: undefined LaTeX references:\n{combined}"
            )
            overfulls = re.findall(r"Overfull \\hbox \(([0-9.]+)pt too wide\)", combined)
            bad = [float(x) for x in overfulls if float(x) > 1.0]
            assert not bad, f"LTX-4 FAIL: overfull hbox > 1.0pt detected: {bad}\n{combined}"
            pdf_out = Path(td) / (tex_path.stem + ".pdf")
            assert pdf_out.exists() and pdf_out.stat().st_size > 10_000, "LTX-4 FAIL: missing or tiny PDF"
            print(f"LTX-4 PASS: tectonic compiled {pdf_out.name} ({pdf_out.stat().st_size} bytes, 0 overfull > 1pt, 0 undef refs).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
