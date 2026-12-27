"""Under the roof of the ski lodge, crammed with finds in the light of two lamps: a tree grows through it with a stair around it, there
is a bay with a round window, and games are played on a rug like a meadow."""

import itertools
import math
from random import Random

import decor as d
import finds
import furniture as f
import gear as g
import plants
import rough as r
import study as s
from drawn import beam, grain
from furniture import D, W
from lib import curve
from mathutils import Vector, noise
from rough import mixed

EAVES, RIDGE = 1.7, 2.3
"""How high the roof is at the side walls and in the middle."""
SLOPE = math.degrees(math.atan2(RIDGE - EAVES, W / 2))
PLASTER, SHADED = "#94846e", "#5a4c42"
"""The walls, and how dark they are far from the lamps."""
LAMPLIGHT = "#f6dc94"
TIMBER, TIMBER_DARK, TIMBER_EDGE = "#523628", "#38231c", "#8a6a44"
FLOOR = ("#8f7350", "#85694a", "#97795a", "#7d6246")
PALE = ("#d3bf80", "#c7b172", "#dccb90", "#bea868")
BARK = "#a5794c"
LEAVES = ("#1f5a30", "#7cc060")
LIFT = 0.15
"""How high the pale floor lies over the other one."""

LAMPS = ((-2.93, 1.52, 0.8), (-2.95, -0.18, 0.62))
TREE = (2.4, 1.6, 0)
HOLE = 0.6
"""The foot of the tree, and how wide the opening in the floor around it is."""
BAY = ((-1.45, D / 2), (-1.05, 2.66), (0.65, 2.66), (1.05, D / 2))
"""The corners of its walls."""
NOOK = (2.375, 1.95, 0.72)
"""The middle and the size of the round wall behind the tree."""
ROUND_WINDOW = (-0.2, 2.62, 1.06)
CROWN = (
    ((-0.96, -0.16, 1.6), (0.38, 0.32, 0.26)),
    ((-0.86, -0.12, 1.4), (0.26, 0.22, 0.24)),
    ((-0.72, -0.04, 1.24), (0.2, 0.17, 0.2)),
    ((-0.7, 0.0, 1.07), (0.13, 0.12, 0.17)),
    ((-0.5, 0.1, 1.64), (0.36, 0.24, 0.17)),
    ((0.33, 0.2, 1.43), (0.3, 0.26, 0.2)),
    ((0.46, -0.08, 0.93), (0.22, 0.2, 0.22)),
    ((0.42, -0.04, 0.75), (0.17, 0.15, 0.2)),
)
"""The clumps of leaves of the tree around its foot, each its middle and its size."""
OCTOPUS = {"x": -2.5, "y": -1.7, "turn": 14, "scale": 1.12}
HORSE = {"x": 2.6, "y": 0.02, "turn": -62}
"""HORSE in src/sim/rockingHorse.ts."""
BOARDS = ((-1.78, -0.78, 12, True), (-0.62, -0.12, 14, True), (-2.12, -0.06, -16, False), (-0.92, -0.92, -14, False))
"""The tables with a game: where they are, how far they are turned, and whether there are seats at it."""


def roof(x):
    """How high it is there."""
    return RIDGE - (RIDGE - EAVES) * abs(x) / (W / 2)


def lamplight(x, y, z=0.4):
    """How much light of the two lamps gets there, 0 to 1."""
    return min(1, sum(max(0, 1 - math.dist((x, y, z), lamp) / 1.6) ** 1.3 for lamp in LAMPS) * 1.25)


def dusk(at):
    """How much of its color is left there: it gets dark toward the front and its corners, away from lamps and windows."""
    near = max(0, min(1, (-0.75 - at.y) / 1.35))
    corner = max(0, abs(at.x) - 2.1) * max(0, min(1, (0.6 - at.y) / 1.6))
    dark = min(1, near + 0.45 * corner) * (1 - 0.8 * lamplight(at.x, at.y, max(0.4, at.z)))
    return 1 - 0.42 * dark, 1 - 0.47 * dark, 1 - 0.42 * dark


def daylight(x, y):
    """How much light falls there from the window in the bay."""
    return max(0, 1 - math.hypot((x + 0.2) / 1.9, (y - 1.5) / 1.35))


# --- walls and roof ---


