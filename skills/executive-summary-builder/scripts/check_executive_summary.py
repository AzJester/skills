#!/usr/bin/env python3
"""
check_executive_summary.py

Runs QC checks against an executive summary Markdown draft. Reports issues
found per the operating principles in the skill.

Checks:
1. Customer name appears in the first sentence of the Summary box.
2. Every input theme appears at least once in the executive summary.
3. No proposed pricing language anywhere.
4. No internal jargon (undefined acronyms, BD vocabulary).
5. Customer-focused opening (first paragraph leads with customer, not company).
6. Page limit compliance (estimated from word count).
7. Ghost language density appropriate for page count.

Usage:
    python check_executive_summary.py draft.md --customer "USAF AFLCMC" \\
        --themes "continuous CMMC certification" "deep AFLCMC experience" \\
        --company "[Company Name]" --page-limit 2

Inputs:
    draft.md: Markdown draft of the executive summary.
    --customer: customer name (required).
    --themes: list of theme keywords or short forms; each must appear.
    --company: company name (required, used to detect company-led openings).
    --page-limit: page limit in pages.

Exits 0 if all checks pass, 1 if any fail.
"""

import sys
import re
import argparse
from pathlib import Path


# Pricing patterns (case-insensitive matches)
PRICING_PATTERNS = [
    r"\bcompetitive pric\w+\b",
    r"\bcost-effective\b",
    r"\bvalue-based pric\w+\b",
    r"\bprice-to-win\b",
    r"\$\d",                              # dollar amounts
    r"\b\d+%\s+(?:cost|price|saving|less)",  # percentage cost claims
    r"\bcost saving\w*\b",
    r"\blower price\w*\b",
    r"\baffordab\w+\b",
    r"\bbudget-friendly\b",
]

# BD vocabulary patterns (case-insensitive)
BD_VOCABULARY_PATTERNS = [
    r"\bduring our (capture|pursuit)\b",
    r"\bour pursuit identified\b",
    r"\bduring (capture|pursuit) activities\b",
    r"\bin our pipeline\b",
    r"\bb&p (investment|funded)\b",
    r"\bgo[- ]to[- ]market\b",
    r"\bvalue prop(osition)?\b",
    r"\bsolutioning\b",
]

# Generic marketing patterns
MARKETING_PATTERNS = [
    r"\bbest[- ]in[- ]class\b",
    r"\bworld[- ]class\b",
    r"\bindustry[- ]leading\b",
    r"\bcutting[- ]edge\b",
    r"\brevolutionary\b",
    r"\bgame[- ]chang\w+\b",
    r"\btransformative\b",
    r"\bcomprehens\w+\b",
    r"\bsynerg\w+\b",
    r"\bholistic\b",
]

# Weak openers that signal company-led
WEAK_OPENING_PATTERNS = [
    r"^[\w\[\] ]*(is|are) (pleased|proud|excited|honored)",
    r"^[\w\[\] ]*looks? forward",
    r"^[\w\[\] ]*submits? this proposal",
    r"^[\w\[\] ]*has \d+ (years?|decades?) of experience",
    r"^[\w\[\] ]*offers?\b",
    r"^With (over |more than )?\d+ (years?|decades?)",
]


def extract_section(text, header):
    """Extract content under a Markdown ## header until the next ## header or end."""
    pattern = rf"^##\s+{re.escape(header)}\s*$\n(.*?)(?=^##\s+|\Z)"
    match = re.search(pattern, text, re.MULTILINE | re.DOTALL)
    if match:
        return match.group(1).strip()
    return ""


def first_sentence(text):
    """Extract the first sentence from text. Handles common abbreviations like U.S., U.K., Inc., etc."""
    # Strip Markdown formatting at start
    text = text.lstrip("#> *_-").strip()
    # Replace common abbreviations with placeholders to avoid splitting
    abbreviations = ["U.S.", "U.K.", "U.S.A.", "Inc.", "Corp.", "Ltd.", "Co.", "Mr.", "Mrs.", "Ms.", "Dr.", "St.", "vs.", "etc.", "e.g.", "i.e."]
    placeholder_map = {}
    text_protected = text
    for i, abbr in enumerate(abbreviations):
        placeholder = f"__ABBR{i}__"
        placeholder_map[placeholder] = abbr
        text_protected = text_protected.replace(abbr, placeholder)
    # Find first sentence-ending punctuation followed by whitespace and capital letter, or end
    match = re.search(r"^(.+?[.!?])(?:\s+[A-Z]|\s*$)", text_protected, re.DOTALL)
    if match:
        result = match.group(1).strip()
        # Restore abbreviations
        for placeholder, abbr in placeholder_map.items():
            result = result.replace(placeholder, abbr)
        return result
    # Fallback to first line
    return text.split("\n")[0].strip() if text else ""


