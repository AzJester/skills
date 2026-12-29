#!/usr/bin/env python3
"""
build_matrix.py

Reads a shredded RFP CSV and produces a draft compliance matrix XLSX with the
fourteen-column structure. Cross-reference matching is heuristic and based on
keyword overlap; manual review follows.

This script is a starting point, not a finished product. The proposal manager
refines cross-references, owner assignments, and strength callouts after the
draft is produced.

Usage:
    python build_matrix.py <shred.csv> <output.xlsx>
    python build_matrix.py <shred.csv> <output.xlsx> --owner-map owners.json

The owner-map JSON, if provided, has the form:
    {
        "by_volume": {"V1": "Sarah Chen", "V2": "Marcus Williams"},
        "by_section": {"L": "Sarah Chen", "M": "Marcus Williams"}
    }
"""

import sys
import csv
import json
import argparse
import re
from pathlib import Path


COLUMNS = [
    "Req ID", "L", "M", "C", "J", "Volume", "Section", "Page",
    "Owner", "Status", "Strength Callout", "Notes",
    "Verbatim Text", "Imperative",
]

STRENGTH_PATTERNS = [
    r"\bdiscriminator\b", r"\bbest value\b", r"\bkey\b", r"\bcritical\b",
    r"\bexceeds\b", r"\binnovative\b", r"\binnovation\b", r"\bdemonstrate\b",
    r"\bevidence\b", r"\bmost important\b", r"\bmore important\b",
    r"\bdetailed\b", r"\bspecific\b", r"\bexamples?\b",
]

COMPLIANCE_ONLY_PATTERNS = [
    r"\bfont\b", r"\bmargin\b", r"\bpage limit\b", r"\bsubmit one\b",
    r"\btable of contents\b", r"\backnowledge receipt\b",
    r"\belectronic copy\b", r"\bPDF format\b",
]