def wall(m, line, top, paint, thick=0.1):
    """A wall along points (x, y), from left to right as seen in the room, up to top(x, y). `paint` gives the color of each point."""
    points = [Vector(line[0])]
    for a, b in itertools.pairwise([Vector(p) for p in line]):
        count = max(1, round((b - a).length / 0.2))
        points += [a.lerp(b, k / count) for k in range(1, count + 1)]
    ways = [(points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized() for i in range(len(points))]
    behind = [p + Vector((-way.y, way.x)) * thick for p, way in zip(points, ways)]
    rows = [[(p.x, p.y, top(p.x, p.y) * k / 9) for p in points] for k in range(10)]
    m.sheet(rows, lambda at: paint(*at), blend=True)
    back = [[(q.x, q.y, z) for q, z in zip(behind, (row[2] for row in high))][::-1] for high in (rows[0], rows[-1])]
    m.sheet(back, SHADED)
    m.sheet([rows[-1], back[1][::-1]], TIMBER_DARK)
    for i, way in ((0, 1), (-1, -1)):
        ends = [(points[i].x, points[i].y), (behind[i].x, behind[i].y)][::-way]
        m.sheet([[(*p, z) for p in ends] for z in (0, rows[-1][i][2])], SHADED)


def plaster(x, y, z):
    """The color of a wall there: dark under the roof and in corners, lit around the lamps, in soft uneven patches."""
    tone = mixed(SHADED, PLASTER, 0.35 + 0.3 * r.patchy(x * 0.8 + y, z, 0.7) + 0.5 * (1 - z / 1.7))
    return mixed(tone, LAMPLIGHT, 0.95 * lamplight(x, y, z))


def bay_plaster(x, y, z):
    return mixed(mixed("#7d7058", "#b8ab84", 1.1 - 0.35 * z), "#dcd9bc", 0.45 * max(0, 1 - math.hypot(x + 0.2, z - 1.2) / 1.1))


def nook_plaster(x, y, z):
    """Golden, and lightest around its window and in the middle, so that it looks round."""
    ring = max(0, 1 - math.dist((x, y, z), (2.05, 2.6, 0.6)) / 0.85)
    side = min(1, abs(x - NOOK[0]) / NOOK[2]) ** 2.5
    return mixed(mixed(mixed("#9a7540", "#d2b06c", 1.15 - 0.4 * z), "#6e4f2c", 0.75 * side), "#f6e4b0", 0.9 * ring)


def under_roof(x, y):
    """The top of a wall that stands back behind the beams, where it can't be seen over them."""
    return roof(x) - 0.12 - max(0, y - D / 2) * 0.5


def shell(m):
    """The walls, with a bay and a round nook, and the beams of the roof as far as they don't hide the room."""
    with m.at(W / 2, D / 2):
        x, y, _ = m.here()
        m.inside = x, y + 0.7
        m.wall_at = y
    left, right = BAY[0][0], BAY[-1][0]
    nook = [
        (NOOK[0] + NOOK[2] * math.cos(a), NOOK[1] + NOOK[2] * math.sin(a)) for a in (math.radians(160 - 140 * k / 18) for k in range(19))
    ]
    for line, top, paint in (
        ([(-W / 2, D / 2), (left, D / 2)], lambda x, y: roof(x), plaster),
        ([(right, D / 2), (nook[0][0], D / 2)], lambda x, y: roof(x), plaster),
        ([(nook[-1][0], D / 2), (W / 2, D / 2)], lambda x, y: roof(x), plaster),
        ([(-W / 2, -D / 2), (-W / 2, D / 2)], lambda x, y: EAVES, plaster),
        ([(W / 2, D / 2), (W / 2, -D / 2)], lambda x, y: EAVES, plaster),
        (BAY[:2], under_roof, bay_plaster),
        (BAY[2:], under_roof, bay_plaster),
        ([p for p in nook if p[1] >= D / 2 - 0.05], under_roof, nook_plaster),
    ):
        wall(m, line, top, paint)
    bay_window_wall(m)
    nook_window(m)
    ceiling = [BAY[1], (0, BAY[1][1]), *BAY[2:]]
    rounded = [p for p in nook if p[1] >= D / 2 - 0.05]
    for line, tone in (([BAY[0], *ceiling], "#8d8263"), (rounded, "#6e5230")):  # what slopes up from there to the beams
        m.sheet([[(x, y, under_roof(x, y)) for x, y in line], [(x, D / 2, roof(x) - 0.1) for x, _ in line]], tone)
        m.tube([(x, y - 0.03, under_roof(x, y) - 0.03) for x, y in line], 0.035, TIMBER_EDGE, sides=6)
    for x, y in BAY[1:3]:  # rafters of the bay's own little roof
        m.tube([(x, y - 0.03, under_roof(x, y) - 0.02), (x, D / 2, roof(x) - 0.12)], 0.035, TIMBER_EDGE, sides=6)
    m.sheet([[(x + (NOOK[0] - x) * 0.03, y - 0.02, z) for x, y in rounded] for z in (LIFT, LIFT + 0.09)], "#5b3f26")
    for x1, x2 in ((-W / 2, left), (right, nook[0][0]), (nook[-1][0], W / 2)):
        with m.at((x1 + x2) / 2, D / 2 - 0.02):
            m.box(x2 - x1, 0.04, 0.1, TIMBER_DARK, bevel=0.01)
    for side in (-1, 1):
        with m.at(side * (W / 2 - 0.02)):
            m.box(0.04, D, 0.1, TIMBER_DARK, bevel=0.01)
    # Posts that carry the roof: beside the bay and the nook, in the corners, and where the side walls end in front.
    for i, (x, y, wide) in enumerate(
        ((left - 0.05, 2.13, 0.17), (right + 0.05, 2.13, 0.17), (1.6, 2.13, 0.16), (3.12, 2.12, 0.15), (-3.12, 2.12, 0.15))
    ):
        with m.at(x, y):
            beam(
                m,
                wide,
                0.16,
                roof(x) - 0.08,
                mixed(TIMBER_EDGE, "#6a4a30", 0.35),
                seed=i + 3,
                lines=2,
                knots=2,
                sides=("front",),
            )
            for z in (0, 0.05):
                m.box(wide + 0.06 - z * 0.4, 0.2 - z * 0.4, 0.05 + z * 1.4, TIMBER, bevel=0.01)
    for side in (-1, 1):
        # Along the top of a side wall, with stumps of the rafters where the roof is cut open.
        with m.at(side * (W / 2 + 0.03), 0.02, EAVES - 0.02):
            beam(m, 0.24, D + 0.2, 0.15, TIMBER, seed=8 + side, lines=5, knots=2, sides=("top",))
            with m.at(-side * 0.123, 0, 0.012):
                m.box(0.012, D + 0.16, 0.045, TIMBER_EDGE)
        for k, y in enumerate((-1.75, -0.85, 0.05, 0.95, 1.7)):
            long = 0.42 + 0.05 * math.sin(k * 2.2 + side)
            with m.at(side * (W / 2 - 0.02), y, EAVES + 0.13, lean=side * SLOPE):
                with m.at(-side * long / 2 + side * 0.08):
                    beam(m, long, 0.13, 0.13, TIMBER, seed=k + 20, sides=("top",), lines=2)
                with m.at(side * (0.079 - long), 0, 0.012):
                    m.box(0.006, 0.108, 0.106, "#b08a5a")
        with m.at(side * (W / 2 + 0.03), -D / 2 - 0.01, -0.1):  # posts in front
            beam(m, 0.2, 0.2, EAVES + 0.2, TIMBER, seed=11 + side, lines=4, knots=2, sides=("front", "left", "right"))
            with m.at(0, -0.012):
                m.box(0.25, 0.23, 0.2, TIMBER_DARK, bevel=0.014)
        m.tube(
            [
                (side * (W / 2 - 0.02), D / 2 - 0.55, 1.2),
                (side * (W / 2 - 0.12), D / 2 - 0.4, 1.45),
                (side * (W / 2 - 0.3), D / 2 - 0.12, 1.62),
            ],
            0.045,
            TIMBER_EDGE,
            sides=8,
        )
        # The heavy beams along the back, under a broad dark board and over a light edge.
        half = W / 2 / math.cos(math.radians(SLOPE)) + 0.12
        for y, z, wide, high, color in (
            (D / 2 - 0.02, 0.0, 0.24, 0.2, TIMBER),
            (D / 2 - 0.12, -0.13, 0.26, 0.14, mixed(TIMBER_EDGE, TIMBER, 0.3)),
            (D / 2 - 0.08, 0.195, 0.36, 0.08, TIMBER_DARK),
        ):
            with m.at(0, y, RIDGE - 0.04, lean=side * SLOPE), m.at(side * half / 2, 0, z):
                beam(m, half, wide, high, color, seed=15 + side + round(z * 90), lines=4, knots=3, sides=("top", "front"))
        with m.at(0, D / 2, RIDGE - 0.04, lean=side * SLOPE), m.at(side * half / 2):  # closes the gap under the board
            m.sheet([[(x, y, z) for x in (-half / 2, half / 2)] for y, z in ((-0.13, 0.15), (-0.255, 0.2))], TIMBER_DARK)
    with m.at(0, D / 2 - 0.14, RIDGE - 0.17):  # what holds them together
        m.box(0.18, 0.3, 0.42, "#a5804a", top=(1.45, 1), bevel=0.012)
        for z in (0.07, 0.21):
            with m.at(0, -0.152, z):
                m.ball(0.02, TIMBER_DARK, scale=(1, 0.5, 1), sides=8)


def lobed(size, grow=0.0):
    """The outline of the round window, counter-clockwise from its right: five scallops like a flower's petals, and round below."""
    points = []
    for k in range(66):
        a = math.radians(-12 + 204 * k / 45 if k < 45 else 192 + 156 * (k - 45) / 21)
        petal = abs(math.sin(math.pi * k / 9)) ** 0.55 if k < 45 else 0
        out = size * (1 + 0.26 * petal) + grow
        points.append((out * math.cos(a), out * math.sin(a)))
    return points


def nook_window(m):
    """A small round window in the round wall behind the tree: deep in a wide frame, with snowy hills behind its bars."""
    x, y, size = NOOK
    a = math.radians(121)
    with m.at(x + (size - 0.03) * math.cos(a), y + (size - 0.03) * math.sin(a), 0.6, turn=31):
        with m.at(tilt=90):
            m.lathe(
                [(0.2, 0.006), (0, 0.007)], lambda at: mixed("#dff2fa", "#5fb4e2", 0.5 + at.y * 2.4), sides=28, material="glow", blend=True
            )
            side = [(0.29, -0.04), (0.29, 0.06), (0.275, 0.09), (0.235, 0.1), (0.212, 0.085), (0.2, 0.0)]

            def wood(face):
                far = face.calc_center_median().xy.length
                return "#4e3520" if far < 0.207 else "#8a6238" if far < 0.23 else "#a47a4a" if far < 0.26 else "#6b4a2c"

            m.lathe(side, wood, sides=32, open_ends=(True, True))
        for z, high, shade, out in ((-0.02, 0.05, "#a9d6ec", 0.009), (-0.09, 0.04, "#f2fafd", 0.012)):
            foot = [(0.198 * math.cos(t), -out, 0.198 * math.sin(t)) for t in (math.pi * (1 + k / 16) for k in range(17))]
            crest = [(px, -out, max(low, min(-low, z + high * math.sin(px * 17 + 90 * out)))) for px, _, low in foot]
            m.sheet([foot, crest], shade, material="glow")
        for turn in (0, 90):
            with m.at(0, -0.035, lean=turn), m.at(z=-0.205):
                m.box(0.022, 0.03, 0.41, "#6b4c2e")


def bay_window_wall(m):
    """The back of the bay, with an opening like a flower, through which one sees the snow, behind lead in the shape of a fir."""
    (x1, y), (x2, _) = BAY[1:3]
    cx, _, cz = ROUND_WINDOW
    size = 0.46
    large = size / 0.4
    xs, zs = [x1 + (x2 - x1) * k / 9 for k in range(10)], [k / 9 for k in range(10)]
    with m.at(0, y, tilt=90):
        m.pierced(
            [[(x, under_roof(x, y) * z, 0) for x in xs] for z in zs],
            [[(cx + px, cz + pz) for px, pz in lobed(size, 0.02)]],
            lambda at: bay_plaster(at.x, y, at.y),
            blend=True,
        )
    m.sheet([[(x, y + 0.3, z * under_roof(x, y)) for x in xs[::-1]] for z in (0, 1)], SHADED)
    m.sheet([[(x, z, under_roof(x, y)) for x in xs] for z in (y, y + 0.3)], TIMBER_DARK)
    with m.at(cx, y, cz):
        # A frame of three rounded steps, each a ring from one outline to another.
        rings = (
            (0.1, 0.0),
            (0.098, -0.045),
            (0.085, -0.06),
            (0.056, -0.062),
            (0.05, -0.05),
            (0.042, -0.08),
            (0.01, -0.085),
            (-0.004, -0.06),
            (-0.012, 0.09),
        )
        dark, light = "#3b281e", "#b08450"
        for (a, ya), (b, yb) in itertools.pairwise(rings):
            shade = light if a == 0.042 else dark if a > 0.052 else "#7a5534"
            outer, inner = ([(px, yy, pz) for px, pz in (*lobed(size, grow), lobed(size, grow)[0])] for grow, yy in ((a, ya), (b, yb)))
            m.sheet([outer, inner], shade, smooth=True)
        with m.at(y=0.16):
            sky = lobed(size, 0.06)
            m.slab(sky, 0.01, lambda at: mixed("#dff4fc", "#58b4e4", 0.42 + at.z * 0.9), material="glow", blend=True)
        with m.at(y=0.15):
            hills = [
                (
                    [
                        (-0.5, -0.42),
                        (0.5, -0.42),
                        (0.5, 0.0),
                        (0.3, 0.14),
                        (0.16, 0.05),
                        (0.05, 0.12),
                        (-0.12, -0.02),
                        (-0.3, 0.1),
                        (-0.5, -0.04),
                    ],
                    "#a5d4ea",
                    0,
                ),
                (
                    [(-0.5, -0.45), (0.5, -0.45), (0.5, -0.12), (0.26, -0.06), (0.0, -0.15), (-0.24, -0.09), (-0.5, -0.16)],
                    "#e4f4fa",
                    -0.006,
                ),
            ]
            for outline, shade, out in hills:
                with m.at(y=out):
                    m.slab([(max(-0.5, min(0.5, px * large)), pz * large) for px, pz in outline], 0.004, shade, material="glow")
        lead = "#3f6076"
        fir = [(0, 0.33), (0.13, 0.12), (0.06, 0.13), (0.21, -0.06), (0.1, -0.05), (0.28, -0.24), (0.05, -0.22), (0.05, -0.4)]
        out = [[(0.28, -0.24), (0.36, -0.2)], [(0.21, -0.06), (0.41, 0.02)], [(0.13, 0.12), (0.36, 0.28)]]
        for side in (-1, 1):
            for line in (fir, *out):
                m.tube([(side * px * large, 0.05, pz * large) for px, pz in line], 0.011, lead, sides=6)
        m.tube([(0, 0.05, 0.33 * large), (0, 0.05, 0.5 * large)], 0.011, lead, sides=6)
        for px, pz, long in ((-0.25, 0.16, 0.2), (-0.2, 0.12, 0.13), (0.2, -0.12, 0.16)):  # light on the glass
            m.sheet(
                [
                    [(px, 0.045, pz), (px + 0.018, 0.045, pz)],
                    [(px + long * 0.7, 0.045, pz + long), (px + long * 0.7 + 0.018, 0.045, pz + long)],
                ],
                "#f6fdff",
                material="glow",
            )


# --- floors ---


def edge_of_deck(y):
    """How far to the left the pale floor goes there."""
    y += 0.001  # a board that begins at a corner is behind it
    if y > D / 2:
        return -1.45 + (y - D / 2) * 0.87
    if y > 1.0:
        return -1.62
    if y > 0.72:
        return -1.36 - (y - 0.72) * 0.93
    if y > 0.1:
        return 1.12 - (y - 0.1) * 0.806
    return 1.06 + (y + 1.28) * 0.0435


DECK = [(-1.62, D / 2), (-1.62, 1.0), (-1.36, 0.72), (0.62, 0.72), (1.12, 0.1), (1.06, -1.28), (W / 2, -1.28)]


def ground(m):
    """Dark boards, and over them a floor of pale ones, with a round opening for the tree."""

    def in_light(color, x, y):
        color = mixed(mixed(color, "#2a1a14", 0.24 + 0.1 * max(0, -y - 1)), color, 0.4 + 0.5 * daylight(x, y))
        return mixed(color, "#f6d68c", 0.62 * lamplight(x, y))

    for x1, x2, y1, y2 in ((-W / 2, 1.3, -D / 2, D / 2), (1.3, W / 2, -D / 2, -1.0)):
        r.boards(m, x1, x2, y1, y2, FLOOR, seed=6 + round(x1), paint=in_light)
    for (x1, y1, x2, y2), color in (((-W / 2, -D / 2, 1.3, D / 2), TIMBER_DARK), ((1.3, -D / 2, W / 2, -1.0), TIMBER_DARK)):
        with m.at((x1 + x2) / 2, (y1 + y2) / 2, -0.1):
            m.box(x2 - x1, y2 - y1, 0.096, color)
    with m.at(0, -D / 2 - 0.02, -0.12):  # the front of the house
        beam(m, W + 0.12, 0.13, 0.17, TIMBER, seed=31, lines=5, knots=5)
    deck(m)
    x, y, size = NOOK
    ends = [math.pi * k / 18 for k in range(19)]
    line = [(x + size * math.cos(a), max(D / 2 - 0.02, y + size * math.sin(a))) for a in ends]
    m.sheet(
        [[(px, D / 2 - 0.05, LIFT - 0.002) for px, _ in line[::-1]], [(*p, LIFT - 0.002) for p in line[::-1]]],
        lambda at: mixed("#8f7444", "#d8c084", 1.2 - (at.y - D / 2) * 1.6),
        blend=True,
    )
    # The front of that floor, and a wide step along it.
    m.sheet([[(x, y, z) for x, y in DECK] for z in (0, LIFT - 0.02)], "#b8995e")
    nosing(m, DECK, LIFT, 0.012, "#a58c58")
    step = [(-1.62, 1.45), *DECK[1:5]]
    out = beside(step, 0.17)
    m.sheet([[(x, y, z) for x, y in out] for z in (0, LIFT / 2 - 0.015)], "#7a6440")
    for i, ((a, b), (c, e)) in enumerate(zip(itertools.pairwise(step), itertools.pairwise(out))):
        tone = PALE[(i * 2 + 1) % 4]
        m.sheet(
            [[(*c, LIFT / 2), (*e, LIFT / 2)], [(*a, LIFT / 2), (*b, LIFT / 2)]],
            lambda at, tone=tone: in_light(mixed(tone, "#8a7040", 0.3), at.x, at.y),
            blend=True,
        )
        for share, seed in ((0.35, 1), (0.7, 5)):
            line = [
                Vector((*c, 0))
                .lerp(Vector((*e, 0)), 0.08 + 0.84 * k / 10)
                .lerp(Vector((*a, 0)).lerp(Vector((*b, 0)), 0.08 + 0.84 * k / 10), share + 0.06 * math.sin(k * 0.9 + i * 2 + seed))
                for k in range(11)
            ]
            m.tube([(p.x, p.y, LIFT / 2 - 0.0005) for p in line], 0.0022, "#8f7844", sides=4)
    nosing(m, out, LIFT / 2, 0.01, "#9a8250")
    m.sheet([[(*p, z) for p in (step[0], out[0])] for z in (LIFT / 2, 0)], "#7a6440")


def beside(line, out):
    """The line moved to its right by that much, seen along it, with its corners kept."""
    points = [Vector(p) for p in line]
    result = []
    for i, p in enumerate(points):
        ways = [(points[k + 1] - points[k]).normalized() for k in (i - 1, i) if 0 <= k < len(points) - 1]
        normals = [Vector((way.y, -way.x)) for way in ways]
        middle = sum(normals, Vector((0, 0))).normalized()
        result.append(tuple(p + middle * out / max(0.4, middle.dot(normals[0]))))
    return result


def nosing(m, line, top, out, color):
    """The rounded edge of a board along points (x, y), at a height, with its foot open."""
    far = beside(line, out)
    m.sheet(
        [
            [(*p, top - 0.028) for p in line],
            [(*p, top - 0.024) for p in far],
            [(*p, top - 0.006) for p in far],
            [(*p, top + 0.0055) for p in beside(line, -0.012)],
        ],
        color,
    )


def deck(m):
    """Boards that lie across, with wavy grain and seams, lit from the window. They end at the edge, at the walls and at the opening."""
    luck = Random(12)
    (tx, ty, _), back = TREE, BAY[1][1] + 0.02

    def shade(color, x, y):
        color = mixed(mixed(color, "#5a4626", 0.36), color, 0.35 + 1.1 * daylight(x, y) + 0.25 * r.patchy(x, y, 1.1, 3))
        return mixed(color, "#ffe9a8", 0.3 * lamplight(x, y) + 0.16 * daylight(x, y))

    def ends(y):
        """From where to where there is floor, on either side of the opening."""
        left = edge_of_deck(y) + 0.004
        right = W / 2 if y <= D / 2 else 1.05 - (y - D / 2) * 0.87
        half = math.sqrt(max(0, (HOLE + 0.02) ** 2 - (y - ty) ** 2))
        return [(left, right)] if half == 0 else [(left, tx - half), (tx + half, right)]

    y = -1.28
    while y < back - 0.01:
        wide = min(luck.uniform(0.13, 0.19), back - y)
        if any(y < edge - 0.001 < y + wide for edge in (0.1, 0.72, 1.0, D / 2, ty - HOLE - 0.02, ty + HOLE + 0.02)):
            wide = min(edge for edge in (0.1, 0.72, 1.0, D / 2, ty - HOLE - 0.02, ty + HOLE + 0.02) if edge > y + 0.001) - y
        rows = [y + (wide - 0.007) * k / 4 for k in range(5)]
        seams = [luck.uniform(-1.9, -0.6)]
        while seams[-1] < W / 2:
            seams.append(seams[-1] + luck.uniform(0.9, 1.9))
        middle = ends(y + wide / 2)
        for low, high in itertools.pairwise([-9, *seams, 9]):
            tone = mixed(luck.choice(PALE), PALE[0], luck.random() * 0.6)
            for part in range(len(middle)):
                spans = []
                for each in rows:
                    here = ends(each)
                    a, b = (
                        here[min(part, len(here) - 1)]
                        if len(here) == len(middle)
                        else ((here[0][0], tx) if part == 0 else (tx, here[0][1]))
                    )
                    spans.append((max(a, low + 0.004), min(b, high - 0.004)))
                if all(b - a > 0.01 for a, b in spans):
                    count = max(1, round((spans[2][1] - spans[2][0]) / 0.24))
                    m.sheet(
                        [[(a + (b - a) * k / count, each, LIFT) for k in range(count + 1)] for each, (a, b) in zip(rows, spans)],
                        lambda at, tone=tone: shade(tone, at.x, at.y),
                        blend=True,
                    )
                    a, b = max(p for p, _ in spans) + 0.03, min(q for _, q in spans) - 0.03
                    for _ in range(luck.randint(1, 3) if b - a > 0.3 else 0):
                        long, at, wave = (b - a) * luck.uniform(0.35, 0.9), y + wide * luck.uniform(0.2, 0.8), luck.uniform(0, 6)
                        start, steps = luck.uniform(a, b - long), max(6, round(long / 0.09))
                        grain(
                            m,
                            [(start + long * k / steps, at + 0.014 * math.sin(k * 0.8 + wave), LIFT + 0.0012) for k in range(steps + 1)],
                            mixed(tone, "#4a3010", 0.35),
                        )
        y += wide
    # What is seen between the boards.
    rows = [-1.28 + (back + 1.28) * k / 60 for k in range(61)]
    for part in (0, 1):
        for a, b in itertools.pairwise(rows):
            spans = []
            for each in (a, b):
                here = ends(each)
                spans.append(here[part] if len(here) == 2 else (here[0][0], tx) if part == 0 else (tx, here[0][1]))
            m.sheet([[(p, each, LIFT - 0.004), (q, each, LIFT - 0.004)] for each, (p, q) in zip((a, b), spans)], "#6a5530")


# --- the tree ---


def bark(at):
    """How far out the bark is around a trunk, -1 to 1: long ridges that part and meet again."""
    a = math.atan2(at.y, at.x)
    wave = noise.noise(Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, at.z * 1.3)))
    return math.sin(a * 9 + 3.4 * wave + 0.7 * math.sin(at.z * 3.1)) * (0.65 + 0.35 * math.sin(at.z * 5 + a * 3))


