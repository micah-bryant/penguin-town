"""A grand lobby in olive green, wood and gold: a fountain with a pet that spouts water, the reception and the coat check at the back, the
lift, the front of the pet shop, and behind curved rails a small cafe and a corner where pets sleep."""

import itertools
import math
from random import Random

import cafe as c
import decor as d
import furniture as f
import plants
import study as st
from drawn import grain, grained
from furniture import SEAT, TABLE, D, H, W
from lib import curve
from rough import mixed, patchy, trunk
from shapes import bent, ellipse, lying, patch, plaster, swept
from stagecraft import grid, lit

from models import pet

OLIVE, OLIVE_DARK, OLIVE_LIGHT = "#74843a", "#56682e", "#c3bb58"
WOOD, WOOD_DARK, WOOD_LIGHT = "#ae6a2c", "#7c4520", "#cf8d48"
RAIL, POST = "#bd7029", "#95613c"
BROWN, BROWN_DARK = "#8e5a3a", "#5f3a28"
GOLD, GOLD_LIGHT, GOLD_DARK = "#d8a928", "#f2d468", "#9c741c"
PALE_GOLD, PALE_LIGHT, PALE_DARK = "#dcba42", "#f3df84", "#a5842c"
CARPET, CARPET_DARK, CARPET_EDGE = "#728a38", "#5c722c", "#8fa84c"
SAND, SAND_LIGHT = "#b9ae68", "#cbc27e"
BLUE, BLUE_DARK = "#5a96ab", "#37606e"
SOFA, SOFA_DARK, SOFA_LIGHT = "#5788a0", "#3c6478", "#76a6ba"
STONE, STONE_DARK = "#a9a5b4", "#77728a"
MAT = "#5a5f78"
GLOW = "#fff0a0"
LEAVES = ("#2b5241", "#6ea886")
RAINBOW = ("#9fc4f6", "#5fd4e8", "#5fe0c0", "#8be36a", "#ffdf4a", "#ff9a2e", "#ee3f2e")
"""From the bottom of the pet in the fountain to its hair."""

BACK, LEFT = D / 2, -W / 2
DOOR = 0.4, 0.98, 1.4
"""Half of how wide the front door is, and how high at its sides and in its middle. src/render/hotel.ts opens its leaves."""
LIFT, LIFT_HALF, LIFT_HIGH = 0.6, 0.4, 1.16
"""The lift in the left wall: its middle, half of how wide it opens, and how high."""
SHOP = 0.74
"""The middle of the front of the pet shop, in the right wall."""
COLUMN = {"x": 1.04, "y": 1.84, "r": 0.15}
CYPRESS = {"x": 0.7, "y": 2.02, "w": 0.3, "h": 1.02, "up": 0.12}
"""The trees by the door: where they stand, how wide and high they are, and how high they stand in their pots."""
FOUNTAIN = {"y": 0.05, "r": 0.9, "rim": 0.2, "water": 0.07, "stand": 0.21, "back": 0.09, "pet": 2.6}
"""Its middle, how far out and how high its rim is, how high the water and the pet stand, how far behind the middle that is and how large."""
RAIL_LINE = (
    (1.63, -0.19),
    (1.58, -0.32),
    (1.49, -0.62),
    (1.4, -0.98),
    (1.3, -1.4),
    (1.29, -1.72),
    (1.38, -1.95),
    (1.58, -2.09),
    (1.85, -2.14),
)
"""The line of the rail around either corner in front, on the right."""


def corner_floor(s):
    """The outline of the floor behind a rail, on the left (-1) or on the right (1)."""
    line = [(x, y) for x, y, _ in curve([(*p, 0) for p in RAIL_LINE], 25)]
    whole = [(3.2, -0.19), *line, (1.9, -2.2), (3.2, -2.2)]
    return whole if s > 0 else [(-x, y) for x, y in reversed(whole)]


def clipped(shape, window):
    """What is left of an outline inside a convex one. Both go counterclockwise."""
    for (ax, ay), (bx, by) in zip(window, [*window[1:], window[0]]):

        def side(p, ax=ax, ay=ay, bx=bx, by=by):
            return (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)

        result = []
        for p, q in zip(shape, [*shape[1:], *shape[:1]]):
            here, there = side(p), side(q)
            if here >= 0:
                result.append(p)
            if here * there < 0:
                t = here / (here - there)
                result.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        shape = result
    return shape


# --- the room itself ---


def paint(lamps):
    """Olive green, a little uneven, and lighter around the lamps."""

    def color(x, z):
        return lit(mixed(OLIVE, OLIVE_DARK, 1.1 * patchy(x, z, 0.8, 3) - 0.15), x, z, [(at, up, OLIVE_LIGHT, r) for at, up, r in lamps])

    return color


RECTANGLE = ((-1, -1), (1, -1), (1, 1), (-1, 1))


def panels(m, x1, x2):
    """Yellow panels along the foot of a wall that faces -Y, between a skirting and a rail."""
    w = x2 - x1
    with m.at((x1 + x2) / 2):
        with m.at(0, -0.008, 0.1):
            m.box(w, 0.016, 0.34, "#7d6724")
        st.moulding(m, w, 0, 0.11, BROWN, 0.035)
        st.moulding(m, w, 0.1, 0.018, mixed(BROWN, "#ffd8a0", 0.25), 0.042)
        st.moulding(m, w, 0.43, 0.075, BROWN, 0.045)
        st.moulding(m, w, 0.495, 0.02, mixed(BROWN, "#ffd8a0", 0.3), 0.06)
        count = max(1, round(w / 0.21))
        for k in range(count):
            with m.at((k + 0.5) * w / count - w / 2, -0.011, 0.275):
                x, z = w / count / 2 - 0.011, 0.14
                rings = [[(sx * (x - e), y, sz * (z - e)) for sx, sz in RECTANGLE] for y, e in ((0, 0), (-0.008, 0), (-0.014, 0.006))]
                m.loft(rings, mixed("#a8923a", "#c4b050", 0.5 + 0.5 * math.sin(k * 2.3)), open_ends=(True, False))


def cornice(m, w, blossoms=0):
    """Of orange wood along the top of a wall that faces -Y, with flowers carved in it."""
    profile = [(0, 1.62), (-0.035, 1.62), (-0.05, 1.645), (-0.035, 1.67), (-0.045, 1.79), (-0.1, 1.83), (-0.115, H - 0.01), (0, H - 0.01)]
    f.strip(
        m, w, profile[::-1], lambda face: WOOD_LIGHT if face.normal.z > 0.3 else WOOD if face.calc_center_median().z > 1.66 else WOOD_DARK
    )
    for k in range(blossoms):
        with m.at((k + 0.5) * w / blossoms - w / 2, -0.041, 1.735):
            blossom(m, 0.052, WOOD_DARK, WOOD)


def blossom(m, r, color, middle, thick=0.008):
    """Our own emblem all over the hotel: a flower with five petals on something that faces -Y."""
    outline = [
        (r * (0.72 + 0.3 * math.sin(5 * a + 0.5)) * math.cos(a), r * (0.72 + 0.3 * math.sin(5 * a + 0.5)) * math.sin(a))
        for a in (math.tau * k / 30 for k in range(30))
    ]
    patch(m, outline, color, thick=thick)
    patch(m, ellipse(r * 0.26, r * 0.26, 10), middle, y=-thick, thick=thick * 0.6)


def arch(half, side, top, grow=0.0):
    """The outline of a pointed arch over the origin, from its right foot over the top to its left foot."""
    right = [
        (half + grow, 0),
        (half + grow, side),
        (half * 0.78 + grow * 0.8, side + (top - side) * 0.42),
        (half * 0.42 + grow * 0.5, side + (top - side) * 0.78 + grow * 0.5),
        (0, top + grow),
    ]
    return [*right, *((-x, z) for x, z in right[-2::-1])]


def walls(m):
    half, side, top = DOOR
    f.walls(m, OLIVE, BROWN, door=(0.0, 2 * half, top), skirting=0.004, gap=(LIFT - LIFT_HALF, LIFT + LIFT_HALF, 0, LIFT_HIGH), beyond=0.6)
    door = (-half, half, 0, top)
    with m.at(0, BACK):
        m.wall_at = m.here().y - 0.004 * 1.55
        color = paint([(x, 1.5, 0.42) for x in (-2.78, -1.42, 1.42, 2.78)] + [(0, 1.5, 0.45)])
        plaster(m, LEFT, W / 2, 0, H, color, (door,), 0.17)
        m.sheet(
            [[(k * W / 16, -0.007, z) for k in range(-8, 9)] for z in (1.5, 1.63)],
            lambda p: lit("#3c6c66", p.x, p.z, [(x, 1.5, "#a8b070", 0.4) for x in (-2.78, -1.42, 1.42, 2.78)]),
            blend=True,
        )
        st.moulding(m, W, 1.485, 0.025, WOOD_DARK, 0.022)
        cornice(m, W)
        for s in (-1, 1):
            panels(m, *sorted((s * (half + 0.12), s * W / 2)))
            # Wood fills what is above the opening beside the point of the door.
            points = arch(half, side, top)
            corner = [(half + 0.09, side - 0.02), (half + 0.09, top + 0.13), (0, top + 0.13), *points[4:1:-1]]
            with m.at(0, -0.058):
                m.slab([(s * x, z) for x, z in corner][::s], 0.1, "#74482e")
                with m.at(s * 0.385, 0, top + 0.01):
                    blossom(m, 0.075, WOOD, GOLD, 0.012)
        st.moulding(m, 2 * half + 0.24, top + 0.12, 0.04, BROWN, 0.09)
        jambs(m, half, side + 0.14, BROWN)
        with m.at(0, 0.04, -0.002):  # a sill below the leaves
            m.box(2 * half, 0.08, 0.01, GOLD_DARK)
        frame = [(arch(half, side, top, a), y) for a, y in ((0.005, -0.075), (0.045, -0.085), (0.1, -0.06), (0.115, 0.0))]
        m.sheet(
            [[(x, y, z) for x, z in line[::-1]] for line, y in frame],
            lambda face: mixed(BROWN, "#e8b088", 0.25) if face.normal.z > 0.5 else BROWN,
        )
    for s, lamps, opening in (
        (-1, ((1.45, 1.3, 0.4), (-0.75, 1.3, 0.45)), (LIFT - LIFT_HALF, LIFT + LIFT_HALF, 0, LIFT_HIGH)),
        (1, ((-1.75, 1.3, 0.4), (0.45, 1.3, 0.45)), None),
    ):
        with m.at(s * W / 2, turn=-90 * s):
            plaster(m, -BACK, BACK, 0, H, paint(lamps), (opening,) if opening else (), 0.17)
            cornice(m, D, 13)
            for span in ((-BACK, LIFT - 0.56), (LIFT + 0.56, BACK)) if s < 0 else ((-BACK, -SHOP - 0.6), (-SHOP + 0.6, BACK)):
                panels(m, *span)
    f.edging(m, WOOD_LIGHT, WOOD, GOLD)
    # Grain on the wood where the room is cut open.
    out, top = f.WALL_THICK / 2, H + 0.0825
    for x, y, z, turn, long, wide in (
        (0, -BACK - 0.045, 0.05, 0, W, 0.06),
        (0, BACK + out, top, 0, W, 0.13),
        (LEFT - out, 0, top, 90, D, 0.13),
        (-LEFT + out, 0, top, 90, D, 0.13),
    ):
        with m.at(x, y, z, turn=turn):
            for k in range(4):
                with m.at((k - 1.5) * long / 4):
                    grained(m, long / 4, wide, WOOD_LIGHT, k + turn, 2, k % 2)


