"""Build S&L Advanced Systems Word documents that already follow Shane's rules.

    import sys; sys.path.insert(0, "<skill>/scripts")
    from sl_word import Report, Letter

    r = Report("How much warning is enough?", doc_type="Technical brief",
               label="Test plan / Sensors", intro="One or two sentences with the answer.",
               date="23 December 2026")
    r.h2("Start with the crew")
    r.body("Normal text. **Bold** and *italic* work, and so do [links](https://example.com).")
    r.bullets(["First point", "Second point"]);  r.numbers(["Step one", "Step two"])
    r.table(["Scenario", "Warning (s)", "Margin (s)"], [["Late", 10, "\u221250"]],
            widths=[3, 1, 1], caption="Table 1. Time margin by scenario", source="Fictional data.")
    r.callout("**Decision.** Approve a rehearsal before the live test.")
    r.figure("plot.png", alt="What the picture shows", caption="Figure 1. ...", source="...")
    r.save("Brief.docx")      # saves, then runs the rule check and prints the result

Rules built in: 0.5 in margins, justified body, 10 pt left-aligned tables, brand
fonts embedded, no em dashes.
"""
import copy, os, re, sys
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from docx.shared import Emu, Inches, Pt, RGBColor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import word_rules

SKILL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TPL = os.path.join(SKILL, "assets", "templates")
FULL = 10800                       # 7.5 in text width in twentieths of a point
AUTHOR = "Shane Turner, D.B.A."
INK, STEEL, COBALT = "102541", "415873", "174ED1"
NUM = re.compile(r"^[\s$\u2212+\-~<>\u2264\u2265]*\d[\d,.]*\s*(%|s|ms|h|hr|min|d|days?|k|K|M|B|\u00d7|x|pt|ft|m|km|kg|lb|GHz|MHz|dB|dBm|W|kW|V)?\s*$")
INLINE = re.compile(r"(\*\*.+?\*\*|\*[^*\s][^*]*\*|\[[^\]]+\]\(https?://[^)\s]+\))")

def _hex(run, color): run.font.color.rgb = RGBColor.from_string(color)

