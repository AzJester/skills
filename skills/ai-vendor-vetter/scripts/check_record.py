#!/usr/bin/env python3
"""Check an AI vendor record: does the evidence support the decision?

  python check_record.py record.json
  python check_record.py *.json --list approved-tools.csv     build the approved tools list from finished records

What it checks
  - every gate the data calls for has an answer
  - every "Clear" rests on evidence that was opened, is recent, covers this edition and is strong enough
  - no kind of information is allowed that the gates do not support
  - names on assets/watch-list.json are not cleared for work they are barred from, unless counsel answered in writing
  - evidence that a stronger document contradicts does not count
  - conditions have an owner and a date, and the record says when to look again

It checks the bookkeeping. It cannot tell whether you read the contract correctly.

Exit code: 0 nothing to fix, 1 something to fix, 2 could not run.
Needs Python 3.9 or later and nothing else.
"""
import argparse
import csv
import datetime as dt
import glob
import json
import re
import sys
from pathlib import Path

ALWAYS = ["Banned source", "Which product"]
PRIVATE = ALWAYS + ["Where the data goes", "Training on our data", "Keeping and deleting", "Security basics"]
NEEDS = {
    "Public": ALWAYS,
    "Internal": PRIVATE,
    "FCI": PRIVATE,
    "Customer": PRIVATE + ["Contract terms"],
    "Personal": PRIVATE + ["Contract terms"],
    "CUI": PRIVATE + ["Contract terms", "Cloud status", "Incident notice"],
    "Export controlled": PRIVATE + ["Contract terms", "Who can see it"],
}
CUSTOMERS = ["Commercial", "Civilian federal", "Department of War"]
ALSO = {  # other names people use for the same thing
    "company": "Internal", "proprietary": "Internal", "federal contract information": "FCI", "client": "Customer", "pii": "Personal", "phi": "Personal",
    "controlled unclassified information": "CUI", "cdi": "CUI", "covered defense information": "CUI", "itar": "Export controlled", "ear": "Export controlled",
    "export control": "Export controlled", "export-controlled": "Export controlled", "private sector": "Commercial", "civilian": "Civilian federal",
    "federal civilian": "Civilian federal", "civilian agencies": "Civilian federal", "department of defense": "Department of War", "dod": "Department of War",
    "dow": "Department of War", "defense": "Department of War"}
FEDERAL = {"Civilian federal", "Department of War"}
GATES = list(dict.fromkeys(g for gs in NEEDS.values() for g in gs)) + ["What it can do"]
ANSWERS = ["Clear", "Blocked", "Unknown", "Not needed"]
KINDS = {"Registry": 30, "Law or ruling": 30, "Contract": 365, "Customer contract": 365, "Audit report": 365, "Vendor answer": 180, "Our own test": 180,
         "Vendor website": 180, "News or other": 90}
WEIGHT = {"Contract": 5, "Law or ruling": 5, "Customer contract": 5, "Registry": 4, "Audit report": 4, "Our own test": 3, "Vendor answer": 2, "Vendor website": 1}
STRONG = {  # kinds that can settle each gate
    "Which product": {"Registry", "Contract", "Audit report", "Vendor answer", "Our own test", "Vendor website"},
    "Banned source": {"Registry", "Law or ruling", "Vendor answer", "Contract"},
    "Where the data goes": {"Contract", "Vendor answer", "Audit report"}, "Training on our data": {"Contract"},
    "Keeping and deleting": {"Contract"}, "Security basics": {"Audit report"}, "Contract terms": {"Contract"},
    "Cloud status": {"Registry", "Audit report"}, "Incident notice": {"Contract"}, "Who can see it": {"Contract", "Vendor answer"},
    "What it can do": {"Our own test", "Vendor answer", "Audit report", "Contract"}}
WATCH = Path(__file__).resolve().parent.parent / "assets" / "watch-list.json"
WATCH_DAYS = 60
DECISIONS = ["Approve", "Approve with conditions", "Reject", "Cannot tell yet"]
MODEL_MAKERS = {"Anthropic": ["Anthropic", "Claude"], "OpenAI": ["OpenAI", "GPT", "ChatGPT"], "Google": ["Google", "Gemini", "Gemma"], "Microsoft": ["Microsoft", "Copilot", "Phi"],
                "Meta": ["Meta", "Llama"], "Amazon": ["Amazon", "Nova"], "xAI": ["xAI", "Grok"], "Mistral": ["Mistral"], "Cohere": ["Cohere"],
                "DeepSeek": ["DeepSeek"], "Alibaba": ["Alibaba", "Qwen"], "NVIDIA": ["NVIDIA", "Nemotron"], "IBM": ["IBM", "Granite"]}


