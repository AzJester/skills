#!/usr/bin/env python3
"""
check_ieee.py — deterministic validator for IEEE citation and formatting rules.

Checks the things that are mechanical and unreliable when eyeballed: reference
list ordering, numbering integrity, bracket syntax, per-type punctuation,
journal title abbreviation, caption placement and equation references.

It does not judge prose. It will not tell you whether the paper is any good.

Usage:
    python check_ieee.py paper.md
    python check_ieee.py paper.tex --json
    python check_ieee.py paper.md --strict        # warnings count as failures
    python check_ieee.py paper.md --no-abbrev     # skip journal abbrev lookup

Exit codes:
    0  clean (or warnings only, without --strict)
    1  errors found (or warnings with --strict)
    2  could not parse the file
"""

import argparse
import json
import os
import re
import sys

ERROR, WARN, INFO = "ERROR", "WARN", "INFO"
SEVERITY_ORDER = {ERROR: 0, WARN: 1, INFO: 2}

FULL_MONTHS = [
    "January", "February", "March", "April", "June", "July",
    "August", "September", "October", "November", "December",
]

VALID_MONTH_ABBR = {
    "Jan.", "Feb.", "Mar.", "Apr.", "May", "Jun.",
    "Jul.", "Aug.", "Sep.", "Oct.", "Nov.", "Dec.",
}

BAD_MONTH_ABBR = {
    "Sept.": "Sep.",
    "June": "Jun.",
    "July": "Jul.",
    "Jan": "Jan.",
    "Feb": "Feb.",
    "Aug": "Aug.",
    "Sep": "Sep.",
    "Oct": "Oct.",
    "Nov": "Nov.",
    "Dec": "Dec.",
}


class Finding:
    def __init__(self, severity, code, location, message, fix=None):
        self.severity = severity
        self.code = code
        self.location = location
        self.message = message
        self.fix = fix

    def as_dict(self):
        return {
            "severity": self.severity,
            "code": self.code,
            "location": self.location,
            "message": self.message,
            "fix": self.fix,
        }


# ---------------------------------------------------------------- abbreviations

def load_abbreviations(script_dir):
    """Return (full_map, word_map) from assets/journal-abbreviations.tsv."""
    path = os.path.join(script_dir, os.pardir, "assets", "journal-abbreviations.tsv")
    path = os.path.normpath(path)
    full_map, word_map = {}, {}
    if not os.path.exists(path):
        return full_map, word_map
    section = None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            parts = line.split("\t")
            if parts[0] == "SECTION":
                section = parts[1].strip()
                continue
            if len(parts) < 2:
                continue
            key, value = parts[0].strip(), parts[1].strip()
            if section == "FULL":
                full_map[key.lower()] = value
            elif section == "WORD":
                word_map[key.lower()] = value
    return full_map, word_map


# ------------------------------------------------------------------ file split

def split_document(text, is_tex):
    """Return (body_text, reference_block, ref_start_line)."""
    lines = text.splitlines()

    if is_tex:
        for i, line in enumerate(lines):
            if re.search(r"\\begin\{thebibliography\}", line) or \
               re.search(r"\\bibliography\s*\{", line):
                return "\n".join(lines[:i]), "\n".join(lines[i:]), i + 1
        return text, "", None

    heading = re.compile(
        r"^\s*(?:#{1,6}\s*)?(?:[IVX]+\.\s*)?REFERENCES?\s*$", re.IGNORECASE)
    for i, line in enumerate(lines):
        if heading.match(line.strip()):
            return "\n".join(lines[:i]), "\n".join(lines[i + 1:]), i + 2

    # Fall back to the first line that opens with [1]
    for i, line in enumerate(lines):
        if re.match(r"^\s*\[1\]\s", line):
            return "\n".join(lines[:i]), "\n".join(lines[i:]), i + 1

    return text, "", None


