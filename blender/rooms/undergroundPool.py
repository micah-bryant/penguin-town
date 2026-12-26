"""Between the mine and the boiler room: a swimming pool sunk into the floor of an ice cave, with windows that look into the sea."""

import bisect
import itertools
import math

import decor as d
import furniture as f
from furniture import D, W
from ice import SNOW, IceWall, drip, drips, rim, spire, tunnel, wave
from lib import curve
from mathutils import Vector
from rough import mixed
from shapes import bent, lying

H = 2.2
WALL, WALL_SHADE, WALL_TOP = "#e9f4ff", "#d3e4fc", "#abcbf8"
FLOOR, FLOOR_DARK, FLOOR_LIGHT = "#7f9cc3", "#6b89b2", "#bccadf"
EDGE, WATER, TILE, TILE_LIGHT, LANE = "#eceef6", "#4f9be8", "#6fa5dc", "#a9d0f2", "#2d55b4"
BRICK, GREEN, GREEN_DARK, GREEN_LIGHT = ("#9d7086", "#b48fa3", "#8c6278", "#a77a90"), "#7fa88c", "#4f7a62", "#9bc0a6"
STEEL, STEEL_DARK = "#c3c8d4", "#8d92a0"
FRAME, FRAME_SHADE = "#e3e1d9", "#b3ad9a"

POOL = (0.05, -0.78)
POOL_W, POOL_D, DEEP = 3.9, 1.78, 0.42
"""The pool's middle, how wide and long it is, and how deep."""
RIM, LEVEL = 0.045, -0.014
"""How high its edge is, and the water."""
BELOW = -0.46
"""How far down the cave goes where it is cut open in front, so that nobody sees the pool from outside."""
WINDOWS = (-1.36, -0.16, 1.04)
PANE = 1.0
"""How high up the middle of the windows is."""
DOOR = (-3.0, 0.35, 0.62, 1.2)
"""The green door in the left wall: the middle of its foot, and how wide and high it is. GREEN_DOOR in src/render/roomParts.ts."""
DOOR_TURN = 76
"""It is turned a little toward the viewer, as in the original."""
TUNNEL = (2.76, 1.9)
HATCH = (1.93, 1.92)


def by_door(along, out=0.0):
    """The point (x, y) so far to the right of the middle of the green door, and so far into the room from it."""
    turn = math.radians(DOOR_TURN)
    return DOOR[0] + along * math.cos(turn) + out * math.sin(turn), DOOR[1] + along * math.sin(turn) - out * math.cos(turn)


def soft(value):
    """From 0 to 1 without a corner."""
    value = max(0, min(1, value))
    return value * value * (3 - 2 * value)


# --- the cave ---


def squircle(w, h, count=48, power=4.5):
    """The points (x, z) of a square with soft corners, counterclockwise from its right side."""
    turns = [math.tau * k / count for k in range(count)]
    return [
        tuple(size / 2 * math.copysign(abs(way) ** (2 / power), way) for size, way in ((w, math.cos(a)), (h, math.sin(a)))) for a in turns
    ]


def cave(m):
    """One wall of ice all around, with openings for the bricks on the left, the pale wall at the back and the tunnel."""
    line = [(-W / 2, -D / 2), by_door(-0.8), by_door(0.86), (-2.86, D / 2), (2.2, D / 2), (W / 2, 1.52), (W / 2, -D / 2)]

    def near_door(p, far=1.35):
        return soft((far - math.dist(p[:2], DOOR[:2])) / 0.5)

    # At the sides it leans in less, and around the door hardly at all, or it would hide them from above.
    ice = IceWall(
        [(p.x, p.y) for p in bent([(x, y, 0) for x, y in line], 0.42)],
        H,
        seed=4,
        folds=lambda p: 0.2 - 0.14 * near_door(p),
        cove=lambda p: 0.08 + 0.14 * soft((2.75 - abs(p.x)) / 0.4) - 0.06 * near_door(p),
    )

    def opening(x1, y1, x2, y2, top, power, seed):
        """Its height across is that of a round top, a little uneven."""

        def high(t):
            across = 1 - abs(2 * t - 1) ** power
            return top * (0.12 + 0.88 * max(0, across) ** (1 / power)) * (1 + 0.035 * wave(t * 5, seed))

        return ice.near(x1, y1), ice.near(x2, y2), high

    bricks = opening(*by_door(-0.76), *by_door(0.8), 1.98, 5, 1)
    back = opening(-2.62, D / 2, 2.12, D / 2, 1.86, 7, 2)
    way = opening(TUNNEL[0] - 0.36, TUNNEL[1] + 0.25, TUNNEL[0] + 0.36, TUNNEL[1] - 0.25, 1.3, 3, 3)
    edges = ice.skin(m, (bricks, back, way))
    door = ice.near(*DOOR[:2])
    ice.crest(
        m,
        back=lambda s: 0.14 + 1.36 * soft((1.35 - abs(s - door)) / 0.6),  # over the passage behind the door
        low=BELOW,
        ways=(way[:2],),
        dip=lambda x, y: soft((0.42 - math.dist((x, y), HATCH)) / 0.12),
    )
    for is_first in (True, False):
        ice.end(m, is_first, low=BELOW)
        s = 0.0 if is_first else ice.long
        rim(m, [Vector(ice.at(s, 0.02 + (H - 0.02) * k / 12)) + Vector((0, -0.01, 0)) for k in range(13)], 0.05, 3.0 + s)
        with m.at(*ice.at(s, H + 0.01)):  # where that meets the snow along the top
            m.ball(0.047, SNOW, sides=14)
    # Snow along the openings and the top, with icicles below it.
    for i, (edge, size) in enumerate(zip(edges, (0.055, 0.068, 0.055))):
        points = [ice.at(s, z, ice.out(s, z) + 0.015) for s, z in edge]
        rim(m, points, size, i * 3.0)
        drips(m, points, 0.12, ((0.08, 0.34), (0.06, 0.3), (0.05, 0.2))[i], (0.026, 0.024, 0.02)[i], i * 7.0)
    top = [ice.at(ice.long * k / 180, H + 0.01) for k in range(181)]
    for is_pipe, part in itertools.groupby(top, lambda p: math.dist(p[:2], HATCH) < 0.2):
        if not is_pipe:
            points = list(part)
            rim(m, points, 0.06, 5.0)
            drips(m, points, 0.15, (0.08, 0.36), 0.027, 2.0)
    # Snow that has run down over the ice.
    at, k = 0.12, 0
    while at < ice.long:
        over = next((high(max(0, min(1, (at - a) / (b - a)))) for a, b, high in (bricks, back, way) if a - 0.1 < at < b + 0.1), 0.25)
        long = min((H - 0.05 - over) * 0.85, 0.35 + 0.55 * abs(wave(k * 1.3, 0.5, 6)) * 1.6)
        if long > 0.2 and k % 3 != 1:
            ice.run(m, at, H - 0.02, long, 0.034 + 0.014 * wave(k * 0.9, 2.5), k * 2.0)
        at, k = at + 0.27 + 0.13 * wave(k * 1.9, 4.5), k + 1
    # And at its foot, but for the ways through it.
    for a, b in ((0, bricks[0]), (bricks[1], back[0]), (way[1], ice.long)):
        foot = [ice.at(a + (b - a) * k / 20, 0.02, ice.out(a + (b - a) * k / 20, 0) + 0.02) for k in range(21)]
        rim(m, foot, 0.075, a, 0.55)


