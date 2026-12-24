"""A log cabin: a stone path, a sunken wooden floor with a fireplace, armchairs and game tables, and a stair round a tree."""

import itertools
import math

import decor as d
import furniture as f
import gear as g
import rough as r
from furniture import D, H, W
from lib import curve
from rough import log, mixed, trunk

LOG, BEAM, DOOR_LOG = "#cf9c68", "#966b45", "#925f41"
LOG_DARK, TRIM = "#75543a", "#6b4630"
CREAM, PLANKS = "#fdeab0", ("#ffdc92", "#fcd78c", "#ffdf9a")
PAVING = ("#cdbf9f", "#c9b996", "#d2c3a6")
BOARDS = ("#e2cb98", "#dcc28c", "#e8d3a4", "#d8bf90")
BARK = "#a87850"
LEAF_DARK, LEAF = "#1f5a2c", "#4aa052"
ROCKS, MORTAR = ("#bab6af", "#aaa6a0", "#c6c2b9", "#9e9b96"), "#75736e"

LOW = 0.1
"""How far the wooden floor lies below the stone one. That one is raised by this, as the game takes 0 for the lowest floor."""
PIT = {"left": -0.5, "right": W / 2, "front": -D / 2, "back": 1.02}
"""The wooden floor."""
HEARTH = {"x": 2.85, "y": -0.55, "z": -LOW, "turn": -62}
MOOSE = {"x": W / 2 - 0.26, "y": 0.31, "z": 1.64, "turn": -66, "scale": 1.18}
"""Where they are, for what they wear at Christmas too."""


def shone_on(color, x, y):
    """The color of the wooden floor there, in the light of the fire and the lamps."""
    for lamp_x, lamp_y, reach, share in ((2.2, -0.9, 1.3, 1), (0.42, 0.8, 0.65, 0.8), (2.9, -1.4, 0.65, 0.8), (0.72, -1.85, 0.5, 0.4)):
        far = math.hypot(x - lamp_x, y - lamp_y) / reach
        if far < 1:
            color = mixed(color, "#ffc566", share * (1 - far) ** 1.3)
    return color


def ground(m):
    """Stone at the way in and along the back, with the wooden floor lower down between them."""
    left, front, back = PIT["left"], PIT["front"], PIT["back"]
    for x1, x2, y1, y2 in ((-W / 2, left - 0.1, front, D / 2), (left - 0.1, W / 2, back + 0.1, D / 2)):
        across, along = round((x2 - x1) / 0.18), round((y2 - y1) / 0.18)
        rows = [[(x1 + (x2 - x1) * i / across, y1 + (y2 - y1) * k / along, 0) for i in range(across + 1)] for k in range(along + 1)]
        m.sheet(rows, lambda at: mixed("#d2c3a5", "#eee0c6", 2.2 * r.patchy(at.x, at.y, 0.7) - 0.6), blend=True)
    for i, (x, y, w, h, count) in enumerate(
        (
            (-2.3, 1.74, 0.5, 0.3, 4),
            (-1.75, 0.98, 0.62, 0.46, 6),
            (-0.95, 0.86, 0.5, 0.34, 4),
            (-1.62, 0.16, 0.72, 0.4, 6),
            (-0.98, -0.42, 0.42, 0.3, 3),
            (-1.42, -0.86, 0.66, 0.46, 6),
            (-0.96, -1.5, 0.44, 0.5, 5),
            (-1.7, -1.62, 0.3, 0.24, 2),
            (-2.3, 0.05, 0.26, 0.2, 2),
            (0.35, 1.36, 0.5, 0.22, 3),
            (1.2, 1.5, 0.52, 0.36, 5),
            (1.62, 1.24, 0.3, 0.18, 2),
            (2.92, 1.34, 0.3, 0.3, 3),
        )
    ):
        with m.at(x, y, 0.001):
            r.paving(m, w, h, count, PAVING, seed=i + 3)
    with m.at(z=-LOW):
        r.boards(m, left, W / 2, front, back, BOARDS, seed=4, paint=shone_on)
    # A step of dark wood all along the edge of the stone, but for the way down.
    for x1, x2, y1, y2 in (
        (left - 0.1, 1.36, back, back + 0.1),
        (2.12, W / 2, back, back + 0.1),
        (left - 0.1, left, 0.12, back + 0.1),
        (left - 0.1, left, front, -0.74),
    ):
        with m.at((x1 + x2) / 2, (y1 + y2) / 2, -LOW - 0.01):
            m.box(x2 - x1, y2 - y1, LOW + 0.035, TRIM, bevel=0.012)
    for k in range(4):  # a ramp of planks
        ends = [(-0.605 + 0.35 * share, 0.008 - LOW * share) for share in ((k + 0.03) / 4, (k + 0.97) / 4)]
        corners = [(*ends[0], -0.74), (*ends[1], -0.74), (*ends[1], 0.12), (*ends[0], 0.12)]
        m.loft([[(x, y, z - drop) for x, z, y in corners] for drop in (0.05, 0)], ("#c79a62", "#b98a54")[k % 2])
    for z, y, deep in ((-LOW, back - 0.03, 0.2), (-LOW, back + 0.05, 0.12)):  # a wide step at the back
        with m.at(1.74, y, z):
            m.box(0.76, deep, LOW / 2 if deep == 0.2 else LOW + 0.004, ("#a97c4c", TRIM)[deep != 0.2], bevel=0.008)
    with m.at(W / 2 + 0.06, (front + back) / 2, -0.2):  # the foot of the right wall
        m.box(0.12, back - front, 0.2, TRIM)
    with m.at(0, front + 0.02, -0.2):
        m.box(W + 0.26, 0.08, 0.2, TRIM)


def panels(m, x1, x2, h=0.52):
    """Upright planks along the foot of a wall that faces -Y, from x1 to x2, below a rail."""
    count = max(1, round((x2 - x1) / 0.17))
    at = [x1 + (x2 - x1) * k / count for k in range(count + 1)]
    for i, (a, b) in enumerate(itertools.pairwise(at)):
        m.sheet([[(x, -0.02, z) for x in (a + 0.004, b - 0.004)] for z in (0, h)], PLANKS[i * 2 % 3])
        m.sheet([[(x, -0.02, z) for x in (b - 0.004, b + 0.004)] for z in (0, h)], "#a87c45")
    with m.at((x1 + x2) / 2, -0.03):
        m.box(x2 - x1, 0.05, 0.08, TRIM, bevel=0.01)
        with m.at(z=0.08):
            m.box(x2 - x1, 0.035, 0.014, "#a87c45")
        with m.at(z=h):
            m.box(x2 - x1, 0.06, 0.06, "#a9764a", bevel=0.014)
            with m.at(0, -0.016, 0.06):
                m.box(x2 - x1, 0.045, 0.014, LOG)


def door_logs(m, w, h, seed, roof=None):
    """Thick logs around a door in a wall that faces -Y, with a small roof over it if that has a color, and a step."""
    for s in (-1, 1):
        with m.at(s * (w / 2 + 0.09), -0.06):
            trunk(m, h + 0.12, 0.075, DOOR_LOG, seed=seed + s, knots=1, lines=3)
    with m.at(0, -0.07, h + 0.09):
        log(m, w + 0.46, 0.072, DOOR_LOG, seed=seed + 2, knots=1, lines=3)
        if roof:
            with m.at(0, -0.06, 0.05):
                m.box(w + 0.14, 0.2, 0.05, mixed(roof, "#000000", 0.25), bevel=0.01)
                with m.at(z=0.045):
                    m.box(w + 0.16, 0.22, 0.09, roof, top=(0.9, 0.45), bevel=0.012)
    with m.at(0, -0.14):
        m.box(w + 0.16, 0.22, 0.012, "#c9a873")


