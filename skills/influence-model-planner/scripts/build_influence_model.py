#!/usr/bin/env python3
"""
build_influence_model.py - McKinsey Influence Model plan builder.

Reads a JSON spec (a stated change plus four scored levers) and produces:
  1. <slug>_influence_model.xlsx - Read Me, a Levers table (score color-coded
     1 to 5, interventions, owner, notes), and a Readiness Summary sheet.
  2. <slug>_plan.docx             - the change (from -> to), the readiness
     verdict, the diagram, the four levers with interventions, next steps.
  3. <slug>_influence_model.html  - self-contained interactive view, four
     lever cards arranged around the stated change, readiness header.
  4. <slug>_diagram.png           - a central "Change" node with the four
     lever nodes arranged around it, colored by score. Embedded in all three
     files above.

Usage:
    python3 build_influence_model.py spec.json --outdir ./out

See references/frameworks.md for the framework, the readiness computation,
the gap rule, and the JSON schema.
"""

import argparse
import base64
import html
import json
import os

LEVER_ORDER = ["role_modeling", "understanding_conviction", "reinforcement", "skills"]

LEVER_LABELS = {
    "role_modeling": "Role modeling",
    "understanding_conviction": "Understanding and conviction",
    "reinforcement": "Reinforcement mechanisms",
    "skills": "Skills",
}

LEVER_TAGLINES = {
    "role_modeling": "I see others, especially leaders and peers I respect, acting this way.",
    "understanding_conviction": "I understand the change and I believe in it.",
    "reinforcement": "Structures, processes, incentives, and systems reinforce the change.",
    "skills": "I have the skills and confidence to behave the new way.",
}

FILL = {"green": "C6EFCE", "amber": "FFEB9C", "red": "FFC7CE", "none": "E7E6E6"}
FONT = {"green": "006100", "amber": "9C6500", "red": "9C0006", "none": "595959"}
HEX_BG = {"green": "#C6EFCE", "amber": "#FFEB9C", "red": "#FFC7CE", "none": "#E7E6E6"}
HEX_TEXT = {"green": "#2e7d32", "amber": "#b8860b", "red": "#c62828", "none": "#757575"}
BAND_HEX = {"Strong": "#2e7d32", "Moderate": "#b8860b", "At risk": "#c62828"}


# ----------------------------------------------------------------------------
# Scoring and readiness
# ----------------------------------------------------------------------------
def get_score(lever):
    raw = (lever or {}).get("score")
    try:
        val = int(raw)
    except (TypeError, ValueError):
        return None
    if val < 1:
        val = 1
    if val > 5:
        val = 5
    return val


def score_band(score):
    if score is None:
        return "none"
    if score >= 4:
        return "green"
    if score == 3:
        return "amber"
    return "red"


def score_label(score):
    return "Not yet scored" if score is None else f"{score}/5"


def compute_readiness(spec):
    levers = spec.get("levers", {}) or {}
    scores = {}
    for key in LEVER_ORDER:
        scores[key] = get_score(levers.get(key, {}))

    scored = [s for s in scores.values() if s is not None]
    if len(scored) == 4:
        average = sum(scored) / 4.0
        if average >= 4:
            band = "Strong"
        elif average >= 3:
            band = "Moderate"
        else:
            band = "At risk"
        complete = True
    elif scored:
        average = sum(scored) / len(scored)
        band = "Incomplete (partially scored)"
        complete = False
    else:
        average = None
        band = "Template (not yet scored)"
        complete = False

    gaps = [k for k in LEVER_ORDER if scores[k] is not None and scores[k] <= 2]

    return {"scores": scores, "average": average, "band": band,
            "gaps": gaps, "complete": complete}


