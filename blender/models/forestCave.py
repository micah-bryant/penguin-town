"""The forest's cave, after the original's: a heap of dark rocks under snow with a way in on the right. On the left a
spring falls down three broad steps to a pool, and a young pine grows on top."""

import itertools
import math

from lib import SNOW_SHADE
from models.boulder import rock

from models import pineTree

STONE = "#55565f"
STONE_LIGHT = "#777a86"
STONE_DARK = "#3f4048"
BAND = "#5f606a"
DARK = "#211a22"
FLOOR = "#4a4a52"
WATER = "#56bfc9"
WATER_LIGHT = "#a4e4e2"
WATER_DEEP = "#3795a8"
FOAM = "#f0fbff"
ICE = "#cfeaf8"

MOUTH = (0.62, -0.5)
"""Where the middle of the cleft is, on the ground."""

ROCKS = (
    # x, y, turn, width, depth, height, seed, snow: the back, the shoulders, and the rocks in front.
    (0.7, 0.5, -10, 2.1, 1.25, 1.62, 4, True),
    (1.78, 0.1, 25, 0.95, 1.3, 1.02, 12, True),
    (-0.72, 0.72, 12, 1.5, 0.85, 1.25, 9, True),
    (1.95, -0.62, -60, 0.5, 0.5, 0.32, 3, True),
    (-1.95, 0.5, -30, 0.6, 0.8, 0.66, 19, True),
)

STEPS = (
    # x, y, width, depth, height of each broad step, the highest first; the water crosses them from back to front.
    (-1.08, 0.32, 1.35, 0.7, 0.9),
    (-1.22, -0.05, 1.6, 0.8, 0.58),
    (-1.08, -0.38, 1.75, 0.8, 0.28),
)


def banded(face):
    """Dark stone in level bands, paler where it faces up."""
    if face.normal.z > 0.45:
        return STONE_LIGHT
    if face.normal.x > 0.6 or face.normal.z < -0.05:
        return STONE_DARK
    return BAND if face.calc_center_median().z % 0.5 > 0.27 else STONE


def pillar(m, w, h, lean):
    """A six-sided pillar in three courses, leaning to one side as it rises."""
    rings = []
    for share, z in ((1.0, 0), (1.05, 0.36), (0.92, 0.38), (0.98, 0.7), (0.84, 0.72), (0.8, 1.0)):
        angles = [math.tau * (k + 0.5) / 6 for k in range(6)]
        rings.append([(w / 2 * share * math.cos(a) + lean * z, w / 2 * share * math.sin(a), h * z) for a in angles])
    m.loft(rings, banded)


def hollow(m):
    """The cleft: dark inside, a pillar at each side, and the slab across them with icicles along its edge."""
    with m.at(*MOUTH):
        m.slab([(-0.46, 0), (0.46, 0), (0.42, 0.6), (0.2, 1.12), (-0.24, 1.12), (-0.44, 0.6)], 0.3, DARK)
        floor = [(-0.46, 0.02), (-0.3, -0.4), (0.32, -0.36), (0.46, 0.02)]
        m.loft([[(x, y, z) for x, y in floor] for z in (0, 0.01)], FLOOR, open_ends=(True, False))
        with m.at(-0.6, -0.02):
            pillar(m, 0.52, 1.06, 0.14)
        with m.at(0.6, -0.02, turn=20):
            pillar(m, 0.5, 1.12, -0.12)
        with m.at(0, 0.02, 1.02, turn=6, lean=5):
            rock(m, 1.75, 0.9, 0.34, seed=23, color=banded)
        for k, (x, length) in enumerate(((-0.4, 0.14), (-0.26, 0.26), (-0.11, 0.12), (0.06, 0.2), (0.22, 0.32), (0.36, 0.13))):
            with m.at(x, -0.3 - 0.02 * (k % 2), 1.08 - x * 0.09):
                m.lathe([(0, -length), (0.034, 0)], ICE, sides=m.q(8, 4), open_ends=(False, True))