def back_wall(m):
    """Pale and round as the cave, with holes for the windows, and snow along its foot."""
    x1, x2 = -W / 2 + 0.3, 2.24

    def color(point):
        far = math.hypot(point.x / 3.0, (point.y - 0.55) / 1.32)  # still lying down: y is its height
        band = max(0, min(1, (far - 0.6) / 0.12)) * 0.4 + max(0, min(1, (far - 0.84) / 0.1)) * 0.6
        side = 0.5 if point.x > 1.72 + 0.1 * point.y else 0
        return mixed(mixed(WALL, WALL_SHADE, side), WALL_TOP, band * 0.9)

    holes = [[(x + a, PANE + b) for a, b in squircle(0.86, 0.79)] for x in WINDOWS]
    with m.at(0, D / 2, tilt=90):
        m.pierced([[(x1 + (x2 - x1) * i / 60, H * k / 22, 0) for i in range(61)] for k in range(23)], holes, color, blend=True)
    foot = [(-2.68 + 4.85 * k / 40, D / 2 - 0.03 - 0.02 * math.sin(k * 0.9), 0.03 + 0.012 * math.sin(k * 0.6)) for k in range(41)]
    rim(m, foot, 0.085, 11.0, 0.75)


def ground(m):
    """The floor in soft tones, with a hole for the pool, the light of the hatch on it, and the light from below the green door."""

    def color(point):
        x, y = point.x, point.y
        tone = 0.5 + 0.5 * math.sin(math.hypot(x * 0.8, y + 3.2) * 2.6 + 0.8 * wave(x * 0.5, y * 0.5, 1.5))
        base = mixed(FLOOR_DARK, FLOOR, 0.25 + 0.75 * tone)
        for cx, cy, rx, ry, much in ((1.95, 1.25, 0.95, 0.5, 0.75), (1.55, 1.42, 0.75, 0.36, 0.45)):
            far = math.hypot((x - cx) / rx, (y - cy) / ry)
            base = mixed(base, FLOOR_LIGHT, much * max(0, min(1, (1.08 - far) / 0.16)))
        turn = math.radians(DOOR_TURN)
        along = (x - DOOR[0]) * math.cos(turn) + (y - DOOR[1]) * math.sin(turn)
        out = (x - DOOR[0]) * math.sin(turn) - (y - DOOR[1]) * math.cos(turn)
        spill = max(0, 1 - max(0, abs(along) - 0.2) / 0.16) * max(0, min(1, (0.58 - out) / 0.4))
        return mixed(base, "#f7e6a4", 0.85 * spill)

    half_w, half_d = POOL_W / 2 + 0.1, POOL_D / 2 + 0.1
    hole = [(POOL[0] + x, POOL[1] + y) for x, y in ((-half_w, -half_d), (half_w, -half_d), (half_w, half_d), (-half_w, half_d))]
    m.pierced([[(-W / 2 + W * i / 64, -D / 2 + (D + 0.05) * k / 44, 0) for i in range(65)] for k in range(45)], [hole], color, blend=True)
    # In front, where it is cut open: rock, with an edge of snow.
    front = [
        [(-W / 2 - 0.14 + (W + 0.28) * k / 80, -D / 2 - 0.02 - 0.05 * abs(wave(k * 0.21, z * 5, 3)), z) for k in range(81)] for z in FRONT
    ]
    tones = {round(z, 3): t for z, t in zip(FRONT, (0.1, 0.16, 0.24, 0.32, 0.45))}
    m.sheet(
        front,
        lambda p: mixed("#24408f", "#86a9e8", tones[round(p.z, 3)] * 1.9 + 0.25 * wave(p.x * 1.6, p.z * 3, 8)),
        blend=True,
        smooth=True,
    )
    edge = [(-W / 2 - 0.1 + (W + 0.2) * k / 60, -D / 2 - 0.015, 0) for k in range(61)]
    rim(m, edge, 0.05, 17.0, 0.7)
    drips(m, [(x, y - 0.04, z + 0.012) for x, y, z in edge], 0.15, (0.06, 0.26), 0.026, 6.0)
    # Water that has dripped down, with light on it.
    for x, y, r, seed in (
        (-0.75, 1.62, 0.2, 1),
        (0.52, 1.66, 0.17, 2),
        (-2.5, -0.62, 0.13, 3),
        (2.45, 0.35, 0.2, 4),
        (1.72, 1.02, 0.15, 5),
    ):
        around = [(1 + 0.3 * wave(math.cos(a), math.sin(a), seed * 2.0), a) for a in (math.tau * k / 28 for k in range(28))]
        for share, z, tone in ((1.07, 0.0022, "#6484b0"), (1, 0.0034, "#9cc3ec")):
            lying(m, [(x + 1.5 * r * s * share * math.cos(a), y + 0.72 * r * s * share * math.sin(a)) for s, a in around], z, tone)
        for dx, dy, long in ((-0.35, 0.22, 0.5), (0.3, -0.2, 0.3)):
            glint = [(x + r * (dx + long * t), y + r * (dy + 0.1 * (1 - t * t))) for t in (-1, -0.5, 0, 0.5, 1)]
            m.sheet(
                [[(gx, gy - 0.008 * (1 - abs(2 * k / 4 - 1)) + by, 0.0046) for k, (gx, gy) in enumerate(glint)] for by in (0, 0.013)],
                "#eef7ff",
            )


