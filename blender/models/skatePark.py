"""A half-pipe covered in murals, with wide stairs at one side and a small pipe in front."""

import itertools
import math

from models import pineTree

CONCRETE, CONCRETE_DARK, STONE = "#b4b1ac", "#8f8c8a", "#5c5c66"
STEEL, WOOD, BLACK = "#8a90a0", "#b98350", "#3a3a44"
ORANGE, YELLOW, RED, PURPLE, LIME, TEAL = "#f0922e", "#ffc83a", "#d9323a", "#7a2f8a", "#b5d83a", "#2f9fb4"
WATER = ("#2fa8c8", "#3f7fd0", "#4fd0e0", "#c040c0")
HIGH, HALF, FLAT = 1.02, 1.7, 0.52
"""The half-pipe: how high it is, and from its middle how far to the edges, and to where its flat floor ends."""
FRONT, BACK = -0.45, 2.3
STEPS = 16
DECK = 1.17
"""How wide the deck at each side of the half-pipe is."""


def _pipe(t):
    """Across the half-pipe: t from -1 at the left edge to 1 at the right."""
    flat = 0.34  # as a share of t
    side = max(0, abs(t) - flat) / (1 - flat)
    a = side * math.pi / 2
    x = math.copysign(FLAT + (HALF - FLAT) * math.sin(a), t) if side else t / flat * FLAT
    return x, HIGH * (1 - math.cos(a)) + 0.04


def _slope(x1, z1, x2, z2, count=4):
    """A hollow curve between a high point and a low one, steep at the high end."""
    points = []
    for k in range(1, count):
        a = math.pi / 2 * k / count
        if z1 > z2:
            points.append((x1 + (x2 - x1) * (1 - math.cos(a)), z1 + (z2 - z1) * math.sin(a)))
        else:
            points.append((x1 + (x2 - x1) * math.sin(a), z1 + (z2 - z1) * (1 - math.cos(a))))
    return points


# Both pipes as lines from left to right. Murals are laid out on them: how far along the line, and how far back.
PIPE = [_pipe(-1 + 2 * k / STEPS) for k in range(STEPS + 1)]
SMALL = [(-2.9, 0.6), (-2.49, 0.6), *_slope(-2.49, 0.6, -1.86, 0.045), (-1.86, 0.045), (-1.62, 0.045)]
SMALL += [*_slope(-1.62, 0.045, -1.02, 0.6), (-1.02, 0.6), (-0.75, 0.6), *_slope(-0.75, 0.6, 0.33, 0.045), (0.33, 0.045)]


def mural(m, line, shape, color, layer=1):
    """Paints a shape on a pipe. Its points are (position along the line, y); it may not be hollow from front to back."""

    def span(u):
        ys = []
        for (u1, y1), (u2, y2) in itertools.pairwise([*shape, shape[0]]):
            if min(u1, u2) <= u <= max(u1, u2) and u1 != u2:
                ys.append(y1 + (y2 - y1) * (u - u1) / (u2 - u1))
        return min(ys), max(ys)

    def on_pipe(u, y):
        k = min(int(u), len(line) - 2)
        (x1, z1), (x2, z2) = line[k], line[k + 1]
        length = math.hypot(x2 - x1, z2 - z1)
        lift = 0.004 * layer
        return (
            x1 + (x2 - x1) * (u - k) - (z2 - z1) / length * lift,
            y,
            z1 + (z2 - z1) * (u - k) + (x2 - x1) / length * lift,
        )

    ends = [u for u, _ in shape]
    cuts = sorted({*ends, *(k for k in range(len(line)) if min(ends) < k < max(ends))})
    for before, after in itertools.pairwise(cuts):
        u1, u2 = before + 1e-4, after - 1e-4
        if u2 <= u1:
            continue
        (low1, high1), (low2, high2) = span(u1), span(u2)
        m.sheet([[on_pipe(u1, low1), on_pipe(u2, low2)], [on_pipe(u1, high1 + 1e-3), on_pipe(u2, high2 + 1e-3)]], color)


def oval(u, y, ru, ry, turn=0.0, count=10):
    points = []
    for k in range(count):
        a = math.tau * k / count
        du, dy = math.cos(a), math.sin(a)
        c, s = math.cos(turn), math.sin(turn)
        points.append((u + ru * (du * c - dy * s), y + ry * (du * s + dy * c)))
    return points


