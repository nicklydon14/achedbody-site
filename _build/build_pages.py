#!/usr/bin/env python3
"""Build the private call pages and /products-and-services/ (Work with me).

Usage (repo root): python3 _build/build_pages.py

Each page's body is in _build/pages/<name>.html; titles, descriptions and links are in PAGES below. The pages use the
same shell as /tools/ and /sitemap/ (shared header and footer, light and dark styles in assets/css/ab-tools.css).
Run after build_tools.py, which writes that stylesheet.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ab_site import B, ORG, HERE, esc, check, write
import build_tools as T

# Existing Stripe Payment Link for the Private Ached Body Call ($100, 1 hour). Nick sets its after-payment redirect
# to https://achedbody.com/private-call/booked/ in Stripe.
BOOK_URL = "https://book.stripe.com/bJedRba661lCf685aV4AU02"

# The Google Form for the call intake (replies go to Nick's email). Empty until Nick sends the link: the booked page
# then leaves the button out, and this script prints a warning. Fill it in before /private-call/booked/ goes live.
INTAKE_URL = "https://forms.gle/16FLkGqt5TKfrLhf9"

OG_IMAGE = B + "assets/home/og-home.jpg"

PAGES = [
    {"src": "private-call.html", "out": "private-call/index.html", "url": B + "private-call/",
     "title": "1-on-1 private call with Nick · achedbody",
     "desc": "Book a private 1-on-1 video call with Nick to work through your specific pain points. For runners, cyclists and triathletes who want to fix aches themselves.",
     "crumbs": [("Home", B), ("Work with me", B + "products-and-services/"), ("Private call", None)]},
    {"src": "private-call-booked.html", "out": "private-call/booked/index.html", "url": B + "private-call/booked/",
     "title": "You're booked: next step before our call · achedbody",
     "desc": "Next steps for your achedbody private call: fill out the short intake so we can make the most of our hour on Google Meet.",
     "crumbs": [("Home", B), ("Private call", B + "private-call/"), ("You're booked", None)], "noindex": True},
    {"src": "products-and-services.html", "out": "products-and-services/index.html", "url": B + "products-and-services/",
     "title": "Work with Nick: private calls · achedbody",
     "desc": "Book a 1-on-1 private call with Nick to work through your aches, or support the channel. For runners, cyclists and triathletes.",
     "crumbs": [("Home", B), ("Work with me", None)]},
]

CSS = (".pg{max-width:760px;margin:0 auto}"
       ".pg-eyebrow{font:500 14px/1.2 var(--body-f);letter-spacing:.06em;text-transform:uppercase;color:var(--sub);margin:0 0 6px}"
       ".pg h2{margin-top:8px}.pg h3{font:700 22px/1.15 var(--head-f);color:var(--head);margin:0 0 4px}"
       ".pg p,.pg li{font-size:17px;line-height:1.7}"
       ".pg-hero{margin:8px 0 40px}.pg-sec{margin:0 0 40px}"
       ".pg-note{font-size:14px!important;color:var(--sub)}"
       ".pg-steps{list-style:none;margin:0;padding:0;counter-reset:s}"
       ".pg-steps li{counter-increment:s;position:relative;padding:0 0 18px 52px}"
       ".pg-steps li::before{content:counter(s);position:absolute;left:0;top:0;width:36px;height:36px;border-radius:50%;"
       "background:var(--panel);color:var(--chalk);font:700 20px/36px var(--head-f);text-align:center}"
       ".pg-steps p{margin:0}"
       ".pg-how{list-style:none;margin:0 0 20px;padding:0}.pg-how li{padding:12px 0;border-bottom:1px solid var(--line)}"
       ".pg-step{display:block;font:700 15px/1.2 var(--head-f);letter-spacing:.06em;text-transform:uppercase;color:var(--sub);margin-bottom:2px}"
       ".pg-offer{margin:24px 0 40px}.pg-offer h2{margin-top:0}"
       ".pg-support{padding-left:20px}"
       ".pg-close{margin:0 0 24px}.pg-close h2{color:var(--chalk)}.pg-close p{color:var(--chalk)}"
       ".pg-sign{font-style:italic}"
       ".pg details{border-bottom:1px solid var(--line);padding:14px 0}"
       ".pg summary{font:500 17px var(--body-f);color:var(--head);cursor:pointer}.pg details p{margin:10px 0 0}"
       ".pg .warn p,.pg p.warn{margin:20px 0}")


def build():
    _, toggle_js = T.parts(T.read_ref("tools-index.html"))[1:3]
    _, ver = T.build_css()
    for p in PAGES:
        with open(os.path.join(HERE, "pages", p["src"]), encoding="utf-8") as f:
            main = f.read()
        intake = (f'<p><a class="cta" href="{esc(INTAKE_URL)}">Start the intake</a> <span class="pg-note">(about 5 minutes)</span></p>'
                  if INTAKE_URL else "")
        main = main.replace("{{BOOK_URL}}", BOOK_URL).replace("{{INTAKE_BUTTON}}", intake)
        page = p["url"]
        ld = [ORG, {"@type": "WebPage", "@id": page + "#page", "name": p["title"].split(" · ")[0], "url": page,
                    "description": p["desc"], "publisher": {"@id": B + "#org"}}, T.crumbs_ld(p["crumbs"])]
        faq = T.faq_ld(main)
        if faq:
            ld.append(faq)
        out = (T.head(p["title"], p["desc"], page, OG_IMAGE, "achedbody", ver, CSS, ld)
               + T.shell(main, toggle_js, p["crumbs"], current=None) + "</body>\n</html>\n")
        if p.get("noindex"):
            out = out.replace('<meta name="robots" content="index, follow, max-image-preview:large">',
                              '<meta name="robots" content="noindex, follow">')
        out = T.relative_links(out)
        check(out, p["out"])
        write(p["out"], out)
    print(f"built {len(PAGES)} pages: " + ", ".join(p["out"] for p in PAGES))
    if not INTAKE_URL:
        print("WARNING: INTAKE_URL is empty, so /private-call/booked/ has no intake button. Add the Google Form link before it goes live.")


if __name__ == "__main__":
    build()
