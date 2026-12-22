"""The snack shed: plank walls with a door in the side, a kitchen behind a wide counter under a striped awning, and a
purple sign as wide as the front with three lamps over it, after the original's."""

import math

PLANKS, DARK_PLANK, TRIM = ("#a48a78", "#957b6a"), "#6b5148", "#f3eee2"
PINK, CREAM, LILAC, PURPLE, TILE, LIME = "#dfa3d0", "#f7f0a4", "#cdb7ea", "#5b3a8c", "#6d4aa2", "#c8f06a"
STEEL, STEEL_DARK, SLATE, INSIDE = "#aab2c2", "#7d8696", "#4b4a58", "#6d4b52"
WIDE, FRONT, BACK = 1.36, -0.3, 0.5
COUNTER, WALL = 0.3, 0.84
"""How high the counter and the walls are."""


def planks(m, length, h, count):
    """A wall of upright planks along X, standing on the origin and facing -Y."""
    m.box(length, 0.05, h, PLANKS[1])
    with m.at(y=-0.027):
        stripes(m, length, h, count)


def stripes(m, length, h, count, colors=PLANKS):
    """Upright stripes by turns in two colors, as thin as paint."""
    rows = [[(length * (k / count - 0.5), 0, z) for k in range(count + 1)] for z in (0, h)]
    m.sheet(rows, lambda f: colors[int((f.calc_center_median().x / length + 0.5) * count) % 2])


def food(m):
    """On the counter, from the left: ketchup and mustard, a golden fish, a drink, a slice of pizza and the till."""
    for x, color in ((-0.58, "#d8342c"), (-0.51, "#f0c030")):
        with m.at(x, 0.03):
            m.lathe([(0.026, 0), (0.026, 0.07), (0.008, 0.11), (0, 0.11)], color, sides=m.q(14, 6), open_ends=(True, False))
    with m.at(-0.28, -0.02, 0.03, turn=-14):
        with m.at(lean=90):
            m.lathe([(0, -0.11), (0.05, -0.01), (0.028, 0.08), (0, 0.1)], "#f0a93a", sides=m.q(14, 6), squash=0.9)
        with m.at(0.12, 0, -0.03):
            m.box(0.03, 0.03, 0.09, "#e08a2a", top=(1.6, 1))
    with m.at(0.02, 0):
        m.cyl(0.032, 0.1, "#4a78c8", top=0.042, sides=m.q(16, 7))
        with m.at(z=0.045):
            m.cyl(0.0385, 0.025, "#ffffff", top=0.041, sides=m.q(16, 7))
        for lean in (-8, 10):
            with m.at(0, 0, 0.08, lean=lean):
                m.box(0.01, 0.01, 0.1, "#ffffff")
    with m.at(0.22, -0.01):
        m.cyl(0.085, 0.012, "#ffffff", sides=m.q(24, 9))
        with m.at(z=0.012):
            m.loft([[(-0.05, -0.035, z), (0.06, -0.01, z), (-0.03, 0.05, z)] for z in (0, 0.018)], "#f2b84a")
    with m.at(0.5, 0.05, turn=8):
        m.box(0.2, 0.15, 0.07, STEEL)
        with m.at(0, 0.03, 0.07):
            m.box(0.18, 0.08, 0.08, STEEL_DARK, top=(1, 0.6))
            with m.at(0, -0.032, 0.035, tilt=-12):
                m.box(0.09, 0.012, 0.03, "#d8f0c0", material="glow")


def kitchen(m):
    """What shows behind the counter: a stove with a pan, an oven on a shelf and a picture of the menu."""
    with m.at(0, BACK - 0.06):
        m.box(WIDE - 0.08, 0.02, WALL, INSIDE)
    with m.at(0.28, 0.3):
        m.box(0.42, 0.24, 0.42, STEEL)
        with m.at(z=0.42):
            m.box(0.42, 0.24, 0.015, "#33363f")
            m.cyl(0.075, 0.03, "#22252b", sides=m.q(18, 8))
            with m.at(z=0.03):
                m.cyl(0.06, 0.006, "#f2b84a", sides=m.q(18, 7))
            with m.at(0.11, -0.03, 0.02):
                m.box(0.09, 0.015, 0.012, "#22252b")
    with m.at(-0.22, 0.32):
        m.box(0.34, 0.2, 0.4, "#8a6a50")
        with m.at(z=0.4):
            m.box(0.26, 0.18, 0.16, TRIM)
            with m.at(-0.03, -0.092, 0.03):
                m.box(0.15, 0.01, 0.1, "#3a4a5c")


