#!/usr/bin/env python3
"""Apply _build/meta-descriptions.json to the older pages: sets <meta name="description"> and og:description.

Usage (repo root): python3 _build/apply_meta.py
Safe to run again: an existing description is replaced, not duplicated.
"""
import html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
data = {k: v for k, v in json.load(open(os.path.join(HERE, "meta-descriptions.json"), encoding="utf-8")).items() if not k.startswith("_")}

# Articles built from the article template take their description from articles.json instead
templated = {a["slug"] for a in json.load(open(os.path.join(HERE, "articles.json"), encoding="utf-8"))["articles"]}
for slug, desc in data.items():
    if slug in templated:
        continue
    if not 70 <= len(desc) <= 165:
        sys.exit(f"{slug}: description is {len(desc)} characters")
    path = os.path.join(ROOT, slug, "index.html")
    s = open(path, encoding="utf-8").read()
    d = html.escape(desc, quote=True)
    tag = f'<meta name="description" content="{d}">'
    if re.search(r'<meta name="description"[^>]*>', s):
        s = re.sub(r'<meta name="description"[^>]*>', lambda m: tag, s, count=1)
    else:
        s, n = re.subn(r'(<link rel="canonical"[^>]*>)', lambda m: m.group(1) + "\n" + tag, s, count=1)
        if not n:
            s = s.replace("<title>", tag + "\n<title>", 1)
    og = f'<meta property="og:description" content="{d}">'
    if re.search(r'<meta property="og:description"[^>]*>', s):
        s = re.sub(r'<meta property="og:description"[^>]*>', lambda m: og, s, count=1)
    else:
        s = s.replace(tag, tag + "\n" + og, 1)
    open(path, "w", encoding="utf-8").write(s)
print(f"descriptions applied to {len(data)} pages")
