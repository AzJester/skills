#!/usr/bin/env python3
"""
count_imperatives.py

Counts imperative occurrences in RFP plain text, broken down by type.
Used in the QC step to verify the compliance matrix has captured every
shall/must/will/should in the source.

If the matrix has fewer rows of a given imperative than the source has
occurrences, requirements were missed. If the matrix has more, that's
expected (compound sentences split into multiple rows).

Usage:
    python count_imperatives.py input.txt
    cat input.txt | python count_imperatives.py
"""

import sys
import re


IMPERATIVES = ["shall", "must", "will", "should", "may"]


def count(text):
    """Count word-bounded occurrences of each imperative (case-insensitive)."""
    counts = {}
    for imp in IMPERATIVES:
        pattern = re.compile(r'\b' + imp + r'\b', re.IGNORECASE)
        counts[imp] = len(pattern.findall(text))

    # Count "Government will" specifically; these are not contractor requirements
    gov_will = len(re.findall(
        r'\b[Tt]he\s+Government\s+will\b', text
    ))
    counts["__government_will__"] = gov_will
    counts["__contractor_will_estimate__"] = counts["will"] - gov_will

    return counts


def main():
    if len(sys.argv) > 1 and sys.argv[1] not in ("-", "--stdin"):
        with open(sys.argv[1], "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    else:
        text = sys.stdin.read()

    counts = count(text)

    print("Imperative counts (case-insensitive, word-bounded):")
    print(f"  shall:  {counts['shall']}")
    print(f"  must:   {counts['must']}")
    print(f"  will:   {counts['will']}")
    print(f"    of which 'Government will': {counts['__government_will__']}")
    print(f"    contractor 'will' estimate: {counts['__contractor_will_estimate__']}")
    print(f"  should: {counts['should']}")
    print(f"  may:    {counts['may']} (permissive, not a requirement)")
    print()
    print("QC check:")
    print("  Compare these counts to your matrix row count by Imperative column.")
    print("  Matrix count should equal or exceed source count for shall/must/should.")
    print("  Matrix should exceed source for compound sentences split into rows.")
    print("  If matrix count is lower, you missed requirements.")


if __name__ == "__main__":
    main()
