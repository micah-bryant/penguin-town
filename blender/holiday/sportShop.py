"""The sport shop at Christmas, as the shop in the original's Ski Village was at the Christmas Party of 2008: strings
of big bulbs round the roof band and along the bottom of the sign, and wreaths between the upper windows on the front,
back and left."""

import itertools

from holiday.kit import light_string, wreath

# From blender/models/sportShop.py: the shop's size and the band round its top.
W, D, H = 1.5, 1.35, 1.85
FRONT = -0.49
BAND = H - 0.16
SPACING = 0.11


def build(m):
    m.flare = 0.035
    with m.at(0.02, 0.17):
        # Round the band, on its face just above its lower edge, so the bulbs hang above the upper windows' frames.
        x, y, z = (W + 0.14) / 2, (D + 0.14) / 2, BAND + 0.055
        corners = [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z), (-x, -y, z)]
        for k, (a, b) in enumerate(itertools.pairwise(corners)):
            light_string(m, [a, b], droop=0.01, spacing=SPACING, start=3 * k)
        # A wreath on the wall between the two upper front windows, and between the upper windows on the back and on
        # the left, where they are lower.
        with m.at(0, -D / 2 - 0.045, 1.52):
            wreath(m, 0.12, thick=0.04, baubles=m.full)
        for turn, x, y in ((180, 0, D / 2 + 0.045), (-90, -W / 2 - 0.045, 0)):
            with m.at(x, y, 1.4, turn=turn):
                wreath(m, 0.11, thick=0.035, baubles=m.full)

    # Along the bottom of the sign, above the door.
    with m.at(0.02, FRONT - 0.18, 0.79):
        light_string(m, [(-0.72, 0, 0), (0.72, 0, 0)], droop=0.03, spacing=SPACING, start=2)
