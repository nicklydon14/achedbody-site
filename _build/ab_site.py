"""Shared pieces for every generated achedbody page: header, footer, body figure, helpers."""
import datetime, html, json, math, os, re, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
B = "https://achedbody.com/"
CHANNEL = "https://www.youtube.com/channel/UCAaTIi283lS7VDLSYUd-a6g"
CHANNEL_ID = "UCAaTIi283lS7VDLSYUd-a6g"
SOCIAL = [CHANNEL, "https://www.instagram.com/theachedbody/", "https://www.facebook.com/people/The-Ached-Body/61567178751418/"]

# Body figure paths from the approved design. Copy exactly; do not edit by hand.
HALF = 'M90 14 C102 14 108 24 108 36 C108 46 104 54 98 58 L98 66 C104 70 112 72 120 74 C132 76 140 84 141 96 C143 112 144 124 145 136 C147 150 149 166 150 180 C151 192 152 200 150 208 C152 218 150 226 146 228 C141 229 139 222 140 212 C140 204 139 196 138 188 C135 172 133 156 132 142 C131 130 130 120 128 110 C127 104 126 102 125 104 C125 118 124 132 121 146 C119 158 120 170 124 182 C128 196 129 212 128 226 C127 246 124 266 121 282 C120 292 121 300 122 310 C124 326 122 344 118 360 C116 372 115 384 116 392 C120 398 126 404 124 408 C118 410 106 410 100 408 C99 400 100 392 100 386 C99 372 98 356 99 342 C100 326 100 312 100 300 C100 292 99 286 99 280 C98 262 97 244 96 228 C95 216 93 206 90 202'
FRONTLINES = 'M90 92 C100 90 112 90 122 96 C120 106 110 112 96 112 C93 112 91 110 90 108 M90 130 C96 129 102 129 106 131 M90 146 C96 145 102 145 106 147 M90 162 C96 161 102 161 105 163 M106 114 C108 140 108 162 104 184 C100 192 95 198 90 202 M126 80 C132 92 134 104 132 114 M130 118 C138 126 139 140 135 150 M100 248 C104 262 108 272 106 282 M112 206 C113 230 113 252 110 274 M124 220 C122 244 120 262 116 278 M104 288 C104 282 116 282 116 288 C116 296 104 296 104 288 M112 302 C114 330 112 356 108 378 M100 300 C104 312 104 328 101 344'
BACKLINES = 'M90 66 C100 72 112 74 122 78 M90 112 C100 96 108 86 120 78 M100 92 C110 90 118 96 118 106 C114 116 104 118 100 112 C98 104 98 96 100 92 M122 108 C118 132 108 150 92 160 M96 162 C100 170 100 178 96 186 M90 196 C96 184 112 182 122 190 C126 204 120 218 106 222 C98 222 92 216 90 212 M108 226 C109 246 108 266 106 280 M100 288 C106 292 114 292 120 288 M100 300 C104 316 108 326 110 340 M120 302 C122 318 118 332 112 342 M110 344 C110 360 110 374 108 390 M126 80 C132 92 134 104 132 114'

STOP = {'the', 'and', 'pain', 'when', 'after', 'my', 'sore', 'tight', 'hurts', 'running', 'run', 'side', 'with', 'from', 'on'}
PLAY = '<svg width="{s}" height="{s}" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5 L19 12 L8 19 Z" fill="#1F3A33"/></svg>'
RINGS = ('<svg width="{s}" height="{s}" viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="9" fill="#E2632B"/>'
         '<circle cx="32" cy="32" r="18" fill="none" stroke="#1F3A33" stroke-width="3"/><circle cx="32" cy="32" r="26" fill="none" stroke="#A8BFA3" stroke-width="3"/></svg>')

NAV = [
    ("ultimate-stretch/", "How to stretch", None),
    ("ultimate-guide-to-trigger-point-therapy/", "How to trigger point", None),
    ("body-guides/", "Body guides", "guides"),
    ("tools/", "Tools", "tools"),
    (CHANNEL + "/videos", "Videos", None),
    ("products-and-services/", "Work with me", None),
]


def esc(s):
    return html.escape(str(s), quote=True)


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def url(u):
    """Site-relative paths ('/x/' or 'x/') become absolute achedbody.com URLs; full URLs pass through."""
    if u.startswith("http"):
        return u
    return B + u.lstrip("/")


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