def parse_entries(ref_block, is_tex, offset):
    """Return list of dicts: {num or key, text, line}."""
    entries = []
    if not ref_block.strip():
        return entries

    lines = ref_block.splitlines()

    if is_tex:
        current = None
        for idx, line in enumerate(lines):
            m = re.match(r"\s*\\bibitem\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}(.*)", line)
            if m:
                if current:
                    entries.append(current)
                current = {
                    "key": m.group(1).strip(),
                    "num": len(entries) + 1,
                    "text": m.group(2).strip(),
                    "line": (offset or 1) + idx,
                }
            elif current is not None:
                if re.search(r"\\end\{thebibliography\}", line):
                    break
                current["text"] += " " + line.strip()
        if current:
            entries.append(current)
        return entries

    current = None
    for idx, line in enumerate(lines):
        m = re.match(r"\s*\[(\d+)\]\s*(.*)", line)
        if m:
            if current:
                entries.append(current)
            current = {
                "key": None,
                "num": int(m.group(1)),
                "text": m.group(2).strip(),
                "line": (offset or 1) + idx,
            }
        elif current is not None and line.strip():
            current["text"] += " " + line.strip()
        elif current is not None and not line.strip():
            entries.append(current)
            current = None
    if current:
        entries.append(current)
    return entries


def strip_math_and_verbatim(text):
    text = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.DOTALL)
    text = re.sub(r"\$[^$\n]*\$", " ", text)
    text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
    text = re.sub(r"\\begin\{verbatim\}.*?\\end\{verbatim\}", " ", text, flags=re.DOTALL)
    return text


RANGE_ACROSS = re.compile(r"\[(\d+)\]\s*[-\u2013\u2014]\s*\[(\d+)\]")


def expand_cross_bracket_ranges(line):
    """Rewrite [4]-[6] as [4], [5], [6] so range citations count as cited.

    IEEE writes contiguous runs with separate brackets, so the range spans two
    bracket tokens and the intermediate numbers never appear literally.
    """
    def repl(m):
        lo, hi = int(m.group(1)), int(m.group(2))
        if hi < lo or hi - lo > 200:
            return m.group(0)
        return "".join(f"[{n}]" for n in range(lo, hi + 1))
    return RANGE_ACROSS.sub(repl, line)


def extract_citations(body, is_tex):
    """Return ordered list of (token, line_no) for in-text citations."""
    found = []
    for line_no, raw in enumerate(body.splitlines(), start=1):
        line = expand_cross_bracket_ranges(strip_math_and_verbatim(raw))
        if is_tex:
            for m in re.finditer(r"\\cite[a-zA-Z]*\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}", line):
                for key in m.group(1).split(","):
                    key = key.strip()
                    if key:
                        found.append((key, line_no))
        for m in re.finditer(r"\[([^\]]+)\]", line):
            inner = m.group(1).strip()
            if re.fullmatch(r"\d+(\s*,\s*\d+)*", inner):
                for part in inner.split(","):
                    found.append((int(part.strip()), line_no))
            elif re.fullmatch(r"\d+\s*[-\u2013]\s*\d+", inner):
                lo, hi = re.split(r"[-\u2013]", inner)
                lo, hi = int(lo.strip()), int(hi.strip())
                if hi >= lo and hi - lo < 200:
                    for n in range(lo, hi + 1):
                        found.append((n, line_no))
            elif re.match(r"^\d+\s*,\s*(pp?\.|Fig\.|Sec\.|Th\.|Ch\.|eq)", inner):
                found.append((int(re.match(r"^(\d+)", inner).group(1)), line_no))
    return found


# --------------------------------------------------------------------- checks

