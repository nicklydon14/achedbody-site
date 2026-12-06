#!/usr/bin/env python3
"""One-off: put back the 12 linked phrases the migration replaced with video players.

In the original page (WordPress export) these were text links to YouTube. The migration
swapped each link, words and all, for an embed in the middle of the sentence. This puts the
words back as the link and moves the player to just after that paragraph. Where the same
video is linked twice in one section (Knee Hugs), the player shows once, after the second
paragraph ("I made this video so you can see exactly what I mean!").
"""
import re
from pathlib import Path

PAGE = Path(__file__).resolve().parent.parent / "ultimate-stretch" / "index.html"
EMBED = re.compile(r'<div class="video-embed"[^>]*><iframe src="https://www\.youtube\.com/embed/([\w-]{11})"[^>]*></iframe></div>')

# Inline players in page order: (video id, original linked words, show the player after this paragraph?)
LINKS = [
    ("ipIsAWV2bno", "Watch the video here!", True),          # Ankle Rolls
    ("ROMxK6-f4-g", "this video", True),                     # Gastroc & Soleus
    ("iLu-wnpd4XI", "a video", True),                        # Leg On Ledge
    ("cNMsvlNiG2k", "these variations", True),               # Downward Dog
    ("LnzPbmjlbDo", "Deep lunge for hip-flexors", True),     # Deep Lunge (Hamstrings) P.S.
    ("GyhpYpZhiUw", "basic stretch", True),                  # Deep Lunge - Quad Focus
    ("nRc2DGxEVhY", "this powerful stretch", True),          # Couch Stretch
    ("GyhpYpZhiUw", "this video", True),                     # Balancing Quad Stretch
    ("nRc2DGxEVhY", "This easy stretch", False),             # Knee Hugs (player shown once, below)
    ("nRc2DGxEVhY", "this video", True),                     # Knee Hugs
    ("LnzPbmjlbDo", "the video", True),                      # Deep Lunge (Hip Flexors)
    ("jsiI7epJx_E", "video tutorial", True),                 # Standing Side Arch
]


def main():
    s = PAGE.read_text(encoding="utf-8")
    inline = []
    for m in EMBED.finditer(s):
        p_open = s.rfind("<p", 0, m.start())
        if p_open != -1 and "</p>" not in s[p_open:m.start()]:
            inline.append(m)
    found = [m.group(1) for m in inline]
    expected = [v for v, _, _ in LINKS]
    if found != expected:
        raise SystemExit(f"inline players don't match the plan, nothing written:\n{found}\n{expected}")

    # Work from the end so earlier offsets stay valid
    for m, (vid, words, show) in reversed(list(zip(inline, LINKS))):
        close = s.find("</p>", m.end())
        player = m.group(0)
        link = (f'<a href="https://www.youtube.com/shorts/{vid}" target="_blank" rel="noopener">{words}</a>')
        after = "\n" + player if show else ""
        s = s[:m.start()] + link + s[m.end():close + 4] + after + s[close + 4:]
    PAGE.write_text(s, encoding="utf-8")
    print(f"restored {len(LINKS)} links")


if __name__ == "__main__":
    main()
