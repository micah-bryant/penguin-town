"""Diagonal tiles, booths across the front, a brick oven with its conveyor and a curved counter on the left, a second oven and a stage
with a piano and a green curtain on the right."""

import itertools
import math
from random import Random

import decor as d
import furniture as f
import goods as g
import plants
import study
from furniture import D, H, W
from lib import curve, inset
from mathutils import Vector
from rough import clipped, masonry, mixed, patchy, stone
from shapes import ellipse, lying, patch
from stagecraft import shades, spotlight

WALL, WALL_LIGHT, WALL_DARK = "#e58a4c", "#f5a862", "#cc6e3a"
BEAM, BEAM_LIGHT, BEAM_DARK = "#8a6238", "#b98a50", "#5f4126"
OAK, OAK_LIGHT, OAK_DARK = "#a9702a", "#cf9742", "#7c5216"
SKIRTING, SKIRTING_LIGHT = "#6b3d31", "#8e5546"
LIGHT_TILES, DARK_TILES, SEAM = ("#bcd8d6", "#b0cfcd", "#cbe2df"), ("#7e9e93", "#719287", "#8aab9f"), "#39524d"
KITCHEN_RED, KITCHEN_DARK = "#b06a56", "#97574a"
STONES = ("#a7abaf", "#959aa0", "#b7babc", "#8b8f98")
SAND, SAND_LIGHT, SAND_DARK = "#d9b788", "#ecd2a6", "#a88a60"
BRICK, BRICK_DARK, BRICK_PALE = "#b5705c", "#8f4f42", ("#d49f7e", "#c98f70", "#deb08e")
STEEL, STEEL_LIGHT, STEEL_DARK = "#b9c0c6", "#dfe6ea", "#676b72"
BRASS, BRASS_LIGHT, BRASS_DARK = "#c29b32", "#efd06a", "#8a6a1c"
RED, RED_DARK, RED_LIGHT = "#b23a33", "#561713", "#cc5347"
CREAM, CREAM_DARK = "#fbe0b8", "#dcbf92"
YELLOW = ("#e2b040", "#d09a2c", "#edc25a", "#c08c24")
NEON = "#ff2a22"

DOOR = 0.15
"""The middle of the front door, 0.9 wide and 1.15 high, on two steps: FRONT_DOORS in src/render/pizzaParlor.ts."""
KITCHEN = (-2.0, 0.42, 0.72, 0.36)
"""The way into the kitchen: its middle, half its width, and how high up its round top begins and how high that is: SWING_DOORS there."""
HATCH = (-2.86, 0.21, 0.66, 0.2)
"""The same of the opening that the conveyor comes through."""
BELT = (-2.86, 0.42, 0.3)
"""The conveyor's middle, height and width: BELT there."""
BACK_ROOM = 0.86
"""How far back the kitchen goes, and the conveyor with it: `from` there."""
OVEN = (-2.62, 0.25)
"""The middle of the brick oven's mouth, which is right behind the cook."""
PLATFORM = 0.17
"""How high up the cook stands, so that the counter is as high for it as others are for a barista."""
COUNTER = (-2.35, 0.1)
STAGE = (2.65, 0.95, 0.95, 0.135)
"""Its middle, radius and height."""


# --- arches ---


def over_arch(half, spring, rise, x=0.0, z=0.0, count=12):
    """Points (x, z) from an arch's left foot over its top to its right foot."""
    top = [(x - half * math.cos(a), z + spring + rise * math.sin(a)) for a in (math.pi * k / count for k in range(count + 1))]
    return [(x - half, z), *top, (x + half, z)]


def around_arch(m, x1, x2, high, half, spring, rise, color, x=0.0, foot=0.0, low=0.0, **kw):
    """A wall that faces -Y with an arch in it, whose foot can be over its lower edge."""
    line = over_arch(half, spring, rise, x, foot)
    m.sheet([[(px, 0, z) for px, z in line], [(px, 0, high) for px, _ in line]], color, **kw)
    for a, b in ((x1, x - half), (x + half, x2)):
        m.sheet([[(px, 0, z) for px in (a, b)] for z in (low, high)], color, **kw)
    if foot > low:
        m.sheet([[(px, 0, z) for px in (x - half, x + half)] for z in (low, foot)], color, **kw)


def hollow(m, half, spring, rise, deep, color, foot=0.0, **kw):
    """The inside of an arch that faces -Y: its floor, its vault and its back, each point in a color of its own."""
    line = over_arch(half, spring, rise, z=foot)
    ys = [deep * k / 5 for k in range(6)]
    m.sheet([[(x, y, z) for y in ys] for x, z in line], color, blend=True, **kw)
    m.sheet([[(x, y, foot) for x in (-half, 0, half)] for y in ys], color, blend=True, **kw)
    rows = [[(x * k, deep, foot + (z - foot) * k) for x, z in line] for k in (0.02, 0.35, 0.7, 1)]
    m.sheet([row[::-1] for row in rows], color, blend=True, **kw)


def ring_of_stones(m, half, spring, rise, wide, deep, colors, count, seed=0, foot=0.0):
    """Rounded stones around an arch that faces -Y, a little uneven."""
    luck = Random(seed)
    line = [Vector((x, z)) for x, z in over_arch(half, spring, rise, z=foot, count=24)]
    lengths = [0.0, *itertools.accumulate((b - a).length for a, b in itertools.pairwise(line))]

    def at(far):
        i = max(k for k in range(len(line) - 1) if lengths[k] <= far + 1e-6)
        way = line[i + 1] - line[i]
        p = line[i] + way * ((far - lengths[i]) / way.length)
        return p, Vector((-way.y, way.x)).normalized()

    long = lengths[-1] / count
    for k in range(count):
        edge = [at(lengths[-1] * min(1, max(0, (k + share) / count))) for share in (0.03, 0.35, 0.65, 0.97)]
        out = wide * luck.uniform(0.9, 1.12)
        outline = [p for p, _ in edge[::-1]] + [p + way * out for p, way in edge]
        depth = deep * luck.uniform(0.85, 1.15)
        soft = min(0.2, 0.014 / min(wide, long))
        rounds = ((1, 0), (1, 0.75), (1 - 2 * soft, 1))
        stone(m, [tuple(p) for p in outline][::-1], depth, luck.choice(colors), rounds)


def ribbed(m, path, across, deep, color):
    """A square beam bent along points (x, z), `across` wide in their plane and `deep` toward the viewer."""
    points = [Vector(p) for p in path]
    rings = []
    for i, p in enumerate(points):
        way = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        side = Vector((-way.y, way.x)) * across / 2
        a, b = p - side, p + side
        rings.append([(a.x, -deep, a.y), (a.x, 0, a.y), (b.x, 0, b.y), (b.x, -deep, b.y)])
    m.loft(rings, color)


# --- floor and walls ---


def red_edge(y):
    """How far to the right the kitchen's red floor goes, from the front to the back."""
    line = ((-2.2, -2.4), (-1.3, -2.4), (-0.75, -2.0), (0.1, -1.72), (0.85, -1.8), (1.3, -1.5), (2.2, -1.5))
    for (y1, x1), (y2, x2) in itertools.pairwise(line):
        if y <= y2:
            return x1 + (x2 - x1) * (y - y1) / (y2 - y1)
    return line[-1][1]


def cut_small(outline, step=0.16):
    """The pieces of a flat outline that a grid cuts it into."""

    def halves(whole, axis, at):
        return clipped(whole, lambda p: p[axis] - at), clipped(whole, lambda p: at - p[axis])

    parts = [outline]
    for axis in (0, 1):
        first, last = (round(f(p[axis] for p in outline) / step) for f in (min, max))
        for at in (k * step for k in range(first, last + 1)):
            parts = [part for whole in parts for part in halves(whole, axis, at) if len(part) > 2]
    return parts


def ground(m):
    """Large tiles that lie diagonally, and the red floor of the kitchen."""
    with m.at(z=-0.1):
        m.box(W, D, 0.098, SEAM)
    side, tiles = 0.62, []
    half = side / math.sqrt(2)
    for i, j in itertools.product(range(-9, 10), repeat=2):
        x, y = (i + j) * half + 0.12, (i - j) * half - 0.1
        tile = [(x - half, y), (x, y - half), (x + half, y), (x, y + half)]
        for beyond in (lambda p: p[0] - W / 2, lambda p: -W / 2 - p[0], lambda p: p[1] - D / 2, lambda p: -D / 2 - p[1]):
            tile = clipped(tile, beyond) if tile else []
        if len(tile) < 3:
            continue
        is_light = (i + j) % 2 == 0
        group = LIGHT_TILES if is_light else DARK_TILES
        color = mixed(
            group[(i * 5 + j * 3) % 3], "#ffffff" if is_light else "#a9c8bd", 0.35 * max(0, 1 - math.hypot(x - 0.4, y - 0.3) / 1.9)
        )
        middle = Vector((sum(p[0] for p in tile), sum(p[1] for p in tile))) / len(tile)
        tile = [tuple(middle.lerp(Vector(p), 0.982)) for p in tile]
        # Near the front, tiles are only corners of tiles: cut small, or one dark corner would shade them whole.
        tiles += [([(*p, 0.004) for p in part], color) for part in (cut_small(tile) if y < -1.5 else [tile])]
    m.flakes(tiles)
    rows = [-D / 2 + D * k / 30 for k in range(31)]

    def terracotta(p):
        return mixed(
            mixed(KITCHEN_RED, KITCHEN_DARK, 1.6 * patchy(p.x, p.y, 0.8, 4) - 0.3),
            "#c98468",
            0.6 * max(0, 1 - math.hypot(p.x + 2.2, p.y - 0.4) / 0.9),
        )

    m.sheet([[(-W / 2 + (red_edge(y) + W / 2) * i / 9, y, 0.008) for i in range(10)] for y in rows], terracotta, blend=True)
    m.sheet([[(red_edge(y) + out, y, 0.0095) for out in (-0.008, 0.012)] for y in rows], SEAM)


def plaster(light=()):
    """The color of orange plaster at each point of a wall that faces -Y."""

    def color(p):
        shade = mixed(WALL, WALL_DARK, 1.5 * patchy(p.x, p.z * 0.6, 0.55, 2) - 0.45 + max(0, p.z - 1.45))
        near = sum(math.exp(-((p.x - x) ** 2 + (p.z - z) ** 2) / 0.22) for x, z in light)
        return mixed(shade, WALL_LIGHT, 0.85 * min(1, near))

    return color


def painted(m, x1, x2, low=0.5, high=H, light=()):
    """Orange plaster on a wall that faces -Y, in soft patches, lighter around places (x, z)."""
    across, up = max(1, round((x2 - x1) / 0.2)), max(1, round((high - low) / 0.2))
    rows = [[(x1 + (x2 - x1) * i / across, -0.006, low + (high - low) * k / up) for i in range(across + 1)] for k in range(up + 1)]
    m.sheet(rows, plaster(light), blend=True)


def dado(m, x1, x2, seed):
    """Rough grey stones along the foot of a wall that faces -Y, with a rail over them."""
    with m.at((x1 + x2) / 2):
        with m.at(0, -0.012, 0.1):  # before the plaster, which would show between them
            m.sheet([[(x, 0, z) for x in ((x1 - x2) / 2, (x2 - x1) / 2)] for z in (0, 0.4)], "#5f6168")
        outline = [(-(x2 - x1) / 2, 0.13), ((x2 - x1) / 2, 0.13), ((x2 - x1) / 2, 0.47), (-(x2 - x1) / 2, 0.47)]
        masonry(m, outline, 2, STONES, seed, depth=0.022, gap=0.016)
        study.moulding(m, x2 - x1, 0.0, 0.13, SKIRTING, 0.05)
        study.moulding(m, x2 - x1, 0.125, 0.025, SKIRTING_LIGHT, 0.06)
        study.moulding(m, x2 - x1, 0.465, 0.05, BEAM, 0.05)
        study.moulding(m, x2 - x1, 0.51, 0.018, BEAM_LIGHT, 0.06)


def post(m, x, low=0.0, high=H, wide=0.085):
    """A dark beam that stands before a wall that faces -Y."""
    with m.at(x, -0.035, low):
        m.box(wide, 0.07, high - low, shades(BEAM_LIGHT, BEAM), bevel=0.012)
        for side in (-0.22, 0.2):
            with m.at(side * wide, -0.0355, 0.02):
                m.box(0.004, 0.002, high - low - 0.06, BEAM_DARK)


