#!/usr/bin/env python3
"""Build the achedbody homepage (index.html) from the files in _build/.

Usage (run from the repo root):
  python3 _build/build_home.py                   # rebuild index.html from the data files
  python3 _build/build_home.py --refresh-videos  # also pull the latest videos from YouTube first

No third-party packages needed.
"""
import hashlib, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ab_site import (area_cards, attach_videos, art_trigger, art_stretch, B, HERE, ROOT, HALF, FRONTLINES, BACKLINES, PLAY, ORG, SOCIAL, esc, load, score, url, css as load_css,
                  head_common, header, footer, new_tabs, check, write, touch_sitemap, refresh_videos, load_videos)


def apply_flags(tpl, flags):
    def repl(m):
        return m.group(2) if flags.get(m.group(1)) else ""
    return re.sub(r"<!--if:(\w+)-->(.*?)<!--endif:\1-->\n?", repl, tpl, flags=re.S)


def main():
    cfg = load("home.json")
    areas = load("body-areas.json")
    if "--refresh-videos" in sys.argv:
        refresh_videos()
    videos = load_videos()
    channel = cfg["channel"]["url"]

    attach_videos(areas, videos)  # each area's newest matching video

    def soon(a):
        return not a.get("hub") and not a.get("articles")

    # Hotspots
    spots = []
    for a in areas:
        s = soon(a)
        spots.append(
            f'<button type="button" class="ab-hs{" is-soon" if s else ""}" data-area="{esc(a["id"])}" aria-pressed="false" '
            f'aria-label="{esc(a["label"] + (" (guide coming soon)" if s else ""))}" '
            f'style="left:{a["x"] / 360 * 100:.3f}%;top:{a["y"] / 430 * 100:.3f}%">'
            f'<b></b><i></i><span class="ab-tip" aria-hidden="true">{esc(a["label"])}<em>{"Guide coming soon" if s else "Tap for fixes"}</em></span></button>')

    cards = area_cards(areas, cfg.get("areaOrder", []))

    # Videos
    def thumb(v, size):
        if size == "large":
            return f"https://i.ytimg.com/vi/{v['id']}/{'maxresdefault' if v.get('maxres') else 'hqdefault'}.jpg"
        return f"https://i.ytimg.com/vi/{v['id']}/mqdefault.jpg"

    featured = small = ""
    latest = [v for v in videos if not v.get("short")]  # the homepage shows long-form videos only
    if latest:
        v = latest[0]
        featured = (f'<a class="ab-card ab-vfeat" href="https://www.youtube.com/watch?v={esc(v["id"])}">'
                    f'<div class="ab-thumb"><img src="{thumb(v, "large")}" width="1280" height="720" loading="lazy" decoding="async" alt="">'
                    f'<span class="ab-play">{PLAY.format(s=24)}</span></div>'
                    f'<span class="ab-vtag">{esc(v.get("area") or "New video")}</span><h3>{esc(v["title"])}</h3></a>')
        for v in latest[1:4]:
            small += (f'<a class="ab-card ab-vsmall" href="https://www.youtube.com/watch?v={esc(v["id"])}">'
                      f'<div class="ab-thumb"><img src="{thumb(v, "small")}" width="320" height="180" loading="lazy" decoding="async" alt="">'
                      f'<span class="ab-play">{PLAY.format(s=16)}</span></div>'
                      f'<span class="ab-vsmall-text"><span class="ab-vtag">{esc(v.get("area") or "Video")}</span>'
                      f'<span class="ab-vsmall-title">{esc(v["title"])}</span></span></a>\n')

    # Series races (currentRace is 1-based; set 0 for none)
    races = ""
    for i, r in enumerate(cfg["series"]["races"], 1):
        cur = i == cfg["series"].get("currentRace")
        races += (f'<div class="ab-race{" is-current" if cur else ""}"><div class="ab-race-meta">{esc(r["label"])}</div>'
                  f'<div class="ab-race-goal">{esc(r["goal"])}</div><div class="ab-race-meta">{esc(r["event"])}</div></div>\n')

    def tool_card(t):
        tl = cfg["tools"][t]
        icon = ('<svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="4" fill="#E2632B"/>'
                '<circle cx="16" cy="16" r="9" fill="none" stroke="#1F3A33" stroke-width="2"/><circle cx="16" cy="16" r="14" fill="none" stroke="#A8BFA3" stroke-width="2"/></svg>')
        body = f'<h3 class="ab-tool-name">{esc(tl["name"])}</h3><p class="ab-tool-desc">{esc(tl["desc"])}</p>'
        if tl.get("url"):  # live tool: the whole card links to its page
            return f'<a class="ab-tool ab-card" href="{esc(url(tl["url"]))}">{icon}{body}<span class="ab-tool-go">Open the tool</span></a>\n'
        return f'<div class="ab-tool">{icon}{body}<p class="ab-tool-soon">Coming soon</p></div>\n'
    tools = "".join(tool_card(t) for t in cfg["toolkitOrder"])

    offers = ""
    for o in cfg["services"]:
        price = f'<span class="ab-offer-price">{esc(o["price"])}</span>' if o.get("price") else ""
        offers += (f'<div class="ab-offer{" is-lead" if o.get("lead") else ""}"><h3 class="ab-offer-name">{esc(o["name"])}</h3>'
                   f'<p class="ab-offer-desc">{esc(o["desc"])}</p><div class="ab-offer-foot">{price}'
                   f'<a href="{esc(o["url"])}">{esc(o["cta"])}</a></div></div>\n')

    chips = "\n".join(f'<button class="ab-chip" type="button">{esc(c)}</button>' for c in cfg["chips"])

    data = {
        "channel": channel,
        "tools": cfg["tools"],
        "areas": [{k: a.get(k) for k in ("id", "label", "hub", "hubTitle", "kw", "related", "articles", "video", "tools")} for a in areas],
    }
    data_json = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    seo = cfg["seo"]
    jsonld = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "@id": B + "#website", "url": B, "name": "Ached Body", "alternateName": "achedbody",
             "publisher": {"@id": B + "#org"}, "inLanguage": "en"},
            ORG,
            {"@type": "WebPage", "@id": B + "#webpage", "url": B, "name": seo["title"], "description": seo["description"],
             "isPartOf": {"@id": B + "#website"}, "about": {"@id": B + "#org"},
             "primaryImageOfPage": {"@type": "ImageObject", "url": B + seo["ogImage"]}},
        ],
    }, ensure_ascii=False, separators=(",", ":"))

    css = load_css("ab-home.css", "ab-theme.css", "ab-dark.css")
    with open(os.path.join(ROOT, "assets/home/ab-home.js"), "rb") as f:
        version = hashlib.sha1(f.read()).hexdigest()[:8]
    with open(os.path.join(HERE, "home.template.html"), encoding="utf-8") as f:
        tpl = apply_flags(f.read(), cfg["flags"])

    out = tpl
    for key, val in {
        "TITLE": esc(seo["title"]), "DESC": esc(seo["description"]), "OG_IMAGE": seo["ogImage"],
        "CSS": css, "JSONLD": jsonld, "CHANNEL_URL": channel, "SUB_LINE": esc(cfg["channel"]["subscriberLine"]),
        "HALF": HALF, "FRONTLINES": FRONTLINES, "BACKLINES": BACKLINES,
        "HOTSPOTS": "\n".join(spots), "CHIPS": chips, "FEATURED": featured, "VIDEO_LIST": small,
        "AREA_CARDS": cards, "RACES": races, "TOOLS": tools, "OFFERS": offers,
        "SERIES_PHOTO": cfg["series"]["photo"], "SERIES_ALT": esc(cfg["series"]["photoAlt"]),
        "DATA": data_json, "VERSION": version, "ART_TRIGGER": art_trigger(), "ART_STRETCH": art_stretch(),
        "HEAD_COMMON": head_common(""), "HEADER": header(), "FOOTER": footer(),
    }.items():
        out = out.replace("{{" + key + "}}", val)

    out = new_tabs(out, B)
    check(out, "index.html")
    write("index.html", out)
    touch_sitemap([B])
    print(f"index.html built ({len(out) // 1024} KB), {len(areas)} areas, {len(videos)} videos")


if __name__ == "__main__":
    main()
