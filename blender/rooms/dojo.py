"""Three great doors of stone, of fire, water and snow, between statues in robes, around straw mats in a frame of worn planks: there
the master sits behind a red gate, before the badge of the three elements. One comes in by a wide stair in front.

The walls stand at a slant, so that the doors at the sides can be seen. What moves here is in src/render/dojo.ts."""

import itertools
import math
from random import Random
from typing import NamedTuple

import furniture as f
import plants
from lib import curve, inset, loop
from mathutils import Vector
from rough import masonry, mixed, patchy, trunk
from shapes import patch, plaster
from study import padded

BACK, FRONT, H = 2.2, -2.5, 2.24
"""How far the room goes back and to the front, and how high its walls are."""
SLANT = 0.2
"""How much farther out the side walls are for each bit nearer to the front."""
WALL_END = -1.8
"""Where the side walls end, before the front."""
FRAME = 0.09
"""How high the frame of planks is over the mats."""
PIT_BACK, PIT_FRONT = 1.35, -1.45
"""Between these the floor is lower."""
STAIR, STAIR_BACK, STAIR_FRONT, DEEP = 1.1, -1.62, -2.47, 0.76
"""The stair in front: how far to either side it goes, where it begins and ends, and how far down it leads."""
BAND = 1.64
"""How high up the windows begin, with the beam below them."""

WOOD = ("#6a523a", "#5b4632", "#4e3b2a", "#71583d", "#574031")
WOOD_DARK, BEAM, BEAM_LIGHT = "#3d2a1c", "#7a5d3a", "#94734a"
STRAW, STRAW_DARK, STRAW_LIGHT, SEAM = "#e3c57c", "#d3b266", "#f3dd9c", "#86683c"
RED, RED_DARK = "#b23a2c", "#7e2a22"
GOLD, GOLD_DARK, GOLD_LIGHT = "#b8963a", "#6f5a20", "#e2c35c"


class Element(NamedTuple):
    """The colors of a door and of everything around it."""

    name: str
    stone: str
    dark: str
    light: str
    leaf: str
    panel: str
    statue: tuple[str, str, str]
    """Its shade, its color and its light."""
    wall: tuple[str, str]
    """At the top and at the bottom."""
    carving: str
    bricks: tuple[str, ...]
    glow: tuple[str, str]
    """Of the walls behind the door, at their top and at their foot."""
    shines: str
    floor: tuple[str, str]
    """Of the place behind the door, from its front to its back."""


FIRE = Element(
    "fire",
    stone="#8a5644",
    dark="#4a2c28",
    light="#c8763c",
    leaf="#9c5236",
    panel="#4e2823",
    statue=("#3a211c", "#8e4c2c", "#e08a3c"),
    wall=("#4c3b38", "#7c4a34"),
    carving="#b0603a",
    bricks=("#5f4640", "#543c38", "#6b4e44"),
    glow=("#d2541a", "#ffcf3e"),
    shines="#ff8a2a",
    floor=("#e88f2e", "#fff08a"),
)
WATER = Element(
    "water",
    stone="#546d58",
    dark="#2a3b32",
    light="#84a57f",
    leaf="#5c6a42",
    panel="#33402c",
    statue=("#232d27", "#596650", "#94b69a"),
    wall=("#343a42", "#38606a"),
    carving="#5794a0",
    bricks=("#4d5254", "#454a4e", "#565b5a"),
    glow=("#0d3c4a", "#2b9aa6"),
    shines="#46d2e2",
    floor=("#46c8d0", "#b8faf4"),
)
SNOW = Element(
    "snow",
    stone="#98a5ba",
    dark="#5b657c",
    light="#d3dfee",
    leaf="#a9b6cb",
    panel="#5f6c86",
    statue=("#3f5a70", "#7fa3b8", "#d6ecf6"),
    wall=("#646b7e", "#8492a8"),
    carving="#b4c4d8",
    bricks=("#6f7588", "#666b7e", "#7c8396"),
    glow=("#5f94d0", "#b4d6f4"),
    shines="#bfe0ff",
    floor=("#dcebfa", "#ffffff"),
)


def side_at(y):
    """How far to the side the walls are there."""
    return 2.4 + SLANT * (BACK - y)


def pit_at(y):
    """The same for the edge of the lower floor."""
    return 1.66 + SLANT * (PIT_BACK - y)


SIDE_WALL = {"y": (BACK + WALL_END) / 2, "turn": 90 - math.degrees(math.atan(SLANT))}
"""The middle of a side wall and how far the left one is turned."""
SIDE_LENGTH = (BACK - WALL_END) * math.hypot(1, SLANT)
SIDE_DOOR = 0.12
"""How far behind the middle of the wall the side doors are."""


def on_side(m, s):
    """At the foot of the middle of a side wall, which faces -Y from there: the left one for -1. The back is at `-s` along X."""
    y = SIDE_WALL["y"]
    return m.at(s * side_at(y), y, turn=-s * SIDE_WALL["turn"])


def mirrored(s, points):
    """An outline of the right half of something, or its mirror image for -1."""
    return points if s > 0 else [(-x, z) for x, z in reversed(points)]


# --- the floor ---


def planks(m, outer, inner, count, seed):
    """A part of the frame of planks: from one line, at the walls, to another, at the edge of the lower floor, each given by its two ends.
    Their ends are worn, and not in line. Seen from the edge, both run from the left to the right."""
    luck = Random(seed)
    outer, inner = [[Vector(p) for p in line] for line in (outer, inner)]
    m.sheet([[(*p, 0.02) for p in line] for line in (inner, outer)], WOOD_DARK)
    cuts = [0.0, *((k + luck.uniform(-0.16, 0.16)) / count for k in range(1, count)), 1.0]
    last = -1
    for a, b in itertools.pairwise(cuts):
        kind = luck.choice([k for k in range(len(WOOD)) if k != last])
        last, color, out = kind, WOOD[kind], luck.uniform(-0.035, 0.025)
        gap = 0.006 / (inner[1] - inner[0]).length
        high, bends = FRAME * luck.uniform(0.93, 1.04), [luck.uniform(-0.012, 0.012) for _ in range(5)]

        def place(u, v, z, a=a + gap, b=b - gap, bends=bends, out=out):
            """Across a plank and along it, both from 0 to 1."""
            t = a + (b - a) * u
            start, end = outer[0].lerp(outer[1], t), inner[0].lerp(inner[1], t)
            way = (end - start).normalized()
            p = start.lerp(end, v) + way * (out + bends[round(u * 4)]) * v**4
            return (p.x, p.y, z)

        def shade(at, color=color, seed=seed + kind):
            line = (inner[1] - inner[0]).normalized()
            off = at.xy - inner[0]
            tone = 0.35 * (patchy(at.x, at.y, 0.35, seed) - 0.5)
            worn = 0.3 * max(0, 1 - abs(off.x * line.y - off.y * line.x) / 0.16)
            return mixed(mixed(color, "#c9a26c", worn), WOOD_DARK if tone < 0 else "#c49a68", abs(tone))

        us = (0, 0.25, 0.5, 0.75, 1)
        rows = [[place(u, v, high) for u in us] for v in (0.985, 0.8, 0.6, 0.4, 0.2, 0)]
        m.sheet(rows, shade, blend=True)
        front = [[place(u, v, z) for u in us] for v, z in ((1, 0), (1.004, high * 0.5), (1, high - 0.014), (0.985, high))]
        m.sheet(front, lambda at, color=color: mixed(mixed(color, WOOD_DARK, 0.45), color, at.z / FRAME), blend=True)
        if abs(outer[0].y - STAIR_BACK) < 0.001:  # its end over the stair
            m.sheet([[place(u, 0, z) for u in us[::-1]] for z in (FRAME * 0.8, high)], "#5a4432")
        for u in (0, 1):
            side = [[place(u, v, z) for v in ((1, 0.5, 0) if u else (0, 0.5, 1))] for z in (0, high)]
            m.sheet(side, mixed(color, WOOD_DARK, 0.6))
        dark = mixed(color, WOOD_DARK, 0.45)
        swing = min(0.03, 0.03 * (outer[0] - inner[0]).length)
        for _ in range(4):  # its grain
            u, start, long, wave = luck.uniform(0.12, 0.88), luck.uniform(0.03, 0.5), luck.uniform(0.25, 0.48), luck.uniform(0, 6)
            line = [
                (
                    min(0.97, max(0.03, u + swing * math.sin(k * 0.9 + wave))),
                    start + long * k / 7,
                    0.012 * math.sin(math.pi * (k + 0.3) / 7.6),
                )
                for k in range(8)
            ]
            m.sheet([[lane(place, u + s * w, v, high + 0.0015) for u, v, w in line] for s in (-1, 1)], dark)


def lane(place, u, v, z):
    """A point on a plank between its lines, where those are straight."""
    a, b = place(0, v, z), place(1, v, z)
    return tuple(p + (q - p) * u for p, q in zip(a, b))


def turned_over(lines):
    """The two lines of a part of the frame on the other side of the room."""
    outer, inner = [[(-x, y) for x, y in line[::-1]] for line in lines]
    return outer, inner


def frame(m):
    """The planks around the mats, laid along each side, with a landing before the stair."""
    back, front, near = pit_at(PIT_BACK), pit_at(PIT_FRONT), side_at(FRONT)
    planks(m, [(-side_at(BACK), BACK), (side_at(BACK), BACK)], [(-back, PIT_BACK), (back, PIT_BACK)], 11, 1)
    left = [(-near, FRONT), (-side_at(BACK), BACK)], [(-front, PIT_FRONT), (-back, PIT_BACK)]
    planks(m, left[0], left[1], 9, 2)
    planks(m, *turned_over(left), count=9, seed=3)
    corner = [(-STAIR, FRONT), (-near, FRONT)], [(-STAIR, PIT_FRONT), (-front, PIT_FRONT)]
    planks(m, corner[0], corner[1], 4, 4)
    planks(m, *turned_over(corner), count=4, seed=5)
    planks(m, [(STAIR, STAIR_BACK), (-STAIR, STAIR_BACK)], [(STAIR, PIT_FRONT), (-STAIR, PIT_FRONT)], 3, 6)


