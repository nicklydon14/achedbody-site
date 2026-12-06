"""Animated technique diagrams for the trigger point guide's "How to" cards.

Top-down view of one muscle: a spindle with its fibers running left to right, and the ball.
Plain inline SVG animated with CSS (_build/ab-stretch.css, .ab-tech): no image files, works in
light and dark mode, and holds still for visitors who ask for reduced motion.
"""

MUSCLE = "M14 70 C60 24 180 24 226 70 C180 116 60 116 14 70Z"


def _fibers():
    out = []
    for k in (-30, -20, -10, 0, 10, 20, 30):
        y = 70 + k * 1.55
        out.append(f'<path d="M14 70 C70 {y:.1f} 170 {y:.1f} 226 70"/>')
    return "".join(out)


def _muscle(cls=""):
    return (f'<g class="t-muscle{cls}"><path class="t-belly" d="{MUSCLE}"/>'
            f'<g class="t-fibers">{_fibers()}</g></g>')


def _ball(cls, x=120, y=70):
    return (f'<g class="t-ball {cls}"><circle cx="{x}" cy="{y}" r="17"/>'
            f'<path class="t-seam" d="M{x} {y - 17} V{y + 17}"/></g>')


ARROW = '<marker id="t-arr-{k}" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z"/></marker>'

ANIMS = {
    # Hold the ball on the knot: the pressure rings pulse and the knot fades as it lets go
    "pin": ("Ball held still on a knot in the muscle while the knot eases",
            _muscle() +
            '<circle class="t-knot" cx="120" cy="70" r="24"/>'
            '<circle class="t-ring" cx="120" cy="70" r="20"/><circle class="t-ring t-ring2" cx="120" cy="70" r="20"/>' +
            _ball("t-press")),
    # Ball stays pinned while the muscle lengthens on both sides
    "pin-stretch": ("Ball pinned on the muscle while the muscle lengthens",
                    _muscle(" t-stretch") +
                    '<path class="t-arrow t-arr-l" d="M40 128 H8" marker-end="url(#t-arr-{k})"/><path class="t-arrow t-arr-r" d="M200 128 H232" marker-end="url(#t-arr-{k})"/>' +
                    _ball("t-press")),
    # Ball rolls end to end, the same way the fibers run
    "roll-with": ("Ball rolling along the muscle, the same way its fibers run",
                  _muscle() +
                  '<path class="t-arrow t-guide" d="M48 128 H192" marker-start="url(#t-arr-{k})" marker-end="url(#t-arr-{k})"/>' +
                  _ball("t-along")),
    # Ball crosses the fibers side to side and they twang like guitar strings
    "roll-across": ("Ball rolling across the muscle fibers, side to side",
                    _muscle(" t-strum") +
                    '<path class="t-arrow t-guide" d="M178 34 V106" marker-start="url(#t-arr-{k})" marker-end="url(#t-arr-{k})"/>' +
                    _ball("t-across")),
}


def svg(key):
    label, body = ANIMS[key]
    return (f'<figure class="ab-tech ab-tech-{key}"><svg viewBox="0 0 240 140" role="img" aria-label="{label}">'
            f'<defs>{ARROW}</defs>{body}</svg></figure>').replace("{k}", key)
