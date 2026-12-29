#!/usr/bin/env python3
"""Export a YouTube channel avatar and website favicons for one palette.

Places the exact ST badge file on the palette's field color. The badge is only scaled,
never redrawn or recolored: the white file goes on dark fields, the black file on light ones.

Usage: python3 export_marks.py --palette A3 --out ./marks-a3
Writes avatar-800.png, favicon-48.png, favicon-180.png (Apple touch icon) and favicon-512.png.
"""
import argparse
import pathlib

from PIL import Image, ImageDraw

from palettes import ROOT, find, mark_field

LOGO = ROOT / "assets" / "logo"
SIZES = {"avatar-800.png": 800, "favicon-512.png": 512, "favicon-180.png": 180, "favicon-48.png": 48}


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def compose(field, badge_file, px):
    work = max(px, 1024)
    canvas = Image.new("RGBA", (work, work), (0, 0, 0, 0))
    ImageDraw.Draw(canvas).ellipse((0, 0, work - 1, work - 1), fill=hex_rgb(field) + (255,))
    badge = Image.open(badge_file).convert("RGBA")
    box = badge.getbbox()
    target = work / 1.5                      # 25% clear space on each side of the badge
    scale = target / max(box[2] - box[0], box[3] - box[1])
    badge = badge.resize((round(badge.width * scale), round(badge.height * scale)), Image.LANCZOS)
    cx, cy = (box[0] + box[2]) / 2 * scale, (box[1] + box[3]) / 2 * scale
    canvas.alpha_composite(badge, (round(work / 2 - cx), round(work / 2 - cy)))
    return canvas.resize((px, px), Image.LANCZOS) if work != px else canvas


def main():
    ap = argparse.ArgumentParser(description="Export avatar and favicons for one palette.")
    ap.add_argument("--palette", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    family, rec = find(a.palette)
    field, version = mark_field(family, rec)
    badge_file = LOGO / f"badge-{version}.png"
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, px in SIZES.items():
        compose(field, badge_file, px).save(out / name)
    print(f"Avatar and favicons on {field} with the {version} badge in {out}")


if __name__ == "__main__":
    main()
