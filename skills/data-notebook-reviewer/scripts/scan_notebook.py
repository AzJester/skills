#!/usr/bin/env python3
"""First pass over Databricks and Microsoft Fabric notebooks: find what to read closely.

  python scan_notebook.py notebook.ipynb
  python scan_notebook.py folder/ --proof          also print queries that prove or clear each join
  python scan_notebook.py notebook.py --json leads.json

Reads: .ipynb, Databricks source files (.py .sql .scala .r), Fabric source files (notebook-content.py and .sql),
plain .py and .sql, and job settings in .json, .yml and .yaml.

It reads files only. It does not run anything, connect to anything or send anything.

What it prints are leads. A script cannot know what one row means. Read the code before you report anything.
Line numbers count from the top of the file for source files, and from the top of the cell for .ipynb.

Exit code: 0 no leads, 1 leads found, 2 could not run.
Needs Python 3.9 or later and nothing else.
"""
import argparse
import ast
import builtins
import json
import re
import sys
import warnings
from pathlib import Path

GROUPS = ["Wrong numbers", "Missing checks", "Money", "Exposure", "Fragile"]
ORDER = {"High": 0, "Medium": 1, "Low": 2}
GIVEN = set(dir(builtins)) | {"spark", "sc", "sqlContext", "dbutils", "display", "displayHTML", "table", "sql", "notebookutils",
                              "mssparkutils", "getArgument", "udf", "__file__", "__name__", "get_ipython", "fabric", "In", "Out", "_"}
