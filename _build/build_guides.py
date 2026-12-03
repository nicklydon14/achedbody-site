#!/usr/bin/env python3
"""Build the "Fix your…" body guide pages from _build/body-guides.json.

Usage (run from the repo root):
  python3 _build/build_guides.py                   # rebuild all guide pages
  python3 _build/build_guides.py --refresh-videos  # pull the latest YouTube videos first

Adding a guide (e.g. ankles) is a data-only change: add an entry to body-guides.json
with a new "url", and the page is generated at that path. Article groups that are
empty are left out, along with their jump link.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ab_site import (area_cards, attach_videos, art_trigger, art_stretch, B, CHANNEL, ORG, PLAY, RINGS, esc, load, url, css, head_common, header, footer, body_sprite,
                     new_tabs, check, write, touch_sitemap, jsonld, refresh_videos, load_videos, videos_for, watch_url)

GROUPS = [
    ("trigger", "Trigger points", "Find the knots that cause tightness and referred pain, and release them."),
    ("stretch", "Stretch and roll", "Routines to loosen things up after hard sessions and keep them that way."),
    ("understand", "Understand it", "What's actually going on, so the fix makes sense."),
]


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def dot(x, y, big=True):
    r1, r2 = (13, 6) if big else (10, 4)
    return f'<circle cx="{x}" cy="{y}" r="{r1}" fill="#E2632B" opacity=".25"/><circle cx="{x}" cy="{y}" r="{r2}" fill="#E2632B"/>'


def hero_figure(g):
    dots = g["heroDots"]
    x0 = 10 if g["view"] == "front" else 190
    y0 = clamp(round(sum(d["y"] for d in dots) / len(dots)) - 105, 0, 220)
    hl = f'<path d="{g["heroHighlightPath"]}" fill="#F5C9B3" opacity=".55"/>' if g.get("heroHighlightPath") else ""
    # Highlight goes under the figure (its fill is see-through) so the contour lines stay on top
    return (f'<figure class="ab-ghero-fig"><svg viewBox="{x0} {y0} 160 210" role="img" aria-label="{esc(g["heroAlt"])}">'
            f'{hl}<use href="#ab-body"/>' + "".join(dot(d["x"], d["y"], i == 0) for i, d in enumerate(dots)) +
            f'</svg><figcaption>{esc(g["heroCaption"])}</figcaption></figure>')


def art_card(a):
    sx, sy = a["spot"]["x"], a["spot"]["y"]
    vb = f'{sx - 80} {clamp(sy - 45, 0, 340)} 160 90'
    return (f'<a class="ab-card ab-art" href="{esc(url(a["url"]))}">'
            f'<div class="ab-art-img"><svg viewBox="{vb}" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">'
            f'<use href="#ab-body"/><circle cx="{sx}" cy="{sy}" r="9" fill="#F5C9B3"/><circle cx="{sx}" cy="{sy}" r="3.5" fill="#E2632B"/></svg>'
            f'<span class="ab-art-label" aria-hidden="true">{esc(a["imageLabel"])}</span>{RINGS.format(s=26)}</div>'
            f'<div class="ab-art-body"><span class="ab-art-type">{esc(a["type"])}</span>'
            f'<h3>{esc(a["title"])}</h3><p>{esc(a["excerpt"])}</p></div></a>')


def video_card(v):
    short = bool(v.get("short"))
    img = f"https://i.ytimg.com/vi/{v['id']}/{'hqdefault' if short else 'mqdefault'}.jpg"
    return (f'<a class="ab-card ab-gvideo" href="{watch_url(v)}">'
            f'<div class="ab-thumb{" is-short" if short else ""}"><img src="{img}" width="320" height="180" loading="lazy" decoding="async" alt="">'
            f'<span class="ab-play">{PLAY.format(s=18)}</span></div>'
            f'<span class="ab-gvideo-title">{esc(v["title"])}</span>'
            + ('<span class="ab-gvideo-meta">Short</span>' if short else '') + '</a>')


def build(g, areas, videos, tpl, style):
    page = url(g["url"])
    label = g["label"]
    groups = [(k, t, s) for k, t, s in GROUPS if g["groups"].get(k)]

    jump = ['<a class="ab-pill" href="#fix">The 3-step fix</a>', '<a class="ab-pill" href="#videos">Videos</a>']
    jump += [f'<a class="ab-pill" href="#{k}">{t}</a>' for k, t, _ in groups]
    jump.append('<a class="ab-pill" href="#related">Could be coming from</a>')

    steps = "".join(
        f'<li class="ab-step"><span class="ab-step-n" aria-hidden="true">{i}</span><h3><span class="ab-sr">Step {i}: </span>{esc(s["title"])}</h3>'
        f'<p>{esc(s["text"])}</p><a class="ab-btn-pine" href="{esc(url(s["url"]))}">{esc(s["button"])}</a></li>'
        for i, s in enumerate(g["steps"], 1))

    vids = videos_for(g["id"], areas, videos)
    video_list = ('<div class="ab-gvideo-list">' + "".join(video_card(v) for v in vids) + '</div>') if vids else ""
    yt_search = CHANNEL + "/search?query=" + g["youtubeSearch"].replace(" ", "+")

    group_html = "".join(
        f'<section id="{k}" aria-labelledby="h-{k}"><div><h2 id="h-{k}">{t}</h2><p class="ab-sub">{s}</p></div>'
        f'<div class="ab-arts">' + "".join(art_card(a) for a in g["groups"][k]) + '</div></section>\n'
        for k, t, s in groups)

    related = "".join(
        f'<a class="ab-card ab-rel" href="{esc(url(r["url"]))}"><h3>{esc(r["label"])}</h3><p>{esc(r["why"])}</p></a>'
        for r in g["related"])

    flags = "".join(f"<li>{esc(f)}</li>" for f in g["redFlags"])
    seo = g["seo"]
    og = f'{B}assets/guides/og/{g["id"]}.jpg'

    crumbs = [("Home", B), ("Body guides", B + "body-guides/"), (label, page)]
    schema = jsonld([
        ORG,
        {"@type": "WebPage", "@id": page + "#webpage", "url": page, "name": seo["title"], "description": seo["description"],
         "isPartOf": {"@id": B + "#website"}, "publisher": {"@id": B + "#org"}, "inLanguage": "en",
         "primaryImageOfPage": {"@type": "ImageObject", "url": og}, "breadcrumb": {"@id": page + "#breadcrumb"}},
        {"@type": "BreadcrumbList", "@id": page + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(crumbs, 1)]},
    ])

    cta = g["bottomCta"]
    values = {
        "TITLE": esc(seo["title"]), "DESC": esc(seo["description"]), "CANONICAL": page, "OG_IMAGE": og,
        "OG_ALT": esc(g["heroAlt"]), "HEAD_COMMON": head_common("/"), "CSS": style, "JSONLD": schema,
        "HEADER": header("guides"), "FOOTER": footer(), "SPRITE": body_sprite(),
        "LABEL": esc(label), "EYEBROW": esc(g["eyebrow"]), "H1": esc(g["h1"]), "INTRO": esc(g["intro"]),
        "TAGS": "".join(f"<li>{esc(t)}</li>" for t in g["symptomTags"]),
        "CTA_URL": esc(url(g["primaryCta"]["url"])), "CTA_LABEL": esc(g["primaryCta"]["label"]),
        "HERO_FIG": hero_figure(g), "JUMP": "\n".join(jump), "STEPS": steps,
        "YT_SEARCH": esc(yt_search), "LABEL_LC": esc(label.lower()), "VIDEO_LIST": video_list,
        "GROUPS": group_html, "RELATED_INTRO": esc(g["relatedIntro"]), "RELATED": related, "FLAGS": flags,
        "TOOL_TITLE": esc(g["tool"]["title"]), "TOOL_TEXT": esc(g["tool"]["text"]),
        "BOTTOM_H": esc(cta["heading"]), "BOTTOM_TEXT": esc(cta["text"]), "BOTTOM_URL": esc(url(cta["url"])),
        "BOTTOM_BTN": esc(cta["button"]),
    }
    out = tpl
    for k, v in values.items():
        out = out.replace("{{" + k + "}}", v)
    out = new_tabs(out, page)
    rel = g["url"].strip("/") + "/index.html"
    check(out, rel)
    write(rel, out)
    return rel, len(vids), [k for k, _, _ in groups]


def build_index(data, areas, videos, style, order):
    """The /body-guides/ page: pillar guides plus every body area from the feet up."""
    cfg = data["index"]
    page = url(cfg["url"])
    attach_videos(areas, videos)
    live = [g for g in data["guides"]]
    dots = "".join(
        f'<circle cx="{a["x"]}" cy="{a["y"]}" r="11" fill="#E2632B" opacity="{.25 if a.get("hub") else .12}"/>'
        f'<circle cx="{a["x"]}" cy="{a["y"]}" r="5" fill="#E2632B" opacity="{1 if (a.get("hub") or a.get("articles")) else .5}"/>'
        for a in areas)
    seo = cfg["seo"]
    og = B + "assets/guides/og/body-guides.jpg"
    crumbs = [("Home", B), ("Body guides", page)]
    schema = jsonld([
        ORG,
        {"@type": "CollectionPage", "@id": page + "#webpage", "url": page, "name": seo["title"], "description": seo["description"],
         "isPartOf": {"@id": B + "#website"}, "publisher": {"@id": B + "#org"}, "inLanguage": "en",
         "primaryImageOfPage": {"@type": "ImageObject", "url": og}, "breadcrumb": {"@id": page + "#breadcrumb"},
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i, "name": g["h1"], "url": url(g["url"])} for i, g in enumerate(live, 1)]}},
        {"@type": "BreadcrumbList", "@id": page + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(crumbs, 1)]},
    ])
    soon = sum(1 for a in areas if not a.get("hub"))
    f, b = cfg["finder"], cfg["bottomCta"]
    values = {
        "TITLE": esc(seo["title"]), "DESC": esc(seo["description"]), "CANONICAL": page, "OG_IMAGE": og,
        "HEAD_COMMON": head_common("/"), "CSS": style, "JSONLD": schema, "HEADER": header("guides"), "FOOTER": footer(),
        "SPRITE": body_sprite(), "EYEBROW": esc(cfg["eyebrow"]), "H1": esc(cfg["h1"]), "INTRO": esc(cfg["intro"]),
        "COUNT": f"{len(live)} full guides, with {soon} more areas on the way.",
        "DOTS": dots, "ART_TRIGGER": art_trigger(), "ART_STRETCH": art_stretch(), "AREA_CARDS": area_cards(areas, order),
        "FINDER_H": esc(f["heading"]), "FINDER_TEXT": esc(f["text"]), "FINDER_BTN": esc(f["button"]), "FINDER_URL": esc(url(f["url"])),
        "BOTTOM_H": esc(b["heading"]), "BOTTOM_TEXT": esc(b["text"]), "BOTTOM_BTN": esc(b["button"]), "BOTTOM_URL": esc(url(b["url"])),
    }
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "body-guides.template.html"), encoding="utf-8") as fh:
        out = fh.read()
    for k, v in values.items():
        out = out.replace("{{" + k + "}}", v)
    out = new_tabs(out, page)
    rel = cfg["url"].strip("/") + "/index.html"
    check(out, rel)
    write(rel, out)
    print(f"{rel:42} {len(live)} guides, {len(areas)} area cards")
    return page


def main():
    if "--refresh-videos" in sys.argv:
        refresh_videos()
    data = load("body-guides.json")
    areas = load("body-areas.json")
    videos = load_videos()
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "guide.template.html"), encoding="utf-8") as f:
        tpl = f.read()
    style = css("ab-home.css", "ab-guide.css", "ab-theme.css", "ab-dark.css")
    pages = []
    for g in data["guides"]:
        rel, nv, groups = build(g, areas, videos, tpl, style)
        pages.append(url(g["url"]))
        print(f"{rel:42} videos: {nv}  groups: {', '.join(groups)}")
    pages.append(build_index(data, areas, videos, style, load("home.json").get("areaOrder", [])))
    touch_sitemap(pages)


if __name__ == "__main__":
    main()
