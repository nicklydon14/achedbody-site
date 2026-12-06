#!/usr/bin/env python3
"""One-off: put back what the migration dropped from the trigger point guide (_build/trigger-source.html).

Compared with the original page in the WordPress export (`all content on achedbody site.xml`):
- 6 linked phrases had been swapped, words and all, for a video player mid-sentence. The words go back
  as the link; the player moves to just after that paragraph.
- 9 video embeds (WordPress auto-embeds) were missing. They go back where the original had them.
A video linked or embedded twice in the same section shows once (Nick's rule from the stretching guide).
Every anchor must match exactly once, otherwise nothing is written.
"""
import re
from pathlib import Path

SRC = Path(__file__).resolve().parent / "trigger-source.html"
EMBED = re.compile(r'<div class="video-embed"[^>]*><iframe src="https://www\.youtube\.com/embed/([\w-]{11})"[^>]*></iframe></div>')


def embed(vid):
    return ('<div class="video-embed" style="position:relative;padding-bottom:56.25%;height:0;'
            'overflow:hidden;margin:20px 0"><iframe src="https://www.youtube.com/embed/' + vid +
            '" style="position:absolute;top:0;left:0;width:100%;height:100%;border:0" '
            'allowfullscreen loading="lazy"></iframe></div>')


# Inline players in page order: (video id, original link URL, original linked words, show the player after the paragraph?)
LINKS = [
    ("5fCdZZIKxck", "https://www.youtube.com/shorts/5fCdZZIKxck", "Hamstring Trigger Point video", True),
    ("48M319Q3huY", "https://www.youtube.com/shorts/48M319Q3huY", "breakdown video", True),
    ("s3Jf4xS2uew", "https://www.youtube.com/shorts/s3Jf4xS2uew", "Use this video", True),
    ("8-FUcs-Hq5A", "https://www.youtube.com/watch?v=8-FUcs-Hq5A", "this video to guide", True),
    ("ZqfgVd1M1UA", "https://www.youtube.com/shorts/ZqfgVd1M1UA", "Check it out.", False),  # shown in the glute videos below
    ("GDONUcubLrs", "https://www.youtube.com/shorts/GDONUcubLrs", "trigger point techniques fo your QL", True),
]

# Missing embeds: (where, anchor regex, [video ids]) — inserted right after the anchor
EMBEDS = [
    ("Foot > Using A Lacrosse Ball", r'<img [^>]*src="/images/foot-trigger-point-medial-view\.png"[^>]*/?>', ["ypXVnLQqFWY"]),
    ("Calves > Pin-Point Calf Trigger Techniques", r'<img [^>]*src="/images/calf-trigger-medial-gastroc-dorsi-flex\.png"[^>]*/?>', ["RHq7ILhYUZE"]),
    ("Tibialis Anterior > Protocol", r'<img [^>]*src="/images/a-tibialis-trigger\.jpg"[^>]*/?>', ["VS_gEQ17F-0"]),
    ("Hamstrings", r'<img [^>]*src="/images/hamstring-foam-trigger-point-leg-extended\.jpg"[^>]*/?>', ["7KQLRZTua98"]),
    ("Quad > Deep Quad", r'<img [^>]*src="/images/quad-trigger-point-flex-leg\.png"[^>]*/?>', ["iCnMKXbWano"]),
    ("Vastus Lateralis", r'part of our Hip section below!</span></p>', ["spp0VrYqkKU"]),
    ("Glutes > Piriformis: the glute videos", r'a new tool I love!</p>', ["HDdrhJrk6E4", "ZqfgVd1M1UA", "s3Jf4xS2uew"]),
]


def main():
    s = SRC.read_text(encoding="utf-8")
    if "Hamstring Trigger Point video" in s:
        raise SystemExit("already restored")
    inline = [m for m in EMBED.finditer(s) if (lambda p: p != -1 and "</p>" not in s[p:m.start()])(s.rfind("<p", 0, m.start()))]
    if [m.group(1) for m in inline] != [v for v, *_ in LINKS]:
        raise SystemExit(f"inline players don't match the plan, nothing written: {[m.group(1) for m in inline]}")
    for where, rx, _ in EMBEDS:
        n = len(re.findall(rx, s))
        if n != 1:
            raise SystemExit(f"{where}: anchor matched {n} times, nothing written")
    for m, (vid, url, words, show) in reversed(list(zip(inline, LINKS))):
        close = s.find("</p>", m.end())
        link = f'<a href="{url}" target="_blank" rel="noopener">{words}</a>'
        s = s[:m.start()] + link + s[m.end():close + 4] + ("\n" + m.group(0) if show else "") + s[close + 4:]
    for where, rx, ids in EMBEDS:
        m = re.search(rx, s)
        s = s[:m.end()] + "".join("\n" + embed(v) for v in ids) + s[m.end():]
    SRC.write_text(s, encoding="utf-8")
    print(f"restored {len(LINKS)} links and {sum(len(i) for *_, i in EMBEDS)} embeds")


if __name__ == "__main__":
    main()