def jambs(m, half, high, color):
    """Lines the sides of an opening in a wall that faces -Y with something else than its paint."""
    for s in (-1, 1):
        x = s * (half - 0.003)
        m.sheet([[(x, y, z) for y in (-0.01, f.WALL_THICK)][::-s] for z in (0, high)], color)


def flooring(m):
    """Sand-colored stone, with boards behind both desks."""
    f.floor(m, (SAND,), tile=W)
    m.sheet(
        [[(x, y, 0) for x, y in row] for row in grid(LEFT, W / 2, -BACK, BACK, 0.2)],
        lambda p: mixed(SAND, SAND_LIGHT, 1.3 * patchy(p.x, p.y, 0.9, 1) - 0.1),
        blend=True,
    )
    for s in (-1, 1):
        for k in range(6):
            x1, x2 = sorted((s * 1.42, s * 3.2))
            y = 1.5 + k * 0.118
            lying(m, [(x1, y), (x2, y), (x2, y + 0.112), (x1, y + 0.112)], 0.004, ("#957f48", "#a18a50", "#8a7441")[(k * 2 + s) % 3])
            for i in range(3):
                start = x1 + 0.2 + 0.5 * i + 0.13 * math.sin(k * 3 + i)
                grain(m, [(start + 0.045 * j, y + 0.055 + 0.012 * math.sin(j + k), 0.006) for j in range(8)], "#957f48")


def carpet(m):
    """Round, with a strip to the door that widens at its end, and a pattern of small flowers and dots."""
    rail = [(x, y) for x, y, _ in curve([(*p, 0) for p in RAIL_LINE], 25)]

    def inside(x, y):
        """Where a point of its edge goes, which ends at the rails of the corners in front."""
        beside = next((a + (c - a) * (b - y) / (b - e) for (a, b), (c, e) in itertools.pairwise(rail) if e <= y <= b), 9)
        return math.copysign(min(abs(x), beside), x), y

    ring = [inside(*p) for p in ellipse(1.65, 1.52, 120, 0, -0.06)]
    strip = [(-0.36, 1.2), (0.36, 1.2), (0.36, 1.92), (0.43, 2.08), (0.43, 2.2), (-0.43, 2.2), (-0.43, 2.08), (-0.36, 1.92)]

    def grown(by, z):
        return [(*inside(x * (1 + by / 1.6), (y + 0.06) * (1 + by / 1.4) - 0.06), z) for x, y in [*ring, ring[0]]]

    for grow, z, color in ((0.035, 0.008, CARPET_DARK), (0.018, 0.011, CARPET_EDGE), (0.0, 0.0125, CARPET)):
        if grow:  # only its edge, as what lies hidden under the next would darken that in spots
            m.sheet([grown(grow, 0), grown(grow, z), grown(grow - 0.03, z)], color)
        else:
            lying(m, ring, z, color)
        lying(m, [(x + math.copysign(grow, x), y) for x, y in strip], z + 0.0006, color)
    marks = []
    for i, j in itertools.product(range(-9, 10), range(-9, 15)):
        x, y = (i + 0.5 * (j % 2)) * 0.2, j * 0.155
        is_round = (x / 1.57) ** 2 + ((y + 0.06) / 1.43) ** 2 < 1
        if (
            not (is_round or (abs(x) < 0.31 and 1 < y < 2.17))
            or math.hypot(x, y - FOUNTAIN["y"]) < 1.03
            or abs(inside(x * 1.05, y)[0]) < abs(x)
        ):
            continue
        petals = (0, 2.1, -2.1) if (i + j) % 3 else (0,)
        for a in petals:
            at_x, at_y = x + 0.03 * math.sin(a) * (len(petals) > 1), y + 0.027 * math.cos(a) * (len(petals) > 1)
            marks.append(([(px, py, 0.0145) for px, py in ellipse(0.0145, 0.0135, 7, at_x, at_y)], CARPET_DARK))
    m.flakes(marks)


def column(m):
    """Carved wood: a round foot in steps, a grained trunk, and a capital with fruit and leaves."""
    r = COLUMN["r"]

    def tone(p):
        return mixed(WOOD_DARK, WOOD_LIGHT, 0.35 + 0.65 * math.sin(p.z * 23) ** 2)

    m.lathe(
        [
            (r * 1.62, 0),
            (r * 1.66, 0.02),
            (r * 1.66, 0.1),
            (r * 1.56, 0.13),
            (r * 1.4, 0.135),
            (r * 1.4, 0.18),
            (r * 1.28, 0.21),
            (r, 0.215),
        ],
        tone,
        sides=26,
        blend=True,
    )
    with m.at(z=0.2):
        trunk(m, 1.24, r, "#94713f", 3, knots=0, lines=9)
    with m.at(z=1.4):
        profile = [
            (r * 1.05, 0),
            (r * 1.3, 0.015),
            (r * 1.3, 0.05),
            (r * 1.1, 0.07),
            (r * 1.16, 0.2),
            (r * 1.5, 0.24),
            (r * 1.52, 0.29),
            (r * 1.4, 0.31),
            (r * 1.62, 0.36),
            (r * 1.66, 0.45),
            (r * 1.34, 0.455),
            (r * 1.28, 0.44),
            (r * 0.7, 0.44),
            (0, 0.44),
        ]
        m.lathe(profile, tone, sides=26, blend=True)
        for k in range(8):
            with m.at(turn=k * 45 + 22), m.at(0, -r * 1.2, 0.13):
                if k % 2:
                    m.ball(0.056, "#c98a45", scale=(0.9, 0.6, 1.15), sides=10)
                    for lean in (-38, 0, 38):
                        with m.at(0, -0.01, 0.045, lean=lean):
                            m.cyl(0.014, 0.05, "#a8682c", top=0.002, sides=5)
                else:
                    blossom(m, 0.076, "#94561f", WOOD_LIGHT, 0.024)


def chandelier(m):
    """Strings of glass beads from a crown on a golden arm above the door, with drops below."""
    beads = "#f4f6ff", "#c9cff6"

    def facet(face):
        return ("#ffffff", "#d3daff", "#b4bdf2")[round(3 * math.atan2(face.normal.y, face.normal.x)) % 3]

    m.tube(bent([(0, 0.42, 0.32), (0, 0.0, 0.34), (0, 0.0, 0.24)], 0.06, 4), 0.014, GOLD, sides=8)
    with m.at(z=0.22):
        m.lathe([(0.03, 0.04), (0.055, 0.02), (0.05, 0), (0, -0.01)][::-1], GOLD_LIGHT, sides=14)
    for r, z, count, size in ((0.29, 0.0, 8, 0.05), (0.15, -0.085, 5, 0.042)):
        m.tube([(r * math.cos(a), r * math.sin(a), z + 0.05) for a in (math.tau * k / 24 for k in range(25))], 0.009, GOLD_LIGHT, sides=6)
        for k in range(count):
            a, b = (math.tau * (k + n) / count for n in (0, 1))
            for n in range(4):  # a string from the crown, and one from this drop to the next
                t = n / 4
                for x, y, up in (
                    (r * t * math.cos(a), r * t * math.sin(a), 0.22 - (0.17 + z * -1) * t - 0.05 * math.sin(math.pi * t)),
                    (r * math.cos(a + (b - a) * t), r * math.sin(a + (b - a) * t), z + 0.05 - 0.055 * math.sin(math.pi * t)),
                ):
                    with m.at(x, y, up):
                        c.berry(m, 0.015, beads[n % 2])
            with m.at(r * math.cos(a), r * math.sin(a), z):
                m.lathe(
                    [(0, -size * 1.1), (size * 0.62, -size * 0.35), (size * 0.5, size * 0.4), (0, size * 0.9)], facet, sides=8, smooth=False
                )
                with m.at(z=size * 0.9):
                    m.cyl(size * 0.3, 0.02, GOLD_LIGHT, sides=6)
    with m.at(z=-0.14):
        m.lathe([(0, -0.09), (0.06, -0.025), (0.048, 0.035), (0, 0.07)], facet, sides=8, smooth=False)
    m.lamp(z=-0.05, color="#ffe8bc", strength=0.8, reach=1.5)


def entrance(m):
    """The columns, the trees and the chandelier around the door, whose leaves are pieces that the game turns."""
    half, side, top = DOOR
    for s in (-1, 1):
        with m.at(s * COLUMN["x"], COLUMN["y"]):
            column(m)
        with m.at(s * CYPRESS["x"], CYPRESS["y"]):
            plants.pot(m, 0.088, "#7a4648")
            with m.at(z=CYPRESS["up"]):
                plants.cypress(m, CYPRESS["w"], CYPRESS["h"], LEAVES, seed=s)
        with m.at(s * (half + 0.004), BACK + 0.035), m.piece(f"door{'Left' if s < 0 else 'Right'}"):
            leaf(m, -s, half + 0.002, side + 0.01, top + 0.015)
    with m.at(0, BACK - 0.43, 1.52):
        chandelier(m)


def leaf(m, s, wide, side, top):
    """Half of the door, from its hinge at the origin toward `s`: blue glass in gold, with half of a golden flower and a ring."""

    def half(low, inner, outer, less):
        """A part of the arch, from one distance from the hinge to another."""

        def up(x):
            points = [(0, side), (wide * 0.22, side + (top - side) * 0.42), (wide * 0.58, side + (top - side) * 0.78), (wide, top)]
            for (ax, az), (bx, bz) in itertools.pairwise(points):
                if ax <= x <= bx:
                    return az + (bz - az) * (x - ax) / (bx - ax) - less
            return top - less

        across = [inner + (outer - inner) * k / 6 for k in range(7)]
        return [(s * x, z) for x, z in [(inner, low), (outer, low), *((x, up(x)) for x in reversed(across))]][::s]

    m.slab(half(0.01, 0, wide, 0), 0.036, GOLD, back_face=True)
    for y, thick in ((-0.006, 0.006), (0.036, 0.006)):
        with m.at(y=y):
            m.slab(half(0.085, 0.05, wide - 0.05, 0.075), thick, GOLD_DARK, back_face=True)
    with m.at(y=-0.009):
        glass = half(0.1, 0.064, wide - 0.062, 0.095)
        m.slab(glass, 0.054, "#74c8e6", material="glow", back_face=True)
        for x, w in ((0.1, 0.05), (0.19, 0.022)):
            patch(
                m,
                [(s * x + (a if s > 0 else a - w - 0.06), z) for a, z in ((0, 0.62), (w, 0.62), (w + 0.06, 0.98), (0.06, 0.98))],
                "#b4e6f6",
                thick=0.002,
                material="glow",
            )
    with m.at(s * wide, 0, 0.5):  # half of the flower over a ring, by which the door is pulled
        for k, a in enumerate((2, 38, 72)):
            c0, s0 = math.cos(math.radians(a)), math.sin(math.radians(a))
            for size, color, y in ((1.0, GOLD_DARK, -0.01), (0.84, (GOLD, GOLD_LIGHT, GOLD)[k], -0.022)):
                petal = [(0.135 + 0.095 * size * u, 0.056 * size * v) for u, v in ellipse(1, 1, 14)]
                shape = [(-s * max(0, u * c0 - v * s0), 0.03 + u * s0 + v * c0) for u, v in petal]
                patch(m, shape[::-s], color, y=y - 0.002 * (k % 2), thick=0.014)
        turns = [math.radians(-90 + 180 * k / 14) for k in range(15)]
        rows = [
            [(-s * r * math.cos(a), y, r * 0.86 * math.sin(a) - 0.02) for a in turns]
            for r, y in ((0.085, -0.01), (0.092, -0.045), (0.15, -0.047), (0.165, -0.01))
        ]
        m.sheet(rows if s > 0 else [row[::-1] for row in rows], lambda face: GOLD_LIGHT if face.normal.y < -0.8 else GOLD_DARK)


