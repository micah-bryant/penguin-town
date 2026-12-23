"""Drifts in the sea beside the island: an oval floe with a jagged ridge, and a small submarine alongside.

It floats at the sea's height and reaches down below the water."""

import math

from lib import SEA_LEVEL, SNOW

OLIVE, OLIVE_DARK, STEEL, HOSE = "#a39d68", "#7c774c", "#b4b9c2", "#8a2430"
SIZE = 1.45
"""How large it stands on the island beside this model: its size in src/sim/catalog.ts."""
WATERLINE = SEA_LEVEL / SIZE
"""The top of the sea, in the units of this model."""
TOP = WATERLINE + 0.6
CENTER = (-0.7, 0.0)
HALF_W, HALF_D = 2.75, 2.35
SUBMARINE = (3.0, 1.8, 1.35)
"""Where it floats, and its size."""


def outline(grow=1.0, wave=1.0):
    """An oval with a wavy edge, and a deep notch at each side."""
    points = []
    for k in range(48):
        a = math.tau * k / 48
        notches = sum(math.exp(-(((a - math.radians(at)) / 0.1) ** 2)) for at in (22, 158, 188))
        r = grow + wave * (0.035 * math.sin(7 * a + 1) + 0.02 * math.sin(13 * a) + 0.035 * math.sin(4 * a + 2) - 0.13 * notches)
        points.append((CENTER[0] + HALF_W * r * math.cos(a), CENTER[1] + HALF_D * r * math.sin(a)))
    return points


def side(face):
    middle = face.calc_center_median()
    return ("#dfe5ec", "#cbd3dd", "#d6dde6", "#bdc6d2")[int(math.atan2(middle.y, middle.x) * 5 + 20) % 4]


RIDGE = 1.62
"""How many times larger the ridge stands than it is written below."""


def ridge(m):
    """A jagged crest at the back left of the origin, steep and gray in front, running out gently to the right."""
    crest = [(-1.43, 0), (-1.24, 0.42), (-1.03, 0.8), (-0.78, 0.66), (-0.5, 0.74), (-0.13, 0.36), (0.32, 0.16), (0.92, 0)]
    front = (0.28, 0.14, 0.08, 0.2, 0.16, 0.4, 0.63, 0.88)
    back = (0.48, 0.78, 0.93, 1.08, 1.18, 1.23, 1.28, 1.13)
    rows = [
        [(x, y, 0) for (x, _), y in zip(crest, front, strict=True)],
        [(x + 0.07 * (-1) ** k, f + (b - f) * 0.2, z * 0.6) for k, ((x, z), f, b) in enumerate(zip(crest, front, back, strict=True))],
        [(x + z * 0.12, f + (b - f) * 0.4, z) for (x, z), f, b in zip(crest, front, back, strict=True)],
        [(x + z * 0.12, f + (b - f) * 0.55, z * 0.92) for (x, z), f, b in zip(crest, front, back, strict=True)],
        [(x, y, 0) for (x, _), y in zip(crest, back, strict=True)],
    ]
    m.sheet(rows, lambda f: SNOW if f.normal.z > 0.62 else "#e8edf4" if f.normal.x > 0.1 else "#c3ccd9")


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
        arc = [(s * (0.3 + 0.13 * math.cos(a)), 0.0, 0.14 + 0.32 * math.sin(a)) for a in (math.pi * k / 6 for k in range(7))]
        m.tube(arc, 0.062, HOSE, sides=7)
        for x, y, z in arc[1:-1]:
            with m.at(x, y, z):
                m.ball(0.073, "#6e1a26", sides=6)
    with m.at(0, -0.4, 0.0, tilt=-8):
        m.box(0.3, 0.05, 0.1, "#2c2e34")
        for k in range(4):
            with m.at(-0.105 + k * 0.07, -0.03):
                m.box(0.014, 0.01, 0.1, "#70747c")


def build(m):
    for grow, up, color in ((1.07, 0.03, "#6fd0ee"), (1.035, 0.06, "#3f9cc4")):
        m.loft([[(x, y, WATERLINE + z) for x, y in outline(grow)] for z in (0, up)], color)
    rings = [(0.97, WATERLINE - 0.25, 1.8), (1.0, TOP - 0.06, 1)]
    m.loft([[(x, y, z) for x, y in outline(grow, wave)] for grow, z, wave in rings], side)
    m.loft([[(x, y, z) for x, y in outline(grow)] for grow, z in ((1.0, TOP - 0.06), (0.985, TOP))], SNOW)
    with m.at(CENTER[0], CENTER[1], TOP - 0.03, scale=RIDGE):  # a little sunk, so its flat ends stay hidden
        ridge(m)
    for start, end, grow in ((25, 29, 1.13), (30, 35, 1.16), (37, 40, 1.12)):  # ripples that follow its edge
        m.tube([(x, y, WATERLINE + 0.02) for x, y in outline(grow)[start:end]], 0.028, "#c8eefa", sides=3)
    x, y, size = SUBMARINE
    with m.at(x, y, WATERLINE, scale=size):
        submarine(m)
