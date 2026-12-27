"""Above the coffee shop: on one side the newspaper is written and printed, on the other it is handed out, and there are sofas, stories
and bean games."""

import itertools
import math
from random import Random

import decor as d
import furniture as f
import gear as g
import study as st
from drawn import beam, dot, grained
from furniture import D, H, W
from lib import curve
from plants import broad_leaves, cactus, soil
from rough import mixed, mug, patchy, stone
from stagecraft import grid, lit
from study import DARK, PANEL, TIMBER, moulding
from telephones import monitor

SIDE, MAUVE, PLASTER = "#a4683f", "#a27c6d", "#c8b4a3"
OAK, FRAME = "#a88a70", "#5a3528"
SAND, SAND_LIGHT = "#d2c096", "#e6d8b4"
CARPET, CARPET_DARK, CARPET_LINE = "#86301b", "#6e161c", "#8f6029"
PRESS, PRESS_DARK, PRESS_EDGE = "#54535f", "#2f2d2b", "#7d776f"
IRON, BIN = "#66605a", "#5a544e"
RED_PHONE = ("#a8362a", "#74221e", "#c04a38")
SPLIT = 0.1
"""Where the carpet ends and the sand-colored floor begins."""
OFFICE, SLOPE = 0.275, (0.14, 0.76)
"""How high the floor of the writers' corner is, and from where to where the slope goes up to it."""
NEWS_DESK, NEWS_TOP = (1.1, 1.12), 0.22
"""Where the news desk is and how high, low enough for guests to see over it."""
BOOKCASE = (1.65, 1.02, 0.95)
"""Where along the left wall the middle of the bookcase is, how long and how high it is."""
SIGN = {"x": 0.79, "y": D / 2, "z": 1.37, "scale": 0.98}
"""The middle of the paper's sign, on the back wall between the partition and the door."""
WINDOWS = (
    f.Window("left", -0.5, 0.44, 1.12, 1.2, arch=0.56, bars=(0, 0), view=False),
    f.Window("left", 0.9, 0.56, 0.84, 1.08, arch=0.42, bars=(0, 0), view=False),
)
BOARDS = ((1.6, -0.15, -8), (1.19, -0.6, 7), (1.54, -1.03, -6), (1.1, -1.62, 10))
"""Where the stools with the bean games are, and how each board is turned."""
FANS = ((-2.48, 1.3, 1.3), (1.46, 1.35, 0.76))
"""Where they hang, and how large they are."""


# --- the room itself ---


def flecks(m, x1, x2, y1, y2, count, color, seed, long=0.026):
    """Short threads or scratches all over a floor, seen only from near."""
    luck = Random(seed)
    for _ in range(count):
        x, y, a = (
            luck.uniform(x1 + 0.02, x2 - 0.02),
            luck.uniform(y1 + 0.02, y2 - 0.02),
            luck.uniform(-0.5, 0.5) + 0.8 * luck.choice((-1, 1)),
        )
        half, wide = long * luck.uniform(0.3, 0.6), 0.0016
        dx, dy = math.cos(a), math.sin(a)
        rows = [[(x + t * half * dx - s * wide * dy, y + t * half * dy + s * wide * dx, 0.0034) for t in (-1, 1)] for s in (-1, 1)]
        m.sheet(rows, color(x, y))


def carpet(m, front, back):
    """Red, with golden lines that cross, on the left side. Lighter in the middle of the room and below the lamp, and a little worn."""
    left, right = -W / 2, SPLIT

    def red(at):
        far = math.hypot(at.x + 1.3, (at.y - 0.4) * 0.9) / 2.5 + 0.5 * (patchy(at.x, at.y, 0.45) - 0.5)
        return lit(mixed(CARPET, CARPET_DARK, far), at.x, at.y, ((-2.3, 1.2, "#b05a2e", 0.8),))

    m.sheet([[(x, y, 0.002) for x, y in row] for row in grid(left, right, front, back, 0.16)], red, blend=True)
    flecks(
        m,
        left,
        right,
        front,
        back,
        round(75 * (right - left) * (back - front)),
        lambda x, y: mixed("#6f1d18", "#9c422b", (x * 31 + y * 17) % 1),
        3,
        0.022,
    )
    low, high = front + 0.02 * (front > 0), back - 0.02  # so that no line comes through the strips of metal at the slope
    for slope in (-0.62, 0.62):
        for k in range(-10, 14):
            c = k * 0.42 - 0.4 - slope * (left + right) / 2
            for wide, z, color in ((0.038, 0.004, CARPET_DARK), (0.026, 0.006, CARPET_LINE), (0.009, 0.0075, "#a37534")):
                edges = []
                for t in (-wide, wide):  # each of its two edges ends right at the border
                    ends = sorted(max(left, min(right, (y - c - t) / slope)) for y in (low, high))
                    edges.append([(x, slope * x + c + t, z) for x in ends])
                if all(b[0] - a[0] > 0.02 for a, b in edges):
                    m.sheet(edges, color)
    with m.at(SPLIT - 0.02, (front + back) / 2, 0.009):
        f.flat(m, 0.04, back - front, CARPET_LINE)


def paint(m, x1, x2, z1, z2, color, step=0.1, openings=()):
    """What a wall that faces -Y is painted with: a function of X and Z that blends from place to place. It has holes for windows,
    whose stones hide the edges of them."""

    def is_open(x, z):
        for w in openings:
            x_in, z_in = abs(x - w.along) / (w.w / 2), z - w.z
            if x_in < 1 and z_in > 0 and (z_in < w.h - w.arch or math.hypot(x_in, (z_in - w.h + w.arch) / w.arch) < 1):
                return True
        return False

    for low, high in itertools.pairwise(grid(x1, x2, z1, z2, step)):
        for (a, b), (c, e) in zip(itertools.pairwise(low), itertools.pairwise(high)):
            if not openings or not any(is_open(*corner) for corner in (a, b, c, e)):
                m.sheet([[(x, -0.004, z) for x, z in row] for row in ((a, b), (c, e))], lambda at: color(at.x, at.z), blend=True)


def golden(x, z):
    """The wall on the left: golden brown between and above the windows, where the lamp lights it, and darker away from there."""
    near = math.hypot(x - 0.28, (z - 1.3) * 1.2)
    worn = 0.35 * (patchy(x, z, 0.35) - 0.5)
    return mixed("#c98d50", mixed(SIDE, "#864e30", (near - 0.5) / 1.7 + worn), near / 0.75)


def plaster(x, z):
    color = mixed(PLASTER, "#b39c8a", 0.9 * patchy(x, z, 0.5, 2) - 0.15)
    return lit(color, x, z * 1.1, ((-2.45, 1.75, "#ecd9c2", 0.8),))


def mauve(x, z):
    """The back wall on the right, with the light of the fan beside the door, and of the lamp on the other side of it."""
    color = mixed(MAUVE, "#8f6a5a", 0.9 * patchy(x, z, 0.5, 5) - 0.15)
    return lit(color, x, z, ((2.75, 1.05, "#e2bd9a", 0.42), (1.5, 1.4, "#d0a78c", 0.45)))


def mauve_side(x, z):
    """The wall on the right, darker toward the viewer."""
    color = mixed("#ab8570", "#94705d", 0.55 * (x + 2.2) / 4.4 + 0.8 * patchy(x, z, 0.5, 8) - 0.25)
    return lit(color, x, z, ((-2.2, 1.15, "#d9b190", 0.75),))


def bricks(m):
    """Groups of bricks that show through the plaster of the wall on the left, which faces -Y here."""
    for i, (x, z, count) in enumerate(
        (
            (-1.8, 1.5, 3),
            (-1.62, 0.72, 5),
            (-1.3, 1.72, 2),
            (0.27, 1.63, 3),
            (0.27, 1.12, 2),
            (1.5, 1.66, 3),
            (-2.0, 0.3, 2),
            (-1.35, 0.34, 3),
            (-2.0, 1.1, 2),
        )
    ):
        for k in range(count):
            row, wide = (k + 1) // 2, 0.165 - 0.03 * ((k * 7 + i) % 3 == 0)
            with m.at(x + (k % 2) * 0.18 - (row % 2) * 0.085, -0.002, z - row * 0.088, lean=2.5 * math.sin(i * 3 + k)):
                outline = [
                    (a * wide / 2 + b, c * 0.037 + e)
                    for a, b, c, e in (
                        (-1, 0.012, -1, 0),
                        (1, -0.01, -1, 0),
                        (1, 0, -1, 0.01),
                        (1, 0, 1, -0.012),
                        (1, -0.014, 1, 0),
                        (-1, 0.01, 1, 0),
                        (-1, 0, 1, -0.01),
                        (-1, 0, -1, 0.012),
                    )
                ]
                with m.at(0, -0.0035):  # mortar around it, where the plaster has come off
                    m.slab([(a * 1.13, b * 1.32) for a, b in outline], 0.003, "#875632")
                stone(m, outline, 0.02, ("#a26e40", "#98663a", "#aa7846", "#8f5e36")[(i * 3 + k) % 4], rounds=((1, 0), (1, 0.55), (0.9, 1)))


