"""The surf shop at Christmas, dressed in the style of the original's rooms at its Christmas parties, the beach way:
the palm by the hammocks is the Christmas tree, with bulbs on its leaves and around its trunk, a star on top and
presents at its foot; the other palm has bulbs too, lit garlands hang along the juice bar and over
the sign, a wreath hangs over the doorway and the life ring wears a Santa hat."""

import math

from furniture import D
from holiday.kit import BULBS, FUR, GOLD, RED, bulb_at, gift, lit_garland, santa_hat, star, wreath

# The palm by the hammocks (rooms/surfShop.py), whose crown is at (0.12 sin 1.8, 0, HEIGHT) over its foot.
PALM, HEIGHT = (-2.95, -0.7), 1.3


def light_leaves(m, height, leaves, start=0):
    """Hangs a bulb at the end of some of the eight low leaves of a plants.palm."""
    for k in leaves:
        a = math.tau * k / 8
        with m.at(0.12 * math.sin(1.8) + 0.47 * math.cos(a), 0.47 * math.sin(a), height - 0.17):
            bulb_at(m, 0.028, BULBS[(k + start) % len(BULBS)])


def build(m):
    with m.at(*PALM):
        top = (0.12 * math.sin(1.8), 0, HEIGHT)
        # Bulbs at the ends of its low leaves, except by the wall, and a gold star above the high ones.
        light_leaves(m, HEIGHT, (0, 1, 2, 6, 7))
        with m.at(top[0], -0.02, HEIGHT + 0.3):
            star(m, 0.11)
        # More bulbs winding up the trunk.
        count = 12
        for k in range(count):
            t = (k + 0.5) / (count + 1)
            a = 2 * math.pi * t * 2.5
            with m.at(0.12 * math.sin(t * 1.8) + 0.065 * math.cos(a), 0.065 * math.sin(a), HEIGHT * t):
                bulb_at(m, 0.024, BULBS[(k + 3) % len(BULBS)])
    for x, y, turn, size, color, ribbon in (
        (-3.0, -0.4, 15, 0.16, RED, GOLD),
        (-2.72, -0.98, -20, 0.14, "#2f7fe6", FUR),
        (-3.02, -1.02, 30, 0.11, "#2f9a48", GOLD),
    ):
        with m.at(x, y, turn=turn):
            gift(m, size, size, size * 0.75, color, ribbon)

    # A lit garland hung from the front edge of the juice bar's thatched roof (rooms/surfShop.py: its lowest layer of
    # thatch reaches to about 0.22 in front of the bar and 1.09 up), high over the heads of those ordering.
    with m.at(2.25, 0.15, turn=-90):
        lit_garland(m, [(x, -0.25, 1.08) for x in (-0.82, 0, 0.82)], droop=0.06, r=0.026)

    # Bulbs on the leaves of the other palm, in the front corner.
    with m.at(2.5, -1.8):
        light_leaves(m, 1.2, range(8), start=2)

    # Garland along the top of the sign over the shelf (0.9 wide, its top 1.57 up), and a wreath over the doorway.
    with m.at(1.75, D / 2 - 0.08):
        lit_garland(m, [(x, 0, 1.6) for x in (-0.5, 0, 0.5)], droop=0.03, r=0.026, every=3, start=2)
    with m.at(0.2, D / 2 - 0.065, 1.42):
        wreath(m, 0.12)

    # A Santa hat hung on top of the life ring, over the red band at its top (decor.life_ring: 0.2 across, 0.06 thick).
    with m.at(-0.55, D / 2 - 0.12, 1.3 + 0.28, tilt=-8):
        santa_hat(m, 0.09)