HIDDEN = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f\u200b-\u200f\u202a-\u202e\u2066-\u2069]")


def show(text="", **where):
    """Print with hidden marks spelled out. Text copied from a vendor can carry codes that wipe a line off the screen."""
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


def date(text):
    try:
        return dt.date.fromisoformat(str(text).strip()[:10])
    except ValueError:
        return None


def words(value):
    return [str(v).strip() for v in (value if isinstance(value, list) else [value]) if isinstance(v, (str, int, float)) and str(v or "").strip()]


def text_of(value):
    return " ".join(words(value))


def load(path):
    try:
        rec = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        raise ValueError(f"{path} is not valid JSON (line {e.lineno}: {e.msg})") from e
    if not isinstance(rec, dict) or not isinstance(rec.get("tool"), dict) or not isinstance(rec.get("decision"), dict):
        raise ValueError(f"{path} is not a vendor record. Start from assets/vendor-record.json")
    return rec


def load_watch(path):
    try:
        watch = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        raise ValueError(f"the watch list {path} is not valid JSON (line {e.lineno}: {e.msg})") from e
    items = watch.get("items") if isinstance(watch, dict) else None
    if not isinstance(items, list) or not items:
        raise ValueError(f"the watch list {path} has no items")
    for i, x in enumerate(items, 1):
        lists = isinstance(x, dict) and all(isinstance(x.get(k), list) and x[k] and all(isinstance(v, str) and v.strip() for v in x[k]) for k in ("names", "customers"))
        if not lists or x.get("level") not in ("Blocked", "Ask counsel") or not text_of(x.get("why")) or not text_of(x.get("link")):
            raise ValueError(f"the watch list {path}: entry {i} needs names, customers, level (Blocked or Ask counsel), why and link")
    return watch


def match(value, allowed):
    want = str(value or "").strip().lower()
    want = ALSO.get(want, want).lower()
    return next((a for a in allowed if a.lower() == want), None)


def check_basics(rec, rep, today):
    tool, use = rec["tool"], rec.get("use") if isinstance(rec.get("use"), dict) else {}
    for key, name in (("name", "the tool's name"), ("edition", "the exact edition or plan"), ("vendor", "the vendor")):
        if not text_of(tool.get(key)):
            rep.fix("Tool", f"{name} is blank" + (". The free, business and government editions of one product have different terms" if key == "edition" else ""))
    if not words(tool.get("models_underneath")):
        rep.fix("Tool", "does not say which models run underneath. A tool from one company can run on another company's model")
    if not text_of(use.get("what_for")):
        rep.fix("Use", "does not say what people will do with it")
    data, customers = [], []
    for d in words(use.get("data")):
        if d.lower() == "classified":
            rep.fix("Use", "classified information cannot be cleared here. It stays on systems approved for it")
        elif match(d, NEEDS):
            data.append(match(d, NEEDS))
        else:
            rep.fix("Use", f'"{d}" is not a kind of information this record knows. Use: ' + ", ".join(NEEDS))
    for c in words(use.get("customers")):
        if match(c, CUSTOMERS):
            customers.append(match(c, CUSTOMERS))
        else:
            rep.fix("Use", f'"{c}" is not a customer type. Use: ' + ", ".join(CUSTOMERS))
    if not data:
        rep.fix("Use", "does not say what kinds of information people want to put in. That decides everything else")
    if set(data) - {"Public"} and not (text_of(tool.get("hosted_by")) and text_of(tool.get("region"))):
        rep.fix("Tool", "does not say who hosts it and in what region")
    if not customers:
        rep.fix("Use", "does not say whose work it is for: " + ", ".join(CUSTOMERS))
    day = date(rec.get("date"))
    if not day:
        rep.fix("Record", "has no date (use YYYY-MM-DD)")
    elif day > today:
        rep.fix("Record", f"is dated {day}, which has not happened yet")
    return data, customers


