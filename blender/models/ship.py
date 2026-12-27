"""The Pirate Ship, which lies in the sea off the Beach with its gangway on the snow: the ship of blender/ship.py in fewer planks."""

import itertools
import math

import ship as s
from lib import SEA_LEVEL

SIZE = 1.45
"""How large it stands on the island beside this model: its size in src/sim/catalog.ts."""
SHARE = 0.6
"""How large the ship is beside that of blender/ship.py."""
MIDDLE = (-0.205, 0.28)
"""Where the ship's own middle is, so that it and its gangway together lie around the origin."""
LOW_DECK = SEA_LEVEL / SIZE - s.SEA * SHARE
"""How high its low deck is, so that the sea comes up to the ship where it should."""
MAST, MAST_TOP = (0.1, 0.1), 3.5
GANGWAY = 0.72
DECK, DECK_LINE, DECK_SHADE = "#e0c49a", "#b0946c", "#cdb084"
SAIL, SAIL_SHADE, ROPE = "#f4f0ea", "#cfcac8", "#4a4750"


def planked(m):
    """The hull, with a pale foot, long planks that swing up at both ends, and upright ones above them there."""
    for side in (-1, 1):
        s.skin(m, s.STERN, s.BOW, lambda x: s.KEEL, lambda x: s.SEA + 0.2, s.PALE_DARK, side, 0.02, 0.6)
        for k, (low, high) in enumerate(itertools.pairwise((0, 0.34, 0.67, 1))):

            def level(x, share, foot=s.SEA + 0.18):
                return foot + (s.swing(x) - foot) * share

            for i, (a, b) in enumerate(itertools.pairwise((s.STERN, -1.9, -0.5, 0.9, 2.1, s.BOW))):
                color = s.PLANKS[(i * 2 + k * 5) % 6]
                s.skin(m, a, b, lambda x, t=low: level(x, t), lambda x, t=high: level(x, t), color, side, 0, 0.45)
        s.skin(m, -1.75, 1.75, s.swing, lambda x, side=side: s.sheer(x, side), s.PLANKS[1], side, 0, 0.3)
        for k, (a, b) in enumerate(itertools.pairwise([*s.steps(s.STERN, -1.75, 0.2), 0, *s.steps(1.75, s.BOW, 0.2)])):
            if a < b and a != 0 and b != 0:
                s.skin(m, a, b, s.swing, lambda x, side=side: s.sheer(x, side), s.PLANKS[(k * 5) % 6], side, 0, 1)
    ends = [[s.hull(s.STERN, z, side) for side in (1, -1)] for z in (s.KEEL, s.SEA + 0.2, 0, 0.72)]
    for (low, high), color in zip(itertools.pairwise(ends), (s.PALE_DARK, s.PLANKS[1], s.PLANKS[3])):
        m.sheet([low, high], color)


def stern_windows(m):
    """The part of the stern that stands out over the hull, on both sides, with two pairs of lit windows, and three behind."""
    for side in (-1, 1):
        for k, (a, b) in enumerate(itertools.pairwise(s.steps(-3.3, -1.95, 0.225))):
            s.skin(m, a, b, lambda x: -0.3, lambda x, side=side: s.sheer(x, side), s.PLANKS[(k * 5 + 2) % 6], side, 0.08, 1)
        for low, high, out in ((-0.36, -0.28, 0.14), (-0.82, -0.75, 0.1)):
            line = [s.hull(x, low, side, 0) for x in s.steps(-3.35, -1.85, 0.5)]
            s.rim(m, line[::-side], [(0, 0), (out, 0), (out, high - low), (0, high - low)], s.PALE)
        for x in (-2.95, -2.35):
            with s.before(m, x, -0.68, side, 0.02):
                for shift in (-0.075, 0.075):
                    with m.at(shift):
                        m.window(0.12, 0.25, "#6c6a72", pane="#ffc832", bars=(0, 0), arch=0.06, border=0.025, depth=0.03)
                with m.at(0, -0.04, -0.07):
                    m.box(0.36, 0.08, 0.04, s.GOLD)
    for y in (-0.55, 0, 0.55):
        with m.at(s.STERN + 0.12, y, -0.35, turn=-90):
            m.window(0.32, 0.4, s.PALE, pane="#ffc832", bars=(1, 0), arch=0.12, depth=0.06)