def bolt(m, line, u, y, long, color, layer=2):
    """Lightning, striking along the line."""
    mural(m, line, [(u, y - 0.11), (u + long * 0.6, y + 0.02), (u + long * 0.45, y + 0.15), (u, y + 0.11)], color, layer)
    mural(m, line, [(u + long * 0.35, y + 0.03), (u + long, y + 0.18), (u + long * 0.5, y + 0.21)], color, layer)


def eyes(m, line, u, y, ru, ry, apart, layer=4):
    for s in (-1, 1):
        mural(m, line, oval(u, y + s * apart, ru, ry, count=9), "#f4f1f8", layer)
        mural(m, line, oval(u + ru * 0.25, y + s * apart * 0.75, ru * 0.35, ry * 0.38, count=6), "#1c1c26", layer + 1)


def big_murals(m):
    """On the left a scowling pet on a skateboard, and on the right a radio and a fish."""
    # Ragged edges where one color runs into the next.
    for k in range(7):
        y = FRONT + 0.09 + k * 0.39
        mural(m, PIPE, [(1.9, y - 0.12), (2.9 + 0.3 * (k % 2), y + 0.08), (1.9, y + 0.2)], ORANGE)
        mural(m, PIPE, [(5.2, y - 0.14), (6.3 - 0.4 * (k % 2), y), (5.2, y + 0.18)], (RED, PURPLE)[k % 2])
    for y, long in ((-0.04, 2.1), (0.88, 2.5), (1.69, 2.2)):
        bolt(m, PIPE, 4.2, y, long, YELLOW)
    mural(m, PIPE, oval(3.9, 0.85, 0.55, 1.19, 0.0, 16), "#4f9a2a", 2)  # the board, with its wheels
    for y in (0.12, 1.58):
        mural(m, PIPE, oval(4.65, y, 0.32, 0.14, count=9), "#8fd8cc", 3)
    mural(m, PIPE, oval(1.7, 0.85, 1.4, 0.76, count=16), "#2f6a2a", 2)  # headphones: the band, and then both ears
    mural(m, PIPE, oval(2.2, 0.85, 1.55, 0.76, count=16), "#4c4b6e", 3)
    for y in (0.05, 1.64):
        mural(m, PIPE, oval(2.5, y, 0.8, 0.15, count=9), "#2f6a2a", 4)
    eyes(m, PIPE, 2.6, 0.85, 0.75, 0.23, 0.26)
    for s in (-1, 1):
        brow = [(1.7, 0.85 + s * 0.55), (2.2, 0.85 + s * 0.55), (2.75, 0.85 + s * 0.05), (2.2, 0.85 + s * 0.05)]
        mural(m, PIPE, brow, "#3a3958", 6)

    for y, u, long, color in ((-0.22, 9.8, 3.5, LIME), (0.62, 9.9, 2.6, LIME), (1.99, 10.2, 3.6, LIME), (0.12, 12.0, 3.0, YELLOW)):
        mural(m, PIPE, [(u, y - 0.14), (u + long, y + 0.03), (u + long * 0.9, y + 0.24), (u + 0.5, y + 0.08)], color)
    mural(m, PIPE, oval(12.9, 0.63, 2.15, 0.41, 0.1, 16), TEAL, 2)
    mural(m, PIPE, [(9.8, -0.18), (11.6, 0.27), (11.5, 0.6), (9.9, 0.54), (10.6, 0.24)], TEAL, 2)
    mural(m, PIPE, oval(12.9, 0.63, 1.85, 0.31, 0.1, 16), "#f2c62a", 3)
    mural(m, PIPE, oval(14.1, 0.8, 0.32, 0.11, count=9), "#f8f4e0", 4)
    mural(m, PIPE, oval(14.1, 0.8, 0.14, 0.05, count=6), "#1c4a5a", 5)
    for u in (12.1, 12.8):
        mural(m, PIPE, [(u, 0.36), (u + 0.35, 0.54), (u, 0.73), (u + 0.12, 0.54)], "#c89a1c", 4)
    mural(m, PIPE, [(10.1, 1.18), (12.6, 1.31), (12.6, 2.07), (10.1, 1.95)], "#1f7f98", 2)  # the radio
    mural(m, PIPE, [(10.3, 1.25), (12.4, 1.37), (12.4, 2.01), (10.3, 1.89)], "#7fd0dc", 3)
    for y in (1.41, 1.83):
        mural(m, PIPE, oval(11.0, y, 0.48, 0.15, count=10), "#1f7f98", 4)
        mural(m, PIPE, oval(11.0, y, 0.22, 0.07, count=8), LIME, 5)
    mural(m, PIPE, [(11.8, 1.43), (12.15, 1.44), (12.15, 1.89), (11.8, 1.87)], "#1f7f98", 4)