def check_structure(entries, citations, is_tex, findings):
    if not entries:
        findings.append(Finding(
            ERROR, "NO_REFLIST", "document",
            "No reference list found. Expected a References heading followed by "
            "numbered [1] entries, or a thebibliography block."))
        return

    if is_tex and entries[0].get("key"):
        cited_order, seen = [], set()
        for token, _ in citations:
            if isinstance(token, str) and token not in seen:
                seen.add(token)
                cited_order.append(token)
        listed = [e["key"] for e in entries]
        listed_set = set(listed)
        for key in cited_order:
            if key not in listed_set:
                findings.append(Finding(
                    ERROR, "DANGLING", "body",
                    f"\\cite{{{key}}} has no matching \\bibitem."))
        for e in entries:
            if e["key"] not in seen:
                findings.append(Finding(
                    WARN, "ORPHAN", f"line {e['line']}",
                    f"\\bibitem{{{e['key']}}} is never cited.",
                    "Delete it or cite it."))
        expected = [k for k in cited_order if k in listed_set]
        actual = [k for k in listed if k in seen]
        if expected and actual != expected:
            findings.append(Finding(
                ERROR, "ORDER", "reference list",
                "thebibliography order does not match order of first citation. "
                f"Expected {expected[:6]}{'...' if len(expected) > 6 else ''}, "
                f"found {actual[:6]}{'...' if len(actual) > 6 else ''}.",
                "Reorder the bibitems, or switch to BibTeX with "
                "\\bibliographystyle{IEEEtran}, which orders by citation."))
        return

    nums = [e["num"] for e in entries]
    dupes = {n for n in nums if nums.count(n) > 1}
    for n in sorted(dupes):
        findings.append(Finding(
            ERROR, "DUPLICATE", "reference list",
            f"Reference number [{n}] appears more than once."))

    if nums and sorted(set(nums)) != list(range(1, max(nums) + 1)):
        missing = sorted(set(range(1, max(nums) + 1)) - set(nums))
        findings.append(Finding(
            ERROR, "GAP", "reference list",
            f"Numbering has gaps. Missing: {missing}.",
            "Renumber consecutively from 1."))

    cited_order, seen = [], set()
    for token, _ in citations:
        if isinstance(token, int) and token not in seen:
            seen.add(token)
            cited_order.append(token)

    listed_set = set(nums)
    for token, line_no in citations:
        if isinstance(token, int) and token not in listed_set:
            findings.append(Finding(
                ERROR, "DANGLING", f"line {line_no}",
                f"[{token}] is cited but has no entry in the reference list."))
    for e in entries:
        if e["num"] not in seen:
            findings.append(Finding(
                WARN, "ORPHAN", f"line {e['line']}",
                f"[{e['num']}] is in the reference list but never cited.",
                "Cite it or delete it. IEEE lists only cited works."))

    if cited_order:
        expected = list(range(1, len(cited_order) + 1))
        if cited_order != expected[:len(cited_order)]:
            findings.append(Finding(
                ERROR, "ORDER", "reference list",
                "References are not numbered in order of first appearance. "
                f"First citations appear in the order {cited_order[:8]}"
                f"{'...' if len(cited_order) > 8 else ''}, which should be "
                f"{expected[:8]}{'...' if len(expected) > 8 else ''}.",
                "Renumber so the first source cited is [1], the second [2], and "
                "so on. IEEE lists are never alphabetical."))


