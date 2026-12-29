#!/usr/bin/env python3
"""
build_7s.py - McKinsey 7S organizational alignment assessment builder.

Reads a JSON spec describing the seven interdependent elements (Strategy,
Structure, Systems, Shared Values, Skills, Style, Staff) and produces:
  1. <slug>_7s_assessment.xlsx - Read Me, Elements table (colored alignment),
     overall alignment, the 7S web diagram, and a Misaligned Pairs sheet
     when pairwise data is supplied.
  2. <slug>_alignment_memo.docx - executive summary, elements table, the 7S
     web diagram, misaligned pairs, priorities and interdependency notes.
  3. <slug>_7s_assessment.html - interactive, self-contained view of the
     same content.
  4. <slug>_7s_web.png - the 7S web diagram (Shared Values at the center,
     connected to the other six elements, nodes colored by alignment).

Usage:
    python3 build_7s.py spec.json --outdir ./out

See references/frameworks.md for the scoring rubric and the JSON schema.
"""

import argparse
import base64
import html
import json
import os

HARD = ["Strategy", "Structure", "Systems"]
SOFT = ["Shared Values", "Skills", "Style", "Staff"]
ELEMENT_ORDER = ["Strategy", "Structure", "Systems", "Shared Values", "Skills", "Style", "Staff"]
CENTER = "Shared Values"

SCALE_NOTE = ("1-2 = weak, actively undermines the strategy or the other elements. "
              "3 = mixed, partly supports and partly works against alignment. "
              "4-5 = strong, actively reinforces the strategy and the other elements.")


# ----------------------------------------------------------------------------
# Color helpers
# ----------------------------------------------------------------------------
def score_fill_font(score):
    """Return (fill_hex, font_hex) without '#', for openpyxl/docx shading."""
    if score is None:
        return ("F2F2F2", "595959")
    try:
        s = float(score)
    except (TypeError, ValueError):
        return ("F2F2F2", "595959")
    if s >= 4:
        return ("C6EFCE", "006100")
    if s >= 3:
        return ("FFEB9C", "9C6500")
    return ("FFC7CE", "9C0006")


def score_hex(score):
    """Return a single '#rrggbb' fill color, for HTML/graphviz."""
    fill, _ = score_fill_font(score)
    return f"#{fill}"


def score_label(score):
    if score is None:
        return "Not yet scored"
    return f"{score}/5"


# ----------------------------------------------------------------------------
# Computation
# ----------------------------------------------------------------------------
def normalize_elements(spec):
    """Fill in every element with defaults so the template case never crashes."""
    raw = (spec.get("elements") or {})
    out = {}
    for name in ELEMENT_ORDER:
        el = raw.get(name) or {}
        alignment = el.get("alignment")
        try:
            alignment = int(alignment) if alignment is not None else None
        except (TypeError, ValueError):
            alignment = None
        if alignment is not None and not (1 <= alignment <= 5):
            alignment = None
        out[name] = {
            "current": el.get("current") or "",
            "desired": el.get("desired") or "",
            "alignment": alignment,
            "gaps": [g for g in (el.get("gaps") or []) if str(g).strip()],
            "type": "Hard" if name in HARD else "Soft",
        }
    return out


def compute(spec):
    elements = normalize_elements(spec)
    scores = [e["alignment"] for e in elements.values() if e["alignment"] is not None]
    if scores:
        overall = sum(scores) / len(scores)
        overall_label = f"{overall:.1f}/5"
        overall_pct = f"{overall / 5 * 100:.0f}%"
    else:
        overall = None
        overall_label = "Not yet scored"
        overall_pct = "n/a"

    weakest = [n for n in ELEMENT_ORDER
               if elements[n]["alignment"] is not None and elements[n]["alignment"] <= 2]

    pairs_in = spec.get("alignment_pairs") or []
    pairs = []
    for p in pairs_in:
        a, b = p.get("a"), p.get("b")
        score = p.get("score")
        try:
            score = int(score)
        except (TypeError, ValueError):
            score = None
        if a and b:
            pairs.append({
                "a": a, "b": b, "score": score,
                "misaligned": score is not None and score <= 2,
            })

    hard_scores = [elements[n]["alignment"] for n in HARD if elements[n]["alignment"] is not None]
    soft_scores = [elements[n]["alignment"] for n in SOFT if elements[n]["alignment"] is not None]
    hard_avg = sum(hard_scores) / len(hard_scores) if hard_scores else None
    soft_avg = sum(soft_scores) / len(soft_scores) if soft_scores else None

    return {
        "elements": elements,
        "overall": overall,
        "overall_label": overall_label,
        "overall_pct": overall_pct,
        "weakest": weakest,
        "pairs": pairs,
        "hard_avg": hard_avg,
        "soft_avg": soft_avg,
    }


