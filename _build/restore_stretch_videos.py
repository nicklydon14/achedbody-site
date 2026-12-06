#!/usr/bin/env python3
"""One-off: put back the Elementor video blocks the migration dropped from /ultimate-stretch/.

Positions come from the original page in the WordPress export
(`all content on achedbody site.xml`, `_elementor_data`). See
_build/ultimate-stretch-inventory-report.md. Each anchor must match exactly once,
otherwise nothing is written. Videos already embedded in the same section are left out.
"""
import re
from pathlib import Path

PAGE = Path(__file__).resolve().parent.parent / "ultimate-stretch" / "index.html"


def embed(vid):
    return ('<div class="video-embed" style="position:relative;padding-bottom:56.25%;height:0;'
            'overflow:hidden;margin:20px 0"><iframe src="https://www.youtube.com/embed/' + vid +
            '" style="position:absolute;top:0;left:0;width:100%;height:100%;border:0" '
            'allowfullscreen loading="lazy"></iframe></div>')


# (where, anchor regex, "after" or "before", [video ids])
PLAN = [
    ("Ankle > Curled Toe Calf Stretch Against A Wall", r'src="/images/toe-curled-calf-stretch-3\.jpg" width="800"/>', "after", ["OUGyIAWRZHw"]),
    ("Hamstrings > Deep Lunge With Hamstring Focus", r'<img [^>]*src="/images/hamstring-deep-lunge\.jpg"[^>]*/>(?=\n<img alt="deep lunge leads to split progression")', "before", ["5wAXkho3hYc"]),
    ("Hamstrings > Hamstring Stretch Videos", r'Hamstring Stretch Videos</h3>', "after", ["U94r_JudbFk", "cNMsvlNiG2k", "iLu-wnpd4XI"]),
    ("Quads > Deep Lunge - Quad Focus", r'src="/images/hip-flexor-and-quad-lunge\.png" width="800"/>', "after", ["LnzPbmjlbDo"]),
    ("Quads > Balancing Quad Stretch", r'to learn about the balancing quad stretch!</p>', "after", ["zZRkn6yKQSI"]),
    ("Glutes > Full Pigeon", r'src="/images/3_4-pigeon-arm-support\.jpg" width="800"/> <figcaption class="widget-image-caption wp-caption-text">level 4</figcaption>\n</figure>', "after", ["KImvdz4l5wQ"]),
    ("Glutes > Deep Lunge (twisting version)", r'src="/images/deep-lunge-chest-to-foot\.jpg" width="800"/>', "after", ["aJeRQ4RF-hg"]),
    ("Glutes > Windshield Wiper Hip Swivels", r'src="/images/hip-swivel-1\.jpg" width="800"/>', "after", ["KGNMR8Z3Zcs"]),
    ("Hip Flexors > Anti Full Pigeon", r'src="/images/reverse-pigeon-2\.jpg" width="800"/>', "after", ["wTCDz2GMd6Q"]),
    ("Adductors > end of section", r'src="/images/1-leg-out-2\.jpg" width="800"/>', "after", ["rfEzXmAX5uo"]),
    ("Back > Hang From Bar", r'gentle pull in your back—no pain, though!</span></p>', "after", ["gCj1eaV9MGY"]),
    ("Abdominals > end of section", r'really lengthen out your extension!</p>', "after", ["vRGecShP7LY"]),
    ("Obliques > Standing Side Bend", r'placing your other hand on your hip\.</strong></p>', "after", ["RLpY8btBJJs"]),
]


def main():
    s = PAGE.read_text(encoding="utf-8")
    for where, pat, pos, ids in PLAN:
        ms = list(re.finditer(pat, s))
        if len(ms) != 1:
            raise SystemExit(f"{where}: anchor matched {len(ms)} times, nothing written")
        if any(f"embed/{v}\"" in s[ms[0].start() - 3000:ms[0].end() + 3000] and v not in ("cNMsvlNiG2k", "iLu-wnpd4XI") for v in ids):
            raise SystemExit(f"{where}: video already nearby, nothing written")
        block = "\n" + "\n".join(embed(v) for v in ids) + "\n"
        m = ms[0]
        s = s[:m.end()] + block + s[m.end():] if pos == "after" else s[:m.start()] + block.lstrip("\n") + s[m.start():]
        print(f"ok  {where}: {', '.join(ids)}")
    PAGE.write_text(s, encoding="utf-8")


if __name__ == "__main__":
    main()