def tree(m):
    """Comes up through the floor out of the lodge, leans back and grows out through the roof behind the beams. A thick bough of it reaches
    across the opening of its nook into the room. The stair winds down around it."""
    shaft(m)
    line = (
        (0, 0, -1.15, 0.3),
        (0, 0, -0.5, 0.25),
        (0, 0, 0.0, 0.215),
        (0.01, 0.01, 0.25, 0.205),
        (0.02, 0.09, 0.6, 0.19),
        (0.03, 0.27, 0.95, 0.2),
        (0.07, 0.5, 1.25, 0.175),
        (0.12, 0.72, 1.52, 0.155),
        (0.14, 0.82, 1.64, 0.15),
    )
    count, rings = 34, []
    points = [Vector(p) for p in curve(line, 26)]
    for p in points:
        ring = []
        for k in range(count):
            a = math.tau * k / count
            out = p.w * (1 + 0.1 * bark(Vector((math.cos(a), math.sin(a), p.z))) + 0.05 * math.sin(3 * a + p.z * 2))
            ring.append((p.x + out * math.cos(a), p.y + out * math.sin(a), p.z))
        rings.append(ring)
    dark, light = mixed(BARK, "#2c180c", 0.62), mixed(BARK, "#f2cf98", 0.3)

    def shade(at):
        near = min(points, key=lambda p: abs(p.z - at.z))
        ridge = bark(Vector((at.x - near.x, at.y - near.y, at.z)))
        deep = max(0, min(1, (LIFT - 0.1 - at.z) / 0.8))
        return mixed(mixed(dark, light, 0.6 + 0.62 * ridge - 1.1 * (at.x - near.x)), "#1c120e", 0.75 * deep)

    m.loft(rings, shade, smooth=True, blend=True)
    for a, long in ((215, 0.42), (258, 0.36), (300, 0.44), (345, 0.34)):  # roots that grip the stair and the edge
        c, k = math.cos(math.radians(a)), math.sin(math.radians(a))
        plants.bough(
            m,
            [
                (0.1 * c, 0.1 * k, 0.3, 0.07),
                (0.2 * c, 0.2 * k, 0.1, 0.07),
                (0.3 * c, 0.3 * k, -0.12, 0.055),
                (long * c, long * k, -0.42, 0.03),
            ],
            BARK,
            seed=a,
        )
    boughs = (
        (
            [
                (0.06, 0.36, 0.93, 0.15),
                (-0.14, 0.17, 1.24, 0.135),
                (-0.4, 0.04, 1.41, 0.115),
                (-0.68, -0.07, 1.48, 0.095),
                (-0.96, -0.16, 1.58, 0.05),
            ],
            1,
        ),
        ([(-0.62, -0.05, 1.46, 0.06), (-0.7, -0.05, 1.34, 0.045), (-0.71, -0.03, 1.22, 0.025)], 2),
        ([(-0.3, 0.08, 1.4, 0.05), (-0.4, 0.1, 1.54, 0.04), (-0.48, 0.1, 1.62, 0.025)], 5),
        ([(0.1, 0.12, 0.64, 0.07), (0.27, 0.0, 0.76, 0.05), (0.43, -0.07, 0.88, 0.03)], 3),
        ([(0.06, 0.42, 1.12, 0.08), (0.2, 0.3, 1.28, 0.05), (0.34, 0.2, 1.4, 0.03)], 4),
    )
    for points_, seed in boughs:
        plants.bough(m, points_, BARK, seed=seed, sides=12)
    with m.at(0.05, -0.135, 0.52, tilt=76):  # where a bough was
        r.cut_end(m, 0.062, "#c49a68")
        m.lathe([(0.06, -0.01), (0.078, 0.0), (0.072, 0.014), (0.058, 0.012)], dark, sides=16, open_ends=(True, True))
    plants.clumps(m, CROWN, LEAVES, leaf=0.06)
    # A rope wound around the bough, and a wooden arrow on it: this way down.
    rope = "#8f6c42"
    for k in range(4):
        with m.at(-0.2 - 0.028 * k, 0.135 - 0.013 * k, 1.29 + 0.018 * k, turn=20), m.at(lean=-55):
            m.tube([(0.137 * math.cos(a), 0.137 * math.sin(a), 0) for a in (math.tau * j / 16 for j in range(17))], 0.013, rope, sides=6)
    m.tube([(-0.24, 0.0, 1.24), (-0.25, -0.1, 1.08), (-0.26, -0.17, 0.92), (-0.27, -0.19, 0.83)], 0.011, rope, sides=6)
    m.tube([(-0.2, 0.0, 1.22), (-0.21, -0.1, 1.04), (-0.265, -0.19, 0.83)], 0.009, rope, sides=6)
    with m.at(-0.28, -0.2, 0.67, lean=24):
        wood = "#d9c08c"
        arrow = [(-0.055, 0.2), (-0.05, 0.02), (-0.135, 0.045), (-0.005, -0.16), (0.125, 0.03), (0.045, 0.02), (0.05, 0.19), (0.0, 0.17)]
        m.slab(arrow, 0.032, mixed(wood, "#4a3018", 0.45), back_face=True)
        with m.at(0, -0.004):
            m.slab([(x * 0.86, 0.01 + (z - 0.01) * 0.88) for x, z in arrow], 0.01, wood)
        with m.at(y=-0.0055):
            for x, low, high in ((-0.022, -0.05, 0.15), (0.012, -0.09, 0.1), (0.028, 0.03, 0.16)):
                m.sheet([[(x - 0.002, 0, low), (x + 0.002, 0, low)], [(x - 0.004, 0, high), (x, 0, high)]], "#a5854e")
        with m.at(-0.002, -0.008, 0.17):
            m.ball(0.013, "#5a4a3a", scale=(1, 0.6, 1), sides=8)
    stair(m)


