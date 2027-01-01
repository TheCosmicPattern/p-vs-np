#!/usr/bin/env python3
"""Check the paper and the exact programs a reviewer can run with it."""
from __future__ import annotations

if not __debug__:
    raise SystemExit("Refuse optimized Python: all checks must remain active.")

import argparse
import ast
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from xml.etree import ElementTree as ET

if __package__:
    from .check_manifest import ROOT, declared_files
else:
    from check_manifest import ROOT, declared_files

SOURCE = "explore/verification"
PACKET = "arxiv_submission/anc"


def program_links(guide):
    return re.findall(r"\[([^\]\n]+)\]\(((?:explore/verification|arxiv_submission/anc)/[\w.-]+\.py)\)", guide)


def named_programs(listed):
    """Every listed file, other than the programs and the manifest, that names a program."""
    named = {}
    for path in sorted(listed):
        part = Path(path)
        if (part.suffix not in {".tex", ".md", ".py", ".sh", ".json", ".txt", ".yml", ".cff", ".toml", ".lean"}
                or part.parent in (Path(SOURCE), Path(PACKET)) or path == "docs/governance/MANIFEST.txt"):
            continue
        text = (ROOT / path).read_text(encoding="utf-8", errors="replace")
        for name in set(re.findall(r"\b(verify_\w+\.py)\b", text)):
            named.setdefault(name, []).append(path)
    return named


def selection():
    listed = declared_files()
    paper = json.loads((ROOT / "docs/governance/THEOREM_DAG.json").read_text(encoding="utf-8"))["paper"]
    if paper not in listed or Path(paper).suffix != ".tex":
        raise ValueError(f"unlisted manuscript: {paper}")
    text = (ROOT / paper).read_text(encoding="utf-8")
    end = r"\end{document}"
    if text.count(end) != 1 or text.rstrip().splitlines()[-1].strip() != end:
        raise ValueError("expected a single final " + end)

    # Equality after deleting a file at both ends says nothing about the
    # lost calculation. Start from the reviewed paths and the actual uses.
    def names(folder):
        return {Path(p).name for p in listed if Path(p).parent == Path(folder) and p.endswith(".py")}

    sources, shipped = names(SOURCE), names(PACKET)
    if not shipped or not shipped <= sources:
        raise ValueError("each companion needs a source and at least one must ship")
    guide = (ROOT / "FOR_REVIEWERS.md").read_text(encoding="utf-8")
    uses = {}
    # The link names a particular output of this paper. Several papers
    # distribute different programs under the same basename.
    for label, path in program_links(guide):
        uses.setdefault(path, set()).add(label.split(" · ")[0])
    expected = {f"{PACKET if name in shipped else SOURCE}/{name}" for name in sources}
    if expected != uses.keys():
        raise ValueError(f"release disagrees with reviewer links: {sorted(expected ^ uses.keys())}")

    # Remove a program together with its copy, its manifest rows and its guide links, and every
    # comparison above still agrees: the manifest, the folders and the links were all changed
    # alike. What contradicts the removal is a page that was not changed and still names the
    # program, such as the manuscript, the scene, the reader's commands or the workflow. So a
    # name with no program is refused, and each program must be named by some listed page other
    # than the guide. A removal that also rewrites every such page is a revision of the paper
    # and is outside what this comparison can see.
    named = named_programs(listed)
    lost = {name: places for name, places in sorted(named.items()) if name not in sources}
    if lost:
        raise ValueError(f"named in the release with no program shipped: {lost}")
    unwitnessed = sorted(name for name in sources
                         if not [place for place in named.get(name, ()) if place != "FOR_REVIEWERS.md"])
    if unwitnessed:
        raise ValueError(f"named by no page but the reviewer's guide: {unwitnessed}")
    return sources, shipped, uses


