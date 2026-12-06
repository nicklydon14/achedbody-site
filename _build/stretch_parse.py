"""Turn the stretch guide's source HTML (_build/stretch-source.html) into clean, ordered blocks.

The source is the migrated WordPress markup: copy wrapped in spans, images inside paragraphs and
headings, empty <b> tags, inline styles. This keeps every word and link exactly as written and
drops only the presentational wrappers, so the page can be laid out from scratch.

Blocks, in page order:
  {"t": "h", "level": 1-4, "text": str}
  {"t": "p", "html": str}                     paragraph (inline html: a, strong, em, br)
  {"t": "list", "tag": "ul"|"ol", "items": [html, ...]}
  {"t": "img", "src", "alt", "w", "h", "caption"}
  {"t": "video", "id"}
"""
import html as H
import re
from html.parser import HTMLParser

INLINE = {"a", "strong", "b", "em", "i", "br"}
VOID = {"br", "img", "hr", "meta", "link", "input", "source"}
YT = re.compile(r"youtube(?:-nocookie)?\.com/embed/([\w-]{11})")


def clean_inline(s):
    """Tidy inline html without touching words: merge <b> into <strong>, drop empty tags, squash spaces."""
    s = s.replace("<b>", "<strong>").replace("</b>", "</strong>").replace("<i>", "<em>").replace("</i>", "</em>")
    for _ in range(3):
        s = re.sub(r"<(strong|em)>[\s\u00a0]*</\1>", " ", s)
        s = re.sub(r"</strong>(\s*)<strong>", r"\1", s)
    s = re.sub(r"(<br>\s*)+$", "", s.strip())
    s = re.sub(r"^(\s*<br>)+", "", s)
    s = re.sub(r"[ \t\r\n ]+", " ", s).strip()
    return s


def text_of(s):
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


class _P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.blocks = []
        self.buf = None            # inline html of the open text block
        self.kind = None           # 'p' or 'li'
        self.list = None           # {"tag", "items"}
        self.pending = []          # media found inside an open text block: emitted after it
        self.heading = None        # [level, [text]]
        self.figure = None         # {"img": block, "cap": [text] or None}
        self.skip = 0              # inside <script>/<style>

    # ---- text blocks ----
    def open_text(self, kind):
        self.close_text()
        self.buf, self.kind = [], kind

    def close_text(self):
        if self.buf is None:
            return
        h = clean_inline("".join(self.buf))
        if self.kind == "li":
            if self.list is not None and text_of(h):
                self.list["items"].append(h)
        elif text_of(h):
            self.blocks.append({"t": "p", "html": h})
        self.buf = self.kind = None
        if self.list is None:
            self.flush_pending()

    def flush_pending(self):
        self.blocks.extend(self.pending)
        self.pending = []

    def media(self, b):
        if self.figure is not None and b["t"] == "img":
            self.figure["img"] = b
            return
        if self.buf is not None or self.list is not None or self.heading is not None:
            self.pending.append(b)
        else:
            self.blocks.append(b)

    # ---- parser callbacks ----
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"):
            self.skip += 1
            return
        if self.skip:
            return
        if tag == "iframe":                       # its inner content is fallback browsers never show
            m = YT.search(a.get("src", ""))
            if m:
                self.media({"t": "video", "id": m.group(1)})
            self.skip += 1
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.close_text()
            self.heading = [int(tag[1]), []]
        elif tag == "img":
            self.media({"t": "img", "src": a.get("src"), "alt": (a.get("alt") or "").strip(),
                        "w": int(a["width"]) if (a.get("width") or "").isdigit() else None,
                        "h": int(a["height"]) if (a.get("height") or "").isdigit() else None, "caption": None})
        elif tag == "figure":
            self.close_text()
            self.figure = {"img": None, "cap": None}
        elif tag == "figcaption":
            if self.figure is not None:
                self.figure["cap"] = []
        elif tag in ("ul", "ol"):
            self.close_text()
            self.list = {"t": "list", "tag": tag, "items": []}
        elif tag == "li":
            self.open_text("li")
        elif tag == "p":
            if self.kind != "li":
                self.open_text("p")
        elif tag == "div":
            if self.kind == "p":
                self.close_text()
        elif tag in INLINE and self.heading is None and (self.figure is None or self.figure["cap"] is None):
            if self.buf is None:
                if tag == "br":
                    return
                self.open_text("p")
            if tag == "a":
                href = a.get("href", "")
                extra = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
                self.buf.append(f'<a href="{H.escape(href, quote=True)}"{extra}>')
            elif tag == "br":
                self.buf.append("<br>")
            else:
                self.buf.append(f"<{tag}>")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "iframe"):
            self.skip -= 1
            return
        if self.skip:
            return
        if self.heading and tag == f"h{self.heading[0]}":
            lvl, txt = self.heading
            self.heading = None
            t = re.sub(r"\s+", " ", H.unescape("".join(txt)).replace(" ", " ")).strip()
            # media found inside a heading (the Calf diagram) goes before it
            self.blocks.extend(self.pending)
            self.pending = []
            if t:
                self.blocks.append({"t": "h", "level": lvl, "text": t})
        elif tag == "figcaption" and self.figure is not None and self.figure["cap"] is not None:
            self.figure["cap"] = re.sub(r"\s+", " ", H.unescape("".join(self.figure["cap"]))).strip()
        elif tag == "figure" and self.figure is not None:
            f, self.figure = self.figure, None
            if f["img"]:
                cap = f["cap"] if isinstance(f["cap"], str) else None
                f["img"]["caption"] = cap or None
                self.media(f["img"])
        elif tag in ("ul", "ol") and self.list is not None:
            self.close_text()
            if self.list["items"]:
                self.blocks.append(self.list)
            self.list = None
            self.flush_pending()
        elif tag == "li":
            self.close_text()
        elif tag == "p":
            if self.kind == "p":
                self.close_text()
        elif tag == "div":
            if self.kind == "p":
                self.close_text()
        elif tag in INLINE and tag != "br" and self.buf is not None and self.heading is None:
            self.buf.append(f"</{tag}>")

    def handle_data(self, d):
        if self.skip:
            return
        if self.heading is not None:
            self.heading[1].append(d)
        elif self.figure is not None and isinstance(self.figure["cap"], list):
            self.figure["cap"].append(d)
        elif d.strip(" \t\r\n "):
            if self.buf is None:
                self.open_text("p")
            self.buf.append(H.escape(H.unescape(d), quote=False))
        elif self.buf is not None:
            self.buf.append(" ")

    def handle_entityref(self, name):
        self.handle_data(H.unescape(f"&{name};"))

    def handle_charref(self, name):
        self.handle_data(H.unescape(f"&#{name};"))


def parse(src):
    p = _P()
    p.feed(src)
    p.close_text()
    p.flush_pending()
    return p.blocks