def wall_top(m, x1, x2):
    """The beam under the ceiling, with the ends of others on it."""
    with m.at((x1 + x2) / 2):
        with m.at(0, -0.06, H - 0.2):
            m.box(x2 - x1, 0.12, 0.17, shades(BEAM_LIGHT, BEAM), bevel=0.014)
            with m.at(0, -0.062, 0.05):
                m.box(x2 - x1, 0.004, 0.005, BEAM_DARK)
        count = round((x2 - x1) / 0.8)
        for k in range(count):
            with m.at((k + 0.5) * (x2 - x1) / count - (x2 - x1) / 2, -0.09, H - 0.175):
                m.box(0.11, 0.2, 0.11, shades(BEAM_LIGHT, BEAM_DARK), bevel=0.014)


def shell(m):
    """The walls with their openings, stones, posts and beams."""
    x, half, spring, rise = KITCHEN
    way, wide, up, over = HATCH
    windows = [f.Window("back", DOOR + s * 1.02, 0.42, 0.44, 0.92, bars=(0, 0)) for s in (-1, 1)]
    openings = ((x - half, x + half, 0, spring + rise), (way - wide, way + wide, BELT[1] - 0.04, up + over))
    f.walls(
        m, WALL, OAK, door=(DOOR, 0.9, 1.15), step=0.14, windows=tuple(windows), openings=openings, skirting=0.004
    )  # `dado` has its own
    f.edging(m, BEAM_LIGHT, BEAM, SKIRTING)
    with m.at(0, D / 2):
        glow = [(-2.0, 1.2), (-1.25, 1.1)]
        ends = [-W / 2, way - wide, way + wide, x - half, x + half, windows[0].along - 0.22]
        for a, b in ((ends[0], ends[1]), (ends[2], ends[3]), (ends[4], ends[5])):
            painted(m, a, b, 0.1, H, glow)
        for low, high, a, b in (
            (spring + rise, H, ends[3], ends[4]),
            (up + over, H, ends[1], ends[2]),
            (0.1, BELT[1] - 0.04, ends[1], ends[2]),
        ):
            painted(m, a, b, low, high, glow)
        for s, window in zip((-1, 1), windows):  # over and under the windows, and over the door
            painted(m, window.along - 0.22, window.along + 0.22, 1.34, H)
            inner, outer = sorted((window.along - s * 0.22, DOOR + s * 0.45))
            painted(m, inner, outer, 0.1)
        painted(m, DOOR - 0.45, DOOR + 0.45, 1.15, H, [(DOOR, 1.6)])
        painted(m, windows[1].along + 0.22, W / 2, 0.1, H, [(1.5, 1.0)])
        for a, b, seed in ((-1.36, DOOR - 0.75, 3), (DOOR + 0.75, W / 2, 5)):
            dado(m, a, b, seed)
        for each in (-1.36, 1.55):
            post(m, each, 0.52)
        wall_top(m, -1.3, W / 2)
        for middle, wide, up, over in (KITCHEN, HATCH):  # the corners over round openings
            line = over_arch(wide, up, over, middle)
            for s, edge in ((-1, line[1:8]), (1, line[7:14])):
                with m.at(y=-0.006):
                    m.slab([(middle + s * wide, up + over + 0.001), *edge], f.WALL_THICK, plaster(glow), blend=True)
        back_room(m)
    with m.at(-W / 2, 0, turn=90):
        painted(m, -D / 2, D / 2, 0.5, H, [(-1.0, 1.1), (0.9, 1.3)])
        dado(m, -D / 2, -0.35, 7)
        dado(m, 0.75, D / 2, 8)
        for y in (-2.13, -0.32):
            post(m, y, 0.52)
        wall_top(m, -D / 2, 1.9)
    with m.at(W / 2, 0, turn=-90):
        painted(m, -D / 2, D / 2, 0.5, H, [(0.9, 1.15), (-1.0, 1.2)])
        dado(m, -D / 2, D / 2, 9)
        for y in (2.13, 1.02, -0.05):
            post(m, y, 0.52)
        wall_top(m, -D / 2, D / 2)


def back_room(m):
    """The kitchen, as far as it can be seen through its door and past the conveyor: warm and bright, with pans on a rail."""
    x1, x2, y1, y2, tall = -3.18, -1.42, f.WALL_THICK, BACK_ROOM, 1.2
    glow = {"material": "glow", "blend": True}

    def warm(p):
        far = math.hypot((p.x + 2.1) * 0.8, p.z - 0.75)
        return mixed("#fbeebb", "#e8bf52", far / 0.95)

    rows = [tall * k / 8 for k in range(9)]
    m.sheet([[(x1 + (x2 - x1) * i / 14, y2, z) for i in range(15)] for z in rows], warm, **glow)
    m.sheet([[(x1, y, z) for y in (y1, y2)] for z in rows], warm, **glow)
    m.sheet([[(x2, y, z) for y in (y2, y1)] for z in rows], warm, **glow)
    m.sheet([[(x, y, tall) for x in (x2, x1)] for y in (y1, y2)], lambda p: "#d9a94a", **glow)
    m.sheet(
        [[(x1 + (x2 - x1) * i / 8, y, 0.002) for i in range(9)] for y in (0, 0.4, y2)], lambda p: mixed("#e2b04a", "#f3d67e", p.y), **glow
    )
    # Between the conveyor and the door, through which one would see its end.
    for way in (1, -1):
        m.sheet([[(-2.58, y, z) for y in (y1, y2)[::way]] for z in rows], warm, **glow)
    # Its roof, for those who look over the wall from above.
    m.sheet([[(x, y, tall + 0.01) for x in (x1, x2)] for y in (y1, y2)], BEAM)
    m.tube([(x1 + 0.1, y2 - 0.07, 0.86), (x2 - 0.1, y2 - 0.07, 0.86)], 0.012, BRASS_DARK, sides=6)
    for k, r in enumerate((0.075, 0.06, 0.09, 0.065)):
        with m.at(-2.32 + 0.2 * k, y2 - 0.08, 0.72 - r):
            g.plate(m, r, ("#8d6a34", "#b98a3c")[k % 2], 0.03, material="glow")
            m.box(0.014, 0.012, 0.15 + r, "#6a4e22", material="glow")
    m.lamp(-2.0, 0.42, 0.95, "#ffdf90", 1.1, 1.3)


def vault(m):
    """The arch of light stone before the kitchen, from a pillar to the left wall, with its sign."""
    left, right, spring, rise = -3.12, -1.42, 0.92, 0.84
    middle, half = (left + right) / 2, (right - left) / 2
    path = [(right, 0.24), (right, 0.55)]
    path += [(middle + half * math.cos(a), spring + rise * math.sin(a)) for a in (math.pi * k / 26 for k in range(27))]
    path += [(left, 0.5), (left, 0.0)]

    def color(face):
        if face.normal.y < -0.6:
            return mixed(SAND, SAND_LIGHT, (face.calc_center_median().z - 0.7) / 0.9)
        return SAND_DARK if face.normal.z < 0.2 else SAND

    with m.at(0, D / 2 - 0.08):
        ribbed(m, path, 0.17, 0.2, color)
        with m.at(right, -0.1):
            m.box(0.25, 0.28, 0.2, SAND, bevel=0.012)
            with m.at(z=0.2):
                m.box(0.25, 0.28, 0.05, SAND_LIGHT, top=(0.7, 0.74))
    with m.at(KITCHEN[0] - 0.13, D / 2 - 0.02, 1.27):
        for r, y, tone in ((0.108, -0.012, "#5d6a12"), (0.094, -0.03, "#b9cc2c")):
            with m.at(0, y):
                m.slab([*ellipse(r, r, 12, 0.28, start=-90, end=90), *ellipse(r, r, 12, -0.28, start=90, end=270)], 0.03, tone)
        with m.at(0, -0.032):
            m.text("KITCHEN", 0.1, "#fdfbe8", depth=0.018, bold=0.03, width=0.6)


def entrance(m):
    """The frame of the double doors with a pillar on either side, a beam over them and a lamp, up two steps with brass rails."""
    with m.at(DOOR, D / 2):
        for wide, y, deep, z in ((1.62, -0.36, 0.72, 0.07), (1.5, -0.25, 0.5, 0.14)):
            with m.at(0, y):
                m.box(wide - 0.05, deep - 0.03, z - 0.02, OAK_DARK)
                with m.at(z=z - 0.025):
                    m.box(wide, deep, 0.025, shades("#c99a58", "#a2742f"), bevel=0.008)
                    for k in range(1, 6):
                        with m.at(-wide / 2 + wide * k / 6, 0, 0.0245):
                            m.box(0.005, deep - 0.02, 0.001, OAK_DARK)
        for s in (-1, 1):
            with m.at(s * 0.5, -0.03):
                m.box(0.1, 0.11, 1.2, shades(OAK_LIGHT, OAK), bevel=0.014)
            with m.at(s * 0.63, -0.14, 0.14):
                steel_pillar(m, 1.24)
            for y, z in ((-0.56, 0.07), (-0.33, 0.14)):
                with m.at(s * 0.68, y, z):
                    m.lathe([(0.03, 0), (0.03, 0.02), (0.014, 0.03), (0.014, 0.27)], BRASS, sides=10)
            m.tube(
                curve([(s * 0.68, -0.66, 0.28), (s * 0.68, -0.56, 0.34), (s * 0.68, -0.33, 0.42), (s * 0.68, -0.25, 0.43)], 9),
                0.024,
                brassy,
                sides=10,
            )
        with m.at(0, -0.045, 1.16):
            m.box(1.14, 0.13, 0.09, shades(OAK_LIGHT, OAK), bevel=0.014)
        with m.at(0, -0.12, 1.4):
            m.box(1.76, 0.27, 0.15, shades(BEAM_LIGHT, BEAM), bevel=0.02)
            for s in (-1, 1):
                with m.at(s * 0.66, -0.137, 0.045):
                    g.plate(m, 0.026, BRASS, 0.012)
                    with m.at(z=0.05):
                        g.plate(m, 0.026, BRASS, 0.012)
            for z in (0.045, 0.1):
                with m.at(0, -0.136, z):
                    m.box(1.7, 0.003, 0.004, BEAM_DARK)
        # The lamp hangs from the beam under the ceiling.
        m.tube([(0, -0.2, H - 0.1), (0, -0.28, 1.8)], 0.012, BRASS_DARK, sides=6)
        with m.at(0, -0.28, 1.68):
            m.lathe([(0, 0), (0.09, 0.015), (0.135, 0.05), (0.14, 0.07)], "#fff0a0", sides=20, material="glow")
            m.lathe(
                [(0.145, 0.06), (0.15, 0.07), (0.145, 0.085), (0.07, 0.105), (0.025, 0.14), (0, 0.14)],
                lambda face: "#fff0a0" if face.normal.z > 0.9 else brassy(face),
                sides=20,
            )
            m.lamp(0, 0, -0.03, "#ffd98a", 0.9, 1.0)
        with m.at(0, 0.04):  # the sill under the doors
            m.box(0.9, 0.08, 0.139, OAK_DARK)
        # Outside, far enough behind the doors that nobody comes out of the hills.
        m.sheet(
            [[(x, y, 0.139) for x in (-0.75, 0.0, 0.75)] for y in (0.08, 0.3, 0.6)],
            lambda p: mixed("#cfe3f2", "#f4fafd", p.y / 0.5),
            blend=True,
            material="glow",
        )
        for y, color, line in (
            (0.64, "#8fbfe0", ((-0.8, 0), (0.35, 0), (0.0, 0.38), (-0.3, 0.76), (-0.8, 0.4))),
            (0.62, "#9fcbe6", ((-0.25, 0), (0.8, 0), (0.8, 0.5), (0.45, 0.8), (0.1, 0.4))),
        ):
            with m.at(z=0.13):
                patch(m, line, color, y=y, thick=0.01, material="glow")


def brassy(face):
    up = face.normal.dot(Vector((-0.35, -0.55, 0.76)))
    return BRASS_LIGHT if up > 0.85 else BRASS_DARK if up < -0.3 else BRASS


def steel_pillar(m, h):
    """Grey, with three rings of red neon near its top."""
    r = 0.095

    def shine(p):
        side = p.x / r
        return mixed(mixed("#7b7d80", "#c4c6c4", max(0, 1 - abs(side + 0.35) * 1.6)), "#55575b", max(0, side * 1.1 - 0.2))

    m.lathe([(r, h * k / 4) for k in range(5)], shine, sides=24, blend=True)
    m.lathe([(r + 0.035, 0), (r + 0.035, 0.03), (r + 0.01, 0.06), (r, 0.075)], "#8b8d90", sides=20)
    with m.at(z=h - 0.05):
        m.lathe([(r, -0.03), (r + 0.03, 0), (r + 0.03, 0.05), (0, 0.05)], "#9a9c9e", sides=20)
    for z in (0.68, 0.755, 0.83):
        m.tube(
            [(x, y, h * z) for x, y in ellipse(r + 0.016, r + 0.016, 18)] + [(r + 0.016, 0, h * z)], 0.013, NEON, sides=5, material="glow"
        )
    m.lamp(0, -0.2, h * 0.76, "#ff5a40", 0.45, 0.4)