FRONT = (BELOW, -0.34, -0.2, -0.08, 0.0)


# --- the pool ---


def box_around(x, y, r=0.05, count=6):
    """The points of a level rectangle with soft corners, counterclockwise."""
    result = []
    for k, (sx, sy) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
        turns = [math.radians(90 * (k - 1) + 90 * i / count) for i in range(count + 1)]
        result += [(sx * (x - r) + r * math.cos(a), sy * (y - r) + r * math.sin(a)) for a in turns]
    return result


def pool(m):
    """Sunk into the floor: its walls and its bottom, with two lanes on it, are seen through the water."""
    half_w, half_d = POOL_W / 2, POOL_D / 2

    def rings(steps):
        """Around the pool, from the outside in, each so far beyond its walls and so high."""
        rows = []
        for by, z in steps:
            around = box_around(half_w + by, half_d + by, max(0.015, 0.03 + 0.35 * by))
            rows.append([(x, y, z) for x, y in [*around, around[0]]])
        return rows

    m.sheet(rings(((0.18, -0.01), (0.18, 0.03), (0.165, RIM), (0.02, RIM), (0.004, 0.035), (0, 0.015))), EDGE, smooth=True)
    for x in range(-4, 5):  # seams between its stones
        for s in (-1, 1):
            with m.at(x * 0.46, s * (half_d + 0.091), RIM + 0.0012):
                f.flat(m, 0.007, 0.146, "#b9c0d2")
    for y in range(-1, 2):
        for s in (-1, 1):
            with m.at(s * (half_w + 0.091), y * 0.47, RIM + 0.0012):
                f.flat(m, 0.146, 0.007, "#b9c0d2")

    def wall_color(point):
        return mixed("#5f97d6", "#a6cdf1", (point.z + DEEP) / DEEP)

    m.sheet(rings(((0, 0.016), (0, LEVEL - 0.035))), "#4c7cc0")
    m.sheet(rings([(0, LEVEL - 0.035 - (DEEP + LEVEL - 0.035) * k / 5) for k in range(6)]), wall_color, blend=True)

    def bottom(point):
        """Two pools of light from the lamps, and bright lines where the water gathers it."""
        x, y = point.x, point.y
        light = 0.0
        for cx in (-0.95, 0.95):
            far = math.hypot((x - cx) / 0.52, (y - 0.05) / 0.8)
            light = max(light, max(0, min(1, (1.05 - far) / 0.2)))
        net = max(0, 1 - 9 * abs(wave(x * 2.1, y * 2.6, 3.5) - 0.08)) + max(0, 1 - 9 * abs(wave(x * 2.6 + 7, y * 2.2, 9.5)))
        return mixed(TILE, TILE_LIGHT, 0.6 * light + 0.3 * min(1, net))

    count = 74, 34
    m.sheet(
        [
            [(-half_w + POOL_W * i / count[0], -half_d + POOL_D * k / count[1], -DEEP) for i in range(count[0] + 1)]
            for k in range(count[1] + 1)
        ],
        bottom,
        blend=True,
    )
    for y in LINES:
        with m.at(0, y, 0.003 - DEEP):
            f.flat(m, 2.9, 0.11, LANE)
            for s in (-1, 1):
                with m.at(s * 1.5):
                    f.flat(m, 0.12, 0.4, LANE)
    with m.at(0, half_d - 0.001, -0.2):  # two lamps and a grating in the far wall
        for s in (-1, 1):
            with m.at(s * 1.05, tilt=90):
                m.lathe([(0.062, 0), (0.066, 0.012), (0.05, 0.02), (0.046, 0.012)], "#e9f2fb", sides=20, open_ends=(True, True))
                with m.at(z=0.01):
                    m.cyl(0.047, 0.004, "#f4fbff", sides=20, material="glow")
        with m.at(-0.52, -0.008, -0.045):
            m.box(0.3, 0.016, 0.1, "#dfe8f4", bevel=0.004)
            for k in range(9):
                with m.at(-0.12 + k * 0.03, -0.009, 0.015):
                    m.box(0.013, 0.004, 0.07, "#2f4f8c")

    def surface(point):
        """The water, with the light of the three windows on it."""
        x, y = point.x, point.y
        glow = 0.0
        for k, cx in enumerate(WINDOWS):
            across = abs(x - (cx - POOL[0]) - (k - 1) * 0.3 * (half_d - y))
            glow = max(glow, max(0, min(1, (0.4 - across) / 0.05)) * max(0, min(1, (y - half_d + 0.62) / 0.4)))
        return mixed(WATER, "#ffffff", 0.5 * glow + 0.12 * (0.5 + 0.5 * wave(x * 1.2, y * 2.2, 6.5)))

    count = 60, 28
    m.sheet(
        [
            [(-half_w + POOL_W * i / count[0], -half_d + POOL_D * k / count[1], LEVEL) for i in range(count[0] + 1)]
            for k in range(count[1] + 1)
        ],
        surface,
        blend=True,
        material="glass",
    )
    for x, y, w in ((-1.0, -0.15, 0.4), (0.7, 0.62, 0.36), (1.25, -0.3, 0.3), (-0.2, -0.74, 0.42), (-1.55, 0.62, 0.26), (0.35, -0.2, 0.24)):
        line = [(x + w * t / 2, y + 0.018 * math.sin(t * 4 + x)) for t in (k / 5 - 1 for k in range(11))]
        m.sheet([[(px, py + by * (1 - abs(k / 5 - 1)), LEVEL + 0.002) for k, (px, py) in enumerate(line)] for by in (0, 0.02)], "#e8f6ff")

    # A line across with floats on it, on hooks in the edge.
    rope = curve(
        [
            (-half_w - 0.04, ROPE, 0.052),
            (-half_w + 0.12, ROPE, 0.0),
            (0, ROPE, 0.0),
            (half_w - 0.12, ROPE, 0.0),
            (half_w + 0.04, ROPE, 0.052),
        ],
        33,
    )
    m.tube(rope, 0.0085, "#f4f4f8", sides=6)
    for s in (-1, 1):
        with m.at(s * (half_w + 0.05), ROPE, RIM):
            m.lathe([(0.024, 0), (0.024, 0.008), (0.01, 0.012), (0.01, 0.026), (0, 0.03)], STEEL, sides=10)
    for k in range(9):
        with m.at(-1.7 + k * 0.425, ROPE, 0.0, lean=90):
            color = ("#dfe1e8", "#cf1f2b", "#2f56bc")[k % 3]
            m.lathe(
                [(0.012, -0.055), (0.035, -0.045), (0.047, -0.02), (0.05, 0), (0.047, 0.02), (0.035, 0.045), (0.012, 0.055)],
                color,
                sides=14,
            )
    ladder_out(m, -half_w)
    # Two lanes to swim to and fro in, out by the ladder in front and over the edge behind.
    for name, y in zip(("back", "front"), LANES):
        m.lane(name, (2.06, y, RIM), (1.65, y, LEVEL + 0.004), (-1.6, y, LEVEL + 0.004), (-2.3, y))