def check_evidence(rec, rep, today):
    known = {}
    rows = rec.get("evidence") or []
    for i, e in enumerate(rows if isinstance(rows, list) else [rows], 1):
        if not isinstance(e, dict):
            rep.fix(f"Evidence {i}", "is not written as an object")
            continue
        eid = text_of(e.get("id"))
        where = f"Evidence {eid or i}"
        if not eid:
            rep.fix(where, "has no id")
        elif eid in known:
            rep.fix(where, "id is used twice")
        kind = match(e.get("kind"), KINDS)
        if not kind:
            rep.fix(where, f'kind is "{e.get("kind") or "blank"}". Use: ' + ", ".join(KINDS))
        for key in ("shows", "source"):
            if not text_of(e.get(key)):
                rep.fix(where, f"{key} is blank")
        link = text_of(e.get("link"))
        if not link:
            rep.fix(where, "has no link or file name, so nobody can check it")
        elif kind in ("Registry", "Law or ruling", "News or other") and not link.lower().startswith("http"):
            rep.fix(where, "needs a web address")
        elif kind == "Vendor website" and not link.lower().startswith("http"):
            rep.look(where, "is a saved copy with no web address. Get the address, so someone can see whether the page still says it")
        day, ends = date(e.get("date")), date(e.get("expires"))
        weak = []
        if not day:
            rep.fix(where, "has no date (use YYYY-MM-DD)")
            weak.append("it has no date")
        elif day > today:
            rep.fix(where, f"is dated {day}, which has not happened yet")
            weak.append("its date is in the future")
        elif kind and (today - day).days > KINDS[kind]:
            weak.append(f"it is {(today - day).days} days old, and {kind.lower()} evidence is good for {KINDS[kind]}")
        if ends and ends < today:
            weak.append(f"it expired on {ends}")
        if e.get("opened") is not True:
            weak.append("nobody opened it")
        if e.get("covers_this_edition") is not True:
            weak.append("it does not say it covers this edition")
        said = f"{text_of(e.get('shows'))} {text_of(e.get('source'))}"
        type_1 = kind == "Audit report" and re.search(r"(?i)\btype[\s-]*(?:1|i|one)\b", said) and not re.search(r"(?i)\btype[\s-]*(?:2|ii|two)\b", said)
        known[eid] = {"kind": kind, "weak": weak, "type_1": bool(type_1), "against": words(e.get("disagrees_with"))}
    for eid, k in known.items():
        for other in k["against"]:
            if other not in known:
                rep.fix(f"Evidence {eid}", f"disagrees with {other}, which is not in the evidence list")
                continue
            mine, theirs = WEIGHT.get(k["kind"], 0), WEIGHT.get(known[other]["kind"], 0)
            if mine <= theirs:
                k["weak"].append(f"{other} says otherwise" + (" and binds more" if mine < theirs else ""))
            if theirs <= mine:
                known[other]["weak"].append(f"{eid} says otherwise" + (" and binds more" if theirs < mine else ""))
    return known


def about_tool(tool, *keys):
    return " | ".join(x for k in keys or ("name", "vendor", "owner", "hosted_by", "models_underneath", "other_companies") for x in words(tool.get(k)))


def named(names, text):
    return next((n for n in names if re.search(rf"(?<![A-Za-z]){re.escape(n)}(?![A-Za-z])", text, re.I)), None)


def watch_hits(rec, customers, watch):
    """Watch list entries that match a name in this record and a customer it is meant for."""
    hits, answers = [], rec.get("counsel_answers")
    answers = [x for x in (answers if isinstance(answers, list) else [answers]) if isinstance(x, dict)]
    for item in watch["items"]:
        name = named(item["names"], about_tool(rec["tool"]))
        who = [c for c in item["customers"] if c in customers]
        if name and who:
            said = next((x for x in answers if named(item["names"], text_of(x.get("name"))) and text_of(x.get("who")) and date(x.get("date")) and text_of(x.get("answer"))), None)
            hits.append({"name": name, "who": who, "level": item["level"], "why": item["why"], "link": item["link"], "counsel": said})
    return hits


