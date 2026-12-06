# achedbody.com tools: handoff for Claude Code

> **For Claude Code:** achedbody.com is a **static HTML site served by Cloudflare. It is not WordPress.** Ignore any WordPress, PHP, Yoast or plugin instructions in older docs. **This is an update to what's already live** (section 0). Your job: add three new tools, upgrade `/tools/`, add the light/dark toggle site-wide, and bring the two live tools in line with their latest reference files. Read this file, then `BRAND_GUIDE.md` (v1.1: white light mode, optional Pine dark mode via a header toggle). The working tools are in `tools-reference/`. Each is one self-contained HTML file (markup, CSS, JS) that runs as-is in a browser.

Last updated: 2026-12-03. Owner: Nick.

---

## 0. What's already live, and what this update changes

You built the homepage, body guides, `/tools/`, the pace calculator and the treadmill calculator from earlier handoffs. Checked on achedbody.com on 2026-12-03:

| Page | Live now | This update |
|---|---|---|
| Homepage, body guides | New design and shared header/footer; "Tools" nav → `/tools/`; no theme toggle | Add the light/dark toggle and dark styles (section 3). Homepage toolkit: add the three new tools as live cards (section 1) |
| `/tools/` | Pace and treadmill live. Race time predictor, training pace calculator, heart rate zones and split planner as "Coming soon". No search, no filters, no toggle | Rebuild from `tools-reference/tools-index.html`: search and category filters, three more tools live, **training pace calculator removed** (section 4.3) |
| `/tools/pace-calculator/` | Live; split planner and race time predictor mentioned as plain text | Turn both mentions into real links. Diff against the latest reference (section 5.1) and pull in any differences |
| `/tools/treadmill-incline-calculator/` | Live | Diff against the latest reference and pull in any differences. Add the toggle |
| `/tools/race-time-predictor/` | 404 | **New page** |
| `/tools/heart-rate-zone-calculator/` | Not built | **New page** |
| `/tools/split-planner/` | Not built | **New page** |

Use the deployment setup, header, footer, shared CSS and file pattern you already have. Show Nick a preview before going live.

---

## 1. Scope

| Page | URL | Reference file |
|---|---|---|
| Tools index | `/tools/` | `tools-reference/tools-index.html` |
| Pace calculator | `/tools/pace-calculator/` | `tools-reference/pace-calculator.html` |
| Treadmill incline calculator | `/tools/treadmill-incline-calculator/` | `tools-reference/treadmill-incline-calculator.html` |
| Race time predictor | `/tools/race-time-predictor/` | `tools-reference/race-time-predictor.html` |
| Heart rate zone calculator | `/tools/heart-rate-zone-calculator/` | `tools-reference/heart-rate-zone-calculator.html` |
| Split planner and pace band | `/tools/split-planner/` | `tools-reference/split-planner.html` |

- **Live after this update:** the index, the pace calculator, the treadmill incline calculator, the heart rate zone calculator, the race time predictor and the split planner (all approved 2026-12-03). Every other tool shows on the index as **"Coming soon"** with no link.
- **Homepage toolkit:** list the five live tools as live cards linking to their pages, plus the three not-yet-built tools as "Coming soon", then "See all tools". Don't list the training pace calculator.
- **Training pace calculator: shelved (2026-12-03).** Nick tested it against his own training and the paces didn't match: the easy pace was too fast and the interval pace too easy. **Don't build it, list it or link to it.** Its reference file has been moved out of `tools-reference/` to `shelved/`, so nothing in this job uses it.
- The index also lists three tools that **aren't built yet**: mileage ramp checker, mobility planner and body benchmark tracker. They show as "Coming soon". Don't create pages for them.
- **No links to pages that don't exist.** Every tool-to-tool link in the reference files points to a page that will be live after this update. Keep them as real links, including the ones that are plain text on the live site today.

### Decisions already made by Nick (don't re-ask)
- **URLs:** as in the table above.
- **Theme:** light by default; dark mode is optional via a toggle (section 3).
- **Light-mode background:** white page, Chalk cards.
- **Copy:** explainer copy ships as written. Copy tweaks come later.
- **Health copy:** the treadmill page's reliability warning and "what incline running does to your body" section, and the heart rate page's max-effort testing warning, are approved.
- **Page titles and meta descriptions:** approved as in section 4.4, including the broader index title.
- **Coming soon:** stays on the index and in its meta description.
- **Analytics:** Google Analytics (GA4). See section 6.
- **Menu:** the "Tools" nav item points to `/tools/`.
- **Training pace calculator:** shelved, not part of this job (section 1).

---