LANES = (0.36, -0.49)
LINES = (0.56, -0.08)
"""Those painted on the bottom are farther back, as one looks down at a slant: the edge in front would hide them."""
ROPE = -0.07


def ladder_out(m, x):
    """Two round rails over the edge, down into the water, with steps between them."""
    ys = LANES[1] - 0.15, LANES[1] + 0.15
    for y in ys:
        rail = [(x - 0.24, y, 0.0), (x - 0.24, y, 0.33), (x + 0.07, y, 0.33), (x + 0.07, y, -0.36)]
        m.tube(bent(rail, 0.17, 8), 0.024, STEEL, sides=12)
        with m.at(x - 0.24, y):
            m.lathe([(0.05, 0), (0.05, 0.01), (0.032, 0.02), (0.026, 0.02)], STEEL_DARK, sides=14, open_ends=(False, True))
    for z in (-0.09, -0.2, -0.31):
        with m.at(x + 0.07, (ys[0] + ys[1]) / 2, z):
            m.box(0.075, 0.3, 0.022, "#dfe3ec", bevel=0.007)


# --- the back wall ---


def sea(m):
    """The sea behind the windows: deep and blue, with rocks and weeds far off, and a ledge below the glass, where the crab walks."""
    x1, x2, y1, y2 = -2.3, 2.0, D / 2 + 0.015, D / 2 + 0.62
    low, high = PANE - 0.42, PANE + 0.6

    def color(point):
        """Lighter toward the top, as seen through the windows."""
        up = (point.z - low + 0.55 * (point.y - y1)) / 1.05
        light = 0.22 * max(0, wave((point.x + 0.35 * point.z) * 1.9, 0.5, 2.5)) * max(0, up)
        return mixed(mixed("#2f64a4", "#5596d6", up * 2), "#8fc4e6", max(0, up - 0.5) * 1.7 + light)

    shape = [(y1 + 0.28, low - 0.32), (y2 - 0.05, low - 0.26), (y2, low - 0.12), *((y2, low + (high - low) * k / 8) for k in range(9))]
    m.sheet([[(x1 + (x2 - x1) * i / 44, y, z) for i in range(45)] for y, z in shape], color, blend=True, material="glow")
    for s, x in ((1, x1), (-1, x2)):  # its ends
        ends = [[(x, y1 if s > 0 else y2, z), (x, y2 if s > 0 else y1, z)] for z in (low - 0.3, PANE, high)]
        m.sheet(ends, color, blend=True, material="glow")
    ledge = [[(x1 + (x2 - x1) * i / 60, y, z + 0.012 * wave(i * 0.5, y * 9, 1)) for i in range(61)] for y, z in LEDGE]
    m.sheet(
        ledge, lambda p: mixed("#2c5a96", "#7fb2d8", 0.5 + 0.5 * wave(p.x * 3, p.y * 6, 4) - (p.y - y1) * 1.4), blend=True, material="glow"
    )
    for x, w, h in (
        (-1.95, 0.5, 0.2),
        (-1.12, 0.34, 0.12),
        (-0.52, 0.46, 0.17),
        (0.36, 0.4, 0.13),
        (0.78, 0.5, 0.22),
        (1.5, 0.4, 0.15),
    ):  # rocks far off
        hill = [(w * (k / 10 - 0.5), h * math.sin(math.pi * k / 10) ** 0.7 * (1 + 0.25 * wave(k * 0.8, x))) for k in range(11)]
        with m.at(x, y2 - 0.02, low - 0.1):
            m.sheet([[(px, 0, 0) for px, _ in hill], [(px, 0, max(0.004, pz)) for px, pz in hill]], "#3a72b2", material="glow")
    for x, h, seed in ((-1.72, 0.3, 1), (-1.64, 0.2, 2), (-0.36, 0.24, 3), (0.98, 0.32, 4), (1.07, 0.2, 5), (-0.02, 0.16, 6)):  # weeds
        blade = [(x + 0.03 * math.sin(k * 0.9 + seed), low - 0.1 + h * k / 9, 0.013 * (1 - k / 9) ** 0.6 + 0.001) for k in range(10)]
        m.sheet([[(px - r, y2 - 0.05, z), (px + r, y2 - 0.05, z)] for px, z, r in blade], "#33699f", material="glow")
    with m.at(WINDOWS[1], D / 2 + 0.2, PANE):
        m.moving("seaLife")


