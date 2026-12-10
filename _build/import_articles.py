#!/usr/bin/env python3
"""One-off helper: move older WordPress-export articles onto the article template.

For each slug given (or every article listed in body-guides.json not yet in articles.json), copy the page's
.article-wrap body verbatim to article-source/<slug>.html and add a draft entry to articles.json (guide, type,
date, title, description, old hero, image sizes). Alt text, fixes and flags are then filled in by hand.

Usage (repo root): python3 _build/import_articles.py [slug ...]
"""
import datetime, html as H, json, os, re, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ab_site import HERE, ROOT

CFG_PATH = os.path.join(HERE, "articles.json")
cfg = json.load(open(CFG_PATH, encoding="utf-8"))
guides = json.load(open(os.path.join(HERE, "body-guides.json"), encoding="utf-8"))["guides"]
where = {}
for g in guides:
    for k in ("trigger", "stretch", "understand"):
        for a in g["groups"].get(k, []):
            where.setdefault(a["url"].strip("/"), (g["id"], a["type"]))
have = {a["slug"] for a in cfg["articles"]}
slugs = sys.argv[1:] or [s for s in where if s not in have and os.path.exists(os.path.join(ROOT, s, "index.html"))]


def img_size(path):
    with open(path, "rb") as f:
        d = f.read(65536)
    if d[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", d[16:24])
    if d[:4] == b"RIFF" and d[8:12] == b"WEBP":
        if d[12:16] == b"VP8X":
            return 1 + int.from_bytes(d[24:27], "little"), 1 + int.from_bytes(d[27:30], "little")
        if d[12:16] == b"VP8 ":
            return struct.unpack("<H", d[26:28])[0] & 0x3FFF, struct.unpack("<H", d[28:30])[0] & 0x3FFF
        if d[12:16] == b"VP8L":
            b = d[21:25]
            return 1 + (((b[1] & 0x3F) << 8) | b[0]), 1 + (((b[3] & 0xF) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
    i = 2
    while i < len(d):
        if d[i] != 0xFF:
            i += 1
            continue
        m = d[i + 1]
        if m in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", d[i + 5:i + 9])
            return w, h
        i += 2 + struct.unpack(">H", d[i + 2:i + 4])[0]
    return None


def text(h):
    return H.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))).strip()


for slug in slugs:
    page = open(os.path.join(ROOT, slug, "index.html"), encoding="utf-8").read()
    body = page.split('<div class="article-wrap">\n', 1)[1].split("<!--ab:footer-->")[0]
    body = body[:body.rindex("</div>")]
    today = datetime.date.today().isoformat()
    with open(os.path.join(HERE, "article-source", slug + ".html"), "w", encoding="utf-8") as f:
        f.write(f"<!-- Original article body, copied verbatim from {slug}/index.html (the .article-wrap)\n"
                f"     on {today}, before the article template replaced that page. build_articles.py builds the page from this file:\n"
                "     edit Nick's words here; the template's mechanical fixes are listed in articles.json. -->\n" + body)
    h1 = text(re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S).group(1))
    date = re.search(r'class="article-meta"[^>]*>\s*([\d-]+)', body).group(1)
    desc = H.unescape(re.search(r'<meta name="description" content="([^"]*)"', page).group(1))
    first = re.search(r"<(\w+)[^>]*>", body[body.index("article-meta"):].split("</p>", 1)[1])
    rest = body[body.index("article-meta"):].split("</p>", 1)[1].lstrip()
    old_hero = None
    if rest.startswith("<figure") and "<img" in rest.split("</figure>")[0] and "<iframe" not in rest.split("</figure>")[0]:
        old_hero = re.search(r'src="([^"]+)"', rest).group(1).replace("https://achedbody.com/", "/")
    images = {}
    for img in re.findall(r"<img\b[^>]*>", body):
        src = re.search(r'src="([^"]+)"', img).group(1).replace("https://achedbody.com/", "/")
        if src == old_hero or src in images:
            continue
        local = os.path.join(ROOT, src.lstrip("/"))
        size = img_size(local) if os.path.exists(local) else None
        alt = re.search(r'alt="([^"]*)"', img)
        e = {}
        if size:
            e["width"], e["height"] = size
        else:
            print(f"  {slug}: no local file for {src}")
        e["alt"] = H.unescape(alt.group(1)) if alt else ""
        images[src] = e
    gid, typ = where.get(slug, (None, "Explainer"))
    seo = h1 + " · achedbody"
    cfg["articles"].append({
        "slug": slug, "guide": gid, "type": typ, "datePublished": date,
        "seoTitle": seo if len(seo) <= 60 else "TODO " + seo, "description": desc,
        "oldHero": old_hero, "heroAlt": "", "related": [], "images": images, "fixes": [], "flags": []})
    print(f"{slug}: guide={gid} type={typ} date={date} hero={old_hero} images={len(images)} desc={len(desc)}")

with open(CFG_PATH, "w", encoding="utf-8") as f:
    json.dump(cfg, f, indent=2, ensure_ascii=False)
    f.write("\n")
