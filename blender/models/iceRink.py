"""Hockey rink: rounded white boards around marked ice, with a goal at each end, sticks to borrow by the open gate, and
pines at the front corners. It stands right on the stadium's wooden deck."""

import math

from lib import SNOW
from mathutils import Vector

from models import pineTree

BOARD = "#eef6ff"
BOARD_BLUE = "#a9c6ea"
BOARD_DARK = "#7f9cc9"
ICE = "#f4fbff"
ICE_EDGE = "#cfe6ee"
LINE = "#d9563f"
FRAME = "#c0241f"
NET, STRING, STICK = "#f6fafd", "#5c6675", "#b5793f"
HALF_W, HALF_D, CORNER = 2.72, 1.95, 1.55
RAIL = 0.32
"""The height of the top of the boards: about up to a penguin's eyes, who looks over them."""
PINES = ((-2.52, -2.02), (2.52, -2.02))


def outline(grow, z, count):
    """Points around the rounded edge of the rink."""
    r = CORNER + grow
    points = []
    per_corner = count // 4
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for k in range(per_corner):
            a = math.pi / 2 * (i + k / (per_corner - 1))
            points.append((sx * (HALF_W - CORNER) + r * math.cos(a), sy * (HALF_D - CORNER) + r * math.sin(a), z))
    return points


GATE = 0.29
"""Half the width of the opening in the boards at the front gate, out to the middle of its posts."""


def around(grow, z, count):
    """Points around the rounded edge of the rink, from the right of the front gate round to its left."""
    ring = outline(grow, z, count)
    per = count // 4
    edge = HALF_D + grow
    return [(GATE, -edge, z), *ring[3 * per :], *ring[: 3 * per], (-GATE, -edge, z)]


def gate(m):
    """A stretch of the boards that opens: white on the side of the ice, which is toward the back, and blue outside."""
    wide = 2 * GATE - 0.06
    with m.at(y=0.02):
        m.box(wide, 0.1, RAIL - 0.05, BOARD, bevel=0.01)
    with m.at(y=-0.04):
        m.box(wide, 0.02, RAIL - 0.06, BOARD_BLUE)
        m.box(wide, 0.024, 0.1, BOARD_DARK)
    with m.at(y=0.01, z=RAIL - 0.05):
        m.box(wide + 0.02, 0.15, 0.06, "#ffffff", bevel=0.01)
    with m.at(0.16, 0.075, 0.19):
        m.box(0.09, 0.03, 0.035, "#5b6f94")


def circle(m, r, width, z):
    n = m.q(40, 16)
    rings = [[(q * math.cos(2 * math.pi * k / n), q * math.sin(2 * math.pi * k / n), z) for k in range(n + 1)] for q in (r, r - width)]
    m.sheet(rings, LINE)


def net(m, corners, across, up):
    """A piece of white net between four corners, listed round it, with strings each way. It is seen from both sides."""
    a, b, c, d = (Vector(corner) for corner in corners)
    out = (b - a).cross(d - a).normalized()

    def at(s, t):
        return (a + (b - a) * s) * (1 - t) + (d + (c - d) * s) * t

    def strip(s1, t1, s2, t2, side, lift, color):
        low, high = [at(s1, t1), at(s2, t1)], [at(s1, t2), at(s2, t2)]
        rows = [[tuple(p + out * lift * side) for p in row] for row in (low, high)]
        m.sheet(rows if side > 0 else rows[::-1], color)

    thin = 0.007
    for side in (-1, 1):
        strip(0, 0, 1, 1, side, 0.001, NET)
        for k in range(1, across):
            half = thin / (b - a).length
            strip(k / across - half, 0, k / across + half, 1, side, 0.004, STRING)
        for k in range(1, up):
            half = thin / (d - a).length
            strip(0, k / up - half, 1, k / up + half, side, 0.004, STRING)


