#!/usr/bin/env python3
"""
build_issue_tree.py — Issue-Tree / MECE Decomposer generator.

Reads a JSON tree describing a problem decomposition and produces:
  1. <slug>_tree.html          — interactive, collapsible tree with priority
                                  badges and a "test first" side panel.
  2. <slug>_issue_tree.xlsx    — indented outline + prioritized workplan +
                                  MECE audit.
  3. <slug>_analysis_plan.docx — problem, rendered tree diagram, MECE audit,
                                  prioritized workplan, next steps.

Usage:
    python3 build_issue_tree.py tree.json --outdir ./out

See references/frameworks.md for the scoring model and JSON schema.
"""

import argparse
import html
import json
import os

# priority tier thresholds (0-100)
TIER_HIGH = 60
TIER_MID = 30
TIER_COLORS = {"high": "C6EFCE", "mid": "FFEB9C", "low": "E7E6E6"}
TIER_FONT = {"high": "006100", "mid": "9C6500", "low": "595959"}
DEPTH_FILL = ["1F3864", "2E5496", "4472C4", "8FAADC", "BDD0EE", "DEE7F5"]


# ----------------------------------------------------------------------------
# Traversal / computation
# ----------------------------------------------------------------------------
def score_node(node):
    i, c, e = node.get("impact"), node.get("confidence"), node.get("ease")
    if i is None or c is None or e is None:
        return None
    ice = i * c * e
    return {"impact": i, "confidence": c, "ease": e,
            "ice": ice, "priority": ice / 125 * 100}


def tier(priority):
    if priority >= TIER_HIGH:
        return "high"
    if priority >= TIER_MID:
        return "mid"
    return "low"


def walk(node, depth=0, path=None, scored=None, flags=None, parents=None):
    path = path or []
    scored = scored if scored is not None else []
    flags = flags if flags is not None else []
    parents = parents if parents is not None else []
    node["_depth"] = depth
    here = path + [node["label"]]
    node["_path"] = " > ".join(here)
    s = score_node(node)
    node["_score"] = s
    if s:
        scored.append(node)
    children = node.get("children", []) or []
    if children:
        parents.append(node)
        if not node.get("mece_basis"):
            flags.append(("no_basis", node["_path"]))
        if len(children) == 1:
            flags.append(("single_child", node["_path"]))
        if len(children) > 6:
            flags.append(("too_wide", node["_path"], len(children)))
        for ch in children:
            walk(ch, depth + 1, here, scored, flags, parents)
    return scored, flags, parents