def load_shred(path):
    """Read shredded CSV into a list of dicts."""
    with open(path, "r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))


def keyword_overlap(text_a, text_b, min_overlap=3):
    """
    Return number of shared content words (excluding stopwords) between two
    strings. Used for heuristic L-to-M and L-to-C matching.
    """
    stopwords = {
        "the", "a", "an", "and", "or", "of", "to", "in", "for", "on", "with",
        "shall", "will", "must", "should", "may", "be", "is", "are", "by",
        "this", "that", "these", "those", "as", "at", "from", "its", "their",
        "offeror", "contractor", "government", "section", "paragraph",
    }
    words_a = set(re.findall(r"\b[a-z]{3,}\b", text_a.lower())) - stopwords
    words_b = set(re.findall(r"\b[a-z]{3,}\b", text_b.lower())) - stopwords
    return len(words_a & words_b)


def find_cross_reference(row, candidates, min_overlap=3):
    """
    Find the best-match candidate row by keyword overlap. Returns the
    candidate's Source Section value, or None if no match meets threshold.
    """
    row_text = row.get("Verbatim Text", "")
    best_match = None
    best_score = min_overlap - 1
    for cand in candidates:
        cand_text = cand.get("Verbatim Text", "")
        score = keyword_overlap(row_text, cand_text)
        if score > best_score:
            best_score = score
            best_match = cand
    return best_match.get("Source Section") if best_match else None


def classify_strength(verbatim, m_text=""):
    """Return STRENGTH CANDIDATE, Compliance only, or empty string."""
    combined = (verbatim + " " + m_text).lower()
    for pat in COMPLIANCE_ONLY_PATTERNS:
        if re.search(pat, combined):
            return "Compliance only"
    for pat in STRENGTH_PATTERNS:
        if re.search(pat, combined):
            return "STRENGTH CANDIDATE"
    return ""


def assign_owner(row, owner_map):
    """Assign owner based on volume and section preferences."""
    if not owner_map:
        return "UNASSIGNED"
    volume = row.get("Volume Assignment", "")
    source = row.get("Source Section", "")
    section_letter = source[0] if source else ""

    by_volume = owner_map.get("by_volume", {})
    by_section = owner_map.get("by_section", {})

    if volume in by_volume:
        return by_volume[volume]
    # Try volume prefix match (V1, V1-Technical both map to V1)
    for key, owner in by_volume.items():
        if volume.startswith(key):
            return owner
    if section_letter in by_section:
        return by_section[section_letter]
    return "UNASSIGNED"


def build_matrix(shred_rows, owner_map=None):
    """Build matrix rows from shred. Returns list of dicts with COLUMNS keys."""
    # Index by section letter for cross-referencing
    by_section = {}
    for row in shred_rows:
        source = row.get("Source Section", "")
        if not source:
            continue
        letter = source[0]
        by_section.setdefault(letter, []).append(row)

    matrix_rows = []
    for row in shred_rows:
        source = row.get("Source Section", "")
        letter = source[0] if source else ""
        verbatim = row.get("Verbatim Text", "")

        # L column: the source section if it's L, else N/A
        l_ref = source if letter == "L" else "N/A"

        # M column: cross-reference if from L, else self if from M, else N/A
        if letter == "L":
            m_match = find_cross_reference(row, by_section.get("M", []))
            m_ref = m_match if m_match else "ORPHAN"
        elif letter == "M":
            m_ref = source
        else:
            m_ref = "N/A"

        # C column: cross-reference if from L, else self if from C, else N/A
        if letter == "L":
            c_match = find_cross_reference(row, by_section.get("C", []))
            c_ref = c_match if c_match else "ORPHAN"
        elif letter == "C":
            c_ref = source
        else:
            c_ref = "N/A"

        # For C rows, check if any L instruction points to this C paragraph
        notes = ""
        if letter == "C":
            l_points_here = any(
                find_cross_reference(l_row, [row]) == source
                for l_row in by_section.get("L", [])
            )
            if not l_points_here:
                notes = "C-without-L: write-in opportunity. No L instruction directs Offeror to address this scope."

        # J column: only if source is J
        j_ref = source if letter == "J" else "N/A"

        # Strength classification: use M-side text if available
        m_text = ""
        if m_ref not in ("ORPHAN", "N/A"):
            for m_row in by_section.get("M", []):
                if m_row.get("Source Section") == m_ref:
                    m_text = m_row.get("Verbatim Text", "")
                    break
        strength = classify_strength(verbatim, m_text)

        matrix_row = {
            "Req ID": row.get("Requirement ID", ""),
            "L": l_ref,
            "M": m_ref,
            "C": c_ref,
            "J": j_ref,
            "Volume": row.get("Volume Assignment", ""),
            "Section": "TBD",
            "Page": "TBD",
            "Owner": assign_owner(row, owner_map),
            "Status": "Not Started",
            "Strength Callout": strength,
            "Notes": notes,
            "Verbatim Text": verbatim,
            "Imperative": row.get("Imperative", ""),
        }
        matrix_rows.append(matrix_row)

    return matrix_rows


def write_xlsx(matrix_rows, output_path):
    """Write matrix to formatted XLSX."""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter
    except ImportError:
        print("ERROR: openpyxl not installed. Run: pip install openpyxl --break-system-packages")
        sys.exit(2)

    wb = Workbook()
    ws = wb.active
    ws.title = "Compliance Matrix"

    # Header row
    for col_idx, col_name in enumerate(COLUMNS, 1):
        cell = ws.cell(row=1, column=col_idx, value=col_name)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Data rows
    for row_idx, row in enumerate(matrix_rows, 2):
        for col_idx, col_name in enumerate(COLUMNS, 1):
            value = row.get(col_name, "")
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = Alignment(vertical="top", wrap_text=True)

            # Highlight orphans
            if col_name in ("M", "C") and value == "ORPHAN":
                cell.fill = PatternFill("solid", fgColor="FFCCCC")
            # Highlight strength candidates
            if col_name == "Strength Callout" and value == "STRENGTH CANDIDATE":
                cell.fill = PatternFill("solid", fgColor="FFF2CC")

    # Column widths
    widths = {
        "Req ID": 12, "L": 12, "M": 12, "C": 12, "J": 12,
        "Volume": 14, "Section": 12, "Page": 8, "Owner": 18,
        "Status": 16, "Strength Callout": 20, "Notes": 30,
        "Verbatim Text": 60, "Imperative": 12,
    }
    for col_idx, col_name in enumerate(COLUMNS, 1):
        ws.column_dimensions[get_column_letter(col_idx)].width = widths.get(col_name, 15)

    # Freeze header row and first column
    ws.freeze_panes = "B2"

    # Auto-filter
    ws.auto_filter.ref = f"A1:{get_column_letter(len(COLUMNS))}{len(matrix_rows) + 1}"

    wb.save(output_path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shred", help="Path to shredded RFP CSV")
    parser.add_argument("output", help="Path to output XLSX")
    parser.add_argument("--owner-map", help="Path to owner mapping JSON", default=None)
    args = parser.parse_args()

    shred_rows = load_shred(args.shred)
    if not shred_rows:
        print("ERROR: no rows found in shred CSV.")
        sys.exit(1)

    owner_map = None
    if args.owner_map:
        with open(args.owner_map) as f:
            owner_map = json.load(f)

    matrix_rows = build_matrix(shred_rows, owner_map)
    write_xlsx(matrix_rows, args.output)

    # Summary
    orphan_count = sum(1 for r in matrix_rows if r["M"] == "ORPHAN" or r["C"] == "ORPHAN")
    strength_count = sum(1 for r in matrix_rows if r["Strength Callout"] == "STRENGTH CANDIDATE")
    unassigned = sum(1 for r in matrix_rows if r["Owner"] == "UNASSIGNED")

    print(f"Wrote {len(matrix_rows)} rows to {args.output}")
    print(f"  Orphans (M or C):     {orphan_count}")
    print(f"  Strength candidates:  {strength_count}")
    print(f"  Unassigned owners:    {unassigned}")


if __name__ == "__main__":
    main()