## 2. How to read the reference files

These are **working code, not design mock-ups**. The JS has been tested and the numbers checked (section 5). **Port the JS logic as-is. Don't rewrite the math.**

Each file has:
- **`<head>`:** title, meta description, Google Fonts, a `<style>` block with the brand tokens (`light-dark()` values switched by `color-scheme`), and the one-line theme script (section 3).
- **`<header class="top">`:** wordmark, page label and the theme toggle button.
- **`<main>`:** the tool (inputs card + Pine result card), supporting sections, a Sage "fix it" callout, and the explainer `<article class="article">`.
- **`<footer>`:** the medical disclaimer, then a small toggle script.
- **The tool's `<script>` at the end of the body:** wrapped in `{ }`, no globals, no libraries. Three tools (race time predictor, heart rate zones, split planner) inline the same helper block for time parsing, formatting, the Daniels VDOT equations, Riegel, copy and `localStorage`. Move it into `/assets/js/tools/core.js` and load it before each of their scripts.

---

## 3. Light mode, dark mode and the toggle

Full rules are in `BRAND_GUIDE.md` section 5.
- **Default is light** for every visitor, whatever their device setting.
- **The toggle** sits in the header: a button reading "Dark mode" (moon icon) in light mode and "Light mode" (sun icon) in dark mode, with `aria-pressed`.
- **The choice** is saved in `localStorage` as `ab-theme` and applies on every page.
- **No flash:** an inline script in `<head>`, before the CSS, sets `<html data-theme="dark">` when the saved choice is dark. Copy it exactly from a reference file.
- **Site-wide:** add the toggle to the shared header and dark styles to every page built on the new design: homepage, body guides and all `/tools/` pages. Use the `[data-theme="dark"]` tokens in `BRAND_GUIDE.md` section 5.
- **Check the homepage pain finder and body-guide line art in dark mode:** the Pine hero, body figure and Chalk card images (brand guide section 5).
- **Pages without dark styles:** if any page isn't on the new design (older blog articles, for example), don't show the toggle there. It should ignore the saved choice and stay light. Never show a toggle that does nothing. List these pages for Nick.

---

## 4. Implementation approach

### 4.1 Files
- New: `/tools/race-time-predictor/`, `/tools/heart-rate-zone-calculator/` and `/tools/split-planner/`, using the same file pattern as the live tool pages.
- Shared CSS in `/assets/css/ab-tools.css`, built from the reference `<style>` blocks. The five shared-shell files use identical base CSS; the pace calculator has a few extra rules. Keep the theme script inline in `<head>`, and the toggle and tool scripts as external files or inline, whichever fits the site.
- **Header:** use the site's existing shared header (already live), with the theme toggle added. Ignore the simplified header in the reference files.
- **Footer:** the site's existing shared footer.
- **Fonts:** keep the Google Fonts link, or self-host the woff2 files in `/assets/fonts/` (faster). Either is fine.
- **Images:** the tools use none apart from inline SVG icons.

### 4.2 SEO in static HTML
- **Head tags on each page:**
  - `<title>`
  - `<meta name="description">`
  - `<link rel="canonical">` with the trailing-slash URL
  - Open Graph: `og:title`, `og:description`, `og:url`, `og:type=website`
- **Everything server-rendered:** explainer text, FAQ and every tool card on the index must be in the HTML itself, not injected by JS.
- **Sitemap:** add the three new tool URLs to `sitemap.xml`, if they aren't there already.
- **Trailing slashes:** make sure `/tools` redirects to `/tools/` (and the same for each tool page), following how the site handles it now.

### 4.3 Tools index page (`/tools/`)
**Layout:** H1 "Tools for endurance athletes" and intro, then a "Find a tool" search box, category filter chips and a result count. Below that, a grid of cards, an empty state, and a Sage callout to `/body-guides/` and YouTube.