def drum(m, turn):
    """A round seat like a drum, at a game."""
    high = f.SEAT - 0.012
    m.lathe([(0.118, 0), (0.142, 0.018), (0.142, high - 0.03)], "#8a3c18", sides=22)
    for z, thick in ((high - 0.036, 0.026), (0.012, 0.016)):  # its hoops
        with m.at(z=z):
            m.lathe([(0.138, 0), (0.15, thick * 0.3), (0.15, thick * 0.75), (0.13, thick)], "#cf7f42", sides=22, open_ends=(True, True))
    with m.at(z=high - 0.03):
        m.lathe([(0.134, 0), (0.13, 0.022), (0.1, 0.028), (0, 0.03)], "#c0581f", sides=22)
        with m.at(z=0.026):
            m.cyl(0.02, 0.01, "#7a3416", top=0.014, sides=6)
    m.spot("game", z=f.SEAT, turn=turn)


def hearth(m):
    """A fireplace of big rough stones, facing -Y, with a log for its mantel and cones on that."""
    with m.at(0, -0.36):
        m.box(1.25, 0.42, 0.05, "#6f7277", bevel=0.012)
    for x, y, w, deep in ((0, -0.545, 1.25, 0.05), (-0.6, -0.36, 0.05, 0.42), (0.6, -0.36, 0.05, 0.42)):
        with m.at(x, y):
            m.box(w, deep, 0.075, "#a3a39c", bevel=0.012)
    front = [(-0.57 + 0.38 * i, y) for y in (-0.51, -0.36, -0.21) for i in range(4)]
    m.sheet(
        [[(x, y, 0.0515) for x, _ in front[k : k + 4]] for k, y in ((0, -0.51), (4, -0.36), (8, -0.21))],
        lambda at: mixed("#6f7277", "#d98a4a", 0.7 if abs(at.x) < 0.3 and at.y > -0.4 else 0.1),
        blend=True,
    )
    with m.at(0, -0.02):  # ashes
        m.box(0.5, 0.3, 0.052, "#5a4c46")
    # The opening, with the light of the fire on its walls.
    arch = [
        (-0.24, 0.05),
        *((0.24 * math.cos(a), 0.4 + 0.22 * math.sin(a)) for a in (math.pi * (1 - k / 12) for k in range(13))),
        (0.24, 0.05),
    ]
    corners = [(-0.5, 0.05), *(_on_square(math.pi * (1 - k / 12)) for k in range(13)), (0.5, 0.05)]
    m.sheet([[(x, -0.2, z) for x, z in arch], [(x, -0.2, z) for x, z in corners]], MORTAR)
    m.sheet(
        [[(x * share, y, z) for x, z in arch] for y, share in ((0.12, 0.86), (-0.05, 0.95), (-0.2, 1))],
        lambda at: mixed("#c0662e", "#3a1e18", (at.z - 0.05) / 0.6 + 0.9 * abs(at.y - 0.12)),
        material="glow",
        blend=True,
    )
    with m.at(0, 0.12):
        m.slab(
            [(x * 0.86, z) for x, z in arch[::-1]],
            0.01,
            lambda at: mixed("#ee8a38", "#5a2a1c", (at.z - 0.05) / 0.5),
            material="glow",
            blend=True,
        )
    for s in (-1, 1):
        with m.at(s * 0.372, 0.002):
            m.box(0.256, 0.4, 0.86, MORTAR)
        with m.at(z=0):
            outline = [(s * 0.375 - 0.125, 0.05), (s * 0.375 + 0.125, 0.05), (s * 0.375 + 0.125, 0.42), (s * 0.375 - 0.125, 0.42)]
            with m.at(0, -0.2):
                r.masonry(m, outline, 2, ROCKS, seed=5 + s, depth=0.065)
    with m.at(0, 0.002, 0.64):
        m.box(1.0, 0.398, 0.22, MORTAR)
    with m.at(0, -0.2):
        for k in range(7):  # around the arch
            a, b = (math.pi * (k + share) / 7 for share in (0.05, 0.95))
            out = 0.49 if k in (0, 6) else 0.43 + 0.03 * math.sin(k * 2.3)
            corners = [(0.245, a), (out, a), (out * 1.02, (a + b) / 2), (out, b), (0.245, b), (0.25, (a + b) / 2)]
            r.stone(m, [(q * math.cos(t), 0.4 + q * 0.94 * math.sin(t)) for q, t in corners], 0.075, ROCKS[k * 3 % 4])
        for s in (-1, 1):
            r.stone(m, [(s * 0.37, 0.72), (s * 0.47, 0.6), (s * 0.5, 0.72), (s * 0.46, 0.84), (s * 0.34, 0.83)][::s], 0.05, ROCKS[s])
    # The chimney leans back into the wall, and gets narrower.
    ends = ((0.44, -0.17, 0.86), (0.28, 0.05, H + LOW))
    m.loft([[(x * w, y, z) for x, y in ((-1, front), (1, front), (1, 0.25), (-1, 0.25))] for w, front, z in ends], MORTAR)
    with m.at(0, -0.165, 0.88, tilt=-11.5):
        r.masonry(m, [(-0.43, 0), (0.43, 0), (0.29, 1.12), (-0.29, 1.12)], 6, ROCKS, seed=11, depth=0.055, gap=0.022)
    with m.at(z=H + LOW - 0.004, tilt=-90):  # on top of it
        r.masonry(m, [(-0.29, 0.03), (0.29, 0.03), (0.29, 0.26), (-0.29, 0.26)], 1, ROCKS, seed=3, depth=0.06)
    # The sides that are seen from the front of the room.
    with m.at(0.498, turn=90):
        r.masonry(m, [(-0.2, 0.05), (0.2, 0.05), (0.2, 0.84), (-0.2, 0.84)], 4, ROCKS, seed=21, depth=0.055)
    with m.at(0.43, 0, 0.88, turn=90), m.at(tilt=-8.3):
        r.masonry(m, [(-0.16, 0), (0.25, 0), (0.25, 1.1), (0.06, 1.1)], 5, ROCKS, seed=31, depth=0.045, gap=0.022)
    with m.at(-0.498, turn=-90):  # as far as the wall
        r.masonry(m, [(-0.63, 0.05), (0.2, 0.05), (0.2, 0.84), (-0.63, 0.84)], 4, ROCKS, seed=41, depth=0.055)
    with m.at(-0.43, 0, 0.88, turn=-90), m.at(tilt=-8.3):
        r.masonry(m, [(-0.25, 0), (0.16, 0), (-0.06, 1.1), (-0.25, 1.1)], 5, ROCKS, seed=51, depth=0.045, gap=0.022)
    for x, y, turn, lean in ((0, -0.12, 0, 4), (-0.03, -0.16, 24, 14), (0.03, -0.15, -28, 16)):
        with m.at(x, y, 0.09, turn=turn, tilt=0, lean=lean):
            log(m, 0.36, 0.034, "#5a3a26", seed=turn, knots=0, lines=2, ends=False)
            for s in (-1, 1):
                with m.at(s * 0.18, lean=s * 90):
                    m.cyl(0.03, 0.004, "#ff7a2a", sides=8, material="glow")
    with m.at(0, -0.15, 0.12):
        r.flame(m, 0.34)
    with m.at(0, -0.2, 0.92):
        log(m, 1.34, 0.1, "#7d5638", seed=8, knots=2, lines=5)
        for x, size, turn in ((-0.42, 0.13, 0), (-0.3, 0.17, 40), (-0.17, 0.12, 80), (0.3, 0.16, 10), (0.42, 0.12, 60)):
            with m.at(x, -0.035, 0.085, turn=turn, lean=9 - turn / 5):
                r.pine_cone(m, size)


