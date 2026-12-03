# Homepage build

`index.html` is generated. Don't edit it by hand; edit the files here and rebuild:

```bash
python3 _build/build_home.py                   # rebuild
python3 _build/build_home.py --refresh-videos  # rebuild with the latest YouTube uploads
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
`ab-home.js` sends `pain_search {query, matched_area}` and `pain_spot {area}` to GA4, Plausible or Cloudflare Zaraz if one is installed. Nothing is installed yet.
