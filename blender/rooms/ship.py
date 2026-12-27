"""The deck of the Pirate Ship, which lies beside a bank of snow: a low deck with the mast and the hatch, and high ones at the stern, where
it is steered, and at the bow. The lines of the ship are in blender/ship.py, and what moves is in src/render/ship.ts."""

import itertools
import math
from random import Random

import backdrop
import finds
import furniture as f
import plants
import ship as s
from drawn import beam
from goods import hoop
from lib import SNOW, curve, loop
from mathutils import Vector
from rooms.boilerRoom import bucket
from rooms.lighthouse import rope
from rooms.mineShack import chain
from rough import mixed, patchy

HIGH, SEA = s.HIGH, s.SEA
BANK = -0.5
"""How high the snow is beside the ship, where one steps onto the gangway."""
GANGWAY = 0.74
MAST = (0.1, 0.12)
NEST = 1.82
"""The floor of the crow's nest."""
YARD = ((-1.6, 1.14), (1.9, 2.1))
"""Both ends of the yard that carries the sail, as (x, z)."""
YARD_Y = 0.27
WHEEL = (-1.76, 0.2, HIGH + 0.2)
"""The hub of the wheel. Who steers stands at its left."""
CHEST = (2.55, 0.5)
MOPPER = (-2.42, 1.13)
"""Facing the viewer, with the puddle before it and the bucket at its left."""
FLAG = (-2.63, s.half(-2.63))
"""On the rail behind the stern."""
FLAG_TOP = 1.95
SIGN = (-1.29, -0.67, 0.385)
"""The lower edge of the sign for the hold: over the edge of the high deck, and its legs beside the hatch."""

BOARDS = ("#f0d9b5", "#e7cea6", "#f6e3c4", "#e2c79c", "#edd5af")
BOARD_LINE = "#8f6f48"
PALE, PALE_DARK, RED, RED_DARK, GOLD = s.PALE, s.PALE_DARK, s.RED, s.RED_DARK, s.GOLD
IRON, IRON_LIGHT, IRON_DARK = "#676a74", "#a2a5ae", "#3d3f48"
ROPE, ROPE_DARK = "#c9b27e", "#9c8656"
TAR = "#4b4852"
"""The ropes of the ladders."""
SAIL, SAIL_SHADE = "#f8f4ee", "#c9c4c4"


# --- the hull ---


def hull(m):
    for side in (-1, 1):
        s.skin(m, s.STERN, s.BOW, lambda x: s.KEEL, lambda x, side=side: s.sheer(x, side), s.DARK, side, -0.012, 0.12)
        foot = lambda x: SEA + 0.17  # noqa: E731
        for k, (a, b) in enumerate(itertools.pairwise((s.STERN, -1.9, -0.2, 1.4, 2.5, s.BOW))):
            s.plank(m, s.steps(a, b, 0.13), lambda x: s.KEEL, foot, (PALE_DARK, "#cdaa74")[k % 2], side, 0.012)
        s.long_planks(m, -1.95, 2.02, 6, side, seed=3 + side, fine=0.13)
        top = lambda x, side=side: s.sheer(x, side) + 0.02  # noqa: E731
        s.short_planks(m, 1.5, 2.02, s.swing, top, side, 0, 0.15, 5)
        s.short_planks(m, 2.02, 3.298, foot, top, side, 0, 0.17, 5, places=s.round_bow)  # round the bow they stand upright
        s.short_planks(m, -1.95, -1.34, s.swing, top, side, 0, 0.15, 6)
        s.plank(m, s.steps(-1.34, 1.5, 0.15), s.swing, top, s.PLANKS[1], side)
        stern_gallery(m, side)
        port_holes(m, side)
        scroll(m, side)
    behind = lambda y, z, _, out: (s.hull(s.STERN, z)[0] - out, -y, z)  # noqa: E731
    s.skin(m, -1.14, 1.14, lambda y: s.KEEL, lambda y: 0.74, s.DARK, out=-0.05, place=behind)
    with m.at(s.STERN, 0, 0.36):
        m.box(0.07, 2.3, 0.07, PALE, bevel=0.015)
    for low, high, kind in ((s.KEEL, SEA + 0.17, 0), (SEA + 0.17, 0.4, 1), (0.4, 0.74, 1)):
        if kind:
            s.short_planks(m, -1.14, 1.14, lambda y, at=low: at, lambda y, at=high: at, wide=0.16, seed=9, place=behind)
        else:
            s.plank(m, [-1.13, 0, 1.13], lambda y, at=low: at, lambda y, at=high: at, PALE_DARK, place=behind)
    for y in (-0.6, 0, 0.6):
        with m.at(s.hull(s.STERN, -0.35)[0] - 0.012, y, -0.35, turn=-90, tilt=14):
            m.window(0.34, 0.44, PALE, pane="#ffcb3a", bars=(1, 1), arch=0.14, depth=0.05)
    for side in (-1, 1):  # a post at each corner
        post = [s.hull(s.STERN, z, side, 0.035) for z in (s.KEEL, SEA + 0.17, -0.3, 0.4, 0.74)]
        m.tube(post, 0.052, s.PLANKS[4], sides=8)


def stern_gallery(m, side):
    """What stands out over the hull at the stern: upright planks above a sill, and under that two pairs of lit windows."""
    x1, x2, sill, foot = s.STERN, -1.92, -0.3, -0.8
    s.short_planks(m, x1, x2, lambda x: sill, lambda x: s.sheer(x, side) + 0.01, side, 0.08, 0.13, 11)
    luck = Random(4)
    for k in range(4):  # slanted ones between the sills
        z = lambda x, k=k: foot + (sill - foot) * k / 4  # noqa: E731
        color = s.grained(s.PLANKS[(k * 3) % 5], luck)
        s.plank(m, s.steps(x1, x2, 0.13), z, lambda x, z=z: z(x) + (sill - foot) / 4 - 0.006, color, side, 0.035, blend=True)
    for x, way in ((x1, side), (x2, -side)):  # both its ends
        for low, high, out in ((sill, s.sheer(x, side), 0.08), (foot, sill, 0.035)):
            ends = [[s.hull(x, z, side, each) for each in (-0.02, out + 0.01)] for z in (low, high)]
            m.sheet(ends if way > 0 else [row[::-1] for row in ends], s.PLANKS[4])
    for z, out, high in ((sill - 0.03, 0.135, 0.065), (foot - 0.035, 0.11, 0.075)):
        line = [s.hull(x, z, side) for x in s.steps(x1 - 0.03, x2 + 0.05, 0.12)][::-side]
        edge = [(-0.02, 0), (out - 0.02, 0), (out, 0.02), (out, high - 0.02), (out - 0.02, high), (-0.02, high)]
        s.rim(m, line, edge, PALE)
    post = [s.hull(x2 + 0.01, z, side, 0.04) for z in (foot, (sill + foot) / 2, sill)]
    m.tube(post, 0.04, PALE_DARK, sides=8)
    for x in (-2.93, -2.32):
        with s.before(m, x, -0.68, side, 0.045):
            for shift in (-0.085, 0.085):
                with m.at(shift):
                    m.window(0.13, 0.27, "#6c6a72", pane="#ffc21f", bars=(1, 1), arch=0.065, border=0.022, depth=0.035)
            with m.at(0, -0.045, -0.06):
                m.box(0.42, 0.1, 0.035, GOLD, bevel=0.008)
                with m.at(z=-0.02):
                    m.box(0.36, 0.07, 0.02, "#a9812a", bevel=0.004)
        if side < 0:
            x_, y_, z_ = s.hull(x, -0.5, side, 0.12)
            m.lamp(x_, y_, z_, "#ffc04a", 0.5, 0.4)


def port_holes(m, side):
    """Round and dark, in pale rings, and the one with the anchor's chain."""
    for x, z, r in ((-1.42, -0.4, 0.13), (-0.72, -0.42, 0.13), (-0.02, -0.42, 0.13), (1.72, -0.36, 0.13), (2.2, -0.1, 0.13)):
        with s.before(m, x, z, side, 0.008), m.at(tilt=90):
            m.lathe(
                [(r + 0.035, 0), (r + 0.04, 0.02), (r + 0.02, 0.05), (r - 0.01, 0.052), (r - 0.03, 0.03), (r - 0.035, 0)], PALE, sides=32
            )
            with m.at(z=0.016):
                m.cyl(r - 0.02, 0.002, "#24222a", sides=28)
            if x < 2:  # light on its glass
                with m.at(-0.03, 0.03, 0.02, turn=40):
                    m.box(0.022, 0.09, 0.001, "#5a5f70")
                for k in range(6):
                    a = math.tau * k / 6
                    with m.at((r + 0.012) * math.cos(a), (r + 0.012) * math.sin(a), 0.049):
                        m.ball(0.009, PALE_DARK, scale=(1, 1, 0.6), sides=6)
        if x > 2:
            at = Vector(s.hull(x, z, side, 0.07))
            with m.at(at.x, at.y, SEA - 0.05, scale=1.9):
                chain(m, 7, IRON, IRON_LIGHT)


