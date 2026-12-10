"""Quick on-page SEO audit of a built static site.

For every .html page in DIST it checks: <title> length (aim 30-60), meta description
(aim 70-160), exactly one <h1>, canonical link, Open Graph image, JSON-LD types,
images without alt text, word count and internal links pointing at missing pages.
Also flags duplicate titles and descriptions across pages.

Usage: python -I seo_audit.py path/to/dist
"""
import collections
import html
import json
import pathlib
import re
import sys


def text_of(s):
    return html.unescape(re.sub(r"<[^>]+>", " ", s))


def main(dist):
    dist = pathlib.Path(dist)
    pages = sorted(dist.glob("*.html"))
    names = {p.name for p in pages}
    titles, descs = collections.defaultdict(list), collections.defaultdict(list)
    issues = 0
    for p in pages:
        h = p.read_text(encoding="utf-8")
        noindex = 'name="robots" content="noindex' in h
        t = re.search(r"<title>(.*?)</title>", h, re.S)
        t = html.unescape(t.group(1).strip()) if t else ""
        d = re.search(r'<meta name="description" content="(.*?)"', h)
        d = html.unescape(d.group(1)) if d else ""
        h1 = len(re.findall(r"<h1[\s>]", h))
        canon = bool(re.search(r'rel="canonical"', h))
        og = bool(re.search(r'property="og:image"', h))
        types = sorted({m for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
                        for m in re.findall(r'"@type":\s*"(\w+)"', block)})
        no_alt = len(re.findall(r"<img(?![^>]*\balt=)[^>]*>", h))
        main_html = h.split("<main", 1)[1] if "<main" in h else h
        words = len(text_of(main_html).split())
        dead = sorted({l for l in re.findall(r'href="([a-z0-9-]+\.html)"', h) if l not in names})

        notes = []
        if not 30 <= len(t) <= 60: notes.append(f"title {len(t)} chars")
        if not 70 <= len(d) <= 160: notes.append(f"description {len(d)} chars")
        if h1 != 1: notes.append(f"{h1} h1")
        if not canon and not noindex: notes.append("no canonical")
        if not og: notes.append("no og:image")
        if no_alt: notes.append(f"{no_alt} img without alt")
        if dead: notes.append("dead links: " + ", ".join(dead))
        if not noindex:
            titles[t].append(p.name); descs[d].append(p.name)
        issues += bool(notes)
        print(f"{p.name:42} {len(t):>3}t {len(d):>3}d {words:>5}w  {','.join(types) or '-'}")
        for n in notes:
            print(f"{'':42} ! {n}")
    for label, seen in (("title", titles), ("description", descs)):
        for v, ps in seen.items():
            if len(ps) > 1:
                issues += 1
                print(f"! duplicate {label} on {', '.join(ps)}")
    print("\nNo issues found." if not issues else f"\n{issues} item(s) to look at.")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dist")
