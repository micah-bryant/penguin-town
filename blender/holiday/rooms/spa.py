"""The spa at Christmas. The original had no spa to copy, so it is dressed in the style of its 2008 party: garland with
big bulbs along the band at the top of the back wall, wreaths of fir around the salon's round mirrors, a wreath in
the window over the bench, and a decorated tree with presents in the open corner of the salon."""

import math

from holiday.kit import GOLD, GREEN, RED, bauble, bauble_tree, bow, bulb_garland, looped_present, wreath

from furniture import D, H

BAND = H - 0.2 + 0.14
"""The top of the brown band along the back wall (rooms/spa.py)."""


def build(m):
    # Garland on the band, either side of the green walls around the window. On the left it is held up above the
    # two loudspeakers, so that it never sags onto them.
    y = D / 2 - 0.06
    bulb_garland(m, [(x, y, BAND) for x in (-3.1, -2.67, -2.21, -1.75, -1.29, -0.83, -0.68)], droop=0.06, spacing=0.18)
    bulb_garland(m, [(0.6 + k * 2.5 / 5, y, BAND) for k in range(6)], droop=0.06, spacing=0.18, start=3)

    # Fir around the two round mirrors of the salon, with a bow on top (rooms/spa.py: radius 0.29, 0.86 high).
    for x in (1.45, 2.2):
        with m.at(x, D / 2 - 0.05, 0.86):
            with m.at(tilt=90), m.at(z=-0.03):
                m.ring(0.31, 0.03, GREEN)
            for k in range(m.q(10, 6)):
                a = 2 * math.pi * (k + 0.5) / m.q(10, 6)
                with m.at(0.31 * math.cos(a), -0.035, 0.31 * math.sin(a)):
                    bauble(m, 0.02, (RED, GOLD)[k % 2], smooth=False)
            with m.at(0, -0.04, 0.31):
                bow(m, 0.16)

    # A wreath hung in the window over the bench.
    with m.at(-0.05, D / 2 - 0.08, 1.18):
        wreath(m, 0.17, baubles=False)

    # The tree in the salon's open corner, between the shower and the shelf of towels, with presents.
    with m.at(2.82, 0.55):
        bauble_tree(m, 0.75)
    for x, y, w, h, color, ribbon in ((2.5, 0.35, 0.13, 0.1, RED, GOLD), (2.55, 0.75, 0.12, 0.13, "#2f8a45", RED)):
        with m.at(x, y, turn=x * 50):
            looped_present(m, w, h, color, ribbon)