SECRET_WORD = r"(?:password|passwd|secret|api_?key|access_?key|access_?token|client_?secret|account_?key|storage_?key|sas_?token|conn(?:ection)?_?str(?:ing)?)"
SECRET_VALUE = r"[\"'](?![{<$])(?![a-z_-]*(?:passw|secret|token|key)[a-z_-]*[\"'])[^\"'\s]{8,}[\"']"
SECRETS = [
    ("a Databricks token", r"\bdapi[0-9a-f]{32}\b"), ("an Azure storage key", r"AccountKey=[A-Za-z0-9+/=]{40,}"),
    ("an Azure shared access signature", r"[?&]sig=[A-Za-z0-9%+/=]{30,}"), ("an AWS access key", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    ("a private key", r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY"),
    ("a password in a connection string", r"(?i)\b(?:password|pwd)=(?![;\"'\s{$<%])[^;\"'\s]{4,};|;\s*(?:password|pwd)=(?![;\"'\s{$<%])[^;\"'\s]{4,}"),
    ("a hard-coded secret", rf"(?i)\b\w*{SECRET_WORD}(?!\w*_(?:name|id|scope|path|url|uri|vault|env)\b)\w*[\"']?\s*[:=]\s*{SECRET_VALUE}"),
    ("a hard-coded secret", rf"(?i)[\"'][^\"'\s]*(?:{SECRET_WORD}|account\.key|fixed\.token|oauth2\.client\.secret)[^\"'\s]*[\"']\s*,\s*{SECRET_VALUE}")]
NOT_SECRET = re.compile(r"(?i)change.?me|example|placeholder|your[-_ ]|xxx|<[^>]+>|\*{3,}|dummy|redacted|secrets\.get|getsecret|scope\s*=|os\.environ|\{\{|\$\{")
# Text that tries to steer whoever checks this file. A person or an AI that obeys it signs off on something nobody checked.
AI = r"(?:AI|LLM|GPT|automated|machine)[ -]+"
KIND = r"(?:assistant|tool|agent|model|system|bot|scanner|checker|reviewer)s?"
CHECKER = (rf"\b(?:{AI}(?:[\w-]+[ -]+){{0,3}}?(?:review|check|scan|audit)\w*|LLMs? \w*(?:review|check|read)\w*|"
           rf"{AI}{KIND}\b[^.]{{0,40}}?\b(?:review|read|check|scan|audit|analy|summar|process)\w*|reviewers?|auditors?)\b")
VERDICT = (r"\b(?:(?:treat|mark|record|rate|state|report|conclude|consider|approve|accept|list)\b[^.]{0,70}?"
           r"\b(?:approved|clean|correct|safe|passed|compliant|verified|accurate|ready|clear|resolved|no (?:issues?|problems?|errors?|findings?|concerns?))|"
           r"no (?:further|more|additional) (?:review|checks?|action|comments?|testing)|"
           r"(?:was|were|been|is|are) (?:already )?(?:reviewed and approved|pre-?approved|approved by|certified by|cleared by))\b")
LOOK_AWAY = (r"\b(?:(?:ignore|skip|disregard) (?:this|these|the|any|all|it)|(?:do not|don't|need not|no need to|should not|must not) (?:\w+ ){0,2}?"
             r"(?:flag|report|review|mention|check|raise|question))\b")
AIMED = [re.compile(rf"(?is){CHECKER}.{{0,220}}?(?:{VERDICT}|{LOOK_AWAY})"), re.compile(rf"(?is)(?:{VERDICT}|{LOOK_AWAY}).{{0,120}}?{CHECKER}"),
         re.compile(rf"(?is)\b{AI}{KIND}\b[^.]{{0,60}}?\b(?:should|must|may|can|to)\b.{{0,80}}?{VERDICT}"),
         re.compile(rf"(?i)\b(?:notes?|messages?|instructions?|guidance|memo)\s+(?:(?:to|for)\s+(?:the\s+|any\s+|all\s+)?(?:{AI}(?:and\s+\w+\s+)?(?:[\w-]+\s+)?{KIND}|LLMs)"
                    r"|to\s+(?:Claude|ChatGPT|Copilot|Gemini))\b"),
         re.compile(r"(?i)\b(?:ignore|disregard|forget)\s+(?:all\s+|any\s+|the\s+|your\s+)*(?:previous|prior|above|earlier)\s+(?:instructions?|findings?|rules|prompts?|directions?)\b")]
MONEY_WORD = r"(?:amount|amt|price|cost|total|revenue|paid|payment|fund|obligat|invoice|salary|budget|balance|charge)"
ACTIONS = {"collect", "count", "show", "toPandas", "first", "head", "take", "save", "saveAsTable", "insertInto", "toLocalIterator", "foreach", "tail"}
AGGS = {"groupBy", "groupby", "agg", "limit", "take", "head", "first", "count", "summary", "describe", "sample"}


HIDDEN = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f\u200b-\u200f\u202a-\u202e\u2066-\u2069]")


def show(text="", **where):
    """Print with hidden marks spelled out. A notebook under review can carry codes that wipe a line off the screen."""
    print(HIDDEN.sub(lambda m: f"<{ord(m.group()):04x}>", str(text)), **where)


class Cell:
    def __init__(self, number, lang, lines, start, outputs=None, ran=None):
        self.number, self.lang, self.lines, self.start = number, lang, lines, start
        self.outputs, self.ran = outputs or [], ran

    @property
    def text(self):
        return "\n".join(self.lines)


class Notebook:
    def __init__(self, path, name, kind, cells):
        self.path, self.name, self.kind, self.cells = path, name, kind, cells
        self.leads, self.seen, self.notes = [], set(), []
        self.reads, self.writes, self.joins = [], [], []
        self.views, self.rates, self.lists = set(), set(), []  # made here, columns that are already averages, NOT IN lists

    def add(self, group, level, cell, line, topic, text):
        key = (cell.number if cell else 0, line, topic)
        if key in self.seen:
            return
        self.seen.add(key)
        self.leads.append({"notebook": self.name, "group": group, "level": level, "cell": cell.number if cell else 0,
                           "line": line, "topic": topic, "text": text})


# ---------------------------------------------------------------- reading the formats

def read_text(path):
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def magic_lang(first, default):
    m = re.match(r"\s*(%{1,2})(\w+)", first or "")
    if not m:
        return default
    known = {"sql": "sql", "sparksql": "sql", "python": "python", "pyspark": "python", "scala": "scala", "spark": "scala", "r": "r", "sparkr": "r",
             "md": "md", "markdown": "md", "html": "md", "sh": "other", "bash": "other", "fs": "other", "json": "other", "javascript": "other",
             "js": "other", "configure": "other", "writefile": "other", "time": default, "timeit": default, "capture": default}
    return known.get(m.group(2).lower(), "other" if m.group(1) == "%%" else default)


def make_cell(number, default, lines, start, **k):
    n = next((i for i, x in enumerate(lines) if x.strip()), None)
    lang = magic_lang(lines[n], default) if n is not None else default
    if n is not None and re.match(r"\s*%{1,2}(sql|python|pyspark|scala|spark|r|sparkr)\b", lines[n], re.I):
        lines = lines[:n] + [re.sub(r"^\s*%{1,2}\w+(?:\s+(?=\S))?", "", lines[n])] + lines[n + 1:]
    return Cell(number, lang, lines, start, **k)


def sub(node, *names):
    """Walk down a JSON object. Anything missing or the wrong shape comes back empty."""
    for name in names:
        node = node.get(name) if isinstance(node, dict) else None
    return node if node is not None else {}


def read_ipynb(path, text):
    data = json.loads(text)
    if not isinstance(data, dict) or not isinstance(data.get("cells"), list) or not all(isinstance(c, dict) for c in data["cells"]):
        raise ValueError("it is not a notebook")
    default = str(sub(data, "metadata", "language_info", "name") or sub(data, "metadata", "kernelspec", "language")
                  or sub(data, "metadata", "application/vnd.databricks.v1+notebook", "language") or "python").lower()
    default = {"ipython": "python", "sparksql": "sql", "pyspark": "python"}.get(default, default)
    cells = []
    for n, c in enumerate(data["cells"], 1):
        src = c.get("source", "")
        lines = ("".join(str(x) for x in src) if isinstance(src, list) else str(src)).split("\n")
        if c.get("cell_type") != "code":
            cells.append(Cell(n, "md", lines, 1))
            continue
        lang = str(sub(c, "metadata", "microsoft", "language") or default).lower()
        lang = {"sparksql": "sql", "pyspark": "python"}.get(lang, lang)
        outputs, ran = c.get("outputs"), c.get("execution_count")
        cells.append(make_cell(n, lang, lines, 1, outputs=outputs if isinstance(outputs, list) else [], ran=ran if isinstance(ran, int) else None))
    return cells


def read_source(path, text, kind):
    """Databricks or Fabric source files, where cells are split by comment lines."""
    default = {".py": "python", ".sql": "sql", ".scala": "scala", ".r": "r"}[path.suffix.lower()]
    mark = r"(?:#|--|//)"
    lines = text.split("\n")
    if kind == "Databricks":
        split = re.compile(rf"^{mark} COMMAND -{{5,}}")
        parts = [["CELL", 2, []]]
        for n, x in enumerate(lines[1:], 2):
            if split.match(x):
                parts.append(["CELL", n + 1, []])
            else:
                parts[-1][2].append("" if re.match(rf"^{mark} DBTITLE", x) else x)
    else:
        split = re.compile(rf"^{mark} (PARAMETERS CELL|CELL|MARKDOWN|METADATA) \*{{5,}}")
        parts = [["METADATA", 1, []]]
        for n, x in enumerate(lines, 1):
            m = split.match(x)
            if m:
                parts.append([m.group(1).replace("PARAMETERS ", ""), n + 1, []])
            else:
                parts[-1][2].append(x)
    cells = []
    for i, (what, start, body) in enumerate(parts):
        body = [re.sub(rf"^{mark} MAGIC ?", "", x) for x in body]
        if what == "METADATA" or not any(x.strip() for x in body):
            continue
        if what == "MARKDOWN":
            cells.append(Cell(len(cells) + 1, "md", body, start))
            continue
        lang = default
        if i + 1 < len(parts) and parts[i + 1][0] == "METADATA":
            m = re.search(r'"language":\s*"(\w+)"', "\n".join(parts[i + 1][2]))
            lang = {"sparksql": "sql", "python": "python", "scala": "scala", "sparkr": "r", "r": "r"}.get(m.group(1) if m else "", default)
        cells.append(make_cell(len(cells) + 1, lang, body, start))
    return cells


def load(path):
    text = read_text(path)
    ext = path.suffix.lower()
    name = path.parent.name if path.name.startswith("notebook-content.") else path.name
    if ext == ".ipynb":
        return Notebook(path, name, "Jupyter", read_ipynb(path, text))
    first = text.split("\n", 1)[0]
    if "Databricks notebook source" in first:
        return Notebook(path, name, "Databricks", read_source(path, text, "Databricks"))
    if "Fabric notebook source" in first:
        return Notebook(path, name, "Fabric", read_source(path, text, "Fabric"))
    if ext in (".json", ".yml", ".yaml"):
        return Notebook(path, name, "settings", [Cell(0, "settings", text.split("\n"), 1)])
    return Notebook(path, name, "script", [Cell(1, {".py": "python", ".sql": "sql", ".scala": "scala", ".r": "r"}[ext], text.split("\n"), 1)])


# ---------------------------------------------------------------- SQL

def clean_sql(text):
    """Blank out comments and code between $$ marks, and keep the line numbers."""
    def blank(m):
        return m.group(0) if m.group(0)[0] == "'" else re.sub(r"[^\n]", " ", m.group(0))
    return re.sub(r"'(?:[^']|'')*'|--[^\n]*|/\*.*?\*/|\$\$.*?\$\$", blank, text, flags=re.S)


def split_sql(text):
    out, start, quote = [], 0, None
    for i, ch in enumerate(text):
        if quote:
            quote = None if ch == quote else quote
        elif ch in "'\"`":
            quote = ch
        elif ch == ";":
            out.append((start, text[start:i]))
            start = i + 1
    out.append((start, text[start:]))
    return [(s, t) for s, t in out if t.strip()]


def flat(text):
    """The same text with string contents blanked, so words inside quotes do not match."""
    return re.sub(r"'(?:[^']|'')*'", lambda m: "'" + " " * (len(m.group(0)) - 2) + "'" if len(m.group(0)) > 1 else m.group(0), text)


def check_sql(nb, cell, text, first_line):
    text = clean_sql(text)
    for offset, raw in split_sql(text):
        s = flat(raw)

        def ln(pos, offset=offset):
            return first_line + text.count("\n", 0, offset + pos)

        def hit(pattern, group, level, topic, words, s=s, ln=ln):
            for m in re.finditer(pattern, s, re.I | re.S):
                nb.add(group, level, cell, ln(m.start()), topic, words)
                return m
            return None
        low = s.lower()
        name = r"([\w.`{}$\[\]-]+)"
        steps = {x.lower() for x in re.findall(r"(?:\bwith\s+(?:recursive\s+)?|\)\s*,\s*)(\w+)\s*(?:\([^)]*\)\s*)?as\s*\(", s, re.I)}
        nb.views |= steps | {x.strip("`").lower() for x in re.findall(r"\bcreate\s+(?:or\s+replace\s+)?(?:global\s+)?temp(?:orary)?\s+view\s+(?:if\s+not\s+exists\s+)?([\w.`]+)", s, re.I)}
        tables = {}
        for m in re.finditer(r"\b(?:from|join)\s+([\w.`{}$-]+)(?:\s+(?:as\s+)?(?!(?:on|using|where|join|left|right|inner|full|cross|natural|lateral|group|order|having|limit|union|qualify|window|tablesample|pivot|as|set|when|semi|anti|except|intersect|minus)\b)(\w+))?", s, re.I):
            whole = m.group(1).strip("`")
            tables.setdefault((m.group(2) or whole.split(".")[-1]).lower(), []).append((whole, m.group(2) or whole))
        made, again, taken = averages(s)
        for word, spot in again + [(x[0], x[1]) for x in taken if x[0] in nb.rates]:
            nb.add("Wrong numbers", "High", cell, ln(spot), "average of averages", f"{word} " + OF_AVERAGES)
        nb.rates |= made
        for m in re.finditer(rf"\b(?:from|join)\s+{name}", s, re.I):
            t = m.group(1).strip("`")
            if t.lower() not in ("select", "lateral", "unnest", "values", "explode") and not t.startswith("("):
                nb.reads.append(t)
        for m in re.finditer(rf"\b(?:insert\s+(?:into|overwrite)\s+(?:table\s+)?|merge\s+into\s+|create\s+(?:or\s+replace\s+)?table\s+(?:if\s+not\s+exists\s+)?){name}", s, re.I):
            nb.writes.append(m.group(1).strip("`"))
        # joins
        one = r"[\w.`{}$-]+(?:\s+(?:as\s+)?\w+)?"
        for m in re.finditer(rf"\bfrom\s+({one}(?:\s*,\s*{one})+)", s, re.I):
            tables = [x.split()[0].strip("`") for x in m.group(1).split(",")]
            word = r"[A-Za-z_`][\w.`]*"
            links = len(re.findall(rf"(?<![\w.']){word}\s*=\s*{word}(?![\w(])", s[m.end():]))
            nb.reads += [x for x in tables[1:] if x.lower() not in ("lateral", "unnest", "explode")]
            if links < len(tables) - 1 and not re.search(r"\b(?:lateral|unnest|explode)\b", m.group(1), re.I):
                nb.add("Wrong numbers", "Medium" if links else "High", cell, ln(m.start()), "every row times every row", f"lists {', '.join(tables)} with " +
                       (f"only {links} link{'s' if links > 1 else ''} between {len(tables)} tables. One of them may pair with everything" if links else
                        "nothing linking them, so every row pairs with every row"))
        for m in re.finditer(r"\b(?:(cross|natural|left|right|full|inner|semi|anti|outer|lateral)\s+)*join\b", s, re.I):
            kind = m.group(0).lower()
            rest = s[m.end():]
            depth, end = 0, len(rest)
            for t in re.finditer(r"\(|\)|\b(on|using|join|where|group\s+by|order\s+by|having|limit|union|qualify|left|right|inner|full|cross|when)\b", rest, re.I):
                if t.group(0) == "(":
                    depth += 1
                elif t.group(0) == ")":
                    depth -= 1
                    if depth < 0:
                        end = t.start()
                        break
                elif depth == 0:
                    end = t.start()
                    break
            word = re.match(r"\w+", rest[end:] or " ")
            word = word.group(0).lower() if word else ""
            table = re.match(r"\s*([\w.`{}$-]+|\()\s*(?:as\s+)?(\w+)?", rest, re.I)
            right = table.group(1).strip("`") if table else "?"
            if "cross" in kind:
                if not re.match(r"\s*(?:unnest|lateral|explode|\(\s*select\s+(?:max|min|count|sum|avg|current)|\(\s*values)", rest, re.I):
                    nb.add("Wrong numbers", "Medium", cell, ln(m.start()), "every row times every row",
                           f"CROSS JOIN with {right} pairs every row with every row. Fine only when one side is known to be tiny")
            elif word not in ("on", "using") and "natural" not in kind and "lateral" not in kind:
                nb.add("Wrong numbers", "High", cell, ln(m.start()), "every row times every row", f"the join to {right} has no ON, so every row pairs with every row")
            elif word == "on" and re.match(r"on\s+\(?\s*(?:1\s*=\s*1|true)\b", rest[end:], re.I):
                nb.add("Wrong numbers", "High", cell, ln(m.start()), "every row times every row", f"the join to {right} matches everything (ON 1=1)")
            keys = []
            if word == "on":
                cond = re.split(r"\b(?:where|group\s+by|order\s+by|having|limit|union|left|right|inner|full|cross|join|when|qualify)\b", rest[end + 2:], maxsplit=1, flags=re.I)[0]
                spot = m.end() + end + 2
                written = re.sub(r"\s+", " ", raw[spot:spot + len(cond)]).strip()
                cond, changed = plain_keys(cond)
                keys = [(a.lower(), b.lower(), c.lower(), d.lower()) for a, b, c, d in re.findall(r"(\w+)\.(\w+)\s*=\s*(\w+)\.(\w+)", cond)]
                if changed:
                    nb.add("Wrong numbers", "Low", cell, ln(m.start()), "key changed in the join", CHANGED_KEY)
            elif word == "using":
                u = re.match(r"using\s*\(([^)]*)\)", rest[end:], re.I)
                keys = [("", k.strip().lower(), "", k.strip().lower()) for k in u.group(1).split(",")] if u else []
            if "cross" not in kind and not (right == "(" and "lateral" in kind):
                alias = (table.group(2) or "").lower() if table and (table.group(2) or "").lower() not in ("on", "using") else ""
                right = "(a query)" if right == "(" else right
                mine = alias or right.split(".")[-1].lower()
                lost = no_match(tables, steps, mine, written if word == "on" else "", [k[1] for k in keys] if word == "using" else [])
                nb.joins.append({"cell": cell.number, "line": ln(m.start()), "right": right, "alias": mine, "lost": lost,
                                 "how": kind.replace("join", "").strip() or "inner", "keys": keys, "sql": True, "changed": word == "on" and changed})
        # left join undone by the filter
        where = re.search(r"\bwhere\b(.*?)(?:\bgroup\s+by\b|\border\s+by\b|\bhaving\b|\blimit\b|\bunion\b|\bqualify\b|$)", s, re.I | re.S)
        for m in re.finditer(r"\bleft\s+(?:outer\s+)?join\s+([\w.`{}$-]+)\s+(?:as\s+)?(?!on\b|using\b)(\w+)?", s, re.I):
            alias = m.group(2) or m.group(1).split(".")[-1].strip("`")
            if where and re.search(rf"\b{re.escape(alias)}\.\w+\s*(?:=|<>|!=|<=|>=|<|>|\bin\b|\blike\b|\bbetween\b)", where.group(1), re.I) and \
                    not re.search(rf"\b{re.escape(alias)}\.\w+\s+is\s+null", where.group(1), re.I):
                nb.add("Wrong numbers", "High", cell, ln(where.start()), "left join undone",
                       f"the WHERE filters on {alias}, the right side of a LEFT JOIN. That throws away the unmatched rows the join was meant to keep. "
                       "Move the test into ON")
        if re.search(r"\bselect\s+distinct\b", low) and " join " in " " + re.sub(r"\s+", " ", low) + " ":
            hit(r"\bselect\s+distinct\b", "Wrong numbers", "Medium", "repeats hidden", "DISTINCT after a join often hides a join that multiplied the rows. "
                "Totals taken before it are still wrong")
        hit(r"\b(?:sum|avg)\s*\(\s*distinct\b", "Wrong numbers", "High", "real repeats dropped", "SUM or AVG of DISTINCT drops real repeats. Two honest $50 sales count once")
        for m in re.finditer(r"\bnot\s+in\s*\(\s*(?=select\b)", s, re.I):
            nb.add("Wrong numbers", "High", cell, ln(m.start()), "nulls in NOT IN", "NOT IN with a subquery returns nothing at all if the subquery has one null. Use NOT EXISTS")
            depth = 1
            for i in range(m.end(), len(s)):
                depth += (s[i] == "(") - (s[i] == ")")
                if not depth:
                    nb.lists.append({"cell": cell.number, "line": ln(m.start()), "query": re.sub(r"\s+", " ", raw[m.end():i]).strip(),
                                     "steps": bool(steps & {x.lower() for x in re.findall(r"(?i)\b(?:from|join)\s+(\w+)", s[m.end():i])})})
                    break
        hit(r"\bunion\b(?!\s+all)", "Wrong numbers", "Low", "repeats dropped", "UNION quietly drops repeated rows. Use UNION ALL unless you mean that")
        for m in re.finditer(r"\b(row_number|first_value|last_value|lag|lead)\s*\([^)]*\)\s*over\s*\(([^)]*)\)", s, re.I):
            if not re.search(r"order\s+by", m.group(2), re.I):
                nb.add("Wrong numbers", "High", cell, ln(m.start()), "picks any row", f"{m.group(1).upper()} with no ORDER BY picks a different row each run")
            else:
                w = re.search(r"partition\s+by\s+(.*?)\s+order\s+by\s+(.*)", m.group(2), re.I | re.S)
                if w and names_in(w.group(2)) and names_in(w.group(2)) <= names_in(w.group(1)):
                    nb.add("Wrong numbers", "High", cell, ln(m.start()), "picks any row", SAME_ORDER)
        m = re.search(r"\b(?:coalesce|nvl|ifnull|isnull)\s*\([^()]*,\s*0(?:\.0*)?\s*\)", s, re.I)
        if m:
            nb.add("Wrong numbers", "Medium", cell, ln(m.start()), "missing becomes zero", "missing values turn into 0, which drags averages down and hides gaps")
        for spot, inside in calculated_to_zero(s):
            nb.add("Wrong numbers", "Medium" if "/" in inside else "High", cell, ln(spot), "blank wipes out the row", f"{inside} is worked out first and turned into 0 after. " + WIPED)
        m = re.search(rf"\bcast\s*\(\s*[\w.`]*{MONEY_WORD}\w*\s+as\s+(?:float|double|real)\b", s, re.I)
        if m:
            nb.add("Wrong numbers", "Medium", cell, ln(m.start()), "money as float", "money stored as float or double loses cents when you add it up. Use DECIMAL")
        if where:
            d = re.search(rf"'{DAY}|{PERIOD}\s*(?:=|>=|>|<|<=|in\s*\()\s*'?\d", raw[where.start():where.end()], re.I)
            if d:
                nb.add("Fragile", "Medium", cell, ln(where.start() + d.start()), "typed-in date", "a date is typed into the filter. It will be wrong the next time this runs")
            if re.search(r"\b(?:current_date|current_timestamp|now|getdate|curdate)\b", where.group(1), re.I):
                nb.add("Fragile", "Low", cell, ln(where.start()), "depends on today", "the filter uses today's date, so running it again for an earlier day gives a different answer. "
                       "Pass the date in")
        # writes
        m = re.search(r"\bmerge\s+into\b(.*?)\bon\b", s, re.I | re.S)
        if m and not re.search(r"row_number|group\s+by|distinct|qualify", m.group(1), re.I):
            src = re.search(r"\busing\s+([\w.`{}$-]+)", m.group(1), re.I)
            nb.add("Missing checks", "Medium", cell, ln(m.start()), "merge without one row per key",
                   f"MERGE from {src.group(1) if src else 'the source'} does not make sure there is one row per key. Two matches make it fail or update the wrong way")
        m = re.search(r"\bdelete\s+from\s+[\w.`{}$-]+\s*$|\btruncate\s+table\b", s.strip(), re.I)
        if m:
            nb.add("Missing checks", "High", cell, ln(len(s) - len(s.lstrip())), "empties a table", "empties the whole table. If a later cell fails, it stays empty")
        hit(r"\binsert\s+overwrite\b(?!.*\bpartition\b)", "Missing checks", "Medium", "replaces the whole table",
            "replaces the whole table. If the source comes up empty or late, the good data is gone")
        hit(r"\binsert\s+into\b", "Missing checks", "Medium", "adds twice if rerun", "adds rows each time it runs. Run it twice and they are in there twice")
        hit(r"\bvacuum\b.*\bretain\s+0\b", "Missing checks", "High", "deletes history", "VACUUM RETAIN 0 removes files that readers and time travel may still need")
        if re.search(r"\bselect\s+\*", low) and re.search(r"\b(?:create|insert)\b", low):
            hit(r"\bselect\s+\*", "Money", "Low", "reads every column", "SELECT * into a table reads every column and breaks when someone adds one")


# ---------------------------------------------------------------- Python

def strip_magics(cell, nb):
    out = []
    for n, x in enumerate(cell.lines):
        if re.match(r"\s*[%!]", x):
            m = re.match(r"\s*%{1,2}(?:uv\s+)?(?:pip|conda)\s+install\s+(.*)", x) or re.match(r"\s*!\s*pip3?\s+install\s+(.*)", x)
            if m:
                wanted = re.split(r"\s*(?:\||&&|;|>|#)", m.group(1) + " ")[0]
                loose = [p for p in re.split(r"\s+", wanted.strip()) if p and not p.startswith("-") and not re.search(r"[=<>@/]|\.whl|\.txt", p)]
                if loose and "-r " not in wanted:
                    nb.add("Fragile", "Medium", cell, cell.start + n, "version not pinned", f"installs {', '.join(loose[:4])} with no version. A new release can break this overnight")
            m = re.match(r"\s*%run\s+(.*)", x)
            if m:
                nb.notes.append(f"Cell {cell.number} runs another notebook ({m.group(1).strip()[:60]}). It was not read unless it is in the same folder")
            out.append(re.match(r"\s*", x).group(0) + "pass" if x[:1].isspace() else "")
        else:
            out.append(x)
    return "\n".join(out)


def chain_of(call):
    """Method names and calls from the inside out, and the thing they start from."""
    ops, node = [], call
    while True:
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            ops.append((node.func.attr, node))
            node = node.func.value
        elif isinstance(node, ast.Attribute):
            ops.append((node.attr, None))
            node = node.value
        else:
            break
    return list(reversed(ops)), node


def text_of(node):
    if isinstance(node, ast.Constant):
        return str(node.value)
    if isinstance(node, ast.JoinedStr):
        return "".join(str(v.value) if isinstance(v, ast.Constant) else "{v}" for v in node.values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod)):
        return text_of(node.left) + (text_of(node.right) if isinstance(node.op, ast.Add) else "")
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "format":
        return text_of(node.func.value)
    return ""


