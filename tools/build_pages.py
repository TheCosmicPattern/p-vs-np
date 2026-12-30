#!/usr/bin/env python3
"""tools/build_pages.py -- Generate static GitHub Pages landing page with live SVG theorem DAG."""
from __future__ import annotations

if not __debug__:
    raise SystemExit("Refuse optimized Python: all checks must remain active.")

import argparse
from collections import Counter, defaultdict
import html
import json
import os
from fractions import Fraction
from pathlib import Path
import re
from xml.etree import ElementTree

if __package__:
    from . import check_tex_parity, sop_gate
else:
    import check_tex_parity
    import sop_gate

ROOT = Path(__file__).resolve().parent.parent
DAG_PATH = ROOT / "docs" / "governance" / "THEOREM_DAG.json"


def _compute_layers(all_nodes: dict[str, dict]) -> dict[str, int]:
    memo: dict[str, int] = {}

    def depth(k: str) -> int:
        if k in memo:
            return memo[k]
        deps = [d for d in all_nodes.get(k, {}).get("deps", []) if d in all_nodes]
        memo[k] = 0 if not deps else 1 + max(depth(d) for d in deps)
        return memo[k]

    for k in all_nodes:
        depth(k)
    return memo


def _render_svg(dag: dict) -> str:
    nodes = dag.get("nodes", {})
    opn = dag.get("open", {})
    combined = {**nodes, **opn}
    layers = _compute_layers(combined)
    by_layer: dict[int, list[str]] = {}
    for k, lv in layers.items():
        by_layer.setdefault(lv, []).append(k)
    for lv in by_layer:
        by_layer[lv].sort()

    # Give each connection its own port on each box. Edges crossing an
    # intermediate layer run on separate tracks above the claim boxes.
    incoming = {k: sorted(meta["deps"]) for k, meta in combined.items()}
    outgoing = {k: [] for k in combined}
    for target in sorted(combined):
        for source in incoming[target]:
            outgoing[source].append(target)
    routes = [(source, target) for target in sorted(combined) for source in incoming[target]]
    bridges = sorted((edge for edge in routes if layers[edge[1]] - layers[edge[0]] > 1),
                     key=lambda edge: (layers[edge[1]] - layers[edge[0]], edge))
    tracks = {edge: 16 + 10 * (len(bridges) - i - 1) for i, edge in enumerate(bridges)}
    gutters = defaultdict(list)
    for edge in routes:
        source, target = edge
        gutters[layers[source]].append(edge)
        if edge in tracks:
            gutters[layers[target] - 1].append(edge)
    box_w = max(160, 8 * max(map(len, combined)) + 20)
    max_ports = max(max(len(incoming[k]), len(outgoing[k])) for k in combined)
    box_h = max(40, 8 * (1 + max_ports))
    col_w = box_w + max(35, 8 * (1 + max(map(len, gutters.values()), default=0)))
    row_h = box_h + 24
    pad_x, pad_y = 24, 28 + 10 * len(bridges)
    max_rows = max((len(v) for v in by_layer.values()), default=1)
    n_cols = max(by_layer.keys(), default=0) + 1
    width = pad_x * 2 + n_cols * col_w
    height = pad_y + 28 + max_rows * row_h

    pos: dict[str, tuple[int, int]] = {}
    for lv, keys in by_layer.items():
        y_off = (max_rows - len(keys)) * row_h // 2
        for i, k in enumerate(keys):
            pos[k] = (pad_x + lv * col_w, pad_y + y_off + i * row_h)

    edges: list[str] = []
    for edge in routes:
        source, target = edge
        x1, y1 = pos[source]
        x2, y2 = pos[target]
        x1 += box_w
        # Stagger left and right ports so horizontal strokes from opposite
        # sides of one gutter remain distinguishable even on aligned boxes.
        y1 += 4 * (box_h // 8 - len(outgoing[source]) + 1) + 8 * outgoing[source].index(target)
        y2 += 4 * (box_h // 8 - len(incoming[target]) + 1) + 8 * incoming[target].index(source) + 2
        leave = x1 + 8 * (1 + gutters[layers[source]].index(edge))
        points = [(x1, y1), (leave, y1)]
        if edge in tracks:
            enter = x2 - col_w + box_w + 8 * (1 + gutters[layers[target] - 1].index(edge))
            points.extend([(leave, tracks[edge]), (enter, tracks[edge]), (enter, y2)])
        else:
            points.append((leave, y2))
        points.append((x2, y2))
        coords = " ".join(f"{x},{y}" for x, y in points)
        stroke = "#d97706" if target in opn else "#64748b"
        dash = ' stroke-dasharray="4,3"' if target in opn else ""
        title = html.escape(f"{source} → {target}")
        edges.append(f'<polyline points="{coords}" fill="none" stroke="{stroke}" '
                     f'stroke-width="1.4"{dash}><title>{title}</title></polyline>')

    boxes: list[str] = []
    for k, (x, y) in pos.items():
        is_open = k in opn
        standing = "open" if is_open else nodes[k].get("standing", "unconditional")
        if is_open:
            fill, stroke, fg = "#fef3c7", "#d97706", "#92400e"
            title = opn[k].get("statement", k)
        elif standing == "measured":
            fill, stroke, fg = "#dbeafe", "#2563eb", "#1e3a8a"
            title = nodes[k].get("name", k)
        elif standing == "conditional":
            fill, stroke, fg = "#ede9fe", "#7c3aed", "#4c1d95"
            title = nodes[k].get("name", k)
        else:
            fill, stroke, fg = "#dcfce7", "#15803d", "#14532d"
            title = nodes[k].get("name", k)
        boxes.append(
            f'<a href="#{html.escape(k)}" aria-label="{html.escape(title)}"><title>{html.escape(title)}</title>'
            f'<rect x="{x}" y="{y}" width="{box_w}" height="{box_h}" rx="7" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<text x="{x + box_w // 2}" y="{y + box_h // 2 + 4}" text-anchor="middle" '
            f'font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11.5" '
            f'font-weight="600" fill="{fg}">{html.escape(k)}</text></a>'
        )

    diagram = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" style="background:#fff;border:1px solid #e2e8f0;border-radius:8px">'
        + "".join(edges)
        + "".join(boxes)
        + "</svg>"
    )
    check_drawn_prerequisites(diagram, dag)
    return diagram


def check_drawn_prerequisites(diagram: str, dag: dict) -> None:
    """Compare the linked boxes and the lines actually touching them with the paper's graph."""
    svg = ElementTree.fromstring(diagram)
    claims = {**dag["nodes"], **dag["open"]}
    boxes = {}
    for link in svg.findall("{*}a"):
        label = link.findtext("{*}text")
        if label not in claims or label in boxes or link.get("href") != f"#{label}":
            raise ValueError(f"Incorrect or repeated diagram label: {label}")
        title = claims[label].get("name") or claims[label]["statement"]
        if link.get("aria-label") != title or link.findtext("{*}title") != title:
            raise ValueError(f"Diagram title does not identify {label}")
        rect = link.find("{*}rect")
        if rect is None:
            raise ValueError(f"Missing box for {label}")
        x, y, w, h = (Fraction(rect.attrib[k]) for k in ("x", "y", "width", "height"))
        boxes[label] = (x, x + w, y, y + h)
    if boxes.keys() != claims.keys():
        raise ValueError(f"Missing diagram labels: {sorted(claims.keys() - boxes.keys())}")

    def at_edge(x, y, side):
        matches = [label for label, box in boxes.items() if x == box[side] and box[2] <= y <= box[3]]
        if len(matches) != 1:
            raise ValueError(f"Line at ({x}, {y}) touches {len(matches)} claim boxes")
        return matches[0]

    drawn = Counter()
    incorrect_titles = []
    segments = []
    for line in svg.findall("{*}polyline"):
        points = [tuple(map(Fraction, xy.split(","))) for xy in line.attrib["points"].split()]
        src = at_edge(*points[0], 1)
        dst = at_edge(*points[-1], 0)
        if line.findtext("{*}title") != f"{src} → {dst}":
            incorrect_titles.append((src, dst))
        style = line.get("stroke-dasharray", "none")
        if style not in ("none", "4,3"):
            raise ValueError(f"Unrecognized diagram line style: {style}")
        drawn[src, dst, style != "none"] += 1
        segments.extend((src, dst, a, b) for a, b in zip(points, points[1:]))
    expected = Counter((dep, label, label in dag["open"])
                       for label, claim in claims.items() for dep in claim["deps"])
    if drawn != expected:
        raise ValueError(f"Diagram prerequisites differ: missing {list((expected - drawn).elements())}, "
                         f"unexpected {list((drawn - expected).elements())}")
    if incorrect_titles:
        raise ValueError(f"Edge title differs from its drawn prerequisite: {incorrect_titles}")
    occupied = defaultdict(list)
    for src, dst, (x1, y1), (x2, y2) in segments:
        if (x1, y1) == (x2, y2):
            continue
        if x1 != x2 and y1 != y2:
            raise ValueError(f"Unexpected diagonal segment from {src} to {dst}")
        for label, (left, right, top, bottom) in boxes.items():
            if (max(x1, x2) > left and min(x1, x2) < right and
                    max(y1, y2) > top and min(y1, y2) < bottom):
                raise ValueError(f"Route from {src} to {dst} crosses box {label}")
        horizontal = y1 == y2
        key = ("horizontal", y1) if horizontal else ("vertical", x1)
        lo, hi = sorted((x1, x2) if horizontal else (y1, y2))
        for start, end, other in occupied[key]:
            if other != (src, dst) and max(lo, start) < min(hi, end):
                raise ValueError(f"Overlapping strokes on {src} to {dst} and {other}")
        occupied[key].append((lo, hi, (src, dst)))


def source_base(repo=None, revision=None):
    """Hosted links open the checked edition. Local builds use the adjacent checkout."""
    if repo is None:
        repo = os.getenv("GITHUB_REPOSITORY", "")
    if revision is None:
        revision = os.getenv("GITHUB_SHA", "")
    # A contributor can build this same tree under another owner. A
    # partial address cannot identify the revision a visitor is reading.
    if (re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+", repo)
            and repo.split("/")[1] not in (".", "..")
            and re.fullmatch("[0-9a-fA-F]{40}", revision)):
        return f"https://github.com/{repo}/blob/{revision}/"
    return "../"


def render(dag, guide, base):
    escape = html.escape
    pdf = escape(Path(dag["paper"]).stem + ".pdf")
    subject, _, subtitle = dag["problem"].partition(" (")
    question, example, *_ = guide.split("\n\n", 2)
    if not question.startswith("# ") or not example.strip():
        raise ValueError("supply a review question and a worked example")
    claims = {**dag["nodes"], **dag["open"]}
    # Compute both directions on the same claims. A dashed edge helps
    # formulate an open problem. It cannot supply a proof of that problem.
    uses = defaultdict(list)
    for key, item in claims.items():
        for dep in item["deps"]:
            uses[dep].append(key)

    def name(key):
        return escape(claims[key].get("name") or claims[key]["statement"])

    def links(label, keys, role):
        if not keys:
            return ""
        items = "".join(f'<li><a class="{role}" href="#{escape(k)}">{name(k)}</a></li>' for k in keys)
        return f'<details><summary>{label} ({len(keys)})</summary><ul>{items}</ul></details>'

    rows = []
    for key, item in claims.items():
        opened = key in dag["open"]
        standing = "open" if opened else item["standing"]
        title = f'<a class="paper" href="{pdf}#nameddest={escape(key)}">{name(key)}</a>'
        if opened:
            title += (f'<p>{escape(item["consequence"])}</p>'
                      '<a href="OPEN_STATEMENTS.txt">Full hypotheses and target (plain text)</a>')
        previous = links("Results framing the question" if opened else "Prerequisites", item["deps"], "requires")
        following = links("Used by", uses[key], "supports")
        rows.append(f'<tr id="{escape(key)}"><th scope="row"><code>{escape(key)}</code></th>'
                    f'<td>{title}{previous}{following}</td>'
                    f'<td><strong class="{escape(standing)}">{escape(standing)}</strong></td></tr>')

    # The very links exercised by --run also supply the route into each
    # example. Keep the two kinds of distribution visible at that choice.
    def programs(prefix, caption):
        items = "".join(f'<li><a href="{base}{path}">{escape(label)}</a></li>'
                        for label, path in check_tex_parity.program_links(guide) if path.startswith(prefix + "/"))
        return f'<div><h3>{caption}</h3><ul>{items}</ul></div>' if items else ""

    target, = dag["open"]
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>{escape(dag['problem'])}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>{STYLE}</style></head><body>
<a class="skip" href="#claims">Skip to claim list</a>
<header><a class="brand" href="https://github.com/TheCosmicPattern/TheCosmicPattern">TheCosmicPattern</a>
<nav><a href="#checks">Examples</a><a href="#map">Map</a><a href="#claims">Claims</a></nav></header>
<main>
<div class="intro">
<p class="kicker">{escape(subtitle.removesuffix(")"))}</p>
<h1>{escape(subject)}</h1>
<p class="actions"><a class="btn" href="{pdf}">Read the paper <small>PDF</small></a>
<a href="#{escape(target)}">What remains open?</a></p>
</div>
<section id="checks" class="opening">
<div><p class="kicker">Worked example</p><h2>{escape(question[2:])}</h2>
<p>{escape(example)}</p><a href="{base}FOR_REVIEWERS.md">Read the review guide →</a></div>
<div class="tools">{programs(check_tex_parity.PACKET, "Manuscript programs")}
{programs(check_tex_parity.SOURCE, "Repository supplements")}</div>
</section>
<section id="map"><h2>How the results connect</h2>
<figure><figcaption id="directions">Follow each line from a prerequisite on the left to a claim on the right.
Dashed lines lead to the open question. Select a label or <a href="#claims">use the text list</a> to follow either direction.</figcaption>
<div class="scroll" tabindex="0" role="region" aria-label="Dependency graph" aria-describedby="directions">{_render_svg(dag)}</div></figure></section>
<section id="claims"><h2>Claims and evidence</h2>
<p>Each title opens its passage in the paper. Expand the links to see what it uses and which claims use it.</p>
<table><thead><tr><th>Label</th><th>Claim</th><th>Standing</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></section>
<footer><h2>Check the same edition</h2>
<p>From the <a href="{base}README.md">source tree</a>, run <code>python3 -B tools/check_tex_parity.py --run</code> to check and run the programs. Use <code>./verify_all.sh</code> for the worked example, Lean build, paper and diagram as well.</p>
<a href="OPEN_STATEMENTS.txt">Read the open question with formulas</a></footer>
</main></body></html>
"""


STYLE = """
*{box-sizing:border-box}
body{--ink:#142e32;--link:#006961;--rule:#c5d6d2;margin:0 auto;padding:0 clamp(1rem,5vw,4rem);
max-width:76rem;color:var(--ink);background:#fffefa;font:1rem/1.55 system-ui,sans-serif}
a,summary{color:var(--link);text-underline-offset:.22em;text-decoration-thickness:1px}
a:hover,summary:hover{text-decoration:underline;text-decoration-thickness:2px}
a:focus-visible,summary:focus-visible,.scroll:focus-visible{outline:3px solid #a44213;outline-offset:3px}
.skip{position:absolute;top:-10em}.skip:focus{top:.4em;background:white;padding:.5em}
header,nav,.actions{display:flex;align-items:center;flex-wrap:wrap;gap:1.4rem}
header{justify-content:space-between;padding:1.3rem 0;border-bottom:1px solid var(--rule)}
header a{text-decoration:none;font-size:.92rem;font-weight:600}
.brand{font:bold 1.25rem Georgia,serif;color:var(--ink)}
.intro{padding:3.2rem 0 2.7rem}.actions{margin:1.7rem 0 0}
.btn{background:#00645e;color:white;padding:.65em 1.15em;border-radius:4px;text-decoration:none;font-weight:600}
small{margin-left:.7rem;font:600 .74rem ui-monospace,monospace;letter-spacing:.07em}
.kicker,h3,thead{font-size:.78rem;color:#425e60;text-transform:uppercase;letter-spacing:.1em;font-weight:650}
h1,h2{margin:0;font:normal clamp(2.45rem,5.6vw,4.7rem)/1.07 Georgia,serif;letter-spacing:-.034em}
h2{font-size:clamp(1.7rem,3vw,2.4rem);line-height:1.15}
h3,.kicker{margin:0 0 .7rem}
section,footer{padding:2.1rem 0;border-top:1px solid var(--rule)}
p{max-width:74ch}.opening{display:grid;grid-template-columns:1.45fr 1fr;gap:clamp(1.3rem,5vw,4rem)}
.opening h2{font-size:clamp(1.6rem,3vw,2.05rem)}
.tools{border-left:3px solid #318678;padding-left:1.4rem}.tools div+div{margin-top:1.6rem}
ul{margin:.6rem 0;padding-left:1.3rem}.tools ul{list-style:none;padding:0}li+li{margin-top:.6rem}
figure{margin:0}figcaption{margin:.7rem 0 1.4rem;max-width:78ch}
.scroll{overflow:auto;max-height:65vh;border:1px solid var(--rule);background:white}
svg{display:block}svg a:focus rect,svg a:hover rect{stroke:#163036;stroke-width:4px}
table{width:100%;border-collapse:collapse;table-layout:fixed}
th,td{padding:1.15rem .7rem;overflow-wrap:anywhere;text-align:left;vertical-align:top;border-bottom:1px solid var(--rule)}
th:first-child{width:26%;padding-left:0}th:last-child{width:17%}code{font:normal .88em/1.4 ui-monospace,monospace;overflow-wrap:anywhere}
tr:target{background:#fff0c7;outline:2px solid #995022;scroll-margin-top:1rem}
.paper{font-weight:600}strong{color:#146048;font-size:.91rem}.open{color:#974000}.conditional{color:#533195}.measured{color:#174d95}
details{margin-top:.6rem;font-size:.92rem}summary{cursor:pointer}footer{padding-bottom:4rem}
@media(max-width:46rem){
header{gap:.8rem}.intro{padding:2rem 0}.opening{grid-template-columns:1fr}
table,tbody,tr,td,th{display:block;width:auto}tr{padding:.9rem .3rem;border-bottom:1px solid var(--rule)}
thead{position:absolute;clip-path:inset(50%);height:1px;overflow:hidden}
td,th,th:first-child{border:0;width:auto;padding:.25rem 0}h1{overflow-wrap:anywhere}}
@media print{header,.actions,#map,.skip,#claims>p{display:none}body{font-size:10pt;padding:0}
section,.intro,footer{padding:1rem 0}a{color:inherit}tr{break-inside:avoid}
h1{font-size:25pt}h2{font-size:16pt}td,th{padding:.6rem}li+li{margin-top:.1rem}
details::details-content{content-visibility:visible!important;display:contents}
details>*{display:block}details a{text-decoration:none}summary{font-weight:600}}
"""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--outdir", default="_site")
    args = parser.parse_args()
    dag = json.loads(DAG_PATH.read_text(encoding="utf-8"), object_pairs_hook=sop_gate.unique_keys)
    paper = (ROOT / dag["paper"]).read_text(encoding="utf-8")
    open_question = (ROOT / "OPEN_STATEMENTS.md").read_bytes()
    sop_gate.validate(dag, paper, open_question.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n"))
    check_tex_parity.selection()
    page = render(dag, (ROOT / "FOR_REVIEWERS.md").read_text(encoding="utf-8"), source_base())
    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "OPEN_STATEMENTS.txt").write_bytes(open_question)
    (out / "index.html").write_text(page, encoding="utf-8")
    print(f"PAGES PASS: wrote {out / 'index.html'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