def shaft(m):
    """The way down: planks around the opening, which get darker, and a faint light from the lodge at its bottom."""
    n = 30
    for k in range(n):
        a, b = (math.tau * (k + share) / n for share in (0.02, 0.98))
        rows = [[(HOLE * math.cos(t), HOLE * math.sin(t), z) for t in (b, a)] for z in (-1.15, -0.8, -0.45, -0.1, LIFT - 0.035)]
        tone = ("#94703f", "#84633a", "#a07b48")[k * 2 % 3]
        m.sheet(rows, lambda at, tone=tone: mixed("#20140f", tone, (at.z + 0.85) / 0.95), blend=True)
    m.sheet(
        [
            [(1.02 * HOLE * math.cos(a), 1.02 * HOLE * math.sin(a), z) for a in (-math.tau * k / 30 for k in range(31))]
            for z in (-1.15, LIFT - 0.01)
        ],
        "#1a100c",
    )
    turns = [math.tau * k / 30 for k in range(31)]  # its outside, which shows below the house from the side
    m.sheet([[(1.04 * HOLE * math.cos(a), 1.04 * HOLE * math.sin(a), z) for a in turns] for z in (-1.15, 0)], TIMBER_DARK)
    with m.at(z=-1.15):
        m.lathe([(HOLE * 1.04, 0), (0, 0.001)], "#8a6034", sides=30)
    # The curb around it.
    turns = [math.tau * k / 40 for k in range(41)]
    for r1, z1, r2, z2, color in (
        (HOLE + 0.075, LIFT + 0.001, HOLE + 0.07, LIFT + 0.014, "#7a5c36"),
        (HOLE + 0.07, LIFT + 0.014, HOLE + 0.005, LIFT + 0.016, "#a5834e"),
        (HOLE + 0.005, LIFT + 0.016, HOLE - 0.006, LIFT - 0.04, "#6b4e2e"),
    ):
        m.sheet([[(rr * math.cos(a), rr * math.sin(a), z) for a in turns] for rr, z in ((r1, z1), (r2, z2))], color, smooth=True)