def arched_window(m, w, h, arch, seed=0):
    """Its rough stones, a pane with two streaks of light, and heavy dark timber across it. On a wall facing -Y, with the bottom middle
    of the opening at the origin."""
    tones, count = ("#9c7860", "#8c6850", "#ab846a", "#94705a"), 11
    rounds = ((1, 0), (1, 0.6), (0.95, 0.9), (0.86, 1))
    rows, inner = 4, w / 2 - 0.045  # so far in that the wall's own frame is hidden
    mortar = "#5c4436"
    for s in (-1, 1):
        with m.at(s * (inner + 0.075), 0.007):
            m.box(0.13, 0.15, h - arch, mortar)
        for k in range(rows):
            low, high = k * (h - arch) / rows + 0.005, (k + 1) * (h - arch) / rows - 0.005
            outer = w / 2 + (0.15, 0.19, 0.165)[(k + seed) % 3]
            block = [
                (inner, low),
                (outer - 0.015, low),
                (outer, low + 0.02),
                (outer - 0.006, high - 0.02),
                (outer - 0.02, high),
                (inner, high),
            ]
            with m.at(0, 0.07):
                stone(
                    m,
                    block if s > 0 else [(-x, z) for x, z in reversed(block)],
                    0.17 + 0.014 * ((k + s) % 2),
                    tones[(k * 3 + s + seed) % 4],
                    rounds,
                )
    for k in range(count):
        a1, a2 = (math.pi * (k + e) / count for e in (0.035, 0.965))
        out = 0.19 if k == count // 2 else (0.15, 0.17)[k % 2]
        turns = [a1 + (a2 - a1) * j / 3 for j in range(4)]
        under = [(inner * math.cos(a), h - arch + (arch - 0.045) * math.sin(a)) for a in turns]
        outer = [((w / 2 + out) * math.cos(a), h - arch + (arch + out) * math.sin(a)) for a in turns]
        with m.at(0, 0.07):
            stone(m, [*outer, *reversed(under)], 0.17 + 0.016 * (k % 2), tones[(k * 3 + seed) % 4], rounds)
    luck = Random(seed + 47)
    spots = [(s * (w / 2 + 0.06), (k + 0.5) * (h - arch) / rows) for s in (-1, 1) for k in range(rows)]
    spots += [
        ((w / 2 + 0.06) * math.cos(a), h - arch + (arch + 0.06) * math.sin(a)) for a in (math.pi * (k + 0.5) / count for k in range(count))
    ]
    for x, z in luck.sample(spots, 13):  # cracks and pits in some of them
        with m.at(x + luck.uniform(-0.02, 0.02), -0.1165, z + luck.uniform(-0.02, 0.02), lean=luck.uniform(0, 360)):
            line = [(t * 0.014, 0.004 * math.sin(t * 2.1 + x * 9)) for t in range(-2, 3)]
            m.sheet([[(a, 0, b + e * (2.2 - abs(a) / 0.014) * 0.0011) for a, b in line] for e in (-1, 1)], "#5e4636")
            for _ in range(3):
                with m.at(luck.uniform(-0.035, 0.035), 0, luck.uniform(-0.035, 0.035)):
                    dot(m, luck.uniform(0.0025, 0.005), luck.choice(("#6e5442", "#b8957a")), corners=6)
    for a1, a2 in itertools.pairwise(math.pi * k / 16 for k in range(17)):
        ring = [
            (o * math.cos(a), h - arch + (o - w / 2 + arch) * math.sin(a))
            for o, a in ((inner + 0.13, a1), (inner + 0.13, a2), (inner + 0.01, a2), (inner + 0.01, a1))
        ]
        with m.at(0, -0.06):
            m.slab(ring, 0.142, mortar)
    top = [(w / 2 * math.cos(a), h - arch + arch * math.sin(a)) for a in (math.pi * k / 24 for k in range(25))]
    with m.at(0, 0.035):
        m.slab([(-w / 2, 0), (w / 2, 0), *top], 0.004, "#a9cfd9", material="glow")
    with m.at(0, 0.032):
        for x, wide in ((-0.4, 0.13), (-0.21, 0.055)):
            low, high, run = 0.17 * h, 0.72 * h, 0.4 * w
            x *= w / 0.9
            m.slab([(x, low), (x + wide, low), (x + wide + run, high), (x + run, high)], 0.002, "#cfe7ec", material="glow")
    foot, wood = (0, 0.33 * h), "#4a3830"

    def edge(angle):
        """Where a line from the foot of the timber, so many degrees from straight up, meets the arch."""
        a, far = math.radians(angle), 0.0
        while math.hypot(far * math.sin(a) / (w / 2), max(0, foot[1] + far * math.cos(a) - h + arch) / arch) < 1:
            far += 0.01
        return far * math.sin(a), foot[1] + far * math.cos(a)

    for k, ((x1, z1), (x2, z2), wide) in enumerate(
        (
            (foot, edge(-36), 0.062),
            (foot, edge(36), 0.062),
            (foot, (-w / 2, 0.12 * h), 0.062),
            (foot, (w / 2, 0.12 * h), 0.062),
            ((-w / 2, 0.035), (w / 2, 0.035), 0.07),
            ((0, 0), (0, h), 0.078),
        )
    ):
        with m.at(x1, 0.005 - 0.004 * (k == 5), z1, lean=math.degrees(math.atan2(x2 - x1, z2 - z1))):
            beam(m, wide, 0.055, math.hypot(x2 - x1, z2 - z1), wood, k + seed, 0.009, 3, sides=("front",))


def window_seat(m, length):
    """Below the windows, along a wall that faces -Y."""
    with m.at(0, -0.12):
        m.box(length, 0.22, 0.35, FRAME)
        m.box(length + 0.02, 0.27, 0.05, DARK, bevel=0.012)
        with m.at(0, -0.02, 0.35):
            beam(m, length + 0.06, 0.31, 0.045, "#744634", 2, 0.015, 6, 3)
        count = 5
        for k in range(count):
            with m.at((k + 0.5) * length / count - length / 2, -0.112, 0.08):
                m.box(length / count - 0.05, 0.02, 0.24, "#4f2e23", bevel=0.008)
                with m.at(0, -0.012, 0.035):
                    beam(m, length / count - 0.12, 0.014, 0.17, "#684032", k, 0.006, 3, sides=("front",))


def doorway(m, x, w, h):
    """Heavy timber around the door in the back wall, with a wooden fan over it, and the stairs behind."""
    wood = "#5d3c2e"
    with m.at(x, D / 2):
        for s in (-1, 1):
            with m.at(s * (w / 2 + 0.07), -0.05):
                beam(m, 0.14, 0.14, h, "#55362a", 3 + s, 0.018, 3, 1, sides=("front", "left", "right"))
                m.box(0.17, 0.17, 0.12, DARK, bevel=0.015)
                with m.at(z=h - 0.06):
                    m.box(0.16, 0.16, 0.05, DARK, bevel=0.012)
                with m.at(0, -0.072, 0.18):
                    beam(m, 0.07, 0.012, h - 0.32, "#684635", 6 + s, 0.005, 2, sides=("front",))
        with m.at(0, -0.07, h):
            beam(m, w + 0.42, 0.2, 0.05, DARK, 8, 0.015, 2)
            with m.at(z=0.05):
                beam(m, w + 0.32, 0.17, 0.06, wood, 9, 0.015, 3, 1)
        with m.at(0, -0.04, h + 0.11):
            half = [math.pi * k / 20 for k in range(21)]
            m.slab([(0.34 * math.cos(a), 0.28 * math.sin(a)) for a in half], 0.03, "#3a2019")
            for r, out, color in ((0.042, 0.0, wood), (0.016, 0.034, "#7a5240")):
                m.tube(
                    [((0.37 + 0.018 * (out > 0)) * math.cos(a), -0.015 - out, (0.31 + 0.018 * (out > 0)) * math.sin(a)) for a in half],
                    r,
                    color,
                )
            for k in range(1, 6):
                a = math.pi * k / 6
                m.tube([(0.05 * math.cos(a), -0.01, 0.04 * math.sin(a)), (0.34 * math.cos(a), -0.01, 0.28 * math.sin(a))], 0.02, TIMBER)
            with m.at(0, -0.02, 0.02):
                m.ball(0.06, wood, scale=(1, 0.5, 1))
                m.ball(0.03, "#7a5240", scale=(1, 1.2, 1))
        for s in (-1, 1):  # beside the stairs, up to the wall behind them
            m.sheet([[(s * 1.1, 0.545 - s * t, z) for t in (-0.435, 0.435)] for z in (0, h)], "#5a2230")
        # An orange wall beside the stairs down, and a handrail that guests pass in front of.
        with m.at(0, 0.955):
            m.slab([(-0.75, 0), (0.75, 0), (0.75, 1.05), (-0.75, 0.3)], 0.02, "#b5562e")
            m.tube([(-0.75, -0.012, 0.3), (0.75, -0.012, 1.05)], 0.02, "#7a2c24", sides=6)
            m.tube([(-0.72, -0.34, 0.17), (0.76, -0.34, 0.77)], 0.032, "#4a5670")
            for k in range(3):
                m.tube([(-0.45 + k * 0.3, -0.34, 0.0), (-0.45 + k * 0.3, -0.34, 0.27 + k * 0.122)], 0.014, "#39435a")
                with m.at(-0.45 + k * 0.3, -0.34, 0.004):
                    m.cyl(0.03, 0.01, "#39435a", sides=12)
        # Its steps are flat, as guests walk there, and painted: darker the lower they are, each with a light edge.
        for k, color in enumerate(("#d9c4a8", "#c6ad90", "#ad9377", "#937a62", "#79634f")):
            with m.at(0, 0.14 + k * 0.16):
                m.box(1.2, 0.13, 0.004, color)
                with m.at(0, -0.056):
                    m.box(1.2, 0.018, 0.006, mixed(color, "#ffffff", 0.22))


def open_frame(m, y1, y2, high, rails, slats=0):
    """A wooden partition along Y that can be looked through: two posts, with rails at some heights and slanted slats between the
    upper two."""
    middle, long = (y1 + y2) / 2, y1 - y2
    for y in (y1, y2):
        with m.at(SPLIT, y):
            beam(m, 0.095, 0.095, high, OAK, round(y * 9), 0.014, 3, 2, sides=("front", "left", "right"))
            m.box(0.12, 0.12, 0.07, "#86664f", bevel=0.014)
            with m.at(z=high - 0.02):
                m.box(0.13, 0.13, 0.04, "#b89a80", bevel=0.012)
    for z, thick in rails:
        with m.at(SPLIT, middle, z):
            beam(m, 0.075, long, thick, "#b08f74", round(z * 20), 0.012, 3, 1, sides=("top", "left", "right"))
        for y, s in ((y1, 1), (y2, -1)):  # pegs that hold it
            for side in (-1, 1):
                with m.at(SPLIT + side * 0.046, y, z + thick / 2), m.at(lean=side * 90):
                    m.cyl(0.014, 0.012, "#6b4c3a", sides=8)
            if thick > 0.05 and z > 0.5:  # and a brace below its ends
                m.tube([(SPLIT, y - s * 0.03, z - 0.13), (SPLIT, y - s * 0.15, z + 0.01)], 0.018, "#86664f")
    for k in range(slats):
        with m.at(SPLIT, y2 + long * (k + 0.5) / slats, high * 0.47, turn=35):
            beam(m, 0.14, 0.02, high * 0.5, ("#7d6058", "#8a6b5e")[k % 2], k, 0.006, 3, sides=("front",))


