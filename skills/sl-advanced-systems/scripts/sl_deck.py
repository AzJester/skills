"""Build an S&L Advanced Systems PowerPoint from the brand kit's own layouts.

    from sl_deck import Deck
    d = Deck()
    d.cover("AI warnings for", "sensor failures", label="ILLUSTRATIVE CASE STUDY", image="assets/imagery/Tracking-dish.webp", alt="...")
    d.slide("Finding and timeline", {0: "Title", 1: "Subtitle", 2: "50 s", 3: "caption", ...}, notes="...")
    d.table("Title", "Subtitle", ["A", "B"], [["x", 1]], note="...", source="...")
    d.chart("Title", "Subtitle", ["Warning", "Response"], [10, 60], panels=[("Heading", "Body"), ("Heading", "Body")], source="...")
    d.save("Deck.pptx")

`python sl_deck.py` lists every layout with its placeholder numbers.
Unused placeholders are removed on save, so no "Click to add text" is left behind.
"""
import io, os, sys
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

SKILL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TPL = os.path.join(SKILL, "assets", "templates", "SL-Briefing.pptx")
C = lambda h: RGBColor.from_string(h)

def _image(path):
    if str(path).lower().endswith(".webp"):
        from PIL import Image
        b = io.BytesIO(); Image.open(path).convert("RGB").save(b, "JPEG", quality=92); b.seek(0); return b
    return path

class Deck:
    def __init__(self):
        self.p = Presentation(TPL)
        ids = self.p.slides._sldIdLst
        for s in list(ids): self.p.part.drop_rel(s.rId); ids.remove(s)
        self.layouts = {l.name: l for l in self.p.slide_layouts}
        # Two layouts number their label 0, which viewers confuse with other body text.
        for l in self.p.slide_layouts:
            for ph in l.placeholders:
                e = ph._element.ph
                if ph.placeholder_format.idx == 0 and e.get("type") == "body": e.set("idx", "60")

    def slide(self, layout, text, notes=None):
        s = self.p.slides.add_slide(self.layouts[layout])
        for ph in s.placeholders:
            v = text.get(ph.placeholder_format.idx % 60)
            if v is not None: ph.text_frame.text = str(v)
        if notes: s.notes_slide.notes_text_frame.text = notes
        return s

    def _ph(self, s, idx): return next(x for x in s.placeholders if x.placeholder_format.idx == idx)

    def cover(self, line1, highlight="", label="", author="Shane Turner, D.B.A.", image=None, alt="", notes=None):
        s = self.slide("Cover with image", {0: label, 2: author, 3: "CURIOSITY    DISCIPLINE    IMPACT"}, notes)
        p = self._ph(s, 1).text_frame.paragraphs[0]
        p.add_run().text = line1
        if highlight:
            p.add_line_break(); r = p.add_run(); r.text = highlight; r.font.color.rgb = C("174ED1")
        if image:
            pic = self._ph(s, 50).insert_picture(_image(image)); pic._element.nvPicPr.cNvPr.set("descr", alt)
        return s

    def table(self, title, subtitle, header, rows, widths=None, note="", source="", notes=None):
        s = self.slide("Scenario table", {0: title, 1: subtitle, 2: note, 3: source}, notes)
        ph = self._ph(s, 50); total = ph.width
        t = ph.insert_table(len(rows) + 1, len(header)).table
        widths = widths or [1] * len(header)
        for c, w in zip(t.columns, widths): c.width = int(total * w / sum(widths))
        for r in t.rows: r.height = Inches(min(.62, 3.1 / (len(rows) + 1)))
        for ri, vals in enumerate([header] + rows):
            for ci, v in enumerate(vals):
                c = t.cell(ri, ci); c.text = str(v); c.vertical_anchor = MSO_ANCHOR.MIDDLE
                c.fill.solid(); c.fill.fore_color.rgb = C("102541" if ri == 0 else "F7F9FD" if ri % 2 else "FFFFFF")
                p = c.text_frame.paragraphs[0]
                num = ci and all(str(x[ci]).strip()[:1] in "0123456789+-\u2212$<>" and str(x[ci]).strip() for x in rows)
                p.alignment = PP_ALIGN.RIGHT if num else PP_ALIGN.LEFT
                f = p.runs[0].font if p.runs else p.font
                f.size = Pt(14); f.name = "Inter"; f.bold = ri == 0 or ci == 0
                f.color.rgb = C("FFFFFF" if ri == 0 else "102541")
        return s

    def chart(self, title, subtitle, categories, values, panels=(), fmt='0', source="", alt="", notes=None):
        text = {0: title, 1: subtitle, 6: source}
        for i, (h, b) in enumerate(panels[:2]): text[2 + 2 * i], text[3 + 2 * i] = h, b
        s = self.slide("Chart with interpretation", text, notes)
        data = CategoryChartData(); data.categories = categories; data.add_series(title, values)
        gf = self._ph(s, 50).insert_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, data)
        gf._element.nvGraphicFramePr.cNvPr.set("descr", alt or "%s: %s" % (title, ", ".join("%s %s" % x for x in zip(categories, values))))
        ch = gf.chart; ch.has_legend = ch.has_title = False
        ch.font.size, ch.font.name = Pt(13), "Inter"; ch.font.color.rgb = C("102541")
        ch.value_axis.major_gridlines.format.line.color.rgb = C("CFDBEA"); ch.value_axis.format.line.fill.background()
        ch.value_axis.minimum_scale = min(0, min(values))
        pl = ch.plots[0]; pl.gap_width = 80; pl.has_data_labels = True
        dl = pl.data_labels; dl.number_format, dl.number_format_is_linked = fmt, False
        dl.position = XL_LABEL_POSITION.OUTSIDE_END; dl.font.bold, dl.font.size = True, Pt(16)
        for i in range(len(values)):
            f = pl.series[0].points[i].format.fill; f.solid(); f.fore_color.rgb = C(("174ED1", "075D66", "6F84A0")[i % 3] if len(values) <= 3 else "174ED1")
        return s

    def save(self, path):
        for s in self.p.slides:
            for ph in list(s.placeholders):
                if ph.has_text_frame and not ph.text_frame.text.strip(): ph._element.getparent().remove(ph._element)
                elif not ph.has_text_frame and ph.element.tag.endswith("}sp"): ph._element.getparent().remove(ph._element)
        cp = self.p.core_properties; cp.author = cp.last_modified_by = "Shane Turner, D.B.A."
        if len(self.p.slides): cp.title = " ".join((self.p.slides[0].shapes.title.text_frame.text if self.p.slides[0].shapes.title else "").split())
        self.p.save(path); return path

if __name__ == "__main__":
    for l in Presentation(TPL).slide_layouts:
        print(l.name)
        for x in l.placeholders: print("   %2d  %-18s %.1f x %.1f in" % (x.placeholder_format.idx, x.name, x.width / 914400, x.height / 914400))
