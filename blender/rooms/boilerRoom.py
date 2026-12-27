"""Below the night club: an old red boiler with a fire in it, crates, and cabinets full of old newspapers in the light of one lamp."""

import itertools
import math
from random import Random

import decor as d
import furniture as f
from drawn import arc, grained
from furniture import D, H, W
from goods import hoop, plate
from mathutils import Vector
from rough import mixed, patchy, rough_beam
from shapes import bent, lying, patch

FLOOR, FLOOR_DARK, LIT, LIT_MOST = "#cfb873", "#a3956a", "#f0d679", "#f9e9b4"
RED, RED_DARK, RED_LIGHT = "#a03c3e", "#6a262b", "#c2686a"
BODY_RED, FLUE_RED, FLANGE = "#8c3033", "#b43430", ("#b04c49", "#eaa79b")
BRASS, BRASS_DARK, BRASS_LIGHT = "#d39a58", "#9a6430", "#f3cb94"
STEEL, STEEL_DARK, STEEL_LIGHT = "#a9a5c0", "#77738f", "#d5d2e4"
PIPE, PIPE_DARK, PIPE_LIGHT = "#6b8fc0", "#48648f", "#a9c6e6"
IRON, IRON_DARK, IRON_LIGHT = "#858794", "#4a4b57", "#c3c5cf"
GREEN, GREEN_DARK, GREEN_LIGHT, GREEN_TOP = "#5f9a6c", "#3c6f4a", "#8fc096", "#a3bcb5"
DOOR_GREEN, DOOR_LIGHT, DOOR_DARK = "#8fae7e", "#a5c493", "#55774b"
WOOD = ("#d6ad72", "#c79c62", "#dcb980", "#bd9156")
CARDBOARD, PALE = "#d3c69c", "#eceae2"
COAL = ("#2a2c36", "#3a3d4a", "#22242c")

BOILER = (-2.42, -0.45)
FIRE_DOOR = 28
"""How far to its right the boiler's fire door is."""
DOOR = (-1.0, 0.62, 1.2)
"""The green door to the pool: the middle of its foot, and how wide and high it is. BOILER_DOOR in src/render/roomParts.ts."""
CHEST = 1.12
LADDER = 2.3
LAMP = (0.42, 1.42, 1.5)
"""The middle of the lamp's lower edge."""


def shiny(color, light, dark=None):
    """The color of something round and polished: a streak of light on it, and a dark side below."""

    def shade(face):
        up = face.normal.dot(Vector((-0.35, -0.55, 0.76)))
        return light if up > 0.93 else dark if dark and up < -0.25 else color

    return shade


def skin(m, spots, color, sides=20, open_ends=(False, False)):
    """A pipe of changing width: through points, each with the way it goes there and its radius."""
    rings = []
    for p, way, r in spots:
        frame = Vector(way).to_track_quat("Z", "Y")
        turns = [math.tau * k / sides for k in range(sides)]
        rings.append([tuple(Vector(p) + frame @ Vector((r * math.cos(a), r * math.sin(a), 0))) for a in turns])
    m.loft(rings, color, smooth=True, open_ends=open_ends)


def sleeve(m, p, way, r, long, color, sides=16):
    """A short thicker piece around a pipe, with rounded edges."""
    p, way = Vector(p), Vector(way).normalized()
    ends = ((-0.5, 0.9), (-0.4, 1), (0.4, 1), (0.5, 0.9))
    skin(m, [(p + way * long * k, way, r * by) for k, by in ends], color, sides)


def pipe(m, points, r, colors, corner=0.08, sleeves=True):
    """A pipe with round bends and a sleeve on either side of each. `colors` are its own, that of its light and its dark side."""
    points = [Vector(p) for p in points]
    m.tube(bent(points, corner), r, shiny(*colors), sides=12)
    if not sleeves:
        return
    for a, b, c in zip(points, points[1:], points[2:]):
        for other in (a, c):
            way = other - b
            if way.length > 2.2 * corner:
                sleeve(m, b + way.normalized() * (corner + r * 0.5), way, r * 1.32, r * 1.1, shiny(*colors))


def rivets(m, spots, r=0.011, color=RED_DARK):
    for p in spots:
        with m.at(*p):
            m.ball(r, color, sides=6)


# --- the room itself ---


def back_shade(p):
    """Lit by the lamp in circles that get darker, and dark at the top."""
    base = mixed("#a0d0ee", "#437fb9", (p.z - 0.25) / 1.6)
    far = math.hypot((p.x - LAMP[0]) * 0.86, p.z - 0.62)
    lit = mixed("#bfe3f7", base, max(0, far - 0.35) / 1.3)
    side = min(1, max(0, (abs(p.x - LAMP[0]) - 1.7) / 1.6))
    return mixed(mixed(lit, base, max(0, (p.z - 1.25) / 0.5)), "#4d88b8", 0.55 * side)


def left_shade(p):
    """Blue-green and darker toward the front and the top, with the shadows of the boiler's pipes."""
    y, z = p.x, p.z  # along the wall, from the front to the back
    color = mixed("#7dbcda", "#419ac7", (z - 0.3) / 1.2)
    color = mixed(color, "#2272a6", max(0, (z - 1.2) / 0.8) * 0.8 + max(0, (-0.9 - y) / 1.6) * 0.6)
    chimney = abs(y + 0.1 + 0.42 * max(0, 1.25 - z)) - 0.17 - 0.12 * max(0, 0.7 - z)
    brass = abs(z - 1.42 + 0.3 * (y - 0.9)) - 0.045 if y > 0.1 else 1
    return mixed(color, "#2272a2", 0.6 * max(0, min(1, 0.5 - min(chimney, brass) / 0.12)))


def right_shade(p):
    """Grey-blue, with a dark corner at the top toward the front, where the lamp doesn't reach."""
    z = p.z
    color = mixed("#a9c0d6", "#6d90b8", (z - 0.3) / 1.3)
    return mixed(color, "#5f83af", max(0, (z - 1.2) / 0.8))


def corner(x):
    """Where the dark corner at the top of the right wall begins."""
    return 1.87 - 0.02 * (x + D / 2) - 0.022 * (x + D / 2) ** 2


def lighter(shade, share):
    return lambda p: mixed(shade(p), "#eef8fc", share)


def painted(m, x1, x2, z1, z2, shade, step=0.055):
    """A piece of wall that faces -Y with a color of its own for every point."""
    across, up = max(1, round((x2 - x1) / step)), max(1, round((z2 - z1) / step))
    rows = [[(x1 + (x2 - x1) * i / across, -0.004, z1 + (z2 - z1) * k / up) for i in range(across + 1)] for k in range(up + 1)]
    m.sheet(rows, shade, blend=True)


def between(m, x1, x2, low, high, out, shade):
    """The part of a wall that faces -Y between two curves over x."""
    count = max(2, round((x2 - x1) / 0.035))
    xs = [x1 + (x2 - x1) * i / count for i in range(count + 1)]
    for a, b in itertools.pairwise(xs):
        lows, highs = (low(a), low(b)), (high(a), high(b))
        if highs[0] - lows[0] > 0.001 or highs[1] - lows[1] > 0.001:
            rows = [[(x, -out, z + max(0, top - z) * k / 5) for x, z, top in zip((a, b), lows, highs)] for k in range(6)]
            m.sheet(rows, shade, blend=True)


def dome(middle, wide, high, foot=0.2):
    """The upper edge of a round light on a wall."""
    return lambda x: foot + high * math.sqrt(max(0, 1 - ((x - middle) / wide) ** 2))


def skirting(m, x1, x2, color, rail):
    """A tall board at the foot of a wall that faces -Y, with a rounded rail on top. `color` is a function of the place along it."""
    count = max(1, round((x2 - x1) / 0.3))
    profile = [(-0.004, 0), (-0.042, 0), (-0.042, 0.255), (-0.034, 0.268), (-0.004, 0.268)]
    rows = [[(x1 + (x2 - x1) * i / count, y, z) for i in range(count + 1)] for y, z in profile[1:]]
    m.sheet(rows, lambda p: color(p.x), blend=True)
    with m.at((x1 + x2) / 2, 0, 0.268):
        f.strip(m, x2 - x1, [(-0.004, 0), (-0.004, 0.034), (-0.03, 0.034), (-0.046, 0.024), (-0.046, 0.008), (-0.034, 0)], rail)


