#!/usr/bin/env python3
"""
build_bidder_matrix.py

Generates an XLSX bidder comparison matrix from a structured competitors JSON.

Input JSON format:
{
  "opportunity_id": "AFLCMC-FA8730-26",
  "customer": "USAF AFLCMC",
  "capture_lead": "Sarah Chen",
  "bidders": [
    {
      "name": "Offeror",
      "type": "Offeror",
      "capability_fit": "High",
      "past_performance_relevance": "Highly Relevant",
      "customer_relationship": "Strong",
      "certifications": "Match - CMMC L3 since 2019, ISO 27001",
      "personnel_scale": "Sufficient",
      "probable_price": "Competitive",
      "discriminators": ["Continuous CMMC L3", "Incumbent on adjacent contract"],
      "known_weaknesses": [],
      "incumbency": "Adjacent prior work",
      "confidence": "High",
      "public_sources": ["USAspending.gov", "CMMC marketplace"],
      "notes": "Anchor position for the pursuit"
    },
    ...
  ]
}

Usage:
    python build_bidder_matrix.py competitors.json --output matrix.xlsx
"""

import sys
import json
import argparse
from datetime import datetime


COLUMNS = [
    ("Bidder", 24),
    ("Bidder Type", 14),
    ("Capability Fit", 30),
    ("Past Performance Relevance", 22),
    ("Customer Relationship", 20),
    ("Certifications", 30),
    ("Personnel and Scale", 24),
    ("Probable Price Position", 22),
    ("Discriminators", 50),
    ("Known Weaknesses", 50),
    ("Incumbency Status", 24),
    ("Confidence in Assessment", 20),
    ("Public Sources Cited", 50),
    ("Notes", 40),
]

CAPABILITY_FILLS = {
    "High": "C6EFCE",
    "Medium": "FFEB9C",
    "Low": "FFC7CE",
    "Unknown": "D9D9D9",
}

RELATIONSHIP_FILLS = {
    "Strong": "C6EFCE",
    "Working": "FFEB9C",
    "None": "FFC7CE",
    "Unknown": "D9D9D9",
}


