"""A clothes shop around a fashion show: a runway from a brick wall to a round stage with a golden star, a brick corner full of
clothes with a changing room behind it and a long mirror on the left, and the till before lit shelves on the right. The door, the
curtains, the lid of the chest and the jewels on the till move: they are in src/render/roomParts.ts, with the same sizes."""

import itertools
import math
from typing import Any

import clothes as c
import decor as d
import furniture as f
import gear
import goods as g
import plants
import stagecraft as s
from furniture import SEAT, TABLE, D, H, W
from lib import curve, inset, loop
from rough import boards, mixed
from shapes import beach_ball, ellipse
from stagecraft import shades

WALL, WALL_LOW, WALL_LINE, SKIRTING = "#6a5070", "#523c56", "#3a2a40", "#33263a"
BRICK, BRICK_LIGHT, MORTAR = ("#c07a68", "#b77160", "#c5806c", "#b06c5c"), "#dc9880", "#925a4c"
STEEL, STEEL_DARK, STEEL_LIGHT, BLACK = "#8f8d90", "#56545a", "#c6c4c4", "#2b292d"
TEAL = ("#4f8f9c", "#3a7280", "#27525e")
BOARDS = ("#ad7443", "#a0683a", "#b67d4b", "#996138", "#a86f41")
GOLD, GOLD_LIGHT, GOLD_DARK = "#cf9a1a", "#f2c84a", "#8f6a10"
RED, RED_DARK = "#a63846", "#7c2734"

STAGE, STAGE_R = (-0.35, 0.35), 0.77
RUNWAY = (0.5, 0.65)
"""Half of the runway's width at the wall and at the stage."""
DOOR = (1.62, 0.62, 1.25)
TILES = [(-1.98, 2.17), (-2.08, -0.1), (-1.52, -0.72), (0.86, -0.72), (1.5, -0.08), (1.14, 2.17)]
"""The corners of the tiled floor, counterclockwise from the back left."""
SPOTLIGHTS = ((-1.2, 1.8, "#38e0b0"), (-0.52, 1.6, "#ffab2e"), (0.52, 1.6, "#ffab2e"), (1.2, 1.8, "#5f96ff"))
"""How far to the side of the stage's middle each hangs, how far back, and its color."""
CORNER = ((-2.32, 0.46), (-1.86, D / 2), 1.1)
"""The front and the back end of the brick corner's side, and how high the bricks go."""
CHANGING = (0.86, 1.54, 0.98)
"""The way into the changing room in that side: from where to where along it, and how high."""
BACKSTAGE = (0.29, 0.74, 0.86)
"""The way out onto the runway: half its width, how high up it goes, and how deep the space behind it is."""


def bar(m, a, b, r=0.02, color=STEEL, sides=8):
    m.tube([a, b], r, color, sides=sides)


def cut(m, points, depth, color, **kw):
    """A flat piece standing up and facing -Y, whichever way around its points (x, z) are given."""
    m.slab(points if turns_left(points) else points[::-1], depth, color, **kw)


def fin(m, points, thick, color):
    """A flat piece that stands along Y, given as (y, z)."""
    points = points if turns_left(points) else points[::-1]
    m.loft([[(x, y, z) for y, z in points] for x in (-thick / 2, thick / 2)], color)


def turns_left(points):
    return sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in itertools.pairwise([*points, points[0]])) > 0


# --- walls and floor ---


def paneled(m, x1, x2, lamps=(), low=0.0):
    """The purple boards on a wall that faces -Y, with moldings, and the light of some lamps on them: (x, z, color, how far it reaches).
    Over a door they begin at `low`."""
    across, up, wide = max(1, round((x2 - x1) / 0.14)), 10, x2 - x1

    def color(point):
        shade = mixed(WALL_LOW, WALL, point.z / 0.9)
        for x, z, light, reach in lamps:
            shade = mixed(shade, light, 0.9 * math.exp(-((point.x - x) ** 2 + (point.z - z) ** 2) / reach**2))
        return shade

    m.sheet(
        [[(x1 + wide * i / across, -0.008, low + (H - low) * j / up) for i in range(across + 1)] for j in range(up + 1)], color, blend=True
    )
    count = round(wide / 0.34)
    foot = max(low, 0.1)
    for k in range(1, count):
        with m.at(x1 + k * wide / count, -0.012, foot):
            m.box(0.014, 0.008, H - 0.14 - foot, WALL_LINE)
    with m.at((x1 + x2) / 2, -0.025):
        if not low:
            m.box(wide, 0.05, 0.085, SKIRTING, bevel=0.012)
            with m.at(0, 0.006, 0.085):
                m.box(wide, 0.03, 0.03, WALL_LINE, bevel=0.008)
        with m.at(0, 0, H - 0.13):
            m.box(wide, 0.05, 0.05, "#86698c", bevel=0.012)
            with m.at(0, 0.008, 0.05):
                m.box(wide, 0.03, 0.08, "#5d4362", bevel=0.008)


def tile_color(x, y):
    """Lightest around the stage."""
    far = math.hypot(x - STAGE[0], (y - STAGE[1]) * 0.9)
    return mixed(TEAL[0], TEAL[1], (far - 0.7) / 0.7) if far < 1.4 else mixed(TEAL[1], TEAL[2], (far - 1.4) / 0.8)


def across_tiles(a, b, c):
    """Where the line a x + b y = c meets the edge of the tiled floor."""
    ends = []
    for (x1, y1), (x2, y2) in itertools.pairwise([*TILES, TILES[0]]):
        one, other = a * x1 + b * y1 - c, a * x2 + b * y2 - c
        if (one < 0) != (other < 0):
            t = one / (one - other)
            ends.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t))
    return sorted(ends)


def tiles(m):
    """The teal floor of diagonal tiles, with pools of light from the spotlights."""
    m.loft([[(x, y, z) for x, y in inset(TILES, -0.03)] for z in (0, 0.006)], "#1c2f36")
    low, high = TILES[2][1], TILES[0][1]
    levels = sorted({low + 0.0001, TILES[1][1], TILES[4][1], *(low + (high - low) * k / 20 for k in range(1, 20)), high - 0.0001})
    rows = []
    for y in levels:
        (left, _), (right, _) = across_tiles(0, 1, y)
        rows.append([(left + (right - left) * i / 24, y, 0.01) for i in range(25)])
    m.sheet(rows, lambda p: tile_color(p.x, p.y), blend=True)
    pools = ((-1.62, 0.2, 0.36, "#4fd0b0"), (-1.32, 0.86, 0.36, "#d9b878"), (0.5, 0.2, 0.4, "#e8b070"), (0.86, 1.12, 0.33, "#8a80e0"))
    for x, y, r, light in pools:

        def lit(p, x=x, y=y, r=r, light=light):
            return mixed(tile_color(p.x + x, p.y + y), light, 0.28 if math.hypot(p.x, p.y) > 0.89 * r else 0.4)

        with m.at(x, y, 0.0125):
            g.hoop(m, [(r, 0), (r * 0.9, 0), (r * 0.88, 0), (r * 0.45, 0), (0.001, 0)], lit, sides=32, blend=True)
    for way, k in itertools.product((-1, 1), range(-9, 10)):  # the dark seams
        ends = across_tiles(1, way, k * 0.52 + 0.1)
        if len(ends) == 2:
            (x1, y1), (x2, y2) = sorted(ends, key=lambda p: p[1])
            m.sheet([[(x - 0.0075, y, 0.015), (x + 0.0075, y, 0.015)] for x, y in ((x1, y1), (x2, y2))], "#1d4048")


def shell(m):
    """The walls, with the brick wall behind the runway, and the frame of the door."""
    x, (way, top, _) = STAGE[0], BACKSTAGE
    f.walls(m, WALL_LOW, SKIRTING, door=DOOR, skirting=0.09, from_left=True, openings=((x - way, x + way, 0.1, top),))
    lamps = [(x + side, 1.55, color, 0.45) for side, _, color in SPOTLIGHTS]
    with m.at(0, D / 2):
        paneled(m, -W / 2, x - 0.6, lamps)
        paneled(m, x + 0.6, DOOR[0] - 0.35, lamps)
        paneled(m, DOOR[0] - 0.35, DOOR[0] + 0.35, lamps, DOOR[2])
        paneled(m, DOOR[0] + 0.35, W / 2, [(2.66, 1.0, "#b08a90", 0.5)])
    with m.at(-W / 2, 0, turn=90):
        paneled(m, -D / 2, D / 2, [(-0.9, 0.9, "#c8a890", 0.9)])
    with m.at(W / 2, 0, turn=-90):
        paneled(m, -D / 2, D / 2, [(0.0, 1.3, "#c8a080", 0.8)])
    door_frame(m)
    with m.at(x, D / 2):
        for side in (-1, 1):
            with m.at(side * 0.64, -0.03):
                m.box(0.05, 0.058, H, "#8a5648")

        def lit(color, x, z):
            return mixed(color, "#ffc070", 0.45 * sum(math.exp(-((x - at) ** 2 + (z - 1.62) ** 2) / 0.25) for at in (-0.5, 0.5)))

        with m.at(0, -0.06):
            f.brickwork(m, -0.62, 0.62, 0, H - 0.02, BRICK, MORTAR, BRICK_LIGHT, 3, (-0.29, 0.29, 0.74), lit)
        for side in (-1, 1):  # around the way out of the models, with a steel bar over it for the curtain
            with m.at(side * (way + 0.02), -0.065):
                m.box(0.05, 0.09, top, "#7a4a3e", bevel=0.01)
            with m.at(side * 0.42, -0.11, 0.78):
                m.ball(0.034, STEEL_LIGHT, sides=10)
            with m.at(side * 0.35, -0.08, 0.75):
                m.box(0.05, 0.07, 0.06, BLACK, bevel=0.01)
        bar(m, (-0.42, -0.11, 0.78), (0.42, -0.11, 0.78), 0.024)
        backstage(m)


