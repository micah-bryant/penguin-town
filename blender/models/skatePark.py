"""A half-pipe covered in murals, with wide stairs at one side and a small pipe in front."""

import itertools
import math

from models import pineTree

CONCRETE, CONCRETE_DARK, STONE = "#b4b1ac", "#8f8c8a", "#5c5c66"
STEEL, WOOD, BLACK = "#8a90a0", "#b98350", "#3a3a44"
ORANGE, YELLOW, RED, PURPLE, LIME, TEAL = "#f0922e", "#ffc83a", "#d9323a", "#7a2f8a", "#b5d83a", "#2f9fb4"
WATER = ("#2fa8c8", "#3f7fd0", "#4fd0e0", "#c040c0")
HIGH, HALF = 0.82, 1.2
FRONT, BACK = -0.35, 1.45
STEPS = 16


def _pipe(t):
    """Across the half-pipe: t from -1 at the left edge to 1 at the right."""
    flat = 0.34
    side = max(0, abs(t) - flat) / (1 - flat)
    a = side * math.pi / 2
    return math.copysign(0.36 + 0.84 * math.sin(a), t) if side else t / flat * 0.36, HIGH * (1 - math.cos(a)) + 0.04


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
SMALL = [(-1.93, 0.46), (-1.66, 0.46), *_slope(-1.66, 0.46, -1.24, 0.045), (-1.24, 0.045), (-1.08, 0.045)]
SMALL += [*_slope(-1.08, 0.045, -0.68, 0.46), (-0.68, 0.46), (-0.5, 0.46), *_slope(-0.5, 0.46, 0.22, 0.045), (0.22, 0.045)]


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
    mural(m, line, [(u, y - 0.07), (u + long * 0.6, y + 0.01), (u + long * 0.45, y + 0.1), (u, y + 0.07)], color, layer)
    mural(m, line, [(u + long * 0.35, y + 0.02), (u + long, y + 0.12), (u + long * 0.5, y + 0.14)], color, layer)


def eyes(m, line, u, y, ru, ry, apart, layer=4):
    for s in (-1, 1):
        mural(m, line, oval(u, y + s * apart, ru, ry, count=7), "#f4f1f8", layer)
        mural(m, line, oval(u + ru * 0.25, y + s * apart * 0.75, ru * 0.35, ry * 0.38, count=5), "#1c1c26", layer + 1)


def big_murals(m):
    """On the left a scowling pet on a skateboard, and on the right a radio and a fish."""
    # Ragged edges where one color runs into the next.
    for k in range(7):
        y = FRONT + 0.06 + k * 0.255
        mural(m, PIPE, [(1.9, y - 0.08), (2.9 + 0.3 * (k % 2), y + 0.05), (1.9, y + 0.13)], ORANGE)
        mural(m, PIPE, [(5.2, y - 0.09), (6.3 - 0.4 * (k % 2), y), (5.2, y + 0.12)], (RED, PURPLE)[k % 2])
    for y, long in ((-0.08, 2.1), (0.52, 2.5), (1.05, 2.2)):
        bolt(m, PIPE, 4.2, y, long, YELLOW)
    mural(m, PIPE, oval(3.9, 0.5, 0.55, 0.78, 0.0, 12), "#4f9a2a", 2)  # the board, with its wheels
    for y in (0.02, 0.98):
        mural(m, PIPE, oval(4.65, y, 0.32, 0.09, count=7), "#8fd8cc", 3)
    mural(m, PIPE, oval(1.7, 0.5, 1.4, 0.5, count=12), "#2f6a2a", 2)  # headphones: the band, and then both ears
    mural(m, PIPE, oval(2.2, 0.5, 1.55, 0.5, count=12), "#4c4b6e", 3)
    for y in (-0.02, 1.02):
        mural(m, PIPE, oval(2.5, y, 0.8, 0.1, count=7), "#2f6a2a", 4)
    eyes(m, PIPE, 2.6, 0.5, 0.75, 0.15, 0.17)
    for s in (-1, 1):
        mural(m, PIPE, [(1.7, 0.5 + s * 0.36), (2.2, 0.5 + s * 0.36), (2.75, 0.5 + s * 0.03), (2.2, 0.5 + s * 0.03)], "#3a3958", 6)

    for y, u, long, color in ((-0.2, 9.8, 3.5, LIME), (0.35, 9.9, 2.6, LIME), (1.25, 10.2, 3.6, LIME), (0.02, 12.0, 3.0, YELLOW)):
        mural(m, PIPE, [(u, y - 0.09), (u + long, y + 0.02), (u + long * 0.9, y + 0.16), (u + 0.5, y + 0.05)], color)
    mural(m, PIPE, oval(12.9, 0.36, 2.15, 0.27, 0.1, 12), TEAL, 2)
    mural(m, PIPE, [(9.8, -0.17), (11.6, 0.12), (11.5, 0.34), (9.9, 0.3), (10.6, 0.1)], TEAL, 2)
    mural(m, PIPE, oval(12.9, 0.36, 1.85, 0.2, 0.1, 12), "#f2c62a", 3)
    mural(m, PIPE, oval(14.1, 0.47, 0.32, 0.07, count=7), "#f8f4e0", 4)
    mural(m, PIPE, oval(14.1, 0.47, 0.14, 0.03, count=5), "#1c4a5a", 5)
    for u in (12.1, 12.8):
        mural(m, PIPE, [(u, 0.18), (u + 0.35, 0.3), (u, 0.42), (u + 0.12, 0.3)], "#c89a1c", 4)
    mural(m, PIPE, [(10.1, 0.72), (12.6, 0.8), (12.6, 1.3), (10.1, 1.22)], "#1f7f98", 2)  # the radio
    mural(m, PIPE, [(10.3, 0.76), (12.4, 0.84), (12.4, 1.26), (10.3, 1.18)], "#7fd0dc", 3)
    for y in (0.87, 1.14):
        mural(m, PIPE, oval(11.0, y, 0.48, 0.095, count=8), "#1f7f98", 4)
        mural(m, PIPE, oval(11.0, y, 0.22, 0.045, count=6), LIME, 5)
    mural(m, PIPE, [(11.8, 0.88), (12.15, 0.89), (12.15, 1.18), (11.8, 1.17)], "#1f7f98", 4)