def _on_square(a, wide=0.5, low=0.4, high=0.46):
    """Where a ray from the middle of the arch meets the front of the fireplace."""
    share = min(wide / max(abs(math.cos(a)), 1e-6), high / max(math.sin(a), 1e-6))
    return share * math.cos(a), low + share * math.sin(a)


def prize_fish(m):
    """Large and red on a purple board, facing right."""
    for size, y, shade in ((0.62, 0, "#4a3168"), (0.585, -0.018, "#7a5a9a"), (0.53, -0.024, "#5c3f7a")):
        edge = [(size * math.cos(a), size * 0.52 * math.sin(a)) for a in (math.tau * k / 36 for k in range(36))]
        with m.at(0, y):
            m.slab(edge, 0.03, shade)
    with m.at(0, -0.07):
        m.ball(0.34, lambda at: mixed("#b8402c", "#e0654a", 0.75 + at.z * 3), scale=(1.12, 0.28, 0.56), sides=22, blend=True)
        with m.at(0.05, -0.03, -0.05):
            m.ball(0.26, "#ee8660", scale=(1.1, 0.28, 0.42), sides=16)
        fins = (
            [
                (-0.58, 0.18),
                (-0.5, 0.05),
                (-0.54, 0.0),
                (-0.48, -0.03),
                (-0.56, -0.17),
                (-0.42, -0.1),
                (-0.33, -0.03),
                (-0.33, 0.05),
                (-0.42, 0.12),
            ],
            [
                (-0.18, 0.14),
                (0.16, 0.15),
                (0.12, 0.23),
                (0.06, 0.22),
                (0.03, 0.3),
                (-0.04, 0.24),
                (-0.1, 0.31),
                (-0.13, 0.24),
                (-0.2, 0.25),
            ],
            [(-0.02, -0.17), (0.1, -0.17), (0.05, -0.24), (-0.02, -0.29)],
        )
        for fin in fins:
            m.slab(fin, 0.03, "#b8402c", back_face=True)
        with m.at(0.02, -0.112, -0.05):
            fin = [
                (0.07, -0.02),
                (0.06, 0.04),
                (-0.02, 0.05),
                (-0.13, 0.05),
                (-0.09, 0.015),
                (-0.14, -0.015),
                (-0.08, -0.03),
                (-0.1, -0.07),
                (0.0, -0.05),
            ]
            m.slab(fin, 0.02, "#a03424", back_face=True)
        m.tube([(0.16 - 0.03 * math.sin(math.pi * k / 6), -0.1, 0.12 - 0.24 * k / 6) for k in range(7)], 0.006, "#a03424", sides=5)
        for x, z in ((-0.14, 0.06), (-0.2, 0.0), (-0.06, 0.1), (-0.13, -0.03)):  # scales
            m.tube(
                [(x + 0.03 * math.cos(a), -0.092 + abs(x + 0.1) * 0.05, z + 0.03 * math.sin(a)) for a in (2.0, 2.6, 3.2, 3.8, 4.4)],
                0.004,
                "#a03424",
                sides=4,
            )
        with m.at(0.23, -0.075, 0.055):
            m.ball(0.062, "#ffffff", scale=(1, 0.5, 1), sides=12)
            with m.at(0.012, -0.03):
                m.ball(0.026, "#1c1416", scale=(1, 0.5, 1), sides=8)
        for z in (-0.045, 0.005):
            with m.at(0.375, 0, z):
                m.ball(0.04, "#e8765a", scale=(1.1, 1, 0.65), sides=9)


def fish_sign(m):
    """A board with a golden fish, hanging a little askew from a knob: this way to the fishing hole."""
    m.tube([(-0.2, -0.03, 0.08), (0, -0.02, 0.2), (0.2, -0.03, 0.1)], 0.007, "#cfae70", sides=5)
    with m.at(0, -0.03, 0.2):
        m.ball(0.026, "#c9a873", sides=8)
    gold, dark = "#eda62a", "#a8661a"
    with m.at(lean=-3):
        with m.at(0, -0.03, -0.11):
            m.box(0.52, 0.03, 0.22, "#a08a62", bevel=0.008)
            with m.at(0, -0.008, 0.012):
                m.box(0.49, 0.03, 0.196, "#efe0b8")
        with m.at(0, -0.056, -0.005):
            for grow, y, shade in ((1.12, 0.002, dark), (1, 0, gold)):
                body = [(0.02 + 0.115 * grow * math.cos(a), 0.05 * grow * math.sin(a)) for a in (math.tau * k / 16 for k in range(16))]
                tail = [
                    (-0.08, -0.012 * grow),
                    (-0.08, 0.012 * grow),
                    (-0.165 * grow, 0.06 * grow),
                    (-0.14, 0.0),
                    (-0.165 * grow, -0.06 * grow),
                ]
                fin = [(0.05, 0.035), (0.0, 0.082 * grow), (-0.045, 0.035)]
                for part in (body, tail, fin):
                    with m.at(0, y):
                        m.slab(part, 0.01, shade)
            with m.at(0.085, -0.004, 0.012):
                m.ball(0.013, "#ffffff", scale=(1, 0.5, 1), sides=6)
                with m.at(0.003, -0.005):
                    m.ball(0.006, "#1c1416", sides=6)