# --- signs ---


def round_lamp(m):
    """A glowing ball that hangs from a golden hook on a wall facing -Y."""
    m.box(0.05, 0.025, 0.17, GOLD, bevel=0.008)
    m.tube(bent([(0, -0.02, 0.13), (0, -0.06, 0.24), (0, -0.23, 0.24), (0, -0.23, 0.16)], 0.05, 4), 0.014, GOLD_LIGHT, sides=8)
    with m.at(0, -0.23, 0.11):
        m.lathe([(0.055, 0), (0.066, 0.012), (0.06, 0.035), (0.03, 0.05), (0, 0.052)], GOLD, sides=16)
        with m.at(z=-0.045):
            m.ball(0.078, GLOW, sides=18, material="glow")
            with m.at(-0.02, -0.05, 0.03):
                m.ball(0.028, "#fffbe0", sides=8, material="glow")
            m.lamp(color="#ffe29a", strength=0.9, reach=0.9)


def key(m, size, color):
    """A large key on something that faces -Y: the emblem of the reception."""
    m.tube(
        [(size * 0.27 * math.cos(a), 0, size * (0.62 + 0.27 * math.sin(a))) for a in (math.tau * k / 14 for k in range(15))],
        size * 0.1,
        color,
        sides=8,
    )
    m.tube([(0, 0, size * 0.36), (0, 0, -size * 0.6)], size * 0.1, color, sides=8)
    for z in (-0.3, -0.52):
        m.tube([(0, 0, size * z), (size * 0.3, 0, size * z)], size * 0.085, color, sides=6)


def hanger(m, size, color):
    """The emblem of the coat check."""
    m.tube(
        [
            (size * x, 0, size * z)
            for x, z in ((0, 0.18), (-0.85, -0.32), (0.85, -0.32), (0, 0.18), (0, 0.4), (0.16, 0.55), (0.04, 0.72), (-0.12, 0.6))
        ],
        size * 0.1,
        color,
        sides=8,
    )


def big_sign(m, text, emblem):
    """A broad board on a wall that faces -Y, curved toward the viewer, with a round top, raised letters and a lamp at either end."""
    half, high = 0.76, 0.3

    def place(x, z, out=0.0):
        t = x / half
        return x, -0.225 + 0.09 * t * t - out, z - 0.05 * (1 - t * t)

    line = [(half - 0.02) * (2 * k / 14 - 1) for k in range(15)]
    sides = [(half, 0.02), (half, high - 0.02)], [(-half, high - 0.02), (-half, 0.02)]
    edge = [*((x, 0) for x in line), *sides[0], *((x, high) for x in line[::-1]), *sides[1]]
    edge = [*edge[24:], *edge[:24]]  # so that the ends of the frame meet behind the round top
    m.sheet(
        [[place(half * (k / 12 - 1), high * row / 5) for k in range(25)] for row in range(6)],
        lambda p: lit("#a0934a", p.x, p.z, [(s * half, high, "#e0d27c", 0.3) for s in (-1, 1)]),
        blend=True,
    )
    m.tube([place(x, z, 0.005) for x, z in [*edge, edge[0]]], 0.036, BROWN, sides=10)
    m.tube([place(x * 0.95, 0.028 + z * 0.81, 0.012) for x, z in [*edge, edge[0]]], 0.009, mixed(BROWN, "#ffd0a0", 0.35), sides=6)
    top = [(0.2 * math.cos(a), 0.185 * math.sin(a)) for a in (math.pi * k / 14 for k in range(15))]
    with m.at(0, -0.24, high - 0.045):
        patch(m, top, BROWN_DARK, thick=0.02)
        m.tube([(x, -0.02, z) for x, z in top], 0.028, mixed(BROWN, "#ffd0a0", 0.12), sides=10)
        with m.at(0, -0.035, 0.08):
            emblem(m, 0.085, WOOD_LIGHT)
    wide = [{"I": 0.52, "E": 0.9, "P": 0.92, "S": 0.95, "R": 1.0}.get(letter, 1.13) for letter in text]
    pitch = min(0.19, 1.28 / sum(wide))
    size = 0.15 if len(text) > 6 else 0.185
    for k, letter in enumerate(text):
        x = (sum(wide[:k]) + wide[k] / 2 - sum(wide) / 2) * pitch
        px, py, pz = place(x, high * 0.52 + 0.012 * math.sin(k * 2.2))
        with m.at(px, py - 0.004, pz, turn=math.degrees(0.18 * x / half / half), lean=4 * math.sin(k * 2.9)):
            m.text(letter, size, "#3e4a20", depth=0.012, bold=0.075)
            with m.at(0, -0.014, 0.004):
                m.text(letter, size - 0.01, "#8fae58", depth=0.02, bold=0.03)
    for s in (-1, 1):
        with m.at(s * (half - 0.08), 0, high - 0.03):
            round_lamp(m)


# --- behind the desks ---


def bell(m):
    m.lathe([(0.05, 0), (0.052, 0.008), (0.04, 0.012), (0, 0.012)], "#4a4c54", sides=16)
    with m.at(z=0.012):
        m.lathe([(0.042, 0), (0.038, 0.018), (0.02, 0.034), (0, 0.036)], "#c8ccd4", sides=16)
        with m.at(z=0.036):
            m.cyl(0.007, 0.014, "#8a8f98", sides=8)


def curved_desk(m, x):
    """Blue below a wide wooden top, bent toward the guests."""
    line = [(x + 0.69 * t, 1.29 + 0.17 * t * t) for t in (2 * k / 14 - 1 for k in range(15))]
    c.counter_along(m, line, 0.27, WOOD, BLUE, plinth=BLUE_DARK, ribs=9)
    for (ax, ay), (bx, by) in list(itertools.pairwise(line))[1::2]:  # the seams of its front
        with m.at((ax + bx) / 2, (ay + by) / 2, turn=math.degrees(math.atan2(by - ay, bx - ax))), m.at(0, -0.118, 0.045):
            m.box(0.01, 0.01, 0.23, mixed(BLUE, "#10181c", 0.28))
    for s in (-1, 1):
        with m.at(*line[0 if s < 0 else -1], turn=s * math.degrees(math.atan(0.34 / 0.69))):
            counter_end(m, s)


def counter_end(m, s):
    """Closes a counter along X at its right (1) or left (-1) end, under its top."""
    with m.at(s * 0.004, 0, 0.045):
        m.box(0.014, 0.236, 0.263, mixed(BLUE, "#ffffff", 0.06))
        with m.at(z=0.263):
            m.box(0.016, 0.32, 0.051, mixed(WOOD, "#1a0c10", 0.3))


def armchair(m):
    """Carved wood around teal cushions, facing -Y."""
    teal, wood = "#5b9f98", "#b3763c"
    for sx, sy in itertools.product((-1, 1), (-1, 1)):
        with m.at(sx * 0.15, sy * 0.13):
            m.cyl(0.018, 0.17, wood, sides=8, smooth=True)
    with m.at(z=0.12):
        m.box(0.35, 0.3, 0.05, wood, bevel=0.012)
        with m.at(0, -0.01, 0.045):
            st.padded(m, 0.28, 0.25, 0.06, teal, 1, coarse=1.6)
    with m.at(0, 0.14, 0.2, tilt=-7):
        m.box(0.35, 0.045, 0.36, wood, bevel=0.016)
        with m.at(0, -0.024, 0.045), m.at(z=0.135, tilt=90):
            st.padded(m, 0.25, 0.27, 0.035, teal, 2, coarse=1.6)
        for k in range(5):
            with m.at((k - 2) * 0.07, 0, 0.34 + 0.03 * (1 - abs(k - 2) / 2)):
                m.ball(0.045, wood, scale=(1, 0.5, 1), sides=9)
    for s in (-1, 1):
        m.tube(bent([(s * 0.17, 0.13, 0.33), (s * 0.18, -0.14, 0.32), (s * 0.17, -0.14, 0.14)], 0.05, 4), 0.02, wood, sides=8)