def rail_by_the_slope(m):
    front, back = SLOPE[0] + 0.05, SLOPE[1] + 0.02
    for y, bottom, high in ((back, 0, OFFICE + 0.34), (front, 0, 0.36)):
        with m.at(SPLIT, y, bottom):
            m.lathe(
                [(0.06, 0), (0.06, 0.05), (0.04, 0.08), (0.045, high * 0.55), (0.036, high - 0.05), (0.055, high - 0.02), (0.03, high)],
                "#432920",
                sides=12,
            )
            with m.at(z=high + 0.035):
                m.ball(0.056, "#55362a", sides=12)
    for z1, z2, thick in ((OFFICE + 0.26, 0.28, 0.03), (OFFICE + 0.12, 0.15, 0.02)):
        m.tube([(SPLIT, back, z1), (SPLIT, front, z2)], thick, "#432920")


# --- furniture ---


def beans(m, luck, count, wide):
    """So many of them in a heap around the origin."""
    for k in range(count):
        a, far = k * 2.4 + luck.uniform(-0.3, 0.3), wide * math.sqrt((k + 0.3) / max(4, count))
        with m.at(far * math.cos(a), far * math.sin(a), turn=luck.uniform(0, 90)):
            m.lathe([(0.0056, 0), (0.005, 0.004), (0, 0.0066)], luck.choice(("#f4e6b0", "#7a2f24", "#5f7a3a")), sides=6, squash=0.8)


def mancala(m, turn, seed, spilled=0):
    """A stool with a board full of little pits, and beans in them as in the middle of a game. Some may have been `spilled` beside it."""
    luck = Random(seed)
    for k in range(4):
        a = math.radians(45 + k * 90)
        x, y = math.cos(a), math.sin(a)
        m.tube([(0.175 * x, 0.175 * y, 0.01), (0.15 * x, 0.15 * y, 0.1), (0.12 * x, 0.12 * y, 0.2)], 0.015, "#4c5260")
        with m.at(0.177 * x, 0.177 * y, 0.01):
            m.ball(0.022, "#2f333c", scale=(1, 1, 0.6), sides=8)
    with m.at(z=0.175):
        m.lathe([(0.17, 0), (0.205, 0.012), (0.213, 0.035), (0.2, 0.058), (0.18, 0.065), (0, 0.065)], "#8a5a4e", sides=24)
        with m.at(z=0.018):
            m.lathe([(0.211, 0), (0.22, 0.009), (0.211, 0.018)], "#6b4038", sides=24)
        for k in range(18):  # tacks that hold its leather
            with m.at(0.2105 * math.cos(math.tau * k / 18), 0.2105 * math.sin(math.tau * k / 18), 0.043):
                m.ball(0.0065, "#c99a3a", sides=6)
    with m.at(z=0.24, turn=turn):
        for w, depth, z, h, r, color in ((0.4, 0.21, 0, 0.018, 0.03, "#cc6a10"), (0.386, 0.196, 0.016, 0.02, 0.028, "#e07a10")):
            with m.at(z=z):
                st.rounded(m, w, depth, h, r, color)
        with m.at(z=0.036):
            st.rounded(m, 0.38, 0.19, 0.0115, 0.025, "#ffc61a")
        with m.at(z=0.0475):
            for s in (-1, 1):
                with m.at(s * 0.157):
                    m.lathe([(0.021, 0), (0.021, 0.002), (0, 0.002)], "#d98a10", sides=12, squash=2.6)
                    for y in (-0.024, 0.018):
                        with m.at(0, y, 0.002):
                            beans(m, luck, luck.randint(0, 4), 0.012)
                for i in range(5):
                    with m.at(-0.105 + i * 0.0525, s * 0.042):
                        m.cyl(0.021, 0.0015, "#a85f10", sides=12)
                        m.cyl(0.0175, 0.0025, "#d98a10", sides=12)
                        with m.at(z=0.0025):
                            beans(m, luck, luck.choice((0, 0, 1, 2, 2, 3, 4)), 0.0115)
        if spilled:
            with m.at(0.05, -0.135):
                beans(m, luck, spilled, 0.03)


def bend(a):
    """The middle line of the news desk at an angle from its front: the place there, and the direction outward."""
    x, y = 0.625 * math.sin(a), -0.43 * math.cos(a)
    out = (x / 0.625**2, y / 0.43**2)
    long = math.hypot(*out)
    return (x, 0.28 + y), (out[0] / long, out[1] / long)


def arc_plate(m, a1, a2, inner, outer, h, color, r: float = 0):
    """A plate bent along that line, from one angle to another, so far to its inner and outer side. Its ends are cut square, and
    their outer corners have a radius of `r`."""
    count = 40
    line = [bend(math.radians(a1 + (a2 - a1) * k / count)) for k in range(count + 1)]
    steps = [0, *itertools.accumulate(math.dist(a[0], b[0]) for a, b in itertools.pairwise(line))]
    front = []
    for along, (point, out) in zip(steps, line):
        near = min(along, steps[-1] - along)
        cut = r - math.sqrt(r * r - (r - near) ** 2) if near < r else 0
        front.append((point[0] + out[0] * (outer - cut), point[1] + out[1] * (outer - cut)))
    back = [(point[0] + out[0] * inner, point[1] + out[1] * inner) for point, out in reversed(line)]
    m.loft([[(x, y, z) for x, y in (*front, *back)] for z in (0, h)], color)


def news_desk(m):
    """Bent around whoever stands behind it, with panels and a plinth below a top that stands out."""
    arc_plate(m, -36, 71, -0.1, 0.095, 0.04, DARK)
    with m.at(z=0.04):
        arc_plate(m, -37, 72, -0.115, 0.11, NEWS_TOP - 0.08, PANEL)
    with m.at(z=NEWS_TOP - 0.052):
        arc_plate(m, -38, 73, -0.125, 0.125, 0.014, DARK)
    with m.at(z=NEWS_TOP - 0.04):
        arc_plate(m, -39, 74, -0.15, 0.155, 0.034, "#a87a50", 0.05)
    top = "#7d5c3e"
    with m.at(z=NEWS_TOP - 0.006):
        arc_plate(m, -38.6, 73.6, -0.145, 0.15, 0.005, mixed(top, "#2c1a10", 0.3), 0.047)
    for k in range(4):  # planks that bend along with it, worn toward the guests
        tone = (top, mixed(top, "#3a2418", 0.14), mixed(top, "#ffe8d0", 0.08), mixed(top, "#3a2418", 0.06))[k]
        inner, outer = (-0.143 + 0.0732 * k + 0.0015, -0.143 + 0.0732 * (k + 1) - 0.0015)
        start, end = (-34, 69) if k == 3 else (-36.5, 71.5)  # short of the round corners
        line = [bend(math.radians(start + (end - start) * j / 30)) for j in range(31)]
        rows = [
            [(x + out * dx, y + out * dy, NEWS_TOP + 0.0004) for (x, y), (dx, dy) in line] for out in (outer, (inner + outer) / 2, inner)
        ]
        m.sheet(
            rows,
            lambda at, tone=tone, k=k: mixed(mixed(tone, "#4a2f1e", 0.8 * (patchy(at.x, at.y, 0.12, k) - 0.4)), "#c29a70", 0.12 * (k == 3)),
            blend=True,
        )
    for k in range(9):  # grain that follows the bend
        start, out = -34 + (k * 41) % 62, -0.12 + 0.028 * k
        line = [bend(math.radians(start + (26 + k % 3 * 8) * j / 10)) for j in range(11)]
        wide = [0.0005 + 0.002 * math.sin(math.pi * j / 10) for j in range(11)]
        rows = [
            [(x + (out + t * s) * dx, y + (out + t * s) * dy, NEWS_TOP + 0.0012) for ((x, y), (dx, dy)), t in zip(line, wide)]
            for s in (1, -1)
        ]
        m.sheet(rows, mixed(top, "#4a2c18", 0.4))
    count = 5
    for k in range(count):
        a1, wide = -35 + k * 105 / count, 105 / count
        with m.at(z=0.055):
            arc_plate(m, a1 + 1.5, a1 + wide - 1.5, 0.1, 0.12, 0.105, "#7d5139")
        with m.at(z=0.07):
            arc_plate(m, a1 + 3.5, a1 + wide - 3.5, 0.11, 0.124, 0.075, "#4f2f22")
        with m.at(z=0.076):
            arc_plate(m, a1 + 4.6, a1 + wide - 4.6, 0.11, 0.129, 0.063, ("#6b4532", "#744c37")[k % 2])
    for a, s in ((-37, -1), (72, 1)):  # a panel in each end
        (x, y), (dx, dy) = bend(math.radians(a))
        with m.at(x, y, 0.06, turn=math.degrees(math.atan2(dy, dx)) + 90), m.at(s * 0.004):
            m.box(0.02, 0.16, 0.1, "#7d5139", bevel=0.006)


# --- the press ---