LEDGE = ((D / 2 + 0.13, PANE - 0.37), (D / 2 + 0.3, PANE - 0.36), (D / 2 + 0.36, PANE - 0.4), (D / 2 + 0.37, PANE - 0.6))


def sea_window(m, seed):
    """A thick frame with rivets, its glass deep in the wall, facing -Y and centered on the origin. Water has run down below it."""
    w, h = 1.1, 1.02

    def ring(by, y):
        points = squircle(w - 2 * by, h - 2 * by)
        return [(x, y, z) for x, z in [*points, points[0]]]

    # From the wall over its edge and the flange with the rivets into the wall.
    steps = (
        (0, 0.01),
        (0, -0.05),
        (0.015, -0.075),
        (0.035, -0.085),
        (0.05, -0.078),
        (0.108, -0.078),
        (0.122, -0.084),
        (0.134, -0.07),
        (0.14, 0.13),
    )
    rows = [ring(*step) for step in steps]
    m.sheet(
        rows[:4],
        lambda face: mixed(FRAME_SHADE, FRAME, max((face.normal.z + 0.6) / 1.4, (-face.normal.y - 0.5) / 0.4)),
        smooth=True,
    )
    m.sheet(rows[3:8], lambda face: "#d5d2c6" if face.normal.y < -0.98 else FRAME, smooth=True)
    m.sheet(rows[7:], lambda face: "#c4bfcb" if face.normal.z < -0.5 else "#f0eef4", smooth=True)
    every = squircle(w - 0.158, h - 0.158, 240)
    every.append(every[0])
    gone = [0.0, *itertools.accumulate(itertools.starmap(math.dist, itertools.pairwise(every)))]
    for k in range(34):  # as far apart on the straight sides as around the corners
        far = gone[-1] * k / 34
        i = bisect.bisect_right(gone, far) - 1
        x, z = Vector(every[i]).lerp(Vector(every[i + 1]), (far - gone[i]) / (gone[i + 1] - gone[i]))
        with m.at(x, -0.079, z):
            m.ball(0.0135, "#3b3a36", scale=(1, 0.6, 1), sides=8)
    with m.at(0, 0.085):  # the glass, with light on it
        around = [[(x, 0, z) for x, z in squircle(w - by, h - by)] for by in (0.27, 0.36)]
        m.sheet([[*line, line[0]] for line in around], "#cdeafa", material="glass")
        for x, wide in ((-0.27, 0.085), (-0.14, 0.03)):
            m.slab([(x, -0.3), (x + wide, -0.3), (x + wide + 0.15, 0.3), (x + 0.15, 0.3)], 0.002, "#f4fbff", material="glass")
    # What has run out below it, and frozen on the wall.
    for x, long, wide in ((-0.3 + 0.12 * (seed % 2), 0.24, 0.05), (0.26, 0.15, 0.034), (0.33 - 0.1 * (seed % 2), 0.09, 0.024)):
        with m.at(x, -0.03, -h / 2 + 0.03):
            m.ball(wide * 1.7, "#dcecf4", scale=(1.25, 0.5, 0.42), sides=12)
            drip(m, long, wide, seed + x * 9, ("#eaf4f8", "#bcd8e2", "#a9ccdc"))


