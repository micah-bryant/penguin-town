"""Two levels: a gallery that curves round to both sides, with shops around a kiosk, and escalators beside a fountain.
Below it are the entrance, a kitchen and tables."""

import itertools
import math
from contextlib import contextmanager
from random import Random

import bmesh
import decor as d
import furniture as f
import plants
from drawn import beam, dot, oval
from furniture import D, H, W
from goods import (
    broad_leaf,
    burger,
    candy,
    desk,
    dummy,
    fish_costume,
    folded,
    glass_case,
    golden_fish,
    hat,
    headstand,
    hoop,
    pink_costume,
    plain_shirt,
    plate,
    rounder,
    salad,
    saucer,
    shine,
    shirt,
    soup,
    space_costume,
    speck,
    till,
)
from lib import loop
from rough import mixed, mug
from study import penguin, picture

SCALE = 1.7
"""Penguins were drawn a little smaller in here."""

UP = 0.82
"""How high the gallery is."""
FOOT, HEAD, SIDE = -0.5, 0.84, 0.82
"""Where the escalators start and end, and how far to either side they are. Their steps move, so the game draws them:
ESCALATORS in src/render/roomParts.ts."""
DOOR = 0.36
"""Half as wide as the entrance. The game draws its two leaves too: MALL_DOORS there."""

TERRAZZO = "#86b6b8"
BLOTCHES = ("#7daeb1", "#8fbfc0", "#76a6aa")
DECK, METAL, METAL_LIGHT, METAL_DARK = "#f8fdf2", "#b9c1cd", "#e9edf3", "#76839a"
RAIL_BLUE, RAIL_EDGE = "#a9ccf0", "#6d93c4"
STONE = "#d6d3c5"
RAIL_SLOPE = "#a6b2c4"
TEAL = "#a4dccf"
WALL = "#c5c2b2"
ORANGE, SUN = "#ea8450", "#fbd35c"
MAGENTA, PLUM, LIME = "#e055bd", "#4e1a40", "#97c930"
BLUE, NAVY = "#1f78da", "#0f5a86"
WOOD, WOOD_RED = "#b06a36", "#d8734a"


# --- lines the room is built along ---


def softened(points):
    """The same line with its corners rounded."""
    line = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        before, after = ([b[i] + (p[i] - b[i]) * 0.16 / math.dist(p, b) for i in (0, 1)] for p in (a, c))
        for t in (0, 0.25, 0.5, 0.75, 1):
            line.append(tuple((1 - t) ** 2 * before[i] + 2 * t * (1 - t) * b[i] + t * t * after[i] for i in (0, 1)))
    return [*line, points[-1]]


BENDS = ((-3.2, -0.85), (-2.72, 0.0), (-1.78, 0.68), (-1.11, HEAD))
"""The edge of the gallery on the left, from the wall to the escalator. The right side is its mirror image."""
RIM = softened(BENDS)
ROUND = [(0.46 * math.sin(math.radians(a)), HEAD - 0.17 * math.cos(math.radians(a))) for a in range(-90, 91, 15)]
"""The rim of the balcony over the fountain, from left to right."""
CAFE = ((2.35, -1.15), (2.75, -1.6), (3.2, -1.7), (3.2, -0.6), (2.72, 0.0), (2.3, -0.35))
"""The green floor under the table in the corner."""
TREES = (-1.45, 1.45)
STAND = (-2.86, 0.62)
"""Where the round stand with the dummy is."""


def mirrored(line):
    return [(-x, y) for x, y in reversed(line)]


@contextmanager
def between(m, a, b):
    """The origin is halfway between two points, X leads from the first to the second, and -Y faces the middle of the room."""
    with m.at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, turn=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))):
        yield math.dist(a, b)


@contextmanager
def cut_in_walls(m):
    """Cuts off, inside the walls at both sides, what would come out behind them."""
    known = len(m.bm.verts)
    yield
    for side in (-1, 1):
        made = list(m.bm.verts)[known:]
        shape = dict.fromkeys(part for v in made for part in (v, *v.link_edges, *v.link_faces))
        far = side * (W / 2 + 0.05) * m._matrix.median_scale
        bmesh.ops.bisect_plane(m.bm, geom=list(shape), plane_co=(far, 0, 0), plane_no=(side, 0, 0), clear_outer=True)


def shops_begin(x, back=0.0):
    """How far back the band in front of the shops is, `back` 0 being its front and 1 its rear edge."""
    return 1.76 - 0.08 * x * x - 0.012 * x**4 + back * (0.19 + 0.02 * x * x)


def within(outline, x, y):
    """Whether a place is on such a shape."""
    back = [y for _, y in outline]
    left, right = across(outline, y)
    return min(back) < y < max(back) and left < x < right


def speckled(m, places, z, luck):
    """Small stones in speckled floor, where they don't touch each other."""
    laid = []
    for x, y in places:
        r = luck.uniform(0.012, 0.036)
        if all(abs(x - a) > r + b or abs(y - c) > r + b for a, c, b in laid):
            laid.append((x, y, r))
            with m.at(x, y, z, turn=luck.uniform(0, 90)):
                speck(m, r, luck.choice(BLOTCHES))


def across(outline, y):
    """From where to where on X a shape without hollows reaches so far back."""
    back = [y for _, y in outline]
    y = max(min(back) + 0.0001, min(max(back) - 0.0001, y))
    xs = [x1 + (y - y1) * (x2 - x1) / (y2 - y1) for (x1, y1), (x2, y2) in zip(outline, [*outline[1:], outline[0]]) if (y1 > y) != (y2 > y)]
    return min(xs), max(xs)


# --- the building ---


def ground(m):
    """Bright tiles inside a band of speckled stone."""
    back = -0.72
    white = [(2.66, -2.2), (2.5, -1.5), (2.0, -0.86), (1.72, back), (-1.5, back), (-1.72, -0.86), (-2.5, -1.72), (-2.72, -2.2)]
    with m.at(z=-0.1):
        m.box(W, D, 0.098, TERRAZZO)
    m.sheet([[(x, y, 0.0) for x in (-W / 2, W / 2)] for y in (-D / 2, 1.0)], TERRAZZO)
    luck = Random(5)
    places = ((luck.uniform(-3.15, 3.15), luck.uniform(-2.15, 0.7)) for _ in range(2400))
    speckled(m, [(x, y) for x, y in places if not (within(white, x, y) or within(CAFE, x, y))], 0.0015, luck)
    # The cafe has a green floor of its own.
    for grow, z, color in ((0.03, 0.002, "#5c7048"), (0, 0.004, "#83986a")):
        m.loft([[(x - grow, y - grow, h) for x, y in CAFE] for h in (0.0005, z)], color)
    # The white floor has a dark edge, and gets a little darker toward the front corners.
    edge = [(x * 1.018, y if y < -2 else y + 0.035) for x, y in white]
    m.loft([[(x, y, z) for x, y in edge] for z in (0.0005, 0.002)], "#5f9298")
    rows = [(y, *across(white, y)) for y in (-2.2 + (2.2 + back) * k / 9 for k in range(10))]
    m.sheet(
        [[(left + (right - left) * i / 20, y, 0.004) for i in range(21)] for y, left, right in rows],
        lambda p: mixed("#ffffff", "#e3eae0", (abs(p.x + 0.35) * 0.55 - p.y - 1.55) * 1.5),
        blend=True,
    )
    # Tiles in three greens and blues lie about on it, in twos and threes.
    size = 0.29
    tiles = ((3, 6, 7, 12, 15, 18), (1, 4, 5, 9, 13, 14, 17), (3, 8, 10, 11, 16), (5, 7, 12, 13), (6, 9, 14))
    for row, places in enumerate(tiles):
        for i, k in enumerate(places):
            with m.at(-2.9 + (k + 0.5) * size, -2.2 + (row + 0.5) * size, 0.0055):
                f.flat(m, size, size, ("#aeeeda", "#9ad4da", "#b4eef5")[(i + row * 2) % 3])


def panel(m, w, h, color):
    """Something flat that stands on the origin and faces -Y."""
    m.sheet([[(x, 0, z) for x in (-w / 2, w / 2)] for z in (0, h)], color)


def lamp(m, r=0.075):
    """A round lamp in a wall that faces -Y."""
    plate(m, r, METAL_DARK, 0.012)
    plate(m, r * 0.8, "#fffbd6", 0.018, material="glow")


def column(m, h, r=0.1):
    """White, with a green band at its foot."""
    m.cyl(r, h, "#f3efe0", sides=20)
    m.lathe([(r * 1.32, 0), (r * 1.32, 0.115), (r * 1.2, 0.13), (0, 0.13)], TEAL, smooth=False)


def gallery(m):
    """The floor upstairs: a pale walk along the railing, a band of speckled stone and the floors of the shops."""
    line = [*RIM, *ROUND, *mirrored(RIM)]
    xs = [x for x, _ in line]
    front = [(x, shops_begin(x)) for x in xs]
    rear = [(x, shops_begin(x, 1)) for x in xs]
    for low, high, color in ((line, front, DECK), (front, rear, TERRAZZO)):
        rows = [[(x, y1 + (y2 - y1) * t, UP) for (x, y1), (_, y2) in zip(low, high)] for t in (0, 0.25, 0.5, 0.75, 1)]
        m.sheet(rows, color)
    # Something below it all, so that no light comes through where the floors meet.
    m.sheet([[(x, y + 0.02, UP - 0.012) for x, y in line], [(x, D / 2, UP - 0.012) for x in xs]], "#a9b8ae")
    m.tube([(x, y - 0.012, UP + 0.001) for x, y in front], 0.008, "#4d8288", sides=5)
    luck = Random(8)
    places = ((luck.uniform(-3.15, 3.15), luck.uniform(0.15, 0.68)) for _ in range(1500))
    speckled(m, [(x, shops_begin(x, back)) for x, back in places], UP + 0.0015, luck)
    for low, high, color in ((-3.2, -1.93, SUN), (-1.93, 1.93, "#8d8a86"), (1.93, 3.2, "#bfe6ea")):
        across_x = [low + (high - low) * k / 12 for k in range(13)]
        m.sheet([[(x, shops_begin(x, 0.7) * (1 - t) + D / 2 * t, UP - 0.001) for x in across_x] for t in (0, 0.25, 0.5, 0.75, 1)], color)
    for i in range(6):  # stripes of light on the floor of the hat shop
        y = 0.75 + i * 0.22
        left = next(x for x in (2.05 + 0.05 * k for k in range(30)) if shops_begin(x, 1) < y)
        m.sheet([[(x, end, UP + 0.002) for x in (left, 3.15)] for end in (y, y + 0.07)], "#e4fbfb")


