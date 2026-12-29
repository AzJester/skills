"""
generate_brief.py
Astrion AI Weekly Intelligence Brief generator.

Reads a JSON config, validates it against the voice rules and structural
requirements, and writes a branded DOCX file.

Usage:
    python generate_brief.py --config week_input.json
    python generate_brief.py --config week_input.json --output custom_name.docx
"""

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


# ---------------------------------------------------------------------------
# Brand constants
# ---------------------------------------------------------------------------

COLORS = {
    "force":       RGBColor(0x44, 0x2C, 0x81),
    "sky":         RGBColor(0x29, 0xAA, 0xE1),
    "refraction":  RGBColor(0x1E, 0xD8, 0x72),
    "midnight":    RGBColor(0x22, 0x22, 0x30),
    "platinum":    RGBColor(0xDD, 0xDD, 0xDD),
    "silver":      RGBColor(0xBD, 0xBD, 0xBD),
    "supernova":   RGBColor(0xFF, 0xAF, 0x2E),
    "twilight":    RGBColor(0xFC, 0x54, 0x42),
    "paper":       RGBColor(0xF7, 0xF7, 0xFA),
    "ink":         RGBColor(0x1A, 0x1A, 0x24),
    "white":       RGBColor(0xFF, 0xFF, 0xFF),
}

HEX = {
    "force":      "442C81",
    "sky":        "29AAE1",
    "refraction": "1ED872",
    "midnight":   "222230",
    "platinum":   "DDDDDD",
    "silver":     "BDBDBD",
    "supernova":  "FFAF2E",
    "twilight":   "FC5442",
    "paper":      "F7F7FA",
    "ink":        "1A1A24",
    "white":      "FFFFFF",
}

ACCENT_TO_COLOR = {
    "force":      "force",
    "sky":        "sky",
    "refraction": "refraction",
    "supernova":  "supernova",
    "twilight":   "twilight",
}

SEVERITY_TO_COLOR = {
    "HIGH":     "twilight",
    "ELEVATED": "supernova",
}

BODY_FONT = "Verdana"


# ---------------------------------------------------------------------------
# Voice scanner
# ---------------------------------------------------------------------------

BANNED_WORDS = [
    "delve", "intricate", "tapestry", "interplay", "foster", "garner",
    "underscore", "pivotal", "showcase", "multifaceted", "nuanced",
    "landscape", "realm", "crucial", "cornerstone", "seamless",
    "transformative", "robust", "groundbreaking", "synergy", "holistic",
    "vibrant", "bustling", "renowned", "esteemed", "unwavering",
    "testament", "cutting-edge", "game-changing", "noteworthy",
    "comprehensive",
]

BANNED_OPENERS = [
    "Moreover", "Furthermore", "Additionally", "That said",
    "Indeed", "Notably",
]

EM_DASH = "\u2014"


def scan_text(label, text, violations):
    """Scan a text field for banned content. Append violations to the list."""
    if not isinstance(text, str):
        return

    if EM_DASH in text:
        violations.append(f"[{label}] contains an em dash. Use a period, comma, colon, or parentheses.")

    for word in BANNED_WORDS:
        pattern = r"\b" + re.escape(word) + r"\b"
        if re.search(pattern, text, flags=re.IGNORECASE):
            violations.append(f"[{label}] contains banned word: '{word}'.")

    leverage_pattern = r"\bleverag(?:e|es|ed|ing)\b"
    if re.search(leverage_pattern, text, flags=re.IGNORECASE):
        violations.append(f"[{label}] uses 'leverage' as a verb. Replace with 'use', 'apply', or 'adopt'.")

    not_just_pattern = r"\bnot just\b[^.]*\bbut\b"
    if re.search(not_just_pattern, text, flags=re.IGNORECASE):
        violations.append(f"[{label}] uses a 'not just X, but Y' construction. Pick one side.")

    for opener in BANNED_OPENERS:
        opener_pattern = r"(^|\.\s+)" + re.escape(opener) + r"\b"
        if re.search(opener_pattern, text):
            violations.append(f"[{label}] starts a sentence or paragraph with banned opener: '{opener}'.")