def step(m, w, d, h):
    """A broad, level step with a chamfered outline."""
    outline = ((-0.36, -0.5), (0.34, -0.5), (0.5, -0.2), (0.46, 0.5), (-0.46, 0.5), (-0.5, -0.16))
    m.loft([[(x * w * share, y * d * share, z) for x, y in outline] for share, z in ((1.03, 0), (1.05, h * 0.6), (1, h))], banded)


def stream(m):
    """The spring, its winding way down the steps, and the pool at their foot."""
    for x, y, w, d, h in STEPS:
        with m.at(x, y):
            step(m, w, d, h)
    # (x, y, z, half its width) of the water, from back to front: it winds from one side of the steps to the other.
    course = (
        (-0.82, 0.42, 0.92, 0.12),
        (-0.95, -0.055, 0.92, 0.17),
        (-1, -0.1, 0.6, 0.2),
        (-1.38, -0.48, 0.6, 0.23),
        (-1.4, -0.52, 0.3, 0.26),
        (-1.12, -0.81, 0.3, 0.3),
        (-1.08, -0.85, 0.01, 0.36),
    )
    streaks = ((-1, WATER_DEEP), (-0.75, WATER), (-0.3, WATER_LIGHT), (-0.12, WATER), (0.4, FOAM), (0.55, WATER), (1, None))
    for (a, color), (b, _) in itertools.pairwise(streaks):
        m.sheet([[(x + half * s, y, z) for s in (a, b)] for x, y, z, half in reversed(course)], color, smooth=True)
    for x, y, z, size in (
        (-0.9, -0.13, 0.6, 0.07),
        (-1.08, -0.14, 0.6, 0.08),
        (-1.3, -0.55, 0.3, 0.08),
        (-1.5, -0.55, 0.3, 0.07),
        (-0.9, -0.87, 0, 0.1),
        (-1.12, -0.89, 0, 0.12),
        (-1.32, -0.87, 0, 0.09),
    ):
        with m.at(x, y, z):
            m.lathe([(size, 0), (size * 0.8, size * 0.5), (0, size * 0.75)], FOAM, sides=m.q(16, 6), open_ends=(True, False))
    # The pool lies flat on the ground, a long bean shape with a rim of snow.
    n = m.q(36, 14)

    def edge(grow, z):
        angles = [math.tau * k / n for k in range(n)]
        return [(-1.12 + (0.86 + grow) * math.cos(a), -0.94 + (0.27 + grow) * math.sin(a) + 0.06 * math.cos(2 * a), z) for a in angles]

    for grow, z, color in ((0.05, 0.007, SNOW_SHADE), (0, 0.011, WATER_DEEP), (-0.07, 0.015, WATER)):
        m.loft([edge(grow, z - 0.005), edge(grow, z)], color, open_ends=(True, False))
    for k, (x, y, size) in enumerate(((-0.2, -0.86, 0.24), (-0.42, -1.12, 0.17), (-1.95, -0.78, 0.26))):
        with m.at(x, y, turn=k * 50):
            rock(m, size * 1.2, size, size * 0.65, seed=40 + k, snow=k != 1, sides=m.q(7, 5), color=banded)


def build(m):
    for x, y, turn, w, d, h, seed, snow in ROCKS:
        with m.at(x, y, turn=turn):
            rock(m, w, d, h, seed, snow=snow, color=banded)
    hollow(m)
    stream(m)
    # Snow lying on the highest step, either side of the spring, and the young pine behind.
    for x, y, w, d in ((-1.42, 0.3, 0.5, 0.42), (-0.55, 0.3, 0.24, 0.4)):
        with m.at(x, y, 0.9):
            m.snow(w, d, 0.07, drip=0.0, seed=x, corner=0.5, detail=0.6)
    with m.at(-0.8, 0.68, 1.1, scale=0.62):
        pineTree.build(m)
