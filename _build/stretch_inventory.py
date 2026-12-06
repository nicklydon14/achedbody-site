#!/usr/bin/env python3
"""Inventory of /ultimate-stretch/ (STRETCH_PILLAR_HANDOFF.md section 3).

Reads ultimate-stretch/index.html and writes _build/ultimate-stretch-inventory.json:
headings, images, YouTube embeds, media-promise phrases and links, in page order,
each tagged with the H2/H3/H4 it sits under. Internal links are checked against the
files in this repo (the site is static); external links with an HTTP request.

    python3 _build/stretch_inventory.py [--no-external]
"""
import json, re, sys, urllib.request, urllib.error
from html.parser import HTMLParser
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "ultimate-stretch" / "index.html"
OUT = ROOT / "_build" / "ultimate-stretch-inventory.json"

PROMISE = re.compile(
    r"video below|watch (?:the|this) video|watch this|requires this video|"
    r"(?:see|take a look at|look at) the pictures?|the pictures? show|"
    r"looks? like this|picture below|pictures below|see above|read and watch above",
    re.I)
VOID = {"img", "br", "hr", "meta", "link", "input", "source"}


def slug(t):
    t = t.lower().replace("&", "and")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.items = []            # everything, in page order
        self.ctx = {"h2": None, "h3": None, "h4": None}
        self.in_body = self.in_article = False
        self.stack = []
        self.heading = None        # [level, text, attrs]
        self.link = None
        self.caption = None
        self.text_buf = []         # running text since last block, for phrase search
        self.in_script = self.in_style = False
        self.footer = False

    def where(self):
        return {k: v for k, v in self.ctx.items()}

    def handle_starttag(self, tag, a):
        a = dict(a)
        if tag == "body":
            self.in_body = True
        if tag in ("script", "style"):
            self.in_script = True
        if tag == "footer":
            self.footer = True
        if tag == "div" and "article-wrap" in (a.get("class") or ""):
            self.in_article = True
        if not self.in_article or self.footer:
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.heading = [int(tag[1]), [], a]
        elif tag == "img":
            self.items.append({"kind": "image", "src": a.get("src"), "alt": a.get("alt"),
                               "width": a.get("width"), "height": a.get("height"),
                               "in_heading": self.heading is not None,
                               "in_figure_caption_pending": self.caption is not None,
                               **self.where()})
        elif tag == "iframe":
            src = a.get("src", "")
            m = re.search(r"youtube(?:-nocookie)?\.com/embed/([\w-]{11})", src)
            st = re.search(r"[?&]start=(\d+)", src)
            self.items.append({"kind": "video" if m else "iframe", "src": src,
                               "id": m.group(1) if m else None,
                               "start": int(st.group(1)) if st else None, **self.where()})
        elif tag == "a":
            self.link = {"kind": "link", "href": a.get("href"), "text": [], **self.where()}
        elif tag == "figcaption":
            self.caption = []

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.in_script = False
        if not self.in_article or self.footer:
            return
        if self.heading and tag == f"h{self.heading[0]}":
            lvl, txt, a = self.heading
            text = re.sub(r"\s+", " ", "".join(txt)).strip()
            self.heading = None
            if lvl == 2:
                self.ctx = {"h2": text, "h3": None, "h4": None}
            elif lvl == 3:
                self.ctx.update(h3=text, h4=None)
            elif lvl == 4:
                self.ctx["h4"] = text
            self.items.append({"kind": "heading", "level": lvl, "text": text,
                               "id": a.get("id"), "proposed_id": slug(text), **self.where()})
        elif tag == "a" and self.link:
            self.link["text"] = re.sub(r"\s+", " ", "".join(self.link["text"])).strip()
            self.items.append(self.link)
            self.link = None
        elif tag == "figcaption" and self.caption is not None:
            cap = re.sub(r"\s+", " ", "".join(self.caption)).strip()
            for it in reversed(self.items):
                if it["kind"] == "image":
                    it["caption"] = cap
                    break
            self.caption = None

    def handle_data(self, d):
        if self.in_script or not self.in_article or self.footer:
            return
        if self.heading:
            self.heading[1].append(d)
        if self.link:
            self.link["text"].append(d)
        if self.caption is not None:
            self.caption.append(d)
        if not self.heading:
            for m in PROMISE.finditer(d):
                s = max(0, m.start() - 60)
                self.items.append({"kind": "phrase", "match": m.group(0),
                                   "context": d[s:m.end() + 30].strip(), **self.where()})


def check_internal(href):
    path = href.split("#")[0].split("?")[0]
    if not path or path == "/":
        return 200 if (ROOT / "index.html").exists() else 404
    p = ROOT / path.lstrip("/")
    if p.is_file():
        return 200
    if (p / "index.html").is_file():
        return 200 if path.endswith("/") else 301
    return 404


