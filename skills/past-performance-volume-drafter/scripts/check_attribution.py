#!/usr/bin/env python3
"""
check_attribution.py

Runs attribution and sourcing QC checks against a past performance narrative
Markdown file. Identifies:
- Quantitative claims without source citations.
- Rating assertions that may lack documentation.
- Attribution language patterns that suggest ambiguity.
- Personnel-based attribution patterns.
- Close paraphrasing of CPARS narrative language.

Usage:
    python check_attribution.py narrative.md [--contract-id PP-001]

Exits 0 if all checks pass, 1 if any fail.
"""

import sys
import re
import argparse
from pathlib import Path


# Patterns that suggest unsourced quantitative claims
QUANT_PATTERNS = [
    (r"\b(\d+(?:\.\d+)?)%\b", "percentage"),
    (r"\$([\d,]+(?:\.\d+)?[KMB]?)", "dollar amount"),
    (r"\b(\d+(?:,\d{3})+)\s+(?:hours?|deliverables?|milestones?|incidents?|users?|systems?|sites?|miles?|days?|weeks?|months?|years?)\b", "quantified count"),
    (r"\b(\d+)\s+(?:days?|weeks?|months?)\s+ahead\b", "schedule advance"),
    (r"\b(\d+)\s+(?:days?|weeks?|months?)\s+early\b", "early delivery"),
    (r"\b(\d+)x\s+(?:improvement|reduction|increase|faster|better)\b", "multiplicative claim"),
]

# Source citation indicators (claims followed by these are considered sourced)
SOURCE_INDICATORS = [
    r"per\s+",
    r"per\s+the\s+",
    r"source[:\s]",
    r"cited\s+(?:in|on)",
    r"documented\s+(?:in|by)",
    r"validated\s+by",
    r"per\s+CPARS",
    r"per\s+contract\s+modification",
    r"customer\s+letter\s+dated",
    r"acceptance\s+document",
    r"per\s+(?:the\s+)?program\s+review",
    r"per\s+SLA",
    r"per\s+SAM\.gov",
    r"per\s+USAspending",
    r"per\s+FAPIIS",
    r"per\s+contract\s+closeout",
]

# Rating assertion patterns
RATING_PATTERNS = [
    r"\b(?:received|earned|achieved|awarded|given)\s+(?:CPARS\s+)?(?:rating|ratings?)\s+of\s+(Exceptional|Very\s+Good|Satisfactory|Marginal|Unsatisfactory)\b",
    r"\bCPARS\s+(?:rating|score)?\s*(?:of)?\s*(Exceptional|Very\s+Good|Satisfactory|Marginal|Unsatisfactory)\b",
    r"\b(Exceptional|Very\s+Good|Satisfactory|Marginal|Unsatisfactory)\s+(?:CPARS\s+)?rating\b",
]

# Rating documentation indicators
RATING_DOCUMENTATION = [
    r"dated\s+(?:January|February|March|April|May|June|July|August|September|October|November|December|\d{1,2}/\d{1,2}/\d{2,4}|Q[1-4]\s+\d{4}|\d{4})",
    r"rated\s+by\s+",
    r"per\s+CPARS\s+record",
    r"CPARS\s+\d{4}",
    r"evaluation\s+dated",
]

# Ambiguous attribution patterns (sub work claimed without role specification)
AMBIGUOUS_PATTERNS = [
    (r"^[\s>]*we\s+worked\s+on\b", "Vague 'we worked on' without role specification"),
    (r"^[\s>]*our\s+team\s+(?:delivered|provided|achieved)", "Generic 'our team' without role specification"),
    (r"^[\s>]*we\s+contributed\s+to\b", "Vague 'we contributed' may obscure role"),
    (r"^[\s>]*we\s+supported\s+(?:the|this)\s+(?:contract|program|effort)", "Vague 'we supported' may obscure role"),
    (r"\bour\s+contributions?\s+to\b", "Unspecified contribution"),
]

