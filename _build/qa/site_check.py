#!/usr/bin/env python3
"""Site check: run before every push. Builds the site, serves it locally, then checks technical SEO and links.

Usage (repo root):
  python3 _build/qa/site_check.py                    # build + audit + LibreCrawl crawl + browser tests
  python3 _build/qa/site_check.py --no-build         # check the files as they are
  python3 _build/qa/site_check.py --skip-browser     # skip the Playwright tests (quicker while iterating)
  python3 _build/qa/site_check.py --update-baseline  # accept the current warnings as known (only after Nick agrees)

Steps:
  1. Build: every build script, in release order (README "Release order").
  2. Audit: reads every page's HTML. Title, meta description, canonical, Open Graph, JSON-LD, H1, lang, image alt,
     sitemap.xml against the page folders, internal links (missing pages, links that hit a redirect, links to tools
     that aren't live), the shared header (theme switch, no-flash script), footer (Sitemap link) and GA4 tag, and
     any live URL (sitemap.xml on main) that was removed or renamed, which needs Nick's approval.
  3. Serve: `npx wrangler dev` on 127.0.0.1:8787, the same files and _redirects Cloudflare serves.
  4. HTTP: every sitemap URL returns 200; the slashless version 301s to it; private files (CLAUDE.md, _build/) 404.
  5. LibreCrawl: full crawl from the homepage. Fails on any internal link or page that isn't 200 (a link that hits a
     redirect must be updated to the final URL) and lists sitemap pages the crawl never reached (orphans).
  6. Browser: _build/qa/test-tools.js (tool test cases, every width, light and dark, console errors).

Errors always fail. Warnings fail only when they're new: _build/qa/seo-baseline.json lists the known warnings on
older pages, so new and changed pages have to be clean and the site can't get worse. The report is written to
_build/qa/reports/site-check.md (not committed).
"""
import argparse, glob, html, http.cookiejar, json, os, re, shutil, signal, subprocess, sys, time, urllib.error, urllib.request
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.dirname(HERE)
ROOT = os.path.dirname(BUILD)
SITE = "https://achedbody.com"
LOCAL = "http://127.0.0.1:8787"
LC_PORT = 5001  # not 5000: macOS AirPlay Receiver holds it; passed to LibreCrawl as PORT
CACHE = os.path.join(BUILD, ".cache")
BASELINE = os.path.join(HERE, "seo-baseline.json")
REPORT = os.path.join(HERE, "reports", "site-check.md")
RELEASE_ORDER = ["build_home.py", "build_guides.py", "build_tools.py", "build_pages.py", "build_sitemap.py", "apply_site_shell.py",
                 "apply_meta.py", "build_redirects.py"]
TITLE_MAX, DESC_MIN, DESC_MAX = 60, 70, 160
NOINDEX_OK = {"/private-call/booked/"}  # pages allowed to carry noindex (the post-booking page)
NOT_IN_SITEMAP_OK = {"/home/", "/private-call/booked/"}  # page folders deliberately left out of sitemap.xml (/home/ is the old WordPress homepage; /private-call/booked/ is the noindex post-booking page)

errors, warnings, notes = [], [], []


def err(src, issue, url, detail=""):
    errors.append((src, issue, url, detail))


def warn(src, issue, url, detail=""):
    warnings.append((src, issue, url, detail))


# ---------------------------------------------------------------- 1. build
def build():
    for s in RELEASE_ORDER:
        r = subprocess.run([sys.executable, os.path.join(BUILD, s)], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"build failed: {s}\n{r.stdout}\n{r.stderr}")
        print(f"  built: {s}: {r.stdout.strip().splitlines()[-1] if r.stdout.strip() else 'ok'}")


