#!/usr/bin/env python3
"""Check a research report against its evidence ledger.

  python ledger_check.py ledger.csv
  python ledger_check.py ledger.csv --report report.md
  python ledger_check.py ledger.csv --report report.md --max-age-days 180
  python ledger_check.py ledger.csv --report report.md --sources    (prints the source list for the report)

In the report, each finding looks like this:
  **F1.** One or two sentences. Confidence: High. [E1, E4]

What it checks
  Ledger   every row says who spoke, when, whether you opened it and where the claim started
  Report   every finding points to rows that exist, its confidence is one the evidence can carry,
           and its numbers are in the rows it cites

It checks the bookkeeping. It cannot tell whether you read a source correctly.

Exit code: 0 nothing to fix, 1 something to fix, 2 could not run.
Needs Python 3.9 or later and nothing else.
"""
import argparse
import csv
import datetime as dt
import io
import re
import sys
from pathlib import Path

COLUMNS = ["ID", "Question", "Claim", "Kind", "Source", "Publisher", "Class", "URL", "Published", "Accessed",
           "Opened", "Origin", "Decides", "Support", "Conflicts", "Status", "Notes"]
NEEDED = ["ID", "Claim", "Kind", "Source", "Class", "URL", "Published", "Opened", "Support"]
KIND = {"fact", "estimate", "forecast", "opinion"}
CLASS = {"primary", "independent", "interested", "unclear"}
OPENED = {"full", "part", "snippet", "no"}
LEVELS = {"open": 0, "low": 1, "moderate": 2, "high": 3}
FINDING = re.compile(r"^\s*(?:[-*]\s+)?\*\*(F\d+)\.?\*\*\.?\s*(.*)$")
CITED = re.compile(r"\[((?:E\d+)(?:\s*[,;]\s*E\d+)*)\]")
CONF = re.compile(r"Confidence:\s*\**\s*(High|Moderate|Low|Open)\b", re.I)
NUMBER = re.compile(r"(?<![\w.])\$?((?:\d{1,3}(?:,\d{3})+(?!\d)|\d+)(?:\.\d+)?)\s*(%|percent|thousand|million|billion|trillion|[kmb]n?\b)?", re.I)
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
MONTH = r"(" + "|".join(m[:3] + r"(?:" + m[3:] + r")?" for m in MONTHS) + r"|sept)\.?"
SCALE = {"thousand": 1e3, "k": 1e3, "million": 1e6, "m": 1e6, "mn": 1e6, "billion": 1e9, "b": 1e9, "bn": 1e9,
         "trillion": 1e12}
WORDS = {w: n for n, w in enumerate("two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(), 2)}
WORDS.update({w: 10 * n for n, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)})
SPELLED = re.compile(rf"\b({'|'.join(sorted(WORDS, key=len, reverse=True))})\b[ -](?:(?:full|straight|calendar|fiscal|consecutive|more)\s+)?"
                     r"(years?|months?|weeks?|days?|hours?|minutes?|percent|times|thousand|million|billion)\b", re.I)
HEDGE = re.compile(r"\b(expects?|expected|forecasts?|projects?|projected|estimates?|estimated|predicts?|could|may|might|"
                   r"says?|said|believes?|argues?|according to|likely|opinion)\b", re.I)


HIDDEN = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f\u200b-\u200f\u202a-\u202e\u2066-\u2069]")


def show(text="", **where):
    """Print with hidden marks spelled out. Text copied from a web page can carry codes that wipe a line off the screen."""
    print(HIDDEN.sub(lambda m: f"<{ord(m.group()):04x}>", str(text)), **where)


class Report:
    def __init__(self):
        self.items = []

    def fix(self, where, text):
        self.items.append(("FIX", where, text))

    def look(self, where, text):
        self.items.append(("LOOK", where, text))

    def count(self, level):
        return sum(1 for i in self.items if i[0] == level)


def read_text(path):
    raw = Path(path).read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace")


