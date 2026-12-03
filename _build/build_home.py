#!/usr/bin/env python3
"""Build the achedbody homepage (index.html) from the files in _build/.

Usage (run from the repo root):
  python3 _build/build_home.py                   # rebuild index.html from the data files
  python3 _build/build_home.py --refresh-videos  # also pull the latest videos from the YouTube RSS feed first

No third-party packages needed.
"""
import datetime, hashlib, html, json, math, os, re, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
B = "https://achedbody.com/"

# Body figure paths from the approved design. Copy exactly; do not edit by hand.
HALF = 'M90 14 C102 14 108 24 108 36 C108 46 104 54 98 58 L98 66 C104 70 112 72 120 74 C132 76 140 84 141 96 C143 112 144 124 145 136 C147 150 149 166 150 180 C151 192 152 200 150 208 C152 218 150 226 146 228 C141 229 139 222 140 212 C140 204 139 196 138 188 C135 172 133 156 132 142 C131 130 130 120 128 110 C127 104 126 102 125 104 C125 118 124 132 121 146 C119 158 120 170 124 182 C128 196 129 212 128 226 C127 246 124 266 121 282 C120 292 121 300 122 310 C124 326 122 344 118 360 C116 372 115 384 116 392 C120 398 126 404 124 408 C118 410 106 410 100 408 C99 400 100 392 100 386 C99 372 98 356 99 342 C100 326 100 312 100 300 C100 292 99 286 99 280 C98 262 97 244 96 228 C95 216 93 206 90 202'
FRONTLINES = 'M90 92 C100 90 112 90 122 96 C120 106 110 112 96 112 C93 112 91 110 90 108 M90 130 C96 129 102 129 106 131 M90 146 C96 145 102 145 106 147 M90 162 C96 161 102 161 105 163 M106 114 C108 140 108 162 104 184 C100 192 95 198 90 202 M126 80 C132 92 134 104 132 114 M130 118 C138 126 139 140 135 150 M100 248 C104 262 108 272 106 282 M112 206 C113 230 113 252 110 274 M124 220 C122 244 120 262 116 278 M104 288 C104 282 116 282 116 288 C116 296 104 296 104 288 M112 302 C114 330 112 356 108 378 M100 300 C104 312 104 328 101 344'
BACKLINES = 'M90 66 C100 72 112 74 122 78 M90 112 C100 96 108 86 120 78 M100 92 C110 90 118 96 118 106 C114 116 104 118 100 112 C98 104 98 96 100 92 M122 108 C118 132 108 150 92 160 M96 162 C100 170 100 178 96 186 M90 196 C96 184 112 182 122 190 C126 204 120 218 106 222 C98 222 92 216 90 212 M108 226 C109 246 108 266 106 280 M100 288 C106 292 114 292 120 288 M100 300 C104 316 108 326 110 340 M120 302 C122 318 118 332 112 342 M110 344 C110 360 110 374 108 390 M126 80 C132 92 134 104 132 114'

STOP = {'the', 'and', 'pain', 'when', 'after', 'my', 'sore', 'tight', 'hurts', 'running', 'run', 'side', 'with', 'from', 'on'}
PLAY = '<svg width="{s}" height="{s}" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5 L19 12 L8 19 Z" fill="#1F3A33"/></svg>'


def esc(s):
    return html.escape(str(s), quote=True)


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def score(areas, text):
    """Same scoring as the pain finder in ab-home.js."""
    q = text.lower().strip()
    words = [w for w in re.split(r"[^a-z']+", q) if len(w) > 2 and w not in STOP]
    out = []
    for a in areas:
        s = 0
        for k in a["kw"]:
            if " " in k and k in q:
                s += 3
            for w in words:
                if k == w:
                    s += 2
                elif k.startswith(w) and len(w) > 3:
                    s += 1
        if s > 0:
            out.append((s, a))
    out.sort(key=lambda x: -x[0])
    return [a for _, a in out]