def mats(m):
    """Large mats of woven straw with dark seams between them, all over the lower floor."""
    m.sheet([[(-pit_at(y) - 0.05, y, -0.004), (pit_at(y) + 0.05, y, -0.004)] for y in (PIT_FRONT - 0.05, PIT_BACK + 0.05)], SEAM)
    rows, columns, luck = (-1.47, -0.42, 0.55, 1.37), (-1.02, -0.5, 0, 0.5, 1.02), Random(4)
    for (y1, y2), (c1, c2) in itertools.product(itertools.pairwise(rows), itertools.pairwise(columns)):
        tone, reeds = luck.uniform(0, 0.35), 24

        def place(u, y, c1=c1, c2=c2):
            left, right = c1 * pit_at(y) + 0.008, c2 * pit_at(y) - 0.008
            return left + (right - left) * u, y

        def color(at, tone=tone):
            straw = mixed(mixed(STRAW, STRAW_DARK, tone + 0.4 * patchy(at.x, at.y, 0.6)), STRAW_LIGHT, 0.5 * daylight(at.x, at.y))
            return mixed(mixed(SEAM, STRAW_DARK, 0.4), straw, at_edge(at))

        for k in range(reeds):
            low, high = (y1 + 0.008 + (y2 - y1 - 0.016) * i / reeds for i in (k, k + 1))
            shade = [0, 0.07, 0.02, 0.1][k % 4]
            line = [[(*place(u / 5, y), 0) for u in range(6)] for y in (low, high)]
            m.sheet(line, lambda at, shade=shade: mixed(color(at), "#8a6a34", shade), blend=True)
        for _ in range(7):  # reeds that shine a little
            u, y, long = luck.uniform(0.05, 0.8), luck.uniform(y1 + 0.05, y2 - 0.05), luck.uniform(0.05, 0.13)
            (x, _), pale = place(u, y), mixed(STRAW_LIGHT, "#fff2c0", 0.3)
            m.sheet([[(x, y, 0.001), (x + long / 2, y + s * 0.006, 0.001), (x + long, y, 0.001)] for s in (-1, 1)], pale)


def at_edge(at):
    """From 0 at the edge of the lower floor, where little light gets to, to 1 a little farther in."""
    return min(pit_at(at.y) - abs(at.x), PIT_BACK - at.y, at.y - PIT_FRONT) / 0.3


def daylight(x, y):
    """How bright the light from the upper left makes the floor there, 0 to 1."""
    across, along = (x + 0.85) * 0.8 + (y - 0.1) * 0.6, (y - 0.1) * 0.8 - (x + 0.85) * 0.6
    return math.exp(-((across / 0.55) ** 2) - (along / 1.5) ** 2)


def stair(m):
    """Down through the frame in front, the darker the deeper, where whoever comes in is out of sight at first."""
    count = 6
    for k in range(count):
        top, y = FRAME - (k + 1) * DEEP / count, STAIR_BACK - (k + 0.5) * (STAIR_BACK - STAIR_FRONT) / count
        color = mixed("#8f7a68", "#3e3134", k / (count - 1))
        deep = (STAIR_BACK - STAIR_FRONT) / count
        thick = 0.16 if k < count - 1 else 0.04  # the last one stays above the foundation's foot
        with m.at(0, y, top - thick):
            m.box(2 * STAIR, deep, thick - 0.03, mixed(color, "#241a18", 0.45))
            with m.at(0, -0.008, thick - 0.03):
                m.box(2 * STAIR, deep + 0.016, 0.03, color, bevel=0.007)
        for x in (-0.55, 0.03, 0.6):  # where its boards meet
            with m.at(x + 0.07 * (-1) ** k, y - 0.006, top):
                f.flat(m, 0.008, deep, mixed(color, "#1c1412", 0.6))
    for s in (-1, 1):
        rows = [(s * (STAIR + 0.002), y) for y in (STAIR_BACK, STAIR_FRONT)][::s]
        m.sheet([[(*p, z) for p in rows] for z in (FRAME - DEEP - 0.03, FRAME)], "#2e2220")
        with m.at(s * (STAIR + 0.055), (STAIR_BACK + STAIR_FRONT) / 2):
            m.box(0.11, STAIR_BACK - STAIR_FRONT, FRAME + 0.03, "#4a3524", bevel=0.012)
        with m.at(s * (STAIR + 0.055), STAIR_BACK + 0.06):
            m.box(0.15, 0.15, FRAME + 0.055, "#5a4029", bevel=0.014)
    with m.at(0, STAIR_BACK - 0.002):
        m.sheet([[(x, 0, z) for x in (-STAIR - 0.004, STAIR + 0.004)] for z in (-0.06, FRAME - 0.002)], "#5a4432")


def foundation(m):
    """What the room stands on, deep enough for the stair: rough stones under a sill, planks at its sides."""
    low, wide, back = FRAME - DEEP - 0.04, side_at(FRONT) + 0.02, side_at(BACK) + 0.1
    y1, y2 = FRONT - 0.05, BACK + 0.12
    around = [(-wide, y1), (wide, y1), (back, y2), (-back, y2)]
    m.loft([[(x, y, z) for x, y in around] for z in (low, FRAME - 0.01)], "#4a3a34", open_ends=(True, True))
    m.sheet([[(x, STAIR_FRONT, z) for x in (STAIR, -STAIR)] for z in (low, FRAME)], "#2e2220")
    with m.at(0, y1):
        outline = [(-wide, low), (wide, low), (wide, -0.02), (-wide, -0.02)]
        masonry(m, outline, 3, ("#6a5f62", "#5d5358", "#766a68", "#645a5e"), seed=5, depth=0.035, gap=0.022)
        with m.at(0, 0.03, -0.03):
            rows = [((0.0, 0), (-0.07, 0.01), (-0.075, 0.1), (-0.06, 0.14), (0.06, 0.14), (0.07, 0.0))]
            f.strip(m, 2 * wide + 0.08, rows[0][::-1], lambda face: "#8a6a48" if face.normal.z > 0.3 else "#5c4230")
            for x in (-2.1, -0.7, 0.75, 2.2):
                with m.at(x, -0.076, 0.05):
                    m.sheet([[(-0.004, 0, z), (0.004, 0, z)] for z in (-0.04, 0.05)], WOOD_DARK)


# --- the walls ---


def walls(m):
    """Slanted at the sides, each in the colors of its element, and one over the other: rough stones, carvings, a beam and windows."""
    with m.at(0, BACK):
        wall(m, WATER, side_at(BACK), 0)
    m.wall_at = (BACK - 0.004) * 1.55
    for s, element in ((-1, FIRE), (1, SNOW)):
        with on_side(m, s):
            wall(m, element, SIDE_LENGTH / 2, -s * SIDE_DOOR, seed=3 + s)
            with m.at(s * SIDE_LENGTH / 2, 0.06):  # where it ends
                m.box(0.16, 0.2, H + 0.02, "#5c432c", bevel=0.02)
    for s in (-1, 1):  # posts in the corners
        with m.at(s * (side_at(BACK) - 0.02), BACK - 0.03):
            m.box(0.13, 0.13, H + 0.01, BEAM, bevel=0.015)


def wall(m, e, half, door, seed=0):
    """It faces -Y, goes so far to both sides and has a door of its element in it."""
    x1, x2, hole = -half, half, (door - DOOR["half"], door + DOOR["half"], 0, DOOR["top"])
    f.pierced(m, x1, x2, H, "#5a4434", [hole])
    low, top = 0.52, BAND
    plaster(m, x1, x2, low - 0.05, top, lambda x, z: mixed(e.wall[1], e.wall[0], (z - low) / (top - low) * 1.15), [hole])
    # Light behind the stones shows between them, and src/render/dojo.ts moves more of it along there.
    joint = "#c2521c" if e is FIRE else "#9fb0c8"
    for a, b in ((x1, hole[0] - 0.1), (hole[1] + 0.1, x2)):
        rows = [[(a + (b - a) * k / 14, -0.012, z) for k in range(15)] for z in (FRAME - 0.02, 0.22, 0.37, low)]
        if e is WATER:
            m.sheet(rows, lambda p: mixed("#0f4f5e", "#46cfe0", 2.2 * patchy(p.x, p.z, 0.3, 6) - 0.6), blend=True, material="glow")
        else:
            m.sheet(rows, lambda p: mixed(joint, e.bricks[1], (p.z - FRAME) / 0.4 + (0.1 if e is FIRE else 0.4)), blend=True)
        masonry(m, [(a, FRAME - 0.02), (b, FRAME - 0.02), (b, low), (a, low)], 3, e.bricks, seed=seed + round(a * 7), depth=0.055, gap=0.02)
    for a, b in ((x1, hole[0] - 0.22), (hole[1] + 0.22, x2)):
        carvings(m, e, a, b, seed + round(b))
    with m.at((x1 + x2) / 2, 0, BAND):
        high_windows(m, 2 * half, e is not WATER, seed)