def shell(m):
    """Floor and walls, painted as the lamp lights them."""
    x, wide, high = DOOR
    left, right = x - wide / 2, x + wide / 2
    with m.at(W / 2, D / 2):
        m.inside = m.here().x, m.here().y
        m.wall_at = m.here().y - 0.004 * m._matrix.median_scale
    with m.at(z=-0.1):
        m.box(W, D, 0.096, FLOOR)

    def floor(p):
        dark = max(0, (-p.x - 2.0) / 1.4) + max(0, (-p.y - 1.4) / 2.2) + max(0, (p.x - 2.5) / 2.4)
        return mixed(mixed(FLOOR, FLOOR_DARK, dark * 0.75), "#b79f5e", 0.25 * patchy(p.x, p.y, 0.5, 2))

    m.sheet([[(-W / 2 + W * i / 48, -D / 2 + D * k / 34, 0) for i in range(49)] for k in range(35)], floor, blend=True)
    middle = Vector((0.3, 0.1))
    turns = [math.tau * k / 120 for k in range(121)]

    def uneven(a):
        return 1 + 0.012 * math.sin(a * 9) + 0.01 * math.sin(a * 23 + 1)

    def pool(share, a):
        """It ends at the walls."""
        far = share * uneven(a)
        return min(middle.x + 2.82 * far * math.cos(a), W / 2 - 0.045), min(middle.y + 2.02 * far * math.sin(a), D / 2), 0.0035

    def lit(p):
        x, y = (p.x - middle.x) / 2.82, (p.y - middle.y) / 2.02
        share = math.hypot(x, y) / uneven(math.atan2(y, x))
        color = mixed(LIT_MOST, LIT, share * 0.8 if share < 0.67 else 0.85 + (share - 0.69) * 0.7)
        return floor(p) if share > 0.985 else color

    rows = [[pool(share, a) for a in turns] for share in (1, 0.965, 0.88, 0.78, 0.69, 0.655, 0.52, 0.36, 0.2, 0.0001)]
    m.sheet(rows, lit, blend=True)
    # Light that falls down past the ladder.
    square = [(2.42, 1.36), (1.62, 1.14), (2.0, 0.42), (2.78, 0.52)]
    a, b, c, e = square
    rows = [[(*Vector(c).lerp(Vector(e), u / 6).lerp(Vector(b).lerp(Vector(a), u / 6), v / 6), 0.0075) for u in range(7)] for v in range(7)]
    m.sheet(rows, lambda p: mixed("#fffbea", "#f7e5a9", math.hypot(p.x - 2.15, p.y - 0.92) / 0.75), blend=True)

    with m.at(0, D / 2):
        f.pierced(m, -W / 2, W / 2, H, "#5d93c0", [(left, right, 0, high)])
        for x1, x2, z1, z2 in ((-W / 2, left, 0.25, H), (left, right, high, H), (right, W / 2, 0.25, H)):
            painted(m, x1, x2, z1, z2, back_shade)
        for x1, x2 in ((-W / 2, left - 0.12), (right + 0.12, W / 2)):
            skirting(m, x1, x2, lambda x: mixed("#a3bccd", "#7296b0", abs(x - LAMP[0]) / 3), "#b9cedb")
        # Round lights with clear edges, one in another, and one at each side of them.
        rounds = [((-2.15, 0.95, 0.72), 0.16), ((2.35, 0.9, 0.66), 0.16), ((LAMP[0], 1.95, 1.18), 0.2), ((LAMP[0], 1.3, 0.98), 0.38)]
        for k, (each, share) in enumerate(rounds):
            top, first, last = dome(*each), max(-W / 2, each[0] - each[1]), min(W / 2, each[0] + each[1])
            pieces = (
                (first, min(left, last), lambda _: 0.29),
                (max(right, first), last, lambda _: 0.29),
                (max(left, first), right, lambda _: high),
            )
            for x1, x2, low in pieces:
                if x2 > x1:
                    between(m, x1, x2, low, top, 0.0055 + 0.0012 * k, lighter(back_shade, share))
    with m.at(-W / 2, 0, turn=90):
        f.pierced(m, -D / 2, D / 2 + f.WALL_THICK, H, "#2f86b5", [])
        painted(m, -D / 2, D / 2, 0.25, H, left_shade)
        skirting(m, -D / 2, D / 2, lambda y: mixed("#2a6f9c", "#5b9dc0", (y + 2.2) / 4.4), "#8fb6cf")
    with m.at(W / 2, 0, turn=-90):
        f.pierced(m, -D / 2 - f.WALL_THICK, D / 2, H, "#7f9dc1", [])
        painted(m, -D / 2, D / 2, 0.25, H, right_shade)
        between(m, -D / 2, D / 2, corner, lambda _: H, 0.0055, lambda p: mixed("#456b9b", "#2c4c7a", (p.z - 1.5) / 0.4))
        between(m, -D / 2, 0.1, lambda _: 0.29, dome(-1.75, 1.75, 0.8), 0.0055, lighter(right_shade, 0.22))
        between(m, -D / 2, -0.95, lambda _: 0.29, dome(-2.1, 1.1, 0.62), 0.0067, lighter(right_shade, 0.36))
        skirting(m, -D / 2, D / 2, lambda y: mixed("#4b9ac6", "#2c7aae", (y + 2.2) / 4.4), "#a9bfd3")
    f.edging(m, "#6fa6cf", "#2f6a9b", "#93b9d6")
    # Cracks in the plaster.
    for x, z, turns_at, turn in (
        (-2.55, 1.62, ((0.1, -0.05), (0.13, -0.16), (0.22, -0.2)), 0),
        (2.86, 0.62, ((0.05, 0.08), (0.03, 0.17)), 0),
    ):
        with m.at(x, D / 2 - 0.0055, z, turn=turn):
            crack(m, turns_at)
    for y, z, line in ((-1.35, 0.66, ((0.1, 0.05), (0.13, 0.15), (0.24, 0.2))), (1.5, 1.55, ((-0.09, -0.06), (-0.12, -0.16)))):
        with m.at(-W / 2 + 0.0055, y, z, turn=90):
            crack(m, line)
        with m.at(W / 2 - 0.0055, y + 0.2, z + 0.1, turn=-90):
            crack(m, line)


def crack(m, line):
    """A thin dark line on a wall that faces -Y, from the origin through points (x, z), pointed at its end."""
    points = [(0, 0), *line]
    rows = []
    for s in (-1, 1):
        rows.append(
            [
                (x - s * 0.0035 * (1 - k / (len(points) - 1)), 0, z + s * 0.0035 * (1 - k / (len(points) - 1)))
                for k, (x, z) in enumerate(points)
            ]
        )
    m.sheet(rows if line[0][0] > 0 else [row[::-1] for row in rows][::-1], "#3f76a4")


def green_doorway(m):
    """Crooked green beams around the door, as on its other side, and a short way to the pool behind it. The door itself opens."""
    _, wide, high = DOOR
    half = wide / 2
    for s in (-1, 1):
        rough_beam(m, s * (half + 0.066), 0.0, s * (half + 0.048), high + 0.06, 0.12, DOOR_GREEN, 0.12)
        with m.at(s * (half + 0.009), 0.05):
            m.box(0.022, 0.18, high, DOOR_DARK)
        with m.at(s * (half - 0.008), 0.1):  # what it closes against
            m.box(0.045, 0.06, high, DOOR_DARK)
    rough_beam(m, -half - 0.16, high + 0.075, half + 0.15, high + 0.06, 0.13, DOOR_LIGHT, 0.15)
    with m.at(0, 0.06, high - 0.006):
        m.box(wide, 0.16, 0.012, DOOR_DARK)
    with m.at(0, 0.1, high - 0.06):  # nothing shows above the closed door
        m.box(wide, 0.06, 0.06, DOOR_DARK)
    with m.at(0, 0.03):
        m.box(wide + 0.02, 0.2, 0.012, "#8d8f7a", bevel=0.004)
    x1, x2, y1, y2, tall = -0.42, 0.8, 0.125, 0.84, 1.27
    glow = {"material": "glow", "blend": True}
    m.sheet(
        [[(x, y, 0.001) for x in (x1, 0, x2 + 0.35)] for y in (0.04, 0.45, y2)], lambda p: mixed("#b9ad7c", "#6f8db6", p.y / 0.5), **glow
    )
    # The edge of the pool, its water, and the ice behind it.
    with m.at(0.19, 0.63):
        m.box(1.5, 0.07, 0.03, "#eef2fa", bevel=0.01, material="glow")
    water = [[(x, y, 0.012) for x in (x1, x2 + 0.2)] for y in (0.66, y2)]
    m.sheet(water, lambda p: mixed("#5f9fdc", "#a5cdf0", (p.y - 0.66) / 0.18), **glow)

    def ice(p):
        """In folds, as the walls around the pool."""
        fold = 0.5 + 0.5 * math.sin(p.x * 13 + 0.8 * math.sin(p.z * 4))
        return mixed(mixed("#2c53ac", "#88a9e2", fold), "#24428c", 0.5 * p.z / tall)

    m.sheet([[(x1 + (x2 + 0.1 - x1) * i / 26, y2, tall * k / 6) for i in range(27)] for k in range(7)], ice, **glow)
    m.sheet([[(x1, y, z) for y in (y1, y2)] for z in (0, tall)], lambda p: "#335a99", **glow)
    # Aslant, as one that is seen from its edge throws a line of shadow through the wall.
    m.sheet([[(x2, y2, z), (x2 + 0.35, y1, z)] for z in (0, tall)], lambda p: "#335a99", **glow)
    m.sheet([[(x, y, tall) for x in (x2 + 0.35, x1)] for y in (y1, y2)], lambda p: "#2b4c86", **glow)
    for k in range(9):  # snow on the edge behind the water
        with m.at(x1 + 0.05 + k * 0.17, y2 - 0.03, 0.03):
            m.ball(0.1, "#eaf3ff", scale=(1.2, 0.5, 0.45 + 0.2 * math.sin(k * 2)), sides=10, material="glow")


# --- the boiler ---

BODY = (
    (0.13, 0.415),
    (0.99, 0.415),
    (0.995, 0.442),
    (1.075, 0.442),
    (1.085, 0.43),
    (1.13, 0.405),
    (1.2, 0.34),
    (1.26, 0.262),
    (1.29, 0.24),
)
"""The height and the radius of its side, from below to the neck."""


def radius(z):
    for (low, a), (high, b) in itertools.pairwise(BODY):
        if z <= high:
            return a + (b - a) * max(0, (z - low) / (high - low))
    return BODY[-1][1]