def paint(face):
    x, _, z = face.calc_center_median()
    if z < 0.06:
        return CONCRETE
    if x < 0:
        return RED if z < 0.14 else PURPLE if z < 0.5 else ORANGE
    return "#8fd0d4" if z < 0.16 else "#5fb4c0" if z < 0.5 else "#e8b02e"


def cross_section(m, line, y, color, back=False):
    """Closes a pipe's end, from the ground up to its line."""
    for before, after in itertools.pairwise(line):
        (x1, z1), (x2, z2) = (after, before) if back else (before, after)
        m.sheet([[(x1, y, 0), (x2, y, 0)], [(x1, y, z1), (x2, y, z2)]], color)


def small_pipe(m):
    near, far = -1.8, -0.62

    def base(face):
        x, _, z = face.calc_center_median()
        if face.normal.z > 0.99:
            return CONCRETE if z < 0.1 else "#3fc8e8" if x < -1 else "#f5a02e"
        return "#6a2f80" if x < -1.2 else "#e8622a" if x < -0.6 else "#ffb02e"

    m.sheet([[(x, y, z) for x, z in SMALL] for y in (near, far)], base)
    cross_section(m, SMALL, near, "#54407a")
    cross_section(m, SMALL, far, CONCRETE_DARK, back=True)
    mural(m, SMALL, [(0.1, -1.6), (0.9, -1.35), (0.1, -0.85)], LIME)
    # A green lump with a hole in it, under orange drips.
    mural(m, SMALL, [(2.4, -1.75), (4.9, -1.7), (4.6, -1.2), (2.9, -1.12), (2.1, -1.4)], "#a8d83a", 2)
    mural(m, SMALL, oval(3.5, -1.45, 0.5, 0.1, count=8), "#5f9a24", 3)
    for u, y in ((1.3, -1.0), (2.0, -0.85), (2.9, -0.95), (3.8, -0.8)):
        mural(m, SMALL, [(u, y), (u + 0.8, y - 0.06), (u + 0.8, far - 0.02), (u, far - 0.02)], ORANGE)
    # Drips up the middle ridge.
    for y, color in ((-1.66, PURPLE), (-1.42, LIME), (-1.16, PURPLE), (-0.88, LIME)):
        mural(m, SMALL, [(6.1, y - 0.06), (7.6, y + 0.03), (9.9, y - 0.04), (9.9, y + 0.1), (7.8, y + 0.14), (6.1, y + 0.03)], color)
    mural(m, SMALL, oval(10.5, -0.95, 0.32, 0.14, count=8), RED, 2)
    # A grinning red pet in flames.
    for k in range(6):
        y = near + 0.04 + k * 0.19
        mural(m, SMALL, [(11.05, y), (12.0 + 0.5 * (k % 2), y + 0.06), (11.05, y + 0.17)], (PURPLE, RED)[k % 2])
    for k in range(5):
        u = 12.5 + k * 0.6
        mural(m, SMALL, [(u - 0.4, -1.2), (u + 0.05, -0.8 - 0.08 * abs(k - 2)), (u + 0.4, -1.2)], "#c81e2a", 2)
    mural(m, SMALL, oval(13.7, -1.35, 1.35, 0.34, count=12), "#c81e2a", 2)
    for s in (-1, 1):
        mural(m, SMALL, oval(13.7 + s * 0.52, -1.22, 0.44, 0.12, count=8), "#f4f1f8", 4)
        mural(m, SMALL, oval(13.7 + s * 0.38, -1.24, 0.15, 0.05, count=6), "#1c1c26", 5)
        brow = [(13.7 + s * 0.1, -1.18), (13.7 + s * 1.0, -1.04), (13.7 + s * 1.0, -1.1), (13.7 + s * 0.1, -1.25)]
        mural(m, SMALL, brow[::s], "#8a1420", 5)
    mural(m, SMALL, [(12.9, -1.42), (14.5, -1.42), (14.2, -1.57), (13.7, -1.61), (13.2, -1.57)], "#f8f0d8", 4)