def parse_date(text):
    """A full date, a month and year, or a year. Returns the last day it could mean."""
    text = (text or "").strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%B %d, %Y", "%b %d, %Y", "%d %B %Y", "%d %b %Y"):
        try:
            return dt.datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    for fmt in ("%Y-%m", "%B %Y", "%b %Y"):
        try:
            d = dt.datetime.strptime(text, fmt).date()
            return (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)
        except ValueError:
            pass
    if re.fullmatch(r"(19|20)\d\d", text):
        return dt.date(int(text), 12, 31)
    m = re.fullmatch(r"covers?\s+(?:.*\D)?((?:19|20)\d\d)", text, re.I)  # a file with no date of its own that covers 2021 to 2025
    if m:
        return dt.date(int(m.group(1)), 12, 31)
    return None


def load_ledger(path):
    text = read_text(path)
    first = text.splitlines()[0] if text.strip() else ""
    delim = max(",;\t", key=first.count)
    rows = list(csv.reader(io.StringIO(text), delimiter=delim))
    if not rows:
        raise ValueError(f"{path} is empty")
    known = {c.lower(): c for c in COLUMNS}
    head = [known.get(h.strip().lower(), h.strip()) for h in rows[0]]
    missing = [c for c in NEEDED if c not in head]
    if missing:
        raise ValueError(f"{path} is missing these columns: {', '.join(missing)}")
    out = []
    for n, r in enumerate(rows[1:], 2):
        if not any(c.strip() for c in r):
            continue
        row = {c: "" for c in COLUMNS}
        row.update({h: (r[i].strip() if i < len(r) else "") for i, h in enumerate(head)})
        row["_line"] = n
        row["ID"] = row["ID"].upper()
        out.append(row)
    return out


def origin(row):
    return re.sub(r"\W+", " ", (row["Origin"] or f"{row['Publisher']} {row['Source']}").lower()).strip()


def decides(row):
    return row["Decides"].strip().lower() in ("yes", "y", "true", "1")


def dropped(row):
    """True for a row that was replaced by a better one or left out on purpose."""
    return bool(re.match(r"\s*(?:replaced|left out|dropped|withdrawn)\b", row["Status"], re.I))


def resolved(row):
    return bool(re.search(r"\bresolved:\s*\S+", row["Notes"], re.I))


def id_list(text):
    return [i.upper() for i in re.findall(r"\bE\d+\b", text or "", re.I)]


