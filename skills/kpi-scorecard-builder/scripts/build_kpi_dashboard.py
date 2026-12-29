#!/usr/bin/env python3
"""
build_kpi_dashboard.py — KPI-Tree and Balanced-Scorecard dashboard generator.

Reads a JSON spec (a KPI tree and/or a Balanced Scorecard) and produces:
  1. <slug>_kpi_dashboard.xlsx  — KPI tree with live rollup formulas + RAG,
     Balanced Scorecard by the four perspectives, and a summary with chart.
  2. <slug>_kpi_dashboard.html  — interactive collapsible tree + scorecard cards.

Usage:
    python3 build_kpi_dashboard.py spec.json --outdir ./out

See references/frameworks.md for the rollup rules, RAG logic, and JSON schema.
"""

import argparse
import html
import json
import os

DEF_GREEN = 0.95
DEF_AMBER = 0.80

RAG_FILL = {"Green": "C6EFCE", "Amber": "FFEB9C", "Red": "FFC7CE", None: "FFFFFF"}
RAG_FONT = {"Green": "006100", "Amber": "9C6500", "Red": "9C0006", None: "000000"}
RAG_HEX = {"Green": "#2e7d32", "Amber": "#b8860b", "Red": "#c62828", None: "#9aa4b2"}

PERSPECTIVE_COLORS = {
    "Financial": "1F3864",
    "Customer": "2E7D32",
    "Internal Process": "7A4F01",
    "Learning & Growth": "5B2C83",
}
DEPTH_FILL = ["1F3864", "2E5496", "4472C4", "8FAADC", "BDD0EE", "DEE7F5"]


# ----------------------------------------------------------------------------
# Computation
# ----------------------------------------------------------------------------
def rag_from(att, green, amber):
    if att is None:
        return None
    if att >= green:
        return "Green"
    if att >= amber:
        return "Amber"
    return "Red"


def compute_tree(node, green, amber):
    children = node.get("children") or []
    for c in children:
        compute_tree(c, green, amber)
    rollup = node.get("rollup", "none")
    if children and rollup != "none":
        vals = [c.get("_actual") for c in children]
        if any(v is None for v in vals):
            node["_actual"] = None
        elif rollup == "sum":
            node["_actual"] = sum(vals)
        elif rollup == "diff":
            node["_actual"] = vals[0] - sum(vals[1:])
        elif rollup == "product":
            p = 1.0
            for v in vals:
                p *= v
            node["_actual"] = p
        elif rollup == "ratio":
            node["_actual"] = (vals[0] / vals[1]) if len(vals) >= 2 and vals[1] else None
        else:
            node["_actual"] = node.get("actual")
    else:
        node["_actual"] = node.get("actual")

    t = node.get("target")
    a = node["_actual"]
    node["_att"] = None
    node["_rag"] = None
    if t not in (None, 0) and a is not None:
        d = node.get("direction", "higher_better")
        att = (a / t) if d == "higher_better" else ((t / a) if a else None)
        node["_att"] = att
        node["_rag"] = rag_from(att, green, amber)


def kpi_rag(kpi, green, amber):
    a, t = kpi.get("actual"), kpi.get("target")
    if a is None or t in (None, 0):
        return None, None
    d = kpi.get("direction", "higher_better")
    att = (a / t) if d == "higher_better" else ((t / a) if a else None)
    return att, rag_from(att, green, amber)


def fmt_val(v, fmt):
    if v is None:
        return ""
    if fmt == "percent":
        return f"{v:g}%"
    if fmt == "currency":
        return f"{v:,.0f}"
    return f"{v:,.2f}".rstrip("0").rstrip(".") if isinstance(v, float) else f"{v:,}"


