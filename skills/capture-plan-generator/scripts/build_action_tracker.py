#!/usr/bin/env python3
"""
build_action_tracker.py

Generates an XLSX action plan tracker from a structured actions JSON.

Input JSON format:
{
  "opportunity_id": "AFLCMC-FA8730-26",
  "customer": "USAF AFLCMC",
  "capture_lead": "Sarah Chen",
  "actions": [
    {
      "id": "A-001",
      "description": "Validate program timeline pressure as the dominant hot button via capture call",
      "category": "Customer engagement",
      "owner": "Sarah Chen",
      "target_date": "2026-04-25",
      "status": "In Progress",
      "dependencies": [],
      "output": "Capture call notes",
      "linked_reference": "HB-001",
      "risk": "If not validated, theme T-001 remains speculative",
      "last_updated": "2026-04-15",
      "notes": "Call scheduled with Deputy PM"
    },
    ...
  ]
}

Usage:
    python build_action_tracker.py actions.json --output tracker.xlsx
"""

import sys
import json
import argparse
from datetime import datetime, timedelta


COLUMNS = [
    ("Action ID", 10),
    ("Action Description", 50),
    ("Category", 24),
    ("Owner", 20),
    ("Target Date", 14),
    ("Status", 14),
    ("Dependencies", 20),
    ("Output", 40),
    ("Linked Gap or Hot Button", 24),
    ("Risk if Not Completed", 40),
    ("Last Updated", 14),
    ("Notes", 40),
]

STATUS_FILLS = {
    "Not Started": "D9D9D9",
    "In Progress": "FFEB9C",
    "Complete": "C6EFCE",
    "Blocked": "FFC7CE",
}


def parse_date(date_str):
    """Parse YYYY-MM-DD or return None."""
    if not date_str:
        return None
    try:
        return datetime.strptime(str(date_str), "%Y-%m-%d")
    except (ValueError, TypeError):
        return None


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
    ws.title = "Action Plan"

    today = datetime.now()
    urgent_threshold = today + timedelta(days=7)

    # Header rows
    ws["A1"] = "Capture Action Plan Tracker"
    ws["A1"].font = Font(size=18, bold=True)
    ws.merge_cells(f"A1:{get_column_letter(len(COLUMNS))}1")

    ws["A2"] = (f"Opportunity: {data.get('opportunity_id', 'TBD')} | "
                f"Customer: {data.get('customer', 'TBD')} | "
                f"Capture Lead: {data.get('capture_lead', 'TBD')} | "
                f"Date: {today.strftime('%Y-%m-%d')}")
    ws.merge_cells(f"A2:{get_column_letter(len(COLUMNS))}2")

    actions = data.get("actions", [])
    status_counts = {}
    overdue_count = 0
    for a in actions:
        status = a.get("status", "Not Started")
        status_counts[status] = status_counts.get(status, 0) + 1
        target = parse_date(a.get("target_date"))
        if target and target < today and status not in ("Complete", "Blocked"):
            overdue_count += 1

    status_summary = " | ".join(f"{s}: {c}" for s, c in status_counts.items())
    ws["A3"] = f"Total: {len(actions)} | {status_summary} | Overdue: {overdue_count}"
    ws["A3"].font = Font(size=10, italic=True)
    if overdue_count > 0:
        ws["A3"].font = Font(size=10, italic=True, color="9C0006", bold=True)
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
    for row_idx, action in enumerate(actions, 5):
        deps = action.get("dependencies", [])
        if isinstance(deps, list):
            deps_text = ", ".join(deps) if deps else ""
        else:
            deps_text = str(deps)

        target_date = action.get("target_date", "")
        status = action.get("status", "Not Started")

        values = [
            action.get("id", ""),
            action.get("description", ""),
            action.get("category", ""),
            action.get("owner", ""),
            target_date,
            status,
            deps_text,
            action.get("output", ""),
            action.get("linked_reference", ""),
            action.get("risk", ""),
            action.get("last_updated", ""),
            action.get("notes", ""),
        ]

        for col_idx, value in enumerate(values, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = Alignment(vertical="top", wrap_text=True)

        # Status column conditional fill
        status_fill_color = STATUS_FILLS.get(status)
        if status_fill_color:
            ws.cell(row=row_idx, column=6).fill = PatternFill("solid", fgColor=status_fill_color)

        # Target date conditional formatting
        target_dt = parse_date(target_date)
        if target_dt and status not in ("Complete",):
            target_cell = ws.cell(row=row_idx, column=5)
            if target_dt < today:
                target_cell.font = Font(color="9C0006", bold=True)
            elif target_dt <= urgent_threshold and status == "Not Started":
                target_cell.font = Font(color="D17F00", bold=True)

    last_row = 4 + len(actions)

    # Data validation dropdowns
    dropdowns = {
        "C": '"Customer engagement,Intelligence gathering,Internal positioning,Proposal preparation"',
        "F": '"Not Started,In Progress,Complete,Blocked"',
    }
    for col, formula in dropdowns.items():
        dv = DataValidation(type="list", formula1=formula, allow_blank=True)
        dv.add(f"{col}5:{col}{last_row}")
        ws.add_data_validation(dv)

    # Summary section
    summary_start = last_row + 2
    ws.cell(row=summary_start, column=1, value="Summary").font = Font(bold=True, size=14)
    ws.cell(row=summary_start + 1, column=1, value="Total actions")
    ws.cell(row=summary_start + 1, column=2, value=len(actions))

    row = summary_start + 2
    ws.cell(row=row, column=1, value="By Status").font = Font(bold=True)
    for k in ("Not Started", "In Progress", "Complete", "Blocked"):
        if k in status_counts:
            row += 1
            ws.cell(row=row, column=1, value=f"  {k}")
            ws.cell(row=row, column=2, value=status_counts[k])

    # By category
    cat_counts = {}
    for action in actions:
        cat = action.get("category", "Uncategorized")
        cat_counts[cat] = cat_counts.get(cat, 0) + 1
    row += 2
    ws.cell(row=row, column=1, value="By Category").font = Font(bold=True)
    for k, v in sorted(cat_counts.items()):
        row += 1
        ws.cell(row=row, column=1, value=f"  {k}")
        ws.cell(row=row, column=2, value=v)

    # Overdue
    row += 2
    ws.cell(row=row, column=1, value="Overdue actions").font = Font(bold=True)
    ws.cell(row=row, column=2, value=overdue_count)
    if overdue_count > 0:
        ws.cell(row=row, column=2).font = Font(color="9C0006", bold=True)

    # Freeze and filter
    ws.freeze_panes = "B5"
    ws.auto_filter.ref = f"A4:{get_column_letter(len(COLUMNS))}{last_row}"

    wb.save(output_path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("actions_json", help="Path to actions JSON")
    parser.add_argument("--output", required=True, help="Path to output XLSX")
    args = parser.parse_args()

    with open(args.actions_json) as f:
        data = json.load(f)

    build_workbook(data, args.output)

    actions = data.get("actions", [])
    print(f"Wrote action tracker to {args.output}")
    print(f"  Opportunity: {data.get('opportunity_id', 'TBD')}")
    print(f"  Total actions: {len(actions)}")

    status_counts = {}
    for a in actions:
        s = a.get("status", "Not Started")
        status_counts[s] = status_counts.get(s, 0) + 1
    for s, c in status_counts.items():
        print(f"    {s}: {c}")


if __name__ == "__main__":
    main()