def on_boiler(a, z, out=0.0):
    """A point on its side, `a` degrees around from its front to its right."""
    r = radius(z) + out
    return r * math.sin(math.radians(a)), -r * math.cos(math.radians(a)), z


def boiler_red(p):
    """Older and darker in patches, and paler where it bulges."""
    a = math.atan2(p.x, -p.y)
    worn = patchy(a * 1.3, p.z * 1.6, 0.42, 3)
    color = mixed(BODY_RED, "#5c1f23", 0.75 * max(0, worn - 0.5) * 2)
    color = mixed(color, RED_LIGHT, 0.7 * max(0, 0.42 - worn) * 2 + (0.35 if 0.99 < p.z < 1.08 else 0))
    color = mixed(color, RED_DARK, 0.5 * max(0, 1 - (p.z - 0.13) / 0.25))
    return polished(color, a)


def polished(color, a):
    """With a streak of light to the right of its front, and darker toward its left."""
    shine = math.exp(-(((math.degrees(a) - 56) / 13) ** 2)) + 0.4 * math.exp(-(((math.degrees(a) - 24) / 5) ** 2))
    return mixed(mixed(color, "#e6a8a2", 0.55 * shine), "#3d1218", 0.4 * math.exp(-(((math.degrees(a) + 75) / 32) ** 2)))


def glossy(color, a):
    """As on the chimney: a broad streak of light on its right, a thin one on its left, and dark between them."""

    def near(middle, wide):
        return math.exp(-(((math.degrees(a) - middle) / wide) ** 2))

    color = mixed(color, "#6b1a1b", 0.75 * near(-32, 24))
    return mixed(color, "#f0ab9b", min(1, 0.85 * near(40, 17) + 0.5 * near(-74, 11)))


def boiler_plate(m, a1, a2, z1, z2, color, step=0.075):
    """A piece riveted onto its side, from one angle to another and one height to another."""
    across, up = max(2, round((a2 - a1) / 8)), max(1, round((z2 - z1) / 0.05))
    grid = [[on_boiler(a1 + (a2 - a1) * i / across, z1 + (z2 - z1) * k / up, 0.009) for i in range(across + 1)] for k in range(up + 1)]
    m.sheet(grid, color)
    edge = [*grid[0], *[row[-1] for row in grid[1:]], *grid[-1][-2::-1], *[row[0] for row in grid[-2:0:-1]]]
    inner = [on_boiler(math.degrees(math.atan2(x, -y)), z, -0.004) for x, y, z in edge]
    m.sheet([[*inner, inner[0]], [*edge, edge[0]]], mixed(color, "#1c0a0c", 0.35))
    wide = math.radians(a2 - a1) * radius((z1 + z2) / 2)
    across, up = max(1, round((wide - 0.03) / step)), max(1, round((z2 - z1 - 0.03) / step))
    in_a, in_z = (a2 - a1) * 0.018 / wide, 0.018
    spots = [(a1 + in_a + (a2 - a1 - 2 * in_a) * i / across, z) for i in range(across + 1) for z in (z1 + in_z, z2 - in_z)]
    spots += [(a, z1 + in_z + (z2 - z1 - 2 * in_z) * k / up) for k in range(1, up) for a in (a1 + in_a, a2 - in_a)]
    rivets(m, [on_boiler(a, z, 0.011) for a, z in spots], 0.0085, mixed(color, "#1c0a0c", 0.5))


def boiler_foot(m):
    """It flares toward the floor and has arches cut into it, between which it stands on four feet."""
    turns = [360 * k / 96 for k in range(97)]

    def low(a):
        """How high the lower edge is there."""
        away = abs((a - 28 + 45) % 90 - 45)  # from the middle of an arch
        return 0 if away > 27 else 0.085 * min(1, (27 - away) / 5) ** 0.6

    def ring(share, thick=0.0):
        rows = []
        for a in turns:
            z = low(a) + (0.165 - low(a)) * share
            r = 0.425 + 0.07 * (1 - z / 0.165) ** 1.5 - thick
            rows.append((r * math.sin(math.radians(a)), -r * math.cos(math.radians(a)), z))
        return rows

    shade = lambda p: mixed(RED_DARK, mixed(RED, RED_LIGHT, 0.35), p.z / 0.15)  # noqa: E731
    m.sheet([ring(k / 3) for k in range(4)], shade, blend=True, smooth=True)
    m.sheet([ring(0, 0.03), ring(0)], RED_DARK)
    m.sheet([ring(1, 0.03)[::-1], ring(0, 0.03)[::-1]][::-1], "#2c1013")
    with m.at(z=0.15):
        m.cyl(0.4, 0.02, "#241014", sides=24)
    with m.at(z=0.16):
        hoop(m, [(0.42, 0), (0.446, 0.004), (0.446, 0.045), (0.42, 0.05)], RED_LIGHT, sides=48)


def boiler_side(m):
    """Its skin, with a hole where the fire is, seams, bands and rivets."""
    count = 72
    hole = (FIRE_DOOR - 15, FIRE_DOOR + 15)
    turns = [hole[0] + 360 * k / count for k in range(count + 1)]
    heights = [0.17, 0.27, 0.33, 0.43, 0.53, 0.65, 0.78, 0.9, 0.99]
    for z1, z2 in itertools.pairwise(heights):
        around = [a for a in turns if a >= hole[1]] if 0.33 <= z1 < 0.65 else turns
        m.sheet([[on_boiler(a, z) for a in around] for z in (z1, z2)], boiler_red, blend=True, smooth=True)
    m.sheet([[on_boiler(a, z) for a in turns] for z in [z for z, _ in BODY[1:]]], boiler_red, blend=True, smooth=True)
    for z in (0.225, 0.945):
        rivets(m, [on_boiler(360 * k / 34, z, 0.002) for k in range(34)], 0.0115)
    rivets(m, [on_boiler(360 * k / 30 + 4, 1.036, 0.002) for k in range(30)], 0.011)
    for a in (-22, 75, 165, 255):  # where its plates meet
        m.sheet([[on_boiler(a + s, z, 0.0015) for s in (-0.6, 0.6)] for z in (0.215, 0.6, 0.99)], "#3a1418")
        rivets(m, [on_boiler(a + s, z / 100, 0.002) for z in range(30, 92, 7) for s in (-3.4,)], 0.0095)
    for a in (20, 140, 260):
        m.sheet([[on_boiler(a + s, z, 0.0015) for s in (-0.6, 0.6)] for z in (1.09, 1.13, 1.2, 1.26)], "#3a1418")
        rivets(m, [on_boiler(a + 5, z, 0.002) for z in (1.115, 1.16, 1.2, 1.235)], 0.009)
    boiler_plate(m, 34, 66, 1.105, 1.225, "#b45a5c")
    boiler_plate(m, -62, -34, 0.66, 0.86, "#8d3336")
    boiler_plate(m, 81, 106, 0.42, 0.6, "#b04a4c")
    boiler_plate(m, 4, 20, 0.8, 0.925, "#b9575a")


def flue(m):
    """It leans to the left, and then goes straight up through a crinkled bend."""
    with m.at(z=1.28):
        m.lathe([(0.262, 0), (0.262, 0.03), (0.232, 0.045), (0.232, 0.075), (0.2, 0.09), (0.2, 0.1)], lambda p: "#8d3336", sides=32)
    lean, long = -20, 0.62

    def red(p):
        a = math.atan2(p.x, -p.y)
        return glossy(mixed(FLUE_RED, "#8f2825", patchy(a, p.z, 0.4, 7) * 0.6), a)

    way = Vector((math.sin(math.radians(lean)), 0, math.cos(math.radians(lean))))
    foot, bend = Vector((0, 0, 1.35)), Vector((0, 0, 1.35)) + way * long

    def riveted(z, r=0.165, count=14, start=0.0):
        rivets(
            m, [(r * math.sin(math.tau * k / count + start), -r * math.cos(math.tau * k / count + start), z) for k in range(count)], 0.009
        )

    def on_flue(a1, a2, z1, z2, color, r=0.165):
        """A patch on it, seen from the front."""
        around = [math.radians(a1 + (a2 - a1) * k / 5) for k in range(6)]
        r += 0.008  # clear of the flue, whose sides are flat
        m.sheet([[(r * math.sin(a), -r * math.cos(a), z) for a in around] for z in (z1, z2)], color)
        for a, z in [(a, z) for a in (a1 + 4, (a1 + a2) / 2, a2 - 4) for z in (z1 + 0.014, z2 - 0.014)] + [
            (a, (z1 + z2) / 2) for a in (a1 + 4, a2 - 4)
        ]:
            rivets(m, [(r * math.sin(math.radians(a)), -r * math.cos(math.radians(a)), z)], 0.0075)

    with m.at(*foot, lean=lean):
        hoop(m, [(0.165, 0), (0.165, 0.2), (0.165, 0.4), (0.165, long)], red, sides=32, blend=True)
        for z in (0.0, 0.055):
            with m.at(z=z):
                m.lathe([(0.168, 0), (0.198, 0.006), (0.198, 0.032), (0.168, 0.038)], shiny(*FLANGE), sides=32)
        riveted(0.13)
        m.sheet([[(0.1665 * math.sin(a), -0.1665 * math.cos(a), z) for a in (0.62, 0.65)] for z in (0.09, long)], "#3a1418")
        rivets(m, [(0.167 * math.sin(0.75), -0.167 * math.cos(0.75), 0.17 + 0.06 * k) for k in range(7)], 0.008)
        on_flue(-48, 8, 0.2, 0.36, "#c9696a")
        with m.at(z=long - 0.03):
            m.lathe([(0.168, 0), (0.205, 0.006), (0.205, 0.036), (0.168, 0.042)], shiny(*FLANGE), sides=32)
    spots = []
    for k in range(13):  # the crinkles are deeper on the inside of the bend
        t = k / 12
        a = math.radians(lean) * (1 - t)
        along = Vector((math.sin(a), 0, math.cos(a)))
        p = bend + Vector((-0.045 * math.sin(t * math.pi / 2), 0, 0.2 * t))
        spots.append((p, along, 0.17 + (0.014 if k % 2 else -0.004)))
    skin(m, spots, lambda face: RED if face.normal.z > 0.1 else RED_DARK, 32, (True, True))
    top = spots[-1][0]
    with m.at(*top):
        m.lathe([(0.17, -0.01), (0.212, 0), (0.212, 0.034), (0.17, 0.044)], shiny(*FLANGE), sides=32)
        high = 2.66 - top.z
        hoop(m, [(0.175, 0.03), (0.175, 0.2), (0.175, 0.4), (0.175, high)], red, sides=32, blend=True)
        riveted(0.09, 0.175)
        on_flue(-30, 32, 0.17, 0.35, "#c9696a", 0.175)
        with m.at(z=high - 0.03):
            hoop(
                m,
                [(0.175, 0), (0.21, 0.006), (0.21, 0.045), (0.2, 0.052), (0.155, 0.052), (0.15, 0.03), (0.15, -0.3)],
                shiny(*FLANGE),
                sides=32,
            )
        with m.at(z=high - 0.24):
            m.cyl(0.155, 0.01, "#170c0e", sides=24)
        riveted(high - 0.06, 0.177)


