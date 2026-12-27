"""The Cave Mine, below the Mine Shack: broken blue rock full of amber around a pit of soft earth. A great drill hangs over something
that is still covered up, and daylight falls through a hole onto a round rock in the corner."""

import itertools
import math
from random import Random

import cafe
import decor as d
from drawn import beam
from furniture import SEAT, TABLE, D, W
from ice import wave
from lib import curve, inset
from mathutils import Vector
from rooms.mineShack import (
    IRON,
    IRON_DARK,
    OLD,
    amber,
    boulder,
    cart,
    chain,
    evenly,
    round_lantern,
    soft,
    tinted,
)
from rough import fitted, mixed, mug, patchy, rough_beam
from shapes import bent
from stagecraft import grid

H, BELOW = 2.0, -0.24
"""How high the cave is, and how far down it goes where it is cut open in front."""
FLAG, STEP = 0.1, 0.05
"""How high the flagstones lie over the earth, and the low steps along its edge."""
BLUE = ("#4d648c", "#294068", "#10182b", "#6c86b2")
"""Rock from above, from the front and from the side that is turned away, and along its edges."""
DEEP, OLIVE = ("#235a70", "#123448", "#0a1f33", "#2f7384"), ("#57563f", "#3f3f36", "#262622", "#77745a")
PALE = ("#e3d894", "#86815f", "#4f4d3e", "#f7e78e")
GREYS, GREY_EDGE, GREY_DARK = ("#8c9498", "#959da1", "#848b90", "#9ea6a9", "#8f979a"), "#bcc4c7", "#565d66"
EARTH, EARTH_LIGHT, EARTH_DARK = "#73564f", "#8c6b5f", "#553d39"
TIMBER, TIMBER_DARK, STAIR = ("#b8945c", "#a8854f", "#c5a26a"), "#7d5c36", ("#c39a5e", "#b58b50", "#cca66a")
BRASS, BRASS_DARK, BRASS_LIGHT = "#a9783a", "#7c5426", "#d3a45c"
STEEL, STEEL_DARK, STEEL_LIGHT = "#8d8a8c", "#5c595d", "#bcb9ba"
RAIL, RAIL_LIGHT = "#6b2c38", "#a35560"
CLOTH, CLOTH_DARK, CLOTH_LIGHT = "#adae9b", "#3c3d36", "#c6c7b4"
ROPE, GOLDEN = "#d9b84e", "#e5b92e"

PIT = (-0.15, -0.85, 1.5, 1.12)
"""The middle of the earth, and how far it goes to the side and to the back."""
PLATEAU, HIGH = (-1.48, 1.42, 1.06, 0.68), 0.52
"""The round rock in the light: its middle, how far it goes to the side and to the back, and how high it is."""
UP, RUN = (-1.12, 0.77, 9.0), 0.15
"""The stair up to it: the middle of its upper edge, how it is turned, and how deep each of its four steps is."""
ENTRANCE, TURNED = (-2.72, 0.12), 52.0
"""The middle of the foot of the stair from the Mine Shack, and how that is turned."""
CHASM = (-0.62, 0.62)
"""From where to where the floor breaks off behind the notice board."""
CLOTH_AT = (2.34, 0.62)
TROUGH = (-0.06, 0.98)
MOUTH, CART = (3.12, -1.22), (2.22, -1.22)
"""Where the rails of the cart go into the wall, and where it stands. CART in src/render/caveMine.ts."""
WINCH, HOOK = (1.2, 0.26), (1.04, 0.72)
"""The winch, and where its hook hangs from the rails. The same in src/render/caveMine.ts."""
RAILS = 1.9
"""How high the rails of the great drill hang."""
TABLE_AT, TABLE_TURN = (-2.02, -1.2), -24.0


# --- rock ---


def lit_by(tones):
    """Colors for faces that look up, to the front and away from the light."""
    top, front, side, _ = tones

    def color(face):
        x, y, z = face.normal
        return mixed(mixed(side, front, 0.45 - 0.5 * y - 0.35 * x), top, soft((z - 0.25) / 0.5))

    return color


def block(m, w, deep, h, tones, seed=0, turn=0.0, steps=1):
    """A piece of broken rock with steep sides and a sloping top, and smaller ones broken off before it like steps."""
    luck = Random(seed)
    points, corners = [], luck.choice((5, 6, 6, 7))
    slope = luck.uniform(-0.22, 0.22), luck.uniform(-0.05, 0.3)
    shade = luck.uniform(0, 0.4)
    tones = (mixed(tones[0], tones[1], shade), mixed(tones[1], tones[2], shade), *tones[2:])
    for k in range(corners):
        a = math.tau * (k + luck.uniform(0.1, 0.7)) / corners
        x, y = (max(-1, min(1, 1.32 * way)) * size / 2 for way, size in ((math.cos(a), w), (math.sin(a), deep)))
        points.append((x * 1.03, y * 1.03, 0))
        share = luck.uniform(0.74, 0.99)
        top = h * luck.uniform(0.5, 0.78) if luck.random() < 0.4 else h * 0.98 + slope[0] * x + slope[1] * y
        points.append((x * share, y * share, top))
        points.append((x * 0.62, y * 0.62, h + slope[0] * x + slope[1] * y))
    with m.at(turn=turn):
        m.hull(points, lit_by(tones), lambda face: mixed(tones[1], tones[3], 0.12 + 0.88 * max(0, face.normal.z)), min(w, h) * 0.028)
        for k in range(steps):
            x = luck.choice((-1, 1)) * luck.uniform(0.08, 0.3) * w
            with m.at(x, -deep * (0.42 + 0.1 * k)):
                block(m, w * luck.uniform(0.3, 0.6), deep * 0.5, h * luck.uniform(0.25, 0.8), tones, seed * 7 + k, luck.uniform(-20, 20), 0)


def nugget(m, size, seed=0):
    """A long flat piece of amber, sunk into a wall that faces -Y: honey in front, and brown where it goes into the rock."""
    luck = Random(seed)
    points, corners = [], luck.choice((5, 6, 7))
    aside, out = luck.choice((-1, 1)) * 0.07 * size, size * luck.uniform(0.17, 0.24)
    for k in range(corners):
        a = math.tau * (k + luck.uniform(-0.28, 0.28)) / corners
        x, z = size * 0.37 * math.cos(a) * luck.uniform(0.85, 1.15), size * 0.6 * math.sin(a) * luck.uniform(0.85, 1.12)
        points += [(x, 0.07, z), (x * 0.76 + aside, -out, z * 0.8 - 0.05 * size)]

    def color(face):
        return "#d59a3a" if face.normal.y < -0.5 else "#a8712c" if face.normal.z > 0.4 else "#7c4c1c"

    m.hull(points, color, lambda _: "#efc577", size * 0.035)


def wall(m, line, tiers, tones, seed=0, gaps=(), wide=0.92, gems=0.4, until=math.inf):
    """Broken rock in thick steps along a line on the floor from left to right, one tier over the other: each begins at a height, is so
    high, and stands so far back. `gaps` are ways through it: from so far along to so far along, and how high. No stone goes on past
    `until`."""
    luck = Random(seed)
    count = 200
    points = evenly(line, count + 1)
    long = sum(math.dist(a, b) for a, b in itertools.pairwise(line))
    for low, high, back, deep in tiers:
        s = luck.uniform(-0.2, 0)
        while s < long:
            w = wide * luck.uniform(0.8, 1.35)
            middle = s + w / 2
            s += w * 0.86
            if any(a < middle + w * 0.4 and middle - w * 0.4 < b and low < top for a, b, top in gaps):
                continue
            if middle + w * 0.56 > until:
                start = middle - w * 0.56
                w, middle = (until - start) / 1.12, (start + until) / 2
            k = max(2, min(count - 2, round(middle / long * count)))
            (ax, ay), (bx, by) = points[k - 2], points[k + 2]
            turn = math.atan2(by - ay, bx - ax)
            x, y = points[k]
            tall = high * luck.uniform(0.82, 1.18)
            with m.at(x, y, low - 0.05, turn=math.degrees(turn) + luck.uniform(-9, 9)), m.at(0, back + luck.uniform(-0.05, 0.05)):
                block(m, w * 1.12, deep, tall, tones, luck.randrange(9999), 0, 1 if luck.random() < 0.7 else 2)
                if luck.random() < gems:
                    with m.at(
                        luck.uniform(-0.25, 0.25) * w,
                        -deep * 0.47,
                        tall * luck.uniform(0.34, 0.56),
                        turn=luck.uniform(-20, 20),
                        lean=luck.uniform(-30, 30),
                    ):
                        nugget(m, luck.uniform(0.2, 0.34), luck.randrange(999))


def behind(m, line, low, high, back, color):
    """The plain back of a wall, so that no sky shows between its stones, seen from both sides."""
    points = [(x, y) for x, y in line]
    for way in (1, -1):
        rows = [[(x, y, z) for x, y in points[::way]] for z in (low, high)]
        with m.at(0, back):
            m.sheet(rows, color)


LEFT = ((-3.12, -2.12), (-3.12, 0.9), (-2.95, 1.6), (-2.5, 2.12))
RIGHT = ((1.75, 2.15), (2.7, 2.1), (3.12, 1.6), (3.12, -2.12))
FAR = ((-2.5, 2.12), (-1.9, 2.75), (0.3, 2.95), (0.66, 2.7), (0.7, 2.3))
NOOK = ((0.72, 2.1), (1.2, 2.3), (1.8, 2.1))
TIERS = ((0.0, 0.5, -0.1, 0.56), (0.4, 0.52, 0.04, 0.5), (0.84, 0.54, 0.17, 0.46), (1.3, 0.72, 0.28, 0.44))


