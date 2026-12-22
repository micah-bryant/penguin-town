"""Shopping mall: a great green arch of glass between brick wings, under a golden sign."""

import math

from lib import GLASS

GREEN = "#4f8a55"
GREEN_DARK = "#2f6040"
LIGHT = "#74ad70"
BRICK = "#d98548"
CREAM = "#eadfc6"
GOLD, GOLD_DARK = "#f2cb45", "#b98c1e"


def ribs(m, w, reach, rise, count, left, right):
    """A slope of ribbed metal rising backward from the origin, cut off slanting by `left` and `right` at the top."""
    m.sheet([[(-w / 2, 0, 0), (w / 2, 0, 0)], [(left - w / 2, reach, rise), (w / 2 - right, reach, rise)]], GREEN)
    angle = math.degrees(math.atan2(rise, reach))
    for i in range(1, count):
        x = w * (i / count - 0.5)
        length = math.hypot(reach, rise) * min(1, (x + w / 2) / left, (w / 2 - x) / right)
        with m.at(x, 0, 0, tilt=angle), m.at(y=length / 2):
            m.box(0.035, length, 0.04, GREEN_DARK)
    m.tube([(w / 2, 0, 0.02), (w / 2 - right, reach, rise + 0.02)], 0.035, GREEN_DARK)


EMBLEM = (0.31, 1.56)
"""How big the round emblem on the gable is, and how high its middle."""


def emblem(m, r):
    """A shopping bag with a snowflake on it, on a blue round in a golden ring, facing -Y."""
    with m.at(y=0.02, tilt=90):
        m.cyl(r, 0.1, GOLD_DARK, sides=m.q(48, 18))
        m.lathe([(r, 0.1), (r * 0.94, 0.125), (r * 0.84, 0.1)], GOLD, sides=m.q(48, 18), smooth=False, open_ends=(True, True))
        m.cyl(r * 0.86, 0.105, "#2f86c8", sides=m.q(48, 18))
    with m.at(y=-0.125, z=-r * 0.12):
        m.slab([(-0.4 * r, -0.44 * r), (0.4 * r, -0.44 * r), (0.48 * r, 0.3 * r), (-0.48 * r, 0.3 * r)], 0.045, "#e0483a")
        m.tube(
            [(-0.2 * r, 0, 0.28 * r), (-0.16 * r, 0, 0.6 * r), (0.16 * r, 0, 0.6 * r), (0.2 * r, 0, 0.28 * r)],
            0.05 * r,
            "#f7ead0",
            sides=m.q(8, 4),
        )
        for turn in (0, 60, 120):
            with m.at(0, -0.006, -0.07 * r, lean=turn), m.at(z=-0.28 * r):
                m.box(0.085 * r, 0.014, 0.56 * r, "#ffffff")