# ----------------------------------------------------------------------------
# Diagram
# ----------------------------------------------------------------------------
def render_diagram(spec, readiness, out_base):
    try:
        from graphviz import Digraph
        from PIL import Image  # noqa: F401  (kept alongside graphviz per the guard)
    except Exception:
        return None

    change = spec.get("change", {}) or {}
    frm = change.get("from", "") or "current state"
    to = change.get("to", "") or "target state"
    center_label = f"Change\\n{frm} -> {to}"

    positions = {
        "role_modeling": "0,2.3!",
        "understanding_conviction": "2.7,0!",
        "reinforcement": "0,-2.3!",
        "skills": "-2.7,0!",
    }

    try:
        g = Digraph("influence", format="png", engine="neato")
        g.attr(overlap="false", splines="true", dpi="150")
        g.node("CHANGE", center_label, shape="box", style="rounded,filled",
               fillcolor="#1F3864", fontcolor="#ffffff", fontname="Helvetica",
               fontsize="12", pos="0,0!", pin="true", margin="0.22,0.16", width="2.2")

        for key in LEVER_ORDER:
            score = readiness["scores"][key]
            band = score_band(score)
            node_label = f"{LEVER_LABELS[key]}\\n{score_label(score)}"
            g.node(key, node_label, shape="box", style="rounded,filled",
                   fillcolor=HEX_BG[band], fontcolor="#1a1a1a", fontname="Helvetica",
                   fontsize="11", pos=positions[key], pin="true", margin="0.16,0.11")
            g.edge("CHANGE", key, dir="none", color="#5b6472")

        return g.render(filename=out_base, cleanup=True)
    except Exception:
        return None


