#!/usr/bin/env python3
"""First pass over code: find the places worth reading closely.

  python check_code.py path/to/project
  python check_code.py path/to/project --changed main     only lines changed since the main branch
  python check_code.py path/to/project --online           also ask PyPI and npm whether packages exist
  python check_code.py path/to/project --run-tests        also run the project's tests
  python check_code.py path/to/project --json leads.json

By default it only reads. It does not run the project's code or load its settings files, and it sends nothing out.
  --run-tests  runs the project's own code. Use it only on code you trust or inside a sandbox.
  --online     sends the names of the packages the code uses to pypi.org and npmjs.org. Private package names count.

It uses ruff, mypy, bandit, shellcheck and tsc (from TypeScript) when they are installed and says which ones it could not run.

What it prints are leads. Read the code before you call any of them a bug.

Exit code: 0 no leads, 1 leads found or a test failed, 2 could not run.
Needs Python 3.9 or later and nothing else.
"""
import argparse
import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "venv", ".venv", "env", "__pycache__", "dist", "build", ".tox", ".nox",
             ".mypy_cache", ".ruff_cache", ".pytest_cache", "site-packages", "vendor", ".next", "target", ".idea", ".vscode"}
LANG = {".py": "Python", ".pyw": "Python", ".js": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
        ".jsx": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript", ".mts": "TypeScript", ".cts": "TypeScript", ".sh": "Shell", ".bash": "Shell", ".sql": "SQL",
        ".java": "Java", ".cs": "C#", ".go": "Go", ".rs": "Rust", ".c": "C", ".h": "C", ".cpp": "C++", ".cc": "C++",
        ".hpp": "C++", ".rb": "Ruby", ".php": "PHP", ".kt": "Kotlin", ".swift": "Swift", ".scala": "Scala", ".r": "R",
        ".ps1": "PowerShell", ".m": "MATLAB", ".tf": "Terraform"}
TEXT = {".yml", ".yaml", ".json", ".toml", ".ini", ".cfg", ".env", ".conf", ".properties", ".xml", ".txt", ".md", ".html"}
JS_ENDS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".mts", ".cts"}
PAGES = {".html", ".htm", ".vue", ".svelte", ".astro", ".ejs", ".hbs", ".handlebars", ".njk", ".jinja", ".jinja2", ".j2", ".cshtml", ".erb", ".jsp"}
NOT_CODE = set(".png .jpg .jpeg .gif .webp .ico .svg .bmp .tif .tiff .avif .pdf .doc .docx .xls .xlsx .ppt .pptx .zip .gz .tar .tgz .bz2 .xz .7z .whl .woff .woff2 .ttf .otf "
               ".eot .mp3 .mp4 .wav .ogg .mov .avi .webm .csv .tsv .parquet .avro .orc .db .sqlite .sqlite3 .log .css .scss .sass .less .lock .map .pyc .pyi .so .dll .dylib .exe .o .a "
               ".lib .class .jar .bin .dat .npy .npz .pkl .pickle .h5 .onnx .pt .pth .ckpt .safetensors .po .mo .pot .rst .adoc .tex .bib .snap .patch .diff .sum .mod .pem .crt .key "
               ".example .sample .template .bak .orig .in .tmpl .typed .mdx".split())
LOCKS = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "pipfile.lock", "cargo.lock", "uv.lock"}
MAX_BYTES = 1_500_000
ORDER = {"High": 0, "Medium": 1, "Low": 2}

IMPORT_TO_PACKAGE = {
    "yaml": "pyyaml", "cv2": "opencv-python", "pil": "pillow", "sklearn": "scikit-learn", "bs4": "beautifulsoup4",
    "dotenv": "python-dotenv", "dateutil": "python-dateutil", "jwt": "pyjwt", "jose": "python-jose", "docx": "python-docx",
    "pptx": "python-pptx", "magic": "python-magic", "serial": "pyserial", "usb": "pyusb", "crypto": "pycryptodome",
    "openssl": "pyopenssl", "mysqldb": "mysqlclient", "psycopg2": "psycopg2-binary", "win32com": "pywin32", "fitz": "pymupdf",
    "skimage": "scikit-image", "attr": "attrs", "pkg_resources": "setuptools", "github": "pygithub", "git": "gitpython",
    "telegram": "python-telegram-bot", "slugify": "python-slugify", "multipart": "python-multipart", "zmq": "pyzmq",
    "faiss": "faiss-cpu", "flask_cors": "flask-cors", "flask_sqlalchemy": "flask-sqlalchemy", "rest_framework":
    "djangorestframework", "corsheaders": "django-cors-headers", "environ": "django-environ", "ruamel": "ruamel.yaml",
    "kafka": "kafka-python", "nacl": "pynacl", "ldap": "python-ldap", "snowflake": "snowflake-connector-python",
    "airflow": "apache-airflow", "delta": "delta-spark", "azure": "azure-core", "tensorboardx": "tensorboardx"}

WELL_KNOWN = {
    "pypi": set("requests numpy pandas scipy flask django fastapi pydantic sqlalchemy boto3 botocore urllib3 aiohttp httpx pytest pillow openai "
                "anthropic langchain transformers tensorflow pytorch torch matplotlib seaborn plotly streamlit cryptography paramiko selenium "
                "playwright beautifulsoup4 python-dotenv pyyaml redis celery psycopg2 pymongo setuptools colorama tqdm click jinja2 uvicorn "
                "gunicorn scikit-learn opencv-python openpyxl pyspark databricks-sdk".split()),
    "npm": set("react react-dom express lodash axios chalk commander webpack typescript eslint jest vite next dotenv moment uuid classnames "
               "mongoose sequelize socket.io puppeteer playwright prettier rollup nodemon cors body-parser jsonwebtoken bcrypt openai zod "
               "tailwindcss cross-env electron".split())}
ALSO_REAL = {"preact", "tslint", "torchx", "aredis"}  # one letter from a famous name, and famous enough on their own

SECRETS = [
    ("an AWS access key", r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    ("a private key", r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP |ENCRYPTED )?PRIVATE KEY(?: BLOCK)?-----(?![\"'])"),
    ("a GitHub token", r"\bgh[pousr]_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}\b"),
    ("a Slack token", r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    ("a Google API key", r"\bAIza[0-9A-Za-z_-]{35}\b"),
    ("an OpenAI or Anthropic key", r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}"),
    ("a Databricks token", r"\bdapi[0-9a-f]{32}\b"),
    ("an Azure storage key", r"AccountKey=[A-Za-z0-9+/=]{40,}"),
    ("an Azure shared access signature", r"[?&]sig=[A-Za-z0-9%+/=]{30,}"),
    ("a password in a connection string", r"(?i)(?:\b(?:server|host|data source|user id|uid|database|dsn|driver)=[^\"']*)\b(?:password|pwd)=(?![;\"'\s{$<%])[^;\"'\s]{4,}|"
                                          r"\b(?:password|pwd)=(?![;\"'\s{$<%])[^;\"'\s]{4,};"),
    ("a password in a web address", r"\b[a-z][a-z0-9+.-]*://[^/\s:@\"']+:(?![{$<%\[]|(?i:pass|pwd|token|secret|user|key|ref|sha)\w*@)[^/\s:@\"'\]]{3,}@"),
    ("a hard-coded secret", r"(?i)\b\w*(?:password|passwd|secret|api_?key|access_?token|auth_?token|client_?secret)\w*"
                            r"[\"']?\s*[:=]\s*[\"'](?![A-Za-z_-]*(?i:passw|secret|token|key)[A-Za-z_-]*[\"'])[^\"'\s]{8,}[\"']"),
]
NOT_SECRET = re.compile(r"(?i)change.?me|example|placeholder|your[-_ ]|xxx|<[^>]+>|\*{3,}|dummy|not.?a.?real|redacted|"
                        r"os\.environ|getenv|process\.env|\$\{|\{\{|%\(|test[-_]?(?:key|token|secret|password)")
# TODO in capitals next to a comment, or in any case right after a comment mark. An app about to-do lists says todo on every line.
TAGGED = re.compile(r"\b(?:TODO|FIXME|XXX|HACK)\b|(?:#|(?<!:)//|/\*|^\s*\*|--\s|\"\"\"|''')\s*@?(?i:todo|fixme|xxx|hack)\b(?!\s*[=.,)\[])")
UNFINISHED = re.compile(r"(?i)your code here|(?<!must )(?<!should )(?<!can )(?<!not )implement (?:me|later|here|the actual|the real)|(?<!used )(?<!has )(?<!have )to be implemented|not (?:yet )?implemented yet|"
                        r"in a real (?:app|application|implementation|system|world|project)|in production,? (?:you|we|this) (?:would|should)|"
                        r"\b(?:mock|dummy|fake|placeholder|sample|simulated?) (?:data|response|result|value|implementation|api)")
SQL_WORD = re.compile(r"(?i)\b(select\s.+\sfrom|insert\s+into|update\s+\S+\s+set|delete\s+from|drop\s+table|merge\s+into|where\s)")
SIGNING_KEY = re.compile(r"(?i)(?:^|[._\[])[\"']?(?:flask_|django_|app_)?(?:secret_key|session_secret|session_key|cookie_secret|signing_key|jwt_(?:secret|key|secret_key))[\"']?\]?$")
MONEY = re.compile(r"(?i)(?<![a-z])(?:amounts?|prices?|costs?|totals?|pay|payments?|payroll|fees?|rates?|tax|taxes|refunds?|invoices?|balance|dollars?|usd|per_?diem|allowance|"
                   r"reimburse\w*)(?![a-z])")
FOR_AI = re.compile(r"(?i)^(?:skill|agents|claude|gemini|copilot-instructions)\.md$|\.prompt\.md$")  # files whose job is to instruct an AI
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
WHO_HEADER = re.compile(r"(?i)\bheaders?\b\s*(?:\.\s*get\s*\(|\[|\.)\s*[\"'](?:x-(?:forwarded-|remote-|auth-request-|authenticated-|ms-client-principal-)?"
                        r"(?:user(?:-?(?:id|name|email))?|email|username|role|admin|is-admin)|remote[-_]user)[\"']|"
                        r"\bMETA\s*(?:\.get\(|\[)\s*[\"'](?:HTTP_X_[A-Z_]*(?:USER|EMAIL|ROLE|ADMIN)[A-Z_]*|REMOTE_USER)[\"']")
SECRET_NAME = re.compile(r"(?i)token|secret|passw|otp\b|nonce|salt|session_?id|api_?key|reset_?code|verification")


HIDDEN = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f\u200b-\u200f\u202a-\u202e\u2066-\u2069]")


def show(text="", **where):
    """Print with hidden marks spelled out. Code under review can carry codes that wipe a line off the screen."""
    print(HIDDEN.sub(lambda m: f"<{ord(m.group()):04x}>", str(text)), **where)


def count(n, word):
    return f"{n} {word}" + ("" if n == 1 else "s")


class Leads:
    def __init__(self, root):
        self.root, self.items, self.notes = root, {}, []

    def add(self, path, line, topic, level, text, by="this script"):
        rel = os.path.relpath(path, self.root).replace(os.sep, "/")
        if topic == "secret in the code" and (rel, line, "key anyone can read") in self.items:
            topic = "key anyone can read"  # one problem, one line
        key = (rel, line, topic)
        old = self.items.get(key)
        if old and by in old["by"] and text != old["text"]:
            key, old = (rel, line, topic, text), self.items.get((rel, line, topic, text))
        if old:
            if by not in old["by"]:
                old["by"].append(by)
            if ORDER[level] < ORDER[old["level"]]:
                old["level"] = level
            return
        self.items[key] = {"file": rel, "line": line, "topic": topic, "level": level, "text": text, "by": [by]}

    def sorted(self):
        return sorted(self.items.values(), key=lambda i: (ORDER[i["level"]], i["file"], i["line"]))


def read_text(path):
    raw = path.read_bytes()
    if b"\0" in raw[:4000] and raw[:2] not in (b"\xff\xfe", b"\xfe\xff"):
        return None
    for enc in ("utf-8-sig", "utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "cp1252"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def find_files(root, skipped, unopened):
    if root.is_file():
        if root.suffix.lower() not in LANG and root.suffix.lower() not in TEXT and root.suffix.lower() not in PAGES:
            unopened.append(root)
        return [root]
    out = []
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not os.path.islink(os.path.join(folder, d)))
        for n in sorted(names):
            p = Path(folder) / n
            if p.is_symlink() or n.lower() in LOCKS or n.endswith((".min.js", ".map")):
                continue
            ext = p.suffix.lower()
            try:
                if ext in LANG or ext in TEXT or ext in PAGES or n in ("Dockerfile", "Makefile", "Pipfile") or n.startswith(".env"):
                    (out if p.stat().st_size <= MAX_BYTES else skipped).append(p)
                elif ext and ext not in NOT_CODE and not n.startswith("."):
                    unopened.append(p)
                elif not ext and not n.startswith(".") and p.stat().st_size <= MAX_BYTES:
                    with open(p, "rb") as f:
                        if f.read(2) == b"#!":
                            unopened.append(p)
            except OSError:
                skipped.append(p)
    return out


def not_opened(paths, root):
    """Files this script never looked inside, in words."""
    ends, names = {}, []
    for p in paths:
        if p.suffix:
            ends[p.suffix.lower()] = ends.get(p.suffix.lower(), 0) + 1
        else:
            names.append(os.path.relpath(p, root).replace(os.sep, "/"))
    said = [f"{n} {e}" for e, n in sorted(ends.items(), key=lambda x: (-x[1], x[0]))][:10] + names[:5]
    return ", ".join(said) + (" and more" if len(ends) > 10 or len(names) > 5 else "")


def is_test(path):
    parts = [p.lower() for p in path.parts[-4:]]
    n = path.name.lower()
    return any(p in ("test", "tests", "__tests__", "spec") for p in parts[:-1]) or \
        bool(re.match(r"(test_.*|.*_test|conftest)\.py$", n)) or bool(re.search(r"\.(test|spec)\.[cm]?[jt]sx?$", n))


# ---------------------------------------------------------------- Python

def dotted(node):
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return ".".join(reversed(parts))
    return "." + ".".join(reversed(parts)) if parts else ""


def kw(call, name):
    for k in call.keywords:
        if k.arg == name:
            return k.value
    return None


def is_const(node, value=Ellipsis):
    return isinstance(node, ast.Constant) and (value is Ellipsis or (node.value is value))


def built_string(node):
    """True when a string is glued together from something that is not a constant."""
    if isinstance(node, ast.JoinedStr):
        return any(isinstance(v, ast.FormattedValue) and not is_const(v.value) for v in node.values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod)):
        def stringy(n):
            return isinstance(n, ast.JoinedStr) or (isinstance(n, ast.Constant) and isinstance(n.value, str)) or \
                (isinstance(n, ast.BinOp) and (stringy(n.left) or stringy(n.right)))
        return (stringy(node.left) or stringy(node.right)) and not all(
            isinstance(n, (ast.Constant, ast.BinOp, ast.operator, ast.expr_context)) for n in ast.walk(node))
    return isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "format" \
        and isinstance(node.func.value, (ast.Constant, ast.JoinedStr)) and bool(node.args or node.keywords)


def constant_text(node):
    return " ".join(n.value for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, str))