def newspaper(m):
    """Folded, lying on the origin and readable from -Y: its leaves, a name, a picture and three columns of lines."""
    for k in range(4):
        with m.at(0.0012 * (k % 2), 0.002 * k, 0.0045 * k):
            m.box(0.22, 0.27 - 0.004 * k, 0.0038, ("#d9d6cc", "#f2f2ee")[k % 2])
    m.tube([(-0.109, -0.134, 0.0088), (0.109, -0.134, 0.0088)], 0.0088, "#f2f2ee", sides=8)
    with m.at(0, 0, 0.0184):

        def block(x, y, w, d, color, z=0.0):
            m.sheet([[(x + a * w / 2, y + b * d / 2, z) for a in (-1, 1)] for b in (-1, 1)], color)

        for k, wide in enumerate((0.02, 0.014, 0.008, 0.02, 0.02, 0.018, 0.022)):  # its name, in thick letters
            block(-0.083 + 0.0275 * k, 0.106, wide, 0.026, PRESS_DARK)
        for y in (0.125, 0.086):
            block(0, y, 0.196, 0.0025, PRESS_DARK)
        block(-0.036, 0.022, 0.118, 0.098, "#7f8794")
        block(-0.036, 0.022, 0.112, 0.092, "#b9c4d0", 0.0007)
        block(-0.036, -0.004, 0.112, 0.04, "#8b95a3", 0.0014)
        block(-0.05, 0.02, 0.03, 0.046, "#5d6672", 0.0021)
        for column, x in enumerate((-0.068, 0.0, 0.066)):
            for k in range(13 if column == 2 else 6):
                y = 0.072 - k * 0.0135 if column == 2 else -0.042 - k * 0.0135
                block(x - 0.004 * (k % 4 == 3), y, 0.056 - 0.012 * (k % 4 == 3), 0.0048, "#8f929a" if k else "#4a4c54")


def belt(m, length):
    """Runs along +X from the origin, between two rails. The game puts newspapers on it that go along: see INTO and OUT_OF in
    src/render/roomParts.ts."""
    with m.at(length / 2):
        m.box(length, 0.38, 0.07, PRESS)
        for s in (-1, 1):
            with m.at(0, s * 0.2, -0.025):
                m.box(length, 0.035, 0.13, PRESS_DARK, bevel=0.01)
                with m.at(0, s * 0.02, 0.085):
                    m.box(length, 0.012, 0.018, PRESS_EDGE)
                with m.at(0, s * 0.0185, 0.012):
                    m.box(length - 0.03, 0.006, 0.014, "#4a4741")
    for k in range(round(length / 0.045)):  # stitches along both edges of the belt
        for y in (-0.168, 0.168):
            with m.at(0.02 + k * 0.045, y, 0.0705):
                f.flat(m, 0.024, 0.004, "#8785a0")
    for k in range(round(length / 0.2)):  # bolts along its sides, with a plate below each
        for s in (-1, 1):
            with m.at(0.1 + k * 0.2, s * 0.2175, 0.02), m.at(tilt=s * -90):
                m.cyl(0.0135, 0.004, "#4a4741", sides=12)
                m.cyl(0.009, 0.009, PRESS_EDGE, sides=6)


def legs(m, h, wide=0.3):
    """Two iron feet across, bolted to the floor, with crossed braces between them."""
    for s in (-1, 1):
        with m.at(0, s * wide / 2):
            for x in (-0.028, 0.028):  # an iron beam with a groove
                with m.at(x):
                    m.box(0.014, 0.06, h, PRESS_DARK, bevel=0.003)
            m.box(0.05, 0.03, h, "#3b3835")
            m.box(0.13, 0.1, 0.02, PRESS_DARK, bevel=0.006)
            for x in (-0.048, 0.048):
                with m.at(x, s * 0.03, 0.02):
                    m.cyl(0.0095, 0.008, PRESS_EDGE, sides=6)
            with m.at(z=h - 0.045):
                m.box(0.09, 0.07, 0.022, "#4a4741", bevel=0.004)
        m.tube([(0, -s * wide / 2, 0.06), (0, s * wide / 2, h - 0.07)], 0.009, PRESS, sides=6)
    with m.at(-0.012, 0, (h - 0.01) / 2, lean=90):
        m.cyl(0.02, 0.024, PRESS_EDGE, sides=10)


def printing_press(m):
    """Papers come out of a hatch, go below the roller and land in a bin."""
    with m.at(-3.05, -0.55, 0.64, turn=-42, lean=10):
        belt(m, 1.6)
        with m.at(turn=90):  # they come out of a low cover, through a curtain of rubber strips

            def cover(grow, deep, y, color):
                arch = [((0.215 + grow) * math.cos(a), 0.07 + (0.1 + grow) * math.sin(a)) for a in (math.pi * k / 14 for k in range(15))]
                with m.at(0, y):
                    m.slab([(-0.215 - grow, -0.03), (0.215 + grow, -0.03), *arch], deep, color, back_face=True)

            cover(0, 0.17, -0.06, IRON)
            cover(0.014, 0.03, -0.075, PRESS_EDGE)
            cover(-0.02, 0.01, -0.078, "#1d1b1a")
            for k in range(7):
                with m.at(-0.171 + k * 0.057, -0.082, 0.072):
                    m.box(0.05, 0.006, 0.05 + 0.045 * math.cos((k - 3) * 0.42), ("#3a3836", "#454240")[k % 2])
            for a in (30, 70, 110, 150):
                with m.at(0.222 * math.cos(math.radians(a)), -0.076, 0.07 + 0.107 * math.sin(math.radians(a)), tilt=90):
                    m.cyl(0.007, 0.005, "#b0a99e", sides=6)
        for x in (0.4, 0.85, 1.3):  # the wheels on its side
            with m.at(x, -0.215, 0), m.at(tilt=90):
                m.lathe([(0.062, 0), (0.062, 0.012), (0.05, 0.016), (0.022, 0.012), (0.022, 0.022), (0, 0.022)], "#22222c", sides=16)
    for x, y, h in ((-2.72, -0.86, 0.5), (-2.17, -1.36, 0.4)):
        with m.at(x, y, turn=-42):
            legs(m, h)
    with m.at(-1.72, -1.68):
        m.box(0.42, 0.68, 0.06, "#252320", bevel=0.015)
        m.box(0.34, 0.62, 0.5, PRESS_DARK, bevel=0.03)
        with m.at(0, -0.312, 0.1):  # its front: a plate with bolts, a dial and two buttons
            m.box(0.25, 0.012, 0.32, "#454039", bevel=0.005)
            for x in (-0.1, 0.1):
                for z in (0.025, 0.295):
                    with m.at(x, -0.008, z), m.at(tilt=90):
                        m.cyl(0.011, 0.008, PRESS_EDGE, sides=6)
            with m.at(0, -0.006, 0.21), m.at(tilt=90):
                m.cyl(0.055, 0.016, f.GOLD, sides=16)
                m.cyl(0.045, 0.019, f.PAPER, sides=16)
            m.tube([(0, -0.028, 0.205), (0.024, -0.028, 0.235)], 0.004, "#a8301f", sides=5)
            for x, color, glow in ((-0.045, "#c9402c", "body"), (0.045, "#7fe08a", "glow")):
                with m.at(x, -0.006, 0.09), m.at(tilt=90):
                    m.cyl(0.02, 0.018, color, sides=12, material=glow)
        with m.at(0, -0.34, 0.55), m.at(tilt=-90):
            m.cyl(0.13, 0.68, IRON, sides=24)
            for z in (-0.004, 0.659):  # rings that stand out a little, or their ends would flicker
                with m.at(z=z):
                    m.cyl(0.137, 0.025, PRESS_EDGE, sides=24)
            with m.at(z=-0.02):
                m.cyl(0.05, 0.72, PRESS_DARK, sides=12)
            for k in range(9):  # bright streaks where it is worn
                angle, start, long = math.radians(242 + (k * 29) % 66), 0.1 + (k * 0.17) % 0.36, 0.06 + 0.03 * (k % 3)
                streak = [
                    [(0.1315 * math.cos(angle + t), 0.1315 * math.sin(angle + t), z) for z in (start, start + long)] for t in (0.03, 0)
                ]
                m.sheet(streak, "#8b857c")
        with m.at(-0.185, 0.1, 0.32):  # pots of ink on a shelf at its side, and a hose from them to the roller
            m.box(0.09, 0.3, 0.02, PRESS_EDGE, bevel=0.005)
            for k, color in enumerate(("#22262e", "#a8301f", "#2f56a8")):
                with m.at(0, (k - 1) * 0.09, 0.02):
                    m.lathe([(0.03, 0), (0.033, 0.006), (0.033, 0.05), (0.022, 0.058), (0.022, 0.066), (0, 0.066)], "#c9c4b8", sides=12)
                    with m.at(z=0.016):
                        m.lathe([(0.0332, 0), (0.0342, 0.002), (0.0342, 0.026), (0.0332, 0.028)], color, sides=12)
        with m.at(0.19, 0, 0.36, lean=14):  # a shield behind the roller
            m.box(0.04, 0.66, 0.38, "#4a4641", bevel=0.012)
            with m.at(z=0.36):
                m.box(0.055, 0.69, 0.035, PRESS_EDGE, bevel=0.01)
            with m.at(-0.02, 0, 0, turn=-90):  # what the roller sees of it: a frame, two ribs, bolts and worn streaks
                for x, z, w, h in ((-0.305, 0.13, 0.03, 0.23), (0.305, 0.13, 0.03, 0.23), (0, 0.13, 0.58, 0.03), (0, 0.33, 0.58, 0.03)):
                    with m.at(x, -0.003, z):
                        m.box(w, 0.01, h, "#5b5650", bevel=0.002)
                for x in (-0.1, 0.1):
                    with m.at(x, -0.003, 0.16):
                        m.box(0.025, 0.01, 0.17, "#5b5650", bevel=0.002)
                for x, z in (
                    (-0.305, 0.145),
                    (-0.305, 0.245),
                    (-0.305, 0.345),
                    (0.305, 0.145),
                    (0.305, 0.245),
                    (0.305, 0.345),
                    (-0.1, 0.345),
                    (0.1, 0.345),
                ):
                    with m.at(x, -0.007, z, tilt=90):
                        m.cyl(0.009, 0.007, PRESS_EDGE, sides=6)
                for x, z, long, lean in ((-0.22, 0.2, 0.07, 24), (-0.03, 0.23, 0.06, 18), (0.03, 0.19, 0.045, 26), (0.2, 0.22, 0.08, 20)):
                    with m.at(x, -0.0025, z, lean=lean):
                        m.sheet([[(a, 0, b) for a in (-0.0025, 0.0025)] for b in (0, long)], "#6e675f")
        for y in (-0.352, 0.352):  # what its axle turns in, bolted on
            with m.at(0, y, 0.4):
                m.box(0.13, 0.03, 0.15, "#4a4741", bevel=0.01)
                for x in (-0.045, 0.045):
                    with m.at(x, -0.016, 0.03), m.at(tilt=90):
                        m.cyl(0.011, 0.007, PRESS_EDGE, sides=6)
            with m.at(0, y, 0.55), m.at(tilt=90), m.at(z=-0.016):
                m.lathe([(0.066, 0), (0.07, 0.004), (0.07, 0.028), (0.062, 0.032), (0.05, 0.032)], "#5b5751", sides=20)
        for k in range(6):  # slots that let the heat out
            with m.at(0.171, -0.2 + k * 0.05, 0.1, turn=90):
                m.box(0.028, 0.01, 0.1, "#1c1b19")
        for z in (0.075, 0.47):  # rivets along its edges
            for k in range(9):
                with m.at(-0.13 + k * 0.0325, -0.3125, z), m.at(tilt=90):
                    m.lathe([(0.006, 0), (0.004, 0.003), (0, 0.004)], PRESS_EDGE, sides=8)
        pipe = [(0.15, -0.3, 0.02), (0.2, -0.33, 0.06), (0.205, -0.33, 0.3), (0.17, -0.33, 0.42), (0.1, -0.335, 0.45)]
        m.tube(curve(pipe, 14), 0.014, "#9a6a3a", sides=8)
        for x, y, z in pipe[1:4]:
            with m.at(x, y, z - 0.01):
                m.cyl(0.0205, 0.02, "#b98a4a", sides=10)
        with m.at(0.205, -0.345, 0.2), m.at(tilt=90):  # its tap
            m.cyl(0.006, 0.03, PRESS_EDGE, sides=6)
            with m.at(z=0.03):
                m.ring(0.024, 0.005, "#b8322a")
    with m.at(-1.55, -1.7, 0.26):
        belt(m, 1.15)
        with m.at(1.14, -0.19, 0.03), m.at(tilt=-90):
            m.cyl(0.036, 0.38, PRESS, sides=12)
    for x in (-1.28, -0.6):
        with m.at(x, -1.7):
            legs(m, 0.25)
    with m.at(-0.18, -1.7):  # the bin, wider at its top
        sides = ((0.17, 0.2, 0), (0.225, 0.265, 0.17), (0.205, 0.245, 0.17), (0.155, 0.185, 0.03))
        corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        m.loft([[(x * w, y * d, z) for x, y in corners] for w, d, z in sides], lambda face: BIN if face.normal.z < 0.5 else "#3d3935")
        rim = [(x * 0.215, y * 0.255, 0.172) for x, y in (*corners, corners[0])]
        for a, b in itertools.pairwise(rim):
            m.tube([a, b], 0.012, "#6e675f")
            for t in (0.2, 0.5, 0.8):  # folded ribs and rivets on each side
                x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                m.tube([(x * 1.045, y * 1.035, 0.15), (x * 0.86, y * 0.86, 0.01)], 0.007, "#6e675f", sides=6)
                with m.at(x * 1.03, y * 1.025, 0.176):
                    m.ball(0.006, "#9a9389", scale=(1, 1, 0.6), sides=6)
        for s in (-1, 1):  # and a handle at either end
            m.tube([(s * 0.05, -0.262, 0.12), (s * 0.05, -0.29, 0.115), (0, -0.294, 0.112)], 0.007, "#9a9389", sides=6)
    m.spot("paperBin", -0.18, -1.27)
    m.spot("paperFeed", -1.6, -1.14)
    for k in range(6):
        with m.at(-2.72 + 0.012 * math.sin(k * 3), -1.82, k * 0.022, turn=k * 5 - 12):
            newspaper(m)
    for x, y, high in ((-3.05, -1.8, 0.3), (-3.0, -1.46, 0.22)):  # rolls of paper for the press
        with m.at(x, y):
            side = [
                (0.105, 0),
                (0.108, 0.008),
                (0.108, high - 0.006),
                *((0.103 - 0.007 * k, high) for k in range(11)),
                (0.033, high - 0.03),
                (0, high - 0.03),
            ]
            m.lathe(
                side,
                lambda face: (
                    "#cfc5ac" if face.normal.z > 0.9 and round(math.hypot(*face.calc_center_median()[:2]) / 0.007) % 3 == 0 else "#e6dfcc"
                ),
                sides=22,
            )
            with m.at(z=high * 0.4):
                m.lathe([(0.1082, 0), (0.1095, 0.001), (0.1095, 0.045), (0.1082, 0.046)], "#a8683a", sides=22)
    with m.at(-2.42, -1.98, 0.002, turn=38):
        newspaper(m)