# ----------------------------------------------------------------------------
# Excel
# ----------------------------------------------------------------------------
def build_xlsx(path, spec, readiness, diagram_png):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    meta = spec.get("meta", {}) or {}
    change = spec.get("change", {}) or {}
    levers = spec.get("levers", {}) or {}

    TITLE = Font(bold=True, size=16, color="1F3864")
    SUB = Font(bold=True, size=12, color="1F3864")
    HEAD = Font(bold=True, color="FFFFFF")
    HEAD_FILL = PatternFill("solid", fgColor="1F3864")
    BOLD = Font(bold=True)
    thin = Side(style="thin", color="C9CED6")
    BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
    LEFT_TOP = Alignment(horizontal="left", vertical="top", wrap_text=True)
    CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)

    wb = Workbook()

    def head(ws, row, c1, c2):
        for c in range(c1, c2 + 1):
            cell = ws.cell(row=row, column=c)
            cell.font = HEAD
            cell.fill = HEAD_FILL
            cell.alignment = CENTER
            cell.border = BORDER

    # --- Read Me ---
    ws = wb.active
    ws.title = "Read Me"
    ws["A1"] = meta.get("title", "Influence Model Plan")
    ws["A1"].font = TITLE
    r = 3
    for k, v in [
        ("Owner", meta.get("author", "")),
        ("Date", meta.get("date", "")),
        ("Change (from)", change.get("from", "")),
        ("Change (to)", change.get("to", "")),
    ]:
        ws.cell(row=r, column=1, value=k).font = BOLD
        cell = ws.cell(row=r, column=2, value=v)
        cell.alignment = LEFT_TOP
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=6)
        r += 1
    r += 1
    ws.cell(row=r, column=1, value="Readiness").font = SUB
    r += 1
    band = readiness["band"]
    avg_text = "n/a" if readiness["average"] is None else f"{readiness['average']:.2f} / 5"
    ws.cell(row=r, column=1, value="Average score").font = BOLD
    ws.cell(row=r, column=2, value=avg_text)
    r += 1
    ws.cell(row=r, column=1, value="Band").font = BOLD
    band_cell = ws.cell(row=r, column=2, value=band)
    band_hex = BAND_HEX.get(band)
    if band_hex:
        band_cell.font = Font(bold=True, color=band_hex.replace("#", ""))
    r += 2
    for line in [
        "The McKinsey Influence Model holds that lasting behavior change and mindset "
        "change need four levers working together: role modeling, understanding and "
        "conviction, reinforcement mechanisms, and skills.",
        "Overall readiness is the average of the four lever scores (1 to 5). An average "
        "of 4.0 or above is Strong, 3.0 to 3.99 is Moderate, below 3.0 is At risk.",
        "Any lever scoring 2 or below is flagged as a gap on the Readiness Summary sheet, "
        "regardless of the overall average. A single missing lever can sink the whole "
        "change effort even when the other three are strong, so a comfortable average "
        "must not be used to wave off a low score on one lever.",
    ]:
        cell = ws.cell(row=r, column=1, value=line)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
        cell.alignment = LEFT_TOP
        ws.row_dimensions[r].height = 46
        r += 1
    ws.column_dimensions["A"].width = 18
    for c in "BCDEF":
        ws.column_dimensions[c].width = 16

    # --- Levers ---
    ws = wb.create_sheet("Levers")
    ws["A1"] = "The four levers"
    ws["A1"].font = TITLE
    hr = 3
    headers = ["Lever", "Current score (1-5)", "Interventions", "Owner", "Notes"]
    for i, h in enumerate(headers, 1):
        ws.cell(row=hr, column=i, value=h)
    head(ws, hr, 1, len(headers))

    for i, key in enumerate(LEVER_ORDER):
        rr = hr + 1 + i
        lever = levers.get(key, {}) or {}
        score = readiness["scores"][key]
        band_key = score_band(score)

        name_cell = ws.cell(row=rr, column=1, value=f"{LEVER_LABELS[key]}\n{LEVER_TAGLINES[key]}")
        name_cell.alignment = LEFT_TOP
        name_cell.border = BORDER
        name_cell.font = BOLD

        score_cell = ws.cell(row=rr, column=2, value=score_label(score))
        score_cell.alignment = CENTER
        score_cell.border = BORDER
        score_cell.fill = PatternFill("solid", fgColor=FILL[band_key])
        score_cell.font = Font(bold=True, color=FONT[band_key])

        interventions = lever.get("interventions", []) or []
        interv_text = "\n".join(f"- {item}" for item in interventions) or "(none listed)"
        interv_cell = ws.cell(row=rr, column=3, value=interv_text)
        interv_cell.alignment = LEFT_TOP
        interv_cell.border = BORDER

        owner_cell = ws.cell(row=rr, column=4, value=lever.get("owner", ""))
        owner_cell.alignment = LEFT_TOP
        owner_cell.border = BORDER

        notes_cell = ws.cell(row=rr, column=5, value=lever.get("notes", ""))
        notes_cell.alignment = LEFT_TOP
        notes_cell.border = BORDER

        lines = max(len(interventions), 2)
        ws.row_dimensions[rr].height = max(48, lines * 15)

    ws.column_dimensions["A"].width = 26
    ws.column_dimensions["B"].width = 16
    ws.column_dimensions["C"].width = 48
    ws.column_dimensions["D"].width = 20
    ws.column_dimensions["E"].width = 40
    ws.freeze_panes = ws.cell(row=hr + 1, column=1)

    # --- Readiness Summary ---
    ws = wb.create_sheet("Readiness Summary")
    ws["A1"] = "Readiness summary"
    ws["A1"].font = TITLE
    r = 3
    ws.cell(row=r, column=1, value="Average score").font = BOLD
    ws.cell(row=r, column=2, value=avg_text)
    r += 1
    ws.cell(row=r, column=1, value="Band").font = BOLD
    band_cell2 = ws.cell(row=r, column=2, value=band)
    band_fill = {"Strong": "C6EFCE", "Moderate": "FFEB9C", "At risk": "FFC7CE"}.get(band)
    band_font = {"Strong": "006100", "Moderate": "9C6500", "At risk": "9C0006"}.get(band)
    if band_fill:
        band_cell2.fill = PatternFill("solid", fgColor=band_fill)
        band_cell2.font = Font(bold=True, color=band_font)
    r += 2

    ws.cell(row=r, column=1, value="Per-lever scores").font = SUB
    r += 1
    for key in LEVER_ORDER:
        score = readiness["scores"][key]
        band_key = score_band(score)
        ws.cell(row=r, column=1, value=LEVER_LABELS[key])
        sc = ws.cell(row=r, column=2, value=score_label(score))
        sc.fill = PatternFill("solid", fgColor=FILL[band_key])
        sc.font = Font(bold=True, color=FONT[band_key])
        r += 1
    r += 1

    gaps = readiness["gaps"]
    ws.cell(row=r, column=1, value="Gaps flagged").font = SUB
    r += 1
    if gaps:
        for g in gaps:
            gc = ws.cell(row=r, column=1,
                         value=f"{LEVER_LABELS[g]} scored {readiness['scores'][g]}/5, this is a gap.")
            gc.font = Font(bold=True, color="9C0006")
            ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
            r += 1
        note = ws.cell(row=r, column=1,
                       value="A gap at this level can undermine the entire change even where "
                             "the other levers are strong. Treat it as a blocking risk.")
        note.alignment = LEFT_TOP
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
        ws.row_dimensions[r].height = 32
        r += 1
    else:
        ok = ws.cell(row=r, column=1,
                     value="No lever scored 2 or below." if readiness["complete"]
                     else "Not all levers are scored yet; gaps cannot be fully assessed.")
        ok.font = Font(bold=True, color="006100" if readiness["complete"] else "595959")
        r += 1

    r += 1
    if diagram_png and os.path.exists(diagram_png):
        try:
            from openpyxl.drawing.image import Image as XLImage
            img = XLImage(diagram_png)
            img.width = int(img.width * 0.6)
            img.height = int(img.height * 0.6)
            ws.add_image(img, f"A{r + 1}")
        except Exception:
            pass

    ws.column_dimensions["A"].width = 36
    ws.column_dimensions["B"].width = 16
    for c in "CDE":
        ws.column_dimensions[c].width = 16

    wb.save(path)