def check_ledger(rows, rep, today):
    seen = {}
    for r in rows:
        where = r["ID"] or f"Line {r['_line']}"
        if not re.fullmatch(r"E\d+", r["ID"]):
            rep.fix(where, "ID should be E and a number, such as E7")
        elif r["ID"] in seen:
            rep.fix(where, f"is used twice, on lines {seen[r['ID']]} and {r['_line']}")
        seen.setdefault(r["ID"], r["_line"])
        for col, allowed in (("Kind", KIND), ("Class", CLASS), ("Opened", OPENED)):
            if r[col].strip().lower() not in allowed:
                rep.fix(where, f'{col} is "{r[col] or "blank"}". Use one of: '
                               + ", ".join(sorted(a.capitalize() for a in allowed)))
        for col in ("Claim", "Source", "Support"):
            if not r[col]:
                rep.fix(where, f"{col} is blank" + (". Say where in the source it is, or give a few of its words"
                                                    if col == "Support" else ""))
        if decides(r) and (r["Class"].lower() in ("interested", "unclear") or r["Kind"].lower() in ("forecast", "opinion")):
            rep.fix(where, f"is marked as deciding the question, but {'a ' + r['Kind'].lower() if r['Kind'].lower() in ('forecast', 'opinion') else 'an ' + r['Class'].lower() + ' source'} "
                           "cannot settle anything alone. Clear the Decides column")
        if r["Status"] and not dropped(r) and r["Status"].strip().lower() not in ("used", "active"):
            rep.fix(where, f'Status is "{r["Status"]}". Leave it blank, or write Replaced by E9 or Left out')
        elif dropped(r) and not (id_list(r["Status"]) or r["Notes"]):
            rep.fix(where, "was dropped with no reason. Say why in Notes")
        if not re.match(r"(https?://\S+|file:\s*\S+)", r["URL"], re.I):
            rep.fix(where, "has no link. For a file the user gave you, write file: and its name")
        pub, acc = parse_date(r["Published"]), parse_date(r["Accessed"])
        if not pub:
            if re.match(r"(n\.?d\.?|no date|undated)$", r["Published"], re.I):
                rep.look(where, "is undated, so it cannot show what is true now")
            else:
                rep.fix(where, f'Published is "{r["Published"] or "blank"}". Use a date, a month and year, a year or n.d.')
        elif pub > today and not (re.fullmatch(r"\d{4}", r["Published"].strip()) and pub.year == today.year) \
                and not (pub.year == today.year and pub.month == today.month):
            rep.fix(where, f"was published {r['Published']}, which has not happened yet")
        if r["Accessed"] and not acc:
            rep.fix(where, f'Accessed is "{r["Accessed"]}", which is not a date')
        elif acc and acc > today:
            rep.fix(where, f"was opened {r['Accessed']}, which has not happened yet")
        quote = re.findall(r"[\"“]([^\"”]+)[\"”]", r["Support"])
        if any(len(q.split()) > 25 for q in quote):
            rep.look(where, "quotes more than 25 words. Keep the few words that matter")
    ids = set(seen)
    for r in rows:
        for c in id_list(r["Status"]):
            if c not in ids:
                rep.fix(r["ID"], f"says it was replaced by {c}, which is not in the ledger")
        for c in id_list(r["Conflicts"]):
            if c not in ids:
                rep.fix(r["ID"], f"says it conflicts with {c}, which is not in the ledger")
            elif c == r["ID"]:
                rep.fix(r["ID"], "says it conflicts with itself")
    by_url = {}
    for r in rows:
        if r["URL"].lower().startswith("http"):
            by_url.setdefault(r["URL"].split("#")[0].rstrip("/").lower(), []).append(r)
    for same in by_url.values():
        if len({origin(r) for r in same}) > 1:
            rep.look(", ".join(r["ID"] for r in same), "are the same page with different origins. "
                                                       "Count the page twice only if it reports two separate sources")


def numbers(text):
    """Every number, except one marked right after it as (calculated)."""
    found = []
    for m in NUMBER.finditer(text):
        if re.match(r"[^.;]{0,30}\((?:calculated|our math)", text[m.end():], re.I) and not NUMBER.search(text[m.end():m.end() + text[m.end():].find("(")]):
            continue
        raw, unit = m.group(1).replace(",", ""), (m.group(2) or "").lower()
        try:
            value = float(raw)
        except ValueError:
            continue
        found.append((m.group(0).strip(), value * SCALE.get(unit, 1), value))
    return found


def spelled(text):
    """Numbers written as words in front of a unit: nine years, forty percent."""
    return [(m.group(0), float(WORDS[m.group(1).lower()])) for m in SPELLED.finditer(text)]


def in_row(r):
    """The numbers a ledger row holds, leaving out page and table numbers."""
    where = re.sub(r"\b(?:pages?|pp?\.|tables?|figures?|paragraphs?|para\.?|sections?|slides?|lines?|rows?|chapters?)\s*[\d.]+(?:\s*(?:-|to|and)\s*\d+)?", " ", r["Support"], flags=re.I)
    return numbers(r["Claim"] + " " + where + " " + r["Published"])


def backed(number, have):
    """12 billion is not backed by a plain 12. A little rounding is fine, except in a year."""
    shown, scaled, plain = number
    if re.fullmatch(r"(?:19|20)\d\d", shown):
        return any(b == plain for _, _, b in have)
    return any(abs(scaled - a) <= abs(a) * 0.005 or (scaled == plain and plain == b) for _, a, b in have)


