"""A thick mossy log come to rest across two rocks, with a hollow at its sawn end."""

import math

from lib import SNOW, SNOW_SHADE
from models.boulder import rock

BARK = "#7d5a3e"
BARK_DARK = "#5f422e"
MOSS = "#7fa650"
MOSS_DARK = "#5f8742"
CUT = "#dcb47c"
HOLLOW = "#3a2a22"

R = 0.19


def shell(point):
    """Bark, with moss creeping down unevenly from the top."""
    creep = point.z / R - 0.25 - 0.5 * math.sin(point.x * 7 + 1)
    if creep > 0:
        return MOSS if creep > 0.45 else MOSS_DARK
    return BARK if point.z > -0.1 else BARK_DARK


def build(m):
    with m.at(-0.52, 0.0, turn=15):
        rock(m, 0.5, 0.56, 0.2, seed=6, snow=False)
    with m.at(0.5, 0.03, turn=-20):
        rock(m, 0.42, 0.5, 0.15, seed=17, snow=False)
    n = m.q(20, 9)
    with m.at(z=0.33, lean=2.5):
        count = m.q(24, 9)

        def ring(x, share=1.0):
            return [
                (
                    x,
                    R * share * (1 + 0.07 * math.sin(2 * a + x * 3)) * math.cos(a),
                    R * share * (1 + 0.06 * math.sin(3 * a + x * 2)) * math.sin(a),
                )
                for a in (math.tau * (k + 0.5) / n for k in range(n))
            ]

        m.loft([ring(-0.88 + 1.76 * k / count) for k in range(count + 1)], shell, open_ends=(True, True), blend=True, smooth=True)
        for end in (-1, 1):  # a pale cut with a dark hollow in it
            x = end * 0.88
            for share, out, color in ((1.0, 0.0, CUT), (0.52, 0.004, HOLLOW)):
                rings = [ring(x - end * 0.004, share), ring(x + end * out, share)]
                m.loft(rings if end > 0 else rings[::-1], color, open_ends=(end > 0, end < 0))
        # The stub of a branch, and snow lying on the high side.
        with m.at(0.28, -0.1, 0.1, tilt=48, lean=12):
            m.cyl(0.05, 0.19, BARK, top=0.042, sides=m.q(12, 6))
            with m.at(z=0.19):
                m.cyl(0.036, 0.005, CUT, sides=m.q(12, 6))
        for x, length in ((-0.42, 0.62), (0.55, 0.36)):
            with m.at(x, 0.03, R * 0.9):
                m.loft(
                    [
                        [(length / 2 * c, 0.115 * s, -0.045 * abs(s)) for c, s in circle(m.q(16, 8))],
                        [(length / 2 * 0.8 * c, 0.075 * s, 0.045) for c, s in circle(m.q(16, 8))],
                    ],
                    lambda f: SNOW if f.normal.z > 0.3 else SNOW_SHADE,
                    open_ends=(True, False),
                    smooth=True,
                )


def circle(n):
    """The cosine and sine of `n` even turns."""
    return [(math.cos(a), math.sin(a)) for a in (math.tau * k / n for k in range(n))]
