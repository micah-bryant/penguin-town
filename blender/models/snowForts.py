"""Two forts built of snow, with flags and a pile of snowballs between them, below a tower with a clock."""

import itertools
import math

from lib import SNOW
from mathutils import Vector

from models import pineTree

SHADE, HOLLOW = "#c9d8ee", "#8fa4c8"
BRICK, PLASTER, ROOF = "#a8523f", "#e8d5b4", "#8f3a3a"
STEEL = "#7d828e"

# Where the pieces stand, as (x, y, size): each is written below at size 1.
TOWER, TOWER_TURN = (1.7, 2.2, 1.4), -6
SNOW_PETS = (2.3, -1.9, 1.3)
PINES = ((-2.15, 2.1, 1.35), (-0.75, 2.38, 1.25), (0.15, 2.6, 0.8), (2.5, 2.64, 0.6))
RED_FORT, RED_TURN = (-1.72, -1.0), -35
"""The corner at the back of the red fort, where its two walls meet, and which way its long wall runs from there."""
BLUE_FORT, BLUE_TURN = (-0.1, 1.0), -33
"""The left end of the blue fort's wall, and which way that runs."""


def snowy(face):
    return SNOW if face.normal.z > 0.3 else "#e6eefa" if face.normal.y < -0.3 else SHADE


THICK, FOOT, ROUNDED = 0.17, 0.05, 0.028
"""How thick a wall is, how far it spreads at its foot, and how much of its edges is rounded off."""


def height_at(line, x):
    """How high a line of (x, z) points is at x."""
    for (x1, z1), (x2, z2) in itertools.pairwise(line):
        if x1 <= x <= x2 and x2 > x1:
            return z1 + (z2 - z1) * (x - x1) / (x2 - x1)
    return line[0][1] if x < line[0][0] else line[-1][1]


def drawn_in(line, by):
    """A line of (x, z) points that goes up, along and down, moved in toward what is below it."""
    moved = []
    for k, (x, z) in enumerate(line):
        ways = [Vector((b[0] - a[0], b[1] - a[1])).normalized() for a, b in itertools.pairwise(line[max(0, k - 1) : k + 2])]
        inward = Vector((sum(way.y for way in ways), -sum(way.x for way in ways))).normalized()
        corner = max(0.5, inward.dot(Vector((ways[0].y, -ways[0].x))))
        moved.append((x + inward.x * by / corner, z if k in (0, len(line) - 1) else z + inward.y * by / corner))
    return moved


