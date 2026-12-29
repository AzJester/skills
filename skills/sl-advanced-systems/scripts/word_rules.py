#!/usr/bin/env python3
"""S&L Advanced Systems Word rules: apply them to a file, or check a file.

  python word_rules.py apply in.docx out.docx [--no-embed]
  python word_rules.py check file.docx [--allow-placeholders]

Rules (set by Shane Turner, they override the brand kit's own Word files):
  margins   Word "Narrow": 0.5 in on all four sides
  body      normal text is justified
  tables    cell text is 10 pt or smaller and never justified

`apply` works on .docx and .dotx and keeps the wording untouched. The output
extension decides the type. `check` exits 1 when a rule is broken.
"""
import os, re, sys, uuid, zipfile
from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
RELS = "http://schemas.openxmlformats.org/package/2006/relationships"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "assets", "fonts", "desktop")
MARGIN, HEADER = 720, 360          # 0.5 in margins, 0.25 in header and footer
TABLE_MAX = 20                     # half-points, 10 pt
BRAND_FONTS = {"Manrope", "Inter", "DM Mono"}
SYMBOL_FONTS = {"Symbol", "Wingdings", "Courier New", "Segoe UI Symbol", "Cambria Math"}
PALETTE = {"F7F9FD", "102541", "174ED1", "415873", "DDEAFF", "FFFFFF", "6F84A0",
           "CFDBEA", "A43817", "075D66", "5C9DFF"}
# Paragraph styles that are never justified.
SHORT = re.compile(r"heading|title|caption|label|toc|header|footer|masthead|figure|name|"
                   r"address|subject|mantra|promise|topic|question|offer|small|action|"
                   r"table|envelope|signature|date|macro|code", re.I)
HEAD = re.compile(r"heading|title|offer|topic|question", re.I)

def q(t): return "{%s}%s" % (W, t)

ORDER = {
 "pPr": "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr suppressLineNumbers pBdr shd tabs suppressAutoHyphens kinsoku wordWrap overflowPunct topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd snapToGrid spacing ind contextualSpacing mirrorIndents suppressOverlap jc textDirection textAlignment textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange",
 "rPr": "rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow emboss imprint noProof snapToGrid vanish webHidden color spacing w kern position sz szCs highlight u effect bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish oMath",
 "tblPr": "tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing tblInd tblBorders shd tblLayout tblCellMar tblLook tblCaption tblDescription tblPrChange",
 "tblCellMar": "top left start bottom right end",
 "tblBorders": "top left start bottom right end insideH insideV",
 "tcPr": "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark",
 "tcMar": "top left start bottom right end",
}
ORDER = {k: {n: i for i, n in enumerate(v.split())} for k, v in ORDER.items()}

def tidy(root):
    """Put property children in schema order. Word can refuse files that do not."""
    for tag, order in ORDER.items():
        for el in root.iter(q(tag)):
            kids = list(el)
            want = sorted(kids, key=lambda k: order.get(etree.QName(k).localname, 999))
            if kids != want:
                for k in kids: el.remove(k)
                el.extend(want)
    for shd in root.iter(q("shd")):
        if shd.get(q("val")) is None: shd.set(q("val"), "clear")
        if shd.get(q("color")) is None: shd.set(q("color"), "auto")
    for z in root.iter(q("zoom")):
        if z.get(q("percent")) is None: z.set(q("percent"), "100")
    for f in root.iter(q("fldSimple")):
        if len(f) == 0:
            r = etree.SubElement(f, q("r")); etree.SubElement(r, q("t")).text = "1"

def sub(parent, tag, first=False):
    el = parent.find(q(tag))
    if el is None:
        el = etree.Element(q(tag))
        parent.insert(0, el) if first else parent.append(el)
    return el

def setv(parent, tag, val): sub(parent, tag).set(q("val"), str(val))
def getv(parent, tag):
    el = parent.find(q(tag)) if parent is not None else None
    return None if el is None else el.get(q("val"))
def drop(parent, tag):
    el = parent.find(q(tag)) if parent is not None else None
    if el is not None: parent.remove(el)