def valance(m, w):
    """A short dark curtain in scallops across the top of a window, on a brass rail, hanging from the origin."""
    m.tube([(-w / 2 - 0.05, 0, 0.012), (w / 2 + 0.05, 0, 0.012)], 0.011, BRASS, sides=8)
    count = 4
    for k in range(count):
        x, half = -w / 2 + (k + 0.5) * w / count, w / count / 2
        rows = []
        for t in range(9):
            u = 2 * t / 8 - 1
            low = -0.11 - 0.09 * math.sqrt(max(0, 1 - u * u))
            rows.append(
                [
                    (x + half * u, -0.02 - 0.03 * math.cos(u * math.pi / 2) * share, low * share if share else 0.03)
                    for share in (1, 0.66, 0.33, 0)
                ]
            )
        m.sheet(
            [[row[i] for row in rows] for i in range(4)],
            lambda p: mixed("#4f7f86", "#2b4a55", -p.z * 4 + 0.15 * math.sin(p.x * 90)),
            smooth=True,
            blend=True,
        )


# --- the kitchen ---


def ember(p):
    """How bright it is in an oven: most near its floor at the back."""
    return mixed("#ffc04a", "#7a2412", math.hypot(p.x * 1.3, p.z * 2.1, max(0, 0.3 - p.y) * 0.7) / 0.7)


def embers(m, half, first, deep, count, seed=0):
    """A bed of glowing coals, each on its own, from `first` to `deep` behind the origin."""
    luck = Random(seed)
    for k in range(count):
        with m.at(luck.uniform(-half, half), luck.uniform(first, deep), 0.012, turn=luck.uniform(0, 90), lean=luck.uniform(0, 60)):
            size = luck.uniform(0.028, 0.05)
            m.box(size, size * 0.9, size * 0.7, ("#ff8a2a", "#ffc24e", "#8c2a18", "#3c1a18", "#e2521c")[k % 5], material="glow")


def loose_bricks(m, places, seed=0):
    """Bricks (x, z) that show through the plaster of what faces -Y."""
    luck = Random(seed)
    for x, z in places:
        with m.at(x, 0.004, z, lean=luck.uniform(-3, 3)):
            m.box(luck.uniform(0.12, 0.15), 0.026, 0.058, luck.choice(BRICK_PALE), bevel=0.008)


def brick_oven(m):
    """The large oven, whose arched mouth faces -Y, with a curb of bricks before it. It is as deep as it looks."""
    left, right, deep, high = -0.5, 0.47, 0.57, 0.82
    foot = 0.34
    around_arch(m, left, right, high, 0.25, 0.17, 0.19, BRICK, foot=foot)
    m.sheet([[(left, y, z) for y in (deep, 0)] for z in (0, high)], BRICK_DARK)
    m.sheet([[(right, y, z) for y in (0, deep)] for z in (0, high)], BRICK_DARK)
    with m.at(z=foot):
        hollow(m, 0.25, 0.17, 0.19, 0.52, ember, material="glow")
        with m.at(0, 0.26):
            m.moving("embers", 0.2)
        embers(m, 0.2, 0.3, 0.48, 16, 2)
        for s in (-1, 1):  # and beside where the pizza lies
            with m.at(s * 0.18):
                embers(m, 0.035, 0.03, 0.4, 13, 3 + s)
        m.lamp(0, -0.12, 0.14, "#ff9a3e", 1.4, 1.2)
        with m.at(0, -0.02, -0.02):
            m.box(0.5, 0.06, 0.024, STEEL_DARK, bevel=0.006)
    ring_of_stones(m, 0.25, 0.51, 0.19, 0.08, 0.045, BRICK_PALE, 13, 1)
    with m.at(0, -0.012, 0):  # what is under its floor: an iron door for the ashes
        with m.at(z=0.08):
            m.box(0.36, 0.03, 0.23, "#6f6440", bevel=0.01)
            with m.at(0, -0.018, 0.03):
                m.box(0.28, 0.012, 0.16, "#8b7f52", bevel=0.008)
        m.tube([(-0.11, -0.03, 0.26), (-0.11, -0.065, 0.26), (0.11, -0.065, 0.26), (0.11, -0.03, 0.26)], 0.012, STEEL, sides=8)
    loose_bricks(m, ((-0.41, 0.62), (-0.42, 0.3), (-0.4, 0.17), (0.4, 0.7), (0.39, 0.22)), 1)
    with m.at(left, 0.28, turn=-90):
        loose_bricks(m, ((-0.14, 0.5), (0.08, 0.32), (-0.1, 0.16), (0.16, 0.56)), 2)
    x = left - 0.06
    while x < right:  # the curb
        with m.at(x + 0.075, -0.075, 0, turn=2 * math.sin(x * 40)):
            m.box(0.14, 0.13, 0.055, mixed(BRICK, "#d98a6c", 0.5 + 0.5 * math.sin(x * 31)), bevel=0.014)
        x += 0.147
    for y in (0.07, 0.217, 0.364, 0.51):
        with m.at(left - 0.06, y):
            m.box(0.11, 0.14, 0.055, mixed(BRICK, "#d98a6c", 0.5 + 0.5 * math.sin(y * 31)), bevel=0.014)
    with m.at(z=high):
        edge = [(left - 0.05, -0.05), (right + 0.03, -0.05), (right + 0.03, deep), (left - 0.05, deep)]
        m.loft(
            [[(x, y, z) for x, y in inset(edge, r)] for r, z in ((0.012, 0), (0, 0.012), (0, 0.045), (0.015, 0.062))],
            shades("#d08a70", "#a55d4b"),
        )


def sauce_tank(m):
    """Red, with a flame on its front and a brass band, over a brass funnel. It stands on that, about 0.85 high."""
    r = 0.235
    m.lathe([(0.1, 0), (0.115, 0.018), (0.115, 0.035), (0.085, 0.05), (0.09, 0.075), (0.065, 0.085), (0.045, 0.06)], brassy, sides=20)
    red = [
        (0.022, 0.05),
        (0.052, 0.17),
        (0.095, 0.175),
        (0.1, 0.225),
        (r - 0.03, 0.25),
        (r, 0.285),
        (r, 0.42),
        (r, 0.6),
        (r, 0.76),
        (r - 0.012, 0.8),
    ]

    def paint(p):
        side = math.atan2(p.x, -p.y)
        tone = mixed("#dd3a27", "#8e1f16", max(0, side * 0.75 - 0.05) + max(0, -side * 0.6 - 0.55))
        return mixed(tone, "#f2664a", max(0, 1 - abs(side + 0.3) * 4) * 0.7)

    m.lathe([*red, (r - 0.05, 0.835), (0, 0.85)], paint, sides=32, blend=True)

    def wrapped(rows, color, out):
        """What is on its front, given by rows (z, left, right)."""
        lines = []
        for z, a, b in rows:
            turns = [(a + (b - a) * k / 5) / r + 0.3 for k in range(6)]
            lines.append([((r + out) * math.sin(t), -(r + out) * math.cos(t), z) for t in turns])
        m.sheet(lines, color)

    wrapped(
        (
            (0.44, 0.03, 0.045),
            (0.49, 0.0, 0.055),
            (0.56, -0.03, 0.07),
            (0.63, -0.06, 0.085),
            (0.69, -0.075, 0.08),
            (0.73, -0.05, 0.05),
            (0.75, -0.01, 0.01),
        ),
        "#f08a1c",
        0.006,
    )
    wrapped(((0.49, -0.105, -0.095), (0.54, -0.1, -0.06), (0.6, -0.09, -0.04), (0.66, -0.08, -0.03)), "#f08a1c", 0.0055)
    wrapped(((0.48, 0.1, 0.108), (0.53, 0.075, 0.105), (0.6, 0.06, 0.095), (0.66, 0.05, 0.085)), "#f08a1c", 0.0055)
    wrapped(
        ((0.62, -0.035, -0.01), (0.655, -0.05, 0.05), (0.69, -0.05, 0.055), (0.72, -0.03, 0.03), (0.735, -0.005, 0.005)), "#ffc72c", 0.009
    )
    with m.at(z=0.335):
        m.lathe([(r, 0), (r + 0.018, 0.006), (r + 0.018, 0.085), (r, 0.091)], brassy, sides=32, open_ends=(True, True))
        for k in range(10):
            a = math.tau * k / 10
            with m.at((r + 0.018) * math.cos(a), (r + 0.018) * math.sin(a), 0.045):
                m.ball(0.015, BRASS_LIGHT, sides=8)
    for x, color in ((-0.09, "#7aa83a"), (0.02, "#2f9a78"), (0.11, "#7aa83a")):
        with m.at(x, 0.02, 0.82):
            m.lathe([(0.042, 0), (0.042, 0.035), (0.03, 0.045), (0.03, 0.07), (0, 0.07)], brassy, sides=12)
        m.tube(curve([(x, 0.02, 0.88), (x - 0.02, 0.03, 0.97), (x - 0.12, 0.06, 0.99), (x - 0.24, 0.1, 0.9)], 9), 0.02, color, sides=8)


def brass_dome(m):
    """A valve under a dome, as large as a bucket."""
    m.lathe(
        [
            (0.105, 0),
            (0.105, 0.03),
            (0.088, 0.035),
            (0.088, 0.12),
            (0.094, 0.125),
            (0.094, 0.14),
            (0.085, 0.145),
            (0.08, 0.2),
            (0.045, 0.24),
            (0, 0.25),
        ],
        brassy,
        sides=22,
    )


def conveyor(m, y1, y2):
    """From the kitchen to the back of the oven, on steel feet, with a wheel at the end of each roller. Its belt moves in the game."""
    x, z, wide = BELT
    with m.at(x, 0):
        m.loft(
            [[(s * (wide / 2 - 0.03), y, h) for s, h in ((-1, z - 0.07), (1, z - 0.07), (1, z), (-1, z))][::-1] for y in (y1, y2)],
            "#5e5c5b",
        )
        for s in (-1, 1):
            m.loft(
                [
                    [(s * (wide / 2 + a), y, h) for a, h in ((-0.03, z - 0.085), (0.0, z - 0.085), (0.0, z + 0.014), (-0.03, z + 0.014))][
                        ::-s
                    ]
                    for y in (y1, y2)
                ],
                shades("#8f8e8c", "#4b4a4b"),
            )
        count = round((y2 - y1) / 0.17)
        for k in range(count):
            with m.at(wide / 2, y1 + (k + 0.5) * (y2 - y1) / count, z - 0.035, lean=90):  # on the other side nobody sees them
                m.lathe([(0.036, 0), (0.036, 0.014), (0.026, 0.02), (0.014, 0.014), (0, 0.02)], "#b9aea6", sides=12)
        for y in (y1 + 0.35, 1.5, 2.05):
            for s in (-1, 1):
                with m.at(s * 0.09, y):
                    m.box(0.1, 0.13, 0.012, STEEL_LIGHT, bevel=0.004)
                    m.lathe([(0.03, 0.01), (0.03, 0.12), (0.021, 0.125), (0.021, z - 0.08)], "#8f979d", sides=12)


def curved_counter(m):
    """Steel on yellow tiles, with a wooden foot. Whoever cooks stands inside its bow."""
    n = 30
    angles = [math.radians(62 - 150 * k / n) for k in range(n + 1)]

    def band(rim, color):
        m.loft([[(r * math.cos(a), r * 1.15 * math.sin(a), z) for r, z in rim] for a in angles], color)

    band([(0.53, 0), (0.74, 0), (0.74, 0.31), (0.53, 0.31)], "#7a5a14")
    band([(0.51, 0), (0.78, 0), (0.78, 0.04), (0.765, 0.052), (0.51, 0.052)], shades(OAK_LIGHT, OAK))
    band(
        [(0.48, 0.312), (0.80, 0.312), (0.812, 0.32), (0.812, 0.352), (0.80, 0.36), (0.48, 0.36), (0.468, 0.35), (0.468, 0.32)],
        shades(STEEL, STEEL_DARK),
    )
    count = 26
    for k in range(count):
        a = math.radians(62 - 150 * (k + 0.5) / count)
        way = math.degrees(math.atan2(math.sin(a) / 1.15, math.cos(a)))
        with m.at(0.744 * math.cos(a), 0.744 * 1.15 * math.sin(a), 0.056, turn=way):
            m.box(0.022, 0.0735, 0.25, YELLOW[(k * 7) % 4], bevel=0.006)
    for a, s in ((62, 1), (-88, -1)):
        t = math.radians(a)
        for r in (0.58, 0.69):
            with m.at(r * math.cos(t), r * 1.15 * math.sin(t), 0.056, turn=a + 90 if s > 0 else a - 90), m.at(0.004 * s):
                m.box(0.02, 0.098, 0.25, YELLOW[0 if r < 0.6 else 2], bevel=0.006)
    # Light that lies on the steel.
    for a1, a2, r1, r2, color in (
        (40, 8, 0.5, 0.62, STEEL_LIGHT),
        (0, -22, 0.66, 0.78, "#cfd8dc"),
        (-40, -74, 0.52, 0.66, STEEL_LIGHT),
        (-62, -80, 0.7, 0.77, "#9aa4ac"),
    ):
        turns = [math.radians(a1 + (a2 - a1) * k / 10) for k in range(11)]
        soft = [math.sin(math.pi * k / 10) ** 0.5 for k in range(11)]
        m.sheet(
            [
                [
                    (
                        (r1 + (r2 - r1) * (0.5 + s * 0.5 * q)) * math.cos(a),
                        (r1 + (r2 - r1) * (0.5 + s * 0.5 * q)) * 1.15 * math.sin(a),
                        0.3612,
                    )
                    for a, q in zip(turns, soft)
                ]
                for s in (1, -1)
            ],
            color,
        )


