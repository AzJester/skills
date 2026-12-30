#!/usr/bin/env python3
"""Build a PowerPoint training deck from deck.json.

  python build_deck.py deck.json training.pptx
  python build_deck.py deck.json training.pptx --dark 14213D --accent 1F5FAE --font Calibri --logo logo.png

Every slide gets a real title, speaker notes and a line naming the policy clauses it teaches.
Each quiz question becomes two slides: the question, then the answer and the reason.

Layouts: title, points, dos, scenario, table, steps, quiz, close. The fields for each are in
references/training-guide.md.

Needs python-pptx (pip install python-pptx).
"""
import argparse
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # leave no __pycache__ beside the scripts
sys.path.insert(0, str(Path(__file__).resolve().parent))
from trace_check import load_deck  # noqa: E402

try:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.util import Emu, Inches, Pt
except ImportError:
    print("python-pptx is not installed. Run: pip install python-pptx\n"
          "Or build the slides from deck.json in your own slides tool. Keep the notes and the policy line on every slide.",
          file=sys.stderr)
    sys.exit(2)

W, H = 13.333, 7.5
LEFT, RIGHT = 0.7, 0.7
WIDE = W - LEFT - RIGHT


class Style:
    def __init__(self, dark, accent, font):
        self.dark, self.accent, self.font = rgb(dark), rgb(accent), font
        self.stop = rgb("A23E0C")
        self.panel, self.line = rgb("EEF2F8"), rgb("C9D3E1")
        self.text, self.quiet, self.white = rgb("1F2937"), rgb("56616F"), rgb("FFFFFF")
        self.soft = rgb("C7D3E6")


def rgb(value):
    value = value.strip().lstrip("#")
    if len(value) != 6:
        raise ValueError(f"{value} is not a color. Use six characters such as 1F5FAE")
    return RGBColor.from_string(value.upper())


def lines_needed(text, size, width):
    """Rough count of lines, on the generous side."""
    per_line = max(1, int(width * 72 / (size * 0.51)))
    total = 0
    for part in str(text).split("\n"):
        used, n = 0, 1
        for word in part.split():
            need = len(word) + (1 if used else 0)
            if used + need > per_line:
                n, used = n + 1, len(word)
            else:
                used += need
        total += n
    return total


def fit(texts, width, height, sizes, gap=0.0, leading=1.2):
    """Largest size at which every text fits in the height."""
    for size in sizes:
        tall = sum(lines_needed(t, size, width) * size * leading / 72 for t in texts) + gap * max(0, len(texts) - 1)
        if tall <= height:
            return size
    return sizes[-1]


def as_list(v):
    return [] if v is None else v if isinstance(v, list) else [v]


