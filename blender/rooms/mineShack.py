"""The Mine Shack: a cave of grey rock between walls of blue ice. Guests come down a stair in a red shed onto an old deck, and a cart
rolls into the mountain beside it."""

import itertools
import math
from contextlib import contextmanager
from random import Random

import decor as d
import furniture as f
import gear
from drawn import beam, dot, grained
from furniture import D, W
from ice import SNOW, IceWall, arch, drips, rim, shades_of_ice, wave
from lib import curve, inset
from mathutils import Vector
from rough import clipped, cut_end, mixed, patchy, rough_beam, trunk
from shapes import bent, corner, patch, woolly
from stagecraft import grid, lit

H, BELOW = 2.1, -0.24
"""How high the cave is, and how far down it goes where it is cut open in front."""
FLOOR, FLOOR_LIGHT, FLOOR_DARK = "#6d8ab2", "#93abcf", "#465a7d"
GREYS, CRACK = ("#6e6e71", "#5d5d61", "#66666a", "#525257", "#78787b"), "#2f2f35"
STONE, STONE_LIGHT, STONE_DARK, STONE_EDGE = "#3c4c69", "#566886", "#263149", "#8199be"
AMBER, AMBER_LIGHT, AMBER_DARK = "#f0a02e", "#ffd070", "#b86f1a"
PLANKS = ("#b8996c", "#a88a62", "#c4a67a", "#9d8060", "#ae8f6e")
GOLDEN_PLANKS = ("#dcb95c", "#cfa94c", "#e6c873", "#bf9a46")
OLD = ("#ac9a86", "#b39a7c", "#b89a6e", "#a97766", "#b5a486")
EDGE, POST, WOOD, WOOD_DARK = "#a48a78", "#84553d", "#a0744f", "#6b4630"
RED, RED_LIGHT, RED_DARK, ROOF = "#985058", "#ad626a", "#5e2830", ("#c4647a", "#a9566e", "#8f4c66", "#b85e74")
IRON, IRON_LIGHT, IRON_DARK = "#7b8894", "#a3afba", "#4a5562"

START, BEND, END = (1.55, 0.65), (3.2, 2.2), (1.5, 3.7)
"""The way of the cart: where it stands, and how its rails bend into the mountain. The same is in src/sim/mineCart.ts."""
CLEFT, MOUTH = (-2.82, 0.98), (2.35, 1.861)
"""The middle of the way into the ice, and of the tunnel for the cart."""
LINE = ((-W / 2, -D / 2), (-W / 2, 0.28), (-2.37, 1.8), (-2.27, D / 2), (1.55, D / 2), (W / 2, 1.5), (W / 2, -D / 2))
"""The foot of the cave's wall, from the left front around to the right."""

DECK, SHED = 0.22, 0.3
"""How high both decks are, and where the middle of the shed is."""
CORNERS = ((-2.05, 1.0), (-1.5, 0.45), (-0.35, 1.3), (1.0, 1.3), (1.05, 2.3), (-2.05, 2.3))
"""The deck at the back, from its left corner along its front, with its steps between the second and the third."""
RIGHT = ((2.35, -0.05), (1.35, -1.35), (3.2, -1.75), (3.2, -0.05))
"""The deck at the right front, with its steps between the first two."""
HATCH = (2.75, -0.71, 52.4, 0.24, 0.19)
"""The way down to the Cave Mine in that deck: its middle, how it is turned, and how far it goes to each side."""


def soft(value):
    """From 0 to 1 without a corner."""
    value = max(0, min(1, value))
    return value * value * (3 - 2 * value)


def tinted(m, rows, colors):
    """A sheet through rows of points, with a color for each of them."""
    known = {corner(p): c for row, line in zip(rows, colors) for p, c in zip(row, line)}
    m.sheet(rows, lambda p: known[corner(p)], blend=True)


def evenly(line, count):
    """So many points (x, z) along a line, equally far apart."""
    far = [0.0, *itertools.accumulate(math.dist(a, b) for a, b in itertools.pairwise(line))]
    result = []
    for k in range(count):
        s = far[-1] * k / (count - 1)
        i = min(len(line) - 2, max(0, sum(at <= s for at in far) - 1))
        share = (s - far[i]) / max(1e-6, far[i + 1] - far[i])
        result.append(tuple(p + (q - p) * share for p, q in zip(line[i], line[i + 1])))
    return result


@contextmanager
def edge(m, a, b, t=0.5, out=0.0, z=0.0):
    """At a share of the way from one point (x, y) to another, X along it and -Y to its right. Gives how long it is."""
    turn = math.atan2(b[1] - a[1], b[0] - a[0])
    x, y = (p + (q - p) * t for p, q in zip(a, b))
    with m.at(x + out * math.sin(turn), y - out * math.cos(turn), z, turn=math.degrees(turn)):
        yield math.dist(a, b)


# --- the cave ---