def paint(face):
    x, _, z = face.calc_center_median()
    if z < 0.06:
        return CONCRETE
    if x < 0:
        return RED if z < 0.17 else PURPLE if z < 0.62 else ORANGE
    return "#8fd0d4" if z < 0.19 else "#5fb4c0" if z < 0.62 else "#e8b02e"


def cross_section(m, line, y, color, back=False):
    """Closes a pipe's end, from the ground up to its line."""
    for before, after in itertools.pairwise(line):
        (x1, z1), (x2, z2) = (after, before) if back else (before, after)
        m.sheet([[(x1, y, 0), (x2, y, 0)], [(x1, y, z1), (x2, y, z2)]], color)


def small_pipe(m):
    near, far = -2.83, -0.87

    def base(face):
        x, _, z = face.calc_center_median()
        if face.normal.z > 0.99:
            return CONCRETE if z < 0.1 else "#3fc8e8" if x < -1.5 else "#f5a02e"
        return "#6a2f80" if x < -1.8 else "#e8622a" if x < -0.9 else "#ffb02e"

    m.sheet([[(x, y, z) for x, z in SMALL] for y in (near, far)], base)
    cross_section(m, SMALL, near, "#54407a")
    cross_section(m, SMALL, far, CONCRETE_DARK, back=True)
    mural(m, SMALL, [(0.1, -2.5), (0.9, -2.08), (0.1, -1.25)], LIME)
    # A green lump with a hole in it, under orange drips.
    mural(m, SMALL, [(2.4, -2.75), (4.9, -2.66), (4.6, -1.83), (2.9, -1.7), (2.1, -2.17)], "#a8d83a", 2)
    mural(m, SMALL, oval(3.5, -2.25, 0.5, 0.17, count=10), "#5f9a24", 3)
    for u, y in ((1.3, -1.5), (2.0, -1.25), (2.9, -1.42), (3.8, -1.17)):
        mural(m, SMALL, [(u, y), (u + 0.8, y - 0.1), (u + 0.8, far - 0.03), (u, far - 0.03)], ORANGE)
    # Drips up the middle ridge.
    for y, color in ((-2.6, PURPLE), (-2.2, LIME), (-1.77, PURPLE), (-1.3, LIME)):
        low = [(6.1, y - 0.1), (7.6, y + 0.05), (9.9, y - 0.07)]
        mural(m, SMALL, [*low, (9.9, y + 0.17), (7.8, y + 0.23), (6.1, y + 0.05)], color)
    mural(m, SMALL, oval(10.5, -1.42, 0.32, 0.23, count=10), RED, 2)
    # A grinning red pet in flames.
    for k in range(6):
        y = near + 0.07 + k * 0.32
        mural(m, SMALL, [(11.05, y), (12.0 + 0.5 * (k % 2), y + 0.1), (11.05, y + 0.28)], (PURPLE, RED)[k % 2])
    for k in range(5):
        u = 12.5 + k * 0.6
        mural(m, SMALL, [(u - 0.4, -1.83), (u + 0.05, -1.17 - 0.13 * abs(k - 2)), (u + 0.4, -1.83)], "#c81e2a", 2)
    mural(m, SMALL, oval(13.7, -2.08, 1.35, 0.56, count=16), "#c81e2a", 2)
    for s in (-1, 1):
        mural(m, SMALL, oval(13.7 + s * 0.52, -1.87, 0.44, 0.2, count=10), "#f4f1f8", 4)
        mural(m, SMALL, oval(13.7 + s * 0.38, -1.9, 0.15, 0.08, count=7), "#1c1c26", 5)
        brow = [(13.7 + s * 0.1, -1.8), (13.7 + s * 1.0, -1.57), (13.7 + s * 1.0, -1.67), (13.7 + s * 0.1, -1.92)]
        mural(m, SMALL, brow[::s], "#8a1420", 5)
    mural(m, SMALL, [(12.9, -2.2), (14.5, -2.2), (14.2, -2.45), (13.7, -2.51), (13.2, -2.45)], "#f8f0d8", 4)


