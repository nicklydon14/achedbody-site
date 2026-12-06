# achedbody — Brand Guide v1.1

> **For Claude Code / any AI agent:** This file is the single source of truth for achedbody's visual identity. Before building or editing anything visual (website HTML and CSS, thumbnails, YouTube motion graphics, social posts), read this file and use the exact tokens below. Do not invent new colors, fonts, or logo variants. If something isn't covered, follow the "Core idea" and "Rules" sections and choose the quietest option.

Last updated: 2026-12-03. Replaces all previous achedbody branding.

**What changed in v1.1 (2026-12-03):** The website's light-mode page background is now **white**, with Chalk for cards and panels. The website also gets an optional **dark mode** (Pine greens), site-wide: homepage, body guides, articles and tools. The site **defaults to light**, and visitors switch with a toggle in the header (section 5). This overrides anything in `HOMEPAGE_HANDOFF.md` or `BODY_GUIDES_HANDOFF.md` that says "Chalk page background" or assumes light mode only. Video, thumbnails and print are unchanged.

---

## 1. Core idea: heat to relief

achedbody helps endurance athletes find and fix aches and pains. The brand should feel like **an outdoor gear brand crossed with a physio's notebook**: practical, athletic and calm. It should not look clinical (hospital blue, stock-photo smiles) or like a hype fitness brand (neon, all-caps shouting).

Every visual decision comes back to one story:

- **Ember (warm)** = the ache, the hot spot, the problem, the action to take.
- **Pine and Sage (cool)** = relief, recovery, the fix.

Ember is used sparingly so it always means "look here."

---

## 2. Color

### Palette

| Name | Hex | RGB | Role |
|---|---|---|---|
| Pine | `#1F3A33` | 31, 58, 51 | Primary brand color: header, footer, logo, headings, dark backgrounds. **Dark-mode page background** |
| Ember | `#E2632B` | 226, 99, 43 | Accent only: CTAs/buttons, pain hot spots, logo dot, key highlights |
| Ember Deep | `#2A1309` | 42, 19, 9 | Text placed on Ember (button labels) |
| Sage | `#A8BFA3` | 168, 191, 163 | Relief: "the fix" sections, tags, success states, secondary fills |
| White | `#FFFFFF` | 255, 255, 255 | **Website light-mode page background** |
| Chalk | `#F4F1EA` | 244, 241, 234 | Cards and panels on the website; default background for video, thumbnails and print |
| Asphalt | `#2B2E33` | 43, 46, 51 | Body text, dark UI, alternate dark background |
| Asphalt Muted | `#5A5D62` | 90, 93, 98 | Captions, metadata, secondary text on white or Chalk |

**Dark-mode tones (website only):**

| Name | Hex | Role |
|---|---|---|
| Pine Card | `#28483F` | Cards, inputs and panels on the Pine page |
| Pine Line | `#3D6157` | Borders and dividers in dark mode |
| Pine Deep | `#14271F` | Header, footer, Pine feature sections and result cards in dark mode (so they still stand apart from the Pine page) |
| Mist | `#E6E3DB` | Body text in dark mode |
| Sage Light | `#B9C9BC` | Secondary text in dark mode |

### Usage ratio (60 / 25 / 10 / 5)

- ~60% background: white (website light mode), Pine (website dark mode) or Chalk (video and print)
- ~25% Pine and Asphalt (text, header and footer, dark sections)
- ~10% Sage (relief accents, tags)
- ~5% Ember (CTAs and hot spots only)

If Ember covers more than a small fraction of a screen or frame, it's being overused.

### Approved text/background pairings (WCAG contrast checked)

