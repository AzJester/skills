#!/usr/bin/env python3
"""
build_2x2.py - Generic 2x2 matrix (quadrant chart) generator.

Reads a JSON spec describing two configurable axes, four quadrants, and a
list of items, then produces:
  1. <slug>_2x2_matrix.html - self-contained interactive SVG scatter plot
     with hover tooltips, tinted quadrants, and items grouped by quadrant.
  2. <slug>_2x2_matrix.png  - matplotlib scatter mirroring the HTML plot
     (skipped gracefully if matplotlib is not installed).
  3. <slug>_2x2_matrix.xlsx - Read Me, Items table (with a computed,
     color-coded Quadrant column), and Quadrants sheet, plus the PNG
     embedded on a Chart sheet when available.
  4. <slug>_2x2_matrix.docx - items grouped by quadrant with recommended
     actions, plus the embedded PNG when available.

Usage:
    python3 build_2x2.py spec.json --outdir ./out

See references/frameworks.md for the JSON schema, the quadrant-assignment
rule, and a table of common 2x2 frameworks (Impact vs Effort, Eisenhower,
BCG Growth-Share, and more).
"""

import argparse
import datetime
import html
import json
import os
import re
import textwrap

NAVY = "1F3864"
NAVY_HEX = "#1F3864"

QUADRANT_KEYS = ["tl", "tr", "bl", "br"]
QUADRANT_TITLES = {
    "tl": "Top Left",
    "tr": "Top Right",
    "bl": "Bottom Left",
    "br": "Bottom Right",
}
# Pastel tint per quadrant position, used consistently across the HTML,
# the PNG, and the Excel "Quadrant" column, regardless of what a given
# spec names that quadrant.
QUADRANT_TINT = {
    "tl": "E2EFDA",
    "tr": "DDEBF7",
    "bl": "FFF2CC",
    "br": "FCE2E2",
}

DEFAULT_QUADRANTS = {
    "tl": {"label": "Quick Wins", "action": "Do these first. High value for the effort required."},
    "tr": {"label": "Major Projects", "action": "Plan and resource carefully. High value, but high effort."},
    "bl": {"label": "Fill-ins", "action": "Pick these up when there is spare capacity."},
    "br": {"label": "Thankless Tasks", "action": "Avoid or deprioritize. Low value for the effort required."},
}


# ----------------------------------------------------------------------------
# Spec loading and defaults
# ----------------------------------------------------------------------------
def slugify(text):
    text = (text or "").strip().lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    text = re.sub(r"_+", "_", text).strip("_")
    return text or "matrix"