class Styles:
    def __init__(self, root):
        self.root = root
        self.by = {s.get(q("styleId")): s for s in root.iter(q("style"))}
        self.default = next((k for k, s in self.by.items()
                             if s.get(q("type")) == "paragraph" and s.get(q("default")) in ("1", "true")), "Normal")
        self.dtable = next((k for k, s in self.by.items()
                            if s.get(q("type")) == "table" and s.get(q("default")) in ("1", "true")), None)
    def name(self, sid):
        s = self.by.get(sid); return (getv(s, "name") if s is not None else None) or sid or "Normal"
    def chain(self, sid):
        seen = set()
        while sid in self.by and sid not in seen:
            seen.add(sid); yield self.by[sid]; sid = getv(self.by[sid], "basedOn")
    def look(self, sid, props, tag, table=None):
        """Direct style, then table style, then document defaults."""
        for s in self.chain(sid or self.default):
            v = getv(s.find(q(props)), tag)
            if v is not None: return v
        if table is not False and table is not None:
            for s in self.chain(table):
                v = getv(s.find(q(props)), tag)
                if v is not None: return v
        d = self.root.find(q("docDefaults"))
        if d is not None:
            box = d.find(q(props + "Default"))
            if box is not None: return getv(box.find(q(props)), tag)
        return None

def table_of(p):
    """Nearest enclosing table, unless a text box sits in between."""
    for a in p.iterancestors():
        if a.tag == q("txbxContent"): return None
        if a.tag == q("tbl"): return a
    return None

def in_box(p): return any(a.tag == q("txbxContent") for a in p.iterancestors())
def text(p): return "".join(t.text or "" for t in p.iter(q("t")))
def pstyle(p): return getv(p.find(q("pPr")), "pStyle")
def tstyle(t, st): return getv(t.find(q("tblPr")), "tblStyle") or st.dtable

# ---------------------------------------------------------------- styles
GRID = """<w:style xmlns:w="%s" w:type="table" w:customStyle="1" w:styleId="SLGrid"><w:name w:val="SL Grid"/>
<w:basedOn w:val="TableNormal"/><w:uiPriority w:val="59"/><w:qFormat/>
<w:pPr><w:spacing w:before="0" w:after="0" w:line="264" w:lineRule="auto"/><w:jc w:val="left"/></w:pPr>
<w:rPr><w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr>
<w:tblPr><w:tblStyleRowBandSize w:val="1"/><w:tblBorders><w:bottom w:val="single" w:sz="5" w:space="0" w:color="CFDBEA"/>
<w:insideH w:val="single" w:sz="5" w:space="0" w:color="CFDBEA"/></w:tblBorders>
<w:tblCellMar><w:top w:w="80" w:type="dxa"/><w:left w:w="120" w:type="dxa"/><w:bottom w:w="80" w:type="dxa"/><w:right w:w="120" w:type="dxa"/></w:tblCellMar></w:tblPr>
<w:tblStylePr w:type="firstRow"><w:rPr><w:b/><w:color w:val="FFFFFF"/></w:rPr><w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="102541"/></w:tcPr></w:tblStylePr>
<w:tblStylePr w:type="firstCol"><w:rPr><w:b/></w:rPr></w:tblStylePr>
<w:tblStylePr w:type="band1Horz"><w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="F7F9FD"/></w:tcPr></w:tblStylePr>
</w:style>""" % W

