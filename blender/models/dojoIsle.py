"""The rock in the sea that the Dojo stands on, after the original's courtyard of 2008: dark cliffs under snow, a pale
stone courtyard with a walled garden and its pond on the left, the red gate in the snow on the right and a waterfall
behind. Wide steps go down between two sleeping stone pets to a walkway over the water, whose far end lies on the
island's snow. The Dojo itself is a model of its own, put on top at DOJO."""

import math

from lib import SEA_LEVEL, SNOW, SNOW_SHADE
from mathutils import Vector, noise
from models.boulder import rock
from models.bush import clump
from models.waterfallCliff import FALL_X, FOAM, ICE, WATER, WATER_LIGHT, column, fall

from models import pineTree, stonePet, torii

ROCK, ROCK_LIGHT, ROCK_DARK = "#5c5f6b", "#747886", "#454853"
PAVING, PAVING_LIGHT, PAVING_DARK, JOINT = "#cdd1e2", "#dadeec", "#bfc4d8", "#a5aac0"
STONE, STONE_LIGHT, STONE_DARK = "#a3a6b1", "#bcbfca", "#80838f"
POND, POND_LIGHT = "#8fb4dc", "#a9c9e8"
RED, RED_DARK = "#b5302c", "#7f2320"
PLASTER, TILE, TILE_LIGHT = "#d9cbb8", "#414a5e", "#56617a"

SIZE = 1.5
"""How large it stands on the island beside this model: its size in src/sim/catalog.ts."""
SEA = SEA_LEVEL / SIZE
"""The top of the sea, in the units of this model."""
BOTTOM = SEA - 0.25
TOP = 1.0
"""The snow on top of the rock."""
COURT = TOP + 0.03
"""The courtyard's stone, which the Dojo stands on."""
DOJO = (0.0, 3.35)
"""The middle of the Dojo, which takes 3 by 3."""
STEPS = (-1.3, -2.4, 8)
"""Where the steps begin at the top and end at the bottom, and how many they are."""
FOOT = 0.25
"""The walkway at the foot of the steps."""
WALK = 0.72
"""Half the width of the walkway between its edges."""
FRONT = -5.98
SHORE = -5.0
"""From here to FRONT the walkway is level, on the island's beach and snow."""

# The rock's edge at the top, counter-clockwise from the garden's front. At the left it steps back, so that the
# stream from the waterfall's pool falls straight down into the sea, and in front there is a notch for the steps.
EDGE = (
    (-3.15, -1.5), (-2.45, -1.85), (-1.95, -2.32), (-0.95, -2.28), (-0.9, -1.24), (0.9, -1.24),
    (0.95, -2.28), (1.95, -2.34), (2.7, -1.9), (3.45, -1.5),
    (3.78, -0.6), (3.62, 0.5), (3.8, 1.6), (3.66, 2.9), (3.76, 4.0), (3.4, 5.05), (2.4, 5.5), (1.2, 5.4), (0.0, 5.65),
    (-1.2, 5.5), (-2.4, 5.7), (-3.35, 5.45), (-3.8, 4.6), (-3.72, 3.4), (-3.82, 2.4), (-3.74, 1.95), (-3.2, 1.9),
    (-3.1, 1.0), (-3.25, 0.1), (-3.1, -0.8),
)  # fmt: skip
PETS = ((-1.35, -1.72, 8), (1.35, -1.72, -8))
"""The stone pets beside the steps, and how each is turned."""
GATE = (2.72, 0.75, -14)
PINES = ((2.2, -0.95, 0.85), (3.1, -0.6, 1.05))
"""The pine trees, and the scale of each."""
WALL = (-2.36, 1.62, TOP - 0.03)
RAILING = (-2.47, -1.36, TOP - 0.03)
LITTLE_TREES = ((-2.88, 1.24, 1, 1.0), (-1.86, 1.3, -1, 0.9))
"""The garden's trees, which way each leans, and its scale."""
SPILL = (-3.47, 1.92)
"""Where the pool's water goes over the edge."""


def deck(y):
    """How high the walkway is: level on the shore, then rising a little to the steps."""
    return 0.03 + (FOOT - 0.03) * min(1, max(0, (y - SHORE) / (STEPS[1] - SHORE)))