def stair(m):
    """Steps that wind down around the trunk from its left side, behind it and on into the lodge, with a rail at the opening."""
    corners = ((0.12, 168), *((HOLE, a) for a in range(168, 211, 14)), (0.12, 210))
    landing = [(out * math.cos(math.radians(a)), out * math.sin(math.radians(a))) for out, a in corners]
    with m.at(z=LIFT):  # as high as the floor, where one steps onto it
        m.loft([[(x, y, h) for x, y in landing] for h in (-0.05, 0)], "#d3a868")
    for i in range(12):
        a = 158 - 20 * i
        with m.at(z=LIFT - 0.105 * (i + 1), turn=a):
            edge = [(0.12, -0.05), (HOLE - 0.02, -0.12), (HOLE - 0.02, 0.12), (0.12, 0.05)]
            deep = min(1, i / 8)
            m.loft([[(x, y, h) for x, y in edge] for h in (-0.05, -0.012)], mixed("#8a5f38", "#1c120e", 0.2 + 0.7 * deep))
            m.loft([[(x, y * 1.05, h) for x, y in edge] for h in (-0.012, 0)], mixed(("#d3a868", "#c79a5a")[i % 2], "#1c120e", 0.8 * deep))
    # The rail: thick and bent, on short posts, open on the left, where one steps down.
    out = HOLE + 0.055
    turns = [math.radians(a) for a in range(222, 385, 6)]
    for z, size, color in ((0.27, 0.04, "#7d5c38"), (0.12, 0.022, "#6b4c2e")):
        m.tube([(out * math.cos(a), out * math.sin(a), LIFT + z) for a in turns], size, color, sides=12)
    for a in (222, 254, 286, 318, 350, 382):
        c, k = math.cos(math.radians(a)), math.sin(math.radians(a))
        with m.at(out * c, out * k, LIFT):
            m.cyl(0.032, 0.27, "#5f432a", top=0.027, sides=12)
            m.cyl(0.042, 0.03, "#4a3322", sides=12)
    for a in (222, 384):
        with m.at(out * math.cos(math.radians(a)), out * math.sin(math.radians(a)), LIFT + 0.27):
            m.ball(0.05, "#8a6640", sides=14)


# --- the bay with the finds ---


def bay(m):
    """A bench along its three walls, full of finds, and a shelf on either side of the window."""
    outer = [(-1.46, 2.06), (-1.44, 2.18), (-1.03, 2.645), (0.63, 2.645), (1.04, 2.18), (1.06, 2.06)]
    inner = [(-1.08, 1.9), (-0.84, 2.24), (0.44, 2.24), (0.68, 1.9)]
    top = LIFT + 0.33
    full = [(-1.46, 1.9), *inner, (1.06, 1.9)]
    plinth = [(-1.44, 1.96), (-1.12, 1.96), (-0.87, 2.3), (0.47, 2.3), (0.72, 1.96), (1.04, 1.96)]
    m.sheet([[(x, y, z) for x, y in plinth] for z in (LIFT, top - 0.03)], "#6b4f34")
    for i, (a, b) in enumerate(itertools.pairwise(plinth)):  # boards along its front
        long, turn = math.dist(a, b), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        with m.at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, LIFT, turn=turn):
            for z, high, tone in ((0.0, 0.05, "#4a3424"), (0.055, 0.11, "#7d5c3c"), (0.17, 0.11, "#6f5034")):
                with m.at(0, -0.006, z):
                    beam(m, long + 0.004, 0.02, high, tone, seed=i * 3 + round(z * 50), bevel=0.004, sides=("front",), lines=2)
    ring = [*full, *outer[::-1]]
    for low, high, tone in ((-0.035, 0.0, "#a87c46"), (0.0, 0.012, "#cfa264")):
        m.loft([[(x, y, top + z) for x, y in ring] for z in (low, high)], tone)
    for x1, y1, x2, y2 in ((-0.8, 2.36, 0.4, 2.36), (-0.6, 2.5, 0.55, 2.5), (-1.4, 2.0, -1.0, 2.36), (0.98, 2.02, 0.62, 2.34)):
        steps = [(x1 + (x2 - x1) * k / 10, y1 + (y2 - y1) * k / 10 + 0.008 * math.sin(k * 1.3), top + 0.0125) for k in range(11)]
        grain(m, steps if x2 > x1 else steps[::-1], "#a87c46")
    things = (
        (-1.24, 2.08, 10, 1.12, finds.crown),
        (-1.08, 2.32, -18, 1.12, finds.globe),
        (-0.62, 2.46, 6, 1.12, finds.dinosaur),
        (0.06, 2.4, -14, 1.0, finds.spyglass),
        (0.4, 2.44, 0, 1.0, finds.spiky_shell),
        (0.66, 2.3, -24, 1.08, finds.stone_owl),
        (0.86, 2.06, -30, 0.95, finds.fossil),
    )
    for x, y, turn, size, find in things:
        with m.at(x, y, top + 0.012, turn=turn, scale=size):
            find(m)
    with m.at(-0.905, 2.5, top + 0.012, turn=14), m.at(tilt=-10):
        s.book(m, 0.05, 0.15, 0.22, "#a8262a", 2)
    with m.at(-0.27, 2.43, top + 0.012, turn=-6, scale=1.25):
        s.pile(m, ("#4a5a50", "#6a7468", "#3f4c46"), 3)
    for side, x, y in ((-1, -1.17, 2.41), (1, 0.77, 2.41)):
        with m.at(x, y, 1.12, turn=side * -48.4):
            with m.at(0, -0.12):
                beam(m, 0.5, 0.24, 0.04, "#7d5c3a", seed=3 + side, sides=("top", "front"), lines=2)
                for k in (-0.17, 0.17):
                    with m.at(k, 0.02, -0.12):
                        m.loft(
                            [
                                [
                                    (xx, yy, zz)
                                    for xx, yy, zz in ((-0.018, 0.1, z), (-0.018, 0.1 - deep, z), (0.018, 0.1 - deep, z), (0.018, 0.1, z))
                                ]
                                for z, deep in ((0, 0.03), (0.06, 0.07), (0.12, 0.17))
                            ],
                            "#5b4028",
                        )
            with m.at(0, -0.12, 0.04):
                if side < 0:
                    with m.at(-0.17, 0.01):
                        finds.tusk(m)
                    with m.at(-0.02, -0.02, turn=-10):
                        finds.rubber_duck(m)
                    with m.at(0.14, 0.0, turn=20, scale=0.92):
                        finds.helmet(m)
                else:
                    with m.at(-0.19, 0.0):
                        finds.hourglass(m)
                    with m.at(-0.1, -0.05):
                        finds.potion(m, "#b85ac8", 0)
                    with m.at(-0.03, 0.03):
                        finds.potion(m, "#4fc08a", 1)
                    with m.at(0.13, 0.03, turn=-8):
                        finds.glowing_book(m)
    for x, bottom in ((-0.55, 1.98), (0.18, 1.98)):
        m.spot("browse", x, bottom, LIFT, turn=180)


