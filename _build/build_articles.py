#!/usr/bin/env python3
"""Build article pages from the article template (ARTICLE_TEMPLATE_HANDOFF.md).

Usage (repo root):
    python3 _build/build_articles.py                   # rebuild every article listed in articles.json
    python3 _build/build_articles.py --refresh-videos  # re-fetch video titles, dates and Short/long-form

Files:
    articles.json               which articles use the template, their body guide, type, hero, alt text, fixes and flags
    article-source/<slug>.html  Nick's original article body, copied verbatim from the old page. His words live here.
    article-videos.json         one shared title/date/Short record per YouTube ID, so a video has the same title everywhere
    ab-article.css              template styles; ab-media.css holds the figures, Shorts and lightbox shared with the pillars
    body-guides.json            breadcrumb, tags, rail card, "Keep going" cards and bottom CTA come from the article's guide
Output:
    <slug>/index.html, assets/css/ab-article.css (shared stylesheet), _build/qa/reports/articles.md (fix and flag list)

The template only changes how an article looks. Text stays word for word; the only edits are the mechanical fixes
in articles.json ("fixes") plus the automatic ones this script logs: the title H1 and date line move into the
template header, the second H1 becomes an H2, the old title-card hero image is replaced by the line-art hero
(Nick, 2026-12-06: it repeated the title; better images may come later), empty paragraphs and
trailing line breaks inside list items are dropped, achedbody.com links become root-relative.
"""
import datetime, hashlib, html as H, json, math, os, re, sys, urllib.request
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ab_site import (B, CHANNEL, HERE, ROOT, ORG, body_sprite, check, css, esc, footer, head_common, header, jsonld,
                     load, write)
from build_guides import art_card, clamp, dot

CFG = load("articles.json")
GUIDES = {g["id"]: g for g in load("body-guides.json")["guides"]}
VIDEO_CACHE = os.path.join(HERE, "article-videos.json")
VMETA = {}  # filled in main(): video titles for split_embeds
REPORT = os.path.join(HERE, "qa", "reports", "articles.md")
PLAY = '<svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z" fill="#2A1309"/></svg>'
YT = re.compile(r"(?:youtube(?:-nocookie)?\.com/(?:embed/|shorts/|watch\?v=)|youtu\.be/)([\w-]{11})")


# ---------- videos ----------

def video_meta(ids, refresh=False):
    """Title (oEmbed), upload date and description (watch page), and Short vs long-form (/shorts/ URL answers 200)."""
    cache = json.load(open(VIDEO_CACHE, encoding="utf-8")) if os.path.exists(VIDEO_CACHE) else {}
    ua = {"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US"}

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None
    opener = urllib.request.build_opener(NoRedirect)
    changed = False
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
            m["short"] = opener.open(urllib.request.Request(f"https://www.youtube.com/shorts/{vid}", headers=ua), timeout=20).status == 200
        except urllib.error.HTTPError as e:
            m["short"] = False if e.code in (301, 302, 303, 307, 308) else None
        except Exception as e:
            print(f"  video {vid}: Short check failed ({e.__class__.__name__})")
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
        changed = True
    if changed:
        with open(VIDEO_CACHE, "w", encoding="utf-8") as f:
            json.dump(dict(sorted(cache.items())), f, indent=1, ensure_ascii=False)
            f.write("\n")
    return cache


# ---------- parsing the original body ----------

class Blocks(HTMLParser):
    """Split HTML into its top-level elements, keeping each one's exact source text."""
    VOID = {"br", "img", "hr", "input", "meta", "link", "source", "wbr"}

    def __init__(self, src):
        super().__init__(convert_charrefs=False)
        self.src, self.depth, self.out, self.start, self.tag = src, 0, [], None, None
        lines = src.split("\n")
        self.offsets = [0]
        for line in lines:
            self.offsets.append(self.offsets[-1] + len(line) + 1)
        self.feed(src)
        self.close()

    def pos(self):
        line, col = self.getpos()
        return self.offsets[line - 1] + col

    def handle_starttag(self, tag, attrs):
        if self.depth == 0:
            self.start, self.tag, self.attrs = self.pos(), tag, dict(attrs)
            if tag in self.VOID:
                end = self.src.index(">", self.start) + 1
                self.out.append((tag, self.attrs, self.src[self.start:end]))
                return
        if tag not in self.VOID:
            self.depth += 1

    def handle_startendtag(self, tag, attrs):
        if self.depth == 0:
            s = self.pos()
            self.out.append((tag, dict(attrs), self.src[s:self.src.index(">", s) + 1]))

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        self.depth -= 1
        if self.depth == 0:
            end = self.src.index(">", self.pos()) + 1
            self.out.append((self.tag, self.attrs, self.src[self.start:end]))


