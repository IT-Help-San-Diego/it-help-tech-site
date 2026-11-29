#!/usr/bin/env python3
"""Check every internal link with a fragment and every JSON-LD @id against the
built site.

Zola's own link checker only sees markdown links; hrefs written in Tera
templates (footer nav, header nav) are never checked, so a dead anchor
like /about#clients can ship. This script walks the built output and
asserts that:

1. every internal href="#frag" (same-page or cross-page) resolves to a real
   id= or name= in the target HTML file;
2. every page's JSON-LD blocks define every page-local @id they reference
   (a `{"@id": "…#business"}` reference with no matching definition would
   dangle after an entity rename);
3. no @id is defined more than once on a page with conflicting names.

Usage: python3 scripts/check-anchors.py [public_dir]
Exit code 1 on any broken fragment; prints each one with its source file.

Notes:
- The site builds with minify_html = true, so attributes appear WITHOUT
  quotes (id=mac, class=hero). Both quoted and unquoted forms are matched.
- HTML angles are never trusted: ids are read with a regex over the raw
  bytes, not an attribute parser.
- Absolute links to the site's own host (www.it-help.tech) count as internal
  and their fragments are checked here too.
"""
import html.parser
import json
import os
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = sys.argv[1] if len(sys.argv) > 1 else "public"
SITE_HOST = os.environ.get("IT_HELP_SITE_HOST", "www.it-help.tech")

ID_RE = re.compile(r'\bid=(?:"([^"]+)"|([^\s>]+))', re.I)
NAME_RE = re.compile(r'\bname=(?:"([^"]+)"|([^\s>]+))', re.I)

JSONLD_RE = re.compile(
    r'<script[^>]*\btype=["\']?application/ld\+json["\']?[^>]*>(.*?)</script>',
    re.S | re.I)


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
    if parsed.scheme == "https" and parsed.netloc == SITE_HOST:
        # Own-host absolute URL: treat as internal, verify the fragment.
        path = path or "/"
    elif parsed.scheme in ("http", "https", "ftp", "mailto", "tel", "data", "javascript"):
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


# ---------------------------------------------------------------- JSON-LD ---

def _walk_json(node, definitions, references):
    """Collect @id definitions and {"@id"}-only references from parsed JSON."""
    if isinstance(node, dict):
        if "@id" in node:
            keys = set(node.keys())
            if keys <= {"@id", "@type", "@context"}:
                references.add(node["@id"])
            else:
                definitions.setdefault(node["@id"], []).append(node)
        for v in node.values():
            _walk_json(v, definitions, references)
    elif isinstance(node, list):
        for item in node:
            _walk_json(item, definitions, references)


def _local_frag(ident):
    """Return '#frag' for a page-local fragment id, or None for external/no-frag.

    urlsplit().fragment strips the '#', so normalizing to '#frag' is what lets
    '#business' refs match same-host URL definitions (and vice versa).
    """
    if not isinstance(ident, str) or "#" not in ident:
        return None
    path, frag = ident.split("#", 1)
    if not frag:
        return None
    if not path:
        return "#" + frag
    if urlsplit(ident).netloc == SITE_HOST:
        return "#" + frag
    return None  # fragment on another host is not ours to verify


def check_jsonld(page_rel):
    """Return a list of broken JSON-LD @id issues for one built page."""
    problems = []
    with open(os.path.join(ROOT, page_rel), encoding="utf-8") as f:
        text = f.read()
    blocks = JSONLD_RE.findall(text)
    if not blocks:
        # A page without JSON-LD is fine (404-style, redirect stubs, static).
        return problems
    definitions = {}
    references = set()
    for block in blocks:
        try:
            data = json.loads(block)
        except json.JSONDecodeError as e:
            problems.append((page_rel, 0, "(JSON-LD)", f"malformed JSON: {e}"))
            continue
        _walk_json(data, definitions, references)
    # Every local reference must have a definition on the same page.
    defined_frags = {f for ident in definitions if (f := _local_frag(ident))}
    for ref in sorted(references):
        f = _local_frag(ref)
        if f is None:
            continue  # external entity or no fragment; not ours to verify
        if f not in defined_frags:
            problems.append(
                (page_rel, 0, "(JSON-LD)",
                 f"reference {ref!r} has no definition on this page"))
    # Duplicate definitions with conflicting names.
    for ident, nodes in definitions.items():
        names = {n.get("name") for n in nodes if isinstance(n, dict) and isinstance(n.get("name"), str)}
        if len(names) > 1:
            problems.append(
                (page_rel, 0, "(JSON-LD)",
                 f"@id {ident!r} defined {len(nodes)} times with conflicting names: {sorted(names)}"))
    return problems


# ------------------------------------------------------------------- main ---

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
            broken.extend(check_jsonld(rel))
    if broken:
        print(f"check-anchors: {len(broken)} problem(s) in {checked} fragment links checked:")
        for page, lineno, href, why in broken:
            print(f"  {page}:{lineno}  {href}  ->  {why}")
        sys.exit(1)
    print(f"check-anchors: OK — {checked} fragment link(s) resolve, JSON-LD @ids consistent")
    sys.exit(0)


if __name__ == "__main__":
    main()
