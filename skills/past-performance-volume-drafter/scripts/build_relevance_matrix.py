#!/usr/bin/env python3
"""
build_relevance_matrix.py

Generates an XLSX relevance matrix from a structured contracts JSON.

Input JSON format:
{
  "solicitation": "FA8730-26-R-0001",
  "agency": "USAF AFLCMC",
  "agency_type": "DoD",
  "pp_lead": "Sarah Chen",
  "rfp_recency_window_years": 5,
  "expected_award_date": "2026-09-01",
  "contracts": [
    {
      "id": "PP-001",
      "customer": "USAF AFLCMC",
      "contract_number": "FA8730-22-D-0042",
      "pop_start": "2022-03-15",
      "pop_end": "Active",
      "dollar_value": "$45M",
      "role": "Prime",
      "recency": "Recent",
      "scope_similarity": "Direct match",
      "dollar_magnitude": "Comparable",
      "complexity": "Comparable",
      "customer_type": "Same",
      "contract_type": "Same",
      "overall_relevance": "Highly Relevant",
      "cpars_rating_available": "Yes (per area)",
      "attribution_status": "Confirmed",
      "featuring_decision": "Full narrative",
      "notes": "..."
    }
  ]
}

Usage:
    python build_relevance_matrix.py contracts.json --output matrix.xlsx
"""

import sys
import json
import argparse
from pathlib import Path
from datetime import datetime


COLUMNS = [
    ("Contract ID", 10),
    ("Customer", 30),
    ("Contract Number", 20),
    ("POP Start", 14),
    ("POP End", 14),
    ("Dollar Value", 16),
    ("Offeror Role", 24),
    ("Recency", 14),
    ("Scope Similarity", 24),
    ("Dollar Magnitude", 22),
    ("Complexity", 24),
    ("Customer Type", 22),
    ("Contract Type", 14),
    ("Overall Relevance", 22),
    ("CPARS Rating Available", 22),
    ("Attribution Status", 30),
    ("CPARS Reform Flag", 28),
    ("Featuring Decision", 22),
    ("Notes", 40),
]

RELEVANCE_FILLS = {
    "Highly Relevant": "C6EFCE",
    "Relevant": "D9E8C7",
    "Somewhat Relevant": "FFEB9C",
    "Not Relevant": "D9D9D9",
}

ATTRIBUTION_COLORS = {
    "Confirmed": "006100",                          # green
    "Subcontractor (verified)": "006100",
    "Subcontractor (review needed)": "D17F00",      # orange
    "Ambiguous": "9C0006",                          # red
    "Personnel-based (review needed)": "9C0006",
}