def check_external(href):
    req = urllib.request.Request(href, method="HEAD", headers={"User-Agent": "Mozilla/5.0 link-check"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status
    except urllib.error.HTTPError as e:
        if e.code in (403, 405):  # some sites refuse HEAD
            try:
                req = urllib.request.Request(href, headers={"User-Agent": "Mozilla/5.0 link-check"})
                with urllib.request.urlopen(req, timeout=10) as r:
                    return r.status
            except urllib.error.HTTPError as e2:
                return e2.code
            except Exception as e2:
                return f"error: {type(e2).__name__}"
        return e.code
    except Exception as e:
        return f"error: {type(e).__name__}"


def main():
    external = "--no-external" not in sys.argv
    html = PAGE.read_text(encoding="utf-8")
    p = P()
    p.feed(html)
    items = p.items

    # Duplicate images
    srcs = Counter(i["src"] for i in items if i["kind"] == "image")
    for i in items:
        if i["kind"] == "image":
            i["duplicate"] = srcs[i["src"]] > 1
            i.setdefault("caption", None)
            i.pop("in_figure_caption_pending", None)
            i["file_exists"] = (ROOT / i["src"].lstrip("/")).is_file() if i["src"] and i["src"].startswith("/") else None

    # Image links (plain <a> to an image file)
    for i in items:
        if i["kind"] == "link":
            h = i["href"] or ""
            i["internal"] = h.startswith("/") or "achedbody.com" in h
            i["points_to_image"] = bool(re.search(r"\.(jpe?g|png|webp|gif)$", h, re.I))
            if i["internal"]:
                i["status"] = check_internal(re.sub(r"^https?://(www\.)?achedbody\.com", "", h))
            elif h.startswith("http") and external:
                i["status"] = check_external(h)
            else:
                i["status"] = None

    # Does media follow each promise phrase within the same H3 (or H2 if no H3)?
    for n, i in enumerate(items):
        if i["kind"] != "phrase":
            continue
        key = (i["h2"], i["h3"], i["h4"])
        after = [j for j in items[n + 1:] if (j["h2"], j["h3"], j["h4"]) == key]
        i["video_follows"] = any(j["kind"] == "video" for j in after)
        i["image_follows"] = any(j["kind"] == "image" for j in after)

    # Per-section summary
    sections = []
    for i in items:
        if i["kind"] == "heading" and i["level"] in (3, 4):
            sections.append({"h2": i["h2"], "h3": i["h3"], "h4": i["h4"], "images": [], "videos": [],
                             "image_links": [], "promises": []})
    def find(i):
        for s in sections:
            if (s["h2"], s["h3"], s["h4"]) == (i["h2"], i["h3"], i["h4"]):
                return s
    for i in items:
        s = find(i) if i["h3"] else None
        if not s:
            continue
        if i["kind"] == "image":
            s["images"].append(i["src"].rsplit("/", 1)[-1])
        elif i["kind"] == "video":
            s["videos"].append(i["id"] + (f"?start={i['start']}" if i["start"] else ""))
        elif i["kind"] == "link" and i.get("points_to_image"):
            s["image_links"].append(i["href"].rsplit("/", 1)[-1])
        elif i["kind"] == "phrase":
            s["promises"].append(i["match"])
    for s in sections:
        n = len(s["images"]) + len(s["image_links"])
        s["suggested_layout"] = "A" if s["videos"] or n >= 2 else ("B" if n == 1 else "C")

    headings = [i for i in items if i["kind"] == "heading"]
    h2s = [h for h in headings if h["level"] == 2]
    vids = [i for i in items if i["kind"] == "video"]
    counts = Counter(v["id"] for v in vids)
    area_counts = Counter(h["h2"] for h in headings if h["level"] == 3)
    summary = {
        "h1": [h["text"] for h in headings if h["level"] == 1],
        "h2_count": len(h2s),
        "body_areas": [{"h2": h["text"], "id": h["proposed_id"], "stretches": area_counts.get(h["text"], 0)}
                       for h in h2s if h["text"] != "Thank You For Reading!"],
        "h3_count": sum(1 for h in headings if h["level"] == 3),
        "h4_count": sum(1 for h in headings if h["level"] == 4),
        "image_count": sum(1 for i in items if i["kind"] == "image"),
        "unique_images": len(srcs),
        "duplicate_images": {k: v for k, v in srcs.items() if v > 1},
        "missing_image_files": [i["src"] for i in items if i["kind"] == "image" and i["file_exists"] is False],
        "empty_alt": [i["src"] for i in items if i["kind"] == "image" and not (i["alt"] or "").strip()],
        "video_embeds": len(vids),
        "unique_videos": len(counts),
        "video_repeats": {k: v for k, v in counts.items() if v > 1},
        "broken_links": [{"href": i["href"], "text": i["text"], "status": i["status"]}
                         for i in items if i["kind"] == "link"
                         and i["status"] not in (None, 200)],
        "unfulfilled_promises": [{"h2": i["h2"], "h3": i["h3"], "h4": i["h4"], "match": i["match"]}
                                 for i in items if i["kind"] == "phrase"
                                 and not (i["video_follows"] or i["image_follows"])
                                 and "above" not in i["match"].lower()],
    }
    OUT.write_text(json.dumps({"source": "ultimate-stretch/index.html", "summary": summary,
                               "sections": sections, "items": items}, indent=2, ensure_ascii=False))
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