def dates_in(text):
    """Full dates as (year, month, day), and month with year as (year, month, 0), however they are written."""
    found = {}
    for m in re.finditer(r"\b((?:19|20)\d\d)-(\d\d)(?:-(\d\d))?\b", text):
        found[(int(m.group(1)), int(m.group(2)), int(m.group(3) or 0))] = m.group(0)
    for pattern, order in ((rf"\b{MONTH}\s+(\d{{1,2}})(?:st|nd|rd|th)?,?\s+((?:19|20)\d\d)\b", (3, 1, 2)),
                           (rf"\b(\d{{1,2}})\s+{MONTH}\s+((?:19|20)\d\d)\b", (3, 2, 1)), (rf"\b{MONTH}\s+((?:19|20)\d\d)\b", (2, 1, 0))):
        for m in re.finditer(pattern, text, re.I):
            month = next(i for i, name in enumerate(MONTHS, 1) if name.startswith(m.group(order[1])[:3].lower()))
            found[(int(m.group(order[0])), month, int(m.group(order[2])) if order[2] else 0)] = m.group(0)
    return found


def parse_report(text):
    findings, current = [], None
    for n, line in enumerate(text.splitlines(), 1):
        m = FINDING.match(line)
        if m:
            current = {"id": m.group(1), "text": m.group(2), "line": n, "lines": 1}
            findings.append(current)
        elif current and line.strip() and not line.lstrip().startswith(("#", "|")):
            current["text"] += " " + line.strip()
            current["lines"] = n - current["line"] + 1
        else:
            current = None
    return findings


def loose_numbers(text, findings, rows):
    """Money, percentages and big numbers in the summary that no finding and no ledger row has."""
    have = [x for f in findings for x in numbers(f["text"])] + [x for r in rows if not dropped(r) for x in in_row(r)]
    gone = [(x, r["ID"]) for r in rows if dropped(r) for x in in_row(r)]
    taken = {n for f in findings for n in range(f["line"], f["line"] + f["lines"])}
    out, section, table, ours = [], "", False, set()
    for n, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("#"):
            section = line.lower()
        if line.lstrip().startswith("|"):
            cells = line.strip().strip("|").split("|")
            if not table:  # a column headed (calculated) covers every number under it
                ours = {i for i, c in enumerate(cells) if re.search(r"\((?:calculated|our math)", c, re.I)}
            table, line = True, " | ".join(c for i, c in enumerate(cells) if i not in ours)
        else:
            table = False
        if n in taken or "://" in line or re.search(r"source|reference", section):
            continue
        for x in numbers(line):
            if re.search(r"[$%,]|percent|illion|thousand", x[0]) and not backed(x, have):
                out.append((n, x[0], next((e for g, e in gone if backed(x, [g])), "")))
    return out


def ceiling(cited):
    """The highest confidence this evidence can carry, and the reason it stops there."""
    read = [r for r in cited if r["Opened"].lower() in ("full", "part")]
    if not read:
        return "low", "nothing behind it was opened, only search results"
    if any(decides(r) and r["Class"].lower() in ("primary", "independent") and r["Kind"].lower() in ("fact", "estimate") for r in read):
        return "high", ""
    if all(r["Class"].lower() == "interested" for r in read):
        return "low", "everyone behind it gains if you believe it"
    if all(r["Class"].lower() == "unclear" for r in read):
        return "low", "nobody can tell where it came from"
    if all(r["Kind"].lower() in ("forecast", "opinion") for r in read):
        return "moderate", "it rests on forecasts or opinions"
    fair = {origin(r) for r in read if r["Class"].lower() in ("primary", "independent")}
    every = {origin(r) for r in read if r["Class"].lower() != "unclear"}
    if len(every) < 2:
        return "moderate", "it all traces back to one origin"
    if not fair:
        return "moderate", "no source without a stake backs it"
    return "high", ""


