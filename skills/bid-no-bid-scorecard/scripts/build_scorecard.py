#!/usr/bin/env python3
"""
build_scorecard.py

Builds an XLSX bid/no-bid scorecard from a structured JSON input. Computes the
weighted total, applies gates, generates color-coded output. Produces a
two-worksheet workbook: Scorecard (per-factor) and Summary (recommendation,
gates, flags, missing data).

Input JSON format matches the format used by check_evidence.py.

Usage:
    python build_scorecard.py scorecard.json --output scorecard.xlsx
"""

import sys
import json
import argparse
from pathlib import Path


WEIGHTS = {
    "pwin": 25,
    "capability": 25,
    "competitive_position": 20,
    "price_viability": 15,
    "strategic_fit": 15,
}

FACTOR_LABELS = {
    "pwin": "Pwin",
    "capability": "Capability / Past Performance",
    "competitive_position": "Competitive Position",
    "price_viability": "Price Viability",
    "strategic_fit": "Strategic Fit",
}

RECOMMENDATION_FILLS = {
    "Strong bid": ("006100", "FFFFFF"),
    "Bid": ("C6EFCE", "000000"),
    "Bid with conditions": ("FFEB9C", "000000"),
    "Bid only with executive override": ("FFA500", "000000"),
    "No-bid": ("9C0006", "FFFFFF"),
    "Cannot recommend - evidence needed": ("D9D9D9", "000000"),
}


def score_to_fill(score):
    """Map a 0-10 score to a fill color."""
    if score == 0:
        return "D9D9D9"  # gray for cannot score
    if score <= 3:
        return "FFC7CE"  # red
    if score <= 5:
        return "FFEB9C"  # yellow
    if score <= 7:
        return "C6EFCE"  # light green
    return "63BE7B"  # green


def compute_total(factors):
    total = 0
    weight_used = 0
    cannot_score_count = 0
    for name, data in factors.items():
        score = data.get("score", 0)
        weight = WEIGHTS.get(name, 0)
        if score == 0 and data.get("tier") == "Cannot score":
            cannot_score_count += 1
        else:
            total += score * (weight / 10)
            weight_used += weight
    return total, weight_used, cannot_score_count