def port_holes(m):
    for side in (-1, 1):
        for x in (-1.25, -0.6, 0.05, 1.75):
            with s.before(m, x, -0.42, side, 0.0), m.at(tilt=90):
                m.cyl(0.15, 0.05, s.PALE, sides=8)
                with m.at(z=0.05):
                    m.cyl(0.095, 0.004, "#26242a", sides=8)


def decks(m):
    """The low one and those at both ends, with the walls and the stairs between them, and a hatch."""
    parts = ((s.STERN, s.BULKHEADS[0], s.HIGH), (*s.BULKHEADS, 0.0), (s.BULKHEADS[1], 3.25, s.HIGH))
    for x1, x2, z in parts:
        xs = s.steps(x1, x2, 0.45)
        m.sheet([[(x, side * s.inside(x, 0.02), z) for x in xs] for side in (-1, 1)], DECK)
        for x in s.steps(x1, x2, 0.23)[1:-1] if z else ():
            y = s.inside(x, 0.05)
            m.sheet([[(x + a, b, z + 0.01) for a in (-0.012, 0.012)] for b in (-y, y)], DECK_LINE)
    for y in s.steps(-1.4, 1.4, 0.28):
        m.sheet([[(x, y + b, 0.01) for x in s.BULKHEADS] for b in (-0.012, 0.012)], DECK_LINE)
    for x, way in zip(s.BULKHEADS, (1, -1)):
        m.sheet([[(x, y * way, z) for y in (-1.45, 1.45)] for z in (0, s.HIGH)], s.INNER[0])
        for y in (-1.12, 1.12):
            for k in range(3):
                with m.at(x + way * 0.08 * (2 * k + 1), y):
                    m.box(0.16, 0.5, s.HIGH * (3 - k) / 4, (DECK, DECK_SHADE)[k % 2])
    with m.at(-0.92, -0.05):
        m.box(0.85, 0.95, 0.05, "#a5653f")
        with m.at(z=0.052):
            m.box(0.86, 0.03, 0.002, "#5e3a2a")


def rails(m):
    line = s.around(s.sheer, fine=0.32)
    s.rim(m, line, [(-0.06, 0), (0.07, 0), (0.07, 0.11), (-0.06, 0.11)], s.PALE)
    with m.at(s.STERN + 0.02, 0, 0.72):
        m.box(0.13, 2.3, 0.11, s.PALE)
        m.tube([(0, -1.17, 0.06), (0, -1.08, 0.3), (0, 1.08, 0.3), (0, 1.17, 0.06)], 0.07, s.PALE, sides=5)
        for y in s.steps(-0.85, 0.85, 0.34):
            with m.at(-0.02, y, 0.08):
                m.lathe([(0.04, 0), (0.04, 0.2)], s.PALE_DARK, sides=3, open_ends=(True, True))
    high = lambda x, side: s.sheer(x, side) + 0.33  # noqa: E731
    bow = s.around(high, 1.75, 1.75, fine=0.34)
    sterns = [[s.hull(x, high(x, side), side) for x in (-2.42, -2.1, -1.75)] for side in (-1, 1)]
    for points in (bow, *sterns):
        m.tube(points, 0.04, s.RED, sides=5)
        for x, y, z in points[1:-1] if points is bow else points:
            with m.at(x, y, z - 0.24):
                m.lathe([(0.02, 0), (0.05, 0.07), (0.015, 0.22)], s.RED_DARK, sides=5, open_ends=(True, True))


def bow(m):
    with m.at(3.0, 0.12, s.HIGH + 0.05):
        m.tube([(-0.25, 0, 0.0), (1.05, 0.02, 0.42)], 0.085, "#c29a70", sides=7)
        m.tube([(-0.28, 0, -0.01), (0.12, 0.005, 0.118)], 0.115, "#8f9096", sides=7)
    for side in (-1, 1):  # the scroll
        curl = [(0.29 * (1 - k / 11) * math.cos(-k * 0.8), 0.29 * (1 - k / 11) * math.sin(-k * 0.8)) for k in range(10)]
        points = [s.hull(2.72 + x, 0.06 + z, side, s.facing(2.72 + x, 0.03)) for x, z in curl]
        m.tube([s.hull(3.25, 0.55, side, 0.02), s.hull(3.12, 0.33, side, 0.05), *points], 0.06, s.PALE, sides=4)
        board = [(2.72 + 0.27 * math.cos(math.tau * k / 9), 0.06 + 0.27 * math.sin(math.tau * k / 9)) for k in range(9)][::-side]
        m.flakes([([s.hull(x, z, side, s.facing(x, 0.03)) for x, z in board], s.PALE_DARK)])
        horn = [s.hull(x, z, side, s.facing(x, 0.03)) for x, z in ((2.46, -0.46), (2.62, -0.55), (2.78, -0.45), (2.8, -0.32))]
        m.tube(horn, 0.05, s.PALE, sides=3)
    x, y, z = s.hull(2.2, -0.1, -1, 0.05)
    m.tube([(x, y, z), (x + 0.05, y - 0.03, s.SEA - 0.1)], 0.04, "#6d6f78", sides=4)