def validate_config(config):
    """Run structural and voice validation. Return list of violation strings."""
    violations = []

    required_top = ["date", "headline", "bluf", "section1_cards",
                    "section2_cards", "section3_actions", "so_what"]
    for key in required_top:
        if key not in config:
            violations.append(f"Missing required top-level field: '{key}'.")
    if violations:
        return violations

    if len(config["section1_cards"]) != 2:
        violations.append(f"section1_cards must have exactly 2 cards (got {len(config['section1_cards'])}).")
    if len(config["section2_cards"]) != 2:
        violations.append(f"section2_cards must have exactly 2 cards (got {len(config['section2_cards'])}).")
    if len(config["section3_actions"]) != 3:
        violations.append(f"section3_actions must have exactly 3 actions (got {len(config['section3_actions'])}).")

    for i, card in enumerate(config["section2_cards"]):
        sev = card.get("severity")
        if sev not in ("HIGH", "ELEVATED"):
            violations.append(f"section2_cards[{i}].severity must be HIGH or ELEVATED (got '{sev}').")

    scan_text("headline", config.get("headline", ""), violations)
    scan_text("bluf", config.get("bluf", ""), violations)

    for i, card in enumerate(config.get("section1_cards", [])):
        scan_text(f"section1_cards[{i}].title", card.get("title", ""), violations)
        scan_text(f"section1_cards[{i}].body", card.get("body", ""), violations)

    for i, card in enumerate(config.get("section2_cards", [])):
        scan_text(f"section2_cards[{i}].title", card.get("title", ""), violations)
        scan_text(f"section2_cards[{i}].body", card.get("body", ""), violations)

    for i, action in enumerate(config.get("section3_actions", [])):
        scan_text(f"section3_actions[{i}].title", action.get("title", ""), violations)
        scan_text(f"section3_actions[{i}].body", action.get("body", ""), violations)

    so_what = config.get("so_what", {})
    scan_text("so_what.statement", so_what.get("statement", ""), violations)
    scan_text("so_what.body", so_what.get("body", ""), violations)

    return violations


# ---------------------------------------------------------------------------
# DOCX helpers
# ---------------------------------------------------------------------------

def shade_cell(cell, hex_color):
    """Apply a solid fill color to a table cell."""
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def set_cell_borders(cell, color_hex, sides=("top", "left", "bottom", "right"), size_pt=4):
    """Set borders on a table cell. size_pt is in eighths of a point."""
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_borders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        border = OxmlElement(f"w:{side}")
        if side in sides:
            border.set(qn("w:val"), "single")
            border.set(qn("w:sz"), str(size_pt))
            border.set(qn("w:color"), color_hex)
        else:
            border.set(qn("w:val"), "nil")
        tc_borders.append(border)
    tc_pr.append(tc_borders)


def set_cell_top_accent(cell, color_hex, size_pt=24):
    """Top-only accent bar on a card cell. Size is eighths of a point."""
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_borders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        border = OxmlElement(f"w:{side}")
        if side == "top":
            border.set(qn("w:val"), "single")
            border.set(qn("w:sz"), str(size_pt))
            border.set(qn("w:color"), color_hex)
        else:
            border.set(qn("w:val"), "nil")
        tc_borders.append(border)
    tc_pr.append(tc_borders)


def set_cell_left_accent(cell, color_hex, size_pt=32):
    """Left-only accent bar on a cell."""
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_borders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        border = OxmlElement(f"w:{side}")
        if side == "left":
            border.set(qn("w:val"), "single")
            border.set(qn("w:sz"), str(size_pt))
            border.set(qn("w:color"), color_hex)
        else:
            border.set(qn("w:val"), "nil")
        tc_borders.append(border)
    tc_pr.append(tc_borders)


def set_cell_margins(cell, top=0.1, bottom=0.1, left=0.12, right=0.12):
    """Set internal cell padding in inches."""
    tc_pr = cell._tc.get_or_add_tcPr()
    margins = OxmlElement("w:tcMar")
    for side, val_in in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(int(val_in * 1440)))
        node.set(qn("w:type"), "dxa")
        margins.append(node)
    tc_pr.append(margins)


