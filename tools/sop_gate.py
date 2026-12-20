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

if not __debug__:
    raise SystemExit("Refuse optimized Python: verification requires active assertions.")

HEADER = re.compile(
    r"^%[ \t]*\\uses\{(?P<deps>[^}\n]*)\}\s*"
    r"\\begin\{(?P<env>theorem|proposition|corollary|lemma|remark)\}"
    r"\[[^\n]+; (?P<standing>Open|Measured|Conditional|Unconditional)\]"
    r"\\label\{(?P<key>[^}\n]+)\}", re.M)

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


def validate_claims(dag, text):
    # Dependency declarations use TeX comments as metadata.
    text = re.sub(r"(^%[ \t]*\\uses\{[^{}\n]*\}[ \t]*$|\\[^\n])|%[^\n]*", r"\1", text, flags=re.M)
    nodes = dag.get("nodes", {})
    opn = dag.get("open", {})
    all_deps: dict[str, list[str]] = {}
    for k, meta in nodes.items():
        all_deps[k] = list(meta.get("deps", []))
    for k, meta in opn.items():
        all_deps[k] = list(meta.get("deps", []))
    check_acyclic(all_deps)

    # Bind the standing and dependencies to this declaration, as in the BSD gate.
    declarations = list(HEADER.finditer(text))
    environments = re.findall(r"(?m)^[ \t]*\\begin\{(?:theorem|proposition|corollary|lemma|remark)\}", text)
    if len(declarations) != len(environments):
        raise ValueError("A declaration lacks its dependencies, standing or label")
    labels = [match["key"] for match in declarations]
    if nodes.keys() & opn.keys() or sorted(labels) != sorted(all_deps):
        raise ValueError("The declared labels must match the graph exactly once")
    for match in declarations:
        key = match["key"]
        expected = "open" if key in opn else nodes[key]["standing"].lower()
        if (match["standing"].lower() != expected or (key in opn) != (expected == "open")
                or (key in opn) != (match["env"] == "remark")):
            raise ValueError(f"Wrong standing for {key}: graph says {expected}, paper says {match['standing']}")
        if text.count(r"\label{" + key + "}") != 1:
            raise ValueError(f"Repeated label {key}")
        deps = [d.strip() for d in match["deps"].split(",") if d.strip()]
        if sorted(deps) != sorted(all_deps[key]) or len(set(deps)) != len(deps):
            raise ValueError(f"Dependency mismatch or repeated dependency at {key}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--latex", action="store_true")
    args = parser.parse_args()

    dag = json.loads(DAG_PATH.read_text(encoding="utf-8"))
    tex_path = ROOT / dag["paper"]
    text = tex_path.read_text(encoding="utf-8")
    validate_claims(dag, text)

    # This spelling used to pass when the gate searched the title by substring.
    changed = text.replace("; Unconditional]" + r"\label{", "; Conditional]" + r"\label{", 1)
    if changed != text:
        try:
            validate_claims(dag, changed)
        except ValueError as error:
            if not str(error).startswith("Wrong standing for "):
                raise
        else:
            raise ValueError("Accepted a theorem whose declared standing changed")
    nodes, opn = dag["nodes"], dag["open"]

    print(f"LTX-0/1 PASS: {len(nodes)} theorem and proposition declarations and "
          f"{len(opn)} open declarations match their graph labels, standings and dependencies.")

    if args.latex:
        tectonic = shutil.which("tectonic")
        if not tectonic:
            raise SystemExit("LTX-4 requires tectonic when --latex is requested.")
        with tempfile.TemporaryDirectory() as td:
            res = subprocess.run(
                [tectonic, "--keep-intermediates", "--outdir", td, str(tex_path)],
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
            aux = (Path(td) / (tex_path.stem + ".aux")).read_text()
            emitted = set(re.findall(r"(?m)^\\newlabel\{([^{}]+)\}", aux))
            missing = (nodes.keys() | opn.keys()) - emitted
            if missing:
                raise ValueError(f"Registered claims missing from compiled paper: {sorted(missing)}")
            site = ROOT / "_site"
            site.mkdir(exist_ok=True)
            shutil.copyfile(pdf_out, site / pdf_out.name)
            print(f"LTX-4 PASS: tectonic compiled {pdf_out.name} ({pdf_out.stat().st_size} bytes, 0 overfull > 1pt, 0 undef refs).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
