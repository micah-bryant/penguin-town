"""Hidden behind the phones: a table for briefings on a raised deck before a great screen, wall screens with their desks on the left, a
lift among waterfalls on the right, and in front, below those, a cell with its guard and a laboratory."""

import itertools
import math
from random import Random

import decor as d
import furniture as f
import gear as g
import plants
import rough as r
import study
from furniture import D, W
from goods import hoop
from lib import inset
from mathutils import Vector
from rooms.phoneOffice import pad
from rough import masonry, mixed
from shapes import bent, ellipse, hazard, lying, swept

LIP, LIP_LIGHT, METAL, METAL_DARK = "#a4bfca", "#cfe6ec", "#5f8a94", "#35565f"
TEAL_WALL, TEAL_DARK = "#2f7f7c", "#215e60"
FRAME, FRAME_DARK = "#8296a2", "#3a4852"
FLOOR, FLOOR_LIGHT = "#94b0c3", "#a3c3d6"
DECK_FLOOR, DECK_BLUE, HIGH_FLOOR, HIGH_LINE = "#7ea3b9", "#2b83b8", "#55827d", "#8cbcb0"
CELL_FLOOR, CELL_LINE, INSIDE, INSIDE_LINE = "#4597ac", "#2d7288", "#24465f", "#3a7a9a"
LAB_FLOOR, LAB_LINE = "#5d8782", "#3f6263"
ICE, BLUE, BLUE_DARK, BAR = "#8ff0ff", "#48cdf6", "#1a78a8", "#62e4f6"
YELLOW = "#ffe21c"
TEAL, INK = "#46d8cc", "#1f4448"
GREEN, GREEN_DARK = "#3fe08a", "#1c8a50"
LEATHER, LEATHER_SHADE, LEATHER_DARK = "#d7a070", "#c1844c", "#767a55"
WATER, WATER_LIGHT = "#48bfe0", "#a8ecfa"
GOLD, GOLD_DARK = "#cbb57c", "#7d6a3a"
RED = "#ff2a22"
CABLE, CABLE_RED = "#33524f", "#b8484a"

PLATE, DECK, HIGH, LIFT = 0.06, 0.24, 0.42, 0.44
"""How high up the floors before the cell and in the laboratory are, the deck with the table, those at both sides behind it, and the
floor of the lift."""
LIFT_AT = (2.46, 1.5)
"""Its middle, as in src/render/commandRoom.ts, which draws its door and the disc that carries penguins up and down in it."""
STAIR = (1.8, 0.725, 58.4)
"""The middle of the edge that the steps at each side lead up to, and how far they are turned toward the middle of the room."""
CELL = ((-3.2, -0.55), (-2.5, -0.08), (-1.62, -0.5))
"""Where its bars stand."""
POOL = 0.365
"""How high the water is."""
SPRING = 1.1
"""How high up the middle of the plate is over which a fish spouts."""
DUG_UP = ((1.99, -2.17), (2.3, -2.17), (3.16, -1.43), (3.16, -1.4), (2.8, -1.4))
"""The pit with what has been dug up, whose floor is one step lower than the laboratory's."""
BANK = ((2.98, 0.72), (2.8, 0.86), (1.88, 0.92), (1.7, 1.06))
"""Where the floor before the lift ends at the water, from the right."""


# --- small parts of everything here ---


def shape(m, points, color, y=0.0, **kw):
    """A flat piece facing -Y, given by the points (x, z) around it, counterclockwise from the front."""
    m.flakes([([(x, y, z) for x, z in points], color)], **{"material": "glow", **kw})


def block(m, x, z, w, h, color, y=0.0, **kw):
    """The same, square, by its middle."""
    shape(m, [(x - w / 2, z - h / 2), (x + w / 2, z - h / 2), (x + w / 2, z + h / 2), (x - w / 2, z + h / 2)], color, y, **kw)


def sides_of(points, w):
    """The two edges of a line so wide through some points, its corners mitred: the one on its right first."""
    rows = ([], [])
    for i, (x, y) in enumerate(points):
        ways = []
        for (ax, ay), (bx, by) in itertools.pairwise(points[max(0, i - 1) : i + 2]):
            long = math.hypot(bx - ax, by - ay)
            ways.append(((bx - ax) / long, (by - ay) / long))
        nx, ny = sum(way[1] for way in ways) / len(ways), -sum(way[0] for way in ways) / len(ways)
        k = w / 2 / max(0.3, nx * nx + ny * ny)
        rows[0].append((x + nx * k, y + ny * k))
        rows[1].append((x - nx * k, y - ny * k))
    return rows


def stroke(m, points, w, color, y=0.0, **kw):
    """A line on something that faces -Y, through points (x, z)."""
    m.sheet([[(x, y, z) for x, z in row] for row in sides_of(points, w)], color, **{"material": "glow", **kw})


def scribble(m, x, z, w, color, y=0.0, seed=0, high=0.012):
    """Something written that is too small to read, from `x` on."""
    luck, at = Random(seed), x
    while at < x + w - 0.03:
        long = min(luck.uniform(0.05, 0.12), x + w - at)
        count = max(3, round(long / 0.012))
        stroke(m, [(at + long * k / count, z + high * (0.5 if k % 2 else -0.5)) for k in range(count + 1)], high * 0.5, color, y)
        at += long + 0.018