def check_report(text, rows, rep, today, max_age):
    by_id = {r["ID"]: r for r in rows}
    findings = parse_report(text)
    if not findings:
        rep.fix("Report", "has no findings the script can read. Write them as **F1.** Text. Confidence: High. [E1, E4]")
        return [], []
    for n, shown, old in loose_numbers(text, findings, rows):
        rep.fix(f"Line {n}", f"says {shown}, and the only row with it is {old}, which you dropped. Take it out, or say plainly that it was wrong" if old else
                f"says {shown}, and no finding backs it. Fix it, make it a finding or write (calculated)")
    seen, used = set(), []
    for c in CITED.findall(text):
        for e in id_list(c):
            if e not in used:
                used.append(e)
            if e not in by_id:
                rep.fix("Report", f"cites {e}, which is not in the ledger")
    for f in findings:
        where = f["id"]
        if where in seen:
            rep.fix(where, "is used for two findings")
        seen.add(where)
        ids = [e for c in CITED.findall(f["text"]) for e in id_list(c)]
        cited = [by_id[e] for e in ids if e in by_id]
        conf = CONF.search(f["text"])
        if not conf:
            rep.fix(where, "does not say how sure you are. Add Confidence: High, Moderate, Low or Open")
        level = conf.group(1).lower() if conf else None
        if not cited:
            if level != "open":
                rep.fix(where, "cites no evidence. Point to ledger rows, or mark it Confidence: Open")
            continue
        for r in cited:
            if r["Opened"].lower() == "no":
                rep.fix(where, f"uses {r['ID']}, which was never opened. That is a lead, not evidence")
            if dropped(r):
                rep.fix(where, f"uses {r['ID']}, which the ledger marks {r['Status'].strip().lower()}")
        top, reason = ceiling(cited)
        clash = sorted({c for r in cited for c in id_list(r["Conflicts"]) if c in by_id and not resolved(r)})
        for c in clash:
            if c not in ids:
                rep.fix(where, f"leaves out {c}, which disagrees with what it cites. Mention it or say why it is wrong")
        if clash and LEVELS[top] > LEVELS["moderate"]:
            top, reason = "moderate", "the sources disagree and nobody has settled it"
        if level and LEVELS[level] > LEVELS[top]:
            rep.fix(where, f"says {level.capitalize()}, but the evidence only carries {top.capitalize()}: {reason}")
        rest = [r for r in cited if not decides(r) and r["Opened"].lower() in ("full", "part")]
        if level == "high" and rest and len(rest) < len(cited) and LEVELS[ceiling(rest)[0]] < LEVELS["high"]:
            rep.look(where, f"is High because one source settles part of it. {', '.join(r['ID'] for r in rest)} would carry only {ceiling(rest)[0].capitalize()} "
                            "without it. If the finding leans on that too, make it two findings")
        prose = CONF.sub("", CITED.sub("", f["text"]))
        if all(r["Kind"].lower() in ("forecast", "opinion", "estimate") for r in cited) and not HEDGE.search(prose):
            rep.look(where, "states a forecast, estimate or opinion as plain fact. Say who thinks so")
        have = [x for r in cited for x in in_row(r)]
        unread = [r for r in cited if r["Opened"].lower() == "snippet"]
        read = [x for r in cited if r not in unread for x in in_row(r)]
        split = unread and level in ("high", "moderate") and len(unread) < len(cited)
        only = sorted({x[0] for x in numbers(prose) if split and backed(x, have) and not backed(x, read)})
        if only:
            rep.fix(where, f"says {level.capitalize()}, but {', '.join(only[:4])} was only seen in a search result ({', '.join(r['ID'] for r in unread)}). "
                           "Open the page, or give that part its own finding at Low")
        elif split:
            rep.look(where, f"leans on {', '.join(r['ID'] for r in unread)}, seen only in a search result. If any part of this rests on that alone, give it its own finding at Low")
        row_dates = {}
        for r in cited:
            row_dates.update(dates_in(" ".join((r["Claim"], r["Support"], r["Published"], r["Notes"]))))
        said = dates_in(prose)
        for d, shown in said.items():
            near = {k for k in row_dates if k[:2] == d[:2]}
            if d not in row_dates and (d[2] or not near) and not (d[2] == 0 and any(k[:2] == d[:2] and k[2] for k in said)):
                rep.fix(where, f"says {shown}, and none of the rows it cites has that date")
        for x in numbers(prose):
            shown = x[0]
            if backed(x, have):
                continue
            if re.fullmatch(r"(19|20)\d\d", shown):
                rep.look(where, f"mentions {shown}, and none of the rows it cites does")
            else:
                rep.fix(where, f"says {shown}, and that number is not in the rows it cites. "
                                   "Fix it, cite the row that has it or write (calculated)")
        in_words = {v for r in cited for _, v in spelled(r["Claim"] + " " + r["Support"])} | {b for _, _, b in have}
        for shown, value in spelled(prose):
            if value not in in_words and not re.search(re.escape(shown) + r"[^.;]{0,30}\((?:calculated|our math)", prose, re.I):
                rep.look(where, f"says {shown}, and none of the rows it cites does")
        dates = [d for d in (parse_date(r["Published"]) for r in cited) if d]
        if dates and max_age and (today - max(dates)).days > max_age:
            rep.look(where, f"rests on nothing newer than {max(dates)}. Look for something later")
    return findings, used