def goal(m):
    """Opens toward -Y."""
    w, h, deep = 0.8, 0.5, 0.36
    bar, half = 0.03, w / 2
    for side in (-1, 1):
        x = side * half
        m.tube([(x, 0, 0), (x, 0, h)], bar, FRAME)
        m.tube([(x, 0, 0.01), (x, deep, 0.01), (x, deep * 0.5, h)], bar * 0.8, FRAME)
        net(m, [(x, 0, 0), (x, deep, 0), (x, deep * 0.5, h), (x, 0, h)], 3, 5)
    for y, z, r in ((0, h, bar), (deep * 0.5, h, bar * 0.8), (deep, 0.01, bar * 0.8)):
        m.tube([(-half, y, z), (half, y, z)], r, FRAME)
    net(m, [(-half, 0, h), (half, 0, h), (half, deep * 0.5, h), (-half, deep * 0.5, h)], 8, 2)
    net(m, [(-half, deep, 0), (half, deep, 0), (half, deep * 0.5, h), (-half, deep * 0.5, h)], 8, 5)


def build(m):
    count = m.q(96, 28)
    m.loft([outline(-0.04, 0, count), outline(-0.04, 0.05, count)], ICE_EDGE)
    m.loft([outline(-0.12, 0.04, count), outline(-0.12, 0.054, count)], ICE)

    # Lines stop where the ice ends.
    for x, wide in ((-1.92, 0.08), (-0.75, 0.08), (0.75, 0.08), (1.92, 0.08)):
        over = max(0, abs(x) - (HALF_W - CORNER))
        reach = HALF_D - CORNER + math.sqrt(max(0, (CORNER - 0.1) ** 2 - over**2))
        with m.at(x, 0, 0.05):
            m.box(wide, reach * 2, 0.01, LINE)
    with m.at(z=0.06):
        circle(m, 0.55, 0.06, 0)
        m.cyl(0.07, 0.003, LINE, sides=m.q(20, 8))
        for x in (-1.32, 1.32):
            for y in (-1.02, 1.02):
                with m.at(x, y):
                    circle(m, 0.35, 0.05, 0)
                    m.cyl(0.05, 0.003, LINE, sides=m.q(20, 8))

    # Boards: white inside, blue outside, with a rail on top, open at the front gate so penguins can walk onto the ice.
    outer = [around(0.03, 0, count), around(0.06, RAIL - 0.04, count)]
    inner = [around(-0.01, RAIL - 0.04, count), around(-0.04, 0.05, count)]
    m.sheet(outer, BOARD_BLUE, smooth=True)
    m.sheet(inner, BOARD, smooth=True)
    rail = [around(g, z, count) for g, z in ((0.065, RAIL - 0.07), (0.08, RAIL), (-0.02, RAIL), (-0.015, RAIL - 0.07))]
    m.sheet(rail, "#ffffff")
    ring = outline(0.05, 0, count)
    for k in range(0, count, count // 12):
        x, y, _ = ring[k]
        with m.at(x, y, 0, turn=math.degrees(math.atan2(y, x)) + 90):
            m.box(0.1, 0.11, RAIL - 0.04, "#d5e6fa", bevel=0.01)
    m.sheet([around(0.034, 0, count), around(0.04, 0.1, count)], BOARD_DARK, smooth=True)

    # The ways in: the gate at the back is shut, the one at the front has swung right round on its right post, to lie
    # open along the outside of the boards.
    for turn in (0, 180):
        with m.at(turn=turn), m.at(y=-HALF_D - 0.01):
            for x in (-GATE, GATE):
                with m.at(x):
                    m.box(0.06, 0.16, RAIL + 0.04, "#bcd2ee", bevel=0.01)
            opened = turn == 0
            with m.at(GATE, -0.1 if opened else 0, turn=170 if opened else 0), m.at(-GATE):  # hinged on its right post
                gate(m)

    for side in (-1, 1):
        with m.at(side * 2.15, 0, 0.05, turn=side * -90):
            goal(m)
    for x, lean in ((-0.44, 3), (-0.61, -4), (-0.78, 2)):  # sticks leaning on the boards
        with m.at(x, -HALF_D - 0.19, tilt=-9, lean=lean):
            m.box(0.024, 0.024, 0.38, STICK)
            with m.at(-0.05):
                m.box(0.11, 0.021, 0.04, STICK)
                with m.at(-0.02):
                    m.box(0.06, 0.026, 0.046, "#ffffff")
    for x, y in PINES:
        with m.at(x, y):
            m.lathe([(0.42, 0), (0.3, 0.05), (0, 0.08)], SNOW, sides=m.q(28, 10), open_ends=(True, False))
            with m.at(z=0.05, turn=x * 40):
                pineTree.build(m)