def cave(m):
    wall(m, LEFT[:2], TIERS[:1], BLUE, 3, ((1.65, 2.85, 1.3),), gems=0.5)
    wall(m, ((-3.12, -1.75), (-3.12, 0.9)), TIERS[1:2], BLUE, 5, ((1.2, 2.55, 1.3),), gems=0.5)
    wall(m, ((-3.12, -1.35), (-3.12, 0.9)), TIERS[2:3], BLUE, 9, ((0.8, 2.2, 1.2),), gems=0.5)
    wall(m, ((-3.12, -0.9), (-3.12, 0.9)), TIERS[3:], BLUE, 6, ((1.5, 2.1, 1.4),), gems=0.6)
    wall(m, LEFT[1:], TIERS, BLUE, 7, ((-0.5, 0.25, 1.4),), gems=0.6)
    wall(m, NOOK, TIERS, BLUE, 8, gems=0.8, wide=0.5)
    wall(m, RIGHT[:3], TIERS, BLUE, 11, gems=0.5)
    wall(m, ((3.12, 1.6), (3.12, -1.95)), TIERS[:1], BLUE, 12, ((2.2, 3.4, 1.0),), gems=0.5)
    wall(m, ((3.12, 1.6), (3.12, -0.85)), TIERS[1:2], BLUE, 13, gems=0.5, until=2.36)  # or the cart would roll through it
    wall(m, ((3.12, 1.6), (3.12, -1.3)), TIERS[2:3], BLUE, 14, gems=0.5)
    wall(m, ((3.12, 1.6), (3.12, -0.9)), TIERS[3:], BLUE, 15, gems=0.5)
    # Far behind, where water falls into the dark.
    wall(
        m,
        FAR,
        ((-0.95, 0.9, -0.1, 0.4), (-0.15, 0.9, 0.05, 0.4), (0.65, 0.85, 0.12, 0.4), (1.4, 0.75, 0.2, 0.4)),
        DEEP,
        21,
        gems=0.0,
        wide=0.85,
    )
    sides = (((-3.21, -1.7), (-3.21, -0.72)), ((-3.21, -0.72), (-3.21, 1.2))), (((3.21, 1.6), (3.21, -0.8)), ((3.21, -1.65), (3.21, -1.85)))
    for line, high in zip((*sides[0], *sides[1]), (0.95, 1.7, 1.7, 0.9)):
        behind(m, line, -0.05, high, 0, "#14253f")
    for line, low, high, back in (
        (FAR, -0.95, 1.9, 0.12),
        (LEFT[1:], BELOW, 1.8, 0.1),
        (NOOK, BELOW, 1.8, 0.1),
        (RIGHT[:3], BELOW, 1.8, 0.1),
    ):
        behind(m, line, low, high, back, "#14253f")


def overhang(m):
    """Olive rock that hangs in from above, with the largest pieces of amber."""
    for x, y, z, w, deep, h, seed, turn in (
        (-0.72, 2.3, 1.72, 0.85, 1.0, 0.5, 1, 14),
        (0.02, 2.25, 1.7, 1.0, 1.25, 0.52, 2, -6),
        (0.72, 2.3, 1.74, 0.8, 1.0, 0.46, 3, -12),
        (-0.36, 1.98, 1.52, 0.86, 0.8, 0.42, 4, 8),
        (0.42, 1.95, 1.5, 0.84, 0.86, 0.42, 5, -9),
        (0.05, 2.05, 1.28, 0.9, 0.62, 0.4, 6, 4),
        (-1.12, 2.5, 1.74, 0.8, 0.9, 0.46, 7, 24),
    ):
        with m.at(x, y, z + h), m.at(tilt=180):  # broken off below, not above
            block(m, w, deep, h, (OLIVE[2], OLIVE[1], OLIVE[2], OLIVE[3]), seed, turn, 0)
        with m.at(x, y, z + h * 0.6):
            block(m, w * 0.96, deep * 0.96, h * 0.5, OLIVE, seed + 20, turn, 0)
    for x, y, z, size, turn, lean in (
        (-0.5, 1.66, 1.62, 0.78, -10, 78),
        (0.2, 1.54, 1.66, 0.4, 8, -24),
        (0.62, 1.55, 1.72, 0.52, 6, 34),
        (0.98, 1.76, 1.84, 0.36, 24, -30),
        (-0.98, 1.8, 1.9, 0.42, -20, 20),
        (0.02, 1.66, 1.96, 0.3, 0, 60),
        (0.12, 1.74, 1.4, 0.26, 0, -40),
        (0.4, 1.68, 1.98, 0.3, 4, 14),
    ):
        with m.at(x, y, z, turn=turn, lean=lean):
            nugget(m, size, round(size * 100))


def far_water(m):
    """Pale streaks where water runs down far behind, and what it falls into."""
    for x, y, top, wide in ((-0.34, 2.52, 1.35, 0.11), (0.42, 2.48, 0.6, 0.08)):
        low = -0.9 if x > -1 else 0.3
        rows = [
            [(x + wide * (u + 0.25 * wave(k * 0.4, u, x)), y - 0.04 * (1 - u * u), low + (top - low) * k / 14) for u in (-1, -0.4, 0.3, 1)]
            for k in range(15)
        ]
        m.sheet(rows, lambda p: mixed("#1f6f80", "#7cc9c8", soft(0.45 + 0.9 * wave(p.x * 16, p.z * 1.6, 4))), blend=True, smooth=True)
        with m.at(x, y - 0.05, top):
            m.moving("waterfall", top - low)
    m.sheet(
        [[(x, y, -0.88) for x in (-1.6, -0.6, 0.0, 0.6, 1.2)] for y in (1.3, 2.0, 2.9)],
        lambda p: mixed("#1d5a70", "#57b8b4", soft(1 - math.dist(p[:2], (-0.3, 2.5)) / 0.9)),
        blend=True,
    )


# --- the floor ---


def in_pit(x, y):
    """How far out from the middle of the earth a point is: 1 at its edge, and less in it. In front it is open."""
    cx, cy, rx, ry = PIT
    y = max(y, cy - 0.25) if abs(x - cx) < 1.25 else y
    return math.hypot((x - cx) / rx, (y - cy) / ry) + 0.1 * wave(x * 1.3, y * 1.3, 3)


LEDGES = (
    ([(0.42, 0.32), (0.5, -0.06), (0.78, -0.12), (1.02, -0.2), (1.12, 0.1), (0.9, 0.36)], 0.07),
    ([(0.4, 0.2), (0.42, -0.16), (0.72, -0.28), (1.08, -0.46), (1.2, -0.2), (0.8, 0.2)], 0.036),
    ([(-2.0, -0.24), (-1.62, -0.3), (-1.42, -0.24), (-1.44, 0.1), (-1.9, 0.1)], 0.07),
    ([(-2.0, -0.32), (-1.6, -0.42), (-1.26, -0.36), (-1.3, 0.06), (-1.8, 0.1)], 0.036),
)
"""Low steps from the flagstones down to the earth, at both sides."""


def ground(m):
    def height(x, y):
        inside = soft((1.02 - in_pit(x, y)) / 0.15)
        return (0.012 * wave(x * 2.2, y * 2.2, 5) + 0.008 * wave(x * 6, y * 6, 2)) * inside

    def color(p):
        tone = mixed(EARTH, EARTH_LIGHT, 0.9 * soft(patchy(p.x, p.y, 0.8, 3) * 1.6 - 0.45))
        tone = mixed(tone, EARTH_DARK, 0.85 * soft((in_pit(p.x, p.y) - 0.72) / 0.4))
        return mixed(tone, EARTH_DARK, 0.5 * soft(wave(p.x * 3.2, p.y * 3.2, 7) * 1.3 - 0.3))

    m.sheet([[(x, y, height(x, y)) for x, y in row] for row in grid(-2.1, 1.75, -D / 2, 0.75, 0.085)], color, blend=True)
    room = [(-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, 2.3), (-W / 2, 2.3)]
    luck, sites = Random(17), []
    for j, i in itertools.product(range(7), range(10)):
        sites.append((-3.35 + 0.72 * (i + 0.5 * (j % 2) + luck.uniform(-0.32, 0.32)), -2.35 + 0.68 * (j + luck.uniform(-0.32, 0.32))))
    sites = [(x, y) for x, y in sites if abs(x) < W / 2 and -D / 2 < y < 2.3]
    for (x, y), outline in zip(sites, fitted(sites, room, 0.007), strict=True):
        far = in_pit(x, y)
        px, py, rx, ry = PLATEAU
        hidden = math.hypot((x - px) / rx, (y - py) / ry) < 0.8 or math.dist((x, y), CLOTH_AT) < 0.5 or (y > 2.0 and x > 0.7)
        if far < 1.0 or hidden or (CHASM[0] < x < CHASM[1] and y > 1.62) or y > 2.15 or (x < -0.5 and y > 1.75):
            continue
        is_level = math.dist((x, y), CLOTH_AT) < 1.4 or any(math.dist((x, y), at) < 0.6 for at in (WINCH, (1.6, -1.5)))
        is_low = far < 1.2 + 0.1 * wave(x * 2, y * 2, 9) and not is_level
        flagstone(m, outline, STEP if is_low else FLAG, luck.choice(GREYS))
    for outline, h in LEDGES:
        flagstone(m, outline, h, luck.choice(GREYS))
    under = [(-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, 1.7), (-W / 2, 1.7)]
    m.sheet([[(*under[0], -0.02), (*under[1], -0.02)], [(*under[3], -0.02), (*under[2], -0.02)]], GREY_DARK)
    # Where it breaks off behind the notice board, and in front, where it is cut open.
    rows = [
        [(-W / 2 + W * k / 80, -D / 2 - 0.012 - 0.05 * abs(wave(k * 0.3, z * 7, 3)) * (z < 0), z + 0.004) for k in range(81)]
        for z in (BELOW, -0.15, -0.07, 0.0)
    ]
    rows.append([(x, -D / 2 + 0.01, -0.015) for x, *_ in rows[-1]])  # in under the ground, so that no light shows between
    m.sheet(
        rows,
        lambda p: mixed(
            mixed("#3b4450", "#6a727b", 0.7 + 3 * p.z + 0.4 * wave(p.x * 2.4, p.z * 9, 8)),
            EARTH_DARK,
            0.9 * soft((1.52 - abs(p.x + 0.42)) / 0.14),
        ),
        blend=True,
    )


