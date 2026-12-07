#!/usr/bin/env python3
"""Build /ultimate-stretch/ from Nick's copy (_build/stretch-source.html).

The copy is never rewritten: every paragraph, list, caption and heading comes through word for
word. This script only lays it out (area openers, stretch cards, galleries, video facades,
callouts, level steppers) and adds the UI labels the handoff allows.

    python3 _build/stretch_images.py            # after adding or changing photos
    python3 _build/build_stretch.py             # rebuild the page
    python3 _build/build_stretch.py --hero      # re-render the placeholder hero / share image
    python3 _build/build_stretch.py --refresh-videos   # re-fetch video titles and dates

Files: stretch.json (settings), ultimate-stretch-images.json (alt text, names),
stretch-videos.json (video titles/dates cache), ab-stretch.css, ../assets/stretch/ab-stretch.js.
Shared with the article template: ab-media.css (figures, rows, videos, lightbox) and ../assets/js/ab-media.js.
"""
import datetime, html as H, json, os, re, subprocess, sys, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ab_site import (B, ORG, ROOT, css, esc, footer, head_common, header, body_sprite, guide_menu, jsonld, load,
                     check, write, touch_sitemap, HALF)
from stretch_parse import parse, text_of
import tech_anims

# One builder, two pillar guides. --page picks the settings; the stretching guide is the default.
PAGES = {
    "stretch": {"cfg": "stretch.json", "source": "stretch-source.html", "img": "assets/stretch/img",
                "images": "ultimate-stretch-images.json", "videos": "stretch-videos.json"},
    "trigger": {"cfg": "trigger.json", "source": "trigger-source.html", "img": "assets/trigger/img",
                "images": "ultimate-trigger-images.json", "videos": "trigger-videos.json"},
}
KEY = sys.argv[sys.argv.index("--page") + 1] if "--page" in sys.argv else "stretch"
P = PAGES[KEY]
CFG = load(P["cfg"])
PAGE = B + CFG["url"]
OUT = CFG["url"] + "index.html"
IMG_DIR = "/" + P["img"] + "/"
MANIFEST = json.load(open(os.path.join(ROOT, P["img"], "manifest.json"), encoding="utf-8"))
META = load(P["images"]) if os.path.exists(os.path.join(HERE, P["images"])) else {}
VIDEO_CACHE = os.path.join(HERE, P["videos"])
# Labels (the stretching guide's are the defaults)
LBL = {"one": "stretch", "many": "stretches", "eyebrow": "Stretch", "chips": "Stretches in this section",
       "crumb": "Stretching", **CFG.get("labels", {})}
RELATED = CFG.get("related", {"label": "Pillar guide", "title": "The Ultimate Guide To Trigger Point Therapy",
                              "url": "ultimate-guide-to-trigger-point-therapy/"})


def count(n):
    return f'{n} {LBL["one"] if n == 1 else LBL["many"]}'

ICON_BULB = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
             '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.8.8 1 1.5 1 2.5h6c0-1 .2-1.7 1-2.5A6 6 0 0 0 12 3z"/></svg>')
ICON_WARN = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
             '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.5"/></svg>')
ICON_X = ('<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.5" aria-hidden="true">'
          '<path d="M6 6l12 12M18 6L6 18"/></svg>')
ICON_UP = ('<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
           '<path d="M12 19V5M5 12l7-7 7 7"/></svg>')
ICON_MOON = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
             '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>')
ICON_LIST = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
             '<path d="M4 6h16M4 12h10M4 18h6"/></svg>')
PLAY = '<svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z" fill="#2A1309"/></svg>'


def slug(t):
    t = H.unescape(t).lower().replace("&", "and").replace("’", "").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


# ---------- videos ----------