def mast(m):
    """With a round nest at its top, a furled sail on its slanting yard, and rope ladders to both sides."""
    with m.at(*MAST):
        m.cyl(0.105, MAST_TOP, "#c39a70", top=0.075, sides=8, smooth=True)
        m.cyl(0.2, 0.3, "#7c4d3c", sides=9)
        with m.at(z=2.45):
            m.lathe([(0.1, -0.12), (0.3, 0), (0.36, 0.3), (0.31, 0.3), (0.27, 0.05), (0, 0.05)], "#a5653f", sides=10, smooth=False)
            for z, r in ((0.0, 0.31), (0.24, 0.365)):
                with m.at(z=z):
                    m.lathe([(r, 0), (r + 0.015, 0.03), (r, 0.06)], "#7a7c86", sides=10, open_ends=(True, True))
        with m.at(z=MAST_TOP):
            m.ball(0.1, s.GOLD, sides=6)
        ends = Vector2((-1.75, 1.6), (1.85, 2.55))
        m.tube([(x, 0.17, z) for x, z in (ends.at(k / 3) for k in range(4))], 0.055, "#a5653f", sides=6)
        for k in range(4):  # the sail hangs in bows between the ropes that tie it up
            rings = []
            for i in range(5):
                t = i / 4
                x, z = ends.at(0.03 + (k + 0.02 + 0.96 * t) * 0.235)
                deep = 0.05 + (0.33, 0.4, 0.42, 0.34)[k] * math.sin(math.pi * t) ** 0.7
                rings.append(
                    [
                        (x, 0.17 + 0.5 * deep * math.cos(a), z - 0.02 - deep * (0.5 - 0.5 * math.sin(a)))
                        for a in (math.tau * j / 6 for j in range(6))
                    ]
                )
            m.loft(rings, lambda face: SAIL if face.normal.z > -0.35 else SAIL_SHADE, smooth=True)
        for k in range(5):
            x, z = ends.at(0.03 + k * 0.235)
            with m.at(x, 0.17, z - 0.09):
                m.ball(0.085, "#8a7a5a", scale=(0.4, 1, 1.2), sides=5)
    for side in (-1, 1):
        feet = [(x, side * 1.56, s.sheer(x, side) + 0.08) for x in ((-0.62, -0.27, 0.08) if side < 0 else (0.25, 0.57, 0.89))]
        top = [(MAST[0] + x, MAST[1] + side * 0.1, 2.35) for x in (-0.07, 0, 0.07)]
        for a, b in zip(feet, top):
            m.tube([a, b], 0.02, ROPE, sides=3)
        for k in range(1, 9):
            t = k / 9.5
            left, right = ([p[i] + (q[i] - p[i]) * t for i in range(3)] for p, q in ((feet[0], top[0]), (feet[2], top[2])))
            m.tube([left, [(a + b) / 2 - 0.02 * (i == 2) for i, (a, b) in enumerate(zip(left, right))], right], 0.014, ROPE, sides=3)


class Vector2:
    """A line between two points."""

    def __init__(self, a, b):
        self.a, self.b = a, b

    def at(self, t):
        return tuple(p + (q - p) * t for p, q in zip(self.a, self.b))


