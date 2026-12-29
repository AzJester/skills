#!/usr/bin/env python3
"""Check a findings register before it goes from one gate to the next.

    python register_check.py register.csv --gate PDR
    python register_check.py register.csv --gate CDR --previous register-pdr.csv
    python register_check.py register.csv --gate PDR --closeout --decision "pass with actions"

What it catches:
  - an item that was in the last register and is missing from this one
  - a severity or closure criterion that was changed with no reason given
  - an item closed with no evidence, or closed by its own owner
  - an item that is overdue, has no owner, or keeps being deferred
  - a decision that is better than the open items support

Use --closeout once the team has answered the findings. Without it, new items
that still need an owner and a date are listed as warnings, not problems.

Exit code: 0 no problems, 1 problems found, 2 the file could not be used.
Python 3.8 or later. No other packages needed.
"""

import argparse
import csv
import io
import re
import sys
from datetime import date, datetime

COLUMNS = [
    "ID", "Gate", "Date", "Specialist", "Severity", "Item", "Where", "Closure criterion",
    "Disposition", "Owner", "Due", "Revisit gate", "Status", "Evidence", "Signed by", "Notes",
]
REQUIRED = ["ID", "Gate", "Severity", "Item", "Closure criterion", "Status"]
ALIASES = {
    "finding": "Item", "closes when": "Closure criterion", "raised": "Date",
    "closure evidence": "Evidence", "closed by": "Signed by", "accepted by": "Signed by",
    "approved by": "Signed by", "revisit": "Revisit gate", "reason": "Notes",
}

SEVERITY = {"editorial": 0, "minor": 1, "major": 2}
DISPOSITION = {
    "": "", "accept": "accept", "accepted": "accept", "defer": "defer", "deferred": "defer",
    "accept-defer": "defer", "reject": "reject", "rejected": "reject",
}
GATE_ORDER = {"SRR": 10, "SFR": 15, "PDR": 20, "CDR": 30, "TRR": 40, "PRR": 50, "SUS": 60, "DRIFT": 60}
LAST = max(GATE_ORDER.values())
GATE_WORDS = [
    ("DRIFT", ("drift", "retrain")), ("SUS", ("sus",)),
    ("PRR", ("prr", "svr", "fca", "pca", "production", "release")),
    ("TRR", ("trr", "test")), ("CDR", ("cdr", "critical")), ("PDR", ("pdr", "prelim")),
    ("SFR", ("sfr", "functional")), ("SRR", ("srr", "requirement")),
]
VAGUE = {
    "addressed", "fixed", "done", "closed", "resolved", "complete", "completed", "updated", "ok",
    "yes", "tbd", "n/a", "na", "none", "see notes", "verified", "in work", "will do", "ongoing",
}
DECISION_RANK = {"not ready to review": 0, "fail": 0, "conditional": 1, "pass with actions": 2, "pass": 3}
DATE_FORMATS = (
    "%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%d-%b-%Y", "%d-%b-%y", "%d %b %Y", "%d %B %Y",
    "%b %d, %Y", "%B %d, %Y", "%Y/%m/%d",
)


class Unusable(Exception):
    """The file cannot be read as a register."""


def squash(text):
    return re.sub(r"\s+", " ", (text or "").strip())


def key(text):
    return squash(text).lower().rstrip(".")


def is_vague(text):
    return key(text) in VAGUE


def gate_code(text):
    low = key(text)
    for code, words in GATE_WORDS:
        if any(low.startswith(w) or (len(w) > 4 and w in low) for w in words):
            return code
    return None


def parse_date(text):
    text = squash(text)
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    return None


def read_text(path):
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as err:
        raise Unusable("cannot open %s: %s" % (path, err.strerror or err))
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16")
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            pass
    return raw.decode("latin-1")


def load(path):
    text = read_text(path)
    lines = text.splitlines()
    if not lines or not lines[0].strip():
        raise Unusable("%s is empty" % path)
    delimiter = max(",;\t", key=lines[0].count)
    known = {c.lower(): c for c in COLUMNS}
    known.update(ALIASES)
    table = csv.reader(io.StringIO(text, newline=""), delimiter=delimiter)
    header = [known.get(key(h).replace("_", " "), squash(h)) for h in next(table)]
    missing = [c for c in REQUIRED if c not in header]
    if missing:
        raise Unusable("%s is missing these columns: %s" % (path, ", ".join(missing)))
    rows = []
    for number, cells in enumerate(table, start=2):
        if not any(c.strip() for c in cells):
            continue
        row = {c: "" for c in COLUMNS}
        row.update({h: squash(c) for h, c in zip(header, cells)})
        row["_line"] = number
        rows.append(row)
    return rows


