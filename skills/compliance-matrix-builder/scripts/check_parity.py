#!/usr/bin/env python3
"""
check_parity.py

Compares row counts between a shredded RFP CSV (input) and a compliance matrix
CSV or XLSX (output). Reports any discrepancies.

Row count parity is a hard QC check: every requirement in the shred must appear
as a row in the matrix. Drops, merges, or filters break traceability.

Usage:
    python check_parity.py <shred.csv> <matrix.csv>
    python check_parity.py <shred.csv> <matrix.xlsx>

Exits 0 on parity, 1 on mismatch.
"""

import sys
import csv
from pathlib import Path


def count_csv_rows(path):
    """Count data rows in a CSV (excluding header)."""
    with open(path, "r", encoding="utf-8", errors="replace", newline="") as f:
        reader = csv.reader(f)
        rows = list(reader)
    return max(0, len(rows) - 1)


def count_csv_by_section(path):
    """Count rows by Source Section letter (L, M, C, J, etc.)."""
    counts = {}
    with open(path, "r", encoding="utf-8", errors="replace", newline="") as f:
        reader = csv.DictReader(f)
        # Look for either "Source Section" (shred) or "Req ID" prefix (matrix)
        for row in reader:
            section_letter = None
            if "Source Section" in row and row["Source Section"]:
                section_letter = row["Source Section"][0]
            elif "Req ID" in row and row["Req ID"]:
                section_letter = row["Req ID"][0]
            elif "Requirement ID" in row and row["Requirement ID"]:
                section_letter = row["Requirement ID"][0]
            if section_letter:
                counts[section_letter] = counts.get(section_letter, 0) + 1
    return counts


def count_xlsx_rows(path):
    """Count data rows in an XLSX (excluding header)."""
    try:
        from openpyxl import load_workbook
    except ImportError:
        print("ERROR: openpyxl not installed. Run: pip install openpyxl --break-system-packages")
        sys.exit(2)
    wb = load_workbook(path, read_only=True)
    ws = wb.active
    # Subtract 1 for header row
    return max(0, ws.max_row - 1)


def count_xlsx_by_section(path):
    """Count rows by Req ID prefix in XLSX."""
    try:
        from openpyxl import load_workbook
    except ImportError:
        print("ERROR: openpyxl not installed.")
        sys.exit(2)
    wb = load_workbook(path, read_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return {}
    headers = [str(h) if h else "" for h in rows[0]]
    # Find the Req ID column
    req_id_col = None
    for i, h in enumerate(headers):
        if h.strip() in ("Req ID", "Requirement ID"):
            req_id_col = i
            break
    if req_id_col is None:
        return {}
    counts = {}
    for row in rows[1:]:
        if row[req_id_col]:
            letter = str(row[req_id_col])[0]
            counts[letter] = counts.get(letter, 0) + 1
    return counts


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)

    shred_path = Path(sys.argv[1])
    matrix_path = Path(sys.argv[2])

    if not shred_path.exists():
        print(f"ERROR: shred file not found: {shred_path}")
        sys.exit(2)
    if not matrix_path.exists():
        print(f"ERROR: matrix file not found: {matrix_path}")
        sys.exit(2)

    shred_total = count_csv_rows(shred_path)
    shred_by_section = count_csv_by_section(shred_path)

    if matrix_path.suffix.lower() == ".xlsx":
        matrix_total = count_xlsx_rows(matrix_path)
        matrix_by_section = count_xlsx_by_section(matrix_path)
    else:
        matrix_total = count_csv_rows(matrix_path)
        matrix_by_section = count_csv_by_section(matrix_path)

    print(f"Shred rows:  {shred_total}")
    print(f"Matrix rows: {matrix_total}")
    print()

    print("By section:")
    all_sections = sorted(set(shred_by_section) | set(matrix_by_section))
    for section in all_sections:
        s = shred_by_section.get(section, 0)
        m = matrix_by_section.get(section, 0)
        marker = "  " if s == m else "!!"
        print(f"  {marker} {section}: shred={s}, matrix={m}")
    print()

    if shred_total == matrix_total:
        print("PASS: row count parity confirmed.")
        sys.exit(0)
    else:
        diff = matrix_total - shred_total
        print(f"FAIL: row count mismatch. Difference: {diff:+d}")
        if diff < 0:
            print("Matrix has fewer rows than shred. Requirements were dropped or merged.")
        else:
            print("Matrix has more rows than shred. New rows were added.")
        sys.exit(1)


if __name__ == "__main__":
    main()