**Cards in HTML (important):** the reference builds cards from a JS array. On the site, write each card into the HTML with data attributes, and have the JS filter what's already on the page:
```html
<a class="tool" href="/tools/pace-calculator/" data-cats="running triathlon general" data-kw="pace speed time distance …">…</a>
<div class="tool soon" data-cats="body running" data-kw="mileage ramp load injury …">… <span class="pill">Coming soon</span></div>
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

**Going live later (for the "Coming soon" tools):** turn that tool's card from a `<div class="tool soon">` into an `<a class="tool" href="…">`, remove the pill, add "Open the tool", and move it up with the other live tools. Do the same on the homepage toolkit card. Then add the page to `sitemap.xml`, add any cross-links to it, and run its test cases.

### 4.4 Titles and meta descriptions (approved)

| Page | `<title>` | Meta description |
|---|---|---|
| `/tools/` | Tools for endurance athletes · achedbody | Free achedbody tools for endurance athletes: training and race-day calculators for running, cycling and triathlon, plus tools for keeping your body healthy. |
| Pace calculator | Pace calculator: pace, finish time and splits · achedbody | Work out running pace, finish time or distance from the other two, with every split, race-day checkpoints and a min/mi, min/km, mph and km/h converter. |
| Treadmill | Treadmill incline calculator: flat-equivalent pace · achedbody | Convert treadmill speed and incline into the equivalent flat pace, on the treadmill or outdoors. Three research models side by side, with the science explained. |
| Race time predictor | Race time predictor: 5K to marathon · achedbody | Predict your 5K, 10K, half marathon and marathon times from a recent race. Riegel, Daniels VDOT and a mileage-adjusted marathon model side by side, adjusted for hills, altitude and cross-training. |
| Split planner | Split planner and pace band · achedbody | Plan even, negative or progressive race splits for any distance and goal time, then copy a pace band for race day. |
| Heart rate zones | Heart rate zone calculator · achedbody | Work out your running heart rate zones from max heart rate, heart rate reserve (Karvonen) or lactate threshold (Friel), and compare max HR formulas side by side. |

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

### 5.3 Heart rate zone calculator (`ab-hr`)
- **Methods:**
  - % of max: 50–60–70–80–90–100%
  - Heart rate reserve (Karvonen): the same %s of (max − rest), plus rest
  - Threshold (Friel running): zone starts at 85, 90, 95, 100, 103 and 106.5% of LTHR, with each zone ending 1 bpm before the next starts, so there are no gaps
- **Max HR:** measured max wins. Otherwise Tanaka (208 − 0.7 × age), or Gulati (206 − 0.88 × age) when "Female" is selected. The formula table also shows HUNT (211 − 0.64 × age) and Fox (220 − age).

### 5.3b Race time predictor and split planner
The split planner is specified in its reference file. Test cases for both are in 5.4.

**Race time predictor (approved 2026-12-03).** The core models are Riegel, Daniels VDOT, a personal curve from a second race, and Vickers & Vertosick 2016 model 1. Its added features are below.
- **Hills.**
  - Optional total climb and total descent, in ft or m to match the units.
  - Equivalent flat distance = D + a·climb − b·descent (in meters), and the target time scales by (equivalent distance ÷ D). Two settings give the range:
    - Fast end: a 4.26, b 3.19 (Kellogg's 2.4 s up / 1.8 s down per 10 ft, converted at elite pace).
    - Slow end: a 5.91 (Minetti 2002 at ~4%), b 2.96 (descents give back half).
  - The headline uses the average of the two factors.
  - The adjustment is skipped, with the trail-race note, if climb or descent exceeds 8% of the race distance.
  - A long-descent warning shows when descent is 300 m or more.
- **Altitude.** Optional altitude of the recent race (h1) and the target race (h2), in ft or m.
  - Slowdown of ~2.7% per 1,000 m (Guttormsen NCAA analysis, races of 3,000 m and up), with a range of 2.0–3.5% for individual variation.
  - The target prediction is multiplied by (1 + 0.027·h2) ÷ (1 + 0.027·h1), with h in km, applied as a ratio at the end so races at the same altitude cancel exactly.
  - VDOT and the "every distance" table use the sea-level, flat equivalent of the recent race.
  - The result shows "Altitude effect: ±m:ss (likely … to …)", or "none" when h1 = h2, plus a note on acclimatization.
- **Recent race hills.** Optional climb and descent for the recent race. Its time is divided by the same middle hill factor to get a flat-course equivalent, and every model then uses that equivalent. Same 8% trail cutoff. The second race is assumed flat.
- **Cross-training.** Optional "other cardio" hours per week. Only when the target is the marathon and weekly volume is entered: the headline becomes a range from the VDOT time to the mileage-adjusted time, with an explanatory note.
- **Units.** Weekly volume and elevation keep exact values behind the rounded display, so switching units never changes the result. Don't simplify this away.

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
| Index | Load | "8 tools · 5 live"; pace, treadmill, race predictor, heart rate zones and split planner first, as links; 3 "Coming soon" cards with no links |
| Index | Chip "Fixing the body" | Mileage ramp checker, Mobility planner, Body benchmark tracker; hash `#body` |
| Index | Chip "Cycling" | Heart rate zone calculator (live), Mobility planner (coming soon) |
| Index | Open `/tools/#triathlon` | Triathlon chip selected; 5 tools, 4 live; pace calculator first |
| Index | Search "treadmill" / "hill" | Treadmill incline calculator only |
| Index | Search "marathon pace" | Pace calculator, Split planner and pace band |
| Index | Search "swim" | Empty state; "Show all tools" resets to 8 |
| Theme | Device set to dark, first visit | Page loads light |
| Theme | Click toggle, reload, open another tools page | Stays dark, with no light flash on load; button reads "Light mode" |
| Predictor | Half 1:27:00 → marathon, no volume / + 45 mi/week | 3:01:29 (VDOT) / 3:12:47 (mileage-adjusted) |
| Predictor | Same + climb 815 ft, descent 1275 ft (Boston) | 3:13:06; "Course effect: +0:19 … (likely −0:50 to +1:27)"; long-descent warning shown |
| Predictor | Climb 2182, descent 2528 (Big Sur) + 6 h other cardio | Headline range 3:05:50–3:17:25; course effect +4:38; cross-training note |
| Predictor | That state, flip units 3× | Range unchanged; elevation shows 665 / 771 m |
| Predictor | Target 10K, climb 30000 m | Course adjustment switched off with the trail-race note |
| Predictor | Defaults + recent race at 5,280 ft, target at sea level | Headline 3:04:45; "(1:23:23 on a flat course at sea level)"; VDOT 55.7; "Altitude effect: −8:02 (likely −6:01 to −10:17)" |
| Predictor | Recent race at sea level, target at 5,280 ft | Headline 3:21:10; altitude effect +8:23 |
| Predictor | Both races at 5,280 ft | Headline 3:12:47 (same as all at sea level); "Altitude effect: none, both races are at the same altitude" |
| Predictor | Defaults + recent race climb 1000 ft, descent 1000 ft | "…from your 1:27:00 half marathon (1:24:33 on a flat course at sea level)"; headline 3:08:00; VDOT 54.8 |
| HR zones | Age 30, male, % of max | Max 187; Z1 94–112, Z2 113–131, Z3 132–150, Z4 151–168, Z5 169–187 |
| HR zones | Same, heart rate reserve, rest 50 | Z1 119–132, Z2 133–146, Z3 147–160, Z4 161–173, Z5 174–187 |
| HR zones | Threshold, LTHR 172 | Z1 < 146, Z2 146–154, Z3 155–162, Z4 163–171, Z5a 172–176, Z5b 177–182, Z5c 183+ |
| Split planner | Marathon 2:59:30, negative 1%, miles | Start 6:53/mi, finish 6:49/mi; halves 1:30:12 / 1:29:18 |