# ----------------------------------------------------------------------------
# 7S web diagram
# ----------------------------------------------------------------------------
def render_diagram(elements, out_base):
    try:
        from graphviz import Graph
    except Exception:
        return None
    try:
        g = Graph("sevens_web", format="png", engine="twopi")
        g.attr(root=CENTER, overlap="false", dpi="150", pad="0.25")
        g.attr("edge", color="#5b6472", penwidth="1.4")
        for name in ELEMENT_ORDER:
            fill = score_hex(elements[name]["alignment"])
            if name == CENTER:
                g.node(name, name, shape="doublecircle", style="filled",
                       fillcolor=fill, fontname="Helvetica-Bold", fontsize="13",
                       fontcolor="#1a1a1a", penwidth="2", margin="0.12")
            else:
                g.node(name, name, shape="ellipse", style="filled",
                       fillcolor=fill, fontname="Helvetica", fontsize="12",
                       fontcolor="#1a1a1a", margin="0.16,0.10")
        for name in ELEMENT_ORDER:
            if name != CENTER:
                g.edge(CENTER, name)
        path = g.render(filename=out_base, cleanup=True)
        # Optional sanity check / normalization pass; never fatal.
        try:
            from PIL import Image
            with Image.open(path) as im:
                im.load()
        except Exception:
            pass
        return path
    except Exception:
        return None