def carved(m, side, line, wide):
    """A pale band that stands out from the bow along a line (x, z), so wide at each of its points."""
    rings = []
    for k, ((x, z), w) in enumerate(zip(line, wide)):
        (ax, az), (bx, bz) = line[max(0, k - 1)], line[min(len(line) - 1, k + 1)]
        far = math.hypot(bx - ax, bz - az)
        nx, nz = -(bz - az) / far * w, (bx - ax) / far * w
        ring = [(x + nx * u, z + nz * u, out) for u, out in ((-1, -0.02), (-1, 0.03), (-0.55, 0.06), (0.55, 0.06), (1, 0.03), (1, -0.02))]
        rings.append([s.hull(min(px, s.BOW - 0.004), pz, side, s.facing(px, out)) for px, pz, out in ring][::side])
    m.loft(rings, lambda p: mixed(PALE_DARK, PALE, 0.4 + 1.2 * patchy(p.x * 5, p.z * 5, 1, 3)), smooth=True, blend=True)


def scroll(m, side):
    """Carved, where the rail ends at the bow: a pale band that winds up on a board, and a horn below it."""
    middle, r = (2.72, 0.06), 0.3
    rings = []
    for far, out in ((1, -0.02), (1, 0.012), (0.93, 0.024), (0.02, 0.024)):
        ways = [math.tau * k / 28 for k in range(28)][::-side]
        points = [(middle[0] + r * far * math.cos(a), middle[1] + r * far * math.sin(a)) for a in ways]
        rings.append([s.hull(x, z, side, s.facing(x, out)) for x, z in points])
    m.loft(rings, PALE_DARK, smooth=True)
    line, wide = [(3.24, 0.56), (3.17, 0.45), (3.09, 0.32)], [0.06, 0.075, 0.08]
    for k in range(34):
        t = k / 33
        a, far = math.radians(12 - 590 * t), r * (1 - t) ** 0.85 + 0.015
        line.append((middle[0] + far * math.cos(a), middle[1] + far * math.sin(a)))
        wide.append(0.016 + 0.058 * (1 - t))
    carved(m, side, line, wide)
    horn = [(math.radians(-150 + 170 * k / 12), 0.075 * math.sin(math.pi * (0.06 + 0.88 * k / 12)) ** 0.8) for k in range(13)]
    carved(m, side, [(2.62 + 0.2 * math.cos(a), -0.4 + 0.17 * math.sin(a)) for a, _ in horn], [w for _, w in horn])


# --- the decks ---


def boards(m, edges, ends, z, seed, is_along=False):
    """A floor of worn boards between the given lines. Each runs to the back, from `ends(x)`; those that lie along the ship from
    `ends(y)`."""
    luck, last = Random(seed), -1

    def place(u, v, h):
        return (v, u, z + h) if is_along else (u, v, z + h)

    def lay(rows, color, **kw):
        m.sheet([[place(*p) for p in row] for row in (rows[::-1] if is_along else rows)], color, **kw)

    lay([[(u, ends(u)[k], 0) for u in s.steps(edges[0], edges[-1], 0.1)] for k in (0, 1)], mixed(BOARD_LINE, "#000000", 0.45))
    for a, b in itertools.pairwise(edges):
        a, b = a + 0.004, b - 0.004
        cut = luck.uniform(0.3, 0.7)
        for low, high in ((0, cut), (cut, 1)):
            last = luck.choice([k for k in range(len(BOARDS)) if k != last])
            color, far = BOARDS[last], luck.uniform(0, 30)

            def at(u, share):
                p, q = ends(u)
                return p + (q - p) * share

            def paint(p, color=color, far=far):
                along, across = (p.x, p.y) if is_along else (p.y, p.x)
                return mixed(color, "#a98a60", 0.42 * patchy(along * 1.4 + far, across * 9, 1, far))

            long = at((a + b) / 2, high) - at((a + b) / 2, low)
            gap, count = 0.003 / long, max(2, round(long / 0.16))
            shares = [low + gap + (high - low - 2 * gap) * k / count for k in range(count + 1)]
            across = [a, a + 0.008, (a + b) / 2, b - 0.008, b]
            lay([[(u, at(u, t), 0.001 if i in (0, 4) else 0.006) for i, u in enumerate(across)] for t in shares], paint, blend=True)
            for k in range(3):  # its grain
                u, wave = a + (b - a) * (k + luck.uniform(0.3, 0.7)) / 3, luck.uniform(0, 6)
                start = low + (high - low) * luck.uniform(0.03, 0.3)
                end = start + (high - start) * luck.uniform(0.5, 0.94)
                line = [start + (end - start) * i / 9 for i in range(10)]
                sway = [u + 0.012 * math.sin(i * 1.1 + wave) for i in range(10)]
                rows = [[(x - 0.0022, at(x, t), 0.0075), (x + 0.0022, at(x, t), 0.0075)] for x, t in zip(sway, line)]
                lay(rows, mixed(color, BOARD_LINE, 0.55))
            for u, t in itertools.product((a + 0.03, b - 0.03), (low + 0.035 / long, high - 0.035 / long)):
                nail = [(u + 0.006 * math.cos(c), at(u, t) + 0.006 * math.sin(c), 0.0078) for c in (math.tau * k / 6 for k in range(6))]
                m.flakes([([place(*p) for p in (nail[::-1] if is_along else nail)], "#7a5c3a")])


def decks(m):
    left, right = s.BULKHEADS

    outline = [s.hull(x, HIGH, 1, -0.03) for x in s.steps(s.STERN, s.BOW, 0.01)]

    def ends(x):  # as far as behind the boards of the wall at that height, and no longer than the edge before the low deck
        y = next((y for at, y, _ in outline if at >= x), 0.0)
        return -min(y, 1.44), min(y, 1.44)

    luck = Random(8)

    def cuts(a, b, wide):
        points = [a]
        while points[-1] < b - wide * 1.5:
            points.append(points[-1] + wide * luck.uniform(0.85, 1.15))
        return [*points, b]

    boards(m, cuts(s.STERN + 0.06, left + 0.03, 0.17), ends, HIGH, 1)
    boards(m, cuts(right - 0.03, 3.21, 0.17), ends, HIGH, 2)

    def along(y):  # as far as the hull is wide enough
        fits = [x for x in s.steps(left - 0.02, right + 0.02, 0.05) if s.inside(x, 0.045) >= abs(y)]
        return min(fits), max(fits)

    boards(m, cuts(-1.51, 1.51, 0.2), along, 0, 3, is_along=True)
    # The walls before the high decks, with a pale edge.
    for x, way in ((left, 1), (right, -1)):
        wall = lambda y, z, _, out, x=x, way=way: (x + way * out, y * way, z)  # noqa: E731
        s.skin(m, -1.46, 1.46, lambda y: 0, lambda y: HIGH, s.DARK, out=0.0, place=wall, fine=0.7)
        s.short_planks(m, -1.46, 1.46, lambda y: 0.004, lambda y: HIGH - 0.03, wide=0.15, seed=5, colors=s.INNER, place=wall)
        with m.at(x + way * 0.012, 0, HIGH - 0.032):
            m.box(0.07, 2.9, 0.045, PALE, bevel=0.012)
    for x, way in ((left, 1), (right, -1)):
        for side in (-1, 1):
            stairs(m, x, way, side * 1.12)


def stairs(m, x, way, y):
    """Three steps from the low deck to a high one, with solid sides."""
    run, rise, wide = 0.15, HIGH / 4, 0.5
    for k in range(3):
        with m.at(x + way * (run * (2.5 - k)), y, 0):
            m.box(run, wide - 0.05, rise * (k + 1) - 0.03, "#8d6f4c")
            with m.at(way * 0.012, 0, rise * (k + 1) - 0.03):
                color = BOARDS[k]
                m.box(
                    run + 0.03,
                    wide - 0.02,
                    0.03,
                    lambda p, c=color: mixed(c, "#a98a60", 0.5 * patchy(p.x * 9, p.y, 1, 2)),
                    bevel=0.008,
                    blend=True,
                )
    for side in (-1, 1):
        outline = [(0, 0), (3 * run + 0.03, 0), (3 * run + 0.03, 0.05), (0.06, HIGH - 0.02), (0, HIGH - 0.02)]
        points = [(x + way * u, z) for u, z in outline]
        with m.at(0, y + side * (wide / 2) - 0.0125):
            m.slab(points if way > 0 else points[::-1], 0.025, "#b8965f", back_face=True)


def walls_inside(m):
    """The boards on the inner side of the ship's walls."""
    for side in (-1, 1):
        for a, b, low in ((s.STERN + 0.05, s.BULKHEADS[0], HIGH), (*s.BULKHEADS, 0.0), (s.BULKHEADS[1], s.BOW - 0.02, HIGH)):
            top = lambda x, side=side: s.sheer(x, side) + 0.03  # noqa: E731
            along = {"places": s.round_bow, "is_inner": True}
            s.skin(m, a, b, lambda x, at=low: at - 0.03, top, s.DARK, side, -0.04, **along)
            s.short_planks(m, a, b, lambda x, at=low: at, top, side, -0.05, 0.16, 7, s.INNER, **along)
    stern = lambda y, z, _, out: (s.hull(s.STERN, z)[0] + 0.07 + out, y, z)  # noqa: E731
    s.skin(m, -1.15, 1.15, lambda y: HIGH - 0.03, lambda y: 0.74, s.DARK, out=-0.004, place=stern)
    s.short_planks(m, -1.12, 1.12, lambda y: HIGH, lambda y: 0.74, wide=0.16, seed=8, colors=s.INNER, place=stern)