def mound(x, y):
    """How high the snow lies on the right of the courtyard, above TOP."""
    away = math.hypot((x - 2.72) / 1.08, (y - 1.5) / 2.95)
    return 0.4 * max(0, 1 - away**2)


def cliffs(m):
    """The rock itself, in rough columns, with snow over its edge and on its ledges."""
    n = m.q(6, 2)
    points = []
    for i, (x, y) in enumerate(EDGE):
        x2, y2 = EDGE[(i + 1) % len(EDGE)]
        points += [(x + (x2 - x) * k / n, y + (y2 - y) * k / n) for k in range(n)]
    count = len(points)

    def ring(out, z, rough=0.0, jag=0.0):
        """The edge moved outward, `jag` in and out by turns, and up and down by `rough`. The steps' notch stays put."""
        result = []
        for i, (x, y) in enumerate(points):
            (ax, ay), (bx, by) = points[i - 1], points[(i + 1) % count]
            nx, ny = by - ay, ax - bx
            length = math.hypot(nx, ny)
            still = 0 if abs(x) < 1.0 and y < 0 else 1
            wave = noise.noise(Vector((x * 1.3, y * 1.3, 4.5)))
            move = still * (out * (1 + 0.9 * wave) + jag * (1.3 if i % 2 else -0.7))
            lift = rough * noise.noise(Vector((x * 1.7, y * 1.7, 0.3)))
            result.append((x + nx / length * move, y + ny / length * move, z + lift))
        return result

    def shade(face):
        c = face.calc_center_median()
        if face.normal.z > 0.5:
            return SNOW if noise.noise(Vector((c.x * 1.9, c.y * 1.9, 7.7))) > 0.08 else ROCK_LIGHT
        tone = face.normal.x * 0.45 - face.normal.y * 0.2 + 0.9 * noise.noise(Vector((c.x * 2.3, c.y * 2.3, c.z)))
        return ROCK_LIGHT if tone < -0.15 else ROCK_DARK if tone > 0.3 else ROCK

    rings = [ring(0.13, BOTTOM, jag=0.05), ring(0.1, 0.36, 1.1, 0.05), ring(0.01, 0.41, 1.1, 0.05), ring(-0.09, TOP - 0.1, jag=0.05)]
    m.loft(rings, shade, open_ends=(True, True))
    low = [(x, y, z - 0.17 - 0.05 * math.sin(i * 2.4)) for i, (x, y, z) in enumerate(ring(0.05, TOP))]
    m.loft(
        [low, ring(-0.02, TOP)],
        lambda f: SNOW if f.normal.z > 0.3 else SNOW_SHADE,
        open_ends=(True, False),
    )
    # Foam where the sea washes against it, and rocks that have come down.
    m.loft([ring(0.27, SEA + 0.003, jag=0.04), ring(0.0, SEA + 0.02)], "#d6f1fa", open_ends=(True, True))
    for x, y, w, d, h, seed in ((-2.75, -1.88, 0.75, 0.55, 0.95, 4), (2.95, -1.98, 0.95, 0.6, 0.8, 9)):
        with m.at(x, y, BOTTOM):
            rock(m, w, d, h, seed, color=dark_stone)


def dark_stone(face):
    return ROCK_LIGHT if face.normal.z > 0.4 else ROCK_DARK if face.normal.x > 0.4 else ROCK