def fix_styles(root):
    st = Styles(root)
    # Move Normal's own formatting to the document defaults. A paragraph style
    # beats a table style, so anything left on Normal would leak into new tables.
    dd = sub(root, "docDefaults", first=True)
    rd = sub(sub(dd, "rPrDefault", first=True), "rPr")
    pd = sub(sub(dd, "pPrDefault"), "pPr")
    normal = st.by.get(st.default)
    if normal is not None:
        np_, nr = normal.find(q("pPr")), normal.find(q("rPr"))
        for src, dst, tags in ((np_, pd, ("spacing", "jc")),
                               (nr, rd, ("sz", "szCs", "color", "rFonts", "b", "i"))):
            if src is None: continue
            for t in tags:
                el = src.find(q(t))
                if el is None: continue
                src.remove(el)
                if t in ("b", "i") and el.get(q("val")) in ("0", "false"): continue
                drop(dst, t); dst.append(el)
        for x in (np_, nr):
            if x is not None and len(x) == 0: normal.remove(x)
    setv(pd, "jc", "both")
    sz = getv(rd, "sz")
    if sz: setv(rd, "szCs", sz)
    for sid, s in st.by.items():
        kind = s.get(q("type"))
        if kind == "paragraph" and sid != st.default:
            pp = s.find(q("pPr"))
            jc = getv(pp, "jc")
            if SHORT.search(st.name(sid)):
                if jc in (None, "both", "start"): setv(sub_ppr(s), "jc", "left")
                if re.search(r"table", st.name(sid), re.I):
                    v = getv(s.find(q("rPr")), "sz")
                    if v and int(v) > TABLE_MAX: setv(s.find(q("rPr")), "sz", TABLE_MAX)
            elif jc in ("left", "start"): pp.remove(pp.find(q("jc")))
        elif kind == "table" and sid != st.dtable:
            setv(sub_ppr(s), "jc", "left")
            rp = s.find(q("rPr"))
            if rp is None:
                rp = etree.Element(q("rPr"))
                s.find(q("pPr")).addnext(rp)
            if int(getv(rp, "sz") or 99) > TABLE_MAX: setv(rp, "sz", TABLE_MAX); setv(rp, "szCs", TABLE_MAX)
    if "SLGrid" not in st.by and st.dtable == "TableNormal": root.append(etree.fromstring(GRID))
    return Styles(root)

def sub_ppr(s):
    """pPr of a style, created in the right place."""
    pp = s.find(q("pPr"))
    if pp is None:
        pp = etree.Element(q("pPr"))
        after = [c for c in s if etree.QName(c).localname in
                 ("rPr", "tblPr", "trPr", "tcPr", "tblStylePr")]
        after[0].addprevious(pp) if after else s.append(pp)
    return pp

# ---------------------------------------------------------------- body
def sections(root): return list(root.iter(q("sectPr")))

def width(sec):
    s, m = sec.find(q("pgSz")), sec.find(q("pgMar"))
    if s is None or m is None: return None
    return int(s.get(q("w"))) - int(float(m.get(q("left")))) - int(float(m.get(q("right"))))

def scale_part(root, old, new):
    """Stretch full-width tables, tabs and pictures to the wider text area."""
    k = new / old
    if abs(k - 1) < .005: return
    for t in root.iter(q("tbl")):
        if any(a.tag == q("tbl") for a in t.iterancestors()): continue
        grid = [int(g.get(q("w")) or 0) for g in t.iter(q("gridCol"))]
        if sum(grid) < old * .9: continue
        for g in t.iter(q("gridCol")):
            if g.get(q("w")): g.set(q("w"), str(round(int(g.get(q("w"))) * k)))
        for c in list(t.iter(q("tcW"))) + list(t.iter(q("tblW"))):
            if c.get(q("type")) == "dxa": c.set(q("w"), str(round(int(float(c.get(q("w")))) * k)))
    for tab in root.iter(q("tab")):
        pos = tab.get(q("pos"))
        if pos and abs(int(pos) - old) < 40: tab.set(q("pos"), str(new))
    emu = 635
    for ext in root.iter("{%s}extent" % WP):
        cx, cy = int(ext.get("cx")), int(ext.get("cy"))
        if abs(cx - old * emu) > 40000: continue
        nx, ny = new * emu, round(cy * k)
        ext.set("cx", str(nx)); ext.set("cy", str(ny))
        for e in ext.getparent().iter("{%s}ext" % A):
            if e.get("cx") == str(cx): e.set("cx", str(nx)); e.set("cy", str(ny))

def pad(root, header):
    """Keep the running head and foot off the text now that margins are narrow."""
    ps = root.findall(q("p"))
    if not ps or not any(p.find(".//" + q("t")) is not None or p.find(".//" + q("drawing")) is not None for p in ps): return
    p, side = (ps[-1], "after") if header else (ps[0], "before")
    sp = sub(sub(p, "pPr", first=True), "spacing")
    if int(sp.get(q(side)) or 0) < 200: sp.set(q(side), "200")