# ----------------------------------------------------------------------------
# Excel
# ----------------------------------------------------------------------------
def build_xlsx(path, spec, green, amber, diagram_png):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.formatting.rule import CellIsRule
    from openpyxl.chart import BarChart, Reference

    meta = spec.get("meta", {}) or {}
    TITLE = Font(bold=True, size=16, color="1F3864")
    SUB = Font(bold=True, size=12, color="1F3864")
    HEAD = Font(bold=True, color="FFFFFF")
    HEAD_FILL = PatternFill("solid", fgColor="1F3864")
    BOLD = Font(bold=True)
    ITAL = Font(italic=True, color="595959")
    thin = Side(style="thin", color="D0D0D0")
    BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
    LEFT = Alignment("left", "center", wrap_text=True)
    CENTER = Alignment("center", "center", wrap_text=True)

    wb = Workbook()

    def head(ws, row, c1, c2):
        for c in range(c1, c2 + 1):
            cell = ws.cell(row=row, column=c)
            cell.font = HEAD; cell.fill = HEAD_FILL
            cell.alignment = CENTER; cell.border = BORDER

    def rag_cond(ws, rng):
        for name in ("Green", "Amber", "Red"):
            ws.conditional_formatting.add(rng, CellIsRule(
                operator="equal", formula=[f'"{name}"'],
                fill=PatternFill("solid", fgColor=RAG_FILL[name]),
                font=Font(bold=True, color=RAG_FONT[name])))

    # ---- Read Me ----
    ws = wb.active; ws.title = "Read Me"
    ws["A1"] = meta.get("title", "KPI Dashboard"); ws["A1"].font = TITLE
    info = [("Company:", meta.get("company", "")), ("Period:", meta.get("period", "")),
            ("Author:", meta.get("author", "")), ("Date:", meta.get("date", ""))]
    r = 3
    for k, v in info:
        ws.cell(row=r, column=1, value=k).font = BOLD
        ws.cell(row=r, column=2, value=v); r += 1
    r += 1
    for line in [
        "KPI Tree: a north-star metric cascaded into drivers. Parent cells use live "
        "rollup formulas (sum/diff/product/ratio) - change a leaf and parents update.",
        "Balanced Scorecard: objectives and KPIs across Financial, Customer, Internal "
        "Process, and Learning & Growth, each RAG-scored against target.",
        f"RAG on attainment: Green >= {green:.0%}, Amber >= {amber:.0%}, else Red. "
        "Attainment = actual/target (higher-better) or target/actual (lower-better).",
        "Blank actual or target leaves status blank (template mode); fill values and "
        "the formulas and colors activate.",
    ]:
        ws.cell(row=r, column=1, value=line)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
        ws.cell(row=r, column=1).alignment = LEFT
        ws.row_dimensions[r].height = 30; r += 1
    ws.column_dimensions["A"].width = 14
    for c in "BCDEFG":
        ws.column_dimensions[c].width = 15

    tree = (spec.get("kpi_tree") or {}).get("root")

    # ---- KPI Tree ----
    if tree:
        ws = wb.create_sheet("KPI Tree")
        ws.cell(row=1, column=1, value="KPI Tree - Metric Hierarchy").font = TITLE
        hr = 3
        cols = ["Metric", "Unit", "Actual", "Target", "Attainment", "Status", "Rollup"]
        for k, lab in enumerate(cols):
            ws.cell(row=hr, column=1 + k, value=lab)
        head(ws, hr, 1, 7)

        order = []
        start = hr + 1

        def assign(node, depth):
            node["_depth"] = depth
            node["_row"] = start + len(order)
            order.append(node)
            for c in node.get("children") or []:
                assign(c, depth + 1)
        assign(tree, 0)

        for node in order:
            rr = node["_row"]
            depth = node["_depth"]
            fmt = node.get("format", "number")
            numfmt = {"percent": '0.0"%"', "currency": '#,##0', "number": '#,##0.00'}.get(fmt, '#,##0.00')
            c1 = ws.cell(row=rr, column=1, value=("   " * depth) + node["name"])
            c1.alignment = LEFT; c1.border = BORDER
            if depth <= 1:
                c1.font = BOLD
            ws.cell(row=rr, column=2, value=node.get("unit", "")).alignment = CENTER
            ws.cell(row=rr, column=2).border = BORDER

            children = node.get("children") or []
            rollup = node.get("rollup", "none")
            ac = ws.cell(row=rr, column=3)
            if children and rollup != "none":
                refs = [f"C{c['_row']}" for c in children]
                cnt = f"COUNT({','.join(refs)})"
                if rollup == "sum":
                    expr = "+".join(refs)
                elif rollup == "diff":
                    expr = f"{refs[0]}-({'+'.join(refs[1:])})" if len(refs) > 1 else refs[0]
                elif rollup == "product":
                    expr = "*".join(refs)
                elif rollup == "ratio":
                    expr = f"{refs[0]}/{refs[1]}" if len(refs) > 1 else refs[0]
                else:
                    expr = refs[0]
                # blank until at least one child has a value (clean template mode)
                ac.value = f"=IF({cnt}=0,\"\",{expr})"
            else:
                if node.get("actual") is not None:
                    ac.value = node.get("actual")
            ac.number_format = numfmt; ac.alignment = CENTER; ac.border = BORDER

            tc = ws.cell(row=rr, column=4, value=node.get("target"))
            tc.number_format = numfmt; tc.alignment = CENTER; tc.border = BORDER

            d = node.get("direction", "higher_better")
            ec = ws.cell(row=rr, column=5)
            if d == "higher_better":
                ec.value = f'=IF(OR(D{rr}="",D{rr}=0,C{rr}=""),"",IFERROR(C{rr}/D{rr},""))'
            else:
                ec.value = f'=IF(OR(C{rr}="",C{rr}=0),"",IFERROR(D{rr}/C{rr},""))'
            ec.number_format = "0%"; ec.alignment = CENTER; ec.border = BORDER

            sc = ws.cell(row=rr, column=6,
                         value=(f'=IF(E{rr}="","",IF(E{rr}>={green},"Green",'
                                f'IF(E{rr}>={amber},"Amber","Red")))'))
            sc.alignment = CENTER; sc.border = BORDER
            ws.cell(row=rr, column=7, value=rollup if children else "leaf").alignment = CENTER
            ws.cell(row=rr, column=7).border = BORDER

        last = order[-1]["_row"]
        rag_cond(ws, f"F{start}:F{last}")
        ws.column_dimensions["A"].width = 34
        for c, w in zip("BCDEFG", [10, 14, 14, 12, 10, 10]):
            ws.column_dimensions[c].width = w
        ws.freeze_panes = f"A{start}"

        if diagram_png and os.path.exists(diagram_png):
            try:
                from openpyxl.drawing.image import Image as XLImage
                img = XLImage(diagram_png)
                img.anchor = "I3"
                ws.add_image(img)
            except Exception:
                pass

    # ---- Balanced Scorecard ----
    bsc = spec.get("balanced_scorecard") or {}
    perspectives = bsc.get("perspectives") or []
    summary_rows = []  # (perspective, green, amber, red, avg_att)
    if perspectives:
        ws = wb.create_sheet("Balanced Scorecard")
        ws.cell(row=1, column=1, value="Balanced Scorecard").font = TITLE
        hr = 3
        cols = ["Objective", "Metric", "Actual", "Target", "Attainment",
                "Status", "Lead/Lag", "Owner", "Initiative"]
        for k, lab in enumerate(cols):
            ws.cell(row=hr, column=1 + k, value=lab)
        head(ws, hr, 1, 9)
        r = hr + 1
        first_data = r
        for persp in perspectives:
            pname = persp.get("name", "")
            pfill = PERSPECTIVE_COLORS.get(pname, "1F3864")
            ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=9)
            pc = ws.cell(row=r, column=1, value=pname.upper())
            pc.font = Font(bold=True, color="FFFFFF")
            pc.fill = PatternFill("solid", fgColor=pfill)
            pc.alignment = LEFT
            r += 1
            g = a_ = rd = 0
            atts = []
            for obj in persp.get("objectives", []) or []:
                oname = obj.get("objective", "")
                kpis = obj.get("kpis", []) or []
                for i, kpi in enumerate(kpis):
                    att, rag = kpi_rag(kpi, green, amber)
                    if rag == "Green": g += 1
                    elif rag == "Amber": a_ += 1
                    elif rag == "Red": rd += 1
                    if att is not None:
                        atts.append(att)
                    ws.cell(row=r, column=1, value=oname if i == 0 else "").alignment = LEFT
                    ws.cell(row=r, column=2, value=kpi.get("metric", "")).alignment = LEFT
                    unit = kpi.get("unit", "")
                    ac = ws.cell(row=r, column=3, value=kpi.get("actual"))
                    ac.alignment = CENTER
                    tc = ws.cell(row=r, column=4, value=kpi.get("target"))
                    tc.alignment = CENTER
                    d = kpi.get("direction", "higher_better")
                    ec = ws.cell(row=r, column=5)
                    if d == "higher_better":
                        ec.value = f'=IF(OR(D{r}="",D{r}=0,C{r}=""),"",IFERROR(C{r}/D{r},""))'
                    else:
                        ec.value = f'=IF(OR(C{r}="",C{r}=0),"",IFERROR(D{r}/C{r},""))'
                    ec.number_format = "0%"; ec.alignment = CENTER
                    sc = ws.cell(row=r, column=6,
                                 value=(f'=IF(E{r}="","",IF(E{r}>={green},"Green",'
                                        f'IF(E{r}>={amber},"Amber","Red")))'))
                    sc.alignment = CENTER
                    ws.cell(row=r, column=7, value=kpi.get("type", "")).alignment = CENTER
                    ws.cell(row=r, column=8, value=kpi.get("owner", "")).alignment = LEFT
                    ws.cell(row=r, column=9, value=kpi.get("initiative", "")).alignment = LEFT
                    for c in range(1, 10):
                        ws.cell(row=r, column=c).border = BORDER
                    r += 1
            summary_rows.append((pname, g, a_, rd,
                                 sum(atts) / len(atts) if atts else 0))
        rag_cond(ws, f"F{first_data}:F{r-1}")
        ws.column_dimensions["A"].width = 26
        for c, w in zip("BCDEFGHI", [26, 10, 10, 11, 9, 9, 16, 26]):
            ws.column_dimensions[c].width = w
        ws.freeze_panes = f"A{first_data}"

    # ---- Summary ----
    if perspectives:
        ws = wb.create_sheet("Summary")
        ws.cell(row=1, column=1, value="Scorecard Summary").font = TITLE
        hr = 3
        for k, lab in enumerate(["Perspective", "Green", "Amber", "Red", "Avg attainment"]):
            ws.cell(row=hr, column=1 + k, value=lab)
        head(ws, hr, 1, 5)
        for i, (pname, g, a_, rd, avg) in enumerate(summary_rows):
            rr = hr + 1 + i
            ws.cell(row=rr, column=1, value=pname).border = BORDER
            for col, val in zip((2, 3, 4), (g, a_, rd)):
                cc = ws.cell(row=rr, column=col, value=val)
                cc.alignment = CENTER; cc.border = BORDER
                cc.fill = PatternFill("solid",
                                      fgColor=RAG_FILL[{2: "Green", 3: "Amber", 4: "Red"}[col]])
            ec = ws.cell(row=rr, column=5, value=round(avg, 3))
            ec.number_format = "0%"; ec.alignment = CENTER; ec.border = BORDER
        last = hr + len(summary_rows)
        chart = BarChart()
        chart.type = "col"; chart.title = "Average attainment by perspective"
        chart.y_axis.title = "Attainment"; chart.x_axis.title = "Perspective"
        chart.height = 8; chart.width = 15
        data = Reference(ws, min_col=5, min_row=hr, max_row=last)
        cats = Reference(ws, min_col=1, min_row=hr + 1, max_row=last)
        chart.add_data(data, titles_from_data=True); chart.set_categories(cats)
        chart.legend = None
        ws.add_chart(chart, "A" + str(last + 3))
        ws.column_dimensions["A"].width = 22
        for c in "BCDE":
            ws.column_dimensions[c].width = 14

    wb.save(path)


