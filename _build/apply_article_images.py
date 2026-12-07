#!/usr/bin/env python3
"""Point each article's share image (og:image) at its line-art card image.

Reads assets/articles/manifest.json (written by render_images.py) and updates the
<head> of each article page. Safe to run again: it replaces, never duplicates.
Only the share tags change; the article's visible content is untouched. Articles built from the article template
(articles.json) are skipped: build_articles.py gives them their own 1200x630 share image made from the real hero.

Usage (repo root): python3 _build/apply_article_images.py
"""
import html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ab_site import B, ROOT

TAGS = ('og:image', 'og:image:width', 'og:image:height', 'og:image:alt', 'twitter:card', 'twitter:image')


def main():
    manifest = json.load(open(os.path.join(ROOT, "assets/articles/manifest.json"), encoding="utf-8"))
    templated = {a["slug"] for a in json.load(open(os.path.join(ROOT, "_build/articles.json"), encoding="utf-8"))["articles"]}
    done, missing = 0, []
    for slug, m in manifest.items():
        if slug in templated:
            continue
        p = os.path.join(ROOT, slug, "index.html")
        if not os.path.isfile(p):
            missing.append(slug)
            continue
        h = open(p, encoding="utf-8").read()
        # Drop any existing share-image tags, then add a fresh set after og:type (or before </head>)
        h = re.sub(r'[ \t]*<meta (?:property|name)="(?:' + "|".join(re.escape(t) for t in TAGS) + r')"[^>]*>\n?', "", h)
        img = B + m["png"].lstrip("/")
        block = (f'<meta property="og:image" content="{img}">\n'
                 '<meta property="og:image:width" content="1200">\n'
                 '<meta property="og:image:height" content="675">\n'
                 f'<meta property="og:image:alt" content="{html.escape(m["alt"], quote=True)}">\n'
                 '<meta name="twitter:card" content="summary_large_image">\n'
                 f'<meta name="twitter:image" content="{img}">\n')
        anchor = re.search(r'<meta property="og:type"[^>]*>\n', h)
        h = h[:anchor.end()] + block + h[anchor.end():] if anchor else h.replace("</head>", block + "</head>", 1)
        open(p, "w", encoding="utf-8").write(h)
        done += 1
    print(f"share images set on {done} article pages" + (f"; no page found for {missing}" if missing else ""))


if __name__ == "__main__":
    main()