def carvings(m, e, x1, x2, seed):
    """Lines carved into the wall: clouds all along its top, and waves, flames or drifts below them, lighter toward the floor."""
    luck, dark = Random(seed + 9), mixed(e.wall[0], "#101010", 0.45)

    def color(at):
        return mixed(e.carving, dark, (at.z - 0.55) / 1.0)

    def carve(line, r=0.0085):
        points = [(max(x1 + 0.02, min(x2 - 0.02, x)), -0.006, z) for x, z in line]
        m.tube(points, r, color, sides=4, blend=True, open_ends=(True, True))

    x = x1
    while x < x2 - 0.05:  # clouds
        wide = luck.uniform(0.2, 0.36)
        for up, much in ((1.4, 0.07), (1.29, 0.05)):
            carve([(x + wide * k / 6, up + much * math.sin(math.pi * k / 6) + 0.04 * math.sin(x * 3)) for k in range(7)])
        x += wide
    if e is WATER:
        curl = ((-0.24, 0), (-0.1, 0.02), (0.02, 0.09), (0.08, 0.19), (0.05, 0.28), (-0.03, 0.3), (-0.08, 0.25), (-0.05, 0.2), (0.0, 0.215))
        inner = ((-0.3, 0.05), (-0.17, 0.08), (-0.08, 0.15), (-0.06, 0.19))
        foot = ((0.0, 0.0), (0.09, 0.07), (0.18, 0.09), (0.26, 0.05))
        for z, step, size in ((0.57, 0.42, 1.0), (0.86, 0.5, 0.9)):
            for k in range(math.ceil((x2 - x1) / step) + 1):
                at, big = x1 + (k + 0.25 * (z > 0.8)) * step + luck.uniform(-0.05, 0.05), size * luck.uniform(0.85, 1.15)
                for shape in (curl, inner, foot):
                    carve(
                        [(at + px * big, z + pz * big) for px, _, pz in curve([(px, 0, pz) for px, pz in shape], round(1.6 * len(shape)))]
                    )
    elif e is FIRE:
        tongue = ((-0.13, 0), (-0.15, 0.14), (-0.06, 0.24), (-0.09, 0.4), (0.03, 0.27), (0.02, 0.17), (0.09, 0.25), (0.13, 0.13), (0.1, 0))
        for z, step in ((0.56, 0.3), (0.88, 0.37)):
            for k in range(math.ceil((x2 - x1) / step) + 1):
                at, big = x1 + (k + 0.4 * (z > 0.8)) * step + luck.uniform(-0.04, 0.04), luck.uniform(0.75, 1.1)
                for share in (1, 0.5):
                    points = curve([(px * share, 0, pz * share) for px, pz in tongue], 15)
                    carve([(at + px * big, z + pz * big) for px, _, pz in points])
    else:
        for z, step in ((0.6, 0.4), (0.78, 0.5)):
            for k in range(math.ceil((x2 - x1) / step) + 1):
                at = x1 + k * step
                carve([(at + step * t / 8, z + 0.1 * math.sin(math.pi * t / 8) ** 1.5) for t in range(9)])
        for _ in range(9):
            x, z, r = luck.uniform(x1 + 0.15, x2 - 0.15), luck.uniform(0.95, 1.24), luck.uniform(0.05, 0.09)
            for a in (0, 60, 120):
                c, s = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
                carve([(x - c, z - s), (x, z), (x + c, z + s)], 0.007)


def high_windows(m, wide, has_rail, seed):
    """Paper in a grid of dark laths between two heavy beams, along the top of a wall. The side walls have a rail before it."""
    luck, high = Random(seed), H - BAND
    light = lambda at: mixed("#d9c79a", "#fff6d6", 0.45 + 0.5 * (at.z - 0.2) / 0.3 + 0.25 * math.sin(at.x * 2.3 + seed))  # noqa: E731
    count = round(wide / 0.24)
    m.sheet(
        [[(wide * (k / count - 0.5), -0.008, z) for k in range(count + 1)] for z in (0.14, high - 0.05)], light, material="glow", blend=True
    )
    laths = round(wide / 0.105)
    for k in range(1, laths):
        thick = k % 7 == 0
        with m.at(wide * (k / laths - 0.5), -0.03 if thick else -0.018, 0.14):
            m.box(0.045 if thick else 0.012, 0.06 if thick else 0.02, high - 0.19, BEAM if thick else "#3f3020")
    for z in (0.23, 0.32, 0.41):
        with m.at(0, -0.018, z):
            m.box(wide, 0.02, 0.012, "#3f3020")
    for z, h, out, color in ((0, 0.13, 0.13, BEAM), (0.13, 0.03, 0.16, BEAM_LIGHT), (high - 0.07, 0.1, 0.12, BEAM)):
        for s in (-1, 1):  # each beam in two, or it would count as a wall, which the light of the doors leaves out
            with m.at(s * (wide / 4 + 0.01), -out / 2 + 0.03, z):
                m.box(wide / 2 + 0.02, out + 0.06, h, color, bevel=0.012)
        for _ in range(round(wide * 3) if h > 0.05 else 0):  # grain, and here and there a joint
            x, up, long = luck.uniform(-wide / 2 + 0.05, wide / 2 - 0.5), z + luck.uniform(0.2, 0.8) * h, luck.uniform(0.15, 0.45)
            line = [(x + long * k / 5, -out - 0.001, up + 0.005 * math.sin(k * 1.3 + x)) for k in range(6)]
            m.sheet(
                [[(px, y, pz + s * 0.002 * math.sin(math.pi * (k + 0.4) / 5.8)) for k, (px, y, pz) in enumerate(line)] for s in (-1, 1)],
                "#4d3821",
            )
    with m.at(0, 0.06, high):
        m.box(wide + 0.1, 0.22, 0.05, BEAM_LIGHT, bevel=0.015)
    if has_rail:
        for z in (0.24, 0.36):
            m.tube([(-wide / 2, -0.13, z), (wide / 2, -0.13, z)], 0.014, BEAM_LIGHT, sides=6)
        for k in range(round(wide / 0.4) + 1):
            with m.at(wide * (k / round(wide / 0.4) - 0.5), -0.13, 0.15):
                m.box(0.035, 0.035, 0.25, BEAM_LIGHT, bevel=0.006)


# --- the doors ---

DOOR = {"half": 0.44, "sill": 0.21, "top": 1.5, "deep": 0.52}
"""Of each door: half its width, how high its sill and its top are, and how far it goes back behind the wall."""
EMBLEM, DISC = 0.68, 0.33
"""How high over the sill the middle of the round emblem is, and how large it is."""


def great_door(m, e):
    """Two tall leaves with a round emblem between thick pillars, under a heavy lintel and up its steps, in a wall that faces -Y."""
    half, sill, top = DOOR["half"], DOOR["sill"], DOOR["top"]
    behind_door(m, e)
    for s, way in ((-1, "Left"), (1, "Right")):
        with m.at(z=sill), m.piece(f"{e.name}{way}", s * half, 0.055, 0):  # its back edge, or it would turn into the wall
            leaf(m, e, s)
        with m.at(s * 0.585, -0.09, sill):
            pillar(m, e, top - sill)
        with m.at(s * (half + 0.055), -0.012, FRAME):
            m.box(0.11, 0.05, top - FRAME, mixed(e.dark, e.stone, 0.4), bevel=0.01)
    # The steps, whose edges are worn, in the light from under the door.
    for w, d, z1, z2 in ((1.66, 0.6, 0, 0.145), (1.52, 0.44, 0.145, sill)):
        n = 9
        edge = [(w * (k / n - 0.5), -d + 0.01 * math.sin(k * 2.3 + d * 9)) for k in range(n + 1)]
        outline = [*edge, (w / 2, 0.02), (-w / 2, 0.02)]
        rings = [(outline, z1), (outline, z2 - 0.02), (inset(outline, 0.012), z2)]
        m.loft(
            [[(x, y, z) for x, y in ring] for ring, z in rings],
            lambda face: e.stone if face.normal.z > 0.25 else e.dark,
            open_ends=(True, True),
        )
        front = rings[2][0][: n + 1]
        m.sheet([[(x, y + (0.008 - y) * t, z2) for x, y in front] for t in (0, 0.3, 0.6, 1)], lambda at: weathered(e, at), blend=True)
    m.sheet(
        [[(x, y, sill + 0.001) for x in (-0.44, 0, 0.44)] for y in (-0.4, -0.2, 0.0, 0.06)],
        lambda p: mixed(weathered(e, p), mixed(e.shines, e.floor[0], 1 + p.y * 9), 1 + p.y * 2.6),
        blend=True,
    )
    m.lamp(0, -0.5, 0.42, color=e.shines, strength={"fire": 1.3, "water": 0.9, "snow": 0.7}[e.name], reach=1.4)
    m.lamp(0, -0.75, 1.0, color=e.shines, strength={"fire": 0.7, "water": 0.8, "snow": 0.5}[e.name], reach=1.5)
    lintel(m, e)


def weathered(e, at):
    """The stone of an element, in soft patches."""
    tone = 1.1 * (patchy(at.x + at.z, at.y - at.z, 0.22, len(e.name)) - 0.5)
    return mixed(e.stone, e.dark if tone < 0 else e.light, abs(tone))