# ---------------------------------------------------------------- 2. audit
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.titles, self.meta, self.links, self.canon, self.h1, self.ld, self.imgs_no_alt = [], {}, [], [], 0, [], 0
        self.lang, self.ids, self._t, self._ld, self._buf = None, set(), False, False, []

    def handle_starttag(self, tag, a):
        a = dict(a)
        if tag == "html":
            self.lang = a.get("lang")
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "title":
            self._t, self._buf = True, []
        elif tag == "meta":
            k = a.get("name") or a.get("property")
            if k:
                self.meta.setdefault(k.lower(), []).append(a.get("content") or "")
        elif tag == "link" and (a.get("rel") or "").lower() == "canonical":
            self.canon.append(a.get("href") or "")
        elif tag == "a" and a.get("href"):
            self.links.append(("a", a["href"]))
        elif tag in ("img", "script", "link", "source", "iframe") and (a.get("src") or (tag == "link" and a.get("href"))):
            if tag == "link" and (a.get("rel") or "") not in ("stylesheet", "icon", "apple-touch-icon", "preload"):
                pass
            else:
                self.links.append((tag, a.get("src") or a.get("href")))
            if tag == "img" and a.get("alt") is None:
                self.imgs_no_alt += 1
        elif tag == "h1":
            self.h1 += 1
        if tag == "script" and a.get("type") == "application/ld+json":
            self._ld, self._buf = True, []

    def handle_endtag(self, tag):
        if tag == "title" and self._t:
            self.titles.append("".join(self._buf).strip()); self._t = False
        if tag == "script" and self._ld:
            self.ld.append("".join(self._buf)); self._ld = False

    def handle_data(self, d):
        if self._t or self._ld:
            self._buf.append(d)


def page_files():
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "**", "index.html"), recursive=True)):
        rel = os.path.relpath(f, ROOT)
        if rel.startswith(("_build", ".", "node_modules", "assets")):
            continue
        url = "/" if rel == "index.html" else "/" + os.path.dirname(rel) + "/"
        out[url] = f
    return out


def redirects():
    rules = {}
    p = os.path.join(ROOT, "_redirects")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            parts = line.split()
            if len(parts) >= 2 and not line.startswith("#"):
                rules[parts[0]] = (parts[1], parts[2] if len(parts) > 2 else "302")
    return rules


def sitemap_urls():
    s = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    return [u.replace(SITE, "") for u in re.findall(r"<loc>([^<]+)</loc>", s)]


def live_tools():
    data = json.load(open(os.path.join(BUILD, "tools.json"), encoding="utf-8"))
    return {f"/tools/{t['slug']}/": t["live"] for t in data["tools"]}


