#!/usr/bin/env python3
"""
build_theme_matrix.py

Generates an XLSX theme matrix from a structured theme JSON.

Theme JSON format (same as validate_themes.py):
{
  "solicitation": "FA8730-26-R-0001",
  "agency": "USAF AFLCMC",
  "section": "Volume I Technical",
  "capture_manager": "...",
  "themes": [
    {
      "id": "T-001",
      "title": "...",
      "feature": "...",
      "hot_button": "...",
      "customer_values": "Yes",
      "customer_values_evidence": "...",
      "customer_values_intensity": "Critical",
      "competitor_lacks": "Yes",
      "competitor_lacks_evidence": "...",
      "classification": "Discriminator",
      "ost_category": "Discriminator theme",
      "recommended_emphasis": "High",
      "short_form": "...",
      "litmus_test": "Pass",
      "notes": "..."
    }
  ]
}

Usage:
    python build_theme_matrix.py themes.json --output matrix.xlsx
"""

import sys
import json
import argparse
from pathlib import Path


COLUMNS = [
    ("Theme ID", 10),
    ("Feature", 40),
    ("Hot Button", 30),
    ("Customer Values", 14),
    ("Customer Values Evidence", 40),
    ("Intensity", 14),
    ("Competitor Lacks", 14),
    ("Competitor Lacks Evidence", 50),
    ("Classification", 18),
    ("OST Category", 20),
    ("Emphasis", 12),
    ("Theme Statement (short)", 60),
    ("Litmus Test", 14),
    ("Notes", 40),
]

CLASSIFICATION_FILLS = {
    "Discriminator": "C6EFCE",     # green
    "Me-too": "FFEB9C",            # yellow
    "Irrelevant": "D9D9D9",        # gray
    "Cannot validate": "FFC7CE",   # red
}


