#!/usr/bin/env python3
"""Check that an AI policy and its training deck hold together.

  python trace_check.py policy.md
  python trace_check.py policy.md --deck deck.json
  python trace_check.py policy.md --deck deck.json --pptx training.pptx
  python trace_check.py policy.md --deck deck.json --previous policy-old.md

What it checks
  Policy   every clause has an ID, an audience and a source that exists
  Deck     every slide and quiz question cites a clause that exists,
           every clause for Everyone is taught, every slide has speaker notes
  Change   which slides to fix when clauses or their source rules change

It checks the bookkeeping. It cannot tell whether a rule was read correctly.

Exit code: 0 nothing to fix, 1 something to fix, 2 could not run.
Needs Python 3.9 or later and nothing else.
"""
import argparse
import datetime as dt
import json
import re
import sys
import zipfile
from pathlib import Path

CLAUSE = re.compile(r"^\s*(?:[-*]\s+)?\*\*(\d+(?:\.\d+)+)\.?\*\*\s*(.*)$")
SOURCE_TAG = re.compile(r"\[Source:\s*([^\]]*)\]", re.I)
NO_SLIDE = re.compile(r"\[No slide:\s*([^\]]*)\]", re.I)
AUDIENCE = re.compile(r"^([A-Z][A-Za-z ,/&-]{1,60}?)\.\s+")
NOT_A_GROUP = re.compile(r"^(?:you|we|they|it|if|when|do|don't|never|always|read|write|use|check|ask|keep|put|tell|stop|report|treat|label|turn|make|take|get|"
                         r"give|send|share|sign|store|review|test|train|follow|avoid|no|nothing|only)\b", re.I)
PLACEHOLDER = re.compile(r"\[(?!Source:|No slide:)([^\]\n]{1,160})\](?!\()", re.I)
COMPANY = "company choice"
STATUSES = ("in force", "not yet in force", "draft", "proposed", "suspended", "on hold", "voluntary", "ended")
HARD = re.compile(r"\b(must|never|only|do not|don't|always|required|may not|cannot)\b", re.I)
VAGUE = re.compile(r"\b(as appropriate|where appropriate|as needed|where possible|reasonable care|best practices|"
                   r"due diligence|responsibly|exercise caution|use good judgment)\b", re.I)
STIFF = re.compile(r"\b(utili[sz]e|leverage|pursuant|heretofore|shall|aforementioned|facilitate|paradigm|holistic|"
                   r"stakeholders?|commence|endeavou?r|in accordance with|notwithstanding)\b", re.I)
RETIRED = re.compile(r"^retired\b", re.I)
LIMITS = {"title": 80, "point": 150, "situation": 330, "answer_text": 90, "why": 260, "do_instead": 230,
          "question": 200, "option": 110, "cell": 120}
WORDS_PER_MINUTE = 130
REVEAL_WORDS = 35       # what build_deck.py adds to the notes on each answer slide
THINKING_MINUTES = 0.25  # a show of hands for each question


HIDDEN = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f\u200b-\u200f\u202a-\u202e\u2066-\u2069]")


def show(text="", **where):
    """Print with hidden marks spelled out. Text pasted from somewhere else can carry codes that wipe a line off the screen."""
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
    for enc in ("utf-8-sig", "utf-16", "cp1252"):
        if enc == "utf-16" and raw[:2] not in (b"\xff\xfe", b"\xfe\xff"):
            continue
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def parse_date(text):
    text = (text or "").strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%B %d, %Y", "%b %d, %Y", "%d %B %Y"):
        try:
            return dt.datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    return None


def split_row(line):
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def norm(text):
    return re.sub(r"\s+", " ", SOURCE_TAG.sub("", NO_SLIDE.sub("", text))).strip().lower()


def id_key(cid):
    return [int(p) for p in cid.split(".")]