def waterfall(m):
    """The cliff behind the garden, and its water: into a pool, and on over the rock's edge into the sea."""
    with m.at(z=TOP - 0.15):
        for seed, (x, y, w, d, h) in enumerate((
            (-3.2, 4.42, 0.5, 0.44, 2.6), (-3.63, 3.95, 0.16, 0.46, 1.95), (-2.5, 4.2, 0.46, 0.6, 2.95), (-2.95, 4.78, 0.44, 0.42, 3.05),
            (-2.3, 5.0, 0.62, 0.5, 2.5), (-1.5, 5.24, 0.52, 0.3, 1.75),
            (-2.3, 3.36, 0.5, 0.36, 1.1),
        )):  # fmt: skip
            column(m, x, y, w, d, h, 2 * seed)  # an even one, for a ledge
        with m.at(-3.2 - FALL_X):
            fall(m, [(4.4, 2.76), (3.98, 2.75), (3.88, 2.6), (3.84, 1.7), (3.76, 0.9), (3.7, 0.16)], 0.52, 0)
    n = m.q(40, 14)
    rim, water = (
        [(-3.32 + 0.4 * r * math.cos(a), 2.82 + 0.82 * r * math.sin(a)) for a in (math.tau * k / n for k in range(n))] for r in (1.0, 0.84)
    )
    m.loft([[(x, y, TOP) for x, y in rim], [(x, y, TOP + 0.04) for x, y in water]], ICE, open_ends=(True, True))
    m.loft([[(x, y, TOP) for x, y in water], [(x, y, TOP + 0.03) for x, y in water]], WATER, open_ends=(True, False))
    for x, y, r in ((-3.38, 3.52, 0.12), (-3.14, 3.5, 0.14), (-3.0, 3.55, 0.09)):
        with m.at(x, y, TOP + r * 0.6):
            m.ball(r, lambda f: FOAM if f.normal.z > 0.3 else WATER_LIGHT, scale=(1.1, 0.8, 0.7), sides=m.q(20, 5))
    x, y = SPILL
    with m.at(x - FALL_X):
        fall(m, [(y + 0.35, TOP + 0.05), (y + 0.02, TOP + 0.05), (y - 0.09, TOP - 0.05), (y - 0.12, 0.3), (y - 0.15, SEA - 0.02)], 0.44, 1)
    for side, r in ((-0.17, 0.11), (0.02, 0.14), (0.2, 0.1)):
        with m.at(x + side, y - 0.2, SEA + 0.03):
            m.ball(r, FOAM, scale=(1.2, 1, 0.6), sides=m.q(20, 5))


def paving(m):
    """The courtyard, in big pale slabs with a dark joint between."""
    left, right, front, back = -1.55, 1.55, STEPS[0], DOJO[1] - 1.4
    with m.at((left + right) / 2, (front + back) / 2 + 0.03, TOP - 0.1):
        m.box(right - left, back - front - 0.06, COURT - 0.004 - TOP + 0.1, JOINT)
    across, deep = 5, 5
    wide, long = (right - left) / across, (back - front) / deep
    for i in range(across):
        for j in range(deep):
            x, y = left + wide * i, front + long * j
            gap = 0.014
            tone = (PAVING, PAVING_LIGHT, PAVING, PAVING_DARK, PAVING_LIGHT)[(i * 3 + j * 2 + i * j) % 5]
            corners = [[(x + gap, yy, COURT), (x + wide - gap, yy, COURT)] for yy in (y + gap, y + long - gap)]
            m.sheet(corners, tone)
    # The low stone edge toward the garden, open at the front.
    for k in range(4):
        with m.at(left - 0.07, -0.3 + 0.52 * k, TOP - 0.02, turn=90):
            m.box(0.49, 0.13, 0.13 + 0.02 * (k % 2), (STONE, STONE_LIGHT)[k % 2])


def steps(m):
    top, foot, count = STEPS
    run, rise = (top - foot) / count, (COURT - FOOT) / count
    outline = [(foot, BOTTOM), (top + 0.05, BOTTOM), (top + 0.05, COURT - 0.004)]
    for k in range(count):  # from the top down
        outline += [(top - run * k, COURT - rise * k - 0.004 * (k == 0)), (top - run * k, COURT - rise * (k + 1))]
    with m.at(0.92, turn=90):
        m.slab(
            outline, 1.84, lambda f: PAVING_LIGHT if f.normal.z > 0.5 else PAVING_DARK if abs(f.normal.y) < 0.5 else STONE, back_face=True
        )
    for x, y, turn in PETS:
        with m.at(x, y, COURT - 0.22, turn=turn):
            stonePet.build(m)


def lantern(m):
    """A stone lantern, lit, under a cap of snow."""
    m.box(0.2, 0.2, 0.06, STONE_DARK)
    m.box(0.09, 0.09, 0.24, STONE)
    with m.at(z=0.24):
        m.box(0.14, 0.14, 0.13, "#ffe39a", material="glow")
    with m.at(z=0.37):
        m.lathe([(0.21, 0), (0.19, 0.035), (0.05, 0.12)], STONE_DARK, sides=4, smooth=False)
        with m.at(z=0.035):
            m.lathe([(0.17, 0.005), (0.12, 0.075), (0, 0.13)], SNOW, sides=m.q(20, 5))