def rails(m):
    """The thick pale rail that swings up at both ends, and the round red ones over it on turned posts."""
    profile = [(-0.075, 0.0), (0.06, -0.01), (0.09, 0.015), (0.1, 0.06), (0.085, 0.095), (0.05, 0.11), (-0.05, 0.11), (-0.075, 0.095)]
    pale = lambda p: mixed(PALE_DARK, "#eed6a6", 0.25 + 0.75 * patchy(p.x * 1.6, p.y * 3 + p.z * 9, 1, 4))  # noqa: E731
    s.rim(m, s.around(s.sheer, fine=0.085), profile, pale, blend=True)
    # Around the stern it goes on as a high one, over turned bars.
    x, high = s.STERN + 0.02, 1.08
    line = curve(
        [
            (x, -1.18, 0.74),
            (x - 0.03, -1.13, 0.96),
            (x - 0.05, -0.85, high),
            (x - 0.05, 0, high + 0.02),
            (x - 0.05, 0.85, high),
            (x - 0.03, 1.13, 0.96),
            (x, 1.18, 0.74),
        ],
        40,
    )
    m.tube(line, 0.076, pale, sides=12, blend=True)
    with m.at(x, 0, 0.72):
        m.box(0.15, 2.36, 0.07, pale, bevel=0.02, blend=True)
    for k in range(9):
        y = -0.96 + 0.24 * k
        with m.at(x - 0.02, y, 0.78):
            m.lathe([(0.032, 0), (0.038, 0.02), (0.022, 0.06), (0.042, 0.14), (0.022, 0.23), (0.026, 0.28)], PALE_DARK, sides=12)
    lift = 0.27

    def high_rail(x, side):
        return s.sheer(x, side) + lift

    lines = [s.around(high_rail, 1.68, 1.68, -0.01, 0.1)]
    for side in (-1, 1):
        line = [s.hull(x, high_rail(x, side), side, -0.01) for x in s.steps(-2.36, -1.62, 0.1)]
        lines.append(line)
    y = 0.74  # before the high deck at the bow
    lines.append([(s.BULKHEADS[1] + 0.06, y - 2 * y * k / 8, HIGH + 0.27) for k in range(9)])
    for k, line in enumerate(lines):
        points = [Vector(p) for p in line]
        ends = [
            points[0] + (points[0] - points[1]).normalized() * 0.05,
            *points,
            points[-1] + (points[-1] - points[-2]).normalized() * 0.05,
        ]
        m.tube(
            [tuple(p) for p in ends],
            0.036,
            lambda p: mixed(RED_DARK, "#c47a4e", 0.3 + 0.8 * patchy(p.x * 2, p.y * 2, 1, 6)),
            sides=12,
            blend=True,
        )
        for end in (ends[0], ends[-1]):
            with m.at(*end):
                m.ball(0.043, RED, sides=14)
        deck = lift - 0.1 if k < 3 else 0.27
        far, along = 0.12, 0.0
        for a, b in itertools.pairwise(points):
            step = (b - a).length
            while along + step >= far:
                post(m, a + (b - a) * ((far - along) / step), deck)
                far += 0.2
            along += step


def post(m, top, high):
    """A turned one in the shape of a drop, hanging from a rail by its neck."""
    with m.at(top.x, top.y, top.z - high - 0.01):
        m.lathe([(0.018, 0), (0.026, 0.01), (0.024, 0.018)], IRON, sides=12)
        drop = [(0.02, 0.012), (0.036, 0.035), (0.042, 0.062), (0.036, 0.09), (0.02, 0.115), (0.015, 0.13), (0.017, high)]
        m.lathe(drop, lambda p: mixed("#6a3426", "#c07a58", p.z / 0.13 * 0.9), sides=14, blend=True, open_ends=(True, True))


# --- the mast ---


def mast(m):
    x, y = MAST
    with m.at(x, y):
        wood = lambda p: mixed("#a97f54", "#d9b286", 0.2 + 0.8 * patchy((p.x + p.y) * 14, p.z * 1.4, 1, 2))  # noqa: E731
        rows = [(0.105 - 0.016 * k / 12, NEST * k / 12) for k in range(13)]
        m.lathe(rows, wood, sides=24, blend=True, open_ends=(True, True))
        # Around its foot a ring with pins, on which ropes are made fast.
        m.lathe(
            [(0.2, 0), (0.215, 0.015), (0.21, 0.05), (0.17, 0.07), (0.16, 0.2), (0.2, 0.225), (0.205, 0.265), (0.19, 0.28), (0.1, 0.28)],
            "#84503c",
            sides=28,
        )
        for z in (0.052, 0.226):
            with m.at(z=z):
                hoop(m, [(0.2, 0), (0.216, 0.008), (0.2, 0.016)], "#a86c50", sides=28)
        for k in range(9):
            a = math.tau * (k + 0.5) / 9
            with m.at(0.165 * math.cos(a), 0.165 * math.sin(a), 0.28):
                m.lathe([(0.009, 0), (0.009, 0.02), (0.016, 0.035), (0.014, 0.065), (0.008, 0.08), (0, 0.082)], IRON_LIGHT, sides=10)
        for k, (z, r) in enumerate(((0.31, 0.118), (0.327, 0.12), (0.344, 0.118), (1.38, 0.108), (1.397, 0.11), (1.414, 0.108))):
            with m.at(z=z):
                m.ring(r, 0.011, (ROPE, ROPE_DARK)[k % 2])
        # The thin one above the nest.
        with m.at(0, 0.24, NEST - 0.05):
            m.lathe([(0.03, 0), (0.026, 0.4), (0.02, 0.78)], "#c79a6c", sides=14, open_ends=(True, True))
            with m.at(z=0.8):
                m.ball(0.045, GOLD, sides=16)
        nest(m)
    arrow_up(m)
    shrouds(m)
    aloft(m)
    sail(m)


def arrow_up(m):
    """A carved board on the mast that shows the way up."""
    with m.at(MAST[0] + 0.13, MAST[1] - 0.105, 1.02, turn=14, lean=3):
        outline = [(-0.1, 0.01), (-0.02, 0), (0.09, 0.015), (0.105, 0.1), (0.095, 0.36), (0.02, 0.375), (-0.095, 0.36), (-0.11, 0.2)]
        m.slab(outline, 0.03, "#6b3d2a", back_face=True)
        with m.at(0, -0.008):
            m.slab([(x * 0.8, 0.188 + (z - 0.188) * 0.88) for x, z in outline], 0.01, "#8d5539")
        with m.at(0, -0.018):
            m.slab([(-0.024, 0.07), (0.024, 0.07), (0.02, 0.21), (0.062, 0.2), (0, 0.32), (-0.062, 0.2), (-0.02, 0.21)], 0.012, "#ecc58b")
        for x, z in itertools.product((-0.082, 0.082), (0.035, 0.335)):
            with m.at(x, -0.006, z):
                m.ball(0.009, IRON_DARK, sides=6)


def nest(m):
    """Round, of staves with iron bands."""
    wood = ("#a5623c", "#955534", "#b26d45")
    r = 0.33
    m.lathe(
        [(0.095, NEST - 0.2), (0.12, NEST - 0.14), (0.27, NEST - 0.03), (r - 0.01, NEST - 0.02)],
        "#7c4a34",
        sides=28,
        open_ends=(True, True),
    )
    with m.at(z=NEST + 0.018):
        m.cyl(r - 0.005, 0.02, "#c79468", sides=28)
        for y in (-0.2, -0.1, 0, 0.1, 0.2):
            with m.at(0, y, 0.0205):
                f.flat(m, 2 * math.sqrt(0.31**2 - y * y), 0.006, "#7f5638")
    for k in range(16):
        a, b = math.tau * k / 16 - 0.012, math.tau * (k + 1) / 16 + 0.012  # over the next ones, so that no light shows between two
        lap = 0.003 * (k % 2)
        for out, way in ((0.0, 1), (-0.022, -1)):
            ways = [a, (a + b) / 2, b][::way]
            rows = [
                [((r + g + out + lap) * math.cos(t), (r + g + out + lap) * math.sin(t), NEST + z) for t in ways]
                for g, z in ((0, -0.03), (0.02, 0.075), (0.032, 0.17))
            ]
            m.sheet(rows, wood[(k * 2) % 3], smooth=True)
    with m.at(z=NEST + 0.165):
        m.lathe(
            [
                (r - 0.002, 0),
                (r + 0.045, 0),
                (r + 0.052, 0.012),
                (r + 0.045, 0.026),
                (r - 0.002, 0.026),
                (r - 0.008, 0.012),
                (r - 0.002, 0),
            ],
            "#8a4a30",
            sides=32,
            open_ends=(True, True),
        )
    for z, g in ((-0.022, 0.004), (0.1, 0.027)):
        with m.at(z=NEST + z):
            hoop(m, [(r + g, 0), (r + g + 0.01, 0.004), (r + g + 0.012, 0.026), (r + g + 0.002, 0.03), (r + g, 0)], IRON, sides=32)