def check_gates(rec, data, customers, known, rep, hits):
    answers = {}
    rows = rec.get("gates") or []
    for g in rows if isinstance(rows, list) else [rows]:
        if not isinstance(g, dict):
            rep.fix("Gates", f'"{g}" is not written as an object')
            continue
        name = match(g.get("gate"), GATES)
        if not name:
            rep.fix("Gates", f'"{g.get("gate")}" is not a gate. Use: ' + ", ".join(GATES))
            continue
        if name in answers:
            rep.fix(name, "is answered twice")
        a = match(g.get("answer"), ANSWERS)
        if not a:
            rep.fix(name, f'answer is "{g.get("answer") or "blank"}". Use: ' + ", ".join(ANSWERS))
        answers[name] = {"answer": a or "Unknown", "only_for": [match(c, CUSTOMERS) or c for c in words(g.get("only_for"))],
                         "evidence": words(g.get("evidence")), "notes": text_of(g.get("notes"))}
    needed = [g for g in GATES if any(g in NEEDS[d] for d in data)]
    acts = rec["use"].get("acts_on_its_own") if isinstance(rec.get("use"), dict) else None
    if acts is not False:
        needed.append("What it can do")
        if acts is None or acts == "":
            rep.fix("Use", "does not say whether the tool can act on its own: send, change, buy or delete")
    for g in needed:
        if g not in answers:
            rep.fix(g, "has no answer, and " + ("a tool that may act on its own" if g == "What it can do" else "this kind of information") + " needs one. Unknown is an answer")
            answers[g] = {"answer": "Unknown", "only_for": [], "evidence": [], "notes": ""}
        a = answers[g]
        if a["answer"] == "Not needed":
            rep.fix(g, "is marked Not needed, but the information listed under use needs it")
            a["answer"] = "Unknown"
        for e in a["evidence"]:
            if e not in known:
                rep.fix(g, f"points to {e}, which is not in the evidence list")
        if a["answer"] == "Blocked" and not a["notes"]:
            rep.fix(g, "is Blocked with no reason in notes")
        if g == "Banned source" and a["answer"] == "Blocked" and a["only_for"]:
            for h in hits:
                left = [c for c in h["who"] if c not in a["only_for"]]
                if h["level"] == "Blocked" and left and not h["counsel"]:
                    rep.fix(g, f"is Blocked only for {', '.join(a['only_for'])}, but {h['name']} is on the watch list for {' and '.join(left)} too")
        rest = [c for c in customers if c not in a["only_for"]]
        partly = a["answer"] == "Blocked" and a["only_for"] and rest
        if a["answer"] != "Clear" and not partly:
            continue
        good, why, wrong_kind = [], [], False
        for e in a["evidence"]:
            if e not in known:
                continue
            k = known[e]
            if k["weak"]:
                why.append(f"{e}: " + " and ".join(k["weak"]))
            elif g == "Security basics" and k["type_1"]:
                why.append(f"{e}: a Type 1 report only says the controls existed on one day")
            elif k["kind"] not in STRONG[g]:
                wrong_kind = True
                why.append(f"{e}: {(k['kind'] or 'this').lower()} evidence cannot settle this")
            else:
                good.append(k["kind"])
        if partly:
            a["rest"] = "Clear" if good else "Unknown"
            if not good:
                rep.look(g, f"is Blocked only for {', '.join(a['only_for'])}, and nothing here clears it for {' and '.join(rest)}. It counts as Unknown for them" +
                         (". " + ". ".join(why) if why else ""))
            continue
        if not a["evidence"]:
            rep.fix(g, "says Clear with nothing behind it")
            a["answer"] = "Unknown"
        elif not good:
            rep.fix(g, "says Clear, but no evidence carries it. " + ". ".join(why) + (". It needs: " + " or ".join(sorted(STRONG[g])).lower() if wrong_kind else ""))
            a["answer"] = "Unknown"
        elif why:
            rep.look(g, "some of its evidence does not count. " + ". ".join(why))
        if g == "Who can see it" and a["answer"] == "Clear" and "officer" not in a["notes"].lower():
            rep.fix(g, "says Clear, but the export control officer decides this one. Put who answered, when and what they said in notes")
            a["answer"] = "Unknown"
        for h in hits if g == "Banned source" else []:
            if h["counsel"]:
                rep.look(g, f"{h['name']} is on the watch list. {text_of(h['counsel'].get('who'))} answered on {date(h['counsel'].get('date'))}: {text_of(h['counsel'].get('answer'))}")
            elif h["level"] == "Blocked":
                rep.fix(g, f"says Clear, but {h['name']} is on the watch list for {' and '.join(h['who'])}. See above")
                a["answer"] = "Blocked"
            else:
                rep.fix(g, f"says Clear, but {h['name']} needs an answer from counsel for {' and '.join(h['who'])}. Put the name, who answered, when and what they said in counsel_answers")
                a["answer"] = "Unknown"
        if g == "Banned source" and FEDERAL & set(customers) and "Registry" not in good and a["answer"] == "Clear":
            rep.fix(g, "says Clear for federal work without a lookup in SAM.gov or another official list")
            a["answer"] = "Unknown"
    return answers, needed