def walkway(m):
    """Worn slabs on stone piers from the steps to the island's snow, with a low broken edge, drifts and lanterns."""
    foot = STEPS[1]
    count = 9
    long = (foot - FRONT) / count
    for k in range(count):
        y = FRONT + long * (k + 0.5)
        with m.at(0, y, deck(y) - 0.16):
            m.box(2 * WALK + 0.26, long - 0.02, 0.16, (PAVING_DARK, STONE_LIGHT, PAVING)[k * 2 % 3], bevel=0.012)
    for y in (-2.75, -3.6, -4.45):
        with m.at(0, y, BOTTOM):
            m.box(
                1.5,
                0.34,
                deck(y) - 0.15 - BOTTOM,
                lambda f: STONE_LIGHT if f.normal.z > 0.5 else STONE_DARK if f.normal.y > -0.5 else STONE,
                top=(0.86, 0.8),
            )
    for side in (-1, 1):
        for k, (y, size) in enumerate(((-2.75, 0.6), (-3.42, 0.62), (-4.12, 0.6), (-4.8, 0.62), (-5.44, 0.5))):
            if (side, k) == (1, 2):
                continue  # one stone is gone, where penguins look out over the water
            with m.at(side * (WALK + 0.06), y, deck(y) - 0.03, turn=90 + side * 1.5 * (k % 3 - 1)):
                m.box(size, 0.13, 0.13 + 0.025 * ((k + side) % 2), (STONE, STONE_LIGHT)[k % 2], bevel=0.015, top=(0.96, 0.8))
        for y in (-3.08, -5.12):
            with m.at(side * (WALK + 0.06), y, deck(y) - 0.02):
                lantern(m)
    for x, y, wide, seed in (
        (-WALK - 0.02, -4.45, 0.36, 1),
        (WALK, -2.62, 0.34, 2),
        (WALK + 0.02, -5.62, 0.34, 3),
        (-WALK - 0.04, -5.75, 0.3, 4),
    ):
        with m.at(x, y, deck(y) - 0.01, turn=90):
            m.snow(wide, 0.2, 0.17, drip=0.02, seed=seed, corner=0.5, detail=0.5)


def little_tree(m, lean):
    """A small tree of the garden: a bent trunk under flat clouds of green."""
    m.tube([(0, 0, 0), (0.05 * lean, 0, 0.16), (-0.04 * lean, 0, 0.3), (0.06 * lean, 0, 0.46)], 0.028, "#8a6038", sides=m.q(10, 4))
    for x, y, z, r in ((0.17, 0.02, 0.3, 0.16), (-0.17, -0.02, 0.36, 0.18), (0.05, 0, 0.47, 0.21)):
        with m.at(x * lean, y, z):
            m.lathe(
                m.q([(r * 0.7, 0), (r, 0.05), (r * 0.55, 0.12), (0, 0.14)], [(r * 0.8, 0), (r, 0.05), (0, 0.15)]),
                lambda f: "#74ad6b" if f.normal.z > 0.55 else "#417a50",
                sides=m.q(18, 6),
                squash=0.8,
            )