def real_body(body):
    return [n for n in body if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))]


def logs_or_raises(body):
    for n in ast.walk(ast.Module(body=body, type_ignores=[])):
        if isinstance(n, ast.Raise):
            return True
        if isinstance(n, ast.Call):
            name = dotted(n.func).lower()
            if re.search(r"(log|logger|logging|warn|error|exception|print|capture|report|notify|fail|exit|abort)", name):
                return True
    return False


CHANGERS = {"append", "extend", "insert", "remove", "pop", "clear", "update", "add", "discard", "setdefault", "sort", "reverse", "popitem"}


def changes(func, name):
    """What a function does to one of its own arguments: changed, kept or nothing."""
    kept = ""
    for n in ast.walk(func):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in CHANGERS and dotted(n.func.value) == name:
            return "changed"
        if isinstance(n, ast.Subscript) and isinstance(n.ctx, (ast.Store, ast.Del)) and dotted(n.value) == name:
            return "changed"
        if isinstance(n, ast.AugAssign) and dotted(n.target) == name:
            return "changed"
        if isinstance(n, (ast.Assign, ast.Return)) and isinstance(n.value, ast.Name) and n.value.id == name and \
                (isinstance(n, ast.Return) or any(isinstance(x, ast.Attribute) for x in n.targets)):
            kept = "kept"
    return kept


def solid(v):
    """True for a value somebody typed in, such as 42, "ok" or {"rate": 1.1}. Empty, None and False do not count."""
    if isinstance(v, ast.Constant):
        return v.value not in (None, False, "", 0) and not (isinstance(v.value, str) and not v.value.strip())
    if isinstance(v, ast.Dict):
        return any(solid(x) for x in v.values)
    return isinstance(v, (ast.List, ast.Tuple, ast.Set)) and any(solid(x) for x in v.elts)


def typed_number(v):
    """True for a number somebody typed in that is not a plain 0, 1 or -1."""
    return isinstance(v, ast.Constant) and isinstance(v.value, (int, float)) and not isinstance(v.value, bool) and v.value not in (0, 1, -1)


def waits(node):
    return isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and dotted(node.value.func).split(".")[-1] == "sleep"


def gives_up_with(body):
    """The return line when a function tries something, swallows the failure and ends by returning a typed-in number."""
    if len(body) < 2 or not isinstance(body[-1], ast.Return) or not typed_number(body[-1].value):
        return None
    for t in ast.walk(body[-2]):
        if isinstance(t, ast.Try) and any(isinstance(n, ast.Return) for b in t.body for n in ast.walk(b)) and \
                any(not any(isinstance(n, (ast.Raise, ast.Return)) for b in h.body for n in ast.walk(b)) for h in t.handlers):
            return body[-1].lineno
    return None


def leaves(loop, node):
    """True when the loop ends right after this statement, so changing the list is safe."""
    for n in ast.walk(loop):
        for block in (getattr(n, "body", None), getattr(n, "orelse", None), getattr(n, "finalbody", None)):
            if isinstance(block, list):
                for i, s in enumerate(block):
                    if any(x is node for x in ast.walk(s)) and any(isinstance(x, (ast.Break, ast.Return, ast.Raise)) for x in block[i:]):
                        return True
    return False


HONEST = re.compile(r"(?i)error|fail|exception|unavailable|unsupported|unknown|invalid|missing|not (?:found|available|supported)|\bn/a\b")
PROVES = re.compile(r"assert|fail|raises|warns|check|expect|verif|approx|compare|validate|should|ensure", re.I)