def load_spec(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def apply_axis_defaults(axis, default_label, default_low, default_high):
    axis = dict(axis or {})
    axis.setdefault("label", default_label)
    axis.setdefault("low_label", default_low)
    axis.setdefault("high_label", default_high)
    axis.setdefault("min", 0)
    axis.setdefault("max", 10)
    axis["min"] = float(axis["min"])
    axis["max"] = float(axis["max"])
    axis.setdefault("mid", (axis["min"] + axis["max"]) / 2.0)
    axis["mid"] = float(axis["mid"])
    return axis


def apply_defaults(spec):
    spec = dict(spec or {})

    meta = dict(spec.get("meta") or {})
    meta.setdefault("title", "2x2 Matrix")
    meta.setdefault("author", "")
    meta.setdefault("date", datetime.date.today().isoformat())
    spec["meta"] = meta

    spec["x_axis"] = apply_axis_defaults(spec.get("x_axis"), "Effort", "Low Effort", "High Effort")
    spec["y_axis"] = apply_axis_defaults(spec.get("y_axis"), "Impact", "Low Impact", "High Impact")

    quadrants_in = spec.get("quadrants")
    quadrants = {}
    for key in QUADRANT_KEYS:
        fallback = DEFAULT_QUADRANTS[key]
        q = dict((quadrants_in or {}).get(key) or {})
        q.setdefault("label", fallback["label"])
        q.setdefault("action", fallback["action"])
        quadrants[key] = q
    spec["quadrants"] = quadrants

    items = []
    for raw in spec.get("items") or []:
        if "name" not in raw or "x" not in raw or "y" not in raw:
            print(f"Warning: skipping item missing name/x/y: {raw}")
            continue
        size = raw.get("size")
        item = {
            "name": str(raw["name"]),
            "x": float(raw["x"]),
            "y": float(raw["y"]),
            "size": float(size) if isinstance(size, (int, float)) else None,
        }
        items.append(item)
    spec["items"] = items

    return spec


# ----------------------------------------------------------------------------
# Quadrant computation
# ----------------------------------------------------------------------------
def quadrant_key_for(x, y, x_mid, y_mid):
    right = x >= x_mid
    top = y >= y_mid
    if top and right:
        return "tr"
    if top and not right:
        return "tl"
    if not top and right:
        return "br"
    return "bl"


def compute_items(spec):
    x_mid = spec["x_axis"]["mid"]
    y_mid = spec["y_axis"]["mid"]
    for item in spec["items"]:
        key = quadrant_key_for(item["x"], item["y"], x_mid, y_mid)
        item["quadrant_key"] = key
        item["quadrant_label"] = spec["quadrants"][key]["label"]
    return spec["items"]


def group_by_quadrant(items):
    groups = {k: [] for k in QUADRANT_KEYS}
    for item in items:
        groups[item["quadrant_key"]].append(item)
    return groups


def scaled_radius(item, items, min_r=10.0, max_r=34.0, default_r=16.0):
    sizes = [i["size"] for i in items if isinstance(i.get("size"), (int, float))]
    if not sizes or item.get("size") is None:
        return default_r
    smin, smax = min(sizes), max(sizes)
    if smax == smin:
        return (min_r + max_r) / 2.0
    frac = (item["size"] - smin) / (smax - smin)
    return min_r + frac * (max_r - min_r)


# ----------------------------------------------------------------------------
# HTML (interactive) output
# ----------------------------------------------------------------------------
def build_html(spec, items, out_path):
    meta = spec["meta"]
    xa, ya = spec["x_axis"], spec["y_axis"]
    quadrants = spec["quadrants"]
    groups = group_by_quadrant(items)

    def esc(s):
        return html.escape(str(s), quote=True)

    # Canvas geometry: a square plot area with margins for axis labels.
    plot_size = 520
    margin_left, margin_right = 100, 40
    margin_top, margin_bottom = 40, 80
    title_h = 60
    svg_w = margin_left + plot_size + margin_right
    svg_h = title_h + margin_top + plot_size + margin_bottom

    plot_left = margin_left
    plot_right = plot_left + plot_size
    plot_top = title_h + margin_top
    plot_bottom = plot_top + plot_size

    def sx(x):
        span = xa["max"] - xa["min"]
        frac = 0.5 if span == 0 else (x - xa["min"]) / span
        frac = min(1.0, max(0.0, frac))
        return plot_left + frac * plot_size

    def sy(y):
        span = ya["max"] - ya["min"]
        frac = 0.5 if span == 0 else (y - ya["min"]) / span
        frac = min(1.0, max(0.0, frac))
        return plot_bottom - frac * plot_size

    mid_px = sx(xa["mid"])
    mid_py = sy(ya["mid"])

    rect_bounds = {
        "tl": (plot_left, plot_top, mid_px - plot_left, mid_py - plot_top),
        "tr": (mid_px, plot_top, plot_right - mid_px, mid_py - plot_top),
        "bl": (plot_left, mid_py, mid_px - plot_left, plot_bottom - mid_py),
        "br": (mid_px, mid_py, plot_right - mid_px, plot_bottom - mid_py),
    }

    quad_rects = []
    quad_boxes = []
    for key in QUADRANT_KEYS:
        rx, ry, rw, rh = rect_bounds[key]
        quad_rects.append(
            f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{rw:.1f}" height="{rh:.1f}" '
            f'fill="#{QUADRANT_TINT[key]}" fill-opacity="0.55" />'
        )
        q = quadrants[key]
        pad = 10
        box_w = max(rw - 2 * pad, 10)
        box_h = max(rh - 2 * pad, 10)
        quad_boxes.append(
            f'<foreignObject x="{rx + pad:.1f}" y="{ry + pad:.1f}" width="{box_w:.1f}" height="{box_h:.1f}">'
            f'<div xmlns="http://www.w3.org/1999/xhtml" class="quad-box">'
            f'<div class="quad-label">{esc(q["label"])}</div>'
            f'<div class="quad-action">{esc(q.get("action", ""))}</div>'
            f'</div></foreignObject>'
        )

    crosshair = (
        f'<line x1="{mid_px:.1f}" y1="{plot_top}" x2="{mid_px:.1f}" y2="{plot_bottom}" class="crosshair" />'
        f'<line x1="{plot_left}" y1="{mid_py:.1f}" x2="{plot_right}" y2="{mid_py:.1f}" class="crosshair" />'
    )
    border = f'<rect x="{plot_left}" y="{plot_top}" width="{plot_size}" height="{plot_size}" class="plot-border" />'

    axis_labels = (
        f'<text x="{(plot_left + plot_right) / 2:.1f}" y="{plot_bottom + 50}" class="axis-label" '
        f'text-anchor="middle">{esc(xa["label"])}</text>'
        f'<text x="{plot_left}" y="{plot_bottom + 22}" class="anchor-label" text-anchor="start">{esc(xa["low_label"])}</text>'
        f'<text x="{plot_right}" y="{plot_bottom + 22}" class="anchor-label" text-anchor="end">{esc(xa["high_label"])}</text>'
        f'<text x="{margin_left - 70}" y="{(plot_top + plot_bottom) / 2:.1f}" class="axis-label" text-anchor="middle" '
        f'transform="rotate(-90 {margin_left - 70} {(plot_top + plot_bottom) / 2:.1f})">{esc(ya["label"])}</text>'
        f'<text x="{plot_left - 14}" y="{plot_bottom:.1f}" class="anchor-label" text-anchor="end">{esc(ya["low_label"])}</text>'
        f'<text x="{plot_left - 14}" y="{plot_top + 10:.1f}" class="anchor-label" text-anchor="end">{esc(ya["high_label"])}</text>'
    )

    title_svg = f'<text x="{svg_w / 2:.1f}" y="34" class="chart-title" text-anchor="middle">{esc(meta["title"])}</text>'

    bubbles = []
    for item in items:
        cx, cy = sx(item["x"]), sy(item["y"])
        r = scaled_radius(item, items)
        name = esc(item["name"])
        qlabel = esc(item["quadrant_label"])
        bubbles.append(
            f'<g class="item-bubble" data-name="{name}" data-x="{item["x"]:g}" data-y="{item["y"]:g}" '
            f'data-quadrant="{qlabel}">'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" class="bubble" />'
            f'<text x="{cx:.1f}" y="{cy - r - 6:.1f}" class="bubble-label" text-anchor="middle">{name}</text>'
            f'</g>'
        )

    svg = (
        f'<svg viewBox="0 0 {svg_w} {svg_h}" xmlns="http://www.w3.org/2000/svg" '
        f'font-family="Arial, Helvetica, sans-serif">'
        f'{title_svg}'
        f'{"".join(quad_rects)}'
        f'{crosshair}'
        f'{border}'
        f'{"".join(quad_boxes)}'
        f'{axis_labels}'
        f'{"".join(bubbles)}'
        f'</svg>'
    )

    group_sections = []
    for key in QUADRANT_KEYS:
        q = quadrants[key]
        its = groups[key]
        rows = []
        for it in its:
            line = f'{esc(it["name"])} (x={it["x"]:g}, y={it["y"]:g}'
            if isinstance(it.get("size"), (int, float)):
                line += f', size={it["size"]:g}'
            line += ')'
            rows.append(f'<li>{line}</li>')
        if not rows:
            rows = ['<li class="empty">No items in this quadrant.</li>']
        group_sections.append(
            f'<div class="quad-group" style="border-left-color:#{QUADRANT_TINT[key]};">'
            f'<h3>{esc(q["label"])}</h3>'
            f'<p class="action">{esc(q.get("action", ""))}</p>'
            f'<ul>{"".join(rows)}</ul>'
            f'</div>'
        )

    author = meta.get("author") or ""
    date = meta.get("date") or ""
    meta_line = " | ".join([p for p in [author, date] if p])

    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{esc(meta["title"])}</title>
<style>
  body {{ font-family: Arial, Helvetica, sans-serif; margin: 24px; color: #222222; background: #fafafa; }}
  h1 {{ color: {NAVY_HEX}; margin-bottom: 4px; }}
  .meta {{ color: #666666; font-size: 13px; margin-bottom: 20px; }}
  .chart-wrap {{ background: #ffffff; border: 1px solid #dddddd; border-radius: 8px; padding: 10px; max-width: 760px; }}
  .chart-title {{ fill: {NAVY_HEX}; font-weight: 700; font-size: 20px; }}
  .axis-label {{ fill: {NAVY_HEX}; font-weight: 600; font-size: 13px; }}
  .anchor-label {{ fill: #555555; font-size: 11px; }}
  .plot-border {{ fill: none; stroke: {NAVY_HEX}; stroke-width: 1.5; }}
  .crosshair {{ stroke: #9aa4b2; stroke-width: 1.5; stroke-dasharray: 5,4; }}
  .bubble {{ fill: {NAVY_HEX}; fill-opacity: 0.78; stroke: #ffffff; stroke-width: 1.5; cursor: pointer; }}
  .bubble:hover {{ fill-opacity: 1; }}
  .bubble-label {{ fill: #222222; font-size: 10px; }}
  .quad-box {{ font-family: Arial, Helvetica, sans-serif; height: 100%; overflow: hidden; }}
  .quad-label {{ font-weight: 700; color: {NAVY_HEX}; font-size: 13px; }}
  .quad-action {{ color: #444444; font-size: 11px; margin-top: 2px; }}
  #tooltip {{ position: fixed; display: none; background: #ffffff; border: 1px solid {NAVY_HEX}; border-radius: 4px;
    padding: 8px 10px; font-size: 12px; line-height: 1.5; box-shadow: 0 2px 8px rgba(0,0,0,0.18);
    pointer-events: none; z-index: 10; max-width: 220px; }}
  .groups {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; max-width: 760px; margin-top: 24px; }}
  .quad-group {{ background: #ffffff; border: 1px solid #dddddd; border-left: 6px solid #cccccc; border-radius: 6px;
    padding: 12px 14px; }}
  .quad-group h3 {{ color: {NAVY_HEX}; margin: 0 0 4px 0; font-size: 15px; }}
  .quad-group .action {{ color: #555555; font-size: 12px; margin: 0 0 8px 0; }}
  .quad-group ul {{ margin: 0; padding-left: 18px; font-size: 13px; }}
  .quad-group .empty {{ color: #999999; list-style: none; margin-left: -18px; }}
  @media (max-width: 700px) {{ .groups {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
  <h1>{esc(meta["title"])}</h1>
  <div class="meta">{esc(meta_line)}</div>
  <div class="chart-wrap">
    {svg}
  </div>
  <div class="groups">
    {"".join(group_sections)}
  </div>
  <div id="tooltip"></div>
  <script>
  document.addEventListener('DOMContentLoaded', function () {{
    var tooltip = document.getElementById('tooltip');
    document.querySelectorAll('.item-bubble').forEach(function (g) {{
      g.addEventListener('mouseenter', function () {{
        tooltip.innerHTML = '';
        var strong = document.createElement('strong');
        strong.textContent = g.getAttribute('data-name');
        tooltip.appendChild(strong);
        [['X', 'data-x'], ['Y', 'data-y'], ['Quadrant', 'data-quadrant']].forEach(function (pair) {{
          tooltip.appendChild(document.createElement('br'));
          tooltip.appendChild(document.createTextNode(pair[0] + ': ' + g.getAttribute(pair[1])));
        }});
        tooltip.style.display = 'block';
      }});
      g.addEventListener('mousemove', function (e) {{
        tooltip.style.left = (e.clientX + 14) + 'px';
        tooltip.style.top = (e.clientY + 14) + 'px';
      }});
      g.addEventListener('mouseleave', function () {{
        tooltip.style.display = 'none';
      }});
    }});
  }});
  </script>
</body>
</html>'''

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page)
    return out_path


# ----------------------------------------------------------------------------
# PNG (matplotlib) output
# ----------------------------------------------------------------------------
def build_png(spec, items, out_path):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import matplotlib.patches as mpatches
        try:
            import PIL  # noqa: F401  (Pillow; used by openpyxl to embed the PNG later)
        except ImportError:
            pass
    except ImportError:
        print("Warning: matplotlib is not installed, skipping PNG generation.")
        return None

    try:
        meta = spec["meta"]
        xa, ya = spec["x_axis"], spec["y_axis"]
        quadrants = spec["quadrants"]
        x_min, x_max, x_mid = xa["min"], xa["max"], xa["mid"]
        y_min, y_max, y_mid = ya["min"], ya["max"], ya["mid"]

        tint = {k: "#" + QUADRANT_TINT[k] for k in QUADRANT_KEYS}

        fig, ax = plt.subplots(figsize=(8, 8))

        rect_bounds = {
            "tl": (x_min, y_mid, x_mid - x_min, y_max - y_mid),
            "tr": (x_mid, y_mid, x_max - x_mid, y_max - y_mid),
            "bl": (x_min, y_min, x_mid - x_min, y_mid - y_min),
            "br": (x_mid, y_min, x_max - x_mid, y_mid - y_min),
        }
        label_anchor = {
            "tl": (x_min, y_max, "left", "top"),
            "tr": (x_max, y_max, "right", "top"),
            "bl": (x_min, y_min, "left", "bottom"),
            "br": (x_max, y_min, "right", "bottom"),
        }
        for key in QUADRANT_KEYS:
            rx, ry, rw, rh = rect_bounds[key]
            ax.add_patch(mpatches.Rectangle((rx, ry), rw, rh, facecolor=tint[key], edgecolor="none",
                                             alpha=0.6, zorder=0))
            q = quadrants[key]
            lx, ly, ha, va = label_anchor[key]
            pad_x = (x_max - x_min) * 0.03
            pad_y = (y_max - y_min) * 0.04
            lx = lx + pad_x if ha == "left" else lx - pad_x
            ly = ly - pad_y if va == "top" else ly + pad_y
            wrapped = textwrap.fill(q.get("action", ""), width=26)
            ax.text(lx, ly, q["label"], ha=ha, va=va, color=NAVY_HEX, fontsize=10, fontweight="bold", zorder=2)
            dy = -pad_y * 1.9 if va == "top" else pad_y * 1.9
            ax.text(lx, ly + dy, wrapped, ha=ha, va=va, color="#444444", fontsize=8, zorder=2)

        ax.axvline(x_mid, color="#9aa4b2", linestyle="--", linewidth=1.2, zorder=1)
        ax.axhline(y_mid, color="#9aa4b2", linestyle="--", linewidth=1.2, zorder=1)

        sizes = [it["size"] for it in items if isinstance(it.get("size"), (int, float))]
        has_sizes = bool(sizes) and any(it.get("size") is not None for it in items)
        if has_sizes:
            smin, smax = min(sizes), max(sizes)

            def marker_size(it):
                if it.get("size") is None:
                    return 160.0
                if smax == smin:
                    return 260.0
                frac = (it["size"] - smin) / (smax - smin)
                return 90.0 + frac * (500.0 - 90.0)
        else:
            def marker_size(_it):
                return 220.0

        if items:
            xs = [it["x"] for it in items]
            ys = [it["y"] for it in items]
            ms = [marker_size(it) for it in items]
            ax.scatter(xs, ys, s=ms, c=NAVY_HEX, alpha=0.8, edgecolors="white", linewidths=1.2, zorder=3)
            for it in items:
                ax.annotate(it["name"], (it["x"], it["y"]), textcoords="offset points", xytext=(0, 9),
                            ha="center", fontsize=8, color="#222222", zorder=4)

        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_min, y_max)
        ax.set_xticks([x_min, x_mid, x_max])
        ax.set_xticklabels([xa["low_label"], "", xa["high_label"]], fontsize=9)
        ax.set_yticks([y_min, y_mid, y_max])
        ax.set_yticklabels([ya["low_label"], "", ya["high_label"]], fontsize=9)
        ax.set_xlabel(xa["label"], fontsize=11, color=NAVY_HEX, fontweight="bold", labelpad=10)
        ax.set_ylabel(ya["label"], fontsize=11, color=NAVY_HEX, fontweight="bold", labelpad=10)
        ax.set_title(meta["title"], fontsize=14, color=NAVY_HEX, fontweight="bold", pad=14)
        try:
            ax.set_box_aspect(1)
        except Exception:
            pass
        for spine in ax.spines.values():
            spine.set_color(NAVY_HEX)

        fig.tight_layout()
        fig.savefig(out_path, dpi=150)
        plt.close(fig)
        return out_path
    except Exception as exc:
        print(f"Warning: PNG generation failed ({exc}), continuing without it.")
        return None


# ----------------------------------------------------------------------------
# XLSX output
# ----------------------------------------------------------------------------
def build_xlsx(spec, items, png_path, out_path):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        from openpyxl.utils import get_column_letter
    except ImportError:
        print("Warning: openpyxl is not installed, skipping XLSX generation.")
        return None

    meta = spec["meta"]
    xa, ya = spec["x_axis"], spec["y_axis"]
    quadrants = spec["quadrants"]
    groups = group_by_quadrant(items)

    header_fill = PatternFill("solid", fgColor=NAVY)
    header_font = Font(color="FFFFFF", bold=True)
    thin = Side(style="thin", color="CCCCCC")
    cell_border = Border(left=thin, right=thin, top=thin, bottom=thin)

    wb = Workbook()

    # --- Read Me ---
    ws = wb.active
    ws.title = "Read Me"
    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 70
    ws["A1"] = meta["title"]
    ws["A1"].font = Font(size=16, bold=True, color=NAVY)
    ws.merge_cells("A1:B1")

    row = 3
    for label, value in [
        ("Author", meta.get("author", "")),
        ("Date", meta.get("date", "")),
        (f'{xa["label"]} (x-axis)', f'{xa["low_label"]} ({xa["min"]:g}) to {xa["high_label"]} ({xa["max"]:g}), '
                                     f'midpoint {xa["mid"]:g}'),
        (f'{ya["label"]} (y-axis)', f'{ya["low_label"]} ({ya["min"]:g}) to {ya["high_label"]} ({ya["max"]:g}), '
                                     f'midpoint {ya["mid"]:g}'),
    ]:
        ws.cell(row=row, column=1, value=label).font = Font(bold=True)
        ws.cell(row=row, column=2, value=value)
        row += 1

    row += 1
    ws.cell(row=row, column=1, value="Quadrants").font = Font(bold=True, color=NAVY, size=12)
    row += 1
    for key in QUADRANT_KEYS:
        q = quadrants[key]
        ws.cell(row=row, column=1, value=f'{QUADRANT_TITLES[key]}: {q["label"]}').font = Font(bold=True)
        ws.cell(row=row, column=2, value=q.get("action", ""))
        row += 1

    row += 1
    note = (
        "An item's quadrant is computed from its position against each axis midpoint. "
        "At or above the x midpoint is right, below is left. At or above the y midpoint is top, below is bottom."
    )
    ws.cell(row=row, column=1, value=note)
    ws.cell(row=row, column=1).alignment = Alignment(wrap_text=True)
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=2)
    ws.row_dimensions[row].height = 40

    # --- Items ---
    ws2 = wb.create_sheet("Items")
    headers = ["Name", xa["label"], ya["label"], "Size", "Quadrant", "Recommended Action"]
    for c, h in enumerate(headers, start=1):
        cell = ws2.cell(row=1, column=c, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = cell_border
        cell.alignment = Alignment(horizontal="center")

    if items:
        for r, it in enumerate(items, start=2):
            key = it["quadrant_key"]
            q = quadrants[key]
            values = [it["name"], it["x"], it["y"], it.get("size"), q["label"], q.get("action", "")]
            for c, v in enumerate(values, start=1):
                cell = ws2.cell(row=r, column=c, value=v)
                cell.border = cell_border
                if c == 5:
                    cell.fill = PatternFill("solid", fgColor=QUADRANT_TINT[key])
                    cell.font = Font(bold=True, color=NAVY)
    else:
        ws2.cell(row=2, column=1, value="No items provided; this is a blank matrix template.")

    widths = [30, 14, 14, 10, 18, 46]
    for i, w in enumerate(widths, start=1):
        ws2.column_dimensions[get_column_letter(i)].width = w
    ws2.freeze_panes = "A2"

    # --- Quadrants ---
    ws3 = wb.create_sheet("Quadrants")
    q_headers = ["Position", "Label", "Action", "Item Count"]
    for c, h in enumerate(q_headers, start=1):
        cell = ws3.cell(row=1, column=c, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.border = cell_border
    for r, key in enumerate(QUADRANT_KEYS, start=2):
        q = quadrants[key]
        values = [QUADRANT_TITLES[key], q["label"], q.get("action", ""), len(groups[key])]
        for c, v in enumerate(values, start=1):
            cell = ws3.cell(row=r, column=c, value=v)
            cell.border = cell_border
            if c == 1:
                cell.fill = PatternFill("solid", fgColor=QUADRANT_TINT[key])
    ws3.column_dimensions["A"].width = 14
    ws3.column_dimensions["B"].width = 24
    ws3.column_dimensions["C"].width = 54
    ws3.column_dimensions["D"].width = 12

    # --- Chart ---
    ws4 = wb.create_sheet("Chart")
    ws4["A1"] = meta["title"] + " - Quadrant Chart"
    ws4["A1"].font = Font(bold=True, size=13, color=NAVY)
    if png_path and os.path.exists(png_path):
        try:
            from openpyxl.drawing.image import Image as XLImage
            img = XLImage(png_path)
            img.anchor = "A3"
            ws4.add_image(img)
        except Exception as exc:
            ws4["A3"] = f"Chart image could not be embedded ({exc})."
    else:
        ws4["A3"] = "Chart image not available (matplotlib/Pillow not installed in this environment)."

    wb.save(out_path)
    return out_path


# ----------------------------------------------------------------------------
# DOCX output
# ----------------------------------------------------------------------------
def build_docx(spec, items, png_path, out_path):
    try:
        from docx import Document
        from docx.shared import Pt, Inches, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH
    except ImportError:
        print("Warning: python-docx is not installed, skipping DOCX generation.")
        return None

    meta = spec["meta"]
    xa, ya = spec["x_axis"], spec["y_axis"]
    quadrants = spec["quadrants"]
    groups = group_by_quadrant(items)
    navy_rgb = RGBColor(0x1F, 0x38, 0x64)

    doc = Document()

    title = doc.add_heading(meta["title"], level=0)
    for run in title.runs:
        run.font.color.rgb = navy_rgb

    meta_bits = [b for b in [meta.get("author", ""), meta.get("date", "")] if b]
    if meta_bits:
        p = doc.add_paragraph(" | ".join(meta_bits))
        p.runs[0].font.size = Pt(10)
        p.runs[0].font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    axes_p = doc.add_paragraph()
    axes_p.add_run(
        f'X-axis: {xa["label"]} ({xa["low_label"]} to {xa["high_label"]}, midpoint {xa["mid"]:g}).\n'
    )
    axes_p.add_run(
        f'Y-axis: {ya["label"]} ({ya["low_label"]} to {ya["high_label"]}, midpoint {ya["mid"]:g}).'
    )

    if png_path and os.path.exists(png_path):
        doc.add_picture(png_path, width=Inches(6.0))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        note = doc.add_paragraph("Chart image not available (matplotlib/Pillow not installed in this environment).")
        note.runs[0].italic = True

    for key in QUADRANT_KEYS:
        q = quadrants[key]
        heading = doc.add_heading(q["label"], level=2)
        for run in heading.runs:
            run.font.color.rgb = navy_rgb

        action_p = doc.add_paragraph()
        action_run = action_p.add_run(q.get("action", ""))
        action_run.italic = True

        its = groups[key]
        if not its:
            doc.add_paragraph("No items in this quadrant.")
            continue
        for it in its:
            line = f'{it["name"]} (x={it["x"]:g}, y={it["y"]:g}'
            if isinstance(it.get("size"), (int, float)):
                line += f', size={it["size"]:g}'
            line += ")"
            doc.add_paragraph(line, style="List Bullet")

    doc.save(out_path)
    return out_path


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Build an interactive 2x2 matrix (quadrant chart) from a JSON spec.")
    parser.add_argument("spec", help="Path to the JSON spec file.")
    parser.add_argument("--outdir", default=".", help="Output directory (created if missing).")
    args = parser.parse_args()

    raw_spec = load_spec(args.spec)
    spec = apply_defaults(raw_spec)
    items = compute_items(spec)

    os.makedirs(args.outdir, exist_ok=True)
    slug = slugify(spec["meta"]["title"])

    html_path = os.path.join(args.outdir, f"{slug}_2x2_matrix.html")
    png_path = os.path.join(args.outdir, f"{slug}_2x2_matrix.png")
    xlsx_path = os.path.join(args.outdir, f"{slug}_2x2_matrix.xlsx")
    docx_path = os.path.join(args.outdir, f"{slug}_2x2_matrix.docx")

    build_html(spec, items, html_path)
    built_png = build_png(spec, items, png_path)
    build_xlsx(spec, items, built_png, xlsx_path)
    build_docx(spec, items, built_png, docx_path)

    print()
    print(f'2x2 matrix built for "{spec["meta"]["title"]}"')
    print(f"  Items: {len(items)}")
    for key in QUADRANT_KEYS:
        count = sum(1 for it in items if it["quadrant_key"] == key)
        print(f'  {QUADRANT_TITLES[key]} ({spec["quadrants"][key]["label"]}): {count} item(s)')
    print()
    print("Files written:")
    print(f"  HTML : {html_path}")
    print(f"  PNG  : {built_png if built_png else '(skipped, matplotlib not available)'}")
    print(f"  XLSX : {xlsx_path}")
    print(f"  DOCX : {docx_path}")


if __name__ == "__main__":
    main()
