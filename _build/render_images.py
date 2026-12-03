#!/usr/bin/env python3
"""Render static image files for the body guides with headless Chrome (macOS).

  assets/guides/og/<guide-id>.jpg          1200x630 share image per guide page
  assets/articles/<article-slug>.png/.webp 1200x675 line-art card image per article
                                           (for social sharing / featured images; alt text = article title)

Usage (repo root): python3 _build/render_images.py
"""
import base64, json, os, re, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ab_site import ROOT, esc, load, body_sprite, RINGS

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;700&family=Inter:wght@400;500&display=swap" rel="stylesheet">'
BODY_CSS = (".ab-body-outline{fill:var(--b-fill);stroke:var(--b-stroke);stroke-width:var(--b-sw)}"
            ".ab-body-lines{fill:none;stroke:var(--b-stroke);stroke-width:var(--b-lw);opacity:var(--b-lo)}")


def shot(html_text, w, h, out_png, tmp):
    p = os.path.join(tmp, "page.html")
    with open(p, "w", encoding="utf-8") as f:
        f.write(html_text)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h}",
                    "--virtual-time-budget=6000", f"--screenshot={out_png}", "file://" + p],
                   check=True, capture_output=True, timeout=90)


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def article_page(a):
    sx, sy = a["spot"]["x"], a["spot"]["y"]
    vb = f'{sx - 80} {clamp(sy - 45, 0, 340)} 160 90'
    return f'''<!doctype html><html><head><meta charset="utf-8">{FONTS}<style>
html,body{{margin:0;width:1200px;height:675px;background:#F4F1EA;overflow:hidden}}{BODY_CSS}
svg.fig{{position:absolute;inset:0;width:1200px;height:675px;--b-fill:rgba(168,191,163,.22);--b-stroke:#1F3A33;--b-sw:1.3;--b-lw:.7;--b-lo:.6}}
.l{{position:absolute;left:52px;bottom:40px;font:700 66px/1.05 'Barlow Condensed';color:#1F3A33;max-width:900px;
text-shadow:0 0 4px #F4F1EA,0 0 14px #F4F1EA,0 0 26px #F4F1EA}}
.r{{position:absolute;right:40px;top:40px}}.w{{position:absolute;right:44px;bottom:44px;font:700 34px/1 'Barlow Condensed';color:#1F3A33;display:flex;align-items:center}}
.w i{{display:inline-block;width:10px;height:10px;border-radius:50%;background:#E2632B;margin:6px 6px 0}}
</style></head><body>{body_sprite()}
<svg class="fig" viewBox="{vb}" preserveAspectRatio="xMidYMid slice"><use href="#ab-body"/>
<circle cx="{sx}" cy="{sy}" r="9" fill="#F5C9B3"/><circle cx="{sx}" cy="{sy}" r="3.5" fill="#E2632B"/></svg>
<div class="r">{RINGS.format(s=80)}</div><div class="l">{esc(a["imageLabel"])}</div>
<div class="w">ached<i></i>body</div></body></html>'''


def guide_og_page(g):
    dots = g["heroDots"]
    x0 = 10 if g["view"] == "front" else 190
    y0 = clamp(round(sum(d["y"] for d in dots) / len(dots)) - 105, 0, 220)
    hl = f'<path d="{g["heroHighlightPath"]}" fill="#F5C9B3" opacity=".55"/>' if g.get("heroHighlightPath") else ""
    dot_svg = "".join(
        f'<circle cx="{d["x"]}" cy="{d["y"]}" r="{13 if i == 0 else 10}" fill="#E2632B" opacity=".25"/>'
        f'<circle cx="{d["x"]}" cy="{d["y"]}" r="{6 if i == 0 else 4}" fill="#E2632B"/>' for i, d in enumerate(dots))
    tags = " · ".join(esc(t) for t in g["symptomTags"][:3])
    return f'''<!doctype html><html><head><meta charset="utf-8">{FONTS}<style>
html,body{{margin:0;width:1200px;height:630px;background:#1F3A33;overflow:hidden;color:#F4F1EA}}{BODY_CSS}
.wrap{{display:flex;align-items:center;justify-content:space-between;height:630px;padding:0 72px;box-sizing:border-box}}
.t{{display:flex;flex-direction:column;gap:20px;max-width:660px}}
.logo{{font:700 40px/1 'Barlow Condensed';display:flex;align-items:center}}.logo i{{display:inline-block;width:11px;height:11px;border-radius:50%;background:#E2632B;margin:7px 6px 0}}
.e{{font:500 26px/1.2 Inter;color:#A8BFA3}}h1{{margin:0;font:700 104px/1 'Barlow Condensed';letter-spacing:.5px}}
p{{margin:0;font:400 26px/1.4 Inter;color:#A8BFA3}}
svg{{width:340px;height:446px;--b-fill:rgba(168,191,163,.14);--b-stroke:#A8BFA3;--b-sw:1.6;--b-lw:1;--b-lo:.6}}
</style></head><body>{body_sprite()}<div class="wrap"><div class="t"><div class="logo">ached<i></i>body</div>
<div class="e">{esc(g["eyebrow"])}</div><h1>{esc(g["h1"])}</h1><p>{tags}</p></div>
<svg viewBox="{x0} {y0} 160 210">{hl}<use href="#ab-body"/>{dot_svg}</svg></div></body></html>'''