def first_paragraph(text):
    """Extract the first paragraph from text."""
    paragraphs = text.split("\n\n")
    for p in paragraphs:
        p = p.strip().lstrip("#> *_-").strip()
        if p:
            return p
    return ""


def check_customer_in_first_sentence(summary_text, customer):
    """Check that customer name appears in the first sentence of the Summary box."""
    fs = first_sentence(summary_text)
    if not fs:
        return False, "Could not extract first sentence from Summary box."
    # Look for customer name (case-insensitive, partial match on key words)
    customer_keywords = [w for w in re.findall(r"\b\w{4,}\b", customer) if w.lower() not in {"the", "and", "with"}]
    if not customer_keywords:
        return False, f"Customer name '{customer}' has no significant keywords to check."
    first_sentence_lower = fs.lower()
    for kw in customer_keywords:
        if kw.lower() in first_sentence_lower:
            return True, f"Customer keyword '{kw}' found in first sentence."
    return False, f"Customer keywords {customer_keywords} not found in first sentence: '{fs}'"


def check_theme_coverage(text, themes):
    """Check that every theme keyword appears at least once."""
    text_lower = text.lower()
    missing = []
    found = []
    for theme in themes:
        # Try the full theme phrase first
        if theme.lower() in text_lower:
            found.append(theme)
            continue
        # Fall back to checking for distinctive keywords from the theme
        keywords = [w for w in re.findall(r"\b\w{5,}\b", theme) if w.lower() not in {
            "approach", "solution", "experience", "capability", "approach", "system"
        }]
        if keywords and any(kw.lower() in text_lower for kw in keywords):
            found.append(theme)
        else:
            missing.append(theme)
    if not missing:
        return True, f"All {len(themes)} theme(s) found.", found, missing
    return False, f"{len(missing)} theme(s) missing.", found, missing


def check_no_pricing(text):
    """Check that no pricing language appears."""
    findings = []
    for pattern in PRICING_PATTERNS:
        for m in re.finditer(pattern, text, re.IGNORECASE):
            # Get the line containing the match
            line_start = text.rfind("\n", 0, m.start()) + 1
            line_end = text.find("\n", m.end())
            if line_end == -1:
                line_end = len(text)
            line_text = text[line_start:line_end].strip()
            line_no = text[:m.start()].count("\n") + 1
            findings.append({"pattern": pattern, "match": m.group(0), "line": line_no, "context": line_text[:120]})
    if not findings:
        return True, "No pricing language detected.", findings
    return False, f"{len(findings)} pricing language pattern(s) detected.", findings


def check_no_jargon(text):
    """Check for BD vocabulary, marketing patterns, and undefined acronyms."""
    findings = []
    # BD vocabulary
    for pattern in BD_VOCABULARY_PATTERNS:
        for m in re.finditer(pattern, text, re.IGNORECASE):
            line_no = text[:m.start()].count("\n") + 1
            findings.append({"category": "BD vocabulary", "match": m.group(0), "line": line_no})
    # Marketing patterns
    for pattern in MARKETING_PATTERNS:
        for m in re.finditer(pattern, text, re.IGNORECASE):
            line_no = text[:m.start()].count("\n") + 1
            findings.append({"category": "Marketing language", "match": m.group(0), "line": line_no})
    # Undefined acronyms (rough heuristic: 3+ uppercase letters not preceded or followed by parenthesis-defined expansion)
    # This is intentionally simple; full acronym checking requires NLP. The check flags candidates for human review.
    acronym_pattern = r"\b([A-Z]{3,})\b"
    seen_acronyms = set()
    # Pre-find all acronym definitions in the form "Words (ACR)" anywhere in the document
    defined_acronyms = set(re.findall(r"\(([A-Z]{3,})\)", text))
    for m in re.finditer(acronym_pattern, text):
        acr = m.group(1)
        if acr in seen_acronyms:
            continue
        seen_acronyms.add(acr)
        # Skip if this acronym is defined anywhere via parens
        if acr in defined_acronyms:
            continue
        line_no = text[:m.start()].count("\n") + 1
        findings.append({"category": "Possibly undefined acronym", "match": acr, "line": line_no})
    if not findings:
        return True, "No internal jargon detected.", findings
    return False, f"{len(findings)} potential jargon issue(s) detected.", findings


