"""Narrow green building leaning back, with a giant pizza on its sign and tables beside it."""

import math

WALL = "#a9b68f"
WALL_DARK = "#7f8c68"
TRIM = "#8e9a78"
BLUE = "#4a4e8e"
ORANGE = "#f39a35"
DOOR = "#4f7f9e"
SHUTTER = "#d8c67a"
YELLOW = "#e2de62"
CHAIR = "#b8352a"
CRUST = "#d9a04a"
CHEESE = "#d8a352"


def pizza(m, r):
    """A round sign facing -Y, centered on the origin."""
    with m.at(tilt=90):
        m.lathe([(r * 1.08, 0), (r * 1.1, 0.05), (r * 0.95, 0.09), (0, 0.09)], CRUST, sides=m.q(48, 16))
        with m.at(z=0.085):
            n = m.q(48, 14)
            edge = [(r * (0.8 + 0.05 * math.sin(9 * k * 2 * math.pi / n)), 2 * math.pi * k / n) for k in range(n)]
            m.loft([[(q * math.cos(a), q * math.sin(a), z) for q, a in edge] for z in (0, 0.02)], CHEESE)
        for i in range(m.q(11, 7)):
            angle, away = i * 2.4, r * 0.66 * math.sqrt((i + 0.4) / m.q(11, 7))
            with m.at(away * math.cos(angle), away * math.sin(angle), 0.1):
                m.cyl(r * 0.13, 0.018, "#7a2f1c" if i % 3 else "#5a5a30", sides=m.q(16, 6))


def table(m, chairs):
    m.cyl(0.11, 0.02, "#8d8f96", sides=m.q(24, 8))
    m.cyl(0.025, 0.2, "#8d8f96", sides=m.q(12, 5))
    with m.at(z=0.19):
        m.lathe([(0.2, -0.05), (0.21, 0.02), (0, 0.03)], "#ffffff", sides=m.q(36, 10), smooth=False)
    for angle in chairs:
        with m.at(0.3 * math.sin(math.radians(angle)), -0.3 * math.cos(math.radians(angle)), turn=angle):
            for x in (-0.05, 0.05):
                with m.at(x, 0):
                    m.box(0.02, 0.1, 0.11, "#4a2a22")
            with m.at(z=0.1):
                m.box(0.15, 0.15, 0.04, CHAIR, bevel=m.q(0.012, 0))
            with m.at(y=-0.065, z=0.12, tilt=10):
                m.box(0.15, 0.035, 0.2, CHAIR, bevel=m.q(0.012, 0))


def build(m):
    m.flare = 0.06
    m.stretch = 1.08
    w, d, h = 1.5, 1.3, 1.85
    with m.at(-0.5, 0.12):
        m.box(w, d, h, WALL)
        m.box(w + 0.05, d + 0.05, 0.1, "#8a8f8a")
        # Stone edges, cornice and snow.
        for x in (-1, 1):
            with m.at(x * (w / 2 - 0.03), -d / 2 + 0.03):
                m.box(0.1, 0.1, h, WALL_DARK)
        with m.at(z=h - 0.1):
            m.box(w + 0.08, d + 0.08, 0.06, TRIM)
        with m.at(z=h):
            m.box(w + 0.14, d + 0.14, 0.09, WALL_DARK, bevel=m.q(0.015, 0))
        with m.at(0.02, 0.02, h + 0.09):
            m.snow(w + 0.06, d + 0.06, 0.1, drip=0.05, seed=2)

        front = -d / 2
        for x in (0.05, 0.46):
            with m.at(x, front, 1.38):
                shuttered(m, 0.26, 0.34)
        for turn, x, y in ((90, w / 2, 0), (-90, -w / 2, 0), (180, 0, d / 2)):
            for shift in (-0.28, 0.28):
                for z in (0.42, 1.28):
                    with m.at(x, y, z, turn=turn):
                        with m.at(shift):
                            if z > 1:
                                shuttered(m, 0.26, 0.34)
                            else:
                                m.window(0.24, 0.4, "#6a6796", pane=YELLOW, bars=(0, 0))

        # The sign, with the pizza overlapping its top corner.
        with m.at(0, front - 0.06, 0.83):
            m.slab([(-0.79, 0), (0.79, 0), (0.83, 0.46), (-0.83, 0.46)], 0.1, BLUE)
            with m.at(y=-0.02):
                m.slab([(-0.71, 0.07), (0.71, 0.07), (0.75, 0.39), (-0.75, 0.39)], 0.05, ORANGE)
            with m.at(y=-0.02, z=0.23):
                m.text("PIZZA", 0.24, "#3b4a78", depth=0.03, bold=0.035, width=1.2)
        with m.at(-0.5, front - 0.13, 1.68, lean=6):
            pizza(m, 0.3)

        # Double doors between two tall windows.
        with m.at(0, front, 0):
            with m.at(y=-0.08):
                m.box(0.78, 0.26, 0.06, "#7d8390", bevel=m.q(0.01, 0))
            with m.at(z=0.06):
                m.door(0.56, 0.62, "#3b5f83", DOOR, pane=YELLOW, leaves=2, glass=(0.42, 0.62))
            for x in (-0.53, 0.53):
                with m.at(x, 0, 0.26):
                    m.window(0.2, 0.42, "#6a6796", pane=YELLOW, bars=(0, 0), border=0.04)

    with m.at(0.83, -0.42, scale=1.15):
        table(m, (-80, 60, 180))
    with m.at(0.95, 0.42, scale=1.15):
        table(m, (-150, 100))


def shuttered(m, w, h):
    m.window(w, h, SHUTTER, pane="#5f5e42", bars=(0, 0), border=0.045)
    slats = m.q(6, 3)
    for i in range(slats):
        with m.at(0, -0.06, h * (i + 0.2) / slats):
            m.box(w * 0.9, 0.02, h / slats * 0.45, "#a89c5c")