def parse_policy(path):
    """Return clauses, sources, version and the problems found while reading."""
    lines = read_text(path).splitlines()
    clauses, order, dupes = {}, [], []
    sources, header = {}, None
    version, current, in_code = "", None, False
    for number, line in enumerate(lines, 1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = re.match(r"^\W*version\W+\s*([0-9][\w.]*)", line, re.I)
        if m and not version:
            version = m.group(1).rstrip(".")
        if line.lstrip().startswith("|"):
            current = None
            cells = split_row(line)
            low = [c.lower() for c in cells]
            if "id" in low and "status" in low:
                header = low
                continue
            if header and not all(re.fullmatch(r":?-{2,}:?", c or "--") for c in cells):
                row = dict(zip(header, cells))
                sid = row.get("id", "").strip("*` ")
                if sid:
                    sources[sid.lower()] = {
                        "id": sid, "status": row.get("status", ""), "line": number,
                        "link": row.get("link", row.get("source", "")), "checked": row.get("checked", ""),
                        "rule": row.get("rule", ""),
                    }
            continue
        if line.strip():
            header = header if line.lstrip().startswith("|") else None
        m = CLAUSE.match(line)
        if m:
            cid, text = m.group(1), m.group(2).strip()
            if cid in clauses:
                dupes.append((cid, number))
            clauses[cid] = {"id": cid, "text": text, "line": number}
            order.append(cid)
            current = cid
        elif current and line.strip() and not line.lstrip().startswith("#"):
            clauses[current]["text"] += " " + line.strip()
        else:
            current = None
    for c in clauses.values():
        a = AUDIENCE.match(c["text"])
        who = a.group(1).strip() if a else ""
        sentence = NOT_A_GROUP.match(who) and not re.match(r"IT\b", who)  # IT the department, not "it"
        c["audience"] = "" if sentence or len(who.split()) > 6 else who
        c["retired"] = bool(RETIRED.match(c["text"]))
        c["sources"] = [s.strip() for tag in SOURCE_TAG.findall(c["text"]) for s in re.split(r"[;,]", tag) if s.strip()]
        skip = NO_SLIDE.search(c["text"])
        c["no_slide"] = skip.group(1).strip() if skip else None
    return {"clauses": clauses, "order": order, "dupes": dupes, "sources": sources, "version": version,
            "lines": lines, "path": str(path)}


def is_company(source):
    return source.lower().startswith(COMPANY)


def check_policy(policy, rep, today, max_age):
    clauses, sources = policy["clauses"], policy["sources"]
    if not policy["version"]:
        rep.fix("Policy", "no version number. Add a line such as Version: 1.0")
    for cid, line in policy["dupes"]:
        rep.fix(f"Clause {cid}", f"number used twice (again on line {line}). Slides cannot point to it")
    used = set()
    for cid in sorted(clauses, key=id_key):
        c = clauses[cid]
        where = f"Clause {cid}"
        if c["retired"]:
            continue
        body = SOURCE_TAG.sub("", c["text"])
        if not c["audience"]:
            rep.fix(where, "does not say who it is for. Start it with a name, such as Everyone. or Buyers.")
        if not c["sources"]:
            rep.fix(where, "has no source. Add [Source: rule ID] or [Source: Company choice]")
        binding = False
        for s in c["sources"]:
            if is_company(s):
                binding = True
                continue
            row = sources.get(s.lower())
            if not row:
                rep.fix(where, f"cites {s}, which is not in the Sources table")
                continue
            used.add(s.lower())
            if row["status"].strip().lower().startswith("in force"):
                binding = True
        if c["sources"] and not binding and HARD.search(body):
            rep.fix(where, "gives an order, but no source behind it is in force. "
                           "Add Company choice if you want it anyway, or soften it to should")
        v = VAGUE.search(body)
        if v:
            rep.look(where, f'"{v.group(0)}" cannot be followed or checked. Say what to do')
        if c["no_slide"] == "":
            rep.fix(where, "is marked No slide with no reason")
    if not sources:
        rep.fix("Sources", "no Sources table found. It needs the columns ID, Rule, Status, Link and Checked")
    for sid, row in sources.items():
        where = f"Source {row['id']}"
        status = row["status"].strip().lower()
        if not any(status.startswith(s) for s in STATUSES):
            rep.fix(where, f'status is "{row["status"] or "blank"}". Use one of: ' + ", ".join(STATUSES))
        if not re.search(r"https?://\S+", row["link"]) and not re.match(r"internal:\s*\S+", row["link"], re.I):
            rep.fix(where, "has no link, so nobody can check it. For our own files write Internal: and where to find it")
        excerpt = re.search(r"\bexcerpt\b", row["checked"], re.I)
        day = parse_date(re.sub(r"\W*\bexcerpt\b.*$", "", row["checked"], flags=re.I))
        if re.match(r"not read\b", row["checked"].strip(), re.I):
            if re.match(r"internal:", row["link"], re.I):
                rep.look(where, "nobody has read it yet. Say so when you hand this over")
            else:
                rep.fix(where, "has not been looked up. Open the link, confirm it and write the date")
        elif not day:
            rep.fix(where, "has no date showing when it was last looked up (use YYYY-MM-DD, or Not read for our own files)")
        elif day > today:
            rep.fix(where, f"was checked on {day}, which has not happened yet")
        elif (today - day).days > max_age:
            rep.fix(where, f"was last looked up {(today - day).days} days ago. Look it up again")
        elif excerpt:
            rep.look(where, "was checked from an excerpt only. Someone should open the rule before relying on it")
        if sid not in used:
            rep.look(where, "no clause uses it")
    open_items = []
    for number, line in enumerate(policy["lines"], 1):
        for m in PLACEHOLDER.finditer(SOURCE_TAG.sub("", line)):
            if not re.fullmatch(r"[ xX]?", m.group(1)):
                open_items.append((number, m.group(0)))
    if open_items:
        shown = "; ".join(f"line {n} {t}" for n, t in open_items[:12])
        more = f" and {len(open_items) - 12} more" if len(open_items) > 12 else ""
        rep.look("Policy", f"{len(open_items)} blanks still to fill: {shown}{more}")


def as_list(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def point_text(p):
    if isinstance(p, dict):
        return " ".join(str(p.get(k, "")) for k in ("lead", "text")).strip()
    return str(p)


def slide_text(s):
    parts = [s.get(k, "") for k in ("title", "subtitle", "situation", "answer_text", "why", "do_instead", "question")]
    for k in ("points", "do", "dont", "steps", "options"):
        parts += [point_text(p) for p in as_list(s.get(k))]
    parts += [str(c) for c in as_list(s.get("columns"))]
    parts += [str(c) for row in as_list(s.get("rows")) for c in as_list(row)]
    return " ".join(str(p) for p in parts if p)


def load_deck(path):
    try:
        deck = json.loads(read_text(path))
    except json.JSONDecodeError as e:
        raise ValueError(f"{path} is not valid JSON (line {e.lineno}: {e.msg})") from e
    if not isinstance(deck, dict) or not isinstance(deck.get("slides"), list) or not deck["slides"]:
        raise ValueError(f"{path} has no slides list")
    if not isinstance(deck.get("meta") or {}, dict):
        raise ValueError(f"{path}: meta must be an object in curly brackets")
    if not all(isinstance(s, dict) for s in deck["slides"]):
        raise ValueError(f"{path}: every entry in slides must be an object in curly brackets")
    deck["slides"] = [{k: v for k, v in s.items() if v is not None} for s in deck["slides"]]
    for i, s in enumerate(deck["slides"], 1):
        where = f"{path}: slide {s['id'] if isinstance(s.get('id'), str) else f'number {i}'}"
        for k in ("id", "layout", "title", "subtitle", "situation", "answer_text", "why", "do_instead", "question", "notes"):
            if not isinstance(s.get(k, ""), str):
                raise ValueError(f"{where}: {k} must be text")
        for k in ("points", "do", "dont", "steps", "options", "policy", "columns"):
            for p in as_list(s.get(k)):
                if not isinstance(p, (str, int, float)) and not (isinstance(p, dict) and all(isinstance(x, str) for x in p.values())):
                    raise ValueError(f"{where}: each line under {k} must be text")
        if not all(isinstance(row, list) and all(isinstance(c, (str, int, float)) for c in row) for row in as_list(s.get("rows"))):
            raise ValueError(f"{where}: rows must be a list of rows, each one a list of cells")
    return deck


def words(text):
    return re.findall(r"[A-Za-z0-9'’-]+", text or "")


def over(rep, where, name, text, limit):
    if len(str(text)) > limit:
        rep.look(where, f"{name} is {len(str(text))} characters. Over {limit} it gets hard to read on a slide")


def check_deck(deck, policy, rep):
    clauses = policy["clauses"]
    meta = deck.get("meta") or {}
    slides = deck["slides"]
    seen, taught, position, longest = {}, {}, [], 0
    if policy["version"] and str(meta.get("policy_version", "")) != policy["version"]:
        rep.fix("Deck", f'was built from policy version {meta.get("policy_version") or "(blank)"}, '
                        f'but the policy is version {policy["version"]}')
    quizzes = [s for s in slides if s.get("layout") == "quiz"]
    spoken = 0
    for i, s in enumerate(slides, 1):
        sid = str(s.get("id") or "").strip()
        where = f"Slide {sid or 'number ' + str(i)}"
        if not sid:
            rep.fix(where, "has no id")
        elif sid in seen:
            rep.fix(where, "id is used twice")
        seen[sid] = i
        quiz = s.get("layout") == "quiz"
        cites = [str(c).strip() for c in as_list(s.get("policy")) if str(c).strip()]
        if not cites:
            rep.fix(where, "cites no policy clause")
        for c in cites:
            if c not in clauses:
                rep.fix(where, f"cites clause {c}, which is not in the policy")
            elif clauses[c]["retired"]:
                rep.fix(where, f"cites clause {c}, which is retired")
            elif not quiz:
                taught.setdefault(c, []).append(sid)
                if not is_everyone(clauses[c]):
                    rep.look(where, f"teaches clause {c}, which is for {clauses[c]['audience'] or 'nobody named'}, "
                                    "not Everyone")
        n = len(words(s.get("notes")))
        spoken += n
        if n < 20:
            rep.fix(where, "has no speaker notes" if n == 0 else
                    f"has only {n} words of speaker notes. Someone who did not write this has to present it")
        if not quiz and not str(s.get("title", "")).strip():
            rep.fix(where, "has no title")
        text = slide_text(s)
        m = STIFF.search(text)
        if m:
            rep.look(where, f'"{m.group(0)}" is stiff. Use a plainer word')
        over(rep, where, "title", s.get("title", ""), LIMITS["title"])
        for key, name in (("situation", "situation"), ("answer_text", "answer"), ("why", "why"),
                          ("do_instead", "do instead"), ("question", "question")):
            over(rep, where, name, s.get(key, ""), LIMITS[key])
        for cell in [c for row in as_list(s.get("rows")) for c in as_list(row)]:
            over(rep, where, "a table cell", cell, LIMITS["cell"])
        for key in ("points", "do", "dont", "steps"):
            items = as_list(s.get(key))
            if len(items) > 5:
                rep.look(where, f"{len(items)} lines under {key}. Five is plenty")
            for p in items:
                over(rep, where, "a line", point_text(p), LIMITS["point"])
        blanks = list(dict.fromkeys(re.findall(r"\[[^\]]+\]", text)))
        if blanks:
            rep.look(where, "still has a blank to fill: " + ", ".join(blanks))
        blanks = list(dict.fromkeys(re.findall(r"\[[^\]]+\]", s.get("notes", ""))))
        if blanks:
            rep.look(where, "speaker notes still have a blank to fill: " + ", ".join(blanks))
        if quiz:
            spoken += REVEAL_WORDS + len(words(" ".join([str(s.get("question", "")), str(s.get("why", ""))]
                                                        + [str(o) for o in as_list(s.get("options"))])))
            opts = as_list(s.get("options"))
            ans = s.get("answer")
            if not str(s.get("question", "")).strip():
                rep.fix(where, "has no question")
            if not 2 <= len(opts) <= 4:
                rep.fix(where, f"has {len(opts)} choices. Use three or four")
            if len({str(o).strip().lower() for o in opts}) != len(opts):
                rep.fix(where, "has two choices that say the same thing")
            if isinstance(ans, bool) or not isinstance(ans, int) or not 1 <= ans <= len(opts):
                rep.fix(where, "answer must be the number of the right choice, counting from 1")
            else:
                position.append(ans)
                if len(str(opts[ans - 1])) == max(len(str(o)) for o in opts):
                    longest += 1
            if not str(s.get("why", "")).strip():
                rep.fix(where, "does not say why the right answer is right")
            for o in opts:
                over(rep, where, "a choice", o, LIMITS["option"])
            for c in cites:
                if c in clauses and c not in taught:
                    rep.fix(where, f"asks about clause {c} before any slide has taught it")
    for cid in sorted(clauses, key=id_key):
        c = clauses[cid]
        if is_everyone(c) and cid not in taught and c["no_slide"] is None and not c["retired"]:
            rep.fix(f"Clause {cid}", "is for Everyone but no slide teaches it. "
                                     "Add a slide, or mark the clause [No slide: reason]")
    if len(quizzes) < 4:
        rep.fix("Quiz", f"has {len(quizzes)} questions. Plan on four to six")
    if len(position) >= 4:
        if len(set(position)) == 1:
            rep.fix("Quiz", f"the right answer is always choice {position[0]}")
        if longest / len(position) > 0.7:
            rep.look("Quiz", "the right answer is usually the longest one, so people can guess it")
    minutes = spoken / WORDS_PER_MINUTE + len(quizzes) * THINKING_MINUTES
    target = meta.get("minutes")
    try:
        target = float(target)
    except (TypeError, ValueError):
        target = None
    if target and minutes > target + 1:
        rep.fix("Deck", f"runs about {minutes:.0f} minutes with the quiz. The target is {target:.0f}. "
                        f"Cut about {round((minutes - target) * WORDS_PER_MINUTE, -1):.0f} words of notes, or drop a slide")
    return {"taught": taught, "minutes": minutes, "quizzes": len(quizzes)}


def is_everyone(clause):
    return "everyone" in clause["audience"].lower()


def check_change(old, new, deck):
    """What moved between two versions of the policy, and which slides that touches."""
    oc, nc = old["clauses"], new["clauses"]
    changed = {}
    for cid in set(oc) | set(nc):
        if cid not in nc:
            changed[cid] = "removed"
        elif cid not in oc:
            changed[cid] = "new"
        elif nc[cid]["retired"] and not oc[cid]["retired"]:
            changed[cid] = "retired"
        elif norm(oc[cid]["text"]) != norm(nc[cid]["text"]):
            changed[cid] = "reworded"
        elif sorted(s.lower() for s in oc[cid]["sources"]) != sorted(s.lower() for s in nc[cid]["sources"]):
            changed[cid] = "new source"
    for sid in set(old["sources"]) | set(new["sources"]):
        a, b = old["sources"].get(sid), new["sources"].get(sid)
        before = a["status"].strip().lower() if a else "not listed"
        after = b["status"].strip().lower() if b else "no longer listed"
        if before != after:
            for cid, c in nc.items():
                if sid in [s.lower() for s in c["sources"]] and cid not in changed:
                    changed[cid] = f"source {(b or a)['id']} went from {before} to {after}"
    touched = {}
    if deck:
        for s in deck["slides"]:
            hit = [str(c) for c in as_list(s.get("policy")) if str(c) in changed]
            if hit:
                touched[str(s.get("id"))] = hit
    return changed, touched


def check_pptx(path, deck, rep):
    """Read the built file itself: slide count, notes and the policy line on every slide."""
    ns_t = re.compile(r"<a:t>([^<]*)</a:t>")
    try:
        z = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile):
        rep.fix("PowerPoint", f"{path} could not be opened")
        return
    with z:
        names = z.namelist()
        numbers = sorted(int(m.group(1)) for n in names for m in [re.fullmatch(r"ppt/slides/slide(\d+)\.xml", n)] if m)
        quiz = sum(1 for s in deck["slides"] if s.get("layout") == "quiz")
        want = len(deck["slides"]) + quiz
        if len(numbers) not in (want, len(deck["slides"])):
            rep.fix("PowerPoint", f"has {len(numbers)} slides. The deck file makes {want} "
                                  f"({quiz} quiz questions get an answer slide)")
        for n in numbers:
            text = " ".join(ns_t.findall(z.read(f"ppt/slides/slide{n}.xml").decode("utf-8", "replace")))
            rels = f"ppt/slides/_rels/slide{n}.xml.rels"
            body = z.read(rels).decode("utf-8", "replace") if rels in names else ""
            note = re.search(r'Target="\.\./notesSlides/(notesSlide\d+\.xml)"', body)
            said = " ".join(ns_t.findall(z.read("ppt/notesSlides/" + note.group(1)).decode("utf-8", "replace"))) if note else ""
            if len(words(said)) < 20:
                rep.fix(f"PowerPoint slide {n}", "has no speaker notes in the file")
            if not re.search(r"Policy\s+\d+(\.\d+)+", text):
                rep.fix(f"PowerPoint slide {n}", "does not show which policy clause it teaches")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check an AI policy and its training deck.")
    ap.add_argument("policy")
    ap.add_argument("--deck", help="deck.json")
    ap.add_argument("--pptx", help="the built PowerPoint file")
    ap.add_argument("--previous", help="the last version of the policy, to see what changed")
    ap.add_argument("--max-age-days", type=int, default=90, help="how old a rule lookup may be (default 90)")
    ap.add_argument("--today", help="use this date instead of today (YYYY-MM-DD)")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    today = parse_date(a.today) if a.today else dt.date.today()
    if today is None:
        show("--today needs a date such as 2026-12-29", file=sys.stderr)
        return 2
    rep = Report()
    try:
        policy = parse_policy(a.policy)
        deck = load_deck(a.deck) if a.deck else None
        old = parse_policy(a.previous) if a.previous else None
    except (OSError, ValueError) as e:
        show(f"Could not run: {e}", file=sys.stderr)
        return 2
    if not policy["clauses"]:
        show("Could not run: no clauses found. Each one starts like this:\n"
              "**3.1** Everyone. Use only the AI tools on the approved list. [Source: Company choice]", file=sys.stderr)
        return 2
    check_policy(policy, rep, today, a.max_age_days)
    stats = check_deck(deck, policy, rep) if deck else None
    if a.pptx:
        if deck:
            check_pptx(a.pptx, deck, rep)
        else:
            rep.fix("PowerPoint", "needs --deck as well, to compare against")
    changed, touched = check_change(old, policy, deck) if old else ({}, {})
    if a.json:
        show(json.dumps({"fix": rep.count("FIX"), "look": rep.count("LOOK"),
                          "items": [dict(zip(("level", "where", "text"), i)) for i in rep.items],
                          "changed_clauses": changed, "slides_to_fix": touched,
                          "minutes": round(stats["minutes"], 1) if stats else None}, indent=2))
        return 1 if rep.count("FIX") else 0
    everyone = sum(1 for c in policy["clauses"].values() if is_everyone(c))
    show(f"Policy version {policy['version'] or '?'}: {len(policy['clauses'])} clauses, {everyone} for Everyone, "
          f"{len(policy['sources'])} source rules")
    if stats:
        show(f"Deck: {len(deck['slides'])} slides including {stats['quizzes']} quiz questions, "
              f"about {stats['minutes']:.0f} minutes read aloud")
    if old:
        show("\nWhat changed since the last policy")
        if not changed:
            show("  Nothing")
        for cid in sorted(changed, key=id_key):
            show(f"  {cid}: {changed[cid]}")
        if deck:
            show("Slides to fix")
            for sid, hit in touched.items():
                show(f"  {sid}: clause {', '.join(hit)}")
            if not touched:
                show("  None")
    for level, title in (("FIX", "\nFix these"), ("LOOK", "\nWorth a look")):
        rows = [i for i in rep.items if i[0] == level]
        if rows:
            show(title)
            for _, where, text in rows:
                show(f"  {where}: {text}")
    if not rep.items:
        show("\nNothing to fix.")
    return 1 if rep.count("FIX") else 0


if __name__ == "__main__":
    sys.exit(main())