def fix_paras(root, st):
    for p in root.iter(q("p")):
        pp, t, name = p.find(q("pPr")), table_of(p), st.name(pstyle(p))
        jc = getv(pp, "jc")
        if t is not None:
            eff = jc or st.look(pstyle(p), "pPr", "jc", tstyle(t, st))
            if eff in (None, "both", "distribute"): setv(sub(p, "pPr", first=True), "jc", "left")
            if HEAD.search(name): continue
            base = int(st.look(pstyle(p), "rPr", "sz", tstyle(t, st)) or 20)
            for r in p.iter(q("r")):
                rp = r.find(q("rPr"))
                own = getv(rp, "sz")
                if int(own or base) > TABLE_MAX:
                    rp = sub(r, "rPr", first=True); setv(rp, "sz", TABLE_MAX); setv(rp, "szCs", TABLE_MAX)
        elif in_box(p):
            if jc is None: setv(sub(p, "pPr", first=True), "jc", "left")
        elif not SHORT.search(name):
            if any(b.get(q("type")) in (None, "textWrapping") for b in p.iter(q("br"))):
                setv(sub(p, "pPr", first=True), "jc", "left")       # forced breaks would stretch
            elif jc in ("left", "start"): drop(pp, "jc")

# ---------------------------------------------------------------- fonts
EMBED = [("Inter", "Regular", "Inter_400Regular"), ("Inter", "Bold", "Inter_700Bold"),
         ("Inter", "Italic", "Inter_400Regular_Italic"), ("Inter", "BoldItalic", "Inter_700Bold_Italic"),
         ("Manrope", "Regular", "Manrope_400Regular"), ("Manrope", "Bold", "Manrope_700Bold"),
         ("DM Mono", "Regular", "DMMono_400Regular")]

