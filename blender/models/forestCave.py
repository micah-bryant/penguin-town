"""The forest's cave, after the original's: a heap of dark rocks with a wide, low arch to walk in by on the right. On the
left a stream falls in one broad blue sheet to a pool that runs out in front, and bushes and a young pine grow round it."""

import math

from lib import SNOW_SHADE, inset, loop
from models.boulder import rock

from models import pineTree

STONE, STONE_LIGHT, STONE_DARK = "#47474e", "#6d6d75", "#323238"
INSIDE, INSIDE_LIGHT, FLOOR = "#1e1f2b", "#343648", "#4c4d60"
WATER, WATER_DEEP, WATER_TOP = "#0f7fb6", "#0a6796", "#1f9fd4"
STREAK, EDGE, FOAM = "#8bd9f0", "#3cbadb", "#e4f6fc"
BUSH, BUSH_LIGHT = "#5f9a78", "#d3efda"

MOUTH = (1.0, -0.72)
"""Where the middle of the arch is, on the ground at its front."""
INNER = ((-0.5, 0), (-0.52, 0.3), (-0.38, 0.52), (-0.06, 0.61), (0.28, 0.58), (0.47, 0.38), (0.5, 0))
"""The opening, from the foot on its left to the one on its right."""
OUTER = ((-0.82, 0), (-0.86, 0.5), (-0.64, 0.92), (-0.14, 1.06), (0.42, 1.02), (0.84, 0.66), (0.95, 0))
OUT = (0.02, -0.05, 0.03, -0.07, 0.0, -0.04)
"""How far each stone of the arch stands back."""

ROCKS = (
    # x, y, turn, width, depth, height, seed, sides: the crest, the bluff left of the water and the ledges right of it,
    # what the arch leans on, and the rocks in front.
    (0.12, 0.62, -10, 1.0, 0.95, 1.62, 4, 6),
    (0.72, 0.72, 25, 0.95, 0.85, 1.36, 12, 6),
    (-1.42, 0.2, 12, 0.85, 1.0, 1.12, 9, 6),
    (-1.62, -0.3, -20, 0.62, 0.6, 0.56, 21, 6),
    (-0.68, 0.72, 5, 1.0, 0.8, 1.02, 15, 6),
    (-0.1, 0.05, 15, 0.62, 0.9, 0.98, 30, 6),
    (0.02, -0.4, -30, 0.44, 0.46, 0.5, 19, 5),
    (1.1, 0.66, 5, 2.1, 1.2, 0.98, 6, 8),
    (-0.72, 0.3, 8, 0.8, 0.5, 0.94, 23, 6),
    (1.78, 0.12, -15, 0.6, 0.6, 0.86, 27, 6),
    (1.86, -0.86, -60, 0.24, 0.22, 0.15, 3, 5),
    (0.2, -0.72, 40, 0.24, 0.2, 0.2, 8, 5),
    (-1.28, -0.62, 10, 0.34, 0.26, 0.2, 40, 5),
)


def stone(face):
    """Dark rock, paler where it faces up."""
    if face.normal.z > 0.45:
        return STONE_LIGHT
    return STONE_DARK if face.normal.z < -0.05 or face.normal.x > 0.55 else STONE


def arch(m):
    """Big stones leaning on each other round the way in, and the dark behind them."""
    with m.at(*MOUTH):
        for k, back in enumerate(OUT):
            corners = [INNER[k], INNER[k + 1], OUTER[k + 1], OUTER[k]]
            middle = [sum(c[i] for c in corners) / 4 for i in (0, 1)]

            def ring(y, share, corners=corners, middle=middle):
                return [(mx + (x - mx) * share, y, max(0, mz + (z - mz) * share)) for x, z in corners for mx, mz in [middle]]

            m.loft([ring(0.75, 1), ring(back + 0.12, 0.99), ring(back, 0.72)], stone, open_ends=(True, False))
        with m.at(y=0.62):
            m.slab([(-0.55, 0), (0.55, 0), (0.55, 0.62), (-0.55, 0.62)], 0.05, INSIDE)
        for x, y, w, h in ((-0.3, 0.5, 0.34, 0.4), (0.08, 0.52, 0.36, 0.3), (0.36, 0.48, 0.26, 0.44)):  # rocks in there
            with m.at(x, y):
                m.box(w, 0.2, h, lambda f: INSIDE_LIGHT if f.normal.z > 0.5 else "#282a3a", top=(0.8, 0.7))
        with m.at(0, 0.28):
            m.box(1.04, 0.72, 0.012, FLOOR)