# ----------------------------------------------------------------------------
# Word
# ----------------------------------------------------------------------------
def build_docx(path, spec, readiness, diagram_png):
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    meta = spec.get("meta", {}) or {}
    change = spec.get("change", {}) or {}
    levers = spec.get("levers", {}) or {}

    NAVY = RGBColor(0x1F, 0x38, 0x64)
    GRAY = RGBColor(0x59, 0x59, 0x59)

    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    def heading(text, size=14):
        p = doc.add_paragraph()
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(size)
        r.font.color.rgb = NAVY
        return p

    title = doc.add_paragraph()
    tr = title.add_run(meta.get("title", "Influence Model Plan"))
    tr.bold = True
    tr.font.size = Pt(20)
    tr.font.color.rgb = NAVY
    sub = doc.add_paragraph()
    sr = sub.add_run(f"{meta.get('author', '')}   |   {meta.get('date', '')}")
    sr.italic = True
    sr.font.size = Pt(9)
    sr.font.color.rgb = GRAY

    heading("The change", 14)
    p = doc.add_paragraph()
    p.add_run("From: ").bold = True
    p.add_run(change.get("from", ""))
    p2 = doc.add_paragraph()
    p2.add_run("To: ").bold = True
    p2.add_run(change.get("to", ""))

    heading("Readiness verdict", 14)
    band = readiness["band"]
    band_rgb = {"Strong": RGBColor(0x00, 0x61, 0x00),
                "Moderate": RGBColor(0x9C, 0x65, 0x00),
                "At risk": RGBColor(0x9C, 0x00, 0x06)}.get(band, GRAY)
    avg_text = "not yet scored" if readiness["average"] is None else f"{readiness['average']:.2f} out of 5"
    p = doc.add_paragraph()
    r = p.add_run(f"Average score {avg_text}. Readiness is {band}.")
    r.bold = True
    r.font.color.rgb = band_rgb

    gaps = readiness["gaps"]
    if gaps:
        gap_names = ", ".join(LEVER_LABELS[g] for g in gaps)
        p2 = doc.add_paragraph()
        r2 = p2.add_run(f"Gap flagged: {gap_names} scored 2 or below.")
        r2.bold = True
        r2.font.color.rgb = RGBColor(0x9C, 0x00, 0x06)
        doc.add_paragraph(
            "A gap at this level can undermine the entire change even where the "
            "remaining levers are strong. Treat it as a blocking risk to the whole "
            "effort, not a footnote to note and move past."
        )
    elif readiness["complete"]:
        doc.add_paragraph(
            "No lever scored 2 or below. All four levers are at least minimally "
            "present, which is the precondition for the change to actually stick."
        )
    else:
        doc.add_paragraph(
            "This plan is a template or is only partially scored. Score all four "
            "levers to get a readiness verdict and a full gap check."
        )

    if diagram_png and os.path.exists(diagram_png):
        heading("The four levers around the change", 12)
        doc.add_picture(diagram_png, width=Inches(6.3))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

    heading("The four levers", 14)
    for key in LEVER_ORDER:
        lever = levers.get(key, {}) or {}
        score = readiness["scores"][key]
        band_key = score_band(score)
        band_hex = HEX_TEXT[band_key].lstrip("#")

        p = doc.add_paragraph()
        r = p.add_run(f"{LEVER_LABELS[key]}, {score_label(score)}")
        r.bold = True
        r.font.size = Pt(12)
        r.font.color.rgb = RGBColor.from_string(band_hex.upper())

        tag = doc.add_paragraph()
        tag_run = tag.add_run(LEVER_TAGLINES[key])
        tag_run.italic = True
        tag_run.font.color.rgb = GRAY

        interventions = lever.get("interventions", []) or []
        if interventions:
            for item in interventions:
                doc.add_paragraph(item, style="List Bullet")
        else:
            doc.add_paragraph("(no interventions listed)", style="List Bullet")

        p3 = doc.add_paragraph()
        p3.add_run("Owner: ").bold = True
        p3.add_run(lever.get("owner", "") or "(unassigned)")

        if lever.get("notes"):
            p4 = doc.add_paragraph()
            p4.add_run("Notes: ").bold = True
            p4.add_run(lever.get("notes"))

    heading("Next steps", 13)
    if gaps:
        doc.add_paragraph(
            "Assign the named owner to close each flagged gap first, starting with "
            "the lever scored 2 or below, before investing further in the levers "
            "that are already strong.", style="List Bullet")
    doc.add_paragraph(
        "Confirm the interventions with each owner and set a review date to "
        "re-score all four levers, not just the weakest one.", style="List Bullet")
    doc.add_paragraph(
        "Re-run this plan after the interventions land to confirm the readiness "
        "band has moved and no new gap has opened elsewhere.", style="List Bullet")

    doc.save(path)