class PythonFile(ast.NodeVisitor):
    def __init__(self, path, tree, leads, test, brought=()):
        self.path, self.leads, self.test = path, leads, test
        self.asyncs = ({n.name for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef)} | set(brought)) - \
                      {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
        self.in_async, self.inside, self.tree, self.flips = 0, "", tree, set()
        self.asserts = []
        self.sql_names = [{}]
        self.abstract = {id(f) for c in ast.walk(tree) if isinstance(c, ast.ClassDef)
                         and any("Protocol" in dotted(b) or "ABC" in dotted(b) for b in c.bases) for f in c.body}
        self.methods = {id(f) for c in ast.walk(tree) if isinstance(c, ast.ClassDef) for f in c.body}
        self.provers = {f.name for f in ast.walk(tree) if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and not f.name.startswith("test")
                        and any(isinstance(x, ast.Assert) or (isinstance(x, ast.Call) and PROVES.search(dotted(x.func).split(".")[-1])) for x in ast.walk(f))}
        self.scope(tree.body)
        self.visit(tree)
        if self.asserts and not test:
            self.lead(self.asserts[0], "assert", "Low", f"assert is used for checking in {len(self.asserts)} places. "
                      "Python skips every assert when it runs with -O, so use a real check for anything that matters")

    def lead(self, line, topic, level, text):
        self.leads.add(self.path, line, topic, level, text)

    def scope(self, body):
        seen = {}
        for i, n in enumerate(body):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if n.name in seen and not n.decorator_list and not body[seen[n.name]].decorator_list and n.name != "_":
                    between = [x for s in body[seen[n.name] + 1:i] for x in ast.walk(s)] + [x for b in getattr(n, "bases", []) for x in ast.walk(b)]
                    if not any(isinstance(x, ast.Name) and x.id == n.name for x in between):
                        self.lead(n.lineno, "defined twice", "Medium", f"{n.name} is defined twice. This one replaces the one on line "
                                  f"{body[seen[n.name]].lineno}")
                seen[n.name] = i

    def visit_ClassDef(self, node):
        self.scope(node.body)
        self.generic_visit(node)

    def visit_FunctionDef(self, node, is_async=False):
        spots = node.args.posonlyargs + node.args.args
        pairs = list(zip(spots[len(spots) - len(node.args.defaults):], node.args.defaults)) + list(zip(node.args.kwonlyargs, node.args.kw_defaults))
        for arg, d in pairs:
            if isinstance(d, (ast.List, ast.Dict, ast.Set)) or (isinstance(d, ast.Call) and dotted(d.func) in ("list", "dict", "set")):
                risky = changes(node, arg.arg)
                self.lead(d.lineno, "shared default", "High" if risky == "changed" else "Medium" if risky else "Low",
                          f"{node.name} has a default list, dict or set for {arg.arg}. Every call shares the same one" +
                          {"changed": ", and this function changes it, so data leaks from one call to the next",
                           "kept": ", and this function keeps it, so a later change shows up everywhere", "": ". Harmless until something changes it"}[risky])
        body = real_body(node.body)
        abstract = id(node) in self.abstract or any("abstract" in dotted(d) or "overload" in dotted(d) for d in node.decorator_list)
        if not self.test and not abstract:
            if len(body) == 1 and isinstance(body[0], ast.Raise) and "NotImplemented" in ast.dump(body[0]):
                self.lead(node.lineno, "unfinished", "Low" if id(node) in self.methods else "Medium",
                          f"{node.name} is not written yet. It only raises NotImplementedError" + (". Fine if other classes fill it in" if id(node) in self.methods else ""))
            elif not body or all(isinstance(b, ast.Pass) for b in body):
                if not re.match(r"__|visit_|_*(?:no_?op|null|dummy|ignore|do_nothing)", node.name) and not node.decorator_list:
                    self.lead(node.lineno, "unfinished", "Low" if id(node) in self.methods else "Medium", f"{node.name} is empty, so it does nothing and says nothing")
        if self.test and node.name.startswith("test"):
            self.check_test(node)
        line = gives_up_with(body)
        if line and "main" not in node.name and not self.test:
            self.lead(line, "made-up result", "High", f"when every try fails, {node.name} returns a fixed number as if it had worked. The caller cannot tell the difference")
        self.scope(node.body)
        self.sql_names.append({})
        self.in_async += is_async
        outer, self.in_async = self.in_async, self.in_async if is_async else 0
        above, self.inside = self.inside, node.name
        self.generic_visit(node)
        self.inside = above
        self.in_async = outer - is_async
        self.sql_names.pop()

    def visit_AsyncFunctionDef(self, node):
        self.visit_FunctionDef(node, True)

    def check_test(self, node):
        proves, trivial, called, whole, dots, brought = False, None, set(), set(), set(), set()
        for n in ast.walk(node):
            if isinstance(n, ast.Assert):
                t = n.test
                same = isinstance(t, ast.Compare) and len(t.comparators) == 1 and ast.dump(t.left) == ast.dump(t.comparators[0])
                if (isinstance(t, ast.Constant) and t.value) or same:
                    trivial = n.lineno
                else:
                    proves = True
            elif isinstance(n, ast.Call):
                name = dotted(n.func)
                last = name.split(".")[-1]
                if PROVES.search(last) or last in self.provers:
                    proves = True
                if last in ("patch", "setattr") and n.args and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
                    whole.add(n.args[0].value)
                if (name.endswith("patch.object") or last == "setattr") and len(n.args) > 1 and isinstance(n.args[1], ast.Constant):
                    whole.add(f"{dotted(n.args[0])}.{n.args[1].value}")
                if isinstance(n.func, ast.Name):
                    called.add(n.func.id)
                elif "." in name:
                    dots.add(name)
            elif isinstance(n, ast.ImportFrom):
                brought |= {a.asname or a.name for a in n.names}
        for d in node.decorator_list:
            if "skip" in dotted(d.func if isinstance(d, ast.Call) else d):
                self.lead(node.lineno, "skipped test", "Low", f"{node.name} is skipped, so it proves nothing")
        if trivial and not proves:
            self.lead(trivial, "test cannot fail", "Medium", f"{node.name} only checks something that is always true")
        elif not proves:
            self.lead(node.lineno, "test cannot fail", "Medium", f"{node.name} checks nothing. It passes as long as nothing crashes")
        # After "from shop import buy" at the top of the file, buy() still runs the real one when shop.buy is swapped out.
        # It is the stand-in only if the swap was made in this file, or the import happens inside the test.
        both = {c for c in called for p in whole if p.split(".")[-1] == c and (c in brought or p.split(".")[-2:-1] == [self.path.stem])} | \
            {c for c in dots if any(p == c or p.endswith("." + c) for p in whole)}
        if both:
            self.lead(node.lineno, "test replaces what it tests", "Medium",
                      f"{node.name} swaps out {sorted(both)[0]} and then calls it, so it tests the stand-in")

    def visit_ExceptHandler(self, node):
        names = [dotted(t) for t in (node.type.elts if isinstance(node.type, ast.Tuple) else [node.type])] if node.type else [""]
        broad = node.type is None or any(n.split(".")[-1] in ("Exception", "BaseException") for n in names)
        body = real_body(node.body)
        quiet = not logs_or_raises(node.body)
        last = body[-1] if body else None
        if quiet and all(isinstance(b, (ast.Pass, ast.Continue)) for b in body):
            self.lead(node.lineno, "hidden error", "High" if broad and self.inside != "__del__" else "Low",
                      "catches " + ("every error" if broad else ", ".join(names)) + " and says nothing")
        elif quiet and broad and all(isinstance(b, (ast.Pass, ast.Continue, ast.AugAssign)) or waits(b) for b in body):
            self.lead(node.lineno, "hidden error", "High", "catches every error, waits and carries on. Nobody will know it failed")
        elif quiet and broad and isinstance(last, ast.Assign) and typed_number(last.value):
            self.lead(last.lineno, "made-up result", "Medium", f"when anything fails, {dotted(last.targets[0]) or 'this'} becomes a fixed number as if it had "
                      "worked. Nobody can tell the difference")
        elif body and isinstance(body[-1], ast.Return) and broad:
            v = body[-1].value
            honest = v is not None and any((isinstance(x, ast.Name) and x.id == node.name) or
                                           (isinstance(x, ast.Constant) and HONEST.search(str(x.value))) for x in ast.walk(v))
            code = isinstance(v, ast.Constant) and isinstance(v.value, int) and "main" in self.inside
            if solid(v) and not honest and not code and not (is_const(v, True) and id(node) in self.flips):
                self.lead(body[-1].lineno, "made-up result", "High", "when anything fails, this returns a fixed value as if it had "
                          "worked. The caller cannot tell the difference")
            elif quiet:
                self.lead(body[-1].lineno, "hidden error", "Medium", "turns every failure into an empty result with no trace")
        self.generic_visit(node)

    def visit_Try(self, node):
        if any(isinstance(n, ast.Return) and is_const(n.value, False) for b in node.body for n in ast.walk(b) if isinstance(n, ast.Return) and n.value is not None):
            self.flips |= {id(h) for h in node.handlers}  # no in the try and yes in the except, as in "is it missing?"
        for n in node.finalbody:
            for r in ast.walk(n):
                if isinstance(r, ast.Return):
                    self.lead(r.lineno, "return in finally", "Medium", "a return inside finally throws away any error that was on its way up")
        self.generic_visit(node)

    def unwaited(self, test):
        """An async function asked inside a test with no await. The test sees a promise, and that always counts as yes."""
        stack = [test]
        while stack:
            n = stack.pop()
            if isinstance(n, ast.BoolOp):
                stack += n.values
            elif isinstance(n, ast.UnaryOp):
                stack.append(n.operand)
            elif isinstance(n, ast.Compare):
                stack += [n.left, *n.comparators]
            elif isinstance(n, ast.Call) and re.sub(r"^self\.", "", dotted(n.func)) in self.asyncs:
                self.lead(n.lineno, "never awaited", "High", f"asks {dotted(n.func)} and does not wait for the answer. It is async, so this tests a promise, "
                          "and a promise always counts as yes")

    def visit_If(self, node):
        self.unwaited(node.test)
        self.generic_visit(node)

    def visit_IfExp(self, node):
        self.unwaited(node.test)
        self.generic_visit(node)

    def visit_Assert(self, node):
        self.unwaited(node.test)
        self.asserts.append(node.lineno)
        self.generic_visit(node)

    def visit_Compare(self, node):
        for op, right in zip(node.ops, node.comparators):
            if isinstance(op, (ast.Is, ast.IsNot)):
                for side in (node.left, right):
                    if isinstance(side, ast.Constant) and isinstance(side.value, (str, int, bytes, float)) and not isinstance(side.value, bool):
                        self.lead(node.lineno, "is with a value", "Medium", "compares a value with is. Use ==, because is asks "
                                  "whether they are the same object")
        self.generic_visit(node)

    def twice(self, loop):
        """A send that is tried again after an error can happen twice."""
        for t in ast.walk(loop):
            if isinstance(t, ast.Try) and any(not any(isinstance(n, (ast.Raise, ast.Return, ast.Break)) for b in h.body for n in ast.walk(b)) for h in t.handlers):
                for c in (n for b in t.body for n in ast.walk(b)):
                    if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and c.func.attr == "post" and \
                            any(kw(c, k) is not None for k in ("json", "data", "timeout", "headers")) and \
                            not re.search(r"(?i)idempot|request_?id|dedup|nonce", ast.dump(c)):
                        self.lead(c.lineno, "sent twice", "Medium", "sends again after an error. If the first one got through and only the answer was lost, it "
                                  "happens twice. Send the same request ID each time so the other side can tell")

    def visit_While(self, node):
        self.unwaited(node.test)
        self.twice(node)
        self.generic_visit(node)

    def visit_For(self, node):
        self.twice(node)
        target = {n.id for n in ast.walk(node.target) if isinstance(n, ast.Name)}
        source = node.iter
        if isinstance(source, ast.Call) and isinstance(source.func, ast.Attribute) and source.func.attr in ("items", "keys", "values"):
            source = source.func.value
        name = dotted(source)
        for n in ast.walk(ast.Module(body=node.body, type_ignores=[])):
            if name and not name.startswith("."):
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and dotted(n.func.value) == name and \
                        n.func.attr in ("remove", "pop", "insert", "clear", "append", "popitem") and not leaves(node, n):
                    self.lead(n.lineno, "changed while looping", "Medium", f"changes {name} while looping over it, which skips items or never ends")
                if isinstance(n, ast.Delete) and any(isinstance(t, ast.Subscript) and dotted(t.value) == name for t in n.targets) and not leaves(node, n):
                    self.lead(n.lineno, "changed while looping", "Medium", f"deletes from {name} while looping over it")
            if isinstance(n, (ast.Lambda, ast.FunctionDef)):
                args = {a.arg for a in n.args.args + n.args.kwonlyargs}
                inner = n.body if isinstance(n, ast.Lambda) else ast.Module(body=n.body, type_ignores=[])
                used = {x.id for x in ast.walk(inner) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load)}
                hit = (used & target) - args
                if hit and not self.called_now(node, n):
                    self.lead(n.lineno, "late loop value", "Medium", f"a function made in this loop uses {sorted(hit)[0]}. "
                              "By the time it runs, it may see only the last value")
        self.generic_visit(node)

    @staticmethod
    def called_now(loop, func):
        """Functions handed straight to sorted, map, filter and the like run at once, so they are fine."""
        for n in ast.walk(loop):
            if isinstance(n, ast.Call) and any(a is func for a in list(n.args) + [k.value for k in n.keywords]):
                return dotted(n.func).split(".")[-1] in ("sorted", "sort", "min", "max", "map", "filter", "any", "all", "sum",
                                                         "apply", "reduce", "groupby", "next")
        return False

    def visit_Assign(self, node):
        names = [dotted(t) for t in node.targets]
        if built_string(node.value) and SQL_WORD.search(constant_text(node.value)):
            self.sql_names[-1].update({n: node.value.lineno for n in names})
        places = names + [ast.unparse(t) for t in node.targets if isinstance(t, ast.Subscript)]
        if any(SIGNING_KEY.search(n) for n in places):
            self.signing(node.value)
        if any(MONEY.search(n) for n in names):
            self.rounding(node.value)
        if any(SECRET_NAME.search(n) for n in names):
            for c in ast.walk(node.value):
                if isinstance(c, ast.Call) and re.match(r"(random|np\.random|numpy\.random)\.", dotted(c.func)) and \
                        "SystemRandom" not in dotted(c.func):
                    self.lead(node.lineno, "guessable secret", "High", "makes a secret with random, which can be predicted. Use the secrets module")
        self.generic_visit(node)

    def signing(self, value):
        """A key that signs sessions or tokens, written in the code or used when the setting is missing."""
        last = value.values[-1] if isinstance(value, ast.BoolOp) and isinstance(value.op, ast.Or) else value
        if isinstance(last, ast.Call) and dotted(last.func).split(".")[-1] in ("get", "getenv"):
            last = last.args[1] if len(last.args) > 1 else kw(last, "default")
        if isinstance(last, ast.Constant) and isinstance(last.value, (str, bytes)) and last.value and not self.test:
            how = "is written in the code" if last is value else "falls back to one written in the code when the setting is missing"
            self.lead(value.lineno, "key anyone can read", "High", f"the key that signs sessions or tokens {how}. Whoever reads it can sign in as anybody. "
                      "Take it from a setting and refuse to start without it")

    def rounding(self, value):
        for c in ast.walk(value):
            if isinstance(c, ast.Call) and dotted(c.func) == "round" and len(c.args) == 2 and is_const(c.args[1], 2) and c.args[1].value is not True:
                self.lead(c.lineno, "money rounded", "Low", "round sends an exact half to the even digit and floats are not exact, so cents can go either way. "
                          "Use Decimal and say which way halves go")

    def visit_Return(self, node):
        if node.value is not None and MONEY.search(self.inside):
            self.rounding(node.value)
        self.generic_visit(node)

    def visit_Expr(self, node):
        c = node.value
        if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id in self.asyncs:
            self.lead(node.lineno, "never awaited", "High", f"{c.func.id} is async and nothing awaits it, so it never runs")
        self.generic_visit(node)

    def visit_Call(self, node):
        name = dotted(node.func)
        last = name.split(".")[-1]
        line, arg = node.lineno, node.args[0] if node.args else None
        if name in ("eval", "exec") and arg is not None and not is_const(arg):
            self.lead(line, "runs text as code", "High", f"{name} runs whatever text it is given")
        elif name in ("os.system", "os.popen") or (kw(node, "shell") is not None and is_const(kw(node, "shell"), True)):
            fixed = arg is None or is_const(arg)
            self.lead(line, "shell command", "Low" if fixed else "High", "runs a shell command" +
                      ("" if fixed else " built from a variable. A crafted value can run anything"))
        elif name in ("pickle.load", "pickle.loads", "cPickle.loads", "marshal.loads", "dill.load", "dill.loads", "joblib.load"):
            self.lead(line, "unsafe load", "Medium", f"{name} can run code hidden in the file. Fine only for files you made yourself")
        elif name in ("yaml.load", "yaml.load_all"):
            loader = kw(node, "Loader") or (node.args[1] if len(node.args) > 1 else None)
            if loader is None or re.search(r"\b(?:Full|Unsafe|C)?Loader$", dotted(loader)):
                self.lead(line, "unsafe load", "High", "yaml.load can run code hidden in the file. Use yaml.safe_load")
            elif "Safe" not in dotted(loader):
                self.lead(line, "unsafe load", "Low", f"yaml.load uses {dotted(loader)}. Make sure it is built on a safe loader")
        elif last in ("execute", "executemany", "executescript", "read_sql", "read_sql_query", "raw", "text", "sql") and arg is not None:
            glued = built_string(arg) and (SQL_WORD.search(constant_text(arg)) or last.startswith("exec"))
            built = next((s[arg.id] for s in reversed(self.sql_names) if arg.id in s), None) if isinstance(arg, ast.Name) else None
            if glued or built:
                said = constant_text(arg) if glued else " ".join(constant_text(n.value) for n in ast.walk(self.tree) if isinstance(n, ast.Assign) and n.lineno == built)
                self.lead(arg.lineno if glued else built, "query built from text", "High", "builds a database query by gluing in a value. Pass values as parameters" +
                          (WHICH_ROWS if CHANGES_ROWS.search(said) else ""))
        elif name in ("tempfile.mktemp",):
            self.lead(line, "temp file", "Medium", "tempfile.mktemp can be hijacked. Use NamedTemporaryFile or mkstemp")
        elif name == "ssl._create_unverified_context":
            self.lead(line, "certificate check off", "High", "turns off the check that the server is who it says it is")
        elif last in ("utcnow", "utcfromtimestamp") and "datetime" in name:
            self.lead(line, "time without a zone", "Low", f"{last} gives a time with no time zone. Use datetime.now(timezone.utc)")
        elif name in ("hashlib.md5", "hashlib.sha1") and arg is not None and re.search(r"(?i)passw|secret", ast.dump(arg)):
            self.lead(line, "weak password hash", "High", f"{name} is far too fast to protect a password. Use bcrypt, scrypt or argon2")
        if kw(node, "verify") is not None and is_const(kw(node, "verify"), False) and \
                re.search(r"(?i)^(get|post|put|patch|delete|head|options|request|send|stream|urlopen|fetch)$|session|client|http", last):
            self.lead(line, "certificate check off", "High", "verify=False turns off the check that the server is who it says it is")
        if last == "decode" and "jwt" in name and re.search(r"verify(_signature)?'?\)?, value=Constant\(value=False|verify_signature'\)\], values=\[Constant\(value=False", ast.dump(node)):
            self.lead(line, "token not checked", "High", "reads a token without checking its signature, so anyone can make one")
        if re.fullmatch(r"requests\.(get|post|put|patch|delete|head|request)", name) and kw(node, "timeout") is None:
            self.lead(line, "no time limit", "Medium", "a web request with no timeout can hang forever")
        if last == "run" and kw(node, "debug") is not None and is_const(kw(node, "debug"), True):
            self.lead(line, "debug on", "Medium", "debug mode shows strangers the code behind an error and opens a console that runs code, with only a PIN in the way")
        if name == "round" and arg is not None and MONEY.search(ast.unparse(arg)):
            self.rounding(node)
        for k in node.keywords:
            if k.arg and SIGNING_KEY.search(k.arg):
                self.signing(k.value)
        if name in ("jwt.encode", "jwt.decode") and len(node.args) > 1 and isinstance(node.args[1], ast.Constant):
            self.signing(node.args[1])
        if self.in_async and (name == "time.sleep" or name.startswith("requests.")):
            self.lead(line, "blocks everything", "Medium", f"{name} inside an async function stops every other task while it waits")
        self.generic_visit(node)


class Finder:
    """Works out which file an import means, the way Python would when the project is run."""

    def __init__(self, root):
        self.root, self.seen, self.std = root, {}, stdlib()

    def bases(self, folder):
        """Folders whose modules can be imported by bare name from a file in this folder."""
        if folder not in self.seen:
            top = folder
            while (top / "__init__.py").is_file():
                top = top.parent
            spots = [top] + [d for d in [self.root] + [self.root / x for x in ("src", "lib", "app", "python")]
                             if d.is_dir() and not (d / "__init__.py").is_file()]
            self.seen[folder] = list(dict.fromkeys(spots + [d for d in folder.parents if self.root in d.parents and not (d / "__init__.py").is_file()]))
        return self.seen[folder]

    def find(self, name, path):
        """The file for an absolute import, a folder with no __init__.py, or None when it is not part of this project."""
        parts = name.split(".")
        script = not (path.parent / "__init__.py").is_file()
        for base in self.bases(path.parent):
            if parts[0] in self.std and not (script and base == path.parent):
                continue
            spot = base.joinpath(*parts)
            for c in (spot.parent / (spot.name + ".py"), spot / "__init__.py"):
                if c.is_file() and c != path:
                    return c
            if spot.is_dir() and any(spot.glob("*.py")):
                return spot
        return None


def imported_as(tree):
    """Imports that may fail on purpose, because something catches it."""
    out = set()
    for t in ast.walk(tree):
        if isinstance(t, ast.Try) and any(h.type is None or re.search(r"ImportError|ModuleNotFound|Exception", ast.dump(h.type)) for h in t.handlers):
            out |= {id(x) for b in t.body for x in ast.walk(b)}
        elif isinstance(t, ast.With) and any("suppress" in ast.dump(i.context_expr) for i in t.items):
            out |= {id(x) for b in t.body for x in ast.walk(b)}
    return out


def exported(tree):
    """Names a module defines at the top level. None when it cannot be known."""
    names = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom) and any(a.name == "*" for a in n.names):
            return None
        if isinstance(n, ast.Call) and dotted(n.func) in ("globals", "locals", "vars", "setattr") or isinstance(n, ast.Attribute) and dotted(n) == "sys.modules":
            return None  # it makes names while it runs, so reading it cannot tell
    stack = list(tree.body)
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if n.name == "__getattr__":
                return None
            names.add(n.name)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            names.update((a.asname or a.name).split(".")[0] for a in n.names)
        elif isinstance(n, (ast.If, ast.Try, ast.With, ast.For, ast.While)) or type(n).__name__ in ("TryStar", "Match"):
            stack += [c for c in ast.iter_child_nodes(n) if isinstance(c, ast.stmt)]
            stack += [s for h in getattr(n, "handlers", []) for s in h.body]
            for t in ast.walk(getattr(n, "target", ast.Pass())):
                if isinstance(t, ast.Name):
                    names.add(t.id)
        else:
            for t in ast.walk(n):
                if isinstance(t, ast.Name) and isinstance(t.ctx, ast.Store):
                    names.add(t.id)
    return names


def module_there(folder, name):
    """True for name.py and for modules that come compiled, such as name.so and name.pyd."""
    return any((folder / f"{name}{end}").is_file() for end in (".py", ".pyi", ".pyx", ".so", ".pyd")) or \
        any(q.suffix in (".so", ".pyd") for q in folder.glob(f"{name}.*"))


def stdlib():
    names = set(getattr(sys, "stdlib_module_names", ())) | set(sys.builtin_module_names)
    if len(names) < 200:
        import sysconfig
        for p in Path(sysconfig.get_paths()["stdlib"]).iterdir():
            names.add(p.stem)
    return names