def flagstone(m, outline, h, color):
    """A flat stone whose edge is broken, darker below."""
    points = []
    for a, b in zip(outline, [*outline[1:], outline[0]]):
        parts = max(1, round(math.dist(a, b) / 0.075))
        points += [(a[0] + (b[0] - a[0]) * k / parts, a[1] + (b[1] - a[1]) * k / parts) for k in range(parts)]
    moved = []
    for x, y in points:
        much = 0.075 * min(1, 8 * min(W / 2 - abs(x), y + D / 2))
        moved.append((x + much * wave(x * 5, y * 5, 1), y + much * wave(x * 5, y * 5, 8)))
    top = lambda p: mixed(color, "#a9b1b3", 0.5 * soft(patchy(p[0], p[1], 0.5, 6) * 1.7 - 0.5))  # noqa: E731
    middle = [sum(p[i] for p in moved) / len(moved) for i in (0, 1)]
    z = h + 0.004 * wave(middle[0] * 9, middle[1] * 9)
    paint = lambda face: top(middle) if face.normal.z > 0.9 else mixed(color, GREY_EDGE, 0.55) if face.normal.z > 0.3 else GREY_DARK  # noqa: E731
    m.loft(
        [[(x, y, up) for x, y in ring] for ring, up in ((moved, -0.02), (moved, z - 0.012), (inset(moved, 0.01), z))],
        paint,
        open_ends=(True, False),
    )


WAY_END = 0.3, -0.95
"""Where the way through the earth ends."""


def dug_up(m):
    """Heaps beside the places where they dig, with a hollow before each, and stones that came up."""
    luck = Random(5)
    for x, y, turn in SHOVELS:
        with m.at(x, y, turn=turn):
            heap(m, 0.25, -0.23, 0.18, 0.1, 1)
            with m.at(0.02, -0.215, 0.0):
                m.lathe(
                    [(0.12, 0), (0.105, 0.016), (0.08, 0.018), (0.055, 0.008), (0, 0.006)],
                    lambda face: EARTH_DARK if math.hypot(*face.calc_center_median()[:2]) < 0.07 else EARTH,
                    sides=14,
                )
    for x, y, r, h, seed in ((-0.78, -1.84, 0.25, 0.095, 3), (0.62, -1.86, 0.21, 0.085, 4)):
        heap(m, x, y, r, h, seed)
    for k in range(26):
        a, far = luck.uniform(0, math.tau), luck.uniform(0.3, 0.92)
        x, y = PIT[0] + PIT[2] * far * math.cos(a), PIT[1] + PIT[3] * far * math.sin(a)
        if any(math.dist((x, y), spot[:2]) < 0.2 for spot in (*SHOVELS, *HAMMERS, WAY_END)):
            continue
        with m.at(x, y):
            if k % 5 == 0:
                with m.at(z=0.012, turn=luck.uniform(0, 180)):
                    amber(m, luck.uniform(0.035, 0.05), k)
            else:
                boulder(m, luck.uniform(0.05, 0.12), luck.uniform(0.05, 0.09), luck.uniform(0.03, 0.06), 60 + k, luck.uniform(0, 90))


def heap(m, x, y, r, h, seed=0):
    """Loose earth in a flat heap, with clods in it and around it."""
    luck, rings = Random(seed), []
    for share, up in ((1.15, -0.01), (1, 0.08), (0.84, 0.36), (0.62, 0.7), (0.38, 0.93), (0.16, 1)):
        ring = []
        for k in range(18):
            a = math.tau * k / 18
            u, v = math.cos(a), math.sin(a)
            out = r * share * (1 + 0.38 * wave(u * 1.5, v * 1.5, seed) + 0.05 * wave(u * 5, v * 5, seed + up * 5))
            ring.append(
                (x + out * u * 1.2, y + out * v * 0.85, h * up * (1 + 0.35 * wave(u * 9 * share, v * 9 * share, seed + 2) * (up > 0)))
            )
        rings.append(ring)
    m.loft(
        rings[:],
        lambda p: mixed(EARTH_DARK, "#8f6d5f", 0.35 + soft(p.z / h) * 0.55 + 0.35 * wave(p.x * 14, p.y * 14)),
        blend=True,
        open_ends=(True, False),
    )
    for k in range(2):  # stones that came up with it
        a = luck.uniform(0, math.tau)
        with m.at(x + 0.5 * r * math.cos(a), y + 0.45 * r * math.sin(a), h * 0.55, turn=luck.uniform(0, 90), tilt=20):
            boulder(m, r * 0.5, r * 0.36, r * 0.3, seed * 9 + k)
    for _ in range(6):
        a, far, size = luck.uniform(0, math.tau), luck.uniform(0.1, 1.15), r * luck.uniform(0.1, 0.24)
        points = [Vector([luck.uniform(-1, 1) for _ in range(3)]).normalized() * size for _ in range(9)]
        tone = mixed(EARTH, "#9a7667", luck.random())
        with m.at(x + r * far * math.cos(a), y + r * far * math.sin(a), h * max(0.05, 1 - far) * 0.95):
            m.hull(
                points, lambda face, tone=tone: mixed(EARTH_DARK, tone, soft(face.normal.z + 0.6)), lambda _, tone=tone: tone, size * 0.12
            )


# --- the place in the light ---


def round_line(share, seed, jag=0.05, count=54):
    """The broken outline of the round rock, so large."""
    px, py, rx, ry = PLATEAU
    result = []
    for k in range(count):
        a = math.tau * k / count
        out = share * (1 + jag * 2.2 * wave(math.cos(a) * 2.6, math.sin(a) * 2.6, seed) + jag * ((k * 7 + seed) % 3 - 1) * 0.35)
        result.append((px + rx * out * math.cos(a), py + ry * out * math.sin(a)))
    return result


def plateau(m):
    px, py, *_ = PLATEAU
    for low, high, share, seed in ((-0.9, 0.2, 0.93, 1), (0.16, 0.37, 0.99, 2), (0.34, HIGH, 1.05, 3)):
        line = round_line(share, seed, 0.11)

        def side(face, seed=seed):
            if abs(face.normal.z) > 0.5:
                return PALE[3]
            return mixed(PALE[2], PALE[1], 0.4 + 0.5 * wave(face.calc_center_median().x * 5, seed, 2))

        m.loft(
            [[(x, y, z) for x, y in ring] for ring, z in ((line, low), (line, high - 0.02), (inset(line, 0.015), high))],
            side,
            open_ends=(True, True),
        )
        if high < HIGH:
            m.loft([[(x, y, z) for x, y in line] for z in (high - 0.01, high)], PALE[1], open_ends=(True, False))
    top = [inset(round_line(1.05, 3, 0.11), 0.015)]
    top += [[(px + (x - px) * k, py + (y - py) * k) for x, y in top[0]] for k in (0.86, 0.68, 0.45, 0.2)]

    def color(p):
        far = math.hypot((p.x - LIGHT_FOOT[0]) / 0.82, (p.y - LIGHT_FOOT[1]) / 0.52)
        tone = mixed("#c2b679", "#a19a6c", soft((far - 0.78) / 0.3))
        return mixed(tone, "#8f8759", 0.4 * soft(wave(p.x * 2.5, p.y * 7, 4) * 1.5 - 0.2))

    m.loft([*([(x, y, HIGH) for x, y in ring] for ring in top), [(px, py, HIGH)]], color, blend=True, open_ends=(True, False))
    m.lamp(px, py, HIGH + 0.3, "#ffe27a", 0.16, 1.2)
    with m.at(-1.98, 1.55, HIGH - 0.03, turn=20), m.at(tilt=6, lean=9):
        golden_shovel(m)
    for x, y, size, seed in ((-0.62, 1.2, 0.2, 8), (-2.12, 0.92, 0.17, 9), (-0.72, 0.98, 0.12, 10)):
        turn = math.degrees(math.atan2((y - py) / 0.4, (x - px) / 0.9)) + 90
        with m.at(x, y - 0.03, 0.26, turn=turn):
            nugget(m, size, seed)


LIGHT_FOOT, LIGHT_TOP = (-1.5, 1.4), (-1.95, 2.15, 2.35)
"""Where the light falls, and where it comes from."""


