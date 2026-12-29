#!/usr/bin/env python3
"""
build_decision_tree.py (Decision Tree with Expected Value generator)

Reads a JSON spec describing a decision tree (decision nodes, chance nodes,
terminal nodes) and produces:

  1. <slug>_diagram.png   (graphviz)      decision tree diagram, EV on every
                                           node, optimal branch in bold green.
  2. <slug>.xlsx          (openpyxl)      Read Me, Node Table, Recommendation,
                                           Diagram sheets.
  3. <slug>.html          (self contained) nested tree view with EVs, the
                                           optimal path highlighted, and the
                                           recommendation.
  4. <slug>.docx          (python-docx)   recommendation, assumptions, the
                                           diagram, and the node table.

Usage:
    python3 build_decision_tree.py spec.json --outdir OUT
    python3 build_decision_tree.py --template > spec.json

See references/frameworks.md for the JSON schema and the expected value
math (decision, chance, terminal nodes; backward induction).
"""

import argparse
import base64
import itertools
import textwrap
import json
import os
import re
import sys
from datetime import date

# ----------------------------------------------------------------------------
# Style constants
# ----------------------------------------------------------------------------
NAVY_HEX = "1F3864"
GREEN_HEX = "2E7D32"
GRAY_HEX = "6B6B6B"

# graphviz needs a leading "#" on hex colors, or it treats them as (unknown)
# X11 color names and silently falls back to black.
NAVY_GV = f"#{NAVY_HEX}"
GREEN_GV = f"#{GREEN_HEX}"
GRAY_GV = f"#{GRAY_HEX}"

CURRENCY_SYMBOLS = {"USD": "$", "EUR": "€", "GBP": "£", "JPY": "¥"}

try:
    import graphviz  # noqa: F401
    GRAPHVIZ_AVAILABLE = True
except ImportError:
    GRAPHVIZ_AVAILABLE = False

try:
    from PIL import Image as PILImage  # noqa: F401
    PILLOW_AVAILABLE = True
except ImportError:
    PILLOW_AVAILABLE = False


# ----------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------
def format_currency(value, currency="USD"):
    symbol = CURRENCY_SYMBOLS.get(currency, "")
    value = float(value or 0)
    sign = "-" if value < 0 else ""
    return f"{sign}{symbol}{abs(value):,.0f}"


def slugify(text):
    text = re.sub(r"[^A-Za-z0-9]+", "_", text or "").strip("_")
    return text.lower() or "decision_tree"


def html_escape(text):
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def wrap_label(text, width=22):
    """Wrap a diagram label onto multiple lines so wide trees stay readable."""
    return "\n".join(textwrap.wrap(str(text), width=width)) or str(text)


# ----------------------------------------------------------------------------
# Core expected value engine (backward induction, bottom up)
# ----------------------------------------------------------------------------
def compute_ev(node, warnings):
    """
    Recursively compute the expected value of a node and annotate it in
    place with "_ev" (float). Decision nodes are also annotated with
    "_chosen" (the label of the best option). Returns the node's EV.
    """
    ntype = node.get("type")

    if ntype == "terminal":
        ev = float(node.get("value", 0) or 0)
        node["_ev"] = ev
        return ev

    if ntype == "chance":
        total = 0.0
        prob_sum = 0.0
        for outcome in node.get("outcomes", []):
            prob = float(outcome.get("prob", 0) or 0)
            prob_sum += prob
            cost = float(outcome.get("cost", 0) or 0)
            child_ev = compute_ev(outcome["node"], warnings)
            outcome_ev = child_ev - cost
            outcome["_ev"] = outcome_ev
            total += prob * outcome_ev
        if abs(prob_sum - 1.0) > 0.01:
            warnings.append(
                f"Chance node \"{node.get('label', '(unnamed)')}\" outcome "
                f"probabilities sum to {prob_sum:.3f}, not 1.0. Check the spec."
            )
        node["_ev"] = total
        return total

    if ntype == "decision":
        best_ev = None
        best_option = None
        for option in node.get("options", []):
            cost = float(option.get("cost", 0) or 0)
            child_ev = compute_ev(option["node"], warnings)
            option_ev = child_ev - cost
            option["_ev"] = option_ev
            if best_ev is None or option_ev > best_ev:
                best_ev = option_ev
                best_option = option
        node["_ev"] = best_ev if best_ev is not None else 0.0
        node["_chosen"] = best_option.get("label") if best_option else None
        return node["_ev"]

    raise ValueError(f"Unknown node type \"{ntype}\". Expected decision, chance, or terminal.")