def wall_telephone(m):
    m.box(0.2, 0.06, 0.29, "#4a4c52", bevel=0.014)
    for k in range(9):
        with m.at(0.045 + (k % 3 - 1) * 0.03, -0.032, 0.19 - 0.032 * (k // 3)):
            m.box(0.02, 0.008, 0.02, "#8d929a")
    line = [(-0.045, -0.05, 0.05), (-0.045, -0.085, 0.07), (-0.045, -0.095, 0.15), (-0.045, -0.085, 0.22), (-0.045, -0.05, 0.245)]
    m.tube(curve(line, 10), 0.021, "#26282e", sides=10)
    for z in (0.06, 0.235):
        with m.at(-0.045, -0.05, z):
            m.ball(0.036, "#26282e", scale=(1, 1, 0.8), sides=10)
    coil = [
        (-0.02 + 0.035 * t + 0.012 * math.cos(t * 40), -0.05 + 0.012 * math.sin(t * 40), -0.075 * math.sin(math.pi * t) + 0.01)
        for t in (k / 34 for k in range(35))
    ]
    m.tube(coil, 0.005, "#26282e", sides=5)


def reception(m):
    x = -2.1
    with m.at(x, BACK, 1.22):
        big_sign(m, "RECEPTION", key)
    curved_desk(m, x)
    d.staff(m, x, 1.72, 0.08)
    with m.at(-2.56, 1.86, turn=22):
        armchair(m)
    # A board with notes, and the pigeonholes for the keys.
    with m.at(-1.92, BACK, 0.62):
        m.box(0.7, 0.04, 0.48, BROWN_DARK, bevel=0.012)
        with m.at(0, -0.014, 0.04):
            m.box(0.62, 0.02, 0.4, "#a27a50")
        for k, (nx, nz, w, h, color) in enumerate(
            (
                (-0.2, 0.2, 0.13, 0.16, f.PAPER),
                (-0.02, 0.22, 0.12, 0.12, "#e8d890"),
                (0.17, 0.19, 0.12, 0.17, f.PAPER),
                (-0.08, 0.07, 0.14, 0.09, "#bcd6e4"),
            )
        ):
            with m.at(nx, -0.026, nz, lean=(-6, 5, 8, -3)[k]):
                m.box(w, 0.004, h, color)
                for i in range(3):
                    with m.at(0, -0.003, h * (0.25 + 0.22 * i)):
                        m.box(w * 0.7, 0.002, 0.008, "#8a8f98")
    with m.at(-2.78, BACK, 0.64):
        m.box(0.5, 0.13, 0.46, BROWN_DARK, bevel=0.012)
        for i, j in itertools.product(range(4), range(3)):
            with m.at(-0.171 + i * 0.114, -0.064, 0.03 + j * 0.138):
                m.box(0.1, 0.01, 0.12, "#2f1d14")
                if (i * 3 + j) % 5 != 2:
                    with m.at(0, -0.012, 0.075):
                        m.ball(0.017, GOLD_LIGHT, sides=8)
                        m.tube([(0, 0, -0.01), (0, 0, -0.045)], 0.006, GOLD, sides=5)
                if (i + j * 2) % 4 == 1:
                    with m.at(0.012, -0.007, 0.012, lean=9):
                        m.box(0.05, 0.004, 0.075, f.PAPER)
    with m.at(-3.02, 1.86, turn=90):  # a chest of drawers with letters on it
        m.box(0.5, 0.3, 0.38, "#7a4032", bevel=0.012)
        with m.at(z=0.37):
            m.box(0.56, 0.35, 0.035, "#935040", bevel=0.01)
        for z in (0.05, 0.21):
            with m.at(0, -0.152, z):
                m.box(0.42, 0.02, 0.13, "#8f4e3c", bevel=0.008)
                m.tube(
                    bent([(-0.12, -0.01, 0.07), (-0.12, -0.035, 0.07), (0.12, -0.035, 0.07), (0.12, -0.01, 0.07)], 0.015, 3),
                    0.009,
                    "#9aa3ac",
                    sides=6,
                )
        with m.at(-0.1, 0, 0.405):
            m.box(0.1, 0.07, 0.09, "#b07a48", bevel=0.006)
            with m.at(0.01, 0, 0.03, lean=6):
                m.box(0.075, 0.012, 0.14, f.PAPER)
    with m.at(-1.33, BACK, 0.75):
        wall_telephone(m)
    with m.at(x, 1.3, 0.36):
        with m.at(-0.3, 0.02):
            bell(m)
        with m.at(-0.08, -0.03, turn=12):
            st.sheets(m, 2, seed=4)
        with m.at(0.1, -0.02, 0.006, turn=28, lean=90):
            m.cyl(0.007, 0.11, "#f0b020", sides=6)
    with m.at(-1.55, 1.4, 0.36, turn=14):
        st.pile(m, ("#8d62a4", "#7a5296"), 1)
    m.spot("order", -2.32, 0.93, turn=180)
    m.spot("order", -1.87, 0.93, turn=180)


def coat(m, color, seed=0):
    """On a hanger from the origin, seen from its narrow side a little."""
    dark = mixed(color, "#101018", 0.35)
    with m.at(turn=62 + 9 * math.sin(seed * 2.1)):
        m.lathe(
            [(0.115, -0.5), (0.105, -0.36), (0.085, -0.2), (0.088, -0.1), (0.05, -0.045), (0.022, -0.03), (0, -0.03)],
            color,
            sides=16,
            squash=0.55,
        )
        for s in (-1, 1):
            m.tube(
                [(s * 0.07, 0, -0.08), (s * 0.115, -0.015, -0.2), (s * 0.12, -0.02, -0.33)], 0.028, mixed(color, "#101018", 0.12), sides=8
            )
        m.tube([(0, -0.05, -0.07), (0, -0.06, -0.48)], 0.006, dark, sides=4)
        for k in range(3):
            with m.at(0.018, -0.055 - 0.004 * k, -0.16 - 0.1 * k):
                m.ball(0.01, GOLD_LIGHT, sides=6)
        m.tube([(0, 0, -0.03), (0, 0, 0.0), (0.012, 0, 0.018)], 0.005, "#c0c4cc", sides=5)


def coat_check(m):
    x = 2.1
    with m.at(x, BACK, 1.22):
        big_sign(m, "COATS", hanger)
    # The niche with the coats, in a frame.
    with m.at(x, BACK):
        with m.at(0, -0.006, 0.06):
            m.box(1.1, 0.012, 1.1, "#4c5428")
        for s in (-1, 1):
            with m.at(s * 0.58, -0.05):
                m.box(0.085, 0.1, 1.2, BROWN, bevel=0.012)
        with m.at(0, -0.12, 1.06), m.at(-0.56, lean=90):
            m.cyl(0.013, 1.12, "#b8bec6", sides=8)
        for k, color in enumerate(("#3f5f8a", "#b8453c", "#d9a83a", "#6a4a8a", "#4e7a46", "#c97a9a")):
            with m.at(-0.42 + k * 0.165, -0.12, 1.045):
                coat(m, color, k)
    curved_desk(m, x)
    d.staff(m, x, 1.72, 0.08)
    with m.at(2.9, BACK, 0.68):  # a list on a clipboard
        m.box(0.22, 0.025, 0.36, BROWN_DARK, bevel=0.008)
        with m.at(0, -0.014, 0.02):
            m.box(0.19, 0.008, 0.3, "#dfe6ea")
            for k in range(6):
                with m.at(-0.01 * (k % 2), -0.006, 0.05 + 0.036 * k):
                    m.box(0.14 - 0.03 * (k % 2), 0.002, 0.009, "#7a8a9a")
        with m.at(0, -0.022, 0.31):
            m.box(0.08, 0.02, 0.045, "#a8b0b8", bevel=0.006)
    with m.at(x, 1.3, 0.36):
        with m.at(0.08, 0.0):
            bell(m)
        with m.at(-0.42, 0.06, turn=-20):
            st.sheets(m, 3, seed=2)
        with m.at(0.4, 0.05, turn=14):
            m.box(0.2, 0.15, 0.014, "#7a3a2c", bevel=0.004)
            with m.at(-0.01, 0, 0.014):
                st.sheets(m, 2, seed=7)
    m.spot("order", 2.1, 0.93, turn=180)


def luggage_trolley(m):
    """A golden one that waits, with two suitcases on it."""
    with m.at(z=0.075):
        m.box(0.36, 0.22, 0.026, "#7a6048", bevel=0.008)
        m.tube([(sx * 0.18, sy * 0.11, 0.014) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], 0.012, GOLD_DARK, sides=6)
    for sx, sy in itertools.product((-1, 1), (-1, 1)):
        with m.at(sx * 0.14, sy * 0.08, 0.036), m.at(lean=90), m.at(z=-0.013):
            m.cyl(0.036, 0.026, "#3a4654", sides=14)
            with m.at(z=-0.003):
                m.cyl(0.016, 0.032, "#c8ccd4", sides=10)
    for s in (-1, 1):
        m.tube(bent([(s * 0.16, -0.09, 0.09), (s * 0.16, -0.09, 0.55), (s * 0.02, 0, 0.62)], 0.13, 5), 0.0155, GOLD_LIGHT, sides=8)
        m.tube(bent([(s * 0.16, 0.09, 0.09), (s * 0.16, 0.09, 0.55), (s * 0.02, 0, 0.62)], 0.13, 5), 0.0155, GOLD, sides=8)
        m.tube([(s * 0.16, -0.09, 0.4), (s * 0.16, 0.09, 0.4)], 0.01, GOLD, sides=6)
    with m.at(z=0.6):
        m.lathe([(0.03, 0), (0.034, 0.02), (0.018, 0.035), (0.018, 0.045)], GOLD, sides=12)
        with m.at(z=0.072):
            m.ball(0.032, GOLD_LIGHT, sides=12)
    with m.at(0, 0, 0.1):
        d.suitcase(m, "#8a5ac0", 0.27, 0.17)
        with m.at(-0.02, 0, 0.18, turn=8):
            d.suitcase(m, "#b8453c", 0.22, 0.13)


# --- the lift and the pet shop ---


def lift_leaf(m, s):
    """Half of the door of the lift, right (1) or left (-1) of the middle: half of a tulip between curls."""
    wide = LIFT_HALF + 0.005
    with m.at(s * wide / 2, 0.03):
        m.box(wide, 0.03, LIFT_HIGH - 0.01, PALE_DARK)
        with m.at(0, -0.016, 0.04):
            m.box(wide - 0.05, 0.01, LIFT_HIGH - 0.09, "#bf9d38", bevel=0.004)
    with m.at(0, 0.004):
        petals = [
            (0, 0.5),
            (0.06, 0.51),
            (0.115, 0.56),
            (0.14, 0.64),
            (0.14, 0.7),
            (0.22, 0.75),
            (0.155, 0.78),
            (0.19, 0.87),
            (0.105, 0.82),
            (0.085, 0.93),
            (0.035, 0.84),
            (0, 0.86),
        ]
        for k, color in ((1, PALE_LIGHT), (0.74, PALE_GOLD)):
            shape = [(s * x * k * 1.3, 0.48 + 0.12 * (1 - k) + (z - 0.5) * k * 1.3) for x, z in petals]
            patch(m, shape[::s], color, y=-0.012 * (1 - k) * 3, thick=0.012)
        m.tube([(s * 0.012, -0.006, 0.52), (s * 0.012, -0.006, 0.1)], 0.013, PALE_LIGHT, sides=6)
        for z, size in ((0.34, 0.1), (0.13, 0.075)):
            curl = [(0.012, 0, z - 0.03)] + [
                (
                    0.02 + size * (1 + (1 - t) * 0.95 * math.cos(5.6 * t + 3.4)),
                    0,
                    z + size * (1 - t) * 1.05 * math.sin(5.6 * t + 3.4) + size * 0.6 * t,
                )
                for t in (k / 13 for k in range(14))
            ]
            m.tube([(s * px, -0.006, pz) for px, _, pz in curl], 0.0125, PALE_LIGHT, sides=6)


def lift(m):
    """Pale gold, with a dial between leaves above it. Its two leaves are pieces, which the game slides into the wall."""
    half, high = LIFT_HALF, LIFT_HIGH
    with m.at(LEFT, LIFT, turn=90):
        # Inside: panels of wood, a mirror and a lamp.
        for rows, color in (
            ([[(-half - 0.02, 0.62, z), (half + 0.02, 0.62, z)] for z in (0, high + 0.05)], "#8a5a34"),
            ([[(-half - 0.02, 0.08, z), (-half - 0.02, 0.62, z)] for z in (0, high + 0.05)], "#74482a"),
            ([[(half + 0.02, 0.62, z), (half + 0.02, 0.08, z)] for z in (0, high + 0.05)], "#74482a"),
            ([[(-half - 0.02, y, 0.002), (half + 0.02, y, 0.002)] for y in (0, 0.62)], "#8d3f3a"),
            ([[(-half - 0.02, y, high + 0.05), (half + 0.02, y, high + 0.05)] for y in (0.62, 0.08)], "#5a3a24"),
        ):
            m.sheet(rows, color)
            m.sheet(rows[::-1], OLIVE_DARK)  # seen from outside
        with m.at(0, 0.61, 0.45):
            m.box(0.5, 0.016, 0.55, GOLD_LIGHT, bevel=0.005)
            with m.at(0, -0.01, 0.03):
                m.box(0.44, 0.008, 0.49, "#a9cdd4", material="glow")
                for x, w in ((-0.1, 0.07), (0.02, 0.03)):
                    patch(
                        m,
                        [(x, 0.06), (x + w, 0.06), (x + w + 0.13, 0.43), (x + 0.13, 0.43)],
                        "#d4eaee",
                        y=-0.004,
                        thick=0.002,
                        material="glow",
                    )
        jambs(m, half, high, PALE_DARK)
        m.lamp(0, 0.35, 0.95, color="#ffe2a0", strength=0.9, reach=0.7)
        for s in (-1, 1):
            with m.piece(f"lift{'Left' if s < 0 else 'Right'}"):
                lift_leaf(m, s)
            with m.at(s * (half + 0.07), -0.045):
                m.box(0.2, 0.1, high + 0.02, PALE_GOLD, bevel=0.012)
                with m.at(0, -0.052, 0.09):
                    m.box(0.085, 0.014, high - 0.14, PALE_LIGHT, bevel=0.006)
            with m.at(s * (half + 0.085), -0.055):
                m.box(0.21, 0.13, 0.075, PALE_DARK, bevel=0.012)
        with m.at(0, 0.0):  # its sill
            m.box(2 * half, 0.07, 0.012, PALE_DARK)
        with m.at(0, -0.06, high - 0.02):
            m.box(2 * half + 0.42, 0.14, 0.13, PALE_GOLD, bevel=0.018)
            with m.at(0, -0.01, 0.125):
                m.box(2 * half + 0.5, 0.18, 0.035, PALE_LIGHT, bevel=0.01)
            with m.at(0, -0.085, 0.155):
                for k in range(7):  # leaves behind the dial
                    long = 0.43 - 0.03 * abs(k - 3)
                    side = [(0.03, 0.1), (0.066, long * 0.55), (0.076, long * 0.7), (0.062, long * 0.84), (0.03, long * 0.94), (0, long)]
                    shape = [*side, *((-x, z) for x, z in side[-2::-1])]
                    with m.at(0, 0.075, lean=-78 + k * 26):
                        patch(m, shape, (PALE_GOLD, PALE_LIGHT)[k % 2], y=0.014 * (k % 2), thick=0.03)
                        inner = [(x * 0.6, 0.16 + (z - 0.1) * 0.72) for x, z in shape]
                        patch(m, inner, (PALE_LIGHT, PALE_GOLD)[k % 2], y=0.014 * (k % 2) - 0.03, thick=0.007)
                m.slab([(0.25 * math.cos(a), 0.23 * math.sin(a)) for a in (math.pi * k / 16 for k in range(17))], 0.06, PALE_GOLD)
                m.tube(
                    [(0.25 * math.cos(a), 0, 0.23 * math.sin(a)) for a in (math.pi * k / 16 for k in range(17))], 0.018, PALE_LIGHT, sides=8
                )
                for k in range(5):
                    a = math.pi * (k + 0.5) / 5
                    with m.at(0.18 * math.cos(a), -0.004, 0.165 * math.sin(a)):
                        m.ball(0.024, PALE_DARK, sides=10)
                        with m.at(0, -0.012):
                            m.ball(0.017, "#fff6c8", sides=8, material="glow")
                m.tube([(0, -0.02, 0.03), (-0.075, -0.02, 0.125)], 0.01, "#5e4a1c", sides=5)
                with m.at(0, -0.02, 0.03):
                    m.ball(0.03, PALE_LIGHT, sides=10)
        with m.at(half + 0.265, 0, 0.6):  # the buttons, up and down
            m.box(0.12, 0.035, 0.26, "#c9c8b4", bevel=0.008)
            for z, s in ((0.17, 1), (0.08, -1)):
                patch(m, [(-0.03, z - s * 0.02), (0.03, z - s * 0.02), (0, z + s * 0.03)][::s], "#4a4a40", y=-0.018)
        with m.at(0, -0.4):
            m.box(1.0, 0.46, 0.014, MAT, bevel=0.006)
            with m.at(z=0.0135):
                f.flat(m, 0.86, 0.34, mixed(MAT, "#a8b0cc", 0.16))
        for to, z in (("spa", 0.12), ("rooftop", 1.68)):
            m.way_to(to, 0, -0.1, z)
    m.spot("lift", -2.3, LIFT - 0.22, turn=-90)


def pet_shop(m):
    """Its front, in the right wall: a golden door between posts of rough stone, under a striped awning with a pet's sign."""
    orange, green = ("#d9702c", "#ea8f3c"), ("#4f9a4c", "#74bc68")
    with m.at(W / 2, SHOP, turn=-90):
        with m.at(0, -0.02):
            m.box(0.86, 0.04, 1.12, "#6f3226")
        for s in (-1, 1):
            for k in range(4):
                with m.at(s * (0.455 + 0.008 * math.sin(k * 2.7 + s)), -0.08, k * 0.262, turn=2.5 * math.sin(k * 3.1 + s)):
                    m.box(0.19, 0.18, 0.255, STONE if (k + s) % 2 else mixed(STONE, STONE_DARK, 0.25), bevel=0.022)
                    for i in range(5):
                        with m.at(0.06 * math.sin(i * 2.4 + k), -0.09, 0.05 + 0.035 * i, tilt=90):
                            m.cyl(0.008 + 0.004 * (i % 2), 0.002, STONE_DARK, sides=7)
        # The door: steps of gold around blue glass, with a plate that says it is open.
        for w, h, out, color in (
            (0.62, 1.04, 0.05, GOLD_DARK),
            (0.54, 1.0, 0.066, GOLD_LIGHT),
            (0.44, 0.94, 0.076, GOLD),
            (0.33, 0.8, 0.086, "#5a3a1c"),
        ):
            with m.at(0, -out / 2):
                m.box(w, out, h, color, bevel=0.006)
        with m.at(0, -0.084, 0.1):
            rows = [[(x, -0.006, z) for x in (-0.135, 0.135)] for z in (0, 0.35, 0.68)]
            m.sheet(rows, lambda p: mixed("#4fb4dc", "#b8ecf8", p.z / 0.68), blend=True, material="glow")
            patch(m, [(-0.1, 0.1), (-0.05, 0.1), (0.04, 0.6), (-0.01, 0.6)], "#d8f6fc", y=-0.006, thick=0.002, material="glow")
            with m.at(0.0, -0.012, 0.42):
                m.box(0.15, 0.01, 0.09, f.PAPER, bevel=0.003)
                with m.at(0, -0.006, 0.045):
                    blossom(m, 0.033, "#4f9a4c", GOLD_LIGHT, 0.004)
        with m.at(0.19, -0.1, 0.44):
            m.box(0.045, 0.02, 0.16, "#a8b0b8", bevel=0.006)
        # The awning is a quarter of a barrel, with a scalloped edge.
        count, half = 9, 0.62
        bow = [(-0.42 * math.sin(a), 1.1 + 0.32 * math.cos(a)) for a in (math.pi / 2 * k / 7 for k in range(8))]
        for k in range(count):
            x1, x2 = -half + 2 * half * k / count, -half + 2 * half * (k + 1) / count
            dark, light = orange if k % 2 == 0 else green
            m.sheet(
                [[(x, y, z) for x in (x1, x2)] for y, z in reversed(bow)],
                lambda p, dark=dark, light=light: mixed(dark, light, (p.z - 1.1) / 0.3),
                blend=True,
                smooth=True,
            )
            scallop = [
                (x1, 0.0),
                *((x1 + (x2 - x1) * (0.5 - 0.5 * math.cos(a)), -0.035 - 0.055 * math.sin(a)) for a in (math.pi * i / 8 for i in range(9))),
                (x2, 0.0),
            ]
            with m.at(0, -0.42, 1.1):
                m.slab(scallop, 0.012, dark, back_face=True)
        for s in (-1, 1):
            side = [(y, z) for y, z in bow] + [(0, 1.1)]
            m.sheet([[(s * half, y, 1.1) for y, _ in bow][::-s], [(s * half, y, z) for y, z in bow][::-s]], "#3a3040")
            m.tube([(s * half, y, z) for y, z in side[:-1]], 0.014, "#f2c88a", sides=6)
        with m.at(half + 0.012, 0, 1.1, turn=90):  # what it is called, in a frame of stone on the end that one sees
            frame = [(-0.4, 0.018), *((y * 0.95, z - 1.1) for y, z in bow[-2:0:-1]), (-0.02, 0.3), (-0.02, 0.018)]
            for a, b in itertools.pairwise([*frame, frame[0]]):
                m.tube([(a[0], 0, a[1]), (b[0], 0, b[1])], 0.021, STONE, sides=7)
            for x, z in frame:
                with m.at(x, 0, z):
                    m.ball(0.024, mixed(STONE, STONE_DARK, 0.3), sides=7)
            with m.at(-0.205, -0.004, 0.11):
                m.text("PETS", 0.09, "#f4e04a", depth=0.014, bold=0.03)
        # A pet on a golden arm.
        m.tube(bent([(-0.4, -0.02, 1.42), (-0.4, -0.02, 1.66), (-0.4, -0.3, 1.66), (-0.4, -0.3, 1.6)], 0.05, 4), 0.014, GOLD, sides=8)
        with m.at(-0.4, -0.01, 1.42):
            m.cyl(0.05, 0.03, GOLD_LIGHT, sides=14)
        with m.at(-0.4, -0.3, 1.38, turn=20, scale=1.0):
            pet.fluffball(m, "#4aa8ea", "body")
        with m.at(0, -0.36):
            m.box(0.86, 0.38, 0.014, MAT, bevel=0.006)
            with m.at(z=0.0135):
                f.flat(m, 0.74, 0.28, mixed(MAT, "#a8b0cc", 0.16))
    with m.at(3.0, -0.02):
        d.fern(m, 0.26, "#2f8a4a", pot="#8a4248")


# --- the fountain ---


def rainbow_pet(m):
    """One of the game's own, large and in the colors of the rainbow. The game draws the water that it spouts."""

    def color(p):
        t = max(0, min(5.999, (p.z - 0.015) / 0.215 * 6))
        return mixed(RAINBOW[int(t)], RAINBOW[int(t) + 1], t % 1)

    body = pet.body

    class Blended:
        """Adds what the pet is made of in colors that blend from one height to another."""

        def __getattr__(self, name):
            made = getattr(m, name)
            if name not in ("lathe", "loft", "sheet"):
                return made
            return lambda shape, shade, **kw: made(shape, color, blend=True, **kw)

    body(Blended(), "", "body")
    pet.eyes(m)
    pet.mouth(m, 0.034, 0.057, 0.011)


def carved_head(m, size, color):
    """A pet's head of wood, facing -Y."""
    with m.at(z=-size * 0.75, scale=size * 7.6):
        pet.likeness(m, color, None)
        for s in (-1, 1):
            pet.dot(m, s * 0.032, 0.1, 0.014, 0.021, BROWN_DARK, 0.004, 8)
        pet.line(m, [(0.045 * t, 0.05 + 0.012 * t * t) for t in (-1, -0.5, 0, 0.5, 1)], 0.009, 0.004)


def handrail(m, line, h, wide=0.1):
    """A broad wooden rail with a flat top, along a line on the floor on short round posts."""
    half = wide / 2
    profile = [
        (half * 0.8, h - 0.05),
        (half, h - 0.036),
        (half, h - 0.014),
        (half * 0.78, h),
        (-half * 0.78, h),
        (-half, h - 0.014),
        (-half, h - 0.036),
        (-half * 0.8, h - 0.05),
    ]
    swept(m, line, profile, lambda face: RAIL if face.normal.z > 0.9 else WOOD_LIGHT if face.normal.z > 0.1 else "#8f4e1c")


def posts(m, line, h, count, low=0.0, r=0.03):
    """Short round posts, evenly along a line."""
    steps = [math.dist(a, b) for a, b in itertools.pairwise(line)]
    for k in range(count):
        far = sum(steps) * (k + 0.5) / count
        for (a, b), long in zip(itertools.pairwise(line), steps):
            if far <= long:
                with m.at(a[0] + (b[0] - a[0]) * far / long, a[1] + (b[1] - a[1]) * far / long, low):
                    m.lathe(
                        [(r * 1.1, 0), (r, 0.02), (r * 0.92, h - low)],
                        lambda p, h=h - low: mixed("#6f432a", POST, 0.2 + p.z / h),
                        sides=10,
                        blend=True,
                    )
                break
            far -= long


def fountain(m):
    """A round basin in turquoise tiles on two steps of pale stone, a wooden rail that is open in front, and a board with notices there."""
    r, rim, water, stand = (FOUNTAIN[name] for name in ("r", "rim", "water", "stand"))
    pale, shade = "#cfcaa0", "#a7a47c"

    def stone(face):
        return pale if face.normal.z > 0.6 else shade

    m.lathe(
        [(r + 0.1, 0), (r + 0.1, 0.03), (r + 0.085, 0.04), (r + 0.03, 0.04), (r + 0.03, 0.075), (r + 0.015, 0.085), (r - 0.02, 0.085)],
        stone,
        sides=48,
        smooth=False,
        open_ends=(True, True),
    )
    m.lathe(
        [(r - 0.02, 0.08), (r - 0.02, rim - 0.03), (r, rim - 0.02), (r, rim), (r - 0.09, rim)],
        stone,
        sides=48,
        smooth=False,
        open_ends=(True, True),
    )
    # Its inside is tiled: three rows, down to a pale ledge just over the water.
    count, ledge = 44, water + 0.018
    inside = [(r - 0.09, rim), (r - 0.102, rim - 0.042), (r - 0.114, rim - 0.084), (r - 0.126, rim - 0.126), (r - 0.128, 0.04)]
    m.sheet([[(x * math.cos(a), x * math.sin(a), z) for a in (math.tau * k / 72 for k in range(73))] for x, z in inside], "#2c5f5a")
    tiles = []
    for k, i in itertools.product(range(count), range(3)):
        a, b = (math.tau * (k + e) / count for e in (0.06, 0.94))
        (low_r, low_z), (high_r, high_z) = inside[i + 1], inside[i]
        ring = [
            (x - 0.002, z + dz, t)
            for x, z, dz, t in (
                (low_r, low_z, 0.003, b),
                (low_r, low_z, 0.003, a),
                (high_r, high_z, -0.003, a),
                (high_r, high_z, -0.003, b),
            )
        ]
        tone = mixed("#56b3a0", "#92e6d2", 0.5 + 0.5 * math.sin(k * 2.7 + i * 1.9))
        tiles.append(([(x * math.cos(t), x * math.sin(t), z) for x, z, t in ring], tone))
    m.flakes(tiles)
    m.sheet(
        [
            [(x * math.cos(a), x * math.sin(a), z) for a in (math.tau * k / 60 for k in range(61))]
            for x, z in ((r - 0.12, ledge), (r - 0.17, ledge), (r - 0.18, ledge - 0.008), (r - 0.18, 0.03))
        ],
        lambda face: "#cfe6d6" if face.normal.z > 0.5 else "#8fc4b4",
    )
    # The water: deep blue, lighter toward its edge, around the stand of the pet.
    rings = [
        [((r - 0.17) * k * math.cos(a), (r - 0.17) * k * math.sin(a), water) for a in (math.tau * i / 48 for i in range(49))]
        for k in (1, 0.93, 0.8, 0.6, 0.4, 0.2)
    ]
    m.sheet(
        rings,
        lambda p: mixed("#0799d2", "#55d4ee", (math.hypot(p.x, p.y) / (r - 0.17)) ** 5 + 0.35 * (patchy(p.x, p.y, 0.2, 5) - 0.5)),
        blend=True,
        material="glow",
    )
    for k in range(9):  # light that plays on it
        a, far = k * 2.4 + 0.4, 0.4 + 0.23 * ((k * 0.618) % 1)
        with m.at(far * math.cos(a), far * math.sin(a), water + 0.0015, turn=math.degrees(a) + 90):
            m.sheet(
                [[(x, y * 0.007 * (1 - (x / 0.07) ** 2) + x * x * 2, 0) for x in (-0.07, -0.035, 0, 0.035, 0.07)] for y in (-1, 1)],
                "#b4f0fa",
                material="glow",
            )
    with m.at(0, FOUNTAIN["back"]):
        m.lathe(
            [(0.32, 0.03), (0.27, 0.08), (0.25, stand - 0.05), (0.31, stand - 0.035), (0.32, stand - 0.01), (0.3, stand), (0, stand)],
            lambda face: "#d8e6dc" if face.normal.z > 0.5 else "#9fbeb4",
            sides=28,
        )
        with m.at(z=stand, turn=26, scale=FOUNTAIN["pet"]):
            rainbow_pet(m)
            with m.at(0, -0.112, 0.062):
                m.moving("spout", (stand + 0.062 * FOUNTAIN["pet"] - water) / FOUNTAIN["pet"])
    # The rail, on the rim, with a carved head at either end.
    line = [((r - 0.035) * math.cos(a), (r - 0.035) * math.sin(a)) for a in (math.radians(-42 + 264 * k / 44) for k in range(45))]
    handrail(m, line, rim + 0.12, 0.11)
    posts(m, line, rim + 0.08, 15, rim - 0.01, 0.026)
    for s in (-1, 1):
        a = math.radians(-90 + s * 45.5)
        with m.at((r - 0.035) * math.cos(a), (r - 0.035) * math.sin(a)):
            m.cyl(0.066, rim + 0.12, POST, sides=16, smooth=True)
            with m.at(z=rim + 0.1):
                m.lathe([(0.07, 0), (0.078, 0.01), (0.07, 0.024), (0, 0.024)], RAIL, sides=16)
                with m.at(0, 0, 0.09, turn=s * 14):
                    carved_head(m, 0.075, "#a8744a")
    with m.at(0, -r + 0.005):
        notices(m)


def notices(m):
    """A curved board on two feet, with a carved head over its middle, four notices, and pigeonholes with leaflets."""
    half, low, high = 0.41, 0.09, 0.37

    def place(x, z, out=0.0):
        return x, -0.035 + 0.1 * (x / half) ** 2 - out, z

    edge = [(half * (2 * k / 12 - 1), low) for k in range(13)] + [(half * (1 - 2 * k / 12), high) for k in range(13)]
    m.painted(edge, (), "#a8842e", place)
    m.sheet([[place(half * (1 - 2 * k / 12), z, -0.03) for k in range(13)] for z in (low, high)], BROWN_DARK)
    m.tube([place(x, z) for x, z in [*edge, edge[0]]], 0.024, BROWN_DARK, sides=8)
    m.tube([place(x * 0.95, low + 0.016 + (z - low) * 0.885, 0.012) for x, z in [*edge, edge[0]]], 0.008, BROWN, sides=6)
    top = [(0.12 * math.cos(a), 0.1 * math.sin(a)) for a in (math.pi * k / 12 for k in range(13))]
    with m.at(0, -0.035, high):
        m.slab(top, 0.03, "#3f271c", back_face=True)
        m.tube([(x, 0, z) for x, z in top], 0.021, BROWN_DARK, sides=8)
        with m.at(0, -0.02, 0.045):
            carved_head(m, 0.045, "#b88455")
    for k, (x, lean) in enumerate(((-0.29, 6), (-0.13, -2), (0.03, 2), (0.18, -5))):
        with m.at(*place(x, low + 0.035, 0.012), turn=math.degrees(math.atan(0.2 * x / half / half)), lean=lean):
            m.box(0.125, 0.005, 0.2, "#f3e7a4")
            with m.at(0, -0.004):
                patch(
                    m,
                    [(-0.045, 0.1), (0.045, 0.1), (0.045, 0.16), (-0.045, 0.16)],
                    ("#7cc4d8", "#c9a06a", "#a8c47a", "#d8a0b8")[k],
                    thick=0.002,
                )
                for i in range(3):
                    patch(
                        m,
                        [
                            (-0.045, 0.025 + i * 0.022),
                            (0.04 - 0.015 * i, 0.025 + i * 0.022),
                            (0.04 - 0.015 * i, 0.033 + i * 0.022),
                            (-0.045, 0.033 + i * 0.022),
                        ],
                        "#8a7a4a",
                        thick=0.0015,
                    )
    for k in range(3):
        with m.at(*place(0.325, low + 0.03 + k * 0.078, 0.012), turn=60 * 0.325):
            m.box(0.09, 0.02, 0.066, "#4a2c18")
            with m.at(0, -0.008, 0.01):
                m.box(0.066, 0.012, 0.062, ("#c98f2c", "#e8b83a", "#f0cc50")[k])
    for s in (-1, 1):
        with m.at(s * 0.27, place(0.27, 0)[1] - 0.01):
            m.cyl(0.028, low, POST, sides=10, smooth=True)


# --- the corners in front ---


def corner_rail(m, s):
    line = [(s * x, y) for x, y, _ in curve([(*p, 0) for p in RAIL_LINE], 34)]
    if s < 0:
        line = line[::-1]
    swept(m, line, [(0.035, 0), (0.035, 0.03), (-0.035, 0.03), (-0.035, 0)], lambda face: "#8a8456" if face.normal.z > 0.5 else "#5c5834")
    handrail(m, line, 0.25, 0.115)
    posts(m, line, 0.21, 9, 0.02, 0.032)
    for x, y in (line[0], line[-1]):
        with m.at(x, y):
            m.cyl(0.05, 0.21, POST, sides=14, smooth=True)
            with m.at(z=0.2):
                m.lathe([(0.058, 0), (0.066, 0.014), (0.066, 0.036), (0.05, 0.052), (0, 0.053)], RAIL, sides=18)


def cup(m, color, h=0.105):
    """Of clear plastic with a drink in it, a round lid and a bent straw."""
    m.lathe(
        [(0.03, 0), (0.04, h * 0.72), (0.04, h * 0.74)],
        lambda face: mixed(color, "#ffffff", 0.1) if abs(face.normal.z) < 0.5 else color,
        sides=14,
        open_ends=(False, True),
    )
    with m.at(z=h * 0.72):
        m.lathe([(0.045, 0), (0.046, 0.01), (0.04, 0.014), (0.034, 0.034), (0.015, 0.045), (0, 0.045)], "#e6f0f4", sides=14)
        m.tube([(0, 0, 0.03), (0.004, 0, 0.085), (0.035, 0, 0.105)], 0.006, "#ffffff", sides=6)


def pancakes(m):
    """Three on a plate, with syrup that runs down and butter on top."""
    m.lathe([(0.06, 0), (0.115, 0.012), (0.11, 0.017), (0.07, 0.008), (0, 0.008)], "#f2ecdc", sides=22)
    for k in range(3):
        with m.at(0.004 * math.sin(k * 2), 0.004 * math.cos(k * 3), 0.009 + 0.018 * k):
            m.lathe(
                [(0.07, 0), (0.078, 0.007), (0.076, 0.015), (0, 0.018)],
                lambda face: "#c98a3c" if face.normal.z > 0.6 else "#f0cc78",
                sides=18,
            )
    with m.at(z=0.064):
        c.splash(m, 0.052, "#8a4218", 3, 0.004)
        with m.at(0.004, 0, 0.004, turn=25):
            m.box(0.028, 0.026, 0.012, "#ffe884", bevel=0.004)


def wire_chair(m, color):
    """Of bent white wire with two curls in its back, and a round seat. Faces -Y."""
    white = "#dfe6e6"
    for s in (-1, 1):
        m.tube(bent([(s * 0.1, 0.1, 0), (s * 0.085, 0.085, 0.13), (s * 0.095, 0.115, 0.3)], 0.03, 3), 0.01, white, sides=6)
        m.tube([(s * 0.1, -0.09, 0), (s * 0.075, -0.07, 0.12)], 0.01, white, sides=6)
        curl = [
            (
                s * (0.045 + 0.036 * (1 - 0.65 * t) * math.cos(6.4 * t + 2.2)),
                0.112,
                0.285 + 0.036 * (1 - 0.65 * t) * math.sin(6.4 * t + 2.2),
            )
            for t in (k / 10 for k in range(11))
        ]
        m.tube([(s * 0.01, 0.1, 0.15), *curl], 0.0065, white, sides=5)
    m.tube([(0.095 * math.cos(a), 0.115, 0.3 + 0.085 * math.sin(a)) for a in (math.pi * k / 10 for k in range(11))], 0.01, white, sides=6)
    with m.at(z=SEAT - 0.032):
        m.lathe([(0.1, 0), (0.122, 0.01), (0.118, 0.026), (0.09, 0.033), (0, 0.033)], color, sides=20)
    m.spot("drink", z=SEAT, y=-0.01)


def cafe_table(m, r=0.26):
    m.lathe([(0.09, 0), (0.085, 0.015), (0.022, 0.035), (0.02, TABLE - 0.05), (0.07, TABLE - 0.035)], "#6a7078", sides=14)
    for k in range(4):
        with m.at(turn=k * 90 + 45):
            curl = [
                (0.1 + 0.05 * (1 - 0.6 * t) * math.cos(-6 * t + 3.0), 0, 0.055 + 0.05 * (1 - 0.6 * t) * math.sin(-6 * t + 3.0))
                for t in (i / 9 for i in range(10))
            ]
            m.tube([(0.018, 0, 0.12), *curl], 0.0085, "#7d848c", sides=5)
    with m.at(z=TABLE - 0.04):
        m.lathe([(r * 0.92, 0), (r, 0.01), (r, 0.03), (r * 0.95, 0.04), (r * 0.84, 0.0405)], WOOD, sides=32, open_ends=(False, True))
        with m.at(z=0.036):
            m.lathe(
                [(r * 0.86, 0), (r * 0.84, 0.003), (0, 0.003)],
                lambda p: mixed("#c8b680", "#dfd2a0", patchy(p.x, p.y, 0.14, 2) * 1.4 - 0.2),
                sides=32,
                blend=True,
            )


def fruit_box(m, w, deep, fruit):
    """Open, of dark planks, with a heap in it."""
    for k in range(2):
        with m.at(z=0.01 + k * 0.075):
            m.box(w, deep, 0.068, ("#7a4a3c", "#8a5646")[k], bevel=0.006)
    for s in (-1, 1):
        with m.at(s * (w / 2 - 0.01), 0, 0):
            m.box(0.045, deep + 0.02, 0.168, "#64392e", bevel=0.006)
    with m.at(z=0.1535):
        f.flat(m, w - 0.06, deep - 0.03, "#3a2018")
        fruit()


def heap(m, places):
    """Fruit, each as (what adds it, x, y, z)."""
    for k, (add, x, y, z) in enumerate(places):
        with m.at(x, y, z, turn=k * 77):
            add()


def easel(m, w, h, board, draw):
    """A sign that stands like a roof on its two sides, facing -Y."""
    with m.at(0, -0.06, tilt=-12):
        for s in (-1, 1):
            with m.at(s * w / 2, 0):
                m.box(0.035, 0.03, h + 0.07, BROWN, bevel=0.006)
        for z in (0.06, h):
            with m.at(0, 0, z):
                m.box(w, 0.028, 0.035, mixed(BROWN, "#ffd0a0", 0.12), bevel=0.006)
        with m.at(0, 0.004, 0.08):
            m.box(w - 0.02, 0.012, h - 0.08, board)
        with m.at(0, -0.004, 0.08 + (h - 0.08) / 2):
            draw()
    with m.at(0, 0.09, tilt=12):
        for s in (-1, 1):
            with m.at(s * w / 2, 0):
                m.box(0.03, 0.022, h + 0.03, BROWN_DARK)


def drawn_cup(m):
    """A picture of one of the drinks, before a star of light."""
    m.flakes(
        [
            ([(0, -0.001, 0), *((0.15 * math.cos(a + e), -0.001, 0.17 * math.sin(a + e)) for e in (-0.12, 0.12))], "#b48cc4")
            for a in (math.tau * k / 12 for k in range(12))
        ]
    )
    patch(m, [(-0.05, -0.12), (0.05, -0.12), (0.068, 0.04), (-0.068, 0.04)], "#f4f8fa", y=-0.002, thick=0.003)
    patch(m, [(-0.042, -0.11), (0.042, -0.11), (0.052, 0.0), (-0.052, 0.0)], "#e0403a", y=-0.005, thick=0.003)
    patch(
        m, [(0.075, 0.04), (0.075, 0.058), (0.05, 0.095), (-0.05, 0.095), (-0.075, 0.058), (-0.075, 0.04)], "#dfe9ee", y=-0.002, thick=0.004
    )
    patch(m, [(-0.005, 0.095), (0.012, 0.095), (0.04, 0.165), (0.026, 0.17)], "#ffffff", y=-0.002, thick=0.003)


def cafe(m):
    """On light blue tiles behind a rail: a counter with fruit and a blender, two tables, menus and crates."""
    blues, size = ("#acc3d3", "#7fb0d0", "#c4dcea", "#6f9dbd"), 0.4
    outline = corner_floor(-1)
    lying(m, outline, 0.009, "#5d8aa8")
    for i, j in itertools.product(range(-9, 10), range(-9, 10)):
        x, y = -2.2 + (i + j) * size / 2, -1.1 + (i - j) * size / 2.3
        half = size / 2 - 0.006
        tile = clipped(outline, [(x - half, y), (x, y - half * 0.87), (x + half, y), (x, y + half * 0.87)])
        if len(tile) > 2:
            lying(m, tile, 0.0115, mixed(blues[(i % 2) + 2 * ((i + 2 * j) % 3 == 0)], "#ffffff", 0.12 * (j % 2)))
    corner_rail(m, -1)
    c.counter_along(m, [(-3.03, -1.62), (-3.03, -0.4)], 0.27, WOOD, BLUE, plinth=BLUE_DARK, ribs=0.4)
    with m.at(-3.03, -1.62, turn=90):
        counter_end(m, -1)
    with m.at(-3.03, -1.28, 0.36, turn=90):
        c.blender_jug(m, 0.082, 0.2)
        with m.at(z=0.075):
            m.lathe([(0.078, 0), (0.084, 0.13), (0, 0.132)], "#e8584e", sides=20)
    with m.at(-3.03, -0.56, 0.36):
        c.bowl(m, 0.13, "#58a83c", "#3f7f2c")
        with m.at(0.02, 0.02, 0.06):
            d.pineapple(m, 0.27)
        for k in range(7):
            with m.at(0.085 * math.cos(k * 0.9), 0.085 * math.sin(k * 0.9), 0.06):
                c.orange(m, 0.032, ("#f58f1e", "#f7a83a")[k % 2])
    for x, y, color in ((-2.93, -0.86, "#3f8fd0"), (-3.06, -0.98, "#e0403a"), (-2.92, -1.04, "#58a83c")):
        with m.at(x, y, 0.36, turn=y * 300):
            cup(m, color)
    with m.at(-2.93, -1.52, 0.36, turn=70):
        c.bananas(m, 0.17)
    with m.at(-2.96, -0.12, turn=30):
        easel(m, 0.27, 0.42, "#8a66a4", lambda: drawn_cup(m))
    for x, y, seats in ((-2.08, -0.69, (125, 235)), (-1.95, -1.72, (125, 235))):
        with m.at(x, y):
            cafe_table(m)
            for k, angle in enumerate(seats):
                a = math.radians(angle)
                with m.at(0.385 * math.sin(a), -0.385 * math.cos(a), turn=angle + 180):
                    wire_chair(m, ("#e8842c", "#dd5a3c")[k])
            with m.at(0.01, -0.07, TABLE):
                pancakes(m)
            with m.at(-0.16, -0.06, TABLE, turn=40):
                cup(m, ("#e0403a", "#8a3a9a")[y < -1])
    with m.at(-2.94, -1.88, 0.012):
        fruit_box(
            m,
            0.42,
            0.28,
            lambda: heap(
                m,
                [
                    (lambda: d.pineapple(m, 0.2), -0.12, 0.05, 0.0),
                    (lambda: c.apple(m, 0.045, "#c43034"), 0.0, 0.05, 0.0),
                    (lambda: c.apple(m, 0.045, "#d8483c"), -0.02, -0.06, 0.0),
                    (lambda: c.orange(m, 0.045), 0.09, -0.05, 0.0),
                    (lambda: c.orange(m, 0.042), 0.1, 0.05, 0.0),
                    (lambda: c.orange(m, 0.042), 0.05, 0.0, 0.06),
                    (lambda: c.grapes(m, 0.13), -0.12, -0.07, 0.02),
                ],
            ),
        )
    with m.at(-2.5, -2.02, 0.012, turn=8):
        fruit_box(
            m,
            0.32,
            0.22,
            lambda: heap(
                m,
                [
                    (lambda: cup(m, "#8a3a9a"), -0.08, 0.02, 0.0),
                    (lambda: cup(m, "#2f9a4a"), 0.03, -0.02, 0.0),
                    (lambda: c.orange(m, 0.036), 0.11, 0.03, 0.0),
                    (lambda: c.strawberry(m, 0.03), 0.1, -0.05, 0.0),
                ],
            ),
        )
    with m.at(LEFT, -0.95, 1.12, turn=90):  # the menu
        m.box(0.86, 0.045, 0.52, BROWN, bevel=0.014)
        with m.at(0, -0.014, 0.045):
            m.box(0.77, 0.022, 0.43, "#2c4a34")
        for k in range(4):
            with m.at(0, -0.026, 0.4 - k * 0.095):
                for x1, x2 in ((-0.24, 0.12 - 0.05 * (k % 2)), (0.22, 0.32)):
                    patch(m, [(x1, 0), (x2, 0), (x2, 0.022), (x1, 0.022)], "#e8ecd8", thick=0.002)
                with m.at(-0.31, 0, 0.01):
                    patch(m, ellipse(0.026, 0.03, 10), ("#e0403a", "#f7a32a", "#8a5ac0", "#58a83c")[k], thick=0.003)


def pet_bed(m, r):
    """Round, in purple, on four wooden feet: a woolly edge above and below, and stitches on the mattress."""
    purple, pale, dark = "#76488f", "#c39ad6", "#54336b"
    for k in range(4):
        a = math.radians(45 + 90 * k)
        with m.at(r * 0.86 * math.cos(a), r * 0.86 * math.sin(a)):
            m.ball(0.055, "#9a5f34", scale=(1, 1, 1.1), sides=10)
    count = 26  # tufts in each edge
    # How far out, how high, how woolly, and its color.
    rows = [
        [
            (r * out * (1 + wool * math.cos(count * a)) * math.cos(a), r * out * (1 + wool * math.cos(count * a)) * math.sin(a), z)
            for a in (math.tau * k / count / 4 for k in range(4 * count + 1))
        ]
        for out, z, wool in EDGES
    ]
    tones = [purple, pale, purple, purple, pale, pale, mixed(purple, pale, 0.6), dark]

    def tone(p):
        near = min(range(len(EDGES)), key=lambda k: (p.z - EDGES[k][1]) ** 2 + (math.hypot(p.x, p.y) / r - EDGES[k][0]) ** 2)
        tuft = 0.5 - 0.5 * math.cos(count * math.atan2(p.y, p.x))
        return mixed(tones[near], dark, 0.45 * tuft if EDGES[near][2] else 0)

    m.sheet(rows, tone, blend=True, smooth=True)
    with m.at(z=0.108):
        m.sheet(
            [
                [(r * 0.8 * k * math.cos(a), r * 0.8 * k * math.sin(a), 0.012 * (1 - k**4)) for a in (math.tau * i / 30 for i in range(31))]
                for k in (1, 0.85, 0.6, 0.3, 0.002)
            ],
            lambda p: mixed("#a67cc0", "#82589e", (math.hypot(p.x, p.y) / r) ** 3 + 0.4 * (patchy(p.x, p.y, 0.12, 3) - 0.5)),
            blend=True,
            smooth=True,
        )
    for x, y, size in ((-0.02, 0.1, 0.12), (0.12, 0.01, 0.095), (0.225, -0.06, 0.07)):  # somebody sleeps here
        with m.at(x, y, 0.1225, turn=-20, tilt=-90):
            m.text("Z", size, "#dcc0ea", depth=0.004, bold=0.0)


EDGES = (
    (0.88, 0.03, 0),
    (1.0, 0.05, 0.022),
    (0.965, 0.078, 0),
    (0.965, 0.135, 0),
    (1.0, 0.165, 0.022),
    (0.93, 0.192, 0.022),
    (0.84, 0.175, 0.022),
    (0.8, 0.105, 0),
)
"""The edge of a pet's bed from its foot to its mattress: how far out, how high, and how woolly."""


def pets_corner(m):
    """Two beds on a blue rug with a fringe, behind the other rail, with a lamp between them."""
    x1, x2, y1, y2 = 1.62, 3.14, -2.02, -0.24
    rug = [(x1 + 0.28, y2), (x1 + 0.06, y1), (x2, y1), (x2, y2)]
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    for by, z, color in ((0, 0.0095, "#56617f"), (0.05, 0.011, "#9aa5c2"), (0.075, 0.0125, "#7682a3"), (0.13, 0.014, "#8792b1")):
        outline = [(x + (cx - x) * by * 1.5, y + (cy - y) * by, z) for x, y in [*rug, rug[0]]]
        within = [(x + (cx - x) * (by + 0.08) * 1.5, y + (cy - y) * (by + 0.08), z) for x, y in [*rug, rug[0]]]
        m.sheet([[(x, y, 0) for x, y, _ in outline], outline, within if by < 0.13 else [(cx, cy, z)] * len(outline)], color)
    luck = Random(5)
    specks = []
    for _ in range(45):
        x, y = luck.uniform(x1 + 0.4, x2 - 0.18), luck.uniform(y1 + 0.16, y2 - 0.16)
        specks.append(([(px, py, 0.0155) for px, py in ellipse(0.011, 0.008, 5, x, y)], luck.choice(("#6f7b9d", "#9ca6c2"))))
    m.flakes(specks)
    # Strands along its open side, lying a little this way and that.
    (ax, ay), (bx, by) = rug[:2]
    long = math.dist((ax, ay), (bx, by))
    along, out = ((bx - ax) / long, (by - ay) / long), ((by - ay) / long, (ax - bx) / long)
    strands = []
    for k in range(round(long / 0.026)):
        start, sway, reach = (k + 0.5) * 0.026, luck.uniform(-0.01, 0.01), luck.uniform(0.055, 0.075)
        corners = [
            (ax + along[0] * u + out[0] * v, ay + along[1] * u + out[1] * v, z)
            for u, v, z in (
                (start - 0.011, -0.008, 0.0165),
                (start + sway - 0.007, reach, 0.008),
                (start + sway + 0.006, reach, 0.008),
                (start + 0.011, -0.008, 0.0165),
            )
        ]
        strands.append((corners, ("#b9c2d8", "#9da8c4", "#ccd3e4")[k % 3]))
    m.flakes(strands)
    corner_rail(m, 1)
    # Each pet lies near the edge of its bed, where it can be petted without coming out.
    for x, y, pet_x, pet_y in ((2.66, -0.68, -0.27, -0.05), (2.56, -1.66, -0.24, 0.1)):
        with m.at(x, y):
            pet_bed(m, 0.43)
            m.spot("petHome", pet_x, pet_y, 0.118, turn=-60)
    m.spot("pet", 2.17, -0.77, turn=100)
    m.spot("pet", 2.095, -1.465, turn=67)
    with m.at(3.02, -1.17):
        m.lathe(
            [(0.1, 0), (0.09, 0.02), (0.03, 0.04), (0.026, 0.22), (0.08, 0.255), (0.15, 0.26), (0.155, 0.285), (0, 0.288)], WOOD, sides=22
        )
        with m.at(z=0.286):
            m.lathe([(0.055, 0), (0.05, 0.015), (0.03, 0.03), (0.045, 0.075), (0.012, 0.115), (0.012, 0.15)], "#6a86b4", sides=16)
            with m.at(z=0.13):
                m.lathe([(0.125, 0), (0.07, 0.14), (0, 0.14)], "#fbe9b0", sides=20, material="glow")
                m.lathe([(0.128, 0), (0.13, 0.01), (0.12, 0.014)], "#e0b45a", sides=20)
                m.lamp(z=0.06, color="#ffe2b8", strength=0.7, reach=0.9)
    for y, z, size, color in ((-0.9, 1.18, 0.5, "#a8c8dc"), (-1.62, 1.18, 0.42, "#e4d2a0")):
        with m.at(W / 2, y, z, turn=-90):
            st.picture(
                m, size, 0.46, "blocks" if y > -1 else "scrolls", WOOD, (color, "#f2f4ea"), st.mountains if y > -1 else st.three_pets
            )


def seat_and_planter(m):
    """The long low sofa that faces the fountain, and dark bushes behind it, at the edge of the room."""
    back = [
        (-0.8, -1.5),
        (-0.83, -1.6),
        (-0.8, -1.74),
        (-0.68, -1.82),
        (-0.35, -1.845),
        (0, -1.85),
        (0.35, -1.845),
        (0.68, -1.82),
        (0.8, -1.74),
        (0.83, -1.6),
        (0.8, -1.5),
    ]
    line = [(x, y) for x, y, _ in curve([(*p, 0) for p in back], 41)]
    seat = line[4:37]
    lying(m, seat, 0.1, SOFA_DARK, thick=0.075)
    profile = [(0.05, 0.02), (0.062, 0.05), (0.066, 0.2), (0.05, 0.235), (0.015, 0.25), (-0.025, 0.24), (-0.045, 0.21), (-0.045, 0.05)]
    swept(m, line, profile, lambda face: SOFA_LIGHT if face.normal.z > 0.5 else SOFA if face.normal.z > -0.1 else SOFA_DARK, smooth=True)
    for k in (-1, 0, 1):
        with m.at(k * 0.485, -1.655, 0.09, turn=k * 2):
            st.padded(m, 0.48, 0.32, 0.062, mixed(SOFA, SOFA_LIGHT, 0.35), k + 4, coarse=1.4)
        m.spot("sit", k * 0.47, -1.63, SEAT, turn=180)
    for x in (-0.72, 0.72, -0.3, 0.3):
        with m.at(x, -1.8):
            m.cyl(0.02, 0.03, BROWN_DARK, sides=8)
    # The planter goes along the front edge.
    edge = [(-1.12, -2.235), (-1.1, -2.03), (-0.6, -1.985), (0, -1.975), (0.6, -1.985), (1.1, -2.03), (1.12, -2.235)]
    lying(m, edge[::-1], 0.055, "#3a2a22")
    top = [(-0.026, 0), (-0.026, 0.07), (0.026, 0.07), (0.026, 0)][::-1]
    swept(m, [(x, y) for x, y, _ in curve([(*p, 0) for p in edge], 49)], top, lambda face: RAIL if face.normal.z > 0.5 else WOOD_DARK)
    low = [((-0.88, -2.1, 0.12), (0.34, 0.2, 0.27)), ((0.0, -2.095, 0.11), (0.42, 0.2, 0.23)), ((0.88, -2.1, 0.12), (0.34, 0.2, 0.27))]
    low += [((-0.16, -2.12, 0.08), (0.26, 0.17, 0.16)), ((0.2, -2.12, 0.08), (0.24, 0.17, 0.15))]
    plants.clumps(m, low, LEAVES, 4, 0.032)
    for s in (-1, 1):
        with m.at(s * 0.47, -2.09, 0.06):
            plants.fern(m, 0.15, tuple(range(10, 370, 45)), ("#1f6a44", "#4fb04e"), seed=s + 3)


def ways(m):
    """A ring round the fountain, and ways from there to the desks, to the lift, and into both corners in front."""
    ring = [
        (0, 1.23),
        (-1.22, 0.72),
        (-1.33, 0.1),
        (-1.25, -0.3),
        (-1.15, -0.9),
        (-0.9, -1.22),
        (-0.42, -1.25),
        (0, -1.26),
        (0.42, -1.25),
        (0.9, -1.22),
        (1.15, -0.9),
        (1.25, -0.3),
        (1.33, 0.1),
        (1.22, 0.72),
        (0, 1.23),
    ]
    m.aisle(*ring)
    m.side_way("desk", (-1.55, 0.62), (-2.32, 0.64))
    m.side_way("lift", (-1.5, 0.5), (-1.72, LIFT - 0.22), (-2.05, LIFT - 0.22))
    m.side_way("coats", (1.62, 0.76), (2.1, 0.7))
    m.side_way("cafe", (-1.6, 0.1), (-2.01, -0.01), (-2.66, -0.02), (-2.7, -0.78), (-2.6, -1.12), (-1.95, -1.12))
    m.side_way("pets", (1.6, 0.12), (2.0, 0.05), (1.9, -0.6), (1.75, -1.2))
    m.spot("bellhop", -1.12, 1.2, turn=-60)
    with m.at(1.88, 0.42):
        d.chat(m)


def build(m):
    walls(m)
    flooring(m)
    carpet(m)
    ways(m)
    entrance(m)
    reception(m)
    coat_check(m)
    lift(m)
    pet_shop(m)
    with m.at(0, FOUNTAIN["y"]):
        fountain(m)
    cafe(m)
    pets_corner(m)
    seat_and_planter(m)
    with m.at(1.21, 1.37, turn=72):
        luggage_trolley(m)
    for s, y in ((-1, 1.45), (-1, -0.28), (-1, -1.6), (1, 1.72), (1, -0.45)):
        with m.at(s * W / 2, y, 1.1, turn=-s * 90):
            round_lamp(m)