SHEET = ((-0.98, -0.36), (-1.0, -0.38), (-1.01, -0.4), (-1.02, -0.42), (-1.03, -0.46), (-1.06, -0.56))
"""The left and the right edge of the water, from its foot up over the lip to where it comes from."""
FALL = ((-0.42, 0.02), (-0.4, 0.36), (-0.36, 0.72), (-0.27, 0.97), (-0.05, 1.05), (0.55, 1.08))
"""How far back it is there, and how high."""


def across(k, share, out=0.0):
    """A point of the falling sheet."""
    left, right = SHEET[k]
    y, z = FALL[k]
    return (left + (right - left) * share, y - out - 0.03 * math.sin(math.pi * share), z + (out if k > 2 else 0))


def waterfall(m):
    columns = m.q(12, 4)
    for k, color in enumerate((WATER_DEEP, WATER, WATER_DEEP, WATER_TOP, WATER_TOP)):
        m.sheet([[across(row, i / columns) for i in range(columns + 1)] for row in (k, k + 1)], color, smooth=True)
    for left, right in ((0, 0.06), (0.95, 1)):
        m.sheet([[across(row, share, 0.006) for share in (left, right)] for row in range(len(FALL))], EDGE)

    def ragged(low, high, k, color, drop, count):
        """A streak across the sheet with a torn lower edge, between two shares of the way from row k to the next."""

        def point(share, up):
            a, b = across(k, share, 0.01), across(k + 1, share, 0.01)
            return tuple(p + (q - p) * up for p, q in zip(a, b))

        shares = [0.07 + 0.87 * i / count for i in range(count + 1)]
        m.sheet(
            [
                [point(s, low - drop * (i % 2) * (0.5 + 0.5 * (i * 7 % 5) / 4)) for i, s in enumerate(shares)],
                [point(s, high) for s in shares],
            ],
            color,
        )

    ragged(0.55, 0.85, 2, STREAK, 0.4, m.q(16, 9))
    ragged(0.62, 0.85, 1, "#1b95c6", 0.45, m.q(16, 7))
    # The pool runs out to the front and the right, over a rim of shaded snow.
    shore = [(-1.08, -0.3), (-1.1, -0.62), (-0.86, -0.92), (-0.4, -1.12), (0.04, -1.16), (0.14, -0.98), (-0.14, -0.72), (-0.3, -0.42)]
    rim = loop(shore, m.q(36, 16))
    for by, z, color in ((-0.045, 0.008, SNOW_SHADE), (0, 0.013, WATER), (0.07, 0.017, WATER_TOP)):
        m.loft([[(x, y, h) for x, y in inset(rim, by)] for h in (z - 0.006, z)], color, open_ends=(True, False))
    for k in range(6):
        size = (0.1, 0.13, 0.1, 0.14, 0.11, 0.09)[k]
        with m.at(-0.96 + 0.115 * k, -0.47 - 0.05 * (k % 2), 0.01):
            m.lathe([(size, 0), (size * 0.8, size * 0.5), (0, size * 0.8)], FOAM, sides=m.q(16, 6), open_ends=(True, False))


PINE = (-1.95, -0.55, 0.6)
"""Where the young pine stands, and its size."""


def build(m):
    for x, y, turn, w, d, h, seed, sides in ROCKS:
        with m.at(x, y, turn=turn):
            rock(m, w, d, h, seed, snow=False, sides=sides, color=stone)
    arch(m)
    waterfall(m)
    with m.at(1.02, 0.0, 0.98):
        m.bush(1.0, 0.3, 0.24, BUSH, BUSH_LIGHT, seed=2)
    with m.at(-1.38, 0.2, 1.04):
        m.bush(0.6, 0.3, 0.22, BUSH, BUSH_LIGHT, seed=5)
    x, y, size = PINE
    with m.at(x, y, scale=size):
        pineTree.build(m)