def tall_chair(m):
    """For whoever watches the swimmers: white boards, with a round back, broad arms, and steps in front."""
    white, light, shade = "#eeeee2", "#fafaf2", "#cfcfc0"
    for x in (-0.23, 0.23):
        for y, tall in ((-0.19, 0.55), (0.18, 0.4)):
            with m.at(x, y):
                m.box(0.055, 0.06, tall, shade, bevel=0.008)
    for x in (-0.23, 0.23):
        with m.at(x, 0, 0.29):
            m.box(0.035, 0.42, 0.075, white, bevel=0.008)
    with m.at(0, -0.215, 0.29):
        m.box(0.5, 0.03, 0.085, white, bevel=0.008)
    for k in range(4):  # the seat, whose top is at 0.4
        with m.at(0, -0.165 + k * 0.108, 0.37):
            m.box(0.48, 0.1, 0.03, (white, light)[k % 2], bevel=0.008)
    for k in range(5):
        out = k - 2
        with m.at(out * 0.088, 0.2, 0.36, tilt=-14, lean=out * 2.5):
            tall = 0.5 - 0.026 * out * out
            top = [(0.041 * math.cos(a), tall - 0.041 + 0.041 * math.sin(a)) for a in (math.pi * i / 6 for i in range(7))]
            m.slab([(-0.041, 0), (0.041, 0), *top], 0.026, (light, white)[k % 2], back_face=True)
    with m.at(0, 0.29, 0.6, tilt=-14):
        m.box(0.46, 0.025, 0.05, shade, bevel=0.006)
    for s in (-1, 1):
        with m.at(s * 0.265, -0.015, 0.55, tilt=-3):
            m.box(0.105, 0.47, 0.028, light, bevel=0.01)
        rail = [(s * 0.17, -0.22, 0.37), (s * 0.19, -0.56, 0.0)]
        with m.at(*rail[1], tilt=-42.5):
            m.box(0.035, 0.07, 0.49, white, bevel=0.008)
        for x, y, z in ((s * 0.265, -0.19, 0.578), (s * 0.265, 0.15, 0.588)):
            with m.at(x, y, z):
                m.ball(0.008, "#8f8f84", scale=(1, 1, 0.5), sides=6)
    for k in range(2):
        with m.at(0, -0.325 - k * 0.115, 0.235 - k * 0.125):
            m.box(0.34, 0.12, 0.026, (light, white)[k], bevel=0.008)
    m.spot("guard", 0, 0, 0.4)


def ring_and_rope(m):
    d.life_ring(m)
    for k, (x, r) in enumerate(((0.0, 0.1), (0.022, 0.09), (-0.02, 0.082))):  # a rope, coiled over the ring
        loop = [
            (x + r * 0.62 * math.sin(a), -0.135 - 0.008 * k, 0.07 - r * 1.25 + r * 1.25 * math.cos(a))
            for a in (math.tau * i / 20 for i in range(21))
        ]
        m.tube(loop, 0.012, ("#d8b84f", "#e8cd6c", "#c9a53e")[k], sides=7)
    m.tube([(0.0, -0.14, 0.06), (0.03, -0.15, -0.1), (0.015, -0.15, -0.24)], 0.012, "#d8b84f", sides=7)
    with m.at(0.0, -0.135, 0.075):
        m.ball(0.03, "#b8933a", scale=(0.8, 0.7, 1.3), sides=10)


def float_board(m, color):
    """To learn to swim with: soft, with a round top, standing on the origin."""
    top = [(0.12 * math.cos(a), 0.31 + 0.13 * math.sin(a)) for a in (math.pi * k / 14 for k in range(15))]
    outline = [(-0.112, 0.012), (-0.1, 0), (0.1, 0), (0.112, 0.012), *top]
    middle = Vector((0, 0.2))
    rings = [
        [(middle.x + (x - middle.x) * by, y, middle.y + (z - middle.y) * by) for x, z in outline]
        for by, y in ((0.93, 0.045), (1, 0.034), (1, 0.011), (0.93, 0))
    ]
    m.loft(rings, lambda face: mixed(color, "#ffffff", 0.12) if face.normal.y < -0.9 else mixed(color, "#1c1408", 0.22))
    inner = [(middle.x + (x - middle.x) * 0.8, middle.y + (z - middle.y) * 0.86) for x, z in outline]
    m.tube([(x, -0.001, z) for x, z in [*inner, inner[0]]], 0.0035, mixed(color, "#1c1408", 0.3), sides=4)


def hatch_ladder(m):
    """A ladder up to a pipe through the ice, which is dark inside."""
    foot, top = Vector((1.83, 1.72, 0)), Vector((1.93, 1.93, 2.2))
    side = Vector((0.145, 0, 0))
    for s in (-1, 1):
        m.tube([tuple(foot + side * s), tuple(top + side * s)], 0.024, STEEL, sides=10)
        with m.at(*(foot + side * s)):
            m.cyl(0.036, 0.03, "#5c6070", sides=10, smooth=True)
    for k in range(9):
        p = foot.lerp(top, (0.13 + k * 0.225) / 2.2)
        m.tube([tuple(p - side), tuple(p + side)], 0.017, "#d5d9e2", sides=8)
    with m.at(*HATCH, 1.93, tilt=6):
        r = 0.27
        m.lathe(
            [(r, 0.0), (r + 0.03, 0.012), (r + 0.03, 0.055), (r, 0.07), (r, 0.42), (r + 0.02, 0.44)],
            "#a3a0a6",
            sides=28,
            open_ends=(True, True),
        )
        turns = [-math.tau * k / 28 for k in range(29)]
        inside = [
            [(far * math.cos(a), far * math.sin(a), z) for a in turns]
            for far, z in ((r, 0), (r - 0.045, 0), (r - 0.045, 0.43), (r + 0.01, 0.44))
        ]
        m.sheet(inside, "#4d4b5a", smooth=True)
        with m.at(z=0.33):
            m.cyl(r - 0.03, 0.004, "#0c1430", sides=20)
        for k in range(16):
            with m.at(turn=22.5 * k), m.at(0, -r - 0.002, 0.12):
                m.ball(0.011, "#55525c", scale=(1, 0.6, 1), sides=6)
        cap = [
            ((r + 0.05) * math.cos(a), (r + 0.05) * math.sin(a), 0.43 + 0.03 * math.sin(3 * a))
            for a in (math.tau * k / 24 for k in range(25))
        ]
        rim(m, cap, 0.055, 23.0, closed=True)
        drips(m, cap, 0.11, (0.08, 0.26), 0.026, 9.0)


