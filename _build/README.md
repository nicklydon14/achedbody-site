# Page builds

`index.html` and the nine `fix-your-*/index.html` guide pages are generated. Don't edit it by hand; edit the files here and rebuild:

```bash
python3 _build/build_home.py                     # rebuild the homepage
python3 _build/build_guides.py                   # rebuild the body guide pages
python3 _build/build_home.py --refresh-videos    # pull the latest YouTube videos first (RSS + Videos + Shorts tabs)
python3 _build/render_images.py                  # re-render guide share images and article card images
```

Nothing in `_build/` is deployed (see `.assetsignore`).

| File | What it controls |
|---|---|
| `body-areas.json` | Hotspots, body-area cards and pain-finder search data |
| `home.json` | SEO title/description, feature flags, series races, toolkit, services |
| `videos.json` | Latest videos (written by `--refresh-videos`) |
| `home.template.html` | Page markup |
| `ab-home.css` | Styles (inlined into the page at build time) |
| `../assets/home/ab-home.js` | Pain finder, mobile menu, analytics events |
| `old-homepage.html` | The previous homepage, for a quick restore |
| `finder-test.html` | Open in headless Chrome to test searches, hotspot taps and tap-target overlap |

## Add an article to the pain finder
Add `["Article title", "article-slug/"]` to that area's `articles` list in `body-areas.json`. The first 3 show in search results. Then rebuild.

## Add a body area
Add an object to `body-areas.json` with an `id`, `label`, `x`/`y` (in the 360×430 body figure; front body is x 0–180, back is 180–360), `kw` keywords, `blurb`, `tools`, and `hub`/`articles` if content exists. An area with no `hub` and no `articles` shows as "Coming soon". Rebuild, then run `finder-test.html` to make sure the new spot doesn't overlap a neighbour on a 360px phone.

## Switches in `home.json` → `flags`
- `showNewsletter`, `showToolWaitlist`: keep `false` until an email provider (MailerLite or Kit) is connected. The forms have no backend.
- `showBaselineButton`: turn on when a baseline-tests page exists.
- `showRecoveryKit`: needs photos, affiliate links and an FTC disclosure first.
- `series.currentRace`: which race tile gets the Ember border (1, 2, 3, or 0 for none).
- `series.photo`: swap the series photo by replacing `assets/home/nick-still.jpg` (keep 4:3).

## Analytics
Google Analytics 4 (`G-N31V4D8FBY`, set as `GA_ID` in `ab_site.py`) is on every page through `head_common()`. It loads only on achedbody.com, so Cloudflare previews and local tests don't send data. Pages send events with `window.abTrack(name, params)`: the homepage `pain_search {query, matched_area}` and `pain_spot {area}`; the tools `tool_use`, `tool_copy`, `tools_search` and `tools_filter`.

## Body guide pages
All nine "Fix your…" pages come from one template (`guide.template.html` + `ab-guide.css`) and one data file, `body-guides.json`.
Shared header, footer and body figure live in `ab_site.py`, so the homepage and guides always match.

- **Edit copy:** change the guide's entry in `body-guides.json` (intro, tags, steps, articles, related, red flags, tool, bottom CTA, SEO title/description), then rebuild.
- **Add an article to a guide:** add it to the right group (`trigger`, `stretch` or `understand`) with `title`, `url`, `type`, `excerpt`, `imageLabel` and `spot` (x/y on the body figure). Empty groups disappear along with their jump link.
- **Add a new guide (e.g. ankles):** add an entry with a new `url` like `/fix-your-ankles/`. The page is generated there. Add the URL to `sitemap.xml` too.
- **Videos** are matched automatically from each video's title (long-form first, then Shorts). If nothing matches, the video cards hide and the "All … videos on YouTube" button stays.
- **Images:** `render_images.py` writes a 1200x630 share image per guide (`assets/guides/og/`) and a 1200x675 PNG + WebP card image per article (`assets/articles/`, with `manifest.json` giving alt text = article title).
- **`/body-guides/`** is built by `build_guides.py` too, from the `index` block in `body-guides.json` plus the homepage's area grid (same order as `home.json` → `areaOrder`).
- **Article share images:** after `render_images.py`, run `python3 _build/apply_article_images.py` to point each article's `og:image` at its card image.
- `old-pages/` holds the previous guide pages and `/body-guides/` for a quick restore.

## Tools pages (`/tools/`)
`/tools/` and the five live tools (pace calculator, treadmill incline calculator, race time predictor, heart rate zone calculator, split planner) are generated. Edit the files here and rebuild:

```bash
python3 _build/build_tools.py            # rebuild /tools/ and every live tool page
python3 _build/build_tools.py --images   # also re-render the share images in assets/tools/og/ (needs Node + Playwright)
```