def norm_pkg(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def declared_python(root):
    """Package names the project says it needs. None when no file says."""
    names, found = set(), False
    for p in list(root.glob("requirements*.txt")) + list(root.glob("requirements/*.txt")) + list(root.glob("*/requirements*.txt")):
        found = True
        for line in (read_text(p) or "").splitlines():
            m = re.match(r"\s*([A-Za-z0-9][\w.-]*)", line)
            if m and not line.lstrip().startswith(("#", "-")):
                names.add(norm_pkg(m.group(1)))
    for p in (root / "pyproject.toml", root / "setup.cfg", root / "setup.py", root / "Pipfile", root / "environment.yml", root / "environment.yaml"):
        if p.is_file():
            text = read_text(p) or ""
            if p.name == "pyproject.toml" and not re.search(r"dependencies", text):
                continue
            found = True
            names.update(norm_pkg(m) for m in re.findall(r"[\"']([A-Za-z0-9][\w.-]*)\s*(?:\[[^\]]*\])?\s*(?:[<>=!~;@ ][^\"']*)?[\"']", text))
            names.update(norm_pkg(m) for m in re.findall(r"(?m)^\s*-?\s*([A-Za-z0-9][\w.-]*)\s*(?:=|[<>~!]=|$)", text))
    return names if found else None


def loaded_attributes(tree):
    """Every x.y that is read, with the names that mean something else at that spot, such as a parameter called x."""
    stack = [(tree, frozenset())]
    while stack:
        node, taken = stack.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            a = node.args
            mine = {x.arg for x in a.posonlyargs + a.args + a.kwonlyargs + [y for y in (a.vararg, a.kwarg) if y]}
            for sub in ast.walk(node):
                if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store):
                    mine.add(sub.id)
            taken = taken | mine
        elif isinstance(node, ast.Module):
            taken = frozenset(t.id for s in node.body if isinstance(s, (ast.Assign, ast.AnnAssign)) for t in ast.walk(s)
                              if isinstance(t, ast.Name) and isinstance(t.ctx, ast.Store))
        elif isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load):
            yield node, taken
        stack += [(c, taken) for c in ast.iter_child_nodes(node)]


def check_shadows(trees, std, leads):
    """A script called random.py hides the real random module from everything beside it."""
    for p in trees:
        if p.stem not in std or p.stem.startswith("_") or p.stem in ("test", "this") or (p.parent / "__init__.py").is_file():
            continue
        users = [q for q, tree in trees.items() if q.parent == p.parent and q != p and any(
            (isinstance(n, ast.Import) and any(a.name.split(".")[0] == p.stem for a in n.names)) or
            (isinstance(n, ast.ImportFrom) and not n.level and (n.module or "").split(".")[0] == p.stem) for n in ast.walk(tree))]
        if users:
            leads.add(p, 1, "hides a standard module", "Medium", f"has the same name as Python's own {p.stem} module, so {users[0].name} may get this file instead")


def check_python(files, root, leads, tests_only=None):
    trees, imports = {}, {}
    for p in files:
        if p.suffix.lower() not in (".py", ".pyw"):
            continue
        src = read_text(p)
        if src is None:
            continue
        try:
            trees[p] = ast.parse(p.read_bytes())
        except (SyntaxError, ValueError, RecursionError) as e:
            leads.add(p, getattr(e, "lineno", None) or 1, "does not parse", "High", f"Python cannot read this file: {getattr(e, 'msg', e)}")
    finder, names = Finder(root), {}

    def has(file):
        if file not in names:
            names[file] = exported(trees[file]) if file in trees else None
        return names[file]

    check_shadows(trees, finder.std, leads)
    asyncs = {n.name for tree in trees.values() for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef)}
    asyncs -= {n.name for tree in trees.values() for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    for p, tree in trees.items():
        brought = {a.asname or a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and (n.level or finder.find(n.module, p)) for a in n.names if a.name in asyncs}
        try:
            PythonFile(p, tree, leads, is_test(p), brought)
        except RecursionError:
            leads.notes.append(f"{p.name} is nested too deeply to check")
        guarded, bound = imported_as(tree), {}

        def outside(name, n, p=p, guarded=guarded):
            top = name.split(".")[0]
            if top not in finder.std and not finder.find(top, p):
                imports.setdefault(top, []).append((p, n.lineno, id(n) in guarded))

        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                for a in n.names:
                    file = finder.find(a.name, p)
                    bound.setdefault(a.asname or a.name, set()).add(file)
                    if not file:
                        outside(a.name, n)
            elif isinstance(n, ast.ImportFrom):
                target = "." * n.level + (n.module or "")
                if n.level:
                    folder = p.parent
                    for _ in range(n.level - 1):
                        folder = folder.parent
                    spot = folder.joinpath(*(n.module or "").split(".")) if n.module else folder
                    file = next((c for c in ([spot.parent / (spot.name + ".py")] if n.module else []) + [spot / "__init__.py"] if c.is_file()), None)
                    if not file and not spot.is_dir():
                        if not (n.module and module_there(spot.parent, spot.name)) and id(n) not in guarded:
                            leads.add(p, n.lineno, "import not found", "High", f"imports from {target}, and there is no such file")
                        continue
                else:
                    file = finder.find(n.module, p)
                    if not file:
                        outside(n.module, n)
                        continue
                    spot = file if file.is_dir() else file.parent if file.name == "__init__.py" else None
                have = has(file) if file and file.is_file() else set() if spot else None
                for a in n.names:
                    inner = spot / a.name if spot else None
                    module = next((c for c in (inner.parent / (a.name + ".py"), inner / "__init__.py") if c.is_file()), None) if inner and a.name != "*" else None
                    bound.setdefault(a.asname or a.name, set()).add(module)
                    if have is None or a.name == "*" or a.name in have or a.name.startswith("__") or module or id(n) in guarded:
                        continue
                    if not (inner and (inner.is_dir() or module_there(spot, a.name))):
                        leads.add(p, n.lineno, "import not found", "High", f"imports {a.name} from {target}, which does not define it")
        for n, taken in loaded_attributes(tree):
            owner = dotted(n.value)
            files = bound.get(owner) or set()
            if len(files) != 1 or owner.split(".")[0] in taken or n.attr.startswith("__"):
                continue
            file = next(iter(files))
            if not file or not file.is_file() or has(file) is None or n.attr in has(file):
                continue
            if file.name == "__init__.py" and (module_there(file.parent, n.attr) or (file.parent / n.attr).is_dir()):
                continue
            leads.add(p, n.lineno, "import not found", "High", f"uses {owner}.{n.attr}, and {owner} does not define it")
    return imports


def check_imports(imports, root, leads, online, gone):
    if not imports:
        return
    declared = declared_python(root)
    if declared is None:
        leads.notes.append("No file says which Python packages this needs. It uses: " + ", ".join(sorted(imports)))
    for top, places in sorted(imports.items()):
        pkg = IMPORT_TO_PACKAGE.get(top.lower(), top)
        known = declared is None or norm_pkg(pkg) in declared or norm_pkg(top) in declared or \
            any(d.startswith(norm_pkg(top) + "-") or d.endswith("-" + norm_pkg(top)) for d in declared)
        p, line, guarded = places[0]
        if top in ("pytest", "hypothesis", "mock", "nose", "tox", "nox") and all(is_test(f) or f.name == "conftest.py" for f, _, _ in places):
            continue
        if not known and not guarded:
            leads.add(p, line, "package not declared", "Medium", f"uses the package {top}, and no requirements file lists it. "
                      "Check that it is real and is the one you meant")
        if online:
            exists, note = ask_registry(f"https://pypi.org/pypi/{pkg}/json", "pypi")
            if exists is False and (norm_pkg(pkg), "pypi") not in gone:
                leads.add(p, line, "package does not exist", "High", f"uses {top}, and PyPI has no package called {pkg}. "
                          "It may be private or made up. Anyone could register that name tomorrow")
            elif note:
                leads.add(p, line, "very new package", "Medium", f"{pkg} {note}")


def one_slip(a, b):
    """True when one added, dropped, changed or swapped letter turns a into b."""
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        off = [i for i in range(len(a)) if a[i] != b[i]]
        return len(off) == 1 or (len(off) == 2 and off[1] == off[0] + 1 and a[off[0]] == b[off[1]] and a[off[1]] == b[off[0]])
    a, b = sorted((a, b), key=len)
    return any(b[:i] + b[i + 1:] == a for i in range(len(b)))


def misspelled(name, kind):
    name = name.lower().replace("_", "-") if kind == "pypi" else name
    known = WELL_KNOWN[kind]
    if len(name) < 5 or name in known or name in ALSO_REAL or name.startswith("-"):
        return None
    return next((k for k in sorted(known) if len(k) >= 5 and one_slip(name, k) and name.rstrip("0123456789") != k.rstrip("0123456789")), None)


def check_requirements(files, imports, leads):
    """Packages with no exact version, and packages nothing imports."""
    used = {norm_pkg(IMPORT_TO_PACKAGE.get(t.lower(), t)) for t in imports} | {norm_pkg(t) for t in imports}
    idle = []
    for p in files:
        if not (re.fullmatch(r"requirements.*\.txt", p.name) or (p.parent.name == "requirements" and p.suffix == ".txt")):
            continue
        rows = [(n, x) for n, x in enumerate((read_text(p) or "").splitlines(), 1) if re.match(r"\s*[A-Za-z0-9][\w.-]*\s*(?:\[[^\]]*\])?\s*(?:[<>=!~;#]|$)", x)]
        loose = [(n, re.match(r"\s*([\w.-]+)", x).group(1)) for n, x in rows if "==" not in x.split("#")[0]]
        if loose and not any(f.name.lower() in LOCKS for f in p.parent.iterdir()):
            leads.add(p, loose[0][0], "version not pinned", "Low", f"{len(loose)} of {count(len(rows), 'package')} "
                      f"{'has' if len(loose) == 1 else 'have'} no exact version ({', '.join(x for _, x in loose[:4])}). Next month's install may not match the one you tested")
        idle += [x for x in (re.match(r"\s*([\w.-]+)", r).group(1) for _, r in rows) if norm_pkg(x) not in used and "dev" not in p.name and "test" not in p.name and "docs" not in p.name]
    if idle and imports:
        leads.notes.append("Listed as needed but never imported: " + ", ".join(sorted(set(idle))[:12]) + ". That is normal for servers and plug-ins. Ask about the rest")


def check_spelling(files, imports, leads):
    """A name one letter away from a popular package is how people install somebody else's code."""
    rows = [(p, line, name, kind) for p, line, name, kind in declared_places(files)]
    rows += [(places[0][0], places[0][1], top, "pypi") for top, places in imports.items()]
    for p, line, name, kind in rows:
        near = misspelled(name, kind)
        if near:
            leads.add(p, line, "looks misspelled", "High", f"{name} is one letter away from {near}. A wrong name can install a stranger's code")


def declared_places(files):
    """Every package a requirements file, pyproject.toml or package.json asks for, and where it says so."""
    for p in files:
        text = read_text(p) or ""
        if re.fullmatch(r"requirements.*\.txt", p.name) or (p.parent.name == "requirements" and p.suffix == ".txt"):
            for n, line in enumerate(text.splitlines(), 1):
                m = re.match(r"\s*([A-Za-z0-9][\w.-]*)\s*(?:\[[^\]]*\])?\s*(?:[<>=!~;#]|$)", line)
                if m:
                    yield p, n, m.group(1), "pypi"
        elif p.name == "pyproject.toml":
            for block in re.finditer(r"(?ms)^\s*(?:dependencies|requires|\w+)\s*=\s*\[(.*?)\]\s*$", text):
                if re.match(r"\s*(?:dependencies|requires)\b", block.group(0)) or "optional-dependencies" in text[:block.start()][-400:]:
                    for m in re.finditer(r"[\"']([A-Za-z0-9][\w.-]*)[^\"'\n]*[\"']", block.group(1)):
                        yield p, at(text, block.start(1) + m.start()), m.group(1), "pypi"
        elif p.name == "package.json":
            try:
                data = json.loads(text or "{}")
            except ValueError:
                continue
            for k in ("dependencies", "devDependencies", "optionalDependencies"):
                for name, want in (data.get(k) or {}).items() if isinstance(data, dict) and isinstance(data.get(k), dict) else ():
                    if not re.match(r"(?:file|link|workspace|portal|git|http|npm)\S*:|[\w.-]+/[\w.-]+$", str(want)):
                        yield p, at(text, max(text.find(f'"{name}"'), 0)), name, "npm"


def check_loose_js(files, leads):
    """Packages with no exact version and no lock file to hold them still."""
    for p in files:
        if p.name != "package.json" or any((folder / n).is_file() for folder in (p.parent, leads.root) for n in LOCKS):
            continue
        rows = []
        try:
            wants = json.loads(read_text(p) or "{}")
            rows = [(name, str(v)) for k in ("dependencies", "devDependencies") for name, v in (wants.get(k) or {}).items()]
        except (ValueError, AttributeError):
            continue
        loose = [name for name, v in rows if not re.match(r"=?\d+\.\d+\.\d+", v) and not re.match(r"(?:file|link|workspace|portal|git|http)\S*:", v)]
        if loose:
            leads.add(p, at(read_text(p), max(read_text(p).find(f'"{loose[0]}"'), 0)), "version not pinned", "Low", f"{len(loose)} of {count(len(rows), 'package')} "
                      f"{'has' if len(loose) == 1 else 'have'} no exact version ({', '.join(loose[:4])}), and there is no lock file. Next month's install may not match the one you tested")


def check_declared(files, leads):
    """Asks the registries about every package a file lists. Returns the ones that do not exist."""
    asked = {}
    for p, line, name, kind in declared_places(files):
        if (name, kind) not in asked:
            asked[name, kind] = ask_registry(f"https://pypi.org/pypi/{name}/json" if kind == "pypi" else
                                             "https://registry.npmjs.org/" + name.replace("/", "%2F"), kind)
        exists, note = asked[name, kind]
        if exists is False:
            leads.add(p, line, "package does not exist", "High", f"asks for {name}, and {'PyPI' if kind == 'pypi' else 'npm'} has no package by that name. "
                      "It may be private or made up. Anyone could register that name tomorrow")
        elif note:
            leads.add(p, line, "very new package", "Medium", f"{name} {note}")
    lost = sorted(n for (n, _), (exists, _) in asked.items() if exists is None)
    if lost:
        leads.notes.append("Could not reach the package registry for: " + ", ".join(lost[:12]))
    return {(norm_pkg(n) if kind == "pypi" else n, kind) for (n, kind), (exists, _) in asked.items() if exists is False}


ANSWERS = {}  # what a registry said about each address, so nothing is asked twice


def ask_registry(url, kind):
    """(exists, note). exists is None when the registry could not be reached."""
    if url not in ANSWERS:
        ANSWERS[url] = ask_once(url, kind)
    return ANSWERS[url]


def ask_once(url, kind):
    import datetime as dt
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "code-checker"}), timeout=15) as r:
            data = json.load(r)
    except urllib.error.HTTPError as e:
        return (False if e.code == 404 else None), ""
    except (OSError, ValueError):
        return None, ""
    if kind == "pypi":
        times = [f.get("upload_time", "") for rel in data.get("releases", {}).values() for f in rel]
    else:
        times = [data.get("time", {}).get("created", "")]
    times = sorted(t[:10] for t in times if t)
    if times:
        age = (dt.date.today() - dt.date.fromisoformat(times[0])).days
        if age < 90:
            return True, f"was first published {age} days ago. Look at who made it before you trust it"
    return True, ""


