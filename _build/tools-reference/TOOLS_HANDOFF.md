# achedbody.com tools: handoff for Claude Code

> **For Claude Code:** achedbody.com is a **static HTML site served by Cloudflare. It is not WordPress.** Ignore any WordPress, PHP, Yoast or plugin instructions in older docs. Your job: add a `/tools/` index page and finished, tested tools, **in two phases** (section 1). Read this file, then `BRAND_GUIDE.md` (v1.1: white light mode, optional Pine dark mode via a header toggle). The working tools are in `tools-reference/`. Each is one self-contained HTML file (markup, CSS, JS) that runs as-is in a browser.

Last updated: 2026-12-03. Owner: Nick.

---

## 0. First, find out how the site is deployed

Nick knows the site is HTML on Cloudflare, and that images and videos are served from there too (images load from `/images/`). He doesn't know the exact setup. Before changing anything:
1. Find the site's source: most likely a Git repo connected to **Cloudflare Pages**, or files uploaded with Wrangler or the Cloudflare dashboard. Ask Nick for access to whichever it is.
2. Work out the folder and URL pattern. Pages like `/fix-your-feet/` are probably `fix-your-feet/index.html`. Follow the same pattern for `/tools/…/`.
3. Note how pages share the header and footer: copied into each file, an include or build step, or JS. Follow the existing approach.
4. Find `sitemap.xml` and any `_redirects` or `_headers` files.
5. **Staging:** if it's Cloudflare Pages with Git, use a branch preview deployment as staging and show Nick the preview URL before merging. If it's direct upload, ask Nick how he wants to test before going live.

Tell Nick what you found in plain words before building.

---

## 1. Scope and phases

| Page | URL | Phase | Reference file |
|---|---|---|---|
| Tools index | `/tools/` | 1 | `tools-reference/tools-index.html` |
| Pace calculator | `/tools/pace-calculator/` | 1 | `tools-reference/pace-calculator.html` |
| Treadmill incline calculator | `/tools/treadmill-incline-calculator/` | 1 | `tools-reference/treadmill-incline-calculator.html` |
| Race time predictor | `/tools/race-time-predictor/` | 2 | `tools-reference/race-time-predictor.html` |
| Training pace calculator | `/tools/training-pace-calculator/` | 2 | `tools-reference/training-pace-calculator.html` |
| Heart rate zone calculator | `/tools/heart-rate-zone-calculator/` | 2 | `tools-reference/heart-rate-zone-calculator.html` |
| Split planner and pace band | `/tools/split-planner/` | 2 | `tools-reference/split-planner.html` |

- **Phase 1 (ship now):** the index, the pace calculator and the treadmill incline calculator. Every other tool shows on the index as **"Coming soon"** with no link.
- **Phase 2:** the other four tools, one at a time as Nick approves each. Going live means adding the page and flipping that tool to live on the index and the homepage toolkit (section 4.3).
- The index also lists three tools that **aren't built yet**: mileage ramp checker, mobility planner and body benchmark tracker. They show as "Coming soon". Don't create pages for them.
- **No links to pages that don't exist.** In phase 1, the pace calculator's explainer mentions the split planner and race time predictor. Render those as plain text (no `<a>`) until their pages ship.

### Decisions already made by Nick (don't re-ask)
- **URLs:** as in the table above.
- **Theme:** light by default; dark mode is optional via a toggle (section 3).
- **Light-mode background:** white page, Chalk cards.
- **Copy:** explainer copy ships as written. Copy tweaks come later.
- **Health copy:** the treadmill page's reliability warning and the "what incline running does to your body" section are approved.
- **Page titles and meta descriptions:** approved as in section 4.4, including the broader index title.
- **Coming soon:** stays on the index and in its meta description.
- **Analytics:** Google Analytics (GA4). See section 6.
- **Menu:** the "Tools" nav item points to `/tools/`.

---

## 2. How to read the reference files

These are **working code, not design mock-ups**. The JS has been tested and the numbers checked (section 5). **Port the JS logic as-is. Don't rewrite the math.**

Each file has:
- **`<head>`:** title, meta description, Google Fonts, a `<style>` block with the brand tokens (`light-dark()` values switched by `color-scheme`), and the one-line theme script (section 3).
- **`<header class="top">`:** wordmark, page label and the theme toggle button.
- **`<main>`:** the tool (inputs card + Pine result card), supporting sections, a Sage "fix it" callout, and the explainer `<article class="article">`.
- **`<footer>`:** the medical disclaimer, then a small toggle script.
- **The tool's `<script>` at the end of the body:** wrapped in `{ }`, no globals, no libraries. Four tools (predictor, training paces, heart rate zones, split planner) inline the same helper block for time parsing, formatting, the Daniels VDOT equations, Riegel, copy and `localStorage`. When those ship in phase 2, move it into `/assets/js/tools/core.js`.