def backstage(m):
    """Where the models wait: a small space behind the wall, seen from the middle of that, with drapes all around."""
    way, top, deep = BACKSTAGE
    wide, tall, start = 2 * way + 0.3, top + 0.25, f.WALL_THICK
    with m.at(0, deep / 2 + 0.01):
        m.box(wide, deep + 0.02, 0.104, "#6a686e")
    for turn, x, y, w in (
        (0, 0, deep, wide),
        (90, -wide / 2, (deep + start) / 2, deep - start),
        (-90, wide / 2, (deep + start) / 2, deep - start),
    ):
        with m.at(x, y, 0.1, turn=turn):
            f.curtain(m, w, tall, ("#5a3a72", "#4a2e60"), folds=round(w / 0.09))
    m.lamp(0, 0.45, 0.62, "#ffd8a0", 1.4, 0.9)


def door_frame(m):
    """Of steel, with a lit sign above and a switch beside it. The door is in src/render/roomParts.ts."""
    x, w, h = DOOR
    with m.at(x, D / 2):
        for side in (-1, 1):
            with m.at(side * (w / 2 + 0.045), -0.035):
                m.box(0.106, 0.1, h + 0.02, shades("#b4b2b2", "#8b898b"), bevel=0.012)
                with m.at(side * -0.03, -0.052, 0.02):
                    m.box(0.016, 0.012, h - 0.02, "#66646a")
        with m.at(0, -0.045, h):
            m.box(w + 0.24, 0.12, 0.1, shades("#d0cecd", "#a19fa0"), bevel=0.014)
        with m.at(0, -0.03):
            m.box(w, 0.16, 0.012, STEEL_DARK)
        with m.at(0, -0.05, h + 0.17):
            m.box(0.46, 0.09, 0.2, STEEL_DARK, bevel=0.015)
            for side in (-1, 1):
                with m.at(side * 0.25, 0.01, 0.05):
                    m.box(0.05, 0.05, 0.1, BLACK, bevel=0.01)
            with m.at(0, -0.047, 0.03):
                m.box(0.4, 0.01, 0.14, "#4fc02e", material="glow")
            with m.at(0, -0.054, 0.1):  # an arrow out of a frame
                pale = "#eaffd8"
                cut(m, [(-0.12, 0), (-0.06, -0.04), (-0.06, 0.04)], 0.004, pale, material="glow")
                for a, b, wide, high in (
                    (-0.01, -0.011, 0.11, 0.022),
                    (0.07, -0.045, 0.018, 0.09),
                    (0.045, -0.045, 0.06, 0.016),
                    (0.045, 0.029, 0.06, 0.016),
                ):
                    with m.at(a, 0, b):
                        m.box(wide, 0.006, high, pale, material="glow")
        with m.at(-w / 2 - 0.2, -0.02, 0.5):
            m.box(0.085, 0.03, 0.15, "#b8985e", bevel=0.012)
            for z in (0.035, 0.085):
                with m.at(0, -0.018, z):
                    m.box(0.035, 0.02, 0.032, "#5e4a2c", bevel=0.006)


# --- the show ---


def stage(m):
    """The round stage of steel with its star, and the runway, which grows wider toward it."""

    def brushed(p):
        return mixed("#8c8a8c", "#d2cfcc", (0.5 + 0.5 * math.cos(3 * math.atan2(p.y, p.x) + 0.9)) ** 2)

    def shiny(p):
        return mixed("#6a686b", "#918f90", math.sin((p.x * 0.8 + p.y) * 5.2 + 0.4) * 1.4)

    with m.at(*STAGE):
        r = STAGE_R
        g.hoop(m, [(r * 0.97, 0), (r * 0.97, 0.03), (r, 0.035), (r, 0.085), (r * 1.012, 0.09)], "#3b393d", sides=48)
        g.hoop(m, [(r * 1.012, 0.09), (r * 1.015, 0.12), (r, 0.13)], "#e4e4e2", sides=48)
        g.hoop(m, [(r, 0.13), (r * 0.9, 0.13), (r * 0.8, 0.13)], brushed, sides=48, blend=True)
        g.hoop(m, [(r * 0.8, 0.13), (r * 0.795, 0.134), (r * 0.77, 0.134), (r * 0.765, 0.12)], "#444247", sides=48)
        g.hoop(m, [(r * k, 0.121) for k in (0.77, 0.6, 0.4, 0.2, 0.001)], shiny, sides=48, blend=True)
        for size, z, colors in ((1.0, 0.012, (GOLD_LIGHT,) * 2), (0.93, 0.0185, ("#c08c10", "#d6a424"))):  # its facets shine differently
            turns = [(r * 0.75 * size * (1 if k % 2 == 0 else 0.45), math.pi / 2 + math.pi * k / 5) for k in range(11)]
            points = [(a * math.cos(t), a * math.sin(t)) for a, t in turns]
            for k, (a, b) in enumerate(itertools.pairwise(points)):
                m.loft([[(x, y, 0.121 + up) for x, y in ((0, 0), a, b)] for up in (0, z)], colors[k % 2])
        for _ in range(3):  # they take turns on it (src/sim/show.ts)
            m.spot("model", z=0.14)

    start, end = D / 2 - 0.07, STAGE[1] + 0.4

    bands, bend = 27, 0.12

    def sheen(face):
        """Paler toward the stage, in bands that bend."""
        x, y, _ = face.calc_center_median()
        t = (start - y + bend * (x / 0.6) ** 2) / (start - end)
        return mixed("#6a686e", "#dcd9d5", 0.1 + 0.9 * math.floor(t * 9) / 9)

    with m.at(STAGE[0]):
        rows = []
        for k in range(bands, -5, -1):
            half = RUNWAY[0] + (RUNWAY[1] - RUNWAY[0]) * max(0, k) / bands
            xs = [half * i / 8 for i in range(-8, 9)]
            rows.append([(x, min(start, start - (start - end) * k / bands + bend * (x / 0.6) ** 2) - 1e-5 * k, 0.1) for x in xs])
        m.sheet(rows, sheen)
        for side in (-1, 1):
            a, b = (side * RUNWAY[0], start), (side * RUNWAY[1], end)
            m.tube([(*a, 0.092), (*b, 0.092)], 0.015, "#d0e0e2", sides=8)
            m.sheet([[(x, y, z) for x, y in (a, b)[::-side]] for z in (0, 0.092)], "#4b494e")
            with m.at(side * 0.74, 1.78):  # low steps
                m.box(0.3, 0.5, 0.06, "#626c74", bevel=0.012)
                with m.at(z=0.06):
                    m.box(0.27, 0.46, 0.012, "#87949c", bevel=0.005)


def truss(m):
    """Steel beams that bow out over the back of the stage, with the lamps on them, and the posts that carry them."""

    def along(t, out=0.0):
        """A point of the bow, from -1 at its left end to 1."""
        a = math.radians(62)
        return STAGE[0] + 1.42 * math.sin(t * a) / math.sin(a), 2.1 - (0.42 - out) * (1 - abs(t) ** 2.4)

    low, high, count = H - 0.16, H + 0.03, 22
    for out in (0, 0.17):
        for z in (low, high):
            m.tube([(*along(k / 12 - 1, out), z) for k in range(25)], 0.019, STEEL_DARK, sides=6)
        m.tube([(*along(k / count * 2 - 1, out), high if k % 2 else low) for k in range(count + 1)], 0.011, STEEL_DARK, sides=5)
    for k, z in itertools.product(range(count + 1), (low, high)):
        t = k / count * 2 - 1
        bar(m, (*along(t), z), (*along(t, 0.17), z), 0.009, STEEL_DARK, 6)
    for side in (-1, 1):
        x = STAGE[0] + side * 0.66
        bar(m, (x, 2.07, 0), (x, 2.07, H), 0.032)
        for z in (0.1, 0.55, 1.05, 1.45):
            with m.at(x, 2.07, z):
                m.cyl(0.042, 0.05, STEEL_DARK, sides=12)
        with m.at(STAGE[0] + side * 0.17, 1.72, H - 0.16, tilt=30, lean=side * -18):  # one that is off, over the stage
            m.lathe([(0, -0.2), (0.05, -0.2), (0.062, -0.19), (0.05, -0.05), (0.03, 0), (0, 0)], BLACK, sides=14)
    for side, y, color in SPOTLIGHTS:
        with m.at(STAGE[0] + side, y, H - 0.29):
            s.spotlight(m, color, 0.115)