def round_corners(w, h, r, count=5):
    """An outline (x, z) around the origin, clockwise as seen from the front."""
    corners = ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270))
    points = [(x, z) for cx, cz, a in corners for x, z, _ in arc(cx, cz, r, r, a, a + 90, count)]
    return points[::-1]


def rim(m, loops, color, **kw):
    """A frame that faces -Y: through outlines (x, z), each at its y, from the inside to the outside."""
    rows = [[(x, y, z) for x, z in [*loop, loop[0]]] for loop, y in loops]
    m.sheet(rows, color, **kw)


def fire_door(m):
    """An iron frame on hinges, its flap open, and behind it a hollow in which coals glow. The game draws the flames."""
    glow = {"material": "glow", "blend": True}
    x, y1, y2, low, high = 0.135, -0.385, -0.08, -0.15, 0.2

    def heat(p):
        """Bright by the coals, and dark toward the top and the front."""
        far = math.hypot(p.x * 1.6, (p.y + 0.2) * 1.2, p.z - low)
        return mixed("#ff9a35", "#4a1410", far / 0.3)

    xs, ys, zs = ([a + (b - a) * k / 6 for k in range(7)] for a, b in ((-x, x), (y1, y2), (low, high)))
    m.sheet([[(px, y2, z) for px in xs] for z in zs], heat, **glow)
    m.sheet([[(px, y, low) for px in xs] for y in ys], heat, **glow)
    m.sheet([[(px, y, high) for px in xs[::-1]] for y in ys], heat, **glow)
    m.sheet([[(-x, y, z) for y in ys] for z in zs], heat, **glow)
    m.sheet([[(x, y, z) for y in ys[::-1]] for z in zs], heat, **glow)
    luck = Random(4)
    for k in range(26):  # coals, some of them red-hot
        px, py = luck.uniform(-0.11, 0.11), luck.uniform(-0.34, -0.12)
        color, material = (("#ff7a24", "glow"), ("#3a2024", "glow"), ("#5c2a22", "glow"), ("#2a181c", "glow"))[k % 4]
        with m.at(px, py, low + 0.012 + 0.03 * (1 - abs(px) / 0.12), turn=k * 50, lean=k * 33):
            m.box(0.045, 0.04, 0.034, color, material=material)
    with m.at(0, -0.21, low + 0.03):
        m.moving("fire", 0.3)
    m.lamp(0, -0.52, 0.0, "#ffa04e", strength=0.75, reach=0.95)

    inner, outer = round_corners(0.2, 0.3, 0.045), round_corners(0.36, 0.46, 0.075)
    grown = [round_corners(0.2 + 0.16 * k, 0.3 + 0.16 * k, 0.045 + 0.03 * k) for k in (0.12, 0.45, 0.8)]
    side = lambda face: IRON_LIGHT if face.normal.dot(Vector((-0.4, -0.55, 0.73))) > 0.8 else IRON if face.normal.y < -0.5 else IRON_DARK  # noqa: E731
    rim(
        m,
        [(inner, -0.36), (inner, -0.452), (grown[0], -0.464), (grown[1], -0.45), (grown[2], -0.452), (outer, -0.438), (outer, -0.34)],
        side,
    )
    back = [round_corners(0.4, 0.5, 0.09), round_corners(0.41, 0.51, 0.095)]
    rim(m, [(outer, -0.428), (back[0], -0.428), (back[1], -0.42), (back[1], -0.3)], mixed(RED, RED_DARK, 0.5))
    for px, pz in ((-0.14, 0.17), (0.14, 0.17), (-0.14, -0.17), (0.14, -0.17), (0, 0.19), (0, -0.19)):
        with m.at(px, -0.452, pz):
            m.ball(0.0125, IRON_DARK, scale=(1, 0.6, 1), sides=8)
    # Two hinges with straps, on its left.
    for pz in (-0.115, 0.115):
        with m.at(-0.215, -0.425, pz - 0.045):
            m.lathe(
                [(0, 0), (0.03, 0), (0.034, 0.008), (0.034, 0.082), (0.03, 0.09), (0, 0.09)], shiny(IRON, IRON_LIGHT, IRON_DARK), sides=14
            )
            for k in (-0.012, 0.102):
                with m.at(z=k):
                    m.ball(0.018, IRON_DARK, sides=8)
        with m.at(-0.15, -0.465, pz - 0.028):
            m.box(0.12, 0.018, 0.056, IRON_LIGHT, bevel=0.006)
        for px in (-0.175, -0.12):
            with m.at(px, -0.476, pz):
                m.ball(0.01, IRON_DARK, sides=6)
    # Its latch, on the right.
    with m.at(0.15, -0.462, 0.01):
        m.box(0.05, 0.03, 0.09, IRON, bevel=0.008)
    m.tube(
        bent([(0.15, -0.47, 0.06), (0.15, -0.51, 0.06), (0.06, -0.525, 0.035)], 0.03), 0.017, shiny(IRON_LIGHT, "#ffffff", IRON), sides=10
    )
    with m.at(0.05, -0.526, 0.032):
        m.ball(0.024, IRON_LIGHT, scale=(1.4, 0.8, 0.9), sides=10)


BRASSES = (BRASS, BRASS_LIGHT, BRASS_DARK)
GAUGE = (-0.33, -0.27, 1.4)
VALVE = (-0.07, -0.27, 1.64)


def brass(m):
    """A gauge on the boiler's shoulder, a valve with a wheel before its chimney, and the pipe from there to the back wall. The game draws
    the gauge's needle, and the steam."""
    x, y, z = GAUGE
    foot = Vector((-0.25, -0.2, 1.12))
    with m.at(foot.x, foot.y, foot.z, lean=-20, tilt=18):
        m.lathe(
            [(0.075, -0.02), (0.075, 0.02), (0.06, 0.03), (0.04, 0.035), (0.034, 0.1), (0.046, 0.105), (0.046, 0.13), (0.03, 0.14)],
            shiny(*BRASSES),
            sides=16,
        )
    m.tube(bent([(-0.285, -0.232, 1.22), (x, y + 0.02, 1.27), (x, y + 0.03, z)], 0.04), 0.03, shiny(*BRASSES), sides=12)
    with m.at(x, y, z):
        with m.at(0, 0.05, 0):
            plate(m, 0.105, BRASS_DARK, 0.03, sides=28)
            with m.at(tilt=90):
                hoop(
                    m, [(0.105, 0), (0.132, 0.012), (0.138, 0.04), (0.13, 0.085), (0.112, 0.095), (0.108, 0.08)], shiny(*BRASSES), sides=36
                )
        with m.at(0, -0.026), m.at(tilt=90):
            m.cyl(0.111, 0.004, "#e6eef4", sides=36, material="glow")
        for k in range(11):  # from cold at the left to too hot at the right
            a = math.radians(-125 + 25 * k)
            hot = k > 7
            with m.at(0.092 * math.sin(a), -0.029, 0.092 * math.cos(a), lean=math.degrees(a)):
                m.box(0.018 if hot else 0.008, 0.004, 0.022 if k % 2 == 0 or hot else 0.014, "#d2302c" if hot else "#3b3f4c")
    # From the top of the gauge around to the valve.
    pipe(m, [(x, y + 0.03, z + 0.12), (x, y + 0.03, 1.6), (VALVE[0] - 0.12, VALVE[1], VALVE[2] - 0.02)], 0.032, BRASSES, 0.06)
    with m.at(*VALVE, lean=80):
        m.lathe(
            [
                (0, -0.13),
                (0.052, -0.13),
                (0.052, -0.1),
                (0.04, -0.095),
                (0.062, -0.06),
                (0.078, 0),
                (0.062, 0.06),
                (0.04, 0.095),
                (0.052, 0.1),
                (0.052, 0.13),
                (0, 0.13),
            ],
            shiny(*BRASSES),
            sides=20,
        )
    with m.at(*VALVE, tilt=72):
        m.lathe([(0.04, 0.05), (0.04, 0.085), (0.02, 0.09), (0.016, 0.15), (0, 0.15)], shiny(*BRASSES), sides=14)
        with m.at(z=0.125):
            m.ring(0.092, 0.0135, "#b98a3e")
            for k in range(5):
                a = math.tau * k / 5 + 0.3
                m.tube(
                    [(0.02 * math.cos(a), 0.02 * math.sin(a), 0.014), (0.088 * math.cos(a), 0.088 * math.sin(a), 0.014)],
                    0.0085,
                    "#a87a34",
                    sides=6,
                )
            m.cyl(0.026, 0.03, BRASS_LIGHT, sides=12)
    pipe(
        m,
        [(0.06, VALVE[1], VALVE[2] + 0.024), (0.24, -0.24, 1.7), (0.58, -0.1, 1.84), (0.5, 0.35, 1.8), (0.2, D / 2 + 0.42, 1.7)],
        0.04,
        BRASSES,
        0.09,
    )
    sleeve(m, (0.17, -0.252, 1.676), (0.18, 0.03, 0.06), 0.058, 0.05, shiny(*BRASSES))
    with m.at(0.2, D / 2 + 0.44, 1.7):
        plate(m, 0.085, BRASS, 0.02, sides=20)


