"""The snack stand: a rounded counter under a scalloped awning, a pot of soup, fish on sticks, buns and popcorn, and a
lamp-lit purple sign, after the original's."""

import math

COUNTER, COUNTER_LIGHT, TRIM = "#8f7664", "#a38a77", "#f5edd0"
PINK, PURPLE, LIME = "#c98ab8", "#5c3a86", "#c8e85a"
WOOD, WOOD_DARK, STEEL, DARK = "#a88f7c", "#6b5646", "#aab2c2", "#2e4238"
FISH = ("#8fb6d8", "#e8a15c", "#b8a4d6")
WIDE, DEEP = 1.24, 0.72
FRONT = -DEEP / 2
TOP = 0.36
ROOF = 1.02


def outline(grow, z, count):
    """The counter from above, its front corners round: counter-clockwise from the back right."""
    w, r = WIDE / 2 + grow, 0.2 + grow
    points = [(w, DEEP / 2 + grow, z), (-w, DEEP / 2 + grow, z)]
    for cx, start in ((-(w - r), math.pi), (w - r, 1.5 * math.pi)):
        for k in range(count + 1):
            a = start + math.pi / 2 * k / count
            points.append((cx + r * math.cos(a), FRONT - grow + r + r * math.sin(a), z))
    return points


def fish(m, color):
    """A grilled fish standing nose up on a stick."""
    m.tube([(0, 0, 0), (0, 0, 0.09)], 0.006, WOOD, sides=3)
    with m.at(z=0.13):
        m.lathe([(0, -0.055), (0.03, 0), (0, 0.06)], color, sides=m.q(14, 5), squash=0.55)
        with m.at(y=-0.006, z=-0.075):
            m.slab([(-0.03, 0), (0.03, 0), (0, 0.035)], 0.012, color, back_face=True)


def build(m):
    with m.at(0, 0.045):
        n = m.q(10, 3)
        m.loft([outline(0, 0, n), outline(0, TOP, n)], lambda f: COUNTER_LIGHT if round(f.calc_center_median().x * 9) % 2 else COUNTER)
        m.loft([outline(0.02, 0, n), outline(0.015, 0.06, n)], TRIM, open_ends=(True, False))
        with m.at(z=TOP):
            m.loft([outline(0.05, 0, n), outline(0.05, 0.04, n)], TRIM)
        # The food.
        with m.at(z=TOP + 0.04):
            with m.at(-0.42, -0.16):  # soup
                m.lathe(
                    [(0.09, 0), (0.105, 0.05), (0.1, 0.12), (0.085, 0.12), (0.08, 0.1)], STEEL, sides=m.q(28, 9), open_ends=(True, True)
                )
                with m.at(z=0.1):
                    m.lathe([(0.088, 0), (0, 0.004)], "#e08a3a", sides=m.q(28, 9), open_ends=(True, False))
                m.tube([(0.03, 0, 0.09), (0.11, 0.03, 0.22)], 0.009, WOOD_DARK, sides=m.q(8, 3))
            with m.at(-0.13, -0.17):  # fish on sticks, in a block
                m.box(0.27, 0.1, 0.045, WOOD_DARK)
                for k in range(3):
                    with m.at(-0.085 + 0.085 * k, 0, 0.03):
                        fish(m, FISH[k])
            with m.at(0.2, -0.19):  # a tray of buns
                m.box(0.25, 0.17, 0.02, STEEL)
                for x, y in ((-0.065, -0.035), (0.03, -0.035), (-0.02, 0.04), (0.075, 0.035)):
                    with m.at(x, y, 0.02):
                        m.lathe([(0.045, 0), (0.04, 0.03), (0, 0.048)], "#d99a52", sides=m.q(18, 6), open_ends=(True, False))
            with m.at(0.47, -0.15):  # popcorn
                m.box(0.12, 0.1, 0.13, "#d9503f", top=(1.25, 1.25))
                with m.at(z=0.02):
                    m.box(0.05, 0.12, 0.1, TRIM, top=(1.2, 1.18))
                for x, y in ((-0.04, 0), (0.035, 0.015), (0, -0.02)):
                    with m.at(x, y, 0.14):
                        m.lathe([(0, -0.03), (0.042, 0), (0, 0.04)], "#fff0bd", sides=5, smooth=False)
        # Posts, the back wall and the awning.
        for side in (-1, 1):
            for y in (FRONT + 0.1, DEEP / 2 - 0.05):
                with m.at(side * (WIDE / 2 - 0.05), y, TOP):
                    m.cyl(0.026, ROOF - TOP - (0.2 if y < 0 else 0.05), WOOD_DARK, sides=m.q(14, 5))
        with m.at(0, DEEP / 2 - 0.05, TOP):
            m.box(WIDE - 0.1, 0.04, ROOF - TOP - 0.02, WOOD)
            with m.at(0, -0.03, 0.29):
                m.box(0.8, 0.02, 0.24, DARK)  # the menu
                for k in range(3):
                    with m.at(-0.2, -0.012, 0.045 + 0.065 * k):
                        m.box(0.22 + 0.05 * (k % 2), 0.006, 0.014, TRIM)
                    with m.at(0.24, -0.012, 0.045 + 0.065 * k):
                        m.box(0.09, 0.006, 0.014, "#f0c35a")
        with m.at(0, DEEP / 2, ROOF):
            m.awning(WIDE + 0.14, DEEP + 0.14, 0.2, (PINK, "#f2e27a"), 7, frill=0.07)
        with m.at(0, DEEP / 2 - 0.09, ROOF - 0.005):
            m.snow(WIDE + 0.1, 0.24, 0.06, drip=0.04, seed=9, detail=0.8)
        # The sign, with lamps along it, and a steaming bowl.
        with m.at(0, 0.03, ROOF + 0.1):
            for x in (-0.38, 0.38):
                with m.at(x, 0.034, -0.18):
                    m.box(0.04, 0.04, 0.16, WOOD_DARK)
            m.slab([(-0.52, -0.05), (0.52, -0.05), (0.56, 0.09), (0.48, 0.21), (-0.48, 0.21), (-0.56, 0.09)], 0.06, PURPLE, back_face=True)
            with m.at(0, -0.004, 0.08):
                m.text("SNACKS", 0.14, LIME, depth=0.012, width=0.82)
            for x in (-0.42, -0.31, -0.2, 0.2, 0.31, 0.42):
                with m.at(x, 0.03, 0.235):
                    m.lathe([(0, -0.03), (0.026, 0), (0, 0.03)], "#ffe28a", sides=m.q(12, 4), material="glow")