def loudspeakers(m):
    """Two over each other on either side of the brick wall, with their cables."""
    for side in (-1, 1):
        x, y = STAGE[0] + side * 0.95, 1.72
        with m.at(x, y):
            m.box(0.34, 0.3, 0.1, BLACK, bevel=0.015)
            with m.at(z=0.1, turn=side * 10):
                s.loudspeaker(m, 0.54)
            bar(m, (0, 0.1, 0.44), (0, 0.1, 0.74), 0.03, STEEL_DARK)
            with m.at(0, -0.03, 0.66, turn=side * 14, tilt=5):
                s.loudspeaker(m, 0.74)
        for k, color in enumerate(("#c8402e", "#c9a02c", "#7fae3a")):
            z = 0.36 + 0.24 * k
            points = ((0.11, 0.06, 0), (0.2, 0.08, -0.08), (0.26, 0.2, -0.07), (0.29, 0.34, 0.03))
            m.tube(curve([(x - side * a, y + b, z + up) for a, b, up in points], 12), 0.009, color, sides=6)


# --- the brick corner on the left ---


ARM_HIGH = (
    ("#b85a26", "tee", "#7a3816"),
    ("#6f9040", "tee", None),
    ("#d83e6c", "dress", "#f4a0b8"),
    ("#38363e", "hoodie", None),
    ("#c89a34", "hoodie", "#96701c"),
    ("#417c8c", "hoodie", None),
)
ARM_LOW = (
    ("#5c369a", "tee", "#8fd8e0"),
    ("#365c94", "stripes", "#a8c8e8"),
    ("#e07a98", "hoodie", "#b84e6c"),
    ("#44443a", "plaid", "#b04a34"),
    ("#c83028", "stripes", "#e8c038"),
    ("#7c3850", "dress", None),
)
SHIRTS = ((0.19, "#34343f", "vest", "#6fd0f0"), (0.52, "#e890b4", "stripes", "#fbe8f0"), (0.83, "#6e6e3a", "hoodie", "#4e4026"))


def clothes_arm(m, length, pieces):
    """A rail that stands out from a wall facing -Y and runs along it, thick with clothes: (color, kind, trim)."""
    with m.at(0, -0.01, -0.06):
        m.box(0.09, 0.03, 0.13, STEEL_DARK, bevel=0.01)
    path = curve([(0, 0, 0), (0.03, -0.14, 0.0), (length * 0.5, -0.17, 0.015), (length, -0.17, -0.03)], 16)
    m.tube(path, 0.02, STEEL_DARK, sides=8)
    with m.at(*path[-1]):
        m.ball(0.03, STEEL, sides=10)
    for k, (color, kind, trim) in enumerate(pieces):
        x, y, z = path[4 + round(k * 10.6 / (len(pieces) - 1))]
        with m.at(x, y, z - 0.03, turn=48 + 9 * math.sin(k * 2.3)):
            c.garment(m, color, kind, trim)


def lattice(m, w, h):
    """Crossed bars in a frame, before the dark."""
    m.sheet([[(x, 0.03, z) for x in (0, w)] for z in (0, h)], "#34365c")
    for k, way in itertools.product(range(-8, 9), (-1, 1)):
        # From the bottom to the top at 45 degrees, cut off at the sides.
        t1, t2 = sorted((-k * 0.15 / (way * h), (w - k * 0.15) / (way * h)))
        t1, t2 = max(0, t1), min(1, t2)
        if t2 - t1 > 0.03:
            a, b = ((k * 0.15 + way * h * t, 0.006 * way, h * t) for t in (t1, t2))
            bar(m, a, b, 0.013, "#5b5458" if way > 0 else "#7a6c6c", 6)
    for z in (0, h):
        bar(m, (0, -0.01, z), (w, -0.01, z), 0.024, STEEL_DARK)


def oval_mirror(m, w, h):
    """In a thick golden frame with beads and a crest, facing -Y and centered on the origin."""

    def ring(k, y):
        return [(x * k, y, z * k) for x, z in ellipse(w / 2, h / 2, 32)]

    frame = [ring(k, y) for k, y in ((1, 0), (1, -0.03), (0.95, -0.05), (0.87, -0.045), (0.84, -0.03), (0.8, -0.028))]
    m.loft(frame, lambda face: GOLD_LIGHT if face.normal.z > 0.35 else GOLD, open_ends=(True, True))

    def glass(p):
        shine = max(0, math.sin((p.x + p.z * 0.8) * 13 + 0.8) - 0.55)
        return mixed(mixed("#6f78a6", "#b8cce2", 0.5 + p.z / h), "#eef8ff", shine * 1.6)

    m.sheet([[*ring(k, -0.031), ring(k, -0.031)[0]] for k in (0.81, 0.6, 0.4, 0.2, 0.001)], glass, blend=True)
    for k, (x, z) in enumerate(ellipse(w / 2 * 0.96, h / 2 * 0.96, 20)):
        with m.at(x, -0.045, z):
            m.ball(0.013 if k % 5 else 0.022, GOLD_LIGHT, sides=6)
    for x, z, r in ((0.0, 0.52, 0.045), (0.07, 0.505, 0.03), (-0.07, 0.505, 0.03), (0.0, -0.52, 0.035)):
        with m.at(x, -0.04, z * h):
            m.ball(r, GOLD, scale=(1.2, 0.5, 0.8), sides=10)


def picture_frame(m, w, h, color, light, thick=0.036):
    """Around a picture on a wall that faces -Y, centered on the origin. Returns the corners of what it leaves open."""
    outline = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    shapes = ((0, 0), (0, -0.03), (thick * 0.3, -0.043), (thick * 0.85, -0.039), (thick, -0.02))
    rings = [[(x, y, z) for x, z in (inset(outline, by * math.sqrt(2)) if by else outline)] for by, y in shapes]
    m.loft(rings, lambda face: light if face.normal.z > 0.3 else color, open_ends=(True, True))
    return [(x, z) for x, _, z in rings[-1]]


def bows(m, w, h):
    """A picture of bows in a golden frame."""
    inner = picture_frame(m, w, h, GOLD_DARK, GOLD_LIGHT)
    with m.at(0, -0.022):
        cut(m, inner, 0.01, "#a84c80")
    count = round(w / 0.13)
    for k in range(count):
        with m.at(w * 0.78 * ((k + 0.5) / count - 0.5), -0.026, 0.012 * (-1) ** k, lean=20 * (-1) ** k):
            for side in (-1, 1):
                cut(m, [(0, 0), (side * 0.036, -0.022), (side * 0.036, 0.022)], 0.004, "#e8324a")
            with m.at(0, -0.004, -0.008):
                m.box(0.014, 0.006, 0.016, "#a82840")


def hat_box(m, r, color, band):
    """Round, with a lid and a ribbon."""
    m.lathe([(r * 0.95, 0), (r * 0.95, 0.12), (r, 0.12), (r, 0.17), (r * 0.94, 0.18), (0, 0.18)], color, sides=24)
    m.box(r * 0.3, r * 2.01, 0.184, band)
    for side in (-1, 1):
        with m.at(side * r * 0.22, 0, 0.2, lean=side * 24):
            m.ball(r * 0.24, band, scale=(1.2, 0.6, 0.6), sides=8)


def brick_corner(m):
    """A brick wall that stands out into the room, a teal ledge on it, and shirts above that."""
    (x1, y1), (x2, y2), h = CORNER
    length, turn = math.hypot(x2 - x1, y2 - y1), math.degrees(math.atan2(y2 - y1, x2 - x1))
    left, top = -W / 2, H - 0.06
    m.loft([[(x, y, z) for x, y in ((left, y1), (x1, y1), (x2, y2), (left, y2))] for z in (h, h + 0.03)], shades("#5fb8c0", "#438790"))
    for a, b in (((left, y1), (x1, y1)), ((x1, y1), (x2, y2))):
        bar(m, (*a, h + 0.02), (*b, h + 0.02), 0.03)

    def violet(p):
        return mixed("#9c98cc", "#5a5490", (p.z - h) / 0.8)

    for place, a, b in ((m.at(left, 0, turn=90), y1, y2), (m.at(0, y2), left, x2)):  # the walls behind the shirts glow
        with place:
            m.sheet([[(a + (b - a) * i / 6, -0.02, h + (H - h) * j / 4) for i in range(7)] for j in range(5)], violet, blend=True)
    bar(m, (-2.95, 0.9, top - 0.08), (-2.55, y2, top - 0.08), 0.02)  # more of them farther back
    for share, color, kind, trim in (
        (0.3, "#d8a840", "hoodie", "#8a5a20"),
        (0.55, "#c84a4a", "tee", "#f0e8e0"),
        (0.8, "#4a8ab8", "stripes", "#e8f0f4"),
    ):
        with m.at(-2.95 + 0.4 * share, 0.9 + (y2 - 0.9) * share, top - 0.11, turn=66, scale=1.35):
            c.garment(m, color, kind, trim)
    for x, y, r, color, band in ((-2.92, 0.72, 0.19, "#e8a0b8", "#a83a62"), (-2.5, 0.75, 0.13, "#e8dcb8", "#5a8a9a")):
        with m.at(x, y, h + 0.03):
            hat_box(m, r, color, band)
    with m.at(-2.88, 0.71, h + 0.21):
        hat_box(m, 0.14, "#8ab8d0", "#e8e4dc")
    half = (x1 - left) / 2
    with m.at(left + half, y1):
        f.brickwork(m, -half, half, 0, h, BRICK, MORTAR, BRICK_LIGHT, 5)
        with m.at(-half, 0, h + 0.04):
            lattice(m, 2 * half, top - h - 0.04)
        with m.at(0.02, -0.012, 0.46):
            oval_mirror(m, 0.48, 0.62)
        with m.at(0.02, -0.01, 0.92):
            bows(m, 0.42, 0.17)
    with m.at(x1, y1, turn=turn):
        f.brickwork(m, 0, length, 0, h, BRICK, MORTAR, BRICK_LIGHT, 11, CHANGING)
        way_in(m, length)
        for x in (0.02, length * 0.36, length * 0.68, length - 0.03):
            bar(m, (x, 0, h + 0.02), (x, 0, top + 0.05), 0.03)
            for z in (h + 0.03, top - 0.05):
                with m.at(x, 0, z):
                    m.cyl(0.044, 0.05, STEEL_DARK, sides=12)
        bar(m, (0, 0, top), (length, 0, top), 0.026)
        for share, color, kind, trim in SHIRTS:
            with m.at(length * share, -0.03, top - 0.03, scale=1.5, turn=-8):
                c.garment(m, color, kind, trim)
        with m.at(length * 0.19, 0.0, top - 0.03, scale=1.42, turn=-8):  # a white one under the vest
            c.garment(m, "#e0deda", "tee", "#c0bebc")
        for z, pieces in ((0.98, ARM_HIGH), (0.53, ARM_LOW)):
            with m.at(0.14, 0, z):
                clothes_arm(m, 0.58, pieces)
    changing_room(m)