# --- small things ---


def notice_board(m):
    """On legs, facing -Y: whom they look for, and notes."""
    for s in (-1, 1):
        m.tube([(s * 0.34, 0, 0.8), (s * 0.36, -0.01, 0.0)], 0.022, "#55362a")
        m.tube([(s * 0.35, 0.02, 0.45), (s * 0.35, 0.22, 0.01)], 0.017, "#55362a")
        m.tube([(s * 0.355, -0.1, 0.02), (s * 0.355, -0.04, 0.04), (s * 0.355, 0.05, 0.03)], 0.024, "#432920")
    with m.at(0, 0, 0.5):
        with m.at(0, -0.018, -0.24):
            m.box(0.7, 0.03, 0.48, "#c8ab88")
        luck = Random(12)
        for _ in range(170):  # cork
            with m.at(luck.uniform(-0.34, 0.34), -0.0345, luck.uniform(-0.23, 0.23)):
                dot(m, luck.uniform(0.002, 0.0055), luck.choice(("#b89a76", "#ad8f6b", "#d4bb98")), corners=6)
        for x, z, w, h in (
            (0, 0.24, 0.8, 0.05),
            (0, -0.28, 0.8, 0.05),
            (0, -0.3, 0.84, 0.04),
            (-0.37, -0.26, 0.055, 0.52),
            (0.37, -0.26, 0.055, 0.52),
        ):
            with m.at(x, -0.022 if w < 0.84 else -0.05, z):
                beam(m, w, 0.05 if w < 0.84 else 0.1, h, "#8f6a55", round(9 * x + 7 * z), 0.01, 3, 1)
        for x in (-0.37, 0.37):
            for z in (-0.255, 0.265):
                with m.at(x, -0.048, z), m.at(tilt=90):
                    m.lathe([(0.01, 0), (0.008, 0.004), (0, 0.006)], "#4a3426", sides=8)
    for x, z, w, h, color, lean in (
        (-0.2, 0.52, 0.19, 0.18, "#a8483a", -6),
        (-0.05, 0.4, 0.1, 0.11, "#efe3c4", 9),
        (-0.22, 0.32, 0.12, 0.15, "#c7805e", 5),
        (0.17, 0.32, 0.27, 0.37, "#f4f4f0", 3),
    ):
        with m.at(x, -0.037, z, lean=lean):
            # Its lower corners come off the board.
            rows = [
                [(w * (i / 6 - 0.5), -0.002 - 0.02 * max(0, abs(i / 3 - 1) - j / 4) ** 1.5, h * j / 8) for i in range(7)] for j in range(9)
            ]
            m.sheet(rows, lambda at, color=color: mixed(color, "#ffffff", -8 * at.y), smooth=True, blend=True)
            with m.at(0, -0.008, h - 0.02):
                m.ball(0.009, "#d23b36", sides=6)
    with m.at(0.17, -0.044, 0.32, lean=3):
        with m.at(0, -0.001, 0.07):
            m.box(0.19, 0.003, 0.19, "#8d929b")
            for x, z, r, long in ((0, 0.068, 0.05, 1.25), (0, 0.128, 0.034, 1), (-0.05, 0.075, 0.014, 2.4), (0.05, 0.075, 0.014, 2.4)):
                with m.at(x, -0.003, z, lean=x * 500):
                    m.slab([(r * math.cos(t), r * long * math.sin(t)) for t in (math.tau * k / 16 for k in range(16))], 0.002, "#5f646e")
        with m.at(0, -0.001, 0.315):
            m.text("LOST", 0.065, "#2c2c34", depth=0.006, bold=0.012, width=0.2)
        for z in (0.045, 0.02):
            with m.at(0, -0.001, z):
                m.box(0.16, 0.003, 0.01, "#6a6e78")
    with m.at(-0.05, -0.043, 0.455, lean=9):
        m.text("?", 0.06, "#5a3a24", depth=0.005, bold=0.012)
    for k in range(3):
        with m.at(-0.22, -0.042, 0.36 + k * 0.032, lean=5):
            m.box(0.08, 0.003, 0.008, "#5a3a24")