def build(m):
    with m.at(0, 0.12):
        depth = 2.3
        m.box(3.1, depth, 1.2, CREAM)
        m.box(3.2, depth + 0.1, 0.14, "#cbbfa4")
        with m.at(z=1.2):
            m.box(3.22, depth + 0.12, 0.08, GREEN_DARK, bevel=0.01)
        # Upper hall, with a roof of ribbed metal running round it.
        with m.at(0, 0.2, 1.28):
            m.box(2.3, 1.5, 0.62, CREAM)
            with m.at(z=0.62):
                m.box(2.44, 1.64, 0.09, GREEN, bevel=0.012)
            with m.at(z=0.71):
                m.snow(2.34, 1.54, 0.12, drip=0.06, seed=5)
        for turn, w, out, reach, left, right in (
            (0, 3.22, depth / 2 + 0.06, 0.66, 0.48, 0.48),
            (180, 3.22, depth / 2 + 0.06, 0.28, 0.48, 0.48),
            (90, depth + 0.12, 1.61, 0.48, 0.66, 0.28),
            (-90, depth + 0.12, 1.61, 0.48, 0.28, 0.66),
        ):
            with m.at(turn=turn), m.at(0, -out, 1.28):
                ribs(m, w, reach, 0.34, m.q(18, 9), left, right)
        # Glass lantern on top.
        with m.at(0, 0.25, 2.06):
            m.lathe([(0.4, 0), (0.4, 0.2)], GLASS, sides=8, smooth=False, material="glow")
            for k in range(8):
                a = math.pi * 2 * (k + 0.5) / 8
                with m.at(0.4 * math.cos(a), 0.4 * math.sin(a)):
                    m.box(0.04, 0.04, 0.22, GREEN_DARK)
            with m.at(z=0.2):
                m.lathe([(0.48, 0), (0.12, 0.24), (0.1, 0.3), (0, 0.34)], GREEN, sides=8, smooth=False)

        front = -depth / 2
        # Brick wings with a lamp, a window and a cream base.
        for side in (-1, 1):
            with m.at(side * 1.2, front - 0.04):
                m.box(0.7, 0.12, 1.1, BRICK)
                with m.at(y=-0.03):
                    m.box(0.76, 0.14, 0.2, CREAM, bevel=0.015)
                with m.at(side * 0.04, -0.1, 0.46):
                    m.cyl(0.07, 0.4, "#fdf2a0", sides=m.q(16, 6), material="glow")
                    for z in (-0.02, 0.12, 0.26, 0.4):
                        with m.at(z=z):
                            m.cyl(0.085, 0.03, "#4a4038", sides=m.q(16, 6))
            with m.at(side * 0.86, front - 0.26):
                m.cyl(0.09, 0.16, "#b98a7a", top=0.12, sides=m.q(16, 7))
                with m.at(z=0.2):
                    m.ball(0.13, "#5d9478", sides=m.q(16, 6))
            for turn, shift in ((90, -0.5), (90, 0.5)):
                with m.at(side * 1.55, shift, 0.36, turn=turn * side):
                    m.window(0.5, 0.5, GREEN, pane=GLASS, bars=(1, 1), border=0.04)
        for x in (-1.0, 0, 1.0):
            with m.at(x, depth / 2, 0.36, turn=180):
                m.window(0.56, 0.5, GREEN, pane=GLASS, bars=(1, 1), border=0.04)

        # The arch.
        with m.at(0, front - 0.1):
            n = m.q(28, 9)

            def arch(half, base, rise):
                return [
                    (-half, 0),
                    (half, 0),
                    *((half * math.cos(a), base + rise * math.sin(a)) for a in (math.pi * k / n for k in range(n + 1))),
                ]

            m.slab(arch(0.84, 0.82, 0.74), 0.5, LIGHT)
            with m.at(y=-0.05):  # the gable over it
                m.slab([(-1.16, 0.84), (-0.94, 0.84), (0, 1.62), (0.94, 0.84), (1.16, 0.84), (0, 1.84)], 0.6, GREEN, back_face=True)
            with m.at(y=-0.03):
                m.slab(arch(0.7, 0.82, 0.6), 0.1, GLASS, material="glow")
            for x in (-0.35, 0, 0.35):
                with m.at(x, -0.04):
                    m.box(0.04, 0.03, 0.78 + 0.6 * math.sqrt(1 - (x / 0.7) ** 2), LIGHT)
            for z in (0.66, 0.98):
                with m.at(0, -0.045, z):
                    m.box(1.38 if z < 0.8 else 1.26, 0.03, 0.05, LIGHT)
            for x in (-0.06, 0.06):
                with m.at(x, -0.07, 0.24):
                    m.box(0.03, 0.03, 0.2, "#d7dde0")
            with m.at(0, -0.12):
                m.box(1.7, 0.3, 0.03, "#b5aba0")

        # The emblem at the top of the gable.
        with m.at(0, front - 0.13, EMBLEM[1]):
            emblem(m, EMBLEM[0])

        # Sign.
        with m.at(0, front + 0.3, 1.8, tilt=4):
            m.box(1.7, 0.1, 0.52, "#54492c", bevel=0.03)
            with m.at(y=-0.05, z=0.26):
                m.text("MALL", 0.4, GOLD, depth=0.06, bold=0.025, width=1.46)
        for side in (-1, 1):
            with m.at(side * 1.2, front + 0.35, 1.5):
                m.cyl(0.018, 0.86, "#8b929e", sides=m.q(10, 5))
                with m.at(0.01, 0, 0.58):
                    m.slab([(0, 0), (0.3, 0.07), (0.22, 0.13), (0.3, 0.2), (0, 0.26)], 0.015, "#c93a3a", back_face=True)