def way_in(m, length):
    """To the changing room, in a wall that faces -Y: how thick that is, and a rail with rings for a purple curtain, of which the part
    beside the way in hangs still."""
    (start, end, top), rail = CHANGING, CORNER[2] - 0.05
    for x in (start - 0.02, end + 0.02):
        with m.at(x, 0.03):
            m.box(0.05, 0.09, top, "#7a4a3e", bevel=0.01)
    with m.at((start + end) / 2, 0.03, top):
        m.box(end - start + 0.09, 0.09, 0.05, "#7a4a3e", bevel=0.01)
    for a, b in ((0, start), (end, length)):  # what is seen of the wall from inside
        m.sheet([[(x, 0.07, z) for x in (b, a)] for z in (0, CORNER[2])], WALL_LOW)
    bar(m, (start - 0.06, -0.1, rail), (length - 0.02, -0.1, rail), 0.022, STEEL_DARK)
    for x in (start - 0.04, length - 0.05):
        bar(m, (x, 0, rail), (x, -0.11, rail), 0.018, STEEL_DARK)
    for k in range(10):
        with m.at(start + 0.03 + k * 0.095, -0.1, rail - 0.04, lean=90):
            g.hoop(m, [(0.024, -0.006), (0.034, 0), (0.024, 0.006)], STEEL_LIGHT, sides=10)
    with m.at((end + length) / 2 + 0.01, -0.1, 0.015):
        f.curtain(m, length - end - 0.04, rail - 0.04, ("#7a5096", "#64407e"), folds=3)


def changing_room(m):
    """Behind the brick corner and under its ledge: a mirror, a stool, and clothes on hooks, in the light of a bulb."""
    (x1, y1), (x2, _), h = CORNER
    left = -W / 2
    m.sheet([[(x, y1 + 0.07, z) for x in (x1, left)] for z in (0, h)], WALL_LOW)
    with m.at(-2.55, 1.7, 0.004):
        f.rug(m, 0.4, 0.34, "#8a3a5a", "#c88a5a")
    with m.at(left + 0.02, 1.66, 0.52, turn=90):
        (x1, z1), (x2, z2) = picture_frame(m, 0.44, 0.84, GOLD_DARK, GOLD_LIGHT)[::2]
        m.sheet(
            [[(x, -0.024, z) for x in (x1, 0.02, x2)] for z in (z1, 0, z2)], lambda p: mixed("#7f98a8", "#dcecf2", 0.5 + p.z), blend=True
        )
    with m.at(-2.98, 0.95):
        m.lathe([(0.12, 0), (0.12, 0.012), (0.03, 0.03), (0.03, 0.13), (0.13, 0.14), (0.135, 0.18), (0, 0.19)], "#a84a62", sides=16)
    with m.at(-2.45, D / 2 - 0.03, 0.86):
        m.box(0.8, 0.03, 0.05, "#8a5a34", bevel=0.008)
        for x, color, kind, trim in (
            (-0.26, "#3f8a9a", "hoodie", None),
            (0.0, "#d8a838", "dress", "#a8702a"),
            (0.24, "#a8405a", "tee", "#f0d8d8"),
        ):
            with m.at(x, -0.06):
                c.garment(m, color, kind, trim)
    with m.at(-2.5, 1.35, h - 0.06):
        m.ball(0.05, "#fff0b8", sides=12, material="glow")
    m.lamp(-2.5, 1.35, h - 0.2, "#ffd9a0", 1.6, 1.3)
    m.spot("tryOn", -2.55, 1.7, turn=-90)


# --- the mirror and the chairs before it ---


def bulb(m, r=0.058):
    """A round lamp in its socket, on a wall that faces -Y."""
    with m.at(tilt=90):
        m.cyl(r * 0.62, 0.03, STEEL, sides=10)
    with m.at(0, -0.03 - r * 0.8):
        m.ball(r, "#ffe99a", sides=10, material="glow")
        with m.at(0, -r * 0.55, r * 0.3):
            m.ball(r * 0.6, "#fffbe0", scale=(1, 0.8, 1), sides=6, material="glow")


FRONT = [
    (-1.05, 0.25),
    (-1.02, 0.47),
    (-0.86, 0.6),
    (-0.62, 0.57),
    (-0.4, 0.43),
    (-0.15, 0.37),
    (0.2, 0.36),
    (0.48, 0.39),
    (0.7, 0.47),
    (0.88, 0.5),
    (1.0, 0.4),
    (1.03, 0.2),
]
"""How deep the dressing table is along the wall: narrow where one walks behind the chairs."""


def dressing_table(m):
    """A curved teal top along the wall, a mirror with bulbs around it, and what one needs there. Faces -Y."""
    line = [(x, y) for x, y, _ in curve([(x, -deep, 0) for x, deep in FRONT], 40)]
    layers = (
        (0.09, 0, "#0c4242"),
        (0.09, 0.05, "#0c4242"),
        (0.06, 0.052, "#125a56"),
        (0.06, 0.29, "#125a56"),
        (0, 0.3, "#1d7268"),
        (0, 0.335, "#1d7268"),
        (0.012, 0.35, "#6fd4c0"),
    )

    def color(face):
        z = face.calc_center_median().z
        return "#349886" if z > 0.349 else next(shade for _, top, shade in layers if z <= top)

    rings = []
    for by, z, _ in layers:
        rings.append([(x * (1 - by * 0.5), y + by, z) for x, y in line] + [(1.03 * (1 - by * 0.5), 0, z), (-1.05 * (1 - by * 0.5), 0, z)])
    m.loft(rings, color)
    mirror(m)
    for x, y, thing in ((-0.9, -0.36, wig), (-0.2, -0.2, perfume), (0.28, -0.2, brushes), (0.86, -0.3, hair_dryer)):
        with m.at(x, y, 0.35):
            thing(m)
    for x, y, colors in (
        (-0.5, -0.17, ("#e87aad", "#8a3fa0", "#f1dfb0")),
        (0.03, -0.14, ("#f4c84a", "#e87aad", "#d8f0f0")),
        (0.55, -0.16, ("#8a5a34", "#5fd8d0", "#c93478")),
    ):
        with m.at(x, y, 0.35):
            d.bottles(m, 3, colors, h=0.12, gap=0.07)


def mirror(m):
    """In a steel frame that leans, with bulbs along its edge."""
    shape = [(-0.98, 0.38), (0.86, 0.38), (0.94, 1.38), (-1.0, 1.3)]
    layers = ((0, 0), (0, -0.05), (0.02, -0.065), (0.15, -0.06), (0.165, -0.045))
    rings = [[(x, y, z) for x, z in (inset(shape, by) if by else shape)] for by, y in layers]
    m.loft(rings, lambda face: STEEL_LIGHT if face.normal.z > 0.4 else "#7a767e", open_ends=(True, True))
    a, b, c, e = inset(shape, 0.16)

    def point(u, v):
        low, high = ([p + (q - p) * u for p, q in zip(*ends, strict=True)] for ends in ((a, b), (e, c)))
        return low[0] + (high[0] - low[0]) * v, -0.047, low[1] + (high[1] - low[1]) * v

    def glass(p):
        shine = max(0, math.sin((p.x + p.z * 1.3) * 5.0 - 0.6) - 0.5) * 1.5
        edge = max(0, min(p.x - a[0], b[0] - p.x, p.z - a[1], c[1] - p.z))
        return mixed(mixed(mixed("#86a8b2", "#c4e0e6", (p.z - 0.4) * 1.1), "#f4ffff", shine), "#ffe9a8", 0.55 * math.exp(-edge / 0.09))

    m.sheet([[point(i / 28, j / 14) for i in range(29)] for j in range(15)], glass, blend=True)
    edge = inset(shape, 0.085)
    for start, end in itertools.pairwise(edge[1:] + edge[:1]):  # none along the table
        count = round(math.dist(start, end) / 0.2)
        for k in range(count):
            x, z = (p + (q - p) * (k + 0.5) / count for p, q in zip(start, end, strict=True))
            with m.at(x, -0.06, z):
                bulb(m)
    with m.at(0.86, -0.08, 1.36, tilt=8, lean=12):  # somebody left it there
        m.lathe([(0.15, 0.01), (0.155, 0.018), (0.09, 0.012), (0.082, 0.05), (0.074, 0.105), (0.05, 0.12), (0, 0.105)], "#7c7882", sides=20)
        g.hoop(m, [(0.09, 0.014), (0.086, 0.044)], "#403c46", sides=20)