class _Doc:
    def __init__(self, base):
        self.d = Document(os.path.join(TPL, base))

    # text ---------------------------------------------------------------
    def _runs(self, p, text, bold=None, color=None, size=None):
        for bit in INLINE.split(str(text)):
            if not bit: continue
            link = re.fullmatch(r"\[([^\]]+)\]\((\S+)\)", bit)
            if link:
                h = OxmlElement("w:hyperlink")
                h.set(qn("r:id"), p.part.relate_to(link[2], RT.HYPERLINK, is_external=True))
                r = p.add_run(link[1]); r.underline = True; _hex(r, COBALT)
                h.append(r._r); p._p.append(h)
            else:
                b, i = bit.startswith("**"), bit.startswith("*") and not bit.startswith("**")
                r = p.add_run(bit[2:-2] if b else bit[1:-1] if i else bit)
                if b or bold: r.bold = True
                if i: r.italic = True
                if color: _hex(r, color)
            if size: r.font.size = Pt(size)
        return p

    def para(self, text="", style=None, **kw):
        return self._runs(self.d.add_paragraph(style=style), text, **kw)

    def _just(self, p): p.alignment = AL.JUSTIFY; return p
    def body(self, text): return self._just(self.para(text))
    def intro(self, text): return self._just(self.para(text, "SL Intro"))
    def quote(self, text): p = self.para(text, "Quote"); p.alignment = AL.LEFT; return p
    def callout(self, text): return self._just(self.para(text, "SL Callout"))
    def small(self, text): return self.para(text, "SL Small")
    def label(self, text): return self.para(re.sub(r"\s*/\s*", "    /    ", text).upper(), "SL Label")
    def h1(self, text, new_page=False):
        p = self.para(text, "Heading 1"); p.paragraph_format.page_break_before = new_page
        if not new_page and len(self.d.paragraphs) > 4: p.paragraph_format.space_before = Pt(18)
        return p
    def h2(self, text): return self.para(text, "Heading 2")
    def h3(self, text): return self.para(text, "Heading 3")
    def h4(self, text): return self.para(text, "Heading 4")

    def bullets(self, items):
        for t in items: self._just(self.para(t, "List Bullet"))
    def numbers(self, items):
        """Each call starts again at 1."""
        nums = self.d.part.numbering_part.element
        style = self.d.styles["List Number"].element.pPr.numPr.numId.val
        abstract = next(n for n in nums.num_lst if n.numId == style).abstractNumId.val
        num = nums.add_num(abstract); num.add_lvlOverride(0).add_startOverride(1)
        for t in items:
            p = self._just(self.para(t, "List Number"))
            pr = p._p.get_or_add_pPr().get_or_add_numPr()
            pr.get_or_add_ilvl().val = 0; pr.get_or_add_numId().val = num.numId

    # tables -------------------------------------------------------------
    def table(self, header, rows, widths=None, caption=None, source=None, size=10,
              numeric=None, first_bold=True, alt=None):
        """widths are proportions. Columns of numbers go right, all else left."""
        if size > 10: raise ValueError("Table text is limited to 10 pt")
        n = len(header)
        for r in rows:
            if len(r) != n: raise ValueError("Row %r has %d cells, header has %d" % (r, len(r), n))
        widths = widths or [1] * n
        tw = [round(FULL * w / sum(widths)) for w in widths]; tw[-1] += FULL - sum(tw)
        if numeric is None:
            numeric = [c for c in range(1, n) if rows and all(NUM.match(str(r[c])) or str(r[c]).strip() in ("", "n/a") for r in rows)]
        if caption: self.para(caption, "Caption")
        t = self.d.add_table(rows=0, cols=n); t.style = "SL Grid"; t.autofit = False
        pr = t._tbl.tblPr
        w = pr.find(qn("w:tblW"))
        if w is None: w = OxmlElement("w:tblW"); pr.append(w)
        w.set(qn("w:type"), "dxa"); w.set(qn("w:w"), str(FULL))
        j = OxmlElement("w:jc"); j.set(qn("w:val"), "center"); pr.append(j)   # table spans the text area
        cap = OxmlElement("w:tblCaption"); cap.set(qn("w:val"), alt or caption or "Table"); pr.append(cap)
        for g, x in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), tw): g.set(qn("w:w"), str(x))
        for ri, vals in enumerate([header] + list(rows)):
            row = t.add_row(); trp = row._tr.get_or_add_trPr(); trp.append(OxmlElement("w:cantSplit"))
            if ri == 0: trp.append(OxmlElement("w:tblHeader"))
            for c, v in enumerate(vals):
                cell = row.cells[c]; tcp = cell._tc.get_or_add_tcPr()
                tcw = tcp.find(qn("w:tcW"))
                if tcw is None: tcw = OxmlElement("w:tcW"); tcp.append(tcw)
                tcw.set(qn("w:type"), "dxa"); tcw.set(qn("w:w"), str(tw[c]))
                fill = INK if ri == 0 else ("F7F9FD" if ri % 2 else "FFFFFF")
                tcp.append(parse_xml('<w:shd %s w:val="clear" w:color="auto" w:fill="%s"/>' % (nsdecls("w"), fill)))
                va = OxmlElement("w:vAlign"); va.set(qn("w:val"), "center" if ri == 0 else "top"); tcp.append(va)
                for li, line in enumerate(str(v).split("\n")):
                    p = cell.paragraphs[0] if li == 0 else cell.add_paragraph()
                    p.style = "SL Table"
                    p.alignment = AL.RIGHT if c in numeric else AL.LEFT
                    if ri == 0 or ri < min(3, len(rows)): p.paragraph_format.keep_with_next = True
                    self._runs(p, line, bold=ri == 0 or (c == 0 and first_bold),
                               color="FFFFFF" if ri == 0 else None, size=size)
        s = self.small(source) if source else self.para("", "SL Small")
        s.paragraph_format.space_before = Pt(4); s.paragraph_format.space_after = Pt(10 if source else 0)
        return t

    # pictures -----------------------------------------------------------
    def figure(self, path, alt, caption=None, source=None, width=7.5, max_height=8.0):
        p = self.d.add_paragraph(style="SL Figure")
        if str(path).lower().endswith(".webp"):      # Word cannot take WebP
            import io
            from PIL import Image
            buf = io.BytesIO(); Image.open(path).convert("RGB").save(buf, "JPEG", quality=92); buf.seek(0); path = buf
        pic = p.add_run().add_picture(path, width=Inches(min(width, 7.5)))
        for side in ("distT", "distB", "distL", "distR"): pic._inline.set(side, "0")
        if pic.height > Inches(max_height):
            k = Inches(max_height) / pic.height
            pic.width, pic.height = Emu(int(pic.width * k)), Emu(int(pic.height * k))
        pic._inline.docPr.set("descr", alt)
        p.paragraph_format.keep_with_next = bool(caption or source)
        if caption:
            c = self.para(caption, "Caption"); c.paragraph_format.space_before = Pt(0)
            c.paragraph_format.keep_with_next = bool(source)
        if source: self.small(source)
        return pic

    def mantra(self): return self.para("CURIOSITY    DISCIPLINE    IMPACT", "SL Mantra")

    def _set(self, part, old, new):
        for p in part.paragraphs:
            for t in p._p.iter(qn("w:t")):
                if t.text == old: t.text = new

    def save(self, path, title=None, allow_placeholders=False):
        cp = self.d.core_properties
        cp.title, cp.author, cp.last_modified_by = title or getattr(self, "title", ""), AUTHOR, AUTHOR
        cp.subject = cp.keywords = cp.comments = cp.category = ""
        self.d.save(path)
        word_rules.apply(path, path)
        args = ["check", path] + (["--allow-placeholders"] if allow_placeholders else [])
        if word_rules.main(args): raise SystemExit("Fix the FAIL lines above, then save again.")
        return path

