"""Drifts in the sea beside the island: an oval floe with a jagged ridge, and a small submarine alongside.

Its top is level with the island, and it reaches down below the water."""

import math

from lib import SNOW

OLIVE, OLIVE_DARK, STEEL, HOSE = "#a39d68", "#7c774c", "#b4b9c2", "#8a2430"
WATERLINE = -1.7
CENTER = (-0.1, 0.3)


def outline(grow=1.0, wave=1.0, count=44):
    """An oval with shallow notches all around."""
    points = []
    for k in range(count):
        a = math.tau * k / count
        r = grow + wave * (0.028 * math.sin(9 * a + 1) + 0.022 * math.sin(14 * a) + 0.03 * math.sin(4 * a + 2))
        points.append((CENTER[0] + 2.1 * r * math.cos(a), CENTER[1] + 1.43 * r * math.sin(a)))
    return points


def side(face):
    middle = face.calc_center_median()
    return ("#dfe5ec", "#cbd3dd", "#d6dde6", "#bdc6d2")[int(math.atan2(middle.y, middle.x) * 5 + 20) % 4]


def ridge(m):
    """Two sharp crests at the back left, steep and gray in front, running out gently to the right."""
    crest = [(-1.85, 0), (-1.62, 0.5), (-1.5, 0.95), (-1.2, 0.62), (-0.98, 0.92), (-0.6, 0.5), (-0.1, 0.22), (0.5, 0)]
    front = (0.5, 0.36, 0.3, 0.42, 0.38, 0.62, 0.85, 1.1)
    back = (0.7, 1.0, 1.15, 1.3, 1.4, 1.45, 1.5, 1.35)
    rows = [
        [(x, y, 0) for (x, _), y in zip(crest, front, strict=True)],
        [(x + 0.07 * (-1) ** k, y + 0.16, z * 0.55) for k, ((x, z), y) in enumerate(zip(crest, front, strict=True))],
        [(x + z * 0.12, y + 0.3, z) for (x, z), y in zip(crest, front, strict=True)],
        [(x, y, 0) for (x, _), y in zip(crest, back, strict=True)],
    ]
    m.sheet(rows, lambda f: SNOW if f.normal.z > 0.62 else "#e2e7ee" if f.normal.x > 0.1 else "#aab3c0")


def submarine(m):
    """Floats on the origin: an orange dome on an olive hull, with two pods and thick hoses."""
    m.lathe([(0.3, -0.12), (0.4, 0.0), (0.38, 0.1), (0.28, 0.17), (0, 0.17)], OLIVE, sides=14)
    with m.at(z=0.15):
        m.lathe([(0.29, 0), (0.29, 0.06), (0.23, 0.08), (0, 0.08)], STEEL, sides=14)
        with m.at(z=0.07):
            m.ball(
                0.22,
                lambda f: "#ffc88a" if f.normal.z > 0.75 and f.normal.x < 0.2 else "#f08a2c" if f.normal.y > -0.3 else "#f5a044",
                sides=12,
            )
    for s in (-1, 1):
        with m.at(s * 0.37, -0.08, -0.04):
            m.lathe([(0.15, 0), (0.15, 0.05), (0.13, 0.05), (0.12, 0.17), (0.07, 0.25), (0, 0.27)], OLIVE_DARK, sides=9)
        arc = [(s * (0.3 + 0.13 * math.cos(a)), 0.14, 0.2 + 0.3 * math.sin(a)) for a in (math.pi * k / 6 for k in range(7))]
        m.tube(arc, 0.062, HOSE, sides=7)
        for x, y, z in arc[1:-1]:
            with m.at(x, y, z):
                m.ball(0.073, "#6e1a26", sides=6)
    with m.at(0, -0.355, 0.015, tilt=-14):
        m.box(0.3, 0.05, 0.1, "#2c2e34")
        for k in range(4):
            with m.at(-0.105 + k * 0.07, -0.03):
                m.box(0.014, 0.01, 0.1, "#70747c")


def build(m):
    for grow, up, color in ((1.08, 0.03, "#6fd0ee"), (1.04, 0.06, "#3f9cc4")):
        m.loft([[(x, y, WATERLINE + z) for x, y in outline(grow)] for z in (0, up)], color)
    rings = [(0.97, WATERLINE - 0.25, 1.8), (0.98, -0.85, 1.4), (1.0, -0.06, 1)]
    m.loft([[(x, y, z) for x, y in outline(grow, wave)] for grow, z, wave in rings], side)
    m.loft([[(x, y, z) for x, y in outline(grow)] for grow, z in ((1.0, -0.06), (0.985, 0.0))], SNOW)
    ridge(m)
    for x, y, turn, length in ((-1.7, -1.5, 12, 0.5), (-0.4, -1.62, -4, 0.9), (0.6, -1.68, 5, 0.5), (2.2, -0.75, -60, 0.4)):
        with m.at(x, y, WATERLINE + 0.07, turn=turn):
            m.box(length, 0.03, 0.01, "#c8eefa")
    with m.at(1.92, -1.42, WATERLINE):
        submarine(m)