def build_workbook(data, output_path):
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
    ws.title = "Bidder Comparison"

    # Header rows
    ws["A1"] = "Bidder Comparison Matrix"
    ws["A1"].font = Font(size=18, bold=True)
    ws.merge_cells(f"A1:{get_column_letter(len(COLUMNS))}1")

    ws["A2"] = (f"Opportunity: {data.get('opportunity_id', 'TBD')} | "
                f"Customer: {data.get('customer', 'TBD')} | "
                f"Capture Lead: {data.get('capture_lead', 'TBD')} | "
                f"Date: {datetime.now().strftime('%Y-%m-%d')}")
    ws.merge_cells(f"A2:{get_column_letter(len(COLUMNS))}2")

    ws["A3"] = ("Confidence note: assessments based on public sources only. Inferred assessments "
                "are labeled in the Notes column. Low-confidence assessments need additional capture work.")
    ws["A3"].font = Font(size=9, italic=True)
    ws.merge_cells(f"A3:{get_column_letter(len(COLUMNS))}3")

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
    bidders = data.get("bidders", [])
    offeror_fill = PatternFill("solid", fgColor="DCE6F1")

    for row_idx, bidder in enumerate(bidders, 5):
        is_offeror = (bidder.get("type", "").lower() == "offeror")

        discriminators = bidder.get("discriminators", [])
        if isinstance(discriminators, list):
            discriminators_text = "\n".join(f"- {d}" for d in discriminators) if discriminators else ""
        else:
            discriminators_text = str(discriminators)

        weaknesses = bidder.get("known_weaknesses", [])
        if isinstance(weaknesses, list):
            weaknesses_text = "\n".join(f"- {w}" for w in weaknesses) if weaknesses else "None identified"
        else:
            weaknesses_text = str(weaknesses)

        sources = bidder.get("public_sources", [])
        if isinstance(sources, list):
            sources_text = "\n".join(f"- {s}" for s in sources) if sources else ""
        else:
            sources_text = str(sources)

        capability_fit = bidder.get("capability_fit", "Unknown")
        relationship = bidder.get("customer_relationship", "Unknown")
        confidence = bidder.get("confidence", "Unknown")

        values = [
            bidder.get("name", ""),
            bidder.get("type", ""),
            capability_fit,
            bidder.get("past_performance_relevance", ""),
            relationship,
            bidder.get("certifications", ""),
            bidder.get("personnel_scale", ""),
            bidder.get("probable_price", ""),
            discriminators_text,
            weaknesses_text,
            bidder.get("incumbency", ""),
            confidence,
            sources_text,
            bidder.get("notes", ""),
        ]

        for col_idx, value in enumerate(values, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            if is_offeror:
                cell.fill = offeror_fill

        # Capability Fit column conditional formatting (overrides offeror fill)
        cap_fill = CAPABILITY_FILLS.get(capability_fit)
        if cap_fill and not is_offeror:
            ws.cell(row=row_idx, column=3).fill = PatternFill("solid", fgColor=cap_fill)

        # Customer Relationship column conditional formatting (overrides offeror fill)
        rel_fill = RELATIONSHIP_FILLS.get(relationship)
        if rel_fill and not is_offeror:
            ws.cell(row=row_idx, column=5).fill = PatternFill("solid", fgColor=rel_fill)

        # Low confidence highlight
        if confidence == "Low":
            ws.cell(row=row_idx, column=12).font = Font(color="D17F00", bold=True)

    last_row = 4 + len(bidders)

    # Data validation dropdowns
    dropdowns = {
        "B": '"Offeror,Competitor"',
        "C": '"High,Medium,Low,Unknown"',
        "D": '"Highly Relevant,Relevant,Somewhat Relevant,Not Relevant,Unknown"',
        "E": '"Strong,Working,None,Unknown"',
        "F": '"Match,Partial,Gap,Unknown"',
        "G": '"Sufficient,Tight,Insufficient,Unknown"',
        "H": '"Aggressive,Competitive,Premium,Unknown"',
        "K": '"Incumbent,Adjacent prior work,No prior work,Unknown"',
        "L": '"High,Medium,Low"',
    }
    for col, formula in dropdowns.items():
        dv = DataValidation(type="list", formula1=formula, allow_blank=True)
        dv.add(f"{col}5:{col}{last_row}")
        ws.add_data_validation(dv)

    # Summary section
    summary_start = last_row + 2
    ws.cell(row=summary_start, column=1, value="Summary").font = Font(bold=True, size=14)
    ws.cell(row=summary_start + 1, column=1, value="Total bidders profiled")
    ws.cell(row=summary_start + 1, column=2, value=len(bidders))

    # Capability fit counts
    cap_counts = {}
    confidence_counts = {}
    for bidder in bidders:
        cap = bidder.get("capability_fit", "Unknown")
        cap_counts[cap] = cap_counts.get(cap, 0) + 1
        conf = bidder.get("confidence", "Unknown")
        confidence_counts[conf] = confidence_counts.get(conf, 0) + 1

    row = summary_start + 2
    ws.cell(row=row, column=1, value="By Capability Fit").font = Font(bold=True)
    for k in ("High", "Medium", "Low", "Unknown"):
        if k in cap_counts:
            row += 1
            ws.cell(row=row, column=1, value=f"  {k}")
            ws.cell(row=row, column=2, value=cap_counts[k])

    row += 2
    ws.cell(row=row, column=1, value="By Confidence in Assessment").font = Font(bold=True)
    for k in ("High", "Medium", "Low"):
        if k in confidence_counts:
            row += 1
            ws.cell(row=row, column=1, value=f"  {k}")
            ws.cell(row=row, column=2, value=confidence_counts[k])
            if k == "Low" and confidence_counts[k] > 0:
                ws.cell(row=row, column=2).font = Font(color="D17F00", bold=True)

    # Freeze and filter
    ws.freeze_panes = "B5"
    from openpyxl.utils import get_column_letter
    ws.auto_filter.ref = f"A4:{get_column_letter(len(COLUMNS))}{last_row}"

    wb.save(output_path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("competitors_json", help="Path to competitors JSON")
    parser.add_argument("--output", required=True, help="Path to output XLSX")
    args = parser.parse_args()

    with open(args.competitors_json) as f:
        data = json.load(f)

    build_workbook(data, args.output)

    bidders = data.get("bidders", [])
    print(f"Wrote bidder comparison matrix to {args.output}")
    print(f"  Opportunity: {data.get('opportunity_id', 'TBD')}")
    print(f"  Bidders profiled: {len(bidders)}")

    cap_counts = {}
    for bidder in bidders:
        cap = bidder.get("capability_fit", "Unknown")
        cap_counts[cap] = cap_counts.get(cap, 0) + 1
    for k in ("High", "Medium", "Low", "Unknown"):
        if k in cap_counts:
            print(f"    Capability Fit {k}: {cap_counts[k]}")


if __name__ == "__main__":
    main()