def sign(m):
    """As wide as the front, standing on its origin: letters on purple tiles between bubbles, in a lilac frame."""
    w, h = WIDE + 0.1, 0.4
    m.box(w, 0.07, h, LILAC)
    with m.at(0, -0.04, 0.035):
        m.box(w - 0.07, 0.02, h - 0.07, PURPLE)
        for z, colors in ((0, (TILE, PURPLE)), (0.165, (PURPLE, TILE))):
            with m.at(0, -0.012, z):
                stripes(m, w - 0.07, 0.165, 8, colors)
    with m.at(0, -0.054, 0.2):
        m.text("SNACKS", 0.21, "#2c5a30", depth=0.006, bold=0.055, width=0.99)
        with m.at(0, -0.008):
            m.text("SNACKS", 0.2, LIME, depth=0.01, bold=0.012, width=0.95)
    for x, z, r, color in (
        (-0.6, 0.27, 0.05, "#f0a860"),
        (-0.62, 0.12, 0.034, "#f27ab0"),
        (0.6, 0.29, 0.034, "#f27ab0"),
        (0.6, 0.14, 0.052, "#f0a860"),
    ):
        with m.at(x, -0.053, z, tilt=90):
            m.lathe([(r, 0), (0, 0.004)], color, sides=m.q(20, 8), smooth=False, open_ends=(True, False))
            with m.at(z=0.005):
                m.lathe([(r * 0.62, 0), (0, 0.004)], PURPLE, sides=m.q(20, 7), smooth=False, open_ends=(True, False))
    for x in (-0.44, 0, 0.44):  # a lamp on a bent arm
        m.tube([(x, 0, h - 0.02), (x, -0.02, h + 0.11), (x, -0.12, h + 0.12), (x, -0.145, h + 0.05)], 0.012, STEEL_DARK, sides=m.q(10, 4))
        with m.at(x, -0.145, h - 0.005, tilt=-14):
            m.lathe([(0.085, 0), (0.03, 0.05), (0, 0.065)], "#e8dfae", sides=m.q(24, 9), open_ends=(True, False))
            m.lathe([(0, -0.03), (0.035, 0.005)], "#fff3b0", sides=m.q(16, 7), open_ends=(False, True), material="glow")


def side_door(m):
    """In the right-hand wall, with a window and a lamp over it, and a life ring beside it."""
    m.box(0.3, 0.03, 0.64, "#4a55b0")
    with m.at(0, -0.012):
        m.box(0.25, 0.03, 0.6, "#6d7be0")
        with m.at(0, -0.012, 0.32):
            m.box(0.15, 0.02, 0.19, "#9fd4ea")
        with m.at(0.09, -0.02, 0.24):
            m.box(0.02, 0.02, 0.07, TRIM)
    with m.at(0, -0.09, 0.7):
        m.lathe([(0.06, 0), (0.02, 0.04), (0, 0.05)], "#e8dfae", sides=m.q(18, 7))
        with m.at(0, 0.045, 0.03):
            m.box(0.015, 0.09, 0.015, STEEL_DARK)
    with m.at(-0.3, -0.06, 0.14, tilt=78):
        n = m.q(28, 12)
        rows = []
        for r, z in ((0.06, 0), (0.1, 0.03), (0.14, 0)):
            rows.append([(r * math.cos(math.tau * k / n), r * math.sin(math.tau * k / n), z) for k in range(n + 1)])
        m.sheet(rows[::-1], "#e2473c", smooth=True)


def build(m):
    with m.at(0, FRONT):
        planks(m, WIDE, COUNTER, 9)
        with m.at(z=-0.001):
            m.box(WIDE + 0.03, 0.08, 0.05, DARK_PLANK)
        with m.at(0, 0.03, COUNTER):
            m.box(WIDE + 0.05, 0.25, 0.03, TRIM)
            with m.at(0, -0.02, 0.03):
                food(m)
        for side in (-1, 1):
            with m.at(side * (WIDE / 2 - 0.03), 0, COUNTER):
                m.box(0.07, 0.06, WALL - COUNTER, DARK_PLANK)
        with m.at(-WIDE / 2 + 0.06, -0.045, 0.42, lean=-4):  # the menu, in chalk
            m.box(0.19, 0.02, 0.24, "#a5744a")
            with m.at(0, -0.008, 0.015):
                m.box(0.16, 0.02, 0.21, "#2f5a4c")
                for k in range(4):
                    with m.at(-0.01 * (k % 2), -0.012, 0.035 + 0.042 * k):
                        m.box(0.1 - 0.02 * (k % 2), 0.004, 0.012, "#cfe8d8")
        with m.at(0, -0.01, WALL - 0.03):
            m.awning(WIDE + 0.06, 0.2, 0.15, (PINK, CREAM), 9, frill=0.05)
        with m.at(0, -0.045, WALL - 0.04):
            sign(m)
    middle, deep = (FRONT + BACK) / 2, BACK - FRONT
    for side in (-1, 1):
        with m.at(side * WIDE / 2, middle, turn=side * 90):
            planks(m, deep, WALL, 5)
            if side > 0:
                with m.at(0.08, -0.03):
                    side_door(m)
    with m.at(0, BACK, turn=180):
        planks(m, WIDE + 0.05, WALL, 9)
    kitchen(m)
    with m.at(0, middle + 0.04, WALL - 0.01, tilt=-2):  # the roof, with snow and a stovepipe
        m.box(WIDE + 0.16, deep + 0.06, 0.06, SLATE)
        with m.at(0, 0.06, 0.06):
            m.snow(WIDE + 0.1, deep - 0.08, 0.07, drip=0.05, seed=9, detail=0.9)
        with m.at(0.45, 0.16, 0.06):
            m.cyl(0.05, 0.2, STEEL, sides=m.q(16, 7))
            with m.at(z=0.21):
                m.cyl(0.085, 0.06, STEEL_DARK, top=0, sides=m.q(16, 7))
    with m.at(-0.84, -0.12):  # a full bin
        m.cyl(0.075, 0.2, STEEL, top=0.09, sides=m.q(20, 9))
        with m.at(z=0.2):
            m.lathe([(0.082, 0), (0.05, 0.035), (0, 0.045)], "#e9e4d6", sides=m.q(14, 6), smooth=False, open_ends=(True, False))