| File | What it controls |
|---|---|
| `tools-reference/*.html` | The tested tool files from the handoff. Each page's `<main>` and tool script are copied from here unchanged |
| `tools-reference/shelved/` | Tools Nick shelved (the training pace calculator, 2026-12-03). Not built, listed or linked |
| `tools-reference/TOOLS_HANDOFF.md`, `BRAND_GUIDE.md` | The spec (2026-12-03 update) and brand guide v1.1 |
| `tools.json` | Index cards (name, text, icon, categories, keywords), which tools are live, page titles/descriptions |
| `build_tools.py` → `COPY_FIXES` | Small copy corrections on top of the reference files (never the math), e.g. "Predicted 10K" |
| `../assets/js/tools/core.js` | Generated: the helpers the predictor, heart rate and split planner share (`window.abCore`) |
| `ab-tools-shell.css` | Header/footer styles for the tools pages (merged into `assets/css/ab-tools.css`) |
| `../assets/js/ab-tools-index.js` | Search and category filter on `/tools/` (cards are in the HTML, so it works without JS) |
| `qa/test-tools.js` | Playwright acceptance tests from the handoff (5.4) plus widths, themes, console and no-JS checks |
| `qa/brand-check.js` | Checks the rendered pages against the brand guide: palette, fonts, contrast, Ember use |

- **Links to tools that aren't live** are written as plain text automatically, so nothing 404s.
- **Put a coming-soon tool live:** add its reference file, set `"live": true` in `tools.json` with `title`, `desc` and `ogLabel` under `page`, add its analytics hook to `TRACK_JS` in `build_tools.py`, run the build with `--images`, add its URL to `sitemap.xml`, add it to the homepage toolkit (`tools` and `toolkitOrder` in `home.json`), add its test cases to `qa/test-tools.js`, then run the site check.
- **Analytics:** each tool sends `tool_use` (debounced, once a result is valid) and `tool_copy`; `/tools/` sends `tools_search` and `tools_filter`. See Analytics above.

## Article template (articles moving off the WordPress layout)
Every article is generated from one template (spec: `ARTICLE_TEMPLATE_HANDOFF.md`): all of them are listed in `articles.json` (calf pilot 2026-12-06, the rest 2026-12-09). Only the utility pages (`/about/`, `/blog/`, `/home/`, `/policy/`, `/products-and-services/`, `/ultimate-guides-to-fix-your-body/`) are still older pages, edited in place.

```bash
python3 _build/build_articles.py                   # rebuild every templated article + assets/css/ab-article.css
python3 _build/build_articles.py --refresh-videos  # re-fetch video titles, upload dates and Short/long-form
```