# ----------------------------------------------------------------------------
# Excel
# ----------------------------------------------------------------------------
def build_xlsx(path, spec, comp, diagram_png):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    meta = spec.get("meta", {}) or {}
    TITLE = Font(bold=True, size=16, color="1F3864")
    SUB = Font(bold=True, size=12, color="1F3864")
    HEAD = Font(bold=True, color="FFFFFF")
    HEAD_FILL = PatternFill("solid", fgColor="1F3864")
    BOLD = Font(bold=True)
    thin = Side(style="thin", color="C9CED6")
    BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
    LEFT = Alignment("left", "top", wrap_text=True)
    CENTER_AL = Alignment("center", "center", wrap_text=True)

    wb = Workbook()

    def head(ws, row, c1, c2):
        for c in range(c1, c2 + 1):
            cell = ws.cell(row=row, column=c)
            cell.font = HEAD
            cell.fill = HEAD_FILL
            cell.alignment = CENTER_AL
            cell.border = BORDER

    # --- Read Me ---
    ws = wb.active
    ws.title = "Read Me"
    ws["A1"] = meta.get("title", "McKinsey 7S alignment assessment")
    ws["A1"].font = TITLE
    r = 3
    for k, v in [("Company:", meta.get("company", "")), ("Author:", meta.get("author", "")),
                 ("Date:", meta.get("date", ""))]:
        ws.cell(row=r, column=1, value=k).font = BOLD
        ws.cell(row=r, column=2, value=v)
        r += 1
    r += 1
    ws.cell(row=r, column=1, value="The seven elements").font = SUB
    r += 1
    for line in [
        "Hard elements (easier to define, plans and charts capture them): Strategy, Structure, Systems.",
        "Soft elements (harder to define, culture and capability drive them): Shared Values, Skills, Style, Staff.",
        "Shared Values sits at the center. It is what the other six elements have to align around.",
        "Alignment (1-5) rates how well the element, as it stands, supports the strategy and the other six elements. " + SCALE_NOTE,
        "Overall alignment is the average of the seven element scores, shown as a fraction of 5 and as a percent.",
        "The point of the 7S model is interdependence. A change to any one element (a new strategy, a re-org, a new "
        "system) puts strain on the other six, and each of them needs to be revisited, not just the one that changed.",
    ]:
        ws.cell(row=r, column=1, value=line)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
        ws.cell(row=r, column=1).alignment = LEFT
        ws.row_dimensions[r].height = 30
        r += 1
    r += 1
    ws.cell(row=r, column=1, value=f"Overall alignment: {comp['overall_label']} ({comp['overall_pct']})").font = SUB
    r += 1
    if comp["weakest"]:
        ws.cell(row=r, column=1, value="Priority elements (alignment 2 or below): " + ", ".join(comp["weakest"])).font = Font(bold=True, color="9C0006")
    else:
        ws.cell(row=r, column=1, value="No element scores 2 or below; no priority elements flagged.").font = Font(bold=True, color="006100")
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
    ws.column_dimensions["A"].width = 18
    for c in "BCDEFG":
        ws.column_dimensions[c].width = 16

    # --- Elements ---
    ws = wb.create_sheet("Elements")
    ws["A1"] = "7S elements"
    ws["A1"].font = TITLE
    hr = 3
    cols = ["Element", "Type", "Current state", "Desired state", "Alignment", "Gaps"]
    for i, c in enumerate(cols, 1):
        ws.cell(row=hr, column=i, value=c)
    head(ws, hr, 1, len(cols))
    for i, name in enumerate(ELEMENT_ORDER):
        rr = hr + 1 + i
        el = comp["elements"][name]
        c1 = ws.cell(row=rr, column=1, value=name)
        c1.font = BOLD
        c1.alignment = LEFT
        c1.border = BORDER
        ws.cell(row=rr, column=2, value=el["type"]).alignment = CENTER_AL
        ws.cell(row=rr, column=2).border = BORDER
        ws.cell(row=rr, column=3, value=el["current"] or "(not provided)").alignment = LEFT
        ws.cell(row=rr, column=3).border = BORDER
        ws.cell(row=rr, column=4, value=el["desired"] or "(not provided)").alignment = LEFT
        ws.cell(row=rr, column=4).border = BORDER
        ac = ws.cell(row=rr, column=5, value=score_label(el["alignment"]))
        ac.alignment = CENTER_AL
        ac.border = BORDER
        fill, font_c = score_fill_font(el["alignment"])
        ac.fill = PatternFill("solid", fgColor=fill)
        ac.font = Font(bold=True, color=font_c)
        gaps_text = "\n".join(f"- {g}" for g in el["gaps"]) if el["gaps"] else "(none listed)"
        gc = ws.cell(row=rr, column=6, value=gaps_text)
        gc.alignment = LEFT
        gc.border = BORDER
        ws.row_dimensions[rr].height = max(30, 15 * (len(el["gaps"]) or 1))
    for c, w in zip("ABCDEF", [16, 8, 34, 34, 12, 40]):
        ws.column_dimensions[c].width = w
    ws.freeze_panes = ws.cell(row=hr + 1, column=1)

    sr = hr + len(ELEMENT_ORDER) + 2
    ws.cell(row=sr, column=1, value="Overall alignment").font = SUB
    ws.cell(row=sr, column=2, value=f"{comp['overall_label']} ({comp['overall_pct']})").font = BOLD
    sr += 1
    ws.cell(row=sr, column=1, value="Hard elements average").font = BOLD
    ws.cell(row=sr, column=2, value=score_label(round(comp["hard_avg"], 1)) if comp["hard_avg"] is not None else "Not yet scored")
    sr += 1
    ws.cell(row=sr, column=1, value="Soft elements average").font = BOLD
    ws.cell(row=sr, column=2, value=score_label(round(comp["soft_avg"], 1)) if comp["soft_avg"] is not None else "Not yet scored")
    sr += 1
    ws.cell(row=sr, column=1, value="Priority elements (alignment <= 2)").font = BOLD
    ws.cell(row=sr, column=2, value=", ".join(comp["weakest"]) if comp["weakest"] else "None")

    # --- 7S Web sheet ---
    ws = wb.create_sheet("7S Web")
    ws["A1"] = "7S web diagram"
    ws["A1"].font = TITLE
    ws["A2"] = "Shared Values sits at the center; the other six elements connect to it. Color reflects each element's alignment score."
    ws["A2"].alignment = LEFT
    ws.merge_cells("A2:H2")
    ws.row_dimensions[2].height = 24
    if diagram_png and os.path.exists(diagram_png):
        try:
            from openpyxl.drawing.image import Image as XLImage
            img = XLImage(diagram_png)
            scale = 480 / img.width if img.width else 1
            img.width = int(img.width * scale)
            img.height = int(img.height * scale)
            img.anchor = "A4"
            ws.add_image(img)
        except Exception:
            ws["A4"] = "Diagram image unavailable (graphviz/Pillow not installed on the generating machine)."
    else:
        ws["A4"] = "Diagram unavailable: install graphviz (system package) and the graphviz/Pillow Python packages to render it."
    for c in "ABCDEFGH":
        ws.column_dimensions[c].width = 14

    # --- Misaligned Pairs ---
    if comp["pairs"]:
        ws = wb.create_sheet("Misaligned Pairs")
        ws["A1"] = "Pairwise alignment"
        ws["A1"].font = TITLE
        ws["A2"] = "Each pair rates how well two elements reinforce each other. Pairs scoring 2 or below are flagged misaligned."
        ws.merge_cells("A2:D2")
        hr2 = 4
        for i, c in enumerate(["Element A", "Element B", "Score", "Status"], 1):
            ws.cell(row=hr2, column=i, value=c)
        head(ws, hr2, 1, 4)
        for i, p in enumerate(comp["pairs"]):
            rr = hr2 + 1 + i
            ws.cell(row=rr, column=1, value=p["a"]).border = BORDER
            ws.cell(row=rr, column=2, value=p["b"]).border = BORDER
            sc = ws.cell(row=rr, column=3, value=p["score"] if p["score"] is not None else "n/a")
            sc.alignment = CENTER_AL
            sc.border = BORDER
            fill, font_c = score_fill_font(p["score"])
            sc.fill = PatternFill("solid", fgColor=fill)
            sc.font = Font(bold=True, color=font_c)
            status = "Misaligned" if p["misaligned"] else "Aligned"
            stc = ws.cell(row=rr, column=4, value=status)
            stc.alignment = CENTER_AL
            stc.border = BORDER
            stc.font = Font(bold=True, color="9C0006" if p["misaligned"] else "006100")
            stc.fill = PatternFill("solid", fgColor="FFC7CE" if p["misaligned"] else "C6EFCE")
        for c, w in zip("ABCD", [18, 18, 10, 14]):
            ws.column_dimensions[c].width = w

    wb.save(path)