def tree_stair(m, count=12, reach=0.58):
    """Steps that wind up round a tree, from its left past its front and its back to the attic, with rails along them."""
    bark = lambda at: mixed(BARK, "#7a5232", 0.5 + 0.9 * math.sin(math.atan2(at.y, at.x) * 9 + at.z * 1.5) * math.sin(at.z * 4 + at.x * 9))  # noqa: E731
    m.loft(
        [
            [
                (x + size * (1 + 0.07 * math.sin(5 * a + z)) * math.cos(a), size * (1 + 0.07 * math.sin(5 * a + z)) * math.sin(a), z)
                for a in (math.tau * k / 24 for k in range(24))
            ]
            for x, size, z in (
                (0, 0.36, 0),
                (0, 0.29, 0.08),
                (0.01, 0.24, 0.2),
                (0.015, 0.21, 0.5),
                (0.02, 0.2, 0.9),
                (0, 0.2, 1.2),
                (-0.02, 0.21, 1.5),
                (0, 0.25, H + 0.05),
                (0, 0.29, H + 0.25),
            )
        ],
        bark,
        smooth=True,
        blend=True,
    )
    for a in (205, 240, 275, 318, 350):  # roots
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        for size, part in ((0.055, [(0.18, 0.13), (0.3, 0.03), (0.42, -0.02)]), (0.04, [(0.2, 0.07), (0.35, 0.0)])):
            m.tube([(out * c + 0.05 * s * (out - 0.18), out * s, z) for out, z in part], size, BARK, sides=8)
    with m.at(0.02, -0.2, 0.72, tilt=90):  # a knot where a bough was
        r.cut_end(m, 0.06, "#c49a6a")

    def beside(a, out, up):
        return out * math.cos(math.radians(a)), out * math.sin(math.radians(a)), (((a - 190) / 29) + 1) * H / (count + 0.5) + up

    for i in range(count):
        a = 190 + i * 29
        with m.at(z=(i + 1) * H / (count + 0.5), turn=a):
            edge = [(0.12, -0.07), (reach - 0.03, -0.17), (reach, -0.15), (reach, 0.15), (reach - 0.03, 0.17), (0.12, 0.07)]
            m.loft([[(x, y, h) for x, y in edge] for h in (-0.055, -0.012)], "#8a5f38")
            m.loft([[(x + 0.01 * (x > 0.2), y * 1.04, h) for x, y in edge] for h in (-0.012, 0.006)], ("#d3a868", "#c79a5a")[i % 2])
            for y in (-0.05, 0.05):
                m.sheet(
                    [
                        [(0.2, y - 0.002, 0.0075), (0.54, y * 1.5 - 0.002, 0.0075)],
                        [(0.2, y + 0.002, 0.0075), (0.54, y * 1.5 + 0.002, 0.0075)],
                    ],
                    "#93683a",
                )
        if i % 2 == 0:
            m.tube([beside(a, reach - 0.02, -0.02), beside(a, reach - 0.02, 0.31)], 0.026, LOG_DARK, sides=8)
    turns = [183 + (count - 0.6) * 29 * k / 30 for k in range(31)]
    m.tube([beside(a, reach - 0.02, 0.31) for a in turns], 0.036, LOG_DARK, sides=10)
    m.tube([beside(a, reach + 0.015, -0.05) for a in turns], 0.036, mixed(LOG_DARK, "#2a1a10", 0.25), sides=10)
    with m.at(*beside(183, reach - 0.02, 0.31)):
        m.ball(0.05, LOG_DARK, sides=10)
    # Two boughs that lean out over the steps.
    m.tube([(0.05, -0.1, 1.3), (0.12, -0.24, 1.5), (0.22, -0.34, 1.75)], 0.045, BARK, sides=8)
    m.tube([(-0.08, 0, 1.35), (-0.24, -0.08, 1.55), (-0.44, -0.12, 1.9)], 0.05, BARK, sides=8)
    for i, (x, y, z, size) in enumerate(
        (
            (-0.56, -0.14, 1.98, 0.27),
            (-0.3, -0.28, 2.08, 0.3),
            (-0.02, -0.22, 2.24, 0.32),
            (0.28, -0.32, 2.08, 0.28),
            (0.46, -0.2, 1.86, 0.2),
            (-0.5, 0.1, 2.2, 0.26),
            (0.2, 0.05, 2.22, 0.26),
        )
    ):
        with m.at(x, y, z):
            r.leafy(m, size * 2.3, size * 1.7, size * 1.65, LEAF_DARK, LEAF, seed=i, puffs=30, size=0.23)


def banister(m, start, end, seed=0):
    """A thick log on short posts, with a thinner one along the floor, from one point to another."""
    (x1, y1), (x2, y2) = start, end
    length = math.hypot(x2 - x1, y2 - y1)
    with m.at((x1 + x2) / 2, (y1 + y2) / 2, turn=math.degrees(math.atan2(y2 - y1, x2 - x1))):
        with m.at(z=0.27):
            log(m, length + 0.12, 0.064, LOG_DARK, seed=seed, knots=max(1, round(length)), lines=3)
        with m.at(z=0.05):
            log(m, length, 0.045, TRIM, seed=seed + 1, knots=0, lines=2, ends=False)
        count = max(2, round(length / 0.26) + 1)
        for k in range(count):
            with m.at(-length / 2 + 0.05 + (length - 0.1) * k / (count - 1)):
                m.cyl(0.036, 0.24, mixed(LOG_DARK, LOG, 0.25 * (k % 2)), sides=10)


def runner(m, w, deep):
    """A red rug with stripes and fringes, lying along X."""
    m.box(w, deep, 0.006, "#a8343c")
    with m.at(z=0.0075):
        for k in (-1, 0, 1):
            with m.at(k * w * 0.32):
                f.flat(m, 0.035, deep, "#7c222c")
        for s in (-1, 1):
            with m.at(0, s * (deep / 2 - 0.035)):
                f.flat(m, w, 0.018, "#c9803a")
    for k in range(12):
        with m.at(w / 2 + 0.018, deep * ((k + 0.5) / 12 - 0.5), turn=20 * math.sin(k * 5)):
            m.box(0.045, 0.014, 0.006, "#8f2c34")


def round_desk(m, inner=0.42, outer=0.86):
    """A desk that curves around whoever sits at the origin, from the right to the front, with drawers below."""
    turns = [math.radians(a) for a in range(-112, 29, 7)]

    def arc(out, z):
        return [(out * math.cos(a), out * math.sin(a), z) for a in turns]

    top = f.TABLE + 0.05
    for low, high, grow, shade in ((-0.05, -0.012, 0.012, "#8f6236"), (-0.012, 0, 0, "#d0a466")):
        m.loft([[*arc(outer + grow, top + z), *arc(inner - grow, top + z)[::-1]] for z in (low, high)], shade)
    grain = [(0.5, -100, -40), (0.57, -60, 10), (0.66, -108, -50), (0.71, -30, 26), (0.79, -90, -10)]
    for out, start, end in grain:
        line = [(out + 0.008 * math.sin(k), math.radians(start + (end - start) * k / 10)) for k in range(11)]
        m.sheet([[((q + s) * math.cos(a), (q + s) * math.sin(a), top + 0.0015) for q, a in line] for s in (0.002, -0.002)], "#b2844a")
    m.sheet([arc(outer - 0.05, 0), arc(outer - 0.05, top - 0.045)], "#8a5f34")
    m.sheet([arc(outer - 0.035, 0), arc(outer - 0.035, 0.05), arc(outer - 0.05, 0.055)], TRIM)
    m.sheet([arc(inner + 0.05, top - 0.045), arc(inner + 0.05, 0)], "#6e4a28")
    for a in (turns[0], turns[-1]):  # its ends
        with m.at((inner + outer) / 2 * math.cos(a), (inner + outer) / 2 * math.sin(a), turn=math.degrees(a)):
            m.box(outer - inner - 0.1, 0.03, top - 0.045, "#7a5430")
    for a in (-96, -68, -40, -12, 14):
        with m.at((outer - 0.045) * math.cos(math.radians(a)), (outer - 0.045) * math.sin(math.radians(a)), turn=a + 90):
            for z, high in ((0.065, 0.13), (0.205, 0.085)):
                with m.at(z=z):
                    m.box(0.29, 0.02, high, "#6e4a28")
                    with m.at(0, -0.008, 0.008):
                        m.box(0.274, 0.02, high - 0.016, "#a8763f", bevel=0.006)
                    with m.at(0, -0.024, high / 2):
                        m.box(0.06, 0.012, 0.016, f.GOLD)
    return top