def flight(m, x1, x2, y, top, bottom, count):
    """Steps down toward -Y, painted like water."""
    for k in range(count):
        with m.at((x1 + x2) / 2, y - 0.085 - k * 0.17):
            m.box(x2 - x1, 0.17, top + (bottom - top) * (k + 1) / count, WATER[(k + count) % 4])


def stairs(m):
    """Two flights that widen toward the front, with swirls and a pet in a diving mask on the landing."""
    high, half = HIGH + 0.04, 0.44
    flight(m, HALF, 1.93, FRONT, high, half + 0.1, 3)
    with m.at(1.44, FRONT - 0.71):
        m.box(0.98, 0.4, half, "#3f8fd0")
        for k, (x, y, r, color) in enumerate(((-0.36, 0.08, 0.1, 2), (-0.3, -0.12, 0.07, 3))):
            with m.at(x, y, half + 0.004 * k):
                m.cyl(r, 0.005, WATER[color], sides=10)
        for k, (rx, ry, color) in enumerate(((0.27, 0.17, "#f0b8ec"), (0.22, 0.11, "#3fd83a"), (0.18, 0.075, "#f6f6fa"))):
            with m.at(0.14, -0.01 - 0.02 * (k > 0), half + 0.006 * k):
                m.loft(
                    [[(rx * math.cos(a), ry * math.sin(a), z) for a in (math.tau * i / 12 for i in range(12))] for z in (0, 0.007)], color
                )
        for x in (0.08, 0.2):
            with m.at(x, -0.03, half + 0.018):
                m.cyl(0.028, 0.005, "#1c1c26", sides=6)
    flight(m, 0.72, 1.93, FRONT - 0.91, half, 0.04, 3)
    with m.at(0.47, -1.22, 0.036):  # the same water, spilling over the floor
        m.box(0.5, 1.1, 0.004, "#5a6ad0")
    for x, y, r, color in ((0.46, -0.9, 0.2, 0), (0.5, -1.24, 0.21, 2), (0.42, -1.58, 0.19, 0)):
        with m.at(x, y, 0.041):
            for k in range(3):
                with m.at(z=0.005 * k):
                    m.cyl(r * (1 - 0.32 * k), 0.006, WATER[(color + k) % 4], sides=10)
    for x, start, end, up, down in ((1.56, FRONT + 0.08, FRONT - 0.5, high, half + 0.1), (1.3, FRONT - 0.86, FRONT - 1.36, half, 0.1)):
        m.tube([(x, start, up + 0.02), (x, start, up + 0.26), (x, end, down + 0.24), (x, end, down)], 0.026, STEEL, sides=6)
        for y, z in ((start, up), (end, down)):
            with m.at(x, y, z):
                m.cyl(0.042, 0.06, TEAL, sides=7)


def bench(m):
    for x in (-0.27, 0.27):
        with m.at(x):
            m.box(0.05, 0.24, 0.15, BLACK)
            with m.at(z=0.15):
                m.box(0.06, 0.24, 0.1, BLACK)
    with m.at(0, 0.12, 0.19, tilt=-10):
        m.box(0.5, 0.01, 0.18, BLACK)
    for k in range(5):
        with m.at(-0.2 + k * 0.1):
            with m.at(0, -0.01, 0.15):
                m.box(0.09, 0.22, 0.025, WOOD)
            with m.at(0, 0.1, 0.19, tilt=-10):
                m.box(0.09, 0.025, 0.18, WOOD)
    with m.at(0, 0.14, 0.37):
        m.box(0.6, 0.04, 0.03, BLACK)


