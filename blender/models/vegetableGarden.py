"""The vegetable garden at the edge of the school's yard, after the original's: a bed dug out of the snow, with a row each
of carrots, beets and squash in ridges of dark earth."""

import math

from lib import loop

SOIL = "#6a4a3a"
SOIL_LIGHT = "#7d5a47"
CARROT = "#f08a35"
BEET = "#a0305e"
SQUASH = "#f2bd3e"
LEAF = "#4f9a4c"
LEAF_LIGHT = "#7cc062"


def build(m):
    edge = loop(
        [(-0.68, -0.4), (-0.2, -0.46), (0.3, -0.43), (0.7, -0.38), (0.72, 0.36), (0.25, 0.44), (-0.3, 0.42), (-0.7, 0.38)], m.q(60, 20)
    )
    m.loft([[(x, y, 0) for x, y in edge], [(x * 0.96, y * 0.94, 0.09) for x, y in edge]], SOIL)
    for y in (0.27, 0, -0.27):
        ridge = [[(x, y - 0.1, 0.088), (x, y - 0.04, 0.135), (x, y + 0.04, 0.135), (x, y + 0.1, 0.088)] for x in (0.63, -0.63)]
        m.loft(ridge, lambda f: SOIL_LIGHT if f.normal.z > 0.8 else SOIL)
    for k in range(5):
        with m.at(-0.54 + 0.25 * k, 0.27, 0.13, turn=k * 50):
            m.cyl(0.034, 0.03, CARROT, top=0.024, sides=m.q(16, 5))
            sprig(m, 0.17, 3, 0.022, LEAF_LIGHT)
    for k in range(5):
        with m.at(-0.52 + 0.26 * k, 0, 0.145, turn=k * 40):
            m.ball(0.05, BEET, scale=(1, 1, 0.8), sides=m.q(20, 5))
            with m.at(z=0.03):
                sprig(m, 0.13, 2, 0.04, "#6b8f3f")
    for k in range(3):
        with m.at(-0.42 + 0.42 * k, -0.27, 0.125, turn=70 + 35 * k):
            squash(m)


def sprig(m, tall, count, wide, color):
    """Leaves standing in a bunch, spreading outward."""
    for k in range(count):
        a = math.tau * k / count
        x, y = math.cos(a), math.sin(a)
        tip = (x * tall * 0.45, y * tall * 0.45, tall)
        mid = (x * tall * 0.2, y * tall * 0.2, tall * 0.6)
        m.loft(
            [
                [(0, 0, 0)],
                [
                    (mid[0] - y * wide, mid[1] + x * wide, mid[2]),
                    (mid[0] - x * wide * 0.3, mid[1] - y * wide * 0.3, mid[2]),
                    (mid[0] + y * wide, mid[1] - x * wide, mid[2]),
                ],
                [tip],
            ],
            color,
        )


def squash(m):
    """Lying along X, with a green stalk and a big leaf at its thin end."""
    with m.at(z=0.06, lean=90), m.at(z=-0.12):
        m.lathe([(0, 0), (0.062, 0.035), (0.065, 0.085), (0.036, 0.15), (0.028, 0.2), (0, 0.22)], SQUASH, sides=m.q(22, 6))
    with m.at(0.1, 0, 0.055, lean=80):
        m.cyl(0.014, 0.05, LEAF, sides=m.q(8, 4))
    for side in (-1, 1):
        leaf = [(0.13, 0, 0.05), (0.15, side * 0.09, 0.1), (0.05, side * 0.15, 0.06)]
        a, b, c = leaf if side < 0 else leaf[::-1]
        m.sheet([[a, b], [(0.09, side * 0.07, 0.02), c]] if side < 0 else [[(0.09, side * 0.07, 0.02), c], [a, b]][::-1], LEAF)