def prism(m, w, profile, color, **kw):
    """The same outline (y, z) all along X, centered on the origin."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(profile, [*profile[1:], profile[0]]))
    f.strip(m, w, profile if area > 0 else profile[::-1], color, **kw)


def lip(m, line, z, light=LIP, wide=0.05, thick=0.05):
    """The thick bevelled edge of a deck, which lies to the left of the line."""
    profile = [(-wide, z), (-wide, z + 0.014), (0.012, z + 0.014), (0.026, z), (0.026, z - thick), (0, z - thick - 0.012)]
    swept(m, line, profile, lambda face: LIP_LIGHT if face.normal.z > 0.5 else light if face.normal.z > -0.2 else METAL_DARK)


def tag(m, w=0.17):
    """A yellow light in a wall that faces -Y, under a small hood."""
    m.box(w + 0.03, 0.016, 0.045, METAL_DARK)
    with m.at(0, -0.009, 0.008):
        m.box(w, 0.012, 0.027, YELLOW, material="glow", top=(0.86, 1))
    with m.at(0, -0.012, 0.042):
        m.box(w + 0.04, 0.034, 0.01, LIP)


def along(a, b, t=0.5):
    """A point between two on the floor, and the turn of what faces to the right of the way from one to the other."""
    return (*(p + (q - p) * t for p, q in zip(a, b)), 0), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def facade(m, a, b, z1, z2, color, dark, tags=()):
    """The front of a deck between two points: plates with cut corners, and lights so far along."""
    (x, y, _), turn = along(a, b)
    long = math.dist(a, b)
    with m.at(x, y, z1, turn=turn):
        m.sheet([[(s * long / 2, 0, z) for s in (-1, 1)] for z in (0, z2 - z1)], dark)
        count = max(1, round(long / 0.45))
        high = z2 - z1 - 0.07
        for k in range(count):
            w = long / count - 0.02
            with m.at((k + 0.5 - count / 2) * long / count, -0.012, 0.008):
                cut = min(0.05, high * 0.3)
                h = high - 0.008
                outline = [(-w / 2, 0), (w / 2, 0), (w / 2, h - cut), (w / 2 - cut, h), (-w / 2 + cut, h), (-w / 2, h - cut)]
                m.slab(outline, 0.012, color)
        for t in tags:
            with m.at((t - 0.5) * long, -0.018, (z2 - z1) * 0.42):
                tag(m)


def snowflake(m, size, color, y=0.0):
    """Our sign: six arms with branches."""
    for k in range(6):
        with m.at(0, y, 0, lean=60 * k):
            stroke(m, [(0, 0), (0, size)], size * 0.13, color)
            for up in (0.42, 0.72):
                far = size * (0.3 if up < 0.6 else 0.2)
                stroke(m, [(-far, size * up + far * 0.75), (0, size * up), (far, size * up + far * 0.75)], size * 0.1, color, -0.001)


def badge(m, size, color, back, y=0.0):
    """The snowflake in a ring with six corners."""
    for k, shade in ((1, color), (0.86, back)):
        shape(
            m, [(size * k * math.sin(a), -size * k * math.cos(a)) for a in (math.tau * i / 6 for i in range(6))], shade, y - (1 - k) * 0.02
        )
    snowflake(m, size * 0.66, color, y - 0.005)


def display(m, w, h, back, frame=FRAME, dark=FRAME_DARK, border=0.035, deep=0.07):
    """A screen facing -Y with its middle on the origin, in a bevelled frame that stands out before it. What is on it goes at y 0."""
    ring = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    outer = [(x + math.copysign(border, x), z + math.copysign(border, z)) for x, z in ring]
    middle = [(x + math.copysign(border * 0.35, x), z + math.copysign(border * 0.35, z)) for x, z in ring]
    rings = ((outer, deep), (outer, -0.012), (middle, -0.026), (ring, -0.018), (ring, 0.002))

    def shade(face):
        return mixed(frame, "#ffffff", 0.35) if face.normal.z > 0.4 else frame if face.normal.y < -0.5 else dark

    m.loft([[(x, y, z) for x, z in points] for points, y in rings], shade, open_ends=(False, True))
    block(m, 0, 0, w, h, back, 0.001)


def keys(m, w, deep, across, rows, color):
    """Keys on a slanted board that the origin is in the middle of."""
    for i, j in itertools.product(range(across), range(rows)):
        with m.at((i + 0.5 - across / 2) * w / across, (j + 0.5 - rows / 2) * deep / rows):
            m.box(w / across * 0.84, deep / rows * 0.82, 0.014, mixed(color, "#ffffff", 0.2 * ((i * 7 + j * 3) % 3 == 0)), top=(0.8, 0.76))


# --- the room itself ---


def shell(m):
    f.floor(m, (FLOOR, FLOOR), tile=3.2)
    f.walls(m, "#6fcf9f", METAL_DARK, side=TEAL_WALL)
    f.edging(m, METAL, METAL_DARK, LIP)
    # The wall behind the screens glows, as if there were more halls behind it.
    with m.at(0, D / 2 - 0.004):
        m.sheet(
            [[(x, 0, z) for x in (-3.2 + 0.4 * i for i in range(13))] for z in (0.4 + 0.25 * k for k in range(7))],
            lambda at: mixed("#4fb98d", "#a6f5c8", (at.z - 0.6) / 1.2),
            blend=True,
        )
        for low, high, color in ((0.95, 1.02, "#5fc79a"), (1.32, 1.36, "#c2fbdc"), (1.6, 1.63, "#6fd3a6")):
            m.sheet([[(x, -0.003, z) for x in (-3.2, 1.6)] for z in (low, high)], color)
    # Something like halls and pipes far behind it.
    with m.at(0, D / 2 - 0.009):
        for x, w, h in ((-1.42, 0.2, 1.5), (-1.12, 0.12, 1.72), (1.2, 0.14, 1.66), (1.48, 0.18, 1.42)):
            block(m, x, h / 2, w, h, "#5cc698")
            block(m, x, h - 0.02, w + 0.06, 0.04, "#4fb98d", -0.001)
    side_wall(m, -1)
    side_wall(m, 1)


def side_wall(m, s):
    """Plates with cut corners between ribs, and pipes along the top. On the left wall hangs a map of the island in lines of light, on
    the right one there are dials."""
    with m.at(s * W / 2, 0, turn=s * -90):
        for x, w, low, high in ((s * 1.78, 0.36, 0.16, 1.3), (s * 0.7, 0.62, 0.16, 1.3)):
            for grow, y, color in ((0.0, -0.012, METAL), (0.025, -0.02, TEAL_DARK), (0.05, -0.024, TEAL_WALL)):
                a, z1, z2, cut = w - grow, low + grow, high - grow, 0.1
                outline = [(x - a, z1 + cut), (x - a + cut, z1), (x + a, z1), (x + a, z2 - cut), (x + a - cut, z2), (x - a, z2)]
                with m.at(0, y):
                    m.slab(outline, 0.014, color)
        for x in (s * 1.78, s * 0.7):
            for k in range(5):
                with m.at(x, -0.026, 0.3 + 0.055 * k):
                    m.box(0.4, 0.014, 0.022, TEAL_DARK, bevel=0.004)
        for z, thick, color in ((1.62, 0.045, "#4d8f92"), (1.5, 0.03, "#c08a52"), (1.42, 0.022, "#4d8f92")):
            m.tube([(s * 2.18, -0.07, z), (-s * 0.75, -0.07, z)], thick, color, sides=12)
            for x in (s * 1.95, s * 1.25, s * 0.2, -s * 0.52):
                with m.at(x, -0.07, z, lean=90):
                    m.lathe(
                        [(thick, -0.03), (thick + 0.013, -0.03), (thick + 0.013, 0.03), (thick, 0.03)],
                        LIP,
                        sides=12,
                        open_ends=(True, True),
                    )
        if s < 0:
            with m.at(s * 1.02, -0.05, 0.94):
                display(m, 0.86, 0.5, "#164a58", frame="#7fa5a6", dark=METAL_DARK, border=0.03, deep=0.03)
                island_map(m)
        else:
            for k, (x, z, size, turned) in enumerate(((-0.28, 1.0, 0.13, 40), (-0.6, 1.0, 0.13, -60), (1.78, 1.0, 0.16, 10))):
                with m.at(x, -0.03, z):
                    dial(m, size, turned, (GREEN, YELLOW, "#ff7a5a")[k])


def island_map(m):
    """In lines of light, with its paths, and rings around where somebody has been seen."""
    for k in range(1, 8):
        block(m, -0.43 + 0.86 * k / 8, 0, 0.003, 0.5, "#236676", -0.002)
    for k in range(1, 5):
        block(m, 0, -0.25 + 0.1 * k, 0.86, 0.003, "#236676", -0.002)
    coast = [(0.33, 0.02), (0.24, 0.15), (0.06, 0.2), (-0.12, 0.16), (-0.3, 0.13), (-0.36, -0.02), (-0.24, -0.15), (-0.04, -0.13), (0.12, -0.19), (0.28, -0.12), (0.33, 0.02)]  # fmt: skip
    for _ in range(2):
        coast = [tuple(p + (q - p) * t for p, q in zip(a, b)) for a, b in itertools.pairwise(coast) for t in (0.25, 0.75)]
        coast.append(coast[0])
    shape(m, coast[:-1], "#1f6f7c", -0.003)
    stroke(m, coast, 0.008, "#6ff0e6", -0.004)
    for line in ([(-0.27, 0.02), (-0.1, 0.04), (0.05, -0.02), (0.22, 0.02)], [(-0.1, 0.04), (-0.02, 0.14)], [(0.05, -0.02), (0.1, -0.13)]):
        stroke(m, line, 0.007, "#46b8bc", -0.004)
    for x, z, color in ((-0.2, 0.05, YELLOW), (0.16, 0.06, "#ff7a5a"), (0.09, -0.09, GREEN)):
        stroke(m, ellipse(0.03, 0.03, 13, x, z, 0, 359.9), 0.007, color, -0.005)
        shape(m, ellipse(0.009, 0.009, 8, x, z), color, -0.005)


def dial(m, size, turned, color):
    """A round one that faces -Y, with its needle turned so far to the left."""
    with m.at(tilt=90):
        m.lathe([(size, -0.02), (size + 0.02, -0.02), (size + 0.02, 0.03), (size, 0.036), (size - 0.012, 0.018), (0, 0.018)], LIP, sides=26)
    shape(m, ellipse(size - 0.014, size - 0.014, 24), "#eaf4ee", -0.02)
    for k in range(9):
        a = math.radians(210 - 30 * k)
        x, z = math.cos(a), math.sin(a)
        stroke(m, [(x * size * 0.62, z * size * 0.62), (x * size * 0.8, z * size * 0.8)], 0.008, color if k > 5 else INK, -0.022)
    with m.at(0, -0.024, lean=-turned):
        shape(m, [(-0.008, -size * 0.2), (0.008, -size * 0.2), (0.003, size * 0.66), (-0.003, size * 0.66)], "#d8322e")
    with m.at(0, -0.02, tilt=90):
        m.cyl(size * 0.1, 0.01, INK, sides=12)


def plate(m, outline, patches, color, edge):
    """A floor that is one step higher, with a bevelled edge."""
    top = inset(outline, 0.022)
    rings = [[(x, y, z) for x, y in ring] for ring, z in ((outline, 0), (outline, PLATE - 0.016), (top, PLATE))]
    m.loft(rings, lambda face: mixed(edge, "#ffffff", 0.3) if face.normal.z > 0.3 else edge, open_ends=(True, True))
    m.painted(top, patches, color, lambda x, y: (x, y, PLATE), step=0.19)


def floors(m):
    """The lower floor, with the plates before the cell and in the laboratory, and the decks behind."""
    cell = [(-3.2, -2.2), (-1.9, -2.2), (-1.9, -1.98), (-1.32, -1.45), (-1.32, -0.62), (-1.62, -0.42), CELL[1], CELL[0]]
    lab = [(1.18, -2.2), (1.93, -2.2), DUG_UP[-1], (3.2, DUG_UP[-1][1]), (3.2, 0.4), (2.0, 0.4), (2.0, 0.2), (1.62, -0.12), (1.62, -0.5), (0.98, -1.0), (0.98, -2.0)]  # fmt: skip
    inside = [CELL[0], CELL[1], CELL[2], (-1.62, -0.1), (-2.0, 0.22), (-2.0, 0.4), (-3.2, 0.4)]
    patches = [
        (ellipse(1.22, 0.78, 32, 0, -0.62), FLOOR_LIGHT),
        (ellipse(1.04, 0.66, 32, 0, -0.62), "#b4dcf2"),
        (inside, INSIDE_LINE),
        (inset(inside, 0.04), INSIDE),
        (inset(inside, 0.12), INSIDE_LINE),
        (inset(inside, 0.145), INSIDE),
    ]

    def line(points, color, w=0.022):
        right, left = sides_of(points, w)
        return [*right, *left[::-1]], color

    for x in (-0.5, 0.5):  # seams between its plates
        patches.append(line([(x * 0.7, -1.3), (x * 1.5, -2.2)], "#93a7b5", 0.008))
    patches.append(line([(-1.6, -1.72), (-1.32, -1.6), (1.0, -1.6)], "#93a7b5", 0.008))
    outline = [(-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, 0.42), (-W / 2, 0.42)]
    m.painted(outline, patches, FLOOR, lambda x, y: (x, y, 0.003), step=0.19)
    before_cell = [
        line([(-3.1, -1.05), (-2.6, -0.62), (-2.35, -0.62), (-2.28, -0.7), (-1.72, -0.7)], "#6fa9b6"),
        *(line(seam, CELL_LINE, 0.008) for seam in ([(-3.1, -1.6), (-1.45, -0.95)], [(-2.9, -2.1), (-1.5, -1.45)])),
    ]
    plate(m, cell, before_cell, CELL_FLOOR, CELL_LINE)
    in_lab = [
        line([(1.25, -1.0), (1.62, -0.62), (2.05, -0.62), (2.12, -0.52), (2.55, -0.52)], "#86a29f"),
        *(line(seam, LAB_LINE, 0.008) for seam in ([(1.1, -1.3), (2.3, -1.78)], [(1.7, -0.4), (2.8, -1.13)])),
    ]
    plate(m, lab, in_lab, LAB_FLOOR, LAB_LINE)

    middle = [
        (-2.0, 0.4),
        (-2.0, 0.22),
        (-1.4, -0.3),
        (1.4, -0.3),
        (2.0, 0.22),
        (2.0, 0.4),
        (1.6, 1.05),
        (1.6, 2.2),
        (-1.6, 2.2),
        (-1.6, 1.05),
    ]
    ring = [(-1.5, 0.3), (-1.18, -0.02), (1.18, -0.02), (1.5, 0.3), (1.02, 1.9), (-1.02, 1.9)]
    m.painted(
        middle,
        [(ring, DECK_BLUE), (inset(ring, 0.05), "#729cb5"), (inset(ring, 0.24), "#4a92b9"), (inset(ring, 0.27), "#729cb5")],
        DECK_FLOOR,
        lambda x, y: (x, y, DECK),
        step=0.19,
    )
    lip(m, middle[1:5], DECK)
    for (a, b), tags in zip(itertools.pairwise(middle[:6]), ((), (0.5,), (0.07, 0.93), (0.5,), ())):
        facade(m, a, b, 0, DECK, METAL, METAL_DARK, tags)

    left = [(-3.2, 0.4), (-2.0, 0.4), (-1.6, 1.05), (-1.6, 2.2), (-3.2, 2.2)]
    right = [(2.0, 0.4), (3.2, 0.4), (3.2, 0.5), *BANK, (1.6, 1.05)]
    path = [(2.1, 0.5), (2.84, 0.5), (2.72, 0.76), (1.98, 0.86), (1.84, 0.84)]
    warm = [(-3.0, 0.62), (-2.12, 0.62), (-1.78, 1.15), (-1.78, 1.98), (-2.5, 1.98), (-3.0, 1.0)]
    for outline, patches in (
        (left, [(warm, "#c79a86"), (inset(warm, 0.028), "#83736b"), (inset(warm, 0.2), "#8f7566")]),
        (right, [(path, HIGH_LINE), (inset(path, 0.026), HIGH_FLOOR)]),
    ):  # fmt: skip
        m.painted(outline, patches, HIGH_FLOOR, lambda x, y: (x, y, HIGH), step=0.19)
    lip(m, [(-3.2, 0.4), (-2.03, 0.4)], HIGH)
    lip(m, [(2.03, 0.4), (3.2, 0.4)], HIGH)
    lip(m, [(-1.6, 1.09), (-1.6, 2.2)], HIGH)
    lip(m, [(1.6, 2.2), (1.6, 1.09)], HIGH, wide=0.06)
    facade(m, (-3.2, 0.4), (-2.0, 0.4), 0, HIGH, "#1d5a70", "#143f52")
    facade(m, (2.0, 0.4), (3.2, 0.4), 0, HIGH, METAL, METAL_DARK)
    facade(m, (-1.6, 1.05), (-1.6, 2.2), DECK, HIGH, "#2f6f96", "#1f4a68")
    facade(m, (1.6, 2.2), (1.6, 1.05), DECK, HIGH, "#2f6f96", "#1f4a68")


def glass_step(m, points, z, sheen, thick=0.045):
    """A step of blue glass, its outline counterclockwise, with a pale rim and streaks of light in it."""
    m.loft([[(x, y, h) for x, y in points] for h in (z - thick, z)], BLUE_DARK, open_ends=(True, True))
    m.painted(points, [(inset(points, 0.014), "#3fbfee"), *sheen], ICE, lambda x, y: (x, y, z), step=0.3, material="glow")


def front_steps(m):
    """Three round steps up to the deck, between two posts."""
    for k, (rx, ry) in enumerate(((0.86, 0.66), (0.66, 0.45), (0.46, 0.25))):
        z = 0.06 * (k + 1)
        points = ellipse(rx, ry, 25, 0, -0.3, 180, 360)
        sheen = []
        for x, wide, color in ((-0.32, 0.16, BLUE), (-0.08, 0.05, "#7fe6ff"), (0.2, 0.22, BLUE)):
            a, b = rx * x * 1.6, rx * wide * 1.6
            low = [-0.3 - ry * 0.93 * math.sqrt(max(0, 1 - (t / rx) ** 2)) for t in (a, a + b)]
            sheen.append(([(a, low[0]), (a + b, low[1]), (a + b + 0.12, -0.32), (a + 0.12, -0.32)], color))
        with m.at(z=0.001 * k):
            m.loft([[(x * 0.97, -0.3 + (y + 0.3) * 0.96, h) for x, y in points] for h in (0, z - 0.04)], "#17506e", open_ends=(True, True))
            glass_step(m, points, z, sheen)
    for s in (-1, 1):
        with m.at(s * 1.02, -0.36):
            prism(m, 0.34, [(0.06, 0), (-0.1, 0), (-0.1, 0.17), (-0.03, DECK + 0.05), (0.06, DECK + 0.05)], METAL)
            with m.at(0, -0.066, 0.232, tilt=58):
                m.box(0.27, 0.12, 0.012, "#35b6e4", material="glow")
                with m.at(-0.05, 0, 0.0125, turn=-24):
                    f.flat(m, 0.05, 0.1, ICE)
            with m.at(0, -0.102, 0.06):
                tag(m)
            for t in (-1, 1):
                with m.at(t * 0.185, -0.02):
                    prism(m, 0.045, [(0.09, 0), (-0.1, 0), (-0.1, 0.19), (-0.02, DECK + 0.075), (0.09, DECK + 0.075)], LIP)


def side_steps(m):
    """Steps of blue glass from the deck up to those at its sides."""
    x, y, turn = STAIR
    long = math.dist((2.0, 0.4), (1.6, 1.05))
    for s in (-1, 1):
        with m.at(s * x, y, DECK, turn=-s * turn):
            rise = HIGH - DECK
            prism(m, long - 0.06, [(0.02, 0), (-0.2, 0), (0, rise - 0.03), (0.02, rise - 0.03)], METAL_DARK)
            for k in range(3):
                deep, z = -0.24 + 0.08 * k, rise * (k + 1) / 4
                w = long / 2 - 0.05
                points = [(-w, deep - 0.005), (w, deep - 0.005), (w, deep + 0.085), (-w, deep + 0.085)]
                streak = [(-0.12, deep + 0.012), (0.1, deep + 0.012), (0.14, deep + 0.068), (-0.08, deep + 0.068)]
                glass_step(m, points, z, [(streak, "#7fe6ff")], thick=0.03)
                for t in (-1, 1):
                    with m.at(t * (w + 0.004), deep + 0.04, z - 0.03):
                        m.box(0.028, 0.094, 0.036, LIP, bevel=0.005)
            for t in (-1, 1):
                with m.at(t * (long / 2)):
                    prism(m, 0.05, [(0.03, 0), (-0.27, 0), (-0.27, 0.05), (0.0, rise + 0.035), (0.03, rise + 0.035)],
                          lambda face: LIP_LIGHT if face.normal.z > 0.3 else METAL)  # fmt: skip


# --- the middle: the table before the great screen ---


def rounded(w, h, r=0.05, count=4):
    """A rectangle with round corners, counterclockwise."""
    corners = ((1, -1, 270), (1, 1, 0), (-1, 1, 90), (-1, -1, 180))
    return [
        (sx * (w / 2 - r) + r * math.cos(a), sy * (h / 2 - r) + r * math.sin(a))
        for sx, sy, start in corners
        for a in (math.radians(start + 90 * k / count) for k in range(count + 1))
    ]


def table(m):
    """Of pale metal with thick corners, its top a dark screen with a grid."""
    w, long = 0.86, 1.4

    def ring(grow, z, corner=0.07):
        return [(x, y, z) for x, y in rounded(w + grow, long + grow, corner)]

    m.loft([ring(-0.22, 0), ring(-0.22, 0.1), ring(-0.05, 0.14)], "#64747f", open_ends=(True, True))
    m.loft(
        [
            ring(-0.05, 0.13),
            ring(-0.01, 0.145),
            ring(0, 0.2),
            ring(-0.02, 0.246),
            ring(-0.05, 0.256),
            ring(-0.13, 0.256),
            ring(-0.14, 0.24),
        ],
        lambda face: "#eef6f8" if face.normal.z > 0.6 else "#b9c9d1" if face.normal.z > 0.1 else "#8b9ca7",
        open_ends=(True, True),
        smooth=False,
    )
    grid = []
    a, b = (w - 0.15) / 2, (long - 0.15) / 2
    for k in range(1, 7):
        x = -a + 2 * a * k / 7
        grid.append(([(x - 0.0035, -b + 0.05), (x + 0.0035, -b + 0.05), (x + 0.0035, b - 0.05), (x - 0.0035, b - 0.05)], "#4f908c"))
    for k in range(1, 11):
        y = -b + 2 * b * k / 11
        grid.append(([(-a + 0.05, y - 0.0035), (a - 0.05, y - 0.0035), (a - 0.05, y + 0.0035), (-a + 0.05, y + 0.0035)], "#4f908c"))
    corners = rounded(2 * a, 2 * b, 0.05)
    m.painted(corners, [(inset(corners, 0.03), "#5aa39e"), (inset(corners, 0.037), "#24423f"), *grid], "#1b3230", lambda x, y: (x, y, 0.243), step=0.4, material="glow")  # fmt: skip
    # The island on it, in lines of light, with where somebody is.
    coast = [(0.27, 0.0), (0.24, 0.2), (0.1, 0.36), (-0.1, 0.33), (-0.25, 0.22), (-0.22, 0.02), (-0.28, -0.18), (-0.14, -0.36), (0.08, -0.31), (0.2, -0.2), (0.27, 0.0)]  # fmt: skip
    for _ in range(2):  # without its corners
        coast = [tuple(p + (q - p) * t for p, q in zip(a, b)) for a, b in itertools.pairwise(coast) for t in (0.25, 0.75)]
        coast.append(coast[0])
    line = sides_of(coast, 0.012)
    m.sheet([[(x, y, 0.2445) for x, y in row] for row in line], "#66e6d4", material="glow")
    for x, y, color in ((0.08, 0.16, RED), (-0.12, -0.12, YELLOW), (0.1, -0.12, "#ffffff")):
        with m.at(x, y, 0.2445):
            m.cyl(0.018, 0.002, color, sides=12, material="glow")
    for s in (-1, 1):  # corners and the light in its front
        for t in (-1, 1):
            with m.at(s * (w / 2 - 0.07), t * (long / 2 - 0.07), 0.246):
                m.cyl(0.035, 0.014, LIP_LIGHT, sides=14)
        with m.at(s * 0.3, -long / 2 - 0.001, 0.155):
            tag(m, 0.1)
    with m.at(0, -long / 2 - 0.004, 0.17):
        m.box(0.26, 0.012, 0.03, "#6e808c", bevel=0.004)


def chair(m, turned=0.0):
    """Of tan leather on a round foot, its high back folded over at the top. Faces -Y, and is turned a little under whoever sits there."""
    m.spot("study", y=-0.02, z=f.SEAT)
    with m.at(turn=turned):
        m.lathe([(0.115, 0), (0.115, 0.008), (0.1, 0.018), (0.035, 0.026), (0.028, 0.05), (0, 0.05)], "#c9d4da", sides=24)
        m.cyl(0.022, f.SEAT - 0.04, "#7f8d96", sides=10)

        def seat(x, y, high):
            return x, y, high - (0.012 * max(0, 1 - (x / 0.12) ** 2 - (y / 0.12) ** 2) if high > 0.03 else 0)

        with m.at(z=f.SEAT - 0.055):
            pad(m, 0.29, 0.27, 0.05, 0.03, LEATHER_DARK, seat)
        with m.at(z=f.SEAT - 0.03):
            pad(m, 0.285, 0.265, 0.05, 0.034, LEATHER, seat)
        # The shell under the seat goes on up its back.
        shell = [(0.04, -0.056), (0.135, -0.05), (0.172, -0.03), (0.2, 0.02), (0.226, 0.11)]
        inner = [(y - 0.028, z + 0.012) for y, z in shell[1:]]
        prism(m, 0.2, [(y, f.SEAT + z) for y, z in [*shell, *inner[::-1], (0.04, -0.03)]], LEATHER_DARK)
        with m.at(0, 0.15, f.SEAT + 0.005, tilt=-14):

            def back(x, y, high):
                return x, 0.035 - high - 0.035 * (x / 0.14) ** 2, y

            with m.at(0, 0.022, 0.17):
                pad(m, 0.27, 0.35, 0.06, 0.03, LEATHER_DARK, back)
            with m.at(z=0.165):
                pad(m, 0.262, 0.34, 0.06, 0.035, LEATHER_SHADE, back)
            with m.at(0, -0.022, 0.27):
                pad(m, 0.24, 0.12, 0.045, 0.032, LEATHER, back)


def great_screen(m):
    """Dark, with our sign in its middle. The game draws the graphs on it that move."""
    w, h = 1.86, 0.74
    with m.at(0, 0.02, -h / 2 - 0.13):
        prism(m, 2.05, [(0.14, -0.24), (-0.12, -0.24), (-0.08, 0.06), (0.14, 0.06)], "#2a5878")
        for s in (-1, 1):
            with m.at(s * 0.68, -0.112, -0.1):
                tag(m, 0.32)
    display(m, w, h, "#25474a", border=0.05, deep=0.12)
    block(m, -0.905, 0, 0.05, h, TEAL, -0.001)
    block(m, 0, -h / 2 + 0.07, w, 0.14, "#2f8d8a", -0.002)
    with m.at(0, -0.004, -h / 2 + 0.07):
        m.text("SNOWFLAKE PATROL", 0.07, "#d8fff6", depth=0.0, bold=0.012, width=1.0, material="glow")
    block(m, 0.62, 0.07, 0.56, 0.6, "#1a3134", -0.002)
    with m.at(0, 0, 0.075):
        badge(m, 0.25, "#8ff2e6", "#1c3c40", -0.004)
    # Lines as on a circuit board, from the sign to both sides.
    for s in (-1, 1):
        for z, bend in ((0.2, 0.08), (0.05, 0.0), (-0.09, -0.06)):
            stroke(m, [(s * 0.24, z), (s * 0.3, z + bend), (s * 0.345, z + bend)][::-s], 0.006, "#3f8a86", -0.003)
    for z in (0.29, 0.09, -0.11):
        block(m, -0.62, z - 0.02, 0.5, 0.165, "#1b3538", -0.003)
        block(m, -0.62, z - 0.105, 0.5, 0.004, TEAL, -0.004)
    with m.at(-0.62, -0.006, 0.205):
        m.moving("barsTeal", 0.46)
    for z, size in ((0.07, 0.46), (-0.13, 0.46)):
        with m.at(-0.62, -0.006, z):
            m.moving("waveTeal" if z > 0 else "swellTeal", size)
    with m.at(0.62, -0.006, 0.205):
        m.moving("barsTeal", 0.46)
    block(m, 0.62, 0.02, 0.5, 0.34, "#224a4d", -0.003)
    for k in range(6):
        scribble(m, 0.4, 0.15 - 0.052 * k, 0.44 - 0.09 * (k % 3), "#5fc8bf", -0.005, seed=k)


def island_view(m, k, w, h):
    """What one of five cameras on the island shows, with something written beside it."""
    block(m, 0, 0, w, h, "#7fc6ea", -0.001)
    wide = w * 0.7
    left = -w / 2

    def at(x, z):
        return left + x * wide, -h / 2 + z * h

    def piece(points, color, y):
        shape(m, [at(x, z) for x, z in points], color, y)

    piece([(0, 0.3), (1, 0.3), (1, 0.62), (0.8, 0.78), (0.62, 0.6), (0.4, 0.85), (0.2, 0.6), (0, 0.72)], "#b9dcf0", -0.002)
    piece([(0, 0), (1, 0), (1, 0.46), (0.7, 0.42), (0.3, 0.48), (0, 0.42)], "#f4fafe", -0.003)
    piece([(0, 0), (1, 0), (1, 0.14), (0.5, 0.2), (0, 0.1)], "#cfe0f0", -0.004)
    houses = (
        ((0.12, 0.26, "#8a5fb0", "#5d3f86"), (0.42, 0.3, "#d0584e", "#8a5a34"), (0.72, 0.24, "#e6b84a", "#3f86b8")),
        ((0.1, 0.34, "#8a5a34", "#5e3a22"), (0.62, 0.3, "#5b9a62", "#3d6e48")),
        ((0.38, 0.24, "#e6e2d8", "#d0584e"),),
        ((0.08, 0.28, "#e08a3e", "#a8482f"), (0.46, 0.3, "#4f9ac0", "#e6b84a")),
        ((0.55, 0.34, "#78909c", "#46606c"),),
    )[k]
    for n, (x, size, wall, roof) in enumerate(houses):
        y, z = -0.005 - 0.001 * n, 0.3 + 0.05 * (n % 2)
        tall = size * (2.0 if k == 2 else 1.05)
        piece(
            [(x, z), (x + size, z), (x + size * (0.8 if k == 2 else 1), z + tall), (x + size * (0.2 if k == 2 else 0), z + tall)], wall, y
        )
        piece(
            [(x - 0.04, z + tall), (x + size + 0.04, z + tall), (x + size * 0.72, z + tall + 0.17), (x + size * 0.28, z + tall + 0.17)],
            roof,
            y,
        )
        piece(
            [(x + size * 0.38, z), (x + size * 0.62, z), (x + size * 0.62, z + tall * 0.55), (x + size * 0.38, z + tall * 0.55)],
            "#ffe9a0",
            y - 0.001,
        )
    if k in (1, 4):  # firs
        for x in (0.48, 0.92, 0.04)[: 3 if k == 4 else 2]:
            piece([(x - 0.07, 0.24), (x + 0.07, 0.24), (x, 0.66)], "#3f8a68", -0.008)
    if k in (2, 3):  # the sea
        piece([(0, 0), (1, 0), (1, 0.22), (0.6, 0.16), (0, 0.24)], "#3f9ed0", -0.0085)
    for x, color in ((0.3, "#2c5fc0"), (0.56, "#d8343a"), (0.84, "#3f9a48"))[: 2 + k % 2]:  # somebody is there
        cx, cz = at(x, 0.15)
        shape(m, ellipse(0.013, 0.02, 10, cx, cz), color, -0.0095)
    side = left + wide
    shape(m, [(side, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (side, h / 2)], "#17373a", -0.0095)
    for n in range(6):
        scribble(m, side + 0.015, h * (0.38 - 0.15 * n), w * 0.24 - 0.03 * (n % 2), "#5fc8bf", -0.0105, seed=k * 9 + n, high=0.01)


def monitors(m):
    """Five of them in a row over the great screen, on arms, with cables that hang from one to the next."""
    y = D / 2 - 0.22
    for k in range(5):
        x = (k - 2) * 0.61
        turn = -(k - 2) * 9
        with m.at(x, y - 0.05 * abs(k - 2), 1.68 + 0.015 * abs(k - 2), turn=turn):
            with m.at(0, 0.16, -0.05):
                m.box(0.07, 0.16, 0.09, METAL_DARK, bevel=0.01)
            with m.at(tilt=-12):
                display(m, 0.5, 0.31, "#7fc6ea", border=0.032, deep=0.075)
                island_view(m, k, 0.5, 0.31)
                for s in (-1, 1):
                    with m.at(s * 0.245, -0.028, -0.171):
                        m.ball(0.007, GREEN if s > 0 else YELLOW, sides=8, material="glow")
    for k in range(4):
        a, b = (k - 2) * 0.61 + 0.12, (k - 1) * 0.61 - 0.1
        drop = 0.05 + 0.03 * (k % 2)
        line = [(a, y + 0.06, 1.56), (a + 0.05, y + 0.06, 1.5 - drop * 0.6), ((a + b) / 2, y + 0.05, 1.5 - drop), (b - 0.04, y + 0.06, 1.5 - drop * 0.5), (b, y + 0.06, 1.56)]  # fmt: skip
        m.tube(bent(line, 0.07, 4), 0.016, CABLE, sides=8)
    for s in (-1, 1):
        line = [(s * 1.3, y, 1.58), (s * 1.46, y + 0.06, 1.42), (s * 1.52, y + 0.08, 1.1), (s * 1.5, y + 0.1, 0.5)]
        m.tube(bent(line, 0.1, 5), 0.018, CABLE, sides=8)


def cone(m, size):
    """Of a loudspeaker facing -Y, which stands still."""
    rings = ((1, 0, "#c4ccd2"), (1, 0.12, "#e4eaee"), (0.88, 0.14, "#9aa4ac"), (0.8, 0.06, "#3c444c"), (0.72, 0.02, "#59636c"))
    rings += ((0.45, -0.12, "#8f9aa3"), (0.34, -0.14, "#d9e0e4"), (0.22, 0.0, "#aab4bb"))
    with m.at(tilt=90):
        for (r1, z1, color), (r2, z2, _) in itertools.pairwise([*rings, (0.0, 0.03, "")]):
            hoop(m, [(size * r1, size * z1), (size * r2, size * z2)], color, sides=24)


def loudspeaker(m):
    """A tall one with two cones, leaning on a low one whose cone is under a golden net."""
    for z, h, w, tilt in ((0, 0.42, 0.38, 0), (0.43, 0.7, 0.4, 5)):
        with m.at(0, 0, z, tilt=tilt):
            deep = 0.3
            m.loft(
                [[(x * w / 2 * k, y * deep / 2 * k, up) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                 for k, up in ((0.95, 0), (1, 0.02), (1, h - 0.03), (0.93, h))],
                lambda face: "#5f8a86" if face.normal.z > 0.5 else "#8b959d" if face.normal.y < -0.5 else "#2f6660",
            )  # fmt: skip
            front = rounded(w - 0.05, h - 0.06, 0.03)
            with m.at(0, -deep / 2 - 0.004, h / 2 - 0.002):
                m.slab(front, 0.01, "#4a525a")
                m.painted([(x * 0.97, z * 0.985) for x, z in front], [], "#59626b", lambda x, z: (x, -0.002, z), step=0.07)
            for x, up in itertools.product((-1, 1), (0.05, h - 0.05)):
                with m.at(x * (w / 2 - 0.045), -deep / 2 - 0.006, up, tilt=90):
                    m.cyl(0.008, 0.006, "#c4ccd2", sides=8)
            if h > 0.5:
                for up, size in ((0.47, 0.145), (0.18, 0.095)):
                    with m.at(0, -deep / 2 - 0.006, up):
                        cone(m, size)
            else:
                with m.at(0, -deep / 2 - 0.004, 0.22):
                    with m.at(tilt=90):
                        m.lathe([(0.14, 0), (0.14, 0.012), (0.12, 0.016), (0.118, 0.006), (0, 0.006)], "#3c444c", sides=24)
                    m.ball(0.112, "#b98f54", scale=(1, 0.42, 1), sides=20)
                    for t in (-0.66, -0.33, 0, 0.33, 0.66):
                        half = math.sqrt(1 - t * t)
                        for is_level in (True, False):
                            line = []
                            for a in (math.pi * k / 10 for k in range(11)):
                                u, out = half * math.cos(a), half * math.sin(a)
                                p, q = (u, t) if is_level else (t, u)
                                line.append((0.114 * p, -0.049 * out, 0.114 * q))
                            m.tube(line, 0.0045, "#7a5a30", sides=5)


def low_shelf(m, side):
    """Of pale wood, facing -Y. On the left one a stack of discs and papers, on the right one a recorder."""
    w, deep, h = 0.54, 0.24, 0.27
    wood, light, dark = "#b99a8a", "#d0b4a4", "#7a5f54"
    m.box(w - 0.006, deep - 0.006, 0.03, dark)  # a little within its sides, or they flicker
    with m.at(0, deep / 2 - 0.01):
        m.box(w - 0.006, 0.02, h - 0.01, dark)
    for x in (-w / 2 + 0.012, 0.02, w / 2 - 0.012):
        with m.at(x):
            m.box(0.024, deep, h - 0.02, wood, bevel=0.003)
    with m.at(z=h - 0.03):
        m.box(w + 0.03, deep + 0.03, 0.03, light, bevel=0.008)
    with m.at(0.145 if side < 0 else -0.11, 0, 0.03):
        for k in range(7 if side < 0 else 6):
            with m.at(-0.09 + k * 0.031, -0.02, lean=-9 if k == 5 else 0):
                study.book(
                    m,
                    0.026,
                    0.13,
                    0.15 + 0.02 * (k % 3),
                    ("#3f9ea4", "#d8757a", "#3f9ea4", "#cf6a72", "#5ab4b4", "#d8757a", "#e6d9b0")[k],
                    k,
                )
    if side < 0:
        with m.at(-0.125, -deep / 2 - 0.004, 0.035):  # a drawer
            m.box(0.21, 0.016, 0.185, light, bevel=0.005)
            m.tube(
                bent([(-0.05, -0.004, 0.09), (-0.05, -0.028, 0.09), (0.05, -0.028, 0.09), (0.05, -0.004, 0.09)], 0.012, 3),
                0.008,
                "#c9d4da",
                sides=8,
            )
        with m.at(0.13, 0.0, h):
            m.lathe([(0.125, 0), (0.13, 0.008), (0.125, 0.016), (0, 0.016)], "#8a969e", sides=28)
            for k in range(5):
                with m.at(0.003 * (-1) ** k, 0, 0.018 + k * 0.02):
                    m.lathe([(0.108, 0), (0.114, 0.005), (0.108, 0.015), (0, 0.015)], ("#8d8a5c", "#a7a472")[k % 2], sides=28)
            m.cyl(0.028, 0.155, "#aeb9c0", sides=16)
        with m.at(-0.14, -0.01, h, turn=12):
            study.sheets(m, 5, seed=4)
    else:
        for k in range(5):  # discs beside the books
            with m.at(0.15, -0.02, 0.032 + 0.022 * k, turn=5 * (-1) ** k):
                m.cyl(0.075, 0.014, ("#dfe6ea", "#aeb9c0")[k % 2], sides=20)
        with m.at(-0.09, 0.0, h):
            m.box(0.3, 0.2, 0.09, "#8e9cb0", bevel=0.01)
            with m.at(0, -0.101, 0.012):
                m.box(0.27, 0.006, 0.066, "#b4c0d0", bevel=0.002)
                block(m, -0.05, 0.044, 0.13, 0.026, "#25343f", -0.004)
                block(m, -0.08, 0.044, 0.04, 0.01, GREEN, -0.005)
            for x in (0.06, 0.105):
                with m.at(x, -0.104, 0.04, tilt=90):
                    m.cyl(0.015, 0.014, "#f2b52a", sides=14)
            for k in range(5):
                with m.at(-0.1 + k * 0.05, 0.02, 0.09):
                    m.box(0.026, 0.12, 0.003, "#6d7b90")
        with m.at(0.17, -0.02, h, turn=-10):
            m.box(0.14, 0.14, 0.012, "#59707c", bevel=0.003)
            with m.at(z=0.012):
                m.cyl(0.055, 0.004, "#d8e6ee", sides=22)
                m.cyl(0.018, 0.006, "#8d8a5c", sides=12)


def middle(m):
    with m.at(0, 0.86, DECK):
        table(m)
        for s in (-1, 1):
            for k, y in enumerate((-0.55, 0, 0.55)):
                with m.at(s * 0.74, y, turn=-s * 90):
                    chair(m, (10, -7, 8, -9, 6, -11)[k + (s > 0) * 3])
    with m.at(0, D / 2 - 0.13, 1.03):
        great_screen(m)
    monitors(m)
    for s in (-1, 1):
        with m.at(s * 1.3, 1.99, DECK, turn=-s * 16):
            loudspeaker(m)
        with m.at(s * 1.36, 1.5, DECK, turn=-s * 62):
            low_shelf(m, s)
    d.staff(m, 0, 1.76, DECK, what="teach")


# --- the left back: two wall screens over desks full of keys ---


def wall_station(m, w, tones, keys_at):
    """A slanted desk with keys, and a wide screen over it, facing -Y from its back. `tones` are the metal, and the screen's middle,
    side, strip and foot. What is on the screen is added at its middle."""
    metal = tones[0]
    light, dark = mixed(metal, "#ffffff", 0.4), mixed(metal, "#20302c", 0.55)

    def shade(face):
        return light if face.normal.z > 0.6 else metal if face.normal.y < -0.2 and face.normal.z > -0.1 else dark

    prism(
        m,
        w,
        [(0, 0), (-0.27, 0), (-0.27, 0.05), (-0.33, 0.08), (-0.35, 0.24), (-0.33, 0.27), (-0.13, 0.36), (-0.1, 0.42), (0, 0.42)],
        shade,
    )
    prism(m, w, [(0, 0.42), (-0.1, 0.42), (-0.06, 1.33), (-0.09, 1.36), (-0.08, 1.4), (0, 1.4)], shade)
    for s in (-1, 1):
        with m.at(s * (w / 2 - 0.02)):
            prism(
                m, 0.05, [(0.0, 0), (-0.3, 0), (-0.37, 0.09), (-0.37, 0.27), (-0.15, 0.385), (-0.125, 0.42), (-0.1, 1.42), (0, 1.42)], shade
            )
        with m.at(s * w * 0.3, -0.352, 0.13):
            tag(m, 0.15)
    with m.at(0, -0.231, 0.3165, tilt=24):
        for x, wide, count in keys_at:
            with m.at(x):
                m.box(wide + 0.02, 0.15, 0.006, dark)
                with m.at(z=0.006):
                    keys(m, wide, 0.13, count, 3, mixed("#f3d9a0", metal, 0.12))
    with m.at(-w / 2 + 0.11, -0.352, 0.19):  # a slot for discs, with its lamp
        m.box(0.1, 0.01, 0.016, "#26312f")
    with m.at(-w / 2 + 0.045, -0.352, 0.198):
        m.ball(0.011, GREEN, sides=10, material="glow")


def on_station(m, w, tones, title):
    """The screen of a `wall_station`, with its middle on the origin: its colored fields and its title."""
    _, back, side, strip, foot = tones
    h = 0.78
    display(m, w - 0.16, h, back, frame=mixed(tones[0], "#ffffff", 0.2), dark=mixed(tones[0], "#20302c", 0.5), border=0.03, deep=0.03)
    wide = w - 0.16
    block(m, wide * 0.32, 0.07, wide * 0.36, h - 0.14, side, -0.002)
    block(m, 0, -h / 2 + 0.08, wide, 0.16, foot, -0.003)
    block(m, -wide / 2 + 0.03, 0, 0.06, h, strip, -0.004)
    with m.at(0.02, -0.006, -h / 2 + 0.08):
        m.text(title, 0.085, "#fff6de", depth=0.0, bold=0.016, width=wide * 0.72, material="glow")


YELLOWS = ("#aab8a0", "#b89a34", "#7e6a1e", "#fff08a", "#e2c63e")
REDS = ("#a59a98", "#74403f", "#582021", "#ff5a50", "#b8443f")


def stations(m):
    with m.at(-2.91, 1.35, HIGH, turn=64):
        wall_station(m, 1.26, YELLOWS, ((-0.2, 0.4, 8), (0.28, 0.4, 8)))
        with m.at(0, -0.125, 0.9, tilt=-2.4):
            on_station(m, 1.26, YELLOWS, "FOOTPRINTS")
            pale = "#fff4cc"
            for dx, dz, shade in ((0.014, -0.014, "#8a7220"), (0, 0, pale)):  # whose is it?
                y = -0.005 if shade == pale else -0.004
                with m.at(-0.2 + dx, y, 0.09 + dz, lean=14):
                    shape(m, ellipse(0.075, 0.09, 16, 0, -0.07), shade)
                    for x, z, lean in ((-0.085, 0.07, -26), (0, 0.105, 0), (0.085, 0.07, 26)):
                        with m.at(x, 0, z, lean=lean):
                            shape(m, ellipse(0.032, 0.07, 12), shade)
            grid = "#d8bc3c"
            for k in range(6):
                stroke(m, [(0.22 + 0.05 * k, 0.12), (0.22 + 0.05 * k, 0.34)], 0.005, grid, -0.005)
                if k < 5:
                    stroke(m, [(0.22, 0.12 + 0.055 * k), (0.47, 0.12 + 0.055 * k)], 0.005, grid, -0.005)
            with m.at(0.345, -0.009, 0.23):
                m.moving("blipYellow", 0.25)
            for k in range(4):
                scribble(m, 0.21, 0.07 - 0.05 * k, 0.28 - 0.05 * (k % 2), grid, -0.005, seed=20 + k)
        for x, kind in ((-0.33, "barsYellow"), (0.3, "waveYellow")):  # two monitors on top
            with m.at(x, -0.1, 1.55, tilt=-8, turn=4 if x < 0 else -4):
                display(m, 0.5, 0.24, "#4a3d10", border=0.03, deep=0.1)
                block(m, 0, -0.095, 0.46, 0.006, "#d8bc3c", -0.002)
                with m.at(0, -0.004, -0.085 if x < 0 else 0.015):
                    m.moving(kind, 0.42)
    with m.at(-2.0, D / 2, HIGH):
        wall_station(m, 0.86, REDS, ((-0.13, 0.36, 7), (0.24, 0.26, 5)))
        with m.at(0, -0.125, 0.9, tilt=-2.4):
            on_station(m, 0.86, REDS, "SIGNALS")
            pale = "#ffd0cc"
            for dx, dz, shade in ((0.01, -0.012, "#4a1a1a"), (0, 0, pale)):  # a mast that sends in all directions
                y = -0.005 if shade == pale else -0.004
                with m.at(-0.1 + dx, y, 0.08 + dz):
                    stroke(m, [(-0.07, -0.17), (0, 0.06), (0.07, -0.17)], 0.024, shade)
                    stroke(m, [(-0.045, -0.09), (0.045, -0.09)], 0.02, shade, -0.0005)
                    shape(m, ellipse(0.028, 0.028, 12, 0, 0.09), shade, -0.001)
                    for size in (0.09, 0.15):
                        for start in (-38, 142):
                            stroke(m, ellipse(size, size, 9, 0, 0.09, start, start + 76), 0.02, shade)
            for k in range(6):
                stroke(m, [(0.115 + 0.042 * k, 0.13), (0.115 + 0.042 * k, 0.33)], 0.004, "#b04a46", -0.005)
                if k < 5:
                    stroke(m, [(0.115, 0.13 + 0.05 * k), (0.325, 0.13 + 0.05 * k)], 0.004, "#b04a46", -0.005)
            with m.at(0.22, -0.009, 0.23):
                m.moving("waveRed", 0.21)
            for k in range(4):
                scribble(m, 0.11, 0.08 - 0.05 * k, 0.21 - 0.04 * (k % 2), "#d0605a", -0.005, seed=30 + k)
        with m.at(0, -0.08, 1.53, tilt=-4):  # how strong they are
            display(m, 0.76, 0.13, "#3a1414", frame=FRAME_DARK, dark="#26312f", border=0.026, deep=0.07)
            with m.at(0, -0.004):
                m.moving("levelRed", 0.74)
            for k in range(1, 26):
                block(m, -0.37 + 0.74 * k / 26, 0, 0.008, 0.12, "#3a1414", -0.012)


# --- the right back: the lift among waterfalls ---


def fall(m, w, h):
    """A sheet of water that comes down a wall facing -Y, from the origin. The game draws the streaks that run down it, and its foam."""
    rows = []
    for k in range(9):
        t = k / 8
        rows.append(
            [
                (x * w / 2 * (0.86 + 0.2 * (1 - t)), -0.05 - 0.05 * math.cos(x * 1.4) - 0.05 * (1 - t), -h + h * t)
                for x in (-1, -0.7, -0.35, 0, 0.35, 0.7, 1)
            ]
        )
    edge = w * 0.4
    m.sheet(rows, lambda at: mixed(WATER, WATER_LIGHT, 1.4 * max(0, abs(at.x) / edge - 0.62) + 0.35 * max(0, -at.z / h - 0.7) * 3), blend=True, material="glow", smooth=True)  # fmt: skip
    teeth = [(-0.42 + 0.84 * k / 12, (-0.05 if k % 2 else -0.2) - 0.08 * math.sin(k * 2.1)) for k in range(13)]
    shape(m, [(x * w, z * 1.2) for x, z in teeth] + [(0.42 * w, 0), (-0.42 * w, 0)], WATER_LIGHT, -0.155)
    with m.at(0, -0.17):
        m.moving("waterfall", h)


def around_lift(m, outline, z, color, **kw):
    """A level surface within an outline, with a hole where the lift stands in it."""
    x, y = LIFT_AT
    corners = [math.atan2(b - y, a - x) % math.tau for a, b in outline]
    turns = sorted([*corners, *(math.tau * k / 40 for k in range(40))])

    def far(turn):
        """How far it is to the outline that way."""
        c, s = math.cos(turn), math.sin(turn)
        found = []
        for (ax, ay), (bx, by) in itertools.pairwise([*outline, outline[0]]):
            across = c * (by - ay) - s * (bx - ax)
            if abs(across) > 1e-9:
                share = ((x - ax) * s - (y - ay) * c) / -across
                if -1e-6 <= share <= 1 + 1e-6:
                    reach = ((ax - x) * (by - ay) - (ay - y) * (bx - ax)) / across
                    if reach > 0:
                        found.append(reach)
        return min(found)

    rims = [far, lambda _: 0.49]
    m.sheet([[(x + rim(t) * math.cos(t), y + rim(t) * math.sin(t), z) for t in [*turns, turns[0]]] for rim in rims], color, **kw)


def waterfalls(m):
    """Rocks behind the lift with water that falls over them into a pool."""
    x1 = 1.6
    rocks = ("#6aabb0", "#7abcbe", "#5f9fa8", "#8acaca", "#5694a0")
    m.sheet([[(x1 + (W / 2 - x1) * i / 6, D / 2 - 0.006, POOL - 0.3 + 1.9 * k / 6) for i in range(7)] for k in range(7)], "#2f6470")
    with m.at(0, D / 2 - 0.01):
        masonry(m, [(1.62, 0.1), (3.18, 0.1), (3.18, 1.88), (1.62, 1.88)], 6, rocks, seed=5, depth=0.075, gap=0.02)
    with m.at(W / 2 - 0.01, 0, turn=-90):
        masonry(
            m,
            [(-2.18, 0.1), (-0.82, 0.1), (-0.82, 1.3), (-1.2, 1.62), (-1.5, 1.88), (-2.18, 1.88)],
            6,
            rocks,
            seed=9,
            depth=0.075,
            gap=0.02,
        )
    for x, w in ((1.98, 0.42), (2.86, 0.56)):
        with m.at(x, D / 2 - 0.05, 1.84):
            fall(m, w, 1.84 - POOL)
    with m.at(W / 2 - 0.05, 1.03, 1.42, turn=-90):
        fall(m, 0.34, 1.42 - POOL)

    # The pool: walls down to its floor, and water that one looks through.
    basin = [(x1, 1.12), *BANK[::-1], (W / 2, 0.5), (W / 2, D / 2), (x1, D / 2)]
    around_lift(m, basin, 0.012, "#2aa6c8", material="glow")
    lip(m, [(W / 2, 0.5), *BANK, (x1, 1.12)], HIGH, wide=0.04, thick=0.03)
    for a, b in itertools.pairwise(basin[:6]):
        m.sheet([[(*p, z) for p in (b, a)] for z in (0, HIGH)], "#3f9db4")
    m.sheet([[(x1, y, z) for y in (1.12, 2.2)] for z in (0, HIGH)], "#3f9db4")
    around_lift(m, basin, POOL, "#5ad2ee", material="glass")
    luck = Random(2)
    for _ in range(34):  # light on it
        x, y, long = luck.uniform(1.72, 3.1), luck.uniform(0.8, 2.0), luck.uniform(0.05, 0.14)
        if math.dist((x, y), LIFT_AT) > 0.66 and y > 1.0 - 0.3 * max(0, (x - 2.7) / 0.4):
            with m.at(x, y, POOL + 0.004, turn=luck.uniform(-12, 12)):
                m.sheet([[(t * long, s * 0.009 * (1 - t * t), 0) for t in (-1, -0.4, 0.4, 1)] for s in (-1, 1)], "#c8f6ff", material="glow")
    for x, y, size in ((1.66, 2.06, 0.12), (1.69, 1.3, 0.08), (3.1, 1.36, 0.1), (3.1, 2.02, 0.13)):
        with m.at(x, y, 0.1, turn=size * 900):
            m.lathe(
                [(size, 0), (size * 1.1, 0.12), (size * 0.8, 0.25), (size * 0.35, 0.3), (0, 0.31)],
                rocks[round(size * 100) % 5],
                sides=7,
                smooth=False,
            )

    # Bushes over the rocks.
    beds = ([(1.68, 2.06, 0.56), (0.28, 0.26, 0.3)], [(1.68, 2.08, 1.62), (0.3, 0.2, 0.3)], [(2.4, 2.1, 1.74), (0.5, 0.16, 0.24)])
    plants.clumps(m, [tuple(bed) for bed in beds], ("#2f7f5a", "#93dca0"), seed=3, leaf=0.042)
    with m.at(3.02, 2.02, 1.72):
        plants.bush(m, 0.4, 0.26, 0.26, ("#2f7f5a", "#93dca0"), seed=8, leaf=0.042)
    with m.at(3.08, 1.05, 1.4):
        plants.bush(m, 0.26, 0.42, 0.26, ("#2f7f5a", "#93dca0"), seed=11, leaf=0.042)
    for x, y, long in ((3.08, 2.0, 0.4), (2.5, 2.06, 0.3)):
        luck = Random(round(x * 10))
        flakes = plants.feather([(x, y, 1.7), (x + 0.02, y - 0.05, 1.6), (x, y - 0.06, 1.7 - long)], 0.07, 8, ("#2f7f5a", "#93dca0"), luck)
        m.flakes(flakes + plants.under(flakes, ("#2f7f5a", "#93dca0")))


def spring(m):
    """A round golden plate with our sign, and a fish over it that spouts water into the pool."""
    m.tube([(0, 0.02, -0.1), (0, 0.16, -0.12)], 0.03, GOLD_DARK, sides=10)
    with m.at(tilt=90):
        m.lathe([(0.2, -0.03), (0.215, -0.01), (0.215, 0.02), (0.2, 0.034), (0.178, 0.03), (0.172, 0.012), (0, 0.014)],
                lambda face: GOLD_DARK if math.hypot(*face.calc_center_median()[:2]) < 0.17 else GOLD, sides=32)  # fmt: skip
    with m.at(0, -0.018):
        for k in range(6):
            with m.at(lean=60 * k):
                with m.at(z=0.07):
                    m.box(0.024, 0.014, 0.075, "#f0dfa6", bevel=0.004)
                for s in (-1, 1):
                    with m.at(0, 0, 0.09, lean=s * 48):
                        m.box(0.016, 0.012, 0.045, "#f0dfa6")
                m.box(0.024, 0.014, 0.07, "#f0dfa6")
    # The fish leaps to the right, its mouth open.
    with m.at(turn=-32):
        with m.at(0.15, -0.01, 0.335, turn=88):
            m.moving("trickle", SPRING - POOL + 0.335)
        with m.at(0.0, -0.01, 0.27, lean=-24):
            fish(m)


def fish(m):
    """A stout golden one along X."""

    def ring(x, deep, high, up=0.0):
        return [(x, -deep * math.cos(a), up + high * math.sin(a)) for a in (math.tau * k / 14 for k in range(14))]

    body = [ring(x, deep, high, up) for x, deep, high, up in (
        (-0.17, 0.008, 0.022, 0.035), (-0.12, 0.024, 0.04, 0.015), (-0.05, 0.05, 0.078, 0.0), (0.03, 0.058, 0.09, 0.0), (0.09, 0.05, 0.072, 0.004), (0.13, 0.036, 0.046, 0.008), (0.15, 0.03, 0.034, 0.008), (0.146, 0.02, 0.022, 0.008), (0.12, 0.012, 0.012, 0.008))]  # fmt: skip
    m.loft(body[::-1], lambda at: mixed("#a08c55", "#f0dfa6", 0.5 + at.z / 0.13), blend=True, smooth=True)
    for points in (
        [(-0.16, 0.03), (-0.25, -0.03), (-0.21, 0.04), (-0.25, 0.12)][::-1],
        [(-0.06, 0.07), (0.05, 0.085), (-0.02, 0.15)],
        [(-0.03, -0.07), (-0.06, -0.13), (0.03, -0.08)],
    ):
        with m.at(y=-0.006):
            m.slab(points, 0.012, GOLD, back_face=True)
    for s in (-1, 1):
        with m.at(0.088, s * 0.045, 0.03):
            m.ball(0.013, "#3a3220", sides=10)


def lift(m):
    """A tube of green glass between metal rings on a round floor in the pool, with a doorway and a sign with an arrow."""
    x, y = LIFT_AT
    with m.at(x, y):
        for (r1, z1), (r2, z2), color in (  # its floor has a hole for the disc that comes up through it
            ((0.5, 0), (0.5, LIFT - 0.1), METAL_DARK),
            ((0.5, LIFT - 0.1), (0.575, LIFT - 0.07), METAL_DARK),
            ((0.575, LIFT - 0.07), (0.585, LIFT - 0.012), LIP),
            ((0.585, LIFT - 0.012), (0.56, LIFT), LIP_LIGHT),
            ((0.56, LIFT), (0.355, LIFT), "#6f918f"),
            ((0.355, LIFT), (0.355, 0.01), "#1f3a38"),
            ((0.355, 0.01), (0, 0.01), "#152826"),
        ):
            hoop(m, [(r1, z1), (r2, z2)], color, sides=48)
        for r1, r2, color in ((0.4, 0.37, GREEN),):
            hoop(m, [(r1, LIFT + 0.002), (r2, LIFT + 0.002)], color, sides=40, material="glow" if color == GREEN else "body")
        with m.at(0, -0.44, LIFT):
            hazard(m, 0.46, 0.1, 7)
        for s in (-1, 1):  # ramps to its floor
            with m.at(s * 0.36, -0.48, HIGH, turn=s * 24):
                prism(
                    m,
                    0.09,
                    [(0.08, 0), (-0.16, 0), (-0.16, 0.015), (0.02, 0.045), (0.08, 0.045)],
                    lambda face: LIP_LIGHT if face.normal.z > 0.4 else METAL,
                )
        # The glass: bright behind, and clear in front, where the doorway is.
        top = 1.66
        r = 0.42
        behind = [math.radians(a) for a in range(-14, 195, 11)]
        m.sheet(
            [[(r * math.cos(a), r * math.sin(a), z) for a in behind[::-1]] for z in (LIFT + (top - LIFT) * k / 5 for k in range(6))],
            lambda at: mixed("#2fbf7c", "#7ff0b4", (at.z - LIFT) / 0.9 - 0.25 * abs(at.x - x) / r),
            blend=True,
            material="glow",
        )
        m.sheet([[((r + 0.015) * math.cos(a), (r + 0.015) * math.sin(a), z) for a in behind] for z in (LIFT, top)], "#2f9f6c")
        for z, tall in ((0.72, 0.03), (1.0, 0.012), (1.3, 0.03)):
            m.sheet(
                [[((r - 0.01) * math.cos(a), (r - 0.01) * math.sin(a), up) for a in behind[::-1]] for up in (z, z + tall)],
                "#a8ffd0",
                material="glow",
            )
        for start, end in ((190, 233), (307, 350)):
            arc = [math.radians(start + (end - start) * k / 6) for k in range(7)]
            m.sheet([[(r * math.cos(a), r * math.sin(a), z) for a in arc] for z in (LIFT, top)], "#7ff0b4", material="glass", smooth=True)
            m.sheet([[((r + 0.004) * math.cos(a), (r + 0.004) * math.sin(a), z) for a in arc[2:4]] for z in (LIFT + 0.06, top - 0.05)], "#d8ffe8", material="glass")  # fmt: skip
        m.lamp(0, -0.05, LIFT + 0.6, GREEN, strength=0.8, reach=0.95)
        for z, h, wide in ((LIFT, 0.05, 0.03), (top - 0.03, 0.09, 0.05), (top + 0.13, 0.05, 0.05)):
            if z == LIFT:
                arc = [math.radians(a) for a in range(-52, 233, 12)]
                m.loft(
                    [
                        [
                            ((r + out) * math.cos(a), (r + out) * math.sin(a), z + up)
                            for out, up in ((-0.02, 0), (wide, 0), (wide, h), (-0.02, h))
                        ]
                        for a in arc
                    ][::-1],
                    METAL,
                )
            else:
                hoop(m, [(r - 0.03, z), (r + wide, z), (r + wide + 0.012, z + h / 2), (r + wide, z + h), (r - 0.03, z + h)], lambda face: LIP if face.normal.z > 0.5 else METAL_DARK, sides=40)  # fmt: skip
        for k in range(24):
            a = math.tau * k / 24
            with m.at((r + 0.04) * math.cos(a), (r + 0.04) * math.sin(a), top + 0.05):
                m.cyl(0.013, 0.09, METAL, sides=8)
        m.lathe([(r - 0.04, top + 0.02), (r - 0.04, top + 0.17), (r - 0.1, top + 0.2), (0, top + 0.21)], "#4a7a78", sides=40)
        for k in range(8):  # rays of its cover
            a = math.tau * (k + 0.5) / 8
            m.tube(
                [(0.1 * math.cos(a), 0.1 * math.sin(a), top + 0.208), (0.31 * math.cos(a), 0.31 * math.sin(a), top + 0.2)],
                0.01,
                LIP,
                sides=6,
            )

        # The frame of its doorway, with the sign.
        with m.at(0, -0.4, LIFT):
            for s in (-1, 1):
                with m.at(s * 0.245, 0, 0):
                    post = [(-0.025, -0.045), (0.025, -0.045), (0.025, 0.04), (-0.025, 0.04)]  # cut across, to be shaded evenly
                    m.loft([[(px, py, 0.09 * k) for px, py in post] for k in range(9)], LIP_LIGHT, open_ends=(True, True))
                with m.at(s * 0.3, -0.01, 0.1):
                    m.box(0.07, 0.07, 0.18, LIP, bevel=0.014)
                    with m.at(0, -0.036, 0.04):
                        m.box(0.026, 0.01, 0.1, YELLOW, material="glow")
            with m.at(z=0.7):
                m.box(0.56, 0.09, 0.06, LIP_LIGHT, bevel=0.01)
            with m.at(0, -0.03, 0.76):
                m.box(0.52, 0.09, 0.27, "#3a4852", bevel=0.03)
                with m.at(0, -0.046, 0.135):
                    m.slab([(px, pz) for px, pz in rounded(0.42, 0.19, 0.025)], 0.004, "#8f7a24")
                    shape(m, rounded(0.41, 0.18, 0.022), "#fff2a0", -0.002)
                    shape(m, [(-0.2, 0.05), (0.2, 0.05), (0.19, 0.085), (-0.19, 0.085)], "#fffbd8", -0.003)
                    ink = "#7a6a2c"
                    stroke(m, [(0.02, 0.055), (0.095, 0.055), (0.095, -0.055), (0.02, -0.055)][::-1], 0.022, ink, -0.004)
                    stroke(m, [(-0.05, 0), (0.05, 0)], 0.022, ink, -0.004)
                    shape(m, [(-0.115, 0), (-0.04, -0.045), (-0.04, 0.045)], ink, -0.004)
        # Railings around it, over the water.
        for a1, a2 in ((-30, 210),):
            count = 16
            line = [
                (0.54 * math.cos(a), 0.54 * math.sin(a), LIFT) for a in (math.radians(a1 + (a2 - a1) * k / count) for k in range(count + 1))
            ]
            f.railing(m, line, 0.2, 0.16, "#3f6266", "#7fa5a6")
            m.tube([(px, py, pz + 0.11) for px, py, pz in line], 0.012, "#3f6266", sides=6)
    for line in ([(1.7, 1.03, HIGH), (1.88, 0.9, HIGH), (2.02, 0.885, HIGH)], [(2.8, 0.83, HIGH), (2.96, 0.71, HIGH), (3.17, 0.5, HIGH)]):
        f.railing(m, line, 0.2, 0.12, "#3f6266", "#7fa5a6")
    f.railing(m, [(1.63, 1.13, HIGH), (1.63, 1.7, HIGH)], 0.2, 0.13, "#3f6266", "#7fa5a6")


# --- the left front: the cell and its guard ---


def chain(m, a, b):
    """Links from one point to another below or above it, every other one turned."""
    long = math.dist(a, b)
    count = round(long / 0.034)
    for k in range(count):
        t = (k + 0.5) / count
        with m.at(*(p + (q - p) * t for p, q in zip(a, b)), turn=90 * (k % 2)):
            line = [(0.013 * math.cos(t), 0, 0.024 * math.sin(t)) for t in (math.tau * i / 8 for i in range(9))]
            m.tube(line, 0.005, "#c4d4da", sides=5)


def bench(m, w, up):
    """A plank on four chains that hang from a bar over it, facing -Y."""
    with m.at(z=f.SEAT):
        m.box(w, 0.26, 0.05, "#a58460", bevel=0.008)
        for k in range(3):
            with m.at(0, -0.08 + 0.08 * k, 0.0505):
                f.flat(m, w - 0.03, 0.003, "#7d6040")
        for s in (-1, 1):
            with m.at(s * (w / 2 - 0.02), 0, -0.004):
                m.box(0.045, 0.27, 0.06, "#9fb6be", bevel=0.006)
    for s in (-1, 1):
        for y in (-0.1, 0.1):
            chain(m, (s * (w / 2 - 0.02), y, f.SEAT + 0.05), (s * w * 0.62, y * 0.15, up - 0.03))
        with m.at(s * w * 0.62, 0, up, lean=90):
            m.lathe([(0.02, -0.022), (0.031, -0.022), (0.031, 0.022), (0.02, 0.022)], "#c4d4da", sides=12, open_ends=(True, True))
    m.tube([(-w * 0.86, 0, up), (w * 0.86, 0, up)], 0.02, "#7fb4c0", sides=8)


def cell(m):
    high, thick = 0.8, 0.1
    a, b, c = CELL

    def beam(p, q, z, h, wide, light=LIP_LIGHT, dark="#5ba3b4"):
        (x, y, _), turn = along(p, q)
        with m.at(x, y, z, turn=turn):
            m.box(math.dist(p, q) + wide * 0.5, wide, h, lambda face: light if face.normal.z > 0.5 else dark, bevel=0.012)

    for p, q in ((a, b), (b, c)):
        beam(p, q, high - 0.09, 0.1, thick)
        beam(p, q, 0, PLATE + 0.045, thick * 0.9, "#7fb4c0", "#3d7383")
        long = math.dist(p, q)
        count = round(long / 0.16)
        for k in range(1, count):
            (x, y, _), _ = along(p, q, k / count)
            m.tube([(x, y, PLATE + 0.04), (x, y, high - 0.08)], 0.015, BAR, sides=8, material="glow")
    m.tube([(*b, PLATE + 0.04), (*b, high - 0.08)], 0.015, BAR, sides=8, material="glow")
    # Heavy posts at both ends, with a cut corner between those and the beam.
    for (x, y), toward, s in ((a, b, 1), (c, b, -1)):
        (_, _, _), turn = along((x, y), toward) if s > 0 else along(toward, (x, y))
        with m.at(x, y, turn=turn):
            with m.at(s * 0.03):
                m.box(0.13, 0.15, high + 0.03, lambda face: LIP_LIGHT if face.normal.z > 0.5 else "#5ba3b4", bevel=0.016)
            corner = [(0.08, high - 0.09), (0.08, high - 0.27), (0.24, high - 0.09)]
            with m.at(y=-0.045):
                m.slab([(s * px, pz) for px, pz in (corner if s > 0 else corner[::-1])], 0.09, "#5ba3b4", back_face=True)
    # Its side toward the steps, and bars from its front to the wall behind, which carry the benches.
    beam((c[0], c[1]), (c[0], -0.02), 0, high, 0.08, LIP_LIGHT, "#3f7f90")
    for x in (-3.0, -2.42, -1.84):
        front = b[1] + (a[1] - b[1]) * (x - b[0]) / (a[0] - b[0]) if x < b[0] else b[1] + (c[1] - b[1]) * (x - b[0]) / (c[0] - b[0])
        back = 0.38 if x < -2.0 else 0.1
        m.tube([(x, front, high - 0.04), (x, back, high - 0.04)], 0.02, "#7fb4c0", sides=8)
        with m.at(x, back):
            m.cyl(0.024, high - 0.02, "#7fb4c0", sides=10)
    for x, y, w in ((-2.77, 0.19, 0.42), (-2.09, 0.12, 0.4)):
        with m.at(x, y):
            bench(m, w, high - 0.04)
    m.spot("prisoner", -2.42, 0.1)

    # The lock on its right post, under a green screen, with cables.
    with m.at(c[0] + 0.06, c[1] - 0.1, 0.24, turn=22):
        m.box(0.24, 0.08, 0.36, "#8fc4c4", bevel=0.014)
        with m.at(0, -0.042, 0.27):
            m.box(0.19, 0.012, 0.06, "#2a5f50", bevel=0.004)
            shape(m, [(-0.08, 0.012), (0.08, 0.02), (0.08, 0.05), (-0.08, 0.036)], GREEN, -0.008)
        for i, j in itertools.product(range(3), range(4)):
            with m.at((i - 1) * 0.056, -0.042, 0.03 + j * 0.055):
                m.box(0.044, 0.014, 0.042, "#bfe8cf", bevel=0.004)
        for z in (0.2, 0.26):
            with m.at(-0.122, -0.01, z):
                m.ball(0.014, GREEN, sides=10, material="glow")
    with m.at(c[0] - 0.05, c[1] - 0.11, high + 0.18, turn=20, tilt=-10):
        display(m, 0.42, 0.33, "#134a30", frame="#8fb9c6", dark="#3f6a78", border=0.034, deep=0.09)
        for k in range(6):
            z = 0.125 - 0.05 * k
            stroke(m, [(-0.19, z), (-0.17, z + 0.018), (-0.15, z)], 0.006, GREEN, -0.004)
            scribble(m, -0.12, z + 0.006, 0.29 - 0.06 * (k % 3), GREEN, -0.004, seed=40 + k, high=0.014)
            block(m, 0, z - 0.02, 0.38, 0.003, "#2f8a5c", -0.004)
        with m.at(0, 0.07, -0.2):
            m.cyl(0.03, 0.09, METAL_DARK, sides=10)
    for line in (
        [
            (c[0] + 0.02, c[1] + 0.02, high + 0.2),
            (c[0] + 0.22, c[1] + 0.02, high + 0.1),
            (c[0] + 0.21, c[1] - 0.04, high - 0.08),
            (c[0] + 0.12, c[1] - 0.07, 0.59),
        ],
        [
            (c[0] + 0.13, c[1] - 0.09, 0.26),
            (c[0] + 0.15, c[1] - 0.13, PLATE + 0.03),
            (-1.27, -0.62, 0.02),
            (-1.2, -0.46, 0.02),
            (-1.2, -0.34, 0.09),
        ],
        [
            (-2.58, 0.57, HIGH + 0.03),
            (-2.5, 0.45, HIGH + 0.03),
            (-2.38, 0.48, HIGH + 0.03),
            (-2.2, 0.36, HIGH + 0.02),
            (-2.05, 0.1, high - 0.02),
            (c[0] - 0.12, c[1] + 0.1, high + 0.03),
        ],
    ):
        m.tube(bent(line, 0.1, 5), 0.017, CABLE_RED, sides=8)


def watcher(m):
    """A large white dish of three plates on a foot, with an eye that has a red light in it."""
    m.lathe([(0.15, 0), (0.15, 0.02), (0.1, 0.045), (0.05, 0.07), (0.04, 0.16), (0, 0.16)], METAL, sides=24)
    with m.at(0, -0.02, 0.26, tilt=-6):

        def at(x, z, out=0.0):
            return x, 0.1 - 1.0 * x * x + out, z + 0.12 * x

        outline = rounded(0.74, 0.3, 0.07, 5)
        seams = [
            ([*right, *left[::-1]], "#6f8a94")
            for right, left in (sides_of([(x, -0.16), (x, -0.02), (x + 0.03, 0.02), (x + 0.03, 0.16)], 0.009) for x in (-0.2, 0.16))
        ]  # between its three plates
        m.painted(outline, seams, "#e9f2f4", at, step=0.06)
        m.painted(outline[::-1], [], METAL, lambda x, z: at(x, z, 0.035), step=0.12)
        rims = [[at(x, z, out) for x, z in [*outline, outline[0]]] for out in (0.035, 0)]
        m.sheet(rims, "#b4c8d0")
        with m.at(0.05, 0.08, -0.02, tilt=100, turn=14):
            m.lathe(
                [(0.05, 0), (0.055, 0.03), (0.046, 0.05), (0.042, 0.2), (0.05, 0.21), (0.05, 0.235), (0.036, 0.24), (0, 0.232)],
                "#a9bfc8",
                sides=20,
            )
            with m.at(z=0.236):
                m.ball(0.034, RED, sides=16, material="glow")
                with m.at(-0.01, 0.012, 0.025):
                    m.ball(0.008, "#ffd0c8", sides=8, material="glow")


def old_screen(m):
    """With a deep back, facing -Y. The game that the guard plays on it is drawn by ours."""
    m.lathe([(0.1, 0), (0.1, 0.012), (0.05, 0.03), (0, 0.03)], "#6f8791", sides=20, squash=0.8)
    with m.at(z=0.03, tilt=-7):
        w, h = 0.3, 0.25
        m.box(w, 0.09, h, lambda face: "#c3d8df" if face.normal.z > 0.5 else "#8fb0bc", bevel=0.014)
        rings = [
            [(x * k, y, h / 2 + z * k) for x, z in rounded(w - 0.02, h - 0.02, 0.03)] for y, k in ((0.04, 1), (0.1, 0.92), (0.19, 0.66))
        ]
        m.loft(rings[::-1], "#5d9aa8", open_ends=(False, True))
        for k in range(5):
            with m.at(0, 0.08 + 0.02 * k, h - 0.018 - 0.022 * k):
                m.box(0.16 - 0.015 * k, 0.007, 0.006, "#2f5560")
        with m.at(0, -0.046, h / 2 + 0.012):
            shape(m, rounded(w - 0.05, h - 0.066, 0.02), "#4d6a74", 0.0, material="body")
            shape(m, rounded(w - 0.07, h - 0.086, 0.02), "#20343c", -0.002)
            with m.at(0, -0.006):
                m.moving("paddles", w - 0.09)
        with m.at(0.11, -0.046, 0.017):
            m.ball(0.007, GREEN, sides=8, material="glow")


def guard_place(m):
    """A bent desk with an old screen, a telephone, a mug and a keyboard, and a chair on casters."""
    x, y, turn = -2.56, -1.62, 143
    with m.at(x, y, turn=turn):
        m.spot("jailer", 0, 0, f.SEAT)
        with m.at(turn=8):
            for k in range(5):
                with m.at(turn=k * 72 + 18):
                    with m.at(0.06, 0, 0.026):
                        m.box(0.12, 0.024, 0.018, "#3f5a5c", bevel=0.004)
                    with m.at(0.118, 0, 0.016):
                        m.ball(0.017, "#27373a", sides=8)
            m.cyl(0.02, f.SEAT - 0.04, "#8d9da4", sides=8)
            with m.at(z=f.SEAT - 0.045):
                pad(m, 0.27, 0.25, 0.04, 0.045, "#bb7a6a", lambda px, py, high: (px, py, high))
            m.tube([(0, 0.05, f.SEAT - 0.05), (0, 0.15, f.SEAT - 0.03), (0, 0.17, f.SEAT + 0.14)], 0.014, "#8d9da4", sides=6)
            with m.at(0, 0.135, f.SEAT + 0.17, tilt=-9):
                pad(m, 0.25, 0.23, 0.06, 0.04, "#a96a5a", lambda px, py, high: (px, 0.04 - high - 0.028 * (px / 0.14) ** 2, py))
        with m.at(0, -0.36):  # the desk, whose far side the guard doesn't see
            top = f.TABLE
            for s in (-1, 1):
                with m.at(s * 0.4):
                    m.box(0.07, 0.3, top - 0.04, "#5c7078", bevel=0.01)
            with m.at(0, -0.12, 0.1):
                m.box(0.76, 0.02, top - 0.15, "#4d626a")
            with m.at(z=top - 0.045):
                m.box(0.98, 0.38, 0.045, lambda face: "#dbe6ec" if face.normal.z > 0.5 else "#93a7b0", bevel=0.012)
            with m.at(z=top):
                with m.at(0.27, -0.06, turn=204):
                    old_screen(m)
                with m.at(-0.03, -0.07, turn=172, scale=0.95):
                    g.telephone(m, worn=True)
                with m.at(-0.27, -0.09, turn=30):
                    r.mug(m, "#eef4f6", 0.042)
                with m.at(-0.27, 0.07, turn=172):
                    g.keyboard(m, "#5d7683", "#a9c0cb")
                with m.at(0.03, 0.09, 0.001, turn=6):
                    d.papers(m, 3, is_written=True)


# --- the right front: the laboratory ---


def coil(m, foot, r, turns, rise, inner, seed=0.0):
    """Glass that winds upward, with something bright in it."""
    x, y, z = foot
    line = []
    for k in range(turns * 14 + 1):
        a = math.tau * k / 14 + seed
        grow = r * (0.75 + 0.35 * k / (turns * 14))
        line.append((x + grow * math.cos(a), y + grow * 0.8 * math.sin(a), z + rise * k / (turns * 14)))
    line = [(x, y, z - 0.03), *line, (x + r * 0.3, y, z + rise + 0.02)]
    m.tube(line, 0.0125, inner, sides=6, material="glow")
    m.tube(line, 0.023, "#f4fffc", sides=8, material="glass")


def flask(m, size, color, is_round=False):
    """Of glass, with something bright in it up to its shoulder."""
    if is_round:
        body = [(0.3, 0), (0.75, 0.15), (1, 0.6), (0.9, 1.05), (0.5, 1.4), (0.32, 1.55), (0.32, 2.0), (0.42, 2.03), (0.42, 2.12)]
        inner = [(0.3, 0.05), (0.7, 0.19), (0.93, 0.6), (0.9, 0.85), (0, 0.87)]
    else:
        body = [(0.85, 0), (1, 0.12), (0.98, 0.9), (0.8, 1.2), (0.34, 1.4), (0.34, 1.8), (0.46, 1.84), (0.46, 1.96)]
        inner = [(0.82, 0.05), (0.93, 0.15), (0.92, 0.85), (0, 0.87)]
    m.lathe([(size * a, size * b) for a, b in inner], color, sides=20, material="glow")
    with m.at(z=size * 0.875):
        m.cyl(size * 0.88, 0.001, mixed(color, "#ffffff", 0.45), sides=20, material="glow")
    m.lathe([(size * a, size * b) for a, b in body], mixed(color, "#ffffff", 0.35), sides=20, material="glass", open_ends=(False, True))
    m.lathe(
        [(size * 0.43, size * body[-1][1]), (size * 0.34, size * body[-1][1] + 0.004), (0, size * body[-1][1] + 0.002)], "#f4fbfd", sides=16
    )
    with m.at(-size * 0.42, -size * 0.93, size * 0.6, turn=-24):
        shape(m, ellipse(size * 0.09, size * 0.24, 10), "#ffffff")


def bench_table(m):
    """A low white table with a sunk plate, a wide screen behind it and glass on a board at its left end."""
    w, deep, top = 1.08, 0.42, f.TABLE
    white, shade, dark = "#dcebea", "#a4bbbb", "#6b8285"
    for x, y in itertools.product((-1, 1), (-1, 1)):
        with m.at(x * (w / 2 - 0.05), y * (deep / 2 - 0.05)):
            m.box(0.07, 0.07, top - 0.04, shade, bevel=0.01)
    with m.at(z=top - 0.1):
        m.box(w - 0.1, deep - 0.08, 0.06, dark)
    with m.at(z=top - 0.045):
        m.box(w, deep, 0.045, lambda face: white if face.normal.z > 0.5 else shade, bevel=0.01)
    plate = [(-0.27, -0.16), (0.33, -0.16), (0.33, 0.13), (-0.27, 0.13)]
    seam = sides_of([(-0.27, -0.02), (-0.02, -0.02), (0.04, 0.04), (0.18, 0.04), (0.22, 0.0), (0.33, 0.0)], 0.008)
    m.painted(
        plate,
        [(inset(plate, 0.012), "#c3d6d4"), ([*seam[0], *seam[1][::-1]], "#5e7678")],
        "#4d6668",
        lambda x, y: (x, y, top + 0.002),
        step=0.2,
    )
    with m.at(-w / 2 - 0.02, -0.1, top - 0.012, turn=6):  # the board with the flasks
        m.box(0.4, 0.3, 0.022, "#e6f1f3", bevel=0.006)
        with m.at(-0.08, 0.05, 0.022):
            flask(m, 0.085, "#22d868")
            coil(m, (0, 0, 0.18), 0.075, 2, 0.24, "#46f02c")
        with m.at(0.08, -0.06, 0.022):
            flask(m, 0.07, "#e83ae0", is_round=True)
    with m.at(0.36, 0.1, top):  # test tubes in a rack
        for z in (0, 0.075):
            with m.at(z=z):
                m.box(0.22, 0.075, 0.016, "#8a5a48", bevel=0.003)
        for s in (-1, 1):
            with m.at(s * 0.105):
                m.box(0.014, 0.075, 0.11, "#6e4436")
        for k, color in enumerate(("#46f02c", "#ff3ad8", "#ff3ad8")):
            with m.at(-0.06 + 0.06 * k, 0, 0.018):
                m.lathe([(0.008, 0), (0.0145, 0.012), (0.0145, 0.06), (0, 0.06)], color, sides=12, material="glow")
                m.lathe(
                    [(0.01, -0.003), (0.018, 0.012), (0.018, 0.125), (0.023, 0.13)],
                    "#f0fcff",
                    sides=12,
                    material="glass",
                    open_ends=(True, True),
                )
                with m.at(z=0.125):
                    m.cyl(0.021, 0.014, "#e6eef0", sides=12)
    with m.at(0.47, -0.1, top):
        m.box(0.09, 0.12, 0.006, "#f4efe0")
        d.written(m, 0.09, 0.12, 0.0065, 3)
    with m.at(0.02, 0.3, 0.63, tilt=-9):  # the screen
        display(m, 0.92, 0.5, "#0f3f40", frame="#b8cdd0", dark="#46606a", border=0.04, deep=0.08)
        helix = [[(-0.37 + 0.045 * math.sin(k * 0.62 + turn), -0.21 + 0.42 * k / 16) for k in range(17)] for turn in (0, math.pi)]
        block(m, -0.37, 0, 0.13, 0.46, "#145254", -0.001)
        for line in helix:
            stroke(m, line, 0.011, "#4fd8cc", -0.003)
        for k in range(1, 16):
            if abs(helix[0][k][0] - helix[1][k][0]) > 0.02:
                stroke(m, [helix[0][k], helix[1][k]], 0.006, "#2f9a94", -0.002)
        block(m, -0.1, 0.12, 0.34, 0.2, "#145254", -0.001)
        block(m, 0.27, 0.12, 0.32, 0.2, "#145254", -0.001)
        shape(m, ellipse(0.1, 0.06, 20, -0.11, 0.11), "#2f9a94", -0.003)
        shape(m, [(-0.09, 0.12), *ellipse(0.1, 0.06, 8, -0.09, 0.12, -10, 70)], "#8ff2e6", -0.004)
        with m.at(0.27, -0.004, 0.035):
            m.moving("barsTeal", 0.26)
        for k in range(4):
            scribble(m, -0.26, -0.04 - 0.05 * k, 0.66 - 0.12 * (k % 2), "#3fb8ae", -0.003, seed=50 + k)
        for s in (-1, 1):
            with m.at(s * 0.36, 0.05, -0.6):
                m.box(0.07, 0.06, 0.4, METAL_DARK, bevel=0.008)
    with m.at(0.74, 0.02):  # a cabinet beside it, with one more flask
        m.box(0.22, 0.34, 0.28, METAL, bevel=0.014)
        with m.at(z=0.281):
            m.box(0.24, 0.36, 0.018, LIP, bevel=0.006)
        with m.at(0, -0.174, 0.17):
            tag(m, 0.1)
        with m.at(0, 0.03, 0.3):
            m.lathe([(0.05, 0), (0.05, 0.008), (0.012, 0.014), (0.012, 0.06), (0.04, 0.075)], "#9fb6be", sides=16)
            with m.at(z=0.065):
                flask(m, 0.082, "#35c8f0", is_round=True)
                coil(m, (0, 0, 0.19), 0.06, 2, 0.15, "#48d0f8", 1.0)


def light_page(m, w, h, draw):
    """A page of green light that stands upright, facing -Y, its middle on the origin."""
    cut = min(w, h) * 0.12
    outline = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2 + cut, h / 2), (-w / 2, h / 2 - cut)]
    shape(m, outline, "#2fd07c", material="glass")
    shape(m, [(-x, z) for x, z in outline][::-1], "#1f9a5a", 0.004, material="glass")
    ring = [*outline, outline[0]]
    with m.at(y=-0.002):
        for a, b in itertools.pairwise(ring):
            stroke(m, [a, b], 0.012, "#6ffab0")
    draw()
    with m.at(w / 2 - 0.02, -0.003, h / 2 - 0.02):
        m.ball(0.008, "#c8ffe0", sides=8, material="glow")


def lab_desks(m):
    """Desks full of keys in the corner, with pages of green light over them, and a lever with a red knob."""
    metal, light, dark = "#4f7f72", "#86c4ac", "#2c4c46"

    def shade(face):
        return light if face.normal.z > 0.5 else metal if face.normal.y < -0.3 or abs(face.normal.x) > 0.9 else dark

    profile = [(0, 0), (-0.3, 0), (-0.3, 0.05), (-0.36, 0.08), (-0.37, 0.2), (-0.14, 0.32), (0, 0.32)]
    with m.at(W / 2, -0.62, turn=-90):  # along the right wall
        with m.at(-0.13):
            prism(m, 1.7, profile, shade)
        with m.at(0, -0.278, 0.2505, tilt=27.5):
            for x, wide, count in ((-0.18, 0.86, 15), (0.52, 0.26, 4)):
                with m.at(x):
                    m.box(wide + 0.03, 0.165, 0.006, dark)
                    with m.at(z=0.006):
                        keys(m, wide, 0.145, count, 4, "#dcefb8")
        for x in (-0.72, -0.1, 0.62):
            with m.at(x, -0.367, 0.12):
                tag(m, 0.15)
        for s in (-1, 1):
            with m.at(s * 0.64, -0.08, 0.32):
                m.box(0.1, 0.12, 0.17, metal, bevel=0.01)
                for i, j in itertools.product(range(3), range(4)):
                    with m.at((i - 1) * 0.024, -0.0615, 0.03 + j * 0.032, tilt=90):
                        m.cyl(0.007, 0.002, dark, sides=6)
                with m.at(0, 0, 0.17):
                    m.box(0.05, 0.05, 0.016, YELLOW, material="glow", bevel=0.004)
    with m.at(2.62, 0.4, -0.002):  # and along the deck, a little lower, or the two flicker where they meet
        w = 1.16
        prism(m, w, profile, shade)
        with m.at(-0.12, -0.255, 0.262, tilt=27.5):
            for x in (-0.27, 0.02):
                with m.at(x):
                    m.box(0.2, 0.17, 0.008, dark, bevel=0.003)
                    with m.at(z=0.008):
                        keys(m, 0.17, 0.14, 4, 3, "#dcefb8")
            with m.at(-0.125, 0, 0.009):
                f.flat(m, 0.07, 0.13, "#1f6a48")
        with m.at(-0.3, -0.07, 0.32):
            m.box(0.5, 0.06, 0.02, dark)
            for k in range(8):
                with m.at(-0.21 + k * 0.06, 0, 0.0205):
                    f.flat(m, 0.04, 0.04, GREEN if k % 3 else GREEN_DARK)

    def fish():
        for k in range(3):
            scribble(m, -0.13, 0.17 - 0.03 * k, 0.2, "#0f6a3c", -0.004, seed=60 + k, high=0.01)
        shape(m, ellipse(0.09, 0.05, 18, 0.012, 0.0), "#0f6a3c", -0.004)
        shape(m, [(-0.06, 0), (-0.12, 0.045), (-0.12, -0.045)], "#0f6a3c", -0.005)
        shape(m, ellipse(0.012, 0.012, 8, 0.06, 0.012), "#6ffab0", -0.006)
        for k in range(2):
            scribble(m, -0.12, -0.11 - 0.045 * k, 0.24, "#0f6a3c", -0.004, seed=64 + k)

    def boot():
        shape(
            m, [(-0.04, 0.1), (-0.05, -0.03), (-0.05, -0.07), (0.08, -0.07), (0.08, -0.035), (0.02, -0.01), (0.015, 0.1)], "#0f6a3c", -0.004
        )
        for k in range(2):
            scribble(m, -0.1, -0.11 - 0.035 * k, 0.2, "#0f6a3c", -0.004, seed=70 + k, high=0.01)

    for x, w, h, draw in ((2.17, 0.34, 0.46, fish), (2.52, 0.28, 0.36, boot)):
        with m.at(x, 0.33, 0.36 + h / 2, turn=-5):
            light_page(m, w, h, draw)

    def cases():
        ink = "#0c5a34"
        block(m, 0.03, 0.44, 0.76, 0.14, "#178a4e", -0.003)
        with m.at(0.03, -0.006, 0.44):
            m.text("CASES", 0.085, "#c8ffe0", depth=0.0, bold=0.014, width=0.5, material="glow")
        for z in (0.26, 0.08, -0.1):
            block(m, -0.3, z, 0.17, 0.14, "#178a4e", -0.003)
        for k in range(3):
            stroke(m, [(-0.365, 0.3 - 0.035 * k), (-0.26 - 0.03 * k, 0.3 - 0.035 * k)], 0.012, "#8fffc0", -0.004)
        stroke(
            m, [(-0.37 + 0.02 * k, 0.08 + (0.04 if k % 2 else -0.03) * (0.4 + 0.6 * (k % 3))) for k in range(8)], 0.008, "#8fffc0", -0.004
        )
        for k in range(4):
            stroke(m, [(-0.36 + 0.04 * k, -0.155), (-0.36 + 0.04 * k, -0.045)], 0.005, "#8fffc0", -0.004)
            stroke(m, [(-0.37, -0.15 + 0.034 * k), (-0.23, -0.15 + 0.034 * k)], 0.005, "#8fffc0", -0.004)
        # A glass over something that has left a trail.
        with m.at(0.13, 0, 0.1):
            stroke(m, ellipse(0.13, 0.13, 26, -0.02, 0.03, 0, 359.9), 0.028, ink, -0.004)
            stroke(m, [(0.07, -0.07), (0.17, -0.17)], 0.042, ink, -0.005)
            snowflake(m, 0.085, ink, -0.004)
        for k in range(4):
            scribble(m, -0.36, -0.25 - 0.06 * k, 0.74 - 0.12 * (k % 2), ink, -0.004, seed=80 + k, high=0.018)

    with m.at(3.06, -0.62, turn=-80):
        with m.at(0, 0, 0.27):  # the strip that its light comes from
            m.box(0.96, 0.05, 0.07, dark, bevel=0.006)
            for k in range(15):
                with m.at(-0.42 + k * 0.06, 0, 0.0705):
                    f.flat(m, 0.04, 0.04, GREEN_DARK if k % 3 else GREEN)
        with m.at(0, 0, 0.345 + 0.49, scale=0.9):
            light_page(m, 0.86, 1.08, cases)

    with m.at(2.88, 0.24, 0.32, turn=-20):  # the lever
        m.box(0.2, 0.2, 0.14, metal, bevel=0.01)
        with m.at(0, 0, 0.1401):
            f.flat(m, 0.12, 0.14, "#1f2c2a")
        with m.at(0, -0.102, 0.05):
            tag(m, 0.1)
        line = [(0, 0, 0.12), (0.01, 0, 0.22), (0.06, 0, 0.25), (-0.045, 0, 0.29), (0.05, 0, 0.33), (0.0, 0, 0.36), (0, 0, 0.42)]
        m.tube(line, 0.013, "#41565a", sides=8)
        with m.at(z=0.45):
            m.ball(0.042, RED, sides=16, material="glow")
            with m.at(-0.012, -0.03, 0.018):
                m.ball(0.01, "#ffc8c0", sides=8, material="glow")


def front_corners(m):
    """Low walls across both corners in front, with glass along their slanted top and lights in their front. Behind the right one is a
    pit with what has been dug up."""
    for s in (-1, 1):
        a, b = ((-3.2, -1.515), (-2.5, -2.115)) if s < 0 else ((2.5, -2.115), (3.2, -1.515))
        (x, y, _), turn = along(a, b)
        long = math.dist(a, b)
        with m.at(x, y, turn=turn):  # facing the viewer
            prism(m, long - 0.02, [(0.1, 0), (-0.09, 0), (-0.09, 0.13), (0.06, 0.215), (0.1, 0.215)],
                  lambda face: METAL_DARK if face.normal.z < 0.3 else METAL)  # fmt: skip
            for t in (-1, 1):
                with m.at(t * long / 4):
                    with m.at(0, -0.018, 0.1755, tilt=29.5):
                        m.box(long / 2 - 0.05, 0.145, 0.01, "#2f9fb4", material="glow")
                        with m.at(z=0.0105):
                            m.sheet(
                                [[(px, py, 0) for px in (-long / 4 + 0.04, long / 4 - 0.04)] for py in (-0.062, 0.062)],
                                "#46c8d8",
                                material="glow",
                            )
                            for px, wide in ((-0.12, 0.07), (-0.02, 0.02)):
                                m.sheet(
                                    [[(px + 0.05 * (py > 0) + dx, py, 0.001) for dx in (0, wide)] for py in (-0.062, 0.062)],
                                    "#a4f2f6",
                                    material="glow",
                                )
                    with m.at(0, -0.096, 0.05):
                        tag(m, 0.14)
            for t in (-1, 0, 1):
                with m.at(t * (long / 2 - 0.02)):
                    prism(m, 0.045, [(0.11, 0), (-0.105, 0), (-0.105, 0.14), (0.055, 0.24), (0.11, 0.24)], LIP)
    # The pit, in a frame that lies on the floor around it, with stones, broken boards and bones in it.
    corners = [Vector(p) for p in DUG_UP]
    lying(m, DUG_UP, 0.006, "#2f86b0")
    walls = inset(DUG_UP, 0.003)  # before the edge of the floor around it
    for a, b in itertools.pairwise([*walls, walls[0]]):
        m.sheet([[(*p, z) for p in (b, a)] for z in (0, PLATE)], "#3f9fc4")
        m.tube([(*a, PLATE + 0.012), (*b, PLATE + 0.012)], 0.018, LIP_LIGHT, sides=8)
        with m.at(*a, PLATE + 0.012):
            m.ball(0.018, LIP_LIGHT, sides=8)
    luck = Random(6)
    low, wide, far = corners[0], corners[1] - corners[0], corners[2] - corners[1]
    for k in range(24):
        x, y = low + wide * luck.uniform(0.3, 0.8) + far * (0.06 + 0.86 * k / 23)
        size = luck.uniform(0.03, 0.055)
        with m.at(x, y, 0, turn=luck.uniform(0, 360), tilt=luck.uniform(-14, 14)):
            if k % 3 == 1:
                with m.at(z=0.03 + size * 0.5, lean=luck.uniform(-24, 24)):
                    m.box(0.17, 0.035, 0.014, luck.choice(("#665c50", "#564e46", "#766858")), bevel=0.003)
            else:
                m.lathe(
                    [(size, 0), (size * 1.1, size * 0.5), (size * 0.6, size * 1.1), (0, size * 1.2)],
                    luck.choice(("#5f767a", "#76898c", "#4c5e62")),
                    sides=6,
                    smooth=False,
                )
    for x, y, turn in ((2.36, -2.0, 24), (2.76, -1.66, 70)):  # bones
        with m.at(x, y, 0.085, turn=turn):
            m.tube([(-0.05, 0, 0), (0.05, 0, 0)], 0.011, "#e9efe6", sides=8)
            for px, py in itertools.product((-0.056, 0.056), (-0.012, 0.012)):
                with m.at(px, py):
                    m.ball(0.015, "#e9efe6", sides=8)


def ways(m):
    lift_x, lift_y = LIFT_AT
    m.aisle((lift_x, lift_y, 0.045), (lift_x, lift_y, LIFT), (lift_x, 0.66, HIGH), (1.842, 0.657, HIGH), (1.532, 0.472, DECK), (1.2, -0.03, DECK), (0, -0.13, DECK), (0, -1.06), (0, -1.45), (-0.5, -1.45))  # fmt: skip
    m.stairs("left", (-1.15, -0.03, DECK), (-1.49, 0.54, DECK), (-1.885, 0.777, HIGH), (-2.05, 0.95, HIGH))
    for side, s in (("left", -1), ("right", 1)):  # before the chairs at the table, and in between them
        for k, y in enumerate((0.06, 0.585, 1.135)):
            m.side_way(f"{side}{'abc'[k]}", (s * 1.12, 0.06, DECK), *([(s * 1.12, y, DECK)] if k else []), (s * 0.74, y, DECK))
    m.side_way("lab", (0.75, -1.02), (1.1, -0.66), (1.4, -0.619), (1.52, -0.602, PLATE), (2.12, -0.52, PLATE), (2.5, -0.42, PLATE))
    m.side_way("bench", (0.45, -1.62), (0.72, -2.03), (0.92, -2.03), (1.04, -2.03, PLATE), (1.7, -2.03, PLATE))
    m.way_to("phoneOffice", lift_x, lift_y - 0.35, 1.1)


def lights(m):
    """What the bars, the pages of light and the screens throw on the floor and on what stands near them."""
    for x, y, z, color, strength, reach in (
        (-2.85, -0.42, 0.35, BAR, 0.55, 0.8),
        (-2.06, -0.38, 0.35, BAR, 0.55, 0.8),
        (2.86, -0.62, 0.8, GREEN, 0.9, 1.15),
        (2.34, 0.2, 0.6, GREEN, 0.6, 0.75),
        (0, 1.8, 0.95, TEAL, 0.45, 1.3),
        (-2.6, 1.3, 1.1, "#ffdf6a", 0.45, 1.0),
        (-2.0, 1.85, 1.1, "#ff6a5a", 0.5, 0.95),
    ):
        m.lamp(x, y, z, color, strength=strength, reach=reach)


def build(m):
    m.is_glass_clear = True
    shell(m)
    floors(m)
    front_steps(m)
    side_steps(m)
    middle(m)
    stations(m)
    for x, y, turn in ((-2.35, 1.08, 244), (-2.0, 1.6, 180)):
        m.spot("tinker", x, y, HIGH, turn=turn)
    waterfalls(m)
    with m.at(1.73, 1.97, SPRING, turn=-24):  # clear of the loudspeaker, its water of the lift
        spring(m)
    lift(m)
    cell(m)
    with m.at(-2.6, 0.59, HIGH, turn=24):
        watcher(m)
    with m.at(z=PLATE):
        guard_place(m)
    with m.at(1.52, -1.27, PLATE, turn=12):
        bench_table(m)
        for x in (-0.22, 0.28):
            m.spot("experiment", x, -0.42, turn=180)
    with m.at(z=PLATE):
        lab_desks(m)
    with m.at(2.5, -0.8, PLATE, turn=90):
        m.spot("work", 0, 0, f.SEAT)
        m.lathe(
            [(0.115, 0), (0.115, 0.008), (0.1, 0.018), (0.035, 0.026), (0.022, 0.05), (0.022, f.SEAT - 0.04), (0, f.SEAT - 0.04)],
            "#9fb6be",
            sides=24,
        )
        with m.at(z=f.SEAT - 0.045):
            pad(m, 0.26, 0.25, 0.05, 0.045, "#3f8a74", lambda x, y, high: (x, y, high))
        with m.at(0, 0.14, f.SEAT + 0.13, tilt=-10):
            pad(m, 0.24, 0.2, 0.05, 0.036, "#357a66", lambda x, y, high: (x, 0.036 - high - 0.03 * (x / 0.12) ** 2, y))
    m.spot("tinker", 2.42, -0.14, PLATE, turn=180)
    front_corners(m)
    lights(m)
    with m.at(-0.5, -1.78):
        d.chat(m)
    m.spot("gadget", 0.42, -1.32)
    ways(m)