def lintel(m, e):
    """It gets wider toward its top, which is worn, with cracks in it."""
    top, luck = DOOR["top"], Random(len(e.name))
    rings = (
        (0.72, 0.22, 0),
        (0.735, 0.25, 0.018),
        (0.755, 0.27, 0.03),
        (0.785, 0.31, 0.1),
        (0.82, 0.335, 0.135),
        (0.86, 0.36, 0.14),
        (0.86, 0.36, 0.2),
        (0.845, 0.345, 0.215),
        (0.8, 0.3, 0.215),
        (0.79, 0.29, 0.235),
    )

    def shade(at):
        up = (at.z - top) / 0.2
        return mixed(e.light, weathered(e, at), up * 2.2) if up < 0.45 else mixed(weathered(e, at), e.dark, (up - 0.45) * 0.7)

    fronts = [[(w * (k / 5 - 1), -d, top + z) for k in range(11)] for w, d, z in rings]
    m.loft(
        [[*front, (w, 0, top + z), (-w, 0, top + z)] for front, (w, _, z) in zip(fronts, rings)], shade, blend=True, open_ends=(True, True)
    )
    _, d, z = rings[-1]
    m.sheet([[(x, y * t, top + z) for x, y, _ in fronts[-1]] for t in (1, 0.5, 0)], shade, blend=True)
    for k in range(5):
        x, along = (k - 2) * 0.31 + luck.uniform(-0.08, 0.08), luck.uniform(-0.09, 0.09)
        line = [(x + along * t + 0.012 * (-1) ** i, -d * (1 - 0.6 * t)) for i, t in enumerate((0, 0.35, 0.7, 1))]
        half = (0.006, 0.005, 0.003, 0.0004)
        m.sheet([[(x + side * thick, y, top + z + 0.0015) for (x, y), thick in zip(line, half)] for side in (1, -1)], e.dark)


def small_flame(m, r, color):
    patch(
        m,
        [(0, -r), (0.7 * r, -0.5 * r), (0.6 * r, 0.2 * r), (0.1 * r, 1.2 * r), (0.0, 0.5 * r), (-0.4 * r, 0.8 * r), (-0.7 * r, -0.4 * r)],
        color,
        thick=0.01,
    )


def small_wave(m, r, color):
    m.tube([(r * 1.9 * (k / 8 - 0.5), 0, r * 0.7 * math.sin(k * math.tau / 8)) for k in range(9)], r * 0.22, color, sides=5)


def small_flake(m, r, color):
    for k in range(3):
        with m.at(lean=60 * k), m.at(0, -0.004, -r):
            m.box(r * 0.3, 0.012, 2 * r, color)


def pillar(m, e, h):
    """A thick round one on a square foot, with carved bands. Its lower part is in the light of the door."""
    m.box(0.33, 0.33, 0.07, e.dark, bevel=0.014)
    with m.at(z=0.07):
        m.box(0.29, 0.29, 0.055, e.stone, bevel=0.012)
    turned = [
        (0.128, 0.12),
        (0.135, 0.14),
        (0.125, 0.16),
        (0.122, 0.3),
        (0.121, 0.45),
        (0.12, 0.6),
        (0.12, 0.75),
        (0.12, 0.92),
        (0.121, h - 0.17),
        (0.132, h - 0.16),
        (0.132, h - 0.12),
    ]
    turned += [(0.121, h - 0.11), (0.124, h - 0.03), (0.14, h)]
    m.lathe(
        turned, lambda at: mixed(mixed(e.light, e.stone, at.z * 1.5), e.dark, 0.45 * patchy(at.x * 2, at.z, 0.22, 3)), sides=20, blend=True
    )
    for a in range(-80, 81, 20):  # hollows cut all along it
        c, s = math.sin(math.radians(a)) * 0.124, -math.cos(math.radians(a)) * 0.124
        with m.at(c, s, 0.2, turn=a):
            m.box(0.007, 0.004, h - 0.42, e.dark)
    if e is WATER:  # light in its cracks
        luck = Random(round(m.here().x * 9))
        for k in range(4):
            a, z = luck.uniform(-1.0, 1.0), 0.16 + 0.07 * k
            line = [(math.sin(a + i * 0.3) * 0.126, -math.cos(a + i * 0.3) * 0.126, z + luck.uniform(-0.035, 0.035)) for i in range(4)]
            m.tube(line, 0.0055, "#5fe4f0", sides=4, material="glow")


def behind_door(m, e):
    """The lit place that one sees when the door is open: brighter toward its foot, with a fire, falling water or drifts of snow."""
    half, sill, top, deep = DOOR["half"], DOOR["sill"], DOOR["top"], DOOR["deep"]

    def light(at):
        foot = 1 - (at.z - sill) / (top - sill)
        return mixed(e.glow[0], e.glow[1], foot * (0.35 + 0.65 * at.y / deep))

    def ground(at):
        return mixed(e.floor[0], e.floor[1], at.y / deep)

    side = half - 0.003  # before the edge of the wall, or both would flicker
    corners = [(-side, 0.0), (-side, deep / 2), (-side, deep), (side, deep), (side, deep / 2), (side, 0.0)]
    m.sheet([[(x, y, z) for x, y in corners] for z in (sill, 0.6, 1.1, top)], light, material="glow", blend=True)
    m.sheet([[(x, y, sill) for x in (-half, half)] for y in (0, deep / 2, deep)], ground, material="glow", blend=True)
    # The ceiling slopes down toward the back, as `finish` takes away what faces straight down.
    m.sheet([[(x, y, z) for x in (-half, half)] for y, z in ((deep, top - 0.2), (0, top))], e.glow[0], material="glow")
    out = [(half + 0.03, 0.03), (half + 0.03, deep + 0.03), (-half - 0.03, deep + 0.03), (-half - 0.03, 0.03)]
    m.sheet([[(x, y, z) for x, y in out] for z in (0, top / 2, top + 0.03)], "#4a382c")
    with m.at(0, deep / 2 + 0.05, top + 0.03):
        m.box(2 * half + 0.16, deep + 0.1, 0.05, BEAM, bevel=0.012)
    if e is FIRE:
        for x, y, size in ((-0.18, 0.08, 0.46), (0.17, 0.08, 0.5), (0.0, 0.05, 0.72)):
            with m.at(x, deep - y, sill):
                m.moving("fire", size)
    elif e is WATER:

        def water(at):
            return mixed("#2596a6", "#d4fbf6", 0.42 + 0.3 * math.sin(at.x * 47) + 0.25 * math.sin(at.x * 83 + 1) - 0.25 * (at.z - 0.9))

        xs = [0.38 * (k / 16 - 1) for k in range(33)]
        m.sheet(
            [[(x, deep - 0.05 - 0.012 * math.cos(x * 47), z) for x in xs] for z in (sill, 0.8, top)], water, material="glow", blend=True
        )
        for x, h in ((-0.22, 1.24), (0.01, 1.28), (0.23, 1.21)):
            with m.at(x, deep - 0.08, sill + h):
                m.moving("waterfall", h)
    else:
        for x, y, r in ((-0.21, 0.4, 0.2), (0.17, 0.41, 0.24), (-0.02, 0.45, 0.17)):
            with m.at(x, y, sill):
                m.ball(
                    r,
                    lambda at, r=r: mixed("#8fbbe6", "#ffffff", at.z / r * 1.6),
                    scale=(1.08, 0.4, 0.8),
                    sides=14,
                    material="glow",
                    blend=True,
                )
        with m.at(0, 0.36, sill):
            m.moving("snowfall", top - sill)


def leaf(m, e, s):
    """Half of a door, seen from the middle of its sill: panels sunk in a frame, and half of the ring with the sign of its element."""
    wide, high, ring = DOOR["half"] - 0.004, DOOR["top"] - DOOR["sill"] - 0.004, DISC
    crack = 0.007

    def part(points, y, thick, color, **kw):
        with m.at(y=y - thick):
            m.slab(mirrored(s, points), thick, color, **kw)

    def rect(x1, x2, z1, z2):
        return [(x1, z1), (x2, z1), (x2, z2), (x1, z2)]

    def half_round(r, r_in=0.0, count=14):
        outer = [(max(crack, r * math.cos(a)), EMBLEM + r * math.sin(a)) for a in (math.pi * (k / count - 0.5) for k in range(count + 1))]
        inner = [
            (max(crack, r_in * math.cos(a)), EMBLEM + r_in * math.sin(a)) for a in (math.pi * (0.5 - k / count) for k in range(count + 1))
        ]
        return outer + (inner if r_in else [])

    part(rect(crack, wide, 0.004, high), 0.055, 0.03, e.panel)
    for x1, x2, z1, z2 in (
        (crack, 0.075, 0.004, high),
        (wide - 0.075, wide, 0.004, high),
        (0.07, wide - 0.07, 0.004, 0.12),
        (0.07, wide - 0.07, high - 0.12, high),
    ):
        part(rect(x1, x2, z1, z2), 0.026, 0.026, e.leaf)
    for x1, x2, z1, z2 in ((0.12, 0.3, 0.19, 0.27), (0.12, 0.3, high - 0.27, high - 0.19)):  # carved into its panels
        part(rect(x1, x2, z1, z2), 0.026, 0.006, mixed(e.panel, e.leaf, 0.35))
    with m.at(s * (crack + 0.004), -0.001):
        m.sheet([[(x, 0, z) for x in (-0.004, 0.004)] for z in (0.004, high)], e.floor[1], material="glow")
    part(half_round(ring), 0.026, 0.045, e.panel)
    half_ring(m, e, s, ring, crack)
    face = {"fire": "#5c2a26", "water": "#8a9a72", "snow": "#8fb4d4"}[e.name]
    part(half_round(ring - 0.045), -0.019, 0.003, face)
    if e is FIRE:
        flame = (
            (0, -0.255),
            (0.09, -0.245),
            (0.17, -0.19),
            (0.215, -0.09),
            (0.205, 0.03),
            (0.165, 0.15),
            (0.15, 0.06),
            (0.105, 0.015),
            (0.1, 0.1),
            (0.055, 0.19),
            (0, 0.262),
        )
        for share, down, thick, color in ((1, 0, 0.012, "#b3261e"), (0.7, -0.06, 0.02, "#e8862a"), (0.42, -0.125, 0.028, "#ffd83e")):
            points = [(max(crack, x * share), EMBLEM + z * share + down) for x, z in flame]
            part(points, -0.02, thick, color, material="glow" if share < 0.5 else "body")
    elif e is WATER:
        r = ring - 0.047
        for k, (up, color) in enumerate(((0.1, "#5f9a94"), (0.0, "#7a8a5c"), (-0.1, "#4a8a92"))):
            xs = [crack + (math.sqrt(r * r - up * up) - 0.004 - crack) * i / 16 for i in range(17)]
            crest = [
                (x, EMBLEM + min(up + 0.055 * (1 - abs(math.sin(math.pi * (x / 0.16 + k * 0.5)))), math.sqrt(max(0, r * r - x * x))))
                for x in xs
            ]
            start = math.asin(up / r)
            bowl = [
                (max(crack, r * math.cos(a)), EMBLEM + r * math.sin(a))
                for a in (-math.pi / 2 + (start + math.pi / 2) * i / 9 for i in range(10))
            ]
            part([*bowl, *crest[:-1][::-1]], -0.02, 0.009 + 0.009 * k, color)
    else:
        for a in (30, 90, 150):
            with m.at(0, -0.03, EMBLEM, lean=s * a):
                for x, z1, z2, lean in (
                    (0, 0.0, 0.255, 0),
                    (0, 0.13, 0.085, 48),
                    (0, 0.13, 0.085, -48),
                    (0, 0.19, 0.06, 48),
                    (0, 0.19, 0.06, -48),
                ):
                    with m.at(x, 0, z1, lean=lean):
                        m.box(0.034 if lean == 0 else 0.026, 0.03, z2, "#e4eef8", bevel=0.008)


