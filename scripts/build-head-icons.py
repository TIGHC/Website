#!/usr/bin/env python3
"""Write the site's five icon tags into every page's <head>, stamped with the current version.

Run from anywhere: python scripts/build-head-icons.py
             python scripts/build-head-icons.py --check   (exit 1 if a page is out of date)
This is the static site's stand-in for a shared head helper: TAGS below is the one place the
icon tags are defined. Every page (including 404.html and the redirect pages) gets exactly these
tags, in place of whatever icon/manifest links it had, with ?v=<VERSION.md> so a release that
changes the icons is fetched fresh. Run it after bumping VERSION.md and after adding a page.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICONS = "/assets"  # where icon-32.png and icon-192.png live (scripts/make-icons.php writes them)

TAGS = [
    '<link rel="icon" href="/favicon.ico?v={v}" sizes="48x48">',
    '<link rel="icon" type="image/png" sizes="32x32" href="' + ICONS + '/icon-32.png?v={v}">',
    '<link rel="icon" type="image/png" sizes="192x192" href="' + ICONS + '/icon-192.png?v={v}">',
    '<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png?v={v}">',
    '<link rel="manifest" href="/site.webmanifest?v={v}">',
]
OLD = re.compile(r'^([ \t]*)<link rel="(?:icon|shortcut icon|apple-touch-icon|manifest)"[^>]*>[ \t]*\r?\n', re.M)


def version() -> str:
    return (ROOT / "VERSION.md").read_text(encoding="utf-8").strip()


def pages():
    return [p for p in sorted(ROOT.rglob("*.html"))
            if not any(part in ("fontawesome", "node_modules", ".git") for part in p.parts)]


def tags(v: str) -> list:
    return [t.format(v=v) for t in TAGS]


def rewrite(text: str, v: str) -> str:
    found = list(OLD.finditer(text))
    if not found:  # no icon tags yet: put them just before </head>
        nl = "\r\n" if "\r\n" in text else "\n"
        return text.replace("</head>", nl.join(tags(v)) + nl + "</head>", 1)
    first = found[0]
    indent = first.group(1)
    nl = "\r\n" if first.group(0).endswith("\r\n") else "\n"
    block = "".join(indent + t + nl for t in tags(v))
    out = text[:first.start()] + block
    pos = first.end()
    for m in found[1:]:
        out += text[pos:m.start()]
        pos = m.end()
    return out + text[pos:]


def build(check: bool = False) -> list:
    v = version()
    stale = []
    for p in pages():
        raw = p.read_bytes().decode("utf-8")
        new = rewrite(raw, v)
        if new != raw:
            stale.append(str(p.relative_to(ROOT)))
            if not check:
                p.write_bytes(new.encode("utf-8"))
    return stale


if __name__ == "__main__":
    check = "--check" in sys.argv[1:]
    stale = build(check)
    if check:
        if stale:
            print("Out of date (run python scripts/build-head-icons.py): " + ", ".join(stale))
            sys.exit(1)
        print("Every page's icon tags are up to date.")
    else:
        print(f"Updated {len(stale)} page(s) to the v{version()} icon tags.")