def check_intext(body, findings):
    for line_no, raw in enumerate(body.splitlines(), start=1):
        line = strip_math_and_verbatim(raw)

        for m in re.finditer(r"\[(\d+\s*,\s*\d+(?:\s*,\s*\d+)*)\]", line):
            findings.append(Finding(
                ERROR, "BRACKET_GROUP", f"line {line_no}",
                f"Comma-separated group [{m.group(1)}] in one bracket.",
                "Use separate brackets: "
                + ", ".join(f"[{n.strip()}]" for n in m.group(1).split(","))))

        for m in re.finditer(r"\b([Rr]eference|[Rr]ef\.)\s*\[(\d+)\]", line):
            findings.append(Finding(
                ERROR, "REF_WORD", f"line {line_no}",
                f"'{m.group(0)}' names the bracket redundantly.",
                f"Write [{m.group(2)}] alone: 'as shown in [{m.group(2)}]'."))

        for m in re.finditer(r"\b[Rr]eferences?\s+(\d+)\b", line):
            findings.append(Finding(
                ERROR, "REF_NO_BRACKET", f"line {line_no}",
                f"'{m.group(0)}' is missing brackets.",
                f"Write [{m.group(1)}]."))

        for m in re.finditer(
                r"\((?:[A-Z][A-Za-z\-']+(?:\s+(?:et\s+al\.|and|&)\s+[A-Z][A-Za-z\-']+)?),\s*"
                r"(?:19|20)\d{2}[a-z]?\)", line):
            findings.append(Finding(
                ERROR, "AUTHOR_DATE", f"line {line_no}",
                f"Author-date citation {m.group(0)} left over from another style.",
                "Convert to a bracketed number."))

        for m in re.finditer(r"\b(Eq\.|[Ee]quation)\s*\((\d+)\)", line):
            if m.group(1) in ("Equation",) and m.start() == 0:
                continue
            findings.append(Finding(
                WARN, "EQ_REF", f"line {line_no}",
                f"'{m.group(0)}' should be just ({m.group(2)}).",
                f"Write ({m.group(2)}), except at the start of a sentence "
                f"where 'Equation ({m.group(2)})' is correct."))

        for m in re.finditer(r"(?<![.!?]\s)(?<!^)\bFigure\s+(\d+)", line):
            findings.append(Finding(
                WARN, "FIG_SPELLED", f"line {line_no}",
                f"'Figure {m.group(1)}' mid-sentence.",
                f"Abbreviate to 'Fig. {m.group(1)}' unless it starts a sentence."))

        for m in re.finditer(r"\bTab\.\s*([IVXLC]+|\d+)", line):
            findings.append(Finding(
                WARN, "TABLE_ABBREV", f"line {line_no}",
                f"'{m.group(0)}' abbreviates Table.",
                f"IEEE never abbreviates Table. Write 'Table {m.group(1)}'."))

        m = re.search(r"\bAcknowledgements?\b", line, re.IGNORECASE)
        if m:
            findings.append(Finding(
                ERROR, "ACK_SPELLING", f"line {line_no}",
                f"'{m.group(0)}' uses the British spelling.",
                "IEEE uses 'Acknowledgment', singular, American spelling."))
        elif re.search(r"\bAcknowledgments\b", line, re.IGNORECASE):
            findings.append(Finding(
                WARN, "ACK_PLURAL", f"line {line_no}",
                "'Acknowledgments' is plural.",
                "IEEE uses the singular 'Acknowledgment'."))


def infer_type(text):
    t = text
    if re.search(r"arXiv:\s*\d", t):
        return "preprint"
    if re.search(r"\bU\.S\. Patent|\bPatent\s+(?:No\.\s*)?\d", t):
        return "patent"
    if re.search(r"\b(?:IEEE|ISO|IEC|ANSI|MIL)[- ]?(?:Std|STD)\b|ISO/IEC\s*\d|RFC\s*\d", t):
        return "standard"
    if re.search(r"\b(?:Ph\.?\s?D\.?|M\.?\s?S\.?|M\.?\s?Sc\.?|Master's|doctoral)\b.*"
                 r"\b(?:thesis|dissertation)\b", t, re.IGNORECASE) or \
       re.search(r"\b(?:thesis|dissertation)\b", t, re.IGNORECASE):
        return "thesis"
    if re.search(r"\bin\s+(?:Proc\.|\d{4}\s+)", t) or \
       re.search(r"\bpresented at\b", t, re.IGNORECASE) or \
       re.search(r"\bConf\.|\bSymp\.|\bProc\.", t) or \
       re.search(r"\bconferences?\b|\bproceedings\b|\bsymposium\b|\bworkshop\b",
                 t, re.IGNORECASE):
        return "conference"
    if re.search(r"\bRep\.\s*[A-Z0-9]", t) or re.search(r"\bTech\.\s*Rep\b", t):
        return "report"
    if re.search(r"\bvol\.\s*\d", t) and re.search(r"\bno\.\s*\d", t):
        return "journal"
    if re.search(r"\bvol\.\s*\d", t):
        return "journal"
    if re.search(r"\(accessed\b", t) or (re.search(r"https?://", t) and
                                        not re.search(r"\bpp?\.\s*\d", t)):
        return "website"
    if re.search(r"\[Dataset\]", t, re.IGNORECASE):
        return "dataset"
    if re.search(r":\s*[A-Z][^,]*,\s*(?:19|20)\d{2}", t):
        return "book"
    return "unknown"