def build_workbook(scorecard, output_path):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter
        from openpyxl.worksheet.datavalidation import DataValidation
    except ImportError:
        print("ERROR: openpyxl not installed. Run: pip install openpyxl --break-system-packages")
        sys.exit(2)

    wb = Workbook()
    sc = wb.active
    sc.title = "Scorecard"

    # ====================================================================
    # Scorecard worksheet
    # ====================================================================

    # Header
    sc["A1"] = "Bid/No-Bid Scorecard"
    sc["A1"].font = Font(size=18, bold=True)
    sc.merge_cells("A1:I1")

    sc["A2"] = (f"Opportunity: {scorecard.get('opportunity_id', 'TBD')} | "
                f"Customer: {scorecard.get('customer', 'TBD')} | "
                f"Vehicle: {scorecard.get('vehicle', 'TBD')}")
    sc.merge_cells("A2:I2")

    sc["A3"] = (f"Capture Lead: {scorecard.get('capture_lead', '____________________')} | "
                f"Date: {scorecard.get('date', '____________________')} | "
                f"Capture Lead Time: {scorecard.get('capture_lead_time_days', 'TBD')} days")
    sc.merge_cells("A3:I3")

    # Column headers
    columns = [
        ("Factor", 24),
        ("Weight", 10),
        ("Score (0-10)", 14),
        ("Tier", 22),
        ("Evidence Type", 30),
        ("Evidence Source", 40),
        ("Evidence Content", 50),
        ("Contribution", 14),
        ("Notes", 30),
    ]

    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(bold=True, color="FFFFFF")
    header_align = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for col_idx, (col_name, width) in enumerate(columns, 1):
        cell = sc.cell(row=4, column=col_idx, value=col_name)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_align
        sc.column_dimensions[get_column_letter(col_idx)].width = width

    # Factor rows
    factors = scorecard.get("factors", {})
    for row_idx, factor_key in enumerate(WEIGHTS.keys(), 5):
        factor_data = factors.get(factor_key, {})
        weight = WEIGHTS[factor_key]
        score = factor_data.get("score", 0)
        tier = factor_data.get("tier", "")
        evidence_type = factor_data.get("evidence_type", "")
        evidence_source = factor_data.get("evidence_source", "")
        evidence_content = factor_data.get("evidence_content", "")
        notes = factor_data.get("notes", "")

        sc.cell(row=row_idx, column=1, value=FACTOR_LABELS[factor_key])
        sc.cell(row=row_idx, column=2, value=weight)
        score_cell = sc.cell(row=row_idx, column=3, value=score)
        score_cell.fill = PatternFill("solid", fgColor=score_to_fill(score))
        score_cell.alignment = Alignment(horizontal="center", vertical="center")
        sc.cell(row=row_idx, column=4, value=tier)
        sc.cell(row=row_idx, column=5, value=evidence_type)
        sc.cell(row=row_idx, column=6, value=evidence_source)
        sc.cell(row=row_idx, column=7, value=evidence_content)
        # Contribution formula
        sc.cell(row=row_idx, column=8, value=f"=C{row_idx}*(B{row_idx}/10)")
        sc.cell(row=row_idx, column=9, value=notes)

        # Wrap text for evidence and notes columns
        for col in (5, 6, 7, 9):
            sc.cell(row=row_idx, column=col).alignment = Alignment(vertical="top", wrap_text=True)

    # Summary block
    sc.cell(row=11, column=1, value="Total Weighted Score").font = Font(bold=True)
    sc.cell(row=11, column=8, value="=SUM(H5:H9)").font = Font(bold=True)
    sc.cell(row=12, column=1, value="Maximum Possible")
    sc.cell(row=12, column=8, value=100)

    # Data validation for score column
    score_dv = DataValidation(type="whole", operator="between", formula1=0, formula2=10, allow_blank=True)
    score_dv.add("C5:C9")
    sc.add_data_validation(score_dv)

    sc.freeze_panes = "A5"

    # ====================================================================
    # Summary worksheet
    # ====================================================================

    summary = wb.create_sheet("Summary")

    summary["A1"] = "Recommendation Summary"
    summary["A1"].font = Font(size=18, bold=True)
    summary.merge_cells("A1:D1")

    # Compute and place recommendation
    recommendation = scorecard.get("recommendation", "TBD")
    total, weight_used, cannot_score_count = compute_total(factors)

    summary["A3"] = "Recommendation"
    summary["A3"].font = Font(bold=True)
    rec_cell = summary["B3"]
    rec_cell.value = recommendation
    fill_color, font_color = RECOMMENDATION_FILLS.get(recommendation, ("FFFFFF", "000000"))
    rec_cell.fill = PatternFill("solid", fgColor=fill_color)
    rec_cell.font = Font(bold=True, color=font_color)

    summary["A4"] = "Total Weighted Score"
    summary["B4"] = round(total, 1)
    summary["A5"] = "Maximum Possible"
    summary["B5"] = 100
    summary["A6"] = "Factors Scored"
    summary["B6"] = f"{5 - cannot_score_count} of 5"

    # Gates
    summary["A8"] = "Gate Evaluations"
    summary["A8"].font = Font(bold=True, size=14)

    incumbent = scorecard.get("incumbent_status", "").strip().lower()
    has_incumbent = incumbent == "incumbent"
    has_relationship = bool(scorecard.get("customer_relationship_evidence", "").strip())

    # Gate 1
    summary["A9"] = "Gate 1: 65-without-incumbency"
    if total > 65:
        gate_1_pass = has_incumbent or has_relationship
        summary["B9"] = "Pass" if gate_1_pass else "Fail"
        summary["B9"].font = Font(color="006100" if gate_1_pass else "9C0006", bold=True)
        summary["C9"] = (
            f"Score {total:.1f} > 65 with {'incumbency' if has_incumbent else 'relationship'}"
            if gate_1_pass else
            f"Score {total:.1f} > 65 without incumbent or relationship evidence"
        )
    else:
        summary["B9"] = "N/A"
        summary["C9"] = f"Score {total:.1f} <= 65"

    # Gate 2
    summary["A10"] = "Gate 2: All-factors-must-score"
    gate_2_pass = cannot_score_count < 2
    summary["B10"] = "Pass" if gate_2_pass else "Fail"
    summary["B10"].font = Font(color="006100" if gate_2_pass else "9C0006", bold=True)
    summary["C10"] = f"{cannot_score_count} factor(s) at Tier 0; threshold is 2"

    # Gate 3
    summary["A11"] = "Gate 3: Critical capability gap"
    cap_score = factors.get("capability", {}).get("score", 0)
    if cap_score == 0:
        summary["B11"] = "N/A"
        summary["C11"] = "Capability not yet scored"
    else:
        gate_3_pass = cap_score >= 4
        summary["B11"] = "Pass" if gate_3_pass else "Fail"
        summary["B11"].font = Font(color="006100" if gate_3_pass else "9C0006", bold=True)
        summary["C11"] = f"Capability scored {cap_score} (floor is 4)"

    # Flags
    summary["A13"] = "Active Flags"
    summary["A13"].font = Font(bold=True, size=14)

    row = 14
    flags = scorecard.get("flags", [])
    capture_lead_time = scorecard.get("capture_lead_time_days")
    if capture_lead_time is not None and capture_lead_time < 90:
        flags = list(flags) + [{
            "name": "90-day capture lead time",
            "trigger": f"{capture_lead_time} days remaining",
            "severity": "Caution",
            "implication": "Compressed capture timeline; capture activities may not complete before submission",
            "remediation": "Aggressive customer engagement; leverage existing relationships",
        }]

    if not flags:
        summary[f"A{row}"] = "No flags active."
        row += 1
    else:
        # Flag headers
        for col_idx, header in enumerate(("Flag", "Trigger", "Severity", "Implication", "Remediation"), 1):
            cell = summary.cell(row=row, column=col_idx, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill("solid", fgColor="D9D9D9")
        row += 1
        for flag in flags:
            summary.cell(row=row, column=1, value=flag.get("name", ""))
            summary.cell(row=row, column=2, value=flag.get("trigger", ""))
            severity = flag.get("severity", "")
            sev_cell = summary.cell(row=row, column=3, value=severity)
            if severity == "Blocking":
                sev_cell.fill = PatternFill("solid", fgColor="FFC7CE")
            elif severity == "Caution":
                sev_cell.fill = PatternFill("solid", fgColor="FFEB9C")
            summary.cell(row=row, column=4, value=flag.get("implication", ""))
            summary.cell(row=row, column=5, value=flag.get("remediation", ""))
            for col in (1, 2, 4, 5):
                summary.cell(row=row, column=col).alignment = Alignment(vertical="top", wrap_text=True)
            row += 1

    # Missing data list
    row += 1
    summary[f"A{row}"] = "Missing Data List"
    summary.cell(row=row, column=1).font = Font(bold=True, size=14)
    row += 1

    missing_data = scorecard.get("missing_data", [])
    if not missing_data:
        summary[f"A{row}"] = "No missing data items captured."
    else:
        for col_idx, header in enumerate(("Data Needed", "Why It Matters", "Source", "Owner"), 1):
            cell = summary.cell(row=row, column=col_idx, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill("solid", fgColor="D9D9D9")
        row += 1
        for item in missing_data:
            summary.cell(row=row, column=1, value=item.get("data_needed", ""))
            summary.cell(row=row, column=2, value=item.get("why_it_matters", ""))
            summary.cell(row=row, column=3, value=item.get("source", ""))
            summary.cell(row=row, column=4, value=item.get("owner", ""))
            for col in range(1, 5):
                summary.cell(row=row, column=col).alignment = Alignment(vertical="top", wrap_text=True)
            row += 1

    # Column widths for summary
    for col_idx, width in enumerate((30, 30, 20, 40, 40), 1):
        summary.column_dimensions[get_column_letter(col_idx)].width = width

    wb.save(output_path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scorecard_json", help="Path to scorecard JSON")
    parser.add_argument("--output", required=True, help="Path to output XLSX")
    args = parser.parse_args()

    with open(args.scorecard_json) as f:
        scorecard = json.load(f)

    build_workbook(scorecard, args.output)

    factors = scorecard.get("factors", {})
    total, _, cannot_score_count = compute_total(factors)

    print(f"Wrote scorecard to {args.output}")
    print(f"  Opportunity: {scorecard.get('opportunity_id', 'TBD')}")
    print(f"  Total weighted score: {total:.1f} / 100")
    print(f"  Factors scored: {5 - cannot_score_count} of 5")
    print(f"  Recommendation: {scorecard.get('recommendation', 'TBD')}")


if __name__ == "__main__":
    main()