def audit():
    pages, rules, smap, tools = page_files(), redirects(), sitemap_urls(), live_tools()
    titles, descs = {}, {}
    for u in smap:
        if u not in pages and not os.path.exists(os.path.join(ROOT, u.strip("/"))):
            err("audit", "In sitemap.xml but no page", u)
    # URLs that are live now (sitemap.xml on main) but gone from this branch: a removed or renamed page loses its
    # search ranking unless it 301s to its new URL, so every one needs Nick's approval.
    live = subprocess.run(["git", "-C", ROOT, "show", "origin/main:sitemap.xml"], capture_output=True, text=True)
    if live.returncode:
        warn("audit", "Couldn't read sitemap.xml on main to check for renamed pages", "/sitemap.xml", "run git fetch origin main")
    else:
        for u in [x.replace(SITE, "") for x in re.findall(r"<loc>([^<]+)</loc>", live.stdout)]:
            if u not in smap:
                to = rules.get(u, (None,))[0]
                err("audit", "Live URL removed or renamed: get Nick's approval first", u,
                    f"301s to {to}" if to else "and it has no 301 redirect (add it to MOVED in build_redirects.py)")
    if len(set(smap)) != len(smap):
        err("audit", "Duplicate URL in sitemap.xml", "/sitemap.xml")
    for u, f in pages.items():
        src = open(f, encoding="utf-8").read()
        p = Page(); p.feed(src)
        if u not in smap and u not in NOT_IN_SITEMAP_OK:
            err("audit", "Page not in sitemap.xml", u, "add it to sitemap.xml (then rebuild /sitemap/)")
        robots = " ".join(p.meta.get("robots", [])).lower()
        if "noindex" in robots and u not in NOINDEX_OK:
            err("audit", "noindex on a public page", u)
        # title
        if len(p.titles) != 1 or not p.titles[0]:
            err("audit", "Missing or duplicate <title>", u, f"{len(p.titles)} title tags")
        else:
            t = html.unescape(p.titles[0]); titles.setdefault(t, []).append(u)
            if len(t) > TITLE_MAX:
                warn("audit", "Title too long", u, f"{len(t)} chars (keep it to {TITLE_MAX}): {t}")
        # description
        d = p.meta.get("description", [])
        if len(d) != 1 or not d[0].strip():
            err("audit", "Missing or duplicate meta description", u, f"{len(d)} found")
        else:
            descs.setdefault(d[0], []).append(u)
            if not DESC_MIN <= len(d[0]) <= DESC_MAX:
                warn("audit", "Meta description length", u, f"{len(d[0])} chars (aim for {DESC_MIN}-{DESC_MAX})")
        # canonical
        want = SITE + u
        if len(p.canon) != 1:
            err("audit", "Missing or duplicate canonical", u, f"{len(p.canon)} found")
        elif p.canon[0] != want and u not in NOT_IN_SITEMAP_OK:
            err("audit", "Canonical isn't this page's trailing-slash URL", u, f"{p.canon[0]} (expected {want})")
        # Open Graph
        for k in ("og:title", "og:description", "og:url", "og:type", "og:image"):
            if not p.meta.get(k):
                warn("audit", f"Missing {k}", u)
        if p.meta.get("og:url") and p.canon and p.meta["og:url"][0] != p.canon[0]:
            err("audit", "og:url doesn't match the canonical", u, p.meta["og:url"][0])
        # basics
        if not p.lang:
            err("audit", "Missing <html lang>", u)
        if not p.meta.get("viewport"):
            err("audit", "Missing viewport meta", u)
        if p.h1 != 1:
            warn("audit", "Not exactly one H1", u, f"{p.h1} H1 tags")
        if p.imgs_no_alt:
            warn("audit", "Images without alt", u, f"{p.imgs_no_alt} images")
        if not p.ld:
            warn("audit", "No structured data (JSON-LD)", u)
        for block in p.ld:
            try:
                json.loads(block)
            except ValueError as e:
                err("audit", "Invalid JSON-LD", u, str(e)[:120])
        # shared header and footer
        if 'id="ab-theme"' not in src or "localStorage.getItem('ab-theme')" not in src:
            err("audit", "Shared header without the theme switch or no-flash script", u)
        if "googletagmanager.com/gtag/js?id=G-" not in src:
            err("audit", "Page without the Google Analytics tag", u, "it comes from head_common() in ab_site.py")
        if u != "/sitemap/" and 'href="/sitemap/"' not in src:
            err("audit", "Footer without the Sitemap link", u)
        # links
        for tag, href in p.links:
            check_link(u, tag, href, pages, rules, tools, p.ids)
    for t, us in titles.items():
        if len(us) > 1:
            err("audit", "Duplicate title", us[0], f"also on {', '.join(us[1:])}: {t}")
    for d, us in descs.items():
        if len(us) > 1:
            err("audit", "Duplicate meta description", us[0], f"also on {', '.join(us[1:])}")
    return pages, smap