def mark_optimal(node, on_path=True):
    """
    Flag every node reachable under the optimal strategy. At a decision
    node, only the chosen option's branch is marked. At a chance node,
    every outcome is marked (you cannot choose the outcome, only whether
    to enter the gamble), so the whole subtree under an on-path chance
    node is part of the optimal strategy.
    """
    node["_on_optimal"] = node.get("_on_optimal", False) or on_path
    ntype = node.get("type")

    if ntype == "decision":
        chosen_label = node.get("_chosen")
        for option in node.get("options", []):
            option_on = bool(on_path and option.get("label") == chosen_label)
            option["_on_optimal"] = option.get("_on_optimal", False) or option_on
            mark_optimal(option["node"], option_on)
    elif ntype == "chance":
        for outcome in node.get("outcomes", []):
            outcome["_on_optimal"] = outcome.get("_on_optimal", False) or on_path
            mark_optimal(outcome["node"], on_path)


def flatten(node, rows, path=(), chosen=None, prob=None, cost=None):
    """Walk the tree and build one row per node for the node table."""
    label = node.get("label", "(unnamed)")
    ntype = node.get("type")
    full_path = path + (label,)
    rows.append(
        {
            "path": " > ".join(full_path),
            "label": label,
            "type": ntype,
            "ev": node.get("_ev", 0.0),
            "chosen": chosen,
            "probability": prob,
            "cost": cost,
        }
    )
    if ntype == "decision":
        chosen_label = node.get("_chosen")
        for option in node.get("options", []):
            is_chosen = option.get("label") == chosen_label
            flatten(
                option["node"], rows, full_path,
                chosen=is_chosen, prob=None, cost=float(option.get("cost", 0) or 0),
            )
    elif ntype == "chance":
        for outcome in node.get("outcomes", []):
            flatten(
                outcome["node"], rows, full_path,
                chosen=None, prob=float(outcome.get("prob", 0) or 0),
                cost=float(outcome.get("cost", 0) or 0),
            )


def get_recommendation(root):
    if root.get("type") == "decision":
        return root.get("_chosen"), root.get("_ev", 0.0)
    return root.get("label", "(root)"), root.get("_ev", 0.0)


# ----------------------------------------------------------------------------
# Diagram (graphviz), guarded
# ----------------------------------------------------------------------------
def render_diagram(root, outdir, currency, stem):
    import graphviz

    dot = graphviz.Digraph("decision_tree", format="png")
    dot.attr(rankdir="LR", bgcolor="white", fontname="Helvetica", nodesep="0.35", ranksep="0.6")
    dot.attr("node", fontname="Helvetica", fontsize="11", style="filled", fillcolor="white")
    dot.attr("edge", fontname="Helvetica", fontsize="9")

    counter = itertools.count()

    def new_id():
        return f"n{next(counter)}"

    def add_node(node):
        nid = new_id()
        ntype = node.get("type")
        ev = node.get("_ev", 0.0)
        label = node.get("label", "")
        on_optimal = node.get("_on_optimal", False)
        color = GREEN_GV if on_optimal else NAVY_GV
        penwidth = "3" if on_optimal else "1.5"
        if ntype == "decision":
            shape = "box"
        elif ntype == "chance":
            shape = "ellipse"
        else:
            shape = "triangle"
        text = f"{wrap_label(label)}\nEV {format_currency(ev, currency)}"
        dot.node(nid, text, shape=shape, color=color, penwidth=penwidth, fontcolor=NAVY_GV)
        return nid

    def recurse(node):
        nid = add_node(node)
        ntype = node.get("type")
        if ntype == "decision":
            chosen_label = node.get("_chosen")
            for option in node.get("options", []):
                child_id = recurse(option["node"])
                is_chosen = option.get("label") == chosen_label
                cost = float(option.get("cost", 0) or 0)
                edge_label = wrap_label(option.get("label", ""), width=18)
                if cost:
                    edge_label += f"\ncost {format_currency(cost, currency)}"
                dot.edge(
                    nid, child_id, label=edge_label,
                    color=GREEN_GV if is_chosen else GRAY_GV,
                    penwidth="3" if is_chosen else "1",
                    fontcolor=GREEN_GV if is_chosen else GRAY_GV,
                )
        elif ntype == "chance":
            for outcome in node.get("outcomes", []):
                child_id = recurse(outcome["node"])
                on_optimal = outcome.get("_on_optimal", False)
                cost = float(outcome.get("cost", 0) or 0)
                prob = float(outcome.get("prob", 0) or 0)
                edge_label = f"{wrap_label(outcome.get('label', ''), width=18)}\np={prob:.2f}"
                if cost:
                    edge_label += f"\ncost {format_currency(cost, currency)}"
                dot.edge(
                    nid, child_id, label=edge_label,
                    color=GREEN_GV if on_optimal else GRAY_GV,
                    penwidth="2" if on_optimal else "1",
                    fontcolor=GREEN_GV if on_optimal else GRAY_GV,
                )
        return nid

    recurse(root)

    rendered = dot.render(filename=f"{stem}_diagram", directory=outdir, cleanup=True)
    return rendered