def wig(m):
    """Dark purple hair on a wooden head, with a bow."""
    m.lathe(
        [(0.07, 0), (0.07, 0.015), (0.03, 0.03), (0.03, 0.06), (0.055, 0.085), (0.07, 0.14), (0.055, 0.2), (0, 0.225)], "#d8c698", sides=16
    )
    for k in range(15):
        a = math.radians(-50 + 280 * k / 14)
        x, y = math.cos(a), math.sin(a)
        lock = [
            (0.02 * x, 0.02 * y, 0.235),
            (0.075 * x, 0.075 * y, 0.19),
            (0.095 * x, 0.095 * y, 0.1),
            (0.1 * x, 0.1 * y + 0.01 * (k % 2), 0.03),
        ]
        m.tube(curve(lock, 7), 0.021, ("#432570", "#321c54", "#543088")[k % 3], sides=6)
    with m.at(z=0.222):
        m.ball(0.045, "#432570", scale=(1, 1, 0.5), sides=12)
    for side in (-1, 1):
        with m.at(0.03 + side * 0.03, -0.07, 0.225, lean=side * 20):
            m.ball(0.03, "#a85ad8", scale=(1.1, 0.5, 0.7), sides=8)


def perfume(m):
    """A flask with a round stopper and a small box, on a tray."""
    m.lathe([(0.11, 0), (0.115, 0.012), (0.1, 0.012), (0, 0.006)], GOLD, sides=18, squash=0.7)
    with m.at(0.02, 0, 0.01):
        m.lathe([(0.035, 0), (0.045, 0.03), (0.03, 0.06), (0.012, 0.07), (0.012, 0.085), (0.024, 0.1), (0, 0.118)], "#8a5a30", sides=14)
    with m.at(-0.055, 0.01, 0.01):
        m.box(0.045, 0.03, 0.06, "#e87aad", bevel=0.008)
        with m.at(z=0.06):
            m.ball(0.018, GOLD_LIGHT, sides=8)


def brushes(m):
    m.lathe([(0.032, 0), (0.038, 0.075), (0.03, 0.075), (0, 0.02)], "#e8e2d8", sides=14)
    for k, color in enumerate(("#c93478", "#3f78c4", "#e8a32e", "#5e3a22")):
        a = k * 1.7
        with m.at(0.012 * math.cos(a), 0.012 * math.sin(a), 0.03, tilt=12 * math.cos(a), lean=12 * math.sin(a)):
            m.cyl(0.006, 0.12, color, sides=6)
            with m.at(z=0.12):
                m.ball(0.014, "#4a3428", scale=(1, 1, 1.4), sides=6)


def hair_dryer(m):
    """Lying on its side, its cord over the edge."""
    with m.at(0, 0, 0.075, turn=-55):
        with m.at(tilt=90), m.at(z=-0.09):
            body = [
                (0, 0),
                (0.04, 0.005),
                (0.062, 0.035),
                (0.062, 0.08),
                (0.045, 0.13),
                (0.04, 0.2),
                (0.046, 0.205),
                (0.036, 0.205),
                (0, 0.16),
            ]
            m.lathe(body, shades("#c8c5c4", "#979496"), sides=16)
            with m.at(z=0.112):
                m.cyl(0.055, 0.014, "#5a565c", sides=16)
        with m.at(0.02, 0.02, -0.01, lean=68):
            m.box(0.035, 0.04, 0.13, "#8b888c", bevel=0.01)
    cord = [
        (-0.06, 0.05, 0.03),
        (0.06, 0.06, 0.012),
        (0.13, -0.04, 0.012),
        (0.1, -0.15, 0.012),
        (0.12, -0.22, -0.02),
        (0.11, -0.235, -0.2),
        (0.03, -0.2, -0.3),
    ]
    m.tube(curve(cord, 26), 0.01, "#6b7076", sides=8)


def pad(m, w, deep, h, color, r=0.03):
    """A flat cushion with round corners."""
    a, b = w / 2, deep / 2
    corners = [(-a, r - b), (r - a, -b), (a - r, -b), (a, r - b), (a, b - r), (a - r, b), (r - a, b), (-a, b - r)]
    shape = loop(corners, 24)
    layers = ((0.012, 0), (0, 0.014), (0, h - 0.022), (0.01, h - 0.007), (min(0.04, r * 0.75), h))
    m.loft([[(x, y, z) for x, y in (inset(shape, by) if by else shape)] for by, z in layers], color, smooth=True)


def salon_chair(m, kind):
    """High and red, on one leg, with a rest for the head. Faces -Y."""
    m.lathe([(0.16, 0), (0.16, 0.012), (0.13, 0.025), (0.04, 0.035), (0.034, 0.08), (0, 0.08)], RED_DARK, sides=20)
    with m.at(0, -0.02, 0.06):
        pad(m, 0.35, 0.34, 0.03, RED_DARK)
        with m.at(z=0.026):
            pad(m, 0.36, 0.35, SEAT - 0.086, RED)
    with m.at(0, 0.135, SEAT - 0.02, tilt=-13):
        with m.at(0, 0.035, 0.0):
            m.box(0.35, 0.09, 0.45, "#8c2e3c", bevel=0.03)
        for k, w in enumerate((0.33, 0.335, 0.325, 0.29)):  # padded across
            with m.at(0, 0.045, k * 0.107 + 0.05, tilt=90):
                pad(m, w, 0.102, 0.085, RED, 0.024)
        for x in (-0.045, 0.045):
            bar(m, (x, 0.03, 0.4), (x, 0.03, 0.5), 0.011)
        with m.at(0, 0.055, 0.535, tilt=90):
            pad(m, 0.19, 0.11, 0.08, RED)
    for side in (-1, 1):
        for y, top in ((0.06, 0.02), (-0.1, -0.09)):
            m.tube(curve([(side * 0.15, y, 0.1), (side * 0.215, y, 0.13), (side * 0.215, top, 0.23)], 7), 0.014, STEEL, sides=8)
        with m.at(side * 0.215, -0.03, 0.225):
            m.box(0.075, 0.27, 0.04, "#40323a", bevel=0.015)
    m.spot(kind, y=-0.04, z=SEAT)


FISH = (
    (0, 0.1, 0.05, 0.05),
    (0.12, 0.23, 0.15, 0.13),
    (0.36, 0.28, 0.26, 0.23),
    (0.62, 0.2, 0.2, 0.18),
    (0.85, 0.07, 0.09, 0.09),
    (1, 0.03, 0.06, 0.06),
)
"""From mouth to tail: how far along, half its width, and its height above and below the middle."""


def fish(m):
    """Great and golden, its head toward the viewer and its tail up, in glasses for films in three dimensions."""

    def skin(t, angle, out=0.0):
        """A point so far from its mouth to its tail, and so far around, from its left side over its back."""
        (a, *one), (b, *other) = next(pair for pair in itertools.pairwise(FISH) if t <= pair[1][0])
        k = (t - a) / (b - a)
        wide, high, low = (p + (q - p) * k * k * (3 - 2 * k) + out for p, q in zip(one, other, strict=True))
        up = math.sin(angle)
        return -wide * math.cos(angle), 0.82 * t - 0.42 - 0.1 * t**3, 0.42 * t**2.6 + (high if up > 0 else low) * up

    def scales(face):
        x, y, z = face.calc_center_median()
        base = mixed("#96690c", "#d8a516", 0.62 + 0.5 * face.normal.z)
        ring = math.floor((y + 0.45) * 21) + math.floor(math.atan2(z - 0.42 * max(0, y + 0.42) ** 2.6, x) * 3.5)
        return mixed(base, "#8a5e0a", 0.2) if ring % 2 and y > -0.05 else base

    m.loft([[skin(k / 26, math.tau * i / 26) for i in range(26)] for k in range(27)], scales, smooth=True)
    dark, line = "#b07c0e", "#6e4a0a"
    with m.at(0, 0.29, 0.4, tilt=52):
        for side in (-1, 1):
            lobe = [(0, 0), (0.12, side * 0.06), (0.36, side * 0.26), (0.48, side * 0.28), (0.4, side * 0.13), (0.24, 0)]
            fin(m, lobe, 0.036, "#c48e14")
            for k in range(3):
                bar(m, (0, 0.08, side * 0.03), (0, 0.3 + k * 0.05, side * (0.08 + 0.06 * k)), 0.024, dark, 6)
    for side in (-1, 1):
        with m.at(side * 0.24, 0.0, -0.08, lean=side * -70):
            fin(m, [(-0.06, 0), (0.1, 0.02), (0.2, 0.17), (0.1, 0.2)], 0.022, dark)
        gill = [skin(0.42 + 0.05 * math.cos(a), math.pi / 2 - side * (math.pi / 2 - a), 0.008) for a in (k / 5 - 0.9 for k in range(10))]
        m.tube(gill, 0.01, line, sides=6)
    fin(m, [(-0.14, 0.2), (0.0, 0.4), (0.16, 0.43), (0.27, 0.36), (0.2, 0.2)], 0.028, dark)
    lip = [skin(t, angle, 0.008) for t, angle in ((0.2, -0.3), (0.12, -0.2), (0.04, -0.1))]
    m.tube(curve([*lip, (-0.06, -0.436, -0.012), (0.06, -0.436, -0.012), *((-x, y, z) for x, y, z in lip[::-1])], 25), 0.014, line, sides=6)
    with m.at(0, -0.35, 0.13, tilt=-24):
        for side, light in ((-1, "#c8202a"), (1, "#2a52c4")):
            rim = [(side * x, z) for x, z in ((0.03, 0.055), (0.12, 0.0), (0.33, 0.035), (0.35, 0.19), (0.03, 0.17))]
            rim = rim if side > 0 else rim[::-1]
            cut(m, rim, 0.03, "#e6edf6", back_face=True)
            with m.at(0, -0.006):
                cut(m, inset(rim, 0.034), 0.01, light, material="glow")
            with m.at(side * 0.19, -0.009, 0.045):
                g.shine(m, -0.045, 0, 0.1, 0.025, 0.07, mixed(light, "#ffffff", 0.3), material="glow")
            m.tube([(side * 0.34, 0.02, 0.13), (side * 0.345, 0.14, 0.13), (side * 0.3, 0.28, 0.12)], 0.014, "#d4dee8", sides=6)
        with m.at(0, 0.013, 0.12):
            m.box(0.1, 0.03, 0.035, "#e6edf6")


