"""One big faceted rock with snow on top. The other rocky props are heaped up from the same rock()."""

import math
import random

from lib import SNOW, SNOW_SHADE

SLATE = "#59627a"
SLATE_LIGHT = "#7a859e"
SLATE_DARK = "#434a60"


def stone(face):
    """Slate, paler where it faces up and darker where it leans over or faces right."""
    if face.normal.z > 0.45:
        return SLATE_LIGHT
    return SLATE_DARK if face.normal.z < -0.05 or face.normal.x > 0.6 else SLATE


def rock(m, w, d, h, seed, snow=True, sides=None, color=stone):
    """An angular rock standing on the origin, about w by d by h, its top a slanted facet. `seed` picks its shape."""
    dice = random.Random(seed)
    sides = sides or m.q(9, 7)
    corners = [(math.tau * (k + dice.uniform(-0.25, 0.25)) / sides, dice.uniform(0.86, 1.0)) for k in range(sides)]
    slant, toward = dice.uniform(0.08, 0.2), dice.uniform(0, math.tau)

    def ring(share, z, rough=0.0, grow=0.0):
        points = []
        for a, r in corners:
            x, y = math.cos(a) * r * share, math.sin(a) * r * share
            lift = 1 + slant * math.cos(a - toward) + dice.uniform(-rough, rough)
            points.append((x * w / 2 + grow * math.cos(a), y * d / 2 + grow * math.sin(a), z * lift))
        return points

    top = ring(0.62, h * 0.88)
    m.loft([ring(0.97, 0), ring(1.0, h * 0.42, 0.2), top], color)
    if snow:
        thick = min(0.09, h * 0.16)
        edge = []
        for x, y, z in top:
            drop = thick * dice.uniform(0.1, 0.9)
            out = 1.07 + drop / h * 1.4  # just outside the rock, which widens downward
            edge.append((x * out, y * out, z - drop))
        brow = [(x * 0.96, y * 0.96, z + thick * 0.6) for x, y, z in top]
        middle = sum(z for _, _, z in top) / sides + thick * 1.3
        m.loft([edge, brow, [(0, 0, middle)]], lambda f: SNOW if f.normal.z > 0.35 else SNOW_SHADE, open_ends=(True, False), smooth=True)


def build(m):
    rock(m, 1.0, 0.84, 0.66, seed=11)
    with m.at(0.4, -0.3, turn=30):
        rock(m, 0.26, 0.22, 0.15, seed=5, snow=False, sides=5)