def on_the_deck(m):
    """What stands about on the pale floor between the bay and the tree."""
    with m.at(-1.36, 1.22, LIFT):
        f.round_table(m, 0.155, "#4a6248", leg="#3a3a2c", rim="#5f7a58")
        for a in (30, 150, 270):
            c, k = math.cos(math.radians(a)), math.sin(math.radians(a))
            m.tube([(0.03 * c, 0.03 * k, 0.1), (0.09 * c, 0.09 * k, 0.05), (0.14 * c, 0.14 * k, 0.012)], 0.022, "#3a3a2c", sides=8)
        with m.at(z=f.TABLE):
            m.lathe(
                [(0.04, 0), (0.046, 0.02), (0.036, 0.1), (0.044, 0.17), (0.055, 0.21), (0.046, 0.205), (0, 0.15)],
                lambda at: mixed("#5a2f6a", "#b078c4", 0.45 - 9 * at.x - 5 * at.y),
                sides=20,
                blend=True,
            )
            for k, (long, turn, lean, color) in enumerate(
                ((0.31, -30, 22, "#cf3f6c"), (0.22, 62, 34, "#3f6cc8"), (0.18, -80, 36, "#d9a0c0"))
            ):
                with m.at(z=0.17):
                    plants.flower(m, long, 0.08, color, turn, lean, seed=k)
    with m.at(1.22, 1.72, LIFT):
        finds.draped(m, 0.68, 0.19)
    with m.at(1.02, 1.36, LIFT, turn=-10):
        finds.pizza_boxes(m, 2, 3)
    with m.at(1.06, 0.98, LIFT, turn=-24):
        finds.pizza_box(m, is_open=True)
    for x, y, turn in ((0.62, 0.66, -128.9), (1.12, 0.04, -128.9)):  # heavy rails beside the steps
        with m.at(x, y, turn=turn + 90):
            for along, z, high in ((0.12, LIFT, 0.24), (-0.24, 0, 0.3)):
                with m.at(0, along, z):
                    m.box(0.085, 0.085, high, "#5f452e", bevel=0.01)
            with m.at(0, 0.24, LIFT + 0.27, tilt=0), m.at(tilt=19.5), m.at(0, -0.28, -0.03):
                beam(m, 0.15, 0.62, 0.085, "#86673f", seed=round(x * 9), bevel=0.018, sides=("top",), lines=3)


# --- the left side ---


def sea(m, w, h):
    """An iceberg on a dark sea."""
    m.slab([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -0.02 * h), (-w / 2, -0.02 * h)], 0.002, "#1f6f9a")
    with m.at(y=-0.002):
        for z, shade in ((-0.16, "#3f93b8"), (-0.3, "#2a80a8"), (-0.42, "#4fa5c4")):
            line = [(-w * 0.47 + w * 0.94 * k / 14, h * z + 0.012 * math.sin(k * 1.7 + z * 9)) for k in range(15)]
            m.sheet([[(x, 0, z - 0.006) for x, z in line], [(x, 0, z + 0.006) for x, z in line]], shade)
        berg = [
            (-0.4, -0.12),
            (0.24, -0.12),
            (0.3, 0.02),
            (0.16, 0.1),
            (0.1, 0.3),
            (-0.04, 0.24),
            (-0.12, 0.36),
            (-0.24, 0.12),
            (-0.36, 0.08),
        ]
        m.slab([(x * w, z * h) for x, z in berg], 0.003, "#c9d8e2")
        with m.at(y=-0.002):
            m.slab(
                [(x * w, z * h) for x, z in ((-0.12, -0.12), (0.24, -0.12), (0.3, 0.02), (0.16, 0.1), (0.1, 0.3), (0.02, 0.05))],
                0.002,
                "#9db4c6",
            )


def left_side(m):
    """Two boards with notes about mysteries over a green sideboard with a lamp, and an armchair under a picture of the sea."""
    ink = finds
    with m.at(-2.36, D / 2, 1.14):
        finds.pin_board(
            m,
            0.92,
            0.6,
            (
                (-0.33, 0.13, 0.17, 0.2, "#c9d9dc", -8, ink.question),
                (-0.1, 0.02, 0.32, 0.36, "#d4dbc8", 6, ink.peaks),
                (0.12, 0.17, 0.24, 0.15, "#b9a0ac", -4, ink.footprints),
                (0.17, -0.07, 0.24, 0.3, "#5f97c4", 9, ink.tentacles),
                (0.36, 0.08, 0.15, 0.26, "#d9cfd0", -5, ink.writing()),
                (-0.31, -0.16, 0.2, 0.17, "#a8bfa8", 5, ink.writing(lines=3)),
            ),
        )
    with m.at(-W / 2, 1.08, 1.12, turn=90):
        finds.pin_board(
            m,
            0.72,
            0.58,
            (
                (-0.2, 0.12, 0.22, 0.26, "#25465f", -9, ink.strange_light),
                (0.14, 0.16, 0.22, 0.18, "#d2b8b4", 7, ink.writing()),
                (0.18, -0.06, 0.24, 0.22, "#a9c0a4", -6, ink.footprints),
                (-0.12, -0.13, 0.22, 0.26, "#a5cde0", 8, ink.fir_tree),
            ),
        )
    for x, z, lean, draw, color in (
        (-2.98, 1.34, -7, ink.fir_tree, "#e4e0c4"),
        (-2.95, 0.74, 8, ink.question, "#a8d8ee"),
        (-1.78, 0.74, -6, ink.question, "#b8dcea"),
        (-2.62, 0.7, 4, ink.writing(), "#e8e0c8"),
    ):
        with m.at(x, D / 2, z):
            finds.note(m, 0.14, 0.17, color, lean, draw=draw)
    with m.at(-W / 2, 0.02, 1.1, turn=90):
        s.picture(m, 0.72, 0.5, "scrolls", "#b98a2e", ("#16456c", "#2f7fa8"), sea)
    with m.at(-W / 2, -1.28, 1.12, turn=90):
        s.picture(m, 0.42, 0.34, "plain", "#6b4a30", ("#d9c9a0", "#b8a070"), s.fish("#c8603a"))
    # The sideboard stands at the left wall, as wide as the lamp's light.
    with m.at(-W / 2 + 0.21, 1.42, turn=90):
        sideboard(m)
    with m.at(-2.42, 1.92, turn=12, scale=1.5):
        s.pile(m, ("#3f7a48", "#2f5f3c", "#4a8a52", "#35683f"), 1)
    with m.at(-2.3, 1.36):
        finds.tufted_stool(m)
    with m.at(-2.36, 0.88, 0.0, turn=-28), m.at(tilt=-2):
        finds.pizza_boxes(m, 1)
    with m.at(-2.74, 0.42, turn=80, scale=1.12):
        g.armchair(m, "#6fa09c", "read", is_grand=True)
        doily(m, 0.3, [(-0.012, 0.36), (0.012, 0.43), (0.055, 0.5), (0.12, 0.525), (0.19, 0.49), (0.235, 0.38)])
    with m.at(-2.95, -0.18):
        f.round_table(m, 0.17, "#6f8f52", leg="#3a4430", rim="#8fae68")
        with m.at(z=f.TABLE):
            finds.table_lamp(m, strength=1.15, reach=1.35)
        with m.at(0.1, -0.1, f.TABLE, turn=30):
            r.mug(m, "#c8583a", 0.03)
    with m.at(-2.98, -0.55, turn=6):
        f.braced_crate(m, 0.34, 0.3, 0.185)
        with m.at(-0.01, 0.02, 0.185, turn=-15):
            finds.carton(m, 0.28, 0.23, 0.15, finds.CARDBOARD[1], 1)
    with m.at(-2.38, -1.06, turn=-40):
        finds.carpet_roll(m, 1.02, 0.165)
    with m.at(**OCTOPUS):
        finds.octopus(m, "#4b2d74")


def sideboard(m):
    """Low and green, with carved doors, drawers and a raised back, facing -Y: 1.0 wide."""
    green, dark, light = "#3f6b46", "#274430", "#5f8f60"
    m.box(1.0, 0.36, 0.05, dark, bevel=0.008)
    with m.at(z=0.05):
        m.box(0.96, 0.34, 0.33, green, bevel=0.008)
    for x in (-0.32, 0.0, 0.32):
        for z, high in ((0.075, 0.18), (0.275, 0.085)):
            with m.at(x, -0.172, z):
                m.box(0.285, 0.014, high, dark, bevel=0.003)
                with m.at(0, -0.006, 0.012):
                    m.box(0.261, 0.014, high - 0.024, green, bevel=0.004)
                if high > 0.1:
                    with m.at(0, -0.013, 0.036):
                        m.box(0.2, 0.012, high - 0.072, light, bevel=0.005)
                with m.at(0.09 if high > 0.1 else 0, -0.03, high / 2):
                    m.ball(0.014, f.GOLD, sides=10)
    with m.at(0, -0.005, 0.38):
        m.box(1.04, 0.4, 0.03, light, bevel=0.01)
    with m.at(0, 0.165, 0.41):
        m.box(1.0, 0.04, 0.1, green, bevel=0.01)
        with m.at(z=0.1):
            m.box(1.03, 0.06, 0.02, light, bevel=0.008)
    for k, (x, thick, high, color, lean) in enumerate(
        (
            (-0.4, 0.05, 0.19, "#5f3f8a", 0),
            (-0.335, 0.045, 0.21, "#7a56a0", 3),
            (-0.27, 0.06, 0.18, "#b8602a", 7),
            (-0.2, 0.045, 0.17, "#8f3a2a", 11),
        )
    ):
        with m.at(x, 0.02, 0.412, lean=lean):
            s.book(m, thick, 0.13, high, color, k + 1)
    with m.at(-0.02, -0.09, 0.412, turn=24):
        finds.pencil(m)
    with m.at(0.13, 0.0, 0.41, scale=1.1):
        finds.table_lamp(m, strength=1.15, reach=1.35)
    with m.at(0.4, -0.01, 0.41, turn=-14):
        s.pile(m, ("#8a5a3a", "#3f6b52"), 5)