def check_decision(rec, data, customers, answers, needed, rep, today):
    d = rec["decision"]
    choice = match(d.get("recommendation"), DECISIONS)
    if not choice:
        rep.fix("Decision", f'recommendation is "{d.get("recommendation") or "blank"}". Use: ' + ", ".join(DECISIONS))
    allowed = [match(x, NEEDS) or x for x in words(d.get("allowed_data"))]
    not_for = {match(c, CUSTOMERS) or c for c in words(d.get("not_for_customers"))}
    active = [c for c in customers if c not in not_for]

    def state(gate):
        a = answers.get(gate, {"answer": "Unknown", "only_for": []})
        if a["answer"] == "Blocked" and a["only_for"] and not set(a["only_for"]) & set(active):
            return a.get("rest", "Unknown")
        return a["answer"]
    for x in allowed:
        if x not in NEEDS:
            rep.fix("Decision", f"allows {x}, which cannot be cleared here" if x.lower() == "classified" else f'allows "{x}", which is not a kind of information this record knows')
            continue
        if x not in data:
            rep.fix("Decision", f"allows {x}, which nobody asked for under use")
        bad = [f"{g} is {state(g).lower()}" for g in NEEDS[x] if state(g) != "Clear"]
        if "What it can do" in needed and state("What it can do") != "Clear":
            bad.append(f"What it can do is {state('What it can do').lower()}")
        if bad:
            rep.fix("Decision", f"allows {x}, but " + ", ".join(bad))
    if choice in ("Approve", "Approve with conditions"):
        if not allowed:
            rep.fix("Decision", "approves the tool and allows no information in it. Say what may go in")
        if customers and not active:
            rep.fix("Decision", "approves the tool and rules out every customer")
    if choice == "Approve":
        left = [x for x in data if x not in allowed]
        if left or not_for:
            rep.fix("Decision", "says Approve, but leaves out " + ", ".join(left + sorted(not_for)) + ". That is Approve with conditions")
    if choice == "Approve with conditions":
        conds = d.get("conditions") or []
        conds = conds if isinstance(conds, list) else [conds]
        if not conds and not [x for x in data if x not in allowed] and not not_for:
            rep.fix("Decision", "says there are conditions and lists none")
        for i, c in enumerate(conds, 1):
            c = c if isinstance(c, dict) else {"what": c}
            for key in ("what", "owner"):
                if not text_of(c.get(key)):
                    rep.fix(f"Condition {i}", f"has no {key}")
            due = date(c.get("due"))
            if not due and str(c.get("due", "")).strip().lower() != "always":
                rep.fix(f"Condition {i}", "has no date. Use YYYY-MM-DD, or always for a standing limit")
            elif due and due < today:
                rep.look(f"Condition {i}", f"was due {due}")
    if choice and not text_of(d.get("why")):
        rep.fix("Decision", f"says {choice} and gives no reason in why")
    if choice in ("Reject", "Cannot tell yet") and allowed:
        rep.fix("Decision", f"says {choice} and still allows {', '.join(allowed)}")
    if choice == "Cannot tell yet" and not any(a["answer"] == "Unknown" for a in answers.values()):
        rep.look("Decision", "says it cannot tell, but every gate has an answer")
    review = date(d.get("review_by"))
    if choice in ("Reject", "Cannot tell yet") and not review:
        rep.look("Decision", "has no review_by date. Say when to look again, or people will ask every month")
    if choice in ("Approve", "Approve with conditions"):
        if not review:
            rep.fix("Decision", "has no review_by date")
        elif review <= today:
            rep.fix("Decision", f"was due for another look on {review}")
        elif (review - today).days > 366:
            rep.fix("Decision", "waits more than a year to look again. AI products change terms and models faster than that")
        if not text_of(d.get("decided_by")):
            rep.look("Decision", "nobody has signed it. This is a recommendation until a named person decides")
    return choice, allowed, not_for


def check_conflict(rec, rep):
    rev = rec.get("reviewer") if isinstance(rec.get("reviewer"), dict) else {}
    maker, note = text_of(rev.get("ai_maker")), text_of(rev.get("conflict_note"))
    if not maker:
        rep.look("Reviewer", "does not say whether an AI helped with this review, and who made it")
        return
    if maker.lower().startswith(("none", "no ai")) or note:
        return
    made = {m for m, names in MODEL_MAKERS.items() if named(names, maker)}
    about = {m for m, names in MODEL_MAKERS.items() if named(names, about_tool(rec["tool"], "name", "vendor", "owner", "models_underneath"))}
    if made & about or (not made and maker.lower() in about_tool(rec["tool"]).lower()):
        rep.fix("Reviewer", f"the AI that helped was made by {maker}, which is under review here. Say so in conflict_note and have a person check the findings")
    elif about:
        rep.look("Reviewer", f"the AI that helped was made by {maker}, a competitor of a company under review ({', '.join(sorted(about))}). Say so in conflict_note")


