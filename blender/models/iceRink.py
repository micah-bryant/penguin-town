"""Hockey rink: rounded white boards around marked ice, with a goal at each end."""

import math

BOARD = "#eef6ff"
BOARD_BLUE = "#a9c6ea"
BOARD_DARK = "#7f9cc9"
ICE = "#f4fbff"
ICE_EDGE = "#cfe6ee"
LINE = "#d9563f"
FRAME = "#c0241f"
PLANK = "#6b4a37"
HALF_W, HALF_D, CORNER = 2.72, 1.95, 1.55
DECK_W, DECK_D = 5.94, 4.94
RAIL = 0.46
"""The height of the top of the boards."""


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
        m.box(wide, 0.1, 0.38, BOARD, bevel=0.01)
    with m.at(y=-0.04):
        m.box(wide, 0.02, 0.36, BOARD_BLUE)
        m.box(wide, 0.024, 0.1, BOARD_DARK)
    with m.at(y=0.01, z=0.38):
        m.box(wide + 0.02, 0.15, 0.06, "#ffffff", bevel=0.01)
    with m.at(0.16, 0.075, 0.24):
        m.box(0.09, 0.03, 0.035, "#5b6f94")


def circle(m, r, width, z):
    n = m.q(40, 16)
    rings = [[(q * math.cos(2 * math.pi * k / n), q * math.sin(2 * math.pi * k / n), z) for k in range(n + 1)] for q in (r, r - width)]
    m.sheet(rings, LINE)


def goal(m):
    """Opens toward -Y."""
    w, h, deep = 0.8, 0.5, 0.36
    net = "#8d98a5"
    bar = 0.026
    for side in (-1, 1):
        m.tube([(side * w / 2, 0, 0), (side * w / 2, 0, h)], bar, FRAME)
        m.tube([(side * w / 2, 0, 0.01), (side * w / 2, deep, 0.01), (side * w / 2, deep * 0.5, h)], bar * 0.8, FRAME)
        for k in range(1, m.q(6, 3)):
            t = k / m.q(6, 3)
            m.tube([(side * w / 2, 0, h * t), (side * w / 2, deep * (1 - t * 0.5), h * t)], 0.005, net, sides=m.q(6, 3))
    m.tube([(-w / 2, 0, h), (w / 2, 0, h)], bar, FRAME)
    m.tube([(-w / 2, deep * 0.5, h), (w / 2, deep * 0.5, h)], bar * 0.8, FRAME)
    m.tube([(-w / 2, deep, 0.01), (w / 2, deep, 0.01)], bar * 0.8, FRAME)
    for k in range(1, m.q(10, 6)):
        x = -w / 2 + w * k / m.q(10, 6)
        m.tube([(x, 0, h), (x, deep * 0.5, h), (x, deep, 0.01)], 0.005, net, sides=m.q(6, 3))
    for k in range(1, m.q(6, 4)):
        t = k / m.q(6, 4)
        m.tube([(-w / 2, deep * (1 - t * 0.5), h * t), (w / 2, deep * (1 - t * 0.5), h * t)], 0.005, net, sides=m.q(6, 3))


def build(m):
    count = m.q(96, 28)
    boards = m.q(18, 1)
    for i in range(boards):
        with m.at(y=DECK_D * ((i + 0.5) / boards - 0.5)):
            m.box(DECK_W, DECK_D / boards - 0.008, 0.05, PLANK if i % 2 else "#5f4130")
    m.loft([outline(-0.04, 0.05, count), outline(-0.04, 0.1, count)], ICE_EDGE)
    m.loft([outline(-0.12, 0.09, count), outline(-0.12, 0.104, count)], ICE)

    # Lines stop where the ice ends.
    for x, wide in ((-1.92, 0.08), (-0.75, 0.08), (0.75, 0.08), (1.92, 0.08)):
        over = max(0, abs(x) - (HALF_W - CORNER))
        reach = HALF_D - CORNER + math.sqrt(max(0, (CORNER - 0.1) ** 2 - over**2))
        with m.at(x, 0, 0.1):
            m.box(wide, reach * 2, 0.01, LINE)
    with m.at(z=0.11):
        circle(m, 0.55, 0.06, 0)
        m.cyl(0.07, 0.003, LINE, sides=m.q(20, 8))
        for x in (-1.32, 1.32):
            for y in (-1.02, 1.02):
                with m.at(x, y):
                    circle(m, 0.35, 0.05, 0)
                    m.cyl(0.05, 0.003, LINE, sides=m.q(20, 8))

    # Boards: white inside, blue outside, with a rail on top, open at the front gate so penguins can walk onto the ice.
    outer = [around(0.03, 0.05, count), around(0.06, RAIL - 0.04, count)]
    inner = [around(-0.01, RAIL - 0.04, count), around(-0.04, 0.1, count)]
    m.sheet(outer, BOARD_BLUE, smooth=True)
    m.sheet(inner, BOARD, smooth=True)
    rail = [around(g, z, count) for g, z in ((0.065, RAIL - 0.07), (0.08, RAIL), (-0.02, RAIL), (-0.015, RAIL - 0.07))]
    m.sheet(rail, "#ffffff")
    ring = outline(0.05, 0, count)
    for k in range(0, count, count // 12):
        x, y, _ = ring[k]
        with m.at(x, y, 0.05, turn=math.degrees(math.atan2(y, x)) + 90):
            m.box(0.1, 0.11, RAIL - 0.04, "#d5e6fa", bevel=0.01)
    with m.at(z=0.05):
        m.sheet([around(0.034, 0.0, count), around(0.04, 0.1, count)], BOARD_DARK, smooth=True)

    # The ways in: the gate at the back is shut, the one at the front has swung right round on its right post, to lie
    # open along the outside of the boards.
    for turn in (0, 180):
        with m.at(0, 0, 0.05, turn=turn), m.at(y=-HALF_D - 0.01):
            for x in (-GATE, GATE):
                with m.at(x):
                    m.box(0.06, 0.16, RAIL, "#bcd2ee", bevel=0.01)
            opened = turn == 0
            with m.at(GATE, -0.1 if opened else 0, turn=170 if opened else 0), m.at(-GATE):  # hinged on its right post
                gate(m)

    for side in (-1, 1):
        with m.at(side * 2.15, 0, 0.1, turn=side * -90):
            goal(m)
    # Snow swept into the corners of the deck.
    for x in (-1, 1):
        for y in (-1, 1):
            with m.at(x * 2.6, y * 2.14, 0.05):
                m.snow(0.62, 0.58, 0.09, drip=0.01, seed=x + 2 * y, corner=0.5, detail=0.6)