| Text | Background | Ratio | Allowed use |
|---|---|---|---|
| Asphalt | White | 13.6:1 | All body text |
| Pine | White | 12.3:1 | Headings, links, all text |
| Asphalt Muted | White | 6.6:1 | Captions, secondary text |
| Asphalt | Chalk | 12.1:1 | All body text |
| Pine | Chalk | 10.9:1 | Headings, links, all text |
| Chalk | Pine | 10.9:1 | Text on dark sections, footer, video title cards; headings in dark mode |
| Mist | Pine | 9.6:1 | Body text in dark mode |
| Sage Light | Pine | 7.1:1 | Secondary text in dark mode |
| Mist | Pine Card | 7.8:1 | Text on cards in dark mode |
| Chalk | Pine Deep | 13.9:1 | Header, footer, result cards in dark mode |
| Pine | Sage | 6.2:1 | Tags, fix-callout text |
| Sage | Pine | 6.2:1 | Secondary text on dark sections |
| Ember Deep | Ember | 5.1:1 | **Button labels (always use this, never white)** |
| Ember | Pine / Asphalt | 3.5–3.9:1 | Large text (24px+) or icons only |
| Ember | White / Chalk | 3.1–3.5:1 | **Large text (24px+), icons, and graphics only. Never body text** |

**Rules**
- Never put white or Chalk text on Ember. Use Ember Deep.
- Never use Ember for paragraph text or small links.
- No gradients between brand colors except the logo ring animation (section 4).
- No pure black (`#000`) in brand surfaces; use Asphalt or Pine. Pure white is allowed only as the website's light-mode page background, not for text on Ember or in video.
- In dark mode, headings switch from Pine to Chalk. Pine text never sits on a Pine background.

---

## 3. Typography

Both fonts are free on Google Fonts.

| Use | Font | Weight | Notes |
|---|---|---|---|
| Headings (H1–H3), thumbnails, video titles, logo wordmark | **Barlow Condensed** | 700 (Bold); 500 for H4/subheads | Sentence case. Slight tracking (+0.5px) on large sizes |
| Body, UI, captions, subtitles | **Inter** | 400 regular, 500 medium | Line height 1.6–1.7 for articles |

Google Fonts embed:
```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;700&family=Inter:wght@400;500&display=swap" rel="stylesheet">
```

### Web type scale (desktop / mobile)

| Element | Font | Size desktop | Size mobile | Line height |
|---|---|---|---|---|
| H1 | Barlow Condensed 700 | 48px | 34px | 1.05 |
| H2 | Barlow Condensed 700 | 34px | 28px | 1.1 |
| H3 | Barlow Condensed 700 | 26px | 22px | 1.15 |
| H4 | Barlow Condensed 500 | 20px | 19px | 1.2 |
| Body | Inter 400 | 18px | 17px | 1.7 |
| Small / caption | Inter 400 | 14px | 14px | 1.5 |
| Button | Inter 500 | 16px | 16px | 1 |

**Rules**
- Sentence case everywhere ("Why your knee aches after long runs"), not Title Case or ALL CAPS. The one exception is short thumbnail words (1–3 words) in all caps for punch.
- Use only these two typefaces. No script, serif, or novelty fonts.

---

## 4. Logo

### Primary: hot-spot wordmark
`ached•body`, all lowercase, in Barlow Condensed Bold, with an **Ember dot** between the two words (like a pain marker on a body chart).

- On white or Chalk: text is Pine, dot is Ember.
- On Pine, Pine Deep or Asphalt: text is Chalk, dot is Ember.
- Dot diameter is about 40% of the x-height, vertically centered on the x-height.
- Clear space is at least the height of the letter "a" on all sides.
- Minimum width: 100px on web, 24mm in print.

### Icon / video mark: heat-to-relief rings
Three concentric circles: an **Ember filled center**, a **Pine middle ring**, and a **Sage outer ring**.

Geometry on a 64×64 canvas: center circle r=9 (filled Ember); middle ring r=18 (stroke Pine, 3px); outer ring r=26 (stroke Sage, 3px). On Pine backgrounds (including dark mode), swap the middle ring to Chalk.

Use for the favicon, YouTube avatar, video watermark, and social profile images.

