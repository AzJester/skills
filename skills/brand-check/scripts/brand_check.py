#!/usr/bin/env python3
"""Check a finished file against the Astrion 2026 brand.

Usage:
    python3 brand_check.py FILE [FILE ...]

Reads .docx, .pptx, .html/.htm, .css, .svg, .md, .txt and .json. Reports:
  ERROR  retired 2025 colors or fonts, the retired EDGE expansion, template sample copy left in
  WARN   off-palette colors, non-brand fonts, em dashes, hype words, "unmanned",
         titles, headings or subtitles that end with a period,
         template speaker notes left in, handling markings to verify
  INFO   [CONFIRM ...] placeholders still waiting for the author
Exit code 1 when any ERROR is found.
"""
import html as htmllib
import re
import sys
import zipfile
from pathlib import Path

BRAND = {
    "Void": "050607", "Carbon": "0B0D10", "Gunmetal": "171B22", "Bone": "EEEDE7", "Steel": "8A8F99",
    "Ion": "23CEF0", "Flare": "E2FDFF",
    "Signal Light": "F3F4F1", "Ink": "111418", "Ion Tint": "E6F8FA", "Template cyan": "38DBF0",
    "Secondary on white": "585A5D", "Hairline": "D5D7D8", "Bone 70% on Void": "A8A8A4",
    "Neutral series on light": "9EA2A8", "Site light section": "E3E3DD", "Risk text": "FF777B",
    "White": "FFFFFF", "Black": "000000",
}
RETIRED = {
    "442C81": "Force (2025 purple)", "29AAE1": "Sky (2025 blue)", "1ED872": "Refraction (2025)",
    "4DD3F7": "Daylight (2025)", "9382F9": "Zenith (2025)", "222230": "Midnight (2025)",
    "DDDDDD": "Platinum (2025)", "BDBDBD": "Silver (2025)", "FFAF2E": "Supernova (2025)",
    "FC5442": "Twilight (2025)", "307EEF": "Water (2025)", "F1E9DB": "Alabaster (2025)",
    "301D64": "Force gradient (2025)", "1C0E47": "Force gradient (2025)", "090910": "Midnight gradient (2025)",
    "333347": "Midnight gradient (2025)",
}
FONT_OK = {"archivo", "space grotesk", "jetbrains mono"}
FONT_FALLBACK = {"arial narrow", "arial", "consolas", "system-ui", "sans-serif", "monospace", "ui-monospace",
                 "inherit", "initial", "var", "-apple-system", "blinkmacsystemfont", "segoe ui", "helvetica",
                 "helvetica neue", "cambria math", "symbol", "wingdings"}
FONT_RETIRED = {"obvia", "verdana"}
HYPE = ["world-class", "world class", "best-in-class", "best in class", "cutting-edge", "cutting edge",
        "revolutionary", "game-changing", "game changer", "next-gen", "synergy", "synergize", "seamless",
        "robust", "holistic", "leverage", "turnkey", "bleeding-edge", "state-of-the-art"]
TEMPLATE_LEFTOVERS = ["5,500", "23 AUGUST 2026", "PROGRAM / AUDIENCE", "ILLUSTRATIVE TEMPLATE DATA",
                      "ILLUSTRATIVE STRUCTURE", "ILLUSTRATIVE SEQUENCE", "BUILT FROM THE CURRENT ASTRION EDGE BRAND ENVIRONMENT",
                      "POWERPOINT TEMPLATE", "Use this layout", "USE THE SYSTEM, NOT THE DECORATION",
                      "Every section should create the need for the one that follows"]
MARKINGS = re.compile(r"\b(CUI|CONTROLLED UNCLASSIFIED|(?:TOP )?SECRET//|CONFIDENTIAL//|UNCLASSIFIED//|NOFORN|FOUO)\b")


def hexdist(a, b):
    return max(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) for i in (0, 2, 4))