PIPES = (PIPE, PIPE_LIGHT, PIPE_DARK)


def water_pipes(m):
    """From the boiler to the wall on the left and into the floor. The game draws the green handle where the lower one starts."""
    wall = -W / 2 - BOILER[0]
    pipe(m, [(-0.36, -0.12, 0.5), (-0.55, -0.12, 0.5), (-0.55, -0.12, 0.72), (wall, -0.12, 0.72)], 0.035, PIPES, 0.06)
    sleeve(m, (-0.41, -0.12, 0.5), (1, 0, 0), 0.052, 0.04, shiny(*PIPES))
    pipe(m, [(-0.22, -0.29, 0.32), (-0.33, -0.43, 0.32), (-0.53, -0.53, 0.3), (-0.62, -0.57, 0.2), (-0.62, -0.57, 0.0)], 0.04, PIPES, 0.07)
    with m.at(-0.62, -0.57):
        m.lathe([(0.085, 0), (0.085, 0.022), (0.056, 0.03), (0.052, 0.06), (0, 0.06)], shiny(*PIPES), sides=18)
        for k in range(4):
            with m.at(0.067 * math.cos(k * 1.57 + 0.8), 0.067 * math.sin(k * 1.57 + 0.8), 0.022):
                m.ball(0.011, PIPE_DARK, sides=6)
    # Two that run along the foot of the wall behind it.
    for z, y1, y2 in ((0.36, 0.55, 2.62), (0.47, 0.75, 2.62)):
        with m.at(wall + 0.075):
            m.tube([(0, y1, z), (0, y2, z)], 0.028, shiny(*PIPES), sides=10)
            m.tube(bent([(0, y1 + 0.01, z), (0, y1 - 0.06, z), (-0.1, y1 - 0.06, z)], 0.05), 0.028, shiny(*PIPES), sides=10)
            for y in (y1 + 0.03, (y1 + y2) / 2, y2 - 0.2):
                sleeve(m, (0, y, z), (0, 1, 0), 0.038, 0.035, shiny(*PIPES))
    # And one from there to the front, on the floor.
    pipe(m, [(-0.62, -0.57, 0.13), (wall + 0.09, -0.57, 0.13), (wall + 0.09, -D / 2 - BOILER[1] + 0.12, 0.13)], 0.036, PIPES, 0.07)
    pipe(m, [(wall + 0.09, -1.2, 0.13), (wall + 0.09, -1.2, 0.34), (wall, -1.2, 0.34)], 0.028, PIPES, 0.05)
    sleeve(m, (-0.62, -0.57, 0.13), (0, 0, 1), 0.056, 0.1, shiny(*PIPES))
    for y in (-0.85, -1.2, -1.6):
        sleeve(m, (wall + 0.09, y, 0.13), (0, 1, 0), 0.05, 0.05, shiny(*PIPES))
    with m.at(wall + 0.09, -D / 2 - BOILER[1] + 0.12):  # where that goes into the floor
        m.tube([(0, 0.02, 0.13), (0, -0.02, 0.1), (0, -0.03, 0)], 0.036, shiny(*PIPES), sides=12)
        m.lathe([(0.07, 0), (0.07, 0.02), (0.045, 0.026), (0, 0.026)], shiny(*PIPES), sides=16)
    for y in (1.15, 2.05):
        with m.at(wall + 0.012, y, 0.32):
            m.box(0.02, 0.07, 0.2, STEEL_DARK, bevel=0.006)


def boiler(m):
    boiler_foot(m)
    boiler_side(m)
    flue(m)
    with m.at(z=0.505, turn=FIRE_DOOR):
        fire_door(m)
    x, y, z = on_boiler(FIRE_DOOR, 0.45, 0.02)
    m.spot("aDarkRoom", x, y, z)  # the fire behind the door, where the game begins
    brass(m)
    water_pipes(m)


# --- wood and paper ---


def crate(m, w, deep, h, seed=0, leans=1):
    """Upright planks between rails, a board across them, and a lid of planks that reaches over its edges."""
    luck = Random(seed)
    m.box(w - 0.05, deep - 0.05, h - 0.03, "#5d4326")
    for turn, wide, out in ((0, w, deep / 2), (90, deep, w / 2), (-90, deep, w / 2)):
        with m.at(turn=turn), m.at(0, -out):
            count = max(3, round(wide / 0.1))
            for k in range(count):
                tone = mixed(luck.choice(WOOD), "#8a6a3c", luck.uniform(0, 0.25))
                with m.at(-wide / 2 + wide * (k + 0.5) / count, 0.016, 0.01):
                    m.box(wide / count - 0.008, 0.02, h - 0.03, tone, bevel=0.003)
                    with m.at(0, -0.0101, h / 2, tilt=90), m.at(turn=90):
                        grained(m, h - 0.05, wide / count - 0.02, tone, seed * 9 + k, 2, int(k % 3 == 1))
            for z in (0.0, h - 0.085):
                tone = luck.choice(WOOD)
                with m.at(0, -0.001, z):
                    m.box(wide + 0.012, 0.03, 0.075, tone, bevel=0.005)
                    with m.at(0, -0.0152, 0.0375, tilt=90):
                        grained(m, wide - 0.02, 0.06, tone, seed + int(z * 50), 2)
                    for x in (-wide / 2 + 0.03, wide / 2 - 0.03):
                        with m.at(x, -0.016, 0.038):
                            m.ball(0.0075, "#54483c", scale=(1, 0.5, 1), sides=6)
            slant = math.degrees(math.atan2(h - 0.15, wide - 0.06))
            with m.at(0, -0.002, h / 2 - 0.004, lean=-slant * leans):
                long = math.hypot(h - 0.15, wide - 0.06) - 0.03
                with m.at(z=-0.031):
                    m.box(long, 0.022, 0.062, WOOD[(seed + 2) % 4], bevel=0.004)
                with m.at(0, -0.0112, tilt=90):
                    grained(m, long - 0.03, 0.05, WOOD[(seed + 2) % 4], seed + 3, 2)
    with m.at(z=h - 0.012):
        m.box(w + 0.02, deep + 0.02, 0.012, "#5d4326")
        count = max(3, round(deep / 0.13))
        for k in range(count):
            tone = luck.choice(WOOD)
            with m.at(
                luck.uniform(-0.006, 0.006), -deep / 2 - 0.02 + (deep + 0.04) * (k + 0.5) / count, 0.01, turn=luck.uniform(-0.8, 0.8)
            ):
                m.box(w + 0.06, (deep + 0.04) / count - 0.009, 0.05, tone, bevel=0.005)
                with m.at(z=0.0502):
                    grained(m, w, 0.1, tone, seed * 5 + k, 3, int(k % 2 == 0))
                for x in (-w / 2 + 0.02, w / 2 - 0.02):
                    with m.at(x, 0, 0.05):
                        m.ball(0.0075, "#54483c", scale=(1, 1, 0.5), sides=6)


def parcel(m, w, deep, h, color, seed=0):
    """A box in paper, tied up from corner to corner, with a label and flaps."""
    dark, light = mixed(color, "#6b6252", 0.42), mixed(color, "#ffffff", 0.35)
    shade = lambda face: light if face.normal.z > 0.6 else color if face.normal.y < -0.5 else mixed(color, dark, 0.45)  # noqa: E731
    m.box(w, deep, h, shade, bevel=0.012)
    for turn, wide, out in ((0, w, deep / 2), (90, deep, w / 2), (-90, deep, w / 2)):
        with m.at(turn=turn), m.at(0, -out - 0.001):
            for s in (-1, 1):
                m.tube(
                    [(-s * (wide / 2 - 0.006), 0, 0.006), (s * 0.004, -0.004, h / 2), (s * (wide / 2 - 0.006), 0, h - 0.006)],
                    0.0055,
                    dark,
                    sides=6,
                )
            patch(m, [(0.012, h * 0.44), (0.07, h * 0.4), (0.075, h * 0.47)], dark, thick=0.002)
    with m.at(z=h):  # its flaps
        for s in (-1, 1):
            with m.at(0, s * deep / 4):
                m.box(w - 0.012, deep / 2 - 0.008, 0.007, mixed(light, color, 0.3 + 0.2 * s), bevel=0.003)
        m.tube([(-w / 2, 0, 0.006), (w / 2, 0, 0.006)], 0.005, dark, sides=6)
        with m.at(0.24 * w * (-1 if seed % 2 else 1), -deep * 0.24, 0.008, turn=12):
            m.box(w * 0.26, deep * 0.2, 0.003, "#f0e3a0")
    with m.at(-w / 2 - 0.001, -deep * 0.05, h * 0.62, turn=-90, lean=14):
        patch(m, [(-0.07, -0.035), (0.07, -0.035), (0.07, 0.035), (-0.07, 0.035)], "#efe6b8", thick=0.003)