FEET = (-0.74, -0.38, -0.02)
"""How far along the ship the ropes of the ladders are fastened outside the rail."""


def shrouds(m):
    """Rope ladders from outside the rail to the mast, on both sides, whose rungs sag. The one behind sways a little."""
    for side in (-1, 1):
        places = FEET if side < 0 else (0.28, 0.55, 0.82)  # behind, it is seen at the other side of the mast
        feet = [Vector(s.hull(x, s.sheer(x, side) - 0.02, side, 0.13)) for x in places]
        top = Vector((MAST[0], MAST[1] + side * 0.1, NEST - 0.2))
        tops = [top + Vector((shift, 0, 0)) for shift in (-0.08, 0, 0.08)]
        with m.piece("shroud", *top) if side > 0 else m.at():
            for a, b in zip(feet, tops):
                m.tube([tuple(a), tuple((a + b) / 2), tuple(b)], 0.018, TAR, sides=6)
            for k in range(1, 13):
                t = 0.01 + k / 13.2
                across = [a.lerp(b, t) for a, b in zip(feet, tops)]
                line = []
                for p, q in itertools.pairwise(across):
                    line += [p.lerp(q, i / 4) - Vector((0, 0, 0.11 * (p - q).length * 4 * (i / 4) * (1 - i / 4))) for i in range(4)]
                m.tube([tuple(p) for p in (*line, across[-1])], 0.0135, TAR, sides=5)
                for p in across:
                    with m.at(*p):
                        m.ball(0.025, "#35323c", sides=6)
        for a in feet:  # what they are made fast to
            y = a.y - side * 0.06
            with m.at(a.x, y, a.z - 0.02):
                m.box(0.05, 0.14, 0.03, IRON, bevel=0.006)
            with m.at(a.x, a.y, a.z + 0.02):
                m.ball(0.026, "#2f2c36", scale=(1, 0.7, 1.3), sides=10)


def aloft(m):
    """Up the ladder before the mast: from the deck onto the rail beside it, round its last rope, up outside of it, and by the hoops of
    the nest over its edge."""
    nest = (MAST[0], MAST[1] - 0.17, NEST + 0.045)
    foot, top = Vector(s.hull(FEET[1], s.sheer(FEET[1]) - 0.02, -1, 0.13)), Vector((MAST[0], MAST[1] - 0.1, NEST - 0.2))
    way = (top - foot).normalized()
    before = way.cross(Vector((-1, 0, 0))).normalized() * 0.115
    low, high = foot.lerp(top, 0.1) + before, foot.lerp(top, 0.8) + before
    m.rigging(
        (0.2, -1.22, 0),
        (0.2, -1.55, 0.14),
        tuple(low),
        tuple(high),
        (high.x + 0.005, high.y + 0.02, NEST + 0.15),
        nest,
    )
    m.spot("crowsNest", *nest, turn=0)


def on_yard(t):
    (x1, z1), (x2, z2) = YARD
    return x1 + (x2 - x1) * t, z1 + (z2 - z1) * t


def sail(m):
    """Furled on a slanting yard, and tied up in bows. It sways around the yard."""
    x0, z0 = on_yard(0.5)
    with m.piece("sail", x0, YARD_Y, z0), m.at(0, YARD_Y):
        ends = [on_yard(k / 10) for k in range(11)]
        wood = lambda p: mixed("#7d4326", "#b9703f", 0.2 + 0.9 * patchy(p.x * 2, p.z * 9, 1, 4))  # noqa: E731
        m.loft(
            [
                [(x, 0.052 * w * math.cos(a), z + 0.052 * w * math.sin(a)) for a in (math.tau * i / 12 for i in range(12))]
                for (x, z), w in zip(ends, (0.62, 0.8, 0.9, 1, 1, 1, 1, 1, 0.9, 0.8, 0.62))
            ],
            wood,
            smooth=True,
            blend=True,
        )
        bows = ((0.035, 0.27, 0.31), (0.27, 0.5, 0.38), (0.5, 0.76, 0.42), (0.76, 0.965, 0.34))
        for k, (a, b, deep) in enumerate(bows):
            rings = []
            for i in range(15):
                t = i / 14
                x, z = on_yard(a + (b - a) * t)
                full = math.sin(math.pi * t) ** 0.62
                down, out = 0.035 + deep * full, 0.03 + 0.15 * full
                ring = []
                for j in range(16):
                    c = math.tau * j / 16
                    fold = 1 + 0.07 * math.sin(c * 5 + i * 0.7 + k)
                    ring.append(
                        (
                            x,
                            -0.015 - out * fold * math.cos(c) * (1 - 0.25 * math.sin(c)),
                            z - 0.035 - down * (0.5 - 0.5 * math.sin(c)) * fold,
                        )
                    )
                rings.append(ring[::-1])
            shade = lambda p: mixed(SAIL_SHADE, SAIL, 1.2 + 2.6 * (p.z - on_yard((p.x - YARD[0][0]) / (YARD[1][0] - YARD[0][0]))[1]))  # noqa: E731
            m.loft(rings, shade, smooth=True, blend=True)
            for i in range(4):  # rings of rope through holes in its edge
                x, z = on_yard(a + (b - a) * (i + 0.6) / 4.2)
                m.tube(
                    [
                        (x + 0.012 * math.sin(c), 0.068 * math.cos(c) - 0.008, z - 0.022 + 0.085 * math.sin(c))
                        for c in (math.tau * j / 12 for j in range(13))
                    ],
                    0.008,
                    "#5e5a64",
                    sides=5,
                )
        for t in (0.27, 0.5, 0.76):
            x, z = on_yard(t)
            for shift in (-0.016, 0.016):
                m.tube(
                    [
                        (x + shift, 0.085 * math.cos(c) - 0.012, z - 0.045 + 0.125 * math.sin(c))
                        for c in (math.tau * j / 14 for j in range(15))
                    ],
                    0.016,
                    (ROPE, ROPE_DARK)[shift > 0],
                    sides=6,
                )
            for way in (-1, 1):  # the ends of the bow
                m.tube(
                    curve([(x, -0.1, z - 0.06), (x + way * 0.05, -0.12, z - 0.1), (x + way * 0.045, -0.12, z - 0.18)], 6),
                    0.009,
                    ROPE,
                    sides=5,
                )
    with m.at(MAST[0], YARD_Y - 0.06, on_yard(0.515)[1]):
        m.box(0.1, 0.16, 0.09, IRON_DARK, bevel=0.015)


# --- on the low deck ---


def hatch(m):
    """Its two flaps open upward by their outer edges: whoever builds the hold makes the pieces turn."""
    x1, x2, y1, y2 = -1.3, -0.42, -0.52, 0.38
    middle, deep = (y1 + y2) / 2, (y2 - y1) / 2
    with m.at((x1 + x2) / 2, middle):
        m.box(x2 - x1 + 0.09, y2 - y1 + 0.09, 0.035, "#6d3f2a", bevel=0.01)
    for name, side in (("hatchFront", -1), ("hatchBack", 1)):
        hinge = ((x1 + x2) / 2, middle + side * deep, 0.04)
        with m.piece(name, *hinge), m.at(*hinge):
            for k in range(3):
                y = -side * (deep * (k + 0.5) / 3)
                color = ("#a8653f", "#9c5b38", "#b37048")[(k + (side > 0)) % 3]
                with m.at(0, y):
                    grain = lambda p, c=color, k=k: mixed(c, "#6e3a24", 0.55 * patchy(p.x * 1.6 + k * 5, p.y * 12, 1, k))  # noqa: E731
                    m.box(x2 - x1, deep / 3 - 0.006, 0.03, grain, bevel=0.007, blend=True)
            for x in (-0.33, 0.33):
                with m.at(x, -side * deep / 2, 0.03):
                    m.box(0.05, deep - 0.06, 0.01, "#7c4830", bevel=0.003)
            with m.at(0.02, -side * deep * 0.5, 0.032):  # its ring
                m.cyl(0.03, 0.012, IRON, sides=16)
                with m.at(0, -0.045, 0.02, tilt=8):
                    m.ring(0.055, 0.0125, IRON_LIGHT)
                m.ball(0.02, IRON_LIGHT, sides=10)


