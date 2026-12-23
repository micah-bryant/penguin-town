"""The giant snowman of the Village at Christmas, after the original's Christmas Party of 2008: more than six penguins
tall, in a gray top hat with a green band and a rolled brim, a red and green scarf that blows out to one side, blue
buttons, arms of bare branches, and a candy cane on each side. It stands on the island only at Christmas: AT_CHRISTMAS in
src/sim/layout.ts."""

import itertools
import math

from lib import SNOW

HAT, HAT_TOP, COAL = "#4b4c50", "#6a6b6f", "#46474b"
RED, GREEN, BAND = "#d42027", "#2aa84a", "#129064"
NAVY, NOSE, STICK, LEAF = "#2c2d96", "#f2690f", "#6d4541", "#129a7c"

BOTTOM = ((0.68, 0.08), (0.68, 0.5), (0.62, 0.82), (0.42, 1.06))
MIDDLE = ((0.38, 0.97), (0.49, 1.13), (0.52, 1.38), (0.46, 1.62), (0.3, 1.82))
HEAD = ((0.3, 1.95), (0.33, 2.16), (0.31, 2.34), (0.22, 2.48))
"""The three balls of snow, a little boxy, each as (radius, height): only what the next one, the scarf and the foot leave to see."""


def reach(z):
    """How far the snow comes forward at a height."""
    for ball in (HEAD, MIDDLE, BOTTOM):
        for (a, low), (b, high) in itertools.pairwise(ball):
            if low <= z <= high:
                return a + (b - a) * (z - low) / (high - low)
    raise ValueError(z)


def coal(m, x, z, r, color, squash=1.0, sides=6):
    """A lump pressed into the front of the snow, so far to the right."""
    around = reach(z)
    a = math.asin(x / around)
    with m.at(x, -around * math.cos(a), z, turn=math.degrees(a), tilt=90):
        lump = [(r, -0.01), (r * 0.8, r * 0.45), (0, r * 0.6)] if m.full or r > 0.04 else [(r, -0.01), (0, r * 0.7)]
        m.lathe(lump, color, sides=m.q(16, sides), squash=squash, open_ends=(True, False))


WINDS = 1.815
"""How high the scarf's fold is."""


def scarf(m):
    """Round the neck in bands of red and green, and down over the front to an end that the wind lifts."""

    def bands(face):
        x, y, z = face.calc_center_median()
        return RED if math.floor(math.atan2(y, x) / (math.pi / 4) + (0.1 if z < WINDS else 0.6)) % 2 else GREEN

    # Wound twice, with a fold where the upper round lies on the lower one.
    rounds = [(0.4, 1.67), (0.47, 1.74), (0.42, WINDS), (0.45, 1.87), (0.41, 1.95), (0.29, 1.98)]
    m.lathe(rounds, bands, sides=16, smooth=False, open_ends=(True, True))
    # Along its middle: where it is, how wide, and how far it leans over to the right.
    tail = (
        (0.3, -0.33, 1.98, 0.13, 0),
        (0.36, -0.43, 1.76, 0.22, 4),
        (0.37, -0.48, 1.53, 0.24, 0),
        (0.34, -0.53, 1.31, 0.25, -6),
        (0.34, -0.58, 1.09, 0.27, 8),
        (0.45, -0.63, 0.88, 0.27, 42),
        (0.65, -0.66, 0.83, 0.35, 80),
        (0.88, -0.66, 0.95, 0.42, 102),
    )
    strip(m, tail, GREEN)
    # Its other end, blown out behind that one.
    strip(m, ((0.42, -0.57, 1.0, 0.2, 48), (0.64, -0.59, 1.0, 0.26, 72), (0.8, -0.6, 1.14, 0.3, 58)), RED)


def strip(m, along, second):
    """A length of the scarf in bands of both colors, given where the middle of each edge between them is, how wide it is
    there, and how far it leans over to the right."""
    first = RED if second == GREEN else GREEN
    rings = []
    for x, y, z, wide, lean in along:
        a = math.radians(lean)
        dx, dz = math.cos(a) * wide / 2, math.sin(a) * wide / 2
        rings.append([(x + s * dx, y + t, z + s * dz) for s, t in ((-1, 0.025), (1, 0.025), (1, -0.025), (-1, -0.025))])
    for k, pair in enumerate(itertools.pairwise(rings)):
        m.loft(pair, second if k % 2 else first, open_ends=(k < len(rings) - 2, True))