def check_link(page, tag, href, pages, rules, tools, ids):
    href = html.unescape(href.strip())
    if href.startswith(("mailto:", "tel:", "javascript:", "data:")) or href.startswith("${"):
        return
    if href.startswith("#"):
        if len(href) > 1 and href[1:] not in ids and tag == "a":
            warn("audit", "Link to a missing #anchor on the page", page, href)
        return
    if href.startswith(("http://", "https://", "//")):
        if not re.match(r"https?://(www\.)?achedbody\.com(/|$)", href):
            return  # external: LibreCrawl reports these
        if tag == "a" and not href.startswith("https://achedbody.com/"):
            err("audit", "Internal link not on https://achedbody.com", page, href)
        path = re.sub(r"https?://(www\.)?achedbody\.com", "", href) or "/"
    elif href.startswith("/"):
        path = href
    else:
        path = os.path.normpath(os.path.join(page, href)).replace(os.sep, "/") + ("/" if href.endswith("/") else "")
    path = path.split("#")[0].split("?")[0] or "/"
    if path in pages or os.path.isfile(os.path.join(ROOT, path.lstrip("/"))):
        return
    if path in tools and not tools[path]:
        err("audit", "Link to a tool that isn't live", page, path)
        return
    if path in rules:
        to, code = rules[path]
        err("audit", "Internal link hits a redirect: link to the final URL", page, f"{path} -> {to} ({code})")
        return
    if path + "/" in pages:
        err("audit", "Internal link without the trailing slash", page, f"{path} (use {path}/)")
        return
    err("audit", "Broken internal link", page, f"<{tag}> {path}")


# ---------------------------------------------------------------- 3. serve
def serve():
    if up(LOCAL + "/"):
        print(f"  using the server already on {LOCAL}")
        return None
    log = open(os.path.join(CACHE, "wrangler-dev.log"), "w")
    proc = subprocess.Popen(["npx", "-y", "wrangler@latest", "dev", "--port", "8787", "--ip", "127.0.0.1"], cwd=ROOT,
                            stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(120):
        if up(LOCAL + "/"):
            print(f"  wrangler dev on {LOCAL}")
            return proc
        time.sleep(1)
    stop(proc)
    sys.exit("wrangler dev didn't start: see _build/.cache/wrangler-dev.log")


def stop(proc):
    if proc:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        except PermissionError:          # some sandboxes refuse group signals: stop the process itself
            proc.terminate()
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proc.kill()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect)


def fetch(url):
    try:
        r = OPENER.open(url, timeout=20)
        return r.status, r.headers.get("Location")
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Location")
    except Exception:
        return 0, None


def up(url):
    return fetch(url)[0] in (200, 301, 302, 307, 308)


# ---------------------------------------------------------------- 4. HTTP
def http_checks(smap):
    for u in smap:
        code, _ = fetch(LOCAL + u)
        if code != 200:
            err("http", f"Sitemap URL returns {code}", u)
        if u.endswith("/") and u != "/":
            code, loc = fetch(LOCAL + u.rstrip("/"))
            if code != 301 or not (loc or "").rstrip("/").endswith(u.rstrip("/")):
                err("http", "Slashless URL doesn't 301 to the trailing-slash URL", u.rstrip("/"), f"{code} -> {loc}")
    for private in ("/CLAUDE.md", "/_build/README.md", "/_build/qa/site_check.py", "/wrangler.jsonc", "/.assetsignore", "/.gitignore"):
        code, _ = fetch(LOCAL + private)
        if code != 404:
            err("http", "Private file is served on the site: add it to .assetsignore", private, f"got {code}")
    code, _ = fetch(LOCAL + "/this-page-does-not-exist/")
    if code != 404:
        err("http", "Missing pages don't return 404", "/this-page-does-not-exist/", f"got {code}")