### Secondary: joint monogram
A lowercase/geometric "a" inside a circle outline with an Ember dot where a joint would be. Use it only where the rings don't fit the style (e.g. merch or stickers). Optional.

### Favicon
The rings mark at 32×32 and 180×180. At 16px, drop the outer Sage ring.

### Don'ts
- Don't change the dot color, recolor the wordmark outside the approved pairs, stretch it, add shadows/outlines, or put it on busy photos without a solid Pine or Chalk panel behind it.
- Don't capitalize it ("Achedbody" or "ACHEDBODY") in the logo. In running text, write **achedbody** (lowercase) or **Ached Body** when it starts a sentence.

---

## 5. Website implementation (static HTML on Cloudflare)

### Light and dark mode
- **Default is light** for every visitor, whatever their device setting.
- A **toggle button in the shared header** switches between light and dark. It reads "Dark mode" (moon icon) in light mode and "Light mode" (sun icon) in dark mode, and uses `aria-pressed`. On phones the button stays visible; less important header text hides first.
- The choice is saved in `localStorage` under the key `ab-theme` (`"light"` or `"dark"`) and applies on every page.
- **No flash:** a one-line inline script in the `<head>` of every page, before any CSS loads, sets `<html data-theme="dark">` when the saved choice is dark:
  `<script>try{if(localStorage.getItem('ab-theme')==='dark')document.documentElement.dataset.theme='dark'}catch(e){}</script>`
- **Light:** white page, Chalk cards, Pine header/footer, Pine feature sections.
- **Dark:** Pine page, Pine Card cards, Pine Deep header/footer and feature sections, Chalk headings, Mist body text.
- Apply it **site-wide**: the shared header and footer, homepage, body guides, articles and tool pages. A dark tool page inside a light site, or the reverse, is not allowed.
- Images with a Chalk background (e.g. the body-guide card line art) stay Chalk in both modes. Give them a 12px radius so they read as cards on the Pine page.
- Body figures drawn in Pine lines on Chalk stay as they are; figures drawn on a Pine hero use Sage lines in both modes.

### CSS design tokens
Put these in the site's shared stylesheet, loaded by every page. Use the semantic tokens in components, not the raw palette, so dark mode works everywhere.

```css
:root {
  color-scheme: light;

  /* Palette */
  --ab-pine: #1F3A33;
  --ab-ember: #E2632B;
  --ab-ember-deep: #2A1309;
  --ab-sage: #A8BFA3;
  --ab-chalk: #F4F1EA;
  --ab-asphalt: #2B2E33;
  --ab-asphalt-muted: #5A5D62;
  --ab-white: #FFFFFF;

  /* Semantic, light mode */
  --ab-bg: var(--ab-white);
  --ab-card: var(--ab-chalk);
  --ab-line: #DCD7CB;
  --ab-text: var(--ab-asphalt);
  --ab-text-muted: var(--ab-asphalt-muted);
  --ab-heading: var(--ab-pine);
  --ab-link: var(--ab-pine);
  --ab-panel: var(--ab-pine);          /* header, footer, Pine sections, result cards */
  --ab-cta-bg: var(--ab-ember);
  --ab-cta-text: var(--ab-ember-deep);
  --ab-fix-bg: rgba(168,191,163,0.25);
  --ab-warning-bg: #FBEFE8;

  /* Type */
  --ab-font-head: 'Barlow Condensed', 'Arial Narrow', sans-serif;
  --ab-font-body: 'Inter', -apple-system, 'Segoe UI', sans-serif;

  /* Shape and spacing */
  --ab-radius: 6px;
  --ab-radius-card: 12px;
  --ab-radius-pill: 999px;
  --ab-space: 8px; /* base unit; use multiples */
  --ab-max-width: 760px; /* article reading width */
}

:root[data-theme="dark"] {
  color-scheme: dark;
  --ab-bg: var(--ab-pine);
  --ab-card: #28483F;
  --ab-line: #3D6157;
  --ab-text: #E6E3DB;
  --ab-text-muted: #B9C9BC;
  --ab-heading: var(--ab-chalk);
  --ab-link: var(--ab-chalk);
  --ab-panel: #14271F;
  --ab-fix-bg: rgba(168,191,163,0.14);
  --ab-warning-bg: #2A1F1A;
}

body { background: var(--ab-bg); color: var(--ab-text); font-family: var(--ab-font-body); font-size: 18px; line-height: 1.7; }
h1, h2, h3, h4 { font-family: var(--ab-font-head); color: var(--ab-heading); font-weight: 700; letter-spacing: 0.3px; }
a { color: var(--ab-link); text-decoration-color: var(--ab-ember); text-underline-offset: 3px; }
a:hover { text-decoration-thickness: 2px; }

.ab-btn { background: var(--ab-cta-bg); color: var(--ab-cta-text); font: 500 16px/1 var(--ab-font-body); padding: 14px 22px; border-radius: var(--ab-radius); border: 0; }
.ab-btn:hover { background: #CC5520; }

.ab-tag { background: var(--ab-sage); color: var(--ab-pine); font-size: 13px; padding: 4px 12px; border-radius: var(--ab-radius-pill); }

.ab-fix { background: var(--ab-fix-bg); border-left: 4px solid var(--ab-sage); padding: 20px 24px; } /* "The fix" callout */
.ab-warning { border-left: 4px solid var(--ab-ember); padding: 20px 24px; background: var(--ab-warning-bg); } /* "See a doctor if…" callout */

.site-header, .site-footer { background: var(--ab-panel); color: var(--ab-chalk); }
```