def half_ring(m, e, s, r, crack):
    """Half of the round frame of an emblem, rounded, with studs."""
    angles = [math.pi * (k / 16 - 0.5) for k in range(17)]
    section = ((-0.05, -0.018), (-0.045, -0.04), (-0.025, -0.05), (-0.006, -0.042), (0.0, -0.018))
    rows = [[(s * max(crack, (r + out) * math.cos(a)), y, EMBLEM + (r + out) * math.sin(a)) for a in angles] for out, y in section]
    m.sheet(rows if s < 0 else rows[::-1], lambda face: mixed(e.stone, e.light, 0.3 + 0.7 * max(0, face.normal.z)), smooth=True)
    for k in range(7):
        a = math.radians(-78 + 26 * k)
        with m.at(s * (r - 0.025) * math.cos(a), -0.049, EMBLEM + (r - 0.025) * math.sin(a)):
            m.ball(0.0085, e.light, scale=(1, 0.6, 1), sides=6)


# --- the statues ---

ARMS = {
    "halt": (((0.26, -0.08, 0.56), (0.34, -0.17, 0.62), (0.4, -0.25, 0.84)), ((0.25, -0.08, 0.5), (0.18, -0.19, 0.42), (0.0, -0.3, 0.45))),
    "calm": (((0.24, -0.09, 0.49), (0.15, -0.2, 0.48), (0.02, -0.3, 0.68)), ((0.24, -0.09, 0.49), (0.15, -0.2, 0.48), (0.02, -0.3, 0.68))),
    "push": (
        ((0.22, -0.11, 0.58), (0.21, -0.24, 0.62), (0.17, -0.36, 0.82)),
        ((0.23, -0.1, 0.49), (0.2, -0.24, 0.44), (0.11, -0.43, 0.54)),
    ),
    "jug": (
        ((0.25, -0.08, 0.5), (0.17, -0.19, 0.48), (0.0, -0.29, 0.58)),
        ((0.27, -0.05, 0.47), (0.31, -0.09, 0.36), (0.325, -0.16, 0.22)),
    ),
}
"""How statues hold their flippers: the elbow, the wide end of the sleeve and the tip of each, as if on the right. The first one is its
right one, seen on the left."""


def statue(m, e, pose, seed=0):
    """A stern penguin of stone in a robe with folds, a belt, a headband and sandals, on a plinth, facing -Y."""
    dark, color, light = e.statue
    m.loft(
        [
            [(x * w, y * d, z) for x, y in inset([(-1, -1), (1, -1), (1, 1), (-1, 1)], 0)]
            for w, d, z in (
                (0.27, 0.25, 0),
                (0.27, 0.25, 0.02),
                (0.255, 0.235, 0.035),
                (0.25, 0.23, 0.2),
                (0.262, 0.242, 0.215),
                (0.262, 0.242, 0.25),
                (0.25, 0.23, 0.262),
            )
        ],
        lambda face: mixed(e.dark, e.stone, 0.75 if face.normal.z > 0.5 else 0.25),
    )

    def size(z):
        """How far around its middle the robe is there."""
        spots = (
            (0.05, 0.17),
            (0.12, 0.2),
            (0.24, 0.222),
            (0.36, 0.218),
            (0.44, 0.2),
            (0.54, 0.195),
            (0.62, 0.172),
            (0.69, 0.125),
            (0.74, 0.09),
        )
        for (z1, r1), (z2, r2) in itertools.pairwise(spots):
            if z <= z2:
                return r1 + (r2 - r1) * max(0, (z - z1) / (z2 - z1))
        return 0.09

    def on_it(a, z, out=0.0):
        r = size(z) + out
        return r * math.cos(a), r * 0.92 * math.sin(a), z

    def stony(at):
        """Lighter where it faces up or is worn, darker in its folds."""
        fold = 0.5 + 0.5 * math.sin(9 * math.atan2(at.y, at.x) + seed) if at.z < 0.4 else 0.6
        tone = 0.2 + 0.42 * fold + 0.35 * (at.z - 0.2) + 0.35 * (patchy(at.x + at.z, at.y + at.z, 0.12, seed) - 0.5)
        return mixed(dark, color, tone * 1.5) if tone < 0.66 else mixed(color, light, (tone - 0.66) * 1.6)

    around = [math.tau * k / 40 for k in range(40)]

    def cloth(levels, much, hem=lambda a: 0.0):
        """Rings of cloth, with folds that get deeper toward its hem, whose edge can go up and down."""
        rings = []
        for k, (z, out) in enumerate(levels):
            deep = much * (1 - k / (len(levels) - 1)) ** 0.8
            rings.append([on_it(a, z + hem(a) * (1 - min(1, k / 1.5)), out + deep * math.sin(9 * a + seed)) for a in around])
        m.loft(rings, stony, smooth=True, blend=True, open_ends=(True, True))

    hems = {
        "fire": lambda a: -0.035 * abs(math.sin(6 * a)),
        "water": lambda a: 0.02 * math.sin(8 * a),
        "snow": lambda a: 0.05 * abs((6 * a / math.pi) % 1 - 0.5),
    }
    with m.at(z=0.26):
        for s in (-1, 1):  # sandals
            with m.at(s * 0.095, -0.12, turn=s * 14):
                sole = [(x * 0.075, y * 0.13 - 0.02) for x, y in ((math.cos(a), math.sin(a)) for a in around[::3])]
                m.loft([[(x, y, z) for x, y in ring] for ring, z in ((sole, 0), (sole, 0.028), (inset(sole, 0.008), 0.034))], dark)
                with m.at(0, -0.02, 0.04):
                    m.ball(0.064, color, scale=(1, 1.6, 0.6), sides=12)
                for x in (-0.05, 0.05):
                    m.tube([(0, -0.12, 0.034), (x * 0.6, -0.07, 0.082), (x * 1.3, 0.02, 0.05)], 0.011, light, sides=5)
        cloth([(0.03, 0.0), (0.09, 0.0), (0.18, -0.005), (0.3, -0.01)], 0.014)
        cloth([(0.17, 0.022), (0.21, 0.02), (0.29, 0.014), (0.38, 0.006), (0.5, 0), (0.6, 0), (0.67, 0), (0.74, 0)], 0.017, hems[e.name])
        # The crossed edges of the robe, and its belt with a knot.
        for first in (True, False):
            points = []
            for k in range(11):
                t = k / 10 if first else 1 - k / 10
                a = math.radians(-188 + 116 * t if first else 8 - 116 * t)
                points.append((a, 0.7 - 0.27 * t**1.2, 0.018 if first else 0.012))
            m.sheet(
                [
                    [on_it(a, z + up, out + more) for a, z, out in points]
                    for up, more in ((-0.03, -0.006), (-0.022, 0.004), (0.022, 0.004), (0.032, -0.008))
                ],
                mixed(color, light, 0.45),
            )
        m.loft(
            [[on_it(a, z, out) for a in around] for z, out in ((0.395, 0.008), (0.4, 0.024), (0.445, 0.024), (0.45, 0.008))],
            mixed(dark, color, 0.35),
            open_ends=(True, True),
        )
        with m.at(0.02, -0.226, 0.42):
            m.ball(0.034, mixed(dark, color, 0.6), scale=(1.1, 0.6, 0.9), sides=10)
            for x, lean, long in ((-0.03, 12, 0.17), (0.03, -10, 0.14)):
                with m.at(x * 0.4, -0.004, 0, lean=lean):
                    m.slab([(-0.018, -long), (0.02, -long + 0.012), (0.014, 0), (-0.014, 0)], 0.014, mixed(dark, color, 0.5))
        for s, arm in zip((-1, 1), ARMS[pose]):
            sleeve(m, [(s * x, y, z) for x, y, z in ((0.1, 0.0, 0.62), *arm)], (dark, color, light), seed)
        if pose == "jug":
            with m.at(0.325, -0.16, 0.05):
                m.lathe(
                    [(0.05, 0), (0.085, 0.05), (0.09, 0.1), (0.055, 0.16), (0.04, 0.19), (0.055, 0.21), (0.035, 0.21), (0, 0.18)],
                    stony,
                    sides=14,
                    blend=True,
                )
        with m.at(z=0.84):
            head(m, e, seed)