def cuckoo_clock(m):
    """A little wooden house on a wall facing -Y. The bird and the pendulum are in src/render/roomParts.ts."""
    body, dark = "#a9764a", "#5a3c26"
    with m.at(z=-0.16):
        m.box(0.29, 0.13, 0.34, body)
        for k in range(1, 4):
            with m.at(z=0.085 * k):
                m.box(0.292, 0.132, 0.006, dark)
        with m.at(z=-0.02):
            m.box(0.33, 0.16, 0.03, dark, bevel=0.008)
        for s in (-1, 1):
            with m.at(s * 0.142, -0.062):
                m.cyl(0.02, 0.36, LOG, sides=8)
    for s in (-1, 1):
        with m.at(s * 0.11, -0.03, 0.225, lean=s * 38):
            m.box(0.32, 0.25, 0.03, dark, bevel=0.008)
            for k in range(4):  # shingles
                for j in range(4):
                    with m.at(s * (-0.11 + k * 0.075), -0.094 + j * 0.062, 0.028, lean=s * 5):
                        m.box(0.082, 0.056, 0.012, ("#7a5232", "#6b4630", "#855c3a")[(j + 2 * k) % 3])
    with m.at(0, -0.066, 0.17):
        m.slab([(-0.14, 0), (0.14, 0), (0, 0.11)], 0.05, body)
    with m.at(0, -0.066, 0.085):  # where the bird comes out
        m.box(0.115, 0.012, 0.13, dark)
        with m.at(0, -0.004, 0.01):
            m.box(0.09, 0.01, 0.108, "#2b1c12")
    with m.at(0, -0.04, -0.03):
        d.clock(m, 0.1, f.GOLD)
    for x, z in ((-0.08, -0.29), (0.08, -0.25)):
        m.tube([(x, -0.03, -0.16), (x, -0.03, z)], 0.006, f.GOLD, sides=4)
        with m.at(x, -0.03, z - 0.115):
            r.pine_cone(m, 0.12)