def sign(m):
    """A carved board beside the hatch: what is below, and that it isn't open yet."""
    edge = [
        (-0.2, 0.0),
        (0.0, -0.04),
        (0.2, 0.0),
        (0.24, 0.12),
        (0.21, 0.27),
        (0.26, 0.4),
        (0.2, 0.5),
        (0.1, 0.5),
        (0.05, 0.58),
        (0.0, 0.6),
        (-0.05, 0.58),
        (-0.1, 0.5),
        (-0.2, 0.5),
        (-0.26, 0.4),
        (-0.21, 0.27),
        (-0.24, 0.12),
    ]
    outline = [tuple(p)[:2] for p in loop([(x, z, 0) for x, z in edge], 48)]
    with m.at(*SIGN, turn=48, tilt=-10, scale=1.1):
        for x in (-0.07, 0.07):
            with m.at(x, 0.03, -0.36):
                m.box(0.05, 0.04, 0.55, "#5e3a26", bevel=0.006)
        m.slab(outline, 0.045, "#6a452c", back_face=True)
        inner = [(x * 0.88, 0.28 + (z - 0.28) * 0.9) for x, z in outline]
        with m.at(0, -0.008):
            m.slab(inner, 0.02, "#a27a50")
        with m.at(0, -0.012, 0.36):
            m.text("HOLD", 0.105, "#ffd046", depth=0.012, bold=0.03)
        arrow = [(-0.03, 0.27), (-0.03, 0.2), (-0.075, 0.2), (0, 0.115), (0.075, 0.2), (0.03, 0.2), (0.03, 0.27)]
        with m.at(0, -0.014):
            m.slab(arrow, 0.01, "#5e3a26")
        with m.at(0, -0.012, 0.055):
            m.text("BEING TIDIED", 0.027, "#3f2616", depth=0.006, bold=0.02)
        for way in (-1, 1):  # carved curls
            curl = [
                (way * (0.13 + 0.035 * (1 - k / 12) * math.cos(k * 0.75)), -0.016, 0.19 + 0.035 * (1 - k / 12) * math.sin(k * 0.75))
                for k in range(12)
            ]
            m.tube(curl, 0.0055, "#5e3a26", sides=5)
            m.tube([(way * x, -0.016, z) for x, z in ((0.06, 0.5), (0.11, 0.475), (0.16, 0.485))], 0.0055, "#5e3a26", sides=5)
        with m.at(0, -0.016, 0.525):  # a fish over all of it
            m.ball(0.03, "#ffd046", scale=(1.3, 0.2, 0.7), sides=12)
            m.slab([(0.03, 0), (0.065, -0.022), (0.065, 0.022)], 0.006, "#ffd046")


def crate(m, w, deep, h):
    """Of olive boards nailed around a dark inside, with gaps between them and a slanting lath on each side. One can sit on its lid."""
    tones, luck = ("#b09a56", "#a18b4a", "#bda965"), Random(round(w * 100 + deep * 10))
    m.box(w - 0.05, deep - 0.05, h - 0.02, "#4d4120")
    for turn, wide, out in ((0, w, deep / 2), (180, w, deep / 2), (90, deep, w / 2), (-90, deep, w / 2)):
        with m.at(turn=turn), m.at(0, -out):
            for k in range(4):
                with m.at((k - 1.5) * (wide - 0.1) / 4, 0.018, 0.02):
                    m.box((wide - 0.1) / 4 - 0.012, 0.012, h - 0.05, mixed(luck.choice(tones), "#4d4120", 0.25))
            long, high = wide - 0.1, h - 0.09
            if high > 0.08:
                with m.at(0, 0.006, h / 2, lean=math.degrees(math.atan2(long, high))), m.at(z=-math.hypot(long, high) / 2):
                    m.box(0.045, 0.018, math.hypot(long, high), "#c9b673", bevel=0.004)
            for z in (0.0, h - 0.055):
                with m.at(0, 0.004, z):
                    m.box(wide - 0.06, 0.024, 0.05, luck.choice(tones), bevel=0.005)
            with m.at(wide / 2 - 0.022, 0.004):
                m.box(0.055, 0.036, h - 0.004, "#c3ae69", bevel=0.006)
                for z in (0.025, h - 0.03):
                    with m.at(0, -0.018, z):
                        m.ball(0.008, "#5b4d28", sides=5)
    for k in range(4):
        with m.at(0, (k - 1.5) * (deep - 0.03) / 4, h - 0.022):
            m.box(w - 0.01, (deep - 0.03) / 4 - 0.01, 0.02, tones[k % 3], bevel=0.005)
    for side in (-1, 1):
        with m.at(side * (w / 2 - 0.035), 0, h - 0.012):
            m.box(0.055, deep + 0.012, 0.016, "#c9b673", bevel=0.005)


def crates(m):
    with m.at(1.22, -0.5, turn=-14):
        crate(m, 0.34, 0.27, f.SEAT)
        m.spot("sit", 0, 0, f.SEAT, turn=2)
    with m.at(1.2, 0.42):  # a coil of rope in which somebody sleeps
        line = []
        for k in range(64):
            a = math.tau * k / 16
            line.append((0.155 * math.cos(a), 0.155 * math.sin(a), 0.02 + 0.031 * k / 16))
        rope(m, [*line, (0.23, 0.02, 0.07), (0.27, -0.12, 0.018), (0.2, -0.22, 0.018)], 0.017)
        m.cyl(0.13, 0.05, "#a4483a", sides=20)
        with m.at(z=0.05):
            m.ball(0.13, "#c25a48", scale=(1, 1, 0.22), sides=18)
        m.spot("petHome", 0, 0, 0.072, turn=-25)


# --- the stern ---


def stern(m):
    with m.at(*WHEEL, turn=-115):
        with m.at(0, 0.075, -WHEEL[2] + HIGH):
            m.box(0.2, 0.15, 0.03, RED_DARK, bevel=0.008)
            m.lathe(
                [
                    (0.055, 0.03),
                    (0.06, 0.045),
                    (0.035, 0.07),
                    (0.032, 0.11),
                    (0.05, 0.14),
                    (0.05, 0.24),
                    (0.056, 0.25),
                    (0.045, 0.27),
                    (0, 0.285),
                ],
                RED,
                sides=18,
            )
        with m.at(0, 0.02), m.at(tilt=90), m.at(z=-0.05):
            m.cyl(0.016, 0.06, IRON_LIGHT, sides=12)
        with m.piece("wheel"):
            with m.at(tilt=90):
                m.ring(0.105, 0.013, RED)
                m.ring(0.085, 0.006, RED_DARK)
                m.ball(0.03, GOLD, scale=(1, 1, 0.8), sides=14)
            for k in range(8):
                with m.at(lean=45 * k):
                    m.lathe(
                        [
                            (0.009, 0.02),
                            (0.012, 0.05),
                            (0.008, 0.07),
                            (0.009, 0.1),
                            (0.009, 0.115),
                            (0.0125, 0.13),
                            (0.012, 0.155),
                            (0.006, 0.168),
                            (0, 0.17),
                        ],
                        RED if k else "#e0a24a",
                        sides=8,
                    )
        m.spot("helm", 0, -0.168, HIGH - WHEEL[2], turn=180)
    with m.at(-2.95, 0.95, HIGH):
        finds.old_barrel(m, "#a8874a")
        with m.at(z=0.349):  # its lid, in the color of its staves
            m.cyl(0.131, 0.027, "#a08048", sides=20)
        with m.at(z=0.376):
            lantern(m)
    mop_place(m)
    map_table(m)
    flag(m)


def lantern(m):
    """Of iron and glass, with a flame in it."""
    m.lathe([(0.075, 0), (0.08, 0.01), (0.075, 0.025), (0.05, 0.03), (0, 0.03)], IRON, sides=20)
    m.lathe([(0.056, 0.03), (0.062, 0.07), (0.056, 0.15)], "#fbe9b0", sides=18, material="glass", open_ends=(True, True))
    with m.at(0, 0, 0.05):
        m.moving("lampGlow", 0.22)
        m.moving("lampFlame", 0.3)
    for k in range(4):
        a = math.tau * (k + 0.5) / 4
        with m.at(0.064 * math.cos(a), 0.064 * math.sin(a), 0.025):
            m.cyl(0.005, 0.13, IRON_DARK, sides=6)
    m.lathe([(0.085, 0.148), (0.088, 0.158), (0.05, 0.195), (0.022, 0.215), (0.02, 0.235), (0, 0.24)], IRON, sides=20)
    with m.at(z=0.245), m.at(tilt=90):
        m.ring(0.026, 0.005, IRON_LIGHT)
    m.lamp(0, 0, 0.09, "#ffb84e", 1.3, 0.75)


def mop_place(m):
    """The bucket for the mop. Both the puddle and the mop are drawn by the game."""
    x, y = MOPPER
    m.spot("mop", x, y, HIGH, turn=0)
    with m.at(x + 0.29, y + 0.077, HIGH):
        bucket(m)


def map_table(m):
    """A map of a treasure on a crate, with a seat at two of its sides."""
    seat = 0.125  # still on the deck for whoever comes up its stairs: ON_STAGE in src/sim/ways.ts
    with m.at(-2.42, -0.45, HIGH):
        crate(m, 0.62, 0.46, f.TABLE)
        with m.at(0, 0, f.TABLE + 0.002, turn=-4):
            finds.treasure_map(m, 0.54, 0.4)
        with m.at(-0.5, 0.0, turn=90):
            crate(m, 0.3, 0.26, seat)
            m.spot("treasureMap", 0, 0, seat, turn=0)
        with m.at(0.04, 0.42):
            crate(m, 0.32, 0.26, seat)
            m.spot("treasureMap", 0, 0, seat, turn=0)
    with m.at(-2.98, 0.27, HIGH, turn=84):
        crate(m, 0.36, 0.3, 0.27)
        with m.at(0.0, 0.0, 0.27):
            line = [(0.1 * math.cos(math.tau * k / 14), 0.09 * math.sin(math.tau * k / 14), 0.017 + 0.028 * k / 14) for k in range(40)]
            rope(m, [*line, (0.02, -0.13, 0.06), (0.05, -0.175, -0.02), (0.04, -0.18, -0.14)], 0.014)
    with m.at(-3.02, -1.04, HIGH, turn=-10):
        crate(m, 0.3, 0.24, 0.3)