def blocks(src):
    return Blocks(src).out


def inner(outer):
    return outer[outer.index(">") + 1:outer.rindex("<")]


def text(h):
    return H.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))).strip()


def slugify(t):
    t = text(t).lower().replace("&", "and").replace("’", "").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def clean_inline(h):
    """Drop WordPress-only attributes and make achedbody.com links root-relative. Words are untouched."""
    h = re.sub(r'\s(?:class|style|decoding|loading|data-[\w-]+)="[^"]*"', "", h)
    h = h.replace(f'href="{B}', 'href="/').replace('href="https://www.achedbody.com/', 'href="/')
    return h


# ---------- media ----------

def image_item(outer, art):
    img = re.search(r"<img\b[^>]*>", outer).group(0)
    src = re.search(r'src="([^"]+)"', img).group(1).replace(B, "/")
    alt0 = H.unescape(re.search(r'alt="([^"]*)"', img).group(1)) if 'alt="' in img else ""
    meta = art.get("images", {}).get(src, {})
    w = meta.get("width") or int(re.search(r'width="(\d+)"', img).group(1))
    h = meta.get("height") or int(re.search(r'height="(\d+)"', img).group(1))
    link = re.search(r'<a [^>]*href="([^"]+)"', outer)
    cap = re.search(r"<figcaption[^>]*>(.*?)</figcaption>", outer, re.S)
    return {"kind": "image", "src": src, "alt": meta.get("alt") or alt0, "alt0": alt0, "w": w, "h": h,
            "link": link.group(1).replace(B, "/") if link else None,
            "cap": clean_inline(cap.group(1)).strip() if cap else ""}


def video_item(outer):
    cap = re.search(r"<figcaption[^>]*>(.*?)</figcaption>", outer, re.S)
    return {"kind": "video", "id": YT.search(outer).group(1), "cap": clean_inline(cap.group(1)).strip() if cap else ""}


def media_items(outer, art):
    """A figure (image or video) or a WordPress group of them, in source order."""
    out = []
    for tag, _, o in blocks(inner(outer)) if outer.startswith("<div") else [("figure", {}, outer)]:
        if tag != "figure":
            continue
        if YT.search(o) and "<iframe" in o:
            out.append(video_item(o))
        elif "<img" in o:
            out.append(image_item(o, art))
    return out


def figure_html(it, sizes):
    cap_text = text(it["cap"].replace("<br/>", " ").replace("<br>", " "))
    img = (f'<img src="{esc(it["src"])}" width="{it["w"]}" height="{it["h"]}" sizes="{sizes}" alt="{esc(it["alt"])}" '
           f'loading="lazy" decoding="async">')
    if it["link"]:
        box = f'<a class="ab-fig-link" href="{esc(it["link"])}">{img}</a>'
    else:
        box = (f'<button type="button" data-full="{esc(it["src"])}" data-alt="{esc(it["alt"])}" data-cap="{esc(cap_text)}" '
               f'aria-label="Enlarge photo: {esc(it["alt"])}">{img}</button>')
    return box, (f'<figcaption>{it["cap"]}</figcaption>' if it["cap"] else "")


