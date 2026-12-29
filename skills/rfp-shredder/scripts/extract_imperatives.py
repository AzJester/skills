#!/usr/bin/env python3
"""
extract_imperatives.py

First-pass extraction of imperative-bearing sentences from RFP plain text.
Produces a draft CSV with one row per imperative occurrence. The output is
70% of the way there: it catches sentences containing shall/must/will/should,
but does not split compound sentences, assign volumes, or cross-reference
Section M. The proposal manager refines the draft by hand.

Usage:
    python extract_imperatives.py input.txt > draft_matrix.csv
    cat input.txt | python extract_imperatives.py > draft_matrix.csv

Input: plain text (extract from PDF/DOCX before running this).
Output: CSV with columns matching the compliance matrix template.
"""

import sys
import csv
import re

IMPERATIVES = ["shall", "must", "will", "should"]

# Sentence boundary regex. Not perfect for legal text (abbreviations, etc.)
# but good enough for a first pass. The proposal manager cleans up edge cases.
SENTENCE_SPLIT = re.compile(r'(?<=[.!?])\s+(?=[A-Z])')

# Section header detection. Matches "Section L.", "L.3.2.1", "M.4", "C.5.2", etc.
# Used to attach a tentative Source Section to each sentence. The pattern is
# best-effort; UCF documents vary in formatting and the proposal manager
# refines section labels during review.
SECTION_HEADER = re.compile(
    r'(?:^|\n)\s*(?:Section\s+)?([A-M])(?:\.\s*([0-9]+(?:\.[0-9]+)*))?(?:\s|\.|$)',
    re.MULTILINE
)


def find_imperative(sentence):
    """Return the first imperative found in a sentence, or None."""
    lowered = sentence.lower()
    # Word boundary check to avoid matching "willing" or "shallow"
    for imp in IMPERATIVES:
        if re.search(r'\b' + imp + r'\b', lowered):
            return imp
    return None


def chunk_by_section(text):
    """
    Split text into (section_label, content) tuples based on detected
    UCF section headers. If no headers detected, returns a single chunk
    labeled 'UNKNOWN'.
    """
    # Find all section header positions
    matches = list(SECTION_HEADER.finditer(text))
    if not matches:
        return [("UNKNOWN", text)]

    chunks = []
    for i, m in enumerate(matches):
        section_letter = m.group(1)
        section_num = m.group(2) or ""
        label = f"{section_letter}.{section_num}" if section_num else section_letter
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        chunks.append((label, text[start:end]))

    return chunks


def extract(text):
    """Yield (req_id, source_section, verbatim, imperative) tuples."""
    chunks = chunk_by_section(text)
    counter = 0

    for section_label, content in chunks:
        # Section letter prefix for the requirement ID
        prefix = section_label.split(".")[0] if section_label != "UNKNOWN" else "X"
        sentences = SENTENCE_SPLIT.split(content)

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence or len(sentence) < 10:
                continue
            imp = find_imperative(sentence)
            if imp:
                counter += 1
                req_id = f"{prefix}-{counter:03d}"
                # Skip "Government will" patterns; flag them but do not extract
                # as contractor requirements unless the user reviews
                gov_will = bool(
                    imp == "will"
                    and re.search(r'\b[Tt]he\s+Government\s+will\b', sentence)
                )
                yield {
                    "Requirement ID": req_id,
                    "Source Section": section_label,
                    "Verbatim Text": sentence,
                    "Imperative": imp,
                    "Volume Assignment": "REVIEW",
                    "Page Limit Tag": "REVIEW",
                    "Cross-Reference": "GOV ACTION - REVIEW" if gov_will else "REVIEW",
                }


def main():
    if len(sys.argv) > 1 and sys.argv[1] not in ("-", "--stdin"):
        with open(sys.argv[1], "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    else:
        text = sys.stdin.read()

    fieldnames = [
        "Requirement ID",
        "Source Section",
        "Verbatim Text",
        "Imperative",
        "Volume Assignment",
        "Page Limit Tag",
        "Cross-Reference",
    ]
    writer = csv.DictWriter(sys.stdout, fieldnames=fieldnames)
    writer.writeheader()
    for row in extract(text):
        writer.writerow(row)


if __name__ == "__main__":
    main()