# ----------------------------------------------------------------------------
# HTML
# ----------------------------------------------------------------------------
CARD_AREA = {
    "role_modeling": "top",
    "understanding_conviction": "right",
    "reinforcement": "bottom",
    "skills": "left",
}


def build_html(path, spec, readiness, diagram_png):
    meta = spec.get("meta", {}) or {}
    change = spec.get("change", {}) or {}
    levers = spec.get("levers", {}) or {}

    def esc(x):
        return html.escape(str(x)) if x is not None else ""

    diagram_b64 = ""
    if diagram_png and os.path.exists(diagram_png):
        with open(diagram_png, "rb") as f:
            diagram_b64 = base64.b64encode(f.read()).decode()

    band = readiness["band"]
    band_hex = BAND_HEX.get(band, "#757575")
    avg_text = "not yet scored" if readiness["average"] is None else f"{readiness['average']:.2f} / 5"

    cards = ""
    for key in LEVER_ORDER:
        lever = levers.get(key, {}) or {}
        score = readiness["scores"][key]
        band_key = score_band(score)
        interventions = lever.get("interventions", []) or []
        interv_html = "".join(f"<li>{esc(i)}</li>" for i in interventions) or "<li>(none listed)</li>"
        notes_html = (f'<div class="notes">{esc(lever.get("notes"))}</div>'
                      if lever.get("notes") else "")
        cards += f"""
        <div class="card area-{CARD_AREA[key]} {band_key}">
          <div class="card-head">
            <span class="lever-name">{esc(LEVER_LABELS[key])}</span>
            <span class="score-badge">{esc(score_label(score))}</span>
          </div>
          <p class="tagline">{esc(LEVER_TAGLINES[key])}</p>
          <ul>{interv_html}</ul>
          <div class="meta-row"><b>Owner</b> {esc(lever.get("owner", "") or "(unassigned)")}</div>
          {notes_html}
        </div>"""

    gap_html = ""
    gaps = readiness["gaps"]
    if gaps:
        names = ", ".join(esc(LEVER_LABELS[g]) for g in gaps)
        gap_html = (f'<div class="gap-banner">Gap flagged. {names} scored 2 or below. '
                    "A gap at this level can undermine the whole change even where the "
                    "other levers are strong.</div>")
    elif readiness["complete"]:
        gap_html = '<div class="ok-banner">No lever scored 2 or below.</div>'

    diagram_html = ""
    if diagram_b64:
        diagram_html = (f'<section class="block"><h2>Diagram</h2>'
                         f'<img class="diagram" src="data:image/png;base64,{diagram_b64}" '
                         f'alt="the four levers arranged around the change"/></section>')

    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(meta.get('title', 'Influence Model Plan'))}</title>