# ----------------------------------------------------------------------------
# Graphviz diagram of the KPI tree (colored by RAG)
# ----------------------------------------------------------------------------
def render_diagram(spec, out_base, green, amber):
    tree = (spec.get("kpi_tree") or {}).get("root")
    if not tree:
        return None
    try:
        from graphviz import Digraph
    except Exception:
        return None
    g = Digraph("kpi_tree", format="png")
    g.attr(rankdir="LR", nodesep="0.2", ranksep="0.55", dpi="150")
    g.attr("node", shape="box", style="rounded,filled", fontname="Helvetica",
           fontsize="11", margin="0.12,0.07")
    counter = [0]

    def add(node, parent=None):
        nid = f"n{counter[0]}"; counter[0] += 1
        rag = node.get("_rag")
        fill = "#" + RAG_FILL.get(rag, "EEEEEE") if rag else "#" + DEPTH_FILL[min(node.get("_depth", 0), 5)]
        fontcolor = "#1a1a1a" if rag else ("#ffffff" if node.get("_depth", 0) <= 1 else "#1a1a1a")
        label = node["name"]
        a, t = node.get("_actual"), node.get("target")
        sub = ""
        if a is not None:
            sub = f"\\n{fmt_val(a, node.get('format','number'))}"
            if t is not None:
                sub += f" / {fmt_val(t, node.get('format','number'))}"
        g.node(nid, label + sub, fillcolor=fill, fontcolor=fontcolor,
               color=("#" + RAG_FONT[rag]) if rag else "#B7C3D8",
               penwidth="2.5" if rag else "1")
        if parent is not None:
            g.edge(parent, nid, color="#8a96a8")
        for c in node.get("children") or []:
            add(c, nid)
    add(tree)
    try:
        return g.render(filename=out_base, cleanup=True)
    except Exception:
        return None