# ----------------------------------------------------------------------------
# Word
# ----------------------------------------------------------------------------
def build_docx(path, spec, comp, diagram_png):
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    meta = spec.get("meta", {}) or {}
    NAVY = RGBColor(0x1F, 0x38, 0x64)
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    def shade(cell, hexcolor, font_hex=None, bold=False):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), hexcolor)
        tcPr.append(shd)
        if font_hex:
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.color.rgb = RGBColor.from_string(font_hex)
                    run.bold = bold

    def heading(text, size=14):
        p = doc.add_paragraph()
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(size)
        r.font.color.rgb = NAVY
        return p

    title = doc.add_paragraph()
    tr = title.add_run(meta.get("title", "McKinsey 7S alignment assessment"))
    tr.bold = True
    tr.font.size = Pt(20)
    tr.font.color.rgb = NAVY
    sub = doc.add_paragraph()
    bits = [b for b in [meta.get("company", ""), meta.get("author", ""), meta.get("date", "")] if b]
    sr = sub.add_run("   |   ".join(bits))
    sr.italic = True
    sr.font.size = Pt(9)
    sr.font.color.rgb = RGBColor(0x59, 0x59, 0x59)

    heading("Executive summary", 14)
    p = doc.add_paragraph()
    p.add_run("Overall alignment is ").bold = False
    r = p.add_run(f"{comp['overall_label']} ({comp['overall_pct']})")
    r.bold = True
    p.add_run(", averaged across the seven elements.")
    if comp["hard_avg"] is not None and comp["soft_avg"] is not None:
        doc.add_paragraph(
            f"Hard elements (Strategy, Structure, Systems) average {score_label(round(comp['hard_avg'], 1))}; "
            f"soft elements (Shared Values, Skills, Style, Staff) average {score_label(round(comp['soft_avg'], 1))}."
        )
    if comp["weakest"]:
        wp = doc.add_paragraph()
        wp.add_run("Priority elements (alignment 2 or below): ").bold = True
        wp.add_run(", ".join(comp["weakest"]) + ". These are the elements most likely to hold back the strategy.")
    else:
        doc.add_paragraph("No element scores 2 or below; there is no urgent priority element on this pass.")
    doc.add_paragraph(
        "The 7S model treats these seven elements as interdependent, not independent. A change to any one of "
        "them, a new strategy, a reorganization, a new system, changes what the other six need to look like. "
        "Closing a gap in one element without revisiting the rest tends to re-create the same misalignment "
        "somewhere else in the organization."
    )

    heading("Elements", 14)
    t = doc.add_table(rows=1, cols=6)
    t.style = "Light Grid Accent 1"
    hdr = t.rows[0].cells
    for i, h in enumerate(["Element", "Type", "Current state", "Desired state", "Alignment", "Gaps"]):
        hdr[i].text = h
        shade(hdr[i], "1F3864", "FFFFFF", bold=True)
    for name in ELEMENT_ORDER:
        el = comp["elements"][name]
        cells = t.add_row().cells
        cells[0].text = name
        cells[1].text = el["type"]
        cells[2].text = el["current"] or "(not provided)"
        cells[3].text = el["desired"] or "(not provided)"
        cells[4].text = score_label(el["alignment"])
        fill, font_c = score_fill_font(el["alignment"])
        shade(cells[4], fill, font_c, bold=True)
        cells[5].text = "; ".join(el["gaps"]) if el["gaps"] else "(none listed)"

    if diagram_png and os.path.exists(diagram_png):
        heading("7S web", 13)
        doc.add_paragraph(
            "Shared Values sits at the center; the other six elements connect to it. Color reflects each "
            "element's alignment score (green 4-5, amber 3, red 1-2)."
        )
        doc.add_picture(diagram_png, width=Inches(6.3))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

    if comp["pairs"]:
        heading("Pairwise alignment", 13)
        doc.add_paragraph("Pairs scoring 2 or below are flagged as misaligned and need attention together, not separately.")
        pt = doc.add_table(rows=1, cols=4)
        pt.style = "Table Grid"
        phdr = pt.rows[0].cells
        for i, h in enumerate(["Element A", "Element B", "Score", "Status"]):
            phdr[i].text = h
            shade(phdr[i], "1F3864", "FFFFFF", bold=True)
        for p_ in comp["pairs"]:
            cells = pt.add_row().cells
            cells[0].text = p_["a"]
            cells[1].text = p_["b"]
            cells[2].text = str(p_["score"]) if p_["score"] is not None else "n/a"
            fill, font_c = score_fill_font(p_["score"])
            shade(cells[2], fill, font_c, bold=True)
            status = "Misaligned" if p_["misaligned"] else "Aligned"
            cells[3].text = status
            shade(cells[3], "FFC7CE" if p_["misaligned"] else "C6EFCE",
                  "9C0006" if p_["misaligned"] else "006100", bold=True)

    heading("Next steps", 13)
    if comp["weakest"]:
        doc.add_paragraph(
            "Start with the priority elements named above, but plan the fix across all seven. Raising one "
            "element's alignment score in isolation, without adjusting the elements it touches, usually just "
            "moves the misalignment rather than removing it.",
            style="List Bullet",
        )
    for name in comp["weakest"]:
        el = comp["elements"][name]
        if el["gaps"]:
            doc.add_paragraph(f"{name}: {el['gaps'][0]}", style="List Bullet")
    doc.add_paragraph(
        "Re-score alignment after any material change to Strategy, Structure, or Systems; a hard-element "
        "change almost always shifts what Skills, Style, and Staff need to be.",
        style="List Bullet",
    )
    doc.add_paragraph(
        "Revisit Shared Values explicitly whenever the strategy changes; it is the element the other six have "
        "to stay aligned around, and it is the easiest one to leave unexamined.",
        style="List Bullet",
    )
    doc.save(path)