def determine_reform_flag(agency_type, pop_end, expected_award_date):
    """Determine the CPARS reform flag for a contract."""
    if agency_type and agency_type.lower() == "civilian":
        return "N/A (civilian)"
    # For DoD, the relevant date is the new opportunity's award date
    if not expected_award_date:
        return "Verify with contracts/legal"
    try:
        award = datetime.strptime(expected_award_date, "%Y-%m-%d")
        cutover = datetime(2026, 4, 1)
        if award < cutover:
            return "Pre-April 2026"
        else:
            return "Post-April 2026 (transition)"
    except (ValueError, TypeError):
        return "Verify with contracts/legal"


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
    ws.title = "Relevance Matrix"

    # Header rows
    ws["A1"] = "Past Performance Relevance Matrix"
    ws["A1"].font = Font(size=18, bold=True)
    ws.merge_cells(f"A1:{get_column_letter(len(COLUMNS))}1")

    ws["A2"] = (f"Solicitation: {data.get('solicitation', 'TBD')} | "
                f"Agency: {data.get('agency', 'TBD')} | "
                f"Agency Type: {data.get('agency_type', 'TBD')}")
    ws.merge_cells(f"A2:{get_column_letter(len(COLUMNS))}2")

    ws["A3"] = (f"PP Lead: {data.get('pp_lead', '____________________')} | "
                f"Date: {datetime.now().strftime('%Y-%m-%d')} | "
                f"RFP recency window: {data.get('rfp_recency_window_years', 'TBD')} years | "
                f"Expected award: {data.get('expected_award_date', 'TBD')}")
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
    contracts = data.get("contracts", [])
    agency_type = data.get("agency_type", "")
    expected_award = data.get("expected_award_date", "")

    for row_idx, contract in enumerate(contracts, 5):
        reform_flag = determine_reform_flag(agency_type, contract.get("pop_end"), expected_award)
        relevance = contract.get("overall_relevance", "")
        attribution = contract.get("attribution_status", "")

        values = [
            contract.get("id", ""),
            contract.get("customer", ""),
            contract.get("contract_number", ""),
            contract.get("pop_start", ""),
            contract.get("pop_end", ""),
            contract.get("dollar_value", ""),
            contract.get("role", ""),
            contract.get("recency", ""),
            contract.get("scope_similarity", ""),
            contract.get("dollar_magnitude", ""),
            contract.get("complexity", ""),
            contract.get("customer_type", ""),
            contract.get("contract_type", ""),
            relevance,
            contract.get("cpars_rating_available", ""),
            attribution,
            reform_flag,
            contract.get("featuring_decision", ""),
            contract.get("notes", ""),
        ]

        # Determine row fill from relevance
        row_fill_color = RELEVANCE_FILLS.get(relevance)

        for col_idx, value in enumerate(values, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            if row_fill_color:
                cell.fill = PatternFill("solid", fgColor=row_fill_color)

        # Attribution column gets text color
        attribution_color = ATTRIBUTION_COLORS.get(attribution)
        if attribution_color:
            attr_cell = ws.cell(row=row_idx, column=16)
            attr_cell.font = Font(color=attribution_color, bold=("review" in attribution.lower() or "ambiguous" in attribution.lower()))

        # Reform flag in transition gets orange
        if "transition" in reform_flag.lower() or "verify" in reform_flag.lower():
            flag_cell = ws.cell(row=row_idx, column=17)
            flag_cell.font = Font(color="D17F00")

    last_row = 4 + len(contracts)

    # Data validation dropdowns
    dropdowns = {
        "H": '"Recent,Borderline,Older"',
        "I": '"Direct match,Similar,Related-but-different,Dissimilar"',
        "J": '"At or above,Comparable,Smaller,Much smaller"',
        "K": '"Comparable,Simpler,More complex,Different profile"',
        "L": '"Same,Related customer,Related agency,Different"',
        "M": '"Same,Similar,Different"',
        "N": '"Highly Relevant,Relevant,Somewhat Relevant,Not Relevant"',
        "O": '"Yes (per area),Partial,No"',
        "P": '"Confirmed,Subcontractor (verified),Subcontractor (review needed),Ambiguous,Personnel-based (review needed)"',
        "Q": '"N/A (civilian),Pre-April 2026,Post-April 2026 (transition),Verify with contracts/legal"',
        "R": '"Full narrative,Supporting reference,Omit"',
    }
    for col, formula in dropdowns.items():
        dv = DataValidation(type="list", formula1=formula, allow_blank=True)
        dv.add(f"{col}5:{col}{last_row}")
        ws.add_data_validation(dv)

    # Summary section
    summary_start = last_row + 2
    ws.cell(row=summary_start, column=1, value="Summary").font = Font(bold=True, size=14)
    ws.cell(row=summary_start + 1, column=1, value="Total contracts evaluated")
    ws.cell(row=summary_start + 1, column=2, value=len(contracts))

    relevance_counts = {}
    attribution_issues = 0
    cpars_gaps = 0
    transition_flags = 0
    for contract in contracts:
        r = contract.get("overall_relevance", "Unknown")
        relevance_counts[r] = relevance_counts.get(r, 0) + 1
        attr = contract.get("attribution_status", "")
        if "review needed" in attr.lower() or "ambiguous" in attr.lower():
            attribution_issues += 1
        cpars = contract.get("cpars_rating_available", "")
        if cpars in ("No", "Partial"):
            cpars_gaps += 1
        flag = determine_reform_flag(agency_type, contract.get("pop_end"), expected_award)
        if "transition" in flag.lower() or "verify" in flag.lower():
            transition_flags += 1

    row = summary_start + 2
    ws.cell(row=row, column=1, value="By Relevance").font = Font(bold=True)
    for k, v in sorted(relevance_counts.items()):
        row += 1
        ws.cell(row=row, column=1, value=f"  {k}")
        ws.cell(row=row, column=2, value=v)

    row += 2
    ws.cell(row=row, column=1, value="Attribution issues requiring review").font = Font(bold=True)
    ws.cell(row=row, column=2, value=attribution_issues)
    if attribution_issues > 0:
        ws.cell(row=row, column=2).font = Font(color="9C0006", bold=True)

    row += 1
    ws.cell(row=row, column=1, value="CPARS data gaps")
    ws.cell(row=row, column=2, value=cpars_gaps)

    row += 1
    ws.cell(row=row, column=1, value="CPARS reform transition flags")
    ws.cell(row=row, column=2, value=transition_flags)
    if transition_flags > 0:
        ws.cell(row=row, column=2).font = Font(color="D17F00")

    # Freeze and filter
    ws.freeze_panes = "C5"
    ws.auto_filter.ref = f"A4:{get_column_letter(len(COLUMNS))}{last_row}"

    wb.save(output_path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contracts_json", help="Path to contracts JSON")
    parser.add_argument("--output", required=True, help="Path to output XLSX")
    args = parser.parse_args()

    with open(args.contracts_json) as f:
        data = json.load(f)

    build_workbook(data, args.output)

    contracts = data.get("contracts", [])
    print(f"Wrote relevance matrix to {args.output}")
    print(f"  Solicitation: {data.get('solicitation', 'TBD')}")
    print(f"  Contracts evaluated: {len(contracts)}")

    relevance_counts = {}
    for contract in contracts:
        r = contract.get("overall_relevance", "Unknown")
        relevance_counts[r] = relevance_counts.get(r, 0) + 1
    for k, v in sorted(relevance_counts.items()):
        print(f"    {k}: {v}")


if __name__ == "__main__":
    main()
