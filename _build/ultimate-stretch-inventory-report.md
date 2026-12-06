# /ultimate-stretch/: inventory and reconciliation (handoff section 3)

Generated 2026-12-05 from `ultimate-stretch/index.html` by `_build/stretch_inventory.py`.
Full data: `_build/ultimate-stretch-inventory.json`.

## Headline numbers

| | Handoff said | Live page |
|---|---|---|
| H1s | 2 (one duplicate) | 2: "Ultimate Guide To Stretching" + "The Ultimate Guide To Stretching" |
| Body areas (H2, excluding "Thank You For Reading!") | 21 | **21** |
| Stretches (H3) | ~62 | **63** |
| H4 variants | ~9 | **7** |
| Images | ~70 | **72** (70 unique; `hamstring-deep-lunge.jpg` and `side-bend-6.jpg` each used twice) |
| Images with empty alt | – | 25 |
| YouTube embeds | ~15 of 11 unique | **15 of 11 unique** (repeats: `nRc2DGxEVhY` ×3, `LnzPbmjlbDo` ×2, `GyhpYpZhiUw` ×2) |
| In-copy links | – | 13, all 200 (5 of them are plain links to Downward Dog / deep-lunge photos) |
| og:image | probably 404 | **404 confirmed** (`/wp-content/uploads/2025/01/plantar-muscles.png`) |

## The big one: the lost videos are recoverable

The handoff says there's no WordPress export. There is one in the project folder:
`Ached Body/all content on achedbody site.xml` (and a copy in `ACHEDBODY_CLAUDE/`). It holds the
original page's Elementor data. The migration kept videos pasted inside text blocks but **dropped every
standalone Elementor "Video" block: 15 of them, 12 of which aren't on the live page at all.** Their
exact original positions are in the export. All 23 videos are live on Nick's channel (checked with
YouTube oEmbed).

Nick's original Word doc (`PAGES/STRETCHING/The ultimate guide to stretching.docx`) has no links or
images, and the Wayback Machine has no snapshots of the page, so the export is the only source.

### Video recovery table

Source for every row below: **WordPress export, original position** (not matched by title).