---

## 3. Light mode, dark mode and the toggle

Full rules are in `BRAND_GUIDE.md` section 5.
- **Default is light** for every visitor, whatever their device setting.
- **The toggle** sits in the header: a button reading "Dark mode" (moon icon) in light mode and "Light mode" (sun icon) in dark mode, with `aria-pressed`.
- **The choice** is saved in `localStorage` as `ab-theme` and applies on every page.
- **No flash:** an inline script in `<head>`, before the CSS, sets `<html data-theme="dark">` when the saved choice is dark. Copy it exactly from a reference file.
- **Only show the toggle on pages that support dark mode.** In phase 1 that's the three tools pages. Older pages keep their current look, and ignore the saved choice, until they're rebuilt (homepage and body guides next). Never show a toggle that does nothing.

---

## 4. Implementation approach

### 4.1 Files
- `/tools/index.html`, `/tools/pace-calculator/index.html` and `/tools/treadmill-incline-calculator/index.html`, or whatever pattern the site already uses (section 0).
- Shared CSS in `/assets/css/ab-tools.css`, built from the reference `<style>` blocks. The five shared-shell files use identical base CSS; the pace calculator has a few extra rules. Keep the theme script inline in `<head>`, and the toggle and tool scripts as external files or inline, whichever fits the site.
- **Header:** use the new branded header from the reference: Pine bar, `ached•body` wordmark with Ember dot, and the theme toggle. Add the nav from `HOMEPAGE_HANDOFF.md` section 6.1 (How to stretch, How to trigger point, Body guides, Tools → `/tools/`, Videos, Work with me), with a mobile menu. Older pages keep their current header until they're rebuilt. **Tell Nick about that temporary mismatch.**
- **Footer:** the reference footer, with the medical disclaimer, plus the footer links from the homepage spec if they're simple to add.
- **Fonts:** keep the Google Fonts link, or self-host the woff2 files in `/assets/fonts/` (faster). Either is fine.
- **Images:** the tools use none apart from inline SVG icons.

### 4.2 SEO in static HTML
- **Head tags on each page:**
  - `<title>`
  - `<meta name="description">`
  - `<link rel="canonical">` with the trailing-slash URL
  - Open Graph: `og:title`, `og:description`, `og:url`, `og:type=website`
- **Everything server-rendered:** explainer text, FAQ and every tool card on the index must be in the HTML itself, not injected by JS.
- **Sitemap:** add the three phase 1 URLs to `sitemap.xml`. Phase 2 URLs go in as they ship.
- **Trailing slashes:** make sure `/tools` redirects to `/tools/` (and the same for each tool page), following how the site handles it now.

### 4.3 Tools index page (`/tools/`)
**Layout:** H1 "Tools for endurance athletes" and intro, then a "Find a tool" search box, category filter chips and a result count. Below that, a grid of cards, an empty state, and a Sage callout to `/body-guides/` and YouTube.

**Cards in HTML (important):** the reference builds cards from a JS array. On the site, write each card into the HTML with data attributes, and have the JS filter what's already on the page:
```html
<a class="tool" href="/tools/pace-calculator/" data-cats="running triathlon general" data-kw="pace speed time distance …">…</a>
<div class="tool soon" data-cats="running triathlon" data-kw="race time predictor …">… <span class="pill">Coming soon</span></div>
```
Copy names, descriptions, icons, categories and keywords from the reference's `TOOLS` array.

**Categories:**
- All tools, Fixing the body (`body`), Running, Cycling, Triathlon, General.
- A tool can be in several. Use the reference's assignments.

**Search** (port the reference logic):
- Lowercase the query and split it into words longer than one character. Every word must match somewhere in the name, description, keywords or category names, or the card hides.
- Score: +3 for a match in the name, +1 elsewhere.
- Sort live tools first, then by score.
- Highlight matches with `<mark>`. Debounce typing by about 120ms.

**Filters:**
- Chips combine with the search.
- The selected category goes in the URL hash (`/tools/#cycling`), so Nick can link to a filtered view. Read the hash on load and on `hashchange`.

**Empty state:** "No tools match that yet." plus a "Show all tools" button.

**Without JS:** all cards show, and the live ones work as links.