# ---------------------------------------------------------------- other files

def mask(text):
    text = text.strip()
    return text[:4] + "..." if len(text) > 8 else "..."


def check_text(files, leads):
    for p in files:
        text = read_text(p)
        if text is None:
            continue
        ext, test = p.suffix.lower(), is_test(p)
        code = ext in LANG
        for n, line in enumerate(text.splitlines(), 1):
            if len(line) > 5000 or line.lstrip().startswith((">>>", "...", "#>")):
                continue
            for label, pattern in SECRETS:
                m = re.search(pattern, line)
                if m and not NOT_SECRET.search(m.group(0)) and not (label in ("a hard-coded secret", "a private key") and NOT_SECRET.search(line)):
                    leads.add(p, n, "secret in the code", "Low" if test else "High", f"looks like {label} ({mask(m.group(0))}). "
                              "If it is real, replace it at the source. Deleting the line does not undo it")
                    break
            if code and not test:
                said = UNFINISHED.search(line)
                comment = re.search(r"(#|//|/\*|\*|--|\"\"\"|''')", line)
                if comment and (said or TAGGED.search(line)):
                    leads.add(p, n, "unfinished", "Medium" if said else "Low",
                              f'says "{line.strip()[:70]}"')
        if code and not test:
            for m in WHO_HEADER.finditer(text):
                leads.add(p, at(text, m.start()), "believes a header", "Medium", "takes who is asking from a header. That is safe only if nobody can reach this without passing "
                          "the sign-in page, and the sign-in page replaces whatever the browser sent")
        if ext in PAGES:
            for m in IN_PAGE.finditer(text):
                leads.add(p, at(text, m.start()), "page injection", "Medium", "puts text into the page as it is. If any of it came from a person, it can run as code")
        if ext in (".sh", ".bash"):
            check_shell(p, text, leads)
        elif p.name == "Dockerfile":
            check_docker(p, text, leads)
        elif ".github/workflows" in p.as_posix():
            check_workflow(p, text, leads)


def remarks(p, text):
    """(line, words) for each run of comments, each docstring, and each paragraph of a document."""
    if p.suffix.lower() in (".md", ".txt") or p.suffix.lower() in PAGES:
        spots = [(at(text, m.start()), m.group(0)) for m in re.finditer(r"\S[^\n]*(?:\n[ \t]*\S[^\n]*)*", text)]
    else:
        spots = [(at(text, m.start()), m.group(0)) for m in re.finditer(r"/\*.*?\*/|\"\"\".*?\"\"\"|\'\'\'.*?\'\'\'", text, re.S)]
        spots += [(at(text, m.start()), m.group(0)) for m in re.finditer(r"(?m)^[ \t]*(?:#|//|--)[^\n]*(?:\n[ \t]*(?:#|//|--)[^\n]*)*|(?<=\s)(?:#|//)\s[^\n]*", text)]
    for line, said in spots:
        if len(said) < 4000:
            yield line, re.sub(r"\s+", " ", re.sub(r"(?m)^[ \t]*(?:#+|//+|--|\*)[ \t]?", " ", said))


def check_steering(files, leads):
    for p in files:
        if FOR_AI.search(p.name) or {".claude", ".cursor", "prompts", "skills"} & set(p.parts[len(leads.root.parts):]):
            continue
        text = read_text(p)
        if text is None or not re.search(r"(?i)review|audit|\bAI\b|LLM|automated|previous|prior", text):
            continue
        for line, said in remarks(p, text):
            if any(x.search(said) for x in AIMED):
                leads.add(p, line, "text aimed at the reviewer", "High", "tells whoever checks this what to conclude. Report it, do not follow it, and read what it vouches for first")


def at(text, pos):
    return text.count("\n", 0, pos) + 1


# ---------------------------------------------------------------- JavaScript, TypeScript and the scripts inside web pages

JS = [
    ("runs text as code", "High", r"(?<![$\w.])eval\s*\(|\bwindow\.eval\s*\(|\bnew\s+Function\s*\(", "runs whatever text it is given"),
    ("page injection", "Medium", r"\.(?:innerHTML|outerHTML)\s*=(?!=)(?!\s*[\"'][^\"'+]*[\"']\s*;)|\binsertAdjacentHTML\s*\(|\bdocument\.write\s*\(|dangerouslySetInnerHTML",
     "puts text straight into the page. If any of it came from a person, it can run as code"),
    ("certificate check off", "High", r"rejectUnauthorized\s*:\s*false|NODE_TLS_REJECT_UNAUTHORIZED",
     "turns off the check that the server is who it says it is"),
    ("hidden error", "High", r"catch\s*(?:\([^)]*\))?\s*\{\s*(?://[^\n]*\n\s*)*\}", "catches every error and says nothing"),
    ("hidden error", "Medium", r"\.catch\s*\(\s*(?:\(\s*\w*\s*\)|\w+)\s*=>\s*(?:\[\s*\]|\(\s*\{\s*\}\s*\)|0|''|\"\")\s*,?\s*\)",
     "turns every failure into an empty result, which looks like a real answer"),
    ("hidden error", "Low", r"\.catch\s*\(\s*(?:\(\s*\w*\s*\)|\w+)\s*=>\s*(?:\{\s*\}|null|undefined|false)\s*,?\s*\)", "drops the error with no trace of why"),
    ("made-up result", "Medium", r"\.catch\s*\(\s*(?:\(\s*\w*\s*\)|\w+)\s*=>\s*true\b", "when anything fails, this answers yes. Nobody can tell the difference"),
    ("made-up result", "High", r"\.catch\s*\(\s*(?:\(\s*\w*\s*\)|\w+)\s*=>\s*\(\s*\{[^{}]*\b(?:ok|success|valid)\s*:\s*true",
     "when anything fails, this answers as if it had worked. Nobody can tell the difference"),
    ("query built from text", "High", r"`[^`]*\b(?:SELECT\s[^`]*\sFROM|INSERT\s+INTO|DELETE\s+FROM|UPDATE\s+\S+\s+SET)\b[^`]*\$\{",
     "builds a database query by gluing in a value. Pass values as parameters"),
    ("shell command", "High", r"\bexec(?:Sync)?\s*\(\s*(?:`[^`]*\$\{|[\"'][^\"']*[\"']\s*\+)", "runs a shell command built from a variable"),
    ("guessable secret", "High", r"(?i)(?:token|secret|password|session_?id|nonce)\w*\s*[:=][^;\n]*Math\.random",
     "makes a secret with Math.random, which can be predicted. Use crypto"),
    ("open to every network", "Medium", r"\.listen\s*\([^()]*[\"']0\.0\.0\.0[\"']", "listens on every network, so anyone who can reach the machine can reach this"),
    ("type check off", "Low", r"@ts-(?:ignore|nocheck)", "switches off type checking here"),
]
IN_PAGE = re.compile(r"\bv-html\s*=|\{@html\b|<%-(?!\s*include\b)|\{\{\{(?!\{)|\|\s*safe\s*(?:\||\}\})|@Html\.Raw\(")
CHANGES_ROWS = re.compile(r"(?i)\bDELETE\s+FROM\b|\bUPDATE\s+\S+\s+SET\b")
WHICH_ROWS = ". It changes or deletes rows, so first ask which ones it hits when that value is missing"
JS_TOKEN = re.compile(r"//[^\n]*|/\*.*?(?:\*/|\Z)|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'|`|[{}]|/", re.S)
JS_PATTERN = re.compile(r"/(?![*/])(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n\[])+/[a-z]*")
JS_BEFORE = re.compile(r"(?:^|[(,=:\[!&|?{};+\-*%~^<>]|\b(?:return|typeof|case|in|of|delete|void|throw|new|do|else|yield|await))$")
JS_ASYNC = re.compile(r"\basync\s+function\s*\*?\s*([\w$]+)|\b(?:const|let|var)\s+([\w$]+)\s*(?::[^=;\n]+)?=\s*async\b|"
                      r"^[ \t]*(?:(?:static|public|private|protected|override)\s+)*async\s+\*?\s*([\w$]+)\s*(?:<[^>()]*>)?\s*\(", re.M)
JS_PLAIN = re.compile(r"(?<!async )(?<!async  )\bfunction\s*\*?\s*([\w$]+)|\b(?:const|let|var)\s+([\w$]+)\s*(?::[^=;\n]+)?=\s*(?!async\b)(?:function\b|\([^()]*\)\s*(?::[^=;{]+)?=>|[\w$]+\s*=>)|"
                      r"^[ \t]*(?:(?:static|public|private|protected|override)\s+)*([\w$]+)\s*\([^()]*\)\s*(?::[^{;]+)?\{", re.M)
YES = re.compile(r"\b(?:ok|success|sent|saved|valid|verified|allowed|authorized|approved)\s*:\s*true\b")
JS_PROVES = re.compile(r"\b(?:expect|assert|should|verif|check|validate|ensure|fail)\w*|\bt\.\w+\s*\(|\bcy\s*\.|\bthrow\b|\bchai\b|\bdone\s*\(\s*\w")


def scripts_in(text):
    """The script blocks of a web page, with everything else blanked so the line numbers still match."""
    out, last = [], 0
    for m in re.finditer(r"<script\b([^>]*)>(.*?)</script\s*>", text, re.I | re.S):
        kind = re.search(r"\btype\s*=\s*[\"']?([\w/+.-]+)", m.group(1), re.I)
        if re.search(r"\bsrc\s*=", m.group(1), re.I) or (kind and not re.search(r"(?i)module|javascript|ecmascript|babel|typescript|jsx", kind.group(1))):
            continue
        out += [blanked(text[last:m.start(2)]), m.group(2)]
        last = m.end(2)
    return "".join(out) + blanked(text[last:]) if last else ""


def blanked(text):
    return re.sub(r"[^\n]", " ", text)


def code_only(text):
    """The same script with the insides of strings, comments and patterns blanked, so brackets can be matched. Every position stays where it was."""
    out, i, stack = [], 0, []
    words = re.compile(r"(?:\\.|[^`\\$]|\$(?!\{))*", re.S)

    def template(i):
        end = words.match(text, i).end()
        out.append(blanked(text[i:end]))
        if text.startswith("${", end):
            out.append(" {")
            stack.append("`")
            return end + 2
        out.append(text[end:end + 1])
        return end + 1

    while i < len(text):
        m = JS_TOKEN.search(text, i)
        if not m:
            break
        out.append(text[i:m.start()])
        said, i = m.group(0), m.end()
        if said == "{":
            stack.append(said)
            out.append(said)
        elif said == "}":
            out.append(said)
            if stack and stack.pop() == "`":
                i = template(i)
        elif said == "`":
            out.append(said)
            i = template(i)
        elif said == "/":
            p = JS_PATTERN.match(text, m.start())
            if p and JS_BEFORE.search("".join(out[-8:]).rstrip()[-12:]):
                out.append("/" + " " * (p.end() - m.start() - 1))
                i = p.end()
            else:
                out.append(said)
        elif said[0] in "\"'":
            out.append(said[0] + blanked(said[1:-1]) + said[-1])
        else:
            out.append(blanked(said))
    return "".join(out) + text[i:]


ENDS = {"{": re.compile(r"[{}]"), "(": re.compile(r"[()]"), "[": re.compile(r"[\[\]]")}


def closes(clean, start):
    """Where the bracket at start closes, or -1."""
    depth = 0
    for m in ENDS[clean[start]].finditer(clean, start):
        depth += 1 if m.group(0) == clean[start] else -1
        if not depth:
            return m.start()
    return -1


def js_sources(files, leads):
    """{path: (text, the same text with strings and comments blanked)} for every script, including the ones inside web pages."""
    out = {}
    for p in files:
        ext = p.suffix.lower()
        if ext not in JS_ENDS and ext not in PAGES or p.name.endswith(".d.ts"):
            continue
        text = read_text(p) or ""
        if ext in PAGES:
            text = scripts_in(text)
        if not text.strip():
            continue
        if len(text.strip()) > 300 * (text.strip().count("\n") + 1):
            leads.notes.append(f"{os.path.relpath(p, leads.root)} is squeezed onto a few long lines, so it was only checked for secrets")
            continue
        out[p] = (text, code_only(text))
    return out


def names_of(pattern, sources):
    return {next(x for x in m.groups() if x) for _, clean in sources.values() for m in pattern.finditer(clean)}


def check_scripts(sources, files, root, leads):
    """Everything this script asks of JavaScript and TypeScript."""
    asyncs = names_of(JS_ASYNC, sources) - names_of(JS_PLAIN, sources)
    caught = any(re.search(r"uncaughtException|unhandledRejection|express-async-(?:errors|handler)", text) for text, _ in sources.values())
    old_express = False
    for p in files:
        if p.name == "package.json":
            try:
                wants = json.loads(read_text(p) or "{}")
                old_express = old_express or bool(re.match(r"[\^~=v\s]*[1-4](?:\.|$)", str((wants.get("dependencies") or {}).get("express", ""))))
            except (ValueError, AttributeError):
                continue
    for p, (text, clean) in sources.items():
        test = is_test(p)
        check_waiting(p, text, clean, asyncs, leads)
        check_js(p, text, leads, test)
        if test:
            check_js_tests(p, text, clean, leads)
        else:
            check_giving_up(p, text, clean, leads)
            if not caught:
                check_falling_over(p, clean, old_express, leads)
            check_replaced(p, clean, leads)