def images_html(items):
    """The pillars' image components: one image = .ab-side, several together = .ab-row (swipeable on phones)."""
    if len(items) == 1:
        box, cap = figure_html(items[0], "(max-width: 600px) 100vw, 360px")
        return f'<figure class="ab-fig ab-side" style="--ar:{items[0]["w"] / items[0]["h"]:.3f}">{box}{cap}</figure>'
    many = len(items) >= 4
    sizes = f"(max-width: 600px) {'50vw' if many else '80vw'}, {720 // min(len(items), 4)}px"
    figs = "".join(f'<figure class="ab-fig" style="--ar:{i["w"] / i["h"]:.3f}">{"".join(figure_html(i, sizes))}</figure>' for i in items)
    counter = ('' if many else '<div class="ab-row-count" aria-hidden="true"><div class="ab-dots"></div><span>Swipe · '
               f'<span class="ab-row-n">1 of {len(items)}</span></span></div>')
    return (f'<div class="ab-row-wrap{"" if many else " has-swipe"}"><div class="ab-row{" is-many" if many else ""}">'
            f'{figs}</div>{counter}</div>')


def video_html(it, vmeta, wide=None):
    m = vmeta.get(it["id"]) or {}
    title = m.get("title") or "achedbody video"
    wide = (m.get("short") is False) if wide is None else wide
    thumb = f'https://i.ytimg.com/vi/{it["id"]}/hqdefault.jpg'
    return (f'<figure class="ab-vid{" is-wide" if wide else ""}"><button type="button" class="ab-vid-btn" data-id="{it["id"]}" '
            f'data-title="{esc(title)}" aria-label="Play video: {esc(title)}">'
            f'<img src="{thumb}" alt="" width="480" height="360" loading="lazy" decoding="async">'
            f'<span class="ab-vid-play">{PLAY}</span></button>'
            + (f'<figcaption>{it["cap"]}</figcaption>' if it["cap"] else "") + '</figure>')


def media_html(run, vmeta):
    """Consecutive media with no text between them. Images and videos are different components, so they stack."""
    out, k = [], 0
    while k < len(run):
        j = k
        while j < len(run) and run[j]["kind"] == run[k]["kind"]:
            j += 1
        part = run[k:j]
        if part[0]["kind"] == "image":
            out.append(images_html(part))
        elif part[0]["kind"] == "cap":
            out.extend(f'<p class="ab-acap">{c["cap"]}</p>' for c in part)
        else:
            out.append('<div class="ab-vids">' + "".join(video_html(v, vmeta) for v in part) + '</div>')
        k = j
    return out


# ---------- the article body ----------

EMBED = re.compile(r'<div class="video-embed"[^>]*>\s*<iframe[^>]*src="[^"]*?/embed/([\w-]{11})[^"]*"[^>]*>\s*</iframe>\s*</div>')
CONTAINERS = ("wp-block-group", "wp-block-columns", "wp-block-column", "wp-block-gallery")


def expand(items, art, log):
    """Flatten the WordPress layout wrappers (groups, columns, galleries, <center>, bare video divs) into a plain
    list of blocks in reading order. Videos become ("video", id) blocks. Nothing is dropped: text stays in place."""
    out = []
    for tag, attrs, o in items:
        cls = attrs.get("class") or ""
        if o.startswith("<!--"):
            continue
        if tag == "div" and "wp-block-buttons" in cls:
            out.append(("buttons", attrs, o))
        elif tag == "center" or (tag == "div" and (any(c in cls for c in CONTAINERS) or not cls)) or \
                (tag == "figure" and "wp-block-gallery" in cls):
            kids = blocks(inner(o))
            if tag == "div" and not cls and len(kids) == 1 and kids[0][0] == "iframe" or tag == "center":
                for k in kids:
                    if k[0] == "iframe" and YT.search(k[2]):
                        out.append(("video", {"id": YT.search(k[2]).group(1)}, k[2]))
                    else:
                        out.extend(expand([k], art, log))
                continue
            cap = None
            if tag == "figure":  # gallery: its own caption follows the images
                kids = [k for k in kids if not (k[0] == "figcaption" and (cap := k[2]))]
            out.extend(expand(kids, art, log))
            if cap:
                out.append(("galcap", {}, cap))
        elif tag == "iframe" and YT.search(o):
            out.append(("video", {"id": YT.search(o).group(1)}, o))
        elif tag == "p" and EMBED.search(o):
            out.extend(split_embeds(o, art, log))
        else:
            out.append((tag, attrs, o))
    return out