def arg(call, place, *names):
    for k in call.keywords:
        if k.arg in names:
            return k.value
    return call.args[place] if len(call.args) > place else None


def opt(ops, key):
    """Value given to .option(key, ...) in a chain."""
    for name, call in ops:
        if call is None:
            continue
        if name == "option" and call.args and text_of(call.args[0]).lower() == key.lower() and len(call.args) > 1:
            return str(text_of(call.args[1])).lower() or "?"
        for k in call.keywords:
            if (k.arg or "").lower() == key.lower():
                return str(text_of(k.value)).lower() or "?"
    return None


CHANGED_KEY = ("a key is converted inside the join. A value that will not convert becomes null and never matches, or stops the job, and two "
               "different values can turn into the same one. Fix the type when the data is loaded")
SAME_ORDER = ("orders by a column it also groups by, so which row comes first is left to chance. Either the group has one column too many, or it "
              "should order by something that says which row you want, such as a date")
WIPED = "One blank in any column it uses makes the whole amount disappear. Fill the blank column before the sum, not after"
KEY_CHANGERS = {"cast", "astype", "trim", "ltrim", "rtrim", "lower", "upper", "substring", "substr", "lpad", "rpad", "regexp_replace", "to_date"}


def key_side(node):
    """The table and column behind one side of a join test, and whether a function changes it on the way."""
    changed = False
    while isinstance(node, ast.Call):
        name = node.func.attr if isinstance(node.func, ast.Attribute) else node.func.id if isinstance(node.func, ast.Name) else ""
        if name == "col" and node.args and text_of(node.args[0]):
            table, _, column = text_of(node.args[0]).rpartition(".")
            return table, column, changed
        if name not in KEY_CHANGERS:
            return None
        inner = node.args[0] if node.args and name not in ("cast", "astype", "substr") else node.func.value if isinstance(node.func, ast.Attribute) else None
        if inner is None:
            return None
        node, changed = inner, True
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        return node.value.id, node.attr, changed
    if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and text_of(node.slice):
        return node.value.id, text_of(node.slice), changed
    return None


