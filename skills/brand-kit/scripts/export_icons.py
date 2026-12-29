#!/usr/bin/env python3
"""Export the brand icon set styled for one palette.

Usage:
  python3 export_icons.py --palette A3 --out ./icons-a3
  python3 export_icons.py --palette A3 --style tile --size 112 --png --out ./tiles-a3
  python3 export_icons.py --palette deep-harbor --icons radar,cpu,shield-check --out ./icons

--style line  writes recolored line icons (default)
--style tile  writes icons on the palette's tile shape
--png         also writes PNG files (needs cairosvg: pip install cairosvg)
"""
import argparse
import pathlib
import re
import shutil

from palettes import ROOT, find, icon_style

ICONS = ROOT / "assets" / "icons"


def inner(svg):
    return re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1).strip()


def line_svg(svg, st, size):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{st["line"]}" stroke-width="{st["sw"]}" stroke-linecap="{st["cap"]}" stroke-linejoin="{st["join"]}" '
            f'stroke-miterlimit="4">{inner(svg)}</svg>\n')


def tile_svg(svg, st, size):
    t = st["tile"]
    if t["shape"] == "circle":
        shape = f'<circle cx="28" cy="28" r="28" fill="{t["bg"]}"/>'
        ring = f'<circle cx="28" cy="28" r="27.5" fill="none" stroke="{t["ring"]}" stroke-width="1"/>' if t["ring"] else ""
    else:
        shape = f'<rect width="56" height="56" rx="{t["r"]}" fill="{t["bg"]}"/>'
        ring = f'<rect x=".5" y=".5" width="55" height="55" rx="{t["r"]}" fill="none" stroke="{t["ring"]}" stroke-width="1"/>' if t["ring"] else ""
    dot = f'<circle cx="44.5" cy="11.5" r="3.6" fill="{t["dot"]}"/>' if t["dot"] else ""
    icon = (f'<svg x="14" y="14" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="{t["fg"]}" stroke-width="{st["sw"]}" '
            f'stroke-linecap="{st["cap"]}" stroke-linejoin="{st["join"]}" stroke-miterlimit="4">{inner(svg)}</svg>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 56 56">{shape}{ring}{icon}{dot}</svg>\n'


def main():
    ap = argparse.ArgumentParser(description="Export brand icons for one palette.")
    ap.add_argument("--palette", required=True)
    ap.add_argument("--style", choices=["line", "tile"], default="line")
    ap.add_argument("--icons", default="all", help="comma-separated icon names, or all")
    ap.add_argument("--size", type=int, default=None, help="pixel size (default 48 for line, 112 for tile)")
    ap.add_argument("--png", action="store_true")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    family, rec = find(a.palette)
    st = icon_style(family, rec)
    size = a.size or (48 if a.style == "line" else 112)
    names = sorted(p.stem for p in ICONS.glob("*.svg")) if a.icons == "all" else [n.strip() for n in a.icons.split(",")]
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    cairosvg = None
    if a.png:
        try:
            import cairosvg  # noqa: F401
        except ImportError:
            print("cairosvg is not installed (pip install cairosvg); writing SVG only.")
            cairosvg = None

    made = 0
    for n in names:
        src = ICONS / f"{n}.svg"
        if not src.exists():
            print(f"skipped {n}: not in assets/icons")
            continue
        svg = (line_svg if a.style == "line" else tile_svg)(src.read_text(), st, size)
        (out / f"{n}.svg").write_text(svg)
        if cairosvg:
            cairosvg.svg2png(bytestring=svg.encode(), write_to=str(out / f"{n}.png"), output_width=size, output_height=size)
        made += 1
    shutil.copy(ICONS / "LICENSE-lucide.txt", out / "LICENSE-lucide.txt")
    label = rec.get("code", "") + " " + rec["name"] if family == "candidate" else rec["name"]
    print(f"{made} {a.style} icons for {label.strip()} in {out}{' (SVG and PNG)' if cairosvg else ''}")


if __name__ == "__main__":
    main()