def sleeve(m, line, colors, seed):
    """A wide sleeve from the shoulder over the elbow to its open end, with the flipper that sticks out of it as far as the last point."""
    dark, color, light = colors
    shoulder, elbow, end, tip = [Vector(p) for p in line]
    points = [Vector(p) for p in curve([shoulder, elbow, end], 8)]
    sizes = (0.062, 0.078, 0.084, 0.085, 0.086, 0.092, 0.1, 0.106)
    way = points[1] - points[0]
    turned, rings = way.to_track_quat("Z", "Y").to_matrix(), []

    def around(p, along, r, much):
        nonlocal way, turned
        turned, way = way.rotation_difference(along).to_matrix() @ turned, along
        return [
            p + turned @ Vector((r * math.cos(a), r * math.sin(a), 0)) * (1 + much * math.sin(5 * a + seed))
            for a in (math.tau * k / 18 for k in range(18))
        ]

    for k, (p, r) in enumerate(zip(points, sizes)):
        along = points[min(k + 1, 7)] - points[max(k - 1, 0)]
        rings.append(around(p, along, r, 0.012 * k))
    out = (points[-1] - points[-2]).normalized()

    def shine(at):
        tone = 0.42 + 2.2 * (at.z - (shoulder.z + end.z) / 2)
        return mixed(dark, light, tone + 0.4 * (patchy(at.x, at.y + at.z, 0.09, seed) - 0.5))

    m.loft(rings, shine, smooth=True, blend=True, open_ends=(True, True))
    # Its hem, and the dark inside.
    hem = [
        around(points[-1] + out * far, out, r, 0.03)
        for far, r in ((-0.022, 0.108), (-0.018, 0.118), (0.008, 0.12), (0.012, 0.102), (-0.05, 0.085), (-0.08, 0.0001))
    ]
    m.loft(hem[:4], mixed(color, light, 0.55), smooth=True, open_ends=(True, True))
    m.sheet([[*ring, ring[0]][::-1] for ring in (hem[5], hem[4], hem[3])], mixed(dark, color, 0.12))
    start, long = points[-1] - out * 0.07, tip - (points[-1] - out * 0.07)
    turned, way = long.to_track_quat("Z", "Y").to_matrix(), long
    flipper = [
        [start + long * t + turned @ Vector((w * math.cos(a), w * 0.55 * math.sin(a), 0)) for a in (math.tau * k / 12 for k in range(12))]
        for t, w in ((0, 0.05), (0.35, 0.06), (0.7, 0.052), (0.92, 0.028))
    ]
    m.loft([*flipper, [tip]], mixed(color, light, 0.35), smooth=True)


def head(m, e, seed):
    """Stern brows over narrow eyes, a broad beak, a band whose ends fly to one side, and hair tied in a knot."""
    dark, color, light = e.statue
    m.ball(0.158, lambda at: mixed(color, light, 1.6 * at.z + 0.25), scale=(1.02, 0.96, 1), sides=22, blend=True)
    with m.at(0, 0, 0.06):  # hair, in locks that stand up out of the band
        m.lathe([(0.15, 0.0), (0.148, 0.03), (0.122, 0.07), (0.07, 0.097), (0, 0.105)], mixed(dark, color, 0.2), sides=20)
        luck = Random(seed)
        for count, r, z, tilt in ((15, 0.136, 0.026, 16), (9, 0.1, 0.066, 12), (4, 0.04, 0.09, 8)):
            for k in range(count):
                a = math.tau * (k + luck.uniform(-0.2, 0.2)) / count
                with m.at(r * math.cos(a), r * 0.96 * math.sin(a), z, turn=math.degrees(a) + 90 + luck.uniform(-25, 25), tilt=tilt):
                    long = luck.uniform(0.06, 0.085)
                    m.lathe([(0.027, 0), (0.021, long * 0.45), (0, long)], mixed(dark, color, luck.uniform(0.2, 0.75)), sides=5)
    m.loft(
        [
            [(r * math.cos(a), r * 0.96 * math.sin(a), z) for a in (math.tau * k / 28 for k in range(28))]
            for r, z in ((0.152, 0.03), (0.17, 0.036), (0.17, 0.078), (0.15, 0.084))
        ],
        light,
        open_ends=(True, True),
    )
    side = -1 if seed % 2 else 1
    for drop, long in ((0.0, 0.2), (-0.05, 0.16)):
        points = [
            (side * (0.14 + long * t), 0.05 + 0.02 * math.sin(5 * t), 0.055 + drop * t + 0.022 * math.sin(6.5 * t + drop * 30))
            for t in (0, 0.2, 0.4, 0.6, 0.8, 1)
        ]
        rings = [
            [(x, y - 0.006, z - 0.02), (x, y + 0.006, z - 0.02), (x, y + 0.006, z + 0.02), (x, y - 0.006, z + 0.02)] for x, y, z in points
        ]
        m.loft(rings if side > 0 else [ring[::-1] for ring in rings], light)
    for s in (-1, 1):
        with m.at(s * 0.055, -0.139, 0.006, turn=s * 18, lean=s * 14):
            m.ball(0.026, mixed(dark, "#0c0c10", 0.45), scale=(1.05, 0.35, 0.62), sides=12)
            with m.at(0, -0.012, 0.018):
                m.box(0.086, 0.034, 0.024, mixed(color, light, 0.6), bevel=0.006)
    with m.at(0, -0.15, -0.045):
        m.ball(0.078, lambda at: mixed(color, light, 0.45 + 9 * at.z), scale=(1.18, 1.0, 0.42), sides=16, blend=True)
        with m.at(0, 0.012, -0.022):
            m.ball(0.066, mixed(dark, color, 0.45), scale=(1.1, 0.95, 0.42), sides=14)


# --- columns, the gate and what stands on the platform ---


def carp(m):
    """A golden fish that hangs over an edge at the origin, its tail up behind that and its head out toward -Y."""
    line = (
        (0.0, 0.012, 0.024),
        (-0.05, 0.07, 0.036),
        (-0.105, 0.085, 0.052),
        (-0.17, 0.05, 0.058),
        (-0.225, 0.0, 0.05),
        (-0.265, -0.04, 0.034),
        (-0.285, -0.058, 0.014),
    )
    rings = []
    for k, (y, z, r) in enumerate(line):
        (ay, az, _), (by, bz, _) = line[max(k - 1, 0)], line[min(k + 1, len(line) - 1)]
        way = Vector((0, by - ay, bz - az)).normalized()
        up = Vector((0, -way.z, way.y)) * (-1 if way.y < 0 else 1)
        ring = [
            Vector((0, y, z)) + Vector((0.72 * r * math.cos(a), 0, 0)) + up * r * math.sin(a)
            for a in (math.tau * i / 10 for i in range(10))
        ]
        rings.append(ring)
    m.loft(
        rings,
        lambda at: mixed(GOLD_DARK, GOLD_LIGHT, 0.35 + 4.2 * (at.z - 0.03) + 0.5 * (patchy(at.x, at.y, 0.03) - 0.5)),
        smooth=True,
        blend=True,
    )
    for s in (-1, 1):
        with m.at(s * 0.03, -0.215, 0.018, turn=s * 72):
            m.ball(0.017, GOLD_LIGHT, scale=(1, 0.6, 1), sides=10)
            with m.at(0, -0.008):
                m.ball(0.009, "#241c08", scale=(1, 0.6, 1), sides=8)
        m.tube([(s * 0.012, -0.287, -0.052), (s * 0.026, -0.262, -0.052), (s * 0.034, -0.235, -0.042)], 0.004, "#3a2e10", sides=4)
        fin = [(s * 0.035, -0.15, 0.03), (s * 0.085, -0.1, 0.005), (s * 0.07, -0.075, 0.035), (s * 0.032, -0.1, 0.06)]
        m.loft([[(x, y, z + up) for x, y, z in fin[::s]] for up in (0, 0.007)], GOLD)
    with m.at(0, 0, 0):
        back = [(-0.2, 0.09), (-0.15, 0.145), (-0.1, 0.15), (-0.06, 0.115), (-0.1, 0.12), (-0.17, 0.095)]
        m.loft([[(x, y, z) for y, z in back] for x in (0.005, -0.005)], GOLD_DARK)
        for s in (-1, 1):  # its tail
            tail = [(0, 0.0), (s * 0.055, 0.085), (s * 0.02, 0.07), (0, 0.04)][::s]
            with m.at(0, 0.0, 0.02):
                m.slab(tail, 0.01, GOLD, back_face=True)


def red_column(m, fish, seed=0):
    """On a golden foot, with carp around its top, each turned so far."""
    m.lathe(
        [(0.15, 0), (0.158, 0.012), (0.15, 0.03), (0.146, 0.13), (0.156, 0.15), (0.156, 0.17), (0.1, 0.18)],
        lambda at: mixed(GOLD_DARK, GOLD_LIGHT, 0.35 + 0.35 * math.sin(4 * math.atan2(at.y, at.x) + 1)),
        sides=24,
        blend=True,
    )
    with m.at(z=0.17):
        trunk(m, 1.17, 0.098, "#a04a3a", seed=seed, knots=0, lines=7)
    with m.at(z=1.32):
        m.lathe(
            [(0.1, 0), (0.118, 0.012), (0.118, 0.03), (0.105, 0.04), (0.108, 0.1), (0.13, 0.12), (0.13, 0.15), (0.0, 0.155)],
            lambda face: "#4d6a5c" if 0.04 < face.calc_center_median().z < 0.1 else GOLD,
            sides=20,
        )
        for turn in fish:
            with m.at(z=0.1, turn=turn), m.at(0, -0.07):
                carp(m)