def on_counter(angle, r=0.64):
    """A place on it."""
    a = math.radians(angle)
    return COUNTER[0] + r * math.cos(a), COUNTER[1] + r * 1.15 * math.sin(a), 0.36


def sundae(m, tint="#6fc4d6", cream="#f27ab8"):
    """In a tall glass with a foot, with a spoon in it."""
    m.lathe(
        [(0.036, 0), (0.034, 0.01), (0.01, 0.018), (0.01, 0.032), (0.026, 0.05), (0.034, 0.12), (0.04, 0.145)],
        tint,
        sides=12,
        open_ends=(False, True),
    )
    m.lathe([(0.033, 0.122), (0.036, 0.138), (0.02, 0.158), (0, 0.166)], cream, sides=10)
    with m.at(0.012, -0.012, 0.163):
        m.ball(0.011, "#d42a2a", sides=8)
    m.tube([(0.012, 0.012, 0.13), (0.035, 0.022, 0.215)], 0.005, STEEL_DARK, sides=5)


def pan_pizza(m, r=0.13, cut=False):
    """On a dark pan, with a thick crust, sauce, peppers and mushrooms, and a slice gone if it is `cut`."""
    m.lathe([(r * 0.9, 0), (r * 1.12, 0.012), (r * 1.08, 0.014), (r * 0.9, 0.006), (0, 0.006)], "#62666c", sides=22)
    first, last = (0.35, math.tau - 0.35) if cut else (0, math.tau)
    turns = [first + (last - first) * k / 22 - 2.2 for k in range(23)]
    m.sheet(
        [
            [(r * out * math.cos(a), r * out * math.sin(a), z) for a in turns]
            for out, z in ((0.99, 0.007), (1.0, 0.02), (0.93, 0.028), (0.84, 0.021))
        ],
        "#d99a4a",
        smooth=True,
    )
    m.sheet(
        [[(r * out * math.cos(a), r * out * math.sin(a), 0.0215 + 0.002 * math.sin(a * 7)) for a in turns] for out in (0.85, 0.5, 0.02)],
        "#c8431c",
    )
    luck = Random(round(r * 1000))
    for k in range(13):
        a, out = first + (last - first) * (k + 0.5) / 13 - 2.2, r * (0.3 + 0.42 * ((k * 5) % 3) / 2)
        with m.at(out * math.cos(a), out * math.sin(a), 0.023, turn=luck.uniform(0, 180)):
            if k % 3 == 0:
                m.cyl(0.013, 0.005, "#f0d8a8", sides=7)
            elif k % 3 == 1:
                m.tube([(-0.014, 0, 0.002), (0, 0.007, 0.004), (0.014, 0, 0.002)], 0.0035, "#4f9a34", sides=4)
            else:
                m.cyl(0.015, 0.004, "#e8a93c", sides=8)


def slice_of_pizza(m, r=0.13):
    """One slice, its tip on the origin and its crust toward +Y."""
    a = 0.42
    edge = [(math.sin(t) * r, math.cos(t) * r) for t in (a, a / 2, 0, -a / 2, -a)]
    m.loft([[(0, 0, z), *((x, y, z) for x, y in edge)] for z in (0, 0.012)], "#e0a552")
    m.loft([[(0, 0.01, z), *((x * 0.86, y * 0.86, z) for x, y in edge)] for z in (0.011, 0.015)], "#cf4c22")
    m.tube([(x * 0.95, y * 0.95, 0.013) for x, y in edge], 0.012, "#d99a4a", sides=6)
    for x, y in ((0.0, 0.05), (0.025, 0.085), (-0.022, 0.09)):
        with m.at(x * r / 0.13, y * r / 0.13, 0.015):
            m.cyl(0.013, 0.004, "#f0d8a8", sides=7)


def pepper_mill(m):
    m.lathe(
        [(0.045, 0), (0.047, 0.015), (0.03, 0.04), (0.028, 0.1), (0.04, 0.12), (0.03, 0.14), (0.04, 0.165), (0.034, 0.195), (0, 0.2)],
        "#8a5f35",
        sides=14,
    )
    with m.at(z=0.197):
        m.cyl(0.012, 0.012, STEEL, sides=8)


def salad_bowl(m, r=0.17):
    """Of wood, full of leaves and tomatoes, with two wooden spoons."""
    m.lathe(
        [(r * 0.5, 0), (r * 0.86, r * 0.34), (r, r * 0.78), (r * 0.92, r * 0.8), (r * 0.8, r * 0.5), (0, r * 0.44)],
        shades("#b8924a", "#93702c"),
        sides=22,
    )
    luck = Random(3)
    leaves = []
    for k in range(60):
        a, out = k * 2.4, r * 0.84 * math.sqrt((k + 0.5) / 60)
        x, y, z = out * math.cos(a), out * math.sin(a), r * (0.98 - 0.45 * (out / r) ** 2) + luck.uniform(-0.01, 0.012)
        size, turn, tip = luck.uniform(0.03, 0.05), luck.uniform(0, 6.28), luck.uniform(-0.6, 0.6)
        side = Vector((math.cos(turn), math.sin(turn), tip)) * size
        ahead = Vector((-math.sin(turn), math.cos(turn), luck.uniform(-0.5, 0.5))) * size
        p = Vector((x, y, z))
        leaves.append(
            ([p - side * 0.5, p - ahead * 0.4, p + side * 0.6, p + ahead], luck.choice(("#4f9a34", "#6fb544", "#3b7f2c", "#8ccb58")))
        )
    m.flakes(leaves)
    for k in range(6):
        a = k * 2.1 + 0.4
        with m.at(r * 0.5 * math.cos(a), r * 0.5 * math.sin(a), r * 0.92):
            m.ball(0.022, "#d8371f", sides=9)
    for s in (-1, 1):
        m.tube([(s * 0.03, 0.02, r * 0.85), (s * 0.19, 0.08, r * 1.5)], 0.014, "#c39a4e", sides=8)
        with m.at(s * 0.02, 0.016, r * 0.93, lean=s * 40):
            m.ball(0.036, "#c39a4e", scale=(1.2, 0.8, 0.5), sides=10)


def carton(m, w=0.36, seed=0):
    """A flat box with a slice printed on it and tape across."""
    m.box(w, w, 0.055, shades(("#c79a62", "#d3a970")[seed % 2], "#a87c46"), bevel=0.005)
    with m.at(z=0.0555):
        m.box(0.006, w * 0.96, 0.001, "#8d6536")
        with m.at(turn=6):
            m.box(w * 0.42, w * 0.36, 0.0015, "#efe8da")
            for k in range(4):
                with m.at(-0.034 + 0.02 * k, 0.012 * (k % 2), 0.0015, turn=60):
                    m.box(0.07, 0.013, 0.002, "#7c2c1e")


def kitchen(m):
    """All that belongs to it on this side of the wall."""
    with m.at(*OVEN, turn=90):
        brick_oven(m)
    top = 0.882
    with m.at(-2.93, 0.12, top):
        sauce_tank(m)
    with m.at(-2.78, -0.13, top):
        brass_dome(m)
    with m.at(-2.78, 0.52, top):
        m.box(0.22, 0.16, 0.014, STEEL_DARK, bevel=0.005)
        m.lathe([(0.045, 0.01), (0.045, 0.07), (0.036, 0.075), (0.036, 0.09)], "#7b838a", sides=14)
        m.tube(curve([(0, 0, 0.08), (0, 0, 0.18), (-0.05, -0.02, 0.21), (-0.16, -0.05, 0.21)], 9), 0.026, "#8f979d", sides=10)
    for z in (0.42, 1.25):  # what holds the tank to the wall
        m.tube([(-3.2, 0.12, top + 0.3 if z < 1 else 1.5), (-3.08, 0.12, top + 0.3 if z < 1 else 1.5)], 0.025, BRASS_DARK, sides=8)
    conveyor(m, 0.6, D / 2 + BACK_ROOM)
    with m.at(HATCH[0], D / 2 - 0.005, BELT[1] - 0.04):
        ring_of_stones(m, HATCH[1], HATCH[2] - BELT[1] + 0.04, HATCH[3], 0.075, 0.06, BRICK_PALE, 11, 5)
    with m.at(KITCHEN[0], D / 2 - 0.01):
        line = over_arch(KITCHEN[1] + 0.025, KITCHEN[2], KITCHEN[3] + 0.025, count=20)
        m.tube([(x, 0, z) for x, z in line], 0.03, shiny_wood, sides=8)
    with m.at(*COUNTER):
        curved_counter(m)
    with m.at(-2.14, 0.25):
        m.box(0.36, 0.42, PLATFORM - 0.02, OAK_DARK, bevel=0.01)
        for y in (-0.14, 0, 0.14):
            with m.at(0, y, PLATFORM - 0.02):
                m.box(0.38, 0.13, 0.02, OAK_LIGHT, bevel=0.005)
        m.spot("cook", 0.02, 0, PLATFORM, turn=90)
    # On the counter: the till, a menu with a sundae on it, and what the cook needs.
    x, y, z = on_counter(-36)
    with m.at(x, y, z, turn=60):
        g.till(m, "#6d6790")
    x, y, z = on_counter(-60, 0.66)
    with m.at(x, y, z, turn=20):
        m.box(0.17, 0.12, 0.003, "#9fe0b8")
        for k in range(5):
            with m.at(-0.055 + 0.026 * k, 0.01 * (k % 2), 0.003):
                m.box(0.006, 0.07 - 0.02 * (k % 3), 0.001, "#2c6b58")
        with m.at(0.02, 0.0, 0.003):
            sundae(m)
    with m.at(-1.77, 0.05, 0.36):  # sauce
        m.lathe(
            [(0.05, 0), (0.062, 0.02), (0.06, 0.07), (0.066, 0.075), (0.056, 0.075), (0.053, 0.055), (0, 0.055)],
            shades(STEEL_LIGHT, STEEL),
            sides=16,
        )
        with m.at(z=0.0555):
            m.cyl(0.052, 0.002, "#b5301c", sides=14)
    with m.at(-1.83, -0.1, 0.36):  # balls of dough under a cloth of flour
        m.lathe([(0.045, 0), (0.078, 0.05), (0.071, 0.052), (0.045, 0.02), (0, 0.018)], shades("#f1ede2", "#c9c4b6"), sides=16)
        for a in (0.5, 2.6, 4.7):
            with m.at(0.03 * math.cos(a), 0.03 * math.sin(a), 0.042):
                m.ball(0.03, "#ecdcb4", scale=(1, 1, 0.8), sides=10)
    for y in (0.62, 0.2):
        with m.at(-1.27, y, scale=1.2):
            diner_stool(m)
    with m.at(-1.93, -0.88, scale=1.2):
        diner_stool(m)
    front_counters(m)
    # On the wall: a shelf of jars, a board with what there is today, and pans.
    with m.at(-W / 2, -1.12, 1.02, turn=90):
        d.wall_shelf(m, 0.9, ("#d9382c", "#79c257", "#e8b424", "#f4efe0"))
    with m.at(-W / 2, -1.62, 1.3, turn=90):
        menu_board(m)
    with m.at(-W / 2 + 0.02, -0.75, 1.5, turn=90):
        m.tube([(-0.36, -0.06, 0), (0.36, -0.06, 0)], 0.012, BRASS, sides=8)
        for k, r in enumerate((0.09, 0.07, 0.1, 0.065)):
            with m.at(-0.27 + 0.18 * k, -0.06, -0.12 - r):
                g.plate(m, r, ("#4e5259", "#b9763c", "#3f434a", "#c98548")[k], 0.028, sides=20)
                with m.at(0, -0.03):
                    g.plate(m, r * 0.82, ("#6b7078", "#d99a5a", "#5b6068", "#e2a868")[k], 0.002, sides=20)
                m.box(0.016, 0.012, r + 0.12, "#5b6068", bevel=0.003)


