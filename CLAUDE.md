# achedbody.com: how changes get made

achedbody.com is a **static HTML site on Cloudflare Workers** (static assets, `wrangler.jsonc`). It is not WordPress: ignore WordPress, PHP, Yoast or plugin instructions in older docs. Owner: Nick.

- Every page is `slug/index.html`, served at `https://achedbody.com/slug/` (always with the trailing slash).
- **Generated pages** (homepage, body guides, `/tools/`, `/sitemap/`) are built by the scripts in `_build/`: edit their JSON, templates and CSS there, never the output HTML. **Older articles** (the WordPress export) are edited in place; `apply_site_shell.py` and `apply_meta.py` maintain their header, footer and descriptions. `_build/README.md` says which file controls what.
- Nothing in `_build/` is deployed (`.assetsignore`).

## The process for every change

1. **Branch.** Work on the session's branch, never on `main`.
2. **Make the change** in the source files (see above). For a new tool or page from a handoff, put the reference files in `_build/tools-reference/` and port their JS unchanged.
3. **Update links and URLs.**
   - New page: add it to `sitemap.xml` (`/sitemap/` and `_redirects` are rebuilt from it) and link to it from at least one page, so it isn't an orphan.
   - **Never rename, move or remove a live URL without asking Nick first.** A changed URL starts from zero in search results unless the old one 301s to the new one, and even then it can dip for a while. Bring him the old URL, the proposed new one and why. Once he agrees: add old → new to `MOVED` in `_build/build_redirects.py`, change the URL in `sitemap.xml`, and update every internal link to the new URL. The site check fails on any live URL (in `sitemap.xml` on `main`) that's missing from the branch, and lists every link still pointing at the old URL.
   - A tool going live: flip `live` in `_build/tools.json`; links to it turn from plain text into real links on rebuild.
4. **Run the site check** and fix everything it reports:
   ```bash
   python3 _build/qa/site_check.py
   ```
   It rebuilds every page, audits the technical SEO, serves the site locally, crawls it with **LibreCrawl**, and runs the browser tests. It must end with **0 errors, 0 new warnings**. Never add to `_build/qa/seo-baseline.json` to make a check pass: the baseline only holds old warnings on older pages and should only shrink (`--update-baseline` after fixing some of them, or when Nick agrees to accept something).
5. **Push the branch.** Cloudflare builds a preview of it (the "Workers Builds" check on the commit). Confirm the build succeeded and point Nick to the preview in the Cloudflare dashboard (Workers & Pages → achedbody-site → Previews).
6. **Go live only when Nick approves the preview:** open a pull request to `main` and merge it. Cloudflare deploys `main`; confirm that build succeeded.

## Technical SEO standard (every new or changed page)

- `<title>`: unique, 60 characters or fewer, ending `· achedbody`.
- Meta description: unique, 70–160 characters.
- Canonical: `https://achedbody.com/slug/`, absolute, with the trailing slash; `og:url` the same.
- Open Graph: `og:title`, `og:description`, `og:url`, `og:type`, `og:image` (1200×630).
- One H1. `<html lang="en">` and a viewport meta tag.
- JSON-LD: at least `BreadcrumbList` and the page's own type (`WebPage`, `WebApplication`, `CollectionPage`, `FAQPage`…).
- Content in the HTML itself, not injected by JS.
- Internal links root-relative with the trailing slash (`/tools/`), never to a redirect or to a page that isn't live.
- In `sitemap.xml`, reachable by links, and listed on `/sitemap/` (automatic once it's in `sitemap.xml`).
- Shared header (with the sun/moon theme switch) and shared footer, and dark styles that work with the switch.

## Brand and copy

- Brand guide: `_build/tools-reference/BRAND_GUIDE.md` (palette, fonts, contrast). `_build/qa/brand-check.js` checks it.
- Copy rules from Nick: American spelling; sentence case; no one-size-fits-all effort claims; no roadmap or teaser lines about upcoming tools.

## Ask Nick before you

- Push anything live (show the preview first).
- Change the Google Analytics ID (`GA_ID` in `_build/ab_site.py`, on every page) or add another tracking tag.
- Change the header or footer beyond what was asked.
- Rename, move or remove any live URL (see step 3), or delete or move an existing file.
- Change approved copy, including health and safety copy.