| Area → stretch | Video ID | Title on YouTube | Fixes promise in copy | Confidence |
|---|---|---|---|---|
| Ankle → Curled Toe Calf Stretch Against A Wall | `OUGyIAWRZHw` | Improve Your Ankle | "(watch the video below)" | High |
| Calf → Gastrocnemius & Soleus | `ROMxK6-f4-g` | How To Stretch Your Calf | – | Already on live page; the original showed it twice in this section. Keep once |
| Hamstrings → Deep Lunge With Hamstring Focus | `5wAXkho3hYc` | Tight Hamstrings 🤝 Deep Lunge | – | High |
| Hamstrings → Hamstring Stretch Videos | `U94r_JudbFk`, `cNMsvlNiG2k`, `iLu-wnpd4XI` | Stretching your hamstrings / Downward Dog For Hamstrings / A Basic Hammy Stretch… | Empty heading | High. Last two also appear earlier in the section (as originally) |
| Quads → Deep Lunge – Quad Focus | `LnzPbmjlbDo` | How to do a deep lunge | – | High |
| Quads → Balancing Quad Stretch | `zZRkn6yKQSI` | The Greatest Quad Stretch | – | High (plus `GyhpYpZhiUw`, already live) |
| Glutes → Lying Back Figure Four → Seated Version | `nRc2DGxEVhY` | How To Do Knee Hugs | – | Medium: the block sat at the end of the Knee Hugs/Figure Four text, so it may belong to Knee Hugs, which already shows it twice on the live page |
| Glutes → Full Pigeon | `KImvdz4l5wQ` | Progress Your Pigeon Stretch | "Elevated full pigeon (video below)" | High |
| Glutes → Extra Moves → Deep Lunge (twisting version) | `aJeRQ4RF-hg` | Deep Lunge Variations to Open Hips | – | High |
| Glutes → Extra Moves → Windshield Wiper Hip Swivels | `KGNMR8Z3Zcs` | How to do Hip Swivels | "Video below!" | High |
| Hip Flexors → Anti Full Pigeon | `wTCDz2GMd6Q` | Reverse Pigeon Hip Flexor Stretch! | "or watch this video!" | High |
| Adductors → end of section (after On All 3's) | `rfEzXmAX5uo` | TOP 5 ADDUCTOR STRETCHES | Middle Split "(video below!)" | Medium: one round-up video after both stretches. Placing it where it was |
| Back → Hang From Bar (traction) | `gCj1eaV9MGY` | Back Stretches | – | High (position); a round-up video |
| Abdominals → end of section (after Full Bridge) | `vRGecShP7LY` | Top Abdominal Stretches! | Intro "Video Below!" and Upward Dog "(video below)" | High: one round-up for all four |
| Obliques → Standing Side Bend | `RLpY8btBJJs` | Amazing Oblique Stretches | – | High (position); a round-up video |

**Still missing, no video in any source:** Intercostal Muscles → Seated Breath Twist ("requires this
video"). It never had one. Render as text only and flag for Nick (re-record?).

## Where the live page differs from the handoff's section 6 table

- **Ankle Rolls For Flexibility has a video** (`ipIsAWV2bno`, "Warm up with ankle rolls") → Layout A, off the shot list.
- **Balancing Quad Stretch has a video** (`GyhpYpZhiUw`, plus recovered `zZRkn6yKQSI`) → Layout A, off the shot list.
- **Wrist Curl Holds And Rolls has a video** (`8E7gUXc17V8`) → Layout A. The copy still says "The pictures show", so photos stay on the shot list.
- **The "watch the video below" is in the Ankle section,** not Calf. The Calf copy says "read and watch above", which is correct once the Ankle video is back.
- **The Calf area has a region image** (`how-to-stretch-and-strengthen-the-calf-muscles-gastrocnemius-and-soleus-muscles-.webp`) sitting *inside* the Calf "Curled Toe Calf Stretch Against A Wall" H3 tag. The handoff's table doesn't list it. It becomes the Calf region diagram (redraw).
- **Hamstrings has no region image.** Confirmed.
- **Feet:** both foot photos sit after the Toe Points copy. Their captions ("Dorsi kneels", "Toe points") show which goes where, so each moves into its own card (Layout B). The intro has `plantar-muscles.png` floated right.
- **The "pressing out on your inner thigh" image link** (`deep-lunge-side-reach.jpg`) is in **Glutes → Deep Lunge (twisting version)**, not Adductors → On All 3's. Embed it there.
- **Downward Dog:** the 5 variation images are plain links (Pedal out, 1 leg up, Far out, More knee bend, Hips pop up). Confirmed. There's also a video, `cNMsvlNiG2k`.
- **More stretches already have videos** than the table shows: Gastroc & Soleus, Leg On Ledge, Downward Dog, Deep Lunge (Hamstrings, Quads, Hip Flexors), Couch Stretch, Knee Hugs, Standing Side Arch, Lat Stretch, Arms Above Head On Wall (Shoulders). All Layout A.
- **Knee Hugs And Figure Fours shows `nRc2DGxEVhY` twice in a row** on the live page.
- **Theracane:** "Theracane how to page!" is already plain text with no link. Nothing to change. (The QL Pro Tip also mentions a "Thera-cane", also unlinked.)
- **Text-only (Layout C) after recovery:** Dorsi Kneels/Toe Points get photos; the rest of Back (Knee Hug Rotations, Plough), Abs (each of the four: one round-up video at the end), Obliques (Side Dog, Side Hang), Diaphragm, Intercostals, Chest, Shoulders (except Arms Above Head On Wall), Rotator Cuff, Neck, Triceps, Biceps, and Forearms (Traction + both H4s) have no media of their own.

## Missing from this folder

- `stretch-pillar-reference/Main.dc.html` and `Mobile.dc.html` aren't on disk. I can read the design
  canvas artifact instead (https://claude.ai/artifact/NrwZBF9y3uczXSExwRB49M), or Nick can drop the files in.
- The handoff's `BRAND_GUIDE.md` is `Ached BodyBRAND_GUIDE.md` in the project folder.

## Restored (2026-12-05, `_build/restore_stretch_videos.py`)

Note: the original page had **18** standalone video blocks, not 15. 15 are now back on the page (13 spots)
and checked: the page's visible text is unchanged. The other 3 were left out because the same video already
plays in that section: `ROMxK6-f4-g` (Calf), `GyhpYpZhiUw` (Balancing Quad), and `nRc2DGxEVhY` (Seated Version, per Nick).
The page now has 30 embeds of 23 unique videos. Abs "Video below" is fulfilled by the round-up
video at the end of the section (the inventory script only checks inside the same H3, so it still lists it).

## Lost words: the migration swapped 12 linked phrases for video players

In the original, these were text links to YouTube. The migration replaced each link, **including its
words**, with a video player, so 12 sentences now read with a hole in them:

| Section | Original sentence (linked words in [brackets]) | Live page now |
|---|---|---|
| Ankle Rolls | [Watch the video here!] | player only |
| Gastroc & Soleus | I made [this video] to show you exactly how I do it. | "I made ▶ to show you…" |
| Leg On Ledge | Here's [a video] for you to see it in action! | "Here's ▶ for you…" |
| Downward Dog | Try [these variations] to find what works best for you: | "Try ▶ to find…" |
| Deep Lunge (Hamstrings) | P.S. This is different from the [Deep lunge for hip-flexors]. | "…different from the ▶." |
| Deep Lunge – Quad Focus | This [basic stretch] is great for your quads… | "This ▶ is great…" |
| Couch Stretch | Use a couch or wall for [this powerful stretch]. | "…wall for ▶." |
| Balancing Quad | You can watch [this video] to learn about… | "You can watch ▶ to learn…" |
| Knee Hugs | [This easy stretch] can be done in bed… | "▶ can be done…" |
| Knee Hugs | I made [this video] so you can see exactly what I mean! | "I made ▶ so you…" |
| Deep Lunge (Hip Flexors) | Follow along with [the video] to see it in action. | "Follow along with ▶ to see…" |
| Standing Side Arch | Here's a [video tutorial] to watch! | "Here's a ▶ to watch!" |

So the "Knee Hugs shows the video twice" issue is really two separate links to the same video.

**Restored 2026-12-05** (`_build/restore_stretch_links.py`, approved by Nick): all 12 phrases are links
again (to the YouTube Short, new tab), and each player now sits just after its paragraph instead of
mid-sentence. Knee Hugs shows its player once, after "I made this video so you can see exactly what I
mean!". A word-level diff against the committed page shows only these 12 phrases added.

## Nick's answers (2026-12-05)

- **Knee Hugs video (Q7/Q8):** show "How To Do Knee Hugs" (`nRc2DGxEVhY`) **once** under Knee Hugs And Figure Fours. Don't add it back under Seated Version.
- **`side-bend-6.jpg` twice (Q4):** leave both as they are for now.
- **Hip-swivel order 2, 3, 1 (Q5):** deliberate. Keep it.
- **Seated Breath Twist video (Q9):** Nick will record one later. Text only for now; it stays on the shot list.
- **"Updated" date (Q6):** change it by hand only for significant edits to the page. Typos and link fixes don't count. Store it as one config value, not set automatically on deploy.
- **Still open:** Kit form embed code + tag (Q1), OK to restore the recovered videos (Q2), round-up video placement (Q10), `start` timestamps (Q3).

## Questions for Nick

From the handoff (section 15), updated:
1. Kit form ID / embed code, and which tag? Is the homepage form going to Kit too?
2. ~~Any copy of the page from before the migration?~~ Found the WordPress export. The 15 recovered videos above are from their original positions. OK to put them back?
3. For repeated videos, do you want `start` timestamps per section? (Most are Shorts, so probably not.)
4. `side-bend-6.jpg` appears under two different phase captions. Same photo on purpose?
5. Is the hip-swivel order (2, 3, 1) deliberate? (It was the same in the original.)
6. What "Updated" date should show, and should it update on each deploy?

New:
7. Knee Hugs And Figure Fours shows "How To Do Knee Hugs" twice in a row. Keep both, or show it once?
8. The original also had that video under "Lying Back Figure Four → Seated Version". Put it back there?
9. Seated Breath Twist says it "requires this video", but there never was one. Re-record, or leave as text?
10. Abs, Obliques, Back and Adductors each end with a round-up video. Keep each where it was (end of the section / under the last stretch)?