def video_meta(ids, refresh=False):
    cache = json.load(open(VIDEO_CACHE, encoding="utf-8")) if os.path.exists(VIDEO_CACHE) else {}
    ua = {"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US"}
    for vid in ids:
        if vid in cache and not refresh:
            continue
        m = {"id": vid}
        try:
            o = json.load(urllib.request.urlopen(urllib.request.Request(
                f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json", headers=ua), timeout=20))
            m["title"] = o["title"]
        except Exception as e:
            print(f"  video {vid}: no oEmbed ({e.__class__.__name__})")
        try:
            page = urllib.request.urlopen(urllib.request.Request(f"https://www.youtube.com/watch?v={vid}", headers=ua), timeout=25).read().decode("utf-8", "ignore")
            d = re.search(r'"uploadDate":"([^"]+)"', page)
            desc = re.search(r'"shortDescription":"((?:[^"\\]|\\.)*)"', page)
            if d:
                m["uploadDate"] = d.group(1)
            if desc:
                m["description"] = json.loads('"' + desc.group(1) + '"').strip()[:300]
        except Exception as e:
            print(f"  video {vid}: no watch page ({e.__class__.__name__})")
        cache[vid] = m
    with open(VIDEO_CACHE, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=1, ensure_ascii=False)
    return cache


# ---------- structure ----------

def structure(blocks):
    """Split blocks into intro + areas (H2) + stretches (H3) + subs (H4)."""
    intro, areas, closing = [], [], None
    cur_area = cur_card = cur_sub = None
    for b in blocks:
        if b["t"] == "h" and b["level"] == 1:
            continue
        if b["t"] == "h" and b["level"] == 2:
            if b["text"] == CFG.get("closing"):
                closing = {"title": b["text"], "blocks": []}
                cur_area = cur_card = cur_sub = None
                continue
            lead = CFG.get("leadSections", {}).get(b["text"])
            cur_area = {"title": b["text"], "pre": [], "cards": [], "lead": bool(lead), **(lead or CFG["areas"][b["text"]])}
            areas.append(cur_area)
            cur_card = cur_sub = None
            continue
        if b["t"] == "h" and b["level"] == 3 and cur_area:
            cur_card = {"title": b["text"], "blocks": [], "subs": []}
            cur_area["cards"].append(cur_card)
            cur_sub = None
            continue
        if b["t"] == "h" and b["level"] >= 4 and cur_card:
            cur_sub = {"title": b["text"], "blocks": []}
            cur_card["subs"].append(cur_sub)
            continue
        if closing is not None:
            closing["blocks"].append(b)
        elif cur_sub is not None:
            cur_sub["blocks"].append(b)
        elif cur_card is not None:
            cur_card["blocks"].append(b)
        elif cur_area is not None:
            cur_area["pre"].append(b)
        else:
            intro.append(b)
    # "Target Body Part" sat above the intro in the old layout: removed (handoff section 1)
    intro = [b for b in intro if not (b["t"] == "p" and text_of(b["html"]) == "Target Body Part")]
    return intro, areas, closing


def is_video_card(c):
    return c["title"].lower().endswith("videos")


def place_captioned_photos(area):
    """A photo whose caption is another stretch's name in the same area moves to that stretch (Feet)."""
    names = {c["title"].lower(): c for c in area["cards"]}
    for c in area["cards"]:
        keep = []
        for b in c["blocks"]:
            target = names.get((b.get("caption") or "").lower()) if b["t"] == "img" else None
            if target and target is not c:
                target["blocks"].insert(0, b)
            else:
                keep.append(b)
        c["blocks"] = keep


# ---------- rendering pieces ----------

def picture(src, alt, sizes, eager=False, cls=""):
    m = MANIFEST.get(src)
    if not m:
        return f'<img src="{esc(src)}" alt="{esc(alt)}" loading="lazy" decoding="async"{cls}>'
    name, ws = m["name"], m["widths"]
    w0 = ws[-1]
    h0 = round(m["h"] * w0 / m["w"])
    srcset = lambda ext: ", ".join(f"{IMG_DIR}{name}-{w}.{ext} {w}w" for w in ws)
    load_attr = ' fetchpriority="high"' if eager else ' loading="lazy"'
    return (f'<picture><source type="image/avif" srcset="{srcset("avif")}" sizes="{sizes}">'
            f'<img src="{IMG_DIR}{name}-{min(800, w0) if 800 in ws else w0}.jpg" srcset="{srcset("jpg")}" sizes="{sizes}" '
            f'width="{w0}" height="{h0}" alt="{esc(alt)}"{load_attr} decoding="async"{cls}></picture>')


def full_src(src):
    m = MANIFEST.get(src)
    return f'{IMG_DIR}{m["name"]}-{m["widths"][-1]}.jpg' if m else src


def alt_for(img):
    meta = META.get(img["src"]) or {}
    return meta.get("alt") or img.get("alt") or ""


def is_dont(img):
    """Bad-form photos, from the file name or the photo's original alt text (not captions, which can say "don't" about good form)."""
    t = (img["src"] + " " + (img.get("alt") or "")).lower()
    return bool(re.search(r"-bad\.|round-back|bad form|don'?t|don’t|incorrect", t))


def ratio(src):
    m = MANIFEST.get(src)
    return (m["w"] / m["h"]) if m else 0.8


def figure(img, sizes, cls="ab-fig", n=None, dont=False, eager=False):
    alt = alt_for(img)
    cap = img.get("caption")
    badge = ""
    if dont:
        badge = f'<span class="ab-dont-badge">{ICON_X}Don\'t</span>'
        cls += " ab-dont"
    elif n:
        badge = f'<span class="ab-n" aria-hidden="true">{n}</span>'
    style = f' style="--ar:{ratio(img["src"]):.3f}"'
    return (f'<figure class="{cls}"{style}>{badge}'
            f'<button type="button" data-full="{esc(full_src(img["src"]))}" data-alt="{esc(alt)}" data-cap="{esc(cap or "")}" aria-label="Enlarge photo: {esc(alt)}">'
            f'{picture(img["src"], alt, sizes, eager)}</button>'
            + (f'<figcaption>{esc(cap)}</figcaption>' if cap else "") + '</figure>')


def numbered(imgs):
    """Step numbers only when the photos are one sequence (file names like x-1, x-2, x-3)."""
    stems = {re.sub(r"[-_]?\d+$", "", os.path.splitext(os.path.basename(i["src"]))[0]) for i in imgs}
    return len(imgs) >= 2 and len(stems) == 1 and all(re.search(r"\d+\.\w+$", i["src"]) for i in imgs)


def gallery(imgs, force_numbers=False):
    if len(imgs) == 1:
        return figure(imgs[0], "(max-width: 600px) 100vw, 360px", "ab-fig ab-side")
    good = [i for i in imgs if not is_dont(i)]
    bad = [i for i in imgs if is_dont(i)]
    num = force_numbers or numbered(good)
    many = len(imgs) >= 4
    per = 760 // min(len(imgs), 4)
    sizes = f"(max-width: 600px) {'50vw' if many else '80vw'}, {per}px"
    figs = [figure(i, sizes, n=(k + 1 if num else None)) for k, i in enumerate(good)]
    figs += [figure(i, sizes, dont=True) for i in bad]
    swipe = not many
    rows, chunk = [], (4 if len(imgs) > 5 else len(imgs))
    # Long sets (the 9 side-arch photos) become rows of 3-4 on desktop
    if len(figs) > 5:
        chunk = 3 if len(figs) % 3 == 0 else 4
    for k in range(0, len(figs), chunk):
        rows.append(f'<div class="ab-row{" is-many" if many else ""}">' + "".join(figs[k:k + chunk]) + '</div>')
    counter = ('<div class="ab-row-count" aria-hidden="true"><div class="ab-dots"></div><span>Swipe · <span class="ab-row-n">1 of '
               f'{len(figs)}</span></span></div>') if swipe else ""
    return f'<div class="ab-row-wrap{" has-swipe" if swipe else ""}">' + "".join(rows) + counter + '</div>'


def video_facade(vid, meta):
    title = (meta.get(vid) or {}).get("title") or "Ached Body video"
    return (f'<figure class="ab-vid"><button type="button" class="ab-vid-btn" data-id="{vid}" data-title="{esc(title)}" aria-label="Play video: {esc(title)}">'
            f'<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async">'
            f'<span class="ab-vid-play">{PLAY}</span></button></figure>')


def paragraph(h):
    t = text_of(h)
    low = t.lower()
    if low.startswith("pro tip"):
        return f'<div class="ab-fix">{ICON_BULB}<p>{h}</p></div>'
    if low.startswith("common mistake"):
        return f'<div class="ab-warning"><p>{h}</p></div>'
    if low.startswith("p.s."):
        return f'<p class="ab-ps">{h}</p>'
    return f'<p>{h}</p>'


def lst(b):
    if b["tag"] == "ol":
        return '<ol class="ab-ol">' + "".join(f"<li><span>{i}</span></li>" for i in b["items"]) + '</ol>'
    return '<ul class="ab-ul">' + "".join(f"<li>{i}</li>" for i in b["items"]) + '</ul>'


LEVEL_INLINE = re.compile(r"<strong>\s*Level \d+:?\s*</strong>")
def lvl_num(label, k):
    m = re.search(r"Level (\d+)", re.sub(r"<[^>]+>", "", label))
    return m.group(1) if m else k


DASH = re.compile(r"^\s*[-–]\s?\S")
DASH_HTML = re.compile(r"(?<=>)\s*[-–]\s?|^\s*[-–]\s?")
LEVEL_ALONE = re.compile(r"^Level \d+( \(bonus\))?:?$")


def image_links(h):
    """Plain links to photo files (Downward Dog variations, the inner-thigh photo)."""
    out = []
    for href, words in re.findall(r'<a href="(/images/[^"]+\.(?:jpe?g|png|webp))"[^>]*>(.*?)</a>', h, re.I):
        meta = META.get(href) or {}
        out.append({"t": "img", "src": href, "alt": meta.get("alt") or text_of(words), "caption": None, "linked": True})
    return out


def lightbox_links(h):
    """Make links to photo files open the lightbox (still real links without JS)."""
    def fix(m):
        href = m.group(1)
        meta = META.get(href) or {}
        return (f'<a href="{esc(full_src(href))}" data-full="{esc(full_src(href))}" data-alt="{esc(meta.get("alt", ""))}" data-cap="">')
    return re.sub(r'<a href="(/images/[^"]+\.(?:jpe?g|png|webp))"[^>]*>', fix, h)


def flow(blocks, vmeta):
    """Render a card's blocks in order, grouping photos and videos and building level steppers."""
    # Photos linked from the copy are shown after their paragraph/list
    expanded = []
    for b in blocks:
        expanded.append(b)
        if b["t"] in ("p", "list"):
            linked = image_links(b["html"] if b["t"] == "p" else " ".join(b["items"]))
            expanded.extend(linked)
    blocks = expanded

    # Layout B: exactly one photo in the card goes first and sits beside the copy
    imgs = [b for b in blocks if b["t"] == "img"]
    if len(imgs) == 1 and not imgs[0].get("linked"):
        blocks = [imgs[0]] + [b for b in blocks if b is not imgs[0]]

    out, i = [], 0
    levels = None  # list of [label_html, [html...]]
    linked_run = all(b.get("linked") for b in imgs) and len(imgs) >= 3

    def close_levels():
        nonlocal levels
        if levels:
            items = "".join(
                f'<li><div class="ab-lv-rail"><span class="ab-lv-n" aria-hidden="true">{lvl_num(label, k)}</span><span class="ab-lv-line"></span></div>'
                f'<div class="ab-lv-body">{"".join(body)}</div></li>' for k, (label, body) in enumerate(levels, 1))
            out.append(f'<ol class="ab-levels">{items}</ol>')
        levels = None

    def emit(htm):
        if levels is not None:
            levels[-1][1].append(htm)
        else:
            out.append(htm)

    while i < len(blocks):
        b = blocks[i]
        if b["t"] == "img":
            run = [b]
            while i + 1 < len(blocks) and blocks[i + 1]["t"] == "img":
                i += 1
                run.append(blocks[i])
            emit(gallery(run, force_numbers=linked_run and all(r.get("linked") for r in run)))
        elif b["t"] == "video":
            run = [b["id"]]
            while i + 1 < len(blocks) and blocks[i + 1]["t"] == "video":
                i += 1
                run.append(blocks[i]["id"])
            emit('<div class="ab-vids">' + "".join(video_facade(v, vmeta) for v in run) + '</div>')
        elif b["t"] == "list":
            emit(lightbox_links(lst(b)))
        elif b["t"] == "p" and DASH.match(text_of(b["html"])) and i + 1 < len(blocks) \
                and blocks[i + 1]["t"] == "p" and DASH.match(text_of(blocks[i + 1]["html"])):
            # Lines typed as "-item" (the trigger point tools list) are a list: the dash becomes the bullet
            items = [b["html"]]
            while i + 1 < len(blocks) and blocks[i + 1]["t"] == "p" and DASH.match(text_of(blocks[i + 1]["html"])):
                i += 1
                items.append(blocks[i]["html"])
            emit('<ul class="ab-ul">' + "".join(f"<li>{DASH_HTML.sub('', x, count=1)}</li>" for x in items) + '</ul>')
        elif b["t"] == "p":
            h = lightbox_links(b["html"])
            t = text_of(h)
            if LEVEL_ALONE.match(t):                       # Lat Stretch: "Level 1" on its own line
                if levels is None:
                    levels = []
                levels.append([h, [f'<p class="ab-lv-label">{h}</p>']])
            elif LEVEL_INLINE.search(h):                   # Full Pigeon: "<strong>Level 1:</strong> text"
                parts = re.split(r"(?=<strong>\s*Level \d+:?\s*</strong>)", h)
                pre = parts[0].strip()
                if pre and levels is None:
                    out.append(paragraph(pre))
                if levels is None:
                    levels = []
                for part in parts[1:]:
                    part = re.sub(r"(<br>\s*)+$", "", part.strip())
                    levels.append([part, [f"<p>{part}</p>"]])
                # Full Pigeon's levels are single paragraphs: the stepper ends after the last one
                nxt = blocks[i + 1] if i + 1 < len(blocks) else None
                if not (nxt and nxt["t"] == "p" and LEVEL_INLINE.search(nxt["html"])):
                    close_levels()
            else:
                emit(paragraph(h))
        i += 1
    close_levels()
    return "\n".join(out)


TOOLS_RX = re.compile(r"^\s*Tools I like to use:?\s*", re.I)


def take_tools(blocks):
    """'Tools I like to use:' and its list (the next paragraph, or the same line) move into the area's opener card.
    The words stay as they are; the '…' line that separated them from the copy is a divider and is dropped."""
    out, tools, i = [], "", 0
    while i < len(blocks):
        b = blocks[i]
        if not tools and b["t"] == "p" and TOOLS_RX.match(text_of(b["html"])):
            rest = re.sub(r"^\s*(<(strong|b)>)?\s*Tools I like to use:?\s*(</(strong|b)>)?\s*", "", b["html"], flags=re.I).strip()
            j = i + 1
            if not text_of(rest):                     # the list is the next paragraph (an image may sit in between)
                while j < len(blocks) and blocks[j]["t"] == "img":
                    out.append(blocks[j])
                    j += 1
                if j < len(blocks) and blocks[j]["t"] == "p":
                    rest = blocks[j]["html"]
                    j += 1
            while j < len(blocks) and blocks[j]["t"] == "p" and text_of(blocks[j]["html"]) in ("…", "...", ""):
                j += 1
            tools = f'<p class="ab-tp-tools"><strong>Tools I like to use:</strong> {rest.strip()}</p>'
            i = j
            continue
        out.append(b)
        i += 1
    return tools, out


def lead_html(a, vmeta):
    """A guide section that isn't a body area (the trigger point basics and tools): heading, copy, then its parts as cards."""
    hid = "h-" + a["id"]
    out = [f'<section class="ab-sarea ab-lead-sec" id="{a["id"]}" data-short="{esc(a["short"])}" aria-labelledby="{hid}">',
           f'<h2 id="{hid}">{esc(a["title"])}{anchor(a["id"], a["title"])}</h2>']
    if a["pre"]:
        out.append(f'<div class="ab-flow">{flow(a["pre"], vmeta)}</div>')
    if a["cards"]:
        cards = []
        for c in a["cards"]:
            c["id"] = a["id"] + "-" + slug(c["title"])
            anim = CFG.get("leadAnims", {}).get(slug(c["title"]))
            cards.append(f'<section class="ab-lead-card" id="{c["id"]}" aria-labelledby="h-{c["id"]}"><h3 id="h-{c["id"]}">{esc(c["title"])}</h3>'
                         f'{tech_anims.svg(anim) if anim else ""}'
                         f'<div class="ab-flow">{flow(c["blocks"], vmeta)}</div></section>')
        out.append(f'<div class="ab-lead-grid">{"".join(cards)}</div>')
    out.append('</section>')
    return "\n".join(out)


def anchor(id_, label):
    return f'<a class="ab-anchor" href="#{id_}" aria-label="Link to {esc(label)}">#</a>'


def body_icon(spot, size_box=(110, 100), r=(16, 5)):
    x, y = spot
    w, h = size_box
    return (f'<svg viewBox="{x - w // 2} {max(0, y - h // 2)} {w} {h}" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">'
            f'<use href="#ab-body"/><circle cx="{x}" cy="{y}" r="{r[0]}" fill="#F5C9B3" opacity=".8"/><circle cx="{x}" cy="{y}" r="{r[1]}" fill="#E2632B"/></svg>')


def area_html(a, vmeta):
    cards = [c for c in a["cards"]]
    stretches = [c for c in cards if not is_video_card(c)]
    n = len(stretches)
    if a.get("lead"):
        return lead_html(a, vmeta), 0
    tools, pre_blocks = take_tools(a["pre"])
    # Opener image: the area's diagram (first photo above the first stretch, or the one set in the config), else the body figure
    region = next((b for b in pre_blocks if b["t"] == "img" and (not a.get("opener") or b["src"] == a["opener"])), None)
    pre = [b for b in pre_blocks if b is not region]
    if region:
        fig = f'<figure class="ab-opener-fig">{picture(region["src"], alt_for(region), "200px")}</figure>'
    else:
        fig = f'<figure class="ab-opener-fig">{body_icon(a["spot"], (150, 150), (22, 7))}</figure>'
    chips, k = [], 0
    for c in cards:
        cid = a["id"] + "-" + slug(c["title"])
        c["id"] = cid
        if is_video_card(c):
            chips.append(f'<li><a href="#{cid}">{esc(c["title"])}</a></li>')
        else:
            k += 1
            chips.append(f'<li><a href="#{cid}">{k} · {esc(c["title"])}</a></li>')
    guide = (f'<a class="ab-guide-link" href="{B}{a["guide"]}">Full {esc(a["short"].lower())} guide →</a>') if a.get("guide") else ""
    hid = "h-" + a["id"]
    out = [f'<section class="ab-sarea" id="{a["id"]}" data-short="{esc(a["short"])}" aria-labelledby="{hid}">',
           f'<div class="ab-opener">{fig}<div class="ab-opener-text">'
           f'<div class="ab-opener-meta"><span class="ab-tag">{esc(a["short"])}</span>{f"<span>{count(n)}</span>" if n else ""}</div>'
           f'<h2 id="{hid}">{esc(a["title"])}{anchor(a["id"], a["title"])}</h2>'
           + (f'<ul class="ab-chips-s" aria-label="{LBL["chips"]}">{"".join(chips)}</ul>' if chips else "")
           + tools + f'{guide}</div></div>']
    if pre:
        out.append(f'<div class="ab-flow">{flow(pre, vmeta)}</div>')
    k = 0
    for c in cards:
        eyebrow = ""
        if not is_video_card(c):
            k += 1
            eyebrow = f'<p class="ab-eyebrow-s">{LBL["eyebrow"]} {k} of {n} · {esc(a["short"])}</p>'
        subs = "".join(
            f'<section class="ab-svar" id="{c["id"]}-{slug(s["title"])}" aria-labelledby="h-{c["id"]}-{slug(s["title"])}">'
            f'<h4 id="h-{c["id"]}-{slug(s["title"])}">{esc(s["title"])}</h4><div class="ab-flow">{flow(s["blocks"], vmeta)}</div></section>'
            for s in c["subs"])
        body = flow(c["blocks"], vmeta)
        out.append(f'<section class="ab-scard" id="{c["id"]}" aria-labelledby="h-{c["id"]}">{eyebrow}'
                   f'<h3 id="h-{c["id"]}">{esc(c["title"])}{anchor(c["id"], c["title"])}</h3>'
                   + (f'<div class="ab-flow">{body}</div>' if body else "") + subs + '</section>')
    out.append('</section>')
    return "\n".join(out), n


def closing_html(c):
    kit = CFG["kit"]
    form = ""
    if kit.get("show") and kit.get("embed"):
        form = (f'<div class="ab-kit" data-tag="{esc(kit["tag"])}">{kit["embed"]}'
                f'<p class="ab-kit-privacy">Unsubscribe any time. <a href="{CFG["privacyUrl"]}">Privacy policy</a></p></div>')
    # Without the Kit form, the paragraph that points to "my email list below" is left out (Nick, 2026-12-06);
    # it comes back on its own once kit.show and kit.embed are set.
    paras = "".join(f'<p>{b["html"]}</p>' for b in c["blocks"]
                    if b["t"] == "p" and (form or "email list" not in text_of(b["html"])))
    return (f'<section class="ab-closing" id="{slug(c["title"])}" aria-labelledby="h-closing"><h2 id="h-closing">{esc(c["title"])}</h2>'
            f'{paras}{form}<a class="ab-btn-ghost" href="{CFG["mobilityPlanUrl"]}">Get a custom mobility plan · $99</a></section>')


def related_html():
    items = "".join(f'<li><a href="{B}{u.lstrip("/")}">{esc(l.replace("Fix your ", "").capitalize() if l.lower().startswith("fix your") else l)}'
                    f'<small>Body guide</small></a></li>' for u, l in guide_menu())
    return ('<section class="ab-rel-s" aria-labelledby="h-related"><h2 id="h-related">Related guides</h2>'
            f'<a class="ab-feature" href="{B}{RELATED["url"]}"><span><small>{esc(RELATED["label"])}</small>'
            f'<strong>{esc(RELATED["title"])}</strong></span><span aria-hidden="true">→</span></a>'
            f'<ul class="ab-rel-grid">{items}</ul></section>')


def render_hero():
    """Placeholder hero + share image (1200x630) until Nick shoots a photo."""
    sys.path.insert(0, HERE)
    from render_images import shot, FONTS, BODY_CSS
    from ab_site import RINGS
    spots = CFG["hero"].get("spots") or [(98, 148), (118, 234), (253, 252), (292, 208), (292, 322), (128, 84), (71, 386)]
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="12" fill="#E2632B" opacity=".25"/><circle cx="{x}" cy="{y}" r="5" fill="#E2632B"/>'
                   for x, y in spots)
    page = f'''<!doctype html><html><head><meta charset="utf-8">{FONTS}<style>
html,body{{margin:0;width:1200px;height:630px;background:#1F3A33;overflow:hidden}}{BODY_CSS}
svg.fig{{position:absolute;right:40px;top:20px;width:500px;height:590px;--b-fill:rgba(168,191,163,.12);--b-stroke:#A8BFA3;--b-sw:1.5;--b-lw:.9;--b-lo:.55}}
h1{{position:absolute;left:72px;top:150px;margin:0;font:700 88px/.98 'Barlow Condensed';color:#F4F1EA;max-width:620px;letter-spacing:.5px}}
p{{position:absolute;left:72px;top:72px;margin:0;font:500 22px 'Inter';color:#A8BFA3}}
.r{{position:absolute;left:72px;bottom:64px;display:flex;align-items:center;gap:14px;font:700 34px 'Barlow Condensed';color:#F4F1EA}}
</style></head><body>{body_sprite()}
<svg class="fig" viewBox="0 0 360 430">{'<use href="#ab-body"/>'}{dots}</svg>
<p>achedbody.com</p><h1>{esc(CFG["h1"])}</h1><div class="r">{RINGS.format(s=44)}ached body</div></body></html>'''
    tmp = tempfile.mkdtemp()
    png = os.path.join(tmp, "hero.png")
    shot(page, 1200, 630, png, tmp)
    out = os.path.join(ROOT, CFG["hero"]["image"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "82", png, "--out", out], check=True, capture_output=True)
    subprocess.run(["sips", "-s", "format", "avif", "-s", "formatOptions", "60", png, "--out", out[:-4] + ".avif"], check=True, capture_output=True)
    print("hero:", out)


def main():
    if "--hero" in sys.argv or not os.path.exists(os.path.join(ROOT, CFG["hero"]["image"])):
        render_hero()
    src = open(os.path.join(HERE, P["source"]), encoding="utf-8").read()
    blocks = parse(src)
    intro, areas, closing = structure(blocks)
    for a in areas:
        place_captioned_photos(a)
    vids = []
    for b in blocks:
        if b["t"] == "video" and b["id"] not in vids:
            vids.append(b["id"])
    vmeta = video_meta(vids, "--refresh-videos" in sys.argv)

    area_parts, total = [], 0
    for a in areas:
        h, n = area_html(a, vmeta)
        area_parts.append(h)
        a["n"] = n
        total += n
    leads = [a for a in areas if a.get("lead")]
    areas = [a for a in areas if not a.get("lead")]

    # Intro: first line as the lead paragraph
    intro_html = ""
    for k, b in enumerate(intro):
        if b["t"] == "p":
            intro_html += f'<p class="ab-lead">{b["html"]}</p>' if k == 0 else f'<p>{b["html"]}</p>'
    updated = datetime.date.fromisoformat(CFG["updated"])
    upd_label = updated.strftime("%B %-d, %Y")

    tiles = "".join(
        f'<li><a class="ab-tile" href="#{a["id"]}">{body_icon(a["spot"])}<span class="ab-tile-name">{esc(a["short"])}</span>'
        + (f'<span class="ab-tile-n">{count(a["n"])}</span>' if a["n"] else "") + '</a></li>' for a in areas)
    toc = "".join(f'<a href="#{a["id"]}" data-area="{a["id"]}">{esc(a["short"])}</a>' for a in leads + areas)
    sheet = "".join(f'<li><a href="#{a["id"]}" data-area="{a["id"]}">{esc(a["short"])}<small>{a["n"] or ""}</small></a></li>' for a in leads + areas)

    disclaimer = re.search(r'<p class="ab-disclaimer">(.*?)</p>', footer()).group(1)
    hero_img = CFG["hero"]["image"]
    hero = (f'<figure class="ab-s-hero-fig"><picture><source type="image/avif" srcset="/{hero_img[:-4]}.avif">'
            f'<img src="/{hero_img}" width="1200" height="630" alt="{esc(CFG["hero"]["alt"])}" fetchpriority="high" decoding="async"></picture></figure>')

    head = header()   # shared header, with the site's sun/moon theme switch

    og = B + hero_img
    crumbs = [("Home", B), ("Guides", B + "body-guides/"), (LBL["crumb"], PAGE)]
    graph = [ORG,
             {"@type": "Article", "@id": PAGE + "#article", "headline": CFG["h1"], "description": CFG["seo"]["description"],
              "author": {"@type": "Person", "name": CFG["author"], "url": B + "about/"}, "publisher": {"@id": B + "#org"},
              "dateModified": CFG["updated"], "image": og, "mainEntityOfPage": PAGE, "inLanguage": "en"},
             {"@type": "BreadcrumbList", "@id": PAGE + "#breadcrumb", "itemListElement": [
                 {"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(crumbs, 1)]}]
    if CFG.get("datePublished"):
        graph[1]["datePublished"] = CFG["datePublished"]
    for v in vids:
        m = vmeta.get(v) or {}
        if not m.get("title") or not m.get("uploadDate"):
            continue
        graph.append({"@type": "VideoObject", "name": m["title"], "description": m.get("description") or m["title"],
                      "thumbnailUrl": f"https://i.ytimg.com/vi/{v}/hqdefault.jpg", "uploadDate": m["uploadDate"],
                      "embedUrl": f"https://www.youtube-nocookie.com/embed/{v}", "contentUrl": f"https://www.youtube.com/shorts/{v}"})

    style = css("ab-home.css", "ab-guide.css", "ab-media.css", "ab-stretch.css")
    seo = CFG["seo"]
    out = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(seo["title"])}</title>
<meta name="description" content="{esc(seo["description"])}">
<link rel="canonical" href="{PAGE}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Ached Body">
<meta property="og:title" content="{esc(seo["title"])}">
<meta property="og:description" content="{esc(seo["description"])}">
<meta property="og:url" content="{PAGE}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(CFG["hero"]["alt"])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{og}">
{head_common("/")}
<link rel="preload" as="image" href="/{hero_img[:-4]}.avif" type="image/avif">
<style>{style}</style>
<script>document.documentElement.className+=' js'</script>
<script type="application/ld+json">{jsonld(graph)}</script>
</head>
<body class="ab-home ab-pg">
{body_sprite()}
{head}
<div class="ab-progress" aria-hidden="true"><span></span></div>
<main id="main">
<div class="ab-wrap ab-s-top">
<nav class="ab-crumbs" aria-label="Breadcrumb"><ol>
<li><a href="{B}">Home</a></li><li><a href="{B}body-guides/">Guides</a></li><li><span aria-current="page">{esc(LBL["crumb"])}</span></li>
</ol></nav>
<section class="ab-s-hero" aria-labelledby="ab-h1">
<div class="ab-s-hero-text">
<ul class="ab-tags" aria-label="In this guide"><li>{count(total)}</li><li>{len(areas)} body areas</li></ul>
<h1 id="ab-h1">{esc(CFG["h1"])}</h1>
<div class="ab-byline"><span class="ab-byline-av" aria-hidden="true">{esc(CFG["authorInitials"])}</span><div><strong>By {esc(CFG["author"])}</strong><span>Updated <time datetime="{CFG["updated"]}">{upd_label}</time></span></div></div>
<div class="ab-s-intro">{intro_html}</div>
</div>
{hero}
</section>
<aside class="ab-warning ab-s-disclaimer" aria-label="Before you start"><p class="ab-callout-title">{ICON_WARN}Before you start</p><p>{disclaimer}</p></aside>
<section class="ab-s-grid" aria-labelledby="h-areas">
<div class="ab-s-grid-head"><h2 id="h-areas">Pick a body area</h2></div>
<ul class="ab-tiles">{tiles}</ul>
</section>
</div>
<div class="ab-wrap ab-s-body">
<nav class="ab-toc" aria-label="On this page"><p class="ab-toc-title">On this page</p>{toc}<a class="ab-top-link" href="#main">{ICON_UP}Back to top</a></nav>
<article class="ab-s-article">
{chr(10).join(area_parts)}
{closing_html(closing) if closing else ""}
{related_html()}
</article>
</div>
</main>
<button class="ab-jumpbtn is-hidden" type="button" aria-haspopup="dialog" aria-expanded="false">{ICON_LIST}<span>Jump to area<span class="ab-jump-sep"> · </span><span class="ab-jump-cur"></span></span></button>
<dialog class="ab-sheet" aria-label="Jump to area"><div class="ab-sheet-head"><p>Jump to area</p><button class="ab-x" type="button" aria-label="Close">{ICON_X}</button></div><ul>{sheet}</ul></dialog>
<dialog class="ab-lightbox" aria-label="Photo"><figure><img src="data:," alt=""><figcaption></figcaption></figure>
<div class="ab-lb-nav"><button class="ab-lb-prev" type="button" aria-label="Previous photo">‹</button><button class="ab-lb-close" type="button" aria-label="Close">{ICON_X}</button><button class="ab-lb-next" type="button" aria-label="Next photo">›</button></div></dialog>
{footer()}
<script src="/assets/js/ab-media.js" defer></script>
<script src="/assets/stretch/ab-stretch.js" defer></script>
</body>
</html>
'''
    # Site links in the page body become root-relative; the head keeps absolute canonical/og URLs
    head_part, body_part = out.split("<body", 1)
    out = head_part + "<body" + body_part.replace(f'href="{B}', 'href="/')
    check(out, OUT)
    write(OUT, out)
    touch_sitemap([PAGE])
    print(f"{OUT}: {len(areas)} areas, {count(total)}, {len(vids)} videos, {len(out) // 1024} KB")


if __name__ == "__main__":
    main()