def notice(m, draw):
    """A sheet of paper that hangs on a column by a cord, facing -Y."""
    m.tube([(-0.07, -0.106, 0.33), (0, -0.11, 0.38), (0.07, -0.106, 0.33)], 0.005, "#4a3a22", sides=4)
    rows = [
        [
            (x * 0.13, -0.112 - 0.012 * (1 - x * x) - 0.012 * (z < -0.28) - 0.02 * max(0, -z - 0.3), z + 0.012 * x)
            for x in (-1, -0.5, 0, 0.5, 1)
        ]
        for z in (-0.33, -0.3, -0.275, 0, 0.34)
    ]
    m.sheet(rows, lambda at: mixed("#d8c88e", "#efe4b8", 0.6 + at.z), blend=True)
    with m.at(0, -0.1255):
        for s in (-1, 1):
            m.sheet([[(s * 0.115 - 0.002, 0.004, z), (s * 0.115 + 0.002, 0.004, z)] for z in (-0.28, 0.31)], "#8a7440")
        draw(m)


def line(m, x1, x2, z, color, thick=0.006, seed=0):
    """Something written, a little wavy."""
    xs = [x1 + (x2 - x1) * k / 6 for k in range(7)]
    m.sheet([[(x, 0, z + s * thick / 2 + 0.003 * math.sin(k * 1.7 + seed)) for k, x in enumerate(xs)] for s in (-1, 1)], color)


def which_wins(m):
    """What beats what, as in the duels: fire, snow and water, each with an arrow to the next."""
    line(m, -0.06, 0.06, 0.28, "#4a3a22", 0.012)
    for k, (small, color) in enumerate(
        ((small_flame, "#c2402a"), (small_flake, "#7fa8c8"), (small_wave, "#2f7fb0"), (small_flame, "#c2402a"))
    ):
        z = 0.2 - 0.145 * k
        with m.at(-0.055, 0, z):
            small(m, 0.034, color)
        for n in range(3):
            line(m, 0.0, 0.085 - 0.02 * n, z + 0.022 - 0.022 * n, "#6a5530", seed=k + n)
        if k < 3:
            patch(m, [(-0.055, z - 0.1), (-0.035, z - 0.075), (-0.075, z - 0.075)], "#4a3a22", thick=0.002)


def rules(m):
    """Two paragraphs and a red seal."""
    line(m, -0.06, 0.06, 0.28, "#4a3a22", 0.012)
    for k in range(9):
        z = 0.22 - 0.045 * k - 0.03 * (k > 3)
        line(m, -0.09 + 0.05 * (k in (0, 4)), 0.09 - 0.03 * (k % 3), z, "#6a5530", seed=k)
    patch(m, [(0.03, -0.26), (0.085, -0.26), (0.085, -0.205), (0.03, -0.205)], "#b23a2c", thick=0.002)


PLATFORM = {"y": 0.74, "d": 0.72, "h": 0.085}


def platform(m):
    """Low and wooden, in three parts: incense on the left, the master under the gate, and an old pine on the right."""
    d, h = PLATFORM["d"], PLATFORM["h"]
    for x, wide, color, seed in ((-0.69, 0.68, "#d0a072", 1), (0, 0.68, "#bdba8c", 2), (0.69, 0.68, "#c4946a", 3)):
        with m.at(x):
            m.box(wide, d, h, color, bevel=0.01)
            luck = Random(seed)
            for _ in range(7):
                y, x1, long = luck.uniform(-0.32, 0.32), luck.uniform(-0.3, 0), luck.uniform(0.12, 0.3)
                points = [(x1 + long * k / 7, y + 0.012 * math.sin(k * 0.7 + y * 20)) for k in range(8)]
                m.sheet([[(px, py + s * 0.0022, h + 0.001) for px, py in points] for s in (-1, 1)], mixed(color, WOOD_DARK, 0.28))
    with m.at(0, 0.02, h):
        gate(m)
        with m.at(0, -0.05):
            padded(m, 0.56, 0.48, 0.12, "#6fb490", seed=2, piping="#a9d8b8", soft=0.45, coarse=1.5)
        m.spot("master", 0, -0.05, 0.1)
    with m.at(-0.74, 0.0, h):
        incense_bowl(m)
    with m.at(0.74, 0.0, h, scale=1.25):
        plants.old_pine(m, seed=2)


def gate(m):
    """Red, on golden feet, with a sign."""
    grained = lambda at: mixed(RED_DARK, "#cf4a34", 0.35 + 0.35 * at.z + 0.7 * (patchy(at.x * 6, at.z, 0.2, 2) - 0.35))  # noqa: E731
    for s in (-1, 1):
        with m.at(s * 0.44):
            m.lathe(
                [(0.082, 0), (0.088, 0.01), (0.08, 0.025), (0.078, 0.08), (0.088, 0.1), (0.08, 0.112), (0.055, 0.115)],
                lambda at: mixed(GOLD_DARK, GOLD_LIGHT, 0.4 + 0.35 * math.sin(3 * math.atan2(at.y, at.x))),
                sides=18,
                blend=True,
            )
            m.lathe([(0.056, 0.1), (0.052, 0.4), (0.05, 0.9)], grained, sides=16, blend=True)
    with m.at(z=0.7):
        m.box(1.1, 0.055, 0.055, RED, bevel=0.01)
        for s in (-1, 1):
            with m.at(s * 0.565, 0, 0.0275, lean=90), m.at(z=-0.025):
                m.cyl(0.042, 0.05, RED_DARK, sides=12)
    # Its roof, higher at the ends.
    rows = []
    for k in range(13):
        x = 0.64 * (k / 6 - 1)
        lift = 0.055 * abs(x / 0.64) ** 2.5
        rows.append(
            [
                (x * (1.02 if z > 0.93 else 0.97), y, z + lift)
                for y, z in ((-0.07, 0.885), (0.07, 0.885), (0.1, 0.96), (0.1, 0.99), (-0.1, 0.99), (-0.1, 0.96))
            ]
        )

    def painted(at):
        up = at.z - 0.055 * abs(at.x / 0.64) ** 2.5
        if up < 0.94:
            return RED_DARK
        return mixed("#c94531", "#e2603f", 1.6 * patchy(at.x, at.y, 0.17, 3) - 0.3) if up > 0.98 else RED

    m.loft(rows, painted, blend=True)
    for y, x1, long in ((-0.06, -0.5, 0.42), (0.02, -0.2, 0.55), (-0.03, 0.16, 0.36), (0.06, 0.3, 0.24), (0.055, -0.56, 0.3)):  # its grain
        xs = [x1 + long * k / 8 for k in range(9)]
        line = [(x, y + 0.006 * math.sin(x * 14), 0.9915 + 0.055 * abs(x / 0.6528) ** 2.5) for x in xs]
        m.sheet([[(px, py + side * 0.0022, pz + 0.002) for px, py, pz in line] for side in (-1, 1)], "#a8382a")
    with m.at(0, 0.0, 0.755):
        m.box(0.8, 0.03, 0.13, "#3f3a38", bevel=0.004)
    with m.at(0, -0.035, 0.825):
        board = [
            (-0.3, -0.07),
            (-0.15, -0.085),
            (0.0, -0.075),
            (0.17, -0.088),
            (0.31, -0.066),
            (0.325, 0.03),
            (0.27, 0.085),
            (0.1, 0.092),
            (-0.08, 0.082),
            (-0.25, 0.09),
            (-0.32, 0.03),
        ]
        patch(m, board, "#1c1614", y=0.02, thick=0.03)
        with m.at(0, -0.011):
            m.text("DOJO", 0.105, "#f2b63a", depth=0.014, bold=0.03)


def incense_bowl(m):
    """Of brass, on three feet, with two handles and glowing incense."""
    for a in (90, 210, 330):
        with m.at(0.075 * math.cos(math.radians(a)), 0.075 * math.sin(math.radians(a))):
            m.lathe([(0.02, 0), (0.024, 0.02), (0.03, 0.045)], "#6d5a3c", sides=10)
    turned = [
        (0.05, 0.025),
        (0.11, 0.045),
        (0.148, 0.09),
        (0.15, 0.125),
        (0.132, 0.158),
        (0.135, 0.168),
        (0.158, 0.176),
        (0.158, 0.192),
        (0.132, 0.194),
        (0.12, 0.165),
        (0, 0.158),
    ]
    m.lathe(
        turned,
        lambda at: (
            mixed("#6b5738", "#cbb07a", 0.25 + 3.2 * at.z + 0.25 * math.sin(3 * math.atan2(at.y, at.x) + 2))
            if math.hypot(at.x, at.y) > 0.125
            else "#54483c"
        ),
        sides=26,
        blend=True,
    )
    for s in (-1, 1):
        m.tube(
            [(s * 0.14, 0, 0.165), (s * 0.185, 0, 0.17), (s * 0.198, 0, 0.13), (s * 0.18, 0, 0.1), (s * 0.145, 0, 0.1)],
            0.013,
            "#9a8354",
            sides=8,
        )
    for x, y, lean in ((-0.035, 0.01, -9), (0.0, -0.02, 3), (0.04, 0.02, 11)):
        with m.at(x, y, 0.155, lean=lean):
            m.cyl(0.0045, 0.13, "#7a3a2a", sides=5)
            with m.at(z=0.13):
                m.ball(0.009, "#ffb060", sides=6, material="glow")
    with m.at(z=0.17):
        m.moving("incense")


# --- the badge and the blue mats ---