def paper_sign(m):
    """The name of the paper on a board that a penguin holds: its head looks over it, and its feet stick out below."""
    with m.at(0, -0.01), m.at(tilt=90):
        m.cyl(0.47, 0.03, "#36444c", sides=32)
        m.cyl(0.43, 0.036, "#4a5c66", sides=32)
    with m.at(0, -0.05, 0.3):
        m.ball(0.17, "#2f56a8", scale=(1, 0.45, 1), sides=20)
        with m.at(0, -0.05, -0.02):
            m.ball(0.12, "#ffffff", scale=(1.05, 0.3, 0.85), sides=16)
        for s in (-1, 1):
            with m.at(s * 0.045, -0.084, 0.025):
                m.ball(0.022, "#22262e", scale=(0.8, 0.4, 1.2), sides=10)
                with m.at(-0.006, -0.008, 0.009):
                    m.ball(0.007, "#ffffff", scale=(1, 0.5, 1), sides=6)
        with m.at(0, -0.09, -0.04):
            m.ball(0.045, "#f0a02e", scale=(1.4, 0.8, 0.55), sides=12)
        m.tube([(-0.05, -0.122, -0.042), (0, -0.128, -0.05), (0.05, -0.122, -0.042)], 0.005, "#b06a14", sides=5)
    for s in (-1, 1):
        with m.at(s * 0.17, -0.055, -0.25):
            for toe in (-1, 0, 1):
                with m.at(toe * 0.045, -0.01 * (toe == 0), -0.012 * (toe == 0)):
                    m.ball(0.052, "#f0a02e", scale=(1, 0.6, 1.05), sides=12)
    with m.at(0, -0.03):
        with m.at(0, -0.025, -0.21):
            m.box(1.02, 0.05, 0.42, "#4f6a6e", bevel=0.014)
            with m.at(0, -0.012, 0.018):
                m.box(0.985, 0.05, 0.384, "#7d989c", bevel=0.008)
            with m.at(0, -0.018, 0.035):
                m.box(0.94, 0.05, 0.35, "#f4f4f0", bevel=0.004)
        for x in (-1, 1):
            for z in (-1, 1):
                with m.at(x * 0.482, -0.05, z * 0.185), m.at(tilt=90):
                    m.cyl(0.016, 0.022, "#d9b45a", sides=10)
        with m.at(0, -0.062, 0.11):
            m.text("THE DAILY", 0.062, "#22262e", depth=0.008, bold=0.01)
            for s in (-1, 1):
                with m.at(s * 0.35, -0.012, -0.005):
                    m.box(0.13, 0.004, 0.01, "#22262e")
        with m.at(0, -0.062, -0.055):
            m.text("FLIPPER", 0.16, "#22262e", depth=0.012, bold=0.02, width=0.84)
    for s in (-1, 1):  # its flippers, around the edge
        with m.at(s * 0.475, -0.085, 0.12, lean=s * 24):
            m.ball(0.1, "#2f56a8", scale=(0.55, 0.35, 1.15), sides=14)


def how_to_play(m):
    """A sheet of parchment with a torn edge and folds, which bends a little away from the wall. That faces -Y."""
    luck, across, up = Random(9), 12, 14

    def bend(x, z):
        return -0.012 - 0.02 * (abs(x) / 0.37) ** 3 - 0.004 * math.sin(x * 9 + z * 4) - 0.004 * max(0, 1 - abs(z - 0.09) / 0.03)

    rows = []
    for j in range(up + 1):
        row = []
        for i in range(across + 1):
            x, z = 0.37 * (2 * i / across - 1), 0.42 * (2 * j / up - 1)
            x += luck.uniform(-0.013, 0.008) * ((i == across) - (i == 0))
            z += luck.uniform(-0.013, 0.008) * ((j == up) - (j == 0))
            row.append((x, bend(x, z), z))
        rows.append(row)

    def old(at):
        edge = max(abs(at.x) / 0.37, abs(at.z) / 0.42)
        return mixed("#e6d7b0", "#b08f5c", 0.9 * max(0, edge - 0.72) / 0.28 + 0.55 * (patchy(at.x, at.z, 0.16, 4) - 0.42))

    m.sheet(rows, old, smooth=True, blend=True)
    m.sheet([[(x * 1.02, y + 0.008, z * 1.02) for x, y, z in row] for row in rows], "#8f7648")
    for x, z in ((-0.33, 0.375), (0.33, 0.38), (-0.32, -0.385)):
        with m.at(x, bend(x, z) - 0.006, z):
            m.ball(0.016, "#b8322a", sides=10)
    for text, z, size, wide in (("HOW TO", 0.29, 0.085, 0.36), ("PLAY", 0.165, 0.085, 0.26), ("MANCALA", 0.035, 0.09, 0.5)):
        with m.at(0, -0.026, z, lean=-1.5):
            m.text(text, size, "#5a3a24", depth=0.006, bold=0.014, width=wide)
    for k in range(4):
        half = 0.25 - 0.05 * (k % 2) - 0.03 * (k == 3)
        points = [(-half + 2 * half * i / 14, -0.028, -0.09 - k * 0.075 + 0.012 * math.sin(i * 1.4 + k)) for i in range(15)]
        m.tube(points, 0.0075, "#7a5a3c", sides=5)


# --- where everything stands ---


def ways(m):
    """Where penguins walk."""
    m.aisle((2.15, 0.7), (1.72, 0.4), (1.42, 0.18), (0.5, 0.2), (0.3, -0.09), (-0.55, -0.09), (-0.95, -0.12), (-1.45, -0.28))
    m.side_way("news", (0.45, 0.5), (0.43, 1.0), (0.54, 1.36))
    # Between the sofas and those who listen to a story, and to the games from there and along the partition.
    m.side_way("sofa", (2.3, 0.55), (2.46, -0.15), (2.45, -1.25), (2.46, -1.61), (2.48, -1.97))
    m.side_way("right", (2.3, 0.55), (2.46, -0.15), (2.15, -0.7))
    m.side_way("left", (0.54, -0.1), (0.54, -0.6), (0.54, -1.05), (0.45, -1.55), (0.42, -1.88), (0.62, -2.04), (1.45, -2.04))
    m.side_way("chair", (-0.56, -0.13), (-0.55, -0.37))
    m.side_way("press", (-0.7, -0.2), (-0.87, -0.6), (-0.85, -1.2), (-0.45, -1.25))
    # Up the slope and around either side of the writers' desk. One ends a little high, to be as high as the seat there.
    m.stairs("desk", (-0.65, SLOPE[0] - 0.02), (-0.7, SLOPE[1] + 0.02, OFFICE), (-0.7, 1.6, OFFICE + 0.03))
    m.stairs("shelf", (-0.65, SLOPE[0] - 0.02), (-0.7, SLOPE[1] + 0.02, OFFICE), (-2.05, 0.86, OFFICE), (-2.38, 1.3, OFFICE))
    m.way_to("coffeeShop", 1.95, 2.0, 0.6)