# ----------------------------------------------------------------------------
# HTML
# ----------------------------------------------------------------------------
def build_html(path, spec, comp, diagram_png):
    meta = spec.get("meta", {}) or {}

    def esc(x):
        return html.escape(str(x)) if x is not None else ""

    diagram_html = ""
    if diagram_png and os.path.exists(diagram_png):
        with open(diagram_png, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        diagram_html = (
            '<section class="block"><h2>7S web</h2>'
            '<p class="note">Shared Values sits at the center; the other six elements connect to it. '
            'Color reflects each element\'s alignment score (green 4-5, amber 3, red 1-2).</p>'
            f'<img class="diagram" src="data:image/png;base64,{b64}" alt="7S web diagram"/></section>'
        )

    rows = ""
    for name in ELEMENT_ORDER:
        el = comp["elements"][name]
        hexcolor = score_hex(el["alignment"])
        gaps = "".join(f"<li>{esc(g)}</li>" for g in el["gaps"]) or "<li class='muted'>(none listed)</li>"
        rows += (
            f'<tr><td class="el">{esc(name)}<span class="tag">{esc(el["type"])}</span></td>'
            f'<td>{esc(el["current"]) or "(not provided)"}</td>'
            f'<td>{esc(el["desired"]) or "(not provided)"}</td>'
            f'<td><span class="score" style="background:{hexcolor}">{esc(score_label(el["alignment"]))}</span></td>'
            f'<td><ul class="gaps">{gaps}</ul></td></tr>'
        )

    pairs_html = ""
    if comp["pairs"]:
        prows = ""
        for p in comp["pairs"]:
            hexcolor = score_hex(p["score"])
            status = "Misaligned" if p["misaligned"] else "Aligned"
            status_color = "#c62828" if p["misaligned"] else "#2e7d32"
            prows += (
                f'<tr><td>{esc(p["a"])}</td><td>{esc(p["b"])}</td>'
                f'<td><span class="score" style="background:{hexcolor}">{esc(p["score"]) if p["score"] is not None else "n/a"}</span></td>'
                f'<td><span class="status" style="background:{status_color}">{status}</span></td></tr>'
            )
        pairs_html = (
            '<section class="block"><h2>Pairwise alignment</h2>'
            '<p class="note">Pairs scoring 2 or below are flagged misaligned.</p>'
            '<div class="tablewrap"><table class="pairs"><thead><tr>'
            '<th>Element A</th><th>Element B</th><th>Score</th><th>Status</th>'
            f'</tr></thead><tbody>{prows}</tbody></table></div></section>'
        )

    weakest_html = ""
    if comp["weakest"]:
        weakest_html = (
            '<div class="callout bad">Priority elements (alignment 2 or below): '
            + ", ".join(esc(n) for n in comp["weakest"]) + "</div>"
        )
    else:
        weakest_html = '<div class="callout good">No element scores 2 or below.</div>'

    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(meta.get('title', 'McKinsey 7S alignment assessment'))}</title>