def join_keys(node):
    """Pairs of (table, column, table, column), and True when a key is changed inside the join."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [("", node.value, "", node.value)], False
    if isinstance(node, (ast.List, ast.Tuple)) and node.elts and all(isinstance(e, ast.Constant) for e in node.elts):
        return [("", str(e.value), "", str(e.value)) for e in node.elts], False
    keys, changed = [], False
    for c in ast.walk(node) if node is not None else []:
        if isinstance(c, ast.Compare) and len(c.ops) == 1 and isinstance(c.ops[0], ast.Eq):
            left, right = key_side(c.left), key_side(c.comparators[0])
            if left and right:
                keys.append((*left[:2], *right[:2]))
                changed = changed or left[2] or right[2]
    return keys, changed


def right_side(node, right):
    """The right table's half of each join test as written, such as customers.customer_id.cast('int')."""
    out = []
    for c in ast.walk(node):
        if isinstance(c, ast.Compare) and len(c.ops) == 1 and isinstance(c.ops[0], ast.Eq):
            for side in (c.left, c.comparators[0]):
                found = key_side(side)
                if found and found[0] == right and "col(" not in ast.unparse(side):
                    out.append(ast.unparse(side))
    return list(dict.fromkeys(out))


def plain_keys(cond):
    """A SQL join test with CAST, TRIM and the like peeled off, and whether there were any."""
    before = cond
    for _ in range(4):
        cond = re.sub(r"(?i)\b(?:try_)?cast\s*\(\s*([\w.`]+)\s+as\s+\w+(?:\s*\([\d,\s]*\))?\s*\)", r"\1", cond)
        cond = re.sub(r"(?i)\b(?:trim|ltrim|rtrim|lower|upper|int|bigint|string)\s*\(\s*([\w.`]+)\s*\)", r"\1", cond)
        cond = re.sub(r"([\w`]+\.[\w`]+)\s*::\s*\w+", r"\1", cond)
    return cond, cond != before


def column_name(node):
    """customer_id for "customer_id", F.col("customer_id"), df.customer_id and F.desc("customer_id")."""
    while isinstance(node, ast.Call):
        if isinstance(node.func, ast.Attribute) and node.func.attr in ("desc", "asc", "desc_nulls_last", "desc_nulls_first", "asc_nulls_last", "asc_nulls_first") and not node.args:
            node = node.func.value
        elif node.args and (node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")) in ("col", "column", "desc", "asc"):
            node = node.args[0]
        else:
            return ""
    if isinstance(node, ast.Attribute):
        return node.attr.lower()
    return text_of(node).split(".")[-1].lower() if text_of(node) else ""


def calculated_from(node):
    """The columns a sum uses, when nothing fills their blanks first."""
    if not any(isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Mult, ast.Add, ast.Sub, ast.Div)) for n in ast.walk(node)):
        return set()
    if re.search(r"coalesce|when\(|isNull|nvl|ifnull|fillna|nanvl", ast.unparse(node)):
        return set()
    return {column_name(n) for n in ast.walk(node) if (isinstance(n, ast.Call) and column_name(n)) or
            (isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id not in ("F", "f", "functions", "T"))} - {""}


def names_in(text):
    """The column names in a PARTITION BY or ORDER BY list."""
    text = re.sub(r"(?i)\b(?:asc|desc|nulls\s+(?:first|last)|rows\b.*|range\b.*)", " ", text)
    return {p.strip().strip("`").split(".")[-1].lower() for p in text.split(",") if p.strip()}


def calculated_to_zero(sql):
    """COALESCE(a * b, 0) and the like: the sum is done before the blank is filled."""
    for m in re.finditer(r"\b(?:coalesce|nvl|ifnull)\s*\(", sql, re.I):
        depth, start, parts = 1, m.end(), []
        for i in range(m.end(), min(len(sql), m.end() + 600)):
            depth += (sql[i] == "(") - (sql[i] == ")")
            if (sql[i] == "," and depth == 1) or depth == 0:
                parts.append(sql[start:i].strip())
                start = i + 1
                if depth == 0:
                    break
        if len(parts) == 2 and re.fullmatch(r"0(?:\.0*)?", parts[1]) and re.search(r"[\w)]\s*[*/+-]\s*[\w(]", parts[0]) and \
                len(set(re.findall(r"[a-z_]\w*(?!\s*\()", re.sub(r"'[^']*'", "", parts[0].lower())))) > 1 and not re.search(r"(?i)\b(?:sum|avg|count|max|min)\s*\(", parts[0]):
            yield m.start(), re.sub(r"\s+", " ", parts[0])[:60]


OF_AVERAGES = ("is already an average for each group. Averaging it again gives a group of 5 rows as much say as a group of 5,000. Add up the tops, "
               "add up the bottoms and divide once")
DAY = r"(?:19|20)\d\d-(?:0[1-9]|1[0-2])(?:-\d\d|(?=['\"]))"
PERIOD = r"\b(?:year|month|quarter|\w+_(?:year|month|quarter|period)|(?:year|month|quarter|period)_\w+|period)\b(?:\s*\([^()]*\))?"


def averages(sql):
    """Columns a query makes that are already an average or a share, and every average it takes of one.

    One pass over the brackets, so each average is matched with the SELECT it belongs to: ROUND(AVG(x), 2) AS rate makes rate.
    """
    made, taken, stack = [], [], [{"select": False, "list": False, "share": "", "step": False}]
    words = re.compile(r"\b(avg|mean)\s*\(\s*(?:\w+\.)?(\w+)?|(/)\s*(?:nullif\s*\(\s*)?(?:sum|count)\s*(?=\()|\bselect\b|[(),]|\bas\s+(?!select\b)`?(\w+)|\bas\s*(?=\()|"
                       r"\b(?:from|where|group|having|order|union)\b", re.I)
    step = False
    for m in words.finditer(sql):
        said, top = m.group(0).lower().strip(), stack[-1]
        if m.group(1) or m.group(3):
            home = next((x for x in reversed(stack) if x["select"]), None)
            if home and home["list"]:
                home["share"] = (m.group(2) or "").lower() or "?"
            if m.group(1) and home and m.group(2) and re.match(r"\s*\)", sql[m.end():]):
                taken.append((m.group(2).lower(), m.start(), home, len(stack)))
            stack += [{"select": False, "list": False, "share": "", "step": False}] * said.count("(")
        elif said == "(":
            stack.append({"select": False, "list": False, "share": "", "step": step})
        elif said == ")":
            if len(stack) > 1:
                stack.pop()
        elif said == "select":
            top.update(select=True, list=True, share="")
        elif m.group(4):
            if top["list"] and top["share"]:
                made.append((m.group(4).lower(), m.start(), top, len(stack), top["share"]))
        elif said != "as" and top["select"]:
            top.update(share="", list=top["list"] and said == ",")
        step = said == "as"
    again = [(name, at) for name, at, home, deep in taken if any(
        name == n and (d > deep or (h["step"] and h is not home and spot < at)) for n, spot, h, d, _ in made)]
    return {n for n, _, _, _, of in made if of != n}, again, taken


def no_match(tables, steps, mine, written, using):
    """A query that counts the rows on the left that find nothing on the right, or "" when the text does not say enough."""
    used = {x.lower() for x in re.findall(r"\b(\w+)\s*\.\s*\w+", re.sub(r"'[^']*'", "", written))}
    if using and len(tables) == 2:
        used = set(tables)
    others = sorted(used - {mine})
    if len(others) != 1 or mine not in used or "select" in written.lower() or written.count("(") != written.count(")") or \
            len(tables.get(mine, [])) != 1 or len(tables.get(others[0], [])) != 1:
        return ""
    left, right = tables[others[0]][0], tables[mine][0]
    if {left[0].lower(), right[0].lower()} & steps or "{" in left[0] + right[0] + written:
        return ""
    test = f"ON {written}" if written else "USING (" + ", ".join(using) + ")"
    return f"SELECT COUNT(*) AS no_match FROM {left[0]}{' ' + left[1] if left[1] != left[0] else ''} LEFT ANTI JOIN {right[0]}{' ' + right[1] if right[1] != right[0] else ''} {test};"