**Going live (phase 2):** turn that tool's card from a `<div class="tool soon">` into an `<a class="tool" href="…">`, remove the pill, add "Open the tool", and move it up with the other live tools. Do the same on the homepage toolkit card. Then add the page to `sitemap.xml`, restore cross-links to it, and run its test cases.

### 4.4 Titles and meta descriptions (approved)

| Page | `<title>` | Meta description |
|---|---|---|
| `/tools/` | Tools for endurance athletes · achedbody | Free achedbody tools for endurance athletes: training and race-day calculators for running, cycling and triathlon, plus tools for keeping your body healthy. |
| Pace calculator | Pace calculator: pace, finish time and splits · achedbody | Work out running pace, finish time or distance from the other two, with every split, race-day checkpoints and a min/mi, min/km, mph and km/h converter. |
| Treadmill | Treadmill incline calculator: flat-equivalent pace · achedbody | Convert treadmill speed and incline into the equivalent flat pace, on the treadmill or outdoors. Three research models side by side, with the science explained. |

---

## 5. Behavior that must not change

All tested. Keep it exactly. Each tool saves its last inputs in `localStorage` (wrapped in try/catch). Copy buttons need HTTPS (Cloudflare serves HTTPS).

### 5.1 Pace calculator (`ab-pace`)
- **Solve:** pace, finish time or distance, from the other two. Miles or km.
- **Switching units must never change the result.** The script keeps exact values behind the rounded display (`exact`, `setDist`, `setPace`, `distKm`, `paceKm`). Don't simplify this away: rounding before converting caused a ~10-second drift over a marathon.
- **Distance presets:** 5K, 10K, Half, Marathon, 50K, 50 mi, 100K, 100 mi.
- **Goal presets:** Sub-3 marathon, 1:30 half, 40-min 10K, 20-min 5K.
- **Course strip:** checkpoint labels go on two rows and hide when they'd still collide (`layoutCourse` + `ResizeObserver`). The first and last labels are anchored inside the card.
- **Also on the page:** an even-pace splits table and a pace converter (/mi, /km, mph, km/h).

### 5.2 Treadmill incline calculator (`ab-tread`)
- **Directions:** treadmill → flat, and flat pace → treadmill.
- **Units:** mph + /mi, or km/h + /km.
- **Compare with:** treadmill at 0%, or outdoor road.
- **Models** (`g` = incline as a decimal):
  - ACSM: `1 + 4.5g`
  - Minetti 2002: `C(g) / 3.6`, where `C(g) = 155.4g⁵ − 30.4g⁴ − 43.3g³ + 46.3g² + 19.5g + 3.6`
  - achedbody estimate (the headline number): the average of the two factors
  - Outdoor road: divide by that model's factor at 1%
- **Range and display:** valid range is 0–15%. A range bar runs from the Minetti result to the ACSM result, and a table shows every incline.

### 5.3 Phase 2 tools
The race predictor, training paces, heart rate zones and split planner are specified in their reference files. Their test cases are in 5.4 and must pass when each ships.

### 5.4 Test cases
Run each in a fresh browser profile (no saved inputs), with Playwright against the staging/preview URL.

| Tool | Input | Expected |
|---|---|---|
| Pace | Marathon, 3:00:00, solve pace | 6:52/mi · 4:16/km |
| Pace | Marathon, solve time, pace 5:48/mi; switch to km | 2:32:04 both times |
| Pace | Any preset, solve time, flip units 3× | Finish time unchanged |
| Pace | 100 mi, 20:00:00, solve pace, 390px wide | No checkpoint labels overlap or leave the card |
| Treadmill | 6 mph, 8%, vs treadmill 0% | 6:58/mi (8.61 mph); ACSM 7:21 (8.16 mph); Minetti 6:38 (9.06 mph) |
| Treadmill | Same, vs outdoor road | 7:19/mi |
| Treadmill | Flat → treadmill, 7:00/mi road, 8% | 6.27 mph |
| Treadmill | Incline 20% | Error: "Enter an incline between 0 and 15%." |
| Index | Load (phase 1) | "9 tools · 2 live"; pace and treadmill first, as links; 7 "Coming soon" cards with no links |
| Index | Chip "Fixing the body" | Mileage ramp checker, Mobility planner, Body benchmark tracker; hash `#body` |
| Index | Open `/tools/#triathlon` | Triathlon chip selected; 5 tools, pace calculator first |
| Index | Search "treadmill" / "hill" | Treadmill incline calculator only |
| Index | Search "marathon pace" | Pace calculator, Training pace calculator, Split planner and pace band |
| Index | Search "swim" | Empty state; "Show all tools" resets to 9 |
| Theme | Device set to dark, first visit | Page loads light |
| Theme | Click toggle, reload, open another tools page | Stays dark, with no light flash on load; button reads "Light mode" |
| Predictor (phase 2) | Half 1:27:00 → marathon, no volume / + 45 mi/week | 3:01:29 (VDOT) / 3:12:47 (mileage-adjusted) |
| Training paces (phase 2) | 5K 20:00 | VDOT 49.8; E 8:13–8:46/mi; M 7:18; T 6:52; I 6:19; R 5:51 |
| HR zones (phase 2) | Threshold, LTHR 172 | Z1 < 146, Z2 146–154, Z3 155–162, Z4 163–171, Z5a 172–176, Z5b 177–182, Z5c 183+ |
| Split planner (phase 2) | Marathon 2:59:30, negative 1%, miles | Start 6:53/mi, finish 6:49/mi; halves 1:30:12 / 1:29:18 |