def write(frame, text, size, color, style, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    for i, part in enumerate(str(text).split("\n")):
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = part
        f = r.font
        f.size, f.bold, f.name = Pt(size), bold, style.font
        f.color.rgb = color


def box(slide, x, y, w, h, text, size, color, style, name, **kw):
    b = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    b.name = name
    write(b.text_frame, text, size, color, style, **kw)
    return b


def block(slide, x, y, w, h, fill, name, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.name = name
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    s.line.fill.background()
    look = s._element.find("{http://schemas.openxmlformats.org/presentationml/2006/main}style")
    if look is not None:
        s._element.remove(look)
    return s


def new_slide(prs, style, title, cites, notes, meta, on_dark=False, title_size=None):
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    t = slide.shapes.title
    t.left, t.top, t.width, t.height = Inches(LEFT), Inches(0.5), Inches(WIDE), Inches(1.15)
    size = title_size or fit([title], WIDE, 1.05, [32, 30, 28, 26, 24])
    write(t.text_frame, title, size, style.white if on_dark else style.dark, style, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    if on_dark:
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = style.dark
    quiet = style.soft if on_dark else style.quiet
    box(slide, LEFT, 6.93, 9.5, 0.3, "Policy " + ", ".join(cites) if cites else "", 11, quiet, style, "Policy clauses")
    n = len(prs.slides)
    box(slide, W - RIGHT - 1.2, 6.93, 1.2, 0.3, str(n), 11, quiet, style, "Slide number", align=PP_ALIGN.RIGHT)
    said = str(notes or "").strip()
    trace = f"Policy clauses: {', '.join(cites)} (version {meta.get('policy_version', '?')})"
    slide.notes_slide.notes_text_frame.text = f"{said}\n\n{trace}" if said else trace
    return slide


def split_point(p):
    if isinstance(p, dict):
        return str(p.get("lead", "")).strip(), str(p.get("text", "")).strip()
    return "", str(p).strip()


def draw_title(prs, s, meta, style, logo):
    slide = new_slide(prs, style, s["title"], cites(s), s.get("notes"), meta, on_dark=True, title_size=44)
    t = slide.shapes.title
    t.top, t.height, t.width = Inches(2.1), Inches(1.9), Inches(10.6)
    t.text_frame.vertical_anchor = MSO_ANCHOR.BOTTOM
    if s.get("subtitle"):
        box(slide, LEFT, 4.25, 10.2, 1.2, s["subtitle"], 22, style.soft, style, "Subtitle")
    if logo:
        pic = slide.shapes.add_picture(str(logo), Inches(LEFT), Inches(0.6), height=Inches(0.7))
        pic.name = "Logo"
        pic._element.nvPicPr.cNvPr.set("descr", f"{meta.get('company', 'Company')} logo")


def draw_points(prs, s, meta, style):
    slide = new_slide(prs, style, s["title"], cites(s), s.get("notes"), meta)
    pts = [split_point(p) for p in as_list(s.get("points"))]
    if not pts:
        return
    top, tall = 1.95, 4.7
    row = tall / max(len(pts), 3)
    if any(lead for lead, _ in pts):
        size = min(fit([t], 8.2, row - 0.2, [26, 24, 22, 20, 18, 16]) for _, t in pts)
        lead_size = min(size, min(fit([ld], 3.1, row - 0.2, [26, 24, 22, 20, 18, 16]) for ld, _ in pts))
        for i, (lead, text) in enumerate(pts):
            y = top + i * row
            box(slide, LEFT, y, 3.2, row - 0.1, lead, lead_size, style.accent, style, f"Lead {i + 1}", bold=True)
            box(slide, LEFT + 3.6, y, WIDE - 3.6, row - 0.1, text, size, style.text, style, f"Point {i + 1}")
    else:
        size = fit([t for _, t in pts], WIDE - 0.5, tall - 0.2, [26, 24, 22, 20, 18], gap=0.25)
        for i, (_, text) in enumerate(pts):
            y = top + i * row
            block(slide, LEFT, y + size / 72 * 0.38, 0.12, 0.12, style.accent, f"Marker {i + 1}")
            box(slide, LEFT + 0.4, y, WIDE - 0.4, row - 0.1, text, size, style.text, style, f"Point {i + 1}")


def draw_dos(prs, s, meta, style):
    slide = new_slide(prs, style, s["title"], cites(s), s.get("notes"), meta)
    half = (WIDE - 0.5) / 2
    do, dont = [split_point(p)[1] for p in as_list(s.get("do"))], [split_point(p)[1] for p in as_list(s.get("dont"))]
    rows = max(len(do), len(dont), 3)
    row = 3.95 / rows
    size = min(fit([t], half - 1.0, row - 0.12, [22, 20, 18, 16]) for t in (do + dont) or [""])
    for side, (label, items, color, mark) in enumerate((("Do", do, style.accent, MSO_SHAPE.OVAL),
                                                        ("Don't", dont, style.stop, MSO_SHAPE.MATH_MULTIPLY))):
        x = LEFT + side * (half + 0.5)
        head = block(slide, x, 1.85, half, 0.62, color, f"{label} heading")
        write(head.text_frame, label, 22, style.white, style, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        head.text_frame.margin_left = Inches(0.3)
        block(slide, x, 2.47, half, 4.2, style.panel, f"{label} panel")
        for i, text in enumerate(items):
            y = 2.68 + i * row
            if mark == MSO_SHAPE.OVAL:
                block(slide, x + 0.32, y + size / 72 * 0.32, 0.16, 0.16, color, f"{label} marker {i + 1}", mark)
            else:
                block(slide, x + 0.25, y + size / 72 * 0.12, 0.3, 0.3, color, f"{label} marker {i + 1}", mark)
            box(slide, x + 0.7, y, half - 1.0, row - 0.08, text, size, style.text, style, f"{label} {i + 1}")


def draw_scenario(prs, s, meta, style):
    slide = new_slide(prs, style, s["title"], cites(s), s.get("notes"), meta)
    block(slide, LEFT, 1.85, 5.1, 4.8, style.panel, "Situation panel")
    box(slide, LEFT + 0.35, 2.1, 4.4, 0.35, "What happened", 14, style.quiet, style, "Situation label", bold=True)
    sit = s.get("situation", "")
    size = fit([sit], 4.4, 3.7, [28, 26, 24, 22, 20, 18, 16])
    box(slide, LEFT + 0.35, 2.55, 4.4, 3.9, sit, size, style.text, style, "Situation")
    x, w = LEFT + 5.6, WIDE - 5.6
    ans = s.get("answer_text", "")
    a_size = fit([ans], w, 1.0, [30, 28, 26, 24])
    box(slide, x, 1.85, w, 1.05, ans, a_size, style.accent, style, "Answer", bold=True, anchor=MSO_ANCHOR.MIDDLE)
    pair = [(lab, s.get(key)) for lab, key in (("Why", "why"), ("Do this instead", "do_instead")) if s.get(key)]
    if pair:
        size = min(fit([t], w, 1.35, [22, 20, 18, 16]) for _, t in pair)
        y = 3.1
        for label, text in pair:
            box(slide, x, y, w, 0.35, label, 14, style.quiet, style, f"{label} label", bold=True)
            box(slide, x, y + 0.36, w, 1.4, text, size, style.text, style, label)
            y += 1.83


def draw_table(prs, s, meta, style):
    slide = new_slide(prs, style, s["title"], cites(s), s.get("notes"), meta)
    cols, rows = as_list(s.get("columns")), [as_list(r) for r in as_list(s.get("rows"))]
    if not cols or not rows:
        return
    share = s.get("widths") if len(as_list(s.get("widths"))) == len(cols) else [1] * len(cols)
    widths = [WIDE * v / sum(share) for v in share]
    size, heights = 18, []
    for size in (18, 17, 16, 15, 14):
        heights = [max(lines_needed(c, size, widths[i] - 0.3) for i, c in enumerate((r + [""] * len(cols))[:len(cols)]))
                   * size * 1.22 / 72 + 0.28 for r in rows]
        if sum(heights) + 0.55 <= 4.8:
            break
    shape = slide.shapes.add_table(len(rows) + 1, len(cols), Inches(LEFT), Inches(1.85), Inches(WIDE), Inches(0.55 + sum(heights)))
    shape.name = "Table"
    table = shape.table
    table.first_row = True
    for i, w in enumerate(widths):
        table.columns[i].width = Emu(int(Inches(w)))
    table.rows[0].height = Inches(0.55)
    for r, h in enumerate(heights, 1):
        table.rows[r].height = Inches(h)
    for r, row in enumerate([cols] + rows):
        for c in range(len(cols)):
            cell = table.cell(r, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = style.dark if r == 0 else style.panel if r % 2 == 0 else style.white
            value = str(row[c]) if c < len(row) else ""
            write(cell.text_frame, value, size, style.white if r == 0 else style.text, style, bold=(r == 0 or c == 0))
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Inches(0.15)
            cell.margin_top = cell.margin_bottom = Inches(0.06)


def draw_steps(prs, s, meta, style):
    slide = new_slide(prs, style, s["title"], cites(s), s.get("notes"), meta)
    steps = [split_point(p) for p in as_list(s.get("steps"))][:5]
    if not steps:
        return
    gap = 0.35
    w = (WIDE - gap * (len(steps) - 1)) / len(steps)
    size = min(fit([t], w - 0.1, 2.5, [22, 20, 18, 16]) for _, t in steps)
    lead_size = min(fit([ld or " "], w - 0.1, 0.95, [24, 22, 20, 18]) for ld, _ in steps)
    tallest = max(lines_needed(ld, lead_size, w - 0.1) if ld else 0 for ld, _ in steps)
    for i, (lead, text) in enumerate(steps):
        x = LEFT + i * (w + gap)
        dot = block(slide, x, 2.0, 0.75, 0.75, style.accent, f"Step {i + 1} number", MSO_SHAPE.OVAL)
        write(dot.text_frame, str(i + 1), 24, style.white, style, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        y = 3.0
        if lead:
            box(slide, x, y, w - 0.1, 0.95, lead, lead_size, style.dark, style, f"Step {i + 1} lead", bold=True)
        if tallest:  # every column starts its text on the same line
            y += tallest * lead_size * 1.2 / 72 + 0.12
        box(slide, x, y, w - 0.1, 6.7 - y, text, size, style.text, style, f"Step {i + 1}")


def draw_quiz(prs, s, meta, style, number, total):
    for reveal in (False, True):
        said = s.get("notes") if not reveal else f"The answer is {'ABCD'[s['answer'] - 1]}. {s.get('why', '')} " \
                                                 "Ask who picked something else and what made them pick it. " \
                                                 "Their reason usually tells you what the policy did not make clear."
        slide = new_slide(prs, style, s["question"], cites(s), said, meta,
                          title_size=fit([s["question"]], WIDE, 1.05, [28, 26, 24, 22, 20]))
        label = f"Question {number} of {total}" + (": the answer" if reveal else "")
        box(slide, LEFT, 0.32, 6, 0.3, label, 13, style.accent, style, "Question number", bold=True)
        opts = [str(o) for o in as_list(s.get("options"))]
        row = min(1.05, (3.55 if reveal else 4.6) / max(1, len(opts)))
        size = min(fit([o], WIDE - 1.4, row - 0.2, [22, 20, 18, 16]) for o in opts)
        for i, o in enumerate(opts):
            y = 1.95 + i * row
            right = reveal and i + 1 == s["answer"]
            panel = block(slide, LEFT, y, WIDE, row - 0.14, style.accent if right else style.panel, f"Choice {'ABCD'[i]} panel")
            panel.name = f"Choice {'ABCD'[i]} panel"
            color = style.white if right else style.quiet if reveal else style.text
            box(slide, LEFT + 0.3, y, 0.6, row - 0.14, "ABCD"[i], 22, color, style, f"Choice {'ABCD'[i]} letter",
                bold=True, anchor=MSO_ANCHOR.MIDDLE)
            box(slide, LEFT + 1.0, y, WIDE - 1.3, row - 0.14, o, size, color, style, f"Choice {'ABCD'[i]}",
                bold=right, anchor=MSO_ANCHOR.MIDDLE)
        if reveal:
            y = 1.95 + len(opts) * row + 0.1
            why = s.get("why", "")
            box(slide, LEFT, y, WIDE, 6.75 - y, why, fit([why], WIDE, 6.7 - y, [22, 20, 18, 16]), style.text, style, "Why")


def cites(s):
    return [str(c).strip() for c in as_list(s.get("policy")) if str(c).strip()]


def build(deck, out, style, logo=None):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    meta = deck.get("meta") or {}
    draw = {"points": draw_points, "close": draw_points, "dos": draw_dos, "scenario": draw_scenario,
            "table": draw_table, "steps": draw_steps}
    total = sum(1 for s in deck["slides"] if s.get("layout") == "quiz")
    q = 0
    for i, s in enumerate(deck["slides"], 1):
        kind = s.get("layout", "points")
        where = s.get("id") or f"number {i}"
        try:
            if kind == "title":
                draw_title(prs, s, meta, style, logo)
            elif kind == "quiz":
                q += 1
                if not 1 <= int(s["answer"]) <= len(as_list(s.get("options"))) <= 4:
                    raise ValueError("answer must be the number of the right choice, and there can be four choices at most")
                draw_quiz(prs, s, meta, style, q, total)
            elif kind in draw:
                draw[kind](prs, s, meta, style)
            else:
                raise ValueError(f"unknown layout {kind}")
        except KeyError as e:
            raise ValueError(f"slide {where} is missing {e}") from e
        except (TypeError, ValueError) as e:
            raise ValueError(f"slide {where}: {e}") from e
    core = prs.core_properties
    core.title = str(meta.get("title", "AI training"))
    core.author = core.last_modified_by = str(meta.get("company", ""))
    core.subject = f"Built from policy version {meta.get('policy_version', '?')}"
    core.keywords = core.comments = core.category = ""
    prs.save(str(out))
    return len(prs.slides)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build a training deck from deck.json.")
    ap.add_argument("deck")
    ap.add_argument("out")
    ap.add_argument("--dark", default="14213D", help="main dark color")
    ap.add_argument("--accent", default="1F5FAE", help="accent color")
    ap.add_argument("--font", default="Calibri")
    ap.add_argument("--logo", help="picture for the first slide")
    a = ap.parse_args(argv)
    try:
        deck = load_deck(a.deck)
        style = Style(a.dark, a.accent, a.font)
        n = build(deck, a.out, style, a.logo)
    except (OSError, ValueError) as e:
        print(f"Could not build: {e}", file=sys.stderr)
        return 2
    print(f"Wrote {a.out} with {n} slides")
    return 0


if __name__ == "__main__":
    sys.exit(main())