class Report(_Doc):
    """Report, brief, white paper, plan or memo. Pass cover=<picture> for a cover page."""
    def __init__(self, title, doc_type="Report", label=None, intro=None, author=AUTHOR,
                 date=None, cover=None, cover_alt="", cover_note=None, subtitle=None,
                 highlight=None, footer=None, mantra=False):
        super().__init__("SL-Base.docx")
        self.title = title
        sec = self.d.sections[0]
        self._set(sec.header, "TECHNICAL BRIEF", doc_type.upper())
        self._set(sec.footer, "ILLUSTRATIVE DATA", footer or title)
        if label: self.label(label)
        p = self.d.add_paragraph(style="Title" if cover else "Heading 1")
        if highlight and highlight in title:
            a, b = title.split(highlight, 1)
            if a: p.add_run(a)
            _hex(p.add_run(highlight), COBALT)
            if b: p.add_run(b)
        else: p.add_run(title)
        if subtitle: self.para(subtitle, "Subtitle")
        if cover: self.figure(cover, cover_alt, max_height=5.4)
        by = self.para(author, "SL Name")
        by.paragraph_format.tab_stops.add_tab_stop(Emu(FULL * 635), alignment=2)
        if date:
            r = by.add_run("\t" + date); r.bold = False; r.font.name = "Inter"; r.font.size = Pt(10); _hex(r, STEEL)
        if cover_note: self.small(cover_note)
        if mantra: self.mantra()
        if not cover: by.paragraph_format.space_after = Pt(12)
        if intro:
            i = self.intro(intro)
            if cover: i.paragraph_format.page_break_before = True

class Letter(_Doc):
    """Letterhead. recipient is a list of address lines."""
    def __init__(self, recipient, subject, date, salutation=None):
        super().__init__("SL-Letterhead-Base.docx")
        self.title = subject
        body = self.d.element.body
        for c in list(body):
            if c.tag != qn("w:sectPr"): body.remove(c)
        p = self.para(date); p.paragraph_format.space_after = Pt(20)
        for line in recipient: self.para(line, "SL Address")
        self.para(subject, "SL Subject")
        self.body(salutation or "Dear %s," % recipient[0])
    def close(self, closing="Sincerely,", name=AUTHOR, org="S&L Advanced Systems"):
        p = self.para(closing); p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(42); p.paragraph_format.keep_with_next = True
        self.para(name, "SL Name"); self.para(org, "SL Address")