def deferrals(row):
    """'CDR > TRR' means deferred to CDR, then deferred again to TRR."""
    return [part.strip() for part in row["Revisit gate"].split(">") if part.strip()]


def revisit_target(row):
    hops = deferrals(row)
    return gate_code(hops[-1]) if hops else None


def is_later(target, gate):
    """Sustainment and drift reviews repeat, so either one can point to its next round."""
    if target is None:
        return False
    there, here = GATE_ORDER[target], GATE_ORDER[gate]
    return there > here or there == here == LAST


def label(row):
    return row["ID"] or "line %d" % row["_line"]


def signed_by_other(row):
    return bool(row["Signed by"]) and key(row["Signed by"]) != key(row["Owner"])


def check(rows, gate, previous=None, today=None, closeout=False):
    today = today or date.today()
    problems, warnings = [], []
    now = GATE_ORDER[gate]
    before = {key(r["ID"]): r for r in (previous or []) if r["ID"]}
    seen = {}

    def problem(row, text):
        problems.append((label(row), text))

    def warn(row, text):
        warnings.append((label(row), text))

    for row in rows:
        rid = key(row["ID"])
        if not rid:
            problem(row, "has no ID.")
        elif rid in seen:
            problem(row, "uses an ID that is already taken on line %d." % seen[rid])
        else:
            seen[rid] = row["_line"]

        severity = key(row["Severity"])
        status = key(row["Status"])
        disposition = DISPOSITION.get(key(row["Disposition"]))
        raised = gate_code(row["Gate"])
        old = before.get(rid)
        carried = old is not None or (raised is not None and GATE_ORDER[raised] < now)

        if severity not in SEVERITY:
            problem(row, "severity is '%s'. Use Major, Minor, or Editorial." % row["Severity"])
        if status not in ("open", "closed"):
            problem(row, "status is '%s'. Use Open or Closed." % row["Status"])
        if disposition is None:
            problem(row, "disposition is '%s'. Use Accept, Defer, or Reject." % row["Disposition"])
        if raised is None:
            problem(row, "gate '%s' is not one this check knows." % row["Gate"])
        elif GATE_ORDER[raised] > now:
            problem(row, "was raised at %s, which comes after %s. Check --gate." % (raised, gate))
        if not row["Item"]:
            problem(row, "says nothing about what is wrong.")
        if severity != "editorial":
            if not row["Closure criterion"] or is_vague(row["Closure criterion"]):
                problem(row, "needs a closure criterion someone else could check.")
            if not row["Where"]:
                problem(row, "does not say where in the package the evidence is.")

        if status == "closed":
            if not row["Signed by"]:
                problem(row, "is closed, but nobody signed for it.")
            elif not signed_by_other(row):
                problem(row, "was closed by its own owner. Someone else has to confirm it.")
            if disposition == "reject":
                if not row["Notes"] or is_vague(row["Notes"]):
                    problem(row, "was rejected with no reason in Notes.")
            elif not row["Evidence"] or is_vague(row["Evidence"]):
                problem(row, "is closed without evidence. Point to the thing that shows it.")

        if status == "open" and severity != "editorial":
            gaps = [n for n in ("Disposition", "Owner", "Due") if not row[n]]
            if gaps:
                text = "still needs: %s." % ", ".join(g.lower() for g in gaps)
                if carried or closeout:
                    problem(row, text)
                else:
                    warn(row, text)
            if disposition == "reject":
                problem(row, "is rejected but still open. Sign it off with a reason, or accept it.")
            if row["Due"]:
                due = parse_date(row["Due"])
                if due is None:
                    problem(row, "due date '%s' is not a date." % row["Due"])
                elif due < today:
                    problem(row, "is overdue. It was due %s." % due.isoformat())
            if disposition == "defer":
                hops, target = deferrals(row), revisit_target(row)
                if target is None:
                    problem(row, "is deferred, but not to a named gate.")
                elif not is_later(target, gate):
                    problem(row, "was deferred to %s and is still open at %s." % (target, gate))
                if len(hops) >= 3:
                    problem(row, "has been deferred %d times. Decide it: fix it, accept the risk by "
                                 "name, or reject it with a reason." % len(hops))
                elif len(hops) == 2:
                    warn(row, "has been deferred twice.")
                if severity == "major" and not signed_by_other(row):
                    problem(row, "is a deferred Major with no signature from the gate owner.")

        if old is not None:
            explained = bool(row["Notes"]) and key(row["Notes"]) != key(old["Notes"])
            was = key(old["Severity"])
            if SEVERITY.get(severity, 9) < SEVERITY.get(was, -1) and not explained:
                problem(row, "dropped from %s to %s with no reason in Notes."
                        % (old["Severity"], row["Severity"]))
            if key(old["Closure criterion"]) != key(row["Closure criterion"]) and not explained:
                problem(row, "had its closure criterion changed with no reason in Notes.")
            old_due, new_due = parse_date(old["Due"]), parse_date(row["Due"])
            if status == "open" and old_due and new_due and new_due > old_due and not explained:
                warn(row, "slipped from %s to %s with no reason in Notes."
                     % (old_due.isoformat(), new_due.isoformat()))

    dropped = [r for k, r in before.items() if k not in seen]
    for row in dropped:
        problems.insert(0, (row["ID"], "is gone. It was %s after the last gate (%s: %s)."
                            % (key(row["Status"]) or "listed", row["Severity"], row["Item"])))
    return problems, warnings, dropped