# ----------------------------------------------------------------------------
# HTML
# ----------------------------------------------------------------------------
def render_node_html(node, currency):
    ntype = node.get("type")
    ev = node.get("_ev", 0.0)
    label = html_escape(node.get("label", ""))
    on_optimal = node.get("_on_optimal", False)
    css_class = "node on-path" if on_optimal else "node"
    tag = {"decision": "DECISION", "chance": "CHANCE", "terminal": "TERMINAL"}.get(ntype, ntype)

    parts = [f'<div class="{css_class} {ntype}">']
    parts.append(
        f'<div class="node-label"><span class="tag">{tag}</span> {label} '
        f'<span class="ev">EV {format_currency(ev, currency)}</span></div>'
    )

    if ntype == "decision":
        chosen_label = node.get("_chosen")
        parts.append('<div class="children">')
        for option in node.get("options", []):
            is_chosen = option.get("label") == chosen_label
            edge_class = "edge on-path" if is_chosen else "edge"
            cost = float(option.get("cost", 0) or 0)
            cost_txt = f", cost {format_currency(cost, currency)}" if cost else ""
            chosen_txt = " (chosen)" if is_chosen else ""
            parts.append(
                f'<div class="{edge_class}">Option, {html_escape(option.get("label", ""))}'
                f'{cost_txt}, option EV {format_currency(option.get("_ev", 0), currency)}'
                f'{chosen_txt}</div>'
            )
            parts.append(render_node_html(option["node"], currency))
        parts.append("</div>")
    elif ntype == "chance":
        parts.append('<div class="children">')
        for outcome in node.get("outcomes", []):
            on_opt = outcome.get("_on_optimal", False)
            edge_class = "edge on-path" if on_opt else "edge"
            cost = float(outcome.get("cost", 0) or 0)
            cost_txt = f", cost {format_currency(cost, currency)}" if cost else ""
            prob = float(outcome.get("prob", 0) or 0)
            parts.append(
                f'<div class="{edge_class}">Outcome, {html_escape(outcome.get("label", ""))}, '
                f'probability {prob:.2f}{cost_txt}</div>'
            )
            parts.append(render_node_html(outcome["node"], currency))
        parts.append("</div>")

    parts.append("</div>")
    return "\n".join(parts)