# --- the till and the shelves ---


def counter(m, w=1.2, deep=0.36):
    """Bricks under a top of pale wood with round corners. Faces -Y; one stands behind it."""

    def rounded(grow, r):
        corners = ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180))
        turns = [(sx, sy, math.radians(a + k * 22.5)) for sx, sy, a in corners for k in range(5)]
        return [(sx * ((w + grow) / 2 - r) + r * math.cos(a), sy * ((deep + grow) / 2 - r) + r * math.sin(a)) for sx, sy, a in turns]

    for grow, low, high, color in ((0.03, 0, 0.05, "#33242c"), (0.02, 0.27, 0.3, "#523430")):
        m.loft([[(x, y, z) for x, y in rounded(grow, 0.05)] for z in (low, high)], color)
    with m.at(z=0.05):
        m.box(w - 0.03, deep - 0.03, 0.22, MORTAR)
    for turn, wide, out in ((0, w, deep), (90, deep, w), (-90, deep, w)):
        with m.at(turn=turn), m.at(0, -out / 2 + 0.012):
            f.brickwork(m, -wide / 2 + 0.01, wide / 2 - 0.01, 0.05, 0.27, BRICK, MORTAR, BRICK_LIGHT, 7)
    top = ((0.11, 0.3), (0.13, 0.306), (0.13, 0.35), (0.12, TABLE + 0.06))
    m.loft([[(x, y, z) for x, y in rounded(grow, 0.07)] for grow, z in top], shades("#b89d8c", "#7c5c50"))


def desk_chair(m):
    """Blue, on a steel foot. Faces -Y."""
    m.lathe([(0.12, 0), (0.12, 0.012), (0.03, 0.03), (0.022, 0.14), (0, 0.14)], STEEL, sides=16)
    with m.at(z=0.135):
        pad(m, 0.25, 0.23, 0.05, "#3786a8")
    m.tube(curve([(0, 0.08, 0.15), (0, 0.15, 0.18), (0, 0.15, 0.32)], 7), 0.016, STEEL, sides=8)
    with m.at(0, 0.15, 0.36, tilt=82):
        pad(m, 0.26, 0.19, 0.045, "#4090b2")


def headgear(m, kind):
    with m.at(z=g.headstand(m, 0.07)):
        g.hat(m, kind)


def jumpers(m, *colors):
    for k, color in enumerate(colors):
        with m.at((k - (len(colors) - 1) / 2) * 0.17):
            g.folded(m, color, 4 + k, 0.15)


def boots(m):
    for x, turn in ((-0.055, 12), (0.055, -4)):
        with m.at(x, turn=turn):
            d.boot(m, "#c8483c")


def ball(m):
    beach_ball(m, 0.105, ("#e8483c", "#f8f4ea", "#f0c83c", "#f8f4ea", "#3f8fd0", "#f8f4ea"))


def tree_of_glasses(m, color="#2f8a4a"):
    """A post with three pairs."""
    m.lathe([(0.08, 0), (0.08, 0.012), (0.018, 0.025), (0.014, 0.3), (0, 0.31)], "#6a4a34", sides=12)
    for z, rim, lens in ((0.07, "#e8483c", "#5a2030"), (0.16, color, "#1c2a24"), (0.25, "#3f78c4", "#182848")):
        with m.at(0, -0.045, z):
            c.spectacles(m, rim, lens, 0.18, square=z < 0.2)


SHELVES: tuple[tuple[tuple[Any, ...], ...], ...] = (
    # The lowest first, and each from the back of the room to the front.
    ((headgear, 1), (c.flower_ring,), (boots,), (c.handbag,), (jumpers, "#5f9ad0", "#e8d8a8"), (ball,), (headgear, 0)),
    (
        (c.scarf,),
        (c.party_hat,),
        (jumpers, "#dc9038", "#4f9c94"),
        (headgear, 6),
        (tree_of_glasses,),
        (c.flower_ring, ("#a86ad8", "#f4e8d8", "#6ac0e0")),
        (gear.rucksack, "#5a7ad0", "#3a52a0"),
    ),
    (
        (headgear, 4),
        (gear.rucksack, "#d97a28", "#a85a1a"),
        (c.handbag, "#4a9a6a", "#2a6a44"),
        (c.scarf, "#3f78c4", "#f4ecdc"),
        (headgear, 7),
        (c.party_hat, ("#5fc0d8", "#f4ecdc", "#e8483c")),
        (headgear, 5),
    ),
)


def lit_shelves(m, w, low, high):
    """Compartments with light behind what stands in them, over a cupboard. On a wall facing -Y; the back of the room is at -X."""
    deep, columns, rows = 0.24, len(SHELVES[0]), len(SHELVES)
    wood = shades("#ece0bc", "#d0bb90")
    cell, tall = w / columns, (high - low) / rows

    def light(p):
        i, j = ((p.x / cell + columns / 2) % 1 - 0.5) * 2, ((p.z - low) / tall) % 1
        return mixed("#fff2c0", "#f0b45c", 0.75 * max(abs(i), abs(j - 0.55) * 1.6) ** 2)

    steps = columns * 6
    sheet = [[(w * (i / steps - 0.5), -0.03, low + (high - low) * j / 18) for i in range(steps + 1)] for j in range(19)]
    m.sheet(sheet, light, blend=True, material="glow")
    for j in range(rows + 1):
        with m.at(0, -deep / 2, low + j * tall - 0.015):
            m.box(w + 0.04, deep, 0.026, wood, bevel=0.006)
    for i in range(columns + 1):  # less deep than the boards, or one would only see these from the front of the room
        with m.at(-w / 2 + i * cell, -0.07, low):
            m.box(0.022, 0.14, high - low, "#efcd86", material="glow")
    with m.at(0, -deep / 2):
        with m.at(z=high + 0.012):
            m.box(w + 0.1, deep + 0.05, 0.04, "#7a5c80", bevel=0.012)
        m.box(w + 0.02, deep - 0.02, low - 0.02, "#5d4054")
        with m.at(0, -0.01):
            m.box(w + 0.03, deep, 0.06, SKIRTING, bevel=0.01)
        for i in range(columns):
            with m.at(-w / 2 + (i + 0.5) * cell, -deep / 2 + 0.006, 0.08):
                m.box(cell - 0.03, 0.02, low - 0.13, "#74526a", bevel=0.008)
                with m.at(0, -0.01, 0.03):
                    m.box(cell - 0.1, 0.012, low - 0.19, "#65465a", bevel=0.005)
                with m.at((cell / 2 - 0.045) * (-1) ** i, -0.02, low * 0.42):
                    m.ball(0.014, GOLD_LIGHT, sides=8)
    for j, row in enumerate(SHELVES):
        for i, (thing, *how) in enumerate(row):
            with m.at(-w / 2 + (i + 0.5) * cell, -deep * 0.52, low + j * tall + 0.014, turn=26 + 9 * math.sin(i * 2.3 + j), scale=1.2):
                thing(m, *how)


def arch(m):
    """A brick arch before the back wall, from a pier beside the door over to the right wall."""
    left, wide, deep, spring, count = 2.07, 0.2, 0.26, 1.08, 13
    front, tall = D / 2 - deep, spring / count
    with m.at(left + wide / 2, front + deep / 2):
        m.box(wide - 0.02, deep - 0.02, spring, MORTAR)
    for row, k in itertools.product(range(count), range(2)):
        with m.at(left + wide / 2, front + deep * (0.25 + 0.5 * k), row * tall):
            color = BRICK_LIGHT if (row * 5 + k) % 11 == 3 else BRICK[(row * 3 + k * 2) % 4]
            m.box(wide + 0.012 * ((row + k) % 2), deep / 2 - 0.006, tall - 0.007, color, bevel=0.007)
    middle, rx, rz = W / 2 + 0.02, W / 2 + 0.02 - left - wide, 0.6

    def on_arch(out, t):
        return middle + (rx + out) * math.cos(t), spring + (rz + out) * math.sin(t)

    turns = [math.pi - math.pi / 2 * k / 13 for k in range(14)]
    with m.at(0, front):
        for k, (a, b) in enumerate(itertools.pairwise(turns)):
            color = BRICK_LIGHT if k % 6 == 2 else BRICK[k * 3 % 4]
            with m.at(0, 0.008 * (k % 2)):
                wedge = [on_arch(out, t) for out, t in ((0, a - 0.008), (wide, a - 0.008), (wide, b + 0.008), (0, b + 0.008))]
                cut(m, wedge, deep, lambda face, color=color: "#cc957a" if face.normal.z < -0.2 else color)
        m.sheet([[(x, 0.02, z) for x, z in (on_arch(out, t) for t in turns)] for out in (0.01, wide - 0.01)], MORTAR)