def run(path, labels):
    # A copy can work in a checkout by importing something left behind.
    # Run the delivered file alone, retaining its installed dependencies.
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / path.name
        script.write_bytes(path.read_bytes())
        cmd = [sys.executable, "-E", "-B"]
        result = subprocess.run([*cmd, script.name], cwd=tmp, stdout=subprocess.PIPE, text=True)
        print(result.stdout, end="")
        result.check_returncode()
        for label in labels:
            if not re.search(r"^" + re.escape(label) + r"(?: PASS)?: \S", result.stdout, re.M):
                raise ValueError(f"{path.name} did not report {label}")
        # The same file can move from supplement to companion. Its checks
        # determine how it should behave with assertions disabled.
        tree = ast.parse(script.read_bytes())
        assertions = [n for n in ast.walk(tree) if isinstance(n, ast.Assert)]
        control = subprocess.run([*cmd, "-O", script.name], cwd=tmp, capture_output=True, text=True)
        if assertions:
            if control.returncode != 1 or control.stdout or control.stderr.strip() not in {
                "Refuse optimized Python: all checks must remain active.",
                "Refuse to run with -O (assertions must stay active).",
            }:
                raise ValueError(f"{path.name} did not refuse disabled assertions as expected")
        elif control.returncode or control.stdout != result.stdout:
            raise ValueError(f"{path.name} lost a result under optimization")

        # Printing the expected labels can fake a successful run. In the
        # disposable copy, negate each condition so the first one reached
        # must fail. This tests execution, not the mathematics of that test.
        marker = ast.Constant("deliberately reversed condition")
        if assertions:
            for node in assertions:
                node.test, node.msg = ast.UnaryOp(ast.Not(), node.test), marker
            expected = "AssertionError"
        else:
            for call in ast.walk(tree):
                if (isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
                        and call.func.id == "check" and len(call.args) == 2):
                    call.args = [ast.UnaryOp(ast.Not(), call.args[0]), marker]
            cmd.append("-O")
            expected = "RuntimeError"
        script.write_text(ast.unparse(tree), encoding="utf-8")
        bad = subprocess.run([*cmd, script.name], cwd=tmp, capture_output=True, text=True)
        if not bad.returncode or not bad.stderr.rstrip().endswith(expected + ": " + marker.value):
            raise ValueError(f"{path.name} did not reject a reversed check: {bad.stderr[-200:]}")
        print(f"{path.name} rejected a reversed check.")


