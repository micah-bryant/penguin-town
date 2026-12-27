"""The surf shop at Christmas, the beach way: the palm by the hammocks is the Christmas tree, with bulbs on its leaves and around its
trunk, a star on top and presents at its foot. Lit garlands hang along the juice bar and over the door and the hatch, with a wreath
below that, the biggest board wears a bow, and the life ring a Santa hat."""

import math

from furniture import D, W
from holiday.kit import BULBS, FUR, GOLD, RED, bow, bulb_at, gift, lit_garland, santa_hat, star, wreath

BACK = D / 2
# From rooms/surfShop.py: the palm, made at that scale and so high before that, and the juice bar.
PALM, SCALE, HEIGHT = (-3.0, -0.62, 0.02), 0.8, 1.6
BAR = (2.32, 1.12, 0.045)


def palm_tree(m):
    with m.at(*PALM, scale=SCALE):
        lean = 0.12 * math.sin(1.8)
        for k in (0, 1, 2, 6, 7):  # at the ends of its low leaves, except by the wall
            a = math.tau * k / 8
            with m.at(lean + 0.5 * math.cos(a), 0.5 * math.sin(a), HEIGHT - 0.16):
                bulb_at(m, 0.036, BULBS[k % len(BULBS)])
        with m.at(lean, -0.03, HEIGHT + 0.3):
            star(m, 0.15)
        count = 14
        for k in range(count):  # winding up its trunk
            t = (k + 0.5) / (count + 1)
            a = math.tau * t * 3
            with m.at(0.12 * math.sin(t * 1.8) + 0.07 * math.cos(a), 0.07 * math.sin(a), HEIGHT * t):
                bulb_at(m, 0.03, BULBS[(k + 3) % len(BULBS)])


def build(m):
    palm_tree(m)
    for x, y, turn, size, color, ribbon in (
        (-3.0, -0.32, 15, 0.16, RED, GOLD),
        (-2.78, -0.74, -20, 0.14, "#2f7fe6", FUR),
        (-3.02, -0.95, 30, 0.12, "#2f9a48", GOLD),
    ):
        with m.at(x, y, turn=turn):
            gift(m, size, size, size * 0.75, color, ribbon)
    with m.at(*BAR, turn=-40):  # along the edge of the counter
        lit_garland(m, [(x, -0.235, 0.35) for x in (-0.84, -0.28, 0.28, 0.84)], droop=0.07, r=0.024)
    lit_garland(m, [(x, BACK - 0.13, 1.5) for x in (-1.2, -0.7, -0.15)], droop=0.05, r=0.028)
    lit_garland(m, [(x, BACK - 0.13, 1.5) for x in (-0.12, 0.45, 0.95, 1.5)], droop=0.05, r=0.028, start=1)
    with m.at(0.36, BACK - 0.05, 0.28):
        wreath(m, 0.13)
    with m.at(-1.92, BACK - 0.312, 0.62, turn=-8, tilt=-2):  # around the biggest board
        bow(m, 0.3)
    with m.at(-W / 2 + 0.05, 1.45, 1.3, turn=90), m.at(0, -0.05, 0.25):
        santa_hat(m, 0.1)