# Personnel-based attribution (suggesting company performed work via personnel)
PERSONNEL_ATTRIBUTION_PATTERNS = [
    r"\bour\s+(?:proposed\s+)?(?:program\s+manager|project\s+manager|key\s+personnel|team\s+leads?|team\s+members?)\s+(?:from|on)\s+(?:Contract|the)\b",
    r"\bteam\s+members?\s+who\s+(?:performed|delivered|led)\b",
    r"\bpersonnel\s+who\s+led\b",
    r"\bincludes?\s+the\s+(?:program\s+manager|project\s+manager|key\s+personnel|technical\s+lead)\s+from\b",
    r"\bbringing\s+the\s+(?:team|personnel)\s+who\s+performed\b",
]

# Close paraphrasing indicators (long quote-like passages enclosed in quote characters)
PARAPHRASE_RISK_PATTERNS = [
    r'"[^"\n]{80,}"',           # Straight double quotes
    r"\u201c[^\u201d\n]{80,}\u201d",  # Curly double quotes
]


def find_in_text(text, pattern, flags=re.IGNORECASE | re.MULTILINE):
    """Find all matches of a pattern in text. Return list of (match_text, line_no)."""
    findings = []
    for m in re.finditer(pattern, text, flags):
        line_no = text[:m.start()].count("\n") + 1
        findings.append({"text": m.group(0), "line": line_no, "match_obj": m})
    return findings


def is_sourced_nearby(text, position, window=300):
    """Check whether a source indicator appears within window characters of position."""
    start = max(0, position - window)
    end = min(len(text), position + window)
    nearby = text[start:end]
    for indicator in SOURCE_INDICATORS:
        if re.search(indicator, nearby, re.IGNORECASE):
            return True
    return False


def is_rating_documented(text, rating_match):
    """Check whether a rating assertion has documentation nearby."""
    start = max(0, rating_match.start() - 100)
    end = min(len(text), rating_match.end() + 200)
    nearby = text[start:end]
    for indicator in RATING_DOCUMENTATION:
        if re.search(indicator, nearby, re.IGNORECASE):
            return True
    return False


def check_quantitative_sourcing(text):
    """Find quantitative claims and check for nearby source citations."""
    findings = []
    for pattern, claim_type in QUANT_PATTERNS:
        for m in re.finditer(pattern, text, re.IGNORECASE):
            # Skip if in a "sourced" context already (within source citation language)
            if re.search(r"(?:source|CPARS|FAPIIS|USAspending)\s*[:\s]", text[max(0, m.start() - 50):m.start() + 50], re.IGNORECASE):
                continue
            # Check whether source indicator is nearby
            if not is_sourced_nearby(text, m.start()):
                line_no = text[:m.start()].count("\n") + 1
                line_start = text.rfind("\n", 0, m.start()) + 1
                line_end = text.find("\n", m.end())
                if line_end == -1:
                    line_end = len(text)
                line_text = text[line_start:line_end].strip()
                findings.append({
                    "type": claim_type,
                    "match": m.group(0),
                    "line": line_no,
                    "context": line_text[:140],
                })
    return findings


def check_rating_assertions(text):
    """Find CPARS rating assertions and check for documentation."""
    findings = []
    for pattern in RATING_PATTERNS:
        for m in re.finditer(pattern, text, re.IGNORECASE):
            if not is_rating_documented(text, m):
                line_no = text[:m.start()].count("\n") + 1
                line_start = text.rfind("\n", 0, m.start()) + 1
                line_end = text.find("\n", m.end())
                if line_end == -1:
                    line_end = len(text)
                findings.append({
                    "match": m.group(0),
                    "line": line_no,
                    "context": text[line_start:line_end].strip()[:140],
                })
    return findings


def check_ambiguous_attribution(text):
    """Look for vague attribution language."""
    findings = []
    for pattern, description in AMBIGUOUS_PATTERNS:
        for m in re.finditer(pattern, text, re.IGNORECASE | re.MULTILINE):
            line_no = text[:m.start()].count("\n") + 1
            findings.append({
                "match": m.group(0),
                "issue": description,
                "line": line_no,
            })
    return findings


def check_personnel_attribution(text):
    """Look for personnel-based attribution patterns that may improperly claim company past performance."""
    findings = []
    for pattern in PERSONNEL_ATTRIBUTION_PATTERNS:
        for m in re.finditer(pattern, text, re.IGNORECASE):
            line_no = text[:m.start()].count("\n") + 1
            line_start = text.rfind("\n", 0, m.start()) + 1
            line_end = text.find("\n", m.end())
            if line_end == -1:
                line_end = len(text)
            findings.append({
                "match": m.group(0),
                "line": line_no,
                "context": text[line_start:line_end].strip()[:140],
            })
    return findings


