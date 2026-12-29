#!/usr/bin/env python3
"""
build_vrio.py, VRIO Analyzer generator.

Reads a JSON spec describing a company's resources and capabilities and
produces three deliverables:
  1. <company>_vrio_analysis.xlsx, a color-coded Excel workbook (Read Me
     sheet plus a bordered VRIO table).
  2. <company>_vrio_report.html, a self-contained interactive HTML report
     (inline CSS and JS, filterable by implication).
  3. <company>_vrio_memo.docx, a Word memo (methodology, table, findings).

Usage:
    python3 build_vrio.py spec.json --outdir ./out

See references/frameworks.md for the JSON schema, the decision logic, and a
full worked example.
"""

import argparse
import json
import os
import re
import sys


# ----------------------------------------------------------------------------
# Decision logic and color key
# ----------------------------------------------------------------------------
IMPLICATIONS = {
    "Sustained Competitive Advantage": {
        "fill": "C6EFCE",
        "font": "006100",
        "economic": "Above-normal returns, durable",
    },
    "Temporary Competitive Advantage": {
        "fill": "E2EFDA",
        "font": "375623",
        "economic": "Above-normal returns, temporarily",
    },
    "Unexploited Competitive Advantage": {
        "fill": "FFEB9C",
        "font": "9C6500",
        "economic": "Potential above-normal returns not captured",
    },
    "Competitive Parity": {
        "fill": "FFEB9C",
        "font": "9C6500",
        "economic": "Normal returns",
    },
    "Competitive Disadvantage": {
        "fill": "FFC7CE",
        "font": "9C0006",
        "economic": "Below-normal returns",
    },
    "Incomplete": {
        "fill": "F2F2F2",
        "font": "7F7F7F",
        "economic": "Cannot be determined, missing attribute(s)",
    },
}

IMPLICATION_ORDER = [
    "Sustained Competitive Advantage",
    "Unexploited Competitive Advantage",
    "Temporary Competitive Advantage",
    "Competitive Parity",
    "Competitive Disadvantage",
    "Incomplete",
]

NAVY = "1F3864"


def normalize_bool(val):
    """Accept True/False, 'yes'/'no', or None/blank. Returns True, False, or
    None (unknown, the template case)."""
    if val is None:
        return None
    if isinstance(val, bool):
        return val
    if isinstance(val, (int, float)):
        return bool(val)
    if isinstance(val, str):
        v = val.strip().lower()
        if v == "":
            return None
        if v in ("true", "yes", "y", "1"):
            return True
        if v in ("false", "no", "n", "0"):
            return False
    return None


def yn(b):
    if b is True:
        return "Yes"
    if b is False:
        return "No"
    return ""


def compute_implication(v, r, i, o):
    """Apply the VRIO decision logic in order. Returns the implication name.
    Stops at the first attribute that is False, and returns 'Incomplete' if
    an attribute needed to reach a verdict is unknown (None)."""
    if v is None:
        return "Incomplete"
    if v is False:
        return "Competitive Disadvantage"
    if r is None:
        return "Incomplete"
    if r is False:
        return "Competitive Parity"
    if i is None:
        return "Incomplete"
    if i is False:
        return "Temporary Competitive Advantage"
    if o is None:
        return "Incomplete"
    if o is False:
        return "Unexploited Competitive Advantage"
    return "Sustained Competitive Advantage"


def compute(spec):
    """Process the spec into a list of resource dicts with computed fields,
    plus a summary count per implication."""
    resources = spec.get("resources", []) or []
    rows = []
    for res in resources:
        name = res.get("name", "") or "(unnamed resource)"
        v = normalize_bool(res.get("valuable"))
        r = normalize_bool(res.get("rare"))
        i = normalize_bool(res.get("inimitable"))
        o = normalize_bool(res.get("organized"))
        implication = compute_implication(v, r, i, o)
        info = IMPLICATIONS[implication]
        rows.append({
            "name": name,
            "valuable": v,
            "rare": r,
            "inimitable": i,
            "organized": o,
            "implication": implication,
            "economic": info["economic"],
            "fill": info["fill"],
            "font": info["font"],
            "notes": res.get("notes", "") or "",
        })

    summary = {k: 0 for k in IMPLICATION_ORDER}
    for row in rows:
        summary[row["implication"]] += 1

    return rows, summary