# ----------------------------------------------------------------------------
# HTML
# ----------------------------------------------------------------------------
def render_html(path, spec, scored):
    meta = spec.get("meta", {}) or {}
    root = spec["root"]
    title = meta.get("title", "Issue Tree")
    problem = meta.get("problem", root.get("label", ""))
    ttype = meta.get("tree_type", "why")

    def node_html(node):
        s = node.get("_score")
        badge = ""
        if s:
            t = tier(s["priority"])
            badge = (f'<span class="badge {t}">P{ s["priority"]:.0f} '
                     f'· I{s["impact"]}·C{s["confidence"]}·E{s["ease"]}</span>')
        hyp = node.get("hypothesis")
        hyp_html = f'<div class="hyp">{html.escape(hyp)}</div>' if hyp else ""
        basis = node.get("mece_basis")
        basis_html = (f'<span class="basis">split by: {html.escape(basis)}</span>'
                      if basis else "")
        children = node.get("children", []) or []
        depth = node.get("_depth", 0)
        caret = '<span class="caret">▸</span>' if children else '<span class="leaf-dot">•</span>'
        label = html.escape(node["label"])
        li_open = f'<li class="depth{min(depth,5)}">'
        head = (f'<div class="node" onclick="tog(this)">{caret}'
                f'<span class="lbl">{label}</span>{badge}{basis_html}{hyp_html}</div>')
        if children:
            kids = "".join(node_html(c) for c in children)
            return f'{li_open}{head}<ul class="open">{kids}</ul></li>'
        return f'{li_open}{head}</li>'

    top = sorted(scored, key=lambda n: n["_score"]["priority"], reverse=True)[:6]
    panel_rows = "".join(
        f'<li><span class="pri {tier(n["_score"]["priority"])}">'
        f'{n["_score"]["priority"]:.0f}</span>'
        f'<div><b>{html.escape(n["label"])}</b>'
        f'<div class="ppath">{html.escape(n["_path"])}</div>'
        + (f'<div class="phyp">{html.escape(n.get("hypothesis",""))}</div>'
           if n.get("hypothesis") else "")
        + '</div></li>'
        for n in top)

    tree_html = node_html(root)

    doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ font-family: -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif;
         margin: 0; color: #1a1a1a; background: #f6f7f9; }}
  header {{ background: #1F3864; color: #fff; padding: 18px 26px; }}
  header .kicker {{ text-transform: uppercase; letter-spacing: .08em; font-size: 11px;
                    opacity: .8; }}
  header h1 {{ margin: 4px 0 0; font-size: 20px; font-weight: 700; }}
  header .problem {{ margin-top: 6px; font-size: 14px; opacity: .95; }}
  .wrap {{ display: flex; gap: 20px; padding: 22px 26px; align-items: flex-start;
           flex-wrap: wrap; }}
  .treecol {{ flex: 3 1 520px; min-width: 340px; background: #fff; border-radius: 10px;
              padding: 16px 20px; box-shadow: 0 1px 3px rgba(0,0,0,.08); }}
  .panel {{ flex: 1 1 260px; min-width: 240px; background: #fff; border-radius: 10px;
            padding: 16px 18px; box-shadow: 0 1px 3px rgba(0,0,0,.08); }}
  .panel h2 {{ font-size: 13px; text-transform: uppercase; letter-spacing: .06em;
               color: #1F3864; margin: 0 0 10px; }}
  .panel ul {{ list-style: none; margin: 0; padding: 0; }}
  .panel li {{ display: flex; gap: 10px; padding: 9px 0; border-top: 1px solid #eee;
               align-items: flex-start; }}
  .pri {{ flex: 0 0 34px; height: 34px; border-radius: 8px; font-weight: 700;
          display: flex; align-items: center; justify-content: center; font-size: 13px; }}
  .ppath {{ font-size: 11px; color: #777; margin-top: 2px; }}
  .phyp {{ font-size: 12px; color: #444; margin-top: 3px; font-style: italic; }}
  ul.tree, ul.tree ul {{ list-style: none; margin: 0; padding-left: 22px;
                         border-left: 1px solid #d7dbe2; }}
  ul.tree {{ border-left: none; padding-left: 0; }}
  li {{ margin: 3px 0; }}
  .node {{ display: inline-block; cursor: pointer; padding: 5px 9px; border-radius: 7px;
           background: #eef1f6; margin: 2px 0; }}
  .node:hover {{ background: #e2e8f3; }}
  .lbl {{ font-weight: 600; }}
  .caret {{ display: inline-block; width: 14px; color: #1F3864; transition: transform .15s; }}
  .caret.closed {{ transform: rotate(0deg); }}
  .leaf-dot {{ display:inline-block; width:14px; color:#9aa4b2; }}
  ul.closed {{ display: none; }}
  .badge {{ font-size: 11px; font-weight: 700; padding: 1px 7px; border-radius: 10px;
            margin-left: 8px; }}
  .basis {{ font-size: 11px; color: #6b7280; margin-left: 8px; font-style: italic; }}
  .hyp {{ font-size: 12px; color: #374151; margin: 3px 0 0 22px; font-style: italic; }}
  .badge.high, .pri.high {{ background: #{TIER_COLORS['high']}; color: #{TIER_FONT['high']}; }}
  .badge.mid, .pri.mid {{ background: #{TIER_COLORS['mid']}; color: #{TIER_FONT['mid']}; }}
  .badge.low, .pri.low {{ background: #{TIER_COLORS['low']}; color: #{TIER_FONT['low']}; }}
  .controls {{ margin-bottom: 10px; }}
  .controls button {{ font-size: 12px; border: 1px solid #cbd5e1; background: #fff;
                      border-radius: 6px; padding: 4px 10px; cursor: pointer; margin-right: 6px; }}
  .legend {{ font-size: 11px; color: #6b7280; margin-top: 14px; }}
</style></head>
<body>
<header>
  <div class="kicker">{html.escape(ttype)}-tree · MECE issue tree</div>
  <h1>{html.escape(title)}</h1>
  <div class="problem">{html.escape(problem)}</div>
</header>
<div class="wrap">
  <div class="treecol">
    <div class="controls">
      <button onclick="allOpen(true)">Expand all</button>
      <button onclick="allOpen(false)">Collapse all</button>
    </div>
    <ul class="tree">{tree_html}</ul>
    <div class="legend">Badge P = ICE priority (0-100); I·C·E = Impact·Confidence·Ease (1-5).
      Green ≥ {TIER_HIGH}, amber ≥ {TIER_MID}, grey below.</div>
  </div>
  <div class="panel">
    <h2>Test these first</h2>
    <ul>{panel_rows or '<li>No scored branches yet.</li>'}</ul>
  </div>
</div>
<script>
  function tog(el) {{
    var ul = el.parentNode.querySelector(':scope > ul');
    if (!ul) return;
    ul.classList.toggle('closed');
    var c = el.querySelector('.caret');
    if (c) c.textContent = ul.classList.contains('closed') ? '▸' : '▾';
  }}
  function allOpen(open) {{
    document.querySelectorAll('ul.tree ul').forEach(function(ul){{
      ul.classList.toggle('closed', !open);
    }});
    document.querySelectorAll('.caret').forEach(function(c){{
      c.textContent = open ? '▾' : '▸';
    }});
  }}
  // start expanded
  document.querySelectorAll('.caret').forEach(function(c){{ c.textContent='▾'; }});
</script>
</body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)


# ----------------------------------------------------------------------------
# Graphviz diagram (for the Word doc)
# ----------------------------------------------------------------------------
def render_diagram(spec, out_base):
    try:
        from graphviz import Digraph
    except Exception:
        return None
    g = Digraph("issue_tree", format="png")
    g.attr(rankdir="LR", splines="ortho", nodesep="0.18", ranksep="0.55", dpi="150")
    g.attr("node", shape="box", style="rounded,filled", fontname="Helvetica",
           fontsize="11", margin="0.12,0.07", color="#B7C3D8")
    counter = [0]

    def add(node, parent_id=None):
        nid = f"n{counter[0]}"; counter[0] += 1
        depth = node.get("_depth", 0)
        fill = "#" + DEPTH_FILL[min(depth, len(DEPTH_FILL) - 1)]
        fontcolor = "#ffffff" if depth <= 1 else "#1a1a1a"
        label = node["label"]
        # wrap long labels
        words, lines, cur = label.split(), [], ""
        for w in words:
            if len(cur) + len(w) + 1 > 22:
                lines.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        if cur:
            lines.append(cur)
        disp = "\\n".join(lines)
        s = node.get("_score")
        pen = "1"
        if s:
            t = tier(s["priority"])
            disp += f"\\nP{s['priority']:.0f}"
            g.node(nid, disp, fillcolor=fill, fontcolor=fontcolor,
                   color="#" + TIER_FONT[t], penwidth="3")
        else:
            g.node(nid, disp, fillcolor=fill, fontcolor=fontcolor)
        if parent_id is not None:
            g.edge(parent_id, nid, color="#8a96a8")
        for ch in node.get("children", []) or []:
            add(ch, nid)

    add(spec["root"])
    try:
        rendered = g.render(filename=out_base, cleanup=True)
        return rendered
    except Exception:
        return None


# ----------------------------------------------------------------------------
# Excel
# ----------------------------------------------------------------------------
def build_xlsx(path, spec, scored, flags, parents):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

    meta = spec.get("meta", {}) or {}
    TITLE = Font(bold=True, size=16, color="1F3864")
    SUB = Font(bold=True, size=12, color="1F3864")
    HEAD = Font(bold=True, color="FFFFFF")
    HEAD_FILL = PatternFill("solid", fgColor="1F3864")
    BOLD = Font(bold=True)
    ITAL = Font(italic=True, color="595959")
    thin = Side(style="thin", color="D0D0D0")
    BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
    LEFT = Alignment(horizontal="left", vertical="top", wrap_text=True)
    CENTER = Alignment(horizontal="center", vertical="center")

    wb = Workbook()

    def head(ws, row, c1, c2):
        for col in range(c1, c2 + 1):
            cc = ws.cell(row=row, column=col)
            cc.font = HEAD; cc.fill = HEAD_FILL; cc.alignment = CENTER; cc.border = BORDER

    # Read Me
    ws = wb.active; ws.title = "Read Me"
    ws["A1"] = meta.get("title", "Issue Tree"); ws["A1"].font = TITLE
    info = [("Problem:", meta.get("problem", "")),
            ("Tree type:", f"{meta.get('tree_type','why')}-tree"),
            ("Author:", meta.get("author", "")),
            ("Date:", meta.get("date", ""))]
    r = 3
    for k, v in info:
        ws.cell(row=r, column=1, value=k).font = BOLD
        ws.cell(row=r, column=2, value=v); r += 1
    r += 1
    for line in [
        "Tabs: Tree Outline (the full decomposition), Prioritized Workplan "
        "(scored branches ranked by ICE), MECE Audit (each split's basis and flags).",
        "ICE priority = Impact x Confidence x Ease (each 1-5), scaled to 0-100. "
        "Start analysis at the top of the workplan.",
        "MECE = mutually exclusive (no overlap) and collectively exhaustive (no gaps) "
        "at every split.",
    ]:
        ws.cell(row=r, column=1, value=line)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
        ws.cell(row=r, column=1).alignment = LEFT
        ws.row_dimensions[r].height = 30; r += 1
    ws.column_dimensions["A"].width = 16
    for c in "BCDEF":
        ws.column_dimensions[c].width = 16

    # Tree Outline
    ws = wb.create_sheet("Tree Outline")
    ws.cell(row=1, column=1, value="Decomposition Outline").font = TITLE
    hr = 3
    for k, lab in enumerate(["Branch (indented)", "Split basis", "Hypothesis",
                             "Impact", "Conf", "Ease", "Priority"]):
        ws.cell(row=hr, column=1 + k, value=lab)
    head(ws, hr, 1, 7)
    row = [hr + 1]

    def emit(node):
        depth = node.get("_depth", 0)
        rr = row[0]
        c1 = ws.cell(row=rr, column=1, value=("    " * depth) + node["label"])
        c1.alignment = LEFT; c1.border = BORDER
        if depth <= 1:
            c1.font = BOLD
        ws.cell(row=rr, column=2, value=node.get("mece_basis", "")).alignment = LEFT
        ws.cell(row=rr, column=2).border = BORDER
        ws.cell(row=rr, column=3, value=node.get("hypothesis", "")).alignment = LEFT
        ws.cell(row=rr, column=3).border = BORDER
        s = node.get("_score")
        if s:
            for col, key in zip((4, 5, 6), ("impact", "confidence", "ease")):
                cc = ws.cell(row=rr, column=col, value=s[key]); cc.alignment = CENTER
                cc.border = BORDER
            pc = ws.cell(row=rr, column=7, value=round(s["priority"], 0))
            pc.alignment = CENTER; pc.border = BORDER
            t = tier(s["priority"])
            pc.fill = PatternFill("solid", fgColor=TIER_COLORS[t])
            pc.font = Font(bold=True, color=TIER_FONT[t])
        else:
            for col in (4, 5, 6, 7):
                ws.cell(row=rr, column=col).border = BORDER
        row[0] += 1
        for ch in node.get("children", []) or []:
            emit(ch)

    emit(spec["root"])
    ws.column_dimensions["A"].width = 42
    ws.column_dimensions["B"].width = 26
    ws.column_dimensions["C"].width = 46
    for c in "DEFG":
        ws.column_dimensions[c].width = 9

    # Prioritized Workplan
    ws = wb.create_sheet("Prioritized Workplan")
    ws.cell(row=1, column=1, value="Prioritized Analysis Workplan").font = TITLE
    hr = 3
    for k, lab in enumerate(["Rank", "Branch", "Path", "Hypothesis", "Impact",
                             "Conf", "Ease", "Priority", "Data needed", "Owner"]):
        ws.cell(row=hr, column=1 + k, value=lab)
    head(ws, hr, 1, 10)
    ranked = sorted(scored, key=lambda n: n["_score"]["priority"], reverse=True)
    for i, n in enumerate(ranked):
        rr = hr + 1 + i
        s = n["_score"]
        vals = [i + 1, n["label"], n["_path"], n.get("hypothesis", ""),
                s["impact"], s["confidence"], s["ease"], round(s["priority"], 0),
                n.get("data_needed", ""), n.get("owner", "")]
        for k, v in enumerate(vals):
            cc = ws.cell(row=rr, column=1 + k, value=v)
            cc.border = BORDER
            cc.alignment = CENTER if k in (0, 4, 5, 6, 7) else LEFT
        pc = ws.cell(row=rr, column=8)
        t = tier(s["priority"])
        pc.fill = PatternFill("solid", fgColor=TIER_COLORS[t])
        pc.font = Font(bold=True, color=TIER_FONT[t])
    for c, w in zip("ABCDEFGHIJ", [6, 26, 34, 44, 8, 7, 7, 9, 34, 14]):
        ws.column_dimensions[c].width = w

    # MECE Audit
    ws = wb.create_sheet("MECE Audit")
    ws.cell(row=1, column=1, value="MECE Audit").font = TITLE
    hr = 3
    for k, lab in enumerate(["Split (parent)", "Basis", "# children", "Structural flag"]):
        ws.cell(row=hr, column=1 + k, value=lab)
    head(ws, hr, 1, 4)
    flag_by_path = {}
    for fl in flags:
        flag_by_path.setdefault(fl[1], [])
        if fl[0] == "no_basis":
            flag_by_path[fl[1]].append("no split basis stated")
        elif fl[0] == "single_child":
            flag_by_path[fl[1]].append("only one child (not a split)")
        elif fl[0] == "too_wide":
            flag_by_path[fl[1]].append(f"{fl[2]} children (possible mixed basis)")
    for i, p in enumerate(parents):
        rr = hr + 1 + i
        ws.cell(row=rr, column=1, value=p["_path"]).alignment = LEFT
        ws.cell(row=rr, column=2, value=p.get("mece_basis", "")).alignment = LEFT
        ws.cell(row=rr, column=3, value=len(p.get("children", []) or [])).alignment = CENTER
        fl = "; ".join(flag_by_path.get(p["_path"], [])) or "ok"
        fc = ws.cell(row=rr, column=4, value=fl); fc.alignment = LEFT
        if fl != "ok":
            fc.fill = PatternFill("solid", fgColor="FFEB9C")
        for col in range(1, 5):
            ws.cell(row=rr, column=col).border = BORDER
    ws.cell(row=hr + len(parents) + 2, column=1,
            value="Structural flags are hints, not verdicts. The semantic MECE check "
                  "(overlap and gaps) is a human judgment.").font = ITAL
    for c, w in zip("ABCD", [40, 40, 10, 40]):
        ws.column_dimensions[c].width = w

    wb.save(path)


# ----------------------------------------------------------------------------
# Word
# ----------------------------------------------------------------------------
def build_docx(path, spec, scored, flags, parents, diagram_png):
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    meta = spec.get("meta", {}) or {}
    NAVY = RGBColor(0x1F, 0x38, 0x64)
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    def heading(text, size=14):
        p = doc.add_paragraph()
        run = p.add_run(text); run.bold = True
        run.font.size = Pt(size); run.font.color.rgb = NAVY
        return p

    title = doc.add_paragraph()
    tr = title.add_run(meta.get("title", "Issue Tree"))
    tr.bold = True; tr.font.size = Pt(20); tr.font.color.rgb = NAVY
    sub = doc.add_paragraph()
    sr = sub.add_run(f"{meta.get('tree_type','why')}-tree analysis plan   |   "
                     f"{meta.get('author','')}   |   {meta.get('date','')}")
    sr.italic = True; sr.font.size = Pt(9); sr.font.color.rgb = RGBColor(0x59, 0x59, 0x59)

    heading("Problem", 13)
    doc.add_paragraph(meta.get("problem", spec["root"].get("label", "")))

    heading("Issue tree", 13)
    if diagram_png and os.path.exists(diagram_png):
        doc.add_picture(diagram_png, width=Inches(6.5))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        doc.add_paragraph("(Tree diagram unavailable; see the HTML tree and the "
                          "Excel outline for the full decomposition.)")

    heading("MECE audit", 13)
    flagged = [p for p in parents
               if any(f[1] == p["_path"] for f in flags)]
    if flagged:
        doc.add_paragraph("Splits to review for MECE (structural hints):")
        for p in flagged:
            issues = []
            for f in flags:
                if f[1] != p["_path"]:
                    continue
                if f[0] == "no_basis":
                    issues.append("no split basis stated")
                elif f[0] == "single_child":
                    issues.append("only one child (not a real split)")
                elif f[0] == "too_wide":
                    issues.append(f"{f[2]} children (possible mixed basis)")
            doc.add_paragraph(f"{p['_path']}: {'; '.join(issues)}", style="List Bullet")
    else:
        doc.add_paragraph("No structural flags. Each split states a basis and has a "
                          "sensible branch count. Confirm no overlaps or gaps by eye.")

    heading("Prioritized workplan", 13)
    doc.add_paragraph("Branches ranked by ICE priority (Impact x Confidence x Ease). "
                      "Start at the top.")
    ranked = sorted(scored, key=lambda n: n["_score"]["priority"], reverse=True)
    if ranked:
        t = doc.add_table(rows=1, cols=6)
        t.style = "Light Grid Accent 1"
        for i, h in enumerate(["#", "Branch", "Hypothesis", "I·C·E", "Priority", "Owner"]):
            t.rows[0].cells[i].text = h
        for i, n in enumerate(ranked):
            s = n["_score"]
            cells = t.add_row().cells
            cells[0].text = str(i + 1)
            cells[1].text = n["label"]
            cells[2].text = n.get("hypothesis", "")
            cells[3].text = f"{s['impact']}·{s['confidence']}·{s['ease']}"
            cells[4].text = f"{s['priority']:.0f}"
            cells[5].text = n.get("owner", "")
    else:
        doc.add_paragraph("No branches scored yet. Add Impact/Confidence/Ease to the "
                          "branches worth testing.")

    heading("Next steps", 13)
    top = ranked[:3]
    if top:
        names = ", ".join(n["label"] for n in top)
        doc.add_paragraph(
            f"Assign owners and pull data for the top branches ({names}) first; they "
            "carry the highest impact-confidence-ease. Confirm or kill each hypothesis "
            "with data before expanding the tree further.", style="List Bullet")
    doc.add_paragraph("Re-run the tree as evidence comes in: prune branches the data "
                      "clears, and deepen the branch that proves to be the driver.",
                      style="List Bullet")
    doc.add_paragraph("Validate every split by eye for overlaps and gaps; the structural "
                      "flags above do not catch semantic MECE errors.", style="List Bullet")

    doc.save(path)


# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Build issue-tree outputs.")
    ap.add_argument("spec")
    ap.add_argument("--outdir", default=".")
    args = ap.parse_args()

    with open(args.spec, "r", encoding="utf-8") as f:
        spec = json.load(f)

    scored, flags, parents = walk(spec["root"])

    meta = spec.get("meta", {}) or {}
    title = meta.get("title", "issue_tree")
    slug = "".join(c if c.isalnum() else "_" for c in title).strip("_") or "issue_tree"
    os.makedirs(args.outdir, exist_ok=True)

    html_path = os.path.join(args.outdir, f"{slug}_tree.html")
    xlsx_path = os.path.join(args.outdir, f"{slug}_issue_tree.xlsx")
    docx_path = os.path.join(args.outdir, f"{slug}_analysis_plan.docx")
    diagram_base = os.path.join(args.outdir, f"{slug}_diagram")

    render_html(html_path, spec, scored)
    diagram_png = render_diagram(spec, diagram_base)
    build_xlsx(xlsx_path, spec, scored, flags, parents)
    build_docx(docx_path, spec, scored, flags, parents, diagram_png)

    print("Wrote:")
    for p in (html_path, xlsx_path, docx_path):
        print("  " + p)
    if diagram_png:
        print("  " + diagram_png + " (embedded in the Word doc)")
    print(f"\nScored branches: {len(scored)} | parents: {len(parents)} | "
          f"structural flags: {len(flags)}")
    if scored:
        print("\nTop branches to test:")
        for n in sorted(scored, key=lambda x: x['_score']['priority'], reverse=True)[:5]:
            s = n["_score"]
            print(f"  P{s['priority']:>3.0f}  {n['_path']}")


if __name__ == "__main__":
    main()
