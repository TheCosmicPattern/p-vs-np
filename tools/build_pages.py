#!/usr/bin/env python3
"""tools/build_pages.py -- Generate static GitHub Pages landing page with live SVG theorem DAG."""
from __future__ import annotations

if not __debug__:
    raise SystemExit("Refuse optimized Python: all checks must remain active.")

import argparse
from collections import Counter, defaultdict
import html
import json
from pathlib import Path
from xml.etree import ElementTree

if __package__:
    from . import sop_gate
else:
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
        x, y, w, h = (float(rect.attrib[k]) for k in ("x", "y", "width", "height"))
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
        points = [tuple(map(float, xy.split(","))) for xy in line.attrib["points"].split()]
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


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--outdir", default="_site")
    args = parser.parse_args()
    dag = json.loads(DAG_PATH.read_text(encoding="utf-8"))
    paper = (ROOT / dag["paper"]).read_text(encoding="utf-8")
    sop_gate.validate_claims(dag, paper)
    pdf_name = Path(dag["paper"]).stem + ".pdf"
    rows = []
    claims = {**dag["nodes"], **dag["open"]}
    for k, meta in claims.items():
        is_open = k in dag["open"]
        title = meta["statement"] if is_open else meta["name"]
        statement = (f'<a href="{html.escape(pdf_name)}#nameddest={html.escape(k)}">'
                     f'{html.escape(title)}</a>')
        if is_open:
            statement += "".join(f"<p>{html.escape(meta[field])}</p>"
                                 for field in ("target", "consequence") if meta.get(field))
        links = []
        for dep in meta["deps"]:
            related = claims[dep]
            name = related.get("name") or related["statement"]
            links.append(f'<li><a href="#{html.escape(dep)}">{html.escape(name)}</a></li>')
        if links:
            label = "Results used to formulate the open question" if is_open else "Prerequisites"
            statement += f"<details><summary>{label} ({len(links)})</summary><ul>{''.join(links)}</ul></details>"
        standing = "open" if is_open else meta["standing"]
        rows.append(
            f'<tr id="{html.escape(k)}"><th scope="row"><code>{html.escape(k)}</code></th>'
            f"<td>{statement}</td><td><strong>{html.escape(standing)}</strong></td></tr>"
        )

    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>{html.escape(dag['problem'])}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
figure{{overflow:auto;margin:0}}
td,th{{overflow-wrap:anywhere}}
tr:target{{outline:2px solid #2563eb}}
body{{font-family:-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;max-width:960px;margin:2rem auto;padding:0 1.2rem;color:#0f172a;line-height:1.55}}
table{{border-collapse:collapse;width:100%;margin:1.2rem 0}}
th,td{{border:1px solid #cbd5e1;padding:0.55rem 0.75rem;text-align:left}}
th{{background:#f8fafc}}
code{{background:#f1f5f9;padding:0.12rem 0.32rem;border-radius:4px}}
a.btn{{display:inline-block;padding:0.5rem 0.9rem;background:#0f172a;color:#fff;text-decoration:none;border-radius:6px;margin-right:0.6rem}}
</style></head><body>
<h1>{html.escape(dag['problem'])}</h1>
<p><a class="btn" href="{html.escape(pdf_name)}">Read the paper (PDF)</a> <a href="OPEN_STATEMENTS.txt">Read the open question (plain text with formulas)</a></p>
<h2>Theorem Dependency Graph</h2>
<figure><figcaption>Select a label to see the claim and its prerequisites. Its title opens the corresponding passage in the PDF. Dashed lines run from results to the open question they help formulate.</figcaption>{_render_svg(dag)}</figure>
<h2>Claim Standing Table</h2>
<table><thead><tr><th>Label</th><th>Statement</th><th>Standing</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
<p>Run <code>./verify_all.sh</code> from a checkout to reproduce the finite checks, build the Lean proofs and compile the paper. The open question above still requires a mathematical argument.</p>
</body></html>
"""
    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "OPEN_STATEMENTS.txt").write_bytes((ROOT / "OPEN_STATEMENTS.md").read_bytes())
    (out / "index.html").write_text(page, encoding="utf-8")
    print(f"PAGES PASS: wrote {out / 'index.html'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