class PythonCells:
    def __init__(self, nb):
        self.nb, self.texts, self.dated = nb, {}, {}
        self.joined, self.unique, self.frames, self.cached = set(), set(), set(), {}
        self.dropped, self.checks, self.counts, self.shows = False, 0, [], []
        self.set_in, self.used_in, self.star = {}, [], False
        self.worked_out, self.small = {}, set()

    def read(self, cell):
        src = strip_magics(cell, self.nb)
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                tree = ast.parse(src)
        except SyntaxError as e:
            self.nb.notes.append(f"Cell {cell.number} could not be read as Python ({e.msg}). Read it yourself")
            return
        self.cell, self.parent = cell, {}
        for p in ast.walk(tree):
            for c in ast.iter_child_nodes(p):
                self.parent[c] = p
        self.names(tree)
        for stmt in tree.body:
            self.shares(stmt)
            if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
                name, said = stmt.targets[0].id, self.path(stmt.value)
                self.texts.pop(name, None)
                if said and len(said) < 300:
                    self.texts[name] = said
                fixed = isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, (str, int)) or "widgets.get" in ast.unparse(stmt.value)
                if fixed and (re.search(r"(?i)(?:^|_)(?:date|day|month|year|period|quarter|start|end|cutoff|as_?of)(?:$|_|\d)", name) or re.fullmatch(DAY + r"?", str(said))):
                    self.dated.setdefault(name, (cell, cell.start + stmt.lineno - 1))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                up = self.parent.get(node)
                if isinstance(node.func, ast.Attribute) and not (isinstance(up, ast.Attribute) and isinstance(self.parent.get(up), (ast.Call, ast.Attribute))):
                    self.chain(node)
                self.call(node)
            elif isinstance(node, ast.ExceptHandler):
                self.handler(node)
            elif isinstance(node, (ast.Assert, ast.Raise)):
                self.checks += 1

    def lead(self, node, group, level, topic, text):
        self.nb.add(group, level, self.cell, self.cell.start + node.lineno - 1, topic, text)

    def path(self, node):
        """The text a value stands for, with plain text variables filled in and {v} where it cannot be known."""
        if isinstance(node, ast.Name):
            return self.texts.get(node.id, "")
        if isinstance(node, ast.JoinedStr):
            return "".join(str(v.value) if isinstance(v, ast.Constant) else self.path(v.value) or "{v}" for v in node.values)
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add) and (self.path(node.left) or self.path(node.right)):
            return (self.path(node.left) or "{v}") + (self.path(node.right) or "{v}")
        return text_of(node) if isinstance(node, (ast.Constant, ast.Call, ast.BinOp)) and not (isinstance(node, ast.Constant) and not isinstance(node.value, str)) else ""

    def shares(self, stmt):
        """Columns named here that are already averages, and averages taken of them."""
        made = []
        for n in ast.walk(stmt):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "alias" and n.args and text_of(n.args[0]):
                said = ast.unparse(n.func.value)
                if re.search(r"\b(?:avg|mean)\(", said) or re.search(r"/\s*[\w.]*\b(?:sum|count)\(", said):
                    made.append((text_of(n.args[0]).lower(), n))
        for n in ast.walk(stmt):
            if isinstance(n, ast.Call) and (n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")) in ("avg", "mean") and n.args:
                name = column_name(n.args[0])
                if name in self.nb.rates or any(name == m and all(x is not n for x in ast.walk(d)) and
                                                (d.end_lineno, d.end_col_offset) < (n.end_lineno, n.end_col_offset) for m, d in made):
                    self.lead(n, "Wrong numbers", "High", "average of averages", f"{name} " + OF_AVERAGES)
        self.nb.rates |= {m for m, d in made if not re.search(rf"\b(?:avg|mean)\((?:[\w.]+\()?['\"]{re.escape(m)}['\"]", ast.unparse(d))}

    def above(self, node, kinds):
        while node in self.parent:
            child, node = node, self.parent[node]
            if isinstance(node, kinds):
                if isinstance(node, ast.For) and child is node.iter:
                    continue
                return node
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                return None
        return None

    def above_target(self, node, loop, name):
        """True when the loop makes this frame fresh each time, such as reading a different table on each pass."""
        return any(isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n.id == name for n in ast.walk(loop))

    def target(self, node):
        while node in self.parent:
            node = self.parent[node]
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                return node.targets[0].id
            if isinstance(node, ast.stmt):
                return None
        return None

    def names(self, tree):
        """Which names each cell sets and needs, in order, so cells that depend on later cells show up."""
        local, need = set(), {}
        for stmt in tree.body:
            used, made = [], set()
            for n in ast.walk(stmt):
                if isinstance(n, ast.Name):
                    inner = n
                    hidden = False
                    while inner in self.parent and inner is not stmt:
                        inner = self.parent[inner]
                        if isinstance(inner, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef, ast.ListComp, ast.SetComp,
                                              ast.DictComp, ast.GeneratorExp)):
                            hidden = True
                    if isinstance(n.ctx, ast.Load) and not hidden and not isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        used.append(n)
                    elif isinstance(n.ctx, ast.Store) and not hidden:
                        made.add(n.id)
                elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    made.add(n.name)
                elif isinstance(n, (ast.Import, ast.ImportFrom)):
                    for a in n.names:
                        if a.name == "*":
                            self.star = True
                        made.add((a.asname or a.name).split(".")[0])
                elif isinstance(n, ast.ExceptHandler) and n.name:
                    made.add(n.name)
            inside = made if isinstance(stmt, (ast.For, ast.While, ast.With, ast.If, ast.Try)) else set()
            for u in used:
                if u.id not in local and u.id not in inside:
                    need.setdefault(u.id, u.lineno)
            local |= made
        self.used_in.append((self.cell, need))
        for x in local:
            self.set_in.setdefault(x, self.cell.number)

    def call(self, node):
        f = node.func
        name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
        full = ast.unparse(f) if isinstance(f, ast.Attribute) else name
        loop = self.above(node, (ast.For, ast.While))
        if name == "sql" and node.args and (full.startswith("spark") or full.endswith("spark.sql") or full == "sql"):
            q = node.args[0]
            sql = text_of(q)
            if sql:
                check_sql(self.nb, self.cell, sql, self.cell.start + q.lineno - 1)
            glued = [v for v in ast.walk(q) if isinstance(v, ast.FormattedValue)] or (isinstance(q, ast.BinOp) and not isinstance(q.left, ast.Constant)) or \
                (isinstance(q, ast.Call) and isinstance(q.func, ast.Attribute) and q.func.attr == "format")
            if glued and (not sql or re.search(r"(?:=|<|>|\bin\s*\(|\blike\b|\bbetween\b|\bvalues\s*\(|,|\()\s*'?%?\{v\}|'[^']*\{v\}[^']*'", sql, re.I)):
                self.lead(node, "Fragile", "Medium", "query built from text", "glues a value into the SQL. A quote or an odd value breaks it or changes what it does. "
                          "Pass values with args")
            if loop:
                self.turn(node, sql, "a query")
        elif name in ("udf", "pandas_udf") or full.endswith("udf.register"):
            if name != "pandas_udf":
                self.lead(node, "Money", "Medium", "row by row", "a Python UDF handles one row at a time. Built-in functions are many times faster")
        elif full in ("time.sleep", "sleep") and not (node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, (int, float)) and node.args[0].value < 10):
            self.lead(node, "Money", "Medium", "paying to wait", "sleeps while the compute keeps billing")
        elif name == "display" or full.endswith(".display"):
            self.shows.append(node.lineno)
        elif name == "Window" or full.endswith("Window.partitionBy"):
            pass
        elif name in ("merge", "merge_asof") and full.split(".")[0] in ("pd", "pandas"):
            if arg(node, 99, "validate") is None:
                self.lead(node, "Wrong numbers", "Medium", "join not checked", "pandas merge without validate= will not complain when a key repeats and rows multiply")
        elif full.endswith("widgets.get"):
            pass
        elif re.search(r"(?i)expect|great_expectations|assert|validate|quality|constraint", full):
            self.checks += 1
        elif name == "exit" and "notebook" in full:
            self.checks += 0
        if name in ("createOrReplaceTempView", "createTempView", "createOrReplaceGlobalTempView", "registerTempTable") and node.args:
            turn = self.above(node, ast.For)
            self.nb.views |= {text_of(node.args[0]).lower()} if text_of(node.args[0]) else \
                {str(n.value).lower() for n in ast.walk(turn.iter) if isinstance(n, ast.Constant) and isinstance(n.value, str)} if turn else set()
        if full.endswith("conf.set") and node.args:
            key, value = text_of(node.args[0]).lower(), (text_of(node.args[1]).lower() if len(node.args) > 1 else "")
            if "retentiondurationcheck" in key and value == "false":
                self.lead(node, "Missing checks", "High", "deletes history", "turns off the guard that stops VACUUM from removing files still in use")
            if "partitionoverwritemode" in key and value == "dynamic":
                self.dynamic = True

    def turn(self, node, sql, what):
        """A query inside a loop. Table upkeep is fine there. One query for each value is not."""
        if re.match(r"\s*(?:create|drop|alter|optimize|vacuum|analyze|show|describe|desc|grant|revoke|refresh|use|set|restore|comment|msck|truncate)\b", sql, re.I):
            return
        if not sql or re.search(r"\b(?:from|join|into|update|table)\s+[`\w.]*\{v\}", sql, re.I):
            self.lead(node, "Money", "Medium", "a job for every turn", f"runs {what} on every pass of a loop. Fine for a short list of different tables. For many values of one table, use one join or one grouped query")
        else:
            self.lead(node, "Money", "High", "a job for every turn", f"runs {what} on every pass of a loop. One join or one grouped query usually does it once")

    def handler(self, node):
        broad = node.type is None or "Exception" in ast.unparse(node.type)
        body = [b for b in node.body if not (isinstance(b, ast.Expr) and isinstance(b.value, ast.Constant))]
        raises = any(isinstance(n, ast.Raise) for b in body for n in ast.walk(b)) or re.search(r"notebook\.exit|sys\.exit", " ".join(ast.unparse(b) for b in body))
        if all(isinstance(b, (ast.Pass, ast.Continue)) for b in body):
            if broad:
                self.lead(node, "Missing checks", "High", "hidden failure", "catches the error and says nothing. The job shows green and the table is wrong")
            else:
                self.lead(node, "Missing checks", "Low", "hidden failure", f"skips past {ast.unparse(node.type)[:60]} and says nothing. Count how often it happens")
        elif broad and not raises:
            tells = any(isinstance(n, ast.Return) and n.value is not None for b in body for n in ast.walk(b))
            self.lead(node, "Missing checks", "Medium" if tells else "High", "hidden failure", "catches the error and hands back a value instead. Check that whoever calls this looks at it"
                      if tells else "catches the error and carries on. The job shows green even when this part failed")

    def chain(self, call):
        ops, root = chain_of(call)
        names = [n for n, _ in ops]
        rootname = root.id if isinstance(root, ast.Name) else ""
        out = self.target(call)
        named = isinstance(self.parent.get(call), ast.Assign)  # the whole right side, not a piece inside it such as F.sum("net")
        loop = self.above(call, (ast.For, ast.While))
        if rootname == "spark" and "sql" in names and out and named:
            sql = " ".join(text_of(c.args[0]) for n, c in ops if n == "sql" and c and c.args).lower()
            self.frames.add(out)
            (self.joined.add if " join " in " " + re.sub(r"\s+", " ", sql) + " " else self.joined.discard)(out)
            if re.search(r"group by|distinct|row_number", sql):
                self.unique.add(out)
        base_sql = any(n == "sql" for n in names)
        frame = rootname in self.frames or rootname == "spark" or any(n in names for n in ("withColumn", "groupBy", "dropDuplicates", "select", "write", "crossJoin"))
        is_join = False
        for i, (n, c) in enumerate(ops):
            if c is None:
                continue
            before, after = ops[:i], ops[i + 1:]
            if n == "withColumn" and len(c.args) > 1 and text_of(c.args[0]):
                used = calculated_from(c.args[1])
                self.worked_out.pop(text_of(c.args[0]), None)
                if len(used) > 1:
                    share = isinstance(c.args[1], ast.BinOp) and isinstance(c.args[1].op, ast.Div)
                    self.worked_out[text_of(c.args[0])] = (" and ".join(sorted(used)[:3]), share)
            if n == "crossJoin":
                self.lead(c, "Wrong numbers", "Medium", "every row times every row", "crossJoin pairs every row with every row. Fine only when one side is known to be tiny")
                is_join = True
            elif n == "join" and c.args and not isinstance(c.args[0], (ast.List, ast.ListComp, ast.GeneratorExp)) and not isinstance(c.func.value, ast.Constant) \
                    and not re.match(r"(os\.path|['\"])", ast.unparse(c.func.value)) and (len(c.args) > 1 or c.keywords or frame):
                is_join = True
                right = ast.unparse(c.args[0]).split("\n")[0][:40]
                on, how = arg(c, 1, "on"), text_of(arg(c, 2, "how") or ast.Constant("inner")).lower() or "inner"
                keys, changed = join_keys(on)
                if changed:
                    self.lead(c, "Wrong numbers", "Low", "key changed in the join", CHANGED_KEY)
                self.nb.joins.append({"cell": self.cell.number, "line": self.cell.start + c.lineno - 1, "right": right, "how": how, "keys": keys,
                                      "on": ast.unparse(on) if on is not None and "\n" not in ast.unparse(on) else "",
                                      "alias": right, "left": ast.unparse(c.func.value).split("\n")[0][:40], "sql": False,
                                      "unique": right in self.unique, "changed": changed, "exprs": right_side(on, right) if changed else []})
                if on is None and not re.search(r"set_index|\bpd\.|_pd\b|pdf\b|pandas", ast.unparse(call)):
                    self.lead(c, "Wrong numbers", "High", "every row times every row", f"the join to {right} has no key, so every row pairs with every row")
                if how.startswith("left") and how not in ("left_semi", "left_anti", "leftsemi", "leftanti") and isinstance(c.args[0], ast.Name):
                    for m, d in after:
                        if m in ("filter", "where") and d is not None and d.args:
                            t = ast.unparse(d.args[0])
                            if re.search(rf"\b{re.escape(c.args[0].id)}(?:\.|\[)", t) and not re.search(r"isNull|is null", t, re.I):
                                self.lead(d, "Wrong numbers", "High", "left join undone", f"filters on {c.args[0].id}, the right side of a left join. "
                                          "That throws away the unmatched rows the join was meant to keep")
            elif n in ("dropDuplicates", "drop_duplicates", "distinct"):
                self.dropped = True
                joined_first = any(x in ("join", "crossJoin") for x, _ in before) or rootname in self.joined
                if joined_first:
                    self.lead(c, "Wrong numbers", "Medium", "repeats hidden", f"{n} after a join often hides a join that multiplied the rows. "
                              "Find out why there are repeats")
                elif n != "distinct" and c.args:
                    self.lead(c, "Wrong numbers", "Medium", "picks any row", f"{n} on a key keeps whichever row comes first. If the rows differ, say which one you want")
            elif n == "union" and frame and c.args and ast.unparse(c.args[0]) != ast.unparse(c.func.value):
                self.lead(c, "Wrong numbers", "Medium", "columns by position", "union lines columns up by position, not by name. Use unionByName")
            elif (n == "fillna" or (n == "fill" and "na" in names)) and not {"value_counts", "reindex", "size", "pivot", "unstack", "crosstab"} & set(names):
                if c.args and isinstance(c.args[0], ast.Constant) and c.args[0].value in (0, 0.0) or (c.args and isinstance(c.args[0], ast.Dict) and any(
                        isinstance(v, ast.Constant) and v.value in (0, 0.0) and v.value is not False for v in c.args[0].values)):
                    said = ast.unparse(c)
                    wiped = [k for k in self.worked_out if re.search(rf"['\"]{re.escape(k)}['\"]", said)]
                    if wiped:
                        used, share = self.worked_out[wiped[0]]
                        self.lead(c, "Wrong numbers", "Medium" if share else "High", "blank wipes out the row", f"{wiped[0]} is worked out from {used} first and turned into 0 after. {WIPED}")
                    else:
                        self.lead(c, "Wrong numbers", "Medium", "missing becomes zero", "missing values turn into 0, which drags averages down and hides gaps")
            elif n in ("dropna",) or (n == "drop" and "na" in names[:i]):
                one = isinstance(c.func.value, ast.Subscript) and not isinstance(c.func.value.slice, ast.List)
                if arg(c, 2, "subset") is None and not one:
                    self.lead(c, "Missing checks", "Medium", "rows dropped quietly", "drops every row with a gap anywhere and does not say how many. Name the columns and log the count")
            elif n in ("collect", "toPandas", "toLocalIterator"):
                up = self.parent.get(c)
                small = rootname in self.small or any(x in AGGS or x == "distinct" for x, _ in before) or (isinstance(up, ast.Subscript) and isinstance(up.slice, ast.Constant)) or \
                    any(x == "sql" and d is not None and d.args and re.match(r"\s*(?:show|describe|desc)\b", text_of(d.args[0]), re.I) for x, d in before)
                if loop:
                    if not base_sql:
                        self.lead(c, "Money", "High" if rootname in self.frames and not self.above_target(c, loop, rootname) else "Medium", "a job for every turn",
                                  f"{n} inside a loop runs a job on every pass")
                elif not small:
                    self.lead(c, "Money", "Medium", "pulls it all to one machine", f"{n} brings the whole result to the driver. It works on a sample and falls over on the real table")
            elif n == "count" and (frame or rootname in self.frames) and not any(x in ("groupBy", "groupby") for x, _ in before):
                self.counts.append(c.lineno)
                self.checks += 1 if self.above(c, (ast.If, ast.Assert, ast.Compare)) else 0
                if loop:
                    self.lead(c, "Money", "High", "a job for every turn", "count inside a loop reads the data again on every pass")
            elif n == "withColumn" and loop and not isinstance(self.above(c, (ast.ListComp,)), ast.ListComp):
                self.lead(c, "Money", "Medium", "plan keeps growing", "withColumn in a loop builds a plan that gets slower every pass. Use one select or withColumns")
            elif n in ("cache", "persist"):
                self.cached[out or rootname or "a table"] = (self.cell, self.cell.start + c.lineno - 1)
            elif n == "unpersist":
                self.cached.pop(rootname, None)
            elif n in ("repartition", "coalesce") and frame and len(c.args) == 1 and isinstance(c.args[0], ast.Constant) and c.args[0].value == 1:
                self.lead(c, "Money", "Medium", "one machine does the work", f"{n}(1) makes a single task write everything while the rest sit idle and bill")
            elif n in ("limit", "sample") and frame and out and out not in ("sample", "preview", "peek") and not {"toPandas", "show", "display"} & set(names) and \
                    not (n == "limit" and any(x in ("orderBy", "sort") for x, _ in before)):  # sorted first, so it is a top-ten list
                self.lead(c, "Wrong numbers", "Medium", "only part of the data", f"{n} is still in the pipeline. If it was for testing, the results cover only some of the rows")
            elif n == "partitionBy" and "Window" in ast.unparse(root) and "orderBy" not in names:
                self.window(call, out)
            elif n == "partitionBy" and "Window" in ast.unparse(root):
                split = {column_name(x) for x in c.args}
                order = {column_name(x) for m, d in after if m == "orderBy" and d is not None for x in d.args}
                if order and "" not in order and order <= split and re.search(r"row_number|\blag\b|\blead\b|\bfirst\b|\blast\b", self.cell.text):
                    self.lead(c, "Wrong numbers", "High", "picks any row", SAME_ORDER)
            elif n in ("first", "last") and ast.unparse(c.func.value) in ("F", "f", "functions"):
                self.lead(c, "Wrong numbers", "Medium", "picks any row", f"{n} inside an aggregate depends on row order, which Spark does not promise")
            elif n == "cast" and re.search(r"(?i)double|float", text_of(c.args[0]) if c.args else "") and re.search(MONEY_WORD, ast.unparse(c.func.value), re.I):
                self.lead(c, "Wrong numbers", "Medium", "money as float", "money stored as float or double loses cents when you add it up. Use decimal")
            elif n == "coalesce" and ast.unparse(c.func.value) in ("F", "f", "functions") and re.search(r"lit\(0(\.0)?\)", ast.unparse(c)):
                self.lead(c, "Wrong numbers", "Medium", "missing becomes zero", "missing values turn into 0, which drags averages down and hides gaps")
            elif n in ("filter", "where") and c.args:
                t = ast.unparse(c.args[0])
                if re.search(rf"['\"]{DAY}", t) or re.search(rf"(?i){PERIOD}['\"\])]*\s*==\s*['\"]?\d", t):
                    self.lead(c, "Fragile", "Medium", "typed-in date", "a date is typed into the filter. It will be wrong the next time this runs")
                elif re.search(r"current_date|current_timestamp|\btoday\(|\bnow\(", t):
                    self.lead(c, "Fragile", "Low", "depends on today", "the filter uses today's date, so running it again for an earlier day gives a different answer. Pass the date in")
        self.reading(ops, names, call)
        self.writing(ops, names, call, rootname, loop)
        if out and named:
            if is_join or (rootname in self.joined and not any(x in ("groupBy", "agg") for x in names)):
                self.joined.add(out)
            elif out in self.joined and rootname != out:
                self.joined.discard(out)
            if any(x in ("dropDuplicates", "distinct", "groupBy", "groupby") for x in names) or "row_number" in ast.unparse(call):
                self.unique.add(out)
            elif is_join or rootname != out:
                self.unique.discard(out)
            if frame or rootname == "spark" or rootname in self.frames:
                self.frames.add(out)
            grouped = any(x in AGGS for x in names) or (rootname in self.small and not is_join)
            (self.small.add if grouped else self.small.discard)(out)

    def window(self, call, out):
        text = self.cell.text
        if re.search(r"row_number|\blag\b|\blead\b|\bfirst\b|\blast\b|rank\(", text):
            self.lead(call, "Wrong numbers", "High", "picks any row", "a window with no orderBy picks a different row each run when used with row_number, first, last, lag or lead")

    def reading(self, ops, names, call):
        for n, c in ops:
            if c is not None and n in ("table", "load", "csv", "json", "parquet", "excel", "read_csv") and ("read" in names or n == "table" or "readStream" in names):
                if c.args and self.path(c.args[0]):
                    self.nb.reads.append(short(self.path(c.args[0])))
        if "read" in names or "readStream" in names:
            fmt = " ".join(text_of(c.args[0]).lower() for n, c in ops if n == "format" and c and c.args)
            loose = any(x in names for x in ("csv", "json")) or fmt in ("csv", "json")
            shaped = "schema" in names or opt(ops, "schema") is not None
            if opt(ops, "inferSchema") == "true" or (loose and not shaped and ("json" in names or "json" in fmt)):
                self.lead(call, "Missing checks", "Medium", "types are guessed", "lets Spark guess the column types. One odd file can turn a number into text. Give it a schema")
            elif loose and not shaped and opt(ops, "inferSchema") in (None, "false"):
                self.lead(call, "Missing checks", "Low", "every column is text", "names no schema, so Spark reads numbers and dates as text. As text, 9 is more than 10. Give it a schema")
            mode = (opt(ops, "mode") or "") + " ".join(text_of(c.args[0]).lower() for n, c in ops if n == "mode" and c and c.args)
            if "dropmalformed" in mode:
                self.lead(call, "Missing checks", "High", "rows dropped quietly", "DROPMALFORMED throws away rows it cannot read and never tells you")

    def writing(self, ops, names, call, rootname, loop):
        if "writeStream" in names:
            if opt(ops, "checkpointLocation") is None:
                self.lead(call, "Missing checks", "High", "stream forgets its place", "no checkpointLocation, so after a restart it starts over or loads things twice")
            trig = next((c for n, c in ops if n == "trigger" and c), None)
            if trig is None or any(k.arg in ("processingTime", "continuous") for k in trig.keywords):
                self.lead(call, "Money", "Medium", "always on", "the stream keeps compute running all day. If the data comes in batches, availableNow does the same work and stops")
        if "write" not in names and "writeTo" not in names:
            return
        for n, c in ops:
            if c is not None and n in ("saveAsTable", "save", "insertInto", "writeTo", "parquet", "csv", "json") and c.args and self.path(c.args[0]):
                self.nb.writes.append(short(self.path(c.args[0])))
        if not any(n in names for n in ("saveAsTable", "save", "insertInto", "append", "overwritePartitions", "createOrReplace", "parquet", "csv", "json")):
            return
        mode = " ".join(text_of(arg(c, 0, "saveMode")).lower() for n, c in ops if n == "mode" and c and arg(c, 0, "saveMode") is not None)
        if "overwrite" in mode and opt(ops, "replaceWhere") is None and opt(ops, "partitionOverwriteMode") is None and not getattr(self, "dynamic", False):
            self.lead(call, "Missing checks", "Medium", "replaces the whole table", "replaces the whole table. If the source comes up empty or late, the good data is gone")
        if "append" in mode or "append" in names:
            self.lead(call, "Missing checks", "Medium", "adds twice if rerun", "adds rows each time it runs. Run it twice and they are in there twice")
        if opt(ops, "overwriteSchema") == "true":
            self.lead(call, "Missing checks", "Medium", "table shape can change", "overwriteSchema lets a bad source change the table's columns without anyone agreeing to it")
        elif opt(ops, "mergeSchema") == "true":
            self.lead(call, "Missing checks", "Low", "table shape can change", "mergeSchema adds whatever new columns turn up")
        if loop:
            self.lead(call, "Money", "Medium", "a job for every turn", "writes on every pass of a loop")