def check_entry(entry, kind, full_map, word_map, check_abbrev, findings):
    text = entry["text"]
    loc = f"[{entry['num']}] line {entry['line']}"
    plain = re.sub(r"\\emph\{([^}]*)\}|\\textit\{([^}]*)\}|\*([^*]+)\*|_([^_]+)_",
                   lambda m: next(g for g in m.groups() if g is not None), text)
    plain = plain.replace("``", '"').replace("''", '"').replace("\u201c", '"').replace("\u201d", '"')

    if not text.strip():
        findings.append(Finding(ERROR, "EMPTY_ENTRY", loc, "Entry is empty."))
        return

    # Full month names.
    for month in FULL_MONTHS:
        if re.search(rf"\b{month}\b", plain):
            findings.append(Finding(
                ERROR, "MONTH_FULL", loc,
                f"Month '{month}' is spelled out.",
                f"Abbreviate to '{month[:3]}.' (May takes no period and is not abbreviated)."))
            break
    for bad, good in BAD_MONTH_ABBR.items():
        if re.search(rf"\b{re.escape(bad)}(?![a-z.])", plain):
            findings.append(Finding(
                ERROR, "MONTH_ABBR", loc,
                f"'{bad}' is not the IEEE abbreviation.",
                f"Use '{good}'."))
            break

    # DOI form.
    if re.search(r"\bDOI\s*:", plain):
        findings.append(Finding(
            ERROR, "DOI_CASE", loc, "'DOI:' should be lowercase.", "Use 'doi: 10.xxxx/...'."))
    if re.search(r"https?://(?:dx\.)?doi\.org/", plain):
        findings.append(Finding(
            WARN, "DOI_URL", loc, "DOI given as a URL.",
            "Use the bare form: 'doi: 10.xxxx/yyyy'."))

    # Surname-first author order.
    m = re.match(r"^([A-Z][A-Za-z\-']+),\s+([A-Z]\.)", plain)
    if m:
        findings.append(Finding(
            ERROR, "AUTHOR_ORDER", loc,
            f"Author appears surname-first ('{m.group(1)}, {m.group(2)}').",
            f"IEEE puts initials first: '{m.group(2)} {m.group(1)}'."))

    # Ampersand between authors.
    if re.search(r"\s&\s", plain) and not re.search(r"[A-Z]&[A-Z]", plain):
        findings.append(Finding(
            WARN, "AMPERSAND", loc, "'&' joins authors.", "IEEE uses 'and'."))

    # et al. form.
    if re.search(r"\bet\.\s*al\b", plain):
        findings.append(Finding(
            ERROR, "ET_AL", loc, "'et. al' is misformed.", "Write 'et al.'"))
    if re.search(r"\bet al\b(?!\.)", plain):
        findings.append(Finding(
            WARN, "ET_AL", loc, "'et al' is missing its period.", "Write 'et al.'"))

    # Title in quotes for the types that require it.
    needs_quotes = kind in ("journal", "conference", "preprint", "thesis",
                            "report", "website", "dataset")
    has_quotes = '"' in plain
    if needs_quotes and not has_quotes:
        findings.append(Finding(
            ERROR, "TITLE_QUOTES", loc,
            f"Inferred type '{kind}' needs the article or paper title in double quotes.",
            'Wrap the title: "Title of paper,"'))
    if kind == "standard" and has_quotes:
        findings.append(Finding(
            WARN, "STANDARD_QUOTES", loc,
            "Standard titles are italicized, not quoted.",
            "Remove the quotation marks and italicize the title."))
    if kind == "book" and has_quotes and not re.search(r'\bin\b\s+', plain):
        findings.append(Finding(
            WARN, "BOOK_QUOTES", loc,
            "Book titles are italicized, not quoted.",
            "Remove the quotes. Quoted titles are for chapters, with the book title after 'in'."))

    # Journal specifics.
    if kind == "journal":
        if not re.search(r"\bvol\.\s*\d", plain):
            findings.append(Finding(
                WARN, "NO_VOLUME", loc, "No 'vol.' found.",
                "Add the volume, or mark the entry 'early access' if none is assigned."))
        if not re.search(r"\bpp?\.\s*\d", plain):
            findings.append(Finding(
                WARN, "NO_PAGES", loc, "No page range found.",
                "Add 'pp. xxx-xxx'. Do not invent one; report it as unavailable."))
        order = [(plain.find("vol."), "vol."), (plain.find("no."), "no."),
                 (plain.find("pp."), "pp.")]
        present = [(i, k) for i, k in order if i != -1]
        if present != sorted(present):
            findings.append(Finding(
                ERROR, "FIELD_ORDER", loc,
                "vol. / no. / pp. are out of order.",
                "IEEE order is volume, then number, then pages."))
        if not re.search(r"(?:19|20)\d{2}", plain):
            findings.append(Finding(ERROR, "NO_YEAR", loc, "No year found."))

    if kind == "conference":
        if not re.search(r"\bin\b", plain) and not re.search(r"presented at", plain):
            findings.append(Finding(
                WARN, "CONF_IN", loc,
                "Conference entries begin the venue with 'in'.",
                "Write: in Proc. ... , City, Country, year, pp. xx-xx."))
        if not re.search(r"(?:19|20)\d{2}", plain):
            findings.append(Finding(ERROR, "NO_YEAR", loc, "No year found."))

    if kind == "thesis":
        if re.search(r"\bPhD\b", plain):
            findings.append(Finding(
                ERROR, "THESIS_LABEL", loc,
                "'PhD' is missing its periods and the wrong noun follows.",
                "Write 'Ph.D. dissertation' (or 'M.S. thesis' for a master's)."))
        elif not re.search(r"Ph\.D\. dissertation|M\.S\. thesis|M\.Sc\. thesis",
                           plain):
            findings.append(Finding(
                WARN, "THESIS_LABEL", loc,
                "Degree label is not in IEEE form.",
                "Use 'Ph.D. dissertation' or 'M.S. thesis'."))
        if not re.search(r"Dept\.|Department", plain):
            findings.append(Finding(
                INFO, "THESIS_DEPT", loc,
                "No department named.",
                "IEEE thesis entries include the department, university, city and country."))

    if kind == "website":
        if not re.search(r"\(accessed\s+[A-Z][a-z]{2}\.?\s+\d{1,2},\s+\d{4}\)", plain):
            findings.append(Finding(
                WARN, "NO_ACCESSED", loc,
                "No '(accessed Mon. DD, YYYY)' element found.",
                "Online sources carry an access date in parentheses at the end."))
        if re.search(r"\[Online\]\.\s*Available:", plain) and \
           re.search(r"\(accessed", plain):
            findings.append(Finding(
                WARN, "MIXED_ONLINE", loc,
                "Mixes '[Online]. Available:' with '(accessed ...)'.",
                "Current guide: page title in quotes, site name italicized, bare "
                "URL, then '(accessed Mon. DD, YYYY)'. The [Online] form is for "
                "datasets and software."))

    if kind == "patent":
        if re.search(r"Patent\s+[\d,]*,\d{3}", plain):
            findings.append(Finding(
                WARN, "PATENT_NUM", loc,
                "Patent number uses commas.",
                "IEEE spaces the groups: 'U.S. Patent 5 231 990'."))

    if kind == "unknown":
        findings.append(Finding(
            INFO, "TYPE_UNKNOWN", loc,
            "Could not infer the source type, so per-type checks were skipped.",
            "Verify this entry against references/reference-formats.md by hand."))

    # Unabbreviated journal titles.
    if check_abbrev and kind in ("journal", "conference"):
        # Article and paper titles are NOT abbreviated, only venue titles are.
        # Strip the quoted title before scanning or every title word trips.
        venue_only = re.sub(r'"[^"]*"', " ", plain)
        low = venue_only.lower()
        for full, abbrev in full_map.items():
            if full in low:
                findings.append(Finding(
                    ERROR, "TITLE_NOT_ABBREV", loc,
                    f"Journal title is spelled out: '{full}'.",
                    f"Abbreviate to '{abbrev}'."))
                break
        else:
            for word, abbrev in word_map.items():
                if len(word) < 6:
                    continue
                if re.search(rf"\b{re.escape(word)}\b", low) and \
                   word not in ("systems", "sensors", "security", "energy",
                                "theory", "signal", "pattern", "neural",
                                "wireless", "quantum", "remote", "power",
                                "parallel", "control", "human", "workshop",
                                "algorithms", "circuits", "antennas",
                                "solid-state", "standards", "speech"):
                    findings.append(Finding(
                        WARN, "WORD_NOT_ABBREV", loc,
                        f"'{word.title()}' is not abbreviated in the venue title.",
                        f"IEEE abbreviates it to '{abbrev}'."))
                    break


