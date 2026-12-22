"""Dark rock columns under snow, and falling water: what the cliff on the Dojo's rock is built from."""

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