def challenge_diagram(diagram, dag):
    """Keep the graph and the number of lines fixed. Require each specific failure."""
    if __package__:
        from .build_pages import check_drawn_prerequisites
    else:
        from build_pages import check_drawn_prerequisites

    check_drawn_prerequisites(diagram, dag)
    svg = ET.fromstring(diagram)

    def rejects(reason):
        try:
            check_drawn_prerequisites(ET.tostring(svg, encoding="unicode"), dag)
        except ValueError as exc:
            if reason in str(exc):
                return
            raise
        raise ValueError(f"failed to detect a changed diagram: {reason}")

    lines = svg.findall("{*}polyline")
    first = lines[0]
    points = first.get("points").split()
    # A genuine endpoint on another claim can still carry the old title.
    end = next(p for line in lines if (p := line.get("points").split()[-1]) != points[-1]
               and p.split(",")[0] != points[-1].split(",")[0])
    first.set("points", " ".join(points[:-1] + [end]))
    rejects("Diagram prerequisites differ")
    first.set("points", " ".join(points))
    title = first.find("{*}title")
    original = title.text
    title.text = lines[1].findtext("{*}title")
    rejects("Edge title differs")
    title.text = original

    # Both true endpoints can survive a route that passes through a box.
    bridge = next(line for line in lines if len(line.get("points").split()) == 6)
    route = [point.split(",") for point in bridge.get("points").split()]
    box = next(r for r in svg.findall(".//{*}rect")
               if int(route[2][0]) < int(r.get("x")) < int(route[3][0]))
    route[2][1] = route[3][1] = str(int(box.get("y")) + int(box.get("height")) // 2)
    bridge.set("points", " ".join(",".join(p) for p in route))
    rejects("crosses box")


def check_site():
    """Read the shipped links, including their directions, against the source graph."""
    if __package__:
        from .build_pages import source_base
    else:
        from build_pages import source_base

    site = ROOT / "_site"
    dag = json.loads((ROOT / "docs/governance/THEOREM_DAG.json").read_text())
    claims = {**dag["nodes"], **dag["open"]}
    pdf = site / Path(dag["paper"]).with_suffix(".pdf").name
    info = subprocess.check_output(["pdfinfo", "-dests", pdf], text=True)
    dests = Counter(re.findall(r'"([^"]+)"$', info, re.M))
    page = (site / "index.html").read_text(encoding="utf-8")
    if (site / "OPEN_STATEMENTS.txt").read_bytes() != (ROOT / "OPEN_STATEMENTS.md").read_bytes():
        raise ValueError("open question changed in print copy")
    table = ET.fromstring(page[page.index("<tbody>"):page.index("</tbody>")+8])
    if Counter(row.get("id") for row in table) != Counter(claims.keys()):
        raise ValueError("missing, repeated or unknown claim on page")
    for row in table:
        k = row.attrib["id"]
        item = claims[k]
        if row.findtext("th/code") != k or row.findtext("td/strong") != item.get("standing", "open"):
            raise ValueError(f"label or standing mismatch at {k}")
        uses = {other for other, meta in claims.items() if k in meta["deps"]}
        for kind, keys in (("requires", item["deps"]), ("supports", uses)):
            actual = [(a.get("href"), a.text) for a in row.findall(f".//a[@class='{kind}']")]
            expected = [("#"+x, claims[x].get("name") or claims[x]["statement"]) for x in keys]
            if sorted(actual) != sorted(expected):
                raise ValueError(f"wrong {kind} links at {k}")
        links = [(a.get("href"), a.text) for a in row.iter("a") if "#nameddest=" in a.get("href", "")]
        if dests[k] != 1 or links != [(f"{pdf.name}#nameddest={k}", item.get("name") or item["statement"])]:
            raise ValueError(f"missing or misdirected paper link for {k}")
    guide = (ROOT / "FOR_REVIEWERS.md").read_text()
    panel = ET.fromstring(re.search(r'<section id="checks".*?</section>', page, re.S)[0])
    _, uses = guide.split("\n\n", 1)
    if panel.findtext(".//h2") != guide.splitlines()[0][2:] or panel.findtext("div/p[2]") != uses.split("\n\n")[0]:
        raise ValueError("worked example differs from the review guide")
    # The page and this checker could both select a local link for a fork.
    # Hold the revision fixed and test who actually receives the link.
    revision = "a1" * 20
    if source_base("another-owner/paper", revision) != f"https://github.com/another-owner/paper/blob/{revision}/":
        raise ValueError("fork links must name the checked repository and revision")
    if source_base("another-owner/paper", "") != "../":
        raise ValueError("incomplete address must retain the local route")
    base = source_base()
    expected = Counter((label, base + path) for label, path in program_links(guide))
    actual = Counter((a.text, a.attrib["href"]) for a in panel.findall(".//li/a"))
    if actual != expected or panel.find("div/a").get("href") != base + "FOR_REVIEWERS.md":
        raise ValueError("program links differ from the review guide")
    challenge_diagram(re.search(r"<svg\b.*?</svg>", page, re.S)[0], dag)
    print(f"Checked {len(claims)} claim destinations, both dependency directions, "
          f"{sum(actual.values())} examples in {len({href for _, href in actual})} programs.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true", help="exercise the programs linked from the review guide")
    parser.add_argument("--sync", action="store_true", help="replace named companion copies from their sources")
    parser.add_argument("--site", action="store_true", help="check the compiled publication with pdfinfo")
    args = parser.parse_args()
    sources, shipped, uses = selection()
    for folder, expected in ((SOURCE, sources), (PACKET, shipped)):
        directory = ROOT / folder
        actual = {p.relative_to(directory).as_posix() for p in directory.rglob("*.py")}
        missing = expected - actual if folder == SOURCE or not args.sync else set()
        if missing or actual - expected:
            raise ValueError(f"{folder}: missing {sorted(missing)}, unexpected {sorted(actual - expected)}")
    programs = {}
    for name in sorted(sources):
        content = (ROOT / SOURCE / name).read_bytes()
        if not content.strip():
            raise ValueError(f"empty verifier: {name}")
        compile(content, name, "exec")
        programs[name] = content
    for name in sorted(shipped):
        dest = ROOT / PACKET / name
        if args.sync and (not dest.exists() or dest.read_bytes() != programs[name]):
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(programs[name])
        if dest.read_bytes() != programs[name]:
            raise ValueError(f"companion differs from its source: {name}")
    print(f"TEX PARITY PASS: {len(shipped)} companions, {len(sources - shipped)} repository-only checks")
    if args.run:
        for path, labels in sorted(uses.items()):
            print(f"Running {path}", flush=True)
            run(ROOT / path, labels)
    if args.site:
        check_site()


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, SyntaxError, subprocess.CalledProcessError) as error:
        sys.exit(f"FAIL: {error}")