def check_captions_tex(text, findings):
    fig_blocks = re.finditer(
        r"\\begin\{figure\*?\}(.*?)\\end\{figure\*?\}", text, re.DOTALL)
    for m in fig_blocks:
        block = m.group(1)
        line_no = text[:m.start()].count("\n") + 1
        cap = block.find(r"\caption")
        gfx = block.find(r"\includegraphics")
        if cap != -1 and gfx != -1 and cap < gfx:
            findings.append(Finding(
                ERROR, "CAPTION_SIDE", f"line {line_no}",
                "Figure caption appears above the graphic.",
                "Figure captions go below the figure."))
        if cap != -1 and r"\label" in block:
            if block.find(r"\label") < cap:
                findings.append(Finding(
                    WARN, "LABEL_ORDER", f"line {line_no}",
                    "\\label precedes \\caption.",
                    "Put \\label after \\caption or references resolve wrong."))

    tab_blocks = re.finditer(
        r"\\begin\{table\*?\}(.*?)\\end\{table\*?\}", text, re.DOTALL)
    for m in tab_blocks:
        block = m.group(1)
        line_no = text[:m.start()].count("\n") + 1
        cap = block.find(r"\caption")
        tab = block.find(r"\begin{tabular")
        if cap != -1 and tab != -1 and cap > tab:
            findings.append(Finding(
                ERROR, "CAPTION_SIDE", f"line {line_no}",
                "Table caption appears below the tabular.",
                "Table captions go above the table."))