def portrait(m):
    """Our own model of the season: in a wide red hat and pearls, before rays of light. Faces -Y, centered on the origin."""
    inner = picture_frame(m, 0.6, 0.84, "#352a42", "#6c5e82", 0.042)
    (x1, z1), (x2, z2) = inner[0], inner[2]

    def patch(points, color, layer):
        with m.at(0, -0.02 - 0.0035 * layer):
            cut(m, [(max(x1, min(x2, x)), max(z1, min(z2, z))) for x, z in points], 0.0035, color)

    def oval(rx, rz, x=0.0, z=0.0, count=28, lean=0.0):
        c, k = math.cos(lean), math.sin(lean)
        return [(x + a * c - b * k, z + a * k + b * c) for a, b in ellipse(rx, rz, count)]

    patch(inner, "#4a4fa8", 0)
    for k in range(12):  # from behind its head to the edges
        ends = []
        for t in (math.tau * k / 12, math.tau * (k + 0.42) / 12):
            c, up = math.cos(t) + 1e-6, math.sin(t) + 1e-6
            reach = min((x2 if c > 0 else x1) / c, ((z2 if up > 0 else z1) - 0.05) / up)
            ends.append((c * reach, 0.05 + up * reach))
        patch([(0, 0.05), *ends], "#8a90e0", 1)
    body, coat, white = "#2f8f8a", "#d8455a", "#f4f2ea"
    patch(oval(0.235, 0.24, 0, -0.33), body, 2)
    patch(oval(0.16, 0.2, 0.015, -0.33), white, 3)
    patch(oval(0.155, 0.16, 0, -0.02), body, 4)
    patch(oval(0.1, 0.085, 0.01, -0.045), white, 5)
    for side in (-1, 1):
        patch([(side * 0.24, -0.42), (side * 0.21, -0.23), (side * 0.125, -0.16), (side * 0.075, -0.42)], coat, 5)
        eye = 0.01 + side * 0.05
        patch(oval(0.026, 0.034, eye, 0.0, 14), "#ffffff", 6)
        patch(oval(0.014, 0.022, eye + 0.005, -0.004, 12), "#221c2c", 7)
        patch([(eye - 0.034, 0.022), (eye + 0.034, 0.022), (eye + 0.026, 0.04), (eye - 0.026, 0.04)], body, 8)
    for k in range(9):
        t = math.pi * (1 + (k + 0.5) / 9)
        patch(oval(0.018, 0.018, 0.005 + 0.115 * math.cos(t), -0.15 + 0.07 * math.sin(t), 10), "#fffaf0", 6)
    patch(oval(0.062, 0.03, 0.012, -0.062, 18), "#f0962c", 7)
    patch(oval(0.05, 0.008, 0.012, -0.065, 12), "#b86414", 8)
    patch(oval(0.26, 0.055, 0.0, 0.09, 30, 0.16), "#a82a3e", 8)
    patch(oval(0.125, 0.1, -0.014, 0.155, 24, 0.16), "#c83a4e", 9)
    patch(oval(0.13, 0.022, -0.006, 0.1, 20, 0.16), "#f4d060", 10)
    patch(oval(0.045, 0.04, 0.1, 0.13, 12), "#f4e8d0", 11)
    patch(oval(0.016, 0.014, 0.1, 0.13, 10), "#e8a03c", 12)


def pendant(m, drop):
    """A steel shade with holes in it over a bright bulb, low enough to be seen from above. Hangs down from the origin."""
    bar(m, (0, 0, -drop), (0, 0, 0), 0.009, STEEL_DARK, 6)
    with m.at(z=-drop - 0.12):
        shade = [(0.13, 0.0), (0.134, 0.014), (0.1, 0.05), (0.055, 0.075), (0.038, 0.08), (0.034, 0.11), (0.016, 0.125), (0, 0.125)]
        m.lathe(shade, "#747176", sides=24)
        for x, y in ellipse(0.082, 0.082, 9):
            with m.at(x, y, 0.06):
                m.ball(0.0115, "#fff0a8", scale=(1, 1, 0.5), sides=6, material="glow")
        g.hoop(m, [(0.06, -0.03), (0.12, 0.004)], "#ffe9a0", material="glow")
        with m.at(z=-0.075):
            m.ball(0.07, "#ffef9a", sides=16, material="glow")


def chest(m, w=0.4, deep=0.27, h=0.17):
    """Red with golden bands, and full of gold. Faces -Y."""
    for side in (-1, 1):
        with m.at(0, side * (deep / 2 - 0.012)):
            m.box(w, 0.024, h, "#982a32")
        with m.at(side * (w / 2 - 0.012)):
            m.box(0.024, deep, h, "#982a32")
    for z, high in ((0, 0.035), (h - 0.025, 0.035)):
        for side in (-1, 1):
            with m.at(0, side * deep / 2, z):
                m.box(w + 0.014, 0.014, high, shades(GOLD_LIGHT, GOLD), bevel=0.004)
            with m.at(side * w / 2, 0, z):
                m.box(0.014, deep + 0.014, high, shades(GOLD_LIGHT, GOLD), bevel=0.004)
            for x in (-1, 1):
                with m.at(x * (w / 2 - 0.022), side * deep / 2):
                    m.box(0.056, 0.018, h, GOLD, bevel=0.004)
                    if side < 0:
                        with m.at(0, -0.01, 0.045 + z * 0.4):
                            m.ball(0.009, GOLD_LIGHT, sides=6)

    def heap(p):
        return mixed("#b8700c", "#e8b848", 0.5 + 0.5 * math.sin(p.x * 60) * math.sin(p.y * 70))

    xs, ys = ([(k / 8 - 0.5) * (size - 0.05) for k in range(9)] for size in (w, deep))
    m.sheet([[(x, y, 0.13 - 1.1 * (x * x + 1.5 * y * y)) for x in xs] for y in ys], heap, blend=True, material="glow")
    for k in range(16):
        x, y = 0.14 * math.sin(k * 2.4) * (k / 16) ** 0.5, 0.075 * math.cos(k * 2.4) * (k / 16) ** 0.5
        with m.at(x, y, 0.133 - 1.1 * (x * x + 1.5 * y * y), tilt=25 * math.sin(k), lean=25 * math.cos(k * 1.7)):
            m.cyl(0.022, 0.006, ("#f0c040", "#d89418")[k % 2], sides=12, material="glow")
    for x, y, color in ((-0.09, -0.03, "#e83a5a"), (0.08, 0.02, "#3ac0d8"), (0.02, -0.06, "#7adf6a")):
        with m.at(x, y, 0.135):
            m.ball(0.018, color, scale=(1, 1, 0.8), sides=6)


def poufs(m):
    """Two padded stools: a round green one and a square one."""
    green, seam = "#769a3a", "#516c24"
    with m.at(1.0, 0.0, turn=-72):
        for x, y in ((0.092, 0.092), (-0.092, 0.092), (-0.092, -0.092), (0.092, -0.092)):
            with m.at(x, y):
                m.cyl(0.018, 0.05, "#a8642c", top=0.026, sides=8)
        side = [
            (0.17, 0.035),
            (0.205, 0.06),
            (0.21, 0.11),
            (0.2, 0.155),
            (0.205, 0.165),
            (0.195, 0.185),
            (0.13, 0.208),
            (0.03, 0.203),
            (0, 0.197),
        ]
        m.lathe(side, green, sides=28)
        m.tube([(x, y, 0.158) for x, y in [*ellipse(0.206, 0.206, 28), (0.206, 0)]], 0.007, seam, sides=6)
        with m.at(z=0.203):
            m.ball(0.018, seam, scale=(1, 1, 0.6), sides=10)
            for x, y in ellipse(1, 1, 8):
                m.tube([(r * x, r * y, z) for r, z in ((0.02, 0), (0.09, 0.002), (0.165, -0.01))], 0.004, seam, sides=5)
        m.spot("watch", z=0.21)
    with m.at(0.7, -0.38, turn=-62):
        for x, y in itertools.product((-0.13, 0.13), repeat=2):
            with m.at(x, y):
                m.box(0.04, 0.04, 0.05, "#a8642c", top=(1.2, 1.2))
        with m.at(z=0.045):
            m.box(0.36, 0.36, 0.13, "#625c32", bevel=0.02)
        with m.at(z=0.165):
            m.box(0.37, 0.37, 0.045, "#777040", bevel=0.02)
        for x, y in itertools.product((-0.09, 0.09), repeat=2):
            with m.at(x, y, 0.21):
                m.ball(0.014, "#3e3a20", scale=(1, 1, 0.5), sides=8)
                for a in (0.7, 2.2):
                    c, k = 0.035 * math.cos(a), 0.035 * math.sin(a)
                    bar(m, (-c, -k, -0.001), (c, k, -0.001), 0.004, "#4c4828", 5)
        m.spot("watch", z=0.21)