<style>
  *{{box-sizing:border-box}}
  body{{font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;margin:0;
        background:#f6f7f9;color:#1a1a1a}}
  header{{background:#1F3864;color:#fff;padding:20px 28px}}
  header .kicker{{text-transform:uppercase;letter-spacing:.08em;font-size:11px;opacity:.8}}
  header h1{{margin:4px 0 0;font-size:21px}}
  header .meta{{font-size:13px;opacity:.9;margin-top:4px}}
  .block{{background:#fff;margin:18px 28px;padding:16px 22px;border-radius:10px;
          box-shadow:0 1px 3px rgba(0,0,0,.08)}}
  h2{{font-size:16px;color:#1F3864;margin:0 0 10px}}
  .note{{color:#555;font-size:13px;margin:0 0 10px}}
  .summary{{display:flex;gap:16px;flex-wrap:wrap;margin-bottom:10px}}
  .stat{{background:#f2f4f8;border-radius:8px;padding:10px 16px;min-width:150px}}
  .stat .n{{font-size:22px;font-weight:700;color:#1F3864}}
  .stat .l{{font-size:11px;text-transform:uppercase;letter-spacing:.04em;color:#666}}
  .callout{{padding:10px 14px;border-radius:8px;font-size:13px;font-weight:600;margin-top:8px}}
  .callout.bad{{background:#FFC7CE;color:#9C0006}}
  .callout.good{{background:#C6EFCE;color:#006100}}
  .tablewrap{{overflow-x:auto}}
  table{{border-collapse:collapse;width:100%;font-size:13px}}
  th,td{{border:1px solid #dfe3ea;padding:8px 10px;text-align:left;vertical-align:top}}
  th{{background:#1F3864;color:#fff}}
  td.el{{font-weight:700;white-space:nowrap}}
  .tag{{display:block;font-size:10px;font-weight:600;color:#666;text-transform:uppercase;letter-spacing:.04em}}
  .score{{display:inline-block;min-width:38px;text-align:center;font-weight:700;border-radius:10px;
          padding:2px 8px;color:#1a1a1a}}
  .status{{display:inline-block;color:#fff;font-weight:700;font-size:11px;padding:2px 9px;border-radius:9px}}
  ul.gaps{{margin:0;padding-left:16px}}
  ul.gaps li{{margin:2px 0}}
  .muted{{color:#999;list-style:none;margin-left:-16px}}
  .diagram{{max-width:100%;border:1px solid #e3e6ec;border-radius:8px;display:block;margin:0 auto}}
</style></head><body>
<header>
  <div class="kicker">McKinsey 7S organizational alignment</div>
  <h1>{esc(meta.get('title', 'McKinsey 7S alignment assessment'))}</h1>
  <div class="meta">{esc(meta.get('company', ''))} &middot; {esc(meta.get('author', ''))} &middot; {esc(meta.get('date', ''))}</div>
</header>
<section class="block">
  <h2>Overall alignment</h2>
  <div class="summary">
    <div class="stat"><div class="n">{esc(comp['overall_label'])}</div><div class="l">Overall ({esc(comp['overall_pct'])})</div></div>
    <div class="stat"><div class="n">{esc(score_label(round(comp['hard_avg'], 1)) if comp['hard_avg'] is not None else 'n/a')}</div><div class="l">Hard elements avg</div></div>
    <div class="stat"><div class="n">{esc(score_label(round(comp['soft_avg'], 1)) if comp['soft_avg'] is not None else 'n/a')}</div><div class="l">Soft elements avg</div></div>
  </div>
  {weakest_html}
  <p class="note" style="margin-top:10px">The seven elements are interdependent. A change in one requires realigning the others, not treating each in isolation.</p>
</section>
<section class="block">
  <h2>Elements</h2>
  <div class="tablewrap"><table><thead><tr>
    <th>Element</th><th>Current state</th><th>Desired state</th><th>Alignment</th><th>Gaps</th>
  </tr></thead><tbody>{rows}</tbody></table></div>
</section>
{diagram_html}
{pairs_html}
</body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)


# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Build a McKinsey 7S alignment assessment.")
    ap.add_argument("spec")
    ap.add_argument("--outdir", default=".")
    args = ap.parse_args()

    with open(args.spec, "r", encoding="utf-8") as f:
        spec = json.load(f)

    comp = compute(spec)

    meta = spec.get("meta", {}) or {}
    base = meta.get("company") or meta.get("title") or "7s_assessment"
    slug = "".join(c if c.isalnum() else "_" for c in base).strip("_") or "7s_assessment"
    os.makedirs(args.outdir, exist_ok=True)

    diagram_png = render_diagram(comp["elements"], os.path.join(args.outdir, f"{slug}_7s_web"))
    xlsx_path = os.path.join(args.outdir, f"{slug}_7s_assessment.xlsx")
    docx_path = os.path.join(args.outdir, f"{slug}_alignment_memo.docx")
    html_path = os.path.join(args.outdir, f"{slug}_7s_assessment.html")

    build_xlsx(xlsx_path, spec, comp, diagram_png)
    build_docx(docx_path, spec, comp, diagram_png)
    build_html(html_path, spec, comp, diagram_png)

    print("Wrote:")
    for p in (xlsx_path, docx_path, html_path):
        print("  " + p)
    if diagram_png and os.path.exists(diagram_png):
        print("  " + diagram_png + " (embedded in xlsx/docx/html)")
    else:
        print("  7S web diagram skipped (install graphviz, the graphviz package, and Pillow to render it)")

    print(f"\nOverall alignment: {comp['overall_label']} ({comp['overall_pct']})")
    if comp["hard_avg"] is not None:
        print(f"Hard elements average: {score_label(round(comp['hard_avg'], 1))}")
    if comp["soft_avg"] is not None:
        print(f"Soft elements average: {score_label(round(comp['soft_avg'], 1))}")
    if comp["weakest"]:
        print(f"Priority elements (alignment <= 2): {', '.join(comp['weakest'])}")
    else:
        print("No element scores 2 or below.")
    if comp["pairs"]:
        mis = [p for p in comp["pairs"] if p["misaligned"]]
        print(f"Pairwise alignment: {len(comp['pairs'])} pair(s), {len(mis)} misaligned")
        for p in mis:
            print(f"  MISALIGNED  {p['a']} <-> {p['b']}: {p['score']}")


if __name__ == "__main__":
    main()