def four_table(m):
    """A round table with a standing board, whose discs are in src/render/held.ts: five columns of four, as in src/sim/fourInARow.ts."""
    green, dark = "#8a9a4a", "#5d6a30"
    for a in (45, 135, 225, 315):
        with m.at(turn=a):
            m.tube([(0.02, 0, 0.17), (0.07, 0, 0.12), (0.115, 0, 0.035), (0.16, 0, 0.018)], 0.024, TRIM, sides=8)
    m.cyl(0.05, f.TABLE - 0.13, TRIM, sides=10)
    with m.at(z=0.13):
        m.cyl(0.062, f.TABLE - 0.17, TRIM, top=0.075, sides=12)
    with m.at(z=f.TABLE - 0.05):
        m.lathe([(0.175, 0), (0.2, 0.012), (0.203, 0.034), (0.192, 0.047)], dark, sides=28)
        with m.at(z=0.044):
            m.lathe([(0.193, 0), (0.186, 0.006), (0, 0.006)], green, sides=28, smooth=False)
    with m.at(z=f.TABLE):
        yellow, shade = "#c9a24a", "#9c7a30"
        m.box(0.31, 0.036, 0.27, yellow)
        with m.at(z=0.262):
            m.box(0.316, 0.044, 0.016, shade)
        for x in (-0.151, 0.165):  # what holds it up
            with m.at(x, turn=90):
                m.slab([(-0.075, 0), (0.075, 0), (0.016, 0.17), (-0.016, 0.17)], 0.014, shade, back_face=True)
        for k in range(20):
            with m.at(-0.11 + (k % 5) * 0.055, -0.0185, 0.055 + (k // 5) * 0.055, tilt=90):
                m.cyl(0.021, 0.002, "#5a4524", sides=12)


def moose(m):
    """A friendly trophy head on a wall, facing -Y, with a patch on its nose."""
    fur, nose, horn, dark = "#94747a", "#a98c8f", "#d6c8a6", "#6e5258"
    with m.at(0, 0.22, 0.02, turn=-90 - MOOSE["turn"]):  # flat on the wall, while it looks into the room
        for size, y, shade in ((0.3, 0, TRIM), (0.27, -0.014, "#8f6540")):
            with m.at(0, y):
                m.ball(size, shade, scale=(0.95, 0.12, 1.15), sides=22)
    necks = [
        [(w * math.cos(a), y, z + w * 1.15 * math.sin(a)) for a in (math.tau * k / 16 for k in range(16))]
        for w, y, z in ((0.2, 0.22, -0.04), (0.185, 0.13, -0.03), (0.172, 0.04, -0.02), (0.155, -0.1, 0.0))
    ]
    m.loft(necks, fur, smooth=True)
    with m.at(0, -0.15, 0.01):
        m.ball(0.17, fur, scale=(0.95, 1.1, 1.2), sides=18)
    with m.at(0, -0.34, -0.09):
        m.ball(0.155, nose, scale=(1, 1.15, 0.82), sides=18)
        with m.at(0.06, -0.09, 0.103, turn=14, tilt=40):
            m.box(0.085, 0.075, 0.01, "#e0843a")
            for x, y in ((-0.045, 0.02), (-0.045, -0.02), (0.045, 0.0), (0.0, 0.04), (0.02, -0.04)):
                with m.at(x, y, 0.004):
                    m.box(0.022 if abs(x) > 0.03 else 0.007, 0.007 if abs(x) > 0.03 else 0.022, 0.009, "#7a3f18")
        for s in (-1, 1):
            with m.at(s * 0.06, -0.155, 0.025):
                m.ball(0.024, "#4a3036", scale=(1, 0.6, 1.2), sides=8)
        m.tube(
            [(0.12 * math.sin(a), -0.172 * math.cos(a) - 0.002, -0.045 + 0.03 * a * a) for a in (k * 0.28 - 1.12 for k in range(9))],
            0.006,
            dark,
            sides=5,
        )
    for s in (-1, 1):
        with m.at(s * 0.07, -0.29, 0.085):
            m.ball(0.046, "#ffffff", sides=20)
            with m.at(-0.006, -0.037):
                m.ball(0.022, "#1a1216", scale=(1, 0.5, 1), sides=14)
                with m.at(0.007, -0.01, 0.008):
                    m.ball(0.006, "#ffffff", sides=6)
            with m.at(tilt=-58):  # a lid over the top of it
                m.lathe(
                    [(0.051 * math.cos(a), 0.051 * math.sin(a)) for a in (math.pi * k / 12 for k in range(6))] + [(0, 0.051)], fur, sides=20
                )
        brow = [(s * (0.036 + 0.016 * k), -0.325 + 0.011 * k, 0.165 + 0.004 * k * (3.4 - k)) for k in range(6)]
        m.tube(brow, 0.011, dark, sides=8)
        with m.at(s * 0.17, -0.12, 0.09, lean=s * 68):
            m.ball(0.065, fur, scale=(0.62, 0.45, 1.45), sides=12)
            with m.at(0, -0.018, 0.01):
                m.ball(0.045, nose, scale=(0.55, 0.4, 1.4), sides=10)
        antler(m, s, horn)
    # Shaggy locks on its forehead, along its cheeks and under its chin.
    locks = [(x, -0.24 + 0.4 * abs(x), 0.2 - 0.3 * abs(x), x * 260, 32, 0.12) for x in (-0.1, -0.06, -0.02, 0.02, 0.06, 0.1)]
    locks += [(x, -0.19, 0.22, x * 330, 5, 0.11) for x in (-0.07, 0, 0.07)]
    locks += [(s * 0.155, -0.16 + 0.05 * k, -0.03 - 0.05 * k, s * 150, 0, 0.1) for s in (-1, 1) for k in range(3)]
    locks += [(x, -0.16, -0.17, 180 + x * 200, 0, 0.12) for x in (-0.07, 0, 0.07)]
    for i, (x, y, z, lean, tilt, long) in enumerate(locks):
        with m.at(x, y, z, lean=lean, tilt=tilt):
            m.lathe(
                [(0.012, -0.02), (0.034, 0.02), (0.022, long * 0.6), (0, long)], (dark, mixed(dark, fur, 0.4))[i % 2], sides=8, squash=0.7
            )


def antler(m, s, color):
    """A thick crescent that leaves the head sideways and curves up, with two short points. `s` is its side."""
    under = [(0.03, 0.1), (0.16, 0.08), (0.28, 0.13), (0.37, 0.27), (0.42, 0.44), (0.42, 0.58), (0.365, 0.69)]
    over = [(0.03, 0.21), (0.13, 0.26), (0.2, 0.35), (0.25, 0.46), (0.29, 0.57), (0.32, 0.65), (0.35, 0.695)]
    turns = [s * math.tau * k / 16 for k in range(16)]
    rings, inner = [], []
    for k, ((ax, _, az), (bx, _, bz)) in enumerate(zip(*(curve([(x, 0, z) for x, z in edge], 22) for edge in (under, over)))):
        x, z, thick = (ax + bx) / 2, (az + bz) / 2, 0.045 * (1 - 0.65 * k / 21)
        y = -0.13 - 0.4 * max(0, x - 0.12) ** 2
        rings.append([(s * (x + (ax - x) * math.cos(a)), y + thick * math.sin(a), z + (az - z) * math.cos(a)) for a in turns])
        inner.append((s * bx, y, bz))
    m.loft(rings, lambda at: mixed("#b8a47c", color, at.z * 3 - 0.1), smooth=True, blend=True)
    for k, lean in ((8, -20), (13, -34)):
        with m.at(*inner[k], lean=s * lean):
            m.lathe([(0.036, -0.03), (0.032, 0.01), (0.022, 0.04), (0.01, 0.058), (0, 0.062)], color, sides=12, squash=0.8)


def map_board(m):
    """A map of the island in a frame, under a red awning."""
    f.frame(m, 0.72, 0.62, TRIM, "#e4ecd8")
    with m.at(0, -0.046):
        coast = [
            (-0.27, 0.02),
            (-0.24, -0.09),
            (-0.14, -0.13),
            (-0.08, -0.2),
            (0.03, -0.17),
            (0.1, -0.22),
            (0.2, -0.15),
            (0.17, -0.05),
            (0.26, 0.02),
            (0.21, 0.13),
            (0.1, 0.12),
            (0.05, 0.21),
            (-0.06, 0.17),
            (-0.14, 0.21),
            (-0.23, 0.14),
        ]
        for size, y, shade in ((1.1, 0.002, "#cfdcc4"), (1, 0, "#a3c096"), (0.62, -0.002, "#b9d0a8")):
            with m.at(0.02 * (1 - size), y, 0.05 * (1 - size)):
                m.slab([(x * size, z * size) for x, z in coast], 0.01, shade)
        ink = "#5a6a58"
        for x, z, w in ((-0.27, -0.2, 0.12), (0.18, -0.22, 0.12), (0.22, 0.2, 0.1), (-0.12, 0.03, 0.1), (0.03, -0.06, 0.14)):
            line = [(x + w * k / 6, z + 0.009 * math.sin(k * 2.2)) for k in range(7)]
            m.sheet([[(px, -0.004, pz - 0.003) for px, pz in line], [(px, -0.004, pz + 0.003) for px, pz in line]], ink)
        for x, z in ((0.1, 0.05), (-0.17, 0.09)):
            with m.at(x, -0.003, z):
                for lean in (-45, 45):
                    with m.at(lean=lean), m.at(z=-0.025):
                        m.box(0.01, 0.003, 0.05, "#c03a34")
    red, dark = "#c8403a", "#8f2a2a"
    with m.at(0, -0.02, 0.44):
        m.loft([[(s * 0.4, 0.02, 0.05), (s * 0.44, -0.26, -0.07), (s * 0.44, -0.26, -0.09), (s * 0.4, 0.02, 0.0)] for s in (-1, 1)], red)
        for k in range(8):
            x = -0.385 + 0.11 * k
            with m.at(x, -0.264, -0.085):
                m.slab(
                    [
                        (-0.055, 0.02),
                        *((0.055 * math.cos(a), 0.055 * math.sin(a) * 0.8) for a in (math.pi * (1 + j / 6) for j in range(7))),
                        (0.055, 0.02),
                    ],
                    0.012,
                    (red, dark)[k % 2],
                    back_face=True,
                )


def signpost(m):
    """An arrow that points up to the attic, on the first post of the stair."""
    m.cyl(0.034, 0.76, LOG_DARK, sides=12)
    with m.at(-0.02, -0.065, 0.64):
        arrow = [(-0.17, -0.055), (0.04, -0.055), (0.04, -0.12), (0.2, 0.01), (0.04, 0.14), (0.04, 0.075), (-0.17, 0.075)]
        m.slab(arrow, 0.035, "#7a5a36", back_face=True)
        with m.at(0.002, -0.006, 0.0015):
            m.slab([(x * 0.88, 0.01 + (z - 0.01) * 0.8) for x, z in arrow], 0.01, "#f0e2b8")
        for z in (-0.02, 0.012, 0.04):
            with m.at(-0.05 + z, -0.0075, z):
                m.box(0.15, 0.002, 0.004, "#c9b27c")


def bench(m, w=1.2):
    """Half a log on four legs, with its flat side up."""
    turns = [math.pi * (1 + k / 8) for k in range(9)]
    m.loft(
        [[(x, 0.135 * math.cos(a), f.SEAT - 0.012 + 0.08 * math.sin(a)) for a in turns] for x in (-w / 2, w / 2)], "#8a5f3c", smooth=True
    )
    with m.at(z=f.SEAT - 0.014):
        m.box(w + 0.01, 0.275, 0.014, "#cda068")
        for y, x1, x2 in ((-0.08, -0.5, 0.1), (-0.02, -0.2, 0.55), (0.06, -0.55, 0.3)):
            line = [(x1 + (x2 - x1) * k / 8, y + 0.006 * math.sin(k)) for k in range(9)]
            m.sheet([[(px, py + s, 0.0155) for px, py in line] for s in (-0.002, 0.002)], "#a4763f")
    for x in (-0.46, 0.46):
        for y in (-0.08, 0.08):
            m.tube([(x, y, f.SEAT - 0.04), (x * 1.06, y * 1.3, 0)], 0.026, TRIM, sides=8)
    for x in (-0.3, 0.3):
        m.spot("sit", x, 0, f.SEAT)


def timbers(m):
    """The posts, beams and braces, and the planks along the foot of each wall."""
    for i, x in enumerate((-3.1, -0.55, 1.02, 3.1)):
        with m.at(x, D / 2 - 0.08):
            trunk(m, H - 0.06, 0.14, LOG, seed=i + 1, knots=2, lines=5)
        if i < 3:  # rope wound around it
            for k in range(4):
                with m.at(x, D / 2 - 0.08, 1.47 + k * 0.036):
                    ring = [
                        (0.156 * math.cos(a), 0.156 * math.sin(a), 0.006 * math.sin(a + k)) for a in (math.tau * j / 20 for j in range(21))
                    ]
                    m.tube(ring, 0.02, ("#cfa968", "#c09a58")[k % 2], sides=6)
    # The two in front are as thick as the log there, and stand behind its middle.
    for x, y, size, facing in ((-3.12, -2.08, 0.105, 300), (-3.12, 0.32, 0.14, 320), (3.12, -2.08, 0.105, 240)):
        with m.at(x, y):
            trunk(m, H, size, LOG, seed=round(x + y * 9), facing=facing, knots=2, lines=5)
    with m.at(0, D / 2 - 0.08, H + 0.02):
        log(m, W + 0.56, 0.14, BEAM, seed=3, facing=250, knots=5, lines=10)
    for s in (-1, 1):
        with m.at(s * (W / 2 + 0.02), 0.06, H + 0.03, turn=-s * 90):
            log(m, D + 0.34, 0.12, BEAM, seed=5 + s, knots=3, lines=7)
    for x, s in ((-0.55, 1), (-0.55, -1), (1.02, -1), (1.02, 1), (-3.1, 1)):
        m.tube(
            [(x, D / 2 - 0.12, H - 0.52), (x + s * 0.22, D / 2 - 0.13, H - 0.27), (x + s * 0.44, D / 2 - 0.12, H - 0.04)],
            0.068,
            mixed(LOG, "#8a5a34", 0.2),
            sides=12,
        )
    with m.at(y=D / 2):
        for x1, x2 in ((-W / 2, -1.57), (-0.83, 1.29), (2.01, W / 2)):
            panels(m, x1, x2)
    with m.at(-W / 2, turn=90):
        panels(m, -D / 2 + 0.1, 0.68)  # up to the corner post
        panels(m, 1.32, D / 2)
    with m.at(W / 2, turn=-90):
        panels(m, -D / 2, -PIT["back"])
        with m.at(z=-LOW):
            panels(m, -PIT["back"], D / 2 - 0.1, 0.52 + LOW)
    with m.at(0, -2.13, 0.03):  # the front of the house
        log(m, W + 0.36, 0.115, "#6e5038", seed=9, facing=215, knots=5, lines=12)


def build(m):
    with m.at(z=LOW):
        room(m)


def room(m):
    """On the stone floor, with LOW for the wooden one."""
    ground(m)
    f.walls(m, CREAM, TRIM, door=(-1.2, 0.6, 1.2), windows=(f.Window("left", -0.9, 0.85, 0.85, 0.75, curtains="#b8503c"),))
    low = -LOW
    m.aisle(
        (-1.2, 1.15), (-1.2, 0.72), (-1.15, 0.2), (-0.6, -0.2), (-0.26, -0.34, low), (0.15, -0.95, low), (0.8, -1.6, low), (1.95, -1.5, low)
    )
    m.side_way("bench", (-0.5, 1.45), (-0.1, 1.42), (0.2, 1.4))
    m.side_way("chair", (-0.26, -0.34, low), (0, 0, low))
    m.side_way("games", (0.6, -0.55, low), (1.24, -0.53, low))
    m.side_way("fire", (1.9, -1.02, low), (1.7, -0.66, low))
    m.side_way("desk", (-1.75, -0.28), (-2.55, -0.4))
    timbers(m)
    way_in(m)
    back_wall(m)
    desk(m)
    with m.at(z=low):
        by_the_fire(m)
    for i, (start, end) in enumerate(
        (((-0.46, 1.07), (1.28, 1.07)), ((-0.55, 0.98), (-0.55, 0.2)), ((-0.55, -0.8), (-0.55, -1.98)), ((2.2, 1.07), (3.0, 1.07)))
    ):
        banister(m, start, end, seed=20 + i)
    with m.at(**MOOSE):
        moose(m)
    with m.at(2.95, -0.98, 1.42, turn=8):
        cuckoo_clock(m)
    with m.at(W / 2, -1.7, 1.2, turn=-90):
        d.poster(m, 0.62, 0.5, "#bfe0ee", "hills", border=TRIM)
    # The way to the attic, where the same tree comes up through the floor.
    with m.at(2.56, 1.6):
        tree_stair(m)
        m.way_to("attic", 0.05, -0.3, 0.95)
    with m.at(2.0, 1.5):
        signpost(m)


def way_in(m):
    """The front door, the one at the side, and the corner between them with a map over a shelf."""
    with m.at(-1.2, D / 2):
        door_logs(m, 0.62, 1.2, 40, "#5c3f7a")
    with m.at(-1.47, D / 2 + 0.14, turn=77):  # open, outside
        g.door_leaf(m, 0.56, 1.16, "#4f9482", "#69ab98", is_round=True)
    m.spot("mat", -1.5, 1.7)
    with m.at(-1.32, 1.72, 0.002):
        m.box(0.86, 0.42, 0.008, "#6e2f38")
        with m.at(z=0.008):
            m.box(0.76, 0.33, 0.003, "#96434c")
    with m.at(-W / 2, 1.0, turn=90):
        with m.at(0, -0.01):
            m.box(0.6, 0.04, 1.14, TRIM)
        with m.at(-0.26, -0.04):
            g.door_leaf(m, 0.52, 1.1, "#98ac69", "#abbe80")
        for x in (-0.36, 0.36):
            with m.at(x, -0.06):
                trunk(m, H, 0.08, LOG, seed=round(50 + x * 9), knots=2, lines=4)
        with m.at(0, -0.07, 1.2):
            log(m, 0.9, 0.075, LOG, seed=52, knots=1, lines=3)
        for s in (-1, 1):
            m.tube([(s * 0.33, -0.07, 1.24), (s * 0.15, -0.075, 1.46), (0.0, -0.07, 1.64)], 0.055, LOG, sides=12)
    with m.at(-2.76, 1.0, 0.002):
        runner(m, 0.8, 0.48)
    banister(m, (-3.02, 0.62), (-2.5, 0.62), seed=30)
    with m.at(-2.72, 0.32):
        for i, size in enumerate((0.17, 0.155, 0.165, 0.15)):
            ring = [
                (size * math.cos(a) + 0.01 * i, size * math.sin(a), 0.022 + i * 0.036 + 0.004 * math.sin(3 * a + i))
                for a in (math.tau * k / 24 for k in range(25))
            ]
            m.tube(ring, 0.021, ("#cfae70", "#c09c5c")[i % 2], sides=7)
        m.tube([(0.16, -0.05, 0.13), (0.22, -0.1, 0.05), (0.26, -0.2, 0.02), (0.2, -0.27, 0.018)], 0.019, "#cfae70", sides=7)
    with m.at(-2.34, D / 2, 0.98):
        map_board(m)
    with m.at(-2.34, D / 2 - 0.15, 0.5):
        m.box(0.92, 0.25, 0.045, "#a9764a", bevel=0.01)
        for x in (-0.36, 0.36):
            with m.at(x, 0.06, -0.13):
                m.box(0.05, 0.12, 0.13, TRIM, bevel=0.006)
        with m.at(0.2, 0.0, 0.045):
            g.rucksack(m)
        with m.at(-0.1, -0.03, 0.045):
            g.water_bottle(m)
        with m.at(-0.29, 0, 0.045, turn=12):
            g.radio(m)
        with m.at(0.38, -0.02, 0.045):
            r.mug(m, "#c8403a", 0.034)
    m.spot("chat", -2.0, 0.53, turn=205)
    m.spot("chat", -2.0, 0.97, turn=25)


def back_wall(m):
    """A prize fish between two posts, and the way to the fishing hole with what is needed there."""
    with m.at(0.23, D / 2 - 0.05, 1.22, scale=0.97):
        prize_fish(m)
    with m.at(1.65, D / 2):
        # The snow outside. The door before it is in src/render/roomParts.ts, as it opens.
        m.box(0.62, 0.05, 1.15, TRIM)
        with m.at(0, -0.025):  # before the skirting too
            m.box(0.52, 0.03, 1.04, f.OUTSIDE, material="glow")
        door_logs(m, 0.56, 1.13, 45)
        with m.at(0, -0.06, 1.46):
            fish_sign(m)
        m.spot("fishingHole", 0, -0.1, 0.6)
        m.spot("fisher", 0, -0.72)
    with m.at(0.2, 1.7):
        bench(m)
    with m.at(-0.3, 2.03):
        g.shovel(m)
    with m.at(-0.55, D / 2 - 0.27, 0.92):
        g.binoculars(m)
    with m.at(1.0, 1.84, turn=-12):
        g.tackle_box(m)
    with m.at(0.84, 1.96):
        g.fishing_rod(m)


def desk(m):
    """A round desk with a computer and a telephone, and somebody's work, with files along the wall behind it."""
    with m.at(-2.68, -1.02):
        top = round_desk(m)
        with m.at(turn=52):
            f.chair(m, "#3f8a74", "work")

        def on_top(angle, out=0.64, turn: float = 0):
            return m.at(out * math.cos(math.radians(angle)), out * math.sin(math.radians(angle)), top, turn=angle + 90 + turn)

        with on_top(22, 0.68, 210), m.at(scale=1.15):
            f.screen(m, light="#625e98")
        with on_top(2, 0.55, 190):
            g.keyboard(m)
        with on_top(-63, 0.66, 168), m.at(scale=0.95):
            g.telephone(m)
        with on_top(-34, 0.6):
            d.papers(m)
        with on_top(-39, 0.72, 25):
            m.box(0.22, 0.16, 0.012, "#1f5a42")
            with m.at(0.004, 0, 0.012):
                m.box(0.21, 0.15, 0.03, "#efe6cc")
            with m.at(z=0.042):
                m.box(0.22, 0.16, 0.012, "#2f7d5b")
        with on_top(-85, 0.74, 60):
            r.mug(m, "#dfe6ea", 0.045)
        with on_top(-106, 0.62, 100):
            g.desk_lamp(m)
        with on_top(-12, 0.77):
            m.lathe([(0.03, 0), (0.034, 0.075), (0.028, 0.075), (0, 0.06)], "#5f7f9a", sides=12)
            for k, shade in enumerate(("#d9a83a", "#c8403a", "#2f7d5b")):
                m.tube([(0.004 * k, 0, 0.03), (0.02 * (k - 1), 0.01 * (k - 1), 0.13 + 0.008 * k)], 0.005, shade, sides=5)
    with m.at(-3.0, -0.5, turn=90):
        g.files(m)
    with m.at(-3.02, -1.94):
        d.bucket(m, "#2f7d5b", 0.11)
        for x, y, z, size in ((0, 0, 0.17, 0.05), (0.045, 0.03, 0.18, 0.04), (-0.045, 0.02, 0.175, 0.042), (0.01, -0.045, 0.175, 0.04)):
            with m.at(x, y, z):
                m.ball(size, "#f4efe6", scale=(1, 0.8, 0.9), sides=6)
    for i, (x, y, w, h) in enumerate(((-1.0, -1.86, 0.55, 0.46), (-1.5, -1.9, 0.4, 0.33))):
        with m.at(x, y, h * 0.42):
            r.leafy(m, w, w * 0.78, h, "#17502a", "#3f8a46", seed=i + 9, puffs=64, size=0.155)


def by_the_fire(m):
    """All that stands on the wooden floor."""
    with m.at(1.06, -0.5, 0.002):
        for size, z, shade in (
            (1, 0.01, "#5a2848"),
            (0.985, 0.012, "#8f5478"),
            (0.89, 0.0135, "#6e3158"),
            (0.875, 0.015, "#7a3a62"),
        ):
            edge = [(1.22 * size * math.cos(a), size * math.sin(a), z) for a in (math.tau * k / 64 for k in range(64))]
            m.loft([[(x, y, 0) for x, y, _ in edge], edge], shade)
    with m.at(1.3, -0.5):
        for x, y in ((-0.72, 0.31), (0.3, 0.38), (-0.15, -0.45)):
            with m.at(x, y):
                four_table(m)
                m.spot("frostyFour", 0, 0, 0.4)
                for s in (-1, 1):
                    with m.at(s * 0.36):
                        drum(m, -s * 90)
    for x, y, turn, color in ((2.05, -0.64, 85, "#3f8a74"), (2.33, -1.17, 134, "#b8453c")):  # for marshmallows
        with m.at(x, y, 0.005, turn=turn):
            r.pillow(m, 0.3, color, 0.125)
            m.spot("toast", z=0.125)
    with m.at(HEARTH["x"], HEARTH["y"], turn=HEARTH["turn"]):
        hearth(m)
    corner = [(3.2, -0.87), (3.2, 0.2), (2.79, -0.015)]  # between it and the wall
    m.loft([[(x, y, z) for x, y in corner] for z in (0, 0.85)], MORTAR)
    with m.at(z=0.85, tilt=-90):
        r.masonry(m, [(2.84, -0.02), (3.18, -0.5), (3.18, 0.15)], 2, ROCKS, seed=7, depth=0.03)
    for x, y, turn, color, is_grand in (
        (-0.12, 0.5, 24, "#644b74", True),
        (0.04, -1.63, 155, "#2f9a7e", False),
        (2.64, -1.78, 230, "#c84a4e", False),
    ):
        with m.at(x, y, 0.005, turn=turn, scale=1.12):
            g.armchair(m, color, "read", is_grand)
    with m.at(0.42, 0.84):
        g.floor_lamp(m)
    with m.at(3.0, -1.34):
        g.floor_lamp(m, 0.72)
    for x, y, size, color in ((1.95, -1.95, 0.17, "#5f9a92"), (0.72, -1.9, 0.16, "#6e7a3e")):
        with m.at(x, y):
            f.round_table(m, size, color, leg=TRIM, rim=mixed(color, "#16201c", 0.4))
    with m.at(1.97, -1.95, f.TABLE, turn=200):
        r.mug(m, "#b9c2c0", 0.05)
    with m.at(0.7, -1.88, f.TABLE):
        g.oil_lamp(m)
    with m.at(0.8, -1.96, f.TABLE, turn=-30):
        r.mug(m, "#ece8de", 0.032)
    with m.at(-0.38, 0.26, 0.11, turn=28), m.at(tilt=62):
        r.pillow(m, 0.24, "#2f6a4a", 0.11)
    # Firewood by the stair.
    for i in range(6):
        row = 0 if i < 3 else 1 if i < 5 else 2
        k = i - (0, 3, 5)[row]
        with m.at(2.42 + 0.145 * k + 0.072 * row, 0.62 + 0.03 * (-1) ** i, 0.07 + 0.122 * row, turn=90 + 3 * (-1) ** k):
            log(m, 0.4, 0.068, ("#8a5f3c", "#9c6c44")[i % 2], seed=60 + i, facing=200, knots=1, lines=2)
    with m.at(0.3, -1.93):
        d.book_pile(m, ("#2f7d5b", "#b8453c", "#d9a83a", "#5c4590"))
