"""Tall olive tower with a teal dome, on a violet stone base with golden doors."""

import math

WALL = "#98a06a"
WALL_DARK = "#7b8352"
STONE = "#a89cba"
STONE_DARK = "#8c7fa1"
GOLD = "#e0ad2f"
TEAL = "#4fb3a9"
GREEN = "#2f9148"
ORANGE = "#f07f28"
GLASS = "#93d3e8"


def octagon(m, r, z, h, color, top=None):
    with m.at(z=z):
        m.lathe([(r, 0), (r if top is None else top, h)], color, sides=8, smooth=False)


def build(m):
    with m.at(0.02, 0.1, scale=0.96):
        # Stone base with blocks at the corners.
        m.box(1.62, 1.34, 0.94, STONE)
        for x in (-0.76, 0.76):
            for y in (-0.62, 0.62):
                for i in range(4):
                    with m.at(x, y, 0.02 + i * 0.23):
                        m.box(0.24 if i % 2 else 0.2, 0.22, 0.2, STONE_DARK if i % 2 else STONE, bevel=m.q(0.02, 0))
        with m.at(z=0.92):
            m.box(1.78, 1.5, 0.12, STONE, bevel=m.q(0.02, 0))

        # Tower, with a tall window on every second side.
        octagon(m, 0.76, 1.04, 1.3, WALL)
        for z in (1.1, 2.3):
            octagon(m, 0.8, z, 0.07, WALL_DARK)
        octagon(m, 0.9, 2.37, 0.14, STONE, top=0.95)
        flat = 0.76 * math.cos(math.pi / 8)
        for turn in (0, 90, 180, 270):
            with m.at(turn=turn):
                with m.at(0, -flat, 1.34):
                    m.window(0.36, 0.62, "#7a5a3a", pane=GLASS, bars=(1, 2), border=0.045, sill="#5b5a78")
                    with m.at(0, -0.03, 0.76):
                        m.awning(0.48, 0.2, 0.16, (GREEN, ORANGE), 4, frill=0.04)
        # Dome, with snow on its shoulders.
        n = m.q(14, 5)
        dome = [(0.78 * math.cos(math.pi / 2 * k / n), 0.62 * math.sin(math.pi / 2 * k / n)) for k in range(n)]
        with m.at(z=2.51):
            m.lathe([*dome, (0, 0.62)], TEAL, sides=m.q(48, 16))
            for k in range(8):
                a = math.pi * 2 * (k + 0.25) / 8  # along the edges of the light version's dome
                m.tube([(r * 1.01 * math.cos(a), r * 1.01 * math.sin(a), z) for r, z in dome], 0.018, "#3c928a", sides=m.q(8, 3))
            with m.at(z=0.6):
                m.lathe([(0.1, 0), (0.06, 0.08), (0.02, 0.1), (0.02, 0.24), (0, 0.26)], GOLD, sides=m.q(20, 7))
        # A gold star over the front.
        with m.at(0, -0.84, 2.45):
            with m.at(tilt=90):
                m.cyl(0.17, 0.05, "#8a7337", sides=m.q(28, 10))
            points = [(r * math.sin(math.pi * k / 5), r * math.cos(math.pi * k / 5)) for k in range(10) for r in [0.14 if k % 2 == 0 else 0.06]]
            with m.at(y=-0.07):
                m.slab(points[::-1], 0.03, GOLD)

        # Way in.
        with m.at(0, -0.67):
            with m.at(y=-0.03):
                m.box(0.94, 0.2, 0.86, STONE_DARK, bevel=m.q(0.02, 0))
            with m.at(y=-0.135, z=0.04):
                m.window(0.46, 0.66, STONE, pane=GOLD, bars=(1, 0), arch=0.2, border=0.07)
                for x in (-0.115, 0.115):
                    with m.at(x, -0.06, 0.1):
                        m.window(0.13, 0.42, "#b98a1e", pane=GLASS, bars=(0, 0), arch=0.07, border=0.015, depth=0.012)
            with m.at(0, -0.13):
                m.box(0.46, 0.62, 0.02, "#b23a2c")
        for side in (-1, 1):
            with m.at(side * 0.62, -0.8):
                m.cyl(0.09, 0.16, "#c98d72", top=0.12, sides=m.q(16, 7))
                with m.at(z=0.2):
                    m.ball(0.13, "#5d9478", sides=m.q(16, 6))

        # Tall sign hung from the corner.
        with m.at(-0.82, -0.5, 1.06, turn=-12, lean=-2):
            for z in (0.3, 1.1):  # held to the tower
                with m.at(0.2, 0.03, z):
                    m.box(0.3, 0.04, 0.04, "#8a7337")
            m.box(0.27, 0.1, 1.64, "#c9523f", bevel=m.q(0.02, 0))
            with m.at(y=-0.005, z=-0.03):
                m.box(0.32, 0.08, 1.7, "#e8836b", bevel=m.q(0.02, 0))
            with m.at(y=-0.05, z=0.82):
                m.text("HOTEL", 0.22, "#ffd84a", vertical=True, depth=0.03, bold=0.03)