def safe_filename(text):
    text = (text or "Company").strip() or "Company"
    text = re.sub(r"[^A-Za-z0-9._ -]", "", text)
    text = re.sub(r"\s+", "_", text)
    return text or "Company"


# ----------------------------------------------------------------------------
# Excel
# ----------------------------------------------------------------------------
def build_xlsx(path, spec, rows, summary):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    meta = spec.get("meta", {}) or {}
    company = meta.get("company", "Company")
    title = meta.get("title") or f"{company} VRIO Analysis"

    wb = Workbook()

    thin = Side(style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    header_fill = PatternFill("solid", fgColor=NAVY)
    header_font = Font(bold=True, color="FFFFFF")
    wrap = Alignment(wrap_text=True, vertical="top")
    center = Alignment(horizontal="center", vertical="center")

    def style_header(ws, row, col_start, col_end):
        for c in range(col_start, col_end + 1):
            cell = ws.cell(row=row, column=c)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = border

    # ---- Read Me sheet ----
    rm = wb.active
    rm.title = "Read Me"
    rm.sheet_view.showGridLines = False
    rm.column_dimensions["A"].width = 34
    rm.column_dimensions["B"].width = 86

    r = 1
    rm.cell(row=r, column=1, value=title).font = Font(bold=True, size=16, color=NAVY)
    r += 1
    rm.cell(row=r, column=1, value=f"Company: {company}").font = Font(italic=True, size=10, color="595959")
    r += 1
    author = meta.get("author", "")
    date = meta.get("date", "")
    if author or date:
        rm.cell(row=r, column=1, value=f"{author}    {date}".strip()).font = Font(italic=True, size=10, color="595959")
        r += 1
    r += 1

    rm.cell(row=r, column=1, value="What VRIO tests").font = Font(bold=True, size=12, color=NAVY)
    r += 1
    intro = ("VRIO evaluates each resource or capability on four attributes, in order, "
             "to determine whether it produces a competitive advantage and whether that "
             "advantage will last.")
    rm.cell(row=r, column=1, value=intro).alignment = wrap
    rm.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
    rm.row_dimensions[r].height = 32
    r += 2

    attrs = [
        ("Valuable", "Does it let the firm exploit an opportunity or neutralize a threat."),
        ("Rare", "Do few or no competitors also possess it."),
        ("Inimitable", "Is it costly or slow for competitors to imitate or substitute."),
        ("Organized", "Is the firm organized (structure, systems, incentives) to exploit it."),
    ]
    rm.cell(row=r, column=1, value="Attribute").font = Font(bold=True)
    rm.cell(row=r, column=2, value="Question").font = Font(bold=True)
    r += 1
    for a, q in attrs:
        rm.cell(row=r, column=1, value=a)
        rm.cell(row=r, column=2, value=q).alignment = wrap
        r += 1
    r += 1

    rm.cell(row=r, column=1, value="Decision logic (evaluated in this order)").font = Font(bold=True, size=12, color=NAVY)
    r += 1
    logic_rows = [
        ("Not Valuable", "Competitive Disadvantage", "Below-normal returns"),
        ("Valuable, not Rare", "Competitive Parity", "Normal returns"),
        ("Valuable, Rare, not Inimitable", "Temporary Competitive Advantage", "Above-normal returns, temporarily"),
        ("Valuable, Rare, Inimitable, not Organized", "Unexploited Competitive Advantage", "Potential not captured, organize to exploit"),
        ("Valuable, Rare, Inimitable, Organized", "Sustained Competitive Advantage", "Above-normal returns, durable"),
    ]
    rm.cell(row=r, column=1, value="Condition").font = Font(bold=True)
    rm.cell(row=r, column=2, value="Implication (economic consequence)").font = Font(bold=True)
    r += 1
    for cond, impl, econ in logic_rows:
        rm.cell(row=r, column=1, value=cond).alignment = wrap
        cell = rm.cell(row=r, column=2, value=f"{impl}, {econ}")
        cell.alignment = wrap
        info = IMPLICATIONS[impl]
        cell.fill = PatternFill("solid", fgColor=info["fill"])
        cell.font = Font(color=info["font"], bold=True)
        r += 1
    r += 1

    rm.cell(row=r, column=1, value="Color key").font = Font(bold=True, size=12, color=NAVY)
    r += 1
    for impl in ["Sustained Competitive Advantage", "Temporary Competitive Advantage",
                 "Competitive Parity", "Unexploited Competitive Advantage",
                 "Competitive Disadvantage", "Incomplete"]:
        info = IMPLICATIONS[impl]
        cell = rm.cell(row=r, column=1, value=impl)
        cell.fill = PatternFill("solid", fgColor=info["fill"])
        cell.font = Font(color=info["font"], bold=True)
        rm.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        r += 1
    r += 1
    rm.cell(row=r, column=1, value=("To re-score, edit the JSON spec (valuable, rare, inimitable, "
                                     "organized per resource) and re-run the build script.")).alignment = wrap
    rm.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)

    # ---- VRIO Table sheet ----
    ws = wb.create_sheet("VRIO Table")
    ws.sheet_view.showGridLines = False
    headers = ["Resource", "Valuable", "Rare", "Inimitable", "Organized",
               "Implication", "Economic Return", "Notes"]
    widths = [30, 11, 9, 12, 12, 32, 30, 46]
    for idx, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w

    hdr_row = 1
    for c, h in enumerate(headers, start=1):
        ws.cell(row=hdr_row, column=c, value=h)
    style_header(ws, hdr_row, 1, len(headers))
    ws.freeze_panes = "A2"

    row_i = hdr_row + 1
    for res in rows:
        ws.cell(row=row_i, column=1, value=res["name"]).alignment = wrap
        ws.cell(row=row_i, column=2, value=yn(res["valuable"])).alignment = center
        ws.cell(row=row_i, column=3, value=yn(res["rare"])).alignment = center
        ws.cell(row=row_i, column=4, value=yn(res["inimitable"])).alignment = center
        ws.cell(row=row_i, column=5, value=yn(res["organized"])).alignment = center
        impl_cell = ws.cell(row=row_i, column=6, value=res["implication"])
        impl_cell.fill = PatternFill("solid", fgColor=res["fill"])
        impl_cell.font = Font(color=res["font"], bold=True)
        impl_cell.alignment = wrap
        ws.cell(row=row_i, column=7, value=res["economic"]).alignment = wrap
        ws.cell(row=row_i, column=8, value=res["notes"]).alignment = wrap
        for c in range(1, len(headers) + 1):
            ws.cell(row=row_i, column=c).border = border
        ws.row_dimensions[row_i].height = 30
        row_i += 1

    # summary block
    row_i += 1
    ws.cell(row=row_i, column=1, value="Summary").font = Font(bold=True, size=12, color=NAVY)
    row_i += 1
    for impl in IMPLICATION_ORDER:
        count = summary.get(impl, 0)
        if impl == "Incomplete" and count == 0:
            continue
        label_cell = ws.cell(row=row_i, column=1, value=impl)
        info = IMPLICATIONS[impl]
        label_cell.fill = PatternFill("solid", fgColor=info["fill"])
        label_cell.font = Font(color=info["font"], bold=True)
        ws.cell(row=row_i, column=2, value=count).alignment = center
        row_i += 1

    wb.save(path)