def review(rec, today, watch):
    rep = Report()
    data, customers = check_basics(rec, rep, today)
    known = check_evidence(rec, rep, today)
    hits = watch_hits(rec, customers, watch)
    answers, needed = check_gates(rec, data, customers, known, rep, hits)
    seen = date(watch.get("checked"))
    if FEDERAL & set(customers) and (not seen or (today - seen).days > WATCH_DAYS):
        rep.look("Watch list", f"was last checked {seen or 'on an unknown date'}. Look its links up again before you lean on it")
    choice, allowed, not_for = check_decision(rec, data, customers, answers, needed, rep, today)
    check_conflict(rec, rep)
    return rep, data, answers, needed, choice, allowed, not_for, hits


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check AI vendor records.")
    ap.add_argument("records", nargs="+")
    ap.add_argument("--list", metavar="CSV", help="write the approved tools list from records that pass")
    ap.add_argument("--watch", metavar="JSON", default=str(WATCH), help="use another watch list")
    ap.add_argument("--today", help="use this date instead of today (YYYY-MM-DD)")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    today = date(a.today) if a.today else dt.date.today()
    if not today:
        show("--today needs a date such as 2026-12-29", file=sys.stderr)
        return 2
    try:
        watch = load_watch(a.watch)
    except (OSError, ValueError) as e:
        show(f"Could not run: {e}", file=sys.stderr)
        return 2
    paths = [p for r in a.records for p in (sorted(glob.glob(r)) or [r])]
    worst, rows = 0, []
    for path in paths:
        try:
            rec = load(path)
            rep, data, answers, needed, choice, allowed, not_for, hits = review(rec, today, watch)
        except (OSError, ValueError) as e:
            show(f"Could not run: {e}", file=sys.stderr)
            return 2
        tool = rec["tool"]
        show(f"{text_of(tool.get('name')) or path}, {text_of(tool.get('edition')) or 'edition not given'}: {choice or 'no decision'}")
        show("  Asked for: " + (", ".join(data) or "nothing listed") + ". Allowed: " + (", ".join(allowed) or "nothing") +
              (". Not for: " + ", ".join(sorted(not_for)) if not_for else ""))
        for g in needed:
            x = answers[g]
            show(f"  {x['answer']:<10} {g}" + (f" (only for {', '.join(x['only_for'])}" + (f", {x['rest']} for the rest" if "rest" in x else "") + ")" if x["only_for"] else ""))
        for h in hits:
            show(f"  Watch list: {h['name']}, for {' and '.join(h['who'])}. {h['level']}. {h['why']}.\n    {h['link']}")
        for f in words(rec.get("other_findings")):
            show(f"  Also found: {f}")
        for level, title in (("FIX", "  Fix these"), ("LOOK", "  Worth a look")):
            picked = [i for i in rep.items if i[0] == level]
            if picked:
                show(title)
                for _, where, text in picked:
                    show(f"    {where}: {text}")
        if not rep.items:
            show("  Nothing to fix.")
        show()
        bad = rep.count("FIX") > 0
        worst = max(worst, int(bad))
        d = rec["decision"]
        if choice in ("Approve", "Approve with conditions"):
            if not bad and text_of(d.get("decided_by")):
                conds = [text_of(c.get("what") if isinstance(c, dict) else c) for c in d.get("conditions") or []]
                row = [text_of(tool["name"]), text_of(tool["edition"]), ", ".join(allowed), ", ".join(sorted(not_for)), " / ".join(conds), text_of(d["decided_by"]), d["review_by"]]
                rows.append(["'" + x if x[:1] in "=+-@" and x else x for x in row])  # keeps a spreadsheet from running a name as a formula
            elif a.list:
                show("  Left off the approved list until it is fixed and signed.\n")
    if a.list:
        with open(a.list, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["Tool", "Edition", "What may go in it", "Not for", "Conditions", "Approved by", "Look again by"])
            w.writerows(sorted(rows))
        show(f"Wrote {len(rows)} tools to {a.list}")
    return worst


if __name__ == "__main__":
    sys.exit(main())