def lamp(m):
    m.tube([(0, 0, 0), (0, 0, 0.62), (-0.04, 0, 0.7), (-0.14, 0, 0.7), (-0.17, 0, 0.62)], 0.018, "#4c505a", sides=5)
    with m.at(-0.17, 0, 0.54):
        m.ball(0.065, "#ffe89a", sides=7, material="glow")
        with m.at(z=0.045):
            m.cyl(0.075, 0.035, "#4c505a", top=0.02, sides=7)


def boards(m):
    """Three to borrow, on a rack with a spiky sign."""
    spikes = [(r * math.cos(a), 0.44 + r * math.sin(a)) for r, a in ((0.26 if k % 2 else 0.17, math.tau * k / 14) for k in range(14))]
    with m.at(0, 0.08):
        m.slab(spikes, 0.03, "#b07a52", back_face=True)
    for k, color in enumerate(("#2f78d0", "#e040c0", "#3fc8e8")):
        with m.at(0, -0.02, 0.05 + k * 0.15, tilt=-12, lean=-8):
            m.box(0.5, 0.04, 0.13, color, bevel=0.05)


def build(m):
    with m.at(0, 0.02):
        m.box(3.9, 3.7, 0.035, CONCRETE, bevel=0.01)

    m.sheet([[(x, y, z) for x, z in PIPE] for y in (FRONT, BACK)], paint)
    cross_section(m, PIPE, FRONT, STONE)
    cross_section(m, PIPE, BACK, STONE, back=True)
    for y in (FRONT, BACK):
        m.tube([(x, y, z) for x, z in PIPE], 0.035, BLACK, sides=4)
    big_murals(m)

    top = HIGH + 0.07
    for s in (-1, 1):
        with m.at(s * (HALF + 0.34), (FRONT + BACK) / 2):
            m.box(0.68, BACK - FRONT, HIGH + 0.04, STONE)
            with m.at(z=HIGH + 0.04):
                m.box(0.7, BACK - FRONT + 0.04, 0.03, CONCRETE)
        for k, color in enumerate((YELLOW, ORANGE, PURPLE, RED) if s < 0 else ("#f09a2e", YELLOW, YELLOW, "#eef2ea")):
            y = FRONT + 0.24 + k * 0.43
            with m.at(s * (HALF + 0.13), y, top):
                m.box(0.23, 0.43, 0.006, color)
                with m.at(z=0.012, turn=s * 90):
                    m.sheet([[(-0.13, -0.08, 0), (0.13, -0.08, 0)], [(-0.005, 0.1, 0), (0.005, 0.1, 0)]], "#7ae81a")
        for x, z, r in ((0.08, 0.16, 0.08), (0.2, 0.42, 0.11), (0.45, 0.62, 0.12), (0.48, 0.26, 0.11), (0.06, 0.68, 0.07)):
            with m.at(s * (HALF + x), FRONT, z):
                m.ball(r, "#7d7a74", scale=(1.15, 0.16, 0.8), sides=6)
    small_pipe(m)
    stairs(m)

    with m.at(-1.62, 1.16, top, turn=14):
        boards(m)
    for x, y in ((-1.74, 0.72), (-1.74, 0.16)):
        with m.at(x, y, top):
            m.box(0.22, 0.22, 0.16, "#a5703f")
            with m.at(z=0.16):
                m.box(0.28, 0.28, 0.04, "#d8d4c4")
                with m.at(z=0.04):
                    statue(m)
    with m.at(1.71, 1.1, top, scale=0.84):
        bench(m)
    with m.at(1.9, 1.34, top):
        lamp(m)
    for x, y, size in ((-0.75, 1.72, 0.55), (0.3, 1.72, 0.62), (0.85, 1.7, 0.45)):
        with m.at(x, y, scale=size):
            pineTree.build(m)
    with m.at(-0.25, 1.72):
        m.snow(0.6, 0.36, 0.12, drip=0.01, seed=2, corner=0.5, detail=0.6)
    with m.at(0.16, -1.72):  # beside the way in, between the small pipe and the stairs
        m.snow(0.28, 0.16, 0.12, drip=0.01, seed=5, corner=0.5, detail=0.5)


def statue(m):
    """A pet cast in gold."""
    gold = "#a08a3e"
    with m.at(z=0.1):
        m.ball(0.12, gold, sides=8)
        for lean in (-60, -20, 20, 60):
            with m.at(lean=lean), m.at(z=0.09):
                m.cyl(0.032, 0.08, gold, top=0.004, sides=5)
        for s in (-1, 1):
            with m.at(s * 0.04, -0.105, 0.02):
                m.ball(0.028, "#d8c878", sides=5)