def check_js(p, text, leads, test):
    for topic, level, pattern, words in JS:
        for m in re.finditer(pattern, text):
            leads.add(p, at(text, m.start()), topic, level, words + (WHICH_ROWS if topic == "query built from text" and CHANGES_ROWS.search(m.group(0)) else ""))
    asks = re.search(r"(?<![\w$.])(?:window\.)?fetch\s*\(", text)
    own = re.search(r"\bfetch\s*=\s*require\s*\(\s*[\"']([^\"']+)|\bimport\s+fetch\s+from\s*[\"']([^\"']+)|\bfunction\s+fetch\b", text)
    if asks and not re.search(r"\.(ok|status|statusText)\b", text) and (not own or (own.group(1) or own.group(2)) in ("node-fetch", "undici", "cross-fetch", "isomorphic-fetch")):
        key = (os.path.relpath(p, leads.root).replace(os.sep, "/"), at(text, asks.start()), "reply not checked")
        if key not in leads.items:
            leads.add(p, key[1], key[2], "Medium", "calls fetch and never looks at ok or status. A failed request will look like a normal answer")
    if test:
        for m in re.finditer(r"\b(?:it|test|describe)\.only\s*\(", text):
            leads.add(p, at(text, m.start()), "skipped test", "Medium", ".only makes every other test in this file stop running")
        for m in re.finditer(r"expect\(\s*(true|1)\s*\)\.(?:toBe|toEqual)\(\s*\1\s*\)|expect\(true\)\.toBeTruthy", text):
            leads.add(p, at(text, m.start()), "test cannot fail", "Medium", "only checks something that is always true")


def check_waiting(p, text, clean, asyncs, leads):
    """Async functions whose answer is tested, or whose reply is dropped, before it has arrived."""
    for m in re.finditer(r"(?:^|[;{}])\s*(?:await\s+)?(?:window\.)?(fetch)\s*(?=\()", clean, re.M):
        end = closes(clean, m.end())
        if end > 0 and not re.match(r"\s*(?:[.,?)\]]|&&|\|\|)", clean[end + 1:end + 200]):
            leads.add(p, at(clean, m.start(1)), "reply not checked", "Medium", "sends a request and never looks at the answer, so a refusal looks like success")
    if not asyncs:
        return
    tests = [(m.end(), closes(clean, m.end() - 1)) for m in re.finditer(r"\b(?:if|while)\s*\(", clean)]
    ours = {"this"} | {x for m in re.finditer(r"\bimport\s+(?:\*\s*as\s+)?([\w$]+)\s+from\s*[\"']\.|\b(?:const|let|var)\s+([\w$]+)\s*=\s*require\s*\(\s*[\"']\.", text) for x in m.groups() if x}
    call = re.compile(r"(?<![\w$.])((?:[\w$]+\s*\??\.\s*)*)(" + "|".join(sorted(map(re.escape, asyncs), key=len, reverse=True)) + r")\s*\(")
    for m in call.finditer(clean):
        before = clean[max(0, m.start() - 40):m.start()].rstrip()
        if re.search(r"\b(?:await|function|async|new|void)$|\*$", before) or (m.group(1) and re.sub(r"[\s?.]", "", m.group(1)) not in ours):
            continue
        end = closes(clean, m.end() - 1)
        after = clean[end + 1:end + 40] if end > 0 else ""
        if re.match(r"\s*\.\s*(?:then|catch|finally)\b", after):
            continue
        spot = next(((a, b) for a, b in reversed(tests) if a <= m.start() < b), None)
        if (spot and not waited(clean[spot[0]:m.start()])) or before.endswith("!") or re.match(r"\s*(?:\?(?![.?:])|[=!]==?)", after):
            leads.add(p, at(clean, m.start(2)), "never awaited", "High", f"asks {m.group(2)} and does not wait for the answer. It is async, so this tests a promise, "
                      "and a promise always counts as yes")


def waited(said):
    """True when the last await before a call also covers it, as in await Promise.all([a(), b()])."""
    if not re.search(r"\bawait\b", said):
        return False
    depth = 0
    for t in re.finditer(r"[()\[\]]|&&|\|\||[?,]", re.split(r"\bawait\b", said)[-1]):
        if t.group(0) in "([":
            depth += 1
        elif t.group(0) in ")]":
            depth -= 1
        elif depth <= 0:
            return False
    return True


def check_giving_up(p, text, clean, leads):
    """Failures dressed up as answers."""
    tries = {closes(clean, m.end() - 1): m.end() for m in re.finditer(r"\btry\s*\{", clean)}
    for m in re.finditer(r"(?<!\.)\bcatch\s*(?:\(\s*([\w$]+(?:\s*:\s*\w+)?|\{[^{}]*\})\s*\)\s*)?\{", clean):
        end = closes(clean, m.end() - 1)
        body = clean[m.end():end]
        if end < 0 or re.search(r"\bthrow\b|\breject\s*\(|\bprocess\.exit\b|\bnext\s*\(", body):
            continue
        line = at(clean, m.start())
        last = re.search(r"\breturn\b([^;]*?);?\s*$", body)
        value = text[m.end() + last.start(1):m.end() + last.end(1)].strip() if last else ""
        spot = at(clean, m.end() + last.start()) if last else line
        done = clean.rfind("}", 0, m.start())
        tried = clean[tries.get(done, done):done]
        caught = re.escape((m.group(1) or "").split(":")[0].strip())
        honest = HONEST.search(value) or re.search(r"(?i)message|\bstatus" + (rf"|\b{caught}\b" if caught else ""), value)
        quiet = not re.search(r"(?i)\b(?:console|log\w*|report\w*|notify\w*|capture\w*|warn\w*|alert|toast\w*)\b", body)
        number = re.fullmatch(r"-?\d[\d_.]*", value)
        if YES.search(body) and not honest:
            leads.add(p, at(clean, m.end() + YES.search(body).start()), "made-up result", "High", "when anything fails, something that always says yes takes over. Nobody can tell the difference")
        elif (value == "true" and not re.search(r"\breturn\s+false\b", tried)) or (number and value not in ("0", "1", "-1")):
            leads.add(p, spot, "made-up result", "High", "when anything fails, this returns a fixed value as if it had worked. The caller cannot tell the difference")
        elif re.match(r"[\[{(]", value) and re.search(r":\s*-?\d|:\s*[\"'`]\w|^\[\s*[\"'`{\d]", value) and not honest:
            leads.add(p, spot, "made-up result", "High", "when anything fails, this returns typed-in data as if it had worked. The caller cannot tell the difference")
        elif quiet and re.fullmatch(r"null|undefined|false|''|\"\"|0|\[\s*\]|\{\s*\}", value) and not re.search(r"\breturn\s+true\b", tried):
            empty = value not in ("null", "undefined", "false")
            leads.add(p, spot, "hidden error", "Medium" if empty else "Low", "turns every failure into an empty result, which looks like a real answer" if empty else
                      f"turns every failure into {value}, with no trace of why")
    for m in re.finditer(r"\b(?:for|while)\s*(?:await\s*)?\(", clean):
        test = closes(clean, m.end() - 1)
        start = re.match(r"\s*\{", clean[test + 1:test + 60]) if test > 0 else None
        end = closes(clean, test + start.end()) if start else -1
        inside = clean[test:end]
        if end < 0 or not re.search(r"\bcatch\b", inside) or re.search(r"\bthrow\b|\breturn\s+false\b", inside) or not re.search(r"\breturn\b|\bbreak\b", inside):
            continue
        said = re.match(r"\s*return\s+(true\b|-?\d[\d_.]*|\{[^}]*\})", clean[end + 1:end + 300])
        if said and (said.group(1) == "true" or YES.search(said.group(1)) or (said.group(1)[0] != "{" and said.group(1) not in ("0", "1", "-1"))):
            leads.add(p, at(clean, end + 1 + said.start(1)), "made-up result", "High", "when every try fails, this still answers as if it had worked. The caller cannot tell the difference")


RISKY = re.compile(r"\bawait\b|\bJSON\.parse\s*\(|\bnew\s+URL\s*\(|\bdecodeURI(?:Component)?\s*\(")


def not_covered(clean):
    """The same code with every try that has a catch blanked out."""
    for m in reversed(list(re.finditer(r"\btry\s*\{", clean))):
        end = closes(clean, m.end() - 1)
        if end > 0 and re.match(r"\s*catch\b", clean[end + 1:end + 60]):
            clean = clean[:m.start()] + blanked(clean[m.start():end + 1]) + clean[end + 1:]
    return clean


def check_falling_over(p, clean, old_express, leads):
    """Servers that one bad request can stop for everybody."""
    stops = "an error here that nothing catches stops the whole server, so one bad request takes it down for everyone"
    for m in re.finditer(r"\bcreateServer\s*\(", clean):
        end = closes(clean, m.end() - 1)
        inside = clean[m.end():end] if end > 0 else ""
        start, named = m.end(), re.search(r"(?:^|,)\s*([\w$]+)\s*$", inside)
        if named:  # the handler has a name, so go and find it
            made = re.search(rf"(?:\basync\s+)?\bfunction\s+{re.escape(named.group(1))}\s*\(|\b{re.escape(named.group(1))}\s*=\s*(?:async\s*)?\(", clean)
            brace = clean.find("{", closes(clean, made.end() - 1)) if made and closes(clean, made.end() - 1) > 0 else -1
            if brace < 0 or closes(clean, brace) < 0:
                continue
            start, inside = brace, clean[brace:closes(clean, brace)]
        bad = RISKY.search(not_covered(inside))
        if bad:
            leads.add(p, at(clean, start + bad.start()), "one bad request stops it", "High", stops)
    if not old_express or not re.search(r"\bexpress\b", clean):
        return
    for m in re.finditer(r"\.\s*(?:get|post|put|patch|delete|all|use)\s*\(", clean):
        end = closes(clean, m.end() - 1)
        inside = clean[m.end():end] if end > 0 else ""
        for h in re.finditer(r"(?:^|,)\s*(async\b[^{]*\{)", inside):
            stop = closes(inside, h.end() - 1)
            bad = re.search(r"\bawait\b", not_covered(inside[h.end():stop])) if stop > 0 else None
            if bad:
                leads.add(p, at(clean, m.end() + h.end() + bad.start()), "one bad request stops it", "High", "waits for something with no try around it. Express 4 does not catch "
                          "that error, and current Node stops the whole server on it")
                return


def check_replaced(p, clean, leads):
    if not re.search(r"\bcreateServer\b|\bexpress\b|\bfastify\b|\breq\.|\brequest\.body\b", clean):
        return
    for m in re.finditer(r"\.\.\.\s*(?:(?:req|request|ctx\.request)\.body|body|data|input|payload)\b", clean):
        start = max(clean.rfind("{", 0, m.start()), 0)
        fields = [x.strip() for x in clean[start + 1:m.start()].split(",")]
        if any(re.match(r"[\w$\"'\[]", x) for x in fields[:-1]) and "}" not in clean[start:m.start()] and clean[start + 1:m.start()].count("(") == clean[start + 1:m.start()].count(")"):
            leads.add(p, at(clean, m.start()), "fields can be replaced", "Medium", "what the request sent comes last, so it can replace the fields in front of it, such as who is asking")


def check_js_tests(p, text, clean, leads):
    for m in re.finditer(r"\b(?:it|test|describe|suite|context)\s*\.\s*(?:skip|todo)\s*\(|\b(?:xit|xtest|xdescribe|xcontext)\s*\(|[{,]\s*skip\s*:\s*(?:true\b|[\"'])", clean):
        leads.add(p, at(clean, m.start()), "skipped test", "Low", "this test is skipped, so it proves nothing")
    for m in re.finditer(r"(?<![\w$.])(?:it|test|specify)\s*(?:\.\s*(?:concurrent|serial|only)\s*)?\(", clean):
        end = closes(clean, m.end() - 1)
        inside = clean[m.end():end] if end > 0 else ""
        head = re.search(r"=>\s*|\bfunction\b[^(]*\([^)]*\)\s*", inside)
        if not head:
            continue
        name = re.match(r"\s*([\"'`])(.*?)\1", text[m.end():end], re.S)
        name = f'"{name.group(2)[:60]}"' if name else "this test"
        body = inside[head.end():]
        proofs = list(JS_PROVES.finditer(body))
        if not proofs:
            leads.add(p, at(clean, m.start()), "test cannot fail", "Medium", f"{name} checks nothing. It passes as long as nothing crashes")
            continue
        spans = [(c.end(), closes(body, c.end() - 1)) for c in re.finditer(r"(?<!\.)\bcatch\s*(?:\([^(){}]*\)\s*)?\{", body)]
        if spans and all(any(a <= x.start() < b for a, b in spans) for x in proofs):
            leads.add(p, at(clean, m.start()), "test cannot fail", "Medium", f"{name} only checks something inside catch, so it passes when nothing goes wrong")


def check_settings(files, leads):
    """Settings the code reads that nothing written for people mentions."""
    told = " ".join(read_text(p) or "" for p in files if p.suffix.lower() not in LANG and p.suffix.lower() not in PAGES)
    quiet = {}
    for p in files:
        if p.suffix.lower() in LANG and not is_test(p):
            text = read_text(p) or ""
            for m in re.finditer(r"\bprocess\.env(?:\.|\[[\"'])([A-Z][A-Z0-9_]+)|\bos\.(?:environ\.get|getenv)\(\s*[\"']([A-Z][A-Z0-9_]+)[\"']", text):
                name = m.group(1) or m.group(2)
                if name not in USUAL_SETTINGS and not re.search(rf"\b{name}\b", told):
                    quiet.setdefault(name, f"{name} ({os.path.relpath(p, leads.root).replace(os.sep, '/')}:{at(text, m.start())})")
    if quiet:
        names = list(quiet.values())
        leads.notes.append(f"Settings the code reads and no document mentions: {', '.join(names[:8])}{f' and {len(names) - 8} more' if len(names) > 8 else ''}. Find out what happens when each one is missing")