# ----------------------------------------------------------------------------
# HTML dashboard
# ----------------------------------------------------------------------------
def build_html(path, spec, green, amber):
    meta = spec.get("meta", {}) or {}
    tree = (spec.get("kpi_tree") or {}).get("root")
    perspectives = (spec.get("balanced_scorecard") or {}).get("perspectives") or []

    def chip(rag, att):
        if not rag:
            return ""
        pct = f"{att*100:.0f}%" if att is not None else ""
        return f'<span class="chip" style="background:{RAG_HEX[rag]}">{rag} {pct}</span>'

    def tree_html(node):
        children = node.get("children") or []
        a, t = node.get("_actual"), node.get("target")
        fmt = node.get("format", "number")
        vt = ""
        if a is not None:
            vt = f'<span class="vt">{html.escape(fmt_val(a,fmt))}'
            if t is not None:
                vt += f' <span class="tgt">/ {html.escape(fmt_val(t,fmt))} target</span>'
            vt += "</span>"
        caret = '<span class="caret">▾</span>' if children else '<span class="leaf-dot">•</span>'
        head = (f'<div class="node" onclick="tog(this)">{caret}'
                f'<span class="lbl">{html.escape(node["name"])}</span>'
                f'{vt}{chip(node.get("_rag"), node.get("_att"))}</div>')
        if children:
            return f'<li>{head}<ul class="open">{"".join(tree_html(c) for c in children)}</ul></li>'
        return f'<li>{head}</li>'

    # RAG counts across everything
    counts = {"Green": 0, "Amber": 0, "Red": 0}

    def count_tree(n):
        if n.get("_rag") in counts:
            counts[n["_rag"]] += 1
        for c in n.get("children") or []:
            count_tree(c)
    if tree:
        count_tree(tree)

    cards = ""
    for persp in perspectives:
        pname = persp.get("name", "")
        color = "#" + PERSPECTIVE_COLORS.get(pname, "1F3864")
        rows = ""
        for obj in persp.get("objectives", []) or []:
            rows += f'<div class="obj">{html.escape(obj.get("objective",""))}</div>'
            for kpi in obj.get("kpis", []) or []:
                att, rag = kpi_rag(kpi, green, amber)
                if rag in counts:
                    counts[rag] += 1
                a, t = kpi.get("actual"), kpi.get("target")
                unit = kpi.get("unit", "")
                vt = ""
                if a is not None:
                    vt = f'{a}{unit}'
                    if t is not None:
                        vt += f' <span class="tgt">/ {t}{unit}</span>'
                meta_line = " · ".join(x for x in [kpi.get("type", ""), kpi.get("owner", "")] if x)
                rows += (f'<div class="kpi"><div class="kpi-h"><span class="kpi-name">'
                         f'{html.escape(kpi.get("metric",""))}</span>{chip(rag,att)}</div>'
                         f'<div class="kpi-v">{vt}</div>'
                         + (f'<div class="kpi-m">{html.escape(meta_line)}</div>' if meta_line else "")
                         + (f'<div class="kpi-i">{html.escape(kpi.get("initiative",""))}</div>'
                            if kpi.get("initiative") else "")
                         + '</div>')
        cards += (f'<div class="card"><div class="card-h" style="background:{color}">'
                  f'{html.escape(pname)}</div><div class="card-b">{rows}</div></div>')

    summary_chips = "".join(
        f'<span class="sumchip" style="background:{RAG_HEX[k]}">{v} {k}</span>'
        for k, v in counts.items())

    tree_section = ""
    if tree:
        tree_section = f"""
      <section class="block">
        <div class="controls"><button onclick="allOpen(true)">Expand all</button>
          <button onclick="allOpen(false)">Collapse all</button></div>
        <ul class="tree">{tree_html(tree)}</ul>
      </section>"""

    scorecard_section = ""
    if perspectives:
        scorecard_section = f'<section class="block"><h2>Balanced Scorecard</h2><div class="cards">{cards}</div></section>'

    doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(meta.get('title','KPI Dashboard'))}</title>