Also check every page at 1440, 1024, 768, 390 and 360px, in light and dark mode: no horizontal scroll and no console errors.

---

## 6. Google Analytics (GA4)

Nick uses Google Analytics, but no GA tag showed up on the homepage in a quick check. Before adding anything:
1. Search the site's source for `gtag` or `googletagmanager`. If a tag exists, reuse its measurement ID (`G-…`).
2. If there isn't one, ask Nick for the GA4 measurement ID (GA → Admin → Data streams). Don't invent one.
3. Add the standard gtag snippet to the three phase 1 pages (and offer to add it site-wide).
4. Send events once a result is valid, debounced, not on every keystroke:
   - `tool_use {tool, …key inputs}`, e.g. pace: `solve`, `units`, `distance_km`; treadmill: `direction`, `units`, `grade`, `compare`
   - `tool_copy {tool}` when a Copy button is used
   - `tools_search {query, results}` on the index, debounced. Searches with zero results are a list of tools people want.
   - `tools_filter {category}`

---

## 7. Other things that can go wrong

- **Cloudflare caching:** after deploying, purge the cache for the changed URLs (Pages usually handles this). Check that `/tools/` doesn't serve a stale 404.
- **Existing site CSS** may style `button`, `input`, `select`, `table` or `h1`–`h3` globally. Scope tool styles under `.ab-tool` or a body class if anything bleeds.
- **Time fields:** inputs are text with `inputmode="numeric"`, so users can type colons. Don't change them to `type="number"`, which breaks "3:00:00".
- **Copy rules from Nick** (don't break these when editing copy):
  - American spelling.
  - Sentence case.
  - No one-size-fits-all effort claims.
  - No roadmap or teaser lines about upcoming tools.
- **Link check:** every link must return 200. The internal links used are:
  - `/`
  - `/body-guides/`
  - `/fix-your-calves/`, `/fix-your-glutes/`, `/fix-your-hamstrings/`, `/fix-your-hip-flexors/`
  - `/ultimate-guides-to-fix-your-body/`
  - `/tools/` and the live tool pages
  - the YouTube channel ID URL
- **Older handoffs:** `HOMEPAGE_HANDOFF.md` and `BODY_GUIDES_HANDOFF.md` were written assuming WordPress. Their design content still applies; their WordPress/PHP/Yoast/ACF instructions don't. They'll be revised separately. Don't start them as part of this job.

---

## 8. Ask Nick before you…
- Push to the live site. Show him the preview first.
- Add a GA measurement ID you didn't find in the code.
- Change the header or footer on any page outside `/tools/`.
- Delete or move any existing file.

## 9. Definition of done

**Phase 1**
- [ ] Deployment setup understood and explained to Nick (section 0)
- [ ] `/tools/`, `/tools/pace-calculator/` and `/tools/treadmill-incline-calculator/` live, with the new header (nav + theme toggle) and footer
- [ ] Every phase 1 test case in 5.4 passes, at all widths, in light and dark mode, with no console errors
- [ ] Index cards server-rendered with data attributes; search, filters, hash links and the empty state work; works without JS
- [ ] No links to phase 2 pages; all other links return 200
- [ ] Titles, meta, canonical and OG tags as in 4.4; phase 1 URLs in `sitemap.xml`
- [ ] GA4 tag and events working (or waiting only on Nick's measurement ID)
- [ ] "Tools" in the new header points to `/tools/`

**Phase 2 (per tool):** page added, card flipped to live (index and homepage), sitemap updated, cross-links restored, its test cases passing.