def clipped(points, low, high):
    """What of a convex outline (u, v) lies between two values of u."""
    for limit, way in ((low, 1), (high, -1)):
        kept = []
        for (a, b), (c, d) in itertools.pairwise([*points, points[0]]) if points else ():
            is_in, is_next = (a - limit) * way >= 0, (c - limit) * way >= 0
            if is_in:
                kept.append((a, b))
            if is_in != is_next:
                t = (limit - a) / (c - a)
                kept.append((limit, b + (d - b) * t))
        points = kept
    return points


def emblem():
    """The bones of a fish over two crossed ice picks, as convex outlines (u, v) and colors, on a flag 1 wide and 0.72 high."""

    def bar(a, b, c, d, wide, end=None):
        """From (a, b) to (c, d), so wide at both ends."""
        far = math.hypot(c - a, d - b)
        p, q = -(d - b) / far / 2, (c - a) / far / 2
        end = wide if end is None else end
        return [(a - p * wide, b - q * wide), (c - p * end, d - q * end), (c + p * end, d + q * end), (a + p * wide, b + q * wide)]

    def round_(u, v, r, tall=1.0):
        return [(u + r * math.cos(math.tau * k / 16), v + r * tall * math.sin(math.tau * k / 16)) for k in range(16)]

    white, wood, steel = "#f4f1ea", "#c98f52", "#b8c4d2"
    pieces = []
    for way in (-1, 1):
        u, turn = 0.5 + way * 0.27, lambda a, b, way=way: (0.5 + way * a, b)
        pieces.append((bar(*turn(-0.27, 0.12), u, 0.6, 0.032), wood))
        head = [(0.13, 0.66, 0.05), (0.19, 0.655, 0.034), (0.27, 0.605, 0.044), (0.33, 0.52, 0.03), (0.345, 0.44, 0.004)]
        edges = []
        for i, (a, b, w) in enumerate(head):
            (p, q, _), (r, t, _) = head[max(0, i - 1)], head[min(len(head) - 1, i + 1)]
            far = math.hypot(r - p, t - q) / w * 2
            edges.append([turn(a - (t - q) / far * side, b + (r - p) / far * side) for side in (1, -1)])
        for (a, b), (c, d) in itertools.pairwise(edges):
            pieces.append(([a, b, d, c], steel))
    pieces.append((round_(0.335, 0.36, 0.088, 0.95), white))
    pieces.append(([(0.35, 0.29), (0.46, 0.335), (0.46, 0.385), (0.35, 0.43)], white))
    pieces.append((bar(0.4, 0.36, 0.73, 0.36, 0.028), white))
    for u, tall in ((0.5, 0.125), (0.565, 0.115), (0.63, 0.09), (0.685, 0.06)):
        for way in (-1, 1):
            pieces.append((bar(u, 0.36, u + 0.028, 0.36 + way * tall, 0.024, 0.012), white))
    for way in (-1, 1):
        pieces.append(([(0.71, 0.36), (0.8, 0.36 + way * 0.115), (0.785, 0.36 + way * 0.04), (0.755, 0.36)], white))
    pieces.append((round_(0.315, 0.385, 0.026), "#26242b"))
    pieces.append((bar(0.25, 0.315, 0.315, 0.325, 0.012), "#26242b"))
    return pieces


def flag(m):
    """On a pole with a golden knob, in strips that wave one after the other."""
    x, y = FLAG
    with m.at(x, y, s.sheer(x, 1) + 0.1):
        m.cyl(0.022, FLAG_TOP - s.sheer(x, 1) - 0.1, IRON_LIGHT, top=0.016, sides=14, smooth=True)
        m.lathe([(0.05, 0), (0.055, 0.012), (0.045, 0.04), (0.024, 0.05)], IRON_DARK, sides=16)
    with m.at(x, y, FLAG_TOP):
        with m.at(z=0.03):
            m.ball(0.042, GOLD, sides=16)
        for z in (-0.72, -0.09):
            with m.at(z=z):
                m.ring(0.028, 0.008, ROPE)
    count, long, low, tall = 10, 1.0, FLAG_TOP - 0.78, 0.72
    wide, lap = long / count, 0.05  # so that no light shows between two
    for k in range(count):
        hinge = (x - 0.025 - k * wide, y, low)
        with m.piece(f"flag{k}", *hinge), m.at(*hinge):
            black = "#26242b"
            for way in (-1, 1):
                rows = [[(u * wide, way * 0.0015, v) for u in (-1 - lap, 0)][::-way] for v in (0, tall)]
                m.sheet(rows, black)
                for i, (outline, color) in enumerate(emblem()):
                    outline = [(0.5 + (u - 0.51) * 1.12, 0.36 + (v - 0.39) * 1.12) for u, v in outline]
                    points = clipped(outline, 1 - (k + 1 + lap) / count, 1 - k / count)
                    if len(points) < 3:
                        continue
                    area = sum(a * d - c * b for (a, b), (c, d) in itertools.pairwise([*points, points[0]]))
                    points = points if (area > 0) == (way < 0) else points[::-1]
                    m.flakes([([((u - 1 + k / count) * long, way * (0.003 + 0.0006 * i), v) for u, v in points], color)])


# --- the bow ---


def bow(m):
    """The bowsprit in its shoe of iron, and the chest."""
    with m.at(2.98, -0.06, HIGH + 0.06, turn=8, lean=-20), m.at(-0.32, 0, 0, lean=90):
        wood = lambda p: mixed("#a87c50", "#dcb486", 0.2 + 0.8 * patchy(p.x * 2, (p.y - p.z) * 12, 1, 5))  # noqa: E731
        m.lathe([(0.12, 0.05), (0.12, 0.6), (0.112, 1.1), (0.098, 1.62), (0.06, 1.69), (0, 1.7)], wood, sides=22, blend=True)
        m.lathe(
            [(0, -0.11), (0.08, -0.1), (0.135, -0.05), (0.152, 0.03), (0.152, 0.33), (0.146, 0.35), (0.12, 0.355)],
            lambda p: mixed("#74777f", "#b4b6bc", 0.5 + 4 * p.z - 5 * p.y),
            sides=26,
            blend=True,
        )
        for z, a in itertools.product((0.0, 0.14, 0.28), (150, 190, 230)):
            with m.at(0.152 * math.cos(math.radians(a)), 0.152 * math.sin(math.radians(a)), z):
                m.ball(0.017, "#54575f", sides=10)
        for z in (1.2, 1.225, 1.25):
            with m.at(z=z):
                m.ring(0.115, 0.013, ROPE)
    with m.at(3.0, -0.06, HIGH):
        m.box(0.3, 0.3, 0.05, "#7c5a3a", bevel=0.012)
    x, y = CHEST
    with m.at(x, y, HIGH, turn=-38):
        chest(m)
        m.spot("treasure", 0, -0.33, turn=180)