def flight(m, x1, x2, y, deep, top, bottom, count):
    """Steps down toward -Y from y, each `deep` from front to back, painted like water."""
    for k in range(count):
        with m.at((x1 + x2) / 2, y - deep * (k + 0.5)):
            m.box(x2 - x1, deep, top + (bottom - top) * (k + 1) / count, WATER[(k + count) % 4])


LANDING = (-1.85, -1.33, 0.55)
"""The landing between the two flights of stairs: its front and back, and its height."""


def stairs(m):
    """Two flights that widen toward the front, with swirls and a pet in a diving mask on the landing."""
    high, right = HIGH + 0.04, HALF + DECK
    near, far, half = LANDING
    flight(m, HALF, right, FRONT, (FRONT - far) / 4, high, half + 0.1, 4)
    with m.at(2.145, (near + far) / 2):
        m.box(1.45, far - near, half, "#3f8fd0")
        for k, (x, y, r, color) in enumerate(((-0.54, 0.09, 0.14, 2), (-0.42, -0.15, 0.09, 3))):
            with m.at(x, y, half + 0.004 * k):
                m.cyl(r, 0.005, WATER[color], sides=12)
        for k, (rx, ry, color) in enumerate(((0.44, 0.23, "#f0b8ec"), (0.36, 0.155, "#3fd83a"), (0.3, 0.11, "#f6f6fa"))):
            with m.at(0.21, -0.01 - 0.02 * (k > 0), half + 0.006 * k):
                around = [math.tau * i / 14 for i in range(14)]
                m.loft([[(rx * math.cos(a), ry * math.sin(a), z) for a in around] for z in (0, 0.007)], color)
        for x in (0.11, 0.31):
            with m.at(x, -0.03, half + 0.018):
                m.cyl(0.045, 0.005, "#1c1c26", sides=7)
    flight(m, 1.08, right, near, 0.2, half, 0.04, 4)
    with m.at(0.705, -1.76, 0.036):  # the same water, spilling over the floor
        m.box(0.75, 1.78, 0.004, "#5a6ad0")
    for x, y, r, color in ((0.69, -1.17, 0.29, 0), (0.74, -1.76, 0.29, 2), (0.67, -2.35, 0.29, 0)):
        with m.at(x, y, 0.041):
            for k in range(3):
                with m.at(z=0.005 * k):
                    m.cyl(r * (1 - 0.32 * k), 0.006, WATER[(color + k) % 4], sides=12)
    for x, start, end, up, down in ((2.3, FRONT + 0.1, far + 0.1, high, half + 0.1), (1.95, near + 0.08, near - 0.52, half, 0.17)):
        m.tube([(x, start, up + 0.02), (x, start, up + 0.36), (x, end, down + 0.34), (x, end, down)], 0.036, STEEL, sides=6)
        for y, z in ((start, up), (end, down)):
            with m.at(x, y, z):
                m.cyl(0.06, 0.08, TEAL, sides=8)


BENCH_SEAT = 0.24
"""The height of the bench's seat over the deck."""


def bench(m):
    for x in (-0.4, 0.4):
        with m.at(x):
            m.box(0.07, 0.36, BENCH_SEAT + 0.13, BLACK)
    with m.at(0, 0.17, BENCH_SEAT - 0.02, tilt=-10):
        m.box(0.76, 0.015, 0.32, BLACK)
    for k in range(5):
        with m.at(-0.3 + k * 0.15):
            with m.at(0, -0.015, BENCH_SEAT - 0.035):
                m.box(0.135, 0.33, 0.035, WOOD)
            with m.at(0, 0.14, BENCH_SEAT - 0.01, tilt=-10):
                m.box(0.135, 0.037, 0.31, WOOD)
    with m.at(0, 0.21, 0.54):
        m.box(0.88, 0.06, 0.045, BLACK)


def lamp(m):
    m.tube([(0, 0, 0), (0, 0, 0.98), (-0.06, 0, 1.1), (-0.21, 0, 1.1), (-0.26, 0, 0.98)], 0.027, "#4c505a", sides=6)
    with m.at(-0.26, 0, 0.86):
        m.ball(0.1, "#ffe89a", sides=8, material="glow")
        with m.at(z=0.07):
            m.cyl(0.115, 0.055, "#4c505a", top=0.03, sides=8)