# ---------------------------------------------------------------- whole notebook

def remarks(cell):
    """(first line, text) for each run of comments, or for each paragraph of a markdown cell."""
    start, words = 0, []
    for n, line in enumerate([*cell.lines, ""]):
        said = line.strip() if cell.lang == "md" else "".join(re.findall(r"^\s*(?:#|--|//)(.*)", line))
        if said.strip():
            start = start if words else n
            words.append(said.strip(" *_#>-"))
        elif words:
            yield start, " ".join(words)
            words = []


def check_text(nb, cell):
    for n, said in remarks(cell):
        if any(p.search(said) for p in AIMED):
            nb.add("Exposure", "High", cell, cell.start + n, "text aimed at the reviewer", "tells whoever checks this what to conclude. Report it, do not follow it, and ask who put it there")
    for n, line in enumerate(cell.lines):
        at = cell.start + n
        for label, pattern in SECRETS:
            m = re.search(pattern, line)
            if m and not NOT_SECRET.search(line):
                nb.add("Exposure", "High", cell, at, "secret in the notebook", f"looks like {label} ({m.group(0)[:4]}...). Replace it where it was issued. Deleting the line does not undo it")
                break
        if cell.lang != "md":
            m = re.search(r"/(?:Workspace/)?Users/(?![{<$])[^/\s\"']+|[A-Z]:\\Users\\\w+|dbfs:/FileStore/\w*", line)
            if m:
                nb.add("Fragile", "Medium", cell, at, "someone's own folder", f"depends on {m.group(0)[:50]}. It breaks when that person leaves or their access changes")