def shell(m):
    """Floors, walls, windows and the door."""
    f.floor(m, (SAND,), tile=W)
    f.walls(m, MAUVE, DARK, door=(1.95, 0.62, 1.2), side=SIDE, hall="#5a2230", windows=WINDOWS, beyond=0.28)  # in front of the handrail
    doorway(m, 1.95, 0.62, 1.2)

    lamps = [(1.46, 1.3, "#f4e4bc", 0.5), (2.75, 1.9, "#f4dfb4", 0.5)]
    # The warm brown shade of what stands there: stools, both sofas, the round table, the news desk and the narrow one.
    stands = [(x, y - 0.04, 0.3) for x, y, _ in BOARDS] + [(2.85, y, 0.34) for y in (0.95, 0.55, 0.15, -0.5)]
    stands += [(2.85, -1.3, 0.36), (2.82, -1.7, 0.36), (0.32, -0.6, 0.24), (0.32, -1.0, 0.24)]
    stands += [(0.8, 0.9, 0.33), (1.15, 0.8, 0.33), (1.5, 0.95, 0.33)]
    lights = lamps + [(x, y, "#a97d46", reach) for x, y, reach in stands]

    def sand(at):
        """Lighter in the middle, and worn where they walk."""
        far = math.hypot(at.x - 1.5, (at.y - 0.1) * 0.8) / 1.7 + 0.55 * (patchy(at.x, at.y, 0.6, 4) - 0.5)
        return lit(mixed(SAND_LIGHT, SAND, far), at.x, at.y, lights)

    m.sheet([[(x, y, 0.002) for x, y in row] for row in grid(SPLIT, W / 2, -D / 2, D / 2, 0.07)], sand, blend=True)
    flecks(m, SPLIT, W / 2, -D / 2, D / 2, 240, lambda x, y: mixed("#c3ae80", "#e8dbb8", (x * 13 + y * 29) % 1), 5, 0.022)
    foot, top = SLOPE
    carpet(m, -D / 2, foot)
    with m.at((SPLIT - W / 2) / 2, (top + D / 2) / 2):
        m.box(W / 2 + SPLIT, D / 2 - top, OFFICE, "#5f7f74")
    with m.at(z=OFFICE):
        carpet(m, top, D / 2)
    # The broad slope up to there, lighter toward the right, where it has a dark edge.
    ends = ((foot, 0.004), (top, OFFICE + 0.001))

    def height(y):
        return 0.004 + (OFFICE - 0.003) * (y - foot) / (top - foot)

    def walked(at):
        """How worn it is there: most in the middle of the way up."""
        return max(0, 1 - math.hypot((at.x + 0.65) / 0.42, (at.y - (foot + top) / 2) / 0.55))

    def matting(at):
        color = mixed("#62766c", "#7d9789", (at.x + W / 2) / 3.2 + 0.5 * (patchy(at.x, at.y, 0.5, 6) - 0.5))
        return mixed(color, "#d5dfc8", 0.16 * walked(at))

    m.sheet([[(x, y, height(y)) for x, y in row] for row in grid(-W / 2, SPLIT - 0.09, foot, top, 0.12)], matting, blend=True)
    # Its ribs run up, each with light on it and a line of shade to its left. They lie lower than where the build looks for shade from.
    ys = [foot + 0.026 + (top - foot - 0.052) * k / 2 for k in range(3)]
    for k in range(76):
        x = -W / 2 + 0.03 + 0.042 * k
        for left, wide, up, tint, share in ((x - 0.006, 0.006, 0.0012, "#1c2c26", 0.24), (x, 0.009, 0.0022, "#eef8ee", 0.17)):
            m.sheet(
                [[(a, y, height(y) + up) for a in (left, left + wide)] for y in ys],
                lambda at, tint=tint, share=share: mixed(matting(at), tint, share * (1 - 0.5 * walked(at))),
                blend=True,
            )
    for x in (-1.0, -2.0):  # where two lengths of it meet
        m.sheet([[(x + a, y, height(y) + 0.0024) for a in (-0.004, 0.004)] for y in ys], "#4a5f56")
    m.sheet([[(x, y, z) for x in (SPLIT - 0.09, SPLIT)] for y, z in ends], "#40544d")
    m.loft(
        [[(x, foot, 0), (x, top, 0), (x, top, OFFICE + 0.009), (x, foot, 0.012)] for x in (SPLIT - 0.01, SPLIT + 0.02)],
        DARK,
    )
    for y, z in ends:  # a strip of metal at either end, with rivets
        with m.at((SPLIT - W / 2) / 2, y, z - 0.012):
            m.box(W / 2 + SPLIT, 0.05, 0.02, "#4a5f56", bevel=0.006)
            for k in range(14):
                with m.at(-1.55 + k * 0.24, 0, 0.019):
                    m.cyl(0.008, 0.004, "#8aa398", sides=6)
    rail_by_the_slope(m)
    with m.at(SPLIT - 0.005, (top + D / 2) / 2):
        m.box(0.05, D / 2 - top, OFFICE + 0.02, DARK, bevel=0.01)

    with m.at(-W / 2, 0, turn=90):
        paint(m, -D / 2, D / 2, 0.12, H - 0.02, golden, openings=WINDOWS)
        bricks(m)
        with m.at(0, 0, H - 0.09):
            beam(m, D, 0.05, 0.09, FRAME, 1, 0.014, 2, sides=("front",))
        for k, window in enumerate(WINDOWS):
            with m.at(window.along, 0, window.z):
                arched_window(m, window.w, window.h, window.arch, k)
        with m.at(-0.2):
            window_seat(m, 2.0)
    with m.at(0, D / 2):
        paint(m, -W / 2, SPLIT, 0.62, H - 0.22, plaster)
        paint(m, SPLIT, 1.57, 0.12, H - 0.22, mauve)
        paint(m, 2.33, W / 2, 0.12, H - 0.22, mauve)
        paint(m, 1.57, 2.33, 1.25, H - 0.22, mauve)
    with m.at(W / 2, 0, turn=-90):
        paint(m, -D / 2, D / 2, 0.12, H - 0.22, mauve_side)
        for x in (-0.05, 1.22):  # flat posts between its panels
            post = [(x - 0.065, -0.004), (x - 0.048, -0.02), (x + 0.048, -0.02), (x + 0.065, -0.004)]
            m.sheet([[(a, b, z) for a, b in post] for z in (0.12, H - 0.24)], "#9b7662")
    # Bands along the top of the walls: a dark red one over the art, and golden brown ones on the other side.
    for x, y, turn, length, color, edge in (
        ((SPLIT - W / 2) / 2, D / 2, 0, W / 2 + SPLIT, "#7a3a40", "#5a262e"),
        ((SPLIT + W / 2) / 2, D / 2, 0, W / 2 - SPLIT, "#a8722f", "#7a4c26"),
        (W / 2, 0, -90, D, "#a8722f", "#7a4c26"),
    ):
        with m.at(x, y, H - 0.24, turn=turn):
            moulding(m, length, 0, 0.22, color, 0.02)
            moulding(m, length, -0.03, 0.035, edge, 0.045)
            moulding(m, length, 0.005, 0.014, mixed(color, "#ffe0a0", 0.3), 0.032)
            moulding(m, length, 0.18, 0.04, edge, 0.05)
    for x1, x2 in ((SPLIT, 1.5), (2.4, W / 2)):  # a second step on the skirting
        with m.at((x1 + x2) / 2, D / 2 - 0.03, 0.12):
            m.box(x2 - x1, 0.03, 0.022, "#6b4636", bevel=0.006)
    with m.at(W / 2 - 0.03, 0, 0.12):
        m.box(0.03, D, 0.022, "#6b4636", bevel=0.006)
    with m.at(-1.42, D / 2, OFFICE):
        st.wainscot(m, 2.96, 6)
    house_frame(m)

    open_frame(m, D / 2 - 0.05, 1.0, H - 0.1, ((0.47, 0.06), (1.33, 0.06), (H - 0.16, 0.06)), slats=6)
    open_frame(m, -0.36, -1.22, 0.85, ((0.42, 0.08), (0.62, 0.03), (0.78, 0.07)))


def house_frame(m):
    """The timber of the house, with its grain, where the room is cut open."""
    wood, dark = "#613a2b", "#47291d"
    f.edging(m, wood, dark, DARK)
    for x, y, z, turn, long, wide in (
        (0, -D / 2 - 0.045, 0.05, 0, W, 0.06),
        (0, D / 2 + 0.06, H + 0.0825, 0, W, 0.12),
        (-W / 2 - 0.06, 0, H + 0.0825, 90, D, 0.12),
        (W / 2 + 0.06, 0, H + 0.0825, 90, D, 0.12),
    ):
        with m.at(x, y, z, turn=turn):
            for k in range(3):
                with m.at((k - 1) * long / 3):
                    grained(m, long / 3, wide, wood, k + turn, 3, 1)
    for s in (-1, 1):
        for z, high in ((0.07, 0.42), (0.6, 0.88), (1.58, 0.36)):
            with m.at(s * (W / 2 + 0.06), -D / 2 - 0.105, z + high / 2, tilt=90), m.at(turn=90):
                grained(m, high, 0.09, wood, round(z * 9) + s, 3, 1)


def writers_corner(m):
    """Pictures over a desk with a typewriter, books and a filing cabinet."""
    gold, brown, dark, white = "#a8793a", "#8a5c34", "#6b4230", ("#ffffff", "#f4f1ea")
    for x, z, w, h, *drawing in (
        (-1.98, 1.36, 0.2, 0.27, "blocks", brown, white, st.fish("#d94b8a")),
        (-1.46, 1.38, 0.42, 0.25, "scrolls", gold, ("#a9d4f0", "#eef8fd"), st.mountains),
        (-0.96, 1.4, 0.21, 0.27, "oval", brown, ("#f6f2e4", ""), st.penguin("#d9382c")),
        (-1.98, 0.93, 0.3, 0.2, "plain", gold, ("#fbd3e4", "#fdf0f5"), st.penguin("#e0559a")),
        (-1.42, 0.95, 0.4, 0.2, "scrolls", dark, ("#9fd4f2", "#e6f6fb"), st.sailing_boat),
        (-0.92, 0.95, 0.2, 0.38, "plain", gold, white, st.three_pets),
    ):
        with m.at(x, D / 2 - 0.004, z, lean=1.2 * math.sin(x * 40)):
            st.picture(m, w, h, *drawing)
    with m.at(-1.45, D / 2 - 0.02, 1.71):
        with m.at(0, -0.02, -0.075):
            beam(m, 0.6, 0.04, 0.15, brown, 1, 0.01, 3, sides=("front",))
            for s in (-1, 1):
                for z in (0.0, 0.11):
                    with m.at(s * 0.29, -0.008, z):
                        m.box(0.05, 0.05, 0.04, "#b98350", bevel=0.01)
            with m.at(0, -0.012, 0.022):
                m.box(0.53, 0.04, 0.106, "#f4f4fa", bevel=0.004)
        with m.at(0, -0.053):
            m.text("OUR ART", 0.065, "#2f56a8", depth=0.008, bold=0.014, width=0.4)
    with m.at(z=OFFICE):
        along, long, high = BOOKCASE
        with m.at(-2.99, 0.94, turn=90):
            st.filing_cabinet(m)
            with m.at(0.02, 0.02, 0.62, turn=18):
                st.lying(m, 0.2, 0.15, 0.04, "#6a2f7a", 4)
        with m.at(-W / 2, along, turn=90):
            st.bookcase(m, long, high)
            with m.at(-0.3, -0.18, high, scale=1.25):
                st.pile(m, ("#3f7f78", "#d9752e"), 2)
                with m.at(0.01, -0.02, 0.078, turn=14):
                    st.open_book(m, "#c96a2e", 0.8)
            with m.at(0.02, -0.2, high, turn=-20):
                st.sheets(m, 3, seed=4)
            with m.at(0.32, -0.18, high, scale=1.3):
                st.pile(m, ("#4f8a3a", "#2f5c3a", "#5f9a4a"), 3)
        with m.at(-1.35, 1.27):
            st.desk(m, 0.95, 0.46, 2)
            with m.at(z=f.TABLE):
                m.box(0.54, 0.38, 0.006, "#4f6b3a", bevel=0.002)
                with m.at(z=0.006):
                    m.box(0.49, 0.33, 0.001, "#587843")
                for x in (-1, 1):
                    for y in (-1, 1):
                        with m.at(x * 0.245, y * 0.165, 0.001):
                            m.box(0.05, 0.05, 0.008, "#d9b45a", bevel=0.002)
                with m.at(0, 0.1):
                    st.typewriter(m)
                with m.at(0.36, 0.05):
                    st.brass_lamp(m)
                with m.at(0.36, -0.13, turn=70):
                    st.sheets(m, 2, "#e8d9a8", 1)
                with m.at(-0.37, 0.06, turn=12):
                    st.sheets(m, 5)
                with m.at(-0.38, -0.13):
                    st.pencils(m, "#c9b28a")
        with m.at(-1.98, 1.42):
            d.waste_basket(m, 0.1, "#8d99a6", 4)
        with m.at(-1.35, 1.7):
            st.leather_chair(m, 0.3, "editor", has_arms=False)
        with m.at(-0.45, 1.95):
            st.coat_rack(m)
        with m.at(-0.35, 1.1):
            st.planter(m, (200, 245, 290, 150, 105, 330, 42, 222, 268, 128, 180, 80, 310))  # clear of the partition
    m.spot("browse", -2.6, 1.6, OFFICE, turn=-90)


def workstation(m, seed):
    """A computer with its keyboard and mouse before it, toward -Y."""
    monitor(m, 0.29, 0.2, seed)
    with m.at(-0.02, -0.14, scale=0.78):
        g.keyboard(m, "#3f5670", "#8fb0cc")
    with m.at(0.15, -0.14):
        st.mouse(m)


