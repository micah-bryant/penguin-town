"""The terrace on top of the hotel, in the open air: a sunk pool in the shape of a fluffy pet, booths under glass umbrellas, a bar below
a round roof, music, and a cannon that fires a red pet up to a cloud with a rainbow."""

import itertools
import math
from random import Random

import backdrop
import cafe as c
import decor as d
import furniture as f
import plants
from drawn import arc
from furniture import D, W
from golden_lift import HALF, HIGH, golden_lift
from lib import curve, inset, loop
from mathutils import Vector
from rough import boards, fitted, masonry, mixed, patchy
from shapes import bent, ellipse, lying, patch, swept

SAND, SAND_LIGHT, SAND_EDGE = "#c4b468", "#f0e7a8", "#a08a50"
CREAM, CREAM_LIGHT, CREAM_EDGE = "#d6c8b2", "#fbf3e2", "#aca195"
PLANKS = ("#c08d4c", "#d3a35c", "#b17c40", "#e0b46c")
STONES = ("#da864d", "#f09a5c", "#c86f3c", "#e88c50", "#d27a46")
MORTAR, SLATE, SLATE_LIGHT, SLATE_DARK = "#7a4030", "#584c50", "#7a6c66", "#3e3438"
LIT = "#d8fffb"
GREEN, GREEN_DARK, GREEN_LIGHT = "#8c9c48", "#6f7a38", "#b0c062"
TEAL, TEAL_DARK, TEAL_EDGE = "#0ca098", "#157a78", "#5cc8b8"
VIOLETS = ("#cdd3ff", "#a3aae4", "#848cd2", "#6b75c2", "#5863b2")
"""From the edge of the wall round the booths down to its foot."""
BLUE, BLUE_LIGHT, BLUE_DARK = "#3c4190", "#8f94d8", "#282c66"
BASE, WOOD, OAK = "#5c7f8c", "#d08440", "#dcae58"
PINK, STEEL, LILAC = "#f29ad8", "#c9ccd6", "#a795b8"
STONE, STONE_LIGHT, STONE_DARK = "#93919a", "#b5b3bc", "#6f6d77"
PLUM, PLUM_DARK = "#74386a", "#54264c"

LOW = -0.06
"""How far down the boards around the booths are. All the rest of the floor is at 0."""
POOL, DEEP, LEVEL, RIM = (0.77, 0.44), 0.42, -0.03, 0.045
"""The pool's middle, how deep it is, and how high the water and its edge are."""
BOOTHS = ((-0.6, -1.38), (1.05, -1.38))
DOME, DOME_AT = 0.45, 0.72
"""How far the glass over a booth reaches, and how high up its edge is."""
LIFT = {"x": -2.96, "y": 0.24, "turn": 72}
"""The golden lift, as in src/render/rooftop.ts."""
CANNON, PLATFORM, MOUTH = (2.7, 0.45), 0.46, 0.75
"""The middle of the cannon, how far the round platform goes that it stands on, and how high up its mouth is, as in src/sim/cannon.ts."""
CLOUD = (1.9, 2.9, 1.24)
"""The cloud with the rainbow, as there."""
RAINBOW = ((1.9, 2.8, 1.34), (1.95, 2.35, 1.04), (2.03, 1.98, 0.84), (2.12, 1.66, 0.76))
"""The middle of the rainbow, down which the pet comes back, as there."""
ROOF = {"x": -2.75, "y": 2.32, "wide": 2.0, "deep": 1.36, "ring": 0.52, "low": 1.5}
"""The round roof: its middle, how far it reaches to the side and to the front, how broad it is, and how high up its underside is."""
PILLAR = (-0.98, 2.04)
SEA = -3.2


def closed(points):
    return [*points, points[0]]


def rings(m, loops, color, **kw):
    """The skin through outlines, each (points, height). From the outside in it faces up, and from the top down it faces inward."""
    m.sheet([[(x, y, z) for x, y in closed(points)] for points, z in loops], color, **kw)


def ribbon(m, line, half, high, color):
    """A flat edging along a line on the floor."""
    sides = []
    for k, (x, y) in enumerate(line):
        (ax, ay), (bx, by) = line[max(0, k - 1)], line[min(len(line) - 1, k + 1)]
        long = math.hypot(bx - ax, by - ay)
        sides.append((x, y, (by - ay) / long, (ax - bx) / long))
    steps = ((half, 0.001), (half * 0.75, high), (-half * 0.75, high), (-half, 0.001))
    m.sheet([[(x + nx * out, y + ny * out, z) for x, y, nx, ny in sides] for out, z in steps], color)


def area(m, outline, holes, z, color, step=0.11, **kw):
    """A level floor of any outline, with openings. Its color blends from place to place."""
    more = 0 if len(outline) == 4 else 0.01  # four corners are a rectangle, which needs no cutting
    (x1, x2), (y1, y2) = ((min(p[i] for p in outline) - more, max(p[i] for p in outline) + more) for i in (0, 1))
    across, along = math.ceil((x2 - x1) / step), math.ceil((y2 - y1) / step)
    rows = [[(x1 + (x2 - x1) * i / across, y1 + (y2 - y1) * k / along, z) for i in range(across + 1)] for k in range(along + 1)]
    m.pierced(rows, holes, color, outline if more else None, blend=True, **kw)


# --- the floor ---


def pool_edge(grow=0.0, count=168):
    """An egg lying on its side, with a pet's tufts of hair at the back and on the right."""
    points = []
    first, last, tufts = math.radians(-62), math.radians(108), 7
    for k in range(count):
        a = math.tau * k / count
        turned = (a + math.pi / 2) % math.tau - math.pi / 2
        along = (turned - first) / (last - first)
        tuft = 0.0
        if 0 < along < 1:
            tuft = 0.2 * math.sin(math.pi * (along * tufts % 1) ** 1.3) ** 0.7
        points.append(((0.95 + grow + tuft) * math.cos(a), (0.56 + grow + tuft * 0.8) * math.sin(a)))
    return points


def line_of(points, count=40):
    return [(x, y) for x, y, _ in curve([(x, y, 0) for x, y in points], count)]


FRONT_BOARDS = [
    (-1.43, -1.85),
    (1.72, -1.85),
    *line_of(
        [(1.72, -1.6), (1.74, -1.0), (1.6, -0.72), (1.1, -0.65), (0.3, -0.72), (-0.5, -0.67), (-1.1, -0.66), (-1.4, -0.92), (-1.43, -1.6)]
    ),
]
BACK_BOARDS = [(-0.2, 2.2), *line_of([(-1.12, 2.2), (-1.02, 1.62), (-0.78, 1.3), (-0.42, 1.3), (-0.2, 1.62), (-0.2, 2.2)])[:-1]]
SHORE = line_of([(-0.28, 2.2), (-0.3, 1.6), (-0.52, 1.05), (-0.62, 0.45), (-0.5, -0.1), (-0.3, -0.45), (-0.24, -0.7)])
"""Where the sand on the left meets the paler ground around the pool."""
MOON = [(x, y) for x, y, _ in arc(2.8, -1.25, 1.04, 0.98, 67, 246, 40)]
"""The same around the music."""


def flower_in_floor(m, r, dark, light):
    """A round pattern let into the floor: petals in a ring."""
    lying(m, ellipse(r, r * 0.92, 36), 0.0022, dark)
    lying(m, ellipse(r * 0.88, r * 0.81, 36), 0.0032, light)
    for k in range(6):
        with m.at(turn=60 * k + 15):
            petal = [
                (0.1 + 0.33 * (1 - math.cos(a)), 0.17 * math.sin(a) * (1.3 - 0.5 * math.cos(a)))
                for a in (math.tau * i / 14 for i in range(14))
            ]
            lying(m, [(x * r, y * r * 0.92) for x, y in petal[::-1]], 0.0042, dark)
    lying(m, ellipse(r * 0.13, r * 0.12, 14), 0.0052, light)


def floors(m):
    def tone(dark, light, seed):
        def paint(p):
            near = (
                max(0, 1 - math.hypot((p.x - x) / wide, (p.y - y) / deep) ** 2)
                for x, y, wide, deep in (
                    (-1.35, 0.35, 1.0, 0.75),
                    (-1.6, -1.05, 0.5, 0.75),
                    (2.75, -0.55, 0.7, 0.5),
                    (2.0, -1.8, 0.5, 0.6),
                    (0.5, -0.45, 1.3, 0.4),
                    (2.1, 1.0, 0.5, 0.9),
                    (0.6, 1.4, 1.3, 0.3),
                )
            )
            return mixed(dark, light, 0.12 + 0.35 * patchy(p.x, p.y, 0.9, seed) + 0.75 * sum(near))

        return paint

    room = [(-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, D / 2), (-W / 2, D / 2)]
    pool = [(POOL[0] + x, POOL[1] + y) for x, y in pool_edge(0.05)]
    around = [*SHORE, *line_of([(0.2, -0.76), (1.0, -0.7), (1.5, -0.68)], 12), *MOON[::-1][18:], (W / 2, -0.35), (W / 2, D / 2)]
    wells = [FRONT_BOARDS, BACK_BOARDS]
    area(m, around, [pool, *wells], 0, tone(CREAM, CREAM_LIGHT, 3))
    area(m, room, [around, *wells], 0, tone(SAND, SAND_LIGHT, 1))
    ribbon(m, SHORE[:-2], 0.028, 0.009, CREAM_EDGE)
    ribbon(m, MOON[2:26], 0.026, 0.009, SAND_EDGE)
    for well, low in zip(wells, (LOW, -0.03)):  # the steps down to the boards
        rings(
            m,
            (
                (inset(well, -0.05), 0.001),
                (inset(well, -0.045), 0.01),
                (well, 0.01),
                (inset(well, 0.008), 0.002),
                (inset(well, 0.008), low / 2),
                (inset(well, 0.07), low / 2),
                (inset(well, 0.075), low / 2 - 0.005),
                (inset(well, 0.075), low),
            ),
            lambda face: "#cbb9a0" if face.normal.z > 0.5 else "#86746a",
        )
    lit = lambda color, x, y: mixed(color, "#ffe6a8", 0.3 * max(0, 1 - math.hypot((x - 0.2) / 1.7, (y + 0.95) / 0.5)))  # noqa: E731
    with m.at(z=LOW - 0.006):
        boards(m, -1.46, 1.76, -2.12, -0.62, PLANKS, 5, lit)
    with m.at(z=-0.036):
        boards(m, -1.14, -0.17, 1.24, 2.2, PLANKS, 9)
    for x, y, r in ((-0.9, 0.98, 0.27), (2.98, -0.62, 0.25)):
        with m.at(x, y):
            flower_in_floor(m, r, "#a59a58", "#e6de9e")