def shiny_wood(face):
    return OAK_LIGHT if face.normal.z > 0.3 or face.normal.y < -0.7 else OAK


def diner_stool(m):
    """A thick orange seat with a button on a round steel foot."""
    m.lathe(
        [(0.085, 0), (0.08, 0.016), (0.035, 0.03), (0.026, 0.045), (0.026, 0.075), (0.05, 0.085)], shades("#a8a39c", "#77736e"), sides=18
    )
    with m.at(z=0.086):
        m.ring(0.113, 0.012, "#a39d95")
    m.lathe(
        [(0.112, 0.105), (0.122, 0.12), (0.122, 0.15), (0.11, 0.168), (0.07, 0.176), (0.012, 0.17), (0, 0.168)],
        shades("#f5883a", "#bf5522"),
        sides=24,
    )
    with m.at(z=0.169):
        m.ball(0.013, "#8a3712", scale=(1, 1, 0.5), sides=8)


def front_counters(m):
    """At the left front: a steel table with a pepper mill, the round end of a counter with salad on it, and boxes to take away."""
    with m.at(-2.93, -0.78):
        for x, y in ((-0.17, -0.3), (0.17, -0.3), (-0.17, 0.3), (0.17, 0.3)):
            with m.at(x, y):
                m.box(0.09, 0.09, 0.014, STEEL_LIGHT, bevel=0.004)
                m.lathe([(0.028, 0.01), (0.028, 0.08), (0.02, 0.085), (0.02, 0.26), (0.028, 0.265), (0.028, 0.33)], "#9aa2a8", sides=12)
        with m.at(z=0.12):
            m.box(0.4, 0.68, 0.016, STEEL, bevel=0.005)
        with m.at(z=0.325):
            m.box(0.5, 0.76, 0.035, shades(STEEL, STEEL_DARK), bevel=0.01)
        with m.at(0.1, 0.26, 0.36):
            pepper_mill(m)
        with m.at(-0.03, 0.0, 0.36, turn=40):
            m.box(0.3, 0.2, 0.02, "#c99a58", bevel=0.006)
            for k in range(4):
                with m.at(-0.08 + 0.05 * k, 0.02 * (k % 2), 0.02):
                    m.ball(0.024, ("#d8371f", "#e8b424")[k % 2], scale=(1, 1, 0.9), sides=10)
            m.tube([(0.03, -0.07, 0.026), (0.12, -0.06, 0.026)], 0.009, "#5a3a22", sides=6)
        with m.at(-0.08, -0.26, 0.36):
            m.lathe([(0.06, 0), (0.066, 0.01), (0.066, 0.13), (0.05, 0.145), (0, 0.15)], "#efe6d2", sides=16)
            with m.at(z=0.15):
                m.ball(0.014, OAK_DARK, sides=8)
        for z, y, r in ((0.137, -0.15, 0.09), (0.137, 0.14, 0.11)):
            with m.at(0, y, z):
                m.lathe([(r * 0.7, 0), (r, 0.07), (r * 0.93, 0.07), (r * 0.6, 0.02), (0, 0.02)], shades(STEEL_LIGHT, "#8f979d"), sides=16)
    # Its round end reaches out into the room.
    ends = [
        (-3.2, -1.3),
        (-3.2, -1.72),
        *[(-2.78 + 0.26 * math.cos(a), -1.51 + 0.21 * math.sin(a)) for a in (math.radians(t) for t in range(-90, 91, 15))],
    ]
    m.loft([[(x, y, z) for x, y in inset(ends, 0.03)] for z in (0, 0.31)], "#7a5a14")
    m.loft([[(x, y, z) for x, y in inset(ends, 0.005)] for z in (0, 0.045)], shades(OAK_LIGHT, OAK))
    m.loft(
        [[(x, y, z) for x, y in inset(ends, r)] for r, z in ((-0.015, 0.31), (-0.025, 0.32), (-0.025, 0.35), (-0.015, 0.36))],
        shades(STEEL, STEEL_DARK),
    )
    face = inset(ends, 0.022)
    k = 0
    for a, b in itertools.pairwise(face[1:]):
        a, b = Vector(a), Vector(b)
        count = max(1, round((b - a).length / 0.078))
        for i in range(count):
            p = a.lerp(b, (i + 0.5) / count)
            with m.at(p.x, p.y, 0.05, turn=math.degrees(math.atan2(b.y - a.y, b.x - a.x))):
                m.box((b - a).length / count - 0.004, 0.018, 0.25, YELLOW[(k * 7) % 4], bevel=0.004)
            k += 1
    with m.at(-2.82, -1.51, 0.36):
        salad_bowl(m)
    with m.at(-3.08, -1.4, 0.36):
        m.lathe([(0.03, 0), (0.055, 0.045), (0.047, 0.047), (0.03, 0.02), (0, 0.02)], "#a87c3e", sides=14)
        with m.at(z=0.036):
            m.cyl(0.044, 0.002, "#f3ead2", sides=12)
    for k, (x, y, turn) in enumerate(((-2.92, -1.98, 4), (-2.9, -1.97, -5), (-2.93, -1.98, 9))):
        with m.at(x, y, 0.057 * k, turn=turn):
            carton(m, 0.38, k)


def menu_board(m):
    """A slate in a wooden frame with a pizza and prices in chalk."""
    f.frame(m, 0.52, 0.62, OAK, "#33403c")
    with m.at(0, -0.047):
        with m.at(z=0.2):
            m.text("TODAY", 0.055, "#f4efe0", depth=0.002, bold=0.01)
        with m.at(0, 0, 0.05):
            m.tube([(x, 0, z) for x, z in [*ellipse(0.095, 0.085, 20), (0.095, 0)]], 0.004, "#f3c55a", sides=4)
            for a in range(0, 180, 60):
                t = math.radians(a)
                m.tube(
                    [(-0.09 * math.cos(t), 0, -0.08 * math.sin(t)), (0.09 * math.cos(t), 0, 0.08 * math.sin(t))], 0.003, "#f3c55a", sides=4
                )
            for a in range(30, 390, 60):
                with m.at(0.055 * math.cos(math.radians(a)), 0, 0.05 * math.sin(math.radians(a))):
                    g.plate(m, 0.012, "#e2684e", 0.002, sides=8)
        for k in range(3):
            for x, wide in ((-0.06, 0.2 - 0.04 * (k % 2)), (0.16, 0.05)):
                with m.at(x, 0, -0.1 - 0.055 * k):
                    m.box(wide, 0.002, 0.009, ("#f4efe0", "#a9d8c4")[k % 2])


# --- by the front door ---


def host_desk(m):
    """A small grey-green desk with a slanted wooden top, and a lamp on it. It faces -Y."""
    m.box(0.42, 0.3, 0.09, "#b9babb", bevel=0.01)
    with m.at(z=0.085):
        m.box(0.36, 0.25, 0.24, shades("#98a088", "#7f886f"), bevel=0.012)
        with m.at(0, -0.127, 0.03):
            m.box(0.28, 0.01, 0.17, "#6f785f", bevel=0.006)
    m.loft(
        [[(x, y, z + dz) for y, z in ((-0.17, 0.32), (0.17, 0.37), (0.17, 0.4), (-0.17, 0.35))] for x, dz in ((-0.24, 0), (0.24, 0))],
        shades(OAK_LIGHT, OAK_DARK),
    )
    with m.at(-0.08, -0.03, 0.368, tilt=8.4):
        m.box(0.16, 0.2, 0.012, "#7a2c2a", bevel=0.003)
        m.box(0.148, 0.188, 0.016, "#f7f1e0")
        for k in range(4):
            with m.at(0, 0.06 - 0.035 * k, 0.016):
                m.box(0.11 - 0.02 * (k % 2), 0.006, 0.001, "#7b8794")
    with m.at(0.15, 0.09, 0.385):
        m.lathe([(0.045, 0), (0.045, 0.012), (0.012, 0.02), (0, 0.02)], "#8a7d86", sides=14)
        m.tube([(0, 0, 0.015), (0.04, 0.0, 0.12), (-0.03, -0.01, 0.23)], 0.008, "#8a7d86", sides=6)
        with m.at(-0.045, -0.02, 0.2, lean=-28, tilt=10):
            m.lathe([(0.062, 0), (0.05, 0.04), (0.022, 0.065), (0.018, 0.09), (0, 0.092)], shades("#a59aa2", "#74686f"), sides=16)
            with m.at(z=0.0):
                m.ball(0.034, "#fff09a", sides=10, material="glow")
            m.lamp(0, 0, -0.02, "#ffe08a", 0.8, 0.5)


def cup_shelf(m):
    """Two short shelves: a cup for the best one, and a cap."""
    for z in (0.93, 0.68):
        with m.at(0, -0.075, z):
            m.box(0.27, 0.15, 0.03, shades(OAK_LIGHT, OAK), bevel=0.007)
        for s in (-1, 1):
            with m.at(s * 0.09, -0.03, z - 0.05):
                m.box(0.018, 0.06, 0.05, OAK_DARK, top=(1, 1))
    with m.at(0, -0.075, 0.96):
        m.lathe(
            [
                (0.052, 0),
                (0.05, 0.015),
                (0.02, 0.028),
                (0.014, 0.06),
                (0.03, 0.075),
                (0.066, 0.12),
                (0.074, 0.19),
                (0.066, 0.19),
                (0.05, 0.14),
                (0, 0.12),
            ],
            brassy,
            sides=18,
        )
        for s in (-1, 1):
            m.tube(
                curve([(s * 0.07, 0, 0.175), (s * 0.112, 0, 0.17), (s * 0.105, 0, 0.12), (s * 0.055, 0, 0.105)], 9), 0.008, BRASS, sides=6
            )
        with m.at(0, -0.072, 0.145):
            m.text("1", 0.06, BRASS_DARK, depth=0.006, bold=0.02)
    with m.at(0.01, -0.07, 0.71):
        m.lathe(
            [(0.062, 0), (0.062, 0.02), (0.05, 0.055), (0.02, 0.072), (0, 0.074)],
            lambda face: CREAM if abs(face.calc_center_median().x) < 0.026 else RED,
            sides=16,
        )
        with m.at(0.035, -0.055, 0.004, turn=20):
            m.box(0.075, 0.07, 0.01, RED_DARK, bevel=0.004)


def arrow_sign(m):
    """Green in a pale frame, with a pizza box on it, pointing to the oven. It hangs from two rods."""
    shape = [(-0.27, -0.13), (0.08, -0.13), (0.08, -0.19), (0.3, 0.0), (0.08, 0.19), (0.08, 0.13), (-0.27, 0.13)]
    for s in (-0.17, 0.02):
        m.tube([(s, 0.02, 0.12), (s, 0.02, 0.4)], 0.011, "#8f979d", sides=8)
        with m.at(s, 0.02, 0.385):
            m.lathe([(0.03, 0), (0.03, 0.012), (0, 0.016)], BRASS, sides=12)
    m.slab(shape, 0.04, "#c7a68a")
    m.tube([(x, -0.004, z) for x, z in [*shape, shape[0]]], 0.014, "#dcc0a4", sides=6)
    board = [(-0.249, -0.109), (0.101, -0.109), (0.101, -0.144), (0.268, 0.0), (0.101, 0.144), (0.101, 0.109), (-0.249, 0.109)]
    patch(m, board, "#80ae67", y=-0.001, thick=0.008)
    with m.at(-0.045, -0.012, -0.055, lean=4):  # an open box with a pizza in it
        for points, color, out in (
            ([(-0.1, 0.0), (0.1, 0.0), (0.085, 0.06), (-0.085, 0.06)], "#f7dc7a", 0.002),
            ([(-0.085, 0.06), (0.085, 0.06), (0.1, 0.13), (-0.1, 0.13)], "#e6bf4e", 0.002),
            ([(x, 0.031 + z) for x, z in ellipse(0.062, 0.019, 16)], "#c8431c", 0.005),
        ):
            patch(m, points, color, y=-out, thick=0.004)
        m.tube([(-0.1, -0.006, 0.0), (0.1, -0.006, 0.0)], 0.006, "#fff0a8", sides=5)


# --- the second oven ---