def newspapers(m, count, seed=0):
    """A pile of folded ones tied up with string, of which some stick out."""
    luck = Random(seed)
    for k in range(count):
        tone = mixed("#efeada", "#cfc6ac", luck.random() * 0.8)
        with m.at(luck.uniform(-0.008, 0.008), luck.uniform(-0.008, 0.008), k * 0.03, turn=luck.uniform(-6, 6)):
            for j in range(3):
                with m.at(0.003 * (j % 2), 0, j * 0.0095):
                    m.box(0.3 - 0.004 * j, 0.22, 0.0085, mixed(tone, "#a89f88", 0.16 * j), bevel=0.0025)
    with m.at(0, 0, count * 0.03):
        with m.at(-0.0, 0.052):
            m.box(0.22, 0.034, 0.003, "#4b4d57")
        for k in range(4):
            with m.at(0.075, 0.02 - k * 0.026):
                m.box(0.1, 0.007, 0.003, "#8a8a90")
        with m.at(-0.06, -0.022):
            m.box(0.13, 0.085, 0.003, "#8f98a6")
    high = count * 0.03
    for turn, reach in ((0, 0.156), (90, 0.116)):
        with m.at(turn=turn):
            m.tube(
                [
                    (-reach, 0, 0),
                    (-reach, 0, high),
                    (-reach + 0.012, 0, high + 0.006),
                    (reach - 0.012, 0, high + 0.006),
                    (reach, 0, high),
                    (reach, 0, 0),
                ],
                0.005,
                "#a8783f",
                sides=5,
            )
    for s in (-1, 1):
        with m.at(s * 0.022, 0.004, high + 0.012, turn=s * 24):
            m.ball(0.022, "#b98a4c", scale=(1, 0.4, 0.3), sides=8)


# --- the cabinets ---

DRAWER = (0.572, 0.24)
DEEP = 0.5


def drawer_front(m):
    """As the game draws the two that open."""
    w, h = DRAWER
    with m.at(0, 0.004):
        m.box(w, 0.04, h, GREEN_LIGHT, bevel=0.008)
    with m.at(0, -0.004, 0.012):
        m.box(w - 0.024, 0.036, h - 0.024, GREEN, bevel=0.006)
    with m.at(0, -0.034, h * 0.56):
        with m.at(-0.12, lean=90):
            m.lathe(
                [(0, 0), (0.024, 0), (0.028, 0.006), (0.028, 0.234), (0.024, 0.24), (0, 0.24)],
                shiny("#c9cedb", "#ffffff", "#8b90a4"),
                sides=14,
            )
        for s in (-1, 1):
            with m.at(s * 0.105, 0.008, -0.03):
                m.box(0.04, 0.03, 0.06, "#9da2b6", bevel=0.006)


def cabinets(m):
    """Two side by side with three drawers each. The game draws the lowest ones, which open, so there it is hollow."""
    side = lambda p: mixed(GREEN_DARK, "#5a9a63", patchy(p.y * 3, p.z * 1.4, 0.4, 5) * 0.9)  # noqa: E731
    for s in (-1, 1):
        with m.at(s * 0.335, 0, 0.0):
            w, high = 0.655, 0.93
            x = w / 2
            for t in (-1, 1):  # its sides, back and frame
                rows = [
                    [(t * x, (0.04 - DEEP) * (k if t > 0 else 4 - k) / 4, 0.03 + (high - 0.03) * j / 6) for k in range(5)] for j in range(7)
                ]
                m.sheet([row[::-1] for row in rows], side, blend=True)
            for z1, z2 in ((0.03, 0.05), (0.297, 0.345), (0.592, 0.64), (0.887, high)):
                with m.at(0, -DEEP + 0.02, z1):
                    m.box(w - 0.07, 0.04, z2 - z1, "#93bd9d")
            for t in (-1, 1):
                with m.at(t * (x - 0.0175), -DEEP + 0.02, 0.03):
                    m.box(0.035, 0.04, high - 0.03, "#93bd9d")
            dark = {"color": "#28472f"}
            for low, deep in ((0.05, 0.44), (0.345, 0.02), (0.64, 0.02)):  # behind each front
                a, b, y1, y2 = -x + 0.035, x - 0.035, -DEEP + 0.04, -DEEP + 0.03 + deep
                m.sheet([[(a, y2, z), (b, y2, z)] for z in (low, low + 0.25)], **dark)
                m.sheet([[(a, y1, z), (a, y2, z)] for z in (low, low + 0.25)], **dark)
                m.sheet([[(b, y2, z), (b, y1, z)] for z in (low, low + 0.25)], **dark)
                m.sheet([[(a, y, low) for a in (a, b)] for y in (y1, y2)], **dark)
            for low in (0.35, 0.645):
                with m.at(0, -DEEP - 0.004, low):
                    drawer_front(m)
            with m.at(0, -DEEP / 2 + 0.01):  # it stands on a dark plinth
                m.box(w - 0.05, DEEP - 0.05, 0.035, "#16241b")
            with m.at(0.004 * s, -DEEP / 2 - 0.01, high, turn=0.5 * s):  # and its top reaches over it
                m.box(w + 0.018, DEEP + 0.045, 0.062, lambda face: GREEN_TOP if face.normal.z > 0.5 else "#7f9c96", bevel=0.012)
    luck = Random(8)
    for _ in range(12):  # scratches on the side toward the door
        y, z, long = luck.uniform(-0.45, -0.1), luck.uniform(0.15, 0.8), luck.uniform(0.04, 0.1)
        m.tube([(-0.6645, y, z), (-0.6645, y + 0.012, z + long)], 0.0022, "#9cc79f", sides=4)
    for x, y, long, turn in (
        (-0.42, -0.4, 0.12, 20),
        (0.2, -0.42, 0.09, -30),
        (0.46, -0.12, 0.14, 8),
        (0.36, -0.2, 0.07, 70),
    ):  # and on top
        with m.at(x, y, 0.9925, turn=turn):
            m.box(long, 0.005, 0.0012, "#c5d8d2")


# --- on the walls ---


def ladder(m):
    """Two thick pipes on brackets, with treads between them, up into a duct in the ceiling, where penguins are out of sight."""
    metal = shiny(STEEL, STEEL_LIGHT, STEEL_DARK)
    for s in (-1, 1):
        m.tube([(s * 0.265, 0, 0.03), (s * 0.265, 0, H + 0.4)], 0.05, metal, sides=16)
        for z in (0.5, 1.48) if s > 0 else (1.48,):
            with m.at(s * 0.265, 0, z):
                m.lathe([(0.047, -0.055), (0.062, -0.048), (0.062, 0.048), (0.047, 0.055)], metal, sides=18)
            with m.at(s * 0.265, 0.075, z):
                m.box(0.07, 0.1, 0.06, STEEL, bevel=0.01)
            with m.at(s * 0.265 - 0.035 * s, 0.125, z - 0.085):
                m.box(0.2, 0.02, 0.17, STEEL, bevel=0.008)
                for x, dz in itertools.product((-0.075, 0.075), (0.025, 0.145)):
                    with m.at(x, -0.012, dz):
                        m.ball(0.0125, STEEL_DARK, scale=(1, 0.7, 1), sides=8)
        with m.at(s * 0.265):  # its foot, with a bolt in each of its ears
            m.lathe([(0.075, 0.03), (0.075, 0.075), (0.06, 0.09), (0.06, 0.14), (0.047, 0.15)], metal, sides=18)
            for k in range(4):
                with m.at(turn=45 + 90 * k), m.at(0.075):
                    m.box(0.1, 0.055, 0.03, STEEL, bevel=0.01)
                    with m.at(0.025, 0, 0.03):
                        m.cyl(0.014, 0.012, STEEL_DARK, sides=6)
    for k in range(8):
        with m.at(0, -0.01, 0.22 + k * 0.24, tilt=16):
            # A frame with pointed ends and thin bars across, which one sees the wall through.
            shade = lambda face: STEEL_LIGHT if face.normal.z > 0.5 else STEEL  # noqa: E731
            for s in (-1, 1):
                end = [(0.17, -0.055), (0.2, -0.055), (0.24, -0.02), (0.24, 0.02), (0.2, 0.055), (0.17, 0.055)]
                m.loft([[(s * x, y, z) for x, y in end[::s]] for z in (-0.013, 0.013)], shade)
                with m.at(0, s * 0.045, -0.013):
                    m.box(0.345, 0.02, 0.026, shade)
            for i in range(9):
                with m.at(-0.144 + 0.036 * i, 0, -0.006):
                    m.box(0.01, 0.074, 0.014, shade)
    with m.at(0, -0.14, 1.84):
        duct = lambda p: mixed("#77738f", "#aaa7c0", 0.5 + 0.5 * math.sin(math.atan2(p.y, p.x) * 2 + 2.2))  # noqa: E731
        hoop(m, [(0.35, 0), (0.35, 0.2), (0.35, 0.4), (0.35, 0.6)], duct, sides=40, blend=True)
        hoop(m, [(0.33, 0.6), (0.33, 0.3), (0.33, 0)], "#3c4660", sides=40)
        for z in (0, 0.57):
            with m.at(z=z):
                m.lathe(
                    [(0.325, 0), (0.372, 0), (0.378, 0.008), (0.378, 0.036), (0.372, 0.044), (0.325, 0.044)],
                    shiny("#9a96b2", STEEL_LIGHT),
                    sides=40,
                    open_ends=(True, True),
                )
        rivets(
            m,
            [(0.353 * math.cos(a), 0.353 * math.sin(a), z) for a in (math.tau * k / 24 for k in range(24)) for z in (0.08, 0.535)],
            0.0095,
            "#5d5a75",
        )
        with m.at(z=0.54):
            m.cyl(0.335, 0.01, "#1b2233", sides=32)