# --- the pool ---


def mosaic(m):
    """On the bottom of the pool, laid in pale stones: a fish that has curled up in a ring, with the four points of a compass."""
    luck = Random(3)
    pale, mid, dark = "#8cf6fc", "#4fdcf2", "#0c8fc4"
    for k in range(4):
        a, long = math.pi / 2 * k, 0.5 if k % 2 == 0 else 0.44
        with m.at(turn=math.degrees(a)):
            for s in (-1, 1):  # one half of each point is darker
                point = [(0.29, 0), (0.31, -s * 0.075), (long, 0)]
                lying(m, point if s > 0 else point[::-1], 0.004, pale if s > 0 else mid, material="glow")
    lying(m, ellipse(0.345, 0.3, 40), 0.006, dark, material="glow")
    for low, high, count, shift in ((0.262, 0.332, 22, 0), (0.205, 0.255, 17, 0.4)):
        for k in range(count):
            a, b = (math.tau * (k + shift + e) / count for e in (0.05, 0.95))
            corners = [
                (r * math.cos(t), r * 0.88 * math.sin(t)) for r, t in ((low, a), (high, a), (high, (a + b) / 2), (high, b), (low, b))
            ]
            lying(m, corners, 0.0095, mixed(mid, pale, luck.random()), material="glow")
    sites = [
        (0.19 * math.sqrt((k + 0.5) / 22) * math.cos(k * 2.4), 0.17 * math.sqrt((k + 0.5) / 22) * math.sin(k * 2.4)) for k in range(22)
    ]
    for piece in fitted(sites, ellipse(0.198, 0.174, 20), 0.007):
        lying(m, piece, 0.0085, mixed(mid, "#d2f6fb", luck.random()), material="glow")
    body = [
        (0.13, 0.0),
        (0.08, 0.055),
        (0.0, 0.07),
        (-0.07, 0.03),
        (-0.14, 0.075),
        (-0.125, 0.0),
        (-0.14, -0.075),
        (-0.07, -0.03),
        (0.0, -0.07),
        (0.08, -0.055),
    ]
    lying(m, loop(body, 40), 0.0115, dark, material="glow")
    with m.at(0.075, 0.015):
        lying(m, ellipse(0.013, 0.013, 10), 0.013, pale, material="glow")
    for x in (-0.01, 0.03):
        m.sheet(
            [[(x + dx + 0.012 * (1 - (y / 0.045) ** 2), y, 0.013) for y in (-0.045, -0.02, 0, 0.02, 0.045)][::-1] for dx in (0, 0.009)],
            pale,
            material="glow",
        )


def pool(m):
    """Sunk into the floor. Its wavy wall with the lamps, and the mosaic on its bottom, are seen through the water."""
    edge = pool_edge()
    steps = ((0.1, 0.0), (0.1, 0.03), (0.088, RIM), (0.018, RIM), (0.004, 0.036), (0, 0.012))
    rings(m, [(pool_edge(out), z) for out, z in steps], lambda face: "#fbf9ff" if face.normal.z > 0.3 else "#c3bcd6", smooth=True)
    rings(m, ((edge, 0.013), (edge, LEVEL - 0.03)), "#8b86b0")

    def wall_color(p):
        return mixed("#0fa6dc", "#86f8ff", 1 + (p.z + 0.06) / DEEP)

    rings(m, [(edge, LEVEL - 0.03 - (DEEP + LEVEL - 0.03) * k / 5) for k in range(6)], wall_color, blend=True)

    def net(p):
        """Bright lines where the water gathers the light."""
        a, b = patchy(p.x, p.y, 0.3, 5), patchy(p.x, p.y, 0.24, 9)
        bright = max(0, 1 - 12 * abs(a - 0.5)) + max(0, 1 - 12 * abs(b - 0.52))
        return mixed("#06cdf0", "#a6fbff", 0.08 + 0.42 * min(1, bright))

    area(m, edge, (), -DEEP, net, 0.05, material="glow")  # the light in the water comes from all sides
    with m.at(-0.02, 0.0, -DEEP, scale=1.12):
        mosaic(m)
    for at in (17, 33, 47, 61, 148):  # lamps in the wall, each in the middle of a wave
        (ax, ay), (x, y), (bx, by) = edge[at - 2], edge[at], edge[at + 2]
        with m.at(x, y, -0.15, turn=math.degrees(math.atan2(by - ay, bx - ax)) + 180), m.at(0, -0.006, tilt=90):
            m.lathe([(0.06, 0), (0.062, 0.01), (0.046, 0.016)], "#e6f6f2", sides=18, squash=0.6, open_ends=(True, True))
            with m.at(z=0.008):
                m.cyl(0.048, 0.004, "#fbffdc", sides=18, material="glow")
    area(m, edge, (), LEVEL, lambda p: mixed("#0cdcf8", "#8cf6ff", 0.55 * patchy(p.x, p.y, 0.45, 2)), 0.12, material="glass")
    # A ladder of two round rails, over the edge in front and down into the water.
    x = -0.4
    y = -0.56 * math.sqrt(1 - (x / 0.95) ** 2)
    for side in (-0.09, 0.09):
        rail = [(x + side, y - 0.05, RIM), (x + side, y - 0.05, 0.2), (x + side, y + 0.07, 0.2), (x + side, y + 0.07, -0.34)]
        m.tube(bent(rail, 0.075, 6), 0.02, STEEL, sides=10)
        with m.at(x + side, y - 0.05, RIM - 0.002):
            m.lathe([(0.036, 0), (0.036, 0.012), (0.022, 0.02)], "#3c3a44", sides=14, open_ends=(False, True))
    for z in (-0.08, -0.17, -0.26):
        with m.at(x, y + 0.07, z):
            m.box(0.18, 0.06, 0.018, "#f4d6ee", bevel=0.006)


def air_bed(m):
    """A mattress in two colors with a cushion, which drifts on the pool: a piece, see src/render/rooftop.ts."""
    with m.at(-0.42, 0.04, LEVEL - 0.02, turn=-24), m.piece("airBed"):
        mint, mint_light = "#6fd2ae", "#a8efd0"
        for k in range(5):  # its tubes
            y = (k - 2) * 0.068
            line = [(-0.29, y, 0.018), (-0.27, y, 0.02), (0.27, y, 0.02), (0.29, y, 0.018)]
            m.tube(line, 0.038, mint_light if k % 2 else mint, sides=12)
        with m.at(-0.03, 0, 0.042):
            for k in range(3):
                with m.at((k - 1) * 0.135, 0):
                    m.box(0.137, 0.33, 0.03, (PLUM, "#a65184", "#93467a")[k], bevel=0.013)
        with m.at(-0.265, 0, 0.012):
            m.box(0.11, 0.35, 0.095, mint, bevel=0.036)
        with m.at(-0.262, 0, 0.09):
            m.box(0.08, 0.24, 0.035, "#c273a2", bevel=0.016)


# --- the booths ---


def drink(m, r=0.034, h=0.1):
    """A glass of something pink, with ice and light on it."""
    m.lathe([(r * 0.82, 0), (r * 0.98, h * 0.72), (0, h * 0.72)], PINK, sides=12)
    m.lathe([(r * 0.86, 0), (r, h * 0.74), (r * 1.08, h)], "#ffe8fa", sides=12, open_ends=(False, True), material="glass")
    m.tube([(r * 1.06 * math.cos(a), r * 1.06 * math.sin(a), h) for a in (math.tau * k / 12 for k in range(13))], 0.003, "#fff4fd", sides=4)
    with m.at(r * 0.2, -r * 0.2, h * 0.68, turn=25, tilt=20):
        m.box(r * 0.7, r * 0.7, r * 0.6, "#ffd9f4", bevel=0.003)


def plate(m, r=0.092):
    m.lathe([(r * 0.6, 0), (r, 0.012), (r * 0.98, 0.016), (r * 0.7, 0.007), (r * 0.66, 0.009), (0, 0.007)], "#ffffff", sides=26)
    m.tube(
        [(r * 0.84 * math.cos(a), r * 0.84 * math.sin(a), 0.0125) for a in (math.tau * k / 26 for k in range(27))],
        0.0018,
        "#b9b4cc",
        sides=4,
    )


