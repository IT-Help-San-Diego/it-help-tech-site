#!/usr/bin/env python3
"""Check every internal link with a fragment against the built site.

Zola's own link checker only sees markdown links; hrefs written in Tera
templates (footer nav, header nav) are never checked, so a dead anchor
like /about#clients can ship. This script walks the built output and
asserts that every internal href="#frag" (same-page or cross-page)
resolves to a real id= or name= in the target HTML file.

Usage: python3 scripts/check-anchors.py [public_dir]
Exit code 1 on any broken fragment; prints each one with its source file.

Notes:
- The site builds with minify_html = true, so attributes appear WITHOUT
  quotes (id=mac, class=hero). Both quoted and unquoted forms are matched.
- HTML angles are never trusted: ids are read with a regex over the raw
  bytes, not an attribute parser.
"""
import html.parser
import os
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = sys.argv[1] if len(sys.argv) > 1 else "public"

ID_RE = re.compile(r'\bid=(?:"([^"]+)"|([^\s>]+))', re.I)
NAME_RE = re.compile(r'\bname=(?:"([^"]+)"|([^\s>]+))', re.I)


class AnchorCollector(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []  # (line_no, href)

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        attrs = dict(attrs)
        href = attrs.get("href")
        if href:
            self.hrefs.append((self.getpos()[0], href))


def all_ids(path):
    """Return the set of id= and name= tokens in a built HTML file."""
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return None
    ids = set()
    for m in ID_RE.finditer(text):
        ids.add(m.group(1) or m.group(2))
    for m in NAME_RE.finditer(text):
        ids.add(m.group(1) or m.group(2))
    return ids


def resolve_target(page_rel, href):
    """Map an href to (file_path, fragment) or None (external/not-fragment)."""
    parsed = urlsplit(href)
    fragment = unquote(parsed.fragment or "")
    path = unquote(parsed.path or "")
    if parsed.scheme in ("http", "https", "ftp", "mailto", "tel", "data", "javascript"):
        return None  # external fragment; not ours to verify
    if path.startswith("//"):
        return None
    if fragment == "":
        return None  # no fragment → nothing for this checker to verify
    if not path:
        # Pure #fragment link, same page: handled by the caller.
        return ("__same__", fragment)
    base = os.path.dirname(page_rel)
    if path.startswith("/"):
        rel = path.lstrip("/")
    elif path.startswith("../"):
        rel = path
        # Resolve relative to the current page's directory.
        up = 0
        while rel.startswith("../"):
            up += 1
            rel = rel[3:]
        parts = base.split(os.sep) if base else []
        if parts and up > 0:
            parts = parts[:-up]
        rel = os.path.join(*parts, rel) if parts else rel
    elif path.startswith("./"):
        rel = os.path.join(base, path[2:]) if base else path[2:]
    else:
        rel = os.path.join(base, path) if base else path
    candidates = []
    if rel.endswith(".html"):
        candidates = [rel]
    elif rel.endswith("/"):
        candidates = [os.path.join(rel, "index.html")]
    else:
        candidates = [os.path.join(rel, "index.html"), rel + ".html"]
    for cand in candidates:
        fp = os.path.join(ROOT, cand)
        if os.path.isfile(fp):
            return (os.path.normpath(fp), fragment)
    return ("__missing__", path)


def main():
    broken = []
    checked = 0
    for dirpath, _dirs, files in os.walk(ROOT):
        for name in files:
            if not name.endswith(".html"):
                continue
            page = os.path.join(dirpath, name)
            rel = os.path.relpath(page, ROOT)
            ids = all_ids(page)
            if ids is None:
                continue
            parser = AnchorCollector()
            with open(page, encoding="utf-8") as f:
                parser.feed(f.read())
            for lineno, href in parser.hrefs:
                if "#" not in href:
                    continue
                resolved = resolve_target(rel, href)
                if resolved is None:
                    continue
                if resolved[0] == "__same__":
                    frag = resolved[1]
                    if frag and frag not in ids:
                        broken.append((rel, lineno, href, "same-page fragment missing"))
                    checked += 1
                    continue
                if resolved[0] == "__missing__":
                    broken.append((rel, lineno, href, "target page not built"))
                    checked += 1
                    continue
                fp, frag = resolved
                target_ids = all_ids(fp)
                if target_ids is not None and frag in target_ids:
                    checked += 1
                elif target_ids is None:
                    broken.append((rel, lineno, href, "target page unreadable"))
                else:
                    broken.append(
                        (rel, lineno, href,
                         f"fragment #{frag} not in {os.path.relpath(fp, ROOT)}"))
    if broken:
        print(f"check-anchors: {len(broken)} broken fragment link(s) in {checked} checked:")
        for page, lineno, href, why in broken:
            print(f"  {page}:{lineno}  {href}  ->  {why}")
        sys.exit(1)
    print(f"check-anchors: OK — {checked} fragment link(s) resolve")
    sys.exit(0)


if __name__ == "__main__":
    main()
