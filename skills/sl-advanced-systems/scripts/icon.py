#!/usr/bin/env python3
"""Find and export any of the 432 S&L icons.

  python icon.py find "sensor test"              search names, topics and keywords
  python icon.py export sl-ai-agent out.svg      Primary (light backgrounds)
  python icon.py export sl-ai-agent out.png --color Reverse --size 512
Colors: Primary (light), Reverse (Midnight), White (Cobalt), Navy (one ink).
PNG export needs cairosvg (pip install cairosvg) or rsvg-convert.
"""
import csv, os, re, shutil, subprocess, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "icons")

def index(): return list(csv.DictReader(open(os.path.join(D, "icon-index.csv"), encoding="utf-8")))

def find(words, limit=20):
    words = words.lower().split(); hits = []
    for r in index():
        name, rest = r["name"].lower(), (r["topic"] + " " + r["description"] + " " + r["keywords"]).lower()
        s = sum(3 * (w in name) + (w in rest) for w in words)
        if s: hits.append((-s, r["name"], r))
    return [h[2] for h in sorted(hits, key=lambda h: h[:2])[:limit]]

def svg(symbol, color="Primary", size=48):
    text = open(os.path.join(D, "SL-%s.svg" % color), encoding="utf-8").read()
    m = re.search(r'<symbol id="%s"([^>]*)>(.*?)</symbol>' % re.escape(symbol), text, re.S)
    if not m: raise SystemExit("No icon called %s. Try: icon.py find <words>" % symbol)
    title = next((r["name"] for r in index() if r["symbol"] == symbol), symbol)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"%s role="img"><title>%s</title>%s</svg>'
            % (size, size, m[1], title.replace("&", "&amp;"), m[2]))

def export(symbol, out, color="Primary", size=512):
    data = svg(symbol, color, 48 if out.lower().endswith(".svg") else size)
    if out.lower().endswith(".svg"):
        open(out, "w", encoding="utf-8").write(data); return out
    try:
        import cairosvg
        cairosvg.svg2png(bytestring=data.encode(), write_to=out, output_width=size, output_height=size)
    except ImportError:
        if not shutil.which("rsvg-convert"): raise SystemExit("Run: pip install cairosvg")
        subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), "-o", out], input=data.encode(), check=True)
    return out

if __name__ == "__main__":
    a = sys.argv[1:]
    opt = {a[i][2:]: a[i + 1] for i in range(len(a) - 1) if a[i].startswith("--")}
    if len(a) >= 2 and a[0] == "find":
        for r in find(" ".join(a[1:])): print("%-34s %-24s %s" % (r["symbol"], r["name"], r["description"]))
    elif len(a) >= 3 and a[0] == "export":
        print(export(a[1], a[2], opt.get("color", "Primary"), int(opt.get("size", 512))))
    else: print(__doc__)