def press_room(m):
    """The press, a board for its proofs, and a reporter's desk."""
    printing_press(m)
    with m.at(-2.17, -0.36, turn=28, scale=1.2):
        notice_board(m)
    with m.at(-3.07, 0.16, 0.395, turn=70, scale=1.25):
        st.pile(m, ("#4f8a3a", "#d9d2c0", "#2f5c3a"), 3)
    with m.at(-3.06, 0.52, 0.395, turn=96):
        st.sheets(m, 4, seed=2)
    for x in (-1.65, -1.2):
        with m.at(x, -0.62):
            st.stool(m, "read")
    with m.at(-0.2, -0.73, turn=-90):
        with m.at(turn=180):
            st.desk(m, 0.8, 0.42, 2, seed=5)
        with m.at(z=f.TABLE):
            with m.at(0.05, 0.08):
                workstation(m, 1)
            with m.at(-0.29, 0.1):
                st.brass_lamp(m, 150)
            with m.at(0.32, -0.02, turn=20):
                st.lying(m, 0.13, 0.17, 0.02, "#d98a2e", 7)
                with m.at(0, 0, 0.02, scale=0.85):
                    st.sheets(m, 2, seed=1)
            with m.at(-0.3, -0.1):
                st.pencils(m, "#3f6f8f", 1)
        with m.at(0, -0.34, turn=180):
            st.swivel_chair(m, "study")
    with m.at(0.26, -0.8):  # a narrow desk against the partition
        with m.at(turn=90):
            st.desk(m, 0.7, 0.2, 2, seed=8)
        with m.at(z=f.TABLE):
            with m.at(0, 0.23, turn=80, scale=0.9):
                st.pile(m, ("#6a3f7a", "#8a4a94"), 2)
                with m.at(0.02, 0, 0.075):
                    st.sheets(m, 2, seed=3)
            with m.at(-0.02, 0.05):
                cactus(m)
            with m.at(0, -0.17, turn=75):
                st.open_book(m, "#8a3a34", 0.8)


def braided_rug(m, rx, ry, colors, rounds=8):
    """An oval one of cloth braids, sewn together around each other."""
    for k in range(rounds):
        share, thick = (k + 0.55) / rounds, rx / rounds * 0.56
        count = max(10, round(42 * share))
        for strand in (0, 1):  # each braid is two strands that wind around each other
            path = []
            for j in range(2 * count + 1):
                a = math.pi * j / count
                sway = thick * 0.42 * math.cos(math.pi * (j + strand))
                path.append(
                    (
                        (rx * share + sway) * math.cos(a),
                        (ry * share + sway) * math.sin(a),
                        0.006 + 0.003 * math.sin(math.pi * (j + strand) + 0.8),
                    )
                )
            m.tube(path, thick * 0.62, mixed(colors[(k + strand) % len(colors)], "#c8707a", 0.12 * strand), sides=4)
    f.rug(m, rx * 0.98, ry * 0.98, colors[1])


def news_corner(m):
    """The news desk, below the name of the paper."""
    with m.at(**SIGN):
        paper_sign(m)
    with m.at(0.79, 2.0):  # a desk around the corner
        st.desk(m, 1.27, 0.3, 3, seed=11)
        with m.at(-0.51, -0.31):
            with m.at(turn=90):
                st.desk(m, 0.36, 0.25, 1, seed=12)
            with m.at(-0.02, 0.05, f.TABLE, turn=12):
                st.sheets(m, 4, seed=5)
            with m.at(0.03, -0.11, f.TABLE, turn=-20):
                mug(m, "#f4efe6")
        with m.at(-0.05, 0.06, f.TABLE):
            workstation(m, 2)
        with m.at(-0.42, 0.02, f.TABLE):
            st.pencils(m, "#c22f2f")
        with m.at(-0.3, 0.06, f.TABLE, turn=8):
            m.box(0.1, 0.09, 0.075, "#6fa08c", bevel=0.008)
            with m.at(z=0.068):
                m.box(0.108, 0.098, 0.016, "#86b8a2", bevel=0.005)
        with m.at(0.44, 0.01, f.TABLE, turn=15):
            st.pile(m, ("#a8623a", "#c98a5a"), 2)
    with m.at(NEWS_DESK[0] - 0.05, NEWS_DESK[1] + 0.35):
        braided_rug(m, 0.44, 0.36, ("#7a2831", "#5f1c24", "#8f3a42", "#5a1a24"))
    with m.at(*NEWS_DESK):  # the game puts the newspapers on it: NEWS_DESK in src/render/roomParts.ts
        news_desk(m)
        with m.at(0.37, -0.07, NEWS_TOP, turn=30, scale=0.85):
            g.telephone(m, label="#efe3c4", worn=True, colors=RED_PHONE)
        with m.at(-0.3, -0.06, NEWS_TOP, turn=200):
            mug(m, "#6a3f9a")
        with m.at(0.02, 0.56):
            st.leather_chair(m, 0.16)
        m.spot("staff", 0, 0.21, 0.018)
        for a, far in ((-5, 0.8), (22, 0.83)):  # guests, so far that the paper they get is clear of the desk
            m.spot("paper", far * math.sin(math.radians(a)), 0.21 - far * math.cos(math.radians(a)), turn=180 + a)


def front_page(m):
    """The first paper they ever printed, in a frame behind glass, on a wall facing -Y."""
    with m.at(z=-0.29):
        for grow, out, shade in ((0.0, 0.03, "#4a2c20"), (-0.025, 0.04, "#8a6a3a"), (-0.045, 0.036, "#d9cdb0")):
            with m.at(0, -out / 2, -grow):
                m.box(0.46 + 2 * grow, out, 0.58 + 2 * grow, shade, bevel=0.007)
    with m.at(0, -0.0385):
        with m.at(z=-0.215):
            m.box(0.32, 0.004, 0.43, "#efe6cb")
        with m.at(0, -0.004, 0.165):
            m.text("FLIPPER", 0.05, "#3a3230", depth=0.003, bold=0.012, width=0.27)
        for x, z, w, h, color in (
            (0, 0.122, 0.28, 0.005, "#3a3230"),
            (0, 0.09, 0.24, 0.02, "#5a504a"),
            (-0.065, -0.06, 0.13, 0.125, "#a59c88"),
            *((0.075, 0.045 - k * 0.024, 0.12 - 0.02 * (k % 3 == 2), 0.008, "#8a8072") for k in range(10)),
            *((-0.065, -0.085 - k * 0.024, 0.13 - 0.02 * (k % 3 == 1), 0.008, "#8a8072") for k in range(4)),
        ):
            with m.at(x, -0.004, z):
                m.box(w, 0.003, h, color)
        with m.at(-0.065, -0.008, -0.01):
            m.ball(0.036, "#6f675a", scale=(0.9, 0.1, 1.1), sides=12)


def reading_corner(m):
    """Sofas, a table with a book, and games on stools."""
    with m.at(2.88, 0.55, turn=-90):
        st.couch(m, ("read",) * 3)
    # On the other one somebody tells stories, to those on the floor before it.
    with m.at(2.89, -1.5, turn=-78):
        st.couch(m, ("tell", "read"))
    for x, y, turn in ((2.17, -1.25, 85), (2.03, -1.61, 113), (2.2, -1.97, 140)):
        m.spot("listen", x, y, turn=turn)
    with m.at(2.85, -0.55):
        f.round_table(m, 0.22, TIMBER, leg=DARK)
        with m.at(z=f.TABLE - 0.012):
            m.lathe([(0.22, 0), (0.228, 0.006), (0.22, 0.014)], "#5a3628", sides=28)
        with m.at(z=f.TABLE):
            grained(m, 0.34, 0.26, TIMBER, 4, 5, 1)
            with m.at(-0.05, -0.06, turn=25):
                st.open_book(m, "#d98a2e", 0.95)
            with m.at(0.14, -0.09, turn=-30):
                mug(m, "#e8ddc4", 0.033)
    with m.at(3.02, -0.24):
        pot = [
            (0.11, 0),
            (0.115, 0.012),
            (0.14, 0.14),
            (0.142, 0.155),
            (0.162, 0.17),
            (0.164, 0.21),
            (0.15, 0.216),
            (0.135, 0.205),
            (0, 0.19),
        ]
        m.lathe(pot, lambda face: "#c27a4c" if face.calc_center_median().z > 0.16 else "#a8623a", sides=24)
        with m.at(z=0.085):
            m.lathe([(0.127, 0), (0.133, 0.004), (0.137, 0.028), (0.132, 0.032)], "#d9a05c", sides=24)
        with m.at(z=0.18):
            soil(m, 0.17, 0.17, 5)
            broad_leaves(m, 0.42, (-155, -110, -66, -28, 92, -132, -88, -45, 120, -100), seed=7)
    with m.at(W / 2 - 0.02, 0.68, 1.12, turn=-90, lean=2):
        how_to_play(m)
    with m.at(W / 2 - 0.004, -1.72, 1.14, turn=-90, lean=-1):
        front_page(m)
    for k, (x, y, turn) in enumerate(BOARDS):
        with m.at(x, y):
            mancala(m, turn, k + 1, (0, 3, 0, 2)[k])
            m.spot("mancala", 0, 0, 0.27)
            for s in (-1, 1):
                with m.at(s * 0.35):
                    m.spot("game", turn=-s * 90)
    with m.at(2.75, D / 2, 1.42):
        st.bracket_lamp(m)
    with m.at(2.55, 1.62, turn=90):
        d.chat(m)


def build(m):
    shell(m)
    ways(m)
    writers_corner(m)
    press_room(m)
    news_corner(m)
    reading_corner(m)
    for x, y, size in FANS:  # hanging from a beam each
        with m.at(x, (y + D / 2) / 2, H + 0.02):
            beam(m, 0.085, D / 2 - y + 0.12, 0.07, FRAME, 40, 0.012, 2)
        with m.at(x, y, H + 0.02, scale=size):
            st.fan(m)