def railing(m, line, ends=()):
    """Glass on a metal edge, along a line from left to right."""

    def strip(low, high, color, ahead=0.0, **kw):
        m.sheet([[(x, y - ahead, UP + z) for x, y in line] for z in (low, high)], color, **kw)

    strip(-0.17, 0.05, METAL, 0.006)
    strip(0.03, 0.05, METAL_LIGHT, 0.01)
    strip(0.05, 0.1, RAIL_EDGE, 0.008)
    strip(0.1, 0.33, "#8fc0f5", material="glass")
    strip(0.1, 0.33, "#b9d9f7", -0.012, material="glass")
    m.sheet([[(x, y + 0.02, UP + z) for x, y in reversed(line)] for z in (0, 0.1)], RAIL_EDGE)
    m.tube([(x, y + 0.008, UP + 0.335) for x, y in line], 0.022, RAIL_BLUE, sides=8)
    m.tube([(x, y + 0.004, UP + 0.1) for x, y in line], 0.012, "#7fa6d6", sides=6)
    for x, y in ends:
        with m.at(x, y + 0.006, UP):
            m.cyl(0.018, 0.33, RAIL_EDGE, sides=8)


def streaks(m, a, b, places):
    """Light that slants over the metal and the glass of one side of the railing."""
    with between(m, a, b), m.at(y=-0.013, z=UP):
        for x, wide in places:
            shine(m, x, -0.165, 0.028, wide, 0.09, "#e6eaf1")
            with m.at(y=-0.002):
                shine(m, x + 0.12, 0.11, 0.32, wide, 0.11, material="glass")


def escalator(m):
    """Climbs toward +Y from the origin."""
    run = HEAD - FOOT
    m.loft([[(x, y, z) for y, z in ((0, 0.002), (run, 0.002), (run, UP - 0.1), (0.18, 0.002))] for x in (-0.25, 0.25)], "#2f3238")
    m.loft(
        [[(x, y, z) for y, z in ((0.1, 0.001), (run + 0.12, 0.001), (run + 0.12, UP - 0.08))] for x in (-0.345, 0.345)],
        lambda face: "#6b7a90" if abs(face.normal.x) > 0.5 else "#2f3238",
    )
    with m.at(0, run + 0.01, UP - 0.16):
        m.box(0.5, 0.02, 0.155, "#2f3238")
    for y, z, deep in ((-0.05, 0.004, 0.12), (run + 0.05, UP + 0.004, 0.12)):  # the plates the steps go under
        with m.at(0, y, z):
            f.flat(m, 0.5, deep, "#8e8f92")
            for k in range(9):
                with m.at(-0.2 + k * 0.05, 0, 0.002):
                    f.flat(m, 0.012, deep - 0.02, "#6c6d70")
    for s in (-1, 1):
        with m.at(s * 0.31, 0):
            side = [
                (-0.09, 0),
                (0.08, 0),
                (run + 0.02, UP - 0.09),
                (run + 0.13, UP - 0.09),
                (run + 0.13, UP + 0.2),
                (run, UP + 0.24),
                (0.05, 0.25),
                (-0.05, 0.235),
                (-0.1, 0.14),
            ]
            m.loft(
                [[(x, y, z) for y, z in side] for x in (-0.048, 0.048)], lambda face: "#8e9db8" if abs(face.normal.x) > 0.5 else "#aebbd0"
            )
            path = [
                (-0.108, 0.02),
                (-0.118, 0.13),
                (-0.06, 0.245),
                (0.05, 0.268),
                (run * 0.5, (UP + 0.268 + 0.0) / 2 + 0.135),
                (run, UP + 0.258),
                (run + 0.12, UP + 0.225),
                (run + 0.145, UP + 0.02),
            ]
            rows = []
            for before, (y, z), after in zip([path[0], *path], path, [*path[1:], path[-1]]):
                along = math.dist(before, after)
                out = ((before[1] - after[1]) / along, (after[0] - before[0]) / along)
                rows.append(
                    [
                        (x, y + out[0] * h, z + out[1] * h)
                        for x, h in ((-0.0575, -0.03), (-0.0575, 0.008), (-0.044, 0.02), (0.044, 0.02), (0.0575, 0.008), (0.0575, -0.03))
                    ]
                )
            # White only where it bends, at both ends.
            m.sheet(rows, lambda face: RAIL_SLOPE if 0.06 < face.calc_center_median().y < run - 0.01 else "#f5f7fa")
            for x in (-0.049, 0.049):  # a dark line along the foot, beside the steps
                m.tube([(x, 0.06, 0.04), (x, run, UP - 0.03)], 0.008, "#4a5364", sides=5)


BASIN = 0.25
"""How far back the middle of the fountain's round front is."""


def trough(r):
    """Round in front, with straight sides that go back to the tiles, from left to right."""
    back = 0.79
    return [(-r, back), *[(r * math.sin(a), BASIN - r * math.cos(a)) for a in (math.radians(t) for t in range(-90, 91, 9))], (r, back)]


def fountain(m):
    """A bell of bright water in a basin of stone, before a niche of glass tiles."""

    def niche(a, out=0.0):
        return (0.41 + out) * math.sin(a), 0.76 + (0.17 + out) * math.cos(a)

    turns = [math.radians(-90 + 15 * k) for k in range(13)]
    m.sheet([[(*niche(a, 0.004), z) for a in turns] for z in (0, 0.72)], "#1b7f93")
    for k, (a, b) in enumerate(itertools.pairwise(turns)):
        for row in range(5):
            tone = 0.85 - 0.15 * row + 0.16 * math.sin(k * 2.3 + row * 1.7)
            ends = [niche(t) for t in (a + 0.007, b - 0.007)]
            m.sheet([[(x, y, z) for x, y in ends] for z in (row * 0.145, row * 0.145 + 0.14)], mixed("#2aa3bd", "#bdf6fa", tone))
    for s in (-1, 1):
        for row in range(5):
            with m.at(s * 0.437, 0.76, row * 0.145):
                m.box(0.05, 0.05, 0.138, ("#8fb5b4", "#7fa6a7")[row % 2])

    # Two steps of speckled stone around the water.
    stone, top = "#c4b6ac", "#eeebe8"
    for steps, color in (
        (((0.44, 0), (0.44, 0.1), (0.43, 0.115)), stone),
        (((0.43, 0.115), (0.385, 0.116)), top),
        (((0.385, 0.116), (0.385, 0.185), (0.375, 0.2)), stone),
        (((0.375, 0.2), (0.33, 0.2), (0.322, 0.19), (0.322, 0.13)), top),
    ):
        m.sheet([[(x, y, z) for x, y in trough(r)] for r, z in steps], color, smooth=True)
    luck = Random(3)
    for _ in range(60):
        a, is_low = luck.uniform(-80, 80), luck.random() < 0.6
        r, z = (0.4405, luck.uniform(0.02, 0.09)) if is_low else (0.3855, luck.uniform(0.13, 0.17))
        with m.at(0, BASIN, turn=a), m.at(0, -r, z):
            plate(m, luck.uniform(0.004, 0.011), luck.choice(("#a3958c", "#b0a298", "#ddd5cf")), 0.002, sides=6)
    edge = trough(0.325)
    behind = [(x, 0.75 + 0.17 * math.sqrt(1 - (x / 0.41) ** 2)) for x, _ in edge]
    m.sheet(
        [[(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, 0.155) for (x1, y1), (x2, y2) in zip(edge, behind)] for t in (0, 0.15, 0.4, 1)],
        lambda p: mixed("#22a4d6", "#4fdcf8", math.dist((p.x, p.y), (0, 0.32)) * 2.6 - 0.35),
        blend=True,
        material="glow",
    )
    for x, y, color in (
        (-0.2, 0.12, "#a9b84a"),
        (-0.14, 0.03, "#c4b23e"),
        (0.22, 0.14, "#c9c04a"),
        (0.08, -0.02, "#7fb86a"),
        (-0.26, 0.2, "#9ab84e"),
    ):
        with m.at(x, y, 0.157):
            m.cyl(0.028, 0.005, mixed(color, "#2f8f8f", 0.25), sides=12, material="glow")
            m.cyl(0.018, 0.0065, mixed(color, "#fff6a0", 0.4), sides=10, material="glow")

    with m.at(0, 0.34):
        dark, rim = "#2c7ea6", "#58a9cc"
        hoop(m, [(0.1, 0.15), (0.1, 0.18), (0.07, 0.19), (0.07, 0.23), (0.17, 0.26), (0.2, 0.29), (0.2, 0.325)], dark, sides=24)
        hoop(m, [(0.2, 0.325), (0.155, 0.325), (0.145, 0.305), (0, 0.3)], rim, sides=24)
        m.lathe([(0.045, 0.3), (0.035, 0.5), (0, 0.51)], "#8fe4fa", sides=12, material="glow")
        bell = [(0.277, 0.155), (0.277, 0.3), (0.272, 0.38), (0.26, 0.45), (0.238, 0.5), (0.205, 0.53), (0.12, 0.547), (0, 0.55)]

        def on_bell(t, a, out=0.0):
            """A point of the water, 0 being the top and 1 where it lands."""
            rest = (1 - t) * (len(bell) - 1)
            k = min(int(rest), len(bell) - 2)
            r, z = (bell[k][i] + (bell[k + 1][i] - bell[k][i]) * (rest - k) for i in (0, 1))
            r += out if r > 0 else 0
            return r * math.sin(a), -r * math.cos(a), z + out

        hoop(m, bell, "#6fdcff", sides=36, material="glass")
        # Tongues of thicker water, each of its own length, come to a point.
        for a, half, end in (
            (-92, 0.13, 0.8),
            (-70, 0.17, 0.6),
            (-48, 0.12, 0.96),
            (-27, 0.15, 0.68),
            (-6, 0.13, 0.9),
            (13, 0.17, 0.62),
            (34, 0.12, 0.98),
            (54, 0.16, 0.7),
            (76, 0.13, 0.92),
            (100, 0.15, 0.66),
            (180, 0.15, 0.8),
        ):
            rows = []
            for k in range(11):
                t = 1 - k / 10
                wide = half * (0.3 + 0.7 * (1 - t) ** 2.5) * math.sqrt(1 - t**5)
                sway = math.radians(a) + 0.05 * math.sin(t * 3 + a)
                rows.append([on_bell(0.2 + (end - 0.2) * t, sway + side * wide, 0.004) for side in (-1, -0.4, 0.4, 1)])
            m.sheet(rows, "#8ceefa", smooth=True, material="glow")
        # Its flat top hangs over in round lobes.
        around = [math.tau * k / 88 for k in range(89)]
        lobes = [0.36 + (0.1 + 0.05 * math.sin(3 * a + 1)) * math.sqrt(abs(math.sin(5.5 * a))) for a in around]
        rows = [[on_bell(low * share, a, 0.008) for a, low in zip(around, lobes)] for share in (1, 0.8, 0.6, 0.35, 0)]
        m.sheet(rows, lambda p: mixed("#5fd4f7", "#a6f3ff", math.hypot(p.x, p.y) * 4.2), smooth=True, blend=True, material="glow")
        hoop(m, [(0.3, 0.158), (0.285, 0.17), (0.268, 0.16)], "#c8f7ff", sides=36, material="glow")