def refresh_videos(channel_id):
    url = "https://www.youtube.com/feeds/videos.xml?channel_id=" + channel_id
    xml = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read().decode("utf-8")
    vids = []
    for e in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
        vid = re.search(r"<yt:videoId>(.*?)<", e).group(1)
        vids.append({
            "id": vid,
            "title": html.unescape(re.search(r"<title>(.*?)<", e).group(1)).replace("\ufffc", "").strip(),
            "published": re.search(r"<published>(.*?)<", e).group(1)[:10],
            "maxres": thumb_ok(vid),
        })
    with open(os.path.join(HERE, "videos.json"), "w", encoding="utf-8") as f:
        json.dump(vids, f, indent=2, ensure_ascii=False)
    print(f"videos.json: {len(vids)} videos, newest '{vids[0]['title']}'")


def thumb_ok(vid):
    try:
        req = urllib.request.Request(f"https://i.ytimg.com/vi/{vid}/maxresdefault.jpg", method="HEAD")
        return urllib.request.urlopen(req, timeout=10).status == 200
    except Exception:
        return False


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
        refresh_videos(cfg["channel"]["id"])
    videos = load("videos.json") if os.path.exists(os.path.join(HERE, "videos.json")) else []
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
    if videos:
        v = videos[0]
        featured = (f'<a class="ab-card ab-vfeat" href="https://www.youtube.com/watch?v={esc(v["id"])}">'
                    f'<div class="ab-thumb"><img src="{thumb(v, "large")}" width="1280" height="720" loading="lazy" decoding="async" alt="">'
                    f'<span class="ab-play">{PLAY.format(s=24)}</span></div>'
                    f'<span class="ab-vtag">{esc(v.get("area") or "New video")}</span><h3>{esc(v["title"])}</h3></a>')
        for v in videos[1:4]:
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
            {"@type": "Organization", "@id": B + "#org", "name": "Ached Body", "url": B,
             "logo": {"@type": "ImageObject", "url": B + "assets/brand/logo-512.png", "width": 512, "height": 512},
             "sameAs": [channel, "https://www.instagram.com/theachedbody/", "https://www.facebook.com/people/The-Ached-Body/61567178751418/"]},
            {"@type": "WebPage", "@id": B + "#webpage", "url": B, "name": seo["title"], "description": seo["description"],
             "isPartOf": {"@id": B + "#website"}, "about": {"@id": B + "#org"},
             "primaryImageOfPage": {"@type": "ImageObject", "url": B + seo["ogImage"]}},
        ],
    }, ensure_ascii=False, separators=(",", ":"))

    with open(os.path.join(HERE, "ab-home.css"), encoding="utf-8") as f:
        css = re.sub(r"\n\s*", "", re.sub(r"/\*.*?\*/", "", f.read(), flags=re.S))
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
    }.items():
        out = out.replace("{{" + key + "}}", val)

    # Every link opens in a new tab, except the logo/home links and jumps within this page
    def new_tab(m):
        tag = m.group(0)
        href = re.search(r'href="([^"]*)"', tag).group(1)
        if href in ("https://achedbody.com/", "#main") or "#tools" in href or "target=" in tag:
            return tag
        return tag[:-1] + ' target="_blank" rel="noopener">'
    out = re.sub(r"<a\s[^>]*>", new_tab, out)

    left = re.findall(r"\{\{\w+\}\}", out)
    if left:
        sys.exit(f"Unfilled placeholders: {left}")
    if re.search(r"\[[A-Z][A-Za-z ]+\]", re.sub(r"<script.*?</script>|<style.*?</style>", "", out, flags=re.S)):
        sys.exit("A bracketed placeholder like [YOUR PRICE] is still in the page")

    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(out)

    # Keep the homepage's sitemap date current
    sm = os.path.join(ROOT, "sitemap.xml")
    with open(sm, encoding="utf-8") as f:
        xml = f.read()
    today = datetime.date.today().isoformat()
    xml = re.sub(r"(<loc>https://achedbody\.com/</loc>\s*<lastmod>)[^<]*", r"\g<1>" + today, xml)
    with open(sm, "w", encoding="utf-8") as f:
        f.write(xml)
    print(f"index.html built ({len(out) // 1024} KB), {len(areas)} areas, {len(videos)} videos")


if __name__ == "__main__":
    main()