def chest(m, w=0.36, deep=0.24, h=0.16):
    """Of red planks in golden bands, full of gold. Its lid is a piece."""
    planks = ("#a05a32", "#935029")
    for side in (-1, 1):
        for k in range(3):
            with m.at(0, side * (deep / 2 - 0.012), h * k / 3 + 0.001):
                m.box(w, 0.024, h / 3 - 0.004, planks[k % 2], bevel=0.004)
            with m.at(side * (w / 2 - 0.012), 0, h * k / 3 + 0.001):
                m.box(0.024, deep, h / 3 - 0.004, planks[k % 2], bevel=0.004)
        for z in (0, h - 0.026):
            with m.at(0, side * deep / 2, z):
                m.box(w + 0.014, 0.014, 0.026, GOLD, bevel=0.004)
            with m.at(side * w / 2, 0, z):
                m.box(0.014, deep + 0.014, 0.026, GOLD, bevel=0.004)
        for x in (-1, 1):
            with m.at(x * (w / 2 - 0.02), side * deep / 2):
                m.box(0.045, 0.017, h, "#dba722", bevel=0.004)
    luck = Random(6)
    m.sheet(
        [
            [(x * (w / 2 - 0.025), y * (deep / 2 - 0.025), 0.125 - 0.02 * (x * x + y * y)) for x in (-1, -0.5, 0, 0.5, 1)]
            for y in (-1, 0, 1)
        ],
        "#c98a18",
        smooth=True,
    )
    for _ in range(44):
        x, y = luck.uniform(-1, 1) * (w / 2 - 0.045), luck.uniform(-1, 1) * (deep / 2 - 0.045)
        with m.at(x, y, 0.118 + 0.012 * luck.random(), tilt=luck.uniform(-28, 28), lean=luck.uniform(-28, 28)):
            m.cyl(0.018, 0.005, luck.choice(("#ffd84a", "#f0b429", "#ffe98a")), sides=12)
    for x, y, color in ((-0.09, 0.02, "#e8405a"), (0.05, -0.03, "#3fc0e0"), (0.1, 0.045, "#62d46a")):
        with m.at(x, y, 0.138):
            m.ball(0.017, color, scale=(1, 1, 0.8), sides=6)
    with m.piece("chestLid", 0, deep / 2, h), m.at(0, deep / 2, h):
        count = 7
        for i, (r, color, wide) in enumerate(((0, None, w), (0.006, GOLD, 0.045), (0.006, GOLD, 0.045))):
            for k in range(count):
                # Every second one lies a little deeper and reaches below its neighbours, so that no light shows between two.
                over, lap = (0.02, -0.003) if k % 2 else (-0.01, 0)
                a, b = math.pi * k / count - over * (k > 0), math.pi * (k + 1) / count + over * (k < count - 1)
                x = (0, -(w / 2 - 0.02), w / 2 - 0.02)[i]
                curve_ = lambda t, far, r=r + lap: (-deep / 2 - (deep / 2 + r + far) * math.cos(t), (0.095 + r + far) * math.sin(t) + 0.004)  # noqa: E731
                outer, inner = [curve_(t, 0) for t in (a, b)], [curve_(t, -0.02) for t in (a, b)]
                ring = lambda x_, o=outer, n=inner: [(x_, *o[0]), (x_, *o[1]), (x_, *n[1]), (x_, *n[0])]  # noqa: E731
                m.loft([ring(x + wide / 2), ring(x - wide / 2)], color or planks[k % 2])
        for side in (-1, 1):
            half = [(-deep / 2 - deep / 2 * 0.97 * math.cos(t), 0.092 * math.sin(t) + 0.004) for t in (math.pi * k / 12 for k in range(13))]
            m.loft([[(side * (w / 2 - 0.004) + e, y, z) for y, z in half] for e in (0.004, -0.004)], "#8a4a28")
        with m.at(0, -deep - 0.002, 0.0):
            m.box(w + 0.014, 0.014, 0.022, GOLD, bevel=0.004)
            with m.at(0, -0.008, -0.03):
                m.box(0.055, 0.016, 0.06, GOLD, bevel=0.006)
                with m.at(0, -0.0085, 0.02):
                    m.box(0.012, 0.002, 0.022, "#3a2a18")


# --- beside the ship ---


def gangway(m):
    """Loose boards from the snow over the rail, between ropes on posts."""
    top, foot = Vector((GANGWAY, -1.5, 0.165)), Vector((GANGWAY, -2.5, BANK + 0.055))
    colors = ("#bfa684", "#a88a68", "#b79a78", "#c9b392", "#a4866a")
    count = 5
    slope = math.degrees(math.atan2(top.z - foot.z, top.y - foot.y))
    for k in range(count):
        p = top.lerp(foot, (k + 0.5) / count)
        long = (foot - top).length / count
        with (
            m.at(p.x + 0.015 * (-1) ** k, p.y, p.z - 0.035, turn=(2.5, -4, 3, -3, 2)[k], tilt=slope + (2, -2, 3, -1, 1)[k]),
            m.at(z=0.02 * (k % 2)),
        ):
            beam(m, (0.64, 0.6, 0.66, 0.61, 0.64)[k], long + (0.02 if k % 2 else -0.012), 0.035, colors[k], k, 0.008, 5, k % 2)
    for side in (-1, 1):  # what they lie on
        x = GANGWAY + side * 0.22
        m.tube([(x, top.y, top.z - 0.09), (x, foot.y + 0.05, foot.z - 0.07)], 0.028, "#6e5038", sides=8)
    with m.at(GANGWAY, -1.42, 0.0):  # down to the deck behind the rail
        m.box(0.6, 0.12, 0.085, "#b79a78", bevel=0.01)
    tops = []
    for side in (-1, 1):
        for y, z, h in ((-1.6, 0.06, 0.38), (-2.42, BANK - 0.06, 0.44)):
            x = GANGWAY + side * 0.36
            with m.at(x, y, z):
                m.cyl(0.018, h, IRON, sides=12)
                with m.at(z=h):
                    m.lathe([(0.024, -0.012), (0.026, 0), (0.018, 0.01)], GOLD, sides=14)
                    with m.at(z=0.025):
                        m.ball(0.03, GOLD, sides=14)
            tops.append(Vector((x, y, z + h - 0.03)))
    for a, b in (tops[:2], tops[2:]):
        line = [a.lerp(b, k / 8) - Vector((0, 0, 0.2 * 4 * (k / 8) * (1 - k / 8))) for k in range(9)]
        rope(m, [tuple(p) for p in line], 0.014, frayed=(False, False))
    for a, way in ((tops[0], -1), (tops[2], 1)):  # on to the rail
        rope(m, [tuple(a), (a.x + way * 0.05, a.y + 0.05, a.z - 0.16), (a.x + way * 0.1, a.y + 0.09, 0.15)], 0.012, frayed=(False, True))
    a = tops[3]
    rope(
        m,
        [
            tuple(a),
            (a.x + 0.06, a.y - 0.03, a.z - 0.2),
            (a.x + 0.14, a.y - 0.05, BANK + 0.03),
            (a.x + 0.3, a.y - 0.02, BANK + 0.02),
            (a.x + 0.36, a.y - 0.14, BANK + 0.02),
        ],
        0.014,
        frayed=(False, True),
    )


def snow_height(x, y):
    """How high the snow lies there: level by the gangway, in heaps elsewhere."""
    heaps = ((-0.02, -2.5, 0.42, 0.3), (3.3, -1.75, 0.6, 0.2), (2.2, -3.75, 0.9, 0.22), (3.9, -3.1, 0.8, 0.3))
    z = BANK + 0.012 * math.sin(x * 4 + 1) * math.sin(y * 5)
    return z + sum(high * math.exp(-(((x - a) / r) ** 2) - ((y - b) / r) ** 2) for a, b, r, high in heaps)


def bank(m):
    """Snow in the sea, with two firs, behind which those who come aboard are first seen."""
    edge = loop(
        [
            (-0.52, -2.7, 0),
            (-0.32, -2.25, 0),
            (0.3, -2.05, 0),
            (1.1, -1.98, 0),
            (1.6, -1.86, 0),
            (2.0, -1.42, 0),
            (2.6, -1.12, 0),
            (3.4, -1.0, 0),
            (4.2, -1.5, 0),
            (4.6, -2.8, 0),
            (4.4, -3.9, 0),
            (3.2, -4.5, 0),
            (1.7, -4.5, 0),
            (0.4, -4.1, 0),
            (-0.35, -3.4, 0),
        ][::-1],
        72,
    )
    middle = Vector((2.0, -3.1, 0))
    rows = []
    for out, z in (
        (1.05, SEA - 0.1),
        (1.03, SEA + 0.05),
        (1.0, BANK - 0.2),
        (0.975, BANK - 0.07),
        (0.94, BANK - 0.015),
        (0.9, None),
        (0.78, None),
        (0.64, None),
        (0.5, None),
        (0.36, None),
        (0.22, None),
        (0.1, None),
    ):
        ring = []
        for p in edge:
            q = middle + (Vector((p[0], p[1], 0)) - middle) * out
            ring.append((q.x, q.y, snow_height(q.x, q.y) if z is None else max(z, z + (snow_height(q.x, q.y) - BANK) * 0.8)))
        rows.append([*ring, ring[0]])
    rows.append([(middle.x, middle.y, snow_height(middle.x, middle.y))])
    last = rows.pop()
    shade = lambda p: mixed("#b9d2ea", SNOW, min(1, (p.z - SEA) / 0.36) + 0.1 * (patchy(p.x, p.y, 0.7, 2) - 0.6))  # noqa: E731
    m.sheet(rows, shade, smooth=True, blend=True)
    ring = rows[-1][:-1]
    m.flakes([([ring[k], ring[(k + 1) % len(ring)], last[0]], SNOW) for k in range(len(ring))])
    for x, y, high, seed in ((2.75, -3.02, 0.98, 3), (2.86, -1.96, 0.92, 5)):
        with m.at(x, y, snow_height(x, y) - 0.04, turn=seed * 40):
            plants.fir(m, high, seed)


def wavy(count, x1, x2, y, thick, seed):
    """A thin line on the sea, thicker in its middle, as two rows of points."""
    luck = Random(seed)
    a = luck.uniform(0, 6)
    line = [
        (
            x1 + (x2 - x1) * k / count,
            y + 0.035 * math.sin(k * 0.55 + a) + 0.05 * math.sin(k / count * 3 + a),
            math.sin(math.pi * k / count) ** 0.6,
        )
        for k in range(count + 1)
    ]
    return [[(x, each + side * thick * wide, 0) for x, each, wide in line] for side in (-0.5, 0.5)]