def grill_oven(m):
    """Low and round, with a wide mouth full of embers behind a grille, and a hearth of flat stones. It faces -Y."""
    half, deep, high = 0.46, 0.5, 0.6
    mouth = (0.31, 0.12, 0.17)
    foot = 0.2

    def outline(grow, z):
        return [
            (
                math.copysign(abs(math.cos(a)) ** 0.6, math.cos(a)) * (half + grow),
                0.25 + math.copysign(abs(math.sin(a)) ** 0.6, math.sin(a)) * (deep / 2 + grow),
                z,
            )
            for a in (math.tau * (k + 0.5) / 28 for k in range(28))
        ]

    around_arch(m, -0.4, 0.4, 0.5, *mouth, BRICK, foot=foot)
    sides = [p for p in outline(0, 0) if not (p[1] < 0.08 and abs(p[0]) < 0.42)]
    sides.sort(key=lambda p: math.atan2(p[0], p[1] - 0.25))
    ring = [(-0.4, 0.0), *((x, y) for x, y, _ in sides), (0.4, 0.0)]
    m.sheet([[(x, y, z) for x, y in ring[::-1]] for z in (0, 0.5)], BRICK)
    m.flakes([([(x, y, 0.4995) for x, y in ring[::-1]], BRICK)])  # closed under its top, which is rounder
    m.loft(
        [outline(g, z) for g, z in ((0.0, 0.5), (0.03, 0.515), (0.03, 0.54), (-0.03, high), (-0.12, high + 0.03))],
        shades("#cd8a72", "#a86150"),
    )
    with m.at(z=foot):
        hollow(m, *mouth, 0.44, ember, material="glow")
        embers(m, 0.27, 0.02, 0.4, 40, 6)
        m.lamp(0, -0.12, 0.08, "#ff8c30", 1.1, 1.0)
        m.moving("embers", 0.27)
        for k in range(-7, 8):  # the grille, aslant from the front of its floor up to its back
            for way in (-1, 1):
                ends = [(k * 0.052, 0.03), (k * 0.052 + way * 0.3, 0.4)]
                a, b = ends
                lo, hi = (max(0, min(1, t)) for t in sorted(((-0.27 - a[0]) / (b[0] - a[0]), (0.27 - a[0]) / (b[0] - a[0]))))
                if hi - lo < 0.05:
                    continue
                line = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0.065 + 0.08 * t) for t in (lo, hi)]
                m.tube(line, 0.0055, "#26181a", sides=4)
    ring_of_stones(m, mouth[0], mouth[1], mouth[2], 0.06, 0.04, BRICK_PALE, 13, 2, foot)
    with m.at(0, -0.05, foot - 0.05):
        m.box(0.76, 0.14, 0.05, shades("#dc9a86", "#b5705c"), bevel=0.014)
        with m.at(0, -0.075, 0.0):  # a vent
            m.ball(0.06, STEEL, scale=(1.2, 0.5, 0.55), sides=12)
            for x in (-0.04, -0.02, 0, 0.02, 0.04):
                with m.at(x, -0.026, -0.012):
                    m.box(0.007, 0.012, 0.03, "#4a4f56")
    with m.at(0, -0.16):
        m.box(0.94, 0.26, 0.03, OAK, bevel=0.01)
    masonry_floor = [(-0.45, -0.28), (0.45, -0.28), (0.45, -0.04), (-0.45, -0.04)]
    lying(m, masonry_floor, 0.036, "#6f6a5c", 0.004)
    with m.at(0, 0, 0.036, tilt=-90):
        masonry(m, [(x, y) for x, y in masonry_floor], 2, ("#c2b48e", "#ab9f7e", "#d2c59f"), 4, depth=0.008, gap=0.014)
    loose_bricks(m, ((-0.33, 0.12), (0.34, 0.1), (0.05, 0.09)), 4)
    with m.at(half - 0.02, 0.2, turn=78):
        loose_bricks(m, ((0.0, 0.36), (0.06, 0.29), (-0.08, 0.16)), 5)