def add_letter_spacing(run, spacing_pt):
    """Apply letter spacing (in points) to a run."""
    rpr = run._element.get_or_add_rPr()
    spacing = OxmlElement("w:spacing")
    spacing.set(qn("w:val"), str(int(spacing_pt * 20)))
    rpr.append(spacing)


def styled_run(paragraph, text, *, color="ink", size=10, bold=False,
               all_caps=False, letter_spacing=0):
    """Add a styled run to a paragraph and return it."""
    run = paragraph.add_run(text)
    run.font.name = BODY_FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = COLORS[color]
    if all_caps:
        run.font.all_caps = True
    if letter_spacing:
        add_letter_spacing(run, letter_spacing)
    return run


def set_paragraph_spacing(paragraph, before_pt=0, after_pt=0, line_pt=None):
    pf = paragraph.paragraph_format
    pf.space_before = Pt(before_pt)
    pf.space_after = Pt(after_pt)
    if line_pt:
        pf.line_spacing = Pt(line_pt)


def set_table_full_width(table, total_width_in):
    """Force a table to span the requested width by setting tblW and column widths."""
    tbl_pr = table._element.find(qn("w:tblPr"))
    if tbl_pr is None:
        tbl_pr = OxmlElement("w:tblPr")
        table._element.insert(0, tbl_pr)
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(int(total_width_in * 1440)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_pr_layout = tbl_pr.find(qn("w:tblLayout"))
    if tbl_pr_layout is None:
        tbl_pr_layout = OxmlElement("w:tblLayout")
        tbl_pr.append(tbl_pr_layout)
    tbl_pr_layout.set(qn("w:type"), "fixed")


def add_blank_paragraph(doc, size_pt=6):
    """Spacer paragraph between blocks."""
    p = doc.add_paragraph()
    set_paragraph_spacing(p, before_pt=0, after_pt=0)
    run = p.add_run("")
    run.font.size = Pt(size_pt)
    return p


# ---------------------------------------------------------------------------
# Section builders
# ---------------------------------------------------------------------------

def build_masthead(doc, headline, date_str, page_width_in):
    """Full-bleed dark masthead at the top of page 1."""
    table = doc.add_table(rows=1, cols=1)
    set_table_full_width(table, page_width_in)
    cell = table.rows[0].cells[0]
    shade_cell(cell, HEX["midnight"])
    set_cell_margins(cell, top=0.35, bottom=0.4, left=0.4, right=0.4)
    set_cell_borders(cell, HEX["midnight"], size_pt=0)

    # First paragraph: brand line + date row, simulated by two paragraphs
    p_brand = cell.paragraphs[0]
    set_paragraph_spacing(p_brand, before_pt=0, after_pt=2)
    styled_run(p_brand, "ASTRION INTEL",
               color="sky", size=10, bold=True,
               all_caps=True, letter_spacing=2)

    p_title = cell.add_paragraph()
    set_paragraph_spacing(p_title, before_pt=0, after_pt=2)
    styled_run(p_title, "AI Weekly Intelligence Brief",
               color="white", size=22, bold=True)

    p_meta = cell.add_paragraph()
    set_paragraph_spacing(p_meta, before_pt=2, after_pt=10)
    styled_run(p_meta, f"{date_str.upper()}   |   ",
               color="silver", size=9, all_caps=False, letter_spacing=1)
    styled_run(p_meta, "Defense AI Intelligence",
               color="platinum", size=10)

    p_headline = cell.add_paragraph()
    set_paragraph_spacing(p_headline, before_pt=6, after_pt=0)
    styled_run(p_headline, headline,
               color="white", size=16, bold=True)

    add_blank_paragraph(doc, size_pt=8)


def build_bluf(doc, bluf_text, page_width_in):
    table = doc.add_table(rows=1, cols=1)
    set_table_full_width(table, page_width_in)
    cell = table.rows[0].cells[0]
    shade_cell(cell, HEX["paper"])
    set_cell_top_accent(cell, HEX["supernova"], size_pt=32)
    set_cell_margins(cell, top=0.18, bottom=0.18, left=0.2, right=0.2)

    p_label = cell.paragraphs[0]
    set_paragraph_spacing(p_label, before_pt=0, after_pt=4)
    styled_run(p_label, "BLUF",
               color="force", size=9, bold=True,
               all_caps=True, letter_spacing=2)

    p_body = cell.add_paragraph()
    p_body.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    set_paragraph_spacing(p_body, before_pt=0, after_pt=0, line_pt=15)
    styled_run(p_body, bluf_text, color="ink", size=11)

    add_blank_paragraph(doc, size_pt=10)


def build_section_header(doc, number, label, page_width_in):
    """Section number + label + sky divider line."""
    table = doc.add_table(rows=1, cols=2)
    set_table_full_width(table, page_width_in)
    table.columns[0].width = Inches(0.7)
    table.columns[1].width = Inches(page_width_in - 0.7)
    table.rows[0].cells[0].width = Inches(0.7)
    table.rows[0].cells[1].width = Inches(page_width_in - 0.7)

    num_cell = table.rows[0].cells[0]
    set_cell_margins(num_cell, top=0, bottom=0, left=0, right=0.1)
    set_cell_borders(num_cell, HEX["white"], size_pt=0)
    p_num = num_cell.paragraphs[0]
    set_paragraph_spacing(p_num, before_pt=0, after_pt=0)
    styled_run(p_num, number, color="force", size=28, bold=True)

    label_cell = table.rows[0].cells[1]
    set_cell_margins(label_cell, top=0.05, bottom=0, left=0, right=0)
    set_cell_borders(label_cell, HEX["white"], size_pt=0)
    label_cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p_lab = label_cell.paragraphs[0]
    set_paragraph_spacing(p_lab, before_pt=8, after_pt=2)
    styled_run(p_lab, label,
               color="force", size=11, bold=True,
               all_caps=True, letter_spacing=1.5)

    # Divider
    p_div = doc.add_paragraph()
    set_paragraph_spacing(p_div, before_pt=0, after_pt=0)
    p_pr = p_div._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "8")
    bottom.set(qn("w:color"), HEX["sky"])
    bottom.set(qn("w:space"), "1")
    pbdr.append(bottom)
    p_pr.append(pbdr)

    add_blank_paragraph(doc, size_pt=8)