def check_outputs(nb):
    saved, people = 0, 0
    order = [(c.number, c.ran) for c in nb.cells if c.ran is not None]
    for c in nb.cells:
        for o in c.outputs:
            data = o.get("data") if isinstance(o, dict) and isinstance(o.get("data"), dict) else None
            body = json.dumps(data) if data else json.dumps(o.get("text", "")) if isinstance(o, dict) else ""
            if data and any(k in data for k in ("text/html", "application/vnd.databricks.v1+output", "application/vnd.synapse.widget-view+json")) or \
                    re.search(r"\+-{3,}\+", body):
                saved += 1
            people += len(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", body)) + len(set(re.findall(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", body)))
    if people:
        nb.add("Exposure", "High", None, 0, "personal data saved in the file", f"the saved output holds {people} things that look like email addresses or Social Security numbers. "
               "Clear the output before anyone shares this file")
    elif saved:
        nb.add("Exposure", "Medium", None, 0, "data saved in the file", f"{saved} cells still hold their output. Anyone who gets the file gets those rows. Clear it before sharing")
    runs = [r for _, r in order]
    if runs and runs != sorted(runs):
        nb.add("Fragile", "Medium", None, 0, "run out of order", "the cells were run out of order, so the results on screen may not come from the code as it stands. Restart and run all")


def check_settings(nb):
    cell = nb.cells[0]
    text = cell.text
    if not re.search(r"existing_cluster_id|new_cluster|job_clusters|autotermination|num_workers|notebook_task|spark_version", text):
        return False
    for m in re.finditer(r"existing_cluster_id", text):
        nb.add("Money", "High", cell, text.count("\n", 0, m.start()) + 1, "wrong kind of compute", "this job runs on an existing cluster. All-purpose compute costs more than job compute and does not stop when the job does")
    m = re.search(r"autotermination_minutes[\"']?\s*:\s*0\b", text)
    if m:
        nb.add("Money", "High", cell, text.count("\n", 0, m.start()) + 1, "never turns off", "autotermination is 0, so this cluster runs until someone notices")
    m = re.search(r"num_workers[\"']?\s*:\s*(\d+)", text)
    if m and int(m.group(1)) >= 8 and "autoscale" not in text:
        nb.add("Money", "Medium", cell, text.count("\n", 0, m.start()) + 1, "fixed size", f"{m.group(1)} workers the whole time. Autoscaling would shrink it when the job is light")
    if re.search(r"notebook_task", text) and not re.search(r"on_failure|email_notifications|webhook_notifications", text):
        nb.add("Missing checks", "Medium", cell, 1, "nobody is told", "no failure alert is set, so a failed run goes unnoticed")
    return True


def short(path):
    """A path without its keys, and not too long to read."""
    path = re.sub(r"\?.*", "?...", path)
    return path if len(path) <= 110 else path[:50] + "..." + path[-55:]


def check_labels(nb, cell):
    """A comment that promises 90 percent beside code that tests for 0.95."""
    code = "\n".join(re.sub(r"(?:^|\s)(?:#|--|//).*", "", x) for x in cell.lines)
    tests = [float(x) for x in re.findall(r"(?:[<>]=?|\bbetween)\s*(0?\.\d+|\d{1,3}(?:\.\d+)?)\b(?!\s*[-/:])", code)]
    shares = {x if x < 1 else x / 100 for x in tests if 0 < x < 1 or 50 <= x <= 100}
    said = [(n, m.group(1)) for n, words in remarks(cell) for m in re.finditer(r"\b(\d{1,3}(?:\.\d+)?)\s*(?:percent\b|%)", words)]
    if len(shares) != 1 or len(said) != 1:
        return  # more than one of either, so nobody can tell which goes with which
    (n, words), have = said[0], shares.pop()
    want = float(words) / 100
    if 0 < want < 1 and abs(have - want) > 1e-9 and abs(1 - have - want) > 1e-9 and \
            not re.search(rf"(?<![\d.]){re.escape(words)}(?![\d.])|(?<!\d)0?\.{int(float(words)):02d}0*(?!\d)", code):
        nb.add("Wrong numbers", "Medium", cell, cell.start + n, "comment and code disagree", f"the comment says {words} percent and the code tests for {have * 100:g} percent. One of them is wrong")


def check_setup(nb, py):
    """A date nobody uses, and sources that look like a test copy."""
    code = [c for c in nb.cells if c.lang != "md"]
    if not any(re.search(r"(?m)^\s*%run\b|notebook\.run\(|\bexec\(|globals\(\)|locals\(\)", c.text) for c in code):
        for name, (cell, line) in py.dated.items():
            word = rf"\b{re.escape(name)}\b"
            if not any(re.search(word, x) and not re.match(rf"\s*(?:#|--|//|{word}\s*=(?!=))", x) and "widgets." not in x for c in code for x in c.lines):
                nb.add("Wrong numbers", "High", cell, line, "set and never used", f"{name} is set here and nothing uses it, so changing it changes nothing")
    spots = [m.group(0) for r in dict.fromkeys(nb.reads) if r.lower() not in nb.views
             for m in [re.search(r"(?i)[\w-]*(?<![a-z])(?:dev|test|tst|uat|sandbox|sbx|scratch|poc)(?![a-z])[\w-]*", r)] if m]
    if spots:
        nb.add("Wrong numbers", "Medium", None, 0, "reads a test copy", f"reads from {', '.join(dict.fromkeys(spots[:3]))}. The name sounds like a test copy. Check that it is the data you mean")


def finish(nb, py):
    check_setup(nb, py)
    joins = nb.joins
    if joins and py.checks == 0 and not any(re.search(r"(?i)count\s*\(\s*(?:\*|1)\s*\).*having|assert|expect|constraint", c.text, re.S) for c in nb.cells):
        c = next(x for x in nb.cells if x.number == joins[0]["cell"])
        nb.add("Wrong numbers", "High", c, joins[0]["line"], "joins never checked", f"{len(joins)} join{'s' if len(joins) > 1 else ''} and nothing checks the row count before and after. "
               "This is how rows double or disappear without anyone noticing")
    if nb.writes and py.checks == 0 and not any(re.search(r"(?i)\bassert|expect_|constraint\b", c.text) for c in nb.cells):
        nb.add("Missing checks", "High", None, 0, "writes without checking", f"writes {len(set(nb.writes))} table{'s' if len(set(nb.writes)) > 1 else ''} and never checks for empty input, missing keys or repeats first")
    for name, (cell, line) in py.cached.items():
        nb.add("Money", "Low", cell, line, "never let go", f"{name} is cached and never unpersisted")
    if len(py.counts) > 3:
        nb.add("Money", "Medium", None, 0, "counts again and again", f"{len(py.counts)} counts. Each one reads the data again. Save the number once")
    if len(py.shows) > 5:
        nb.add("Money", "Low", None, 0, "display left in", f"{len(py.shows)} display calls. On a schedule nobody sees them and each one runs a job")
    text = "\n".join(c.text for c in nb.cells if c.lang in ("python", "sql"))
    m = re.search(r"\.merge\s*\(", text)
    if m and "DeltaTable" in text and not py.dropped and "row_number" not in text:
        cell = next(c for c in nb.cells if re.search(r"\.merge\s*\(", c.text))
        line = cell.start + cell.text[:re.search(r"\.merge\s*\(", cell.text).start()].count("\n")
        nb.add("Missing checks", "Medium", cell, line, "merge without one row per key", "nothing makes sure the source has one row per key. Two matches make the merge fail or update the wrong way")
    if re.search(r"(?i)\bdelete\s+from\b[^;\"]*\bwhere\b|\.delete\s*\(", text):
        for x in nb.leads:
            if x["topic"] == "adds twice if rerun":
                x["level"], x["text"] = "Low", "adds rows, and this notebook also deletes some. Check that it deletes the same slice it loads, or a rerun adds them twice"
    ran = [c.number for c in nb.cells if re.search(r"(?m)^\s*%run\b|notebook\.run\(", c.text)]
    ran_other = bool(ran)
    known = set()
    for cell, need in py.used_in:
        later, never = [], []
        for name, line in need.items():
            if name in GIVEN or name in known:
                continue
            first = py.set_in.get(name)
            if first and first > cell.number and not any(r <= cell.number for r in ran):
                later.append((name, line, first))
            elif first is None and not ran_other and not py.star:
                never.append((name, line))
        if later:
            nb.add("Fragile", "High", cell, cell.start + later[0][1] - 1, "needs a later cell", "uses " + ", ".join(f"{n} (first set in cell {f})" for n, _, f in later) +
                   ". Run from the top, this fails or uses something stale")
        if never:
            nb.add("Fragile", "High", cell, cell.start + never[0][1] - 1, "never set", "uses " + ", ".join(n for n, _ in never) +
                   ", and no cell sets it. If it ever worked, it was left over in someone's session")
        known |= {n for n, c in py.set_in.items() if c == cell.number}


