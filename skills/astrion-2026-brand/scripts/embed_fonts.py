#!/usr/bin/env python3
"""Inline the Astrion 2026 tokens stylesheet and its fonts into one HTML file.

Usage:
    python3 embed_fonts.py input.html output.html

The input may contain either a <link> to astrion-2026-tokens.css or the marker
comment <!-- astrion:tokens -->. Either is replaced with a <style> block that holds
the full tokens CSS, with every font URL swapped for a base64 data URI, so the page
renders correctly with no network access (artifacts, email previews, offline review).
If neither is present, the style block is inserted before </head>.
"""
import base64
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
CSS = SKILL / "assets" / "tokens" / "astrion-2026-tokens.css"
FONTS = SKILL / "assets" / "fonts" / "web"


def inline_css() -> str:
    css = CSS.read_text(encoding="utf-8")

    def repl(m):
        name = Path(m.group(1)).name
        data = base64.b64encode((FONTS / name).read_bytes()).decode("ascii")
        return f'url("data:font/woff2;base64,{data}")'

    return re.sub(r'url\("\.\./fonts/web/([^"]+)"\)', repl, css)


def main(src: str, dst: str) -> None:
    html = Path(src).read_text(encoding="utf-8")
    block = "<style>/* astrion-2026-tokens (inlined) */\n" + inline_css() + "\n</style>"
    link = re.compile(r'<link[^>]+astrion-2026-tokens\.css[^>]*>', re.I)
    if "<!-- astrion:tokens -->" in html:
        html = html.replace("<!-- astrion:tokens -->", block, 1)
    elif link.search(html):
        html = link.sub(lambda _m: block, html, count=1)
    elif "</head>" in html:
        html = html.replace("</head>", block + "\n</head>", 1)
    else:
        html = block + html
    Path(dst).write_text(html, encoding="utf-8")
    print(f"wrote {dst} ({len(html) // 1024} KB)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