def top_hat(m):
    """Its brim rolled up at the sides, the crown wider at the top, and a green band."""
    sides = m.q(40, 14)

    def ring(r, z, roll):
        return [
            (r * math.cos(a), r * 0.92 * math.sin(a), z + roll * abs(math.cos(a)) ** 3)
            for a in (2 * math.pi * k / sides for k in range(sides))
        ]

    m.loft([ring(0.27, -0.02, 0), ring(0.44, -0.04, 0.13), ring(0.45, 0.01, 0.15), ring(0.27, 0.05, 0)], HAT, smooth=True)
    m.lathe([(0.268, 0.02), (0.285, 0.14)], BAND, sides=sides, open_ends=(True, True))
    m.lathe(
        [(0.275, 0.13), (0.305, 0.33), (0.27, 0.43), (0, 0.47)],
        lambda f: HAT_TOP if f.normal.z > 0.6 else HAT,
        sides=sides,
        open_ends=(True, False),
    )


def cane(m, side):
    """A candy cane stuck in the snow, its hook to one side."""
    tall, hook, r = 0.86, 0.13, 0.048
    straight, bent, sides = m.q(12, 5), m.q(10, 4), m.q(10, 4)
    along = [(0, tall * k / straight, 0) for k in range(straight + 1)]
    along += [(hook - hook * math.cos(a), tall + hook * math.sin(a), a) for a in (1.15 * math.pi * k / bent for k in range(1, bent + 1))]
    rings = []
    for x, z, a in along:
        around = [2 * math.pi * (k + 0.5) / sides for k in range(sides)]
        round_it = [(r * math.cos(b), r * math.sin(b)) for b in around]
        rings.append([(side * (x + out * math.cos(a)), side * y, z - out * math.sin(a)) for out, y in round_it])
    last = len(rings) - 2
    for k, pair in enumerate(itertools.pairwise(rings)):
        m.loft(pair, "#ffffff" if k % 2 else "#e01b22", smooth=True, open_ends=(True, k < last))


def branch(m, points, r):
    m.tube(points, r, STICK, sides=m.q(10, 4), open_ends=(True, False))


def build(m):
    sides = m.q(40, 18)
    for ball in (BOTTOM, MIDDLE, HEAD):
        m.lathe(ball, SNOW, sides=sides, open_ends=(True, True))
    # The snow it was rolled from, heaped round its foot.
    rings = []
    for r, z in ((0.79, 0), (0.75, 0.08), (0.62, 0.19)):
        angles = [2 * math.pi * k / sides for k in range(sides)]
        rings.append([(r * math.cos(a), r * math.sin(a), z * (1 + 0.5 * math.sin(3 * a + 0.4))) for a in angles])
    m.loft(rings, SNOW, smooth=True, open_ends=(True, True))

    # Its face looks a little to its left, as in the original.
    with m.at(turn=14):
        for x in (-0.12, 0.12):
            coal(m, x, 2.24, 0.052, COAL, squash=1.2, sides=8)
        for x, z in ((-0.19, 2.04), (-0.09, 1.995), (0.02, 1.985), (0.12, 2.0), (0.21, 2.05)):
            coal(m, x, z, 0.032, COAL)
        with m.at(0, -0.3, 2.14, turn=35, tilt=88):
            m.lathe([(0.06, 0), (0.055, 0.08), (0.03, 0.2), (0, 0.27)], NOSE, sides=m.q(16, 6), open_ends=(True, False))
    for z, r in ((1.6, 0.045), (1.41, 0.045), (1.22, 0.045), (0.88, 0.08), (0.6, 0.08), (0.32, 0.085)):
        coal(m, 0, z, r, NAVY, sides=6 if r < 0.05 else 8)
    scarf(m)
    with m.at(-0.02, 0.01, 2.42, lean=-9, tilt=5):
        top_hat(m)

    for side, x, y in ((-1, -0.66, -0.54), (1, 0.74, -0.34)):
        with m.at(x, y, 0.02, lean=side * 7):
            cane(m, side)

    # The arm on its right is bent, with a leaf left on it and its fingers out; the other is held up high.
    branch(m, [(-0.4, -0.05, 1.68), (-0.84, -0.12, 1.4), (-0.38, -0.2, 1.36)], 0.032)
    branch(m, [(-0.38, -0.2, 1.3), (-0.72, -0.24, 1.17), (-0.86, -0.26, 1.24)], 0.026)
    branch(m, [(-0.62, -0.23, 1.21), (-0.64, -0.25, 1.06)], 0.02)
    branch(m, [(-0.62, -0.09, 1.54), (-0.66, -0.12, 1.68)], 0.014)
    with m.at(-0.72, -0.14, 1.72, lean=-15):
        m.ball(0.11, LEAF, scale=(1.1, 0.35, 0.6), sides=m.q(16, 5))
    branch(m, [(0.4, 0, 1.68), (0.76, -0.03, 2.1), (0.92, -0.04, 2.3), (1.1, -0.05, 2.44)], 0.034)
    branch(m, [(0.84, -0.03, 2.2), (0.9, 0, 2.42), (0.95, 0, 2.58)], 0.026)