def sea(m):
    """Round like the world, so that the sky begins not too high up, with light lines that drift and foam along the hull."""
    bands = ((0, "#0089bd"), (2.4, "#008fc4"), (4.0, "#0099cd"), (5.2, "#0ca6d6"), (6.1, "#2bb9e2"), (6.7, "#4fcaec"), (7.0, "#74daf4"))
    count = 72

    def color(p):  # light toward the horizon, and deep in front
        out = math.hypot(p.x, p.y)
        far = out if p.y > 0 else min(out, max(2.4, out + 6 * p.y / max(0.1, out)))
        for (r1, a), (r2, b) in itertools.pairwise(bands):
            if far <= r2:
                return mixed(a, b, (far - r1) / (r2 - r1))
        return bands[-1][1]

    rings = []
    for r in (7.0, 6.7, 6.4, 6.1, 5.7, 5.2, 4.6, 4.0, 3.2, 2.4, 1.2, 0.01):
        ring = []
        for k in range(count + 1):
            a = math.tau * k / count
            far = r * (1 + 3 * max(0.0, -math.sin(a) - 0.6) * r / 7)
            behind = max(0.0, min(1.0, 0.5 + math.sin(a) * 1.2))
            ring.append((far * math.cos(a), far * math.sin(a), SEA - 0.85 * behind * (max(0.0, r - 3) / 4) ** 2))
        rings.append(ring)
    m.sheet(rings, color, blend=True, material="glow")

    def drop(x, y):
        out = math.hypot(x, y)
        behind = max(0.0, min(1.0, 0.5 + y / max(0.1, out) * 1.2))
        return SEA + 0.012 - 0.85 * behind * (max(0.0, out - 3) / 4) ** 2

    luck = Random(12)
    for name, light, sites in (
        (
            "wavesA",
            "#5cc6ea",
            (
                (-3.6, -2.0, 1.5),
                (-1.7, -2.55, 1.4),
                (-4.4, 0.6, 0.9),
                (3.9, 0.9, 1.0),
                (-0.4, 2.7, 1.8),
                (-3.3, -3.4, 1.8),
                (4.8, -0.6, 0.9),
                (2.8, 3.0, 1.6),
                (-1.2, -4.3, 1.5),
                (-2.4, -6.2, 2.2),
                (1.6, -7.4, 2.6),
                (-0.6, -9.0, 3.0),
            ),
        ),
        (
            "wavesB",
            "#8fdcf4",
            (
                (-2.7, -2.25, 1.1),
                (-4.3, -1.0, 0.9),
                (-3.4, 2.4, 1.3),
                (1.2, 2.3, 1.3),
                (4.3, 1.9, 1.1),
                (-0.9, -3.3, 1.2),
                (-4.9, -2.6, 1.1),
                (0.6, 3.9, 1.7),
                (4.0, -1.35, 0.7),
                (2.6, -6.0, 1.8),
                (-3.2, -7.9, 2.2),
                (0.4, -6.5, 1.6),
                (2.2, -9.6, 2.4),
            ),
        ),
    ):
        with m.piece(name):
            for x, y, long in sites:
                rows = wavy(16, x - long / 2, x + long / 2, y, luck.uniform(0.016, 0.028), luck.random())
                m.sheet([[(px, py, drop(px, py)) for px, py, _ in row] for row in rows], light, material="glow")
    with m.piece("foam"), m.at(z=SEA):
        for wide, z, tone, seed in ((0.2, 0.014, "#7fd6f0", 1), (0.1, 0.02, "#eefaff", 2)):
            inner, outer = [], []
            for side in (-1, 1):
                xs = s.steps(s.STERN, s.BOW, 0.05)[::-side]
                for x in xs:
                    edge = wide * (0.62 + 0.24 * math.sin(x * 5 + seed + side) + 0.14 * math.sin(x * 11.5 + seed * 2))
                    inner.append((*s.hull(x, SEA, side, -0.03)[:2], z))
                    outer.append((*s.hull(x, SEA, side, edge + 0.02)[:2], z))
            m.sheet([[*outer, outer[0]], [*inner, inner[0]]], tone, material="glow")


CLOUDS = (
    (
        -4.9,
        4.6,
        -1.35,
        4.2,
        (
            (-0.36, 0.05, 0.15),
            (-0.2, 0.13, 0.17),
            (0.0, 0.2, 0.2),
            (0.2, 0.12, 0.17),
            (0.38, 0.03, 0.13),
            (0.08, 0.02, 0.2),
            (-0.15, 0.0, 0.2),
        ),
    ),
    (
        4.7,
        4.9,
        -1.3,
        4.4,
        (
            (-0.4, 0.02, 0.12),
            (-0.25, 0.08, 0.15),
            (-0.05, 0.13, 0.17),
            (0.16, 0.24, 0.22),
            (0.36, 0.15, 0.2),
            (0.0, 0.0, 0.18),
            (0.25, 0.02, 0.2),
        ),
    ),
    (
        0.2,
        6.6,
        -1.75,
        3.6,
        (
            (-0.4, 0.0, 0.1),
            (-0.25, 0.06, 0.13),
            (-0.05, 0.09, 0.14),
            (0.15, 0.06, 0.13),
            (0.32, 0.02, 0.11),
            (0.44, -0.01, 0.08),
            (0.05, -0.02, 0.14),
        ),
    ),
    (
        -2.5,
        6.3,
        -1.75,
        3.4,
        ((-0.42, 0.0, 0.1), (-0.24, 0.05, 0.14), (0.0, 0.1, 0.16), (0.22, 0.05, 0.14), (0.42, 0.0, 0.1), (0.0, -0.02, 0.16)),
    ),
    (
        2.7,
        6.3,
        -1.75,
        3.4,
        ((-0.42, 0.0, 0.1), (-0.2, 0.06, 0.13), (0.04, 0.05, 0.14), (0.26, 0.1, 0.15), (0.44, 0.02, 0.11), (0.1, -0.02, 0.15)),
    ),
    (-6.5, 1.2, -1.1, 3.0, ((-0.35, 0.02, 0.14), (-0.12, 0.12, 0.2), (0.14, 0.09, 0.18), (0.36, 0.0, 0.13), (0.02, 0.0, 0.2))),
    (6.6, 0.9, -1.1, 3.0, ((-0.35, 0.0, 0.13), (-0.14, 0.09, 0.18), (0.12, 0.13, 0.2), (0.35, 0.02, 0.14), (0.0, 0.0, 0.2))),
)


def around(m):
    backdrop.sky(m, 7, SEA - 0.9, ((SEA - 0.9, "#4fb8ee"), (-1.2, "#1c86d8"), (-0.2, "#006fc6"), (1.4, "#005aa4"), (6, "#004f92")))
    sea(m)
    for x, y, z, wide, puffs in CLOUDS:
        with m.at(x, y, z, turn=math.degrees(math.atan2(y, x)) - 90):
            backdrop.cloud(m, wide, puffs, is_far=True)
    bank(m)
    gangway(m)


# --- all of it ---


def ways(m):
    """From behind the firs up the gangway, and round the mast; from there up to both high decks, by four stairs."""
    ring = (0.66, -0.98)
    snow = [(x, y, snow_height(x, y)) for x, y in ((2.96, -2.55), (1.8, -2.57), (1.2, -2.56))]
    m.aisle(
        *snow, (0.84, -2.46, -0.42), (GANGWAY + 0.01, -2.3, -0.31), (GANGWAY, -1.5, 0.165), (GANGWAY, -1.2, 0), ring,
        (0.62, 0.1), (0.62, 0.82), (-0.24, 0.84), (-0.25, 0.1), (-0.26, -0.96), ring,
    )  # fmt: skip
    front = ((-0.26, -0.96), (-0.95, -1.11), (-1.5, -1.12, HIGH))
    m.stairs("lookout", *front, (-1.66, -1.07, HIGH))
    m.stairs("mapBack", *front, (-1.9, -0.85, HIGH), (-1.96, -0.15, HIGH))
    m.stairs("mapLeft", *front, (-1.9, -0.84, HIGH), (-2.68, -0.84, HIGH), (-2.9, -0.73, HIGH))
    back = ((-0.24, 0.84), (-0.95, 1.11), (-1.5, 1.12, HIGH))
    m.stairs("helm", *back, (-1.98, 0.66, HIGH))
    m.stairs("mop", *back, (-1.95, 0.85, HIGH))
    m.stairs("bow", ring, (1.0, -1.11), (1.55, -1.11, HIGH), (1.95, -0.74, HIGH))
    m.stairs("chest", (0.62, 0.82), (0.94, 0.9), (1.02, 1.11), (1.55, 1.11, HIGH), (1.9, 0.56, HIGH))


def build(m):
    m.is_outdoors = True
    m.is_glass_clear = m.is_glow_clear = True
    hull(m)
    decks(m)
    walls_inside(m)
    rails(m)
    mast(m)
    hatch(m)
    sign(m)
    crates(m)
    stern(m)
    bow(m)
    around(m)
    ways(m)
    for x, turn in ((0.34, 90), (0.7, -90)):
        m.spot("chat", x, 1.2, turn=turn)
    m.spot("lookout", 2.62, -0.52, HIGH, turn=62)
    m.spot("lookout", -2.14, -1.21, HIGH, turn=0)
    m.spot("browse", -0.95, -0.76, turn=180)
