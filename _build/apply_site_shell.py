#!/usr/bin/env python3
"""Put the shared site header and footer (ab_site.header/footer) on the older article pages.

Usage (repo root): python3 _build/apply_site_shell.py

The older pages (exported from WordPress) aren't generated, so this edits them in place. The new header and footer
sit between <!--ab:header--> / <!--ab:footer--> markers, so running it again picks up any change to the shared
header or footer (nav items, footer links). Their old header/footer CSS is removed so it can't restyle the new markup;
the shell styles come from assets/css/ab-site.css. Generated pages (homepage, body guides, tools, sitemap) are skipped.
"""
import glob, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ab_site import B, HERE, ROOT, head_common, header, footer, write

# Old header/footer rules, identical on every older page. Removed once; later runs find nothing to remove.
OLD_CSS = [
    re.compile(r"/\* NAV \*/\n.*?(?=\n/\* HERO \*/)", re.S),
    re.compile(r"/\* FOOTER \*/\n.*?(?=\n/\* MOBILE \*/)", re.S),
    re.compile(r"/\* ===== FOOTER REDESIGN ===== \*/\n.*?(?=\n/\* ===== HEADER WIDER ===== \*/)", re.S),
    re.compile(r"/\* ===== HEADER WIDER ===== \*/\n.*?(?=\n</style>)", re.S),
    re.compile(r"\n  nav ul\{display:none\}"),
    re.compile(r"\n  \.footer-inner\{flex-direction:column;text-align:center\}"),
]
HEAD_START, HEAD_END = "<!--ab:head-->", "<!--/ab:head-->"


def site_css():
    """assets/css/ab-site.css: the tools shell styles (header, footer) on fixed light-mode colours."""
    with open(os.path.join(HERE, "ab-tools-shell.css"), encoding="utf-8") as f, open(os.path.join(HERE, "ab-theme.css"), encoding="utf-8") as g:
        shell = re.sub(r"\n\s*", "", re.sub(r"/\*.*?\*/", "", f.read() + g.read(), flags=re.S))
    shell = re.sub(r"@supports not \(color:light-dark\(#000,#fff\)\)\{.*?\}\}", "", shell)  # tools-only theme fallback
    out = ("/* Shared header and footer for pages that aren't generated yet. Built by _build/apply_site_shell.py from "
           "_build/ab-tools-shell.css. Don't edit by hand. */\n"
           ":root{--panel:#1F3A33;--sub:#5A5D62;--line:#DCD7CB}\n" + shell + "\n"
           ".ab-header,.ab-footer{font-family:var(--ab-font-body);line-height:1.6;text-align:left}\n"
           ".ab-footer a{text-decoration:underline;text-decoration-color:var(--ab-ember);text-underline-offset:3px}\n"
           ".ab-nav a,.ab-footer .ab-logo{text-decoration:none}\n"
           "/* Older article bodies: fixed-width video embeds would scroll the page sideways on phones */\n"
           ".article-wrap iframe{max-width:100%}\n"
           "/* Dark mode (switch in the header): swap the older pages' colour variables to the dark palette */\n"
           ":root[data-theme=dark]{color-scheme:dark;--panel:#14271F;--black:#E6E3DB;--dark:#E6E3DB;--white:#1F3A33;"
           "--light:#28483F;--border:#3D6157;--mid:#B9C9BC}\n"
           ":root[data-theme=dark] .hero-text{color:#fff}\n"
           "/* Orange text labels: Ember tint so they stay readable on Pine */\n"
           ":root[data-theme=dark] :is(.section-label,.guide-card-body .arrow,.blog-card-body .read-more,.body-link:hover,.body-link::before){color:#F5C9B3}\n"
           ":root[data-theme=dark] .about-strip p{color:#111}\n"
           ":root[data-theme=dark] .about-strip .logo-wrap{background:#111}\n"
           ":root[data-theme=dark] .article-wrap [style*=\"background-color: #ffffff\"]{background-color:transparent!important}\n")
    write("assets/css/ab-site.css", out)
    import hashlib
    return hashlib.md5(out.encode()).hexdigest()[:8]


def relative(markup):
    return re.sub(r"<a\s[^>]*>", lambda m: m.group(0).replace('href="' + B, 'href="/'), markup)


def generated(html):
    return 'class="ab-header' in html and "<!--ab:header-->" not in html


def apply(path, ver):
    with open(path, encoding="utf-8") as f:
        html = f.read()
    if generated(html):
        return False
    before = html
    hdr = "<!--ab:header-->\n" + relative(header(tools_href=B + "tools/")) + '\n<div id="main" tabindex="-1"></div>\n<!--/ab:header-->'
    ftr = "<!--ab:footer-->\n" + relative(footer()) + "\n<!--/ab:footer-->"
    if "<!--ab:header-->" in html:
        html = re.sub(r"<!--ab:header-->.*?<!--/ab:header-->", lambda m: hdr, html, flags=re.S)
    else:
        html, n = re.subn(r"<header>.*?</header>", lambda m: hdr, html, count=1, flags=re.S)
        assert n == 1, f"{path}: no <header> found"
    if "<!--ab:footer-->" in html:
        html = re.sub(r"<!--ab:footer-->.*?<!--/ab:footer-->", lambda m: ftr, html, flags=re.S)
    else:
        html, n = re.subn(r"<footer>.*?</footer>", lambda m: ftr, html, count=1, flags=re.S)
        assert n == 1, f"{path}: no <footer> found"
    for rx in OLD_CSS:
        html = rx.sub("", html)
    head = (f"{HEAD_START}\n{head_common()}\n<link rel=\"stylesheet\" href=\"/assets/css/ab-site.css?v={ver}\">\n"
            f"<script>document.documentElement.className+=' js'</script>\n{HEAD_END}")
    if HEAD_START in html:
        html = re.sub(re.escape(HEAD_START) + ".*?" + re.escape(HEAD_END), lambda m: head, html, flags=re.S)
    else:
        html = html.replace("</head>", head + "\n</head>", 1)
    if html != before:
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
    return html != before


if __name__ == "__main__":
    ver = site_css()
    pages = sorted(glob.glob(os.path.join(ROOT, "*", "index.html")))
    changed = [os.path.relpath(p, ROOT) for p in pages if apply(p, ver)]
    print(f"ab-site.css v{ver}; updated {len(changed)} older pages")