def flag(m):
    """Black, with the bones of a fish over two crossed ice picks."""
    x, y = -2.35, s.half(-2.35)
    m.tube([(x, y, 0.5), (x, y, 2.35)], 0.028, "#8d9099", sides=5)
    with m.at(x, y, 2.38):
        m.ball(0.06, s.GOLD, sides=6)
    wave = lambda u: 0.07 * math.sin(u * 6.5) * u  # noqa: E731
    xs = [k / 6 for k in range(7)]
    for way in (1, -1):
        m.sheet([[(x - 0.03 - 1.0 * u, y + wave(u) - 0.004 * way, z) for u in xs[::-way]] for z in (1.55, 2.3)], "#26242b", smooth=True)

    def mark(points, wide):
        for (a, b), (c, d) in itertools.pairwise(points):
            long = math.hypot(c - a, d - b)
            p, q = -(d - b) / long * wide / 2, (c - a) / long * wide / 2
            corners = [(a - p, b - q), (c - p, d - q), (c + p, d + q), (a + p, b + q)]
            m.flakes([([(x - 1.03 + 1.0 * u, y + wave(1 - u) - 0.014, 1.55 + 0.75 * v) for u, v in corners], "#f4f2ec")])

    mark([(0.24, 0.5), (0.72, 0.5)], 0.045)
    for u, h in ((0.4, 0.2), (0.5, 0.17), (0.6, 0.12)):
        mark([(u, 0.5 - h), (u, 0.5 + h)], 0.035)
    head = ((0.14, 0.45), (0.2, 0.37), (0.33, 0.46), (0.33, 0.54), (0.2, 0.63), (0.14, 0.55))
    m.flakes([([(x - 1.03 + u, y + wave(1 - u) - 0.014, 1.55 + 0.75 * v) for u, v in head], "#f4f2ec")])
    mark([(0.7, 0.5), (0.82, 0.68)], 0.05)
    mark([(0.7, 0.5), (0.82, 0.32)], 0.05)


def on_deck(m):
    """A barrel, crates, the wheel and the chest."""
    with m.at(-2.75, 0.85, s.HIGH):
        m.lathe([(0.15, 0), (0.19, 0.18), (0.15, 0.36), (0, 0.36)], "#b98d4e", sides=8, smooth=False)
        with m.at(z=0.36):
            m.cyl(0.07, 0.16, "#ffd34a", sides=6, material="glow")
            with m.at(z=0.16):
                m.cyl(0.1, 0.09, "#5b5e68", top=0.01, sides=6)
    for x, y, size, turn in ((-2.85, -0.8, 0.36, 8), (-2.4, -1.0, 0.26, -12)):
        with m.at(x, y, s.HIGH, turn=turn):
            m.box(size * 1.1, size, size * 0.8, "#b59248")
            with m.at(z=size * 0.8 - 0.05):
                m.box(size * 1.16, size * 1.06, 0.06, "#d6b66a")
    with m.at(-1.85, 0.25, s.HIGH):
        m.box(0.1, 0.12, 0.26, s.RED_DARK)
        with m.at(-0.07, 0, 0.3, turn=-70), m.at(tilt=90):
            m.ring(0.14, 0.022, s.RED)
    with m.at(2.7, 0.5, s.HIGH, turn=-20):
        m.box(0.36, 0.24, 0.18, "#9d5a30")
        with m.at(z=0.18):
            m.box(0.37, 0.25, 0.08, s.GOLD, top=(1, 0.6))


def gangway(m, foot):
    """Loose boards from the snow, at the height `foot`, up to the low deck, with ropes on four posts."""
    top, low = (-1.36, 0.17), (-2.55, foot)
    for k in range(6):
        t = (k + 0.5) / 6
        y, z = (a + (b - a) * t for a, b in zip(top, low))
        with (
            m.at(GANGWAY + 0.012 * (-1) ** k, y, z, turn=2 * (-1) ** k, tilt=math.degrees(math.atan2(top[1] - foot, 1.19)) + 4),
            m.at(z=-0.03),
        ):
            m.box(0.58, 0.22, 0.045, ("#c2ae91", "#a4866b", "#b59a7c")[k % 3])
    for side in (-1, 1):
        x = GANGWAY + side * 0.33
        for y, z, h in ((-1.5, 0.05, 0.42), (-2.5, foot - 0.05, 0.42)):
            with m.at(x, y, z):
                m.cyl(0.025, h, "#7a7c86", sides=5)
                with m.at(z=h):
                    m.ball(0.045, s.GOLD, sides=5)
        m.tube([(x, -1.5, 0.45), (x, -2.0, 0.08), (x, -2.5, foot + 0.35)], 0.022, "#c8b48a", sides=4)


def build(m):
    with m.at(*MIDDLE, LOW_DECK, scale=SHARE):
        planked(m)
        stern_windows(m)
        port_holes(m)
        decks(m)
        rails(m)
        bow(m)
        mast(m)
        flag(m)
        on_deck(m)
        gangway(m, -LOW_DECK / SHARE)
