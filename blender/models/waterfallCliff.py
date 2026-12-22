"""A cliff of dark rock columns under snow, with a waterfall that drops to a ledge and then into an icy pool. It
stands behind and beside the dojo: 4 wide, 2.5 deep and 3 tall, finished in front and on its sides."""

import math

from lib import SNOW, SNOW_SHADE
from mathutils import Vector, noise

ROCK = "#5c5f6b"
ROCK_LIGHT = "#7b7f8c"
ROCK_DARK = "#474a55"
WATER = "#6cc0dd"
WATER_LIGHT = "#a5dff0"
FOAM = "#f2fbff"
ICE = "#c9ecf7"
FALL_X = -0.35
# Each column: x, y, half its width, half its depth, height.
COLUMNS = (
    (-0.35, 0.7, 0.62, 0.5, 2.72),
    (-1.12, 0.7, 0.5, 0.54, 2.9),
    (0.45, 0.72, 0.52, 0.52, 2.86),
    (1.15, 0.72, 0.5, 0.52, 2.3),
    (-1.62, 0.56, 0.37, 0.6, 2.12),
    (1.66, 0.62, 0.33, 0.55, 1.6),
    (-0.35, 0.2, 0.46, 0.34, 1.32),
    (-1.0, 0.12, 0.36, 0.4, 1.9),
    (0.3, 0.16, 0.36, 0.38, 2.0),
    (0.86, 0.08, 0.38, 0.42, 1.36),
    (-1.55, -0.12, 0.42, 0.44, 1.18),
    (1.42, -0.02, 0.42, 0.42, 0.88),
    (-1.42, -0.66, 0.4, 0.36, 0.56),
    (1.0, -0.5, 0.36, 0.32, 0.5),
)


def wobble(x, y, seed):
    return noise.noise(Vector((x * 1.9 + seed * 3.1, y * 1.9 - seed, seed * 0.7 + 0.3)))


def column(m, x, y, w, d, h, seed):
    """One column of rock, some with a ledge part way up, with snow on its top."""
    n = m.q(22, 7)
    shape = []
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        # Between a circle and a box, so that the columns stand close.
        reach = 1 / max(abs(math.cos(a)), abs(math.sin(a))) ** 0.72
        reach *= 1 + 0.16 * wobble(math.cos(a), math.sin(a), seed)
        shape.append((w * reach * math.cos(a), d * reach * math.sin(a)))

    def ring(grow, z, rough=0.0):
        return [(x + px * grow, y + py * grow, z + rough * wobble(px * 5, py * 5, seed + 4)) for px, py in shape]

    step = h * (0.5 + 0.14 * math.sin(seed * 2.3))
    rings = [ring(1, 0), ring(0.97, step, 0.25), ring(0.89, step + 0.05, 0.25), ring(0.86, h - 0.02)]
    if h < 1 or (seed % 2 and not m.full):  # a plain column
        rings = [rings[0], rings[-1]]

    def rock(f):
        c = f.calc_center_median()
        tone = f.normal.x * 0.45 - f.normal.y * 0.25 + 0.5 * wobble(c.x, c.y, seed + c.z)
        return ROCK_LIGHT if f.normal.z > 0.4 or tone < -0.22 else ROCK_DARK if tone > 0.3 else ROCK

    m.loft(rings, rock, open_ends=(True, True))

    def edge(k):
        return -0.09 - 0.09 * math.sin(k * 2.4 + seed)

    low = [(px, py, pz + edge(k)) for k, (px, py, pz) in enumerate(ring(0.93, h))]
    m.loft(
        [low, ring(0.92, h + 0.05), ring(0.6, h + 0.11), [(x, y, h + 0.13)]],
        lambda f: SNOW if f.normal.z > 0.3 else SNOW_SHADE,
        smooth=True,
        open_ends=(True, False),
    )


def fall(m, path, wide, seed):
    """Falling water: a sheet down the (y, z) path from its top, bulging in the middle and in streaks of light and foam."""
    cols = m.q(16, 6)
    rows = []
    for i, (y, z) in enumerate(path):
        spread = wide * (1 + 0.1 * i / len(path))
        row = []
        for k in range(cols + 1):
            t = 2 * k / cols - 1
            row.append((FALL_X + t * spread / 2, y - 0.07 * (1 - t * t) - (0.025 if k % 2 else 0), z))
        rows.append(row)

    def streak(f):
        k = round((f.calc_center_median().x - FALL_X) / wide * cols * 0.94 + cols / 2 - 0.5)
        return (FOAM, WATER_LIGHT, WATER, WATER_LIGHT, FOAM, WATER)[(k + seed) % 6]

    m.sheet(rows[::-1], streak)


def build(m):
    for seed, (x, y, w, d, h) in enumerate(COLUMNS):
        column(m, x, y, w, d, h, seed)
    fall(m, [(0.62, 2.87), (0.28, 2.86), (0.2, 2.76), (0.17, 2.3), (0.15, 1.8), (0.13, 1.42)], 0.56, 0)
    fall(m, [(0.2, 1.47), (-0.06, 1.46), (-0.14, 1.36), (-0.17, 0.8), (-0.2, 0.02)], 0.68, 1)
    pool(m)
    for k in range(4):  # icicles under the snow beside the fall
        side = -1 if k % 2 else 1
        length = 0.2 + 0.11 * math.sin(k * 2.7 + 5)
        with m.at(FALL_X + side * (0.53 + 0.15 * (k // 2)), -0.29, (1.8 if side < 0 else 1.9) - length):
            m.lathe([(0, 0), (0.035, length)], ICE, sides=m.q(12, 4))


def pool(m):
    """The pool in front, with a rim of ice, foam where the water lands, and stones round it."""
    n = m.q(48, 15)

    def ring(grow, z):
        points = []
        for k in range(n):
            a = math.tau * k / n
            r = grow * (1 + 0.07 * math.sin(3 * a + 1) + 0.04 * math.sin(5 * a))
            points.append((-0.25 + 0.86 * r * math.cos(a), -0.68 + 0.5 * r * math.sin(a), z))
        return points

    m.loft([ring(1.02, 0), ring(0.98, 0.05), ring(0.8, 0.05), ring(0.78, 0.03)], ICE, open_ends=(True, True))
    m.loft([ring(0.8, 0.026), ring(0.8, 0.032), ring(0.45, 0.032)], WATER, open_ends=(True, False))
    for x, y, r in ((-0.62, -0.3, 0.11), (-0.42, -0.36, 0.14), (-0.2, -0.35, 0.13), (-0.04, -0.28, 0.09)):
        with m.at(x, y, r * 0.7):
            m.ball(r, lambda f: FOAM if f.normal.z > 0.3 else WATER_LIGHT, scale=(1.1, 0.8, 0.7), sides=m.q(20, 5))
    for k, (x, y, r) in enumerate(((0.62, -0.86, 0.17), (-1.02, -1.0, 0.15), (0.3, -1.14, 0.1), (-0.72, -1.15, 0.09))):
        with m.at(x, y, r * 0.75, turn=k * 50):
            m.ball(
                r,
                lambda f: SNOW if f.normal.z > 0.55 else ROCK if f.normal.x < 0.3 else ROCK_DARK,
                scale=(1.15, 0.9, 0.75),
                sides=m.q(20, 5),
            )