def check_customer_focused_opening(summary_text, customer, company):
    """Check that the first paragraph leads with the customer, not the company."""
    fp = first_paragraph(summary_text)
    if not fp:
        return False, "Could not extract first paragraph from Summary box.", {}
    fs = first_sentence(fp)
    fs_lower = fs.lower()
    # Check for weak opening patterns
    for pattern in WEAK_OPENING_PATTERNS:
        if re.search(pattern, fs, re.IGNORECASE):
            return False, f"First sentence matches weak company-led pattern: '{pattern}'", {"first_sentence": fs}
    # Check whether company appears before customer
    company_keywords = [w for w in re.findall(r"\b\w{4,}\b", company) if w.lower() not in {"the", "and", "with"}]
    customer_keywords = [w for w in re.findall(r"\b\w{4,}\b", customer) if w.lower() not in {"the", "and", "with"}]
    company_pos = min((fs_lower.find(kw.lower()) for kw in company_keywords if kw.lower() in fs_lower), default=-1)
    customer_pos = min((fs_lower.find(kw.lower()) for kw in customer_keywords if kw.lower() in fs_lower), default=-1)
    if company_pos != -1 and customer_pos == -1:
        return False, "Company named in first sentence but customer not named.", {"first_sentence": fs}
    if company_pos != -1 and customer_pos != -1 and company_pos < customer_pos:
        return False, "Company appears before customer in first sentence.", {"first_sentence": fs}
    return True, "Customer-focused opening confirmed.", {"first_sentence": fs}


def check_page_limit(text, page_limit):
    """Check that word count is within page limit (using ~400 words/page heuristic)."""
    # Strip Markdown formatting and headers for word count
    text_clean = re.sub(r"^#+ .*$", "", text, flags=re.MULTILINE)  # Remove headers
    text_clean = re.sub(r"```[\s\S]*?```", "", text_clean)            # Remove code blocks
    text_clean = re.sub(r"\[.*?\]\(.*?\)", " ", text_clean)            # Remove markdown links
    text_clean = re.sub(r"[*_>`#\[\]\|]", " ", text_clean)             # Strip markdown symbols
    text_clean = re.sub(r"\s+", " ", text_clean).strip()
    words = text_clean.split()
    word_count = len(words)
    estimated_pages = word_count / 400.0
    if estimated_pages > page_limit:
        return False, (
            f"Word count {word_count} estimates to {estimated_pages:.2f} pages, "
            f"over {page_limit}-page limit."
        ), {"word_count": word_count, "estimated_pages": round(estimated_pages, 2)}
    if estimated_pages < page_limit * 0.5:
        return True, (
            f"Word count {word_count} estimates to {estimated_pages:.2f} pages, "
            f"under half of {page_limit}-page limit. Review for completeness."
        ), {"word_count": word_count, "estimated_pages": round(estimated_pages, 2)}
    return True, (
        f"Word count {word_count} estimates to {estimated_pages:.2f} pages, "
        f"within {page_limit}-page limit."
    ), {"word_count": word_count, "estimated_pages": round(estimated_pages, 2)}