def glasses_stand(m):
    """A round stand with glasses all about it, and a green wig in dark ones on top."""
    m.lathe([(0.2, 0), (0.2, 0.03), (0.17, 0.045), (0.155, 0.06), (0.155, 0.42), (0.165, 0.43)], "#4a4630", sides=24)
    for z, r, color in ((0.42, 0.2, "#9c7040"), (0.46, 0.185, "#7e5630"), (0.5, 0.155, "#a87c4a"), (0.535, 0.13, "#7e5630")):
        with m.at(z=z):
            m.lathe([(r * 0.94, 0), (r, 0.01), (r, 0.03), (r * 0.92, 0.04), (0, 0.04)], color, sides=20)
    pairs = (
        ("#e8c83c", "#5a4a20"),
        ("#d8382c", "#4a1a20"),
        ("#8a5ad8", "#2a1a4a"),
        ("#4aa84a", "#1c3a20"),
        ("#f08ab0", "#6a2a48"),
        ("#3f8fd0", "#1c3050"),
    )
    for (row, z), k in itertools.product(enumerate((0.33, 0.21, 0.1)), range(-2, 3)):
        with m.at(turn=k * 360 / 9 + row * 14 - 14), m.at(0, -0.165, z):
            c.spectacles(m, *pairs[(k + row * 2) % 6], 0.13, square=(k + row) % 2 == 0)
    with m.at(z=0.66):
        m.ball(0.1, "#418a2c", scale=(1, 0.95, 0.9), sides=14)
        for k in range(26):
            a, up = k * 2.4, 1 - (k + 0.5) / 26 * 1.25
            flat = math.sqrt(max(0, 1 - up * up))
            with m.at(0.1 * flat * math.cos(a), 0.095 * flat * math.sin(a), 0.095 * up):
                m.ball(0.032, ("#52a038", "#418a2c", "#60b044")[k % 3], sides=6)
        with m.at(0, -0.125):
            c.spectacles(m, "#1c1a20", "#33313a", 0.2, square=True)


def show_bill(m):
    """What is on tonight, in a frame on a wall that faces -Y, centered on the origin."""
    inner = picture_frame(m, 0.52, 0.72, GOLD_DARK, GOLD_LIGHT, 0.04)
    with m.at(0, -0.022):
        cut(m, inner, 0.01, "#3a2a5c")
    for k in range(5):  # beams of light
        with m.at(0, -0.026, -0.3):
            turns = [math.radians(k * 17 - 34 + by) for by in (-4, 4)]
            ends = [
                (math.sin(t) * reach, math.cos(t) * reach) for t in turns for reach in [min(0.62 / math.cos(t), 0.22 / abs(math.sin(t)))]
            ]
            cut(m, [(0, 0), *ends], 0.004, "#5a4488")
    turns = [(0.17 * (1 if k % 2 == 0 else 0.45), math.pi / 2 + math.pi * k / 5) for k in range(11)]
    points = [(r * math.cos(t), r * math.sin(t)) for r, t in turns]
    for k, (a, b) in enumerate(itertools.pairwise(points)):
        with m.at(0, -0.034, 0.06):
            cut(m, [(0, 0), a, b], 0.008, ("#e0a81c", "#f6cc48")[k % 2])
    for text, z, size, color in (
        ("TONIGHT", 0.265, 0.055, "#f8f0e0"),
        ("ON THE STAR", -0.2, 0.05, "#f6cc48"),
        ("7 NEW LOOKS", -0.275, 0.035, "#f8f0e0"),
    ):
        with m.at(0, -0.03, z):
            m.text(text, size, color, depth=0.006, bold=0.012, width=0.36)


def palm(m, h, size, turn, seed):
    """In a pot, its trunk `h` high."""
    plants.pot(m, 0.12, "#b8664f")
    with m.at(z=0.14, turn=turn, scale=size):
        plants.palm(m, h / size, seed)


def folded_table(m):
    """A low round table with piles of jumpers."""
    m.lathe(
        [(0.12, 0), (0.12, 0.015), (0.03, 0.03), (0.03, 0.2), (0.17, 0.205), (0.18, 0.215), (0.18, 0.235), (0, 0.235)], "#6e4a2c", sides=22
    )
    with m.at(z=0.235):
        jumpers(m, "#e87830", "#3f78c4")


# --- all together ---

RACKS = (
    (
        -1.0,
        (
            "#403e47",
            "#c4b038",
            "#b89228",
            "#d0a43a",
            "#cc5f1e",
            "#d87a26",
            "#245aa4",
            "#2a66b8",
            "#7a3a96",
            "#b82e6c",
            "#c8427c",
            "#403e47",
        ),
    ),
    (
        0.5,
        (
            "#403e47",
            "#983ca4",
            "#b054b8",
            "#c46a9a",
            "#5c902c",
            "#72a836",
            "#a42638",
            "#b83446",
            "#d0a43a",
            "#245aa4",
            "#2a66b8",
            "#403e47",
        ),
    ),
)
"""Where the round racks stand, and what is on them, from the front around to the right."""
KINDS = ("hoodie", "hoodie", "tee", "hoodie", "vest", "hoodie", "stripes")


def build(m):
    boards(m, -W / 2, W / 2, -D / 2, D / 2, BOARDS, 4)
    with m.at(0, -D / 2 + 0.01, -0.1):
        m.box(W, 0.02, 0.103, "#5e361c")
    tiles(m)
    shell(m)
    stage(m)
    truss(m)
    loudspeakers(m)
    for x, y, turn, seed in ((-1.61, 2.06, 180, 3), (0.95, 2.06, 0, 5)):
        with m.at(x, y):
            palm(m, 1.3, 0.8, turn, seed)
    m.aisle((DOOR[0], 0.95), (1.52, 0.5), (1.45, 0.1), (1.2, -0.87), (-0.9, -0.87), (-1.37, 0.2), (-1.32, 1.1))
    m.side_way("changing", (-1.62, 1.3), (-2.4, 1.7))
    m.side_way("chat", (1.1, 0.6), (0.72, 0.64))
    for name, y in (("mirrora", -0.4), ("mirrorb", -1.1)):  # between the chairs and around to their front
        m.side_way(name, (-1.95, -0.75), (-2.66, -0.75), (-2.68, y))

    brick_corner(m)
    m.spot("browse", -1.68, 0.88, turn=-80)
    m.spot("browse", -1.72, 0.52, turn=-105)
    with m.at(-W / 2, -0.96, turn=90):
        dressing_table(m)
    for y, kind in ((-0.37, "salon"), (-1.13, "sit")):
        with m.at(-2.3, y, turn=-90):
            salon_chair(m, kind)
    d.staff(m, -2.24, 0.06, what="style")  # beside the chair, on a box to reach over its arm
    with m.at(-2.72, -0.12, 1.45, turn=-12, scale=1.15):
        fish(m)
        for x, y in ((-0.12, -0.05), (0.12, -0.05), (0, 0.24)):
            bar(m, (x, y, 0.2), (x, y, 0.68), 0.007, STEEL_DARK, 6)

    for x, colors in RACKS:

        def clothes(k, color, side=x > 0):
            kind = KINDS[(k + 3 * side) % 7]
            c.garment(m, mixed(color, "#ffffff" if k % 2 else "#000000", 0.07), kind, "#e8e0d8" if kind == "stripes" else None)

        with m.at(x, -1.62):
            g.rounder(m, colors, 0.42, 0.65, clothes)
    m.spot("browse", -0.4, -1.3, turn=90)
    m.spot("browse", 1.14, -1.35, turn=-60)
    poufs(m)
    m.spot("photograph", -0.62, -0.56, 0.012, turn=165)
    with m.at(0.72, 1.0, 0.012):
        d.chat(m)

    arch(m)
    with m.at(W / 2, -1.5, 1.22, turn=-90):
        show_bill(m)
    with m.at(2.73, D / 2 - 0.012, 1.0):
        portrait(m)
    with m.at(W / 2, 0.62, turn=-90):
        lit_shelves(m, 2.72, 0.5, 1.68)
    with m.at(2.35, 0.75, turn=-90):
        counter(m)
        with m.at(-0.4, 0, TABLE + 0.06, turn=172, scale=1.85):
            g.till(m, "#74668a")
    with m.at(2.77, 1.24, turn=-75):
        desk_chair(m)
    d.staff(m, 2.75, 0.75, turn=-90)
    m.spot("order", 1.9, 0.95, turn=90)
    m.spot("order", 1.9, 0.5, turn=90)
    for x, y in ((2.12, 0.5), (2.62, 0.3)):
        with m.at(x, y, 2.1):
            pendant(m, 0.58)
    with m.at(2.32, -0.25, turn=-14):
        chest(m)
    m.spot("treasure", 2.2, -0.71, turn=166)
    m.spot("browse", 2.02, -1.36, turn=59)
    with m.at(2.45, -1.62, turn=12):
        glasses_stand(m)
    with m.at(2.92, -1.12):
        folded_table(m)
    with m.at(2.96, -1.84):
        palm(m, 0.42, 0.85, 40, 8)