def holding_majors(rows, gate):
    """Open Majors that nobody with authority has deferred to a later gate."""
    held = []
    for row in rows:
        if key(row["Status"]) != "open" or key(row["Severity"]) != "major":
            continue
        deferred = DISPOSITION.get(key(row["Disposition"])) == "defer"
        if not (deferred and is_later(revisit_target(row), gate) and signed_by_other(row)):
            held.append(row)
    return held


def ceiling(rows, gate, dropped=()):
    held = holding_majors(rows, gate)
    lost = [r for r in dropped if key(r["Status"]) == "open" and key(r["Severity"]) == "major"]
    if held or lost:
        return "conditional", held + lost
    still_open = [r for r in rows if key(r["Status"]) == "open" and key(r["Severity"]) != "editorial"]
    still_open += [r for r in dropped if key(r["Status"]) == "open" and key(r["Severity"]) != "editorial"]
    return ("pass with actions", still_open) if still_open else ("pass", [])


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check a findings register before a gate.")
    parser.add_argument("register")
    parser.add_argument("--gate", required=True, help="gate being held now, such as PDR or sustainment")
    parser.add_argument("--previous", help="register from the last gate")
    parser.add_argument("--decision", help="decision being recommended, such as 'conditional'")
    parser.add_argument("--closeout", action="store_true", help="use once the team has answered, so new items need owners too")
    parser.add_argument("--today", help="date to judge overdue items against (YYYY-MM-DD)")
    args = parser.parse_args(argv)

    try:
        gate = gate_code(args.gate)
        if gate is None:
            raise Unusable("gate '%s' is not one this check knows" % args.gate)
        decision = key(args.decision) if args.decision else None
        if decision is not None and decision not in DECISION_RANK:
            raise Unusable("decision '%s' is not one of: %s" % (args.decision, ", ".join(DECISION_RANK)))
        today = parse_date(args.today) if args.today else date.today()
        if today is None:
            raise Unusable("--today '%s' is not a date" % args.today)
        rows = load(args.register)
        previous = load(args.previous) if args.previous else None
    except Unusable as err:
        print("Cannot check: %s." % err, file=sys.stderr)
        return 2

    problems, warnings, dropped = check(rows, gate, previous, today, args.closeout)
    best, because = ceiling(rows, gate, dropped)

    open_rows = [r for r in rows if key(r["Status"]) == "open"]
    counts = ", ".join("%d %s" % (sum(key(r["Severity"]) == s for r in open_rows), s.capitalize())
                       for s in ("major", "minor", "editorial"))
    print("Gate %s. %d items, %d open (%s)." % (gate, len(rows), len(open_rows), counts))
    if previous is not None:
        was_open = [r for r in previous if key(r["Status"]) == "open"]
        now_open = {key(r["ID"]) for r in open_rows}
        gone = {key(r["ID"]) for r in dropped}
        print("Carried in open: %d. Closed since: %d. Still open: %d. Missing: %d." % (
            len(was_open),
            sum(key(r["ID"]) not in now_open and key(r["ID"]) not in gone for r in was_open),
            sum(key(r["ID"]) in now_open for r in was_open),
            sum(key(r["ID"]) in gone for r in was_open)))
    else:
        print("No earlier register was given, so nothing was checked for dropped items.")

    if decision is not None and DECISION_RANK[decision] > DECISION_RANK[best]:
        problems.append(("Decision", "'%s' is better than the open items support." % decision))

    for title, found in (("PROBLEMS", problems), ("WARNINGS", warnings)):
        if found:
            print("\n%s (%d)" % (title, len(found)))
            for who, text in found:
                print("  %s %s" % (who, text) if who != "Decision" else "  Decision: %s" % text)

    reason = " Held by: %s." % ", ".join(label(r) for r in because) if because else ""
    print("\nBest decision these items support: %s.%s" % (best.capitalize(), reason))
    if not problems:
        print("No problems found.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