def wall(m, tops, holes=()):
    """One piece of snow along X from the origin, with battlements and openings to look and throw through. `tops` are the
    (x, z) points along its top, from left to right, and `holes` are (middle, half as wide, sill, top), round above."""
    length = tops[-1][0]
    line = [(0, 0), *tops, (length, 0)]
    inner = drawn_in(line, ROUNDED)
    top = inner[1:-1]
    half = THICK / 2

    # The two faces, column by column, below and above each opening.
    rings = []
    for middle, wide, sill, high in holes:
        n = m.q(10, 4)
        arch = [(middle - wide * math.cos(math.pi * k / n), high - wide + wide * math.sin(math.pi * k / n)) for k in range(n + 1)]
        rings.append((arch, sill))
    edges = [top[0][0], *(x for arch, _ in rings for x in (arch[0][0], arch[-1][0])), top[-1][0]]
    for side in (-1, 1):

        def face(low, high, xs, side=side):
            rows = [[(x, side * half, z(x)) for x in xs] for z in (low, high)]
            m.sheet(rows if side < 0 else rows[::-1], snowy)

        def columns(x1, x2, *more):
            return [x1, *sorted({x for x in [*(x for x, _ in top), *more] if x1 < x < x2}), x2]

        for k, (x1, x2) in enumerate(itertools.pairwise(edges)):
            if k % 2 == 0:
                face(lambda x: 0, lambda x: height_at(top, x), columns(x1, x2))
                continue
            arch, sill = rings[k // 2]
            face(lambda x: 0, lambda x, sill=sill: sill, [x1, x2])
            face(lambda x, arch=arch: height_at(arch, x), lambda x: height_at(top, x), columns(x1, x2, *(x for x, _ in arch)))
        with m.at(length / 2, turn=0 if side < 0 else 180):  # the snow spreading at its foot
            reach = length / 2
            m.sheet([[(-reach, -half - FOOT, 0), (reach, -half - FOOT, 0)], [(-reach, -half, 0.09), (reach, -half, 0.09)]], snowy)

    # Over the top and down both ends, with the edges rounded off, and through the openings.
    rows = [(inner, -half), (line, -half + ROUNDED), (line, half - ROUNDED), (inner, half)]
    m.sheet([[(x, y, z) for x, z in points] for points, y in rows], snowy)
    for arch, sill in rings:
        ring = [(arch[0][0], sill), (arch[-1][0], sill), *arch[::-1], (arch[0][0], sill)]
        m.sheet([[(x, y, z) for x, z in ring] for y in (half, -half)], lambda f: SHADE if f.normal.z > 0.3 else HOLLOW)


def battlements(length, *merlons, low, ends=None):
    """The points along a wall's top: `low`, or two heights it goes evenly between, but for the merlons, each from one x
    to another and as high as that."""
    (first, last), slant = ends or (low, low), 0.012

    def base(x):
        return first + (last - first) * x / length

    points = [] if merlons[0][0] <= 0 else [(0, base(0))]
    for x1, x2, z in merlons:
        points += [] if x1 <= 0 else [(x1 - slant, base(x1))]
        points += [(max(0, x1 + slant if x1 > 0 else 0), z), (min(length, x2 - slant if x2 < length else length), z - 0.012)]
        points += [] if x2 >= length else [(x2 + slant, base(x2))]
    return points if merlons[-1][1] >= length else [*points, (length, base(length))]


def turret(m, r, h):
    m.lathe(
        [(r * 0.85, 0), (r * 0.8, h * 0.6), (r, h * 0.68), (r * 1.05, h), (r * 0.7, h), (r * 0.65, h * 0.8), (0, h * 0.8)],
        snowy,
        sides=10,
        smooth=False,
    )
    for k in range(4):
        a = math.tau * k / 4 + 0.4
        with m.at(r * 0.88 * math.cos(a), r * 0.88 * math.sin(a), h - 0.01, turn=math.degrees(a) + 90):
            m.box(r * 0.7, r * 0.34, 0.1, snowy, top=(0.85, 0.8))


def flag(m, color, dark):
    m.cyl(0.022, 0.72, STEEL, sides=6)
    with m.at(z=0.73):
        m.ball(0.035, "#a9aeb8", sides=7)
    for k, (x1, x2, z1, z2, shade) in enumerate(((0, 0.17, 0.69, 0.67, color), (0.17, 0.34, 0.67, 0.61, dark))):
        low1, low2 = 0.44 + k * 0.03, 0.47 + k * 0.07
        m.loft([[(x1, y, low1), (x2, y, low2), (x2, y, z2), (x1, y, z1)] for y in (0.012 + 0.02 * k, -0.012 + 0.02 * k)], shade)


FLOOR = 0.13
"""How high the red fort's floor of snow is."""


def red_fort(m):
    """Two walls that meet in a corner at the back, open toward the front, with a floor of snow between them."""
    with m.at(0.58, -0.69):
        m.box(1.12, 1.24, FLOOR / 2, snowy)
        with m.at(-0.05, 0.05, FLOOR / 2):
            m.box(0.98, 1.12, FLOOR / 2, snowy)
    wall(
        m,
        battlements(0.95, (0, 0.13, 0.53), (0.26, 0.46, 0.7), (0.6, 0.8, 0.7), low=0.46),
        holes=((0.39, 0.035, 0.27, 0.43), (0.64, 0.035, 0.27, 0.43)),
    )
    with m.at(-0.06, -1.32, turn=92):
        wall(m, battlements(1.32, (0, 0.27, 0.57), (0.46, 0.8, 0.54), (1.0, 1.32, 0.51), low=0.4))
    with m.at(1.0, 0, lean=2):  # a crooked pillar where the walls meet
        m.box(0.17, 0.27, 0.64, snowy, top=(0.8, 0.7), bevel=0.041)
    with m.at(1.04, 0, turn=-4):
        wall(m, battlements(0.98, (0, 0.17, 0.48), (0.36, 0.62, 0.45), low=0.33), holes=((0.46, 0.12, 0.09, 0.29),))
    with m.at(2.14, -0.08):
        turret(m, 0.23, 0.46)
    with m.at(0.04, 0, 0.45, turn=180 - RED_TURN):
        flag(m, "#e8503a", "#c23a2a")
    with m.at(0.78, -0.98, FLOOR):  # a block to duck behind
        m.box(0.21, 0.18, 0.25, snowy, top=(0.85, 0.8), bevel=0.045)


def blue_fort(m):
    """One long wall with a turret at its left end, and a short one going back from the other."""
    with m.at(-0.27, -0.04):
        turret(m, 0.21, 0.41)
    wall(m, battlements(0.84, (0.14, 0.42, 0.64), (0.6, 0.84, 0.58), low=0.46))
    with m.at(0.83, -0.02, turn=-2):
        wall(
            m,
            battlements(1.16, (0, 0.17, 0.53), (0.36, 0.63, 0.5), (0.82, 1.16, 0.47), low=0.4, ends=(0.41, 0.37)),
            holes=((0.35, 0.14, 0.08, 0.32), (0.79, 0.13, 0.08, 0.3)),
        )
    with m.at(1.96, 0.0, turn=93):
        wall(m, battlements(0.52, (0, 0.14, 0.42), (0.28, 0.52, 0.33), low=0.27))
    with m.at(0.98, 0.6, turn=20, lean=12):  # a loose piece behind the wall
        m.box(0.2, 0.09, 0.56, snowy, top=(0.6, 0.8))
    with m.at(0.07, 0, 0.42, turn=180 - BLUE_TURN):
        flag(m, "#3f3f8f", "#2c2c6c")


def gear(m, r, color):
    m.cyl(r, 0.06, color, sides=12)
    for k in range(8):
        with m.at(turn=k * 45), m.at(r):
            m.box(r * 0.34, r * 0.36, 0.06, color)
    with m.at(z=0.06):
        m.cyl(r * 0.35, 0.012, "#2c2e34", sides=8)


def clock_tower(m):
    """Bricks at its foot, a screen for the time, and gears and a target at the sides."""
    for s in (-1, 1):
        with m.at(s * 0.26):
            m.box(0.26, 0.62, 0.3, BRICK)
    with m.at(0, 0.12):
        m.box(0.3, 0.36, 0.3, "#5e4a3a")
    with m.at(z=0.3):
        m.box(0.74, 0.58, 1.0, PLASTER, top=(0.94, 0.94))
        with m.at(0, -0.285, 0.36, tilt=-1):
            m.box(0.6, 0.04, 0.42, "#2c3f50")
            with m.at(0, -0.02, 0.03):
                m.box(0.54, 0.02, 0.36, "#3f8fa8", material="glow")
                m.spot("clock", 0, -0.01, 0.18)  # the middle of the screen; the game shows the time there
        with m.at(0, -0.29, 0.18):
            m.box(0.4, 0.04, 0.12, "#3f8fa8")
            with m.at(0, -0.022, 0.06):
                m.text("BRR!", 0.09, "#ffffff", depth=0.01)
    with m.at(0, -0.52, 1.2):
        m.box(0.7, 0.06, 0.2, "#c98a44")
        with m.at(0, -0.035, 0.1):
            m.text("SNOW O'CLOCK", 0.085, "#3a2a5a", depth=0.01, width=0.58)
    for x, z, r, color in ((-0.42, 0.86, 0.2, "#565963"), (0.42, 0.98, 0.19, "#565963"), (0.43, 0.52, 0.13, "#d9cfb4")):
        with m.at(x, -0.18, z, tilt=90):
            gear(m, r, color)
    m.tube([(0.36, -0.2, 0.72), (0.55, -0.3, 0.72)], 0.02, STEEL)
    with m.at(0.55, -0.3, 0.8, tilt=90):
        for k, (r, color) in enumerate(((0.12, "#d9323a"), (0.085, "#ffffff"), (0.05, "#d9323a"))):
            m.cyl(r, 0.03 + k * 0.008, color, sides=12)
    for x, z in ((-0.33, 0.06), (-0.2, 0.17), (0.2, 0.05), (0.32, 0.18), (0.18, 0.23)):  # lighter bricks
        with m.at(x, -0.315, z):
            m.box(0.11, 0.02, 0.05, "#d08a68")
    with m.at(-0.06, -0.28):
        m.loft(
            [[(0.56 * math.cos(a), 0.3 * math.sin(a), z) for a in (math.tau * k / 12 for k in range(12))] for z in (0, 0.035)], "#b5705a"
        )
    tiers = [(0.58, 1.3), (0.4, 1.48), (0.16, 1.7)]
    m.loft(
        [[(s * x, t * x * 0.85, z) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, z in tiers],
        ROOF,
    )
    for z, w in ((1.31, 1.17), (1.38, 1.02), (1.45, 0.88), (1.53, 0.7), (1.61, 0.52)):
        with m.at(0, 0, z):
            m.box(w, w * 0.85, 0.018, "#6f2c30")
    with m.at(z=1.68):
        m.snow(0.36, 0.3, 0.08, drip=0.05, seed=4, corner=0.5, detail=0.6)


def snow_pets(m):
    """A snowman made of three pets, the lower two not pleased about it."""
    for z, r, turn in ((0.15, 0.18, -12), (0.38, 0.165, 14), (0.62, 0.16, 0)):
        with m.at(z=z, turn=turn):
            m.ball(r, SNOW, scale=(1.06, 1, 0.88), sides=9)
            for s in (-1, 1):
                with m.at(s * 0.052, -r * 0.88, 0.02):
                    m.ball(0.05, "#ffffff", scale=(0.95, 0.5, 1.25), sides=6)
                    with m.at(0, -0.022, -0.008):
                        m.ball(0.022, "#26282e", sides=5)
                if z < 0.5:  # a frown
                    with m.at(s * 0.05, -r * 0.9, 0.092, lean=s * -24):
                        m.box(0.1, 0.03, 0.02, "#9fb2cc")
    for lean in (-78, -48, -20, 8, 36, 64, 88):
        with m.at(z=0.64, lean=lean), m.at(z=0.1):
            m.cyl(0.042, 0.11, SNOW, top=0.02, sides=5)
    with m.at(-0.02, -0.15, 0.62, turn=-35, tilt=78):
        m.cyl(0.03, 0.2, "#ee8d12", top=0.005, sides=6)
    with m.at(z=0.47):
        m.lathe([(0.13, 0), (0.16, 0.025), (0.13, 0.06), (0, 0.06)], "#6a3f78", sides=9)
    with m.at(0.12, -0.12, 0.26, lean=8):
        m.box(0.08, 0.03, 0.22, "#573262")
    for s in (-1, 1):
        m.tube([(s * 0.14, 0, 0.38), (s * 0.28, -0.02, 0.44), (s * 0.34, -0.02, 0.55)], 0.014, "#6b4a32", sides=4)


def rock(m, r):
    m.lathe(
        [(r, 0), (r * 1.05, r * 0.5), (r * 0.6, r * 0.9), (0, r)],
        lambda f: "#6b6e78" if f.normal.z > 0.5 else "#41434c",
        sides=6,
        smooth=False,
    )


def sign(m, way):
    """Points left or right."""
    m.cyl(0.02, 0.2, "#7a4f2a", sides=5)
    with m.at(z=0.14):
        m.box(0.26, 0.04, 0.17, "#1f95dc")
        with m.at(0, -0.026, 0.085):
            arrow = [(0.09, 0), (0.0, 0.065), (0.0, 0.025), (-0.09, 0.025), (-0.09, -0.025), (0.0, -0.025), (0.0, -0.065)]
            m.slab([(x * way, z) for x, z in arrow][::way], 0.01, "#ffffff")


def build(m):
    for piece, (x, y, size), turn in (
        (clock_tower, TOWER, TOWER_TURN),
        (blue_fort, (*BLUE_FORT, 1), BLUE_TURN),
        (red_fort, (*RED_FORT, 1), RED_TURN),
        (snow_pets, SNOW_PETS, -25),
    ):
        with m.at(x, y, turn=turn, scale=size):
            piece(m)
    for x, y, z in ((0, 0, 0), (0.18, 0.03, 0), (0.09, -0.15, 0), (-0.09, -0.15, 0), (0.09, -0.04, 0.14), (-0.33, -0.12, 0)):
        with m.at(-1.55 + x, -2.72 + y, 0.08 + z):
            m.ball(0.09, SNOW, sides=6)
    for x, y, size in PINES:
        with m.at(x, y, scale=size):
            pineTree.build(m)
    for x, y, r in ((-1.5, 1.72, 0.24), (-1.22, 1.85, 0.17), (0.3, 1.98, 0.2)):
        with m.at(x, y):
            rock(m, r)
    for x, y, way in ((-2.0, 1.25, -1), (-0.45, 1.9, -1), (2.55, 1.6, 1)):
        with m.at(x, y, scale=1.5):
            sign(m, way)
    with m.at(-1.35, 2.15):
        m.bush(0.6, 0.3, 0.27, "#5d9478", "#eef6f4", seed=2)
    with m.at(-2.5, -2.55, turn=-14, scale=1.3):  # a log with snow on it
        m.tube([(0, -0.28, 0.12), (0, 0.28, 0.12)], 0.12, "#a8683a", sides=8)
        with m.at(0, -0.281, 0.12), m.at(tilt=90):
            m.cyl(0.095, 0.006, "#d9ae72", sides=8)
        with m.at(0, 0.02, 0.2):
            m.snow(0.2, 0.4, 0.07, drip=0.04, seed=1, corner=0.5, detail=0.5)