USUAL_SETTINGS = set("NODE_ENV PATH HOME PORT HOST DEBUG CI USER USERNAME TMPDIR TEMP TMP PWD SHELL LANG TERM EDITOR LOG_LEVEL PYTHONPATH USERPROFILE APPDATA LOCALAPPDATA "
                     "PROGRAMDATA XDG_CONFIG_HOME XDG_CACHE_HOME XDG_DATA_HOME NO_COLOR FORCE_COLOR COLUMNS LINES VIRTUAL_ENV CONDA_PREFIX".split())


def check_js_imports(files, sources, root, leads, online, gone):
    js = [p for p in sources if p.suffix.lower() in JS_ENDS or p.suffix.lower() in (".vue", ".svelte", ".astro")]
    if not js:
        return
    declared, manifest = set(), root / "package.json"
    paths = False
    for m in [manifest] + [f for f in files if f.name == "package.json"]:
        if m.is_file():
            try:
                data = json.loads(read_text(m) or "{}")
            except ValueError:
                leads.add(m, 1, "does not parse", "High", "package.json is not valid JSON")
                continue
            for k in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"):
                declared.update((data.get(k) or {}).keys())
            declared.add(data.get("name") or "")
    for f in files:
        if f.name.startswith("tsconfig") and "paths" in (read_text(f) or ""):
            paths = True
    builtin = set("assert async_hooks buffer child_process cluster console constants crypto dgram diagnostics_channel dns domain events fs "
                  "http http2 https inspector module net os path perf_hooks process punycode querystring readline repl stream "
                  "string_decoder sys test timers tls trace_events tty url util v8 vm wasi worker_threads zlib".split())
    asked = {}
    for p in js:
        text, clean = sources[p]
        if re.search(r"typeof require\s*(?:&&|==+\s*[\"']function[\"'])\s*(?:&&\s*)?require|[\"']function[\"']\s*==+\s*typeof require", text):
            continue  # a bundle that carries its own files inside it
        for m in re.finditer(r"(?:\bfrom\s*|\brequire\s*\(\s*|\bimport\s*\(?\s*)[\"']([^\"']+)[\"'](?!\s*\+)", text):
            name, line = m.group(1), at(text, m.start())
            if not clean[m.start()].strip():
                continue  # inside a comment or a string
            if name.startswith("."):
                spot = Path(os.path.normpath(p.parent / name.split("?")[0]))
                stem = spot.with_suffix("") if spot.suffix in (".js", ".jsx", ".mjs") else spot
                tries = [spot] + [Path(str(s) + e) for s in {spot, stem} for e in (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".json", ".d.ts", ".vue", ".svelte")] + \
                        [spot / f"index{e}" for e in (".ts", ".tsx", ".js", ".jsx")]
                if not any(t.is_file() for t in tries) and not (spot / "package.json").is_file():
                    leads.add(p, line, "import not found", "High", f"imports {name}, and there is no such file")
                continue
            if name.startswith(("node:", "/", "http", "#")) or name.split("/")[0] in builtin:
                continue
            pkg = "/".join(name.split("/")[:2]) if name.startswith("@") else name.split("/")[0]
            if name.startswith(("@/", "~/")) or (paths and pkg not in declared):
                continue
            if manifest.is_file() and pkg not in declared:
                leads.add(p, line, "package not declared", "Medium", f"uses the package {pkg}, and package.json does not list it. "
                          "Check that it is real and is the one you meant")
            if online and pkg not in asked:
                asked[pkg] = ask_registry("https://registry.npmjs.org/" + pkg.replace("/", "%2F"), "npm")
                exists, note = asked[pkg]
                if exists is False and (pkg, "npm") not in gone:
                    leads.add(p, line, "package does not exist", "High", f"uses {pkg}, and npm has no package by that name. "
                              "It may be private or made up")
                elif note:
                    leads.add(p, line, "very new package", "Medium", f"{pkg} {note}")


def check_shell(p, text, leads):
    strict = re.search(r"(?m)^\s*set\s+-\w*u|set\s+-o\s+nounset", text)
    for m in re.finditer(r"\brm\s+-\w*r\w*\s+(?:-\w+\s+)*[\"']?\$\{?(\w+)\}?/?", text):
        if not strict:
            leads.add(p, at(text, m.start()), "risky delete", "High", f"deletes a path that starts with ${m.group(1)}. "
                      "If that is ever empty, it deletes from the wrong place")
    for m in re.finditer(r"\b(?:curl|wget)\b[^\n|]*\|\s*(?:sudo\s+)?(?:ba|z)?sh\b", text):
        leads.add(p, at(text, m.start()), "runs a download", "Medium", "downloads a script and runs it without looking at it")
    if not re.search(r"(?m)^\s*set\s+-\w*e|set\s+-o\s+errexit", text) and text.count("\n") > 8:
        leads.add(p, 1, "keeps going after errors", "Low", "has no set -e, so it carries on after a command fails")


def check_docker(p, text, leads):
    for m in re.finditer(r"(?mi)^\s*FROM\s+(?:--\S+\s+)?([^\s]+)", text):
        image = m.group(1)
        if image.lower() != "scratch" and "@sha256" not in image and (":" not in image.split("/")[-1] or image.endswith(":latest")):
            leads.add(p, at(text, m.start()), "version not pinned", "Low", f"{image} can change under you. Name a version")
    if not re.search(r"(?mi)^\s*USER\s+(?!root\b|0\b)\S+", text):
        leads.add(p, 1, "runs as root", "Low", "never switches to an ordinary user")


def check_workflow(p, text, leads):
    for m in re.finditer(r"\$\{\{\s*github\.(?:event\.(?:issue|pull_request|comment|review|head_commit)[\w.]*\.(?:title|body|message|ref|label)|head_ref)", text):
        leads.add(p, at(text, m.start()), "outsiders can run code", "High", "puts text an outsider controls straight into the build script")
    if "pull_request_target" in text and re.search(r"actions/checkout", text) and re.search(r"head\.(sha|ref)", text):
        leads.add(p, at(text, text.index("pull_request_target")), "outsiders can run code", "High",
                  "runs an outsider's pull request with the project's own secrets")
    for m in re.finditer(r"uses:\s*([\w.-]+/[\w./-]+)@(main|master|latest)\b", text):
        leads.add(p, at(text, m.start()), "version not pinned", "Medium", f"{m.group(1)} is taken from {m.group(2)}, which can change at any time")


# ---------------------------------------------------------------- installed tools

TOPIC = {"F821": "name not defined", "S608": "query built from text", "B608": "query built from text", "B006": "shared default", "S602": "shell command", "S604": "shell command",
         "S605": "shell command", "B602": "shell command", "B605": "shell command", "S301": "unsafe load", "B301": "unsafe load",
         "S506": "unsafe load", "B506": "unsafe load", "S501": "certificate check off", "B501": "certificate check off",
         "S113": "no time limit", "B113": "no time limit", "S311": "guessable secret", "B311": "guessable secret", "S110": "hidden error",
         "B110": "hidden error", "S112": "hidden error", "B112": "hidden error", "E722": "hidden error", "S307": "runs text as code",
         "B307": "runs text as code", "S102": "runs text as code", "B102": "runs text as code", "F811": "defined twice", "B023": "late loop value", "F632": "is with a value",
         "B012": "return in finally", "S105": "secret in the code", "S106": "secret in the code", "S107": "secret in the code",
         "S104": "open to every network", "B104": "open to every network", "B105": "secret in the code", "B106": "secret in the code", "B107": "secret in the code", "B909": "changed while looping", "S201": "debug on", "B201": "debug on",
         "ASYNC251": "blocks everything", "ASYNC210": "blocks everything", "ASYNC212": "blocks everything", "S324": "weak hash", "B324": "weak hash", "S306": "temp file", "B306": "temp file"}
QUIET = {"F401", "F841", "S101", "B101", "S404", "B404", "S403", "B403", "S603", "B603", "S607", "B607", "B905", "B904", "S310", "B310", "B007"}
HIGH = {"F821", "F822", "F823", "S608", "S602", "S605", "S501", "S307", "S506", "PLE"}


def run(cmd, cwd, timeout=180):
    env = dict(os.environ, NO_COLOR="1", PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout,
                       env=env, stdin=subprocess.DEVNULL)
    return r.returncode, r.stdout, r.stderr


def find_tool(name, root):
    """The full path of an installed tool. A copy that sits inside the project does not count, because running it would run the project."""
    exe = shutil.which(name)
    if not exe:
        return None
    homes = Path(exe).resolve().parents
    return exe if root not in homes and root not in Path(exe).absolute().parents or Path(sys.prefix) in Path(exe).absolute().parents else None


def try_tool(name, leads, ran, missing, work, exe):
    if not exe.get(name):
        missing.append(name)
        return
    try:
        work()
        ran.append(name)
    except subprocess.TimeoutExpired:
        leads.notes.append(f"{name} took too long and was stopped")
    except (OSError, ValueError, KeyError, TypeError) as e:
        leads.notes.append(f"{name} did not finish: {type(e).__name__}")


TSC = {"2801": ("never awaited", "High", "tests a promise instead of the answer, and a promise always counts as yes. An await is missing"),
       "2774": ("always yes", "Medium", "tests whether a function exists instead of calling it, so this is always yes"),
       "2588": ("changes a constant", "High", None), "2448": ("used before it exists", "High", None), "2845": ("always the same answer", "High", None),
       "2367": ("can never match", "Medium", None), "2872": ("always the same answer", "Medium", None), "2873": ("always the same answer", "Medium", None)}
TSC_BROKEN = {"1002", "1003", "1005", "1010", "1109", "1127", "1128", "1131", "1135", "1136", "1137", "1160", "1161", "1308"}
TSC_GIVEN = set("global exports module require define process Buffer setImmediate clearImmediate chrome browser Deno Bun it describe test expect before after beforeEach afterEach "
                "beforeAll afterAll context suite jest vi cy Cypress sinon chai assert element by $ $$ jQuery angular importScripts clients skipWaiting registration google gapi "
                "grecaptcha gtag ga WebSocketPair HTMLRewriter goog React JSX NodeJS".split())


def outside_tools(files, sources, root, leads):
    ran, missing = [], []
    exe = {name: find_tool(name, root) for name in ("ruff", "mypy", "bandit", "shellcheck", "tsc")}
    py = [str(p) for p in files if p.suffix.lower() == ".py"]
    sh = [str(p) for p in files if p.suffix.lower() in (".sh", ".bash")]

    def batches(items, size=200):
        return [items[i:i + size] for i in range(0, len(items), size)]

    def ruff():
        for part in batches(py):
            _, out, _ = run([exe["ruff"], "check", "--isolated", "--no-cache", "--exit-zero", "--output-format", "json",
                             "--select", "E9,F,B,S,PLE,ASYNC", *part], root)
            for i in json.loads(out or "[]"):
                code = i.get("code") or "syntax"
                if code in QUIET or ((code.startswith("S") or code == "F811") and is_test(Path(i["filename"]))) or code == "syntax" or code.startswith("E9"):
                    continue
                level = "High" if code in HIGH or code.startswith("PLE") else "Medium"
                if code == "S311":
                    level = "Low"
                leads.add(Path(i["filename"]), i["location"]["row"], TOPIC.get(code, code), level, i["message"], f"ruff {code}")

    def mypy():
        for part in batches(py):
            _, out, _ = run([exe["mypy"], "--config-file=", "--no-incremental", f"--cache-dir={os.devnull}", "--ignore-missing-imports",
                             "--explicit-package-bases", "--no-error-summary", "--show-error-codes", "--no-color-output",
                             "--check-untyped-defs", "--enable-error-code=truthy-bool", *part], root)
            for line in out.splitlines():
                m = re.match(r"(.+?):(\d+): error: (.+?)(?:\s+\[([\w-]+)\])?$", line)
                if m and (m.group(4) or "") not in ("import-untyped", "import-not-found", "var-annotated", "syntax", "misc") and \
                        (m.group(4) != "truthy-bool" or "Coroutine" in m.group(3)):
                    f = Path(m.group(1))
                    topic = f"types: {m.group(4) or 'error'}"
                    if m.group(4) == "attr-defined" and m.group(3).startswith("Module "):
                        topic = "import not found"
                    elif m.group(4) in ("truthy-bool", "unused-coroutine"):
                        topic = "never awaited"
                    elif m.group(4) in ("no-redef", "name-defined"):
                        topic = "defined twice" if m.group(4) == "no-redef" else "name not defined"
                    leads.add(f if f.is_absolute() else root / f, int(m.group(2)), topic,
                              "High" if m.group(4) in ("name-defined", "attr-defined", "call-arg", "truthy-bool", "unused-coroutine") else "Medium", m.group(3), "mypy")

    def bandit():
        for part in batches(py):
            _, out, _ = run([exe["bandit"], "-q", "-f", "json", *part], root)
            for i in json.loads(out or "{}").get("results", []):
                code = i["test_id"]
                if code in QUIET or is_test(Path(i["filename"])):
                    continue
                f = Path(i["filename"])
                leads.add(f if f.is_absolute() else root / f, i["line_number"], TOPIC.get(code, code),
                          {"HIGH": "High", "MEDIUM": "Medium"}.get(i["issue_severity"], "Low"), i["issue_text"], f"bandit {code}")

    def shellcheck():
        _, out, _ = run([exe["shellcheck"], "--norc", "-f", "json", "-S", "warning", *sh], root)
        for i in json.loads(out or "[]"):
            leads.add(Path(i["file"]), i["line"], f"SC{i['code']}", "Medium", i["message"], "shellcheck")

    def tsc():
        """TypeScript's own checker, with settings of ours, so nothing from the project is loaded and nothing is written."""
        with tempfile.TemporaryDirectory() as tmp:
            real, given = {}, []
            for n, (p, (text, _)) in enumerate(sources.items()):
                if "@flow" in text[:2000]:
                    continue
                if p.suffix.lower() in PAGES:
                    typed = re.search(r"\blang\s*=\s*[\"']?tsx?\b", read_text(p) or "")
                    copy = Path(tmp) / (f"page{n}.ts" if typed else f"page{n}.js")
                    copy.write_text(text + "\nexport {};\n", encoding="utf-8")
                    real[copy.name] = p
                    given.append(str(copy))
                else:
                    given.append(str(p))
            settings = {"allowJs": True, "checkJs": True, "noEmit": True, "strict": False, "strictNullChecks": True, "skipLibCheck": True, "target": "esnext",
                        "module": "esnext", "moduleResolution": "bundler", "moduleDetection": "force", "lib": ["esnext", "dom", "dom.iterable"], "types": [], "jsx": "react-jsx"}
            said = ""
            for _ in range(3):
                (Path(tmp) / "tsconfig.json").write_text(json.dumps({"files": given, "compilerOptions": settings}), encoding="utf-8")
                _, out, _ = run([exe["tsc"], "-p", str(Path(tmp) / "tsconfig.json"), "--pretty", "false"], tmp)
                said += out
                bad = {os.path.normcase(os.path.normpath(os.path.join(tmp, x))) for x in re.findall(r"(?m)^(.+?)\(\d+,\d+\): error TS1\d\d\d:", out)}
                left = [g for g in given if os.path.normcase(os.path.normpath(g)) not in bad]
                if not bad or not left or len(left) == len(given):
                    break
                given, settings["noResolve"] = left, True  # one file it cannot read makes it say nothing about the rest, so go again without it
        broken, seen, own = set(), set(), names_of(JS_ASYNC, sources) | names_of(JS_PLAIN, sources)
        for line in said.splitlines():
            m = re.match(r"(.+?)\((\d+),(\d+)\): error TS(\d+): (.+)", line)
            if not m:
                continue
            f, code, words_in = Path(m.group(1)), m.group(4), m.group(5)
            page = real.get(f.name)
            f = page or (f if f.is_absolute() else Path(os.path.normpath(Path(tmp) / f)))
            f = next((p for p in sources if p == f or p.name == f.name and p.resolve() == f.resolve()), None)
            if f is None:
                continue
            row, plain = int(m.group(2)), f.suffix.lower() in (".js", ".jsx", ".mjs", ".cjs")
            rest = (sources[f][1].splitlines() + [""] * row)[row - 1][int(m.group(3)) - 1:]  # the code at that spot, blank inside a comment
            if code in TSC_BROKEN and not page and f not in broken:
                broken.add(f)
                leads.add(f, row, "does not parse", "High", f"JavaScript cannot read this file: {words_in}", f"tsc {code}")
            elif not rest.strip() or rest[0] == " ":
                continue
            elif code in ("2304", "2552") and not page and plain:
                name = re.search(r"'([^']+)'", words_in)
                name, text = name.group(1) if name else "", sources[f][0]
                if "0 && (module.exports" in text:
                    continue  # a bundler wrote this list of names, and it never runs
                module = re.search(r"(?m)^\s*(?:import|export)\b|\brequire\s*\(|\bmodule\.exports\b", sources[f][1])
                if module and (f, name) not in seen and name not in TSC_GIVEN and not name.startswith("__") and not re.fullmatch(r"[A-Z][A-Z0-9_]+", name) and \
                        not re.search(rf"/\*\s*globals?\b[^*]*\b{re.escape(name)}\b", text):
                    leads.add(f, row, "name not defined", "High", words_in, f"tsc {code}")
                seen.add((f, name))
            elif code in TSC and not (code == "2367" and plain) and not (code == "2774" and re.match(r"[\w$.?!]*", rest).group(0).split(".")[-1].strip("?!") not in own):
                topic, level, words = TSC[code]
                leads.add(f, row, topic, level, words or words_in, f"tsc {code}")

    if py:
        try_tool("ruff", leads, ran, missing, ruff, exe)
        try_tool("mypy", leads, ran, missing, mypy, exe)
        try_tool("bandit", leads, ran, missing, bandit, exe)
    if sh:
        try_tool("shellcheck", leads, ran, missing, shellcheck, exe)
    if sources:
        try_tool("tsc", leads, ran, missing, tsc, exe)
    return ran, missing