def embed(parts):
    """Embed the three brand fonts so recipients see them without installing."""
    if "word/fontTable.xml" not in parts: return
    ft = etree.fromstring(parts["word/fontTable.xml"])
    relp = "word/_rels/fontTable.xml.rels"
    rels = etree.fromstring(parts[relp]) if relp in parts else etree.Element("{%s}Relationships" % RELS, nsmap={None: RELS})
    if any(e.tag.startswith(q("embed")) for e in ft.iter() if isinstance(e.tag, str)): return
    for i, (fam, face, fn) in enumerate(EMBED, 1):
        path = os.path.join(FONTS, fn + ".ttf")
        if not os.path.exists(path): return
        data = bytearray(open(path, "rb").read())
        key = str(uuid.uuid5(uuid.NAMESPACE_DNS, "sl-" + fn)).upper()
        kb = bytes.fromhex(key.replace("-", ""))[::-1]
        for n in range(32): data[n] ^= kb[n % 16]
        parts["word/fonts/font%d.odttf" % i] = bytes(data)
        etree.SubElement(rels, "{%s}Relationship" % RELS, Id="rIdF%d" % i, Target="fonts/font%d.odttf" % i,
                         Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/font")
        f = next((x for x in ft.iter(q("font")) if x.get(q("name")) == fam), None)
        if f is None:
            f = etree.SubElement(ft, q("font")); f.set(q("name"), fam)
            for tag, v in (("charset", "00"), ("family", "swiss"), ("pitch", "variable")):
                etree.SubElement(f, q(tag)).set(q("val"), v)
        e = etree.SubElement(f, q("embed" + face)); e.set("{%s}id" % R, "rIdF%d" % i); e.set(q("fontKey"), "{%s}" % key)
    parts["word/fontTable.xml"] = dump(ft); parts[relp] = dump(rels)
    ct = etree.fromstring(parts["[Content_Types].xml"])
    if not any(d.get("Extension") == "odttf" for d in ct):
        d = etree.Element("{%s}Default" % CT, Extension="odttf",
                          ContentType="application/vnd.openxmlformats-officedocument.obfuscatedFont")
        ct.insert(0, d)
    parts["[Content_Types].xml"] = dump(ct)

SETTINGS_BEFORE = {  # elements that must precede each inserted one
 "embedTrueTypeFonts": "writeProtection view zoom removePersonalInformation removeDateAndTime doNotDisplayPageBoundaries displayBackgroundShape printPostScriptOverText printFractionalCharacterWidth printFormsData",
 "saveSubsetFonts": "embedTrueTypeFonts embedSystemFonts",
 "defaultTableStyle": "SKIP"}

def fix_settings(root, embedded, has_grid):
    if embedded and root.find(q("embedTrueTypeFonts")) is None:
        pre = SETTINGS_BEFORE["embedTrueTypeFonts"].split()
        at = 0
        for i, c in enumerate(root):
            if etree.QName(c).localname in pre: at = i + 1
        root.insert(at, etree.Element(q("embedTrueTypeFonts")))
    if has_grid and root.find(q("defaultTableStyle")) is None:
        el = etree.Element(q("defaultTableStyle")); el.set(q("val"), "SLGrid")
        later = "evenAndOddHeaders bookFoldRevPrinting bookFoldPrinting bookFoldPrintingSheets drawingGridHorizontalSpacing drawingGridVerticalSpacing displayHorizontalDrawingGridEvery displayVerticalDrawingGridEvery doNotUseMarginsForDrawingGridOrigin drawingGridHorizontalOrigin drawingGridVerticalOrigin doNotShadeFormData noPunctuationKerning characterSpacingControl printTwoOnOne strictFirstAndLastChars noLineBreaksAfter noLineBreaksBefore savePreviewPicture doNotValidateAgainstSchema saveInvalidXml ignoreMixedContent alwaysShowPlaceholderText doNotDemarcateInvalidXml saveXmlDataOnly useXSLTWhenSaving saveThroughXslt showXMLTags alwaysMergeEmptyNamespace updateFields hdrShapeDefaults footnotePr endnotePr compat docVars rsids".split()
        nxt = next((c for c in root if etree.QName(c).localname in later), None)
        nxt.addprevious(el) if nxt is not None else root.append(el)

def dump(root): return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)

def read(path):
    with zipfile.ZipFile(path) as z:
        return {n: z.read(n) for n in z.namelist() if not n.endswith("/")}

def write(parts, path):
    ct = parts["[Content_Types].xml"]
    a = b"wordprocessingml.document.main+xml"; b = b"wordprocessingml.template.main+xml"
    parts["[Content_Types].xml"] = ct.replace(a, b) if path.lower().endswith(".dotx") else ct.replace(b, a)
    names = ["[Content_Types].xml"] + [n for n in parts if n != "[Content_Types].xml"]
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for n in names: z.writestr(n, parts[n])

def apply(src, dst, embed_fonts=True):
    parts = read(src)
    styles = etree.fromstring(parts["word/styles.xml"])
    st = fix_styles(styles)
    doc = etree.fromstring(parts["word/document.xml"])
    secs = sections(doc)
    old = width(secs[-1])
    for s in secs:
        m = sub(s, "pgMar")
        for side in ("top", "right", "bottom", "left"): m.set(q(side), str(MARGIN))
        m.set(q("header"), str(HEADER)); m.set(q("footer"), str(HEADER)); m.set(q("gutter"), "0")
    new = width(secs[-1])
    for n in list(parts):
        if re.fullmatch(r"word/(document|header\d*|footer\d*|footnotes|endnotes)\.xml", n):
            root = doc if n == "word/document.xml" else etree.fromstring(parts[n])
            if old: scale_part(root, old, new)
            if n == "word/document.xml": fix_paras(root, st)
            elif "/header" in n or "/footer" in n: pad(root, "/header" in n)
            tidy(root); parts[n] = dump(root)
    tidy(styles); parts["word/styles.xml"] = dump(styles)
    if embed_fonts: embed(parts)
    if "word/settings.xml" in parts:
        s = etree.fromstring(parts["word/settings.xml"])
        fix_settings(s, "word/_rels/fontTable.xml.rels" in parts, "SLGrid" in st.by); tidy(s)
        parts["word/settings.xml"] = dump(s)
    write(parts, dst)