def badge(m):
    """Fire, water and snow as three drops that flow around each other, in one ring of bricks and small stones."""

    def outline(out, count=96):
        around = [math.tau * k / count for k in range(count)]
        points = [
            ((0.515 + 0.1 * math.cos(3 * (a - math.pi / 2))) * math.cos(a), (0.515 + 0.1 * math.cos(3 * (a - math.pi / 2))) * math.sin(a))
            for a in around
        ]
        return inset(points, -out)

    def lie(points, low, high, color, soft=0.004):
        m.loft(
            [[(x, y, z) for x, y in ring] for ring, z in ((points, low), (points, high - soft / 2), (inset(points, soft), high))],
            color,
            open_ends=(True, False),
        )

    lie(outline(0.128), 0, 0.012, "#4c4a48")
    lie(outline(0.0), 0, 0.02, "#76736e")
    # The ring: bricks inside, and outside small stones of all shapes.
    luck = Random(8)
    for (near, far), count, z, colors in (
        ((0.004, 0.056), 58, 0.024, ("#b0705c", "#a0604e", "#bd7f68")),
        ((0.064, 0.122), 74, 0.021, ("#a9a69f", "#8f8c86", "#bcb8ae", "#9a9790")),
    ):
        inner, outer = outline(near, count * 4), outline(far, count * 4)
        for k in range(count):
            a, b = 4 * k, 4 * k + 3
            shape = [outer[a], outer[(a + b) // 2], outer[b], inner[b], inner[a]]
            lie(shape, 0.004, z * luck.uniform(0.92, 1.08), luck.choice(colors), 0.006)
            if count > 60:  # a line cut into it
                (x1, y1), (x2, y2) = [tuple(p + (q - p) * t for p, q in zip(inner[a + 1], outer[a + 2])) for t in (0.25, 0.75)]
                nx, ny = (0.004, 0) if k % 2 else (0, 0.004)
                quad = [(x1 - nx, y1 - ny), (x2 - nx, y2 - ny), (x2 + nx, y2 + ny), (x1 + nx, y1 + ny)]
                turn = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(quad, [*quad[1:], quad[0]]))
                m.flakes([([(x, y, z * 1.08 + 0.001) for x, y in quad][:: 1 if turn > 0 else -1], "#55524e")])
    drop = loop(
        (
            (0.02, 0.6),
            (-0.17, 0.55),
            (-0.262, 0.39),
            (-0.24, 0.23),
            (-0.12, 0.135),
            (0.02, 0.115),
            (0.15, 0.1),
            (0.27, 0.085),
            (0.375, 0.08),
            (0.325, 0.16),
            (0.28, 0.27),
            (0.262, 0.4),
            (0.19, 0.55),
        ),
        60,
    )
    for turn, color, edge in ((0, "#7a9cc6", "#a9c6e6"), (120, "#a4605c", "#c98a80"), (-120, "#dfe8ea", "#ffffff")):
        with m.at(turn=turn):
            lie(drop, 0.01, 0.027, edge)
            lie(inset(drop, 0.012), 0.02, 0.03, color)
        with m.at(turn=turn), m.at(0, 0.36, 0.031, turn=-turn), m.at(tilt=-90):
            if turn == 0:
                for k, z in enumerate((0.045, -0.005, -0.055)):
                    half = (0.15, 0.13, 0.08)[k]
                    m.tube(
                        [(half * (i / 8 - 1), 0, z + 0.02 * abs(math.sin(i * math.pi / 4))) for i in range(17)], 0.009, "#4f74a4", sides=5
                    )
            elif turn > 0:
                for share, color in ((1.0, "#7a3438"), (0.5, "#a4605c")):
                    shape = (
                        (0, -0.13),
                        (0.09, -0.11),
                        (0.13, -0.02),
                        (0.1, 0.09),
                        (0.075, 0.02),
                        (0.035, 0.05),
                        (0.02, 0.15),
                        (-0.03, 0.05),
                        (-0.07, 0.03),
                        (-0.1, 0.1),
                        (-0.13, -0.02),
                        (-0.09, -0.11),
                    )
                    patch(m, [(x * share, z * share - 0.045 * (1 - share)) for x, z in shape], color, thick=0.004 / share)
            else:
                for a in range(0, 360, 60):
                    with m.at(0, -0.004, 0, lean=a):
                        for z1, long, lean in ((0, 0.15, 0), (0.075, 0.055, 50), (0.075, 0.055, -50)):
                            with m.at(0, 0, z1, lean=lean):
                                m.box(0.017, 0.006, long, "#8fa6bc")


def blue_mat(m):
    """Thick, with a paler border, seams along its edges and a white line down the middle, for two who duel."""
    m.box(0.92, 0.5, 0.055, "#1f4c80", bevel=0.014)
    with m.at(z=0.05):
        m.box(0.9, 0.48, 0.012, "#3d78b4", bevel=0.005)
        with m.at(z=0.008):
            m.box(0.8, 0.385, 0.008, "#2b619c", bevel=0.003)
    for k in range(7):
        with m.at(0, -0.18 + 0.06 * k, 0.067):
            f.flat(m, 0.014, 0.036, "#dfeaf6")
    for s in (-1, 1):
        for k in range(18):
            with m.at(-0.41 + 0.0482 * k, s * 0.212, 0.0632):
                f.flat(m, 0.024, 0.005, "#8fb6dc")
        m.spot("duel", s * 0.28, 0, 0.064, turn=-s * 90)


BLUE_MATS = [(s * x, y) for s in (-1, 1) for x, y in ((1.46, -0.27), (1.6, -0.93))]


# --- all together ---


def light_shafts(m):
    """Daylight that falls in from the windows at the upper left."""
    for x, wide, much in ((-2.0, 0.26, 0.14), (-1.62, 0.13, 0.1), (-1.3, 0.34, 0.125)):
        top, foot = Vector((x, 1.95, 2.05)), Vector((x + 1.35, 0.1, 0.03))
        rows = []
        for t in (1, 0.75, 0.5, 0.25, 0):
            p, w = top.lerp(foot, t), wide * (1 + 0.7 * t)
            rows.append([(p.x + w * u, p.y, p.z) for u in (0, 0.25, 0.75, 1)])
        far = foot.z - top.z

        def shine(at, much=much, far=far, x=x, wide=wide):
            t = (at.z - 2.05) / far
            u = (at.x - x - 1.35 * t) / (wide * (1 + 0.7 * t))
            soft = 1 if 0.1 < u < 0.9 else 0
            return mixed("#000000", "#ffe6a8", much * soft * max(0, 1 - t) ** 0.7 * min(1, t * 8 + 0.3) * 2)

        m.sheet(rows, shine, blend=True, material="lampshine")


def ways(m):
    """Up the stair, and around the badge. From there others lead to the mats, to the doors, and to the corners in front."""
    low, ring = 0.0, 0.83
    m.aisle((0, -2.3, FRAME - DEEP + 0.04), (0, -2.0, -0.25), (0, -1.68, FRAME), (0, -1.5, FRAME), (0, -1.38, low))
    m.aisle((ring, -1.22, low), (ring, -0.4, low), (-ring, -0.4, low), (-ring, -1.22, low), (0, -1.38, low))
    for s, side in ((-1, "Left"), (1, "Right")):
        m.side_way(f"near{side}", (s * 0.9, -1.33, low), (s * 1.85, -1.33, low))
        edge = pit_at(0.3)
        m.side_way(
            f"door{side}",
            (s * ring, 0.13, low),
            (s * 1.3, 0.2, low),
            (s * 1.72, 0.2, low),
            (s * (edge - 0.08), 0.3, low),
            (s * (edge + 0.04), 0.3, FRAME),
        )
        m.side_way(f"corner{side}", (s * 0.5, -1.53, FRAME), (s * 1.32, -1.53, FRAME), (s * 1.55, -1.88, FRAME), (s * 1.95, -2.15, FRAME))
    m.side_way(
        "doorBack", (ring, 0.13, low), (1.3, 0.2, low), (1.24, PIT_BACK - 0.1, low), (1.2, PIT_BACK + 0.06, FRAME), (0.6, 1.48, FRAME)
    )
    m.spot("honor", 0.0, 1.47, FRAME, turn=180)
    for s in (-1, 1):
        with on_side(m, s), m.at(-s * SIDE_DOOR, -0.76):
            m.spot("honor", 0, 0, FRAME, turn=180)
        for a, b, turn in ((1.98, -1.72, 58), (2.42, -2.0, -122)):
            m.spot("chat", s * a, b, FRAME, turn=s * turn)
        m.spot("sit", s * 0.42, 0.11, low, turn=180)


def build(m):
    x, y, _ = m.here()
    m.inside = (x + side_at(BACK) * 1.55, y + BACK * 1.55)
    foundation(m)
    mats(m)
    frame(m)
    stair(m)
    walls(m)
    with m.at(0, BACK):
        great_door(m, WATER)
        for s, pose in ((-1, "halt"), (1, "jug")):
            with m.at(s * 1.12, -0.29, FRAME, turn=-s * 12):
                statue(m, WATER, pose, seed=2 + s)
    for s, element, poses in ((-1, FIRE, ("calm", "halt")), (1, SNOW, ("push", "calm"))):
        with on_side(m, s):
            with m.at(-s * SIDE_DOOR):
                great_door(m, element)
            for far, pose, turn in ((-s * (SIDE_DOOR + 1.1), poses[0], 28), (-s * (SIDE_DOOR - 1.12), poses[1], 45)):
                with m.at(far, -0.31, FRAME, turn=s * turn):
                    statue(m, element, pose, seed=4 + 3 * s + (far > 0))
        with m.at(s * 1.84, 1.78, FRAME):
            red_column(m, (-80, 0, 80), seed=s + 2)
            with m.at(z=0.92, turn=s * 6):
                notice(m, which_wins if s < 0 else rules)
        with m.at(s * (side_at(WALL_END) - 0.2), WALL_END - 0.02, FRAME):
            red_column(m, (-s * 100, -s * 45, s * 10), seed=s + 5)
    with m.at(0, PLATFORM["y"]):
        platform(m)
    with m.at(0, -0.62):
        badge(m)
    for x, y in BLUE_MATS:
        with m.at(x, y):
            blue_mat(m)
    with m.piece("shafts"):
        light_shafts(m)
    ways(m)