def check_close_paraphrasing(text):
    """Look for long quoted passages that may be close paraphrases of CPARS narratives."""
    findings = []
    for pattern in PARAPHRASE_RISK_PATTERNS:
        for m in re.finditer(pattern, text, re.DOTALL):
            line_no = text[:m.start()].count("\n") + 1
            findings.append({
                "match": m.group(0)[:100] + "...",
                "line": line_no,
            })
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("narrative", help="Path to past performance narrative Markdown file")
    parser.add_argument("--contract-id", help="Contract ID for output context", default="")
    args = parser.parse_args()

    path = Path(args.narrative)
    if not path.exists():
        print(f"ERROR: file not found: {path}")
        sys.exit(2)

    text = path.read_text(encoding="utf-8", errors="replace")

    print(f"Past Performance QC: {path.name}")
    if args.contract_id:
        print(f"Contract: {args.contract_id}")
    print()

    all_failures = 0

    # Check 1: Quantitative claim sourcing
    print("Check 1: Quantitative claim sourcing")
    findings = check_quantitative_sourcing(text)
    if not findings:
        print("  PASS: all quantitative claims appear to have nearby source citations.")
    else:
        print(f"  FAIL: {len(findings)} quantitative claim(s) lack nearby source citations:")
        for f in findings[:10]:
            print(f"    Line {f['line']}: [{f['type']}] '{f['match']}' in: {f['context']}")
        if len(findings) > 10:
            print(f"    ... and {len(findings) - 10} more")
        all_failures += len(findings)
    print()

    # Check 2: Rating assertions
    print("Check 2: CPARS rating discipline")
    findings = check_rating_assertions(text)
    if not findings:
        print("  PASS: rating assertions either documented or absent.")
    else:
        print(f"  FAIL: {len(findings)} rating assertion(s) lack documentation:")
        for f in findings[:10]:
            print(f"    Line {f['line']}: '{f['match']}' in: {f['context']}")
        all_failures += len(findings)
    print()

    # Check 3: Ambiguous attribution
    print("Check 3: Attribution language clarity")
    findings = check_ambiguous_attribution(text)
    if not findings:
        print("  PASS: no vague attribution patterns detected.")
    else:
        print(f"  FAIL: {len(findings)} vague attribution pattern(s) detected:")
        for f in findings[:10]:
            print(f"    Line {f['line']}: [{f['issue']}] '{f['match']}'")
        all_failures += len(findings)
    print()

    # Check 4: Personnel-based attribution
    print("Check 4: Personnel-based attribution patterns")
    findings = check_personnel_attribution(text)
    if not findings:
        print("  PASS: no personnel-based attribution patterns detected.")
    else:
        print(f"  FLAG: {len(findings)} personnel-attribution pattern(s) detected. Verify these claim personnel experience, not company past performance:")
        for f in findings[:10]:
            print(f"    Line {f['line']}: '{f['match']}' in: {f['context']}")
        # Don't count as failure; flag for review
    print()

    # Check 5: Close paraphrasing risk
    print("Check 5: Close paraphrasing of CPARS narrative language")
    findings = check_close_paraphrasing(text)
    if not findings:
        print("  PASS: no long quoted passages detected.")
    else:
        print(f"  FLAG: {len(findings)} long quoted passage(s) detected. Verify these are not close paraphrases of CPARS narratives:")
        for f in findings[:5]:
            print(f"    Line {f['line']}: {f['match']}")
        # Flag, don't fail
    print()

    print("---")
    if all_failures > 0:
        print(f"Summary: {all_failures} hard finding(s). Address before submission.")
        print("Note: 'FLAG' findings (Checks 4 and 5) are warnings, not blocks; verify manually.")
        sys.exit(1)
    else:
        print("Summary: all hard checks pass. Verify any 'FLAG' findings manually.")
        print("Note: this script does not substitute for human verification of attribution.")
        print("The attribution checklist must still be completed before submission.")
        sys.exit(0)


if __name__ == "__main__":
    main()