The tool pages write the same values with CSS `light-dark()`, which follows `color-scheme`, so the `data-theme` attribute switches them too. Either form is fine. If you use `light-dark()`, keep the `[data-theme="dark"]` token block above as the fallback for browsers older than 2024.

### Page patterns
- **Article page:** white background (Pine in dark mode), 760px reading column, H1 in Pine (Chalk in dark mode), and one Ember CTA max above the fold. "The fix" sections use the `.ab-fix` Sage callout. Medical red-flag notes use `.ab-warning`.
- **Header/footer:** Pine (Pine Deep in dark mode) with the Chalk wordmark and Ember dot.
- **Body-region tags** (Knee, Hip, Foot…): Sage pills, both modes.
- **Pain diagrams:** flat body outline in Asphalt or Pine lines, pain location as an Ember dot with a soft Ember halo, and referral zones in light Ember tint (`#F5C9B3`).
- **Buttons:** one primary (Ember) per section, both modes. Secondary buttons are outlined in Pine with Pine text (Sage outline with Chalk text in dark mode).

---

## 6. YouTube and motion graphics

### Formats
| Format | Size | Safe zone |
|---|---|---|
| Long-form video | 1920×1080 (16:9) | Keep text 96px from edges |
| Shorts/Reels/TikTok | 1080×1920 (9:16) | Keep text out of top 220px and bottom 420px (UI overlays) |
| Thumbnail | 1280×720 | Keep key text out of bottom-right 280×120 (timestamp) |

### Color in video
- Title cards and end screens use a Pine background with Chalk type.
- Callout graphics (pain spot, arrows, circles on the body) are **Ember**.
- "Fix" or "relief" moments (a stretch working, before/after) shift to **Sage**.
- Lower thirds use a Chalk panel with Pine text and an Ember dot bullet.

### Type in video
- Titles: Barlow Condensed 700, 96–140px on 1080p.
- Subtitles/captions: Inter 500, 48–56px on 1080p (64px+ on vertical). Chalk text on a semi-transparent Asphalt box (`#2B2E33` at 80%), with the keyword highlighted in Ember.
- On-screen labels: Inter 500, 40px.