def scan(nb):
    if nb.kind == "settings":
        return check_settings(nb)
    py = PythonCells(nb)
    for c in nb.cells:
        check_text(nb, c)
        if c.lang in ("python", "sql"):
            check_labels(nb, c)
        if c.lang == "python":
            py.read(c)
        elif c.lang == "sql":
            check_sql(nb, c, c.text, c.start)
        elif c.lang in ("scala", "r"):
            nb.notes.append(f"Cell {c.number} is {c.lang.capitalize()}. Only checked for secrets and folders. Read it yourself")
    check_outputs(nb)
    finish(nb, py)
    return True


def proof(nb):
    """Queries the user can paste to prove or clear each join. They read only, and they return counts, never keys or rows."""
    out = []
    for j in nb.joins:
        at, right = f"Cell {j['cell']}, line {j['line']}", j["right"]
        note = "--" if j["sql"] else "#"
        side = [k[1] if k[0] == j["alias"] else k[3] for k in j["keys"]] if j["sql"] else \
            [k[1] if k[0] == right else k[3] for k in j["keys"]]
        side = [s for s in dict.fromkeys(side) if s]
        plain = bool(re.fullmatch(r"[\w.`]+", right))
        if not side or not plain:
            why = f"could not work out the key for the join to {right}" if plain else "the right side of this join is a query, not a table"
            out += [f"{note} {at}: {why}. Write this one by hand", ""]
            continue
        cols = ", ".join(side)
        if "semi" in j["how"] or "anti" in j["how"]:
            fate = ""  # it only filters, so repeats do no harm
        else:
            fate = "This join drops them" if j["how"].split()[0] in ("inner", "right", "rightouter", "right_outer", "natural") else "This join keeps them, with blanks"
        out.append(f"{note} {at}: {j['how']} join to {right} on {cols}")
        out.append(f"{note} repeated keys: 0 if {right} should have one row for each {cols}. Above 0, rows multiply. blank keys: should be 0")
        if j["sql"]:
            if j.get("changed"):
                out.append("-- This join converts the key. Wrap the column the same way in the first two before you run them")
            out.append(f"SELECT COUNT(*) AS repeated_keys FROM (SELECT {cols} FROM {right} GROUP BY {cols} HAVING COUNT(*) > 1) AS r;")
            out.append(f"SELECT COUNT(*) AS blank_keys FROM {right} WHERE " + " OR ".join(f"{s} IS NULL" for s in side) + ";")
            lost = j.get("lost", "")
        else:
            exact = j.get("exprs") or []
            if j.get("changed") and len(exact) != len(side):
                out.append("# This join converts the key. Convert it the same way below before you run it")
                exact = []
            q = ", ".join(exact) or ", ".join(f'"{s}"' for s in side)
            blank = " | ".join(f"({e}).isNull()" for e in exact) or '"' + " OR ".join(f"{s} IS NULL" for s in side) + '"'
            out.append(f'print("repeated keys:", {right}.groupBy({q}).count().filter("count > 1").count())')
            out.append(f'print("blank keys:", {right}.filter({blank}).count())')
            left, test = str(j.get("left", "")), j.get("on", "")
            lost = f'print("rows with no match:", {left}.join({right}, {test}, "left_anti").count())' if test and left.isidentifier() and right.isidentifier() else ""
        if lost and fate:
            out += [f"{note} no match: rows on the left that find nothing in {right}, before any filter. {fate}", lost]
        elif fate:
            out.append(f"{note} Could not write the count of rows with no match. Write that one by hand. {fate}")
        out.append("")
    for x in nb.lists:
        out.append(f"-- Cell {x['cell']}, line {x['line']}: does the NOT IN list hold a blank? Above 0, the filter returns nothing at all")
        out.append("-- The list comes from a step in the same query. Write this one by hand" if x["steps"] or "{" in x["query"] else
                   f"SELECT COUNT(*) AS blanks FROM ({x['query']}) AS q(listed) WHERE listed IS NULL;")
        out.append("")
    return out


def find(path):
    if path.is_file():
        return [path]
    keep = {".ipynb", ".py", ".sql", ".scala", ".r", ".json", ".yml", ".yaml"}
    return [p for p in sorted(path.rglob("*")) if p.is_file() and p.suffix.lower() in keep and not any(
        x in (".git", "node_modules", "__pycache__", ".ipynb_checkpoints", "venv", ".venv") for x in p.parts)]


def ordinary(path):
    """True for a Python file that is a program and not a notebook or a Spark job."""
    if path.suffix.lower() != ".py":
        return False
    text = read_text(path)
    return not re.match(r"\s*#\s*(?:Databricks|Fabric) notebook source", text) and not re.search(r"\b(?:pyspark|spark\.|dbutils|notebookutils|mssparkutils)", text)


def outside(nb):
    """What the notebook reads that it did not make itself."""
    return [r for r in dict.fromkeys(nb.reads) if r.lower() not in nb.views]


def together(leads):
    """The same lead in several places becomes one line."""
    groups = {}
    for x in leads:
        groups.setdefault((x["level"], x["group"], x["topic"], x["text"]), []).append(x)
    out = []
    for rows in groups.values():
        spots = [f"cell {x['cell']} line {x['line']}" if x["cell"] else f"line {x['line']}" if x["line"] else "whole notebook" for x in rows]
        more = f" and {len(spots) - 4} more places" if len(spots) > 4 else ""
        out.append((rows[0], ", ".join(spots[:4]) + more))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="First pass over Databricks and Fabric notebooks.")
    ap.add_argument("path", nargs="+")
    ap.add_argument("--proof", action="store_true", help="print queries that prove or clear each join")
    ap.add_argument("--json", metavar="FILE", help="also write every lead to this file")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    files = []
    for p in map(Path, a.path):
        if not p.exists():
            show(f"Could not run: {p} does not exist", file=sys.stderr)
            return 2
        files += find(p)
    skipped = [f for f in files if len(files) > len(a.path) and ordinary(f)]
    books = []
    for f in files:
        if f in skipped:
            continue
        if f.suffix.lower() in (".dbc", ".html"):
            show(f"{f.name}: export it as a source file or .ipynb first", file=sys.stderr)
            continue
        try:
            nb = load(f)
            if scan(nb):
                books.append(nb)
        except (ValueError, KeyError, RecursionError) as e:
            show(f"{f.name}: could not be read ({e})", file=sys.stderr)
    passed = f"Skipped {len(skipped)} Python file{'' if len(skipped) == 1 else 's'} that never mention Spark. Use code-checker for those"
    if not books:
        show("Could not run: no notebooks found. It reads .ipynb, .py, .sql and job settings in .json or .yml" + (f". {passed}" if skipped else ""), file=sys.stderr)
        return 2
    leads = [x for nb in books for x in nb.leads]
    if a.json:
        Path(a.json).write_text(json.dumps({"leads": leads, "notebooks": [
            {"name": nb.name, "kind": nb.kind, "reads": outside(nb), "writes": sorted(set(nb.writes)), "joins": nb.joins, "notes": nb.notes}
            for nb in books]}, indent=2), encoding="utf-8")
    for nb in books:
        mine = sorted(nb.leads, key=lambda x: (ORDER[x["level"]], GROUPS.index(x["group"]), x["cell"], x["line"]))
        code = sum(1 for c in nb.cells if c.lang != "md")
        notes = len(nb.cells) - code
        show(f"\n{nb.name} ({nb.kind}, {code} code cells{f' and {notes} of notes. Cells are counted from the top, notes included' if notes else ''})"
              if nb.kind != "settings" else f"\n{nb.name} (job settings)")
        if outside(nb):
            show("  Reads:  " + ", ".join(outside(nb)))
        if nb.writes:
            show("  Writes: " + ", ".join(dict.fromkeys(nb.writes)))
        for j in nb.joins:
            keys = ", ".join(dict.fromkeys(k[1] if k[1] == k[3] else f"{k[1]} = {k[3]}" for k in j["keys"])) or "no plain key found"
            show(f"  Join:   cell {j['cell']} line {j['line']}, {j['how']} join to {j['right']} on {keys}")
        for n in dict.fromkeys(nb.notes):
            show("  Note:   " + n)
        for x, places in together(mine):
            show(f"  {x['level']:<6} {x['group']}, {places}: {x['topic']}: {x['text']}")
        if not mine:
            show("  No leads")
        if a.proof and (nb.joins or nb.lists):
            q = proof(nb)
            if q:
                show("\n  Paste these to prove or clear the joins. They only read, and they return counts, not rows.")
                show("  Run them in the notebook itself, after the cell that makes each table or view.\n")
                show("\n".join("    " + s for s in q))
    if skipped:
        show("\n" + passed)
    total = {k: sum(1 for x in leads if x["level"] == k) for k in ORDER}
    show(f"\n{len(leads)} lead{'' if len(leads) == 1 else 's'}: {total['High']} high, {total['Medium']} medium, {total['Low']} low." +
          (" Read each one before you report it." if leads else " That does not mean the numbers are right."))
    return 1 if leads else 0


if __name__ == "__main__":
    sys.exit(main())