def boards(m):
    """Three to borrow, on a rack with a spiky sign."""
    spikes = [(r * math.cos(a), 0.66 + r * math.sin(a)) for r, a in ((0.39 if k % 2 else 0.255, math.tau * k / 14) for k in range(14))]
    with m.at(0, 0.12):
        m.slab(spikes, 0.045, "#b07a52", back_face=True)
    for k, color in enumerate(("#2f78d0", "#e040c0", "#3fc8e8")):
        with m.at(0, -0.03, 0.075 + k * 0.225, tilt=-12, lean=-8):
            m.box(0.75, 0.06, 0.195, color, bevel=0.075)


PINES = ((-1.1, 2.61, 0.7), (0.45, 2.6, 0.74), (1.2, 2.62, 0.6))
"""Each pine's place and size."""


def build(m):
    m.box(5.84, 5.84, 0.035, CONCRETE, bevel=0.01)

    m.sheet([[(x, y, z) for x, z in PIPE] for y in (FRONT, BACK)], paint)
    cross_section(m, PIPE, FRONT, STONE)
    cross_section(m, PIPE, BACK, STONE, back=True)
    for y in (FRONT, BACK):
        m.tube([(x, y, z) for x, z in PIPE], 0.045, BLACK, sides=4)
    big_murals(m)

    top = HIGH + 0.07
    for s in (-1, 1):
        with m.at(s * (HALF + DECK / 2), (FRONT + BACK) / 2):
            m.box(DECK, BACK - FRONT, HIGH + 0.04, STONE)
            with m.at(z=HIGH + 0.04):
                m.box(DECK + 0.03, BACK - FRONT + 0.05, 0.03, CONCRETE)
        for k, color in enumerate((YELLOW, ORANGE, PURPLE, RED) if s < 0 else ("#f09a2e", YELLOW, YELLOW, "#eef2ea")):
            y = FRONT + 0.36 + k * 0.66
            with m.at(s * (HALF + 0.18), y, top):
                m.box(0.34, 0.66, 0.006, color)
                with m.at(z=0.012, turn=s * 90):
                    m.sheet([[(-0.2, -0.12, 0), (0.2, -0.12, 0)], [(-0.007, 0.15, 0), (0.007, 0.15, 0)]], "#7ae81a")
        for x, z, r in (
            (0.13, 0.2, 0.12),
            (0.34, 0.52, 0.16),
            (0.75, 0.78, 0.17),
            (0.82, 0.33, 0.16),
            (0.12, 0.84, 0.1),
            (1.05, 0.55, 0.1),
        ):
            with m.at(s * (HALF + x), FRONT, z):
                m.ball(r, "#7d7a74", scale=(1.15, 0.16, 0.8), sides=6)
    small_pipe(m)
    stairs(m)

    with m.at(-2.42, 1.85, top, turn=14):
        boards(m)
    for x, y in ((-2.58, 1.12), (-2.58, 0.24)):
        with m.at(x, y, top):
            m.box(0.36, 0.36, 0.26, "#a5703f")
            with m.at(z=0.26):
                m.box(0.46, 0.46, 0.06, "#d8d4c4")
                with m.at(z=0.06):
                    statue(m)
    with m.at(2.43, 1.97, top):
        bench(m)
    with m.at(2.75, 2.26, top):
        lamp(m)
    for x, y, size in PINES:
        with m.at(x, y, scale=size):
            pineTree.build(m)
    with m.at(-0.35, 2.6):
        m.snow(0.9, 0.54, 0.2, drip=0.015, seed=2, corner=0.5, detail=0.75)
    with m.at(0.15, -2.68, 0.03):  # beside the way in, between the small pipe and the stairs
        m.snow(0.42, 0.26, 0.17, drip=0.015, seed=5, corner=0.5, detail=0.5)


def statue(m):
    """A pet cast in gold."""
    gold = "#a08a3e"
    with m.at(z=0.15):
        m.ball(0.18, gold, sides=9)
        for lean in (-60, -20, 20, 60):
            with m.at(lean=lean), m.at(z=0.135):
                m.cyl(0.048, 0.12, gold, top=0.006, sides=5)
        for s in (-1, 1):
            with m.at(s * 0.06, -0.158, 0.03):
                m.ball(0.042, "#d8c878", sides=6)