def build_card(cell, card, page_width_in, *, with_severity=False):
    """Populate a single card cell."""
    shade_cell(cell, HEX["paper"])
    accent = card.get("accent", "sky")
    accent_hex = HEX[ACCENT_TO_COLOR.get(accent, "sky")]
    set_cell_top_accent(cell, accent_hex, size_pt=24)
    set_cell_margins(cell, top=0.16, bottom=0.18, left=0.18, right=0.18)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP

    p_eyebrow = cell.paragraphs[0]
    set_paragraph_spacing(p_eyebrow, before_pt=0, after_pt=2)
    styled_run(p_eyebrow, card.get("eyebrow", ""),
               color="sky", size=8, bold=True,
               all_caps=True, letter_spacing=1)

    p_title = cell.add_paragraph()
    set_paragraph_spacing(p_title, before_pt=0, after_pt=4)
    styled_run(p_title, card.get("title", ""),
               color="ink", size=13, bold=True)

    p_body = cell.add_paragraph()
    p_body.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    set_paragraph_spacing(p_body, before_pt=0, after_pt=4, line_pt=14)
    styled_run(p_body, card.get("body", ""),
               color="ink", size=10)

    if with_severity:
        sev = card.get("severity", "ELEVATED")
        sev_color = SEVERITY_TO_COLOR.get(sev, "supernova")
        p_sev = cell.add_paragraph()
        set_paragraph_spacing(p_sev, before_pt=4, after_pt=0)
        styled_run(p_sev, "SEVERITY  ",
                   color="silver", size=8, bold=True,
                   all_caps=True, letter_spacing=1.5)
        styled_run(p_sev, sev,
                   color=sev_color, size=9, bold=True,
                   all_caps=True, letter_spacing=1.5)