def round_seat(m):
    """A deep padded bench around a table, open toward -Y. Its back is lowest behind the table, where the viewer looks over it."""
    first, last, count = -36.0, 216.0, 60
    loops = []
    for k in range(count + 1):
        t = k / count
        a = math.radians(first + (last - first) * t)
        end = max(0, abs(2 * t - 1) - 0.62) / 0.38
        high = 0.3 + 0.15 * end * end * (3 - 2 * end)
        ring = [
            (0.745, 0),
            (0.75, high - 0.05),
            (0.74, high - 0.014),
            (0.71, high),
            (0.665, high - 0.006),
            (0.632, high - 0.04),
            (0.605, 0.21),
            (0.59, 0.155),
            (0.54, 0.152),
            (0.45, 0.152),
            (0.41, 0.138),
            (0.392, 0.1),
            (0.4, 0),
        ]
        near = min(k, count - k)
        share = (0.72, 0.93)[near] if near < 2 else 1  # round at its ends
        ring = [(0.6 + (r - 0.6) * share, 0.12 + (z - 0.12) * share if z else 0) for r, z in ring]
        loops.append([(r * math.cos(a), r * math.sin(a), z) for r, z in ring])

    def rows_of(k):
        """From the top of its back down, over the seat and to its edge, as (how far out, how high)."""
        return [(math.hypot(x, y), z) for x, y, z in loops[k][3:12]]

    def cloth(p):
        """Darker down between the seat and the back, and below the seat."""
        r = math.hypot(p.x, p.y)
        if r > 0.7:
            return mixed(GREEN, GREEN_LIGHT, (p.z - 0.2) * 6)
        if p.z < 0.13:
            return "#5a642c"
        return mixed(GREEN_LIGHT, "#d2dc8c", 0.3) if r < 0.56 else mixed(GREEN_DARK, GREEN_LIGHT, (p.z - 0.16) * 6)

    m.loft([ring[::-1] for ring in loops], cloth, blend=True, smooth=True)
    ways = [math.radians(first + (last - first) * k / 60) for k in range(3, 58)]
    m.tube([(0.722 * math.cos(a), 0.722 * math.sin(a), loops[k + 3][3][2] - 0.002) for k, a in enumerate(ways)], 0.011, "#ccd88c", sides=6)
    m.tube([(0.552 * math.cos(a), 0.552 * math.sin(a), 0.153) for a in ways], 0.007, GREEN_DARK, sides=5)
    for k in range(6, 60, 8):  # seams between its cushions
        a = math.radians(first + (last - first) * k / count)
        m.tube([(r * math.cos(a), r * math.sin(a), z + 0.001) for r, z in rows_of(k)], 0.006, GREEN_DARK, sides=4)


def umbrella(m):
    """A dome of blue-green glass with slots in it, on a pole."""
    r = DOME

    def place(x, y):
        far = min(1, math.hypot(x, y) / r)
        return x, y, 0.25 * (1 - far**2.3)

    slots = []
    for k in range(8):
        a = math.tau * (k + 0.5) / 8
        along, side = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        ends = [(0.24 - 0.02 * math.sin(t), 0.02 * math.cos(t)) for t in (math.pi * i / 6 for i in range(7))]
        ends += [(0.355 + 0.026 * math.sin(t), -0.026 * math.cos(t)) for t in (math.pi * i / 6 for i in range(7))]
        slots.append([(p * along[0] + q * side[0], p * along[1] + q * side[1]) for p, q in ends][::-1])
    m.painted(ellipse(r, r, 48), [(slot, None) for slot in slots], TEAL, place, 0.06, material="glass", smooth=True)
    for slot in slots:
        m.tube([place(*p) for p in closed(slot)], 0.0045, TEAL_DARK, sides=4)
    for far, thick, color in ((r, 0.011, TEAL_DARK), (0.17, 0.006, TEAL_EDGE)):
        m.tube([place(far * math.cos(a), far * math.sin(a)) for a in (math.tau * k / 48 for k in range(49))], thick, color, sides=6)


def booth(m):
    round_seat(m)
    for _ in f.around(m, 0.48, (95, 265)):
        m.spot("drink", z=f.SEAT + 0.012)
    top = f.TABLE + 0.01
    folds = [math.tau * k / 72 for k in range(72)]
    cloth = [
        [((r + wave * math.sin(12 * a)) * math.cos(a), (r + wave * math.sin(12 * a)) * math.sin(a), z) for a in folds]
        for r, wave, z in ((0.3, 0.011, 0.012), (0.304, 0.008, 0.12), (0.31, 0.003, top - 0.03), (0.306, 0, top - 0.008), (0.295, 0, top))
    ]
    m.loft(cloth, lambda face: "#f3efe8" if face.normal.z > 0.6 else "#b7afc0", smooth=True)
    with m.at(z=top):
        for x, y in ((-0.17, -0.06), (0.17, 0.0)):
            with m.at(x, y):
                plate(m)
        for x, y in ((0.04, 0.2), (-0.09, -0.21)):
            with m.at(x, y):
                drink(m)
        m.cyl(0.03, 0.012, "#a9aebc", sides=14)
        m.cyl(0.015, DOME_AT + 0.33 - top, "#e9ecf4", sides=10, smooth=True)
    with m.at(z=DOME_AT - 0.12):  # to open it with
        m.lathe([(0.02, 0), (0.028, 0.008), (0.028, 0.045), (0.02, 0.053)], TEAL_DARK, sides=12)
        m.tube([(0, 0, 0.026), (0.07, -0.02, 0.026), (0.075, -0.022, 0.05)], 0.008, TEAL_DARK, sides=6)
    with m.at(z=DOME_AT):
        umbrella(m)
        with m.at(z=0.245):
            m.lathe([(0.04, 0), (0.026, 0.02), (0.02, 0.07), (0.024, 0.08), (0, 0.1)], "#d8dce8", sides=12)


JUG = (-1.41, -1.93)
"""Where something to drink stands on the wall round the booths."""


def wall_high(x, y):
    """How high the wall round the booths is: it comes down toward the viewer like a wave, but for a level place at its left end."""
    t = max(0.0, min(1.0, (y + 2.1) / 1.25))
    slope = 0.055 + 0.29 * t * t * (3 - 2 * t)
    level = max(0.0, min(1.0, 1.8 - math.dist((x, y), JUG) / 0.2))
    return slope + (0.11 - slope) * level * level * (3 - 2 * level)


def violet_wall(m):
    """It sweeps round both booths, whose backs stand out of it, and down to the front in bands from pale to deep violet, with waves of
    blue and green at its foot."""
    near = 0.735
    (ax, ay), (bx, by) = BOOTHS
    front = [(-1.4, -1.28), (-1.47, -1.5), (-1.6, -1.72), (-1.66, -1.95), (-1.52, -2.12), (-1.25, -2.12), (-1.0, -2.12), (-0.6, -2.18)]
    front += [(-0.15, -2.08), (0.225, -1.94), (0.6, -2.08), (1.05, -2.18), (1.5, -2.09), (1.78, -1.86), (1.86, -1.5), (1.9, -1.1)]
    outline = line_of(front, 90)
    outline += [(bx + near * math.cos(a), by + near * math.sin(a)) for a in (math.radians(22 - 224 * k / 40) for k in range(41))]
    outline += [(ax + near * math.cos(a), ay + near * math.sin(a)) for a in (math.radians(22 - 224 * k / 40) for k in range(41))]

    def band(y, high, shift):
        """All that lies before a wavy line."""
        line = [(x, y + high * math.sin(x * 2.6 + shift)) for x in (-1.8 + 3.8 * k / 40 for k in range(41))]
        return [(-1.8, -2.4), (2.0, -2.4), *line[::-1]]

    def wave(x, wide, high, low=-2.4):
        return [(x - wide, low), (x + wide, low), *((x + wide * math.cos(a), -2.2 + high * math.sin(a)) for a in ellipse_ways)]

    ellipse_ways = [math.pi * k / 16 for k in range(17)]
    patches = [(band(y, 0.035, k * 0.8), VIOLETS[k + 1]) for k, y in enumerate((-1.06, -1.36, -1.66, -1.92))]
    for x, wide, high in ((-0.98, 0.52, 0.34), (0.36, 0.56, 0.4), (1.62, 0.5, 0.36)):
        patches += [(wave(x, wide, high), "#5a93dc"), (wave(x + 0.04, wide * 0.84, high * 0.82), "#38b2cc")]
        patches += [(wave(x + 0.2, wide * 0.5, high * 0.66), "#74dcb0")]
    m.painted(outline, patches, VIOLETS[0], lambda x, y: (x, y, wall_high(x, y)), 0.07, smooth=True)
    around = closed(outline)
    m.sheet([[(x, y, z) for x, y in around] for z in (LOW, 0.0)] + [[(x, y, wall_high(x, y)) for x, y in around]], VIOLETS[3], smooth=True)
    m.tube([(x, y, wall_high(x, y)) for x, y in outline[:90]], 0.014, VIOLETS[1], sides=6)
    with m.at(*JUG, 0.11):  # something to drink, for whoever sits down
        m.lathe([(0.06, 0), (0.07, 0.1), (0, 0.1)], PINK, sides=18)
        m.lathe([(0.064, 0), (0.075, 0.11), (0.056, 0.16), (0.066, 0.19)], "#ffe8fa", sides=20, open_ends=(False, True), material="glass")
        m.tube(bent([(0.06, 0, 0.16), (0.125, 0, 0.15), (0.12, 0, 0.05), (0.072, 0, 0.045)], 0.03, 4), 0.009, "#e4dcee", sides=7)
        with m.at(-0.1, -0.09):
            drink(m)


# --- the bar on the left ---


def cushion(m, w, d, h, color):
    m.box(
        w,
        d,
        h,
        lambda face: mixed(color, "#e0ec9c", 0.22) if face.normal.z > 0.8 else mixed(color, "#39421a", 0.3 if face.normal.z < 0.2 else 0),
        bevel=h * 0.38,
    )


