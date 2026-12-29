#!/usr/bin/env python3
"""
Heuristic checker for ASD-STE100 Simplified Technical English.

Catches mechanical rule failures: sentence length, paragraph size, -ing forms,
compound tenses, passive markers, noun clusters, banned constructions, and
common non-approved words.

It cannot judge approved meaning or part of speech, and it does not contain the
ASD dictionary, which is copyrighted. A clean run is not compliance. A human
writer makes the final call.

Usage:
    python ste_check.py FILE [--mode procedure|descriptive] [--terms FILE]

--terms takes a plain text file, one project technical name or technical verb
per line. Terms listed there are exempt from the word and -ing checks.
"""

import argparse
import re
import sys
from collections import defaultdict

PROCEDURE_LIMIT = 20
DESCRIPTIVE_LIMIT = 25
PARAGRAPH_LIMIT = 6

BE_FORMS = {"am", "is", "are", "was", "were", "be", "been", "being"}
HAVE_FORMS = {"has", "have", "had", "having"}

# -ing words that are technical nouns or parts of them, permitted by the standard.
ING_ALLOWED = {
    "bearing", "bearings", "housing", "housings", "casing", "casings",
    "landing", "wiring", "tubing", "piping", "coupling", "couplings",
    "fitting", "fittings", "packing", "bushing", "bushings", "lining",
    "linings", "opening", "openings", "warning", "warnings", "setting",
    "settings", "reading", "readings", "ring", "rings", "spring", "springs",
    "string", "strings", "wing", "wings", "during", "sling", "slings",
    "mounting", "mountings", "grounding", "shielding", "insulating",
    "engineering", "training", "drawing", "drawings", "heading", "headings",
}

FUNCTION_WORDS = {
    "a", "an", "the", "of", "to", "in", "on", "at", "for", "with", "from",
    "by", "and", "or", "if", "when", "then", "that", "this", "these", "those",
    "is", "are", "was", "were", "be", "been", "do", "does", "did", "not",
    "into", "onto", "out", "up", "down", "over", "under", "before", "after",
    "as", "it", "its", "you", "your", "can", "must", "will", "no", "all",
    "each", "any", "more", "than", "so", "but", "also", "both", "same",
    "should", "would", "could", "may", "might", "shall", "there", "here",
    "only", "still", "again", "has", "have", "had", "being", "been", "am",
}

SUBSTITUTIONS = {
    "utilize": "use", "utilise": "use", "employ": "use",
    "perform": "do", "accomplish": "do", "execute": "do",
    "commence": "start", "initiate": "start", "begin": "start",
    "terminate": "stop", "cease": "stop", "halt": "stop",
    "verify": "make sure", "confirm": "make sure", "ensure": "make sure",
    "validate": "make sure", "inspect": "examine / do a check of",
    "ascertain": "find", "determine": "find / calculate",
    "obtain": "get", "procure": "get", "acquire": "get",
    "retain": "keep", "possess": "have", "assist": "help", "aid": "help",
    "attempt": "try", "endeavor": "try", "endeavour": "try",
    "indicate": "show", "denote": "show", "observe": "look at / see",
    "rotate": "turn", "revolve": "turn", "depress": "push",
    "actuate": "push / operate", "illuminate": "come on",
    "energize": "apply power to", "energise": "apply power to",
    "facilitate": "help / let", "require": "need", "permit": "let",
    "comprise": "have / contain", "transmit": "send",
    "malfunction": "fault / failure", "anomaly": "fault",
    "discrepancy": "fault / difference", "sufficient": "enough",
    "adequate": "enough", "additional": "more", "supplementary": "more",
    "numerous": "many", "approximately": "about", "initial": "first",
    "subsequent": "next", "appropriate": "correct", "suitable": "correct",
    "optimum": "best", "optimal": "best", "aperture": "hole / opening",
    "accessible": "rewrite as 'you can get access to'",
    "via": "with / through / by", "etc": "list the items",
}

PHRASES = {
    "prior to": "before",
    "subsequent to": "after",
    "in the event that": "if",
    "in order to": "to",
    "with the exception of": "except",
    "in the vicinity of": "near",
    "adjacent to": "near / next to",
    "by means of": "with / by",
    "a number of": "some / many / the count",
    "at this time": "now",
    "it is recommended that": "state the instruction directly",
    "and/or": "say which case applies",
    "carry out": "do",
    "look into": "examine",
    "set up": "install / prepare",
    "be able to": "can",
}


def split_sentences(text):
    protected = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", text)
    parts = re.split(r"(?<=[.!?])\s+", protected)
    return [p.replace("<DOT>", ".").strip() for p in parts if p.strip()]


def words_of(sentence):
    return re.findall(r"[A-Za-z][A-Za-z\-']*", sentence)


def looks_like_participle(word):
    w = word.lower()
    return w.endswith(("ed", "en")) and len(w) > 4