| File | What it controls |
|---|---|
| `article-source/<slug>.html` | Nick's original article body, copied verbatim from the old page. **His words live here**; edit copy here, never in the output |
| `articles.json` | Per article: body guide, type tag, publish date, SEO title/description, hero + alt text, share image, "Keep going" picks, image alt text, the mechanical `fixes` (exact find/replace, each with a note for Nick) and `flags` (questions for Nick) |
| `article-videos.json` | One record per YouTube ID (title, upload date, Short or long-form), shared by every article so the same video always gets the same title |
| `ab-article.css` | Template styles. Built with `ab-home.css`, `ab-guide.css`, `ab-media.css`, `ab-theme.css`, `ab-dark.css` into `assets/css/ab-article.css` (one cached file for all articles) |
| `ab-media.css` + `../assets/js/ab-media.js` | Figures, image rows, Shorts, long-form videos and the lightbox. **Shared with the two pillar guides** (`build_stretch.py` inlines the CSS), so media looks the same everywhere. Edit once here |
| `body-guides.json` | The line-art hero (figure view and the article's spot) and share image (its card in `assets/articles/`), breadcrumb area, rail card, "Keep going" cards and the bottom CTA come from the article's body guide |
| `qa/reports/articles.md` | Written on every build: the fix list and flag list per article, for Nick's review |

- **Move an article onto the template:** `python3 _build/import_articles.py <slug>` copies its `.article-wrap` into `article-source/<slug>.html` and drafts its `articles.json` entry (guide, type, date, title, description, old hero, image sizes). Then fill in what it can't: an SEO title of 60 characters or fewer, image alt text, fixes and flags. Rebuild, then diff the text before vs after.
- **Old WordPress layouts** (groups, columns, galleries, `<center>`, button rows) are flattened into reading order; no text is dropped. A gallery's own caption goes under its photo row.
- **`videoLinks`:** on the old site some YouTube *text links* were turned into video boxes mid-sentence, losing the link words. `videoLinks` gives the words back (recovered from Nick's Word docs): they become the link again and the video follows the paragraph (unless it's already shown elsewhere in the article). `""` = there were no words (the empty brackets go); `"?title"` = words not found, the video's YouTube title stands in and the article has a flag for Nick.
- **`hub`:** an article with no body guide (`what-happens-in-the-body-when-you-stretch`) uses a hub from `hubs` in `articles.json` for its breadcrumb, rail card, "Keep going" and CTA. With no `heroDots`, its hero shows the whole body, front and back.
- **"Keep going"** defaults to one card from each of the guide's groups in turn (trigger points, stretching, explainers); `related` overrides it.
- **Heroes:** a line-art body figure on a Pine band for now (Nick, 2026-12-06: the old title-card images repeated the H1; they're removed from the page, the files stay). Nick wants better hero images later, possibly made with Higgsfield; add them per article when they exist. A long-form video still takes the featured slot.
- Media keeps its place in the reading order: one image → `.ab-side`, images together → `.ab-row`, Shorts together → one `.ab-vids`, a long-form video → full-width 16:9. Linked images keep their link instead of the lightbox.
- `apply_site_shell.py`, `apply_meta.py` and `apply_article_images.py` leave templated articles alone (their header, footer, description and share image come from the template).

## Site-wide pages and fixes
```bash
python3 _build/build_sitemap.py      # rebuild /sitemap/ (the page for people) from sitemap.xml
python3 _build/apply_site_shell.py   # put the current shared header and footer on the older article pages
python3 _build/apply_meta.py         # apply meta-descriptions.json to the older pages
python3 _build/build_redirects.py    # rewrite _redirects (301s for trailing slashes and renamed pages)
```
- **Header and footer everywhere:** the homepage, body guides, tools and sitemap get them from `ab_site.py` when built. The older article pages aren't generated, so `apply_site_shell.py` swaps them in between `<!--ab:header-->` / `<!--ab:footer-->` markers. After changing the nav or footer in `ab_site.py`, run every build script plus `apply_site_shell.py`.
- **Dark mode switch:** the sun/moon switch sits left of the logo on every page (`TOGGLE`, `TOGGLE_JS` and `THEME_HEAD` in `ab_site.py`; styles in `ab-theme.css`). Dark colors: tools in their own CSS, homepage and guides in `ab-dark.css`, older articles in `apply_site_shell.py` (`ab-site.css`). A new page style needs dark colors before it ships.
- **`sitemap.xml`** is the list search engines read (linked from `robots.txt`). Add new pages there; `/sitemap/` and `_redirects` are built from it and from the page folders.
- **Renamed a page?** Add the old → new URL to `MOVED` in `build_redirects.py` and rebuild `_redirects`.
- **Release order after edits:** `build_home.py`, `build_guides.py`, `build_tools.py`, `build_articles.py`, `build_sitemap.py`, `apply_site_shell.py`, `apply_meta.py`, `build_redirects.py`. The site check below runs them all.

## Deploys and previews

- **Production:** Cloudflare Workers Builds deploys the `main` branch (`wrangler.jsonc`; `.assetsignore` keeps `_build/` and `.github/` off the site).
- **Previews:** every push to another branch gets a preview build (`npx wrangler preview`). The link shows in the Worker's **Previews** tab in Cloudflare, and on the pull request when there is one. Check a preview before merging to `main`.

## Site check (run before every push)

```bash
python3 _build/qa/site_check.py                  # build, audit, LibreCrawl crawl, browser tests
python3 _build/qa/site_check.py --skip-browser   # quicker while iterating
```

1. Rebuilds every page in release order.
2. Audits every page's HTML: title, description, canonical, Open Graph, JSON-LD, H1, `lang`, image alt, `sitemap.xml` against the page folders, internal links (missing pages, links that hit a redirect, links to tools that aren't live), the shared header and footer.
3. Serves the site with `wrangler dev` (the same files and `_redirects` Cloudflare serves) and checks every sitemap URL returns 200 and its slashless version 301s to it.
4. Crawls it with LibreCrawl (installed into `_build/.cache/` on first run): any internal link or page that isn't 200, links to redirects, orphan pages, and LibreCrawl's SEO checks.
5. Runs `qa/test-tools.js`.

It passes on **0 errors and 0 new warnings**. `qa/seo-baseline.json` holds the known warnings on older pages (long WordPress titles, two H1s, no structured data); new or changed pages must be clean. After fixing some of those, run with `--update-baseline` so the list shrinks. The full report is `qa/reports/site-check.md` (not committed). External links and images can't all be checked from the build sandbox, so the report says so; spot-check them on the Cloudflare preview.