# --- the way to the boiler room ---


def brick_wall(m):
    """Large purple bricks around the green door, laid unevenly, facing -Y and centered on the door."""
    _, _, wide, high = DOOR
    x1, x2, tall, rows = -0.98, 0.98, 2.08, 8
    m.sheet([[(x, 0.004, z), (x + w, 0.004, z)] for z in (0, tall) for x, w in ((x1, -wide / 2 - x1),)], "#4b3341")
    m.sheet([[(wide / 2, 0.004, z), (x2, 0.004, z)] for z in (0, tall)], "#4b3341")
    m.sheet([[(-wide / 2, 0.004, z), (wide / 2, 0.004, z)] for z in (high, tall)], "#4b3341")
    for j in range(rows):
        z, up = tall * j / rows, tall / rows
        x, i = x1 - (0.17 if j % 2 else 0), 0
        while x < x2:
            long = 0.36 + 0.07 * wave(j * 1.7, i * 1.3, 5)
            for a, b in (
                ((x, min(x + long, -wide / 2)), (max(x, wide / 2), min(x + long, x2))) if z < high - 0.02 else ((x, min(x + long, x2)),)
            ):
                if b - a > 0.05:
                    dark = 0.3 * j / rows
                    color = mixed(BRICK[(i * 3 + j * 2) % 4], "#4a2c3c", dark)
                    with m.at((a + b) / 2, -0.018, z + 0.005, lean=1.2 * wave(i * 1.1, j * 1.9, 2)):
                        m.box(b - a - 0.014, 0.05 + 0.02 * wave(i, j * 0.7, 8), up - 0.014, color, bevel=0.012)
                    for k in range(3 if (i + j) % 3 == 0 else 0):  # holes in the stone
                        with m.at((a + b) / 2 + 0.03 * math.sin(k * 5 + i), -0.05, z + up * (0.3 + 0.2 * k)):
                            m.ball(0.008, "#3c2431", scale=(1, 0.4, 1.3), sides=6)
            x, i = x + long, i + 1


def beam(m, x1, z1, x2, z2, wide, color, deep=0.1):
    """A rough board from one point (x, z) to another, facing -Y, a little crooked."""
    a, b = Vector((x1, 0, z1)), Vector((x2, 0, z2))
    way = (b - a).normalized()
    side = Vector((-way.z, 0, way.x)) * wide / 2
    rings = []
    for k in range(5):
        p = a.lerp(b, k / 4)
        size = 1 + 0.07 * math.sin(k * 2.1 + x1 * 9)
        edge = [(1, 0.0), (1, -0.82), (0.86, -1), (-0.86, -1), (-1, -0.82), (-1, 0.0)]
        rings.append([tuple(p + side * u * size + Vector((0, v * deep, 0))) for u, v in edge])
    m.loft(rings, lambda face: mixed(color, "#ffffff", 0.16) if face.normal.y < -0.6 else color)
    for k in (0.3, -0.35):  # grain
        line = [
            a.lerp(b, 0.06 + 0.88 * t / 8) + side * (k + 0.12 * math.sin(t * 0.9 + z1)) + Vector((0, -deep * 1.012 - 0.001, 0))
            for t in range(9)
        ]
        m.tube([tuple(p) for p in line], 0.0028, mixed(color, "#1c3a28", 0.45), sides=3)


def green_doorway(m):
    """Crooked green beams around the door, and behind it a short way to the boiler room. The door itself opens: roomParts.ts."""
    _, _, wide, high = DOOR
    half = wide / 2
    for s in (-1, 1):
        beam(m, s * (half + 0.075), 0.0, s * (half + 0.045), high + 0.08, 0.13, GREEN, 0.13)
        with m.at(s * (half + 0.004), 0.06):
            m.box(0.012, 0.18, high, GREEN_DARK)
    with m.at(z=0.01):
        beam(m, -half - 0.15, high + 0.07, half + 0.15, high + 0.09, 0.15, GREEN_LIGHT, 0.15)
    with m.at(0, 0.06, high - 0.005):
        m.box(wide, 0.18, 0.012, GREEN_DARK)
    with m.at(0, 0.02):
        m.box(wide + 0.04, 0.24, 0.012, "#8d8f7a", bevel=0.004)
    for x, long in ((-0.72, 0.6), (0.7, 0.5)):  # boards at the foot of the bricks
        with m.at(x, -0.045):
            m.box(long, 0.05, 0.12, GREEN, bevel=0.012)
    # A short passage: blue walls, a warm floor and a pipe, as in the boiler room.
    x1, x2, deep, tall = -0.5, 0.5, 1.3, 1.36
    glow = {"material": "glow"}
    m.sheet([[(x1, y, 0.002), (x2, y, 0.002)] for y in (0.1, deep)], "#e8cf74", **glow)
    m.sheet([[(x1, deep, z), (x2, deep, z)] for z in (0, tall)], "#4a9bcb", **glow)
    m.sheet([[(x1, 0.15, z), (x1, deep, z)] for z in (0, tall)], "#3d8cbd", **glow)
    m.sheet([[(x2, deep, z), (x2, 0.15, z)] for z in (0, tall)], "#347ba8", **glow)
    m.sheet([[(x, 0.15, z), (x + 0.2, 0.15, z)][::-1] for z in (0, tall) for x in (x1,)], "#2f6f98", **glow)
    with m.at(0, deep - 0.02):
        m.box(1.0, 0.04, 0.12, "#2f7fb5", **glow)
    m.tube(bent([(-0.3, deep - 0.09, 0), (-0.3, deep - 0.09, 1.0), (0.5, deep - 0.09, 1.0)], 0.14), 0.05, "#a8363a", sides=12, **glow)
    m.sheet([[(x2, y, tall), (x1, y, tall)] for y in (0.1, deep)], "#2f6f98", **glow)  # the snow over it: IceWall.crest
    for z in (0.3, 0.7):
        with m.at(-0.3, deep - 0.09, z):
            m.cyl(0.064, 0.04, "#c9564a", sides=12, smooth=True, **glow)


