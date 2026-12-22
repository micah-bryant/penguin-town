"""The table outside the Coffee Shop, after the original's: a white cloth on it, two green chairs turned to it and to the
square, and a mug. Two penguins sit there: `atTable` in src/sim/plans/props.ts has their seats."""

import math

GREEN, GREEN_DARK = "#4d8f7b", "#39705f"
DARK, DARKER = "#5a4a46", "#413532"
CLOTH, CLOTH_SHADE = "#fdfdfb", "#d9dfe8"
MUG = "#6fc0ae"
SEAT = 0.17
"""How high one sits."""
CHAIR = (0.45, 0.06, 68)
"""Where the right chair stands, and how far it is turned from the front toward the table. The left one mirrors it."""
TABLE = 0.27
"""How high the table's top is."""


def chair(m, color, shade):
    """Upholstered, with its back leaning away, facing -Y."""
    for x in (-0.09, 0.09):
        for y in (-0.085, 0.085):
            with m.at(x, y):
                m.cyl(0.02, SEAT - 0.06, DARKER, top=0.027, sides=m.q(12, 5))
    with m.at(z=SEAT - 0.07):
        m.box(0.27, 0.26, 0.07, lambda f: color if f.normal.z > 0.5 else shade, bevel=0.015)
    with m.at(y=0.115, z=SEAT - 0.05, tilt=-14):
        m.box(0.25, 0.06, 0.3, lambda f: color if f.normal.y < -0.5 else shade, top=(1.12, 0.8), bevel=0.015)


def table(m, frills=10):
    """A dark foot under a white cloth, whose edge hangs in folds."""
    m.lathe([(0.11, 0), (0.1, 0.02), (0.035, 0.04), (0.05, 0.1), (0.025, 0.16), (0.03, TABLE - 0.02)], DARK, sides=m.q(28, 8), smooth=False)
    n = frills * m.q(4, 2)
    angles = [math.tau * k / n for k in range(n)]
    fold = [math.cos(a * frills) for a in angles]
    m.loft(
        [
            [
                ((0.208 + 0.008 * f) * math.cos(a), (0.208 + 0.008 * f) * math.sin(a), TABLE - 0.075 - 0.012 * f)
                for a, f in zip(angles, fold)
            ],
            [(0.2 * math.cos(a), 0.2 * math.sin(a), TABLE - 0.004) for a in angles],
            [(0.18 * math.cos(a), 0.18 * math.sin(a), TABLE) for a in angles],
        ],
        lambda f: CLOTH if f.normal.z > 0.5 else CLOTH_SHADE,
        open_ends=(True, False),
    )


def set_for_two(m, color, shade):
    table(m)
    x, y, turn = CHAIR
    for side in (-1, 1):
        with m.at(side * x, y, turn=-side * turn):
            chair(m, color, shade)


def build(m):
    set_for_two(m, GREEN, GREEN_DARK)
    with m.at(0.02, -0.07, TABLE, turn=-25):
        m.cyl(0.055, 0.008, "#a9dccf", sides=m.q(24, 9))
        with m.at(z=0.008):
            m.cyl(0.033, 0.055, MUG, top=0.042, sides=m.q(24, 8))
            with m.at(z=0.05):
                m.cyl(0.034, 0.007, "#5b3a22", sides=m.q(24, 8))
            m.tube([(0.036, 0, 0.045), (0.068, 0, 0.038), (0.062, 0, 0.018), (0.034, 0, 0.012)], 0.008, MUG, sides=m.q(8, 3))