def bar(m):
    """Cushions before and behind a long wooden counter with an edge of glass, with crosswise beams to lean on at the back."""
    line = line_of([(-2.75, 1.5), (-2.2, 1.49), (-1.6, 1.49), (-1.2, 1.55), (-0.98, 1.7), (-0.94, 1.88), (-0.98, 2.0)], 34)
    body = [*line, (-2.75, 2.0)]
    m.loft([[(x, y, z) for x, y in points] for points, z in ((inset(body, 0.03), 0), (inset(body, 0.03), 0.145))], BASE)
    m.loft(
        [
            [(x, y, z) for x, y in points]
            for points, z in ((inset(body, 0.008), 0.145), (body, 0.155), (body, 0.215), (inset(body, 0.01), 0.225))
        ],
        lambda face: WOOD if face.normal.z > 0.6 else mixed(WOOD, "#3a1c10", 0.35),
    )
    for back, color in ((0.045, TEAL_DARK), (0.02, TEAL)):  # a thick pane has two faces
        m.sheet([[(x, y + back, z) for x, y in line] for z in (0.225, 0.315)], color, material="glass", smooth=True)
    swept(
        m,
        [(x, y + 0.02) for x, y in line[::-1]],
        [(0.022, 0.315), (0.022, 0.34), (-0.022, 0.34), (-0.022, 0.315)],
        lambda face: mixed(WOOD, "#ffd9a0", 0.25) if face.normal.z > 0.6 else mixed(WOOD, "#3a1c10", 0.3),
    )
    for k in range(4):
        with m.at(-2.52 + k * 0.4, 1.74, 0.222, turn=(k % 2) * 3 - 1.5):
            cushion(m, 0.385, 0.3, 0.075, (GREEN, GREEN_LIGHT)[k % 2])
    for k, (wide, high) in enumerate(((0.42, 0.62), (0.36, 0.44), (0.42, 0.62), (0.34, 0.44))):  # the beams
        with m.at(-2.52 + k * 0.4, 1.96, 0.2):
            for s in (-1, 1):
                with m.at(s * (wide / 2 - 0.05), 0, lean=s * 0.8):
                    m.box(0.085, 0.075, high, mixed(OAK, "#f4d48c", 0.3 * (s > 0)), bevel=0.013)
            for z in (high * 0.45, high * 0.78):
                with m.at(0, -0.008, z, lean=(-1) ** k * 1.5):
                    m.box(wide - 0.04, 0.06, 0.07, mixed(OAK, "#7a4c1c", 0.15), bevel=0.012)
    with m.at(-1.98, 1.24):  # the bench before it
        m.box(1.62, 0.27, 0.075, mixed(BASE, "#1c2a34", 0.25), bevel=0.01)
        for k in range(4):
            with m.at(-0.6 + k * 0.4, 0, 0.07):
                cushion(m, 0.392, 0.32, 0.075, (GREEN_LIGHT, GREEN)[k % 2])
            m.spot("sit", -0.6 + k * 0.4, -0.03, 0.14)


def hedge(m):
    """A dense band in violet troughs along the back, which goes on behind the sofas."""
    for x, wide in ((-1.62, 2.2), (1.08, 3.2)):
        with m.at(x, 2.32):
            m.box(wide, 0.26, 0.2, "#7c6c98", bevel=0.012)
            with m.at(z=0.19):
                m.box(wide + 0.06, 0.3, 0.03, "#9686b0", bevel=0.01)
    colors = ("#4a9f78", "#ccf9ba")
    places = [
        ((-2.62 + 0.36 * k, 2.32 + 0.03 * (-1) ** k, 0.5 + 0.04 * math.sin(k * 2.3)), (0.56, 0.36, 0.66 + 0.1 * math.sin(k * 1.7)))
        for k in range(7)
    ]
    plants.clumps(m, places, colors, seed=1, leaf=0.074)
    puffs = [
        ((x, 2.34, 0.38 + 0.03 * math.sin(x * 9)), (wide, 0.3, 0.46)) for x, wide in ((-0.06, 0.46), (1.075, 0.5), (2.16, 0.5), (2.5, 0.46))
    ]
    plants.clumps(m, puffs, colors, seed=20, leaf=0.074)


# --- the round roof and the lift ---


def roof_loop(out, count=96):
    """A line around the round roof, so far in from its edge."""
    return [
        (ROOF["x"] + (ROOF["wide"] - out) * math.cos(a), ROOF["y"] + (ROOF["deep"] - out) * math.sin(a))
        for a in (math.tau * k / count for k in range(count))
    ]


def round_roof(m):
    """A broad smooth ring on walls of stone, with a band of light all round on both sides and lamps in it."""
    low, wide = ROOF["low"], ROOF["ring"]
    skin = ((0.05, low), (0.012, low + 0.02), (0.0, low + 0.05), (0.02, low + 0.055))
    rings(m, [(roof_loop(out), z) for out, z in skin], SLATE_DARK, smooth=True)
    rings(m, ((roof_loop(0.02), low + 0.055), (roof_loop(0.02), low + 0.135)), LIT, material="glow")
    top = (
        (0.02, low + 0.135),
        (-0.012, low + 0.14),
        (-0.012, low + 0.2),
        (0.012, low + 0.222),
        (0.09, low + 0.232),
        (wide - 0.09, low + 0.232),
        (wide - 0.012, low + 0.222),
        (wide + 0.012, low + 0.2),
        (wide + 0.012, low + 0.14),
        (wide - 0.02, low + 0.135),
    )
    rings(m, [(roof_loop(out), z) for out, z in top], lambda face: SLATE_LIGHT if face.normal.z > 0.8 else SLATE, smooth=True)
    rings(m, ((roof_loop(wide - 0.02), low + 0.135), (roof_loop(wide - 0.02), low + 0.055)), LIT, material="glow")
    m.seen_from_below = True
    rings(
        m,
        [(roof_loop(out), z) for out, z in ((wide - 0.02, low + 0.055), (wide, low + 0.05), (wide - 0.05, low), (0.05, low))],
        SLATE_DARK,
        smooth=True,
    )
    for out in (0.09, wide - 0.09):  # seams
        rings(m, ((roof_loop(out), low + 0.234), (roof_loop(out + 0.012), low + 0.234)), SLATE)
    for k in range(13):
        a = math.tau * (k + 0.35) / 13
        x, y = (ROOF["x"] + (ROOF["wide"] - wide / 2) * math.cos(a), ROOF["y"] + (ROOF["deep"] - wide / 2) * math.sin(a))
        for z, over in ((low + 0.23, False), (low + 0.002, True)):
            with m.at(x, y, z, tilt=180 if over else 0):
                m.lathe([(0.105, 0), (0.1, 0.014), (0.08, 0.016), (0.074, 0.006)], SLATE_DARK, sides=22, open_ends=(True, True))
                with m.at(z=0.004):
                    m.cyl(0.076, 0.003, "#f2fffa", sides=20, material="glow")
        if y < ROOF["y"]:
            m.lamp(x, y, low - 0.1, color="#e8fff0", strength=0.45, reach=1.6)


def fire_bowl(m):
    """A black bowl on a wall that faces -Y, with warm light in it."""
    with m.at(0, -0.02, 0.0):
        m.box(0.06, 0.06, 0.08, SLATE_DARK, bevel=0.01)
    with m.at(0, -0.13):
        m.lathe(
            [(0.02, -0.02), (0.075, 0.012), (0.12, 0.07), (0.138, 0.13), (0.146, 0.142), (0.13, 0.142), (0.118, 0.12)],
            lambda face: "#5a5862" if face.normal.z > 0.2 else "#3a3842",
            sides=24,
            open_ends=(False, True),
        )
        with m.at(z=0.112):
            m.cyl(0.122, 0.004, "#ffdf9a", sides=20, material="glow")
        m.lamp(0, -0.02, 0.24, color="#ffd08a", strength=1.0, reach=0.95)


def stone_wall(m, w, h, rows, seed, deep=0.16):
    """Large rough stones, each a little different, facing -Y, with the same on its top edge."""
    with m.at(0, deep / 2):
        m.box(w, deep, h, MORTAR)
    with m.at(0, 0.004):
        masonry(m, [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], rows, STONES, seed, depth=0.055, gap=0.016)


def lift_and_walls(m):
    with m.at(LIFT["x"], LIFT["y"], turn=LIFT["turn"]):
        golden_lift(m, "#8a8fd0", SLATE_DARK, (HALF + 0.26, -0.03, 0.55), (0.8, 0.34))
        m.way_to("hotel", 0, -0.12, 0.62)
        m.aisle((0, 0.44, 0), (0, -0.4, 0))
        # The tower around it, of the same stones.
        half, deep = HALF + 0.19, 0.72
        for s in (-1, 1):
            with m.at(s * half, 0.02 + deep / 2, turn=s * 90):
                stone_wall(m, deep, HIGH + 0.16, 4, 5 + s, 0.07)
        with m.at(0, deep + 0.02, turn=180):
            stone_wall(m, 2 * half, HIGH + 0.16, 4, 9, 0.07)
        with m.at(0, deep / 2 + 0.05, HIGH + 0.15):
            m.box(2 * half + 0.08, deep, 0.03, MORTAR)
            with m.at(z=0.028, tilt=-90):
                masonry(
                    m, [(-half - 0.05, -0.37), (half + 0.05, -0.37), (half + 0.05, 0.37), (-half - 0.05, 0.37)], 3, STONES, 4, 0.03, 0.016
                )
    top = ROOF["low"] + 0.01
    with m.at(-3.02, 1.52, turn=90):
        stone_wall(m, 1.36, top, 5, 2)
        with m.at(0.1, -0.045, 0.98):
            fire_bowl(m)
    with m.at(-2.86, 2.12):
        stone_wall(m, 0.36, top, 5, 7)
    with m.at(*PILLAR):
        for k in range(4):
            with m.at(turn=90 * k), m.at(0, -0.16):
                stone_wall(m, 0.4 if k % 2 == 0 else 0.3, top, 5, 11 + k, 0.1)
        with m.at(0, -0.21, 0.96):
            fire_bowl(m)
    with m.at(-1.62, 1.34, 0.96):  # the sign to the food, which hangs from the roof
        for x in (-0.07, 0.07):
            m.tube([(x, 0.03, 0.26), (x, 0.03, ROOF["low"] - 0.95)], 0.022, SLATE, sides=8)
        shape = [
            (0, -0.2),
            (0.24, 0.03),
            (0.165, 0.03),
            (0.16, 0.24),
            (0.13, 0.27),
            (-0.13, 0.27),
            (-0.16, 0.24),
            (-0.165, 0.03),
            (-0.24, 0.03),
        ]
        for grow, y, thick, color in ((1.08, 0.0, 0.055, "#b58ac0"), (1.0, -0.012, 0.03, "#874870")):
            with m.at(0, y):
                m.slab([(x * grow, 0.03 + (z - 0.03) * grow) for x, z in shape], thick, color, back_face=True)
        with m.at(0, -0.012, 0.09):  # a bowl that steams
            patch(m, [(-0.085, 0.045), (-0.05, -0.02), (0.05, -0.02), (0.085, 0.045)], "#bfe8fa", thick=0.01)
            patch(m, ellipse(0.09, 0.022, 20, 0, 0.05), "#26384e", thick=0.013)
            for x in (-0.035, 0, 0.035):
                m.tube([(x + 0.009 * math.sin(k * 0.7), -0.012, 0.075 + 0.006 * k) for k in range(13)], 0.005, "#e4f6ff", sides=5)