def doily(m, w, line, color="#bdb7b8"):
    """A lace cloth over the back of a seat, along points (y, z) from its front edge up and over, with a border of small loops."""
    points = curve([(0, y, z) for y, z in line], 11)
    thick, half = 0.008, w / 2

    def across(p, u):
        """Its corners are round."""
        end = min(p[3], 1 - p[3])
        return half * u * (1 - 0.16 * max(0, 1 - end / 0.16) ** 2)

    rows = [(*p, k / 10) for k, p in enumerate(points)]
    lift = [Vector((0, -(b[2] - a[2]), b[1] - a[1])).normalized() * thick for a, b in zip([points[0], *points], [*points[1:], points[-1]])][
        : len(rows)
    ]
    outside = [[(across(p, u / 5), p[1] + up.y, p[2] + up.z) for u in range(-5, 6)] for p, up in zip(rows, lift)]
    m.sheet(
        outside,
        lambda at: mixed(color, "#ffffff", 0.35 if math.sin(at.x * 60) * math.sin((at.y + at.z) * 60) > 0.2 else 0),
        smooth=True,
        blend=True,
    )
    edge = [row[0] for row in outside] + [row[-1] for row in outside] + outside[0][1:-1] + outside[-1][1:-1]
    for x, y, z in edge:
        with m.at(x, y, z):
            m.ball(0.0115, mixed(color, "#ffffff", 0.3), sides=6)


# --- the meadow ---


def meadow(m, rx=1.6, ry=1.06):
    """A round rug like a meadow: a dark fringe of grass, and lighter toward its middle in soft patches, yellow-green in front."""
    shades = ("#17433f", "#1d5f50", "#2f7f56", "#6aa63e", "#94a53a")

    def shade(at):
        spot = 0.4 * (r.patchy(at.x, at.y, 0.42, 5) - 0.5) + 0.14 * (r.patchy(at.x, at.y, 0.13, 8) - 0.5)
        light = max(0, min(0.999, 1.2 - math.hypot(at.x / rx, (at.y + 0.14) / ry) * 1.1 + spot)) * 4
        k = int(light)
        color = mixed(shades[k], shades[min(4, k + 1)], min(1, max(0, (light - k) * 2.2 - 0.6)))  # patches with soft edges
        fresh = max(0, 1 - math.hypot((at.x + 0.1) / 0.75, (at.y - 0.42) / 0.3))
        return mixed(mixed(color, "#8fdc50", 0.9 * min(1, 1.6 * fresh)), "#d9b860", 0.16 * lamplight(at.x - 1.24, at.y - 0.6))

    rows = [
        [
            (rx * k / 11 * math.cos(a), ry * k / 11 * math.sin(a), 0.016 + 0.006 * r.patchy(math.cos(a) * k, math.sin(a) * k, 1.5))
            for a in (math.tau * i / 72 for i in range(73))
        ]
        for k in range(11, 0, -1)
    ]
    m.sheet(rows, shade, smooth=True, blend=True)
    middle = [rows[-1][i] for i in range(72)]
    m.flakes([((middle[i], middle[i + 1 if i < 71 else 0], (0, 0, 0.02)), shades[4]) for i in range(72)])
    m.sheet([[(x, y, z) for x, y, _ in rows[0]] for z in (0, 0.018)], shades[0])
    luck, grass = Random(5), []
    for ring, count, long in ((1.0, 230, 0.095), (0.965, 180, 0.07)):
        for k in range(count):
            a = math.tau * (k + luck.random()) / count
            foot = Vector((rx * ring * math.cos(a), ry * ring * math.sin(a), 0.006))
            out = Vector(
                (math.cos(a) + luck.uniform(-0.35, 0.35), math.sin(a) + luck.uniform(-0.35, 0.35), luck.uniform(0.25, 0.6))
            ).normalized()
            grass += plants.blade(foot, out, Vector((0, 0, 1)), long * luck.uniform(0.7, 1.25), ("#0f3634", "#2a7058"), luck.random(), 0.2)
    for _ in range(80):  # a few blades that stand up in it
        a, far = luck.uniform(0, math.tau), math.sqrt(luck.random()) * 0.92
        x, y = rx * far * math.cos(a), ry * far * math.sin(a)
        for _ in range(3):
            way = Vector((luck.uniform(-0.6, 0.6), luck.uniform(-0.6, 0.1), 1)).normalized()
            grass += plants.blade(
                Vector((x + luck.uniform(-0.015, 0.015), y, 0.014)),
                way,
                Vector((0, -1, 0.3)).normalized(),
                luck.uniform(0.022, 0.04),
                (shade(Vector((x, y, 0))), "#c8e070"),
                0.55,
                0.22,
            )
    m.flakes(grass)


def games(m):
    """Four boards for four in a row, two of which have seats, among cushions."""
    with m.at(-1.24, -0.6, 0.003):
        meadow(m)
    seats = (("#8a5a4c", None), ("#4f8078", None), ("#b8622e", "#d9a03a"), ("#4f8078", None))
    k = 0
    for x, y, turn, has_seats in BOARDS:
        with m.at(x, y, 0.014, turn=turn):
            g.four_table(m, "#4f3626", ("#dfae48", "#b98630"))
            if not has_seats:
                continue
            for side in (-1, 1):
                color, gold = seats[k]
                k += 1
                with m.at(side * 0.36):
                    if gold:
                        r.pillow(m, 0.27, color, f.SEAT)
                        finds.tassels(m, 0.27, f.SEAT, gold)
                    else:
                        finds.beanbag(m, 0.155, f.SEAT, color, k)
                    m.spot("game", z=f.SEAT, turn=-side * 90)
    for x, y, turn, tilt, color, gold in (
        (-1.73, -1.3, 20, 0, "#c06a30", "#d9a03a"),
        (-1.5, -1.36, -24, 24, "#7a4f48", ""),
        (-2.52, -0.42, 34, 0, "#b8622e", "#d9a03a"),
        (-0.8, -1.38, 40, 0, "#4f8078", ""),
    ):
        with m.at(x, y, 0.016 + 0.05 * (tilt > 0), turn=turn), m.at(lean=tilt):
            r.pillow(m, 0.27, color, 0.11)
            if gold:
                finds.tassels(m, 0.27, 0.11, gold)


# --- the front and the right side ---


def in_front(m):
    """A sofa with its back to the viewer, and what nobody has unpacked yet. All of it is low, so that it hides nobody."""
    with m.at(0.02, -1.36, turn=238, scale=1.26):
        g.armchair(m, "#975530", "read", wider=0.42, taller=0.0)
        doily(m, 0.4, [(0.085, 0.3), (0.105, 0.42), (0.155, 0.505), (0.22, 0.527), (0.283, 0.5), (0.268, 0.36), (0.24, 0.2)])
    with m.at(-1.36, -1.8, turn=14, scale=1.25):
        finds.pizza_boxes(m, 4, 9)
    with m.at(-0.78, -1.92, turn=32):
        finds.sleeping_bag(m, 0.5, 0.1, "#3f5f58")
    with m.at(-0.6, -2.07, 0, turn=-6):
        finds.carton(m, 0.26, 0.17, 0.13, finds.CARDBOARD[1], 5)
    with m.at(0.64, -1.62, turn=6, scale=1.12), m.at(lean=-7):
        finds.money_bag(m, "10", 0.26)
    for x, y, z, turn, w, deep, h, seed in (
        (0.26, -1.98, 0, 16, 0.42, 0.3, 0.23, 0),
        (0.7, -2.07, 0, -7, 0.36, 0.2, 0.12, 1),
        (0.17, -2.0, 0.232, -12, 0.24, 0.18, 0.12, 5),
        (1.62, -1.92, 0, -16, 0.56, 0.4, 0.27, 3),
        (1.13, -2.06, 0, 24, 0.27, 0.2, 0.16, 4),
    ):
        with m.at(x, y, z, turn=turn):
            finds.carton(m, w, deep, h, finds.CARDBOARD[seed % 3], seed)
    with m.at(1.52, -1.94, 0.272, turn=22):
        finds.carton(m, 0.27, 0.2, 0.12, finds.CARDBOARD[0], 6)
    with m.at(1.17, -1.68, turn=-24, scale=1.22):  # something in this one shines
        finds.carton(m, 0.32, 0.28, 0.24, finds.CARDBOARD[2], is_open=True)
        with m.at(z=0.02):
            m.box(0.29, 0.25, 0.1, "#8a3fd0", material="glow")
        for x, y, size, lean in ((-0.05, 0.03, 0.9, -14), (0.06, -0.02, 1.25, 9), (0.0, -0.07, 0.6, 30)):  # crystals
            with m.at(x, y, 0.1, lean=lean, scale=size):
                m.lathe(
                    [(0.034, 0), (0.042, 0.1), (0, 0.165)],
                    lambda face: mixed("#b06cf4", "#ecd0ff", 0.5 + 0.5 * face.normal.x),
                    sides=6,
                    smooth=False,
                    material="glow",
                )
        m.lamp(0, 0, 0.26, "#c078ff", strength=1.0, reach=0.6)
    for x, y, z, turn, color in (
        (2.36, -1.68, 0, 15, "#7a2430"),
        (2.3, -1.96, 0, 5, "#5f5a28"),
        (2.345, -1.83, 0.185, -4, "#8a3038"),
    ):
        with m.at(x, y, z, turn=turn):
            finds.sleeping_bag(m, 0.62, 0.115, color)
    with m.at(1.86, -1.56, 0.03, turn=20), m.at(tilt=18):  # leans on them
        r.pillow(m, 0.32, "#4a7a58", 0.12)
        finds.tassels(m, 0.32, 0.12, "#9a8a3a")
    with m.at(2.93, -1.5, scale=1.12):
        finds.old_barrel(m)
    with m.at(2.92, -1.98, 0, turn=20):
        finds.old_tire(m, 0.19)
    with m.at(2.84, -1.86, 0.27, turn=-8), m.at(tilt=62):  # leans on the barrel
        finds.old_tire(m, 0.165, 0.1)
    with m.at(0.86, -1.06, 0.004, turn=-16):
        s.open_book(m, "#2f6b46", 1.35)