### Motion principles
- **Feel:** calm and precise, like a physio pointing something out. Not hype.
- **Easing:** ease-out for entrances (`cubic-bezier(0.22, 1, 0.36, 1)`), ease-in-out for moves. No bounce or elastic.
- **Timing:** entrances 300–450ms, exits 200–300ms, and text holds at least 1.5s per line.
- **Transitions:** cuts or short (8–12 frame) slides/wipes in Pine. No spins, glitches, or zoom-blur.

### Signature animations
1. **Logo intro (2–3s):** The Ember center dot appears (scale 0→1, 300ms), then the Pine ring and Sage ring ripple outward one after another (each ~300ms, ease-out), which shows heat cooling into relief. The wordmark `ached•body` fades and slides in 20px from below. End on a Pine background.
2. **Pain pulse:** An Ember dot on the body with a halo that pulses (scale 1→1.6, opacity 60%→0, 1.2s loop). Use it whenever the video identifies where pain is.
3. **Heat-to-relief shift:** When the fix is shown, the Ember hot spot crossfades to Sage over ~600ms.
4. **Lower third:** A Chalk panel wipes in from the left (350ms) and the text follows 100ms later. The Ember dot bullet pops in last.

### Thumbnails
- Real athlete photo (runner/cyclist/triathlete) with a warm, slightly muted grade.
- An Ember circle or dot marking the pain spot on the body.
- 1–4 words max in Barlow Condensed 700, Chalk with a Pine outline/panel, or Pine on a Chalk panel.
- Small rings mark in a corner for consistency.

---

## 7. Photography and illustration

- **Photos:** real endurance athletes outdoors (trail, road, track, open water, bike). Natural light, warm and slightly desaturated grade, lifted blacks. No posed studio smiles, no stock "person clutching back on white background."
- **Illustrations and diagrams:** flat, line-based, using only the brand palette. No 3D anatomy renders or glossy medical art. Muscles can be shown as a Sage fill, with the problem area in Ember.
- **Icons:** simple outline icons, 2px stroke, in Pine or Asphalt (Sage or Chalk in dark mode).

---

## 8. Quick reference tokens (JSON)

```json
{
  "brand": "achedbody",
  "colors": {
    "pine": "#1F3A33",
    "ember": "#E2632B",
    "emberDeep": "#2A1309",
    "sage": "#A8BFA3",
    "white": "#FFFFFF",
    "chalk": "#F4F1EA",
    "asphalt": "#2B2E33",
    "asphaltMuted": "#5A5D62",
    "emberTint": "#F5C9B3",
    "emberHover": "#CC5520"
  },
  "web": {
    "light": { "bg": "#FFFFFF", "card": "#F4F1EA", "line": "#DCD7CB", "text": "#2B2E33", "textMuted": "#5A5D62", "heading": "#1F3A33", "panel": "#1F3A33" },
    "dark":  { "bg": "#1F3A33", "card": "#28483F", "line": "#3D6157", "text": "#E6E3DB", "textMuted": "#B9C9BC", "heading": "#F4F1EA", "panel": "#14271F" }
  },
  "fonts": {
    "heading": { "family": "Barlow Condensed", "weights": [500, 700] },
    "body": { "family": "Inter", "weights": [400, 500] }
  },
  "radius": { "control": 6, "card": 12, "pill": 999 },
  "motion": {
    "easeOut": "cubic-bezier(0.22, 1, 0.36, 1)",
    "enterMs": [300, 450],
    "exitMs": [200, 300]
  }
}
```

---

## 9. Checklist before shipping anything visual

- [ ] Only palette colors used; Ember limited to CTAs and hot spots
- [ ] Text/background pairs are from the approved table
- [ ] Headings in Barlow Condensed, body in Inter, sentence case
- [ ] Logo unaltered, with clear space respected
- [ ] Website: white background in light mode, Pine in dark mode, checked in both. Video and print: Chalk or Pine (never pure white or black)
- [ ] Motion is calm: ease-out, no bounce
- [ ] Pain is shown in Ember and relief in Sage