def check_captions_text(body, findings):
    lines = body.splitlines()
    for i, line in enumerate(lines, start=1):
        s = line.strip()
        if re.match(r"^Figure\s+\d+[.:]", s):
            findings.append(Finding(
                WARN, "FIG_CAPTION", f"line {i}",
                "Figure caption spells out 'Figure'.",
                "IEEE captions use 'Fig. 1.'"))
        if re.match(r"^Table\s+\d+[.:]", s):
            findings.append(Finding(
                WARN, "TABLE_ROMAN", f"line {i}",
                "Table numbered with an Arabic numeral.",
                "IEEE tables use Roman numerals: 'TABLE I'."))


def check_abstract(body, findings):
    m = re.search(r"(?:^|\n)\s*(?:#+\s*)?(?:\\begin\{abstract\}|Abstract\s*[—\-:])"
                  r"(.*?)(?:\\end\{abstract\}|\n\s*(?:#+\s*)?(?:Index Terms|Keywords|"
                  r"I\.\s|\\begin\{IEEEkeywords\}))",
                  body, re.DOTALL | re.IGNORECASE)
    if not m:
        return
    abstract = m.group(1)
    line_no = body[:m.start()].count("\n") + 1
    words = len(re.findall(r"\b[\w'-]+\b", abstract))
    if words > 300:
        findings.append(Finding(
            WARN, "ABSTRACT_LONG", f"line {line_no}",
            f"Abstract is about {words} words.",
            "Most IEEE publications cap it at 250."))
    elif words and words < 60:
        findings.append(Finding(
            INFO, "ABSTRACT_SHORT", f"line {line_no}",
            f"Abstract is about {words} words, which is short for a full paper."))
    if re.search(r"\[\d+\]", abstract):
        findings.append(Finding(
            ERROR, "ABSTRACT_CITE", f"line {line_no}",
            "Abstract contains a bracketed citation.",
            "IEEE abstracts carry no citations."))
    if re.search(r"\\begin\{equation\}|\$\$", abstract):
        findings.append(Finding(
            ERROR, "ABSTRACT_EQ", f"line {line_no}",
            "Abstract contains a displayed equation.",
            "IEEE abstracts carry no equations."))
    if abstract.strip().count("\n\n") >= 1:
        findings.append(Finding(
            WARN, "ABSTRACT_PARAS", f"line {line_no}",
            "Abstract spans more than one paragraph.",
            "IEEE abstracts are a single paragraph."))


