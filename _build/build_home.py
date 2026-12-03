#!/usr/bin/env python3
"""Build the achedbody homepage (index.html) from the files in _build/.

Usage (run from the repo root):
  python3 _build/build_home.py                   # rebuild index.html from the data files
  python3 _build/build_home.py --refresh-videos  # also pull the latest videos from YouTube first

No third-party packages needed.
"""
import hashlib, json, math, os, re, sys, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ab_site import (B, HERE, ROOT, HALF, FRONTLINES, BACKLINES, PLAY, ORG, SOCIAL, esc, load, score, css as load_css,
                  head_common, header, footer, new_tabs, check, write, touch_sitemap, refresh_videos, load_videos)


def fibers(width, height, n, top, bottom, warp, taper_min):
    """Parallel muscle-fibre lines in a spindle shape. warp(x, i) pushes a line down at x."""
    cy = (top + bottom) / 2
    lines = []
    for i in range(n):
        base = top + (bottom - top) * i / (n - 1)
        pts = []
        for x in range(0, width + 1, 6):
            t = x / width
            taper = taper_min + (1 - taper_min) * math.sin(math.pi * t) ** 0.7
            y = cy + (base - cy) * taper + warp(x, i)
            pts.append(f"{x} {y:.1f}")
        lines.append("M" + " L".join(pts))
    return f'<path d="{" ".join(lines)}" fill="none" stroke="#A8BFA3" stroke-width="1.3" stroke-linecap="round" opacity=".55"/>'


def art_trigger():
    """Muscle striations with a ball pressing in: the fibres dip under the ball."""
    W, H, bx, n, r = 320, 180, 190, 11, 30
    def warp(x, i):
        return 26 * (1 - i / (n - 1)) ** 1.4 * math.exp(-((x - bx) / 46) ** 2)
    lines = fibers(W, H, n, 58, 150, warp, 0.25)
    taper = 0.25 + 0.75 * math.sin(math.pi * bx / W) ** 0.7
    cy = 104 + (58 - 104) * taper + warp(bx, 0)  # top fibre right under the ball
    ball_y = cy - r + 2
    return (f'<svg class="ab-pillar-art" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet" aria-hidden="true" focusable="false">{lines}'
            f'<ellipse cx="{bx}" cy="{cy + 6:.1f}" rx="44" ry="16" fill="#E2632B" opacity=".22"/>'
            f'<circle cx="{bx}" cy="{ball_y:.1f}" r="{r}" fill="#F4F1EA" opacity=".92"/>'
            f'<path d="M{bx - 17} {ball_y - 12:.1f} A{r - 8} {r - 8} 0 0 1 {bx + 10} {ball_y - 19:.1f}" fill="none" stroke="#A8BFA3" stroke-width="2" stroke-linecap="round" opacity=".7"/>'
            f'<circle cx="{bx}" cy="{cy + 4:.1f}" r="4" fill="#E2632B"/></svg>')


def art_stretch():
    """The same fibres drawn long and straight, pulled out at both ends."""
    W, H = 280, 180
    lines = fibers(W, H, 10, 66, 126, lambda x, i: 0, 0.1)
    arrow = lambda x, d: (f'<path d="M{x} 96 L{x + 26 * d} 96 M{x + 26 * d - 9 * d} 88 L{x + 26 * d} 96 L{x + 26 * d - 9 * d} 104" '
                          f'fill="none" stroke="#A8BFA3" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
    ghost = '<path d="M75 96 C100 40 180 40 205 96 C180 152 100 152 75 96 Z" fill="none" stroke="#A8BFA3" stroke-width="1.2" stroke-dasharray="3 5" opacity=".5"/>'
    return (f'<svg class="ab-pillar-art" viewBox="-40 0 {W + 80} {H}" preserveAspectRatio="xMidYMid meet" aria-hidden="true" focusable="false">'
            f'{ghost}{lines}{arrow(-6, -1)}{arrow(W + 6, 1)}</svg>')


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

    # Attach each area's newest matching video
    for v in videos:
        hits = score(areas, v["title"])
        v["area"] = hits[0]["label"] if hits else None
        if hits and not hits[0].get("video"):
            hits[0]["video"] = {"id": v["id"], "title": v["title"]}

    def soon(a):
        return not a.get("hub") and not a.get("articles")

    def area_url(a):
        if a.get("hub"):
            return B + a["hub"]
        if a.get("articles"):
            return B + a["articles"][0][1]
        if a.get("video"):
            return "https://www.youtube.com/watch?v=" + a["video"]["id"]
        return channel + "/search?query=" + urllib.request.quote(a["label"].split(" and ")[0].lower())

    # Hotspots
    spots = []
    for a in areas:
        s = soon(a)
        spots.append(
            f'<button type="button" class="ab-hs{" is-soon" if s else ""}" data-area="{esc(a["id"])}" aria-pressed="false" '
            f'aria-label="{esc(a["label"] + (" (guide coming soon)" if s else ""))}" '
            f'style="left:{a["x"] / 360 * 100:.3f}%;top:{a["y"] / 430 * 100:.3f}%">'
            f'<b></b><i></i><span class="ab-tip" aria-hidden="true">{esc(a["label"])}<em>{"Guide coming soon" if s else "Tap for fixes"}</em></span></button>')

    # Area cards: from the feet up (home.json areaOrder); any area not listed goes last
    order = cfg.get("areaOrder", [])
    def rank(a):
        return order.index(a["id"]) if a["id"] in order else len(order)
    cards = []
    for a in sorted(areas, key=rank):
        s = soon(a)
        x, y = a["x"], a["y"]
        cards.append(
            f'<a class="ab-card ab-area{" is-soon" if s else ""}" href="{esc(area_url(a))}">'
            f'<svg viewBox="{x - 55} {y - 50} 110 100" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">'
            f'<use href="#ab-body"/><circle cx="{x}" cy="{y}" r="16" fill="#F5C9B3" opacity=".8"/><circle cx="{x}" cy="{y}" r="5" fill="#E2632B"/></svg>'
            f'<span class="ab-area-name">{esc(a["label"])}</span><span class="ab-area-blurb">{esc(a["blurb"])}</span>'
            + ('<span class="ab-soon">Coming soon</span>' if s else '') + '</a>')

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

    tools = "".join(
        f'<div class="ab-tool"><svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="4" fill="#E2632B"/>'
        f'<circle cx="16" cy="16" r="9" fill="none" stroke="#1F3A33" stroke-width="2"/><circle cx="16" cy="16" r="14" fill="none" stroke="#A8BFA3" stroke-width="2"/></svg>'
        f'<h3 class="ab-tool-name">{esc(cfg["tools"][t]["name"])}</h3><p class="ab-tool-desc">{esc(cfg["tools"][t]["desc"])}</p>'
        f'<p class="ab-tool-soon">Coming soon</p></div>\n' for t in cfg["toolkitOrder"])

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

    css = load_css("ab-home.css")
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
        "AREA_CARDS": "\n".join(cards), "RACES": races, "TOOLS": tools, "OFFERS": offers,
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