# ---------------------------------------------------------------- check
def check(path, placeholders=False):
    parts = read(path); st = Styles(etree.fromstring(parts["word/styles.xml"]))
    doc = etree.fromstring(parts["word/document.xml"]); bad, warn = [], []
    for i, s in enumerate(sections(doc), 1):
        m = s.find(q("pgMar"))
        for side in ("top", "right", "bottom", "left"):
            v = int(float(m.get(q(side))))
            if v != MARGIN: bad.append("Section %d: %s margin is %.2f in, should be 0.50 in" % (i, side, v / 1440))
    tables = 0
    for t in doc.iter(q("tbl")):
        tables += 1
    for p in doc.iter(q("p")):
        body = text(p)
        if not body.strip(): continue
        t, sid = table_of(p), pstyle(p); name = st.name(sid); jc = getv(p.find(q("pPr")), "jc")
        snip = '"%s"' % body.strip()[:50]
        if t is not None:
            ts = tstyle(t, st); eff = jc or st.look(sid, "pPr", "jc", ts)
            if eff in ("both", "distribute"): bad.append("Table text is justified: " + snip)
            if not HEAD.search(name):
                base = st.look(sid, "rPr", "sz", ts) or 20
                big = max([int(getv(r.find(q("rPr")), "sz") or base) for r in p.iter(q("r"))] or [0])
                if big > TABLE_MAX: bad.append("Table text is %.1f pt, limit is 10: %s" % (big / 2, snip))
        elif not in_box(p) and not SHORT.search(name):
            if any(True for b in p.iter(q("br")) if b.get(q("type")) in (None, "textWrapping")): continue
            eff = jc or st.look(sid, "pPr", "jc")
            if eff in ("center", "right", "end"): warn.append("Body text is %s: %s" % (eff, snip))
            elif eff != "both": bad.append("Body text is not justified: " + snip)
    everything = [n for n in parts if re.fullmatch(r"word/(document|header\d*|footer\d*|footnotes)\.xml", n)]
    fonts, colors = set(), set()
    for n in everything:
        root = etree.fromstring(parts[n]); words = "\n".join(text(p) for p in root.iter(q("p")))
        if "\u2014" in words: bad.append("Em dash found in " + n)
        if re.search(r"S&L Milestone|S&L Solutions", words): bad.append("Old company name found in " + n)
        if not placeholders:
            for h in sorted(set(re.findall(r"\[[A-Za-z][^\]\d]{3,}\]", words)))[:6]: warn.append("Placeholder left: " + h)
        for f in root.iter(q("rFonts")): fonts |= {f.get(q(a)) for a in ("ascii", "hAnsi") if f.get(q(a))}
        for c in root.iter(q("color")): colors.add((c.get(q("val")) or "auto").upper())
        for c in root.iter(q("shd")): colors.add((c.get(q("fill")) or "auto").upper())
    extra = fonts - BRAND_FONTS - SYMBOL_FONTS
    if extra: warn.append("Fonts outside the brand: " + ", ".join(sorted(extra)))
    extra = colors - PALETTE - {"AUTO"}
    if extra: warn.append("Colors outside Signal Blue: " + ", ".join(sorted(extra)))
    if not any("media" in n for n in parts): warn.append("No logo or picture in the file")
    return sorted(set(bad), key=bad.index), sorted(set(warn), key=warn.index), tables

def main(a):
    if len(a) >= 3 and a[0] == "apply":
        apply(a[1], a[2], "--no-embed" not in a); a = ["check", a[2], "--allow-placeholders"]
    if len(a) >= 2 and a[0] == "check":
        bad, warn, n = check(a[1], "--allow-placeholders" in a)
        for b in bad: print("FAIL  " + b)
        for w in warn: print("note  " + w)
        print("%s  %s, %d table(s)" % ("FAIL" if bad else "PASS", os.path.basename(a[1]), n))
        return 1 if bad else 0
    print(__doc__); return 2

if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