def garden(m):
    """The pond with its stepping stones, between a tiled wall at the back and a red railing at the front."""
    n = m.q(40, 14)
    around = [math.tau * k / n for k in range(n)]
    shape = [(1 + 0.08 * math.sin(3 * a), math.cos(a), math.sin(a)) for a in around]

    def ring(rx, ry, z):
        return [(-2.36 + rx * r * c, 0.36 + ry * r * s, z) for r, c, s in shape]

    def edge(f):
        c = f.calc_center_median()
        return (STONE, STONE_LIGHT, STONE_DARK)[int(c.x * 40 + c.y * 31) % 3]

    m.loft(
        [ring(0.62, 0.86, TOP - 0.02), ring(0.6, 0.84, TOP + 0.07), ring(0.51, 0.75, TOP + 0.06), ring(0.5, 0.74, TOP)],
        edge,
        open_ends=(True, True),
    )
    m.loft(
        [ring(0.52, 0.76, TOP + 0.01), ring(0.52, 0.76, TOP + 0.025), ring(0.3, 0.5, TOP + 0.026)],
        lambda f: POND_LIGHT if f.calc_area() > 0.3 else POND,
        open_ends=(True, False),
    )
    for x, y, r in ((-2.28, -0.12, 0.14), (-2.5, 0.2, 0.15), (-2.24, 0.5, 0.13), (-2.42, 0.82, 0.12)):
        with m.at(x, y, TOP + 0.01):
            m.cyl(r, 0.06, "#c9cfcc", top=r * 0.92, sides=m.q(24, 7), squash=0.8)
    # The wall, under its own little roof, with a carved tablet before it.
    with m.at(*WALL):
        m.box(1.42, 0.12, 0.72, PLASTER)
        m.box(1.46, 0.16, 0.12, STONE_DARK)
        with m.at(z=0.7):
            for side in (-1, 1):
                with m.at(z=0.17, turn=90 - 90 * side), m.at(tilt=32):
                    with m.at(y=-0.17, z=-0.02):
                        m.box(1.62, 0.36, 0.045, TILE)
                    for k in range(m.q(10, 4)):
                        with m.at(-0.81 + 1.62 * (k + 0.5) / m.q(10, 4), -0.175, 0.02):
                            m.box(0.05, 0.36, 0.022, TILE_LIGHT)
            with m.at(z=0.16):
                m.box(1.66, 0.09, 0.07, "#2c313d")
                with m.at(-0.3, 0, 0.05):
                    m.snow(0.8, 0.2, 0.07, drip=0.03, seed=6, corner=0.5, detail=0.6)
        with m.at(0.08, -0.14):
            m.box(0.42, 0.1, 0.52, "#b9c0bd", bevel=0.015)
            with m.at(y=-0.052, z=0.07):
                m.box(0.29, 0.01, 0.38, "#3b3f46")
    for x, y, lean, size in LITTLE_TREES:
        with m.at(x, y, TOP - 0.02, scale=size):
            little_tree(m, lean)
    for x, y, r in ((-2.98, 0.66, 0.13), (-2.98, 0.1, 0.14)):
        with m.at(x, y, TOP - 0.03, turn=x * 300):
            clump(m, r)
    with m.at(-2.93, -0.5, TOP - 0.02):
        lantern(m)
    # The red railing along the front.
    with m.at(*RAILING):
        for x in (-0.6, 0, 0.6):
            with m.at(x):
                m.box(0.07, 0.07, 0.36, RED)
        for z, tall in ((0.05, 0.05), (0.27, 0.06)):
            with m.at(z=z):
                m.box(1.2, 0.045, tall, RED)
        for side in (-1, 1):
            for x, wide, z in ((0.3, 0.52, 0.18), (0.3, 0.03, 0)):
                with m.at(side * x, 0, z or 0.09):
                    m.box(wide, 0.025, 0.02 if z else 0.2, RED_DARK)


def snowy_side(m):
    """The snow on the right, with rocks, pines and the red gate."""
    n, levels = m.q(40, 16), m.q(8, 3)
    rings = []
    for k in range(levels + 1):
        share = 1 - k / (levels + 0.6)
        ring = [(2.72 + 1.08 * share * math.cos(a), 1.5 + 2.95 * share * math.sin(a)) for a in (math.tau * i / n for i in range(n))]
        rings.append([(x, y, TOP - 0.01 + mound(x, y)) for x, y in ring])
    m.loft(rings, SNOW, smooth=True, open_ends=(True, False))
    x, y, turn = GATE
    with m.at(x, y, TOP + mound(x, y) - 0.06, turn=turn):
        torii.build(m)
    for x, y, w, d, h, seed in ((3.1, 2.0, 0.85, 0.7, 0.55, 3), (2.0, 2.75, 0.6, 0.6, 0.6, 8), (2.5, 4.6, 0.9, 0.6, 0.7, 12)):
        with m.at(x, y, TOP + mound(x, y) * 0.7 - 0.06, turn=seed * 37):
            rock(m, w, d, h, seed, color=dark_stone)
    for x, y, size in PINES:
        with m.at(x, y, TOP + mound(x, y) - 0.06, turn=x * 100, scale=size):
            pineTree.build(m)


def build(m):
    cliffs(m)
    waterfall(m)
    paving(m)
    steps(m)
    walkway(m)
    garden(m)
    snowy_side(m)