def right_side(m):
    """A map on a table with two seats at it, a rocking horse, and pictures that nobody has hung up."""
    with m.at(z=LIFT), m.at(2.18, -0.84, turn=10):
        finds.rough_table(m, 1.06, 0.78)
        with m.at(-0.05, 0.05, f.TABLE + 0.0015, turn=-5):  # over the knots of the table
            finds.treasure_map(m, 0.78, 0.6)
        with m.at(0.2, 0.26, f.TABLE + 0.006, turn=18):
            finds.old_book(m, "#c8782a")
        with m.at(0.36, 0.31, f.TABLE + 0.002):
            finds.apple(m)
        with m.at(0.47, 0.27, f.TABLE):
            finds.soda(m, "#d9502e", "#f0a03a", "#3f8fd0")
        with m.at(-0.4, -0.23, f.TABLE):
            finds.soda(m, "#4fc4c8", "#e8e04a", "#5fc84a")
        for x, y, z, turn in ((-0.3, -0.13, 0.008, 22), (-0.24, -0.31, 0.0015, -8)):
            with m.at(x, y, f.TABLE + z, turn=turn):
                finds.pencil(m)
        with m.at(-0.66, -0.12):
            finds.tufted_stool(m, "treasureMap", turn=90)
        with m.at(-0.27, 0.58):
            leather_pouf(m)
            m.spot("treasureMap", z=f.SEAT, turn=0)
    with m.at(HORSE["x"], HORSE["y"], LIFT, turn=HORSE["turn"]):
        with m.piece("horse", 0, 0, finds.ROCKER):
            finds.rocking_horse(m)
        m.spot("rockingHorse", 0, 0, 0.475)
    with m.at(3.0, 0.54, LIFT, turn=-50):
        finds.stone_fish(m)
    for y, z, w, h, lean, kind in ((0.98, 0.41, 0.44, 0.6, -15, "hills"), (0.84, 0.34, 0.4, 0.5, -21, "fruit")):
        with (
            m.at(
                W / 2 - 0.05 - 0.42 * math.sin(math.radians(-lean)) * (1.5 if kind == "fruit" else 1),
                y,
                LIFT + z,
                turn=-90 - 6 * (kind == "fruit"),
            ),
            m.at(tilt=lean),
        ):
            if kind == "hills":
                s.picture(m, w, h, "blocks", "#b08430", ("#c9a0a0", "#8a6a80"), s.mountains)
            else:
                s.picture(m, w, h, "plain", "#6a4334", ("#4a3a72", "#2f2650"), still_life)
    with m.at(W / 2, 1.28, 1.14, turn=-90):
        s.picture(m, 0.36, 0.5, "oval", "#b98a2e", ("#2f4a78", "#2f4a78"), s.boat_in_oval)
    with m.at(W / 2, -0.62, 1.02, turn=-90):
        with m.at(0, -0.12):
            beam(m, 0.8, 0.24, 0.04, "#7d5c3a", seed=9, sides=("top", "front"))
        for x in (-0.3, 0.3):
            with m.at(x, -0.06, -0.13):
                m.box(0.04, 0.12, 0.13, "#5b4028", top=(1, 1.7), bevel=0.005)
        with m.at(-0.24, -0.12, 0.04, turn=8):
            finds.carton(m, 0.26, 0.18, 0.17, finds.CARDBOARD[1], 2)
        with m.at(0.02, -0.12, 0.04):
            s.pile(m, ("#8a4a3a", "#d9b45a", "#3f5f7a"), 4)
        with m.at(0.26, -0.12, 0.04, turn=-15):
            finds.helmet(m, "#6a7a3a")
    with m.at(3.01, -1.08, LIFT, turn=-24):
        finds.anvil(m)


def still_life(m, w, h):
    """Fruit on a table in the dusk."""
    m.slab([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -h * 0.2), (-w / 2, -h * 0.1)], 0.002, "#8a6a9a")
    for x, z, size, color in (
        (-0.1, -0.05, 0.13, "#7fae4e"),
        (0.12, -0.1, 0.12, "#c8504a"),
        (0.02, -0.17, 0.1, "#e0a03a"),
        (0.24, -0.16, 0.07, "#7a4aa0"),
        (0.3, -0.08, 0.07, "#8f5ab4"),
    ):
        with m.at(x * w, -0.006, z * h):
            m.ball(size * w * 1.3, color, scale=(1, 0.15, 1), sides=12)
    m.tube([(-0.1 * w, -0.012, 0.07 * h), (-0.06 * w, -0.012, 0.16 * h)], 0.006, "#4a3a2a", sides=5)


def leather_pouf(m):
    """A low round seat of brown leather with buttons."""
    color = "#8a5648"
    dark, light = mixed(color, "#1c0c08", 0.4), mixed(color, "#ffd0b0", 0.2)
    m.lathe(
        [(0.12, 0), (0.15, 0.02), (0.155, f.SEAT * 0.5), (0.145, f.SEAT - 0.025), (0.115, f.SEAT - 0.004), (0, f.SEAT)],
        lambda at: mixed(dark, light, 0.2 + 4.5 * at.z),
        sides=26,
        blend=True,
    )
    for k in range(9):
        c, q = math.cos(math.tau * k / 9), math.sin(math.tau * k / 9)
        m.tube(
            [
                (0.151 * c, 0.151 * q, 0.02),
                (0.157 * c, 0.157 * q, 0.07),
                (0.146 * c, 0.146 * q, f.SEAT - 0.024),
                (0.115 * c, 0.115 * q, f.SEAT - 0.002),
            ],
            0.0035,
            dark,
            sides=4,
        )
        with m.at(0.15 * math.cos(math.tau * (k + 0.5) / 9), 0.15 * math.sin(math.tau * (k + 0.5) / 9), 0.085):
            m.ball(0.011, dark, sides=6)


def ways(m):
    """Up the stair from behind the tree, over the pale floor and down its steps, and along the rug."""
    around = [
        (TREE[0] + 0.41 * math.cos(math.radians(a)), TREE[1] + 0.41 * math.sin(math.radians(a)), LIFT - 0.105 * (178 - a) / 20)
        for a in (-22, 18, 58, 98, 138, 178)
    ]
    m.aisle(
        *around,
        (1.72, 1.4, LIFT),
        (1.4, 0.88, LIFT),
        (0.96, 0.49, LIFT),
        (0.6, 0.2),
        (0.34, 0.22),
        (-0.2, 0.33),
        (-0.95, 0.35),
        (-1.44, 0.35),
        (-2.12, 0.36),
    )
    m.way_to("skiLodge", TREE[0] - 0.12, TREE[1] - 0.3, 0.42)
    for name, x in (("findsa", -0.55), ("findsb", 0.18)):  # up the step
        m.side_way(name, (x, 0.52, 0.03), (x, 0.8, LIFT))
    m.side_way("map", (1.55, 0.5, LIFT), (1.5, 0.0, LIFT), (1.38, -0.32, LIFT), (1.24, -0.72, LIFT))
    m.side_way("horse", (1.55, 0.5, LIFT), (2.34, 0.48, LIFT))
    m.side_way("rug", (-1.44, 0.2), (-1.42, -0.42), (-2.06, -0.4))
    m.side_way("talk", (0.55, 0.05), (0.62, -0.3))
    m.side_way("sofa", (0.55, 0.04), (0.22, -0.5), (-0.2, -0.68), (-0.5, -0.98))


def build(m):
    with m.toned(dusk):
        shell(m)
        ground(m)
        with m.at(*TREE):
            tree(m)
        bay(m)
        on_the_deck(m)
        left_side(m)
        games(m)
        in_front(m)
        right_side(m)
    ways(m)
    with m.at(0.8, -0.6, turn=60):
        d.chat(m)