def entrance(m):
    """Under the left of the gallery: snow outside, and a frame for the doors, which slide away beside it."""
    with between(m, BENDS[1], BENDS[2]) as wide:
        for s in (-1, 1):
            a, b = DOOR + 0.02, wide / 2 + 0.12
            with m.at(s * (a + b) / 2, 0.19):
                m.box(b - a, 0.09, UP - 0.02, WALL)
            with m.at(s * (DOOR + 0.045), 0.16):
                m.box(0.05, 0.13, UP - 0.1, "#84b6ac")
            with m.at(s * (DOOR + 0.009), 0.2):
                m.box(0.022, 0.12, UP - 0.12, "#c4c4d4")
            m.sheet(
                [[(s * 0.55, y, z) for y in ((0.2, 0.95) if s < 0 else (0.95, 0.2))] for z in (0, UP - 0.03)], "#b5def5", material="glow"
            )
        with m.at(0, 0.2, UP - 0.14):
            m.box(2 * DOOR + 0.1, 0.14, 0.12, "#c4c4d4")
        with m.at(0, 0.95):
            m.box(1.2, 0.03, UP - 0.02, "#9ddcff", material="glow")
            for x, r in ((-0.3, 0.18), (0.32, 0.22)):
                with m.at(x, -0.05):
                    m.ball(r, "#ffffff", scale=(1.2, 0.1, 0.9), sides=16, material="glow")
        with m.at(0, 0.6, 0.002):
            m.sheet([[(x, y, 0) for x in (-0.55, 0.55)] for y in (-0.375, 0.375)], "#dcebf5", material="glow")
        with m.at(0, 0.18, 0.003):
            f.flat(m, 2 * DOOR + 0.1, 0.14, "#b9bccb")
        # The dark mat, with a rim, and light on the floor beside it.
        with m.at(0, -0.6, 0.003):
            for x in (-0.56, 0.62):
                with m.at(x, 0.42):
                    oval(m, 0, 0, 0.2, 0.2 * 0.72, "#d6e2ae", TERRAZZO)
            with m.at(z=0.003):
                f.flat(m, 0.98, 0.82, "#2b3231")
            with m.at(z=0.006):
                f.flat(m, 0.91, 0.75, "#4c6f6c")
            with m.at(0, 0.27, 0.008):
                f.flat(m, 0.91, 0.2, "#415f5e")
            for x in (-0.24, 0.24):
                with m.at(x, 0.2, 0.01):
                    oval(m, 0, 0, 0.17, 0.17 * 0.72, "#a3bb8c", "#486967")


def snack_shop(m):
    """A nook to the left of the doors, with bags and jars on wooden shelves."""
    with between(m, BENDS[0], BENDS[1]) as wide:
        with m.at(0, 0.3):
            m.box(wide + 0.3, 0.04, UP - 0.05, "#92bba0")
        m.sheet([[(x, y, 0.003) for x in (-0.6, 0.6)] for y in (-0.02, 0.3)], "#e8cd92")
        with m.at(0, -0.02):
            m.box(1.1, 0.025, 0.018, "#a87a3c")
        with m.at(0.02, 0.16):
            m.box(0.74, 0.2, 0.2, "#8f7c42", bevel=0.01)
            with m.at(z=0.2):
                m.box(0.78, 0.23, 0.02, "#b59c58", bevel=0.006)
            with m.at(-0.2, -0.02, 0.22, turn=8):  # bags of fish biscuits
                for k in range(3):
                    with m.at(k * 0.115, 0.012 * k, 0, turn=k * 9):
                        m.box(0.095, 0.06, 0.13, ("#d8432f", "#e86a3a", "#c93a5a")[k], bevel=0.008, top=(1.08, 0.35))
                        with m.at(0, -0.026, 0.045, tilt=-6):
                            m.ball(0.024, "#ffe08a", scale=(1.2, 0.3, 0.8), sides=6)
            for x, color in ((0.2, "#8e2f6e"), (0.3, "#5aa845")):
                with m.at(x, 0, 0.22):
                    m.lathe([(0.035, 0), (0.042, 0.03), (0.04, 0.09), (0.028, 0.1), (0.03, 0.12), (0, 0.12)], color, sides=12)
        with m.at(-0.1, 0.22, 0.42):
            m.box(0.6, 0.14, 0.022, "#8a5a34")
        with m.at(wide / 2 - 0.04, 0.16):
            m.box(0.14, 0.2, UP - 0.05, WALL)


@contextmanager
def shop_front(m, side, green):
    """The wall at one side in front of the gallery, whose edge goes on along it: a green nook between panels of stone,
    with a column at the front end. Gives back what is in the nook a place on the wall, facing the room."""
    with m.at(side * W / 2, -1.525, turn=-90 * side):
        for x in (-0.53, 0.53):
            for z, high in ((0.12, 0.26), (0.39, 0.26)):
                with m.at(x, -0.02, z):
                    m.box(0.25, 0.04, high, ("#ccc9ba", STONE)[z > 0.3], bevel=0.008)
        with m.at(0, -0.006):
            panel(m, 0.82, UP - 0.1, green)
        for low, high, deep, color in ((-0.17, 0.05, 0.06, METAL), (0.03, 0.055, 0.068, METAL_LIGHT), (0.055, 0.1, 0.064, RAIL_EDGE)):
            with m.at(0, -deep / 2, UP + low):
                m.box(1.35, deep, high - low, color)
        for k, z in enumerate((UP + 0.12, UP + 0.49)):  # stone over it
            for i in range(3):
                with m.at(-0.45 + 0.45 * i, -0.012, z):
                    m.box(0.435, 0.024, 0.355, (STONE, "#ccc9ba")[(i + k) % 2], bevel=0.008)
        with m.at(side * 0.56, -0.085):
            column(m, UP - 0.16, 0.085)
        yield