def build_html(path, meta, root, warnings, diagram_path, rec_label, rec_ev, currency):
    title = meta.get("title", "Decision Tree Analysis")
    author = meta.get("author", "")
    date_str = meta.get("date", str(date.today()))

    tree_html = render_node_html(root, currency)

    diagram_html = ""
    if diagram_path and os.path.exists(diagram_path):
        with open(diagram_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        diagram_html = (
            '<h2>Diagram</h2>'
            f'<img class="diagram" src="data:image/png;base64,{b64}" '
            'alt="Decision tree diagram">'
        )
    else:
        diagram_html = (
            "<h2>Diagram</h2><p>Diagram not available in this run "
            "(graphviz or Pillow was missing, or rendering failed).</p>"
        )

    if warnings:
        items = "".join(f"<li>{html_escape(w)}</li>" for w in warnings)
        warnings_html = f'<div class="warnings"><h2>Warnings</h2><ul>{items}</ul></div>'
    else:
        warnings_html = (
            '<div class="warnings ok"><h2>Warnings</h2>'
            "<p>No probability sum warnings were found. Every chance node's "
            "outcome probabilities sum to 1.0 within tolerance.</p></div>"
        )

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{html_escape(title)}</title>
<style>
  body {{ font-family: Arial, Helvetica, sans-serif; margin: 0 auto; max-width: 960px;
         padding: 2rem; color: #222; background: #fafafa; }}
  h1, h2, h3 {{ color: #{NAVY_HEX}; }}
  h1 {{ border-bottom: 3px solid #{NAVY_HEX}; padding-bottom: 0.4rem; }}
  .meta {{ color: #555; margin-bottom: 1.5rem; font-size: 0.95rem; }}
  .recommendation {{ background: #eef2f8; border-left: 6px solid #{GREEN_HEX};
                     padding: 1rem 1.5rem; margin-bottom: 2rem; border-radius: 4px; }}
  .recommendation h2 {{ margin-top: 0; }}
  .node {{ border: 1px solid #ccc; border-radius: 6px; padding: 0.5rem 0.9rem;
          margin: 0.4rem 0; background: #fff; }}
  .node.decision {{ border-left: 5px solid #{NAVY_HEX}; }}
  .node.chance {{ border-left: 5px solid #7a8ca8; }}
  .node.terminal {{ border-left: 5px solid #999; }}
  .node.on-path {{ box-shadow: 0 0 0 2px #{GREEN_HEX}; }}
  .node-label {{ font-weight: bold; }}
  .tag {{ font-size: 0.7rem; letter-spacing: 0.05em; color: #fff; background: #{NAVY_HEX};
         border-radius: 3px; padding: 0.1rem 0.4rem; margin-right: 0.4rem; }}
  .node.chance .tag {{ background: #7a8ca8; }}
  .node.terminal .tag {{ background: #999; }}
  .ev {{ font-weight: normal; color: #{NAVY_HEX}; float: right; }}
  .children {{ margin-left: 1.75rem; padding-left: 0.9rem; border-left: 1px dashed #bbb; }}
  .edge {{ font-size: 0.88rem; color: #555; margin-top: 0.6rem; }}
  .edge.on-path {{ color: #{GREEN_HEX}; font-weight: bold; }}
  .diagram {{ max-width: 100%; border: 1px solid #ccc; margin-top: 1rem; border-radius: 4px; }}
  .warnings {{ background: #fff4e5; border-left: 6px solid #b26a00; padding: 1rem 1.5rem;
              margin-top: 2rem; border-radius: 4px; }}
  .warnings.ok {{ background: #eef7ee; border-left-color: #{GREEN_HEX}; }}
  .legend {{ font-size: 0.85rem; color: #555; margin-top: 0.5rem; }}
  .legend span {{ margin-right: 1.2rem; }}
</style>
</head>
<body>
<h1>{html_escape(title)}</h1>
<div class="meta">Author: {html_escape(author)}. Date: {html_escape(date_str)}. Currency: {html_escape(currency)}.</div>

<div class="recommendation">
<h2>Recommendation</h2>
<p>Best first level decision: <strong>{html_escape(rec_label or "n/a")}</strong>.
Expected value: <strong>{format_currency(rec_ev, currency)}</strong>.</p>
<div class="legend">
<span>Green border and bold text mark the optimal path.</span>
<span>DECISION nodes are choices, CHANCE nodes are probabilistic, TERMINAL nodes are payoffs.</span>
</div>
</div>

<h2>Decision Tree</h2>
{tree_html}

{diagram_html}

{warnings_html}

</body>
</html>
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)


# ----------------------------------------------------------------------------
# XLSX
# ----------------------------------------------------------------------------
def build_xlsx(path, meta, root, rows, warnings, diagram_path, rec_label, rec_ev, currency):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter

    wb = Workbook()

    navy_fill = PatternFill(start_color=NAVY_HEX, end_color=NAVY_HEX, fill_type="solid")
    navy_font = Font(color=NAVY_HEX, bold=True, size=14)
    white_bold = Font(color="FFFFFF", bold=True)
    warn_font = Font(color="C00000", bold=True)

    # --- Read Me ---
    ws = wb.active
    ws.title = "Read Me"
    ws["A1"] = meta.get("title", "Decision Tree Analysis")
    ws["A1"].font = Font(color=NAVY_HEX, bold=True, size=16)
    ws["A3"] = "Author"
    ws["B3"] = meta.get("author", "")
    ws["A4"] = "Date"
    ws["B4"] = meta.get("date", str(date.today()))
    ws["A5"] = "Currency"
    ws["B5"] = currency
    ws["A7"] = "How to read this workbook"
    ws["A7"].font = navy_font
    for row in (ws["A3"], ws["A4"], ws["A5"]):
        row.font = Font(bold=True)

    instructions = [
        "The Node Table sheet lists every node in the decision tree with its computed "
        "expected value (EV).",
        "The path column shows the branch of the tree from the root down to that node.",
        "The chosen at decision column is True when that option is the best choice at "
        "its decision node.",
        "The Recommendation sheet states the best first level decision and its expected value.",
        "EV is computed bottom up (backward induction). A terminal node's EV is its payoff. "
        "A chance node's EV is the probability weighted average of its outcomes, net of any "
        "cost on that branch. A decision node's EV is the best of its options, net of any "
        "cost on that option.",
    ]
    r = 8
    for line in instructions:
        ws.cell(row=r, column=1, value=line)
        r += 1

    r += 1
    if warnings:
        ws.cell(row=r, column=1, value="Warnings").font = warn_font
        r += 1
        for w in warnings:
            ws.cell(row=r, column=1, value=w)
            r += 1
    else:
        ws.cell(row=r, column=1, value="No probability sum warnings were found.")
    ws.column_dimensions["A"].width = 100

    # --- Node Table ---
    ws2 = wb.create_sheet("Node Table")
    headers = ["Path", "Type", "Probability", "Cost", "EV", "Chosen at Decision"]
    for i, h in enumerate(headers, start=1):
        c = ws2.cell(row=1, column=i, value=h)
        c.font = white_bold
        c.fill = navy_fill
        c.alignment = Alignment(horizontal="center")
    for ridx, row in enumerate(rows, start=2):
        ws2.cell(row=ridx, column=1, value=row["path"])
        ws2.cell(row=ridx, column=2, value=row["type"])
        ws2.cell(row=ridx, column=3, value=row["probability"])
        ws2.cell(row=ridx, column=4, value=row["cost"] or None)
        ev_cell = ws2.cell(row=ridx, column=5, value=round(row["ev"], 2))
        ev_cell.number_format = "#,##0.00"
        chosen_val = row["chosen"]
        if chosen_val is True:
            ws2.cell(row=ridx, column=6, value="Yes")
        elif chosen_val is False:
            ws2.cell(row=ridx, column=6, value="No")
        else:
            ws2.cell(row=ridx, column=6, value="")
    widths = [64, 12, 12, 12, 14, 18]
    for i, w in enumerate(widths, start=1):
        ws2.column_dimensions[get_column_letter(i)].width = w
    ws2.freeze_panes = "A2"

    # --- Recommendation ---
    ws3 = wb.create_sheet("Recommendation")
    ws3["A1"] = "Recommendation"
    ws3["A1"].font = Font(color=NAVY_HEX, bold=True, size=16)
    ws3["A3"] = "Best first level decision"
    ws3["A3"].font = Font(bold=True)
    ws3["B3"] = rec_label
    ws3["A4"] = "Expected value"
    ws3["A4"].font = Font(bold=True)
    ws3["B4"] = round(rec_ev, 2)
    ws3["B4"].number_format = "#,##0.00"
    ws3["A6"] = "Rationale"
    ws3["A6"].font = navy_font
    ws3["A7"] = (
        f"Among the options at the root decision, \"{rec_label}\" has the highest "
        f"expected value of {format_currency(rec_ev, currency)}, after accounting for "
        "any option costs and the probability weighted payoffs of the chance events "
        "that follow it."
    )
    ws3.column_dimensions["A"].width = 30
    ws3.column_dimensions["B"].width = 70

    rr = 9
    if warnings:
        ws3.cell(row=rr, column=1, value="Probability sum warnings").font = warn_font
        rr += 1
        for w in warnings:
            ws3.cell(row=rr, column=1, value=w)
            rr += 1
    else:
        ws3.cell(row=rr, column=1, value="No probability sum warnings were found.")

    # --- Diagram ---
    if diagram_path and os.path.exists(diagram_path):
        try:
            from openpyxl.drawing.image import Image as XLImage

            ws4 = wb.create_sheet("Diagram")
            img = XLImage(diagram_path)
            max_width = 1400
            if img.width > max_width:
                ratio = max_width / float(img.width)
                img.width = int(img.width * ratio)
                img.height = int(img.height * ratio)
            ws4.add_image(img, "A1")
        except Exception as exc:  # pragma: no cover - defensive guard
            print(f"Warning: could not embed diagram image in xlsx ({exc}).", file=sys.stderr)

    wb.save(path)


# ----------------------------------------------------------------------------
# DOCX
# ----------------------------------------------------------------------------
def build_docx(path, meta, root, rows, warnings, diagram_path, rec_label, rec_ev, currency):
    from docx import Document
    from docx.shared import Inches, RGBColor

    navy_rgb = RGBColor(0x1F, 0x38, 0x64)

    doc = Document()

    title = meta.get("title", "Decision Tree Analysis")
    h0 = doc.add_heading(title, level=0)
    for run in h0.runs:
        run.font.color.rgb = navy_rgb

    meta_p = doc.add_paragraph()
    meta_run = meta_p.add_run(
        f"Author: {meta.get('author', '')}    "
        f"Date: {meta.get('date', str(date.today()))}    "
        f"Currency: {currency}"
    )
    meta_run.italic = True

    h1 = doc.add_heading("Recommendation", level=1)
    for run in h1.runs:
        run.font.color.rgb = navy_rgb
    p = doc.add_paragraph()
    p.add_run(f"Best decision: {rec_label}").bold = True
    p.add_run(f"   (expected value: {format_currency(rec_ev, currency)})")
    doc.add_paragraph(
        "This is the option with the highest expected value at the first decision "
        "point, after netting out any option costs and the probability weighted "
        "value of the outcomes that follow it."
    )

    h2 = doc.add_heading("Assumptions", level=1)
    for run in h2.runs:
        run.font.color.rgb = navy_rgb
    doc.add_paragraph(f"Currency used throughout this analysis: {currency}.")
    doc.add_paragraph(
        "Expected value is computed bottom up (backward induction). A terminal "
        "node's EV is its stated payoff. A chance node's EV is the probability "
        "weighted sum of its outcomes, net of any cost on that branch. A decision "
        "node's EV is the best of its options, net of any cost on that option."
    )
    if warnings:
        doc.add_paragraph("Probability sum warnings:").runs[0].bold = True
        for w in warnings:
            doc.add_paragraph(w, style="List Bullet")
    else:
        doc.add_paragraph(
            "All chance node outcome probabilities sum to 1.0 within tolerance. "
            "No warnings were raised."
        )

    h3 = doc.add_heading("Decision Tree Diagram", level=1)
    for run in h3.runs:
        run.font.color.rgb = navy_rgb
    if diagram_path and os.path.exists(diagram_path):
        doc.add_picture(diagram_path, width=Inches(6.3))
    else:
        doc.add_paragraph(
            "Diagram not available in this run (graphviz or Pillow was missing, "
            "or rendering failed)."
        )

    h4 = doc.add_heading("Node Table", level=1)
    for run in h4.runs:
        run.font.color.rgb = navy_rgb
    headers = ["Path", "Type", "Probability", "Cost", "EV", "Chosen at Decision"]
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Light Grid Accent 1"
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = h
        for para in hdr_cells[i].paragraphs:
            for run in para.runs:
                run.font.bold = True
    for row in rows:
        cells = table.add_row().cells
        cells[0].text = row["path"]
        cells[1].text = row["type"]
        cells[2].text = f"{row['probability']:.2f}" if isinstance(row["probability"], (int, float)) else ""
        cells[3].text = format_currency(row["cost"], currency) if row["cost"] else ""
        cells[4].text = format_currency(row["ev"], currency)
        if row["chosen"] is True:
            cells[5].text = "Yes"
        elif row["chosen"] is False:
            cells[5].text = "No"
        else:
            cells[5].text = ""

    doc.save(path)


# ----------------------------------------------------------------------------
# Template
# ----------------------------------------------------------------------------
TEMPLATE_SPEC = {
    "meta": {
        "title": "Decision title goes here",
        "author": "Your name",
        "date": str(date.today()),
        "currency": "USD",
    },
    "root": {
        "type": "decision",
        "label": "Name the decision to be made",
        "options": [
            {
                "label": "Option A",
                "cost": 0,
                "node": {
                    "type": "chance",
                    "label": "What happens if we pick option A",
                    "outcomes": [
                        {
                            "label": "Good outcome",
                            "prob": 0.5,
                            "cost": 0,
                            "node": {"type": "terminal", "label": "Good outcome payoff", "value": 1000000},
                        },
                        {
                            "label": "Bad outcome",
                            "prob": 0.5,
                            "cost": 0,
                            "node": {"type": "terminal", "label": "Bad outcome payoff", "value": -200000},
                        },
                    ],
                },
            },
            {
                "label": "Option B, do nothing",
                "cost": 0,
                "node": {"type": "terminal", "label": "Status quo", "value": 0},
            },
        ],
    },
}


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(
        description="Build a decision tree with expected value analysis from a JSON spec."
    )
    parser.add_argument("spec", nargs="?", help="Path to the input JSON spec file.")
    parser.add_argument("--outdir", default=".", help="Directory to write outputs to.")
    parser.add_argument(
        "--template", action="store_true",
        help="Print a blank example spec JSON to stdout and exit (no files written).",
    )
    args = parser.parse_args()

    if args.template:
        print(json.dumps(TEMPLATE_SPEC, indent=2))
        return

    if not args.spec:
        parser.error("spec is required unless --template is given.")

    if not os.path.exists(args.spec):
        print(f"Error: spec file not found at {args.spec}", file=sys.stderr)
        sys.exit(1)

    with open(args.spec, "r", encoding="utf-8") as f:
        spec = json.load(f)

    meta = spec.get("meta", {}) or {}
    title = meta.get("title", "Decision Tree Analysis")
    currency = meta.get("currency", "USD")
    root = spec.get("root")
    if root is None:
        print("Error: spec is missing a \"root\" node.", file=sys.stderr)
        sys.exit(1)

    os.makedirs(args.outdir, exist_ok=True)

    warnings = []
    root_ev = compute_ev(root, warnings)
    mark_optimal(root, True)

    rows = []
    flatten(root, rows)

    stem = slugify(title)

    diagram_path = None
    if GRAPHVIZ_AVAILABLE and PILLOW_AVAILABLE:
        try:
            diagram_path = render_diagram(root, args.outdir, currency, stem)
        except Exception as exc:
            print(f"Warning: could not render the diagram ({exc}). Continuing without it.", file=sys.stderr)
            diagram_path = None
    else:
        missing = []
        if not GRAPHVIZ_AVAILABLE:
            missing.append("graphviz")
        if not PILLOW_AVAILABLE:
            missing.append("pillow")
        print(
            f"Warning: {' and '.join(missing)} not available. Skipping the diagram. "
            "Install with: pip install graphviz pillow --break-system-packages "
            "(and make sure the 'dot' binary is on PATH).",
            file=sys.stderr,
        )

    rec_label, rec_ev = get_recommendation(root)

    xlsx_path = os.path.join(args.outdir, f"{stem}.xlsx")
    html_path = os.path.join(args.outdir, f"{stem}.html")
    docx_path = os.path.join(args.outdir, f"{stem}.docx")

    build_xlsx(xlsx_path, meta, root, rows, warnings, diagram_path, rec_label, rec_ev, currency)
    build_html(html_path, meta, root, warnings, diagram_path, rec_label, rec_ev, currency)
    build_docx(docx_path, meta, root, rows, warnings, diagram_path, rec_label, rec_ev, currency)

    print("Decision Tree EV Analysis")
    print(f"Title: {title}")
    print(f"Recommendation: {rec_label}")
    print(f"Root EV: {format_currency(root_ev, currency)} ({round(root_ev, 2)})")
    if warnings:
        print("Warnings:")
        for w in warnings:
            print(f"  - {w}")
    else:
        print("Warnings: none")
    print(f"Diagram: {diagram_path if diagram_path else 'not generated'}")
    print(f"Outputs written to: {os.path.abspath(args.outdir)}")
    print(f"  - {os.path.basename(xlsx_path)}")
    print(f"  - {os.path.basename(html_path)}")
    print(f"  - {os.path.basename(docx_path)}")


if __name__ == "__main__":
    main()