def index_og_page(data, areas):
    cfg = data["index"]
    dots = "".join(
        f'<circle cx="{a["x"]}" cy="{a["y"]}" r="11" fill="#E2632B" opacity="{.25 if a.get("hub") else .12}"/>'
        f'<circle cx="{a["x"]}" cy="{a["y"]}" r="5" fill="#E2632B" opacity="{1 if (a.get("hub") or a.get("articles")) else .5}"/>'
        for a in areas)
    return f'''<!doctype html><html><head><meta charset="utf-8">{FONTS}<style>
html,body{{margin:0;width:1200px;height:630px;background:#1F3A33;overflow:hidden;color:#F4F1EA}}{BODY_CSS}
.wrap{{display:flex;align-items:center;justify-content:space-between;height:630px;padding:0 72px;box-sizing:border-box}}
.t{{display:flex;flex-direction:column;gap:20px;max-width:640px}}
.logo{{font:700 40px/1 'Barlow Condensed';display:flex;align-items:center}}.logo i{{display:inline-block;width:11px;height:11px;border-radius:50%;background:#E2632B;margin:7px 6px 0}}
.e{{font:500 26px/1.2 Inter;color:#A8BFA3}}h1{{margin:0;font:700 100px/1 'Barlow Condensed';letter-spacing:.5px}}
svg{{width:440px;height:525px;--b-fill:rgba(168,191,163,.14);--b-stroke:#A8BFA3;--b-sw:2;--b-lw:1.2;--b-lo:.55}}
</style></head><body>{body_sprite()}<div class="wrap"><div class="t"><div class="logo">ached<i></i>body</div>
<div class="e">{esc(cfg["eyebrow"])}</div><h1>{esc(cfg["h1"])}</h1></div>
<svg viewBox="0 0 360 430"><use href="#ab-body"/>{dots}</svg></div></body></html>'''


def to_webp(pngs, tmp):
    """Convert PNGs to WebP with Chrome's canvas encoder (no extra tools needed). One Chrome run per image."""
    for n, p in enumerate(pngs):
        src = f"in{n}.png"
        subprocess.run(["cp", p, os.path.join(tmp, src)], check=True)
        page = os.path.join(tmp, f"webp{n}.html")
        with open(page, "w") as f:
            f.write('''<!doctype html><body><pre id="o"></pre><script>
(async()=>{const i=new Image();i.src='SRC';await i.decode();const c=document.createElement('canvas');
c.width=i.naturalWidth;c.height=i.naturalHeight;c.getContext('2d').drawImage(i,0,0);
document.getElementById('o').textContent=c.toDataURL('image/webp',0.86)})()</script>'''.replace("SRC", src))
        for attempt in range(3):
            dom = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--allow-file-access-from-files",
                                  "--virtual-time-budget=15000", "--dump-dom", "file://" + page],
                                 capture_output=True, timeout=90, text=True).stdout
            m = re.search(r'<pre id="o">(.*?)</pre>', dom, re.S)
            uri = m.group(1) if m else ""
            if uri.startswith("data:image/webp"):
                break
        else:
            sys.exit(f"WebP encoding failed for {os.path.basename(p)}")
        with open(p[:-4] + ".webp", "wb") as f:
            f.write(base64.b64decode(uri.split(",", 1)[1]))


def main():
    data = load("body-guides.json")
    og_dir = os.path.join(ROOT, "assets/guides/og")
    art_dir = os.path.join(ROOT, "assets/articles")
    os.makedirs(og_dir, exist_ok=True)
    os.makedirs(art_dir, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = os.path.realpath(tmp)  # Chrome blocks local file reads through the /var symlink
        for g in data["guides"]:
            png = os.path.join(tmp, g["id"] + ".png")
            shot(guide_og_page(g), 1200, 630, png, tmp)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", png, "-q:v", "3", os.path.join(og_dir, g["id"] + ".jpg")], check=True)
        png = os.path.join(tmp, "body-guides.png")
        shot(index_og_page(data, load("body-areas.json")), 1200, 630, png, tmp)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", png, "-q:v", "3", os.path.join(og_dir, "body-guides.jpg")], check=True)
        print(f"{len(data['guides']) + 1} share images -> assets/guides/og/")

        # One image per article (first appearance wins when an article is on more than one guide)
        arts = {}
        for g in data["guides"]:
            for items in g["groups"].values():
                for a in items:
                    arts.setdefault(a["url"].strip("/"), a)
        pngs = []
        for slug, a in arts.items():
            png = os.path.join(art_dir, slug + ".png")
            shot(article_page(a), 1200, 675, png, tmp)
            pngs.append(png)
        to_webp(pngs, tmp)
        manifest = {slug: {"title": a["title"], "alt": a["title"], "png": f"/assets/articles/{slug}.png",
                           "webp": f"/assets/articles/{slug}.webp"} for slug, a in arts.items()}
        with open(os.path.join(art_dir, "manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
        print(f"{len(arts)} article images (PNG + WebP) -> assets/articles/")


if __name__ == "__main__":
    main()