def build_two_card_row(doc, cards, page_width_in, *, with_severity=False):
    """Render two cards side by side, with a thin gutter column between them."""
    gutter_in = 0.18
    side_in = (page_width_in - gutter_in) / 2.0

    table = doc.add_table(rows=1, cols=3)
    set_table_full_width(table, page_width_in)
    widths = [side_in, gutter_in, side_in]
    for col, w in zip(table.columns, widths):
        col.width = Inches(w)
    for cell, w in zip(table.rows[0].cells, widths):
        cell.width = Inches(w)

    build_card(table.rows[0].cells[0], cards[0], side_in,
               with_severity=with_severity)

    gutter = table.rows[0].cells[1]
    shade_cell(gutter, HEX["white"])
    set_cell_borders(gutter, HEX["white"], size_pt=0)
    set_cell_margins(gutter, top=0, bottom=0, left=0, right=0)

    build_card(table.rows[0].cells[2], cards[1], side_in,
               with_severity=with_severity)

    add_blank_paragraph(doc, size_pt=10)


def build_action_item(doc, action, page_width_in):
    table = doc.add_table(rows=1, cols=1)
    set_table_full_width(table, page_width_in)
    cell = table.rows[0].cells[0]
    shade_cell(cell, HEX["paper"])
    set_cell_left_accent(cell, HEX["force"], size_pt=32)
    set_cell_margins(cell, top=0.14, bottom=0.16, left=0.2, right=0.2)

    p_title = cell.paragraphs[0]
    set_paragraph_spacing(p_title, before_pt=0, after_pt=3)
    styled_run(p_title, action.get("title", ""),
               color="force", size=12, bold=True)

    p_body = cell.add_paragraph()
    p_body.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    set_paragraph_spacing(p_body, before_pt=0, after_pt=0, line_pt=14)
    styled_run(p_body, action.get("body", ""),
               color="ink", size=10)

    add_blank_paragraph(doc, size_pt=6)


def build_so_what(doc, so_what, page_width_in):
    table = doc.add_table(rows=1, cols=1)
    set_table_full_width(table, page_width_in)
    cell = table.rows[0].cells[0]
    shade_cell(cell, HEX["paper"])
    set_cell_left_accent(cell, HEX["supernova"], size_pt=40)
    set_cell_margins(cell, top=0.2, bottom=0.22, left=0.24, right=0.24)

    p_label = cell.paragraphs[0]
    set_paragraph_spacing(p_label, before_pt=0, after_pt=4)
    styled_run(p_label, "SO WHAT FOR ASTRION",
               color="force", size=9, bold=True,
               all_caps=True, letter_spacing=2)

    p_stmt = cell.add_paragraph()
    set_paragraph_spacing(p_stmt, before_pt=0, after_pt=4)
    styled_run(p_stmt, so_what.get("statement", ""),
               color="force", size=14, bold=True)

    p_body = cell.add_paragraph()
    p_body.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    set_paragraph_spacing(p_body, before_pt=0, after_pt=0, line_pt=14)
    styled_run(p_body, so_what.get("body", ""),
               color="ink", size=10)

    add_blank_paragraph(doc, size_pt=10)


def build_footer_block(doc, date_str, page_width_in):
    """Three-column footer at end of body. Not a Word footer (kept inline for control)."""
    # Top divider line
    p_div = doc.add_paragraph()
    set_paragraph_spacing(p_div, before_pt=0, after_pt=4)
    p_pr = p_div._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:color"), HEX["platinum"])
    bottom.set(qn("w:space"), "1")
    pbdr.append(bottom)
    p_pr.append(pbdr)

    table = doc.add_table(rows=1, cols=3)
    set_table_full_width(table, page_width_in)
    col_w = page_width_in / 3.0
    for col in table.columns:
        col.width = Inches(col_w)
    for cell in table.rows[0].cells:
        cell.width = Inches(col_w)
        set_cell_margins(cell, top=0.1, bottom=0.1, left=0.1, right=0.1)
        set_cell_borders(cell, HEX["white"], size_pt=0)

    # Left
    left = table.rows[0].cells[0]
    p1 = left.paragraphs[0]
    set_paragraph_spacing(p1, before_pt=0, after_pt=2)
    styled_run(p1, "CURATED BY",
               color="silver", size=8, bold=True,
               all_caps=True, letter_spacing=1.5)
    p2 = left.add_paragraph()
    set_paragraph_spacing(p2, before_pt=0, after_pt=0)
    styled_run(p2, "Shane Turner, D.B.A.",
               color="ink", size=9)

    # Center
    center = table.rows[0].cells[1]
    p1 = center.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_paragraph_spacing(p1, before_pt=0, after_pt=2)
    styled_run(p1, "BRIEF DATE",
               color="silver", size=8, bold=True,
               all_caps=True, letter_spacing=1.5)
    p2 = center.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_paragraph_spacing(p2, before_pt=0, after_pt=0)
    styled_run(p2, date_str, color="ink", size=9)

    # Right
    right = table.rows[0].cells[2]
    p1 = right.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_paragraph_spacing(p1, before_pt=0, after_pt=2)
    styled_run(p1, "MISSION-DRIVEN | INNOVATION-LED",
               color="supernova", size=9, bold=True,
               letter_spacing=0.5)
    p2 = right.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_paragraph_spacing(p2, before_pt=0, after_pt=0)
    styled_run(p2, "AI Weekly Intelligence Brief",
               color="silver", size=8)