def check_sentence(sentence, limit, terms):
    issues = []
    words = words_of(sentence)
    lower = [w.lower() for w in words]

    if len(words) > limit:
        issues.append(("LENGTH", f"{len(words)} words, limit is {limit}"))

    # "If the seal is damaged" describes a state, not a hidden actor. The
    # participle is working as an adjective there, which the standard allows.
    conditional = bool(lower) and lower[0] in {"if", "when", "unless", "while"}

    for i, w in enumerate(lower):
        stem = w.split("-")[-1]
        if w.endswith("ing") and stem not in ING_ALLOWED and w not in terms:
            issues.append(("ING", f"'{words[i]}': allowed only as a technical noun"))
        if w in SUBSTITUTIONS and w not in terms:
            issues.append(("WORD", f"'{words[i]}': use {SUBSTITUTIONS[w]}"))
        if w in HAVE_FORMS and i + 1 < len(lower) and looks_like_participle(lower[i + 1]):
            issues.append(("TENSE", f"'{words[i]} {words[i+1]}': compound tense, use a simple tense"))
        if w in BE_FORMS and i + 1 < len(lower):
            nxt = lower[i + 1]
            if nxt.endswith("ing") and nxt not in ING_ALLOWED:
                issues.append(("TENSE", f"'{words[i]} {words[i+1]}': continuous form"))
            elif looks_like_participle(nxt) and not conditional:
                issues.append(("PASSIVE", f"'{words[i]} {words[i+1]}': passive, use the imperative in procedures"))

    text_lower = sentence.lower()
    for phrase, fix in PHRASES.items():
        if phrase in text_lower:
            issues.append(("PHRASE", f"'{phrase}': use {fix}"))

    if ";" in sentence:
        issues.append(("PUNCT", "semicolon: write two sentences"))
    if re.search(r"\w/\w", sentence):
        issues.append(("PUNCT", "slash between words: write the word"))
    if re.search(r"\betc\b", text_lower):
        issues.append(("PUNCT", "'etc.': give the items"))
    if re.search(r"\b\w+'(s|t|re|ll|ve|d)\b", text_lower):
        issues.append(("PUNCT", "contraction: write the words in full"))

    cluster = []
    for w in words:
        if w.lower() in FUNCTION_WORDS or not w.isalpha():
            if len(cluster) > 3:
                issues.append(("CLUSTER", f"'{' '.join(cluster)}': {len(cluster)} words, cap is 3"))
            cluster = []
        else:
            cluster.append(w)
    if len(cluster) > 3:
        issues.append(("CLUSTER", f"'{' '.join(cluster)}': {len(cluster)} words, cap is 3"))

    if re.search(r"\band then\b", text_lower) or text_lower.count(" and ") > 1:
        issues.append(("STEPS", "possible second instruction: one instruction per sentence"))

    return issues


def main():
    parser = argparse.ArgumentParser(description="Heuristic ASD-STE100 checker.")
    parser.add_argument("file")
    parser.add_argument("--mode", choices=["procedure", "descriptive"], default="procedure")
    parser.add_argument("--terms", help="file of project technical names and verbs, one per line")
    args = parser.parse_args()

    limit = PROCEDURE_LIMIT if args.mode == "procedure" else DESCRIPTIVE_LIMIT

    terms = set()
    if args.terms:
        with open(args.terms, encoding="utf-8") as fh:
            for line in fh:
                for token in re.findall(r"[A-Za-z][A-Za-z\-']*", line):
                    terms.add(token.lower())

    with open(args.file, encoding="utf-8") as fh:
        text = fh.read()

    paragraphs = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    total = 0
    by_type = defaultdict(int)

    print(f"ASD-STE100 heuristic check: {args.file}: {args.mode} mode, {limit}-word limit\n")

    for pnum, para in enumerate(paragraphs, 1):
        sentences = split_sentences(para)
        if len(sentences) > PARAGRAPH_LIMIT:
            print(f"[PARAGRAPH] Paragraph {pnum}: {len(sentences)} sentences, limit is {PARAGRAPH_LIMIT}")
            by_type["PARAGRAPH"] += 1
            total += 1
        for snum, sentence in enumerate(sentences, 1):
            issues = check_sentence(sentence, limit, terms)
            if issues:
                print(f"\nParagraph {pnum}, sentence {snum}:")
                print(f"  {sentence}")
                for kind, detail in issues:
                    print(f"  [{kind}] {detail}")
                    by_type[kind] += 1
                    total += 1

    print("\n" + "-" * 60)
    if total == 0:
        print("No mechanical violations found.")
    else:
        print(f"{total} flag{'s' if total != 1 else ''}:")
        for kind, count in sorted(by_type.items(), key=lambda x: -x[1]):
            print(f"  {kind}: {count}")
    print("\nHeuristic only. This does not verify approved meaning or part of")
    print("speech, and a clean run is not certification. A human writer decides.")

    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