def split_embeds(o, art, log):
    """A paragraph with a video box inside it. On the old site these were text links to YouTube that an import
    turned into embeds, losing the link text. videoLinks in articles.json gives the words back (from Nick's
    docs): they become the link again and the video follows the paragraph."""
    links = art.get("videoLinks", {})
    vids = []

    def put(m):
        vid = m.group(1)
        vids.append(vid)
        words = links.get(vid)
        if words is None:
            return "\x00"
        if words == "":
            return "\x01"
        if words == "?title":  # words not found anywhere: the video's own title stands in (flagged for Nick)
            words = esc(VMETA.get(vid, {}).get("title") or "this video")
        return f'<a href="https://www.youtube.com/watch?v={vid}">{words}</a>'
    body = EMBED.sub(put, o)
    if "\x01" in body:  # link words were never there: drop the empty brackets the link sat in, as in Nick's doc
        body = re.sub(r"\s*\(\x01\)", "", body).replace("\x01", "")
        log.append(f'Removed empty brackets where a video link had no words: "{text(body)[:90]}…" (matches Nick\'s doc).')
    rest = text(body.replace("\x00", ""))
    out = []
    if "\x00" in body and re.sub(r"[\s!.()]", "", rest):
        sys.exit(f'{art["slug"]}: video {vids} sits inside a sentence and has no videoLinks entry: {text(o)[:80]}')
    body = body.replace("\x00", "")
    if re.sub(r"[\s!.]", "", text(body)) or "<img" in body:
        out.append(("p", {}, body))
    elif text(body):
        log.append(f'A paragraph held only a video and "{text(body)}": the video is kept, the stray "{text(body)}" is dropped.')
    # The old page showed a link here. If the same video is also embedded elsewhere in the article, the link is
    # enough; otherwise the video follows the paragraph so it stays on the page.
    shown = art.get("_embedded", set())
    for v in vids:
        if v in shown and links.get(v):
            log.append(f"Video {v} is linked from the text and also shown elsewhere in the article: not repeated after the link.")
        else:
            out.append(("video", {"id": v}, ""))
    return out