# --- on the floor ---


def towel(m):
    """Striped, with fringes, one corner folded over."""
    for k in range(9):
        y = -0.32 + k * 0.071
        color = "#d3353d" if k % 2 == 0 else "#f6f4f0"
        rows = [
            [(x, y + by, 0.012 + 0.006 * math.sin(x * 14 + y * 5)) for x in (-0.18 + 0.36 * i / 10 for i in range(11))] for by in (0, 0.071)
        ]
        m.sheet(rows, color, smooth=True)
    for s in (-1, 1):
        for i in range(13):
            x, y = -0.174 + 0.029 * i, s * 0.32
            m.tube([(x, y, 0.012), (x + 0.004 * math.sin(i * 2), y + s * 0.032, 0.005)], 0.0045, "#f6f4f0", sides=4)
    m.sheet([[(0.18, -0.32, 0.024), (0.18, -0.12, 0.024)][::-1], [(0.03, -0.31, 0.03), (0.035, -0.29, 0.03)][::-1]], "#e8b9b6")


def swim_ring(m):
    """Orange, with white bands, lying on the floor."""
    big, r = 0.2, 0.062
    turns = [math.tau * k / 40 for k in range(41)]
    around = [math.tau * j / 14 for j in range(15)]
    rows = [
        [((big + r * math.cos(b)) * math.cos(a), (big + r * math.cos(b)) * math.sin(a), r + r * math.sin(b)) for a in turns] for b in around
    ]
    m.sheet(
        rows,
        lambda face: (
            "#f8f4ec"
            if int((math.atan2(face.calc_center_median().y, face.calc_center_median().x) / math.tau + 1) * 40) % 10 < 3
            else "#f0862a"
        ),
        smooth=True,
    )
    with m.at(0.2, 0.0, 2 * r - 0.004):
        m.cyl(0.012, 0.02, "#d86a18", sides=8, smooth=True)


def build(m):
    m.is_glass_clear = True
    with m.at(0, D / 2):
        m.wall_at = m.here().y
    with m.at(W / 2, D / 2):
        m.inside = m.here().x, m.here().y
    ground(m)
    cave(m)
    back_wall(m)
    with m.at(*POOL):
        pool(m)

    sea(m)
    for k, x in enumerate(WINDOWS):
        with m.at(x, D / 2, PANE):
            sea_window(m, k)
        m.spot("browse", x, 1.42, turn=180)
    with m.at(-2.17, D / 2 - 0.01, 1.2, scale=0.92):
        ring_and_rope(m)
    with m.at(-2.06, 1.62, turn=14):
        tall_chair(m)
    for x, color, lean, y in ((-0.86, "#8a4a1c", -6, 0.17), (-0.68, "#7f8024", 3, 0.23), (0.44, "#8a4a1c", 3, 0.17)):
        with m.at(x, D / 2 - y - 0.03, 0.012, tilt=-9, lean=lean):
            float_board(m, color)
    hatch_ladder(m)

    # The tunnel to the mine, in the corner on the right.
    x, y = TUNNEL
    tunnel(m, ((x - 0.03, y - 0.04), (x, 2.35), (2.62, 2.95), (2.0, 3.4), (1.5, 3.45)), 0.42, 1.38)
    m.sheet([[(3.18, 1.95, z), (3.1, 1.6, z)] for z in (0, 1.3)], "#2a4499")  # nor between its right side and the ice
    m.aisle(
        (1.85, 3.42),
        (2.72, 2.72),
        (2.76, 1.98),
        (2.5, 1.35),
        (2.35, 0.66),
        (0.4, 0.66),
        (-1.5, 0.66),
        by_door(0, 0.6),
        (-2.53, -0.42),
        (-2.55, -0.9),
    )
    with m.at(x, y):
        m.way_to("mineShack", 0, 0, 0.5)

    # On the left, bricks around the green door to the boiler room.
    with m.at(*DOOR[:2], turn=DOOR_TURN):
        brick_wall(m)
        green_doorway(m)
        m.way_to("boilerRoom", 0, -0.1, 0.55)
    m.spot("backDoor", *by_door(0, -1.0))

    # Ice that has grown up in the corners in front.
    for s in (-1, 1):
        for x, y, r, h, lean in (
            (2.92, -1.84, 0.3, 0.92, 0.1),
            (2.52, -2.02, 0.2, 0.5, -0.05),
            (3.0, -1.36, 0.2, 0.56, 0.06),
            (2.2, -2.1, 0.12, 0.24, 0.0),
        ):
            with m.at(s * x, y):
                spire(m, r, h, x * 3 + s, s * lean)
        rim(m, [(s * (3.1 - 0.1 * k), -2.13 + 0.03 * math.sin(k * 0.5), 0.02) for k in range(13)], 0.1, 30.0 + s, 0.7, tip=0.2)
    for x, y, r, h in ((-2.72, 1.72, 0.14, 0.3), (2.98, 0.8, 0.15, 0.42), (3.0, 0.42, 0.1, 0.22), (2.28, 1.92, 0.12, 0.28)):
        with m.at(x, y):
            spire(m, r, h, x * 5 + y)
    with m.at(2.6, -0.3, 0.0, turn=12):
        towel(m)
    with m.at(-2.76, -1.42, turn=-60):
        swim_ring(m)
    with m.at(1.36, 1.0):
        d.chat(m)
