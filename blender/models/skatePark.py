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
        lift = 0.003 * layer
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


class Painted:
    """Our fluffy pet painted on a pipe, upright for whoever comes in at the front: its middle is `u` along the line and
    at `y`, its body reaches `r` to each side, and it leans `lean` degrees to the right. A piece of the line is `piece`
    long there. Everything on it is given as shares of `r`: to the right, and up."""

    def __init__(self, m, line, u, y, r, piece, lean=0.0):
        self.m, self.line, self.u, self.y, self.r, self.piece = m, line, u, y, r, piece
        self.sin, self.cos = math.sin(math.radians(lean)), math.cos(math.radians(lean))

    def shape(self, points, color, layer):
        """A closed outline."""
        turned = [(a * self.cos + b * self.sin, b * self.cos - a * self.sin) for a, b in points]
        mural(self.m, self.line, [(self.u + a * self.r / self.piece, self.y + b * self.r) for a, b in turned], color, layer)

    def spot(self, a, b, across, up, color, layer, count=12):
        self.shape([(a + across * math.cos(k), b + up * math.sin(k)) for k in (math.tau * i / count for i in range(count))], color, layer)

    def body(self, fur, tips, layer=3, tufts=(-68, -34, 0, 34, 68)):
        for k, lean in enumerate(tufts):
            a, long = math.radians(lean), (1.32, 1.5, 1.68)[2 - abs(k - len(tufts) // 2)]
            foot = [(0.9 * math.sin(a + s * 0.22), 0.8 * math.cos(a + s * 0.22)) for s in (-1, 1)]
            self.shape([foot[0], (long * math.sin(a), long * 0.92 * math.cos(a)), foot[1]], tips, layer)
        self.spot(0, 0, 1, 0.88, fur, layer + 1, 18)

    def eye(self, side, layer, look=(0.0, 0.0)):
        self.spot(side * 0.29, 0.26, 0.27, 0.34, "#fbfbff", layer, 12)
        self.spot(side * 0.24 + look[0], 0.24 + look[1], 0.1, 0.15, "#1c1c26", layer + 1, 8)


def leaping_pet(m):
    """Over its board in midair, with a bobble hat on, one eye shut and its tongue out."""
    pet = Painted(m, PIPE, 2.75, 0.95, 0.6, 0.38, lean=-24)
    pet.spot(0.1, -1.3, 1.25, 0.17, "#f4f1f8", 3, 14)  # the board and its wheels
    for a in (-0.6, 0.8):
        pet.spot(a, -1.5, 0.17, 0.15, "#3f7fd0", 4, 8)
    pet.body("#39cdb9", "#1f9a96", 4, tufts=(-84, -62, 0, 62, 84))
    pet.spot(0, -0.42, 0.62, 0.3, "#a5efe0", 6)  # its belly
    pet.eye(-1, 7, (0.06, 0.02))
    pet.shape([(0.08, 0.2), (0.34, 0.36), (0.62, 0.2), (0.62, 0.1), (0.34, 0.24), (0.08, 0.1)], "#0f5f60", 7)
    pet.shape([(-0.32, -0.12), (0.36, -0.12), (0.22, -0.36), (0.02, -0.44), (-0.2, -0.36)], "#0f4a50", 8)
    pet.spot(0.1, -0.42, 0.14, 0.19, "#ff7f9e", 9, 9)
    pet.shape([(-0.78, 0.66), (0.78, 0.66), (0.6, 1.18), (0.2, 1.42), (-0.2, 1.42), (-0.6, 1.18)], "#e8413c", 8)
    pet.shape([(-0.66, 0.98), (0.66, 0.98), (0.54, 1.2), (-0.54, 1.2)], "#f7f4ff", 9)
    pet.shape([(-0.84, 0.54), (0.84, 0.54), (0.8, 0.78), (-0.8, 0.78)], "#f7f4ff", 9)
    pet.spot(0, 1.56, 0.24, 0.22, "#ffd23a", 9, 10)


def comet_pet(m):
    """Laughing as it shoots through a night sky with a striped tail behind it."""
    mural(m, SMALL, [(11.05, -2.82), (14.96, -2.82), (14.96, -0.88), (11.05, -0.88)], "#2c2a6e")
    pet = Painted(m, SMALL, 13.3, -2.08, 0.46, 0.37, lean=24)
    for k, color in enumerate(("#ff5f6d", "#ffb52e", "#4fd0e0", "#b56af0")):
        a = -0.78 + k * 0.52
        pet.shape([(a - 0.27, 0), (a - 0.2, 1.9 + 0.35 * (k % 2)), (a + 0.12, 1.55 + 0.35 * (k % 2)), (a + 0.27, 0)], color, 2)
    pet.body("#fff0c4", "#ff9a45", 3)
    for s in (-1, 1):
        pet.eye(s, 6, (0.0, -0.03))
        pet.spot(s * 0.66, -0.12, 0.16, 0.11, "#ff9f94", 6, 8)
    pet.shape([(-0.42, -0.16), (0.42, -0.16), (0.28, -0.5), (0, -0.62), (-0.28, -0.5)], "#8a2f4a", 6)
    pet.spot(0, -0.48, 0.2, 0.1, "#ff7f9e", 7, 8)
    for u, y, size in ((11.6, -2.5, 0.09), (12.5, -2.68, 0.06), (14.6, -1.15, 0.1), (14.55, -2.55, 0.07), (11.75, -1.75, 0.06)):
        across = size / 0.33
        mural(m, SMALL, [(u - across, y), (u, y + size), (u + across, y), (u, y - size)], "#fff6b0", 2)


def big_murals(m):
    """On the left our pet leaping with its board, and on the right a radio and a fish."""
    # Ragged edges where one color runs into the next.
    for k in range(7):
        y = FRONT + 0.09 + k * 0.39
        mural(m, PIPE, [(1.9, y - 0.12), (2.9 + 0.3 * (k % 2), y + 0.08), (1.9, y + 0.2)], ORANGE)
        mural(m, PIPE, [(5.2, y - 0.14), (6.3 - 0.4 * (k % 2), y), (5.2, y + 0.18)], (RED, PURPLE)[k % 2])
    for y, long in ((-0.04, 2.1), (0.88, 2.5), (1.69, 2.2)):
        bolt(m, PIPE, 4.2, y, long, YELLOW)
    leaping_pet(m)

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
    comet_pet(m)


def flight(m, x1, x2, y, deep, top, bottom, count):
    """Steps down toward -Y from y, each `deep` from front to back, painted like water."""
    for k in range(count):
        with m.at((x1 + x2) / 2, y - deep * (k + 0.5)):
            m.box(x2 - x1, deep, top + (bottom - top) * (k + 1) / count, WATER[(k + count) % 4])


LANDING = (-1.85, -1.33, 0.55)
"""The landing between the two flights of stairs: its front and back, and its height."""


def floating_pet(m):
    """Painted flat on the landing, 0.44 from front to back: on its back in a striped ring, with sunglasses on."""

    def patch(x, y, rx, ry, color, layer, count=12):
        around = [math.tau * k / count for k in range(count)]
        m.loft(
            [[(x + rx * math.cos(a), y + ry * math.sin(a), 0.004 * layer) for a in around], [(x, y, 0.004 * layer)]],
            color,
            open_ends=(True, False),
        )

    count = 12
    for k in range(count):
        a, b = math.tau * k / count, math.tau * (k + 1) / count
        rows = [[(rx * math.cos(c), ry * math.sin(c), 0.004) for c in (a, b)] for rx, ry in ((0.34, 0.225), (0.19, 0.12))]
        m.sheet(rows, ("#ffd23a", "#fbfbff", "#ff6a5a")[k // 2 % 3])
    for k, lean in enumerate((-60, -30, 0, 30, 60)):
        a, long = math.radians(lean), (0.17, 0.195, 0.215, 0.195, 0.17)[k]
        right, left = [(0.14 * math.sin(a + s * 0.25), 0.13 * math.cos(a + s * 0.25), 0.008) for s in (1, -1)]
        m.loft(
            [[right, (1.1 * long * math.sin(a), long * math.cos(a), 0.008), left], [(0, 0.05, 0.008)]], "#7d3fc4", open_ends=(True, False)
        )
    patch(0, -0.005, 0.175, 0.145, "#b98af2", 3, 14)
    for s in (-1, 1):
        patch(s * 0.066, 0.03, 0.058, 0.045, "#1c1c30", 4, 8)
    m.sheet([[(-0.13, 0.045, 0.017), (0.13, 0.045, 0.017)], [(-0.13, 0.062, 0.017), (0.13, 0.062, 0.017)]], "#1c1c30")
    patch(0, -0.065, 0.05, 0.022, "#5a2a8a", 4, 8)


def stairs(m):
    """Two flights that widen toward the front, with swirls and a pet asleep in a swim ring on the landing."""
    high, right = HIGH + 0.04, HALF + DECK
    near, far, half = LANDING
    flight(m, HALF, right, FRONT, (FRONT - far) / 4, high, half + 0.1, 4)
    with m.at(2.145, (near + far) / 2):
        m.box(1.45, far - near, half, "#3f8fd0")
        for k, (x, y, r, color) in enumerate(((-0.54, 0.09, 0.14, 2), (-0.42, -0.15, 0.09, 3))):
            with m.at(x, y, half + 0.004 * k):
                m.cyl(r, 0.005, WATER[color], sides=12)
        with m.at(0.26, -0.01, half):
            floating_pet(m)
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