def clamp(m, r):
    """Holds a pipe to a wall that faces -Y. The pipe goes up."""
    with m.at(0, 0.004, -0.02):
        m.box(0.12, 0.012, 0.04, "#8f9ac0", bevel=0.004)
        for s in (-1, 1):
            with m.at(s * 0.047, -0.008, 0.02):
                m.ball(0.0095, "#565f86", sides=6)
    sleeve(m, (0, -r, 0), (0, 0, 1), r * 1.5, 0.04, shiny("#8f9ac0", "#c9d0e8", "#5d6690"), sides=12)


def switch(m):
    """A lever in a box beside the door, and the conduit that leads to it."""
    y, r = D / 2 - 0.034, 0.024
    tones = ("#7f8dbd", "#c0c9e6", "#59658f")
    pipe(m, [(-2.18, y, H + 0.12), (-2.18, y, 1.56), (-0.36, y, 1.6), (-0.36, y, 0.85)], r, tones, 0.06)
    for x, z, lean in ((-2.18, 1.76, 0), (-1.32, 1.58, 90), (-0.36, 1.2, 0)):
        with m.at(x, D / 2 - 0.004, z, lean=lean):
            clamp(m, r)
    with m.at(-2.18, y, H + 0.06):
        m.lathe([(0.026, -0.02), (0.044, -0.01), (0.044, 0.07), (0.026, 0.08)], shiny(*tones), sides=14)
    with m.at(-0.36, D / 2 - 0.006, 0.74):
        m.box(0.19, 0.03, 0.2, "#8a93b0", bevel=0.01)
        with m.at(0, -0.032, 0.025):
            m.box(0.125, 0.04, 0.15, "#b4bbd0", bevel=0.01)
        with m.at(0, -0.045, 0.15):
            m.box(0.06, 0.05, 0.05, "#8a93b0", bevel=0.01)
        with m.at(0, -0.053, 0.055):
            m.box(0.045, 0.006, 0.08, "#3f4560")
        with m.at(0, -0.055, 0.08, tilt=-28):
            m.box(0.026, 0.05, 0.034, "#eceff6", bevel=0.006)
        for x, z in ((-0.078, 0.018), (0.078, 0.018), (-0.078, 0.182), (0.078, 0.182)):
            with m.at(x, -0.017, z):
                m.ball(0.009, "#565f86", sides=6)


def lamp(m):
    """An old shade on an arm from the back wall, with its enamel chipped at the edge. The game draws the light that it sheds."""
    x, y, z = LAMP
    arm = ("#56669a", "#94a3cf", "#3d4a75")
    pipe(
        m, [(x, D / 2, H - 0.14), (x, D / 2 - 0.25, H - 0.14), (x, D / 2 - 0.42, H + 0.03), (x, y, H + 0.03)], 0.02, arm, 0.1, sleeves=False
    )
    with m.at(x, D / 2 - 0.005, H - 0.14):
        plate(m, 0.06, "#6d7cae", 0.018, sides=18)
    m.tube([(x, y - 0.05, H + 0.03), (x, y, H + 0.03)], 0.026, "#6d7cae", sides=10)
    m.tube([(x, y, H + 0.03), (x, y, z + 0.3)], 0.013, "#3d4a75", sides=8)
    with m.at(x, y, z):
        enamel = lambda p: mixed("#7d3f55", "#b9788c", max(0, 0.55 - p.x * 1.8 - p.y * 1.2))  # noqa: E731
        m.lathe([(0.052, 0.18), (0.064, 0.185), (0.064, 0.25), (0.05, 0.262), (0.05, 0.29), (0.03, 0.31), (0, 0.31)], "#8a4f63", sides=20)
        for dz in (0.2, 0.225):
            with m.at(z=dz):
                hoop(m, [(0.064, 0), (0.07, 0.004), (0.07, 0.01), (0.064, 0.014)], "#c28a9c", sides=20)
        hoop(
            m,
            [(0.26, 0.0), (0.258, 0.016), (0.236, 0.05), (0.19, 0.1), (0.13, 0.145), (0.075, 0.175), (0.05, 0.185)],
            enamel,
            sides=40,
            blend=True,
        )
        hoop(m, [(0.25, 0.0), (0.262, -0.008), (0.274, 0.0), (0.27, 0.014), (0.256, 0.016)], "#c997a8", sides=40)
        hoop(m, [(0.04, 0.17), (0.18, 0.09), (0.25, 0.0)], "#fff3c9", sides=32, material="glow")
        for a, wide in ((200, 14), (232, 9), (262, 11), (310, 7)):  # chips
            tips = [(0.262, 0.012, a - wide / 2), (0.262, 0.012, a + wide / 2), (0.236, 0.052, a + 1)]
            m.sheet(
                [
                    [(1.012 * r * math.cos(math.radians(t)), 1.012 * r * math.sin(math.radians(t)), dz) for r, dz, t in row]
                    for row in ((tips[0], tips[1]), (tips[2], (tips[2][0], tips[2][1], tips[2][2] + 1)))
                ],
                "#3e2230",
            )
        with m.at(z=0.03):
            m.ball(0.075, "#fffbe6", sides=14, material="glow")
        m.lamp(0, 0, -0.03, "#fff4d8", strength=0.34, reach=1.5)


def pin_board(m):
    """Hung crooked from a hook, with two notes on it, one of them curled up, and three pins more."""
    w, h = 1.08, 0.74
    m.tube([(-0.26, -0.03, h - 0.02), (0.0, -0.045, h + 0.16), (0.26, -0.03, h - 0.02)], 0.0065, "#3f4666", sides=6)
    with m.at(0, 0, h + 0.17):
        plate(m, 0.036, "#aeb4c8", 0.016, sides=16)
        m.tube(bent([(0, -0.01, 0), (0, -0.07, 0), (0, -0.075, 0.035)], 0.02), 0.013, shiny("#c3c8d8", "#ffffff", "#7c8298"), sides=10)
        with m.at(0, -0.075, 0.035):
            m.ball(0.018, "#d5d9e6", sides=10)
    with m.at(0, -0.03):
        cork = lambda p: mixed(mixed("#6d5f58", "#a5968c", p.z / h), "#8b7a70", patchy(p.x, p.z, 0.05, 4) * 0.6)  # noqa: E731
        m.sheet([[(-w / 2 + w * i / 26, -0.004, h * k / 18) for i in range(27)] for k in range(19)], cork, blend=True)
        # Four boards with mitred corners, each sloping to the inside and the outside.
        thick = 0.075
        for turn, long, high in ((0, w, h), (90, h, w), (180, w, h), (270, h, w)):
            cx, cz = 0, h / 2
            tone = {0: "#b98a56", 90: "#d8ac78", 180: "#e6bf8e", 270: "#c79a64"}[turn]
            with m.at(cx, 0, cz, lean=turn):
                rows = []
                for out, y in ((0.0, -0.004), (0.004, -0.04), (0.022, -0.052), (thick - 0.014, -0.05), (thick, -0.036), (thick, 0.028)):
                    x, z = long / 2 + out - 0.012, -high / 2 - out + 0.012
                    rows.append([(-x, y, z), (x, y, z)])
                m.sheet(rows[::-1], lambda face, tone=tone: tone if face.normal.y < -0.9 else mixed(tone, "#6b4a2a", 0.3))
                with m.at(0, -0.0525, -high / 2 - 0.025, tilt=90):
                    grained(m, long, 0.05, tone, turn + 3, 2)
        for x, z, lean, curl in ((-0.28, 0.17, 8, 0.0), (-0.32, 0.25, -7, 0.05)):
            with m.at(x, -0.007 - curl * 0.14, z, lean=lean):
                note(m, 0.24, 0.31, curl)
        for x, z, seed in ((0.09, 0.47, 0), (0.05, 0.31, 1), (0.22, 0.17, 2)):
            with m.at(x, -0.004, z):
                pin(m, seed)
        with m.at(-0.33, -0.018, 0.53):
            pin(m, 3)