# --- the desk ---


def sweets(m):
    """A black bowl of them."""
    m.lathe([(0.035, 0), (0.05, 0.004), (0.082, 0.045), (0.088, 0.06), (0.08, 0.06), (0.07, 0.036), (0, 0.034)], "#3a3842", sides=22)
    luck = Random(8)
    for k in range(19):
        far = 0.062 * math.sqrt((k + 0.5) / 19)
        with m.at(far * math.cos(k * 2.4), far * math.sin(k * 2.4), 0.052 - far * 0.1, turn=k * 50):
            color = ("#e8405a", "#f6c23a", "#5cc46a", "#f29ad8", "#6aa8ee", "#fff4e8")[luck.randrange(6)]
            m.ball(0.0145, color, scale=(1.2, 0.9, 0.9), sides=8)


def till(m):
    """A big screen that leans back, facing -Y."""
    m.box(0.3, 0.24, 0.03, "#33323c", bevel=0.01)
    with m.at(0, 0.0, 0.03):
        side = [(-0.1, 0), (0.1, 0), (0.1, 0.15), (0.06, 0.165)]
        m.loft([[(x, y, z) for y, z in side] for x in (-0.14, 0.14)], "#4c4a56")
    with m.at(0, -0.105, 0.036, tilt=-43):
        m.box(0.3, 0.03, 0.225, "#2c2b34", bevel=0.01)
        with m.at(0, -0.017, 0.02):
            m.box(0.25, 0.004, 0.18, "#a9c4e8", material="glow")
            for x, z, w, h, color in (
                (-0.06, 0.1, 0.1, 0.06, "#e8f4ff"),
                (0.06, 0.1, 0.09, 0.06, "#7f93cc"),
                (-0.06, 0.02, 0.1, 0.06, "#7ed0c8"),
                (0.06, 0.02, 0.09, 0.06, "#c9b4ea"),
            ):
                with m.at(x, -0.003, z):
                    m.box(w, 0.003, h, color, material="glow")