def build_matrix(data, output_path):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter
        from openpyxl.worksheet.datavalidation import DataValidation
    except ImportError:
        print("ERROR: openpyxl not installed. Run: pip install openpyxl --break-system-packages")
        sys.exit(2)

    wb = Workbook()
    ws = wb.active
    ws.title = "Theme Matrix"

    # Header rows
    ws["A1"] = "Theme Matrix"
    ws["A1"].font = Font(size=16, bold=True)
    ws.merge_cells(f"A1:{get_column_letter(len(COLUMNS))}1")

    ws["A2"] = (f"Solicitation: {data.get('solicitation', 'TBD')} | "
                f"Agency: {data.get('agency', 'TBD')} | "
                f"Section: {data.get('section', 'TBD')}")
    ws.merge_cells(f"A2:{get_column_letter(len(COLUMNS))}2")

    ws["A3"] = f"Capture Manager: {data.get('capture_manager', '____________________')}"
    ws[f"{get_column_letter(len(COLUMNS) // 2)}3"] = "Date: ____________________"

    # Column headers (row 4)
    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(bold=True, color="FFFFFF")
    header_align = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for col_idx, (col_name, width) in enumerate(COLUMNS, 1):
        cell = ws.cell(row=4, column=col_idx, value=col_name)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_align
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    # Data rows
    themes = data.get("themes", [])
    for row_idx, theme in enumerate(themes, 5):
        values = [
            theme.get("id", ""),
            theme.get("feature", ""),
            theme.get("hot_button", ""),
            theme.get("customer_values", ""),
            theme.get("customer_values_evidence", ""),
            theme.get("customer_values_intensity", ""),
            theme.get("competitor_lacks", ""),
            theme.get("competitor_lacks_evidence", ""),
            theme.get("classification", ""),
            theme.get("ost_category", ""),
            theme.get("recommended_emphasis", ""),
            theme.get("short_form", ""),
            theme.get("litmus_test", ""),
            theme.get("notes", ""),
        ]

        # Determine row fill from classification
        classification = theme.get("classification", "")
        row_fill_color = CLASSIFICATION_FILLS.get(classification)

        for col_idx, value in enumerate(values, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            if row_fill_color:
                cell.fill = PatternFill("solid", fgColor=row_fill_color)

        # Litmus test column gets text formatting
        litmus = theme.get("litmus_test", "")
        litmus_cell = ws.cell(row=row_idx, column=13)
        if litmus == "Pass":
            litmus_cell.font = Font(color="006100")
        elif litmus == "Fail":
            litmus_cell.font = Font(color="9C0006", bold=True)
        elif litmus == "Flag for review":
            litmus_cell.font = Font(color="D17F00")

    last_row = 4 + len(themes)

    # Data validation dropdowns
    cv_dv = DataValidation(type="list", formula1='"Yes,No,Unclear"', allow_blank=True)
    cv_dv.add(f"D5:D{last_row}")
    ws.add_data_validation(cv_dv)

    intensity_dv = DataValidation(
        type="list",
        formula1='"Critical,Important,Background"',
        allow_blank=True,
    )
    intensity_dv.add(f"F5:F{last_row}")
    ws.add_data_validation(intensity_dv)

    cl_dv = DataValidation(
        type="list",
        formula1='"Yes,No,Mixed,Unclear"',
        allow_blank=True,
    )
    cl_dv.add(f"G5:G{last_row}")
    ws.add_data_validation(cl_dv)

    class_dv = DataValidation(
        type="list",
        formula1='"Discriminator,Me-too,Irrelevant,Cannot validate"',
        allow_blank=True,
    )
    class_dv.add(f"I5:I{last_row}")
    ws.add_data_validation(class_dv)

    ost_dv = DataValidation(
        type="list",
        formula1='"Discriminator theme,Strength theme,Compliance theme,None"',
        allow_blank=True,
    )
    ost_dv.add(f"J5:J{last_row}")
    ws.add_data_validation(ost_dv)

    emphasis_dv = DataValidation(
        type="list",
        formula1='"High,Moderate,Low,None"',
        allow_blank=True,
    )
    emphasis_dv.add(f"K5:K{last_row}")
    ws.add_data_validation(emphasis_dv)

    litmus_dv = DataValidation(
        type="list",
        formula1='"Pass,Fail,Flag for review"',
        allow_blank=True,
    )
    litmus_dv.add(f"M5:M{last_row}")
    ws.add_data_validation(litmus_dv)

    # Summary section
    summary_start = last_row + 2
    ws.cell(row=summary_start, column=1, value="Summary").font = Font(bold=True, size=14)
    ws.cell(row=summary_start + 1, column=1, value="Total Themes")
    ws.cell(row=summary_start + 1, column=2, value=len(themes))

    classifications = {}
    ost_categories = {}
    emphasis_levels = {}
    litmus_results = {}
    for theme in themes:
        c = theme.get("classification", "Unknown")
        classifications[c] = classifications.get(c, 0) + 1
        o = theme.get("ost_category", "Unknown")
        ost_categories[o] = ost_categories.get(o, 0) + 1
        e = theme.get("recommended_emphasis", "Unknown")
        emphasis_levels[e] = emphasis_levels.get(e, 0) + 1
        l = theme.get("litmus_test", "Unknown")
        litmus_results[l] = litmus_results.get(l, 0) + 1

    row = summary_start + 2
    ws.cell(row=row, column=1, value="By Classification").font = Font(bold=True)
    for k, v in sorted(classifications.items()):
        row += 1
        ws.cell(row=row, column=1, value=f"  {k}")
        ws.cell(row=row, column=2, value=v)

    row += 2
    ws.cell(row=row, column=1, value="By OST Category").font = Font(bold=True)
    for k, v in sorted(ost_categories.items()):
        row += 1
        ws.cell(row=row, column=1, value=f"  {k}")
        ws.cell(row=row, column=2, value=v)

    row += 2
    ws.cell(row=row, column=1, value="By Recommended Emphasis").font = Font(bold=True)
    for k, v in sorted(emphasis_levels.items()):
        row += 1
        ws.cell(row=row, column=1, value=f"  {k}")
        ws.cell(row=row, column=2, value=v)

    row += 2
    ws.cell(row=row, column=1, value="By Litmus Test").font = Font(bold=True)
    for k, v in sorted(litmus_results.items()):
        row += 1
        ws.cell(row=row, column=1, value=f"  {k}")
        ws.cell(row=row, column=2, value=v)

    # Freeze panes and auto-filter
    ws.freeze_panes = "A5"
    ws.auto_filter.ref = f"A4:{get_column_letter(len(COLUMNS))}{last_row}"

    wb.save(output_path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("themes_json", help="Path to themes JSON")
    parser.add_argument("--output", required=True, help="Path to output XLSX")
    args = parser.parse_args()

    with open(args.themes_json) as f:
        data = json.load(f)

    build_matrix(data, args.output)

    themes = data.get("themes", [])
    print(f"Wrote theme matrix to {args.output}")
    print(f"  Themes: {len(themes)}")

    classifications = {}
    for theme in themes:
        c = theme.get("classification", "Unknown")
        classifications[c] = classifications.get(c, 0) + 1
    for k, v in sorted(classifications.items()):
        print(f"    {k}: {v}")


if __name__ == "__main__":
    main()
