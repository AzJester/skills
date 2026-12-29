"""Shared palette lookup for the brand-kit scripts."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOKENS = json.loads((ROOT / "scripts" / "tokens.json").read_text())


def _norm(s):
    return s.lower().replace("&", "and").replace(" ", "-").replace("--", "-").strip("-")


def find(key):
    """Return (family, record) for a palette code, id, slug or name."""
    k = _norm(key)
    for c in TOKENS["candidates"]:
        if k in (c["id"], c["code"].lower(), c["slug"], _norm(c["name"])):
            return "candidate", c
    for c in TOKENS["current"]:
        if k in (c["id"], _norm(c["name"]), _norm(c["name"]).replace("-and-", "-")):
            return "current", c
    if k in ("sl-milestone", "sl", "s-and-l", "s-and-l-milestone", "sandl", "sandl-milestone", "milestone", "obsidian-and-marine"):
        return "sl", TOKENS["slMilestone"]
    names = [c["code"] for c in TOKENS["candidates"]] + [c["id"] for c in TOKENS["current"]] + ["sl-milestone"]
    sys.exit(f"Unknown palette '{key}'. Use one of: {', '.join(names)}")


def icon_style(family, rec):
    """Line and tile styling for the icon set."""
    if family == "candidate":
        i = rec["icons"]
        return {"line": i["line"], "sw": i["strokeWidth"], "cap": i["caps"], "join": i["joins"],
                "tile": {"shape": i["tile"]["shape"], "r": i["tile"]["radiusAt56px"], "bg": i["tile"]["background"],
                         "fg": i["tile"]["icon"], "ring": i["tile"]["ring"], "dot": i["tile"]["dot"]}}
    primary = rec["primary"]
    return {"line": primary, "sw": 1.5, "cap": "round", "join": "round",
            "tile": {"shape": "circle", "r": 0, "bg": primary, "fg": "#FFFFFF", "ring": None, "dot": None}}


def mark_field(family, rec):
    """Field color and badge version for avatars and favicons."""
    if family == "candidate":
        return rec["marks"]["field"], rec["marks"]["badge"]
    return rec["primary"], "white"