def note(m, w, h, curl):
    """Written on, and its lower edge curled away from the wall."""

    def at(x, t):
        lift = curl * max(0, 1 - t * 2.2) ** 2
        return (x, -0.003 - lift, h * t + lift * 0.4)

    rows = [[at(-w / 2 + w * i / 3, k / 10) for i in range(4)] for k in range(11)]
    m.sheet(rows, "#f2f6fb")
    m.sheet([row[::-1] for row in rows], "#c4d3e2")
    for k in range(7):
        t = 0.88 - k * 0.115
        long = w * (0.7 - 0.12 * (k * 5 % 3))
        x, y, z = at(-w * 0.38, t)
        m.sheet(
            [[(x + long * i / 8, y - 0.0025, z + dz + 0.004 * math.sin(i * 2.4 + k)) for i in range(9)] for dz in (0, 0.0075)], "#4c6590"
        )


def pin(m, seed):
    with m.at(0, -0.01, 0, turn=20 - 18 * seed, tilt=62 + 8 * seed):
        m.cyl(0.004, 0.02, "#d0d3dc", sides=6)
        with m.at(z=0.016):
            m.lathe(
                [(0, 0), (0.021, 0), (0.021, 0.006), (0.011, 0.012), (0.011, 0.03), (0.019, 0.036), (0.019, 0.043), (0, 0.045)],
                "#c22d2c",
                sides=12,
            )
    with m.at(0.02, -0.0015, -0.028):
        m.sheet([[(x, 0, z + x * 0.8) for x in (-0.012, 0.035)] for z in (-0.007, 0.007)], "#5f534e")


def socket(m):
    """Two outlets on the rail of the skirting, and the conduit below them."""
    with m.at(0, -0.03):
        m.box(0.17, 0.07, 0.27, lambda face: "#aeb3cc" if face.normal.y < -0.5 else "#7f86a6", bevel=0.012)
        for z in (0.085, 0.187):
            with m.at(0, -0.035, z):
                plate(m, 0.043, "#dfe3ef", 0.007, sides=20)
                for s in (-1, 1):
                    with m.at(s * 0.015, -0.0075, -0.004):
                        m.box(0.008, 0.002, 0.02, "#2e3346")
                with m.at(0, -0.008, -0.024):
                    m.ball(0.006, "#2e3346", scale=(1, 0.3, 1), sides=6)
        with m.at(0, -0.036, 0.136):
            m.ball(0.007, "#5a6080", sides=6)
        m.tube(
            bent([(0, -0.01, 0.01), (0, -0.01, -0.12), (0.02, -0.02, -0.19)], 0.04), 0.017, shiny("#8f97ba", "#d3d8ea", "#5f678c"), sides=10
        )
        for z in (-0.02, -0.17):
            sleeve(m, (0 if z > -0.1 else 0.016, -0.012, z), (0, 0, 1), 0.029, 0.035, shiny("#8f97ba", "#d3d8ea", "#5f678c"), sides=12)


# --- on the floor ---


def coal(m):
    """A small heap, with some of it lying around. The game draws the shovel in it."""
    luck = Random(3)
    m.lathe([(0.19, 0), (0.165, 0.03), (0.1, 0.075), (0, 0.09)], COAL[2], sides=14)
    for k in range(46):
        a, far = k * 2.4, 0.19 * math.sqrt(k / 46)
        size = luck.uniform(0.034, 0.058)
        with m.at(
            far * math.cos(a),
            far * math.sin(a),
            0.088 * (1 - (far / 0.21) ** 1.6) - 0.012,
            turn=luck.uniform(0, 90),
            lean=luck.uniform(-40, 40),
            tilt=luck.uniform(-40, 40),
        ):
            m.box(size, size * 0.85, size * 0.75, COAL[k % 3], bevel=size * 0.16)
    for x, y, size in ((0.25, 0.06, 0.036), (0.22, -0.13, 0.028), (-0.1, -0.23, 0.03), (0.31, -0.03, 0.02)):
        with m.at(x, y, 0.0, turn=x * 300):
            m.box(size, size * 0.8, size * 0.7, COAL[1], bevel=size * 0.15)


def bucket(m):
    """Of tin, with water in it, for the mop."""
    tin = shiny("#a3a8ba", "#e3e6ef", "#6e7388")
    hoop(m, [(0.082, 0), (0.105, 0.15), (0.114, 0.152), (0.114, 0.164), (0.1, 0.164), (0.096, 0.12)], tin, sides=24)
    for z in (0.045, 0.1):
        with m.at(z=z):
            hoop(
                m,
                [(0.086 + z * 0.15, 0), (0.092 + z * 0.15, 0.004), (0.092 + z * 0.15, 0.01), (0.087 + z * 0.15, 0.014)],
                "#8a90a6",
                sides=24,
            )
    with m.at(z=0.115):
        m.cyl(0.097, 0.004, "#8fb0cc", sides=22)
    m.tube(
        [
            (0.112 * math.cos(a), 0.112 * math.sin(a) * 0.35 + 0.085 * math.sin(a), 0.15 - 0.05 * math.sin(a))
            for a in (math.pi * k / 12 for k in range(13))
        ],
        0.006,
        "#5e6378",
        sides=6,
    )


def oil_can(m):
    """With a long thin spout."""
    m.lathe(
        [(0.062, 0), (0.066, 0.01), (0.066, 0.07), (0.05, 0.09), (0.018, 0.115), (0.016, 0.13), (0, 0.13)],
        shiny("#5e86ab", "#bcd6ea", "#3c5a7a"),
        sides=20,
    )
    m.tube([(0, 0, 0.12), (0.02, -0.01, 0.16), (0.1, -0.05, 0.215)], 0.007, "#c9cedb", sides=8)
    m.tube(bent([(-0.06, 0, 0.03), (-0.115, 0, 0.05), (-0.1, 0, 0.12), (-0.03, 0, 0.1)], 0.04), 0.008, "#3c5a7a", sides=8)


def wrench(m):
    """Lying flat."""
    outline = [
        (-0.13, -0.012),
        (0.07, -0.013),
        (0.1, -0.034),
        (0.145, -0.03),
        (0.118, -0.01),
        (0.118, 0.01),
        (0.145, 0.03),
        (0.1, 0.034),
        (0.07, 0.013),
        (-0.13, 0.012),
    ]
    lying(m, outline, 0.014, "#b9bfce", thick=0.014)
    with m.at(-0.13):
        m.cyl(0.021, 0.014, "#b9bfce", sides=12)
        with m.at(z=0.0142):
            m.cyl(0.01, 0.001, "#4d5268", sides=8)


def build(m):
    shell(m)
    x, wide, _ = DOOR
    with m.at(x, D / 2):
        green_doorway(m)
    m.aisle(
        (x + wide, D / 2 + 0.5), (x, D / 2 + 0.42), (x, D / 2 - 0.45), (-0.6, 0.7), (1.2, 0.25), (1.05, -0.5), (0.0, -1.0), (-1.1, -0.75)
    )
    m.side_way("boiler", (-0.5, -1.5), (-1.3, -1.88), (-2.2, -1.88))
    m.way_to("nightClub", LADDER, D / 2 - 0.2, 1.15)
    m.way_to("undergroundPool", x, D / 2 - 0.1, 0.5)

    with m.at(*BOILER):
        boiler(m)
    # One faces the coal, from where it turns to the fire, and the other one the gauge.
    m.spot("stoke", -1.975, -1.25, turn=53)
    m.spot("gauge", -2.57, -1.04, turn=-157)
    with m.at(-1.71, -1.45):
        coal(m)
    m.spot("mop", -1.3, -0.95, turn=-105)
    with m.at(-1.3, -1.25, turn=25):
        bucket(m)

    for cx, cy, z, w, deep, h, turn, seed in (
        (-2.3, 1.22, 0, 0.62, 0.56, 0.5, 4, 1),
        (-2.28, 1.25, 0.535, 0.56, 0.5, 0.42, -5, 2),
        (-1.78, 0.52, 0, 0.5, 0.46, 0.46, 13, 3),
    ):
        with m.at(cx, cy, z, turn=turn):
            crate(m, w, deep, h, seed, -1 if seed == 2 else 1)
    with m.at(-1.64, 1.08, turn=-16):
        parcel(m, 0.36, 0.34, 0.38, PALE)
    with m.at(-1.8, 0.5, 0.509, turn=35):
        wrench(m)
    with m.at(-2.86, 0.72, turn=-30):
        oil_can(m)

    with m.at(CHEST, D / 2 - 0.046):
        cabinets(m)
        with m.at(-0.12, -0.26, 0.992, turn=-9):
            parcel(m, 0.35, 0.32, 0.3, CARDBOARD, 1)
    for s in (-1, 1):
        m.spot("rummage", CHEST + s * 0.335, 1.12, turn=180)
    with m.at(LADDER, D / 2 - 0.135):
        ladder(m)
    m.ladder((LADDER, 1.45), (LADDER, 1.86), (LADDER, 1.86, H + 0.08))

    switch(m)
    lamp(m)
    with m.at(W / 2 - 0.004, 0.55, 0.82, turn=-90, lean=-2):
        pin_board(m)
    with m.at(W / 2 - 0.045, -0.85, 0.3, turn=-90):
        socket(m)

    # Old newspapers to sit on and read, below the notes.
    for px, py, turn, count, seed in ((2.86, 0.98, -75, 6, 1), (2.88, 0.36, -100, 7, 5), (2.7, -1.35, -60, 6, 3)):
        with m.at(px, py, turn=turn):
            newspapers(m, count, seed)
            m.spot("oldNews", 0, -0.03, count * 0.03)
    for px, py, turn in ((-0.1, -0.35, 0), (1.8, -0.2, 70)):
        with m.at(px, py, turn=turn):
            d.chat(m)
