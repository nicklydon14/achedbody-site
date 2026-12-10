#!/usr/bin/env python3
"""Build /sitemap/: every page on the site, grouped, for people (sitemap.xml is the version for search engines).

Usage (repo root): python3 _build/build_sitemap.py

Pages come from sitemap.xml, so a page shows up here once it's in sitemap.xml. Article titles come from
assets/articles/manifest.json and are grouped by body area using body-areas.json (an article can sit under
several areas); anything not in an area goes under "More articles".
"""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ab_site import B, ORG, ROOT, esc, load, guide_menu, check, write, jsonld, score
import build_tools as T

# Pages that aren't articles, guides or tools, with the names people know them by
START = [("/", "Home"), ("/body-guides/", "Body guides"), ("/ultimate-stretch/", "How to stretch"),
         ("/ultimate-guide-to-trigger-point-therapy/", "How to trigger point"),
         ("/ultimate-guides-to-fix-your-body/", "Ultimate guides to fix your body"), ("/blog/", "Blog")]
ABOUT = [("/about/", "About"), ("/products-and-services/", "Work with me"), ("/private-call/", "Private call"), ("/policy/", "Policy")]
SKIP = {"/home/", "/sitemap/"}  # /home/ is the old WordPress homepage, a copy of /


def build():
    locs = re.findall(r"<loc>https://achedbody\.com(/[^<]*)</loc>", open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read())
    manifest = load_manifest()
    listed = set(SKIP)
    sections = []

    def section(title, items, sid):
        items = [(u, n) for u, n in items if u in locs]
        listed.update(u for u, _ in items)
        if items:
            sections.append((title, sid, items))

    section("Start here", START, "start")
    section("Body guides", [("/" + u.strip("/") + "/", f"Fix your {l.lower()}") for u, l in guide_menu()], "guides")
    tools = [("/tools/", "All tools")] + [(f"/tools/{t['slug']}/", t["name"]) for t in T.TOOLS if t["live"]]
    section("Tools", tools, "tools")

    areas = load("body-areas.json")
    order = load("home.json").get("areaOrder", [])
    areas.sort(key=lambda a: order.index(a["id"]) if a["id"] in order else len(order))
    groups, in_area = [], set()
    for a in areas:
        arts = [("/" + slug.strip("/") + "/", manifest.get(slug.strip("/"), title)) for title, slug in a.get("articles", [])]
        arts = [x for x in arts if x[0] in locs]
        if arts:
            groups.append((a["label"], arts))
            in_area.update(u for u, _ in arts)
    leftover = [u for u in locs if u not in listed and u not in in_area and u not in {x for x, _ in ABOUT}]
    # Articles not listed under an area in body-areas.json go to their best-matching area (pain finder scoring)
    by_label = dict(groups)
    for u in list(leftover):
        name = manifest.get(u.strip("/"), title_of(u))
        hits = score(areas, name + " " + u.replace("-", " "))
        if hits:
            lab = hits[0]["label"]
            if lab not in by_label:
                by_label[lab] = []
                groups.append((lab, by_label[lab]))
            by_label[lab].append((u, name))
            in_area.add(u)
            leftover.remove(u)
    groups.sort(key=lambda g: next((i for i, a in enumerate(areas) if a["label"] == g[0]), len(areas)))
    if leftover:
        groups.append(("More articles", sorted(((u, manifest.get(u.strip("/"), title_of(u))) for u in leftover), key=lambda x: x[1].lower())))
    listed.update(in_area | set(leftover))
    about = ABOUT + [("/sitemap.xml", "XML sitemap (for search engines)")]
    listed.update(u for u, _ in ABOUT)

    missing = [u for u in locs if u not in listed]
    if missing:
        sys.exit(f"sitemap: pages not placed in any section: {missing}")

    def ul(items):
        return '<ul class="smap-list">' + "".join(f'<li><a href="{esc(u)}">{esc(n)}</a></li>' for u, n in items) + "</ul>"

    body = "".join(f'<section class="smap-sec" aria-labelledby="sm-{sid}"><h2 id="sm-{sid}">{esc(t)}</h2>{ul(items)}</section>'
                   for t, sid, items in sections)
    body += ('<section class="smap-sec smap-wide" aria-labelledby="sm-articles"><h2 id="sm-articles">Articles by body area</h2><div class="smap-areas">'
             + "".join(f'<div><h3>{esc(l)}</h3>{ul(items)}</div>' for l, items in groups) + "</div></section>")
    body += f'<section class="smap-sec" aria-labelledby="sm-about"><h2 id="sm-about">About achedbody</h2>{ul(about)}</section>'
    n_pages = len([u for u in locs if u not in SKIP])
    main = (f'  <h1>Sitemap</h1>\n  <p class="lede">All {n_pages} pages on achedbody: the body guides, tools and every article, grouped by where it hurts.</p>\n'
            f'  <div class="smap">{body}</div>\n')

    title, desc = "Sitemap: every achedbody guide, tool and article · achedbody", \
        "Every page on achedbody in one place: body guides, free training tools and every trigger point, stretching and foam rolling article, grouped by body area."
    page = B + "sitemap/"
    crumbs = [("Home", B), ("Sitemap", None)]
    css = (".smap{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:8px 32px}"
           ".smap-sec{margin:8px 0 24px}.smap-wide{grid-column:1/-1}"
           ".smap-areas{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:8px 32px}"
           ".smap h3{font:700 22px/1.15 var(--head-f);color:var(--head);margin:16px 0 6px}"
           ".smap-list{list-style:none;margin:0;padding:0}.smap-list li{padding:6px 0;border-bottom:1px solid var(--line);line-height:1.45}"
           ".smap-list a{text-decoration-color:var(--ember)}")
    _, toggle_js = T.parts(T.read_ref("tools-index.html"))[1:3]
    _, ver = T.build_css()
    ld = [ORG, {"@type": "WebPage", "@id": page + "#page", "name": "Sitemap", "url": page, "description": desc, "publisher": {"@id": B + "#org"}},
          T.crumbs_ld(crumbs)]
    out = (T.head(title, desc, page, B + "assets/tools/og/sitemap.jpg", "achedbody sitemap", ver, css, ld)
           + T.shell(main, toggle_js, crumbs, current=None) + "</body>\n</html>\n")
    out = T.relative_links(out)
    check(out, "sitemap")
    write("sitemap/index.html", out)
    print(f"sitemap/index.html: {n_pages} pages in {len(sections) + 2} sections, {len(groups)} article groups")


def load_manifest():
    import json
    m = json.load(open(os.path.join(ROOT, "assets/articles/manifest.json"), encoding="utf-8"))
    return {k: sentence(v["title"]) for k, v in m.items()}


def title_of(u):
    s = open(os.path.join(ROOT, u.strip("/"), "index.html"), encoding="utf-8").read()
    t = re.search(r"<title>(.*?)</title>", s, re.S).group(1)
    t = re.sub(r"\s*(-|\||·)\s*(The Ached Body|Ached Body|achedbody)\s*$", "", t).strip()
    return sentence(t)


def sentence(t):
    """Title Case (most words capitalized) -> sentence case, per the brand guide."""
    words = t.split()
    caps = [w for w in words[1:] if w[:1].isalpha()]
    if caps and sum(w[:1].isupper() for w in caps) / len(caps) > 0.6:
        t = " ".join([words[0]] + [w if w.isupper() and len(w) > 1 else w.lower() for w in words[1:]])
    return t


if __name__ == "__main__":
    build()