def light(m):
    """The light that falls in through the hole, in a cone, and dust that glitters in it."""
    top, foot = Vector(LIGHT_TOP), Vector((*LIGHT_FOOT, HIGH + 0.012))
    rings = []
    for k in range(9):
        t = k / 8
        p, wide = foot.lerp(top, t), 1 - 0.72 * t
        rings.append(
            [(p.x + 0.78 * wide * math.cos(a), p.y + 0.46 * wide * math.sin(a), p.z) for a in (math.tau * j / 40 for j in range(40))]
        )
    high = top.z - foot.z
    m.loft(
        rings, lambda p: mixed("#241c06", "#b3901f", soft((p.z - foot.z) / high)), blend=True, material="lampshine", open_ends=(True, True)
    )
    way = top - foot
    tilt = math.asin(-way.y / way.length)
    with m.at(*foot, tilt=math.degrees(tilt), lean=math.degrees(math.atan2(way.x, way.z))):
        m.moving("glitter", way.length)


def golden_shovel(m):
    """Standing in the ground."""
    m.tube([(0, 0, 0.14), (0, 0, 0.46)], 0.017, "#c98f2a", sides=8)
    m.tube(
        bent([(-0.055, 0, 0.55), (-0.045, 0, 0.47), (0.045, 0, 0.47), (0.055, 0, 0.55), (-0.055, 0, 0.55)], 0.014), 0.014, GOLDEN, sides=8
    )
    blade = [(-0.03, 0.0), (0.03, 0.0), (0.085, 0.08), (0.092, 0.2), (-0.092, 0.2), (-0.085, 0.08)]
    with m.at(0, -0.012):
        m.slab(blade, 0.024, lambda face: "#ffe06a" if face.normal.z > 0.4 else GOLDEN, back_face=True)
    m.tube([(0, -0.018, 0.06), (0, -0.016, 0.2)], 0.014, "#f8d65a", sides=6)


def stair_up(m):
    x, y, turn = UP
    rise = (HIGH - FLAG) / 5
    with m.at(x, y, turn=turn):
        for k in range(4):
            z = HIGH - rise * (k + 1)
            with m.at(0, -RUN * (k + 0.5) + 0.04, z - 0.04):
                beam(m, 0.8, RUN + 0.02, 0.04, ("#d8bd72", "#c89d5c", "#d6b468", "#c4a058")[k], k, 0.009, 5, k % 2)
            with m.at(0, -RUN * k - 0.02, FLAG):
                m.box(0.76, 0.02, z - FLAG - 0.03, "#8a6a40")
        for s in (-1, 1):  # what the steps rest on
            side = [(0.1, FLAG), (0.1, HIGH - 0.05), (-RUN * 4 - 0.02, FLAG + 0.06), (-RUN * 4 - 0.02, FLAG)]
            m.loft([[(s * 0.39 + dx, v, z) for v, z in side] for dx in (-0.02, 0.02)], "#7d6038")
        posts = {}
        for s, (v, z) in itertools.product((-1, 1), ((0.12, HIGH), (-RUN * 4 - 0.02, FLAG))):
            posts[s, v > 0] = (s * 0.47, v, z)
            with m.at(s * 0.47, v, z - 0.04):
                beam(m, 0.06, 0.06, 0.32, TIMBER[1], round(s * 3 + z * 9), 0.008, 2, 1, sides=("front", "left", "right"))
                with m.at(z=0.32):
                    m.box(0.075, 0.075, 0.02, TIMBER[2], bevel=0.006)
                m.tube(
                    [(0.036 * math.cos(a), 0.036 * math.sin(a), 0.25) for a in (math.tau * i / 10 for i in range(11))], 0.013, ROPE, sides=6
                )
        for s in (-1, 1):
            low, high = Vector(posts[s, False]), Vector(posts[s, True])
            for up, sags in ((0.21, 0.09), (0.12, 0.07)):
                rope(m, low + Vector((0, 0, up)), high + Vector((0, 0, up)), sags)
            for k in range(1, 5):  # a net between the two
                a = low.lerp(high, k / 5) - Vector((0, 0, 0.3 * (k / 5) * (1 - k / 5)))
                m.tube([tuple(a + Vector((0, 0, 0.21))), tuple(a + Vector((0, 0.02, 0.07)))], 0.005, ROPE, sides=4)
            end = Vector((s * 0.88, 0.2 if s < 0 else 0.26, HIGH))
            with m.at(*end):
                beam(m, 0.05, 0.05, 0.2, TIMBER[0], 4 + s, 0.007, 2, sides=("front",))
            rope(m, high + Vector((0, 0, 0.21)), end + Vector((0, 0, 0.17)), 0.06)


def rope(m, a, b, sags, r=0.011, color=ROPE):
    """Hanging from one point to another."""
    line = [a.lerp(b, k / 10) - Vector((0, 0, 4 * sags * (k / 10) * (1 - k / 10))) for k in range(11)]
    m.tube([tuple(p) for p in line], r, color, sides=6)


# --- the way up to the Mine Shack ---