def convert(art, src, vmeta, log):
    """Original body -> template body. Returns (title, body html, h2s, media list, hero item, words)."""
    for fx in art.get("fixes", []):
        if src.count(fx["find"]) != 1:
            sys.exit(f'{art["slug"]}: fix text found {src.count(fx["find"])} times: {fx["find"][:60]}')
        src = src.replace(fx["find"], fx["replace"])
        log.append(fx["note"])
    art["_embedded"] = set(YT.findall(" ".join(re.findall(r"<iframe[^>]*>", EMBED.sub("", src)))))  # videos embedded outside the link-turned-embed boxes
    items = expand(blocks(src), art, log)
    title = hero = None
    out, h2s, media, run, used_ids, words = [], [], [], [], set(), 0

    def flush():
        if run:
            out.extend(media_html(run, vmeta))
            media.extend(run)
            run.clear()

    for tag, attrs, o in items:
        cls = attrs.get("class") or ""
        if tag == "h1" and title is None:
            title = inner(o).strip()
            continue
        if tag == "p" and "article-meta" in cls:
            continue  # the date line: shown in the byline
        old_hero = art.get("oldHero")
        if tag == "figure" and hero is None and old_hero and f'src="{old_hero}"' in o.replace(f'src="{B[:-1]}', 'src="'):
            hero = image_item(o, art)  # the old title card, wherever it sits before the body text
            continue
        if tag == "figure" and hero is None and not out and not run and "<img" in o and not YT.search(o) and "wp-block-gallery" not in (attrs.get("class") or ""):
            if not art.get("oldHero"):
                hero = False
                run.extend(media_items(o, art))
                continue
            hero = image_item(o, art)
            if hero["src"] != art["oldHero"]:
                sys.exit(f'{art["slug"]}: first image is {hero["src"]}, articles.json oldHero is {art["oldHero"]}')
            continue
        if tag == "figure":
            run.extend(media_items(o, art))
            continue
        if tag == "video":
            if not (run and run[-1].get("id") == attrs["id"]):  # the same video twice in a row: keep one
                run.append({"kind": "video", "id": attrs["id"], "cap": ""})
            else:
                log.append("The same video was embedded twice in a row: kept once.")
            continue
        if tag == "galcap":
            run.append({"kind": "cap", "cap": clean_inline(inner(o)).strip()})
            continue
        if tag == "buttons":
            flush()
            links = re.findall(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', o, re.S)
            out.append('<p class="ab-abtns">' + "".join(
                f'<a class="ab-abtn" href="{esc(u.replace(B, "/"))}">{clean_inline(t).strip()}</a>' for u, t in links) + "</p>")
            words += sum(len(text(t).split()) for _, t in links)
            continue
        flush()
        if tag == "h1":
            tag = "h2"
            log.append(f'Duplicate H1: "{text(o)}" is now an H2 (same text).')
            demoted = True
        else:
            demoted = False
        if tag in ("h2", "h3", "h4", "h5", "h6"):
            body = clean_inline(inner(o)).strip()
            hid = attrs.get("id") or slugify(body)  # keep an existing id: in-page links point at it
            n, base = 2, hid
            while hid in used_ids:
                hid, n = f"{base}-{n}", n + 1
            used_ids.add(hid)
            if tag == "h2" and not demoted:
                h2s.append((hid, body))
            out.append(f'<{tag} id="{hid}">{body}</{tag}>')
            words += len(text(body).split())
            continue
        if tag == "p":
            body = clean_inline(inner(o)).strip()
            if not text(body) and "<img" not in body:
                log.append("Dropped an empty paragraph (no text).")
                continue
            out.append(f"<p>{body}</p>")
            words += len(text(body).split())
            continue
        if tag in ("ol", "ul"):
            start = f' start="{attrs["start"]}"' if attrs.get("start") else ""
            body = clean_inline(inner(o))
            body2 = re.sub(r"\s*<br\s*/?>\s*</li>", "</li>", body)
            if body2 != body:
                log.append("Removed line breaks left at the end of list items (no text change).")
            out.append(f"<{tag}{start}>{body2.strip()}</{tag}>")
            words += len(text(body2).split())
            continue
        out.append(clean_inline(o))
        words += len(text(o).split())
    flush()
    # The same automatic fix can happen several times; list it once
    seen = set()
    log[:] = [x for x in log if not (x in seen or seen.add(x))]
    return title, "\n".join(out), h2s, media, hero, words


# ---------- page ----------

def nice_date(iso):
    d = datetime.date.fromisoformat(iso)
    return d.strftime("%B ") + str(d.day) + d.strftime(", %Y")


def video_count(vids, vmeta):
    shorts = sum(1 for v in vids if (vmeta.get(v) or {}).get("short") is not False)
    longs = len(vids) - shorts
    if not vids:
        return ""
    if not longs:
        return f'{shorts} short video{"s" if shorts != 1 else ""}'
    if not shorts:
        return f'{longs} video{"s" if longs != 1 else ""}'
    return f'{longs} video{"s" if longs != 1 else ""} · {shorts} short{"s" if shorts != 1 else ""}'


def related_cards(art, g):
    pool = [a for k in ("trigger", "stretch", "understand") for a in g["groups"].get(k, [])]
    by_url = {a["url"]: a for gg in GUIDES.values() for k in ("trigger", "stretch", "understand") for a in gg["groups"].get(k, [])}
    by_url.update({a["url"]: a for a in pool})
    me = "/" + art["slug"] + "/"
    if art.get("related"):
        urls = art["related"]
    else:  # default: one from each group in turn (trigger points, stretching, explainers), so the three differ
        groups = [[a["url"] for a in g["groups"].get(k, []) if a["url"] != me] for k in ("trigger", "stretch", "understand")]
        urls = [u for row in zip(*[gr + [None] * 3 for gr in groups]) for u in row if u][:3]
    for u in urls:
        if u not in by_url:
            sys.exit(f'{art["slug"]}: related article {u} has no card in body-guides.json')
    return [by_url[u] for u in urls if u in by_url and u != me][:3]


def card_for(art, g):
    """This article's card in its body guide (spot and label for the line-art hero and share image)."""
    me = "/" + art["slug"] + "/"
    for k in ("trigger", "stretch", "understand"):
        for a in g["groups"].get(k, []):
            if a["url"] == me:
                return a
    if art.get("hub"):
        return {}
    sys.exit(f'{art["slug"]}: not listed in body-guides.json under {g["id"]}')


def hero_figure(art, g, card, alt):
    """Line-art hero: the body guide figure, cropped to this article's spot(s), on a Pine band.
    Same drawing rules as the guide heroes (BODY_GUIDES_HANDOFF.md 5.1). heroDots in articles.json overrides the spot."""
    dots = art.get("heroDots") or ([card["spot"]] if card.get("spot") else [])
    if not dots:  # an article about the whole body: both figures, front and back
        return (f'<figure class="ab-afeat ab-ahero"><svg viewBox="0 20 360 400" role="img" aria-label="{esc(alt)}">'
                '<use href="#ab-body"/></svg></figure>')
    x0 = 10 if g["view"] == "front" else 190
    y0 = clamp(round(sum(d["y"] for d in dots) / len(dots)) - 105, 0, 220)
    return (f'<figure class="ab-afeat ab-ahero"><svg viewBox="{x0} {y0} 160 210" role="img" aria-label="{esc(alt)}">'
            '<use href="#ab-body"/>' + "".join(dot(d["x"], d["y"], i == 0) for i, d in enumerate(dots)) + '</svg></figure>')


def build(art, vmeta_all, refresh):
    slug = art["slug"]
    page = B + slug + "/"
    # An article with no single body guide uses a "hub" from articles.json (same fields as a guide)
    g = GUIDES[art["guide"]] if art.get("guide") else dict(CFG["hubs"][art["hub"]], groups={})
    src = open(os.path.join(HERE, "article-source", slug + ".html"), encoding="utf-8").read()
    src = re.sub(r"\A<!--.*?-->\n", "", src, flags=re.S)
    ids = list(dict.fromkeys(YT.findall(src)))
    vmeta = video_meta(ids, refresh) if ids else vmeta_all
    VMETA.update(vmeta)
    log = []
    title, body, h2s, media, hero, words = convert(art, src, vmeta, log)
    for it in media:
        if it["kind"] == "image" and it["alt"] != it["alt0"]:
            log.append(f'Alt text for {it["src"]}: "{it["alt0"]}" → "{it["alt"]}"')
    if hero and hero["link"]:
        log.append(f'The old title card linked to {hero["link"]}; that link went with the image (the article\'s other links are unchanged).')
    if hero:
        log.append(f'Hero image: the old title card ({hero["src"]}) is replaced by the line-art body figure, '
                   "because it repeated the title (Nick, 2026-12-06). The file stays on the site.")
    vids = list(dict.fromkeys(it["id"] for it in media if it["kind"] == "video"))
    feat_vid = art.get("featuredVideo")
    if feat_vid and feat_vid not in vids:
        vids.insert(0, feat_vid)
    minutes = max(1, round(words / 265))  # 265 words a minute, the usual reading-time rate
    author = CFG["author"]
    area = g["label"]

    # Header
    crumbs = [("Home", B), ("Body guides", B + "body-guides/"), (area, B + g["url"].strip("/") + "/")]
    crumb_html = "".join(f'<li><a href="{esc(u)}">{esc(n)}</a></li>' for n, u in crumbs) + f'<li><span aria-current="page">{esc(art["type"])}</span></li>'
    meta_bits = [f'<time datetime="{art["datePublished"]}">{nice_date(art["datePublished"])}</time>', f"<span>{minutes} min read</span>"]
    vc = video_count(vids, vmeta)
    if vc:
        meta_bits.append(f"<span>{vc}</span>")
    card = card_for(art, g)
    hero_alt = art.get("heroAlt") or (f'Line drawing of the {g["view"]} of the body with the {card["imageLabel"][0].lower() + card["imageLabel"][1:]} marked'
                                       if card.get("imageLabel") else g["heroAlt"])
    if feat_vid:
        featured = '<div class="ab-afeat ab-vids">' + video_html({"id": feat_vid, "cap": ""}, vmeta, wide=True) + '</div>'
    else:
        featured = hero_figure(art, g, card, hero_alt)

    toc = "".join(f'<li><a href="#{hid}">{h}</a></li>' for hid, h in h2s)
    noun_line = CFG["guideCard"].get(g["id"]) or g.get("sub", "")
    rail = (f'<aside class="ab-arail" aria-label="About this article">'
            + (f'<nav class="ab-atoc" aria-labelledby="ab-atoc-h"><p class="ab-atoc-title" id="ab-atoc-h">In this article</p><ol>{toc}</ol></nav>' if toc else "")
            + f'<a class="ab-card ab-aguide" href="{esc(B + g["url"].strip("/") + "/")}"><span class="ab-aguide-k">Part of the body guide</span>'
              f'<span class="ab-aguide-t">{esc(g["h1"])}</span>' + (f'<span class="ab-aguide-s">{esc(noun_line)}</span>' if noun_line else "") + '</a></aside>')

    cards = related_cards(art, g)
    keep = ""
    if cards:
        keep = (f'<section class="ab-akeep" aria-labelledby="h-keep"><div class="ab-awrap">'
                f'<div class="ab-akeep-head"><h2 id="h-keep">Keep going</h2>'
                f'<a href="{esc(B + g["url"].strip("/") + "/")}">{esc(CFG["keepGoingLink"].get(g["id"]) or g.get("keepGoing") or "All " + area.lower() + " guides")}</a></div>'
                f'<div class="ab-arts">' + "".join(art_card(a) for a in cards) + '</div></div></section>')

    author_box = (f'<section class="ab-awrap ab-aauthor-wrap" aria-label="About the author"><div class="ab-aauthor">'
                  f'<img src="{author["photo"]}" width="96" height="96" alt="{esc(author["name"])} from achedbody" loading="lazy" decoding="async">'
                  f'<div><p class="ab-aauthor-name">Written by {esc(author["name"])}</p><p>{esc(author["bio"])}</p>'
                  f'<a href="{CHANNEL}?sub_confirmation=1">Watch on YouTube</a></div></div></section>')
    cta = g["bottomCta"]
    cta_html = (f'<section class="ab-gcta ab-dark" aria-labelledby="h-cta"><div class="ab-wrap"><div>'
                f'<h2 id="h-cta">{esc(cta["heading"])}</h2><p class="ab-sage-text">{esc(cta["text"])}</p></div>'
                f'<a class="ab-btn" href="{esc(B + cta["url"].strip("/") + "/")}">{esc(cta["button"])}</a></div></section>')

    # Structured data
    og = B + "assets/articles/" + art["slug"] + ".png"   # the line-art card image (render_images.py), 1200x675
    graph = [ORG,
             {"@type": "Article", "@id": page + "#article", "headline": text(title), "description": art["description"],
              "author": {"@type": "Person", "name": author["name"], "url": B + "about/"}, "publisher": {"@id": B + "#org"},
              "datePublished": art["datePublished"], "dateModified": art.get("dateModified", art["datePublished"]),
              "image": og, "mainEntityOfPage": page, "inLanguage": "en",
              "articleSection": area, "wordCount": words},
             {"@type": "BreadcrumbList", "@id": page + "#breadcrumb", "itemListElement": [
                 {"@type": "ListItem", "position": i, "name": n, "item": u}
                 for i, (n, u) in enumerate(crumbs + [(text(title), page)], 1)]}]
    for v in vids:
        m = vmeta.get(v) or {}
        if not m.get("title") or not m.get("uploadDate"):
            continue
        graph.append({"@type": "VideoObject", "name": m["title"], "description": m.get("description") or m["title"],
                      "thumbnailUrl": f"https://i.ytimg.com/vi/{v}/hqdefault.jpg", "uploadDate": m["uploadDate"],
                      "embedUrl": f"https://www.youtube-nocookie.com/embed/{v}",
                      "contentUrl": f"https://www.youtube.com/{'shorts/' + v if m.get('short') else 'watch?v=' + v}"})

    seo_title = art["seoTitle"]
    if len(seo_title) > 60 or not seo_title.endswith("· achedbody"):
        sys.exit(f"{slug}: seoTitle must be 60 characters or fewer and end with '· achedbody'")
    if not 70 <= len(art["description"]) <= 160:
        sys.exit(f"{slug}: description is {len(art['description'])} characters (70-160)")
    out = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(seo_title)}</title>