<style>
  *{{box-sizing:border-box}}
  body{{font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;margin:0;
        background:#f6f7f9;color:#1a1a1a}}
  header{{background:#1F3864;color:#fff;padding:18px 26px}}
  header .kicker{{text-transform:uppercase;letter-spacing:.08em;font-size:11px;opacity:.8}}
  header h1{{margin:4px 0 0;font-size:20px}}
  header .meta{{font-size:13px;opacity:.9;margin-top:4px}}
  .sum{{margin-top:10px}}
  .sumchip{{color:#fff;font-weight:700;font-size:12px;padding:3px 10px;border-radius:12px;margin-right:6px}}
  .block{{background:#fff;margin:20px 26px;padding:16px 20px;border-radius:10px;
          box-shadow:0 1px 3px rgba(0,0,0,.08)}}
  h2{{font-size:14px;text-transform:uppercase;letter-spacing:.06em;color:#1F3864;margin:0 0 12px}}
  ul.tree,ul.tree ul{{list-style:none;margin:0;padding-left:22px;border-left:1px solid #d7dbe2}}
  ul.tree{{border-left:none;padding-left:0}}
  li{{margin:3px 0}}
  .node{{display:inline-flex;align-items:center;gap:8px;cursor:pointer;padding:5px 10px;
         border-radius:7px;background:#eef1f6;margin:2px 0}}
  .node:hover{{background:#e2e8f3}}
  .lbl{{font-weight:600}}
  .vt{{font-size:12px;color:#333}}
  .tgt{{color:#888}}
  .caret{{width:12px;color:#1F3864}}
  .leaf-dot{{width:12px;color:#9aa4b2}}
  ul.closed{{display:none}}
  .chip{{color:#fff;font-size:11px;font-weight:700;padding:1px 8px;border-radius:10px}}
  .controls{{margin-bottom:10px}}
  .controls button{{font-size:12px;border:1px solid #cbd5e1;background:#fff;border-radius:6px;
                    padding:4px 10px;cursor:pointer;margin-right:6px}}
  .cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}}
  .card{{border:1px solid #e6e8ee;border-radius:10px;overflow:hidden}}
  .card-h{{color:#fff;font-weight:700;padding:8px 12px;font-size:13px}}
  .card-b{{padding:10px 12px}}
  .obj{{font-weight:700;font-size:12px;color:#444;margin:8px 0 4px;text-transform:uppercase;
        letter-spacing:.04em}}
  .kpi{{border-top:1px solid #eee;padding:7px 0}}
  .kpi-h{{display:flex;justify-content:space-between;align-items:center;gap:8px}}
  .kpi-name{{font-weight:600;font-size:13px}}
  .kpi-v{{font-size:13px;margin-top:2px}}
  .kpi-m{{font-size:11px;color:#777;margin-top:2px}}
  .kpi-i{{font-size:12px;color:#555;font-style:italic;margin-top:2px}}
</style></head>
<body>
<header>
  <div class="kicker">KPI tree · balanced scorecard</div>
  <h1>{html.escape(meta.get('title','KPI Dashboard'))}</h1>
  <div class="meta">{html.escape(meta.get('company',''))} · {html.escape(meta.get('period',''))}</div>
  <div class="sum">{summary_chips}</div>
</header>
{tree_section}
{scorecard_section}
<script>
  function tog(el){{var ul=el.parentNode.querySelector(':scope > ul');if(!ul)return;
    ul.classList.toggle('closed');var c=el.querySelector('.caret');
    if(c)c.textContent=ul.classList.contains('closed')?'▸':'▾';}}
  function allOpen(o){{document.querySelectorAll('ul.tree ul').forEach(function(u){{u.classList.toggle('closed',!o);}});
    document.querySelectorAll('.caret').forEach(function(c){{c.textContent=o?'▾':'▸';}});}}
</script>
</body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)


# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Build KPI-tree and Balanced-Scorecard dashboard.")
    ap.add_argument("spec")
    ap.add_argument("--outdir", default=".")
    args = ap.parse_args()

    with open(args.spec, "r", encoding="utf-8") as f:
        spec = json.load(f)

    settings = spec.get("settings", {}) or {}
    green = settings.get("rag_green", DEF_GREEN)
    amber = settings.get("rag_amber", DEF_AMBER)

    tree = (spec.get("kpi_tree") or {}).get("root")
    if tree:
        compute_tree(tree, green, amber)

    meta = spec.get("meta", {}) or {}
    base = meta.get("title") or meta.get("company") or "kpi_dashboard"
    slug = "".join(c if c.isalnum() else "_" for c in base).strip("_") or "kpi_dashboard"
    os.makedirs(args.outdir, exist_ok=True)
    xlsx_path = os.path.join(args.outdir, f"{slug}_kpi_dashboard.xlsx")
    html_path = os.path.join(args.outdir, f"{slug}_kpi_dashboard.html")
    diagram = render_diagram(spec, os.path.join(args.outdir, f"{slug}_kpi_diagram"),
                             green, amber)

    build_xlsx(xlsx_path, spec, green, amber, diagram)
    build_html(html_path, spec, green, amber)

    print("Wrote:")
    for p in (xlsx_path, html_path):
        print("  " + p)
    if diagram:
        print("  " + diagram + " (embedded in the workbook)")
    if tree:
        print(f"\nKPI tree root: {tree['name']} = "
              f"{fmt_val(tree.get('_actual'), tree.get('format','number'))} "
              f"(target {fmt_val(tree.get('target'), tree.get('format','number'))}) "
              f"-> {tree.get('_rag')}")
    for persp in (spec.get("balanced_scorecard") or {}).get("perspectives", []) or []:
        n = sum(len(o.get("kpis", []) or []) for o in persp.get("objectives", []) or [])
        print(f"  {persp.get('name'):<20} {n} KPIs")


if __name__ == "__main__":
    main()