def way_up(m):
    """An entrance of thick beams at the foot of a lit stair."""
    half, high, rise, run = 0.42, 1.12, 0.115, 0.15
    with m.at(*ENTRANCE, turn=TURNED):
        for k in range(8):
            with m.at(0, run * (k + 0.5), FLAG + rise * (k + 1) - 0.045):
                beam(m, 0.78, run + 0.03, 0.045, STAIR[k % 3], k, 0.009, 5, k % 2)
            with m.at(0, run * k + 0.03, FLAG):
                m.box(0.76, 0.02, rise * (k + 1) - 0.05, "#5d3f22")
            for s in (-0.3, 0.3):
                with m.at(s, run * k + 0.012, FLAG + rise * (k + 1) - 0.095):
                    m.box(0.07, 0.03, 0.05, "#8d6a3c", bevel=0.006)
        glow = lambda p: mixed("#c98a45", "#4a3020", soft(0.15 + 0.75 * p.y + 0.35 * wave(p.y * 5, p.z * 3, 2)))  # noqa: E731
        reach = 1.3
        for s in (-1, 1):  # its sides
            rows = [
                [(s * (half + 0.01), reach * k / 8, z + (0.75 * k / 8 if z else 0)) for k in range(9)][::-s]
                for z in (0, 0.4, 0.8, high + 0.06)
            ]
            m.sheet(rows, glow, blend=True)
            for k in range(1, 4):
                with m.at(s * (half - 0.005), 0.28 * k, FLAG + rise * 1.8 * k - 0.05):
                    m.box(0.05, 0.07, 0.86, TIMBER[k % 3], bevel=0.008)
        m.sheet([[(s * half, reach * k, high + 0.06 + 0.75 * k) for s in (1, -1)] for k in (0, 0.5, 1)], "#4a3020")
        m.sheet([[(s * half, reach, z) for s in (-1, 1)] for z in (0, 1.95)], "#6a4526")
        # From outside.
        for a, b in (
            ((-half - 0.05, reach + 0.05), (-half - 0.05, 0.1)),
            ((half + 0.05, 0.1), (half + 0.05, reach + 0.05)),
            ((half + 0.05, reach + 0.05), (-half - 0.05, reach + 0.05)),
        ):
            m.sheet([[(*p, z) for p in (a, b)] for z in (BELOW, 1.2)], BLUE[2])
        for x, y, z, w, deep, h, seed in (
            (-0.78, 0.75, BELOW, 0.6, 1.3, 1.75, 53),
            (0.78, 0.8, BELOW, 0.6, 1.2, 1.95, 54),
            (0.0, 1.62, BELOW, 1.3, 0.5, 1.9, 55),
        ):
            with m.at(x, y, z):
                block(m, w, deep, h, BLUE, seed, 0, 0)
        with m.at(0, reach / 2, high + 0.56, tilt=30):
            block(m, 1.35, reach * 1.25, 0.3, BLUE, 51, 0, 0)
            for x, y, w, deep, h, seed in (
                (-0.32, -0.38, 0.62, 0.42, 0.24, 56),
                (0.32, -0.1, 0.66, 0.5, 0.3, 57),
                (-0.2, 0.28, 0.8, 0.5, 0.34, 58),
            ):
                with m.at(x, y, 0.24, tilt=-18):
                    block(m, w, deep, h, BLUE, seed, 0, 0)
            with m.at(0.3, -0.36, 0.42, turn=8, lean=30):
                nugget(m, 0.22, 12)
        rail = [(-half + 0.07, 0.02, FLAG + 0.36), (-half + 0.07, 1.1, FLAG + 0.36 + rise / run * 1.08)]
        m.tube(rail, 0.026, "#d2a860", sides=8)
        for v in (0.06, 0.5):
            z = FLAG + rise / run * v
            m.tube([(-half + 0.07, v, z), (-half + 0.07, v, z + 0.35)], 0.02, "#a87f46", sides=8)
        # The beams.
        for s in (-1, 1):
            with m.at(s * (half + 0.09), -0.05, 0):
                beam(m, 0.2, 0.2, high + 0.02, TIMBER[(s + 1) // 2], 5 + s, 0.018, 6, 2, sides=("front", "left", "right"))
        with m.at(0, -0.09, high, lean=-2.5):
            beam(m, 1.36, 0.27, 0.19, TIMBER[2], 9, 0.02, 7, 3)
        for s in (-1, 1):
            with m.at(0, -0.13):
                rough_beam(m, s * half * 0.98, high - 0.26, s * half * 0.45, high + 0.02, 0.075, TIMBER_DARK, 0.06)
            for z in (0.05, 0.13):
                with m.at(s * (half + 0.09), -0.23, high + z):
                    m.ball(0.017, "#5a4326", scale=(1, 0.6, 1), sides=8)
        m.lamp(0, 0.5, 1.0, "#ffbf62", 1.1, 1.25)
        with m.at(0.32, 0.03, high + 0.005, scale=0.45):  # on the beam
            chain(m, 2, IRON_DARK, IRON)
            with m.at(z=-0.34):
                round_lantern(m)
        m.way_to("mineShack", 0, 0.1, 0.62)
        for at in ((0, 1.22, FLAG + rise * 8), (0, 1.05, FLAG + rise * 8), (0, 0, FLAG + rise), (0, -run, FLAG)):
            m.spot("aisle", *at)


# --- the great drill ---


def rivets(m, r, z, count, size=0.013, color=BRASS_LIGHT):
    for k in range(count):
        a = math.tau * (k + 0.5) / count
        with m.at(r * math.cos(a), r * math.sin(a), z):
            m.ball(size, color, sides=6)


def drill(m):
    """Pointing left, its right end at the origin."""
    with m.at(lean=-90):
        m.lathe(
            [(0.0, 0), (0.29, 0), (0.31, 0.02), (0.33, 0.2), (0.34, 0.45), (0.33, 0.7), (0.305, 0.9), (0.28, 0.92), (0, 0.92)],
            lambda p: mixed(BRASS, BRASS_LIGHT, 0.7 * soft(1 - abs(math.atan2(p.x, -p.y) - 0.5) / 0.5)),
            sides=40,
            blend=True,
        )
        for z in (0.04, 0.8):
            m.lathe([(0.32, z), (0.352, z + 0.01), (0.352, z + 0.09), (0.32, z + 0.1)], BRASS_DARK, sides=40, open_ends=(True, True))
            rivets(m, 0.352, z + 0.05, 16)
        for k in range(7):  # seams between its plates, where they are seen
            a = math.tau * (k + 5.3) / 12
            seam = [
                (r * math.cos(a), r * math.sin(a), z) for r, z in ((0.322, 0.14), (0.341, 0.3), (0.3415, 0.45), (0.337, 0.62), (0.32, 0.8))
            ]
            m.tube(seam, 0.0045, BRASS_DARK, sides=4)
        m.lathe([(0.29, 0.92), (0.275, 0.98), (0.235, 1.0)], STEEL_DARK, sides=36, open_ends=(True, True))
        for k in range(5):  # its tip, with ribs that wind around it
            r1, r2, z = 0.245 - 0.045 * k, 0.2 - 0.045 * k, 0.99 + 0.105 * k
            m.lathe(
                [(r1, z), (r2 + 0.004, z + 0.108)],
                lambda p: mixed(STEEL, STEEL_LIGHT, 0.6 * soft(1 - abs(math.atan2(p.x, -p.y) - 0.4) / 0.6)),
                sides=32,
                blend=True,
                open_ends=(True, True),
            )
            ring = [
                ((r1 - 0.004) * math.cos(a), (r1 - 0.004) * math.sin(a), z + 0.035 + 0.03 * math.cos(a))
                for a in (math.tau * i / 30 for i in range(31))
            ]
            m.tube(ring, 0.021 - 0.002 * k, STEEL_LIGHT, sides=8)
        with m.at(z=1.51):
            m.lathe([(0.035, 0), (0.0, 0.13)], STEEL_LIGHT, sides=14, open_ends=(True, False))
        m.lathe([(0.13, -0.12), (0.13, 0.01)], STEEL_DARK, sides=20, open_ends=(True, True))
        with m.at(z=-0.2):  # the cogwheel
            teeth = []
            for k in range(14):
                for share, r in ((0.05, 0.3), (0.2, 0.375), (0.5, 0.375), (0.65, 0.3)):
                    a = math.tau * (k + share) / 14
                    teeth.append((r * math.cos(a), r * math.sin(a)))
            m.loft([[(x, y, z) for x, y in teeth] for z in (0, 0.1)], lambda face: STEEL if abs(face.normal.z) < 0.5 else "#6f6b70")
            m.lathe([(0.09, -0.05), (0.09, 0.01)], STEEL_LIGHT, sides=18, open_ends=(False, True))
            m.ball(0.045, STEEL_LIGHT, sides=10)
    with m.at(-0.42, -0.315, -0.03, tilt=6):  # the porthole and its lid
        with m.at(tilt=90):
            m.lathe(
                [(0.17, 0), (0.195, 0.01), (0.195, 0.045), (0.165, 0.05), (0.155, 0.03), (0, 0.045)],
                lambda face: "#23262c" if math.hypot(*face.calc_center_median()[:2]) < 0.15 else BRASS_DARK,
                sides=32,
                smooth=False,
            )
        rows = []
        for i in range(7):
            b = math.radians(46) * i / 6
            rows.append(
                [
                    (0.2 * math.cos(a), -0.045 - 0.16 * math.sin(b) * math.sin(a) ** 0.5, 0.2 * math.sin(a) * math.cos(b))
                    for a in (math.pi * k / 24 for k in range(24, -1, -1))
                ]
            )
        m.sheet(rows[::-1], lambda p: mixed("#7d6b59", "#ab9881", soft(p.z / 0.18)), blend=True)
        m.sheet([[(x, y + 0.012, z) for x, y, z in row[::-1]] for row in rows[::-1]], "#4e4238")
        m.flakes([([(-0.03, -0.047, 0.03), (-0.1, -0.047, -0.02), (-0.09, -0.047, -0.06), (0.0, -0.047, 0.02)], "#5d646e")])


def girder(m, a, b):
    """A rail of iron from one point to another, both as high."""
    way = Vector(b) - Vector(a)
    with m.at(*a, turn=math.degrees(math.atan2(way.y, way.x))), m.at(way.length / 2):
        for z, wide, high in ((0, 0.13, 0.03), (0.03, 0.045, 0.11), (0.14, 0.13, 0.03)):
            with m.at(z=z):
                m.box(way.length, wide, high, lambda face: RAIL_LIGHT if face.normal.z > 0.5 else RAIL, bevel=0.005)


def hanging_drill(m):
    for y in (0.72, 1.2):
        girder(m, (0.9, y, RAILS), (3.3, y, RAILS))
    for x in (1.12, 2.86):
        girder(m, (x, 0.64, RAILS + 0.17), (x, 2.3, RAILS + 0.17))
    with m.at(2.84, 0.72, 1.36, turn=-8, lean=3, scale=1.14):
        drill(m)
        for x in (-0.24, -0.62):
            with m.at(x, 0.1, 0.31):
                m.box(0.16, 0.62, 0.05, STEEL, bevel=0.012)
                m.box(0.1, 0.16, 0.2, STEEL_DARK, bevel=0.01)
                for y in (-0.24, 0.24):
                    m.tube([(0, y, 0), (0, y, 0.2)], 0.02, STEEL_LIGHT, sides=8)
                    with m.at(0, y, 0.05):
                        m.cyl(0.034, 0.02, STEEL_LIGHT, sides=6)
    with m.at(2.3, 0.0, 0.9, turn=-7, lean=7), m.at(tilt=-16):  # the display, clear of the cloth behind it
        w, h = 1.06, 0.31
        m.box(w + 0.08, 0.05, h + 0.08, lambda face: STEEL_LIGHT if face.normal.z > 0.5 else "#9a9795", bevel=0.012)
        with m.at(0, -0.026, 0.04):
            m.box(w, 0.012, h, "#23252a", bevel=0.003)
            m.flakes(
                [
                    (
                        [(x, -0.0068, 0.012), (x + 0.07, -0.0068, 0.012), (x + 0.17, -0.0068, h - 0.012), (x + 0.1, -0.0068, h - 0.012)],
                        "#343840",
                    )
                    for x in (-0.3, -0.16)
                ]
            )
        for x in (-0.3, 0.3):
            m.tube([(x, 0.02, h + 0.04), (x, 0.42, h + 0.2)], 0.016, STEEL_DARK, sides=6)


FOLDS = ((172, 0.5), (196, 0.3), (217, 0.62), (232, 0.42), (252, 0.7), (266, 0.36), (290, 0.55), (307, 0.28), (330, 0.6), (352, 0.45))
"""Which way the deep folds of the cloth run down, in degrees, 270 being to the front, and how far down each begins."""


def covered(m):
    """Something huge under a cloth that lies on the floor all around in deep, long folds. Nobody knows what."""
    cx, cy = CLOTH_AT
    luck, shades, rings = Random(6), {}, []
    folds = [(math.radians(a), begins, luck.uniform(0.2, 0.3), luck.choice((-1, 1))) for a, begins in FOLDS]
    # Close together in front, where it is seen.
    turns = [math.radians(160 + 215 * k / 170) for k in range(170)] + [math.radians(15 + 145 * k / 12) for k in range(12)]

    def fold(a, far):
        """How deep into a fold a point is, 0 to 1, and how much it is on the ridge beside one. They begin somewhere on the way
        down and get wider, one side of each steeper than the other."""
        deep = ridge = 0.0
        for at, begins, wide, side in folds:
            share = (far - begins) / (1.05 - begins)
            if share <= 0:
                continue
            aside, wide = side * ((a - at + math.pi) % math.tau - math.pi), wide * (0.32 + 0.68 * share)
            deep = max(deep, soft(1 - abs(aside) / (wide if aside > 0 else wide * 0.45)) * soft(share * 1.6))
            ridge = max(ridge, math.exp(-(((aside / wide + 0.65) / 0.35) ** 2)) * min(1, share * 2))
        return deep, ridge

    shape = [(0.12, 0.998), (0.24, 0.985), (0.36, 0.955), (0.47, 0.9), (0.57, 0.82), (0.66, 0.715), (0.74, 0.6), (0.81, 0.48)]
    shape += [(0.87, 0.36), (0.92, 0.245), (0.96, 0.14), (0.99, 0.06), (1.005, 0.035), (1.02, 0.018), (1.05, 0.0)]
    for far, up in shape:
        ring = []
        for a in turns:
            c, s = math.cos(a), math.sin(a)
            rx, ry = 0.9 if c < 0 else 0.84, 1.16 if s < 0 else 1.1
            deep, ridge = fold(a, far)
            r = far * (1 - 0.17 * deep * far + 0.06 * ridge * far + 0.035 * wave(c * 2, s * 2, far * 2))
            r += 0.045 * wave(c * 5, s * 5, 4) * soft((far - 0.72) / 0.3)
            x, y = r * rx * c * (1 + 0.1 * abs(s)) + 0.12 * (1 - far), r * ry * s * (1 + 0.1 * abs(c)) + 0.3 * (1 - far)
            # Corners of what is below it push up the cloth.
            peak = 0.13 * math.exp(-(((x + 0.42) / 0.17) ** 2 + ((y - 0.05) / 0.26) ** 2))
            peak += 0.09 * math.exp(-(((x - 0.3) / 0.2) ** 2 + ((y + 0.35) / 0.2) ** 2))
            p = (cx + x, cy + y, FLAG + 0.004 + (0.93 * up + peak * up) * (1 - 0.12 * deep * (1 - up)) + 0.03 * ridge * (far > 0.95))
            ring.append(p)
            shades[tuple(Vector(p))] = deep, ridge, up, c, far
        rings.append(ring)
    tip = (cx + 0.12, cy + 0.3, FLAG + 0.934)
    shades[tuple(Vector(tip))] = 0, 0, 1, 0, 0

    def color(p):
        deep, ridge, up, c, far = shades[tuple(p)]
        tone = mixed(CLOTH, CLOTH_LIGHT, 0.75 * ridge + 0.5 * up * (1 - deep) - 0.2)
        tone = mixed(tone, "#85867a", 0.6 * soft(patchy(p.x, p.y + p.z, 0.45, 5) * 2 - 0.7) + 0.4 * soft((c - 0.2) / 0.8))
        tone = mixed(tone, CLOTH_DARK, 0.9 * deep**1.4)
        return mixed(tone, CLOTH_DARK, 0.45) if far == 1.005 else tone  # where its hem is sewn

    m.loft([*rings[::-1], [tip]], color, blend=True, smooth=True, open_ends=(True, False))


# --- in the middle ---


def hard_hat(m):
    """Orange, with a lamp, lying on its brim: HELMET in src/render/costumes.ts draws the same."""
    orange, light = "#f08a1c", "#ffb04a"
    m.lathe(
        [(0.1, 0.008), (0.135, 0), (0.138, 0.008), (0.108, 0.018), (0.104, 0.05), (0.085, 0.09), (0.045, 0.114), (0, 0.12)],
        orange,
        sides=24,
    )
    m.tube([(0, 0.108 * math.cos(a), 0.012 + 0.11 * math.sin(a)) for a in (math.pi * k / 12 for k in range(13))], 0.013, light, sides=6)
    for s in (-1, 1):
        m.tube(
            [(s * 0.05, 0.092 * math.cos(a), 0.012 + 0.096 * math.sin(a)) for a in (math.pi * k / 12 for k in range(13))],
            0.008,
            light,
            sides=5,
        )
    with m.at(0, -0.1, 0.055, tilt=78):
        m.lathe([(0.026, 0), (0.036, 0.012), (0.036, 0.024), (0.03, 0.026)], "#6b6b70", sides=16, open_ends=(True, True))
        with m.at(z=0.02):
            m.lathe([(0.03, 0), (0.02, 0.007), (0, 0.01)], "#fff3a8", sides=14, material="glow")


def jackhammer(m):
    """Yellow, standing on its chisel."""
    m.tube([(0, 0, 0), (0, 0, 0.12)], 0.013, STEEL_LIGHT, sides=8)
    m.lathe([(0.022, 0.1), (0.034, 0.12), (0.034, 0.16), (0.05, 0.17)], STEEL_DARK, sides=14, open_ends=(True, True))
    with m.at(z=0.16):
        m.box(0.12, 0.1, 0.2, "#ffd91e", bevel=0.018, top=(1.25, 1.1))
        for x in (-0.03, 0.03):
            with m.at(x, -0.054, 0.04):
                m.box(0.014, 0.012, 0.12, "#d9ae10", bevel=0.003)
    m.tube([(-0.13, 0, 0.35), (0.13, 0, 0.35)], 0.016, STEEL, sides=8)
    for s in (-1, 1):
        m.tube([(s * 0.09, 0, 0.35), (s * 0.15, 0, 0.35)], 0.022, "#6d4a34", sides=10)


def notice_board(m):
    """What to do here, with a jackhammer and a helmet, on two posts."""
    w, h, low = 0.92, 0.58, 0.42
    for x in (-0.3, 0.3):
        with m.at(x, 0.045):
            beam(m, 0.085, 0.07, low + h + 0.1, TIMBER[1], round(x * 9), 0.01, 4, 1, sides=("front",))
    with m.at(0, 0, low):
        m.box(w, 0.035, h, "#d9cda4", bevel=0.005)
        for turn, long, high in ((0, w, h), (90, h, w), (180, w, h), (270, h, w)):
            with m.at(0, 0, h / 2, lean=turn), m.at(0, -0.02, -high / 2 - 0.02):
                beam(m, long + 0.05, 0.06, 0.05, TIMBER[turn // 90 % 2], turn + 3, 0.009, 3, sides=("front",))
        paper = [(-0.41, 0.05), (-0.1, 0.035), (0.41, 0.05), (0.4, 0.3), (0.415, 0.53), (0.05, 0.545), (-0.4, 0.53), (-0.415, 0.25)]
        with m.at(0, -0.022):
            m.slab(paper, 0.004, "#f2ead0")
        for x, z in ((-0.37, 0.08), (0.37, 0.08), (0.37, 0.5), (-0.37, 0.5)):
            with m.at(x, -0.026, z):
                m.ball(0.012, "#8a7d66", scale=(1, 0.6, 1), sides=8)
        with m.at(-0.01, -0.024, 0.455):
            m.text("Dig here!", 0.082, "#6b4a34", depth=0.012, bold=0.02, width=0.62)
        with m.at(-0.2, -0.03, 0.19, lean=32, scale=0.62), m.at(z=-0.18):
            jackhammer(m)
        with m.at(-0.02, -0.03, 0.09, scale=0.62):
            hard_hat(m)
        for k in range(5):  # scribbled lines
            z, long = 0.35 - 0.055 * k, (0.17, 0.2, 0.14, 0.19, 0.1)[k]
            line = [(0.14 + long * i / 12, -0.0245, z + 0.008 * math.sin(i * 2.1 + k * 1.3)) for i in range(13)]
            m.tube(line, 0.0042, "#8c8069", sides=4)
        with m.at(0.38, 0.0, h + 0.03, lean=14, turn=24):
            hard_hat(m)


TROUGH_SIZE = (0.84, 0.3, 0.2)
"""How wide, deep and high the trough is. The helmets in it are HELMETS in src/render/caveMine.ts, which draws them."""


def trough(m):
    w, deep, h = TROUGH_SIZE
    for s in (-1, 1):
        with m.at(0, s * deep / 2, 0.02, tilt=s * -9):
            m.box(w, 0.025, h, "#b38d4e", bevel=0.004)
            count = 7
            for k in range(count):
                with m.at(-w / 2 + w * (k + 0.5) / count, -0.014 if s < 0 else 0.014, -0.005):
                    beam(
                        m,
                        w / count - 0.008,
                        0.02,
                        h + 0.01 + 0.006 * (k % 3),
                        ("#d9bd78", "#cfb06a", "#e0c887")[k % 3],
                        k + s,
                        0.005,
                        3,
                        sides=("front",) if s < 0 else ("top",),
                    )
        with m.at(s * (w / 2 - 0.01), 0, 0.0, lean=s * 7):
            beam(m, 0.05, deep + 0.08, h + 0.05, "#a8854a", 5 + s, 0.008, 3, sides=("front", "left", "right"))
    with m.at(z=0.02):
        m.box(w - 0.06, deep - 0.05, 0.03, "#6f5530")
    with m.at(z=0.05):
        m.box(w - 0.07, deep - 0.05, 0.05, "#a87a34")


def middle(m):
    with m.at(-0.16, 1.4, FLAG, turn=3):
        notice_board(m)
    with m.at(*TROUGH, FLAG, turn=4):
        trough(m)
        for x in (-0.27, 0.0, 0.27):
            m.spot("helmet", x, -0.36, turn=180)
    with m.at(0.5, 0.84, FLAG, turn=-24, scale=1.3), m.at(lean=-13, tilt=-7):
        jackhammer(m)
    for x, y, w, h, seed, up in ((0.5, 1.42, 0.42, 0.34, 4, 0.33), (-1.98, 0.5, 0.42, 0.34, 12, 0.33)):
        with m.at(x, y, 0.02):
            block(m, w, 0.4, h, BLUE, seed, 8, 2)
            with m.at(z=up, scale=1.35):
                round_lantern(m)


# --- the grotto, and the winch ---


def spike(m, r, h, seed, lean=0.0, tone="#1d4fa0"):
    """Bright blue rock that ends in a point."""
    luck = Random(seed)
    points = []
    for k in range(6):
        a = math.tau * (k + luck.uniform(-0.25, 0.25)) / 6
        for share, z in ((1, 0), (0.86, h * luck.uniform(0.3, 0.5)), (0.4, h * luck.uniform(0.72, 0.84))):
            points.append((r * share * math.cos(a) + lean * z, r * share * math.sin(a) * 0.8, z))
    points.append((lean * h, 0, h))
    m.hull(points, lit_by(("#3d78c8", tone, "#0f2450", "")), lambda _: mixed(tone, "#6fb0ff", 0.45), 0.008)


def grotto(m):
    # A curtain of dark points, and brighter ones that have grown before it.
    for k in range(8):
        with m.at(0.78 + 0.125 * k, 2.0 + 0.05 * (k % 2), FLAG):
            spike(
                m, 0.16, (0.8, 1.12, 0.94, 1.38, 1.16, 1.42, 1.0, 1.2)[k], k + 20, (0.03, 0.0, -0.04)[k % 3], ("#16336e", "#1b3f86")[k % 2]
            )
    for x, y, r, h, seed, lean in (
        (0.86, 1.78, 0.17, 0.62, 1, 0.05),
        (1.12, 1.84, 0.19, 0.84, 2, 0.02),
        (1.42, 1.84, 0.2, 0.96, 3, -0.03),
        (1.64, 1.72, 0.17, 0.72, 4, -0.08),
        (1.26, 1.68, 0.12, 0.42, 5, 0.04),
        (0.92, 1.56, 0.1, 0.3, 7, 0.06),
    ):
        with m.at(x, y, FLAG):
            spike(m, r, h, seed, lean)
    m.lamp(1.18, 1.62, 0.6, "#4f9cff", 0.7, 0.8)
    luck = Random(4)
    for outline, z in (
        ([(0.72, 1.2), (1.12, 1.04), (1.5, 1.12), (1.62, 1.95), (0.8, 1.98)], 0.17),
        ([(0.82, 1.42), (1.15, 1.26), (1.46, 1.36), (1.56, 1.95), (0.86, 1.98)], 0.24),
    ):
        points = [
            (x + 0.03 * wave(x * 6, y * 6), y + 0.03 * wave(x * 6, y * 6, 5))
            for a, b in zip(outline, [*outline[1:], outline[0]])
            for x, y in ((a[0] + (b[0] - a[0]) * k / 6, a[1] + (b[1] - a[1]) * k / 6) for k in range(6))
        ]
        tone = luck.choice(("#6f8c98", "#7c98a2"))
        paint = lambda face, tone=tone: tone if face.normal.z > 0.9 else "#a5bfc6" if face.normal.z > 0.3 else "#46606c"  # noqa: E731
        m.loft(
            [[(x, y, up) for x, y in ring] for ring, up in ((points, 0.02), (points, z - 0.012), (inset(points, 0.011), z))],
            paint,
            open_ends=(True, False),
        )


def winch(m):
    """A drum with a red rope on two stands, its crank toward the viewer."""
    red = "#c8322a"
    with m.at(*WINCH, FLAG):
        m.box(0.26, 0.4, 0.035, STEEL_DARK, bevel=0.008)
        for y in (-0.15, 0.15):
            side = [(-0.1, 0.03), (0.1, 0.03), (0.045, 0.24), (-0.045, 0.24)]
            with m.at(0, y - 0.012):
                m.slab(side, 0.024, lambda face: STEEL_LIGHT if face.normal.z > 0.3 else STEEL, back_face=True)
        with m.at(0, 0.17, 0.2, tilt=90):
            m.lathe(
                [
                    (0.03, -0.02),
                    (0.03, 0.0),
                    (0.095, 0.0),
                    (0.095, 0.03),
                    (0.055, 0.035),
                    (0.055, 0.265),
                    (0.095, 0.27),
                    (0.095, 0.3),
                    (0.045, 0.3),
                    (0.04, 0.34),
                    (0, 0.345),
                ],
                STEEL_LIGHT,
                sides=24,
            )
            coil = [
                ((0.062 + 0.004 * math.sin(k * 0.21)) * math.cos(k * 0.7), 0.064 * math.sin(k * 0.7), 0.05 + 0.2 * k / 82)
                for k in range(83)
            ]
            m.tube(coil, 0.014, red, sides=6)
    x, y = WINCH
    with m.piece("crank", x, y - 0.19, FLAG + 0.2), m.at(x, y - 0.19, FLAG + 0.2):
        with m.at(0, 0.02, tilt=90):
            m.cyl(0.026, 0.03, STEEL_DARK, sides=10)
        m.tube([(0, 0, 0), (0, 0, 0.06)], 0.012, STEEL_LIGHT, sides=8)
        m.tube([(0, 0.012, 0.06), (0, -0.08, 0.06)], 0.017, "#8a5c3c", sides=8)
    hx, hy = HOOK
    with m.at(hx, hy, RAILS - 0.05):  # the wheel over which the rope runs
        for s in (-1, 1):
            with m.at(0, s * 0.03 - 0.005):
                m.box(0.05, 0.01, 0.1, STEEL_DARK, bevel=0.003)
        with m.at(0, 0.02, 0.0, tilt=90):
            m.lathe([(0.05, 0), (0.058, 0.004), (0.042, 0.02), (0.058, 0.036), (0.05, 0.04)], STEEL_LIGHT, sides=18)
    m.tube([(x - 0.03, y + 0.06, FLAG + 0.26), ((x + hx) / 2, (y + hy) / 2, 1.02), (hx + 0.03, hy, RAILS - 0.03)], 0.011, red, sides=6)
    with m.piece("hook", hx, hy, FLAG), m.at(hx, hy, FLAG):
        load(m)


def load(m):
    """A bucket of amber on the hook, standing on the origin."""
    m.lathe(
        [(0.075, 0.0), (0.1, 0.15), (0.108, 0.15), (0.108, 0.165), (0.09, 0.165), (0.085, 0.12), (0, 0.12)],
        "#8d6a44",
        sides=18,
        smooth=False,
    )
    for z, r in ((0.03, 0.081), (0.115, 0.0965)):
        with m.at(z=z):
            m.lathe([(r, 0), (r + 0.005, 0.003), (r + 0.007, 0.018), (r + 0.002, 0.02)], IRON, sides=18, open_ends=(True, True))
    for k, (x, y) in enumerate(((-0.035, 0.02), (0.04, 0.01), (0.0, -0.04), (0.005, 0.03))):
        with m.at(x, y, 0.145 + 0.02 * (k == 3), turn=50 * k):
            amber(m, 0.07, k, 1.3)
    m.tube([(0.098 * math.cos(a), 0, 0.15 + 0.17 * math.sin(a)) for a in (math.pi * k / 12 for k in range(13))], 0.007, IRON_DARK, sides=6)
    hook = [(0.0, 0, 0.47), (0.0, 0, 0.42), (0.03, 0, 0.39), (0.035, 0, 0.345), (0.0, 0, 0.312), (-0.035, 0, 0.335), (-0.036, 0, 0.365)]
    m.tube(curve(hook, 18), 0.012, STEEL_LIGHT, sides=8)
    with m.at(z=0.47):
        m.ball(0.032, STEEL, sides=12)
        swivel = [(0.03 * math.cos(a), 0, 0.05 + 0.03 * math.sin(a)) for a in (math.tau * k / 14 for k in range(15))]
        m.tube(swivel, 0.009, STEEL_LIGHT, sides=6)


# --- in front ---


def stool(m):
    """Round, on four legs."""
    m.lathe([(0.125, SEAT - 0.04), (0.14, SEAT - 0.032), (0.143, SEAT - 0.01), (0.132, SEAT), (0, SEAT)], "#d9b25a", sides=28)
    m.lathe([(0.1, SEAT - 0.0005), (0.095, SEAT + 0.001), (0, SEAT + 0.001)], "#e3c06c", sides=24, open_ends=(True, False))
    for a in (math.tau * (k + 0.5) / 4 for k in range(4)):
        m.tube(
            [(0.115 * math.cos(a), 0.115 * math.sin(a), 0), (0.09 * math.cos(a), 0.09 * math.sin(a), SEAT - 0.03)],
            0.015,
            "#8d6a34",
            sides=7,
        )
    m.tube([(0.1 * math.cos(a), 0.1 * math.sin(a), 0.05) for a in (math.tau * k / 20 for k in range(21))], 0.009, "#a37d40", sides=6)


def coffee_pot(m):
    """Of dented tin, with a spout to the right."""
    tin, light, dark = "#a3a6aa", "#cfd2d4", "#6e7276"
    m.lathe(
        [(0.085, 0), (0.092, 0.008), (0.088, 0.03), (0.07, 0.13), (0.062, 0.165), (0.066, 0.172)],
        lambda p: mixed(tin, light, soft(0.6 - 6 * p.x - 3 * p.y - 0.4)),
        sides=26,
        blend=True,
    )
    m.lathe(
        [(0.066, 0.172), (0.058, 0.19), (0.03, 0.205), (0.012, 0.21), (0.012, 0.222), (0.018, 0.23), (0, 0.242)],
        light,
        sides=22,
        open_ends=(True, False),
    )
    m.loft(
        [
            [(0.06, -0.03, 0.105), (0.06, 0.03, 0.105), (0.055, 0.024, 0.155), (0.055, -0.024, 0.155)],
            [(0.115, -0.012, 0.15), (0.115, 0.012, 0.15), (0.108, 0.011, 0.166), (0.108, -0.011, 0.166)],
        ],
        tin,
    )
    m.tube(bent([(-0.06, 0, 0.16), (-0.125, 0, 0.165), (-0.13, 0, 0.06), (-0.08, 0, 0.035)], 0.03), 0.012, dark, sides=7)


def coffee_corner(m):
    w, deep = 0.78, 0.44
    with m.at(*TABLE_AT, FLAG, turn=TABLE_TURN):
        for k in range(3):
            with m.at(0, (k - 1) * deep / 3, TABLE - 0.045):
                beam(m, w - 0.014 * (k % 2), deep / 3 - 0.004, 0.045, ("#c7ad86", "#bfa379", "#cdb591")[k], k + 3, 0.01, 5, k % 2)
        for x, y in itertools.product((-w / 2 + 0.05, w / 2 - 0.05), (-deep / 2 + 0.05, deep / 2 - 0.05)):
            with m.at(x, y):
                beam(m, 0.06, 0.06, TABLE - 0.045, "#8f6f49", round(x * 9), 0.008, 2, sides=("front", "left"))
        for y in (-1, 1):
            with m.at(0, y * (deep / 2 - 0.05), TABLE - 0.1):
                m.box(w - 0.12, 0.03, 0.055, "#7a5c3a", bevel=0.005)
        with m.at(-0.27, 0.06, TABLE, turn=-12):
            coffee_pot(m)
        with m.at(-0.06, -0.09, TABLE):
            cafe.splash(m, 0.058, "#6e3a22", 3, 0.004)
        for k, x in enumerate((0.02, 0.29)):
            with m.piece(f"mug{k}", x, 0.075, TABLE), m.at(x, 0.075, TABLE):
                mug(m, "#6fc0ae", 0.036)
        for x, turn in ((0.0, 6), (0.31, -6)):
            with m.at(x, 0.075 + 0.3 + 0.03, turn=turn):
                stool(m)
                m.spot("drink", 0, 0, SEAT)


def corner_rocks(m):
    """Blue rock in the front corners, with amber, low enough to look over."""
    for x, y, w, deep, h, seed, turn, size in (
        (-2.92, -1.98, 0.6, 0.46, 0.5, 31, 10, 0.17),
        (-2.45, -2.02, 0.5, 0.36, 0.3, 32, -8, 0.13),
        (-2.05, -2.08, 0.4, 0.26, 0.17, 33, 5, 0),
        (-2.95, -1.5, 0.44, 0.44, 0.62, 34, 70, 0.14),
        (2.95, -2.0, 0.55, 0.42, 0.42, 35, -10, 0.17),
        (2.5, -2.06, 0.44, 0.3, 0.24, 36, 6, 0.1),
    ):
        with m.at(x, y, 0.02):
            block(m, w, deep, h, BLUE, seed, turn, 1)
            if size:
                with m.at(0.02, -deep * 0.5, h * 0.62, turn=turn, lean=seed * 31):
                    nugget(m, size, seed)


# --- the cart for what they find ---


def side_tunnel(m):
    """Through the right wall, with the rails of the cart."""
    x, y = MOUTH
    half, high = 0.36, 0.78
    with m.at(x, y, turn=-90):
        for s in (-1, 1):
            with m.at(s * (half + 0.03), -0.2):
                beam(m, 0.12, 0.12, high, TIMBER[s], 3 + s, 0.012, 4, 1, sides=("front", "left", "right"))
        with m.at(0, -0.2, high - 0.01):
            beam(m, 2 * half + 0.34, 0.14, 0.13, TIMBER[2], 6, 0.014, 5, 2)
        shape = [(-half - 0.03, 0), (-half - 0.03, high), (half + 0.03, high), (half + 0.03, 0)]
        depths = [(-0.2, "#3a3a48"), (0.15, "#22222c"), (0.5, "#121218"), (1.1, "#0c0c10")]
        rows = [[(u, v, z) for u, z in shape] for v, _ in depths]
        tinted(m, rows[::-1], [[c] * 4 for _, c in depths][::-1])
        m.sheet([[(u, 1.1, z) for u in (-half - 0.05, half + 0.05)] for z in (0, high + 0.02)], "#0c0c10")
        m.sheet([[(u, v, FLAG - 0.004) for u in (-half - 0.05, half + 0.05)] for v in (-0.2, 1.1)], "#22222a")
        # From outside.
        outer = [(-half - 0.12, -0.02), (-half - 0.12, high + 0.12), (half + 0.12, high + 0.12), (half + 0.12, -0.02)]
        m.sheet([[(u, v, z) for u, z in outer] for v in (0.1, 1.18)], BLUE[2])
        for u, v, z, w, deep, h, seed in (
            (-0.62, 0.7, BELOW, 0.45, 0.9, 1.2, 61),
            (0.62, 0.7, BELOW, 0.45, 0.9, 1.05, 62),
            (0, 0.75, high + 0.08, 1.2, 0.9, 0.42, 63),
            (0, 1.3, BELOW, 1.2, 0.36, 1.15, 64),
        ):
            with m.at(u, v, z):
                block(m, w, deep, h, BLUE, seed, 0, 2)
        m.sheet([[(u, 1.18, z) for u in (half + 0.12, -half - 0.12)] for z in (-0.02, high + 0.12)], BLUE[2])
    for k in range(9):
        with m.at(1.92 + 0.17 * k, y, FLAG, turn=90 + 5 * math.sin(k * 2.3)):
            beam(
                m,
                0.48 + 0.04 * math.sin(k * 1.7),
                0.085,
                0.03,
                mixed(OLD[k * 2 % 5], "#15161d", soft((k - 6) / 3)),
                k,
                0.006,
                sides=("top",),
            )
    for s in (-1, 1):
        with m.at(2.95, y + s * 0.145, FLAG + 0.03):
            m.box(2.2, 0.03, 0.035, lambda face: "#a9b2bb" if face.normal.z > 0.6 else "#6d7a86", bevel=0.004)
    with m.at(1.84, y, FLAG):  # a block that stops it
        beam(m, 0.09, 0.42, 0.12, TIMBER_DARK, 4, 0.01, 3)


def ore_cart(m):
    side_tunnel(m)
    x, y = CART
    with m.piece("oreCart", x, y, FLAG), m.at(x, y, FLAG, turn=90, scale=0.86):
        cart(m)
        with m.at(z=0.235):
            m.box(0.3, 0.42, 0.03, "#3a4552")
    with m.at(1.56, y, FLAG):
        m.spot("stash", turn=90)


# --- what they do ---

SHOVELS = ((-0.92, -0.82, 38), (-0.42, -1.62, -28), (0.4, -1.42, 24))
HAMMERS = ((-0.2, -0.68, -12), (0.78, -0.72, 32))


def ways(m):
    """Along the flagstones behind the earth and down its right side, from where others lead into it."""
    f, s = FLAG, STEP
    m.aisle(
        (-2.05, -0.14, f),
        (-1.78, -0.14, f),
        (-1.55, -0.17, 0.07),
        (-1.24, -0.17, 0),
        (-0.88, -0.02, s),
        (-0.3, 0.17, s),
        (0.0, 0.24, f),
        (0.25, 0.24, f),
        (0.56, 0.24, f),
        (0.83, -0.36, 0.03),
        (1.22, -0.75, f),
        (1.16, -1.22, f),
        (1.3, -1.6, f),
    )
    m.side_way("coffee", (-2.05, -0.14, f), (-1.7, -0.42, 0))
    m.side_way("left", (-1.24, -0.17, 0), (-0.9, -0.4, 0))
    m.side_way("front", (-1.55, -0.17, 0.07), (-1.24, -0.6, 0), (-1.24, -1.2, 0))
    m.side_way("deep", (0.0, 0.24, f), (-0.1, -0.02, 0), (0.0, -0.35, 0), (*WAY_END, 0))
    x, y, turn = UP
    a = math.radians(turn)
    on = lambda out, z: (x + out * math.sin(a), y - out * math.cos(a), z)  # noqa: E731
    m.stairs("light", on(RUN * 5.4, 0.02), on(RUN * 4, FLAG + (HIGH - FLAG) / 5), on(0, HIGH), on(-0.3, HIGH))
    for x, y, turn in SHOVELS:
        m.spot("shovel", x, y, turn=turn)
    for x, y, turn in HAMMERS:
        m.spot("hammer", x, y, turn=turn)
    m.spot("winch", WINCH[0] - 0.22, WINCH[1] - 0.14, FLAG, turn=90)
    m.spot("bask", -1.62, 1.32, HIGH, turn=-18)
    m.spot("browse", 0.32, -0.2, 0, turn=163)
    for x, y, z, turn in ((1.72, -1.78, FLAG, 60), (-1.32, -1.72, 0, -12)):
        with m.at(x, y, z, turn=turn):
            d.chat(m)


def build(m):
    with m.at(W / 2, D / 2):
        m.inside = m.here().x, m.here().y
    ground(m)
    cave(m)
    overhang(m)
    far_water(m)
    plateau(m)
    stair_up(m)
    with m.piece("beams"):
        light(m)
    way_up(m)
    covered(m)
    hanging_drill(m)
    middle(m)
    grotto(m)
    winch(m)
    dug_up(m)
    coffee_corner(m)
    corner_rocks(m)
    ore_cart(m)
    ways(m)