<meta name="description" content="{esc(art["description"])}">
<link rel="canonical" href="{page}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Ached Body">
<meta property="og:title" content="{esc(text(title))}">
<meta property="og:description" content="{esc(art["description"])}">
<meta property="og:url" content="{page}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="675">
<meta property="og:image:alt" content="{esc(text(title))}">
<meta property="article:published_time" content="{art["datePublished"]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{og}">
{head_common("/")}
<link rel="stylesheet" href="/assets/css/ab-article.css?v={{{{CSSV}}}}">
<script>document.documentElement.className+=' js'</script>
<script type="application/ld+json">{jsonld(graph)}</script>
</head>
<body class="ab-home ab-apage">
{body_sprite()}
{header()}
<main id="main">
<div class="ab-awrap ab-ahead">
<nav class="ab-crumbs" aria-label="Breadcrumb"><ol>{crumb_html}</ol></nav>
<ul class="ab-tags" aria-label="Topics"><li>{esc(area)}</li><li>{esc(art["type"])}</li></ul>
<h1>{title}</h1>
<div class="ab-abyline"><span class="ab-abyline-who"><img src="{author["photo"]}" width="36" height="36" alt="" decoding="async"><span>{esc(author["name"])}</span></span>{"".join(meta_bits)}</div>
</div>
<div class="ab-awrap">{featured}</div>
<div class="ab-awrap ab-acols">
<article class="ab-abody ab-flow">
{body}
</article>
{rail}
</div>
{keep}
{author_box}
</main>
{cta_html}
<dialog class="ab-lightbox" aria-label="Photo"><figure><img src="data:," alt=""><figcaption></figcaption></figure>
<div class="ab-lb-nav"><button class="ab-lb-prev" type="button" aria-label="Previous photo">‹</button><button class="ab-lb-close" type="button" aria-label="Close">×</button><button class="ab-lb-next" type="button" aria-label="Next photo">›</button></div></dialog>
{footer()}
<script src="/assets/js/ab-media.js" defer></script>
</body>
</html>
'''
    head_part, body_part = out.split("<body", 1)
    out = head_part + "<body" + body_part.replace(f'href="{B}', 'href="/')
    return out, log, {"slug": slug, "title": text(title), "videos": vids, "images": sum(1 for m in media if m["kind"] == "image"),
                      "minutes": minutes, "flags": art.get("flags", [])}


def build_css():
    out = ("/* Article template. Built by _build/build_articles.py from ab-home.css, ab-guide.css, ab-media.css, "
           "ab-article.css, ab-theme.css and ab-dark.css. Don't edit by hand. */\n"
           + css("ab-home.css", "ab-guide.css", "ab-media.css", "ab-article.css", "ab-theme.css", "ab-dark.css") + "\n")
    write("assets/css/ab-article.css", out)
    return hashlib.md5(out.encode()).hexdigest()[:8]


def main():
    refresh = "--refresh-videos" in sys.argv
    ver = build_css()
    report = ["# Article template: fixes and flags", "",
              "Built by `_build/build_articles.py`. Words are unchanged apart from the fixes below.", ""]
    vmeta_all = json.load(open(VIDEO_CACHE, encoding="utf-8")) if os.path.exists(VIDEO_CACHE) else {}
    for art in CFG["articles"]:
        out, log, info = build(art, vmeta_all, refresh)
        out = out.replace("{{CSSV}}", ver)
        rel = art["slug"] + "/index.html"
        check(out, rel)
        write(rel, out)
        report += [f'## {info["title"]}', f'`/{info["slug"]}/` · {info["minutes"]} min read · {info["images"]} body images · '
                   f'videos: {", ".join(info["videos"]) or "none"}', "", "**Fixes made**", ""]
        report += [f"- {x}" for x in log] + ["", "**Flags for Nick**", ""]
        report += [f"- {x}" for x in info["flags"]] or ["- None"]
        report.append("")
        print(f'{rel}: {info["minutes"]} min, {len(info["videos"])} videos, {info["images"]} images, {len(log)} fixes, {len(info["flags"])} flags')
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, "w", encoding="utf-8") as f:
        f.write("\n".join(report))


if __name__ == "__main__":
    main()
