#!/usr/bin/env python3
"""Print CSS custom properties for one brand palette.

Usage: python3 css_tokens.py A3          (candidate code, slug or name)
       python3 css_tokens.py deep-harbor  (approved palette)
       python3 css_tokens.py sl-milestone
"""
import sys

from palettes import TOKENS, find


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    family, rec = find(sys.argv[1])
    lines = []
    if family == "candidate":
        title = f"{rec['code']} {rec['name']}"
        for role, hexv in rec["roles"].items():
            lines.append(f"  --color-{role.replace('Text', '-text').replace('Accent', '-accent').replace('Dark', '-dark').lower()}: {hexv};")
        css = rec["fonts"]["css"]
        lines += [f"  --font-heading: {css['headings']};", f"  --font-body: {css['body']};", f"  --font-ui: {css['ui']};", f"  --font-mono: {css['mono']};"]
        if css.get("condensed"):
            lines.append(f"  --font-condensed: {css['condensed']};")
        for i, c in enumerate(rec["chartOrder"], 1):
            lines.append(f"  --chart-{i}: {c['hex']};")
    elif family == "current":
        title = rec["name"]
        n = TOKENS["currentNeutrals"]
        for role in ("primary", "secondary", "accent"):
            lines.append(f"  --color-{role}: {rec[role]};")
        lines += [f"  --color-primary-light: {rec['primaryLight']};", f"  --color-ink: {rec['ink']};", f"  --color-paper: {rec['paper']};",
                  f"  --color-slate: {n['slate']};", f"  --color-ash: {n['ash']};", f"  --color-fog: {n['fog']};",
                  "  --font-heading: 'Archivo', 'Segoe UI', Arial, sans-serif;", "  --font-body: 'Inter', 'Segoe UI', Calibri, Arial, sans-serif;",
                  "  --font-mono: 'IBM Plex Mono', Consolas, monospace;"]
    else:
        title = rec["name"]
        for role in ("primary", "secondary", "accent", "surface", "text", "white", "mid", "line"):
            lines.append(f"  --color-{role}: {rec[role]};")
        lines += ["  --font-heading: Aptos, 'Segoe UI', Arial, sans-serif;", "  --font-body: Garamond, 'EB Garamond', Georgia, serif;"]
    print(f"/* {title} brand tokens */\n:root {{\n" + "\n".join(lines) + "\n}")


if __name__ == "__main__":
    main()