class Cave(IceWall):
    """Ice in broken shards at the sides, and between them rock in rough columns with cracks and ledges."""

    STEP, ROW = 0.056, 0.066

    def __init__(self, points, h, rock, **kw):
        """`rock` are the two points where it begins and ends."""
        super().__init__(points, h, **kw)
        self.rock = tuple(self.near(*p) for p in rock)

    def rocky(self, s):
        return soft((s - self.rock[0]) / 0.14 + 0.5) * soft((self.rock[1] - s) / 0.14 + 0.5)

    def shard(self, s, z):
        """How far out a shard of ice is there, how much that side of it faces the viewer, and how near its edge is, each 0 to 1."""
        at = s / 0.36 + 0.6 * wave(s * 0.9, z * 0.5, 4.4) + 0.3 * wave(z * 0.8, s * 0.5, 6.1)
        i, across = math.floor(at), at % 1
        edge = 0.5 + 0.28 * wave(i * 1.9, 0.4, 2.2)
        rises = min(soft(across / 0.16), soft((edge - across) / 0.16 + 0.5))
        high = min(across / edge, (1 - across) / (1 - edge)) * (0.75 + 0.35 * wave(i * 2.7, z * 0.9, 1.7))
        return max(0, min(1, high)), rises if s < self.long / 2 else 1 - rises, math.exp(-(((across - edge) / 0.17) ** 2))

    def fold(self, s, z):
        return 0.4 * super().fold(s, z) + 0.6 * self.shard(s, z)[0]

    def tone(self, s, z):
        """Navy where a shard turns away, blue where it faces the viewer, and pale along its edge."""
        high, lit, near = self.shard(s, z)
        patch = wave(s * 1.7 + 0.6 * wave(s, z), z * 0.7, self.seed + 13)
        tone = 0.1 + 0.05 * high + (0.23 + 0.07 * high + 0.2 * soft((patch - 0.1) / 0.3)) * lit
        return tone - 0.2 * soft((-patch - 0.25) / 0.25) + 0.2 * near * high + 0.22 * math.exp(-z / 0.12)

    def column(self, s, z):
        """Which column of rock is there, and where in it that is, 0 to 1."""
        at = s / 0.31 + 0.7 * wave(s * 1.1, z * 0.7, 3.1) + 0.55 * wave(z * 1.5, s * 0.6, 8.2)
        return math.floor(at), at % 1

    def block(self, i, z):
        """Which part of a column is there, from ledge to ledge, and where in it, 0 to 1."""
        at = z / (1.25 + 0.5 * wave(i * 1.7, 2.3)) + i * 0.37
        return math.floor(at), at % 1

    def crack(self, s, z):
        i, across = self.column(s, z)
        _, up = self.block(i, z)
        return max(soft(1 - min(across, 1 - across) / 0.13), 0.6 * soft(1 - min(up, 1 - up) / 0.035))

    def out(self, s, z):
        share, ice = self.rocky(s), super().out(s, z)
        if share == 0:
            return ice
        i, across = self.column(s, z)
        j, up = self.block(i, z)
        stands = 0.5 + 0.5 * wave(i * 2.3, j * 1.9, 5.5)
        slant = (across - 0.5) * wave(i * 3.1, j * 2.7, 1.5)
        flat = 1 - 0.5 * soft((0.9 - abs(self.at(s, z, 0)[0] + 1.35)) / 0.3)  # behind what hangs on it
        rock = 0.05 + 0.13 * stands + 0.09 * slant + 0.05 * (1 - up) - 0.07 * self.crack(s, z) + 0.012 * wave(s * 9, z * 5)
        return ice * (1 - share) + (rock * flat + 0.06 * math.exp(-z / 0.1)) * share

    def color(self, s, z):
        ice, share = shades_of_ice(self.tone(s, z)), self.rocky(s)
        if share == 0:
            return ice
        i, _ = self.column(s, z)
        j, up = self.block(i, z)
        color = GREYS[(i * 2 + j * 3) % 5]
        color = mixed(color, "#3d3d42", 0.55 * soft((self.at(s, z, 0)[0] - 1.0) / 0.5))  # darker around the tunnel
        color = mixed(color, "#8c8c90", 0.55 * soft((up - 0.8) / 0.14) * soft((1 - up) / 0.05))  # light on its ledges
        streak = wave(s * 13, z * 0.9 + i, 7.7)
        color = mixed(color, "#3f3f45", 0.6 * soft((streak - 0.35) * 3))
        color = mixed(color, "#8a8a8e", 0.4 * soft((-streak - 0.45) * 3))
        return mixed(ice, mixed(color, CRACK, 0.9 * self.crack(s, z)), share)

    def skin(self, m, gaps=()):
        rows = round(self.h / self.ROW)
        stops = [0.0, *(s for a, b, _ in gaps for s in (a, b)), self.long]
        edges = []
        for i, (a, b) in enumerate(itertools.pairwise(stops)):
            count = max(1, round((b - a) / self.STEP))
            across = [a + (b - a) * k / count for k in range(count + 1)]
            low = [gaps[i // 2][2]((s - a) / (b - a)) if i % 2 else 0.0 for s in across]
            places = [[(s, z + (self.h - z) * k / rows) for s, z in zip(across, low)] for k in range(rows + 1)]
            tinted(m, [[self.at(*p) for p in row] for row in places], [[self.color(*p) for p in row] for row in places])
            if i % 2:
                around = evenly(list(zip(across, low)), 60)
                edges.append(around)
                front, back = [self.at(*p) for p in around], [self.at(s, z, -0.03) for s, z in around]
                tinted(m, [back, front], [[mixed(self.color(*p), "#20222e", much) for p in around] for much in (0.6, 0.25)])
        return edges


def on_track(t):
    """A point of the way of the cart, from 0 where it stands to 1 deep in the mountain."""
    x, y = ((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c for a, b, c in zip(START, BEND, END))
    return Vector((x, y, 0))


def bore(m, mouth, path, half, high, colors, deep):
    """A way through the cave's wall, from the edge of its mouth along some points, soon as dark as `deep`."""
    rows, shell, ground = [mouth], [], []
    tones = [[mixed(colors[k // 3 % len(colors)], deep, 0.1) for k in range(len(mouth))]]
    last = len(path) - 1
    for k, p in enumerate(path):
        way = (path[min(k + 1, last)] - path[max(k - 1, 0)]).normalized()
        side, dark = Vector((way.y, -way.x, 0)), soft(1.25 * k / last)
        # Lower and narrower, to be hidden by the wall and the shed.
        shape = evenly(arch(half * (1 - 0.2 * k / last), high * (1 - 0.35 * k / last), 16, 2.6), len(mouth))
        bumps = [1 + 0.1 * wave(x * 4, z * 4, k * 0.9) for x, z in shape]
        rows.append([tuple(p + side * x * b + Vector((0, 0, z * b))) for (x, z), b in zip(shape, bumps)])
        tones.append([mixed(colors[(k + round(z * 5)) % len(colors)], deep, 0.12 + 0.88 * dark) for _, z in shape])
        if k == 0:
            middle = Vector([sum(axis) / len(mouth) for axis in zip(*mouth)])
            deeper = (p - Vector((middle.x, middle.y, 0))) * 0.6
            shell.append([tuple(middle + (Vector(q) - middle) * 1.12 + deeper) for q in mouth])
        shell.append([tuple(p + side * x * 1.14 + Vector((0, 0, z * 1.1))) for x, z in shape])
        ground.append([tuple(p + side * s * half * 1.35 + Vector((0, 0, -0.003))) for s in (-1, 0, 1)])
    tinted(m, rows[::-1], tones[::-1])
    beyond = Vector(path[-1]) + (path[-1] - path[-2]).normalized() * 0.16
    shell.append([tuple(Vector(q) + beyond - path[-1]) for q in shell[-1]])
    shell.append([tuple(beyond)] * len(mouth))
    shell = [row[::3] for row in shell]
    tinted(m, shell, [[shades_of_ice(0.12 + 0.85 * soft(z / high / 0.8 - 0.25)) for _, _, z in row] for row in shell])  # with snow on it
    tinted(m, shell[::-1], [[deep] * len(row) for row in shell])  # no sky between the two
    tinted(m, [[(x, y, -0.02) for x, y, _ in rows[-1]], rows[-1]], [[deep] * len(rows[-1])] * 2)
    ground.append([tuple(Vector(q) + (path[-1] - path[-2]).normalized() * 0.12) for q in ground[-1]])
    tinted(m, ground, [[mixed("#4a5a7c", deep, soft((k + 1) / 5))] * 3 for k in range(len(ground))])


def cave(m):
    def folds(p):
        near = max(soft((1.25 - math.dist(p[:2], CLEFT)) / 0.5), soft((p.x - 2.9) / 0.2) * 0.8)
        return 0.2 - 0.14 * near

    wall = Cave([(p.x, p.y) for p in bent([(*p, 0) for p in LINE], 0.3)], H, ((-2.28, 2.12), (3.12, 1.54)), seed=4, folds=folds, cove=lambda p: 0.1 + 0.08 * soft((2.6 - abs(p.x)) / 0.5))  # fmt: skip

    def opening(x, y, half, top, power):
        s = wall.near(x, y)

        def high(t):
            return top * max(0, 1 - abs(2 * t - 1) ** power) ** (1 / power) * (1 + 0.05 * wave(t * 5, x))

        return s - half, s + half, high

    cleft, stairs, mouth = opening(*CLEFT, 0.52, 1.55, 2.6), opening(SHED, D / 2, 0.625, 1.52, 12), opening(*MOUTH, 0.66, 1.46, 3)
    edges = wall.skin(m, (cleft, stairs, mouth))
    wall.crest(m, low=BELOW, ways=(cleft[:2], stairs[:2], mouth[:2]), snowy=0.42)
    for is_first in (True, False):
        wall.end(m, is_first, low=BELOW)
        s = 0.0 if is_first else wall.long
        rim(
            m,
            [Vector(wall.at(s, 0.02 + (H - 0.02) * k / 12)) + Vector((0, -0.01, 0)) for k in range(13)],
            0.065,
            3.0 + s,
            tip=0.9,
            hollows=1.0,
        )
        with m.at(*wall.at(s, H + 0.02)):
            m.ball(0.075, SNOW, sides=14)

    # Snow around the way into the ice, where ice and rock meet, and all along the top, with icicles below it.
    frozen = [wall.at(s, z, wall.out(s, z) + 0.02) for s, z in edges[0]]
    rim(m, frozen, 0.075, 2.0, hollows=1.0)
    drips(m, frozen, 0.09, (0.1, 0.42), 0.032, 4.0)
    for s, seed in zip(wall.rock, (5.0, 9.0)):
        line = [(s + 0.05 * wave(k * 0.4, seed), 0.03 + (H - 0.1) * k / 20) for k in range(21)]
        rim(m, [wall.at(*p, wall.out(*p) + 0.02) for p in line], 0.085, seed, hollows=1.0)
    top = [wall.at(wall.long * k / 200, H + 0.02) for k in range(201)]
    rim(m, top, 0.095, 5.0, tip=0.9, sides=9, hollows=1.0)
    drips(m, top, 0.15, (0.08, 0.42), 0.034, 2.0)
    at, k = 0.15, 0
    while at < wall.long:  # and where it has run down over the ice
        if wall.rocky(at) < 0.1:
            over = cleft[2]((at - cleft[0]) / (cleft[1] - cleft[0])) if cleft[0] - 0.02 < at < cleft[1] + 0.02 else 0.2
            long = min((H - 0.05 - over) * 0.85, 0.4 + 0.9 * abs(wave(k * 1.3, 0.5, 6)))
            if long > 0.2 and k % 3 != 1:
                wall.run(m, at, H - 0.02, long, 0.04 + 0.016 * wave(k * 0.9, 2.5), k * 2.0)
        at, k = at + 0.25 + 0.1 * wave(k * 1.9, 4.5), k + 1
    for a, b in ((1.1, cleft[0]), (wall.rock[1], wall.long - 1.7)):  # and at its foot
        foot = [wall.at(a + (b - a) * k / 20, 0.02, wall.out(a + (b - a) * k / 20, 0) + 0.02) for k in range(21)]
        rim(m, foot, 0.075, a)

    # The way to the pool: a passage through deep blue ice.
    x, y = CLEFT
    behind = [[wall.at(s, z, -0.03) for s, z in edge] for edge in edges]
    into = [Vector((x - dx, y + dy, 0)) for dx, dy in ((0.1, 0.06), (0.24, 0.15), (0.42, 0.3), (0.58, 0.48), (0.7, 0.72), (0.76, 1.0))]
    bore(m, behind[0], into, 0.55, 1.56, ("#6f8fe0", "#3f62c4", "#8aa4ea", "#2f50ae"), "#122158")
    into = [*(on_track(0.46 + 0.07 * k) for k in range(8)), Vector((1.3, 3.8, 0)), Vector((0.95, 3.86, 0))]
    bore(m, behind[2], into, 0.62, 1.42, GREYS, "#15161d")


def ground(m):
    def color(p):
        x, y = p.x, p.y
        shade = mixed(FLOOR, "#8aa5c9", 0.8 * (patchy(x, y, 1.3, 2) - 0.4))
        # A broad pool of light before the decks, and shade along the front and around the way into the ice.
        far = math.hypot((x + 0.35) / 2.0, (y - 0.1) / 1.25)
        shade = mixed(shade, FLOOR_LIGHT, 0.75 * soft((1.0 - far) / 0.12) * soft(0.6 - 0.6 * x))
        shade = mixed(shade, FLOOR_DARK, 0.75 * soft((math.hypot((x - 0.4) / 2.6, (y - 0.6) / 2.5) - 0.88) / 0.22))
        shade = mixed(shade, "#4a5a80", 0.8 * soft(1.35 - math.dist((x, y), CLEFT) / 0.62))
        return lit(shade, x, y, [(-1.75, 0.3, "#c3c8d0", 0.4), (1.5, -0.35, "#b7b9b4", 0.5), (2.0, 1.1, "#b3b2b0", 0.6)])

    m.pierced([[(x, y, 0) for x, y in row] for row in grid(-W / 2, W / 2, -D / 2, D / 2, 0.1)], [by_hatch(0.03)], color, blend=True)
    # In front, where it is cut open.
    levels = (BELOW, -0.15, -0.06, 0.0)
    rows = [[(-W / 2 - 0.14 + (W + 0.28) * k / 90, -D / 2 - 0.015 * (z < 0) - 0.05 * abs(wave(k * 0.3, z * 7, 3)) * (z < 0), z) for k in range(91)] for z in levels]  # fmt: skip
    m.sheet(rows, lambda p: mixed(STONE_DARK, STONE_LIGHT, 0.7 + 3 * p.z + 0.4 * wave(p.x * 2.4, p.z * 9, 8)), blend=True)
    luck = Random(21)
    for x, y, a in ((-0.9, -0.95, 0.3), (1.15, 0.05, 2.0), (-1.1, -0.1, 5.2), (0.75, 0.75, 1.0), (0.4, -1.1, 4.0)):  # cracks
        line = [Vector((x, y, 0.002))]
        for _ in range(6):
            a += luck.uniform(-0.7, 0.7)
            line.append(line[-1] + Vector((math.cos(a), math.sin(a), 0)) * 0.07)
        wide = [0.008 * math.sin(math.pi * (k + 0.2) / 6.4) for k in range(7)]
        for k in range(6):
            face = [line[k], line[k + 1], line[k + 1] + Vector((0, wide[k + 1], 0)), line[k] + Vector((0, wide[k], 0))]
            m.flakes([(face if (face[1] - face[0]).cross(face[2] - face[0]).z > 0 else face[::-1], "#556b90")])


# --- stones and amber ---


def boulder(m, w, deep, h, seed=0, turn=0.0, gems=0.0):
    """A stone with large flat faces, light along its edges, and with pieces of amber so large on it."""
    luck = Random(seed)
    corners, points = 4 + (max(w, deep) > 0.4), []
    slope = luck.uniform(-0.25, 0.25), luck.uniform(0.05, 0.3)
    top = lambda x, y: h * 0.92 + slope[0] * x + slope[1] * y  # noqa: E731  one large face
    start = luck.uniform(0.3, 0.7)
    for k in range(corners):
        a = math.tau * (k + start + luck.uniform(-0.2, 0.2)) / corners
        x, y = (max(-0.95, min(0.95, 1.3 * way)) * size / 2 for way, size in ((math.cos(a), w), (math.sin(a), deep)))
        points.append((x * 1.05, y * 1.05, -0.03))
        if k % 2 or luck.random() < 0.3:  # it bulges there, or is cut off straight
            points.append((x * 1.12, y * 1.12, h * luck.uniform(0.3, 0.7)))
        share = luck.uniform(0.66, 0.98)
        points.append((x * share, y * share, top(x * share, y * share)))

    def color(face):
        x, y, z = face.normal
        tone = mixed(STONE_DARK, STONE, 0.5 + 0.6 * (-0.5 * x - 0.6 * y))
        return mixed(tone, STONE_LIGHT, soft((z - 0.15) / 0.6))

    with m.at(turn=turn):
        m.hull(points, color, lambda face: mixed(STONE, STONE_EDGE, 0.35 + 0.75 * max(0, face.normal.z)), min(w, h) * 0.035)
        if max(w, deep) > 0.55:  # split from two of its edges inward
            upper = [Vector(p[:2]) for p in points if abs(p[2] - top(*p[:2])) < 1e-6]
            for k, reach in ((0, 0.5), (2, 0.32)):
                a, b = (upper[i % len(upper)] * 0.97 for i in (k, k + 1))
                start, along = a.lerp(b, 0.55), (b - a).normalized()
                bend = start * (1 - 0.5 * reach) + along * 0.035
                line = (
                    start - along * 0.022,
                    start + along * 0.022,
                    bend + along * 0.012,
                    start * (1 - reach) - along * 0.01,
                    bend - along * 0.012,
                )
                m.flakes([([(*p, top(*p) + 0.002) for p in line], STONE_DARK)])
        if gems:
            x, y = w * 0.14, -deep * 0.2
            in_rock(m, x, y, top(x, y) + gems * 0.05, gems, seed)


def amber(m, size, seed=0, long=1.5):
    """A piece of amber, as clear and golden as honey, lying around the origin."""
    luck = Random(seed)
    points = [
        (x * size * long / 2 * luck.uniform(0.6, 1), y * size / 2 * luck.uniform(0.6, 1), z * size * 0.4 * luck.uniform(0.6, 1))
        for x, y, z in itertools.product((-1, 1), repeat=3)
    ]
    color = lambda face: AMBER_LIGHT if face.normal.z > 0.6 else AMBER if face.normal.y < 0.1 else AMBER_DARK  # noqa: E731
    m.hull(points, color, lambda _: "#ffe6a8", size * 0.07)


def in_rock(m, x, y, z, size, seed):
    """Amber that shows in a stone: a few pieces side by side."""
    luck = Random(seed)
    for k in range(3):
        with m.at(x + size * 0.75 * (k - 1), y + luck.uniform(-0.3, 0.3) * size, z + luck.uniform(-0.1, 0.2) * size), m.at(turn=luck.uniform(-50, 50), tilt=luck.uniform(-35, 35), lean=luck.uniform(-50, 50)):  # fmt: skip
            amber(m, size * (1.15 if k == 1 else 0.8), seed + k)


def stones(m):
    for x, y, w, deep, h, seed, turn, *gems in (
        # The great heap in the left corner in front.
        (-2.74, -1.68, 1.05, 1.0, 1.05, 1, 8, 0.12),
        (-2.12, -1.76, 0.86, 0.82, 0.68, 2, -14, 0.1),
        (-2.62, -0.96, 0.92, 0.76, 0.82, 3, 20, 0.09),
        (-2.0, -1.18, 0.66, 0.6, 0.44, 4, -8, 0.07),
        (-1.7, -1.96, 0.42, 0.38, 0.32, 5, 30),
        (-2.95, -0.48, 0.42, 0.4, 0.42, 6, 10),
        # Where the floor is dug up in the middle.
        (-0.35, -1.74, 0.5, 0.4, 0.26, 8, 12, 0.105),
        (-0.12, -1.98, 0.28, 0.24, 0.15, 9, 40),
        # Before the deck at the right, no higher than it.
        (1.3, -1.72, 0.5, 0.46, 0.3, 11, 24, 0.07),
        (1.72, -1.94, 0.6, 0.46, 0.36, 12, -12),
        (1.08, -2.0, 0.3, 0.28, 0.17, 13, 5),
        (2.22, -2.02, 0.44, 0.34, 0.24, 14, 14),
        # Under the pointing sign.
        (2.62, 0.38, 0.5, 0.42, 0.34, 16, -20, 0.08),
        (3.0, 0.3, 0.42, 0.5, 0.44, 17, 6),
        (2.3, 0.3, 0.27, 0.25, 0.16, 18, 30),
        (3.02, 0.82, 0.4, 0.42, 0.5, 19, 12),
        # Between the shed and the tunnel, and before the left deck.
        (1.33, 1.92, 0.34, 0.32, 0.36, 21, 15),
        (1.2, 1.62, 0.22, 0.22, 0.17, 22, -20),
        (-2.12, 0.64, 0.3, 0.28, 0.3, 24, 18),
        (-1.52, 0.2, 0.2, 0.17, 0.14, 25, -20),
        (-1.33, 0.05, 0.12, 0.11, 0.08, 26, 25),
    ):
        with m.at(x, y):
            boulder(m, w, deep, h, seed, turn, *gems)
    with m.at(-2.98, 0.0):  # one with snow on it, where the way into the ice begins
        boulder(m, 0.4, 0.32, 0.26, 28, 35)
        with m.at(0, 0, 0.25):
            m.ball(0.16, lambda face: SNOW if face.normal.z > 0 else "#cfe0f8", scale=(1.15, 0.9, 0.38), sides=16)
    luck = Random(8)
    spots = ((-1.05, -1.62), (-0.95, -1.95), (0.5, -1.55), (0.85, 0.35), (0.95, 0.2), (-1.2, -1.15), (0.75, -1.9), (1.95, 0.35), (-1.7, 0.02), (-0.85, 0.1), (0.62, 0.05), (2.15, 0.62), (-0.7, -1.95), (0.3, -2.02))  # fmt: skip
    for k, (x, y) in enumerate(spots):  # pebbles
        with m.at(x, y):
            boulder(m, luck.uniform(0.06, 0.13), luck.uniform(0.05, 0.09), luck.uniform(0.035, 0.065), 40 + k, luck.uniform(0, 90))


# --- wood ---


def boarding(m, outline, turn, wide, long, z, colors, seed=0, thick=0.035):
    """Old planks that fill a convex outline of points (x, y), laid along a direction, with gaps between them, grain and nails."""
    luck, a = Random(seed), math.radians(turn)
    local = [(x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)) for x, y in outline]
    (u1, u2), (v1, v2) = ((min(p[i] for p in local), max(p[i] for p in local)) for i in (0, 1))
    v, last = v1, -1
    with m.at(z=z, turn=turn):
        while v < v2 - 0.02:
            w = min(wide * luck.uniform(0.85, 1.2), v2 - v)
            w = v2 - v if v2 - v - w < 0.06 else w
            u = u1 - long * luck.uniform(0.1, 0.7)
            while u < u2:
                end = u + long * luck.uniform(0.8, 1.2)
                piece = local
                for axis, sign, limit in ((0, -1, u + 0.004), (0, 1, end - 0.004), (1, -1, v + 0.005), (1, 1, v + w - 0.005)):
                    piece = clipped(piece, lambda p, i=axis, s=sign, at=limit: s * (p[i] - at))
                kind = luck.choice([k for k in range(len(colors)) if k != last])
                last, color, high = kind, colors[kind], luck.uniform(-0.004, 0.004)
                u = end
                if len(piece) < 3 or max(p[0] for p in piece) - min(p[0] for p in piece) < 0.03:
                    continue
                rings = [[(*p, h) for p in ring] for ring, h in ((piece, -thick), (piece, high - 0.007), (inset(piece, 0.006), high))]
                m.loft(rings, lambda p, color=color: mixed(color, "#6a5038", 0.35 * patchy(p.x * 0.6, p.y * 5, 0.4, seed)), blend=True, open_ends=(True, False))  # fmt: skip
                left, right = min(p[0] for p in piece), max(p[0] for p in piece)
                nails = itertools.product((left + 0.035, right - 0.035), (v + w * 0.3, v + w * 0.7))
                if len(piece) == 4 and right - left > 0.25:
                    with m.at((left + right) / 2, v + w / 2, high):
                        grained(m, (right - left) * 0.9, w * 0.8, color, seed + round(u * 50), 3, luck.random() < 0.3)
                    for x, y in nails:
                        # A plank that ends at a slant is not under all four.
                        if any(
                            (bx - ax) * (y - ay) < (by - ay) * (x - ax) for (ax, ay), (bx, by) in itertools.pairwise([*piece, piece[0]])
                        ):
                            continue
                        with m.at(x, y, high):
                            m.lathe([(0.009, 0), (0, 0.004)], "#4e4238", sides=6, open_ends=(True, False))
            v += w


def flight(m, w, deep=0.15, count=2):
    """Steps down from a deck whose edge is on the origin, toward -Y, between two slanted boards."""
    for k in range(1, count + 1):
        with m.at(0, -0.1 - deep * (k - 0.5), DECK * (1 - k / (count + 1)) - 0.035):
            beam(m, w, deep - 0.015, 0.035, (PLANKS[2], PLANKS[0])[k % 2], k, 0.007, 4, 1)
        with m.at(0, -0.1 - deep * (k - 1) - 0.012, 0.012):
            m.box(w - 0.02, 0.012, DECK * (1 - k / (count + 1)) - 0.05, mixed(WOOD_DARK, "#2a1c14", 0.45))
    reach = -0.1 - deep * count - 0.03
    for s in (-1, 1):
        side = [(-0.06, 0), (-0.06, DECK + 0.03), (-0.13, DECK + 0.03), (reach, 0.075), (reach, 0)]
        m.loft([[(s * w / 2 + x, y, z) for y, z in side] for x in (-0.022, 0.022)], lambda face: EDGE if face.normal.z > 0.3 else POST)


def log_post(m, h, r=0.11, seed=0):
    """A round post with its bark on, and rings on its pale end."""
    trunk(m, h, r, POST, seed, 270, 1, 6)
    with m.at(z=h - 0.035):
        m.lathe([(r * 1.0, 0), (r * 1.09, 0.012), (r * 1.09, 0.03), (r * 0.98, 0.038)], "#c7a88c", sides=20, open_ends=(True, True))
    with m.at(z=h):
        cut_end(m, r, "#d3b79c")


def under_deck(m, a, b, braced=False):
    """The front of a deck between two points: a beam along its edge, and the dark below it, with braces before that."""
    with edge(m, a, b) as long:
        m.sheet([[(x, 0.02, z) for x in (-long / 2, long / 2)] for z in (0, DECK - 0.03)], "#33261f")
        with m.at(0, -0.045, DECK - 0.065):
            beam(m, long, 0.13, 0.08, EDGE, round(long * 10), 0.012, 4, 2)
        if braced:
            for x in (-0.28, 0.24):
                with m.at(x, -0.04):
                    beam(m, 0.085, 0.07, DECK - 0.06, "#9a7a5a", 3, 0.008, 2, sides=("front",))
            for x1, x2 in ((-0.6, -0.33), (-0.22, 0.18), (0.6, 0.29)):
                rough_beam(m, *((x1, 0.13, x2, 0.03) if x1 != -0.22 else (x1, 0.03, x2, 0.13)), 0.045, "#8d6f52", 0.045)


def loose_planks(m):
    """Lying across the floor, one of them broken."""
    shapes = (
        ((-0.5, -0.085), (0.02, -0.075), (0.12, -0.02), (0.5, 0.0), (0.49, 0.15), (0.08, 0.125), (-0.03, 0.075), (-0.5, 0.065)),
        ((-0.5, -0.07), (-0.08, -0.085), (0.05, -0.05), (0.5, -0.06), (0.5, 0.09), (0.02, 0.095), (-0.1, 0.065), (-0.5, 0.075)),
        ((-0.44, -0.05), (-0.36, -0.09), (0.46, -0.08), (0.5, 0.0), (0.44, 0.09), (-0.4, 0.08), (-0.33, 0.045), (-0.46, 0.02)),
        ((-0.18, -0.08), (0.12, -0.09), (0.17, -0.03), (0.11, 0.0), (0.19, 0.04), (0.13, 0.085), (-0.18, 0.08)),
    )
    for x, y, turn, shape, color, seed in (
        (-0.28, 0.33, 31, 0, OLD[0], 1),
        (0.05, 0.03, 34, 1, OLD[1], 2),
        (0.5, -0.12, 13, 2, OLD[2], 3),
        (-0.02, -0.5, 20, 3, OLD[2], 4),
        (0.5, -0.62, 36, 0, OLD[3], 5),
        (0.86, -0.86, 42, 1, OLD[4], 6),
    ):
        outline = [(px, py) for px, py in shapes[shape]]
        thick = 0.022
        with m.at(x, y, turn=turn):
            m.loft(
                [
                    [(px, py, z) for px, py in ring]
                    for ring, z in ((outline, 0.001), (outline, thick - 0.006), (inset(outline, 0.006), thick))
                ],
                lambda face, color=color: (
                    color
                    if face.normal.z > 0.9
                    else mixed(color, "#e8d8c0", 0.25)
                    if face.normal.z > 0.3
                    else mixed(color, "#4a3424", 0.55)
                ),
                open_ends=(True, False),
            )
            long = 0.95 if shape < 3 else 0.3
            for k in range(4):
                line = []
                for i in range(13):
                    t = i / 12
                    px = -long / 2 + long * t
                    inside = [(min(a[1] + (b[1] - a[1]) * (px - a[0]) / (b[0] - a[0]), 9)) for a, b in itertools.pairwise([*outline, outline[0]]) if (a[0] - px) * (b[0] - px) < 0]  # fmt: skip
                    if len(inside) < 2:
                        continue
                    low, high = min(inside), max(inside)
                    line.append((px, low + (high - low) * (0.2 + 0.2 * k + 0.04 * math.sin(i + k * 2 + seed)), thick + 0.001))
                m.sheet([[(px, py + s * 0.0022, pz) for px, py, pz in line] for s in (-1, 1)], mixed(color, "#4a3424", 0.4))


# --- light ---


def swing_ring(m, r, z, color):
    """The handle over a lantern."""
    m.tube([(r * math.cos(a), 0, z + r * math.sin(a)) for a in (math.pi * k / 10 for k in range(11))], r * 0.14, color, sides=8)


def chain(m, count, color, light):
    """So many links, upward from the origin."""
    for k in range(count):
        with m.at(z=0.075 * k, turn=90 * (k % 2) + 20):
            link = [(0.026 * math.cos(a), 0, 0.045 * math.sin(a)) for a in (math.tau * i / 12 for i in range(13))]
            m.tube(link, 0.0085, light if k % 2 else color, sides=6)


def hanging_lantern(m, up):
    """An old one with a flame behind glass between bars, on a chain so long. Its foot is on the origin."""
    blue, light, dark = "#414c72", "#7c8ab2", "#2b334e"
    m.lathe([(0.1, 0), (0.108, 0.012), (0.1, 0.035), (0.075, 0.045), (0.085, 0.06), (0.09, 0.09), (0.062, 0.105)], blue, sides=22, open_ends=(False, True))  # fmt: skip
    m.lathe([(0.055, 0.1), (0.078, 0.15), (0.078, 0.2), (0.05, 0.255)], "#d7ecf8", sides=20, material="glass", open_ends=(True, True))
    m.lathe([(0.012, 0.09), (0.016, 0.12), (0, 0.125)], dark, sides=10)
    m.lathe([(0.058, 0.25), (0.095, 0.262), (0.098, 0.275), (0.066, 0.3), (0.066, 0.33), (0.04, 0.35), (0, 0.355)], blue, sides=22)
    for z, r in ((0.004, 0.107), (0.262, 0.099)):
        with m.at(z=z):
            m.lathe([(r, 0), (r + 0.007, 0.006), (r, 0.012)], light, sides=22, open_ends=(True, True))
    for a in (math.tau * (k + 0.5) / 4 for k in range(4)):
        m.tube([(r * math.cos(a), r * math.sin(a), z) for r, z in ((0.098, 0.03), (0.1, 0.15), (0.092, 0.265))], 0.0075, light, sides=6)
    swing_ring(m, 0.045, 0.345, light)
    with m.at(z=0.42):
        chain(m, round((up - 0.4) / 0.075), blue, light)
    m.lamp(z=0.17, strength=1.0, reach=1.0)
    with m.at(0, -0.02, 0.16):
        m.moving("lampGlow", 0.15)
        m.moving("lampFlame", 0.5)


def round_lantern(m):
    """Broad and golden, behind bars, standing on the origin."""
    m.lathe([(0.1, 0), (0.108, 0.012), (0.1, 0.03), (0.085, 0.035)], IRON_DARK, sides=24)
    m.lathe([(0.085, 0.03), (0.116, 0.075), (0.122, 0.12), (0.112, 0.17), (0.085, 0.205)], lambda p: mixed("#f5b83a", "#fff0a8", soft((p.z - 0.03) / 0.16)), sides=28, material="glow", blend=True, open_ends=(True, True))  # fmt: skip
    for a in (math.tau * k / 9 for k in range(9)):
        m.tube([(r * math.cos(a), r * math.sin(a), z) for r, z in ((0.09, 0.025), (0.121, 0.075), (0.127, 0.12), (0.117, 0.17), (0.09, 0.21))], 0.006, "#8a6a2e", sides=5)  # fmt: skip
    for z, r in ((0.075, 0.12), (0.165, 0.117)):
        m.tube([(r * math.cos(a), r * math.sin(a), z) for a in (math.tau * k / 28 for k in range(29))], 0.0055, "#8a6a2e", sides=5)
    m.lathe([(0.088, 0.2), (0.1, 0.21), (0.096, 0.232), (0.062, 0.245), (0.062, 0.285), (0.07, 0.292), (0.05, 0.31), (0, 0.312)], IRON_DARK, sides=24)  # fmt: skip
    for s in (-1, 1):
        m.tube([(s * 0.062, 0, 0.29), (s * 0.066, 0, 0.36)], 0.008, IRON_DARK, sides=6)
    m.tube([(-0.075, 0, 0.36), (0.075, 0, 0.36)], 0.013, "#5d4a3a", sides=8)
    m.lamp(z=0.12, strength=1.3, reach=1.1)
    with m.at(0, -0.14, 0.12):
        m.moving("lampGlow", 0.4)


def square_lantern(m, w=0.42, h=0.36):
    """Very large, with small panes between bars and a roof, hanging from its ring. Its foot is on the origin."""
    dark, light = "#474b55", "#747a86"
    m.box(w + 0.07, w + 0.07, 0.035, dark, bevel=0.01)
    with m.at(z=0.035):
        m.box(w, w, h, lambda p: mixed("#f6bd45", "#fff4b8", 1 - math.hypot(p.x, p.z - h / 2) / w), material="glow", blend=True)
        for turn in (0, 90, 270):
            with m.at(turn=turn), m.at(0, -w / 2):
                glow = lambda p: mixed("#fff6c0", "#f3b53c", soft(math.hypot(p.x, p.z - h * 0.5) / (w * 0.62)))  # noqa: E731
                m.sheet([[(-w / 2 + w * i / 8, -0.002, h * k / 6) for i in range(9)] for k in range(7)], glow, blend=True, material="glow")
                for k in range(1, 4):
                    with m.at(-w / 2 + w * k / 4, -0.005):
                        m.box(0.013, 0.014, h, "#a87a2c")
                for k in range(1, 5):
                    with m.at(0, -0.006, h * k / 5 - 0.006):
                        m.box(w, 0.014, 0.012, "#a87a2c")
        for x, y in itertools.product((-w / 2, w / 2), repeat=2):
            with m.at(x, y):
                m.box(0.035, 0.035, h, dark, bevel=0.006)
    with m.at(z=h + 0.03):
        m.box(w + 0.11, w + 0.11, 0.035, light, bevel=0.01)
        with m.at(z=0.035):
            m.box(w + 0.09, w + 0.09, 0.12, dark, top=(0.5, 0.5), bevel=0.012)
            with m.at(z=0.115):
                m.box(0.17, 0.17, 0.035, light, bevel=0.01)
    swing_ring(m, 0.05, h + 0.215, light)
    m.lamp(0, -w * 0.7, h * 0.4, strength=0.9, reach=1.5)
    with m.at(0, -w / 2 - 0.05, h / 2 + 0.03):
        m.moving("lampGlow", 0.75)


# --- the deck at the back ---


def helmet(m):
    """Large and red, with its lamp, hanging on the wall by its strap: one looks at its front."""
    with m.at(tilt=78):
        m.lathe([(0.2, 0), (0.205, 0.012), (0.17, 0.022), (0.162, 0.07), (0.135, 0.13), (0.075, 0.17), (0, 0.18)], "#dd3a2a", sides=30)
        for turn in (0, 60, 120):
            ribs = [(0.166 * math.cos(a), 0, 0.02 + 0.166 * math.sin(a)) for a in (math.pi * k / 14 for k in range(1, 14))]
            with m.at(turn=turn + 90):
                m.tube(ribs, 0.011, "#f0604a", sides=6)
        band = lambda face: "#ffd52c" if math.floor(math.degrees(math.atan2(*face.calc_center_median()[:2])) / 24) % 2 else "#2f2b2e"  # noqa: E731
        m.lathe([(0.174, 0.026), (0.174, 0.058)], band, sides=30, smooth=False, open_ends=(True, True))
    with m.at(0.0, -0.17, -0.005, tilt=82):
        m.lathe([(0.055, 0), (0.075, 0.018), (0.08, 0.045), (0.068, 0.05)], "#e8c13a", sides=20, open_ends=(True, True))
        with m.at(z=0.04):
            m.lathe([(0.068, 0), (0.05, 0.01), (0, 0.016)], "#fff2b0", sides=20, material="glow")
    m.tube(curve([(-0.13, -0.05, -0.1), (-0.12, -0.07, -0.24), (0.0, -0.08, -0.3), (0.1, -0.06, -0.22), (0.13, -0.05, -0.1)], 14), 0.009, "#3c3638", sides=6)  # fmt: skip


def pictures_board(m, w, h):
    """Crumpled brown paper in a wooden frame, with four pictures pinned to it."""
    m.box(w, 0.02, h, "#4a4238")

    def at(x, z):
        folds = abs(wave(x * 4.2, z * 1.6, 2)) + 0.6 * abs(wave(x * 2.3 + z * 2.0, z * 0.6, 7))
        return x, -0.022 - 0.045 * min(1, folds), z

    nx, nz, half = 40, 22, w / 2 - 0.05
    rows = []
    for k in range(nz + 1):
        z = 0.05 + (h - 0.1) * k / nz
        ragged = 0.03 * wave(k * 0.5, 1.5)
        rows.append(
            [
                at((half + ragged * (abs(i / nx - 0.5) > 0.45)) * (2 * i / nx - 1), z + 0.02 * wave(i * 0.25, 4) * (k in (0, nz)))
                for i in range(nx + 1)
            ]
        )
    paper = lambda p: mixed("#cbbfa4", "#867b66", soft(0.5 + 1.1 * wave(p.x * 2.6 + p.z, p.z * 0.9, 4)))  # noqa: E731
    m.sheet(rows, paper, blend=True, smooth=True)
    for x, z, size, lean, color, kind in (
        (-0.27, 0.23, 0.21, 14, "#3a8fd8", "ice"),
        (0.0, 0.42, 0.19, -3, "#8d86b8", "hill"),
        (0.25, 0.3, 0.18, 5, "#43c8d6", "lamp"),
        (0.27, 0.54, 0.12, 0, "#cf4a35", "stamp"),
    ):
        with m.at(x, -0.075, z, lean=lean), m.at(z=-size / 2):
            m.box(size, 0.008, size, "#f6f7f4")
            with m.at(0, -0.006, size * 0.14):
                m.box(size * 0.76, 0.006, size * 0.72, color)
            with m.at(0, -0.01, size * 0.5):
                s = size * 0.3
                if kind == "ice":
                    patch(
                        m,
                        [(-s, -s * 0.6), (s, -s * 0.6), (s * 0.6, s * 0.1), (0.1 * s, s * 0.2), (-0.1 * s, s * 0.7), (-0.6 * s, 0)],
                        "#a8dcf6",
                        thick=0.004,
                    )
                elif kind == "hill":
                    patch(m, [(-s, -s * 0.8), (s, -s * 0.8), (s, 0), (0.2 * s, s * 0.6), (-0.4 * s, 0)], "#5c5580", thick=0.004)
                    with m.at(0.4 * s, -0.004, 0.75 * s):
                        dot(m, s * 0.22, "#f4e6c0")
                elif kind == "lamp":
                    for r, shade in ((0.95, "#e6fbff"), (0.65, "#2fa2b4"), (0.35, "#ffffff")):
                        with m.at(0, -0.003 - 0.002 * (1 - r)):
                            dot(m, s * r, shade, corners=16)
                else:
                    for up in (-0.5, 0.1, 0.7):
                        patch(
                            m,
                            [(-s * 0.8, up * s), (s * 0.8, up * s), (s * 0.8, (up + 0.3) * s), (-s * 0.8, (up + 0.3) * s)],
                            "#ffe0a8",
                            thick=0.004,
                        )
            with m.at(0, -0.012, size * 0.95):
                m.ball(0.013, "#d8362e", sides=8)
    for turn, long, high in ((0, w, h), (90, h, w), (180, w, h), (270, h, w)):
        with m.at(0, 0, h / 2, lean=turn), m.at(0, -0.035 - 0.002 * (turn // 90 % 2), -high / 2 - 0.035):
            beam(
                m,
                long + 0.073 - 0.006 * (turn // 90 % 2),
                0.085,
                0.07,
                ("#7d5b42", "#8a664a")[turn // 90 % 2],
                turn,
                0.01,
                3,
                sides=("front",),
            )
    for x, z in itertools.product((-1, 1), repeat=2):
        with m.at(x * w / 2, -0.082, h / 2 + z * h / 2):
            m.ball(0.013, "#3f332c", scale=(1, 0.6, 1), sides=8)


def striped(m, w, h):
    """Yellow and black at one end of a sign, facing -Y."""
    m.box(w, 0.04, h, "#2c2c30", bevel=0.005)
    for k in range(-1, 3):
        low = h * (k / 2.4 + 0.08)
        points = clipped([(-w / 2, low), (w / 2, low + w * 0.9), (w / 2, low + w * 0.9 + h * 0.2), (-w / 2, low + h * 0.2)], lambda p: p[1] - h + 0.008)  # fmt: skip
        points = clipped(points, lambda p: 0.008 - p[1]) if len(points) > 2 else points
        if len(points) > 2:
            patch(m, points, "#ffdc2c", y=-0.02, thick=0.004)


def dig_sign(m):
    w, h = 0.94, 0.36
    m.box(w + 0.24, 0.045, h + 0.035, "#3a3a3f", bevel=0.01)
    for s in (-1, 1):
        with m.at(s * (w / 2 + 0.055), -0.024, 0.018):
            striped(m, 0.1, h)
        with m.at(s * 0.3, 0.02, h):
            m.tube([(0, 0, 0), (0, 0.06, 0.12)], 0.012, IRON_DARK, sides=6)
    with m.at(0, -0.022, 0.018):
        m.box(w, 0.03, h, "#a9abb0", bevel=0.008)
        for x in (-0.36, 0.1, 0.2):  # light on it
            wide = 0.05 if x != 0.1 else 0.13
            patch(m, [(x, 0.012), (x + wide, 0.012), (x + wide + 0.1, h - 0.012), (x + 0.1, h - 0.012)], "#b9bbc0", y=-0.0152, thick=0.001)
        for x, z in itertools.product((-w / 2 + 0.035, w / 2 - 0.035), (0.035, h - 0.035)):
            with m.at(x, -0.016, z):
                m.ball(0.011, "#6d7078", scale=(1, 0.5, 1), sides=8)
        for z, text, wide in ((0.262, "DIG", 0.46), (0.1, "TEAM", 0.72)):
            with m.at(0, -0.016, z):
                m.text(text, 0.125, "#f4f6f8", depth=0.014, bold=0.025, width=wide)


def dial_phone(m):
    """An old red telephone with a dial, its receiver across it and a coiled cord."""
    red, dark, light = "#d4252b", "#8c1218", "#f0474a"

    def ring(w, y1, y2, z, r=0.018):
        corners = ((-w + r, y1 + r, 180), (w - r, y1 + r, 270), (w - r, y2 - r, 0), (-w + r, y2 - r, 90))
        turns = [(x, y, math.radians(a + step)) for x, y, a in corners for step in (0, 30, 60, 90)]
        return [(x + r * math.cos(a), y + r * math.sin(a), z) for x, y, a in turns]

    m.loft([ring(0.108, -0.1, 0.09, z) for z in (0, 0.014)], dark)
    m.loft([ring(0.104, -0.096, 0.086, 0.014), ring(0.1, -0.088, 0.084, 0.034), ring(0.078, -0.02, 0.078, 0.108), ring(0.07, -0.008, 0.07, 0.116)], red)  # fmt: skip
    with m.at(0, -0.062, 0.072, tilt=47):
        m.lathe([(0.066, 0), (0.066, 0.008), (0.06, 0.012), (0, 0.012)], light, sides=26)
        with m.at(z=0.012):
            m.lathe([(0.056, 0), (0.054, 0.004), (0.024, 0.004), (0.022, 0.007), (0, 0.007)], lambda face: "#f6e6dc" if math.hypot(*face.calc_center_median()[:2]) > 0.023 else "#d4252b", sides=26)  # fmt: skip
        for k in range(10):
            a = math.radians(60 + 30 * k)
            with m.at(0.04 * math.cos(a), 0.04 * math.sin(a), 0.0165):
                m.cyl(0.0078, 0.0006, "#8c1218", sides=10)
    for x in (-0.055, 0.055):
        m.tube([(x, 0.0, 0.142), (x, 0.006, 0.12), (x, 0.035, 0.114), (x, 0.064, 0.12), (x, 0.07, 0.142)], 0.008, dark, sides=6)
    with m.at(0, 0.035, 0.134):
        gear.telephone_receiver(m, light)
    coil, way = [], curve([(-0.12, 0.035, 0.115), (-0.16, 0.03, 0.05), (-0.165, -0.03, 0.013), (-0.11, -0.12, 0.012), (0.0, -0.13, 0.012), (0.09, -0.09, 0.014)], 90)  # fmt: skip
    for k, (x, y, z) in enumerate(way):
        a = k * 1.05
        coil.append((x + 0.009 * math.cos(a), y + 0.005 * math.cos(a), z + 0.009 * math.sin(a)))
    m.tube(coil, 0.004, "#5e1216", sides=4)


def table(m):
    w, deep, high = 0.84, 0.38, f.TABLE
    with m.at(z=high - 0.05):
        for k in range(3):
            with m.at(0, (k - 1) * deep / 3):
                beam(m, w - 0.012 * (k % 2), deep / 3 - 0.004, 0.05, ("#b07f5c", "#a87652", "#b8886a")[k], k + 3, 0.008, 4, k % 2)
    with m.at(z=high - 0.1):
        m.box(w - 0.12, deep - 0.08, 0.05, "#7c4c30", bevel=0.005)
    for x, y in itertools.product((-w / 2 + 0.05, w / 2 - 0.05), (-deep / 2 + 0.045, deep / 2 - 0.045)):
        with m.at(x, y):
            beam(m, 0.065, 0.065, high - 0.05, "#8f5c3c", round(x * 9), 0.008, 2, sides=("front", "left"))
    with m.at(-0.2, 0.02, high, turn=-8, scale=1.12):
        dial_phone(m)
    with m.at(0.2, -0.02, high + 0.002, turn=-14):
        rows = [
            [(x, y, 0.012 * max(0, y / 0.1) ** 2 + 0.004 * (abs(x) > 0.05)) for x in (-0.07, -0.035, 0, 0.035, 0.07)]
            for y in (-0.1, -0.05, 0, 0.05, 0.1)
        ]
        m.sheet(rows, "#f3efe2", smooth=True)
        with m.at(z=0.003):
            shield = [(-0.035, 0.03), (-0.035, -0.02), (0, -0.05), (0.035, -0.02), (0.035, 0.03)]
            m.sheet(
                [[(x, y, 0.001) for x, y in (shield[0], shield[4])][::1], [(x, y + 0.005, 0.001) for x, y in (shield[0], shield[4])]],
                "#4a4a50",
            )
            m.flakes([([(*p, 0.0012) for p in shield], "#6a6d76")])
            for y, x1, x2 in ((0.05, -0.05, 0.03), (0.066, -0.045, 0.05)):
                m.sheet([[(x1, y + dy, 0.004), (x2, y + dy, 0.004)] for dy in (0, 0.006)], "#4a4a50")


def tub(m):
    """A barrel of staves with hoops, a little open between its lids."""
    r, h, count = 0.155, 0.36, 14

    def size(z):
        return r * (0.86 + 0.2 * math.sin(math.pi * z / h))

    tones = ("#8d6448", "#7c553c", "#97704f", "#84593f")
    for k in range(count):
        a1, a2 = (math.tau * (k + share) / count for share in (0.03, 0.97))
        rows = [[(size(z) * math.cos(a), size(z) * math.sin(a), z) for a in (a1, (a1 + a2) / 2, a2)] for z in (h * i / 7 for i in range(8))]
        m.sheet(rows, tones[k * 3 % 4], smooth=True)
    m.lathe([(size(z) - 0.004, z) for z in (h * i / 7 for i in range(8))], "#3e2a1e", sides=28)
    m.lathe([(size(h) + 0.002, h - 0.02), (size(h), h + 0.008), (size(h) - 0.02, h + 0.008), (size(h) - 0.022, h - 0.012), (0, h - 0.012)], "#a87d5a", sides=28)  # fmt: skip
    for z in (0.045, 0.12, 0.25, 0.315):
        with m.at(z=z):
            m.lathe([(size(z) + 0.001, 0), (size(z) + 0.008, 0.004), (size(z + 0.028) + 0.008, 0.026), (size(z + 0.028), 0.03)], IRON, sides=28, open_ends=(True, True))  # fmt: skip


def tire_bed(m):
    """An old tire with a cushion in it, where a pet lives."""
    r = 0.2
    m.lathe([(0.12, 0.02), (0.13, 0), (0.18, 0), (r, 0.02), (r + 0.004, 0.05), (r, 0.085), (0.18, 0.105), (0.13, 0.105), (0.115, 0.085), (0.11, 0.05)], "#6d6f74", sides=36, open_ends=(True, True))  # fmt: skip
    for k in range(30):  # its tread
        with m.at(turn=12 * k), m.at(r, 0, 0.05):
            for z, lean in ((-0.026, 26), (0.02, -26)):
                with m.at(z=z, tilt=lean):
                    m.box(0.02, 0.02, 0.038, "#8a8c92")
    for size, z in ((0.168, 0.106), (0.142, 0.106)):
        with m.at(z=z):
            m.lathe([(size + 0.004, -0.003), (size, 0.003), (size - 0.004, -0.003)], "#909298", sides=36, open_ends=(True, True))
    woolly(m, [(0.13, 0.03, 0.2), (0.125, 0.05, 0.6), (0.08, 0.06, 0.9), (0, 0.055, 1)], ("#7d8dac", "#aebcd6"), around=40)
    m.spot("petHome", z=0.06)


def first_aid(m):
    red, dark = "#c4272e", "#8a171d"
    m.box(0.32, 0.17, 0.2, red, bevel=0.025)
    with m.at(z=0.125):
        m.box(0.327, 0.177, 0.012, dark, bevel=0.003)
    for w, h in ((0.13, 0.044), (0.044, 0.13)):
        with m.at(0, -0.09, 0.09 - h / 2):
            m.box(w, 0.014, h, "#b9bcc4", bevel=0.003)
    for x in (-0.1, 0.1):
        with m.at(x, -0.088, 0.115):
            m.box(0.035, 0.014, 0.035, "#8d929c", bevel=0.004)
    m.tube(bent([(-0.07, 0, 0.195), (-0.07, 0, 0.255), (0.07, 0, 0.255), (0.07, 0, 0.195)], 0.03), 0.014, "#6d7078", sides=8)
    for x in (-0.07, 0.07):
        with m.at(x, 0, 0.195):
            m.box(0.045, 0.045, 0.02, "#565a63", bevel=0.005)


def back_deck(m):
    p, a, b, c, e, g = CORNERS
    boarding(m, (a, b, (b[0], e[1]), g, p), 36.5, 0.15, 0.62, DECK, PLANKS, 3)
    boarding(m, (b, c, e, (b[0], e[1])), 90, 0.15, 0.7, DECK, PLANKS, 8)
    for outline in ((g, p, a, b, (b[0], e[1])), ((b[0], e[1]), b, c, e), ((-0.4, 2.2), (1.38, 2.2), (1.38, 3.1), (-0.4, 3.1))):
        m.flakes([([(*at, DECK - 0.045) for at in outline], "#33261f")])
    boarding(m, ((SHED - 0.58, 2.25), (SHED + 1.0, 2.25), (SHED + 1.0, 3.06), (SHED - 0.58, 3.06)), 90, 0.15, 0.8, DECK, PLANKS[1:4], 5)
    under_deck(m, p, a)
    under_deck(m, a, b)
    under_deck(m, b, c, braced=True)
    under_deck(m, c, e)
    with edge(m, a, b) as long:
        flight(m, long - 0.26)
    for (x, y), h, r, seed in ((a, 0.36, 0.115, 1), (b, 0.36, 0.12, 2), (c, 0.36, 0.12, 5)):
        with m.at(x, y - 0.02):
            log_post(m, h, r, seed)
    with m.at(-1.3, 1.5, DECK, turn=36.5):
        table(m)
        m.spot("call", 0, -0.42, turn=180)
    with m.at(-0.72, 1.92, DECK):
        tub(m)
        with m.at(z=0.35, scale=1.12):
            round_lantern(m)
    with m.at(-1.8, 1.06, DECK):
        tire_bed(m)
    with m.at(-1.8, 0.5, turn=-30):
        first_aid(m)
    with m.at(-1.52, 2.0, 0.72, turn=4):
        pictures_board(m, 0.92, 0.62)
    with m.at(-1.54, 1.88, 1.5, turn=4, lean=-4):
        dig_sign(m)
    with m.at(-0.73, 1.93, 1.68, lean=9):
        helmet(m)


# --- the shed ---


def red_planks(m, a, b, low, high, colors, wide=0.13):
    """An upright wall of planks from one point (x, y) to another, seen from its right side."""
    with edge(m, a, b) as long:
        count = max(1, round(long / wide))
        w = long / count
        m.sheet([[(x, 0.012, z) for x in (-long / 2 - 0.03, long / 2 + 0.03)] for z in (low, high)], mixed(colors[0], "#1c0c10", 0.6))
        for k in range(count):
            x = -long / 2 + w * (k + 0.5)
            with m.at(x, 0.004 * (k % 3), low):
                m.sheet(
                    [[(s * (w / 2 - 0.004), 0, z) for s in (-1, 1)] for z in (0, (high - low) / 2, high - low)], colors[k * 2 % len(colors)]
                )
                with m.at(0, -0.0008, (high - low) / 2, tilt=90), m.at(turn=90):
                    grained(m, (high - low) * 0.9, w * 0.8, colors[0], k + round(a[0] * 9), 2, k % 3 == 1)


def shed(m):
    """Over the stair by which guests come down: a steep roof of overlapping boards on posts."""
    ridge, slope, front = 1.98, 38.0, 1.5
    down, across = math.sin(math.radians(slope)), math.cos(math.radians(slope))
    with m.at(SHED):
        for s in (-1, 1):
            for k in range(4):  # each lies on the one below it
                u = 0.13 + 0.265 * k
                start = front + 0.03 * math.sin(k * 2.1 + s)
                with m.at(s * across * u, (start + 2.32) / 2, ridge - down * u, lean=s * (slope - 7)):
                    beam(m, 0.33, 2.32 - start, 0.05, ROOF[(k * 3 + (s > 0) * 2) % 4], k + 9 * s, 0.01, 3, sides=("top",))
            with m.at(s * across * 0.52, front + 0.09, ridge - 0.1 - down * 0.52, lean=s * slope):  # below its front edge
                beam(m, 1.02, 0.07, 0.1, RED_LIGHT, 4 + s, 0.01, 3, sides=("front",))
            with m.at(s * 0.61, 1.7, DECK - 0.01):
                beam(m, 0.17, 0.15, 1.2, RED, 6 + s, 0.014, 4, 1, sides=("front", "left" if s > 0 else "right"))
            for x, away in ((0.665, s), (0.56, -s)):  # its sides, seen from outside and from inside
                a, b = ((s * x, 1.74), (s * x, 2.26))[::away]
                red_planks(m, a, b, DECK, 1.42, (RED, "#8a464e", "#a35860") if away == s else (RED_DARK, "#6b3038", "#532229"))
        with m.at(0, (front + 2.3) / 2, ridge - 0.035):
            m.box(0.17, 2.3 - front + 0.04, 0.085, ROOF[1], bevel=0.02)
        dark = (RED_DARK, "#6b3038", "#532229", "#64303a")
        # The stair goes up toward the back, and then to the right, out of sight.
        for a, b in (((-0.6, 2.2), (-0.6, 3.05)), ((-0.6, 3.05), (0.98, 3.05)), ((0.98, 3.05), (0.98, 2.62)), ((0.98, 2.62), (0.62, 2.62)), ((0.62, 2.62), (0.62, 2.2))):  # fmt: skip
            red_planks(m, a, b, 0.0, 1.9, dark)
        for k in range(4):
            with m.at(-0.22, 2.02 + 0.16 * k, DECK + 0.125 * (k + 1) - 0.045):
                beam(m, 0.7, 0.17, 0.045, PLANKS[(k * 2 + 1) % 5], k, 0.008, 4, k % 2)
            for s in (-0.27, 0.27):
                with m.at(-0.22 + s, 2.06 + 0.16 * k, DECK):
                    m.box(0.06, 0.05, 0.125 * (k + 1) - 0.045, WOOD_DARK)
        with m.at(-0.22, 2.8, DECK + 0.575):
            beam(m, 0.72, 0.48, 0.05, PLANKS[0], 5, 0.008, 5, 1)
        for k in range(5):
            with m.at(0.23 + 0.14 * k, 2.84, DECK + 0.625 + 0.105 * (k + 1) - 0.045):
                beam(m, 0.17, 0.38, 0.045, PLANKS[(k + 2) % 5], k + 6, 0.008, 3)
        rail = [(-0.55, 2.62, 1.12), (-0.55, 3.0, 1.12), (0.14, 3.0, 1.12), (0.9, 3.0, 1.68)]
        m.tube(rail, 0.024, "#c08a48", sides=8)
        for x, y, z in (*rail[:3], (0.5, 3.0, 1.38)):
            m.tube([(x, y, z - 0.29), (x, y, z)], 0.02, "#a8763c", sides=8)
        with m.at(0.1, 2.35, 1.5):
            m.lamp(strength=0.9, reach=1.6, color="#ffd09a")
        # What it is inside of, seen from behind.
        around = [(-0.7, 2.24), (1.08, 2.24), (1.08, 3.14), (-0.7, 3.14)]
        snow = lambda u, v: 1.86 + 0.24 * (max(0, 1 - abs(u) ** 3) * max(0, 1 - abs(v) ** 3)) ** 0.6 * (1 + 0.25 * wave(u * 2, v * 2, 3))  # noqa: E731
        across, back = [k / 7 - 1 for k in range(15)], [k / 4 - 1 for k in range(9)]
        m.sheet([[(0.19 + 0.9 * u, 2.69 + 0.46 * v, snow(u, v)) for u in across] for v in back], lambda p: shades_of_ice(0.3 + 0.7 * soft((p.z - 1.95) / 0.13)), blend=True)  # fmt: skip
        m.sheet([[(*around[i], z) for i in (1, 2, 3, 0)] for z in (BELOW, 1.0, 1.9)], "#33509c")
        with m.at(0.33, 1.86, DECK, turn=-14), m.at(tilt=-10, lean=6):
            pickaxe(m)
        with m.at(0.26, 1.72, DECK, turn=12), m.at(tilt=-9, lean=22):
            spade(m)


def pickaxe(m):
    """Standing on its handle, its head along X."""
    m.tube(curve([(0, 0, 0), (0.012, 0, 0.2), (-0.004, 0, 0.42), (0, 0, 0.62)], 12), 0.019, "#8a5c3c", sides=9)
    with m.at(z=0.545):
        ribs = []
        for k in range(13):
            t = k / 6 - 1
            size = 0.007 + 0.024 * (1 - abs(t)) ** 0.7
            x, z = 0.25 * t, -0.085 * t * t
            ribs.append([(x, -size, z - size * 0.7), (x, size, z - size * 0.7), (x, size, z + size * 0.7), (x, -size, z + size * 0.7)])
        m.loft(ribs, lambda face: "#a9b2bb" if face.normal.z > 0.3 else IRON)
        with m.at(z=-0.035):
            m.lathe([(0.03, 0), (0.034, 0.01), (0.034, 0.06), (0.03, 0.07)], IRON_DARK, sides=12)


def spade(m):
    """Its blade down, before what it leans on."""
    m.tube([(0, 0, 0.17), (0, 0, 0.52)], 0.016, "#c39a68", sides=8)
    m.tube(bent([(-0.05, 0, 0.6), (-0.04, 0, 0.53), (0.04, 0, 0.53), (0.05, 0, 0.6), (-0.05, 0, 0.6)], 0.012), 0.013, IRON, sides=7)
    rows = []
    for k in range(7):
        t = k / 6
        half = 0.075 * min(1, 0.12 + 1.9 * t) if t < 0.85 else 0.062
        rows.append([(half * u, -0.03 * (1 - u * u) - 0.004, 0.22 * t - 0.01) for u in (-1, -0.5, 0, 0.5, 1)])
    m.sheet(rows, lambda face: IRON_LIGHT if face.calc_center_median().x < 0 else "#c2cbd4", smooth=True)
    m.sheet([[(x, y + 0.008, z) for x, y, z in row[::-1]] for row in rows], IRON)
    m.tube([(0, -0.026, 0.1), (0, -0.01, 0.23)], 0.02, IRON_DARK, sides=7)


# --- the cart ---


def rails(m):
    path = [on_track(-0.12 + k * 1.12 / 80) for k in range(81)]
    far = [0.0, *itertools.accumulate((b - a).length for a, b in itertools.pairwise(path))]

    def along(s):
        i = min(79, sum(at <= s for at in far) - 1)
        way = (path[i + 1] - path[i]).normalized()
        return path[i] + way * (s - far[i]), Vector((way.y, -way.x, 0))

    dark = lambda y: 0.9 * soft((y - 1.8) / 0.75)  # noqa: E731  deep in the tunnel
    for k in range(math.floor(far[-1] / 0.23)):
        p, side = along(0.1 + 0.23 * k)
        with m.at(p.x, p.y, 0.002, turn=math.degrees(math.atan2(side.y, side.x)) + 4 * math.sin(k * 2.3)):
            beam(m, 0.58 + 0.05 * math.sin(k * 1.7), 0.1, 0.035, mixed(OLD[k * 2 % 5], "#15161d", dark(p.y)), k, 0.007, sides=("top",))
            for x in (-0.2, 0.2) if p.y < 2.4 else ():
                with m.at(x, 0, 0.035):
                    m.box(0.07, 0.045, 0.012, IRON_DARK)
    for s in (-1, 1):
        rings = []
        for k in range(49):
            p, side = along(far[-1] * k / 48.001)
            shape = ((-0.024, 0.036), (0.024, 0.036), (0.009, 0.046), (0.009, 0.062), (0.017, 0.066), (0.017, 0.078), (-0.017, 0.078), (-0.017, 0.066), (-0.009, 0.062), (-0.009, 0.046))  # fmt: skip
            rings.append([tuple(p + side * (0.17 * s + x) + Vector((0, 0, z))) for x, z in shape[::-1]])
        m.loft(rings, lambda face: mixed("#b8c3cd" if face.normal.z > 0.6 else "#6d7a86", "#15161d", dark(face.calc_center_median().y)))


def cart(m, detail=True):
    """A riveted tub on struts and spoked wheels. It rolls along Y, and its front is toward -Y."""

    def ring(z, wide, deep):
        return [(-wide, -deep, z), (wide, -deep, z), (wide, deep, z), (-wide, deep, z)]

    tone = lambda face: IRON_LIGHT if face.normal.z > 0.5 else mixed(IRON, "#5b6875", 0.7 * abs(face.normal.x))  # noqa: E731
    outer = [ring(0.15, 0.1, 0.17), ring(0.22, 0.17, 0.235), ring(0.41, 0.215, 0.29)]
    inner = [ring(0.41, 0.195, 0.27), ring(0.23, 0.15, 0.215)]
    m.loft([*outer, *inner], lambda face: "#465260" if face.calc_center_median().z > 0.225 and face.normal.dot(face.calc_center_median() * Vector((1, 1, 0))) < 0 else "#38434f" if face.normal.z > 0.9 and face.calc_center_median().z < 0.3 else tone(face))  # fmt: skip
    for turn, long, out in ((0, 0.43, 0.29), (90, 0.58, 0.215), (180, 0.43, 0.29), (270, 0.58, 0.215)):  # its rim
        with m.at(turn=turn), m.at(0, -out - 0.004, 0.385):
            m.box(long + 0.045, 0.034, 0.045, IRON_LIGHT, bevel=0.008)
    if detail:
        for turn, long, low, high in ((0, 0.36, 0.235, 0.29), (90, 0.5, 0.17, 0.215), (180, 0.36, 0.235, 0.29), (270, 0.5, 0.17, 0.215)):
            for k, (z, share) in itertools.product(range(5), ((0.245, 0.13), (0.355, 0.71))):
                y = low + (high - low) * share
                with m.at(turn=turn), m.at(long * (k / 4 - 0.5) * (0.84 + 0.16 * share), -y - 0.002, z):
                    m.ball(0.0095, IRON_LIGHT, scale=(1, 0.6, 1), sides=6)
    for s in (-1, 1):  # what the tub hangs in, before and behind
        with m.at(0, s * 0.3):
            for x in (-0.13, 0.13):
                m.tube([(x, 0, 0.115), (0, 0.0, 0.3)], 0.018, IRON_LIGHT, sides=6)
            with m.at(0, -0.022, 0.3, tilt=90):
                m.lathe([(0.036, -0.02), (0.036, 0.018), (0.02, 0.024), (0, 0.024)], IRON_LIGHT, sides=14)
        with m.at(0, s * 0.3, 0.095):
            m.box(0.36, 0.05, 0.04, IRON, bevel=0.008)
        with m.at(s * 0.13, 0, 0.1):
            m.box(0.045, 0.62, 0.045, IRON_DARK, bevel=0.008)
    for y in (-0.17, 0.17):
        with m.at(-0.2, y, 0.135, lean=90):
            m.cyl(0.014, 0.4, IRON_DARK, sides=8, smooth=True)
        for s in (-1, 1):
            with m.at(s * 0.17, y, 0.135, lean=90):
                for r, thick, off in ((0.057, 0.034, 0), (0.07, 0.01, -0.013 * s)):
                    with m.at(z=off - thick / 2):
                        m.lathe(
                            [(r, 0), (r, thick), (r * 0.74, thick), (r * 0.74, 0), (r, 0)], IRON_LIGHT, sides=18, open_ends=(True, True)
                        )
                m.ball(0.02, "#c2cbd4", sides=8)
                for a in (math.pi * k / 4 for k in range(4)):
                    m.tube([(0.05 * c * math.cos(a), 0.05 * c * math.sin(a), 0) for c in (-1, 1)], 0.008, IRON, sides=5)


def model_ride(m):
    """A small cart on a bit of track that dips and rises, with a carved penguin that waves and a pet behind it."""
    line = [(0.0, -0.42 + 0.84 * k / 10, 0.05 * (k / 5 - 1) ** 2) for k in range(11)]
    for s in (-1, 1):
        m.tube([(s * 0.095, y, z + 0.035) for _, y, z in line], 0.014, IRON_LIGHT, sides=6)
    for k in range(1, 10, 2):
        with m.at(*line[k]):
            beam(m, 0.32, 0.075, 0.025, OLD[k % 5], k, 0.005, 2)
    with m.at(0, 0, 0.018, scale=0.56):
        cart(m, detail=False)
    with m.at(0, -0.04, 0.17):
        body = lambda face: "#fff6ea" if face.normal.y < -0.45 and face.calc_center_median().z < 0.09 else "#f08a2a"  # noqa: E731
        m.lathe([(0.07, 0), (0.08, 0.05), (0.07, 0.1), (0.058, 0.13), (0.05, 0.165), (0.025, 0.19), (0, 0.195)], body, sides=20)
        with m.at(0, -0.058, 0.132):
            m.ball(0.024, "#ffc62e", scale=(1.3, 1.2, 0.55), sides=10)
        for s in (-1, 1):
            with m.at(s * 0.02, -0.046, 0.165):
                m.ball(0.014, "#ffffff", scale=(0.9, 0.6, 1.2), sides=8)
                with m.at(0, -0.008):
                    m.ball(0.006, "#1c1c20", sides=6)
        m.tube([(0.06, 0, 0.09), (0.12, -0.01, 0.13), (0.14, -0.02, 0.2)], 0.018, "#f08a2a", sides=7)  # it waves
        m.tube([(-0.06, 0, 0.09), (-0.11, -0.02, 0.09), (-0.14, -0.05, 0.12)], 0.018, "#f08a2a", sides=7)
    with m.at(0, 0.11, 0.22):
        m.ball(0.052, "#6d7079", sides=12)
        for k in range(7):
            a = math.tau * k / 7
            with m.at(0.03 * math.cos(a), 0.03 * math.sin(a), 0.03, tilt=-30 * math.sin(a), lean=30 * math.cos(a)):
                m.lathe([(0.014, 0), (0, 0.05)], "#7d818b", sides=6)
        for s in (-1, 1):
            with m.at(s * 0.018, -0.045, 0.01):
                m.ball(0.014, "#ffffff", scale=(1, 0.6, 1), sides=8)


def ride_sign(m):
    """On two posts over the rails, with the small cart on it."""
    a, b = (1.27, 1.62), (2.86, 1.24)
    for (x, y), r, high in ((a, 0.055, 1.5), (b, 0.095, 1.72)):
        with m.at(x, y):
            trunk(m, high, r, "#b7995f", round(x * 3), 270, 2, 6)
            with m.at(z=high - 0.03):
                m.lathe([(r, 0), (r * 1.18, 0.015), (r * 1.18, 0.05), (r, 0.06)], "#d8bd80", sides=18)
            with m.at(z=high + 0.03):
                cut_end(m, r, "#e6cf9a")
    with edge(m, a, b, 0.485, 0.11, 1.12):
        outline = [(-0.8, 0.02), (0.79, -0.03), (0.81, 0.35), (-0.79, 0.4)]
        m.slab(outline, 0.055, WOOD_DARK, back_face=True)
        for k in range(3):
            low = [0.02 + 0.115 * k, 0.12 + 0.115 * k]
            points = [(-0.775, low[0] + 0.012), (0.765, low[0] - 0.03), (0.775, low[1] - 0.03), (-0.77, low[1] + 0.012)]
            with m.at(0, -0.014):
                m.slab(points, 0.02, ("#8d6147", "#96694c", "#875b42")[k], back_face=True)
            with m.at(0, -0.0145, sum(low) / 2 - 0.009, tilt=90), m.at(turn=-1.6):
                grained(m, 1.5, 0.09, "#8d6147", k + 20, 3, 1)
        for k, (letter, x, size) in enumerate(zip("CARTRIDES", (-0.6, -0.44, -0.29, -0.16, 0.08, 0.2, 0.33, 0.47, 0.6), (0.19, 0.14, 0.14, 0.15, 0.19, 0.14, 0.14, 0.14, 0.15))):  # fmt: skip
            with m.at(x, -0.018, 0.185 - 0.028 * x + 0.012 * math.sin(k * 2.2), lean=1.6 + 5 * math.sin(k * 1.7)):  # painted by hand
                m.text(letter, size, "#f7f3ea", depth=0.014, bold=0.012)
        for x, z in ((-0.74, 0.07), (-0.74, 0.35), (0.75, 0.02), (0.75, 0.3)):
            with m.at(x, -0.018, z):
                m.ball(0.013, "#3f332c", scale=(1, 0.6, 1), sides=8)
    with m.at(1.48, 1.44, 1.511, turn=-52, scale=0.98):
        model_ride(m)


def timbers(m):
    """What holds the tunnel up: posts, a lintel, and beams and planks crossed before and over it."""
    warm, dark = ("#a8906a", "#8f7a58", "#b9a076"), "#5f5140"
    with m.at(*MOUTH, turn=-23):
        for s in (-1, 1):
            with m.at(s * 0.62, -0.17):
                beam(m, 0.13, 0.13, 1.42, warm[1], 3 + s, 0.014, 4, 1, sides=("front", "left", "right"))
        with m.at(0, -0.17, 1.4):
            beam(m, 1.56, 0.14, 0.13, warm[0], 8, 0.014, 4, 2)
        for x1, z1, x2, z2, wide, color, y in (
            (-0.3, 1.3, -0.33, 2.42, 0.13, warm[0], -0.24),
            (0.06, 1.3, 0.02, 2.36, 0.1, warm[1], -0.24),
            (0.5, 0.05, 0.86, 1.95, 0.1, warm[2], -0.27),
            (0.9, 0.04, 0.6, 1.0, 0.09, dark, -0.23),
            (0.28, 2.3, 0.92, 1.4, 0.09, warm[1], -0.3),
            (0.36, 1.62, 0.95, 2.22, 0.08, dark, -0.25),
            (-0.78, 0.2, -0.5, 1.25, 0.08, dark, -0.25),
        ):
            with m.at(0, y):
                rough_beam(m, x1, z1, x2, z2, wide, color, 0.07)
                for x, z in ((x1 + (x2 - x1) * t, z1 + (z2 - z1) * t) for t in (0.06, 0.94)):
                    with m.at(x, -0.072, z):
                        m.ball(0.013, "#4a4038", scale=(1, 0.6, 1), sides=6)
    # The beam that the great lantern hangs from.
    m.tube([(2.32, 2.1, 2.24), (2.24, 1.2, 2.24)], 0.05, "#8f7a58", sides=8)
    with m.at(2.255, 1.36, 1.6, turn=-9):
        square_lantern(m)
    with m.at(2.255, 1.36, 2.24):
        chain(m, 1, "#4b4b50", "#77777d")


def pointing_sign(m):
    """What they dig for, and which way."""
    w, h = 0.78, 0.66
    for x in (-0.2, 0.22):
        with m.at(x, 0.05):
            beam(m, 0.07, 0.05, 0.75, WOOD, round(x * 9), 0.008, 3, sides=("front",))
    with m.at(0, 0, 0.42):
        m.box(w, 0.035, h, "#443f30")
        for turn, long, high in ((0, w, h), (90, h, w), (180, w, h), (270, h, w)):
            with m.at(0, 0, h / 2, lean=turn), m.at(0, -0.02 - 0.002 * (turn // 90 % 2), -high / 2 - 0.03):
                beam(
                    m,
                    long + 0.063 - 0.006 * (turn // 90 % 2),
                    0.075,
                    0.06,
                    ("#cdb677", "#bfa668")[turn // 90 % 2],
                    turn + 1,
                    0.012,
                    3,
                    sides=("front",),
                )
        with m.at(0, -0.045):
            for x, z, bw, bh, seed in ((-0.09, 0.24, 0.26, 0.15, 31), (0.13, 0.23, 0.22, 0.13, 32), (0.0, 0.25, 0.2, 0.18, 33)):
                with m.at(x, 0.01, z):
                    boulder(m, bw, 0.1, bh, seed)
            for x, z, size, long, seed in ((0.02, 0.45, 0.15, 2.3, 3), (-0.25, 0.31, 0.09, 1.9, 4), (0.17, 0.27, 0.085, 1.6, 6)):
                with m.at(x, -0.045, z, lean=8 * (seed % 3 - 1)):
                    amber(m, size, seed, long)
        arrow = [(-0.24, 0.085), (0.1, 0.075), (0.1, 0.035), (0.26, 0.1), (0.1, 0.17), (0.1, 0.13), (-0.24, 0.125)]
        patch(m, arrow, "#f8f8f4", y=-0.018, thick=0.014)


def ore_box(m):
    """Where miners tip what they have found, between small stones that came with it."""
    w, deep, h = 0.52, 0.34, 0.26
    for s in (-1, 1):
        for k in range(2):
            with m.at(0, s * deep / 2, 0.012 + 0.125 * k):
                beam(m, w, 0.032, 0.118, OLD[(k + (s > 0)) % 3], k + s, 0.006, 3, 1)
            with m.at(s * (w / 2 - 0.016), 0, 0.012 + 0.125 * k):
                beam(m, 0.032, deep - 0.03, 0.118, OLD[(k + 1) % 3], k + 5, 0.006, 3, sides=("top", "left", "right"))
        for x in (-1, 1):
            with m.at(x * (w / 2 - 0.05), s * (deep / 2 + 0.02)):
                m.box(0.07, 0.02, h + 0.01, "#7d6248", bevel=0.005)
                for z in (0.07, 0.195):
                    with m.at(0, s * 0.012, z):
                        m.ball(0.011, IRON_DARK, scale=(1, 0.6, 1), sides=6)
    with m.at(z=0.1):
        m.box(w - 0.05, deep - 0.05, 0.05, STONE_DARK)
    luck = Random(3)
    for k in range(24):
        x, y = luck.uniform(-0.2, 0.2), luck.uniform(-0.11, 0.11)
        with m.at(x, y, 0.17 + 0.07 * (1 - abs(x) / 0.22) * (k % 3 > 0), turn=luck.uniform(0, 180), tilt=luck.uniform(-30, 30)):
            if k % 3:
                amber(m, luck.uniform(0.065, 0.095), k, 1.4)
            else:
                boulder(m, 0.11, 0.09, 0.07, k)


# --- the deck at the right ---


def by_hatch(more=0.0):
    """The corners of the hatch, or of what is so much larger all around, counterclockwise from its left front one."""
    x, y, turn, u, v = HATCH
    a = math.radians(turn)
    corners = ((-u - more, -v - more), (u + more, -v - more), (u + more, v + more), (-u - more, v + more))
    return [(x + p * math.cos(a) - q * math.sin(a), y + p * math.sin(a) + q * math.cos(a)) for p, q in corners]


def hatch(m):
    """Open, with a ladder down to a light far below."""
    x, y, turn, u, v = HATCH
    low = -0.75
    corners = by_hatch()
    levels = (low, -0.4, -0.1, DECK - 0.01)
    # Narrower farther down, clear of the ice.
    rows = [
        [(x + (px - x) * wide, y + (py - y) * wide, z) for px, py in (*corners[::-1], corners[-1])]
        for z, wide in zip(levels, (0.62, 0.68, 0.76, 1))
    ]
    tinted(m, rows, [[shade] * 5 for shade in ("#ffc56a", "#d08a4a", "#7d5034", "#5a4030")])
    m.sheet([[(*corners[0], low), (*corners[1], low)], [(*corners[3], low), (*corners[2], low)]], "#ffd27a", material="glow")
    with m.at(x, y, DECK, turn=turn):
        for k, (px, py, w, deep) in enumerate(
            (
                (0, -v - 0.028, 2 * u + 0.12, 0.06),
                (0, v + 0.028, 2 * u + 0.12, 0.06),
                (-u - 0.028, 0, 0.06, 2 * v),
                (u + 0.028, 0, 0.06, 2 * v),
            )
        ):
            with m.at(px, py, -0.03):
                beam(m, w, deep, 0.06, ("#8d5f3e", "#7d5236")[k // 2], k + 2, 0.008, 1, sides=("top",))
        for s in (-0.09, 0.09):  # the ladder, against its far side
            m.tube([(u - 0.16, s, low), (u - 0.03, s, 0.24)], 0.017, "#c39a68", sides=6)
        for k in range(6):
            z = 0.16 - 0.13 * k
            at = u - 0.16 + 0.13 * (z - low) / (0.24 - low)
            m.tube([(at, -0.09, z), (at, 0.09, z)], 0.013, "#a87c4c", sides=5)
        with m.at(u + 0.05, 0, 0.03, turn=-90), m.at(tilt=-9):  # its lid, turned up behind the ladder
            for k in range(3):
                with m.at((k - 1) * 2 * v / 3, 0, 0):
                    beam(m, 2 * v / 3 - 0.006, 0.03, 2 * u, GOLDEN_PLANKS[k], k + 30, 0.007, 2, sides=("front",))
            for z in (0.1, 0.36):
                with m.at(0, -0.022, z):
                    beam(m, 2 * v - 0.06, 0.02, 0.05, POST, 7, 0.005, 1, sides=("front",))
            m.tube(
                [(0.045 * math.cos(t), -0.035, 0.2 + 0.045 * math.sin(t)) for t in (math.tau * i / 16 for i in range(13))],
                0.008,
                IRON_LIGHT,
                sides=5,
            )
    m.lamp(x, y, 0.05, "#ffc46a", 0.7, 0.5)
    m.way_to("caveMine", x, y, DECK + 0.12)


def right_deck(m):
    a, b, c, e = RIGHT
    x, y, turn, u, v = HATCH
    way = Vector((math.cos(math.radians(turn)), math.sin(math.radians(turn))))
    along = lambda p: (p[0] - x) * way.x + (p[1] - y) * way.y  # noqa: E731
    across = lambda p: (p[1] - y) * way.x - (p[0] - x) * way.y  # noqa: E731
    before, after = (clipped((b, c, e, a), lambda p, s=s: s * across(p) + v) for s in (1, -1))
    beside = clipped(clipped((b, c, e, a), lambda p: across(p) - v), lambda p: -across(p) - v)
    left, right = (clipped(beside, lambda p, s=s: s * along(p) + u) for s in (1, -1))
    for k, outline in enumerate((before, after, left, right)):  # around the hatch
        m.flakes([([(*at, DECK - 0.045) for at in outline], "#4a3820")])
        boarding(m, outline, turn, 0.17, 0.75, DECK, GOLDEN_PLANKS, 12 + k)
    hatch(m)
    under_deck(m, a, b)
    under_deck(m, b, c)
    with edge(m, a, b) as long:
        flight(m, long - 0.26)
    for (x, y), h, r, seed in ((a, 0.34, 0.12, 3), (b, 0.34, 0.125, 4), ((2.14, -1.6), 0.38, 0.15, 7)):
        with m.at(x, y):
            log_post(m, h, r, seed)
    m.lamp(2.5, -0.8, 0.75, "#ffd45e", 0.75, 1.3)
    for t in (0.14, 0.38):  # to sit on its edge, their feet on the steps
        with edge(m, a, b, t, -0.03, DECK):
            m.spot("sit")
    # A thick old beam that stands on end, with a block on it that shows its grain.
    with m.at(2.68, -1.75, turn=-10):
        for k in range(3):
            with m.at((k - 1) * 0.12, 0):
                beam(m, 0.117, 0.32, 0.56, ("#5d463a", "#6a5042", "#54403a")[k], k + 4, 0.012, 5, 1, sides=("front",))
        with m.at(z=0.55):
            w, h = 0.5, 0.26
            m.box(w, 0.44, h, lambda face: "#dcbf5c" if face.normal.z > 0.5 else "#b9ad9a", bevel=0.02)
            spiral = [
                (0.155 * (1 - k / 44) * math.cos(k * 0.36) * 1.35, 0.155 * (1 - k / 44) * math.sin(k * 0.36) * 0.72) for k in range(42)
            ]
            m.tube([(x, -0.2205, h / 2 + z) for x, z in spiral], 0.0075, "#857a6a", sides=4)
            for x, z in ((-0.24, 0.1), (0.24, 0.16)):
                m.tube([(x, -0.2205, z - 0.08), (x * 0.86, -0.2205, z), (x * 0.95, -0.2205, z + 0.09)], 0.005, "#857a6a", sides=4)
            for x in (-0.12, -0.04, 0.14):  # split along its edge
                m.flakes([([(x, -0.215, h + 0.0015), (x + 0.03, -0.215, h + 0.0015), (x + 0.03, -0.1, h + 0.0015)], "#7a6228")])
            with m.at(z=h):
                grained(m, 0.46, 0.36, "#a8893c", 3, 5, 1)


def ways(m):
    (ax, ay), (bx, by) = CORNERS[1:3]

    def beside(t, out, z):
        """A point on the way over the steps of the back deck, from its edge outward."""
        turn = math.atan2(by - ay, bx - ax)
        return ax + (bx - ax) * t + out * math.sin(turn), ay + (by - ay) * t - out * math.cos(turn), z

    m.aisle(
        (SHED + 0.72, 2.84, DECK + 1.05),
        (SHED - 0.1, 2.8, DECK + 0.625),
        (SHED - 0.22, 2.62, DECK + 0.6),
        (SHED - 0.22, 1.88, DECK),
        (0.0, 1.515, DECK),
        (-0.55, 1.5, DECK),
        beside(0.58, 0.03, DECK),
        beside(0.58, 0.44, 0),
        (0.0, 0.05, 0),
        (0.5, -0.4, 0),
        (0.85, -0.55, 0),
    )
    m.side_way("call", beside(0.58, 0.03, DECK), (-1.0, 1.2, DECK))
    m.side_way("rocks", (0.0, 0.05), (-0.9, -0.1), (-1.08, -0.85))
    m.side_way("middle", (0.5, -0.4), (0.12, -0.9))
    m.side_way("cart", (0.5, -0.4), (0.67, -0.22))
    out = (-0.793, 0.61)
    (x1, y1), (x2, y2) = RIGHT[:2]
    x, y = x1 + (x2 - x1) * 0.72, y1 + (y2 - y1) * 0.72
    m.stairs(
        "right", (x + out[0] * 0.46, y + out[1] * 0.46, 0), (x, y, DECK), (x - out[0] * 0.3, y - out[1] * 0.3, DECK), (2.38, -0.97, DECK)
    )
    for x, y, turn in ((-1.42, -1.1, -100), (-1.24, -1.62, -80), (-0.76, -1.5, 62), (0.04, -1.42, -48)):
        m.spot("mine", x, y, turn=turn)
    with m.at(0.32, 0.98):
        ore_box(m)
        m.spot("tip", 0, -0.46, turn=180)
    for x, y, turn in ((-0.32, -0.52, 10), (0.62, -1.2, -8)):
        with m.at(x, y, turn=turn):
            d.chat(m)


def build(m):
    with m.at(W / 2, D / 2):
        m.inside = m.here().x, m.here().y
    ground(m)
    cave(m)
    stones(m)
    back_deck(m)
    shed(m)
    rails(m)
    turned = math.degrees(math.atan2(BEND[1] - START[1], BEND[0] - START[0])) - 90
    with m.at(*START):
        with m.piece("cart"):
            cart(m)
            with m.at(0, 0.02, 0.31):  # a board to sit on
                m.box(0.32, 0.16, 0.02, PLANKS[0], bevel=0.005)
        m.spot("cartRide", z=0.34, turn=turned)
    timbers(m)
    ride_sign(m)
    with m.at(2.66, 0.66, turn=-26):
        pointing_sign(m)
    right_deck(m)
    loose_planks(m)
    with m.at(-2.1, 1.4, 0.9, scale=1.4):
        hanging_lantern(m, 0.84)
    hook = ((1.375, 2.085), (1.38, 2.062), (1.4, 2.052), (1.42, 2.062), (1.426, 2.095), (1.46, 2.132), (1.68, 2.14))
    m.tube([(-2.1, y, z) for y, z in hook], 0.011, "#2b334e", sides=6)  # holds its chain, from the snow on the wall
    ways(m)
    with m.at(*CLEFT):
        m.way_to("undergroundPool", 0, 0, 0.62)
    with m.at(-2.75, 0.76, 1.34):  # the tip of an icicle over the way into the ice
        m.moving("drip", 1.34)