def printer(m):
    """Small, with blue keys and paper that comes out of it."""
    m.loft(
        [[(x, y, z) for y, z in ((-0.085, 0), (0.075, 0), (0.075, 0.09), (0.02, 0.09), (-0.085, 0.035))] for x in (-0.065, 0.065)],
        "#4a4954",
    )
    slope = math.degrees(math.atan2(0.055, 0.105))
    with m.at(0, -0.034, 0.064, tilt=slope):
        for k in range(9):
            with m.at((k % 3 - 1) * 0.034, (k // 3 - 1) * 0.03, 0):
                m.box(0.026, 0.022, 0.01, "#3f86d8" if k else "#e05a4a", bevel=0.003)
    m.sheet(
        [[(x, 0.05 + dy, 0.09 + dz) for x in (-0.04, 0.04)] for dy, dz in ((0, 0), (0.0, 0.03), (0.012, 0.06), (0.036, 0.08))], "#fbfaf4"
    )
    m.sheet(
        [[(x, 0.051 + dy, 0.09 + dz) for x in (0.04, -0.04)] for dy, dz in ((0, 0), (0.0, 0.03), (0.012, 0.06), (0.036, 0.08))], "#d9d6cc"
    )


def desk(m):
    line = line_of([(-2.4, -1.42), (-2.22, -1.27), (-2.12, -1.0), (-2.2, -0.72), (-2.44, -0.53)], 20)
    c.counter_along(m, line, 0.3, WOOD, BASE, plinth="#35505c", ribs=0.12)
    for x, y in (line[0], line[-1]):  # round ends
        with m.at(x, y):
            m.lathe([(0.115, 0), (0.115, 0.045), (0.13, 0.05), (0.13, 0.3), (0, 0.3)], BASE, sides=24)
            with m.at(z=0.312):
                m.lathe(
                    [(0.17, 0), (0.182, 0.008), (0.182, 0.036), (0.17, 0.0475), (0, 0.0475)],
                    lambda face: WOOD if face.normal.z > 0.9 else mixed(WOOD, "#3a1c10", 0.3),
                    sides=28,
                )
    with m.at(z=0.362):
        with m.at(-2.17, -1.19, turn=-70):
            till(m)
        with m.at(-2.13, -0.87, turn=-88):
            printer(m)
        with m.at(-2.36, -0.58):
            sweets(m)
        with m.at(-2.42, -1.43):
            for x, y in ((0, 0), (0.08, 0.05)):
                with m.at(x, y):
                    drink(m)
    d.staff(m, -2.52, -0.98, turn=90)
    with m.at(-2.84, -0.98):
        m.box(0.3, 0.56, 0.014, "#7f84c4", bevel=0.006)
        with m.at(z=0.0135):
            f.flat(m, 0.2, 0.44, "#b9bcea")
    for y in (-0.76, -1.12):
        m.spot("order", -1.7, y, turn=-90)


# --- around the pool ---


def lounger(m):
    """A soft blue sofa for dozing, with a high back that says so."""
    with m.at(0, 0.23, 0.1):
        arch = [(0.42 * math.cos(a), 0.44 + 0.12 * math.sin(a)) for a in (math.pi * k / 6 for k in range(7))]
        crown = [(0.2 * math.cos(a), 0.55 + 0.14 * math.sin(a)) for a in (math.pi * k / 12 for k in range(13))]
        shape = [(-0.42, 0), (0.42, 0), arch[0], arch[1], *crown, arch[-2], arch[-1]]
        m.slab(shape, 0.06, "#7cc4a8", back_face=True)
        with m.at(y=-0.0015):  # of small faces, so that the shade of the cushions stays by them
            m.painted(shape, (), "#7cc4a8", lambda x, z: (x, 0, z), 0.07)
        m.tube([(x, 0.0, z) for x, z in shape[1:]] + [(-0.42, 0, 0)], 0.013, "#a4e0c4", sides=7)
        for x, z, size in ((-0.09, 0.59, 0.12), (0.04, 0.53, 0.095), (0.14, 0.485, 0.07)):
            with m.at(x, -0.008, z):
                m.text("Z", size, "#2a5a58", depth=0.01)
    for x, y in itertools.product((-0.34, 0.34), (-0.15, 0.14)):
        with m.at(x, y):
            m.cyl(0.028, 0.05, "#8a5228", top=0.036, sides=12)
    with m.at(z=0.04):
        m.box(0.8, 0.38, 0.07, BLUE_DARK, bevel=0.02)

    def cloth(face):
        return mixed(BLUE, BLUE_LIGHT, 0.75) if face.normal.z > 0.75 else mixed(BLUE, BLUE_LIGHT, 0.2) if face.normal.z > 0.3 else BLUE

    for x, w in ((-0.19, 0.38), (0.19, 0.36)):
        with m.at(x, -0.03, 0.085):
            m.box(w - 0.006, 0.36, 0.07, cloth, bevel=0.026)
        with m.at(x, 0.14, 0.13, tilt=-10):
            m.box(w - 0.01, 0.12, 0.17, cloth, bevel=0.036)
            with m.at(z=0.155):
                m.box(w - 0.02, 0.11, 0.15, cloth, bevel=0.04)
        m.spot("sleep", x, -0.04, f.SEAT)
    for s in (-1, 1):  # arms like bolsters
        loops = []
        for y, r in ((-0.235, 0.6), (-0.225, 0.88), (-0.2, 1), (0.14, 1), (0.2, 0.8)):
            around = [(0.058 * math.cos(a), 0.19 + 0.062 * math.sin(a)) for a in (math.radians(-40 + 260 * k / 12) for k in range(13))]
            loops.append(
                [(s * 0.425 + x * r, y, 0.04 if z is None else 0.19 + (z - 0.19) * r) for x, z in [(0.046, None), *around, (-0.046, None)]]
            )
        m.loft(loops[::-1], cloth, smooth=True)


def side_table(m, with_drink=True):
    m.box(0.22, 0.28, 0.2, lambda face: BASE if face.normal.y < -0.5 else mixed(BASE, "#1c2a34", 0.25), bevel=0.008)
    with m.at(z=0.2):
        m.box(0.27, 0.33, 0.045, lambda face: WOOD if face.normal.z > 0.6 else mixed(WOOD, "#3a1c10", 0.3), bevel=0.01)
        if with_drink:
            with m.at(-0.03, 0.02, 0.045):
                drink(m)


def folded_towel(m, w, deep, color):
    """Folded twice, its rounded fold in front."""
    for k in range(2):
        with m.at(0, 0.008 * k, 0.026 * k):
            m.box(w - 0.012 * k, deep - 0.01 * k, 0.028, mixed(color, "#c890b8", 0.12 + 0.1 * k), bevel=0.012)


def around_pool(m):
    for x in (0.55, 1.6):
        with m.at(x, 1.9):
            lounger(m)
    for x in (-0.02, 1.075, 2.13):
        with m.at(x, 1.95):
            side_table(m, x > 0)
    with m.at(-0.02, 1.95, 0.245):  # a pane beside the way in from the bar
        m.box(0.02, 0.3, 0.16, TEAL_EDGE, material="glass")
        with m.at(z=0.16):
            m.box(0.03, 0.32, 0.018, TEAL_DARK, bevel=0.005)
    rail = [(-0.24, 1.56, 0), (-0.24, 1.56, 0.29), (0.02, 1.52, 0.29), (0.02, 1.52, 0)]
    m.tube(bent(rail, 0.09, 6), 0.027, STEEL, sides=12)
    for x, y in ((-0.24, 1.56), (0.02, 1.52)):
        with m.at(x, y):
            m.lathe([(0.05, 0), (0.05, 0.035), (0.034, 0.045)], "#33323c", sides=16, open_ends=(False, True))
    with m.at(2.88, 1.52, turn=-8):
        m.box(0.4, 0.3, 0.25, lambda face: BASE if face.normal.y < -0.5 else mixed(BASE, "#1c2a34", 0.25), bevel=0.01)
        with m.at(z=0.25):
            m.box(0.46, 0.36, 0.05, lambda face: WOOD if face.normal.z > 0.6 else mixed(WOOD, "#3a1c10", 0.3), bevel=0.012)
            for k in range(4):
                with m.at(0.01 * math.sin(k * 2), 0, 0.05 + k * 0.054, turn=k * 6 - 9):
                    folded_towel(m, 0.31, 0.22, (PLUM, PLUM_DARK)[k % 2])
    with m.at(-0.52, 0.04, turn=-38):  # a low wall of glass bricks with a towel over it
        luck = Random(5)
        for i, j in itertools.product(range(5), range(3)):
            with m.at(-0.2 + i * 0.1, 0, 0.004 + j * 0.092):
                m.box(0.097, 0.13, 0.089, mixed("#5cb8a4", "#a4ecd8", luck.random()), bevel=0.01)
        rows = []
        for y, z in (
            (-0.085, 0.07),
            (-0.082, 0.16),
            (-0.078, 0.268),
            (-0.05, 0.292),
            (0, 0.296),
            (0.05, 0.292),
            (0.078, 0.268),
            (0.082, 0.12),
        ):
            rows.append(
                [
                    (-0.08 + 0.2 * k / 8 + 0.01 * math.sin(z * 14), y + 0.006 * math.sin(k * 1.9), z + 0.004 * math.sin(k * 2.3))
                    for k in range(9)
                ]
            )
        m.sheet(rows, lambda p: mixed(PLUM_DARK, "#94508a", 0.3 + 1.6 * (p.z - 0.05)), blend=True, smooth=True)


def railing(m):
    """A low lilac wall with panes on it, round at the corner."""
    profile = [(0.055, 0), (0.055, 0.17), (0.04, 0.185), (-0.04, 0.185), (-0.055, 0.17), (-0.055, 0)]
    corner = [(x, y) for x, y, _ in arc(2.68, 1.7, 0.46, 0.45, 80, 0, 9)]
    for line in (
        [(-0.36, 2.15), (0.6, 2.15), (1.7, 2.15), (2.6, 2.15), *corner, (3.14, 1.0), (3.14, 0.2), (3.14, -0.7), (3.14, -1.55)],
        [(-3.14, -1.55), (-3.14, -1.0), (-3.14, -0.45)],
    ):
        rail(m, line, profile)


def rail(m, line, profile):
    swept(m, line, profile, lambda face: "#b7a6c8" if face.normal.z > 0.5 else mixed(LILAC, "#5a4a70", 0.12))
    m.sheet([[(x, y, z) for x, y in line] for z in (0.185, 0.4)], TEAL, material="glass")
    m.tube([(x, y, 0.4) for x, y in line], 0.012, TEAL_EDGE, sides=7)
    gone = 0.7  # since the last post
    for (ax, ay), (bx, by) in itertools.pairwise(line):
        if gone >= 0.7:
            m.tube([(ax, ay, 0.18), (ax, ay, 0.41)], 0.011, TEAL_DARK, sides=6)
            gone = 0.0
        gone += math.hypot(bx - ax, by - ay)


# --- the cannon and its cloud ---


def barrel(m):
    """From the floor of its platform up, in the sizes as over the ground."""
    dark, light = "#55535c", "#a9a7ae"
    body = [
        (0.25, 0.07),
        (0.252, 0.1),
        (0.235, 0.112),
        (0.215, 0.118),
        (0.232, 0.17),
        (0.262, 0.25),
        (0.27, 0.32),
        (0.255, 0.39),
        (0.215, 0.45),
        (0.17, 0.49),
        (0.158, 0.52),
        (0.158, 0.6),
        (0.17, 0.615),
        (0.198, 0.63),
        (0.206, 0.65),
        (0.206, 0.71),
        (0.198, MOUTH - 0.01),
        (0.186, MOUTH),
        (0.16, MOUTH),
        (0.15, MOUTH - 0.012),
    ]
    m.lathe(
        body,
        lambda p: mixed(dark, light, 0.25 + 0.5 * (p.z - 0.1) / 0.6 + 0.14 * math.sin(6 * math.atan2(p.y, p.x) + 2)),
        sides=32,
        blend=True,
        open_ends=(True, True),
    )
    around = [math.tau * k / 36 for k in range(36)]
    rings(
        m,
        [
            ([(far * math.cos(a), far * math.sin(a)) for a in around], z)
            for far, z in ((0.151, MOUTH - 0.01), (0.146, MOUTH - 0.06), (0.146, 0.5))
        ],
        lambda p: mixed("#0e0d12", "#4a4852", (p.z - MOUTH + 0.2) / 0.2),
        blend=True,
    )
    with m.at(z=0.5):
        m.cyl(0.147, 0.004, "#0b0a0f", sides=24)
    colors = ("#e8452c", "#f59a22", "#ffe03a", "#6cc43c")
    for k in range(20):  # the band round its neck, in steps from red to green and back
        a = math.radians(-165 + 18 * (k - 0.5))
        tone = min(3, min(k, 20 - k) / 7 * 3)
        color = mixed(colors[int(min(2, tone))], colors[int(min(2, tone)) + 1], tone - int(min(2, tone)))
        steps = [a + math.radians(18) * i / 3 for i in range(4)]
        m.sheet(
            [
                [(far * math.cos(t), far * math.sin(t), z) for t in steps]
                for far, z in ((0.159, 0.522), (0.169, 0.53), (0.169, 0.592), (0.159, 0.6))
            ],
            color,
        )

    def out(z):
        """How far out its belly is at some height."""
        return next(a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in itertools.pairwise(body) if a[1] <= z <= b[1])

    for k in range(20):  # and a broader one round its belly
        a = math.radians(-165 + 18 * (k - 0.5))
        tone = min(3, min(k, 20 - k) / 7 * 3)
        steps = [a + math.radians(18) * i / 2 for i in range(3)]
        rows = [(out(0.17), 0.17), (out(0.172) + 0.014, 0.174), (out(0.235) + 0.014, 0.235), (out(0.3) + 0.013, 0.296), (out(0.3), 0.3)]
        color = mixed(colors[int(min(2, tone))], colors[int(min(2, tone)) + 1], tone - int(min(2, tone)))
        m.sheet([[(far * math.cos(t), far * math.sin(t), z) for t in steps] for far, z in rows], color)
    for k in range(18):  # bolts round its foot and its mouth
        a = math.tau * (k + 0.5) / 18
        for far, z in ((0.248, 0.096), (0.206, 0.68)):
            if z < 0.5 or k % 2:
                with m.at(far * math.cos(a), far * math.sin(a), z):
                    m.ball(0.0135, light, sides=6)
    for a in (-12, 74, 128, -62):  # clamps, clear of where the pet lives and lands
        with m.at(turn=a):
            arm = [(0.3, 0.07), (0.345, 0.07), (0.345, 0.16), (0.325, 0.3), (0.29, 0.35), (0.262, 0.34), (0.285, 0.28), (0.29, 0.17)]
            m.loft([[(x, y, z) for x, z in arm] for y in (0.045, -0.045)], lambda face: light if face.normal.z > 0.4 else dark)
            with m.at(0.325, 0, 0.25), m.at(lean=80):
                m.lathe([(0.032, 0), (0.032, 0.02), (0.022, 0.026), (0.018, 0.05), (0, 0.052)], "#c4c2ca", sides=12)
            with m.at(0.33, 0, 0.066):
                m.box(0.09, 0.13, 0.03, dark, bevel=0.006)
    with m.at(turn=-24), m.at(0, -0.285, 0.2, tilt=-4):  # the medal
        shield = [
            (-0.075, 0.05),
            (-0.05, 0.0),
            (0, -0.02),
            (0.05, 0.0),
            (0.075, 0.05),
            (0.078, 0.15),
            (0.05, 0.165),
            (0, 0.18),
            (-0.05, 0.165),
            (-0.078, 0.15),
        ]
        for grow, y, color in ((1.0, 0.0, "#b8601c"), (0.84, -0.014, "#f29a34")):
            with m.at(0, y):
                m.slab([(x * grow, 0.08 + (z - 0.08) * grow) for x, z in shield], 0.03, color, back_face=True)
        with m.at(0, -0.014, 0.09, tilt=90):
            f.star(m, 0.05, "#ffd95a", 0.012)
        ribbon_ = [(-0.09, -0.005), (-0.04, -0.03), (0.04, -0.03), (0.09, -0.005), (0.09, 0.025), (0.04, 0.0), (-0.04, 0.0), (-0.09, 0.025)]
        with m.at(0, -0.02, 0.012):
            patch(m, ribbon_, "#ffc63e", thick=0.012)


def cannon(m):
    """Round-bellied, open and dark on top, with bands in the colors of the rainbow, clamps and a medal, on a round platform."""
    r = PLATFORM
    m.lathe([(r, 0), (r, 0.058), (r - 0.012, 0.07), (r - 0.1, 0.07)], "#2f2d36", sides=48, smooth=False, open_ends=(True, True))
    rows = []
    for k in range(16):  # black and yellow
        a, b = math.tau * k / 16, math.tau * (k + 0.5) / 16
        steps = [a + (b - a) * i / 4 for i in range(5)]
        rows.append(
            [
                [(far * math.cos(t), far * math.sin(t), z) for t in steps]
                for far, z in ((r + 0.003, 0.004), (r + 0.003, 0.058), (r - 0.011, 0.0725), (r - 0.09, 0.0725))
            ]
        )
    for row in rows:
        m.sheet(row, "#ffe21e")
    m.lathe(
        [
            (r - 0.1, 0.02),
            (r - 0.1, 0.07),
            (r - 0.105, 0.062),
            (r - 0.112, 0.07),
            (r - 0.16, 0.07),
            (r - 0.165, 0.062),
            (r - 0.172, 0.07),
            (0, 0.07),
        ],
        lambda face: "#6d6a74" if face.normal.z > 0.95 else "#3a3842",
        sides=48,
        smooth=False,
    )
    with m.piece("cannon", 0, 0, 0.07):
        barrel(m)
    m.spot("petCannon", -0.31, -0.18, 0.0725, turn=-20)


def rainbow_cloud(m):
    x, y, z = CLOUD
    puffs = (
        (-0.4, -0.02, 0.15),
        (-0.22, 0.05, 0.2),
        (0.02, 0.12, 0.24),
        (0.24, 0.05, 0.19),
        (0.42, -0.02, 0.13),
        (-0.08, 0, 0.17),
        (0.14, 0, 0.17),
    )
    for dy, wide in ((0.0, 0.92), (0.16, 0.86)):  # there is room in it for the pet
        with m.at(x, y + dy, z):
            backdrop.cloud(m, wide, puffs, is_far=True)
    path = curve(RAINBOW, 25)
    for k, color in enumerate(("#ee3626", "#f78a22", "#ffe23a", "#56c244", "#3a7ee8", "#8a4cd6")):
        for first, last, material in ((0, 15, "glow"), (15, 24, "glass")):  # it fades toward its end
            rows = []
            for side in (k, k + 1):
                row = []
                for i in range(first, last + 1):
                    px, py, pz = path[i]
                    end = 1 - 0.5 * max(0, i - 15) / 9
                    row.append((px + (side - 3) * 0.047 * end, py, pz - 0.012 * abs(side - 3)))
                rows.append(row)
            shade = color if material == "glow" else mixed(color, "#ffffff", 0.3)
            m.sheet(rows, shade, material=material)
            m.sheet(rows[::-1], shade, material=material)


# --- the music ---


def turntable(m):
    m.lathe([(0.168, 0), (0.172, 0.008), (0.168, 0.022), (0.15, 0.026)], "#8f8d98", sides=32, open_ends=(True, True))
    with m.at(z=0.02):
        m.cyl(0.152, 0.004, "#26252e", sides=28)
        with m.at(z=0.006):
            m.moving("record", 0.145)
    with m.at(0.17, 0.12):
        m.lathe([(0.03, 0), (0.03, 0.03), (0.018, 0.036), (0, 0.036)], "#a9a8b4", sides=14)
        m.tube([(0, 0, 0.042), (-0.02, -0.1, 0.044), (-0.07, -0.16, 0.036)], 0.0065, "#dcdde6", sides=7)
        with m.at(-0.076, -0.168, 0.026, turn=-35):
            m.box(0.024, 0.04, 0.014, "#ff8ad8", bevel=0.004)


def decks(m):
    """Two turntables and many buttons between loudspeakers, played from +Y."""
    m.box(0.96, 0.36, 0.2, lambda face: BASE if face.normal.y < -0.5 else mixed(BASE, "#1c2a34", 0.3), bevel=0.012)
    with m.at(z=0.2):
        m.box(1.02, 0.42, 0.045, mixed(WOOD, "#3a1c10", 0.1), bevel=0.012)
    with m.at(0, 0, 0.245):
        m.loft(
            [
                [(x * k, y * k, z) for x, y in ((-0.5, -0.2), (0.5, -0.2), (0.5, 0.2), (-0.5, 0.2))]
                for k, z in ((1, 0), (1, 0.035), (0.975, 0.045))
            ],
            lambda face: "#5a5464" if face.normal.z > 0.9 else "#3c3846",
        )
        with m.at(z=0.045):
            for s in (-1, 1):
                with m.at(s * 0.31, -0.01):
                    turntable(m)
            for i, k in itertools.product(range(3), range(3)):
                with m.at((i - 1) * 0.062, -0.15 + 0.062 * k):
                    m.lathe(
                        [(0.024, 0), (0.024, 0.004), (0.02, 0.006), (0.0175, 0.03), (0.014, 0.034), (0, 0.034)],
                        ("#ff7a2c", "#ff9440")[(i + k) % 2],
                        sides=14,
                    )
            for i in range(3):  # sliders
                with m.at((i - 1) * 0.05, 0.105):
                    m.box(0.01, 0.09, 0.004, "#1c1b22")
                    with m.at(0, (-0.02, 0.025, 0.0)[i], 0.003):
                        m.box(0.028, 0.018, 0.014, "#f4f2f8", bevel=0.004)
            for x, y, color in ((-0.47, 0.15, "#e05ac0"), (0.47, -0.16, "#8a3a90"), (-0.47, -0.16, "#8a3a90")):
                with m.at(x, y):
                    m.lathe([(0.018, 0), (0.016, 0.022), (0, 0.024)], color, sides=12)
            with m.at(0.02, 0.17, 0.0, turn=8):
                m.box(0.09, 0.05, 0.022, "#ffd23c", bevel=0.008)
    for s in (-1, 1):
        with m.at(s * 0.635, -0.06, turn=-s * 12):
            m.box(0.25, 0.24, 0.05, "#2a2933", bevel=0.01)
            with m.at(z=0.05):
                f.speaker(m, 0.33, moves=True)
                with m.at(z=0.33):
                    m.box(0.15, 0.135, 0.008, "#8d8078", bevel=0.003)
    m.tube(
        curve([(-0.5, 0.12, 0.27), (-0.56, 0.2, 0.12), (-0.62, 0.22, 0.012), (-0.45, 0.3, 0.012), (-0.2, 0.26, 0.012)], 18),
        0.011,
        "#2a2933",
        sides=6,
    )
    with m.at(0, 0.4):
        m.box(0.42, 0.28, 0.1, "#a86a34", bevel=0.01)
        with m.at(z=0.098):
            m.box(0.45, 0.31, 0.024, WOOD, bevel=0.008)
        m.spot("play", z=0.122)


# --- the fountains ---


def stone_fish(m):
    """A plump one that stands on its tail and spouts, facing -Y."""
    spine = curve(
        [
            (0, 0.06, 0.02, 0.05),
            (0, 0.1, 0.1, 0.075),
            (0, 0.085, 0.21, 0.125),
            (0, 0.02, 0.315, 0.142),
            (0, -0.075, 0.385, 0.105),
            (0, -0.14, 0.415, 0.058),
        ],
        16,
    )
    loops = []
    for k, (_, y, z, r) in enumerate(spine):
        (_, ay, az, _), (_, by, bz, _) = spine[max(0, k - 1)], spine[min(15, k + 1)]
        long = math.hypot(by - ay, bz - az)
        ny, nz = -(bz - az) / long, (by - ay) / long  # across the spine, toward its front
        loops.append(
            [(0.92 * r * math.cos(a), y + ny * r * math.sin(a), z + nz * r * math.sin(a)) for a in (math.tau * i / 20 for i in range(20))]
        )

    def worn(p):
        return mixed(STONE_DARK, STONE_LIGHT, 0.2 + 0.9 * p.z + 0.5 * (patchy(p.x, p.y + p.z, 0.07, 4) - 0.5))

    m.loft([ring[::-1] for ring in loops], worn, blend=True, smooth=True)
    with m.at(0, -0.155, 0.42, tilt=70):  # its lips
        m.tube([(0.05 * math.cos(a), 0.05 * math.sin(a), 0) for a in (math.tau * k / 16 for k in range(17))], 0.017, STONE_LIGHT, sides=8)
        m.cyl(0.042, 0.004, "#2f3a44", sides=14)
    for s in (-1, 1):
        with m.at(s * 0.1, -0.06, 0.44):
            m.ball(0.036, STONE_LIGHT, scale=(0.7, 1, 1), sides=12)
            with m.at(s * 0.018, -0.012, 0.006):
                m.ball(0.018, "#4a4852", sides=8)
        fin = [(0, 0), (0.05, -0.05), (0.13, -0.045), (0.155, 0.01), (0.12, 0.045), (0.05, 0.045)]
        with m.at(s * 0.11, 0.02, 0.26, turn=-s * 25, tilt=12):
            m.slab([(s * x, z) for x, z in loop(fin, 20)][::s], 0.022, STONE_LIGHT, back_face=True)
            for end in ((0.125, -0.038), (0.14, 0.004), (0.11, 0.036)):  # its rays
                m.tube([(s * 0.03, -0.012, 0.0), (s * end[0], -0.012, end[1])], 0.006, STONE, sides=4)
        lobe = [(0, 0), (0.07, -0.03), (0.17, 0.0), (0.2, 0.07), (0.13, 0.09), (0.05, 0.07)]
        with m.at(s * 0.01, 0.07, 0.035, turn=s * 12):  # its tail
            m.slab([(s * x, z) for x, z in loop(lobe, 20)][::s], 0.03, STONE_LIGHT, back_face=True)
    crest = [(0.17, 0.12), (0.245, 0.2), (0.25, 0.32), (0.17, 0.41), (0.06, 0.455), (0.05, 0.42), (0.12, 0.35), (0.16, 0.25)]
    m.loft([[(x, y, z) for y, z in loop(crest, 24)] for x in (-0.016, 0.016)], STONE_LIGHT)
    for k in range(4, 11):  # scales
        ring, below = loops[k], loops[k - 1]
        for i in range(k % 2, 20, 2):
            corners = [Vector(ring[i - 1]), Vector(below[i]).lerp(Vector(ring[i]), 0.35), Vector(ring[(i + 1) % 20])]
            middle = Vector((0, spine[k][1], spine[k][2]))
            m.tube([tuple(p + (p - middle).normalized() * 0.001) for p in corners], 0.0035, mixed(STONE_DARK, STONE, 0.4), sides=3)
    with m.at(0, -0.175, 0.415):
        m.moving("trickle", 0.29)


def fountain(m):
    half_w, half_d, high, wide = 0.37, 0.27, 0.23, 0.075

    def frame(by):
        return [(-half_w + by, -half_d + by), (half_w - by, -half_d + by), (half_w - by, half_d - by), (-half_w + by, half_d - by)]

    steps = (
        (-0.02, 0),
        (-0.02, 0.03),
        (0, 0.045),
        (0, high - 0.045),
        (wide - 0.01, high - 0.045),
        (wide - 0.01, high - 0.14),
    )
    rings(m, [(frame(by), z) for by, z in steps], lambda face: STONE_LIGHT if face.normal.z > 0.5 else STONE)
    luck = Random(4)
    for turn, long, far, count in ((0, 0.776, half_d, 3), (180, 0.776, half_d, 3), (90, 0.39, half_w, 2), (-90, 0.39, half_w, 2)):
        for k in range(count):  # the stones on its edge
            with m.at(turn=turn), m.at((k - (count - 1) / 2) * long / count, -far + 0.029, high - 0.048, turn=luck.uniform(-1, 1)):
                m.box(long / count - 0.005, 0.095, 0.05, mixed(STONE, "#c9c7cd", luck.uniform(0.3, 0.9)), bevel=0.009)
    area(m, frame(wide), (), 0.12, lambda p: mixed("#128a94", "#5fd8d4", patchy(p.x, p.y, 0.16, 6)), 0.08, material="glow")
    for far, low, tone in ((0.215, 0.165, STONE), (0.14, 0.2, STONE_LIGHT)):  # curved ledges that the water runs over
        ledge = [(far * math.cos(a), 0.09 + far * math.sin(a)) for a in (math.radians(-172 + 164 * k / 20) for k in range(21))]
        swept(m, ledge, [(0.016, 0.1), (0.018, low - 0.008), (0.008, low), (-0.012, low), (-0.02, low - 0.01), (-0.02, 0.1)], tone)
    with m.at(0, 0.09, 0.11):
        m.lathe([(0.1, 0), (0.095, 0.075), (0.085, 0.085), (0, 0.085)], STONE_DARK, sides=18)
        with m.at(z=0.08, scale=0.9):
            stone_fish(m)


# --- around the terrace ---


def building(m):
    """The upper floors of the hotel below the terrace, with lit windows."""
    x, y = W / 2, D / 2
    steps = ((-0.02, -0.001), (0.03, -0.001), (0.045, -0.02), (0.045, -0.1), (0.0, -0.13))
    around = [(-x, -y), (x, -y), (x, y), (-x, y)]
    rings(m, [(inset(around, -out), z) for out, z in reversed(steps)], "#cbb8a4")
    rings(m, ((around, -2.7), (around, -0.13)), "#6c668e", material="glow")
    for row in range(2):
        z = -0.72 - 1.0 * row
        for side, count, wide in ((0, 7, 0.9), (90, 5, 0.86), (-90, 5, 0.86)):
            with m.at(0 if side == 0 else math.copysign(x, side), -y if side == 0 else 0, turn=side):
                for k in range(count):
                    with m.at((k - (count - 1) / 2) * wide, 0, z):
                        m.box(0.5, 0.05, 0.56, "#57507c")
                        with m.at(0, -0.022, 0.04):
                            m.box(0.42, 0.02, 0.48, "#ffe39a" if (k * 3 + row * 2) % 4 else "#a9b4e8", material="glow")
                            m.box(0.03, 0.03, 0.48, "#57507c")
                        with m.at(0, -0.03, -0.04):
                            m.box(0.6, 0.12, 0.05, "#e8eefa")


def scenery(m):
    """Snow and firs around the hotel, and the sea with clouds behind."""
    backdrop.sky(m, 10, SEA, ((SEA, "#25b4f4"), (-4.6, "#0a8ce8"), (-2.8, "#006bc6"), (-0.6, "#004f9c"), (9, "#004b90")))
    backdrop.sea(m, 10, SEA, ((6.4, "#00a0d4"), (7.7, "#00aede"), (8.7, "#04bfec"), (9.3, "#1fd0f6"), (9.72, "#4adcfa"), (10, "#86ecff")))
    count = 72
    shape = [(1 + 0.05 * math.sin(3 * a + 1) + 0.035 * math.sin(7 * a), a) for a in (math.tau * k / count for k in range(count))]
    slope = ((6.3, SEA), (6.0, -4.6), (5.6, -3.5), (5.1, -2.9), (4.2, -2.2), (2.5, -1.7))

    def ground(x, z):
        """The hill is higher on the right, so that its woods are seen over the edge of the terrace."""
        return z + (0.0 if z <= SEA else 0.5 * max(0.0, min(1.0, (x - 3.2) / 0.7)))

    hill = [
        [(x, y, ground(x, z)) for x, y in ((0.9 + r * far * math.cos(a), 0.9 + 0.86 * r * far * math.sin(a)) for far, a in closed(shape))]
        for r, z in slope
    ]
    m.sheet(
        hill,
        lambda p: mixed("#9cc0ea", "#f4f9ff", (p.z + 5.4) / 2.8 + 0.3 * (patchy(p.x, p.y, 1.4, 2) - 0.5)),
        blend=True,
        smooth=True,
        material="glow",
    )
    luck = Random(6)
    woods = [(3.8 + 0.42 * i + 0.2 * (k % 2), -1.5 + 0.46 * k) for i in range(6) for k in range(12)]
    woods += [(-2.0, -2.75), (-1.5, -3.1), (-0.9, -3.3), (2.6, -3.0), (3.0, -3.4), (3.4, -2.7), (3.9, -2.3)]
    for k, (x, y) in enumerate(woods):  # a small forest far below
        x, y = x + luck.uniform(-0.13, 0.13), y + luck.uniform(-0.15, 0.15)
        far = math.hypot(x - 0.9, (y - 0.9) / 0.86)
        if far < 5.6:
            z = next(low + (high - low) * (r - far) / (r - near) for (r, low), (near, high) in itertools.pairwise(slope) if far >= near)
            with m.at(x, y, ground(x, z) - 0.06, turn=luck.uniform(0, 360)):
                plants.small_fir(m, luck.uniform(0.66, 1.05), seed=k)
    with m.at(0.2, 3.3, -0.95):  # a dome of glass farther down
        dome = [(1.25 * math.cos(t), 1.25 * math.sin(t)) for t in (math.pi / 2 * k / 10 for k in range(11))]
        m.lathe([*dome[:-1], (0, 1.25)], "#22b8c4", sides=32, open_ends=(True, False), material="glass")
        for k in range(8):
            a = math.pi * k / 8
            m.tube(
                [(out * math.cos(a) * s, out * math.sin(a) * s, z) for s, points in ((1, dome), (-1, dome[-2::-1])) for out, z in points],
                0.016,
                "#2a94a4",
                sides=5,
            )
    tall = (
        (-0.45, -0.05, 0.12),
        (-0.28, 0.06, 0.18),
        (-0.05, 0.14, 0.23),
        (0.18, 0.1, 0.2),
        (0.36, 0.0, 0.14),
        (-0.1, -0.02, 0.18),
        (0.14, -0.03, 0.17),
    )
    heap = ((-0.44, -0.04, 0.16), (-0.26, 0.08, 0.2), (-0.04, 0.02, 0.18), (0.18, 0.14, 0.22), (0.4, 0.02, 0.16), (0.05, -0.06, 0.18))
    for x, y, z, wide, puffs in (
        (-1.0, 9.3, -2.0, 3.0, tall),
        (5.4, 7.8, -3.1, 3.2, heap),
        (-6.4, 6.8, -2.1, 4.0, heap),
        (8.4, 4.4, -2.6, 3.2, tall),
        (2.3, 9.4, -3.5, 2.4, heap),
        (-3.6, 8.4, -0.2, 2.4, tall),
    ):
        with m.at(x, y, z, turn=math.degrees(math.atan2(y, x)) - 90):
            backdrop.cloud(m, wide, puffs, is_far=True)


# --- all of it ---


def ways(m):
    """After the lift: past the bar and the desk, before the pool and around it, to the sofas."""
    m.aisle(
        (-1.3, 0.02),
        (-1.0, 0.0),
        (-0.86, -0.2),
        (-0.42, -0.5),
        (0.42, -0.5),
        (0.92, -0.44),
        (1.4, -0.4),
        (1.74, -0.3),
        (2.02, -0.07),
        (2.09, 0.12),
        (2.09, 0.46),
        (2.09, 1.12),
        (1.92, 1.42),
        (1.24, 1.44),
        (0.34, 1.46),
    )
    m.side_way("bar", (-1.3, 0.02), (-1.32, -0.56), (-1.38, -0.92))
    m.side_way("party", (2.02, -0.07), (2.36, -0.12), (2.66, -0.16), (2.7, -0.46))
    for i, (x, y) in enumerate(BOOTHS):  # in by its opening, and to either side of the table
        for side, s in (("left", -1), ("right", 1)):
            m.side_way(f"{side}{'ab'[i]}", (x, -0.58), (x, -0.8, LOW), (x + s * 0.33, y + 0.29, LOW))


def build(m):
    m.is_outdoors = True
    m.is_glass_clear = m.is_glow_clear = True
    scenery(m)
    building(m)
    floors(m)
    with m.at(*POOL):
        pool(m)
        air_bed(m)
        for x, y, turn in ((0.12, -0.24, 20), (0.52, -0.2, -40), (0.42, 0.33, 10), (0.84, 0.1, -60)):
            m.spot("swim", x, y, -0.21, turn=turn)
    lift_and_walls(m)
    ways(m)
    round_roof(m)
    bar(m)
    hedge(m)
    desk(m)
    around_pool(m)
    railing(m)
    with m.at(*CANNON):
        cannon(m)
    rainbow_cloud(m)
    violet_wall(m)
    for x, y in BOOTHS:
        with m.at(x, y, LOW, turn=180):
            booth(m)
    with m.at(2.4, -1.12, turn=-28):
        decks(m)
    for x, y in ((2.1, -0.44), (2.42, -0.46), (2.96, -0.6)):
        m.spot("dance", x, y)
    m.spot("lookout", 2.96, -0.18, turn=158)
    m.spot("lookout", 2.42, 1.2, turn=20)
    for x in (-2.78, 2.8):
        with m.at(x, -1.9):
            fountain(m)
    with m.at(-0.77, 0.77):
        d.chat(m)