def slice_tank(m):
    """A glass jar full of slices of pizza, with a golden foot, a band and a round sign on it. It stands on the origin."""
    r = 0.27
    for k in range(18):
        a = math.tau * (k + 0.5) / 18
        with m.at(r * 1.06 * math.sin(a), -r * 1.06 * math.cos(a), 0, turn=math.degrees(a)):
            m.box(0.097, 0.05, 0.06, (BRASS_LIGHT, BRASS, "#d6ae44")[k * 5 % 3], bevel=0.007)
    m.cyl(r * 1.04, 0.03, "#5fa58c", sides=24)
    luck = Random(8)
    for k in range(20):
        a, out = k * 2.4, 0.17 * math.sqrt((k % 7) / 7)
        with (
            m.at(out * math.cos(a), out * math.sin(a), 0.05 + 0.06 * (k // 5), turn=luck.uniform(0, 360), tilt=luck.uniform(-25, 40)),
            m.at(0, -0.06),
        ):
            slice_of_pizza(m, 0.16)
    m.lathe(
        [(r, 0.05), (r, 0.2), (r, 0.42), (r * 1.03, 0.45), (r * 0.98, 0.52), (r * 0.75, 0.59), (r * 0.4, 0.625), (0, 0.635)],
        "#7fd0b4",
        sides=28,
        material="glass",
        open_ends=(True, False),
    )
    for z, thick, color in ((0.352, 0.05, brassy), (0.44, 0.02, "#a8e6d2")):
        g.hoop(m, [(r, z), (r + 0.016, z + 0.004), (r + 0.016, z + thick), (r, z + thick + 0.004)], color, sides=28)
    m.tube([(x, y, 0.655) for x, y in ellipse(0.06, 0.035, 12)] + [(0.06, 0, 0.655)], 0.02, "#a8e6d2", sides=8)
    for x, z1, z2 in ((-0.6, 0.1, 0.33), (-0.42, 0.12, 0.2)):  # light on the glass
        a = [x, x + 0.14]
        m.sheet([[((r + 0.004) * math.sin(t), -(r + 0.004) * math.cos(t), z) for t in a] for z in (z1, z2)], "#d8fff0", material="glass")
    with m.at(0, -r - 0.012, 0.385, scale=1.2):  # our sign: a slice before the rays of the sun
        for s in (-1, 1):
            with m.at(s * 0.135, 0.02):
                m.box(0.05, 0.05, 0.07, STEEL_LIGHT, bevel=0.012)
        with m.at(0, 0.02):
            g.plate(m, 0.128, BRASS_DARK, 0.035, sides=28)
        m.tube([(x, -0.018, z) for x, z in [*ellipse(0.12, 0.12, 28), (0.12, 0)]], 0.017, BRASS_LIGHT, sides=8)
        for k in range(12):
            a1, a2 = math.tau * k / 12, math.tau * (k + 1) / 12
            patch(
                m,
                [(0, 0), (0.108 * math.cos(a1), 0.108 * math.sin(a1)), (0.108 * math.cos(a2), 0.108 * math.sin(a2))],
                ("#b7a892", "#d6c9b2")[k % 2],
                y=-0.016,
                thick=0.003,
            )
        with m.at(0, -0.024, -0.072, tilt=90):
            slice_of_pizza(m, 0.135)


def brass_chimney(m):
    """A little brass pipe with a pointed roof and a hatch."""
    m.tube(curve([(0.08, 0, -0.1), (0.02, 0, -0.08), (0, 0, 0), (0, 0, 0.05)], 7), 0.025, brassy, sides=8)
    m.lathe([(0.05, 0.03), (0.055, 0.04), (0.055, 0.2), (0.045, 0.21)], brassy, sides=14)
    m.lathe([(0.088, 0.2), (0.085, 0.21), (0.0, 0.3)], brassy, sides=14)
    with m.at(0, -0.054, 0.14):
        g.plate(m, 0.022, "#3c2c10", 0.004)
    with m.at(0, -0.06, 0.1):
        m.ball(0.026, "#f2e2a0", scale=(1, 1, 0.35), sides=8)


def target_mat(m):
    """A round mat like a target, on a pale one with a fringe like fir twigs."""
    for grow, z, color in ((1.0, 0.012, "#c7a284"), (0.93, 0.022, "#cfc8c8")):
        edge = [
            (0.27 * grow * (1 + (0.07 if k % 2 else -0.02)) * math.cos(a), 0.23 * grow * (1 + (0.07 if k % 2 else -0.02)) * math.sin(a))
            for k, a in enumerate(math.tau * k / 44 for k in range(44))
        ]
        lying(m, edge, z, color, 0.012)
    for k, (r, color) in enumerate(((0.185, "#1f7a34"), (0.148, "#d8d2d2"), (0.112, "#2c8f42"), (0.075, "#d8d2d2"), (0.036, "#1f7a34"))):
        lying(m, ellipse(r, r * 0.86, 28), 0.0235 + 0.0012 * k, color)


# --- the stage ---


def stage(m):
    """Round, of light boards in rings, with a step before it."""
    _, _, r, h = STAGE
    limit = W / 2 - 0.01 - STAGE[0]

    def ring(size, z, a1=0.0, a2=360.0, count=48):
        return [(min(limit, x), y, z) for x, y in ellipse(size, size, count, start=a1, end=a2)]

    m.loft([ring(r - 0.02, 0), ring(r - 0.02, h - 0.03)], "#7d4a26")
    for k in range(36):  # the boards of its side
        a = math.tau * k / 36
        x, y = (r - 0.012) * math.cos(a), (r - 0.012) * math.sin(a)
        if x < limit:
            with m.at(x, y, 0.006, turn=math.degrees(a)):
                m.box(0.02, 0.156, h - 0.04, ("#a0622e", "#8f5526", "#b0713a")[k * 5 % 3], bevel=0.004)

    def boards(p):
        far = math.hypot(p.x, p.y)
        tone = mixed("#e3b48c", "#d2a077", patchy(p.x, p.y, 0.4, 6))
        return mixed(tone, "#f4cfa8", max(0, 1 - math.hypot(p.x + 0.25, p.y + 0.2) / 0.5) * 0.7) if far < r - 0.07 else "#edc49c"

    m.loft([ring(r + 0.012, h - 0.03), ring(r + 0.012, h - 0.006)], "#c58c56", open_ends=(False, True))
    turns = range(49)
    sizes = [r + 0.012, r - 0.05, r - 0.075, 0.7, 0.5, 0.3, 0.12, 0.001]
    rows = [
        [(min(limit, s * math.cos(math.tau * k / 48)), s * math.sin(math.tau * k / 48), h - 0.006 if s > r else h) for k in turns]
        for s in sizes
    ]
    m.sheet(rows, boards, blend=True)
    for y in range(-7, 8):  # seams between them
        way = math.sqrt(max(0, (r - 0.07) ** 2 - (y * 0.118) ** 2))
        m.sheet(
            [
                [(-way, y * 0.118 - 0.003, h + 0.0012), (min(limit, way), y * 0.118 - 0.003, h + 0.0012)],
                [(-way, y * 0.118 + 0.003, h + 0.0012), (min(limit, way), y * 0.118 + 0.003, h + 0.0012)],
            ],
            "#b98a62",
        )
    out = r + 0.2
    step = [*ellipse(out, out, 13, start=228, end=276), *ellipse(r - 0.03, r - 0.03, 13, start=228, end=276)[::-1]]
    m.loft([[(x, y, z) for x, y in step] for z in (0, 0.05)], "#8f5526")
    m.loft([[(x, y, z) for x, y in inset(step, g)] for g, z in ((-0.012, 0.05), (-0.012, 0.066), (0, 0.072))], shades("#dfae84", "#b67c48"))


def upright_piano(m):
    """Dark, with keys toward -Y, a stand with notes, golden leaves and pedals. It is 0.92 wide and 0.7 high."""
    dark, side, light = "#4a3e40", "#5c4d4e", "#7d6a69"
    with m.at(0, 0.02):
        m.box(0.86, 0.26, 0.64, shades(light, side), bevel=0.012)
    with m.at(0, 0.0, 0.64):
        m.box(0.93, 0.33, 0.035, shades("#8d7a78", dark), bevel=0.012)
        with m.at(0, 0.02, 0.032):
            m.box(0.88, 0.27, 0.014, shades("#7b6968", dark), bevel=0.005)
    with m.at(0, -0.115, 0.4):  # the panel over the keys, in a frame
        m.box(0.78, 0.02, 0.21, light, bevel=0.008)
        with m.at(0, -0.012, 0.018):
            m.box(0.7, 0.012, 0.17, "#6b5a58", bevel=0.006)
        for s in (-1, 1):  # golden leaves around a note
            for k in range(3):
                with m.at(s * (0.2 + 0.04 * k), -0.02, 0.1 + 0.012 * (k % 2), lean=s * (50 + 25 * k)):
                    m.ball(0.024, BRASS, scale=(0.45, 0.2, 1), sides=8)
    with m.at(0, -0.17, 0.42, tilt=-10):  # notes on their stand
        m.box(0.34, 0.012, 0.012, BRASS)
        for s in (-1, 1):
            with m.at(s * 0.072, 0.004, 0.01, turn=-s * 7):
                m.box(0.14, 0.006, 0.17, "#f8f2e0")
                for k in range(4):
                    with m.at(0, -0.004, 0.03 + 0.034 * k):
                        m.box(0.11, 0.002, 0.003, "#8a8a92")
                        for i in range(3):
                            with m.at(-0.036 + 0.034 * i + 0.008 * (k % 2), -0.001, 0.004 + 0.005 * ((i + k) % 3)):
                                m.ball(0.006, "#2c2830", scale=(1.2, 0.4, 0.8), sides=6)
    with m.at(0, -0.21, 0.27):  # the keys between two arms
        m.box(0.9, 0.2, 0.055, shades("#6b5a58", dark), bevel=0.01)
        for s in (-1, 1):
            with m.at(s * 0.43, -0.005, 0.05):
                m.box(0.05, 0.2, 0.05, shades(light, side), bevel=0.014)
        with m.at(0, 0.06, 0.05):
            m.box(0.8, 0.05, 0.035, "#8c2f33", bevel=0.008)
        count = 19
        for i in range(count):
            with m.at(-0.39 + 0.78 * i / (count - 1), -0.036, 0.053):
                m.box(0.0355, 0.13, 0.014, "#f8f1df", bevel=0.003)
        for i in range(count - 1):
            if i % 7 not in (2, 6):
                with m.at(-0.3705 + 0.78 * i / (count - 1), -0.008, 0.066):
                    m.box(0.02, 0.075, 0.016, "#201c22", bevel=0.003)
    for s in (-1, 1):
        with m.at(s * 0.42, -0.25):
            m.lathe([(0.03, 0), (0.034, 0.02), (0.02, 0.05), (0.03, 0.12), (0.018, 0.17), (0.034, 0.25), (0.034, 0.28)], side, sides=12)
        with m.at(s * 0.42, -0.15):
            m.box(0.07, 0.28, 0.04, dark, bevel=0.01)
    with m.at(0, -0.112, 0.07):
        m.box(0.72, 0.012, 0.18, "#574848", bevel=0.005)
    for x in (-0.05, 0.05):
        with m.at(x, -0.145, 0.03):
            m.ball(0.024, BRASS, scale=(0.8, 1.6, 0.35), sides=8)
            m.tube([(0, 0, 0), (0, 0.05, 0.012)], 0.008, BRASS_DARK, sides=5)


def helmet(m):
    """Of blue leather with cream stripes and a bar before the face."""
    r = 0.105

    def color(face):
        p = face.calc_center_median()
        return CREAM if 0.03 < abs(p.z) < 0.056 else "#4a3aa0"

    with m.at(z=0.085):
        with m.at(lean=90):  # so that its stripes go along the rings of the ball
            m.ball(r, color, scale=(1, 1.08, 0.92), sides=20)
        with m.at(0, -0.06, -0.035):
            m.ball(0.07, "#221a44", scale=(1.05, 0.9, 0.7), sides=14)
        for z in (-0.045, -0.075):
            m.tube(
                [(0.085, -0.03, z + 0.012), (0.06, -0.115, z), (-0.06, -0.115, z), (-0.085, -0.03, z + 0.012)], 0.008, "#a88f5e", sides=6
            )
        for s in (-1, 1):
            with m.at(s * 0.096, -0.02, -0.03, turn=s * 90):
                g.plate(m, 0.016, "#c8602c", 0.006, sides=10)


def golden_horn(m):
    """The bell of a large horn that lies on its side, its mouth up to the front."""
    with m.at(z=0.03, tilt=52):
        outside = [(0.045, 0), (0.05, 0.05), (0.075, 0.14), (0.12, 0.22), (0.185, 0.275), (0.2, 0.28)]
        m.lathe(
            [*outside, (0.19, 0.29), (0.11, 0.21), (0.05, 0.1), (0, 0.06)],
            lambda face: "#7a5c14" if face.normal.z > 0.2 and math.hypot(*face.calc_center_median()[:2]) < 0.13 else brassy(face),
            sides=28,
        )
        with m.at(z=0.274):
            m.ring(0.198, 0.011, BRASS_LIGHT)
        m.tube(
            curve([(0, 0, 0.03), (0, 0.02, -0.06), (0.09, 0.08, -0.09), (0.17, 0.09, 0.02), (0.13, 0.05, 0.14)], 13),
            0.024,
            brassy,
            sides=10,
        )


def drum(m):
    """Red, with golden rims, lying on its side."""
    with m.at(z=0.17, tilt=90):
        m.lathe([(0.15, -0.09), (0.155, 0), (0.15, 0.09)], "#a8323a", sides=26)
        for z in (-0.095, 0.075):
            g.hoop(m, [(0.15, z), (0.168, z + 0.003), (0.168, z + 0.02), (0.15, z + 0.023)], brassy, sides=26)
        with m.at(z=0.088):
            m.cyl(0.15, 0.004, "#f0e6d0", sides=26)


def pleated(m, top, waist, foot, z1, z2, tie=0.4, folds=8, colors=("#5aa957", "#3a7d49", "#275a38")):
    """A curtain in deep folds that hangs from one line (two points) at height z1, is gathered to another at `tie` of its height, and
    ends in a third at z2."""
    count, levels = folds * 5, 10
    tones = {}
    rows = []
    for j in range(levels + 1):
        t = j / levels
        (one, other), share = ((foot, waist), t / tie) if t < tie else ((waist, top), (t - tie) / (1 - tie))
        share = share * share * (3 - 2 * share)
        a, b = (Vector(one[i]).lerp(Vector(other[i]), share) for i in (0, 1))
        out = Vector((-(b - a).y, (b - a).x)).normalized()
        deep = 0.045 * (0.55 + 0.45 * abs(t - tie) / max(tie, 1 - tie))
        row = []
        for k in range(count + 1):
            wave = math.cos(math.tau * folds * k / count + 0.5 * math.sin(t * 3))
            p = a.lerp(b, k / count) + out * deep * wave * 0.6
            q = (p.x, p.y, z2 + (z1 - z2) * t)
            tones[tuple(Vector(q))] = 0.5 + 0.5 * wave
            row.append(q)
        rows.append(row)

    def color(p):
        fold = tones[tuple(p)]
        return mixed(colors[1], colors[0], 2 * fold - 1) if fold > 0.5 else mixed(colors[2], colors[1], 2 * fold)

    m.sheet(rows, color, smooth=True, blend=True)
    m.sheet([row[::-1] for row in rows], color, smooth=True, blend=True)


def canopy(m):
    """What hangs over the stage in the corner: wood with three red neon lines around it, the brass rail of the curtain and spotlights."""
    middle, rx, ry = (W / 2, D / 2), 0.92, 1.95
    line = [(middle[0] - rx * math.sin(a), middle[1] - ry * math.cos(a)) for a in (math.radians(t) for t in range(0, 91, 5))]
    low, high = 1.66, 1.9
    edge = [*line[::-1], middle]

    def wood(face):
        if face.normal.z > 0.5:
            return "#94703f"
        return ("#9b7646", "#8a683c", "#ab8450")[int(face.calc_center_median().y * 7) % 3]

    m.loft([[(x, y, z) for x, y in edge] for z in (low, high)], wood)
    for k in range(1, 9):  # boards on it
        a = math.acos(1 - k / 9)
        x, y = middle[0] - rx * math.sin(a), D / 2 - ry * (1 - k / 9)
        m.sheet([[(px, y + dy, high + 0.001) for px in (x, middle[0])] for dy in (-0.005, 0.005)], "#6d5029")
    for z in (1.71, 1.77, 1.83):
        m.tube([(x - 0.012, y - 0.012, z) for x, y in line], 0.012, NEON, sides=6, material="glow")
    m.lamp(2.45, 0.75, 1.72, "#ff5038", 0.5, 0.5)
    rail = [
        (middle[0] - (rx - 0.09) * math.sin(a), middle[1] - (ry - 0.13) * math.cos(a), 1.6)
        for a in (math.radians(t) for t in range(3, 88, 6))
    ]
    m.tube(rail, 0.021, brassy, sides=10)
    for x, y, _ in rail[::4]:
        m.tube([(x, y, 1.6), (x + 0.02, y + 0.03, 1.68)], 0.012, BRASS_DARK, sides=6)
    for x, y, z in (*rail[0:5], *rail[-3:-1]):
        for shift in (-0.045, 0.045):
            m.tube(
                [(x + 0.033 * math.cos(a), y + shift, z - 0.006 + 0.033 * math.sin(a)) for a in (math.tau * k / 10 for k in range(11))],
                0.007,
                BRASS_LIGHT,
                sides=5,
            )
    pleated(m, ((3.13, 0.3), (2.98, 0.92)), ((3.12, 0.22), (3.06, 0.5)), ((3.13, 0.2), (3.04, 0.62)), 1.58, STAGE[3])
    pleated(m, ((2.3, 2.02), (2.62, 1.98)), ((2.3, 2.06), (2.45, 2.04)), ((2.3, 2.04), (2.5, 2.02)), 1.58, 0.05, folds=5)
    with m.at(2.42, 1.36, 1.5, turn=-24):
        spotlight(m, "#ffd84a", 0.075)
        m.lamp(0, -0.12, -0.06, "#ffe08a", 0.8, 0.9)
    with m.at(2.66, 0.86, 1.5, turn=-70):
        spotlight(m, "#8a7a4a", 0.07)


def microphone(m):
    """On a stand, with a cable that runs over the edge of the stage."""
    d.microphone(m)
    m.tube(
        curve(
            [
                (0, 0.02, 0.28),
                (0.03, 0.05, 0.12),
                (0.06, 0.07, 0.01),
                (0.16, 0.05, 0.008),
                (0.2, -0.2, 0.008),
                (0.36, -0.34, 0.01),
                (0.42, -0.5, 0.008),
            ],
            26,
        ),
        0.008,
        "#2f8f88",
        sides=5,
    )


def on_the_stage(m):
    x, y, _, h = STAGE
    with m.at(x, y):
        stage(m)
    with m.at(2.9, 1.42, h, turn=-52):
        upright_piano(m)
        with m.at(-0.1, 0.02, 0.69, turn=-20):
            helmet(m)
    with m.at(2.63, 1.0, h):
        m.lathe([(0.075, 0), (0.07, 0.015), (0.03, 0.03), (0.024, 0.09), (0.05, 0.1)], OAK_DARK, sides=14)
        m.lathe([(0.108, 0.095), (0.12, 0.105), (0.12, 0.13), (0.108, 0.14), (0, 0.14)], shades("#c08546", "#8d5a26"), sides=22)
        m.spot("play", z=f.SEAT, turn=128)
    with m.at(1.96, 0.52, h):
        microphone(m)
    m.spot("sing", 2.05, 0.66, h, turn=-32)
    with m.at(2.12, 1.36, h, turn=-38):
        golden_horn(m)
    with m.at(2.42, 1.72, h * 0.95, turn=-20):
        drum(m)
    canopy(m)


# --- where guests sit ---


def cushion(m, x, wide, profile, color, dark):
    """One of a row of thick rolls along X that a seat is made of: a closed outline in Y and Z, drawn in at both ends."""
    middle = Vector((sum(p[0] for p in profile) / len(profile), sum(p[1] for p in profile) / len(profile)))
    rings = []
    for u, k in ((0, 0.86), (0.08, 0.97), (0.5, 1.0), (0.92, 0.97), (1, 0.86)):
        rings.append([(x + wide * (u - 0.5), *(middle + (Vector(p) - middle) * k)) for p in profile])
    m.loft(rings, lambda p: mixed(dark, color, 0.35 + 0.75 * abs(1 - abs(2 * (p.x - x) / wide)) ** 0.5), smooth=True, blend=True)


def rounded(points):
    return [(y, z) for y, z, _ in curve([(y, z, 0) for y, z in [*points, points[0]]], 16)[:0:-1]]


SEAT_ROLL = rounded([(-0.15, 0.06), (-0.17, 0.11), (-0.14, 0.138), (0.0, 0.142), (0.12, 0.14), (0.13, 0.08), (0.0, 0.05)])
BACK_ROLL = rounded([(0.07, 0.12), (0.115, 0.27), (0.155, 0.43), (0.2, 0.485), (0.265, 0.455), (0.27, 0.3), (0.21, 0.13), (0.14, 0.1)])
CREAM_ROLL = rounded([(0.22, 0.2), (0.23, 0.41), (0.255, 0.445), (0.3, 0.45), (0.36, 0.435), (0.375, 0.37), (0.375, 0.2), (0.28, 0.16)])


def sofa(m, w=0.66):
    """Thick red cushions with cream-colored padding behind them, facing -Y."""
    with m.at(0, 0.115):
        m.box(w - 0.02, 0.51, 0.1, RED_DARK, bevel=0.012)
    with m.at(0, 0.285):  # behind the back, or its edge would stand out between that and the seat
        m.box(w - 0.02, 0.17, 0.3, RED_DARK, bevel=0.02)
    rolls = 4
    for i in range(rolls):
        x = -w / 2 + (i + 0.5) * w / rolls
        cushion(m, x, w / rolls + 0.004, SEAT_ROLL, RED_LIGHT if i % 2 else RED, "#7d211c")
        cushion(m, x, w / rolls + 0.004, BACK_ROLL, RED if i % 2 else RED_LIGHT, "#7d211c")
        # A little narrower than the red ones, as their ends would lie in one plane.
        cushion(m, x * 0.965, 0.965 * w / rolls + 0.004, CREAM_ROLL, CREAM, "#b8955f")
    m.spot("eat", y=-0.03, z=f.SEAT)


def partition(m, w=0.76):
    """The wooden back between two booths, along X, with a lamp on a turned post at its right end."""
    m.box(w, 0.07, 0.47, OAK_DARK, bevel=0.01)
    with m.at(z=0.46):
        m.box(w + 0.02, 0.095, 0.05, shades(OAK_LIGHT, OAK), bevel=0.012)
    for s in (-1, 1):
        with m.at(s * w / 2):
            m.box(0.06, 0.09, 0.47, shades(OAK_LIGHT, OAK), bevel=0.01)


def booth_lamp(m, h=0.56):
    """A round lamp on a turned post."""
    m.lathe(
        [
            (0.05, 0),
            (0.052, 0.03),
            (0.036, 0.05),
            (0.036, h - 0.12),
            (0.058, h - 0.105),
            (0.06, h - 0.085),
            (0.04, h - 0.07),
            (0.04, h - 0.05),
            (0.062, h - 0.04),
            (0.066, h - 0.015),
            (0.045, h),
            (0, h),
        ],
        lambda face: OAK_LIGHT if face.normal.x < -0.5 else OAK if face.normal.y < 0 else OAK_DARK,
        sides=16,
    )
    with m.at(z=h + 0.085):
        m.ball(
            0.1,
            lambda p: mixed("#ffe07a", "#fff8c4", (p.normalized().dot(Vector((-0.4, -0.4, 0.82))) - 0.1) / 0.8),
            sides=18,
            blend=True,
            material="glow",
        )
        m.lamp(strength=0.9, reach=0.95)


def bottle(m, color, dark):
    """Of plastic, with a pointed cap, to squeeze sauce out of."""
    m.lathe([(0.027, 0), (0.029, 0.01), (0.029, 0.065), (0.025, 0.075)], color, sides=12)
    m.lathe([(0.027, 0.068), (0.027, 0.082), (0.018, 0.09), (0.008, 0.125), (0.005, 0.127), (0, 0.127)], dark, sides=12)


def napkins(m):
    """A steel box that they stand in."""
    m.box(0.07, 0.09, 0.095, shades("#9aa0a6", "#5b5f66"), bevel=0.007, top=(0.92, 0.96))
    for s in (-1, 1):
        with m.at(s * 0.034, 0, 0.016):
            m.box(0.006, 0.062, 0.062, "#f7f5ee")
            with m.at(s * 0.0035, 0.006):
                m.box(0.002, 0.02, 0.062, "#c9d4dc")


def booth_table(m, kind):
    """Yellow, on one steel leg. Behind what guests eat there is something in the back, and bottles stand at the front."""
    with m.at(z=f.TABLE - 0.045):
        m.box(0.35, 0.74, 0.045, shades("#dca82c", "#8d6114"), bevel=0.008)
        with m.at(z=0.0445):
            m.box(0.3, 0.69, 0.001, "#e4b43a")
    m.lathe([(0.1, 0), (0.1, 0.014), (0.03, 0.03), (0.026, 0.23), (0.07, 0.245), (0.07, 0.256)], "#4b4e55", sides=16)
    with m.at(z=f.TABLE):
        for x, color, dark in ((-0.105, "#e3b01a", "#b98a10"), (-0.03, "#c0211c", "#8e1512")):
            with m.at(x, -0.255 + 0.02 * (x < -0.05)):
                bottle(m, color, dark)
        with m.at(0.08, -0.245, turn=14):
            napkins(m)
        with m.at(-0.02, 0.26):
            if kind == "pizza":
                pan_pizza(m, 0.105, cut=True)
            elif kind == "sundaes":
                for x, y, tint, cream in ((-0.05, 0.02, "#63c9b4", "#f7d9b0"), (0.07, 0.04, "#6fa8dc", "#f27ab8")):
                    with m.at(x, y):
                        sundae(m, tint, cream)
            else:
                m.lathe([(0.05, 0), (0.092, 0.012), (0.088, 0.014), (0.05, 0.005), (0, 0.005)], "#efeee6", sides=20)
                with m.at(0.02, -0.05, 0.006, turn=20):
                    slice_of_pizza(m, 0.1)


def booths(m):
    """Three across the front, back to back, with a lamp before each wooden back."""
    y = -1.64
    for x, kind in ((-1.45, "pizza"), (0.35, "sundaes"), (2.15, "slice")):
        with m.at(x, y):
            booth_table(m, kind)
            for s in (-1, 1):
                with m.at(s * 0.46, 0.0, turn=-s * 90):
                    sofa(m)
    for x in (-2.35, -0.55, 1.25, 3.05):
        with m.at(x, y - 0.02, turn=90):
            partition(m)
        with m.at(x, -2.11):
            booth_lamp(m)


def bentwood_chair(m, kind):
    """Round, of grey-green bent wood, with a loop in its back. It faces -Y."""
    wood, light = "#6f7f78", "#93a49b"
    for x, y in ((-0.075, -0.085), (0.075, -0.085), (-0.075, 0.075), (0.075, 0.075)):
        m.tube([(x * 1.2, y * 1.2, 0), (x, y, f.SEAT - 0.03)], 0.013, wood, sides=7)
    m.tube([(x, y, 0.06) for x, y in [*ellipse(0.075, 0.08, 14), (0.075, 0)]], 0.007, wood, sides=5)
    with m.at(z=f.SEAT - 0.04):
        m.lathe([(0.1, 0), (0.118, 0.008), (0.118, 0.026), (0.108, 0.036), (0, 0.04)], shades("#ef8a3c", "#b45a24"), sides=20)
        with m.at(z=0.002):
            m.ring(0.116, 0.011, light)
    with m.at(0, 0.095, f.SEAT - 0.02, tilt=-10):
        back = curve(
            [(-0.095, 0, 0), (-0.105, 0, 0.15), (-0.07, 0, 0.27), (0, 0, 0.305), (0.07, 0, 0.27), (0.105, 0, 0.15), (0.095, 0, 0)], 17
        )
        m.tube(back, 0.015, light, sides=6)
        m.tube(
            curve(
                [(-0.045, 0, 0), (-0.03, 0, 0.09), (-0.055, 0, 0.17), (0, 0, 0.235), (0.055, 0, 0.17), (0.03, 0, 0.09), (0.045, 0, 0)], 15
            ),
            0.01,
            wood,
            sides=5,
        )
    if kind:
        m.spot(kind, y=-0.05, z=f.SEAT)


def round_tables(m):
    """Green ones on steel feet. From the right one, guests watch the stage."""
    for x, y, chairs, kind in ((0.12, 0.3, (150, 290, 10), "eat"), (1.15, 0.0, (258, 322), "watch")):
        with m.at(x, y):
            m.lathe(
                [(0.2, 0), (0.2, 0.012), (0.13, 0.03), (0.05, 0.045), (0.042, 0.16), (0.06, 0.2), (0.12, 0.25), (0.12, 0.262)],
                shades("#8d8a82", "#6a675f"),
                sides=24,
            )
            with m.at(z=f.TABLE - 0.042):
                m.lathe([(0.33, 0), (0.355, 0.008), (0.355, 0.034), (0.34, 0.042)], shades("#a09a8c", "#7b766a"), sides=32)
                m.lathe(
                    [(0.342, 0.04), (0.33, 0.0425), (0.22, 0.0425), (0.001, 0.0425)],
                    lambda p: mixed("#b6cc72", "#9fb957", patchy(p.x, p.y, 0.3, 1)),
                    sides=32,
                    blend=True,
                )
            m.table(0.36)
            for angle in chairs:
                for _ in f.around(m, 0.47, (angle,)):
                    bentwood_chair(m, "" if angle == 10 else kind)  # which nobody could get to
    with m.at(1.2, 0.03, f.TABLE):
        with m.at(-0.06, 0.05):
            sundae(m, "#f0b0c8", "#fff0d8")
        with m.at(0.1, -0.02):
            sundae(m, "#8fd8b0", "#f7c23c")
        with m.at(0.03, 0.17, turn=30):
            napkins(m)


# --- the rest ---


def bulbs(m, points):
    """Large colored bulbs in black sockets on a wire that sags."""
    colors = ("#ff3838", "#ffe02c", "#22d890", "#a4e01c")
    for k, (a, b) in enumerate(itertools.pairwise(points)):
        a, b = Vector(a), Vector(b)
        wire = [a.lerp(b, t) + Vector((0, 0, -0.15 * 4 * t * (1 - t))) for t in (i / 8 for i in range(9))]
        m.tube([tuple(p) for p in wire], 0.009, "#2c2c34", sides=5)
        for i, p in enumerate(wire[1:-1:1]):
            with m.at(p.x, p.y, p.z - 0.05):
                m.cyl(0.02, 0.045, "#26262c", top=0.014, sides=8)
                with m.at(z=-0.032):
                    m.ball(0.04, colors[(i + k * 7) % 4], scale=(1, 1, 1.12), sides=8, material="glow")


def right_wall(m):
    """Pictures and a lamp between the posts, and a plant below."""
    with m.at(W / 2 - 0.01, -0.5, 1.08, turn=-90):
        study.picture(m, 0.62, 0.5, "plain", OAK, ("#bfe0ee", "#e8f4f4"), study.sailing_boat)
    with m.at(W / 2 - 0.01, -1.6, 1.08, turn=-90):
        study.picture(m, 0.62, 0.5, "blocks", OAK, ("#a9cdea", "#f2d9b0"), study.mountains)
    with m.at(W / 2 - 0.07, -1.05, 1.42, turn=-90):
        d.wall_lamp(m)
    with m.at(2.95, -0.62, scale=0.5):
        plants.potted_bush(m, 0.4, 0.75, leaf=0.075)


def build(m):
    ground(m)
    shell(m)
    vault(m)
    entrance(m)
    for s in (-1, 1):
        with m.at(DOOR + s * 1.02, D / 2 - 0.05, 1.31):
            valance(m, 0.46)
    m.aisle((0.02, 1.36), (-0.75, 1.1), (-0.95, 0.1), (-0.95, -0.72), (0.1, -0.72), (0.6, -0.71), (1.75, -0.72), (2.35, -0.77))
    m.side_way("booth", (-1.3, -0.78), (-1.72, -1.13))
    m.side_way("booths", (-1.0, -0.99))
    # To the waiter's post and through the kitchen's doors.
    m.side_way("kitchen", (-1.3, 1.24), (-1.72, 1.4), (KITCHEN[0], 1.75))
    # To the chairs of the round tables past their backs, between those who chat, and to the stage.
    m.side_way("tablea", (-0.1, 0.98))
    m.side_way("tabled", (-0.2, -0.42))
    m.side_way("tableb", (0.6, -0.35))
    m.side_way("tablec", (1.3, -0.52))
    m.side_way("chat", (0.72, 1.36))
    m.side_way("stage", (2.3, -0.2), (2.42, 0.22, 0.12))
    kitchen(m)
    m.spot("kitchen", KITCHEN[0], D / 2 + 0.6)
    m.spot("wait", -1.66, 1.02, turn=-38)
    m.spot("order", -1.32, -0.16, turn=-80)
    m.spot("order", -1.47, -0.5, turn=-112)
    with m.at(-1.12, 1.78):
        host_desk(m)
    with m.at(-1.17, D / 2 - 0.01):
        cup_shelf(m)
    with m.at(1.36, 1.98, 1.42):
        arrow_sign(m)
    with m.at(1.9, 1.64):
        grill_oven(m)
        with m.at(0, 0.25, 0.625):
            slice_tank(m)
        with m.at(-0.4, 0.3, 0.66):
            brass_chimney(m)
    with m.at(1.4, 1.09):  # clear of the stage and the hearth
        target_mat(m)
    on_the_stage(m)
    booths(m)
    round_tables(m)
    right_wall(m)
    # In front of the lamp over the door.
    bulbs(m, [(-1.28, 2.0, 1.84), (-0.45, 1.71, 1.86), (0.45, 1.71, 1.86), (1.3, 1.86, 1.86), (2.27, 1.92, 1.84)])
    with m.at(0.85, 1.03):
        d.chat(m)