# ---------------------------------------------------------------- 5. LibreCrawl
def librecrawl(smap):
    lc, venv = os.path.join(CACHE, "LibreCrawl"), os.path.join(CACHE, "lc-venv")
    py = os.path.join(venv, "bin", "python")
    if not os.path.exists(os.path.join(lc, "main.py")):
        print("  installing LibreCrawl (first run)")
        subprocess.run(["git", "clone", "-q", "--depth", "1", "https://github.com/PhialsBasement/LibreCrawl.git", lc], check=True)
    if not os.path.exists(py):
        subprocess.run([sys.executable, "-m", "venv", venv], check=True)
        subprocess.run([py, "-m", "pip", "install", "-q", "-r", os.path.join(lc, "requirements.txt")], check=True)
    commit = subprocess.run(["git", "-C", lc, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    log = open(os.path.join(CACHE, "librecrawl.log"), "w")
    srv = subprocess.Popen([py, "main.py", "--local"], cwd=lc, stdout=log, stderr=subprocess.STDOUT, start_new_session=True,
                           env={**os.environ, "PORT": str(LC_PORT), "BROWSER": "true"})  # BROWSER=true: no dashboard tab
    jar = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPCookieProcessor(jar))
    api = f"http://127.0.0.1:{LC_PORT}"

    def call(path, body=None):
        req = urllib.request.Request(api + path, data=json.dumps(body).encode() if body is not None else None,
                                     headers={"Content-Type": "application/json"})
        return json.loads(op.open(req, timeout=60).read() or "{}")

    try:
        for _ in range(60):
            try:
                op.open(api + "/", timeout=5).read(); break
            except Exception:
                time.sleep(1)
        else:
            sys.exit("LibreCrawl didn't start: see _build/.cache/librecrawl.log")
        settings = call("/api/get_settings")["settings"]
        settings.update(maxDepth=10, crawlDelay=0.05, concurrency=5)
        call("/api/save_settings", settings)
        call("/api/start_crawl", {"url": LOCAL + "/"})
        for _ in range(400):
            st = call("/api/crawl_status?stats_only=1")
            if st.get("status") in ("completed", "stopped") or st.get("is_running") is False and st.get("stats", {}).get("crawled"):
                break
            time.sleep(2)
        data = call("/api/crawl_status")
    finally:
        stop(srv)
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    json.dump(data, open(os.path.join(os.path.dirname(REPORT), "librecrawl.json"), "w"))

    local = lambda x: x.replace(LOCAL, "") or "/"
    crawled = {local(x["url"]): x for x in data.get("urls", []) if x.get("url", "").startswith(LOCAL)}
    print(f"  LibreCrawl {commit}: {len(data.get('urls', []))} URLs crawled, {len(data.get('issues', []))} issues")
    for u, x in crawled.items():
        if x.get("status_code") not in (200,):
            err("librecrawl", f"Internal URL returns {x.get('status_code')}", u, "linked from " + ", ".join(map(local, (x.get("linked_from") or [])[:3])))
    for ln in data.get("links", []):
        if not ln.get("is_internal"):
            continue
        s = ln.get("target_status")
        if s and s != 200:
            kind = "hits a redirect: link to the final URL" if 300 <= s < 400 else f"is broken ({s})"
            err("librecrawl", f"Internal link {kind}", local(ln["source_url"]), local(ln["target_url"]))
    for u in smap:
        if u not in crawled:
            warn("librecrawl", "Orphan page: in sitemap.xml but no link reaches it", u)
    unverified = set()
    for i in data.get("issues", []):
        u, issue, detail = i.get("url", ""), i.get("issue", ""), i.get("details", "")
        if issue == "Canonical URL Different" and detail.endswith(SITE + local(u)):
            continue  # crawled on 127.0.0.1; the canonical is the same path on achedbody.com
        if "Response Time" in issue:
            continue  # timed against the local test server, not Cloudflare
        if not u.startswith(LOCAL) or issue.startswith("Broken External") or "(No Response)" in issue:
            unverified.add(issue)  # external hosts: this sandbox often can't reach them
            continue
        (err if i.get("type") == "error" and issue != "No Structured Data" else warn)("librecrawl", issue, local(u), detail[:160])
    if unverified:
        notes.append("LibreCrawl couldn't check some external links or images (often blocked from this sandbox, not "
                     "broken): " + ", ".join(sorted(unverified)) + ". Spot-check them on the Cloudflare preview.")
    return commit


# ---------------------------------------------------------------- 6. browser
def browser():
    r = subprocess.run(["node", os.path.join(HERE, "test-tools.js"), LOCAL], cwd=ROOT, capture_output=True, text=True)
    last = (r.stdout.strip().splitlines() or ["no output"])[-1]
    print(f"  browser tests: {last}")
    for line in r.stdout.splitlines():
        if line.startswith("FAIL"):
            err("browser", "Test failed", "-", line[4:].strip()[:200])
    if r.returncode and "FAIL" not in r.stdout:
        err("browser", "Test run crashed", "-", (r.stderr or r.stdout)[-300:])


# ---------------------------------------------------------------- report
def key(w):
    return f"{w[0]}|{w[1]}|{w[2]}"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--no-build", action="store_true")
    ap.add_argument("--skip-crawl", action="store_true")
    ap.add_argument("--skip-browser", action="store_true")
    ap.add_argument("--update-baseline", action="store_true")
    a = ap.parse_args()
    os.makedirs(CACHE, exist_ok=True)
    print("1. build" + (" (skipped)" if a.no_build else ""))
    if not a.no_build:
        build()
    print("2. audit")
    pages, smap = audit()
    print(f"  {len(pages)} pages, {len(smap)} sitemap URLs")
    print("3. serve")
    proc = serve()
    commit = None
    try:
        print("4. http"); http_checks(smap)
        if not a.skip_crawl:
            print("5. librecrawl"); commit = librecrawl(smap)
        if not a.skip_browser:
            print("6. browser"); browser()
    finally:
        stop(proc)

    base = set(json.load(open(BASELINE))["warnings"]) if os.path.exists(BASELINE) else set()
    if a.update_baseline:
        json.dump({"_readme": "Known warnings on older pages, accepted on the date below. site_check.py fails only on "
                              "warnings not listed here. Shrink this list as pages get fixed; don't add new pages to it.",
                   "updated": time.strftime("%Y-%m-%d"), "warnings": sorted({key(w) for w in warnings})},
                  open(BASELINE, "w"), indent=1)
        print(f"baseline updated: {len(warnings)} known warnings")
        base = {key(w) for w in warnings}
    new = [w for w in warnings if key(w) not in base]
    fixed = len(base - {key(w) for w in warnings})

    lines = [f"# Site check, {time.strftime('%Y-%m-%d %H:%M')}", "",
             f"{len(pages)} pages, {len(smap)} sitemap URLs. LibreCrawl {commit or 'skipped'}.", "",
             f"**{len(errors)} errors, {len(new)} new warnings** ({len(warnings) - len(new)} known warnings on older pages"
             + (f", {fixed} of them now fixed: run with --update-baseline to drop them" if fixed else "") + ").", ""]
    for title, rows in (("Errors", errors), ("New warnings", new)):
        if rows:
            lines += [f"## {title}", ""] + [f"- [{s}] **{i}**: `{u}` {d}" for s, i, u, d in rows] + [""]
    if notes:
        lines += ["## Notes", ""] + [f"- {n}" for n in notes] + [""]
    known = {}
    for w in warnings:
        if key(w) in base:
            known[(w[0], w[1])] = known.get((w[0], w[1]), 0) + 1
    if known:
        lines += ["## Known warnings (baseline)", ""] + [f"- {n} × [{s}] {i}" for (s, i), n in sorted(known.items())] + [""]
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    open(REPORT, "w").write("\n".join(lines))
    print("\n" + "\n".join(lines[:4 + 1]))
    for s, i, u, d in (errors + new)[:40]:
        print(f"  {'ERROR' if (s, i, u, d) in errors else 'NEW  '} [{s}] {i}: {u} {d}")
    if len(errors + new) > 40:
        print(f"  ... {len(errors + new) - 40} more in {os.path.relpath(REPORT, ROOT)}")
    for n in notes:
        print("  note: " + n)
    print(f"report: {os.path.relpath(REPORT, ROOT)}")
    sys.exit(1 if errors or new else 0)


if __name__ == "__main__":
    main()