# ---------------------------------------------------------------------------
# Document orchestration
# ---------------------------------------------------------------------------

def build_document(config, output_path):
    doc = Document()

    # Page setup
    section = doc.sections[0]
    section.page_height = Inches(11.0)
    section.page_width = Inches(8.5)
    section.top_margin = Inches(0.5)
    section.bottom_margin = Inches(0.5)
    section.left_margin = Inches(0.6)
    section.right_margin = Inches(0.6)

    page_width_in = 8.5 - 0.6 - 0.6  # 7.3 in usable

    # Default style
    normal = doc.styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(10)
    normal.font.color.rgb = COLORS["ink"]

    build_masthead(doc, config["headline"], config["date"], page_width_in)
    build_bluf(doc, config["bluf"], page_width_in)

    build_section_header(doc, "01", "AI Development and Tactical Use", page_width_in)
    build_two_card_row(doc, config["section1_cards"], page_width_in,
                       with_severity=False)

    build_section_header(doc, "02", "AI Security and Threat Landscape", page_width_in)
    build_two_card_row(doc, config["section2_cards"], page_width_in,
                       with_severity=True)

    build_section_header(doc, "03", "Strategic Adaptation for Contractors", page_width_in)
    for action in config["section3_actions"]:
        build_action_item(doc, action, page_width_in)

    build_so_what(doc, config["so_what"], page_width_in)

    build_footer_block(doc, config["date"], page_width_in)

    doc.save(output_path)


def derive_output_name(date_str):
    """Convert 'DD Mon YYYY' to ISO date and build the filename."""
    fmt_in = "%d %b %Y"
    try:
        d = datetime.strptime(date_str, fmt_in)
        iso = d.strftime("%Y-%m-%d")
    except ValueError:
        iso = date_str.replace(" ", "_")
    return f"Astrion_AI_Weekly_Intelligence_Brief_{iso}.docx"


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Generate the Astrion AI Weekly Intelligence Brief.")
    parser.add_argument("--config", required=True, help="Path to the input JSON config.")
    parser.add_argument("--output", help="Output DOCX path. Auto-named from date if omitted.")
    parser.add_argument("--skip-validation", action="store_true",
                        help="Bypass voice and structure validation. Use only for testing.")
    args = parser.parse_args()

    config_path = Path(args.config)
    if not config_path.exists():
        print(f"Error: config file not found: {config_path}", file=sys.stderr)
        sys.exit(2)

    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)

    if not args.skip_validation:
        violations = validate_config(config)
        if violations:
            print("Voice or structure violations detected. Brief NOT generated.", file=sys.stderr)
            print("", file=sys.stderr)
            for v in violations:
                print(f"  - {v}", file=sys.stderr)
            print("", file=sys.stderr)
            print("Fix the config and re-run. Use --skip-validation only for diagnostic testing.", file=sys.stderr)
            sys.exit(1)

    if args.output:
        output_path = Path(args.output)
    else:
        output_path = config_path.parent / derive_output_name(config["date"])

    build_document(config, str(output_path))
    print(f"Brief written to: {output_path}")


if __name__ == "__main__":
    main()