def goods_on_shelves(m):
    """Two wooden shelves on a wall, with jars, bags and boxes."""
    for z in (0.2, 0.42):
        with m.at(0, -0.075, z):
            m.box(0.72, 0.15, 0.022, "#8a5a34", bevel=0.005)
        for x in (-0.28, 0.28):
            with m.at(x, -0.02, z - 0.06):
                m.box(0.02, 0.05, 0.06, "#6b4426", top=(1, 2.4))
    colors = ("#8e2f6e", "#e6b23c", "#5aa845", "#d8432f", "#3f8fc8", "#e86a3a")
    for k in range(10):
        x, z, color = -0.29 + 0.145 * (k % 5), (0.222, 0.442)[k // 5], colors[(k * 5) % 6]
        with m.at(x, -0.075, z, turn=k * 11 % 24 - 12):
            if k % 3 == 0:
                hoop(m, [(0.036, 0), (0.044, 0.03), (0.042, 0.09), (0.03, 0.1)], color, sides=12)
                m.lathe([(0.034, 0.1), (0.034, 0.12), (0, 0.124)], "#e8dcc0", sides=12)
            elif k % 3 == 1:
                m.box(0.09, 0.055, 0.12, color, bevel=0.008, top=(1.08, 0.35))
                with m.at(0, -0.026, 0.045):
                    m.ball(0.022, "#ffe08a", scale=(1.2, 0.3, 0.8), sides=8)
            else:
                for j in range(2):
                    with m.at(0.006 * j, 0, 0.052 * j, turn=8 * j):
                        m.box(0.105, 0.08, 0.05, mixed(color, "#ffffff", 0.15 * j), bevel=0.006)


def cafe_wall(m):
    """A board with the menu, and a shelf of mugs below it."""
    with m.at(0, -0.02, 0.44):
        f.frame(m, 0.62, 0.34, f.WOOD, "#2f4a3f")
        with m.at(0, -0.047):
            with m.at(z=0.095):
                m.text("LUNCH", 0.05, "#f4efe0", depth=0.004)
            for k, color in enumerate(("#d9a558", "#c5512c", "#6dbb45")):
                with m.at(z=0.02 - 0.06 * k):
                    with m.at(-0.21):
                        dot(m, 0.02, color, corners=12)
                    for x, long in ((-0.03 - 0.02 * (k % 2), 0.24 - 0.04 * (k % 2)), (0.19, 0.06)):
                        with m.at(x, 0, -0.007):
                            m.box(long, 0.004, 0.014, "#f4efe0")
    with m.at(0, -0.075, 0.17):
        m.box(0.72, 0.15, 0.022, "#8a5a34", bevel=0.005)
        for k in range(6):
            with m.at(-0.29 + 0.115 * k, 0.005 * (k % 2), 0.022, turn=-70 + 9 * k):
                mug(m, ("#d3d3d0", "#e0785a", "#7fb9b4")[k % 3], 0.03)


CROWN = ((0.42, 0.33, 0.2), (0.53, 0.31, 0.21), (0.65, 0.25, 0.2), (0.77, 0.17, 0.2))
"""The clumps of a tree's crown, from the lowest: how high the middle of each is, how wide it is and how high."""


def tree(m, seed):
    """A forked trunk in a stone pot, under a tall ragged crown."""
    plants.pot(m, 0.1, "#a3a19c")
    plants.bough(m, [(0, 0, 0.12, 0.028), (0.014, -0.01, 0.2, 0.024), (-0.004, -0.01, 0.28, 0.022)], seed=seed)
    for x in (0.06, -0.07):
        plants.bough(m, [(-0.004, -0.01, 0.26, 0.018), (x * 0.7, -0.025, 0.33, 0.015), (x, -0.02, 0.43, 0.01)], seed=seed)
    places = [((0.03 * math.sin(k * 2.3 + seed), 0.015 * math.cos(k * 2), z), (w, w, h)) for k, (z, w, h) in enumerate(CROWN)]
    plants.clumps(m, places, ("#1f5a28", "#5cc452"), seed, 0.05)


def kitchen(m):
    """Under the right of the gallery: a counter with a till and a glass case, a stove and cupboards behind, and mugs."""
    with between(m, mirrored(BENDS)[1], mirrored(BENDS)[2]) as wide:
        with m.at(0, 0.55):
            m.box(wide + 0.3, 0.04, UP - 0.05, "#a9bf49")
        m.sheet([[(x, y, 0.003) for x in (-0.6, 0.66)] for y in (-0.03, 0.55)], "#d6dcd6")
        with m.at(-0.38, 0.38):  # the stove
            m.box(0.32, 0.3, 0.35, "#b9bcc0", bevel=0.01)
            with m.at(z=0.35):
                m.box(0.3, 0.27, 0.012, "#33363b")
                for x, y in ((-0.07, -0.06), (0.07, 0.06), (-0.07, 0.06), (0.07, -0.06)):
                    with m.at(x, y, 0.013):
                        m.cyl(0.04, 0.004, "#6a6e75", sides=14)
            with m.at(0, -0.155, 0.05):
                m.box(0.25, 0.012, 0.19, "#43474e")
                with m.at(0, -0.018, 0.17):
                    m.box(0.22, 0.02, 0.014, "#e6e8ea")
            for k in range(4):
                with m.at(-0.105 + 0.07 * k, -0.152, 0.295):
                    plate(m, 0.02, "#4b4f55", 0.018)
        with m.at(0.18, 0.4):  # cupboards
            m.box(0.72, 0.27, 0.33, "#7f9a3e", bevel=0.008)
            with m.at(z=0.33):
                m.box(0.75, 0.3, 0.022, "#c9ccca", bevel=0.006)
            for k in range(4):
                with m.at(-0.27 + 0.18 * k, -0.138, 0.06):
                    m.box(0.14, 0.012, 0.22, "#e0cb52")
            with m.at(-0.15, 0, 0.352, turn=12):
                m.box(0.2, 0.14, 0.022, "#c9a45a", bevel=0.006)
        # The counter in front.
        with m.at(-0.2, -0.13):
            m.box(0.72, 0.2, 0.04, "#a7abaf")
            with m.at(z=0.04):
                m.box(0.7, 0.22, 0.2, "#a9612c", bevel=0.01)
            for k in range(3):
                with m.at(-0.225 + 0.225 * k, -0.113, 0.075):
                    m.box(0.19, 0.012, 0.13, "#c07838")
            with m.at(z=0.235):
                beam(m, 0.75, 0.27, 0.03, "#df9450", seed=2, lines=5, knots=1)
            with m.at(0.2, 0, 0.265, turn=180):
                till(m, "#5f6670")
            for i in range(5):  # plates
                with m.at(-0.24, 0, 0.265 + 0.009 * i):
                    hoop(m, [(0.05, 0), (0.075, 0.008), (0.05, 0.006), (0, 0.006)], "#f4f5f2", sides=16)
            with m.at(-0.08, 0.03, 0.265):
                mug(m, r=0.03)
        with m.at(0.4, -0.16):
            food_case(m)
    with between(m, mirrored(BENDS)[2], mirrored(BENDS)[3]):
        # A green floor, and a sideboard with mugs and a coffee machine below a board with the menu.
        with m.at(0, 0.32):
            m.box(1.3, 0.04, UP - 0.05, "#93a868")
        m.sheet([[(x, y, 0.003) for x in (-0.66, 0.6)] for y in (-0.03, 0.32)], "#7d9560")
        with m.at(-0.02, 0.17):
            m.box(0.74, 0.22, 0.26, "#7e4a26", bevel=0.01)
            for s in (-1, 1):
                with m.at(s * 0.18, -0.112, 0.04):
                    m.box(0.31, 0.012, 0.17, "#99602f")
                    with m.at(-s * 0.11, -0.012, 0.09):
                        m.ball(0.012, f.GOLD, sides=8)
            with m.at(z=0.26):
                beam(m, 0.79, 0.26, 0.024, "#a5672f", seed=6, bevel=0.008, lines=5, knots=2)
            for x, y, turn in ((-0.3, -0.04, 20), (-0.21, 0.03, 160), (-0.13, -0.05, -20), (0.0, 0.03, 100), (0.08, -0.04, 200)):
                with m.at(x, y, 0.284, turn=turn):
                    mug(m, r=0.03)


def food_case(m):
    """A glass case with a round front, full of rolls, burgers and bottles."""
    w, deep = 0.36, 0.34
    m.box(w, deep, 0.15, "#7c4a22", bevel=0.008)
    with m.at(0, -deep / 2 - 0.004, 0.025):
        m.box(w - 0.05, 0.01, 0.1, "#a9682f")
    with m.at(z=0.15):
        m.box(w + 0.01, deep + 0.01, 0.015, "#454b54")
    front = [(-0.16, 0.0), (-0.155, 0.12), (-0.11, 0.22), (-0.03, 0.285), (0.06, 0.3), (0.16, 0.3)]
    for x, wide in ((-0.13, 0.05), (-0.05, 0.02), (0.08, 0.035)):  # its glass is only seen where it gleams
        m.sheet(
            [[(x + k * 0.012, y, 0.165 + z), (x + wide + k * 0.012, y, 0.165 + z)] for k, (y, z) in enumerate(front)],
            "#f4fcff",
            material="glass",
        )
    for s in (-1, 1):
        m.tube([(s * w / 2, y, 0.165 + z) for y, z in front], 0.011, "#4b525c", sides=6)
        with m.at(s * w / 2, 0.16, 0.165):
            m.cyl(0.011, 0.3, "#4b525c", sides=6)
    with m.at(0, 0.03, 0.29):
        m.box(w - 0.03, 0.24, 0.01, "#e8eef0")
    with m.at(0, 0.16, 0.462):
        m.box(w + 0.02, 0.025, 0.018, "#4b525c")
    m.lamp(0, 0, 0.42, "#fff0d0", 0.7, 0.5)
    for i in range(6):  # sweet rolls below, burgers above, bottles behind
        x, y = -0.115 + 0.115 * (i % 3), -0.075 + 0.11 * (i // 3)
        with m.at(x, y, 0.185):
            m.ball(0.046, "#e89c52", scale=(1, 1, 0.55), sides=12)
            with m.at(z=0.018):
                m.ball(0.028, "#ffdba6", scale=(1, 1, 0.55), sides=10)
        if i < 3:
            with m.at(x, -0.03, 0.3):
                burger(m, 0.9)
        else:
            with m.at(x, 0.1, 0.3):
                m.lathe(
                    [(0.024, 0), (0.025, 0.075), (0.012, 0.1), (0.013, 0.125), (0, 0.125)],
                    ("#8fd6ef", "#f5f3ea", "#8fd6ef")[i - 3],
                    sides=10,
                )


TABLES = (
    ((0.56, -1.6), (90, -90), 165, ((-0.06, 0.19, saucer), (0.05, 0.2, mug), (0.0, -0.19, soup))),
    ((1.86, -1.62), (90, -90), 200, ((-0.06, 0.19, burger), (0.05, -0.18, salad), (0.08, 0.2, mug), (-0.07, -0.19, mug))),
    ((2.7, -1.0), (62,), -10, ((0.13, -0.1, burger), (-0.02, -0.15, mug), (0.17, 0.02, mug))),
)
"""Where they are, which way from the back the seats are turned, that of an empty chair, and what is on them."""


def round_table(m):
    """A pale top with a thick rim on a crossed wooden foot."""
    for turn in (45, 135):
        with m.at(turn=turn):
            for s in (-1, 1):
                m.tube([(s * 0.02, 0, 0.13), (s * 0.12, 0, 0.05), (s * 0.19, 0, 0.018)], 0.02, WOOD, sides=6)
    m.cyl(0.035, f.TABLE - 0.03, WOOD, sides=10)
    with m.at(z=f.TABLE - 0.045):
        hoop(m, [(0.2, 0), (0.265, 0.005), (0.285, 0.02), (0.283, 0.038), (0.265, 0.045)], "#8fa4c0", sides=32)
        m.lathe([(0.265, 0.045), (0.25, 0.046), (0.12, 0.0465), (0, 0.0465)], "#dfe8f3", sides=32)


def chair(m, kind: str | None = "lunch"):
    """Of bent wood. Faces -Y."""
    wood, dark = WOOD_RED, "#a8492c"
    for x in (-0.085, 0.085):
        m.tube([(x, -0.09, f.SEAT - 0.03), (x * 1.1, -0.105, 0)], 0.015, dark, sides=6)
        m.tube([(x * 1.08, 0.15, 0), (x, 0.105, f.SEAT - 0.02), (x, 0.11, 0.26), (x * 1.05, 0.16, 0.42)], 0.017, dark, sides=6)
    with m.at(z=f.SEAT - 0.035):
        m.box(0.215, 0.23, 0.035, wood, bevel=0.013, top=(1.02, 1))
    rows = [
        [(-0.1, 0.14, z), (-0.05, 0.158 + b, z + 0.012), (0.0, 0.165 + b, z + 0.017), (0.05, 0.158 + b, z + 0.012), (0.1, 0.14, z)]
        for b, z in ((0.0, 0.36), (0.02, 0.425))
    ]
    m.sheet(rows, wood, smooth=True)
    m.sheet([[(x, y + 0.02, z) for x, y, z in row[::-1]] for row in rows], wood, smooth=True)
    m.tube([(x, y + 0.01, z) for x, y, z in rows[1]], 0.013, wood, sides=6)
    m.tube([(x, y + 0.01, z) for x, y, z in rows[0]], 0.012, dark, sides=6)
    for x in (-0.04, 0.0, 0.04):
        m.tube([(x, 0.1, f.SEAT), (x, 0.118, 0.26), (x, 0.158, 0.37)], 0.011, dark, sides=6)
    if kind:
        m.spot(kind, y=-0.05, z=f.SEAT)


# --- upstairs ---

BAY = ((-1.95, D / 2), (-1.95, 1.5), (-0.84, 1.95), (0.84, 1.95), (1.95, 1.5), (1.95, D / 2))
"""The line of the metal beam over the middle shops, and of the glass roof on it."""
TOP = H - 0.13


def roof(m):
    """A beam with round lamps that follows the shops, with the edge of a glass roof on it."""
    for a, b in itertools.pairwise(BAY):
        with between(m, a, b) as wide:
            with m.at(0, 0.04, TOP):
                m.box(wide + 0.03, 0.08, 0.13, METAL)
                with m.at(0, -0.006, 0.112):
                    m.box(wide + 0.04, 0.09, 0.022, "#cfe2fb")
            if a[0] == b[0]:
                continue
            with m.at(0, -0.002, TOP + 0.066):
                count = 3 if wide > 1.5 else 2
                for k in range(count):
                    with m.at(wide * ((k + 0.5) / count - 0.5)):
                        lamp(m, 0.048)
                        m.lamp(y=-0.12, color="#fff2d6", strength=0.4, reach=1)
                for x in (-0.46, -0.13, 0.33):
                    with m.at(x * wide, -0.003):
                        shine(m, 0, -0.06, 0.04, 0.07, 0.05, "#dfe4ec")
            with m.at(0, 0.03, H, tilt=20):
                high, cells = 0.42, round(wide / 0.37)
                m.slab([(-wide / 2, 0), (wide / 2, 0), (wide / 2 - 0.02, high), (-wide / 2 + 0.02, high)], 0.02, "#5b93c9", back_face=True)
                step = wide / cells
                for k in range(cells):
                    x = -wide / 2 + k * step
                    panes = (
                        [(x, 0), (x + step, 0), (x + step / 2, high)],
                        [(x + step, 0), (x + step, high), (x + step / 2, high)],
                        [(x, 0), (x + step / 2, high), (x, high)],
                    )
                    for n, pane in enumerate(panes):
                        cx, cz = (sum(p[i] for p in pane) / 3 for i in (0, 1))
                        with m.at(0, -0.004):
                            m.slab(
                                [(cx + (px - cx) * 0.95, cz + (pz - cz) * 0.95) for px, pz in pane],
                                0.004,
                                ("#a6ecff", "#94beff", "#c4faff", "#8fdcff")[(n * 3 + k * 2) % 4],
                                material="glow",
                            )
                with m.at(0, -0.012, high):
                    m.box(wide, 0.035, 0.03, METAL_LIGHT)
                for x in (-wide / 2, wide / 2, *((0,) if wide > 1.5 else ())):
                    m.tube([(x, -0.012, 0), (x, -0.012, high)], 0.024, "#d5dbe6", sides=8)
    for s, color, light, shade in ((-1, ORANGE, "#fff6b0", "#c4653a"), (1, BLUE, "#8ff6ff", "#1a66bd")):
        # The edge of the ceiling over the shop at each side leans in over the wall, with lamps in it.
        xs = sorted((s * W / 2, s * 1.97))
        m.sheet([[(x, y, z) for x in xs] for y, z in ((D / 2, H), (D / 2 - 0.2, H + 0.3))], color)
        m.tube([(x, D / 2 - 0.2, H + 0.3) for x in xs], 0.022, shade, sides=6)
        spread = math.degrees(math.atan2(0.2, 0.3))
        for x in (2.3, 2.62, 2.94):
            with m.at(s * x, D / 2 - 0.1, H + 0.15, tilt=spread):
                plate(m, 0.105, mixed(color, "#000000", 0.35), 0.006)
                plate(m, 0.09, light, 0.012, material="glow")
                m.lamp(y=-0.15, color=light, strength=0.4, reach=1.2)


def shop_walls(m, side, color):
    """The two walls of the shop at one end of the gallery."""
    with m.at(side * (W / 2 - 0.004), (D / 2 - 0.85) / 2, UP, turn=-90 * side):
        panel(m, D / 2 + 0.85, H - UP, color)
    with m.at(side * (W / 2 + 1.95) / 2, D / 2 - 0.004, UP):
        panel(m, W / 2 - 1.95, H - UP, color)


def clothes_shop(m):
    """To the left: orange walls, shelves in magenta and green, a round stand, a rail of coats and a red counter."""
    shop_walls(m, -1, ORANGE)

    def glow_behind(r):
        for k, y, color in ((1, -0.01, "#c98a68"), (0.8, -0.013, "#e5a88c")):
            with m.at(y=y):
                m.slab(
                    [(k * r * math.cos(a), k * r * math.sin(a)) for a in (math.pi * i / 14 for i in range(15))],
                    0.002,
                    color,
                    material="glow",
                )

    def rack(w, seed):
        """Two rows: folded clothes above, a rail below, and shirts on the wall over it."""
        h, deep, luck = 0.5, 0.22, Random(seed)
        with m.at(0, -0.01):
            m.box(w, 0.02, h, PLUM)
        columns = round(w / 0.4)
        for k in range(columns + 1):
            with m.at(-w / 2 + 0.0175 + (w - 0.035) * k / columns, -deep / 2):
                m.box(0.035, deep, h, "#c23aa2")
        for z, thick in ((0.0, 0.03), (0.26, 0.022)):
            with m.at(0, -deep / 2, z):
                m.box(w, deep, thick, "#c23aa2")
        with m.at(0, -deep / 2 - 0.006, h):
            m.box(w + 0.02, deep + 0.03, 0.04, MAGENTA, bevel=0.01)
        colors = ("#e2702c", "#e6d84a", "#a9bccb", "#5b8fd0", "#ef8fa6", "#7fc65a")
        for k in range(columns):
            x, wide = -w / 2 + w * (k + 0.5) / columns, w / columns
            for s in (-1, 1):
                with m.at(x + s * wide * 0.21, -deep / 2 - 0.01, 0.282):
                    folded(m, colors[(k * 2 + seed + (s > 0)) % 6], luck.choice((4, 5, 6)), wide * 0.38)
            m.tube([(x - wide / 2 + 0.03, -0.12, 0.235), (x + wide / 2 - 0.03, -0.12, 0.235)], 0.008, "#b9bec4", sides=6)
            for i in range(5):
                with m.at(x + (i - 2) * wide * 0.15, -0.115, 0.215, turn=62):
                    plain_shirt(m, mixed(colors[(k * 3 + 4 + seed) % 6], "#000000", 0.1 * (i % 2)), h=0.17)
        count = round(w / 0.29)
        for i in range(count):
            color, trim, style = (
                ("#3f4a5c", "#ffffff", "buttons"),
                ("#efb63a", "#c23aa2", "leaves"),
                ("#49b7a0", "#fff4d8", "buttons"),
                ("#d94b5a", "#ffffff", "leaves"),
            )[(i + seed) % 4]
            with m.at(-w / 2 + (i + 0.5) * w / count, 0, h + 0.04):
                glow_behind(0.3)
                with m.at(0, -0.09, 0.3):
                    shirt(m, color, trim, 0.27, style)
                    with m.at(0, 0.02, 0.05):
                        m.ball(0.02, f.GOLD, sides=8)
                        m.tube([(0, 0, 0), (0, 0.06, 0)], 0.008, f.GOLD, sides=6)

    wall_lamps(m, -1, "#fff6b0", "#b5552c")
    with m.at(-W / 2, -0.25, UP + 0.5, turn=90):
        picture(m, 0.5, 0.4, "flat", "#c23aa2", ("#c8f0f4", "#9adbe4"), penguin("#6fae2c"))
    with m.at(-2.78, D / 2, UP):
        rack(0.84, 0)
    with m.at(-W / 2, 1.25, UP, turn=90):
        rack(1.3, 3)
    with m.at(-2.155, D / 2, UP):  # the green one
        w, h, deep = 0.36, 0.86, 0.24
        with m.at(0, -0.01):
            m.box(w, 0.02, h, "#4c6a24")
        for s in (-1, 1):
            with m.at(s * (w / 2 - 0.016), -deep / 2):
                m.box(0.032, deep, h, LIME)
        for z in (0.0, 0.42, h - 0.03):
            with m.at(0, -deep / 2, z):
                m.box(w, deep, 0.03, LIME)
        m.tube([(-w / 2, -0.12, 0.38), (w / 2, -0.12, 0.38)], 0.009, "#c9ced2", sides=6)
        for i in range(4):
            with m.at(-0.105 + i * 0.07, -0.12, 0.35, turn=60):
                plain_shirt(m, ("#e8ecf2", "#b03a44")[i % 2], h=0.24)
        with m.at(0, -0.12, 0.45, scale=0.94):
            dummy(m, "#5a2f86", "#c5d4e8")
    with m.at(*STAND, UP):  # a round stand of folded clothes
        for r, low, high in ((0.25, 0, 0.13), (0.16, 0.13, 0.24)):
            hoop(m, [(r * 0.94, low), (r, low + 0.012), (r, high - 0.012)], "#7da22c", sides=28)
            m.lathe([(r, high - 0.012), (r * 0.96, high), (0, high)], "#b5dc57", sides=28)
        for k, color in enumerate(("#30466e", "#7446c9", "#9fd0e0", "#f0a03a", "#d94b5a", "#7446c9", "#30466e")):
            with m.at(turn=-120 + k * 51), m.at(0, -0.205, 0.13):
                folded(m, color, 3 + k % 2, 0.12)
        with m.at(z=0.24):
            dummy(m, "#6a2f9a", "#8fb0dc")
    with m.at(-2.98, 0.1, UP):
        rounder(m, ("#e9d83a", "#6fb02c", "#f2f4f6", "#2a3f66", "#e07a2a", "#7a3fe0", "#2f3138", "#a84fb0"), 0.13, 0.44)
    with m.at(-2.02, 1.3, UP, turn=24):
        desk(m, 0.46, "#7a2336", "#c9455e", "#8a7434")


def wall_lamps(m, side, light, edge):
    """Three round lamps along the wall at one side of the gallery."""
    for y in (-0.45, 0.1, 0.65) if side > 0 else (-0.55, -0.15, 0.25):
        with m.at(side * W / 2, y, UP + 0.86, turn=-90 * side):
            plate(m, 0.105, edge, 0.012)
            plate(m, 0.088, light, 0.02, material="glow")


def hat_shop(m):
    """To the right: blue walls, hats on lit shelves, a mirror, a trunk full of costumes and heads that wear some."""
    shop_walls(m, 1, BLUE)

    def mirror(w, h):
        m.box(w, 0.03, h, NAVY)
        with m.at(0, -0.018, 0.03):
            m.sheet(
                [[(x, 0, z) for x in (-w / 2 + 0.03, w / 2 - 0.03)] for z in (0, h - 0.06)],
                lambda p: mixed("#8fb0d6", "#dceafa", p.z / h),
                blend=True,
                material="glow",
            )
            with m.at(y=-0.004):
                shine(m, -w * 0.4, 0.1, h * 0.8, w * 0.2, w * 0.4, "#f4f9ff", material="glow")
                shine(m, -w * 0.08, 0.06, h * 0.7, w * 0.08, w * 0.36, "#f4f9ff", material="glow")

    wall_lamps(m, 1, "#8ff6ff", "#0f5fae")
    with m.at(2.13, D / 2 - 0.02, UP):
        mirror(0.32, 0.92)
    with m.at(W / 2 - 0.02, 1.42, UP + 0.08, turn=-90):
        mirror(0.56, 0.84)
    with m.at(2.76, D / 2, UP):
        w, h, deep = 0.88, 0.96, 0.22
        with m.at(0, -0.01):
            m.box(w, 0.02, h, "#235a66")
        for s in (-1, 1):
            with m.at(s * (w / 2 - 0.02), -deep / 2):
                m.box(0.04, deep, h, NAVY, bevel=0.006)
        for z in (0.0, 0.27, 0.6, h - 0.04):
            with m.at(0, -deep / 2, z):
                m.box(w, deep, 0.035, "#12465c")
        for low, high in ((0.3, 0.6), (0.635, h - 0.04)):
            with m.at(0, -0.024):
                m.sheet(
                    [[(x, 0, z) for x in (-w / 2 + 0.04, w / 2 - 0.04)] for z in (low, high)],
                    lambda p: mixed("#8ff8ff", "#23c3ea", (p.z % 0.33) * 3),
                    blend=True,
                    material="glow",
                )
        for i, kind in enumerate((4, 3, 0, 7)):
            with m.at(-0.3 + 0.2 * i, -0.12, 0.635):
                m.cyl(0.035, 0.05 + 0.03 * (i % 2), "#2f6f86", sides=12)
                with m.at(z=0.05 + 0.03 * (i % 2)):
                    hat(m, kind)
        for x, costume in ((-0.28, pink_costume), (0.0, fish_costume), (0.28, space_costume)):
            with m.at(x, 0, 0.572):
                with m.at(0, -0.1, -0.01):
                    costume(m)
                m.tube([(0, 0, 0), (0, -0.11, 0)], 0.008, f.GOLD, sides=6)
                with m.at(0, -0.12):
                    m.ball(0.02, f.GOLD, sides=8)
        for i, (x, wide) in enumerate(((-0.28, 0.24), (-0.02, 0.24), (0.26, 0.26))):  # boxes
            for k in range(2 - i % 2):
                with m.at(x, -0.12, 0.035 + k * 0.108, turn=3 * (i - k)):
                    m.box(wide, 0.17, 0.08, "#9a7048")
                    with m.at(z=0.078):
                        m.box(wide + 0.012, 0.182, 0.025, "#5f4630")
                    with m.at(0, -0.088, 0.025):
                        m.box(0.09, 0.006, 0.03, "#8fd0d8")
    with m.at(2.15, 1.27, UP, turn=-22):
        trunk(m)
    with m.at(3.04, 0.68, UP, turn=-90):
        desk(m, 0.5, "#1b4f8c", "#6aaef0", "#9aa6b4")
    for x, y, h, kind in ((2.98, -0.16, 0.2, 2), (2.86, 0.08, 0.3, 3), (3.03, 0.18, 0.42, 1)):
        with m.at(x, y, UP, turn=-35):
            top = headstand(m, h)
            with m.at(z=top):
                hat(m, kind)


def trunk(m):
    """A red chest with a round lid, full of things to dress up in."""
    red, dark = "#c42a35", "#8a1822"
    m.box(0.46, 0.26, 0.19, red, bevel=0.01)
    lid = [(0.135 * math.cos(a), 0.19 + 0.1 * math.sin(a)) for a in (math.pi * k / 10 for k in range(11))]
    m.loft([[(x, y, z) for y, z in lid] for x in (-0.23, 0.23)], "#d9404a")
    for x in (-0.2, 0.2):
        m.loft([[(x + e, y * 1.03, 0.19 + (z - 0.19) * 1.06) for y, z in lid] for e in (-0.018, 0.018)], dark)
        with m.at(x):
            m.box(0.036, 0.272, 0.19, dark)
    with m.at(0, 0, 0.18):
        m.box(0.47, 0.275, 0.018, dark)
    with m.at(0, -0.137, 0.205):
        m.box(0.05, 0.02, 0.05, f.GOLD)
    with m.at(0, -0.132, 0.09):
        m.text("DRESS UP", 0.072, "#ffffff", depth=0.008, bold=0.02, width=0.32)
    for x, a, color in ((-0.11, 55, "#f5d83a"), (0.02, 80, "#7fe06a"), (0.11, 50, "#f07ab8"), (-0.04, 38, "#5fd0e8")):
        t = math.radians(a)
        with m.at(x, -0.136 * math.cos(t), 0.19 + 0.101 * math.sin(t), tilt=90 - a), m.at(tilt=0):
            f.star(m, 0.035, color, h=0.004)


def tool_shop(m):
    """Left of the kiosk: a glass case of heavy things, and a dark counter."""
    with between(m, BAY[1], BAY[2]) as wide, m.at(z=UP):
        with m.at(-wide / 2 + 0.36, 0.02):
            low, high = glass_case(m, 0.56, TOP - UP, "#6a3a30", "#3a2a28", "#de8a48", 2)
            with m.at(-0.11, 0.12, low):  # an anvil
                m.box(0.17, 0.1, 0.035, "#4c525c", bevel=0.006)
                with m.at(z=0.035):
                    m.box(0.08, 0.07, 0.07, "#4c525c", top=(1.3, 1.1))
                with m.at(0.02, 0, 0.1):
                    m.box(0.2, 0.09, 0.055, "#69707c", bevel=0.008)
                with m.at(-0.075, 0, 0.13, lean=-90):
                    m.cyl(0.028, 0.08, "#69707c", top=0.004, sides=10)
            with m.at(0.14, 0.12, low):  # paint that has run over
                m.lathe([(0.055, 0), (0.06, 0.1), (0.055, 0.105), (0.05, 0.09), (0, 0.09)], "#c5c1b2", sides=16)
                m.lathe([(0.062, 0.07), (0.063, 0.104), (0.05, 0.108), (0, 0.1)], "#f07f9a", sides=16)
                for a, z in ((-110, 0.03), (-75, 0.045), (-40, 0.035)):
                    with m.at(turn=a + 90), m.at(0, -0.06, z + 0.025):
                        m.ball(0.013, "#f07f9a", scale=(1, 0.5, 2.6), sides=7)
            with m.at(-0.05, 0.13, high, scale=0.68):
                d.barrel(m, "#a5502c")
            with m.at(-0.2, 0.12, high):  # a globe
                m.lathe([(0.035, 0), (0.01, 0.02), (0.01, 0.045), (0, 0.045)], f.GOLD, sides=10)
                with m.at(z=0.09):
                    m.ball(
                        0.052,
                        lambda face: (
                            "#7fbf5a" if math.sin(face.calc_center_median().x * 70 + face.calc_center_median().z * 60) > 0.35 else "#5a94d6"
                        ),
                        sides=14,
                    )
            with m.at(0.15, 0.13, high, lean=14):  # a hammer
                m.cyl(0.013, 0.17, "#c99a5a", sides=8)
                with m.at(z=0.16):
                    m.box(0.13, 0.05, 0.05, "#5b616b", bevel=0.008)
        with m.at(wide / 2 - 0.27, 0.1):
            with m.at(0, 0.13):
                m.box(0.56, 0.02, TOP - UP, "#8f381d")
            with m.at(0, 0.0):
                m.box(0.5, 0.2, 0.23, "#3f3735", bevel=0.008)
                with m.at(z=0.23):
                    m.box(0.53, 0.24, 0.02, "#4a413f", bevel=0.006)
            with m.at(0.07, 0.0, 0.25):
                till(m, "#a59c80")
            for x in (-0.19, -0.135, -0.16):  # hot sauce
                with m.at(x, 0.03 if x == -0.16 else -0.04, 0.25):
                    m.lathe([(0.022, 0), (0.024, 0.06), (0.018, 0.075), (0.006, 0.105), (0, 0.105)], "#d8221c", sides=10)
                    hoop(m, [(0.0245, 0.02), (0.0245, 0.05)], "#ffd83a", sides=10)


def antiques(m):
    """Right of the kiosk: a pink counter, and a golden case of things that break easily."""
    with between(m, BAY[3], BAY[4]) as wide, m.at(z=UP):
        with m.at(-wide / 2 + 0.27, 0.1):
            with m.at(0, 0.13):
                m.box(0.56, 0.02, TOP - UP, "#bfc0d7")
            m.box(0.5, 0.2, 0.23, "#c073b4", bevel=0.008)
            m.box(0.52, 0.21, 0.03, "#e9c23c")
            with m.at(z=0.23):
                m.box(0.53, 0.24, 0.02, "#f0c4e6", bevel=0.006)
            with m.at(-0.08, 0, 0.25):
                till(m, "#6d7370")
            with m.at(0.16, 0.0, 0.25):
                d.flowers(m, ("#ffffff", "#f5a8d0"), pot="#8fb0dc", h=0.17)
        with m.at(wide / 2 - 0.36, 0.02):
            gold = "#eec23e"
            low, high = glass_case(m, 0.56, TOP - UP, gold, "#eab8dd", "#b3a2b4", 2)
            with m.at(0, -0.022, 0.005):
                panel(m, 0.49, 0.18, "#e7b6dc")
            # An edge of golden curls along the top and the left of the foot.
            line = [(-0.24, 0.03 + 0.05 * k) for k in range(3)] + [(-0.24 + 0.08 * k, 0.178) for k in range(7)]
            for k, (x, z) in enumerate(line):
                with m.at(x, -0.026, z, turn=0):
                    m.tube(
                        [
                            (0.024 * math.cos(a), 0, 0.02 * math.sin(a) - 0.004)
                            for a in (math.radians(30 * i - 40 * (k % 2)) for i in range(9))
                        ],
                        0.009,
                        gold,
                        sides=6,
                    )
            with m.at(-0.13, 0.11, low):  # a teapot
                m.lathe(
                    [(0.035, 0), (0.06, 0.03), (0.065, 0.06), (0.045, 0.095), (0.015, 0.105), (0.018, 0.118), (0, 0.125)],
                    "#f4f1e0",
                    sides=16,
                )
                m.tube([(0.05, 0, 0.045), (0.085, 0, 0.06), (0.1, 0, 0.095)], 0.012, "#f4f1e0", sides=8)
                m.tube([(-0.05, 0, 0.085), (-0.095, 0, 0.085), (-0.095, 0, 0.045), (-0.055, 0, 0.035)], 0.008, "#f4f1e0", sides=7)
            with m.at(0.05, 0.14, low):  # candles
                m.lathe([(0.035, 0), (0.008, 0.02), (0.008, 0.11), (0, 0.11)], f.GOLD, sides=10)
                m.tube([(-0.05, 0, 0.11), (-0.045, 0, 0.085), (0, 0, 0.075), (0.045, 0, 0.085), (0.05, 0, 0.11)], 0.007, f.GOLD, sides=6)
                for x, z in ((-0.05, 0.11), (0, 0.11), (0.05, 0.11)):
                    with m.at(x, 0, z):
                        m.cyl(0.01, 0.055, "#fffbe8", sides=8)
                        with m.at(z=0.065):
                            m.ball(0.008, "#ffd84d", scale=(1, 1, 1.6), sides=6, material="glow")
            with m.at(0.18, 0.12, low + 0.003, lean=10):  # a violin
                for z, r in ((0.05, 0.048), (0.105, 0.036)):
                    with m.at(z=z):
                        m.ball(r, "#b5602c", scale=(1, 0.35, 1.05), sides=12)
                with m.at(0, -0.018, 0.06):
                    m.box(0.012, 0.01, 0.19, "#33241c")
                with m.at(z=0.24):
                    m.ball(0.014, "#33241c", sides=8)
            with m.at(-0.13, 0.12, high):  # a crystal
                m.lathe(
                    [(0.03, 0), (0.075, 0.07), (0.05, 0.13), (0, 0.16)],
                    lambda face: ("#7f9cf0", "#b9cbff", "#94b0fb")[int((face.normal.x + 1) * 7 + (face.normal.z + 1) * 3) % 3],
                    sides=6,
                    smooth=False,
                )
            with m.at(0.03, 0.12, high):  # vases
                m.lathe([(0.03, 0), (0.05, 0.05), (0.022, 0.1), (0.032, 0.13), (0.024, 0.13), (0, 0.11)], "#c4475a", sides=14)
            with m.at(0.16, 0.12, high):
                m.lathe([(0.03, 0), (0.045, 0.04), (0.04, 0.09), (0.02, 0.12), (0.03, 0.15), (0.022, 0.15), (0, 0.13)], "#e8ebef", sides=14)
                hoop(m, [(0.0465, 0.04), (0.045, 0.065)], "#5f86cc", sides=14)


def great_window(m):
    """Behind the kiosk: soft toys as large as rocks in a sea of blue, in the light of three lamps."""
    w, h = 1.5, TOP - UP - 0.1
    with m.at(0, D / 2, UP + 0.1):
        with m.at(0, -0.03, -0.05):
            m.box(w + 0.1, 0.06, 0.05, "#c9c5b4", bevel=0.008)
        m.sheet(
            [[(x, -0.006, z) for x in (-w / 2, w / 2)] for z in (0, h / 2, h)],
            lambda p: mixed("#35dcf2", "#1b9fe8", p.z / h),
            blend=True,
            material="glow",
        )
        for x in (-0.48, 0, 0.48):  # light from the lamps, which fades out below
            m.sheet(
                [[(x + side * (0.15 - 0.1 * t), -0.008, h * t) for side in (-1, 1)] for t in (0, 0.25, 0.5, 0.75, 1)],
                lambda p: mixed(mixed("#35dcf2", "#1b9fe8", p.z / h), "#a4fbff", 1.25 * p.z / h),
                blend=True,
                material="glow",
            )
        # A purple curl behind it all.
        curl = [
            (-0.16 + r * math.cos(a), -0.012, 0.32 + r * math.sin(a))
            for a, r in ((math.radians(200 - 15 * k), 0.28 - 0.011 * k) for k in range(12))
        ]
        m.tube(curl, 0.045, "#4a3590", sides=8, material="glow")
        m.tube([(x, y - 0.035, z + 0.006) for x, y, z in curl], 0.028, "#8b63d8", sides=8, material="glow")
        sweets = (
            (-0.46, 0.27, 0.2, "#d9a06a", "stripes"),
            (0.18, 0.26, 0.2, "#2fdc52", "stripes"),
            (0.56, 0.32, 0.12, "#f5ab78", "stripes"),
            (0.38, 0.35, 0.11, "#ef6f7c", "stripes"),
            (-0.3, 0.1, 0.13, "#2fe6f4", "hole"),
            (0.03, 0.17, 0.25, "#22d3f5", "hole"),
            (0.42, 0.16, 0.16, "#23a898", "stripes"),
            (-0.66, 0.08, 0.13, "#d59ade", "stripes"),
            (-0.42, 0.04, 0.11, "#f4fbff", "stripes"),
            (0.64, 0.1, 0.14, "#e6bd2c", "stripes"),
            (0.26, 0.03, 0.09, "#eec85a", "stripes"),
        )
        for k, (x, z, r, color, kind) in enumerate(sweets):
            with m.at(x, -0.02 - 0.004 * k, max(z, r * 0.2)):
                candy(m, r, color, kind)
        for x, size, turn, color in (
            (-0.66, 0.56, 4, "#3dbb5c"),
            (0.66, 0.56, -6, "#3dbb5c"),
            (-0.38, 0.4, -20, "#4ade78"),
            (0.37, 0.38, 22, "#4ade78"),
            (-0.71, 0.28, 20, "#5fe88a"),
        ):
            with m.at(x, -0.075 - 0.02 * (size < 0.5), 0.0, lean=turn):
                broad_leaf(m, size, color, mixed(color, "#d8ffd0", 0.45))
        for z, high in ((-0.12, 0.15), (h - 0.02, 0.05)):
            with m.at(0, -0.05, z):
                m.box(w + 0.02, 0.1, high, "#c3c1b2", bevel=0.006)


KIOSK = {"y": 1.72, "roof": UP + 0.6, "wide": 0.76, "deep": 0.38}


def kiosk(m):
    """A purple counter below a wooden roof on four posts, with golden fish and bottles."""
    with m.at(0, KIOSK["y"], UP):
        m.box(0.6, 0.24, 0.035, "#6b3f28", bevel=0.006)
        with m.at(z=0.035):
            m.box(0.66, 0.28, 0.215, "#7d48a8", bevel=0.01)
        with m.at(0, -0.143, 0.055):
            m.box(0.58, 0.01, 0.17, "#a573cc")
        with m.at(0, -0.0, 0.25):
            m.box(0.74, 0.36, 0.04, "#8a5038", bevel=0.01)
            with m.at(z=0.036):
                beam(m, 0.68, 0.3, 0.012, "#c08868", seed=4, bevel=0.003, lines=5, sides=("top",))
        with m.at(0, -0.155, 0.14):  # a golden fish
            golden_fish(m, 1.0)
        for s in (-1, 1):
            for y in (-0.1, 0.12):
                with m.at(s * 0.3, y, 0.29):
                    m.box(0.045, 0.045, 0.32, "#8d84a0", bevel=0.006)
            for k in range(3):  # and a bunch of them on sticks at each side
                a = 24 + k * 22
                x, z = 0.33 + 0.2 * math.sin(math.radians(a)), 0.27 + 0.24 * math.cos(math.radians(a))
                m.tube([(s * 0.33, -0.16, 0.22), (s * x, -0.17, z)], 0.007, "#4c4a55", sides=5)
                with m.at(s * x, -0.175 - 0.012 * k, z + 0.03, lean=s * (a - 95) if s > 0 else 180 - (a - 95)):
                    golden_fish(m, 0.55)
        wide = KIOSK["wide"]
        with m.at(0, 0.01, KIOSK["roof"] - UP):
            m.box(wide, KIOSK["deep"], 0.032, "#a8682f", bevel=0.006)
            with m.at(z=0.03):
                m.box(wide - 0.01, KIOSK["deep"] - 0.01, 0.075, "#dd9a5c", top=(0.76, 0.42))
        with m.at(0.16, 0.0, 0.3, turn=180):
            till(m, "#6d7370")
        for k, color in enumerate(("#c4302c", "#e9c22f", "#e07a2a")):
            with m.at(-0.23 + k * 0.06, 0.03 * (k % 2), 0.298):
                m.lathe(
                    [(0.023, 0), (0.024, 0.08), (0.009, 0.11), (0.009, 0.14), (0.013, 0.142), (0.013, 0.155), (0, 0.155)], color, sides=10
                )
        with m.at(-0.04, -0.07, 0.298):
            mug(m, "#f4f4f0", 0.03)


def signs(m):
    """One for each shop, hung before the columns."""
    with m.at(-1.98, 1.42, UP + 0.92, turn=12, scale=0.82):  # a mitten
        plate(m, 0.27, "#7a1f8a", 0.06, sides=36)
        with m.at(-0.012, -0.05):
            for r, color, thick in ((0.265, "#ffffff", 0.018), (0.25, "#f7c6fb", 0.024), (0.225, "#e24df0", 0.03)):
                plate(m, r, color, thick, sides=36)
        hand = [
            (-0.075, -0.13),
            (0.075, -0.13),
            (0.085, -0.03),
            (0.14, 0.0),
            (0.155, 0.045),
            (0.12, 0.075),
            (0.075, 0.05),
            (0.075, 0.1),
            (0.04, 0.15),
            (-0.04, 0.15),
            (-0.078, 0.1),
            (-0.085, -0.02),
        ]
        hand = [*hand[:2], *loop(hand, 48)[7:]]
        with m.at(-0.02, -0.088, 0.0, lean=12):
            m.slab([(x * 1.12, z * 1.1) for x, z in hand], 0.01, "#ffffff")
            with m.at(y=-0.006):
                m.slab([(x * 0.98, z * 0.98) for x, z in hand], 0.01, "#ff8fdc")
            with m.at(0, -0.012, -0.135):
                m.box(0.18, 0.012, 0.045, "#ffffff")
    with m.at(-0.97, 1.8, UP + 0.78, turn=10):  # a hammer
        head = [
            (-0.2, -0.085),
            (0.1, -0.085),
            (0.13, -0.045),
            (0.2, -0.03),
            (0.29, -0.1),
            (0.3, -0.085),
            (0.26, 0.0),
            (0.2, 0.06),
            (0.1, 0.085),
            (-0.2, 0.085),
        ]
        with m.at(0, 0.012, -0.46):
            m.lathe([(0.03, 0.17), (0.035, 0.2), (0.024, 0.28), (0.022, 0.4), (0, 0.4)], "#c99a5a", sides=12)
        for grow, y, color in ((1.0, 0.0, "#3f1e1a"), (0.9, -0.012, "#7a4038")):
            with m.at(y=y):
                m.slab([(x * grow, z * grow) for x, z in head], 0.05, color)
        with m.at(-0.23, 0.025, 0, lean=90):  # the face that strikes
            m.cyl(0.075, 0.035, "#3f1e1a", sides=16)
        with m.at(-0.045, -0.02, 0.0):
            m.text("TOOLS", 0.085, "#ffb07a", depth=0.012, bold=0.025, width=0.26)
        for x in (-0.12, 0.08):
            m.tube([(x, 0.02, 0.08), (x, 0.02, 0.18)], 0.007, METAL_DARK, sides=5)
    with m.at(0.98, 1.84, UP + 0.7, turn=-10):  # a teapot
        pot = [
            (-0.1, -0.13),
            (0.1, -0.13),
            (0.16, -0.06),
            (0.25, 0.0),
            (0.27, 0.09),
            (0.2, 0.05),
            (0.15, 0.06),
            (0.1, 0.11),
            (0.03, 0.125),
            (0.025, 0.16),
            (-0.025, 0.16),
            (-0.03, 0.125),
            (-0.1, 0.11),
            (-0.16, 0.04),
            (-0.165, -0.05),
        ]
        m.tube([(-0.14, 0.02, 0.06), (-0.24, 0.02, 0.07), (-0.25, 0.02, -0.03), (-0.14, 0.02, -0.06)], 0.022, "#a3609e", sides=8)
        for grow, y, color in ((1.0, 0.0, "#8a4a86"), (0.92, -0.012, "#f0c6ee")):
            with m.at(y=y):
                m.slab([(x * grow, z * grow) for x, z in loop(pot, 45)], 0.05, color)
        with m.at(0, -0.02, 0.0):
            m.text("ANTIQUES", 0.066, "#8c1c9a", depth=0.012, bold=0.02, width=0.27)
        for s in (-1, 1):
            curl = [
                (s * (0.045 + r * math.cos(a)), -0.02, -0.088 + r * math.sin(a))
                for a, r in ((math.radians(200 + 40 * k), 0.034 - 0.0025 * k) for k in range(13))
            ]
            m.tube(curl, 0.0045, "#8c1c9a", sides=6)
    with m.at(2.03, 1.36, UP + 0.92, turn=-12, scale=0.85):  # a crown on a scroll
        board = [
            (-0.24, -0.13),
            (-0.1, -0.12),
            (0.0, -0.17),
            (0.1, -0.12),
            (0.24, -0.13),
            (0.27, -0.02),
            (0.22, 0.05),
            (0.28, 0.14),
            (0.14, 0.14),
            (0.0, 0.18),
            (-0.14, 0.14),
            (-0.28, 0.14),
            (-0.22, 0.05),
            (-0.27, -0.02),
        ]
        for grow, y, color in ((1.06, 0.0, "#6e2216"), (0.98, -0.012, "#e2583c"), (0.74, -0.02, "#8c2f1e")):
            with m.at(y=y):
                m.slab([(x * grow, z * grow) for x, z in loop(board, 56)], 0.05, color)
        for s in (-1, 1):
            for z in (-0.09, 0.105):
                with m.at(s * 0.225, -0.012, z):
                    plate(m, 0.04, "#f2805e", 0.012)
                    plate(m, 0.018, "#8c2f1e", 0.016)
        crown = [(-0.13, -0.09), (0.13, -0.09), (0.18, 0.08), (0.075, 0.005), (0.0, 0.12), (-0.075, 0.005), (-0.18, 0.08)]
        with m.at(0, -0.035):
            m.slab(crown, 0.03, "#ffd75a")
            with m.at(0, -0.008, -0.085):
                m.box(0.25, 0.012, 0.045, "#fff0a8")
            for x, z, color in ((-0.18, 0.09, "#5fe0f0"), (0.0, 0.13, "#ff6fae"), (0.18, 0.09, "#5fe0f0")):
                with m.at(x, 0, z):
                    m.ball(0.024, color, sides=10)


# --- all of it ---


def build(m):
    f.walls(m, STONE, "#a9b4c4")
    ground(m)
    gallery(m)

    # In by the doors and then a ring: up the left escalator and down the right one.
    ring = (-SIDE, -1.02)
    (x1, y1), (x2, y2) = BENDS[1], BENDS[2]
    x, y, long = (x1 + x2) / 2, (y1 + y2) / 2, math.dist(BENDS[1], BENDS[2])
    out = ((y2 - y1) / long, -(x2 - x1) / long)
    ways = [(x + out[0] * far, y + out[1] * far) for far in (-0.62, 0.3, 1.05)]
    m.aisle((ways[0][0] - 0.35, ways[0][1] - 0.26), *ways, ring)
    m.aisle((-SIDE, FOOT), (-SIDE, HEAD, UP), (-SIDE, 1.1, UP), (0, 1.1, UP), (SIDE, 1.1, UP), (SIDE, HEAD, UP))
    m.aisle((SIDE, FOOT), (SIDE, -1.02), (0, -1.02), ring)
    m.side_way("clothes", (-1.2, 1.1, UP), (-1.66, 0.95, UP), (-2.42, 0.98, UP))
    m.side_way("hats", (1.2, 1.1, UP), (1.64, 0.97, UP), (2.4, 0.82, UP), (2.7, 1.1, UP))
    m.side_way("cafe", (1.12, -1.02), (1.58, -0.45), (1.9, -0.5), (2.45, -0.42))
    m.side_way("bench", (-1.55, -1.1), (-1.55, -1.45))

    # The gallery's railing and columns, below it and above.
    railing(m, RIM, ends=(RIM[-1], BENDS[2], BENDS[1]))
    railing(m, mirrored(RIM), ends=(mirrored(RIM)[0], mirrored(BENDS)[1], mirrored(BENDS)[2]))
    railing(m, ROUND, ends=(ROUND[0], ROUND[-1]))
    for line in (BENDS, mirrored(BENDS)):
        for (a, b), places in zip(
            itertools.pairwise(line),
            (((-0.3, 0.06), (0.12, 0.035)), ((-0.38, 0.04), (-0.05, 0.08), (0.24, 0.03)), ((-0.12, 0.05), (0.1, 0.03))),
        ):
            streaks(m, a, b, places)
    for line in (BENDS, mirrored(BENDS)):
        for x, y in line:
            if 1.5 < abs(x) < 3:
                with m.at(x + math.copysign(0.07, x), y + 0.11):
                    column(m, UP - 0.02)
    for s in (-1, 1):
        with m.at(s * 1.46, 0.96):  # the wall behind the trees
            m.box(0.9, 0.05, UP - 0.02, WALL)
            for k in range(3):
                with m.at(0, -0.03, 0.02 + 0.26 * k):
                    m.box(0.9, 0.02, 0.245, WALL, bevel=0.006)
        for x in (0.84, 1.9):
            with m.at(s * x, 2.0 if x < 1 else 1.57, UP):
                column(m, TOP - UP + 0.02, 0.085)
    for s in (-1, 1):
        with m.at(s * SIDE, FOOT):
            escalator(m)
    fountain(m)
    entrance(m)
    with cut_in_walls(m):
        snack_shop(m)
        kitchen(m)
    with shop_front(m, -1, "#7ca38c"):
        goods_on_shelves(m)
    with shop_front(m, 1, "#93a868"):
        cafe_wall(m)
    for x in TREES:
        with m.at(x, 0.6):
            tree(m, 1 if x < 0 else 4)

    # Upstairs.
    roof(m)
    great_window(m)
    kiosk(m)
    with cut_in_walls(m):
        clothes_shop(m)
    tool_shop(m)
    antiques(m)
    hat_shop(m)
    signs(m)
    d.staff(m, 0, 2.03, UP)
    for s in (-1, 1):
        m.spot("order", s * 0.2, 1.39, UP, turn=180)
        m.spot("tryHat", 2.7 + s * 0.27, 1.5, UP, turn=s * 90 + 180)
    for x, y, turn in ((-2.84, 1.62, 180), (-2.48, 1.62, 180), (-1.56, 1.36, 200), (1.56, 1.36, 160)):
        m.spot("browse", x, y, UP, turn=turn)

    # Downstairs: who sells and buys lunch, the tables, a rail of coats and a bench.
    with between(m, mirrored(BENDS)[1], mirrored(BENDS)[2]):
        d.staff(m, -0.16, 0.12)
        for x in (-0.3, 0.12):
            m.spot("buyLunch", x, -0.52, turn=180)
    for (x, y), seats, empty, meal in TABLES:
        with m.at(x, y):
            m.table(0.29)
            round_table(m)
            for along, back, what in meal:
                with m.at(along, back, f.TABLE, turn=back * 700):
                    if what in (burger,):
                        saucer(m)
                        with m.at(z=0.008):
                            what(m)
                    else:
                        what(m)
            for seat in (*seats, empty):
                if seat is not None:
                    with m.at(turn=seat), m.at(0, 0.42):
                        chair(m, None if seat == empty else "lunch")
    with m.at(-2.62, -1.58):
        rounder(m, ("#5f9a34", "#b0333f", "#1f5fae", "#2d2d31", "#2d2d31", "#8e2f8e"), 0.35, 0.56)
    m.spot("browse", -2.03, -1.38, turn=-70)
    with m.at(-1.5, -1.84):
        for x in (-0.3, 0.3):
            m.tube([(x, -0.09, 0), (x, -0.07, 0.11), (x, 0.07, 0.11), (x, 0.09, 0)], 0.014, METAL_DARK, sides=6)
        for y in (-0.075, 0, 0.075):
            with m.at(0, y, f.SEAT - 0.03):
                beam(m, 0.8, 0.066, 0.03, WOOD_RED, seed=round(y * 40) + 5, bevel=0.008)
        for s in (-1, 1):
            m.spot("parcels", s * 0.2, -0.02, f.SEAT)
    for s in (-1, 1):
        m.spot("balloon", s * 0.2, -0.48, turn=180)
    with m.at(-0.45, -1.6):
        d.chat(m)
    for x, y in ((-1.95, -0.62), (1.7, -0.3), (2.12, -0.62), (2.9, -1.5)):  # light from the lamps above
        with m.at(x, y, 0.0025):
            oval(m, 0, 0, 0.2, 0.2 * 0.72, "#cfe0b4", TERRAZZO)
    with m.at(2.88, -1.8):
        d.fern(m, 0.26, pot="#a3a19c")