def source_list(rows, used):
    lines, seen = [], set()
    for e in used:
        r = next((x for x in rows if x["ID"] == e), None)
        if not r:
            continue
        key = (r["URL"], r["Source"])
        ids = [x["ID"] for x in rows if (x["URL"], x["Source"]) == key and x["ID"] in used]
        if key in seen:
            continue
        seen.add(key)
        who = f"{r['Publisher']}, " if r["Publisher"] else ""
        lines.append(f"- [{', '.join(ids)}] {who}{r['Source']}, {(r['Published'] or 'n.d.').rstrip('.')}. {r['URL']} "
                     f"({r['Class'].lower()}, read {r['Opened'].lower()})")
    return lines


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check a research report against its evidence ledger.")
    ap.add_argument("ledger")
    ap.add_argument("--report", help="the report, as Markdown or plain text")
    ap.add_argument("--max-age-days", type=int, default=365, help="flag findings with nothing newer (default 365, 0 for off)")
    ap.add_argument("--sources", action="store_true", help="print the source list and stop")
    ap.add_argument("--today", help="use this date instead of today (YYYY-MM-DD)")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    today = parse_date(a.today) if a.today else dt.date.today()
    if not today:
        show("--today needs a date such as 2026-12-29", file=sys.stderr)
        return 2
    rep = Report()
    try:
        rows = load_ledger(a.ledger)
        text = read_text(a.report) if a.report else ""
    except (OSError, ValueError, csv.Error) as e:
        show(f"Could not run: {e}", file=sys.stderr)
        return 2
    if not rows:
        show("Could not run: the ledger has no rows", file=sys.stderr)
        return 2
    check_ledger(rows, rep, today)
    findings, used = check_report(text, rows, rep, today, a.max_age_days) if a.report else ([], [])
    if a.sources:
        show("\n".join(source_list(rows, used or [r["ID"] for r in rows if not dropped(r)])))
        return 0
    if a.report and findings:
        spare = [r["ID"] for r in rows if r["ID"] not in used and not dropped(r)]
        if spare:
            rep.look("Ledger", f"{len(spare)} rows are not used in the report: {', '.join(spare[:15])}"
                               + (" and more" if len(spare) > 15 else "") + ". Check that none of them disagrees with it")
    read = sum(1 for r in rows if r["Opened"].lower() in ("full", "part"))
    show(f"Ledger: {len(rows)} rows, {read} opened, {len({origin(r) for r in rows})} separate origins")
    if findings:
        levels = {}
        for f in findings:
            m = CONF.search(f["text"])
            key = m.group(1).capitalize() if m else "none given"
            levels[key] = levels.get(key, 0) + 1
        show(f"Report: {len(findings)} findings. Confidence: " + ", ".join(f"{k} {v}" for k, v in levels.items()))
    for level, title in (("FIX", "\nFix these"), ("LOOK", "\nWorth a look")):
        picked = [i for i in rep.items if i[0] == level]
        if picked:
            show(title)
            for _, where, what in picked:
                show(f"  {where}: {what}")
    if not rep.count("FIX"):
        show("\nNothing to fix." + (" Read the ones worth a look and decide." if rep.items else ""))
    return 1 if rep.count("FIX") else 0


if __name__ == "__main__":
    sys.exit(main())