<style>
  *{{box-sizing:border-box}}
  body{{font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;margin:0;
        background:#f6f7f9;color:#1a1a1a}}
  header{{background:#1F3864;color:#fff;padding:22px 28px}}
  header .kicker{{text-transform:uppercase;letter-spacing:.08em;font-size:11px;opacity:.8}}
  header h1{{margin:4px 0 0;font-size:22px}}
  header .meta{{font-size:13px;opacity:.9;margin-top:4px}}
  .readiness-row{{display:flex;gap:18px;margin-top:14px;flex-wrap:wrap}}
  .pill{{background:rgba(255,255,255,.12);border-radius:8px;padding:8px 14px;font-size:13px}}
  .pill b{{display:block;font-size:16px}}
  .band-pill{{background:{band_hex};color:#fff;font-weight:700}}
  .block{{background:#fff;margin:18px 28px;padding:16px 22px;border-radius:10px;
          box-shadow:0 1px 3px rgba(0,0,0,.08)}}
  h2{{font-size:16px;color:#1F3864;margin:0 0 10px}}
  .gap-banner{{margin:18px 28px 0;background:#FFC7CE;color:#9C0006;font-weight:700;
               padding:12px 18px;border-radius:8px;font-size:13px}}
  .ok-banner{{margin:18px 28px 0;background:#C6EFCE;color:#006100;font-weight:700;
              padding:12px 18px;border-radius:8px;font-size:13px}}
  .wheel{{display:grid;margin:18px 28px;
          grid-template-columns:1fr 1.3fr 1fr;
          grid-template-areas:". top ." "left center right" ". bottom .";
          gap:16px;align-items:stretch}}
  .center{{grid-area:center;background:#1F3864;color:#fff;border-radius:10px;
           padding:18px;display:flex;flex-direction:column;justify-content:center;
           text-align:center}}
  .center .kicker{{text-transform:uppercase;letter-spacing:.08em;font-size:11px;opacity:.8}}
  .center .cfrom, .center .cto{{font-size:13px;margin-top:6px}}
  .center .arrow{{font-size:18px;margin:6px 0}}
  .area-top{{grid-area:top}}
  .area-right{{grid-area:right}}
  .area-bottom{{grid-area:bottom}}
  .area-left{{grid-area:left}}
  .card{{background:#fff;border-radius:10px;padding:14px 16px;
         box-shadow:0 1px 3px rgba(0,0,0,.08);border-top:5px solid #ccc}}
  .card.green{{border-top-color:#2e7d32}}
  .card.amber{{border-top-color:#b8860b}}
  .card.red{{border-top-color:#c62828}}
  .card.none{{border-top-color:#9e9e9e}}
  .card-head{{display:flex;justify-content:space-between;align-items:center;margin-bottom:6px}}
  .lever-name{{font-weight:700;font-size:14px;color:#1F3864}}
  .score-badge{{font-size:12px;font-weight:700;padding:2px 9px;border-radius:10px;color:#fff;
                background:#9e9e9e}}
  .card.green .score-badge{{background:#2e7d32}}
  .card.amber .score-badge{{background:#b8860b}}
  .card.red .score-badge{{background:#c62828}}
  .tagline{{font-style:italic;color:#555;font-size:12px;margin:4px 0 8px}}
  .card ul{{margin:0 0 8px 16px;padding:0;font-size:13px}}
  .card li{{margin:3px 0}}
  .meta-row{{font-size:12px;color:#333}}
  .notes{{font-size:12px;color:#666;margin-top:6px;border-top:1px solid #eee;padding-top:6px}}
  .diagram{{max-width:100%;border:1px solid #e3e6ec;border-radius:8px}}
  @media (max-width:760px){{
    .wheel{{grid-template-columns:1fr;grid-template-areas:"top" "left" "center" "right" "bottom"}}
  }}
</style></head><body>
<header>
  <div class="kicker">McKinsey Influence Model</div>
  <h1>{esc(meta.get('title', 'Influence Model Plan'))}</h1>
  <div class="meta">{esc(meta.get('author', ''))} &middot; {esc(meta.get('date', ''))}</div>
  <div class="readiness-row">
    <div class="pill">Average<b>{esc(avg_text)}</b></div>
    <div class="pill band-pill">Readiness<b>{esc(band)}</b></div>
  </div>
</header>
{gap_html}
<div class="wheel">
  <div class="center">
    <div class="kicker">Change</div>
    <div class="cfrom">{esc(change.get('from', ''))}</div>
    <div class="arrow">&#8595;</div>
    <div class="cto">{esc(change.get('to', ''))}</div>
  </div>
  {cards}
</div>
{diagram_html}
</body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)


# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Build an Influence Model plan.")
    ap.add_argument("spec")
    ap.add_argument("--outdir", default=".")
    args = ap.parse_args()

    with open(args.spec, "r", encoding="utf-8") as f:
        spec = json.load(f)

    readiness = compute_readiness(spec)

    meta = spec.get("meta", {}) or {}
    base = meta.get("title") or "influence_model"
    slug = "".join(c if c.isalnum() else "_" for c in base).strip("_") or "influence_model"
    os.makedirs(args.outdir, exist_ok=True)

    diagram_png = render_diagram(spec, readiness, os.path.join(args.outdir, f"{slug}_diagram"))

    xlsx_path = os.path.join(args.outdir, f"{slug}_influence_model.xlsx")
    docx_path = os.path.join(args.outdir, f"{slug}_plan.docx")
    html_path = os.path.join(args.outdir, f"{slug}_influence_model.html")

    build_xlsx(xlsx_path, spec, readiness, diagram_png)
    build_docx(docx_path, spec, readiness, diagram_png)
    build_html(html_path, spec, readiness, diagram_png)

    print("Wrote:")
    for p in (xlsx_path, docx_path, html_path):
        print("  " + p)
    if diagram_png:
        print("  " + diagram_png + " (embedded in xlsx/docx/html)")
    else:
        print("  (diagram skipped, graphviz/pillow/dot not available)")

    print()
    avg_text = "not yet scored" if readiness["average"] is None else f"{readiness['average']:.2f}/5"
    print(f"Readiness: {readiness['band']} (average {avg_text})")
    if readiness["gaps"]:
        for g in readiness["gaps"]:
            print(f"  GAP: {LEVER_LABELS[g]} scored {readiness['scores'][g]}/5")
    else:
        print("  No lever scored 2 or below.")


if __name__ == "__main__":
    main()