def classify_color(h):
    h = h.upper()
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    h = h[:6]
    if h in RETIRED:
        return "ERROR", f"#{h} is {RETIRED[h]}"
    name, best = min(((n, hexdist(h, v)) for n, v in BRAND.items()), key=lambda t: t[1])
    if best <= 4:
        return None, None
    return "WARN", f"#{h} is off-palette (nearest brand color: {name} #{BRAND[name]})"


TAGLINE = "DEFEND THIS WORLD. BUILD THE NEXT."


def ends_with_period(t):
    t = re.sub(r"[\s\u2122\u00ae]+$", "", t)
    return t.endswith(".") and not t.endswith("..") and TAGLINE not in t.upper()


def titles(path, ext, raw):
    """Return the text of titles, headings and subtitles in the file."""
    out = []
    if ext == ".docx":
        doc = zipfile.ZipFile(path).read("word/document.xml").decode("utf-8", "ignore")
        for para in re.findall(r"<w:p[ >].*?</w:p>", doc, flags=re.S):
            st = re.search(r'<w:pStyle w:val="([^"]+)"', para)
            if st and re.match(r"(Heading\d|Title|Subtitle|Label)$", st.group(1)):
                out.append(htmllib.unescape("".join(re.findall(r"<w:t(?:\s[^>]*)?>([^<]*)</w:t>", para))))
    elif ext == ".pptx":
        z = zipfile.ZipFile(path)
        for n in sorted(x for x in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", x)):
            xml = z.read(n).decode("utf-8", "ignore")
            for sp in re.findall(r"<p:sp>.*?</p:sp>", xml, flags=re.S):
                is_title = re.search(r'<p:ph[^>]*type="(title|ctrTitle|subTitle)"', sp) or re.search(r'<p:cNvPr[^>]*name="[^"]*title[^"]*"', sp, flags=re.I)
                if is_title:
                    paras = re.findall(r"<a:p[ >].*?</a:p>", sp, flags=re.S)
                    lines = [htmllib.unescape("".join(re.findall(r"<a:t(?:\s[^>]*)?>([^<]*)</a:t>", x))).strip() for x in paras]
                    t = " ".join(l for l in lines if l)
                    if t:
                        out.append(f"{n.split('/')[-1][:-4]}: {t}")
    elif ext in (".html", ".htm"):
        body = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
        for m in re.finditer(r"<(h[1-6])\b[^>]*>(.*?)</\1>|<(\w+)\b[^>]*class=\"[^\"]*\b(display|editorial)\b[^\"]*\"[^>]*>(.*?)</\3>", body, flags=re.S | re.I):
            inner = m.group(2) if m.group(2) is not None else m.group(5)
            out.append(htmllib.unescape(re.sub(r"<[^>]+>", " ", inner)).strip())
    elif ext == ".md":
        out = [l.lstrip("#").strip() for l in raw.splitlines() if l.startswith("#")]
    return out


def read_package(path):
    """Return (text_by_part, xml_blob, notes_text) for docx/pptx."""
    z = zipfile.ZipFile(path)
    names = z.namelist()
    parts, xml, notes = [], [], []
    for n in names:
        if not n.endswith(".xml"):
            continue
        data = z.read(n).decode("utf-8", "ignore")
        if re.match(r"(word/(document|header\d*|footer\d*|footnotes)\.xml)|(ppt/slides/slide\d+\.xml)", n):
            texts = re.findall(r"<(?:w|a):t(?:\s[^>]*)?>([^<]*)</(?:w|a):t>", data)
            label = n.split("/")[-1].replace(".xml", "")
            parts.append((label, htmllib.unescape(" ".join(texts))))
            xml.append(data)
        elif re.match(r"ppt/notesSlides/notesSlide\d+\.xml", n):
            notes.append((n.split("/")[-1], htmllib.unescape(" ".join(re.findall(r"<a:t>([^<]*)</a:t>", data)))))
        elif re.match(r"word/styles\.xml|ppt/slideLayouts/|ppt/slideMasters/|ppt/theme/", n):
            xml.append(data)
    return parts, "\n".join(xml), notes


def check(path):
    p = Path(path)
    ext = p.suffix.lower()
    findings = []
    add = lambda level, msg: findings.append((level, msg))
    notes = []
    if ext in (".docx", ".pptx"):
        parts, blob, notes = read_package(p)
        colors = re.findall(r'<a:srgbClr val="([0-9A-Fa-f]{6})"', blob)
        colors += re.findall(r'<w:color w:val="([0-9A-Fa-f]{6})"', blob)
        colors += re.findall(r'\bw:(?:fill|color)="([0-9A-Fa-f]{6})"', blob)
        fonts = re.findall(r'(?:w:ascii|w:hAnsi|typeface)="([^"]+)"', blob)
    else:
        raw = p.read_text(encoding="utf-8", errors="ignore")
        blob = raw
        colors = [c for c in re.findall(r"#([0-9A-Fa-f]{8}|[0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})\b", raw)]
        fonts = []
        for decl in re.findall(r"font-family\s*:\s*([^;}\"]+(?:\"[^\"]*\"[^;}]*)*)", raw):
            fonts += [f.strip().strip("'\"") for f in decl.split(",")]
        fonts += re.findall(r'font-family="([^"]+)"', raw)
        if ext in (".html", ".htm", ".svg"):
            body = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
            text = htmllib.unescape(re.sub(r"<[^>]+>", " ", body))
        else:
            text = raw
        parts = [(p.name, text)]

    seen = set()
    for c in colors:
        level, msg = classify_color(c)
        if level and msg not in seen:
            seen.add(msg)
            add(level, msg)

    fseen = set()
    for f in fonts:
        key = f.strip().lower()
        if not key or key.startswith("+") or key.startswith("var(") or key in fseen:
            continue
        fseen.add(key)
        if key in FONT_RETIRED:
            add("ERROR", f"font '{f}' is a retired 2025 font")
        elif not any(key.startswith(ok) for ok in FONT_OK) and key not in FONT_FALLBACK:
            add("WARN", f"font '{f}' is not a brand font (Archivo, Space Grotesk, JetBrains Mono)")

    for label, text in parts:
        where = f" [{label}]" if len(parts) > 1 else ""
        if "—" in text:
            add("WARN", f"em dash used {text.count(chr(0x2014))}x{where}")
        low = text.lower()
        for w in HYPE:
            if re.search(r"\b" + re.escape(w) + r"\b", low):
                add("WARN", f"hype word '{w}'{where}")
        if re.search(r"\bunmanned\b", low):
            add("WARN", f"'unmanned' found; the brand says 'uncrewed'{where}")
        if "guaranteed excellence" in low or "engineering delivered" in low:
            add("ERROR", f"retired 2025 EDGE expansion{where}")
        for t in TEMPLATE_LEFTOVERS:
            if t.lower() in low:
                add("ERROR", f"template sample copy left in: '{t}'{where}")
        for m in sorted(set(MARKINGS.findall(text))):
            add("WARN", f"handling marking '{m}' present{where}: confirm it came from Astrion Security's approved master")
        for m in re.findall(r"\[CONFIRM[^\]]*\]", text):
            add("INFO", f"placeholder awaiting the author: {m}{where}")

    for t in titles(p, ext, "" if ext in (".docx", ".pptx") else blob):
        if ends_with_period(t):
            add("WARN", f"title or subtitle ends with a period: '{t.strip()[:70]}'")

    left = [n for n, t in notes if "[Template Guidance]" in t]
    if left:
        add("WARN", f"{len(left)} slide(s) still carry the template's speaker notes ([Template Guidance])")
    return findings


def main(files):
    worst = 0
    for f in files:
        res = check(f)
        print(f"\n{f}")
        if not res:
            print("  PASS  no brand issues found")
            continue
        order = {"ERROR": 0, "WARN": 1, "INFO": 2}
        for level, msg in sorted(res, key=lambda r: order[r[0]]):
            print(f"  {level:5s} {msg}")
        if any(l == "ERROR" for l, _ in res):
            worst = 1
        counts = {k: sum(1 for l, _ in res if l == k) for k in order}
        print(f"  ---- {counts['ERROR']} error(s), {counts['WARN']} warning(s), {counts['INFO']} note(s)")
    return worst


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