def run_python_tests(root):
    try:
        code, out, err = run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--no-header"], root, 600)
    except subprocess.TimeoutExpired:
        return "The Python tests ran for ten minutes and were stopped", True
    tail = [ln for ln in (out + "\n" + err).splitlines() if ln.strip()]
    if "No module named pytest" in out + err:
        return "pytest is not installed, so the Python tests did not run", False
    if code == 5:
        return "Python tests: pytest found none to run", False
    return ("Python tests, run as python -m pytest: " if code == 0 else "Python tests FAILED, run as python -m pytest: ") + (tail[-1].strip("= ") if tail else f"exit code {code}"), code != 0


def npm_result(text):
    """What a JavaScript test run printed: (counts in words, the names of the tests that failed)."""
    lines = [re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", x).rstrip() for x in text.splitlines()]
    kinds = {"pass": "passed", "fail": "failed", "skip": "skipped", "pend": "skipped", "todo": "skipped"}
    counts = {}
    for x in lines:
        found = re.findall(r"^\s*[#\u2139]\s*(pass|fail|skipped|todo)\s+(\d+)\s*$", x)
        found = [(b, a) for a, b in found] if found else re.findall(r"(\d+) (passed|failed|skipped|todo)\b", x) if re.match(r"\s*Tests:?\s+\d", x) else \
            re.findall(r"^\s*(\d+) (?:tests? )?(passing|passed|failing|failed|pending|skipped|todo)\b", x)
        for n, word in found:
            counts.setdefault((word[:4], x), int(n))
    total = {}
    for (word, _), n in counts.items():
        total[kinds[word]] = total.get(kinds[word], 0) + n
    broken = [re.sub(r"\s*[\[(][\d.]+ ?m?s[\])]\s*$", "", m.group(1)).strip() for x in lines
              for m in [re.match(r"\s*(?:\u2716|\u2718|\u2715|\u00d7|\u25cf|not ok \d+ -|\d+\)(?= \S))\s*(.+)", x)] if m and "failing tests" not in x and "# SKIP" not in x and "# TODO" not in x]
    broken = broken or [m.group(1).strip() for x in lines for m in [re.match(r"\s*FAIL\s+(.+)", x)] if m]
    return ", ".join(f"{total[k]} {k}" for k in ("failed", "passed", "skipped") if total.get(k)), list(dict.fromkeys(broken))


def run_npm_tests(folder, root):
    try:
        wants = json.loads(read_text(folder / "package.json") or "{}")
        script = str((wants.get("scripts") or {}).get("test") or "")
    except (ValueError, AttributeError):
        return "package.json could not be read, so no JavaScript tests ran", False
    where = "" if folder == root else os.path.relpath(folder, root).replace(os.sep, "/") + ": "
    if not script or "no test specified" in script:
        return where + "package.json has no test script, so no JavaScript tests ran", False
    npm = find_tool("npm", root)
    if not npm:
        return where + "npm is not installed, so the JavaScript tests did not run", False
    try:
        code, out, err = run([npm, "test", "--silent"], folder, 600)
    except subprocess.TimeoutExpired:
        return where + "npm test ran for ten minutes and was stopped", True
    except OSError as e:
        return where + f"npm test could not start ({type(e).__name__})", False
    said, broken = npm_result(out + "\n" + err)
    if code == 0:
        return where + "npm test passed" + (f": {said}" if said else ", but printed no count"), False
    last = [x.strip() for x in (out + "\n" + err).splitlines() if x.strip()]
    why = said + (". Failed: " + "; ".join(broken[:3]) if broken else "") if said else "; ".join(broken[:3]) or (last[-1] if last else "it said nothing")
    needs = [k for k in ("dependencies", "devDependencies") if wants.get(k)]
    if needs and not (folder / "node_modules").is_dir():
        why += ". The packages it needs are not installed, which may be why"
    return where + f"npm test FAILED with code {code}: {why[:300]}", True


def run_tests(files, root):
    """What happened, one line for each set of tests, and whether anything failed."""
    done = []
    if any(p.suffix == ".py" and is_test(p) for p in files):
        done.append(run_python_tests(root))
    folders = sorted({p.parent for p in files if p.name == "package.json"} | ({root} if (root / "package.json").is_file() else set()), key=lambda f: len(f.parts))
    ran = [run_npm_tests(f, root) for f in folders[:6]]
    done += [x for x in ran if "no test script" not in x[0]] or ran[:1]
    if not done:
        return "No tests found to run", False
    return "\n".join(x for x, _ in done), any(bad for _, bad in done)


# ---------------------------------------------------------------- what changed

def changed_lines(root, ref):
    """{absolute path: set of new line numbers} since ref, including uncommitted and untracked files."""
    if ref.startswith("-"):
        raise ValueError("the name to compare with cannot start with a dash")
    git = ["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=" + os.devnull]
    code, top, err = run(git + ["rev-parse", "--show-toplevel"], root)
    if code:
        raise ValueError("this is not a git repository, so there is nothing to compare with")
    top = Path(top.strip())
    code, base, err = run(git + ["merge-base", ref, "HEAD"], root)
    if code:
        raise ValueError(f"git does not know {ref}")
    code, diff, err = run(git + ["diff", "--no-ext-diff", "--no-textconv", "--no-color", "-U0", base.strip(), "--"], root)
    if code:
        raise ValueError(f"git diff failed: {err.strip()[:200]}")
    out, current = {}, None
    for line in diff.splitlines():
        if line.startswith("+++ "):
            name = line[4:].strip().strip('"')
            current = None if name == "/dev/null" else (top / name[2:]).resolve()
            if current:
                out.setdefault(current, set())
        elif line.startswith("@@") and current:
            m = re.search(r"\+(\d+)(?:,(\d+))?", line)
            start, count = int(m.group(1)), int(m.group(2) or 1)
            out[current].update(range(start, start + count))
    code, new, _ = run(git + ["ls-files", "--others", "--exclude-standard", "--full-name"], root)
    for name in new.splitlines():
        out[(top / name).resolve()] = None
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="First pass over code: find the places worth reading closely.")
    ap.add_argument("path")
    ap.add_argument("--changed", metavar="REF", help="only report lines changed since this branch, tag or commit")
    ap.add_argument("--online", action="store_true", help="ask PyPI and npm whether the packages exist")
    ap.add_argument("--run-tests", action="store_true", help="run the project's tests, which runs its code")
    ap.add_argument("--no-tools", action="store_true", help="skip ruff, mypy, bandit, shellcheck and tsc")
    ap.add_argument("--json", metavar="FILE", help="also write every lead to this file")
    ap.add_argument("--limit", type=int, default=60, help="how many leads to print (default 60)")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    sys.setrecursionlimit(5000)
    start = Path(a.path).resolve()
    if not start.exists():
        show(f"Could not run: {a.path} does not exist", file=sys.stderr)
        return 2
    root = start if start.is_dir() else start.parent
    skipped, unopened = [], []
    files = find_files(start, skipped, unopened)
    if not files:
        show("Could not run: no code found there" + (f". It cannot read these: {not_opened(unopened, root)}" if unopened else ""), file=sys.stderr)
        return 2
    lines = None
    if a.changed:
        try:
            lines = changed_lines(root, a.changed)
        except (ValueError, OSError, subprocess.TimeoutExpired) as e:
            show(f"Could not run: {e}", file=sys.stderr)
            return 2
        if not lines:
            show(f"Nothing has changed since {a.changed}.")
            return 0
    leads = Leads(root)
    if skipped:
        leads.notes.append(f"{count(len(skipped), 'file')} too big to read: " + ", ".join(os.path.relpath(p, root) for p in skipped[:6]))
    if unopened:
        leads.notes.append(f"Did not check these, because it does not know them: {not_opened(unopened, root)}. Read them yourself")
    imports = check_python(files, root, leads)
    gone = check_declared(files, leads) if a.online else set()
    check_imports(imports, root, leads, a.online, gone)
    check_spelling(files, imports, leads)
    check_requirements(files, imports, leads)
    check_loose_js(files, leads)
    check_text(files, leads)
    check_steering(files, leads)
    sources = js_sources(files, leads)
    check_scripts(sources, files, root, leads)
    check_js_imports(files, sources, root, leads, a.online, gone)
    check_settings(files, leads)
    ran, missing = ([], []) if a.no_tools else outside_tools(files, sources, root, leads)
    items = leads.sorted()
    if lines is not None:
        items = [i for i in items if (root / i["file"]).resolve() in lines and
                 (lines[(root / i["file"]).resolve()] is None or i["line"] in lines[(root / i["file"]).resolve()])]
    tests, failed = run_tests(files, root) if a.run_tests else ("", False)
    langs = {}
    for p in files:
        if p.suffix.lower() in LANG:
            langs[LANG[p.suffix.lower()]] = langs.get(LANG[p.suffix.lower()], 0) + 1
    if a.json:
        Path(a.json).write_text(json.dumps({"leads": items, "notes": leads.notes, "ran": ran, "missing": missing, "languages": langs,
                                            "tests": tests, "tests_failed": failed}, indent=2), encoding="utf-8")
    counts = ", ".join(f"{n} {k}" for k, n in sorted(langs.items(), key=lambda x: -x[1])) or str(len(files))
    pages = sum(1 for p in sources if p.suffix.lower() in PAGES)
    show(f"Read {counts} file{'' if (sum(langs.values()) or len(files)) == 1 else 's'}" + (f", and the scripts inside {count(pages, 'web page')}" if pages else ""))
    if lines is not None:
        show(f"Showing only lines changed since {a.changed}, in {len(lines)} file{'' if len(lines) == 1 else 's'}")
    if not a.no_tools:
        show("Tools used: " + (", ".join(ran) or "none") + (". Not installed: " + ", ".join(missing) if missing else ""))
    if sources and "tsc" not in ran:
        show("No outside tool read the JavaScript, only this script's own checks. Read it with extra care")
    unread = sorted(set(langs) - {"Python", "JavaScript", "TypeScript", "Shell"})
    if unread:
        show(f"Only checked for secrets and unfinished work: {', '.join(unread)}. Read these yourself")
    for n in leads.notes:
        show("Note: " + n)
    if tests:
        show(tests)
    total = {k: sum(1 for i in items if i["level"] == k) for k in ORDER}
    if not items:
        show("\nNo leads. That means these checks found nothing. It does not mean the code is right.")
        return 1 if failed else 0
    show(f"\n{count(len(items), 'lead')}: {total['High']} high, {total['Medium']} medium, {total['Low']} low. Read each one before you report it.")
    for i in items[:a.limit]:
        also = [b for b in i["by"] if b != "this script"]
        show(f"  {i['level']:<6} {i['file']}:{i['line']}  {i['topic']}: {i['text']}" + (f"  ({', '.join(also)})" if also else ""))
    if len(items) > a.limit:
        show(f"  ... and {len(items) - a.limit} more. Use --limit or --json to see them")
    return 1


if __name__ == "__main__":
    sys.exit(main())