def videos_for(area_id, areas, videos, n=2):
    """The newest videos whose title best matches this area. Long-form first, then Shorts."""
    hits = [v for v in videos if (lambda h: h and h[0]["id"] == area_id)(score(areas, v["title"]))]
    return ([v for v in hits if not v.get("short")] + [v for v in hits if v.get("short")])[:n]


def watch_url(v):
    return "https://www.youtube.com/watch?v=" + v["id"]


def refresh_videos():
    sys.path.insert(0, HERE)
    from youtube_list import list_videos
    vids = list_videos(CHANNEL_ID)
    for v in vids:
        v["maxres"] = (not v.get("short")) and _thumb_ok(v["id"])
    with open(os.path.join(HERE, "videos.json"), "w", encoding="utf-8") as f:
        json.dump(vids, f, indent=2, ensure_ascii=False)
    print(f"videos.json: {len(vids)} videos ({sum(1 for v in vids if v.get('short'))} Shorts)")


def _thumb_ok(vid):
    try:
        req = urllib.request.Request(f"https://i.ytimg.com/vi/{vid}/maxresdefault.jpg", method="HEAD")
        return urllib.request.urlopen(req, timeout=10).status == 200
    except Exception:
        return False


def load_videos():
    p = os.path.join(HERE, "videos.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []


def css(*names):
    out = ""
    for n in names:
        with open(os.path.join(HERE, n), encoding="utf-8") as f:
            out += re.sub(r"\n\s*", "", re.sub(r"/\*.*?\*/", "", f.read(), flags=re.S))
    return out


# Theme: a sun/moon switch left of the logo on every page. THEME_HEAD sets the saved theme before the first paint.
THEME_HEAD = "<script>try{if(localStorage.getItem('ab-theme')==='dark')document.documentElement.dataset.theme='dark'}catch(e){}</script>"
# Sun/moon switch left of the logo. Sun on the left (light), moon on the right (dark); the knob slides to the active one.
TOGGLE = ('<button type="button" class="ab-switch" id="ab-theme" role="switch" aria-checked="false" aria-label="Dark mode">'
          '<svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
          '<svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>'
          '<span class="knob" aria-hidden="true"></span></button>')
TOGGLE_JS = """{ const r = document.documentElement, b = document.getElementById('ab-theme');
  const sync = () => b.setAttribute('aria-checked', r.dataset.theme === 'dark');
  b.addEventListener('click', () => { r.dataset.theme = r.dataset.theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('ab-theme', r.dataset.theme); } catch (e) {} sync(); });
  sync(); }"""


# Google Analytics 4 (stream "Ached Body"). Loads only on achedbody.com, so Cloudflare previews and local tests
# don't send data. window.abTrack(name, params) sends the tool and pain-finder events.
GA_ID = "G-N31V4D8FBY"
GA_HEAD = ("<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}"
           "window.abTrack=function(n,p){try{gtag('event',n,p)}catch(e){}};"
           "if(/(^|\\.)achedbody\\.com$/.test(location.hostname)){var g=document.createElement('script');g.async=true;"
           f"g.src='https://www.googletagmanager.com/gtag/js?id={GA_ID}';document.head.appendChild(g);"
           f"gtag('js',new Date());gtag('config','{GA_ID}')}}</script>")


def head_common(prefix="/"):
    """Favicons, theme colour and fonts. prefix is '' for the homepage (relative paths), '/' elsewhere."""
    return (THEME_HEAD + '\n' + GA_HEAD + '\n' + f'<meta name="theme-color" content="#1F3A33">\n'
            f'<link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml">\n'
            f'<link rel="icon" href="{prefix}favicon-32.png" sizes="32x32" type="image/png">\n'
            f'<link rel="apple-touch-icon" href="{prefix}apple-touch-icon.png">\n'
            '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
            '<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;700&amp;family=Inter:wght@400;500&amp;display=swap" rel="stylesheet">')


def guide_menu():
    """Live body guides for the header dropdown, from the feet up."""
    guides = load("body-guides.json")["guides"]
    order = load("home.json").get("areaOrder", [])
    guides.sort(key=lambda g: order.index(g["id"]) if g["id"] in order else len(order))
    return [(g["url"], g["label"]) for g in guides]


def header(current=None, tools_href=None):
    """tools_href: where 'Tools' points (default: the homepage toolkit). The theme switch sits just left of the logo."""
    links = []
    for href, label, key in NAV:
        if label == "Tools" and tools_href:
            href, key = tools_href, "tools"
        cur = ' aria-current="page" class="is-current"' if key and key == current else ""
        link = f'<a href="{esc(url(href) if not href.startswith("#") else B + href)}"{cur}>{esc(label)}</a>'
        if key == "guides":
            items = "".join(f'<li><a href="{esc(url(u))}">{esc(l)}</a></li>' for u, l in guide_menu())
            link = (f'<div class="ab-drop">{link}<ul class="ab-drop-menu" aria-label="Body guides">{items}'
                    f'<li class="ab-drop-all"><a href="{B}body-guides/">All body guides</a></li></ul></div>')
        links.append(link)
    menu = '<button class="ab-menu-btn" type="button" aria-expanded="false" aria-controls="ab-nav">Menu</button>\n'
    nav = '<nav class="ab-nav" id="ab-nav" aria-label="Main">\n' + "\n".join(links) + '\n</nav>\n'
    logo = f'<a class="ab-logo" href="{B}" aria-label="achedbody home">ached<i aria-hidden="true"></i>body</a>\n'
    logo = f'<div class="ab-brand">{TOGGLE}{logo}</div>\n'
    inner = logo + menu + nav
    return ('<a class="ab-skip" href="#main">Skip to content</a>\n'
            '<header class="ab-header ab-dark">\n<div class="ab-wrap">\n' + inner + '</div>\n</header>')


def footer(tools_href=None):
    tools = tools_href or B + "tools/"
    return f'''<footer class="ab-footer ab-dark">
<div class="ab-wrap">
<div class="ab-fcols">
<div class="ab-fbrand">
<a class="ab-logo" href="{B}" aria-label="achedbody home">ached<i aria-hidden="true"></i>body</a>
<p class="ab-sage-text" style="font-size:15px;max-width:300px">Find it. Fix it. Keep training.</p>
</div>
<nav class="ab-fcol" aria-label="Body guides">
<p class="ab-fcol-title">Body guides</p>
<a href="{B}fix-your-feet/">Feet</a>
<a href="{B}fix-your-calves/">Calves</a>
<a href="{B}fix-your-hamstrings/">Hamstrings</a>
<a href="{B}fix-your-glutes/">Glutes</a>
<a href="{B}body-guides/">All body guides</a>
</nav>
<nav class="ab-fcol" aria-label="achedbody">
<p class="ab-fcol-title">achedbody</p>
<a href="{tools}">Tools</a>
<a href="{B}blog/">Blog</a>
<a href="{B}products-and-services/">Work with me</a>
<a href="{B}about/">About</a>
</nav>
<nav class="ab-fcol" aria-label="Follow">
<p class="ab-fcol-title">Follow</p>
<a href="{SOCIAL[0]}">YouTube</a>
<a href="{SOCIAL[1]}">Instagram</a>
<a href="{SOCIAL[2]}">Facebook</a>
</nav>
</div>
<p class="ab-disclaimer">achedbody content is for education, not medical advice. See a doctor for sudden, severe or worsening pain, numbness, swelling, or pain after a fall.</p>
<p class="ab-fbottom"><a href="{B}sitemap/">Sitemap</a></p>
</div>
</footer>
<script>(function(){{var b=document.querySelector('.ab-menu-btn'),n=document.getElementById('ab-nav');if(b&&n)b.addEventListener('click',function(){{var o=n.classList.toggle('is-open');b.setAttribute('aria-expanded',o?'true':'false')}})}})();</script>
<script>{TOGGLE_JS}</script>'''


def body_sprite():
    """The body figure, defined once per page and drawn with <use href="#ab-body">."""
    return ('<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>'
            '<g id="ab-body" stroke-linejoin="round" stroke-linecap="round">'
            f'<g class="ab-body-outline"><path id="ab-half" d="{HALF}"/>'
            '<use href="#ab-half" transform="translate(180,0) scale(-1,1)"/><use href="#ab-half" transform="translate(180,0)"/>'
            '<use href="#ab-half" transform="translate(360,0) scale(-1,1)"/></g>'
            f'<g class="ab-body-lines"><path id="ab-fl" d="{FRONTLINES}"/><use href="#ab-fl" transform="translate(180,0) scale(-1,1)"/>'
            f'<path d="M90 114 L90 186"/><path d="{BACKLINES}" transform="translate(180,0)"/>'
            f'<path d="{BACKLINES}" transform="translate(360,0) scale(-1,1)"/><path d="M270 66 L270 196"/></g>'
            '</g></defs></svg>')


def new_tabs(out, page_url):
    """Every link opens in a new tab, except home links and jumps within this same page. Also makes site links relative."""
    def fix(m):
        tag = m.group(0)
        h = re.search(r'href="([^"]*)"', tag)
        href = h.group(1) if h else ""
        in_page = href.startswith("#") or (href.startswith(page_url + "#"))
        if not (href == B or in_page or "target=" in tag):
            tag = tag[:-1] + ' target="_blank" rel="noopener">'
        # Site links become root-relative (/fix-your-calves/) so they work on previews as well as achedbody.com
        return tag.replace(f'href="{B}', 'href="/')
    return re.sub(r"<a\s[^>]*>", fix, out)


def check(out, name):
    left = re.findall(r"\{\{\w+\}\}", out)
    if left:
        sys.exit(f"{name}: unfilled placeholders {left}")
    body = re.sub(r"<script.*?</script>|<style.*?</style>", "", out, flags=re.S)
    if re.search(r"\[[A-Z][A-Za-z ]+\]", body):
        sys.exit(f"{name}: a bracketed placeholder like [YOUR PRICE] is still in the page")


def write(rel_path, out):
    """Write a generated file. When a page's HTML actually changes, its sitemap.xml lastmod becomes today."""
    p = os.path.join(ROOT, rel_path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    old = open(p, encoding="utf-8").read() if os.path.exists(p) else None
    if old == out:
        return False
    with open(p, "w", encoding="utf-8") as f:
        f.write(out)
    if rel_path.endswith("index.html"):
        d = os.path.dirname(rel_path)
        touch_sitemap([B + (d + "/" if d else "")])
    return True


def touch_sitemap(locs):
    """Set lastmod to today for these absolute URLs (write() calls this for pages whose HTML changed)."""
    sm = os.path.join(ROOT, "sitemap.xml")
    with open(sm, encoding="utf-8") as f:
        xml = f.read()
    today = datetime.date.today().isoformat()
    for loc in locs:
        xml = re.sub(r"(<loc>" + re.escape(loc) + r"</loc>\s*<lastmod>)[^<]*", r"\g<1>" + today, xml)
    with open(sm, "w", encoding="utf-8") as f:
        f.write(xml)


def jsonld(graph):
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


ORG = {"@type": "Organization", "@id": B + "#org", "name": "Ached Body", "url": B,
       "logo": {"@type": "ImageObject", "url": B + "assets/brand/logo-512.png", "width": 512, "height": 512},
       "sameAs": SOCIAL}


# ---- Body-area grid (homepage and /body-guides/) ----

def area_url(a):
    """Where an area card goes: its guide, else its first article, else its newest video, else a channel search."""
    if a.get("hub"):
        return B + a["hub"]
    if a.get("articles"):
        return B + a["articles"][0][1]
    if a.get("video"):
        return watch_url(a["video"])
    return CHANNEL + "/search?query=" + urllib.request.quote(a["label"].split(" and ")[0].lower())


def attach_videos(areas, videos):
    """Give each area its newest best-matching video (used by area_url and the pain finder)."""
    for v in videos:
        hits = score(areas, v["title"])
        v["area"] = hits[0]["label"] if hits else None
        if hits and not hits[0].get("video"):
            hits[0]["video"] = {"id": v["id"], "title": v["title"]}


def area_cards(areas, order):
    """Body-area cards from the feet up (order = list of area ids); unlisted areas go last."""
    def rank(a):
        return order.index(a["id"]) if a["id"] in order else len(order)
    cards = []
    for a in sorted(areas, key=rank):
        s = not a.get("hub") and not a.get("articles")
        x, y = a["x"], a["y"]
        cards.append(
            f'<a class="ab-card ab-area{" is-soon" if s else ""}" href="{esc(area_url(a))}">'
            f'<svg viewBox="{x - 55} {y - 50} 110 100" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">'
            f'<use href="#ab-body"/><circle cx="{x}" cy="{y}" r="16" fill="#F5C9B3" opacity=".8"/><circle cx="{x}" cy="{y}" r="5" fill="#E2632B"/></svg>'
            f'<span class="ab-area-name">{esc(a["label"])}</span><span class="ab-area-blurb">{esc(a["blurb"])}</span>'
            + ('<span class="ab-soon">Coming soon</span>' if s else '') + '</a>')
    return "\n".join(cards)


# ---- Pillar guide illustrations ----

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