Also check every page at 1440, 1024, 768, 390 and 360px, in light and dark mode: no horizontal scroll and no console errors.

---

## 6. Google Analytics (GA4)

Nick uses Google Analytics, but no GA tag showed up on the homepage in a quick check. Before adding anything:
1. Search the site's source for `gtag` or `googletagmanager`, including anything you added in the earlier tools build. If a tag exists, reuse its measurement ID (`G-…`).
2. If there isn't one, ask Nick for the GA4 measurement ID (GA → Admin → Data streams). Don't invent one.
3. Make sure the gtag snippet is on all six `/tools/` pages (and offer to add it site-wide).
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

---

## 8. Ask Nick before you…
- Push to the live site. Show him the preview first.
- Add a GA measurement ID you didn't find in the code.
- Change the header or footer beyond adding the theme toggle.
- Delete or move any existing file.

## 9. Definition of done

**This update**
- [ ] `/tools/race-time-predictor/`, `/tools/heart-rate-zone-calculator/` and `/tools/split-planner/` live
- [ ] `/tools/` rebuilt: 8 tools, 5 live, search, filters, hash links, empty state; training pace calculator gone; cards server-rendered; works without JS
- [ ] Pace and treadmill calculators match their latest references; the pace calculator's split planner and race predictor mentions are real links
- [ ] Homepage toolkit shows the five live tools; no training pace calculator anywhere on the site
- [ ] Light/dark toggle in the shared header on every new-design page (homepage, body guides, tools); default light; no flash; any pages left light-only listed for Nick
- [ ] Every test case in 5.4 passes at 1440, 1024, 768, 390 and 360px, in light and dark mode, with no console errors
- [ ] Titles, meta, canonical and OG tags as in 4.4 for the three new pages; new URLs in `sitemap.xml`; all links return 200
- [ ] GA4 events on the new tools (or waiting only on Nick's measurement ID)

**Later tools (per tool):** page added, card flipped to live (index and homepage), sitemap updated, cross-links added, its test cases passing.