def check_ghost_density(body_text, page_limit):
    """Check ghost language density. Heuristic: count phrases matching ghost language patterns."""
    ghost_indicators = [
        r"\balternative provider\w*\b",
        r"\bsome approach\w*\b",
        r"\bproviders without\b",
        r"\bprograms requiring\b",
        r"\b(less|smaller|newer) [\w\s]*?certifications?\b",
        r"\bachieved within the past\b",
        r"\bunlike\s+(?:approaches|providers|certifications)\b",
    ]
    count = 0
    placements = []
    for pattern in ghost_indicators:
        for m in re.finditer(pattern, body_text, re.IGNORECASE):
            count += 1
            # Capture some context
            line_start = body_text.rfind("\n", 0, m.start()) + 1
            line_end = body_text.find("\n", m.end())
            if line_end == -1:
                line_end = len(body_text)
            placements.append(body_text[line_start:line_end].strip()[:120])
    # Recommended density per page count
    if page_limit == 1:
        recommended = (0, 1)
    elif page_limit == 2:
        recommended = (1, 2)
    elif page_limit <= 4:
        recommended = (2, 4)
    else:
        recommended = (2, 5)
    if count < recommended[0]:
        return False, (
            f"Ghost language placements: {count}. Recommended {recommended[0]}-{recommended[1]} for "
            f"{page_limit}-page exec sum. Under-ghosted."
        ), {"count": count, "placements": placements}
    if count > recommended[1]:
        return False, (
            f"Ghost language placements: {count}. Recommended {recommended[0]}-{recommended[1]} for "
            f"{page_limit}-page exec sum. Over-ghosted; consolidate."
        ), {"count": count, "placements": placements}
    return True, (
        f"Ghost language placements: {count}. Within recommended range "
        f"{recommended[0]}-{recommended[1]} for {page_limit}-page exec sum."
    ), {"count": count, "placements": placements}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("draft", help="Path to executive summary Markdown draft")
    parser.add_argument("--customer", required=True, help="Customer name")
    parser.add_argument("--company", required=True, help="Company name")
    parser.add_argument("--themes", nargs="+", required=True, help="Theme keywords or short forms")
    parser.add_argument("--page-limit", type=int, required=True, help="Page limit")
    args = parser.parse_args()

    path = Path(args.draft)
    if not path.exists():
        print(f"ERROR: file not found: {path}")
        sys.exit(2)

    text = path.read_text(encoding="utf-8", errors="replace")

    summary_text = extract_section(text, "Summary") or text  # Fallback to whole text if no header
    body_text = extract_section(text, "Body") or text

    print(f"QC Report: {path.name}")
    print(f"Customer: {args.customer}")
    print(f"Page limit: {args.page_limit}")
    print(f"Themes: {len(args.themes)} provided")
    print()

    failures = []

    # Check 1: Customer in first sentence
    passed, msg = check_customer_in_first_sentence(summary_text, args.customer)
    print(f"Check 1 (Customer in first sentence): {'PASS' if passed else 'FAIL'}")
    print(f"  {msg}")
    if not passed:
        failures.append(("Customer in first sentence", msg))

    # Check 2: Theme coverage
    passed, msg, found, missing = check_theme_coverage(text, args.themes)
    print(f"Check 2 (Theme coverage): {'PASS' if passed else 'FAIL'}")
    print(f"  {msg}")
    if found:
        print(f"  Found: {', '.join(found)}")
    if missing:
        print(f"  Missing: {', '.join(missing)}")
    if not passed:
        failures.append(("Theme coverage", msg))

    # Check 3: No pricing
    passed, msg, findings = check_no_pricing(text)
    print(f"Check 3 (No pricing language): {'PASS' if passed else 'FAIL'}")
    print(f"  {msg}")
    for f in findings[:5]:
        print(f"    Line {f['line']}: '{f['match']}' in: {f['context']}")
    if not passed:
        failures.append(("No pricing", msg))

    # Check 4: No jargon
    passed, msg, findings = check_no_jargon(text)
    print(f"Check 4 (No internal jargon): {'PASS' if passed else 'FAIL'}")
    print(f"  {msg}")
    for f in findings[:5]:
        print(f"    Line {f['line']}: [{f['category']}] '{f['match']}'")
    if not passed:
        failures.append(("No jargon", msg))

    # Check 5: Customer-focused opening
    passed, msg, _ = check_customer_focused_opening(summary_text, args.customer, args.company)
    print(f"Check 5 (Customer-focused opening): {'PASS' if passed else 'FAIL'}")
    print(f"  {msg}")
    if not passed:
        failures.append(("Customer-focused opening", msg))

    # Check 6: Page limit
    passed, msg, info = check_page_limit(text, args.page_limit)
    print(f"Check 6 (Page limit compliance): {'PASS' if passed else 'FAIL'}")
    print(f"  {msg}")
    if not passed:
        failures.append(("Page limit", msg))

    # Check 7: Ghost language density
    passed, msg, info = check_ghost_density(body_text, args.page_limit)
    print(f"Check 7 (Ghost language density): {'PASS' if passed else 'FAIL'}")
    print(f"  {msg}")
    if not passed:
        failures.append(("Ghost density", msg))

    print()
    if failures:
        print(f"Summary: {len(failures)} check(s) failed.")
        print("Address the issues above before submission.")
        sys.exit(1)
    else:
        print("Summary: all checks passed. Executive summary is QC-clean.")
        sys.exit(0)


if __name__ == "__main__":
    main()