# ----------------------------------------------------------------------------
# HTML
# ----------------------------------------------------------------------------
def build_html(path, spec, rows, summary):
    import html as htmllib

    def esc(x):
        return htmllib.escape(str(x)) if x is not None else ""

    meta = spec.get("meta", {}) or {}
    company = meta.get("company", "Company")
    title = meta.get("title") or f"{company} VRIO Analysis"
    author = meta.get("author", "")
    date = meta.get("date", "")

    all_implications = ["Sustained Competitive Advantage", "Temporary Competitive Advantage",
                         "Unexploited Competitive Advantage", "Competitive Parity",
                         "Competitive Disadvantage", "Incomplete"]

    summary_cards = ""
    for impl in all_implications:
        count = summary.get(impl, 0)
        if impl == "Incomplete" and count == 0:
            continue
        info = IMPLICATIONS[impl]
        summary_cards += (
            f'<button class="card filterbtn" data-impl="{esc(impl)}" '
            f'style="border-color:#{info["fill"]}">'
            f'<span class="count" style="color:#{info["font"]}">{count}</span>'
            f'<span class="label">{esc(impl)}</span></button>'
        )

    table_rows = ""
    for res in rows:
        table_rows += (
            f'<tr data-impl="{esc(res["implication"])}">'
            f'<td class="name">{esc(res["name"])}</td>'
            f'<td class="b">{esc(yn(res["valuable"]))}</td>'
            f'<td class="b">{esc(yn(res["rare"]))}</td>'
            f'<td class="b">{esc(yn(res["inimitable"]))}</td>'
            f'<td class="b">{esc(yn(res["organized"]))}</td>'
            f'<td><span class="pill" style="background:#{res["fill"]};color:#{res["font"]}">'
            f'{esc(res["implication"])}</span></td>'
            f'<td class="econ">{esc(res["economic"])}</td>'
            f'<td class="notes">{esc(res["notes"])}</td>'
            f'</tr>'
        )

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ font-family: -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif;
          margin: 0; background: #f6f7f9; color: #1a1a1a; }}
  header {{ background: #1F3864; color: #fff; padding: 22px 30px; }}
  header .kicker {{ text-transform: uppercase; letter-spacing: .08em; font-size: 11px; opacity: .8; }}
  header h1 {{ margin: 4px 0 0; font-size: 22px; }}
  header .meta {{ font-size: 13px; opacity: .9; margin-top: 6px; }}
  .wrap {{ margin: 22px 30px; }}
  .cards {{ display: flex; flex-wrap: wrap; gap: 12px; margin-bottom: 20px; }}
  .card {{ flex: 1 1 150px; background: #fff; border: 2px solid #ddd; border-radius: 10px;
           padding: 12px 14px; cursor: pointer; text-align: left; font-family: inherit;
           box-shadow: 0 1px 3px rgba(0,0,0,.06); }}
  .card.active {{ outline: 3px solid #1F3864; }}
  .card .count {{ display: block; font-size: 26px; font-weight: 700; }}
  .card .label {{ display: block; font-size: 12px; color: #444; margin-top: 2px; }}
  .block {{ background: #fff; border-radius: 10px; padding: 18px 22px;
            box-shadow: 0 1px 3px rgba(0,0,0,.08); }}
  h2 {{ font-size: 16px; color: #1F3864; margin: 0 0 12px; }}
  .tablewrap {{ overflow-x: auto; }}
  table {{ border-collapse: collapse; width: 100%; font-size: 13px; }}
  th, td {{ border: 1px solid #dfe3ea; padding: 8px 10px; text-align: left; vertical-align: top; }}
  th {{ background: #1F3864; color: #fff; position: sticky; top: 0; }}
  td.b {{ text-align: center; font-weight: 600; }}
  td.name {{ font-weight: 600; min-width: 170px; }}
  td.notes {{ min-width: 220px; color: #444; }}
  .pill {{ display: inline-block; padding: 3px 10px; border-radius: 10px; font-weight: 700; font-size: 12px; white-space: nowrap; }}
  .hidden-row {{ display: none; }}
  footer {{ text-align: center; font-size: 11px; color: #888; padding: 20px; }}
</style>
</head>
<body>
<header>
  <div class="kicker">VRIO analysis, resource-based view</div>
  <h1>{esc(title)}</h1>
  <div class="meta">{esc(author)}{" &middot; " if author and date else ""}{esc(date)}</div>
</header>
<div class="wrap">
  <div class="cards" id="cards">
    <button class="card filterbtn active" data-impl="__all__" style="border-color:#1F3864">
      <span class="count" style="color:#1F3864">{len(rows)}</span>
      <span class="label">All resources</span>
    </button>
    {summary_cards}
  </div>
  <div class="block">
    <h2>VRIO table</h2>
    <div class="tablewrap">
      <table id="vriotable">
        <thead>
          <tr>
            <th>Resource</th><th>Valuable</th><th>Rare</th><th>Inimitable</th>
            <th>Organized</th><th>Implication</th><th>Economic return</th><th>Notes</th>
          </tr>
        </thead>
        <tbody>
          {table_rows}
        </tbody>
      </table>
    </div>
  </div>
</div>
<footer>Click a card above to filter the table by implication. Generated by the VRIO Analyzer skill.</footer>
<script>
  var buttons = document.querySelectorAll('.filterbtn');
  buttons.forEach(function (btn) {{
    btn.addEventListener('click', function () {{
      buttons.forEach(function (b) {{ b.classList.remove('active'); }});
      btn.classList.add('active');
      var impl = btn.getAttribute('data-impl');
      var rows = document.querySelectorAll('#vriotable tbody tr');
      rows.forEach(function (row) {{
        if (impl === '__all__' || row.getAttribute('data-impl') === impl) {{
          row.classList.remove('hidden-row');
        }} else {{
          row.classList.add('hidden-row');
        }}
      }});
    }});
  }});
</script>
</body>
</html>
"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)


# ----------------------------------------------------------------------------
# Word
# ----------------------------------------------------------------------------
def build_docx(path, spec, rows, summary):
    from docx import Document
    from docx.shared import Pt, RGBColor
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    meta = spec.get("meta", {}) or {}
    company = meta.get("company", "Company")
    title = meta.get("title") or f"{company} VRIO Analysis"
    author = meta.get("author", "")
    date = meta.get("date", "")

    navy = RGBColor(0x1F, 0x38, 0x64)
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
        r.font.color.rgb = navy
        return p

    title_p = doc.add_paragraph()
    tr = title_p.add_run(title)
    tr.bold = True
    tr.font.size = Pt(20)
    tr.font.color.rgb = navy

    sub = doc.add_paragraph()
    sr = sub.add_run(f"{author}    {date}".strip())
    sr.italic = True
    sr.font.size = Pt(9)
    sr.font.color.rgb = RGBColor(0x59, 0x59, 0x59)

    # methodology
    heading("Methodology", 14)
    doc.add_paragraph(
        "VRIO is a resource-based view tool used to determine whether a resource or "
        "capability produces a competitive advantage, and whether that advantage can "
        "last. Each resource is tested against four attributes, in order, Valuable, "
        "Rare, Inimitable (costly to imitate), and Organized (the firm is structured "
        "to exploit it). The point where a resource fails a test determines the "
        "competitive implication, ranging from Competitive Disadvantage (not valuable) "
        "to Sustained Competitive Advantage (all four attributes present)."
    )

    # findings, lead with sustained then unexploited
    heading("Findings", 14)

    sustained = [x for x in rows if x["implication"] == "Sustained Competitive Advantage"]
    unexploited = [x for x in rows if x["implication"] == "Unexploited Competitive Advantage"]
    temporary = [x for x in rows if x["implication"] == "Temporary Competitive Advantage"]
    parity = [x for x in rows if x["implication"] == "Competitive Parity"]
    disadvantage = [x for x in rows if x["implication"] == "Competitive Disadvantage"]
    incomplete = [x for x in rows if x["implication"] == "Incomplete"]

    if sustained:
        p = doc.add_paragraph()
        p.add_run("Sustained competitive advantage. ").bold = True
        names = ", ".join(x["name"] for x in sustained)
        p.add_run(f"{names}. These resources are valuable, rare, costly to imitate, "
                   f"and the firm is organized to exploit them. They are the strongest "
                   f"basis for above-normal returns and deserve continued investment "
                   f"and protection.")
    else:
        doc.add_paragraph(
            "Sustained competitive advantage. No resource in this analysis currently "
            "clears all four attributes. Review the Unexploited and Temporary items "
            "below for the nearest candidates."
        )

    if unexploited:
        p = doc.add_paragraph()
        p.add_run("Unexploited competitive advantage, fix the organization. ").bold = True
        names = ", ".join(x["name"] for x in unexploited)
        p.add_run(f"{names}. These resources are valuable, rare, and costly to imitate, "
                   f"but the firm is not organized to capture the value. This is usually "
                   f"the most actionable finding available, the fix is internal (structure, "
                   f"incentives, process, management attention), not a new resource.")

    if temporary:
        p = doc.add_paragraph()
        p.add_run("Temporary competitive advantage. ").bold = True
        names = ", ".join(x["name"] for x in temporary)
        p.add_run(f"{names}. Valuable and rare today, but imitable. Expect competitors "
                   f"to close the gap, plan the next move before margins compress.")

    if parity:
        p = doc.add_paragraph()
        p.add_run("Competitive parity. ").bold = True
        names = ", ".join(x["name"] for x in parity)
        p.add_run(f"{names}. Valuable but not rare, table stakes rather than an edge.")

    if disadvantage:
        p = doc.add_paragraph()
        p.add_run("Competitive disadvantage. ").bold = True
        names = ", ".join(x["name"] for x in disadvantage)
        p.add_run(f"{names}. Not valuable as currently deployed, a candidate for "
                   f"divestment, retirement, or fundamental rework.")

    if incomplete:
        p = doc.add_paragraph()
        p.add_run("Incomplete. ").bold = True
        names = ", ".join(x["name"] for x in incomplete)
        p.add_run(f"{names}. One or more attributes were not provided, gather the "
                   f"missing inputs to reach a verdict.")

    # table
    heading("VRIO table", 14)
    headers = ["Resource", "Valuable", "Rare", "Inimitable", "Organized", "Implication", "Notes"]
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = h
        shade(hdr[i], "1F3864", "FFFFFF", bold=True)
    for res in rows:
        cells = t.add_row().cells
        cells[0].text = res["name"]
        cells[1].text = yn(res["valuable"])
        cells[2].text = yn(res["rare"])
        cells[3].text = yn(res["inimitable"])
        cells[4].text = yn(res["organized"])
        cells[5].text = res["implication"]
        shade(cells[5], res["fill"], res["font"], bold=True)
        cells[6].text = res["notes"]

    # summary
    heading("Summary counts", 13)
    for impl in IMPLICATION_ORDER:
        count = summary.get(impl, 0)
        if impl == "Incomplete" and count == 0:
            continue
        doc.add_paragraph(f"{impl}: {count}", style="List Bullet")

    heading("Next steps", 13)
    doc.add_paragraph(
        "Protect and invest behind every Sustained Competitive Advantage resource, "
        "these are the firm's genuine moats.", style="List Bullet")
    if unexploited:
        doc.add_paragraph(
            "Prioritize organizing around the Unexploited resources, ownership, "
            "incentives, and process changes can convert existing assets into "
            "captured returns without new investment in the resource itself.",
            style="List Bullet")
    if temporary:
        doc.add_paragraph(
            "Plan the follow-on move for Temporary Competitive Advantage resources "
            "before competitors imitate them.", style="List Bullet")
    doc.add_paragraph(
        "Revisit this analysis when a resource's rarity or imitability changes, "
        "for example a patent issuing or expiring, a key hire or departure, or a "
        "competitor closing a capability gap.", style="List Bullet")

    doc.save(path)


# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Build a VRIO analysis workbook, HTML report, and memo.")
    ap.add_argument("spec", help="Path to the JSON spec file.")
    ap.add_argument("--outdir", default=".", help="Output directory (created if missing).")
    args = ap.parse_args()

    with open(args.spec, "r", encoding="utf-8") as f:
        spec = json.load(f)

    os.makedirs(args.outdir, exist_ok=True)

    meta = spec.get("meta", {}) or {}
    company = meta.get("company", "Company")
    base = safe_filename(company)

    rows, summary = compute(spec)

    xlsx_path = os.path.join(args.outdir, f"{base}_vrio_analysis.xlsx")
    html_path = os.path.join(args.outdir, f"{base}_vrio_report.html")
    docx_path = os.path.join(args.outdir, f"{base}_vrio_memo.docx")

    build_xlsx(xlsx_path, spec, rows, summary)
    build_html(html_path, spec, rows, summary)
    build_docx(docx_path, spec, rows, summary)

    print(f"VRIO analysis for {company}")
    print(f"Resources analyzed: {len(rows)}")
    print("Summary by implication:")
    for impl in IMPLICATION_ORDER:
        count = summary.get(impl, 0)
        if impl == "Incomplete" and count == 0:
            continue
        print(f"  {impl}: {count}")
    print("")
    print("Files written:")
    print(f"  {xlsx_path}")
    print(f"  {html_path}")
    print(f"  {docx_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