# --------------------------------------------------------------------- report

def render_table(findings):
    if not findings:
        return "No findings. Reference mechanics and formatting look clean.\n"

    findings = sorted(findings, key=lambda f: (SEVERITY_ORDER[f.severity], f.code))
    counts = {ERROR: 0, WARN: 0, INFO: 0}
    for f in findings:
        counts[f.severity] += 1

    out = []
    out.append(f"{counts[ERROR]} error(s), {counts[WARN]} warning(s), "
               f"{counts[INFO]} note(s)\n")
    current = None
    for f in findings:
        if f.severity != current:
            current = f.severity
            out.append(f"\n{current}\n" + "-" * len(current))
        out.append(f"  {f.location}  [{f.code}]")
        out.append(f"      {f.message}")
        if f.fix:
            out.append(f"      fix: {f.fix}")
    out.append("")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="Validate a document against IEEE rules.")
    ap.add_argument("path")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--strict", action="store_true", help="warnings fail the run")
    ap.add_argument("--no-abbrev", action="store_true",
                    help="skip journal abbreviation lookup")
    args = ap.parse_args()

    if not os.path.exists(args.path):
        print(f"File not found: {args.path}", file=sys.stderr)
        return 2

    with open(args.path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()

    if not text.strip():
        print("File is empty.", file=sys.stderr)
        return 2

    is_tex = args.path.lower().endswith((".tex", ".ltx"))
    script_dir = os.path.dirname(os.path.abspath(__file__))
    full_map, word_map = load_abbreviations(script_dir)

    body, ref_block, offset = split_document(text, is_tex)
    body = RANGE_ACROSS.sub(
        lambda m: "".join(f"[{n}]" for n in range(int(m.group(1)),
                                                  int(m.group(2)) + 1))
        if 0 <= int(m.group(2)) - int(m.group(1)) <= 200 else m.group(0),
        body.replace("]\n-[", "]-["))
    entries = parse_entries(ref_block, is_tex, offset)
    citations = extract_citations(body, is_tex)

    findings = []
    if not citations and not entries:
        print("Could not find any citations or reference entries. Check that the "
              "file has a References section with numbered [1] entries, or a "
              "thebibliography block.", file=sys.stderr)
        return 2

    check_structure(entries, citations, is_tex, findings)
    check_intext(body, findings)
    check_abstract(body, findings)
    if is_tex:
        check_captions_tex(text, findings)
    else:
        check_captions_text(body, findings)

    for entry in entries:
        kind = infer_type(entry["text"])
        check_entry(entry, kind, full_map, word_map, not args.no_abbrev, findings)

    has_error = any(f.severity == ERROR for f in findings)
    has_warn = any(f.severity == WARN for f in findings)

    if args.json:
        print(json.dumps({
            "file": args.path,
            "reference_count": len(entries),
            "citation_count": len(citations),
            "findings": [f.as_dict() for f in findings],
            "passed": not has_error and not (args.strict and has_warn),
        }, indent=2))
    else:
        print(f"\ncheck_ieee.py — {args.path}")
        print(f"{len(entries)} reference entries, "
              f"{len({t for t, _ in citations})} distinct citations\n")
        print(render_table(findings))

    if has_error or (args.strict and has_warn):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
