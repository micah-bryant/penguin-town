"""A classroom and a canteen side by side, each behind a brick arch that is cut open, and a corridor with lockers before both, a step
lower, with a door at either end."""

import itertools
import math
from random import Random

import bath
import decor as d
import furniture as f
import study
from clothes import tapered
from drawn import beam, cushion, dot
from furniture import SEAT, TABLE, D, H, W
from gear import rucksack
from lib import curve, loop
from mathutils import Vector
from rooms.commandRoom import flask
from rooms.phoneOffice import paper_plane
from rough import boards, clipped, mixed, stone
from shapes import bent, broad_step, ellipse, plaster

LOW = -0.08
"""How deep the floor of the corridor is."""
UP = 0.1
"""How high the doors at its ends are."""
EDGE = -1.02
"""Where the two rooms begin."""
MID = 0.42
"""The middle of the wall and the pillar between them."""
DOOR = (-1.42, 0.6, 1.0)
"""The middle of both doors, and how wide and high they are. The game turns the left one: SCHOOL_DOOR in src/render/school.ts."""
CLASS_WINDOW = (0.8, 0.52, 0.92, 1.1)
CANTEEN_WINDOW = (0.98, 0.42, 0.48, 0.94)
"""The middle of each along its wall, its foot, and how wide and high it is."""
LAMPS = (1.12, 2.5)
"""Where the two over the canteen hang."""
CLOCK = (0.2, 0.98)
"""The middle of the one on the right wall: how far along and how high."""
BENCH = 0.42
STAGE = (1.8, 1.95, 0.6, 0.09)
"""The middle of the round stage, how large it is and how high."""
DESKS = tuple(itertools.product((-2.15, -0.68), (-0.14, 0.78)))
TABLES = ((1.15, 0.62, (255, 105)), (2.3, -0.45, (285, 75)))
"""The round tables, and where one eats at each. A third pizza would lie half over the others, so the chair behind stays empty."""

BRICK, BRICK_LIGHT, BRICK_DARK = "#8c4536", "#b86a54", "#6b3024"
CAP = "#cdaa8d"
TIMBER, TIMBER_DARK = "#8e5a33", "#5a3822"
CLASS, CANTEEN = "#b6cfc8", "#7b7f9c"
PLANKS = ("#c18e64", "#c89669", "#bb875e", "#cc9c70")
TILES = ("#c4debc", "#d6ebce", "#b4d2ae")
STONES = ("#a6a1a4", "#94909a", "#b4b0ae", "#86838c")
STEEL, STEEL_DARK = "#c3c8c6", "#7d8688"
TEAL, TEAL_LIGHT = "#246661", "#3cadad"
BLUE_TEAL = "#5fa3ae"
LOCKER, LOCKER_TOP = "#33504c", "#5b8c82"
RED_WOOD = "#8c4632"
BONE, BONE_DARK = "#d9d1ba", "#a89d84"
CHALK = "#d4d6c2"
GREEN = "#2f9a3e"


def block(m, x, y, z, w, deep, h, color, bevel=0.0, **kw):
    """A box by the middle of its foot."""
    with m.at(x, y, z):
        m.box(w, deep, h, color, bevel=bevel, **kw)


# --- walls and floors ---


def shell(m):
    with m.at(W / 2, D / 2):
        m.inside = m.here().x, m.here().y
    tall = H - LOW
    y, wide, high = DOOR
    holes = {}
    for name, (at, z, w, h) in (("left", CLASS_WINDOW), ("back", CANTEEN_WINDOW)):
        holes[name] = (at - w / 2, at + w / 2, z, z + h)
    doorway = (y - wide / 2, y + wide / 2, UP, UP + high)
    other_doorway = (-doorway[1], -doorway[0], UP, UP + high)
    front = EDGE + 0.12
    for place, turn, x1, x2, cuts, paints in (
        ((0, D / 2), 0, -W / 2, W / 2, (holes["back"],), ((-W / 2, MID, CLASS), (MID, W / 2, CANTEEN))),
        ((-W / 2, 0), 90, -D / 2, D / 2 + f.WALL_THICK, (holes["left"], doorway), ((-D / 2, front, BRICK), (front, D / 2, CLASS))),
        ((W / 2, 0), -90, -D / 2 - f.WALL_THICK, D / 2, (other_doorway,), ((-D / 2, -front, CANTEEN), (-front, D / 2, BRICK))),
    ):
        with m.at(*place, turn=turn):
            with m.at(z=LOW):
                f.pierced(m, x1, x2, tall, BRICK_DARK, [(a, b, low - LOW, top - LOW) for a, b, low, top in cuts])
            for a, b, color in paints:

                def shade(x, z, color=color, lamps=LAMPS if turn == 0 and color == CANTEEN else ()):
                    """Lighter in the middle of its height, and warm behind the lamps."""
                    glow = max((1 - math.hypot((x - at) / 0.75, (z - 1.45) / 0.85) for at in lamps), default=0)
                    return mixed(mixed(color, "#ffffff", 0.13 * max(0, 1 - abs(z - 1.0) / 0.9)), "#dccbd6", 0.5 * glow)

                plaster(m, a, b, LOW, H, shade, cuts)
                if color == BRICK:
                    with m.at((a + b) / 2):
                        for x, z in ((0.52, 0.4), (0.46, 0.85), (0.54, 1.2), (0.0, 1.62), (0.18, 1.52), (-0.46, 1.58)):
                            loose_brick(m, math.copysign(1, a + b) * x, z)
                    continue
                with m.at((a + b) / 2):
                    study.moulding(m, b - a, 0, 0.09, TIMBER, 0.035)
                    study.moulding(m, b - a, 0.09, 0.018, mixed(TIMBER, "#ffffff", 0.2), 0.022)
                    block(m, 0, -0.045, H - 0.15, b - a, 0.09, 0.14, TIMBER_DARK, 0.012)
                    block(m, 0, -0.06, H - 0.055, b - a, 0.12, 0.055, "#7b5236", 0.012)
    for x1, x2 in ((-W / 2, MID - 0.06), (MID + 0.06, W / 2)):
        with m.at(0, D / 2):
            arch_on_wall(m, x1, x2, 1.24)
    # Between the two rooms, painted like each of them on its side.
    long, y = D / 2 - EDGE - 0.24, (D / 2 + EDGE + 0.24) / 2
    block(m, MID, y, 0, 0.12, long, H, lambda face: CLASS if face.normal.x < -0.5 else CANTEEN if face.normal.x > 0.5 else BRICK)
    for s in (-1, 1):
        block(m, MID + s * 0.065, y, 0, 0.03, long, 0.09, TIMBER, 0.008)
        block(m, MID + s * 0.075, y, H - 0.13, 0.05, long, 0.13, TIMBER_DARK, 0.01)
    with m.at(z=LOW):
        f.edging(m, "#a35a48", BRICK_DARK, CAP, tall)
    with m.at(MID, y, H, turn=90):
        m.box(long + 0.1, 0.2, 0.08, lambda face: "#a35a48" if face.normal.z > 0.3 else BRICK_DARK, bevel=0.02)


def loose_brick(m, x, z, w=0.17, color=BRICK):
    """One that stands out of the plaster of a wall that faces -Y."""
    block(m, x, -0.008, z, w, 0.03, 0.075, mixed(color, "#ffffff", 0.14), 0.008)


def floors(m):
    # Snow light falls through the window over the planks.
    def lit(color, x, y):
        return mixed(color, "#fff6e4", 0.42 * max(0, 1 - math.hypot((x + 2.2) / 1.5, (y - 0.35) / 1.1)))

    boards(m, -W / 2, MID, EDGE, D / 2, PLANKS, 4, lit, "#6b4630", 0.4)

    left, right = MID + 0.05, W / 2
    m.sheet([[(left, y, 0), (right, y, 0)] for y in (EDGE, D / 2)], "#7f9a7c")
    turn, size, tiles = math.radians(42), 0.52, []
    for i, k in itertools.product(range(-9, 10), repeat=2):
        corners = [((i + a) * size, (k + b) * size) for a, b in ((0.012, 0.012), (0.988, 0.012), (0.988, 0.988), (0.012, 0.988))]
        tile = [(1.85 + x * math.cos(turn) - y * math.sin(turn), 0.5 + x * math.sin(turn) + y * math.cos(turn)) for x, y in corners]
        for axis, sign, far in ((0, -1, -left), (0, 1, right), (1, -1, -EDGE), (1, 1, D / 2)):
            tile = clipped(tile, lambda p, axis=axis, sign=sign, far=far: p[axis] * sign - far)
        if len(tile) > 2:
            x, y = (sum(p[a] for p in tile) / len(tile) for a in (0, 1))
            shade = max(0, math.hypot((x - 1.7) / 1.9, (y + 0.1) / 2.2) - 0.35)  # brightest in the middle of the room
            tiles.append(([(x, y, 0.004) for x, y in tile], mixed(TILES[(i * 5 + k * 2) % 3], "#6f8f70", 0.6 * shade)))
    m.flakes(tiles)

    with m.at(z=LOW):
        m.sheet([[(x, y, 0) for x in (-W / 2, W / 2)] for y in (-D / 2, EDGE)], "#85827c")
        ends = (-W / 2, -2.1, -0.98, 0.16, 1.26, 2.3, W / 2)

        def shine(at):
            """Two soft pools of light, as in front of each arch."""
            light = max(0, 1 - min(math.hypot((at.x - x) / 1.45, (at.y + 1.65) / 0.85) for x in (-1.4, 1.75)))
            return mixed("#b3afa6", "#f3f0e8", light * 1.5)

        for a, b in itertools.pairwise(ends):
            xs = [a + 0.007 + (b - a - 0.014) * k / 10 for k in range(11)]
            m.sheet([[(x, y, 0.004) for x in xs] for y in (-2.19, -1.95, -1.7, -1.45, -1.2, EDGE)], shine, blend=True)
        luck = Random(5)
        for _ in range(16):
            with m.at(luck.uniform(-2.4, 2.9), luck.uniform(-1.8, -1.15), 0.005, turn=luck.uniform(0, 90)):
                m.flakes([([(x, y, 0) for x, y in ellipse(luck.uniform(0.008, 0.02), 0.006, 7)], "#aaa79f")])
    # The edge of the step up into both.
    with m.at(0, EDGE - 0.03, LOW):
        beam(m, W, 0.09, 0.09, TIMBER, 2, 0.014, 6, 3)
        block(m, 0, -0.03, 0, W, 0.05, 0.035, TIMBER_DARK)


# --- the corridor ---


def way_out(m, side):
    """Steps up to a door at one end of the corridor, with a lit green sign over it. The one on the left is a piece that the game
    turns."""
    y, wide, high = DOOR
    frame, frame_dark = "#d8c68e", "#b3a06c"
    with m.at(side * W / 2, y, turn=-side * 90):
        with m.at(z=LOW):
            broad_step(m, -0.31, 0.31, -0.57, -0.3, 0.09, 0.09)
            broad_step(m, -0.31, 0.31, -0.35, 0, UP - LOW, 0.09)
            for s in (-1, 1):  # beams beside them, down to a post
                line = [(0, 0), (0, 0.5), (-0.06, 0.5), (-0.6, 0.24), (-0.6, 0)]
                m.loft([[(s * 0.355 + x, a, b) for a, b in line] for x in (-0.035, 0.035)], TIMBER_DARK)
                m.loft(
                    [
                        [(s * 0.355 + x, a, b + z) for x, z in ((-0.055, 0), (0.055, 0), (0.055, 0.055), (-0.055, 0.055))]
                        for a, b in ((-0.085, 0.471), (-0.62, 0.225))  # up to the frame of the door
                    ],
                    lambda face: mixed(TIMBER, "#ffffff", 0.08) if face.normal.z > 0.5 else TIMBER,
                )
                with m.at(s * 0.355, -0.65):
                    m.box(0.12, 0.12, 0.27, TIMBER, bevel=0.012)
                    with m.at(z=0.27):
                        m.box(0.145, 0.145, 0.025, mixed(TIMBER, "#ffffff", 0.12), bevel=0.006)
                    with m.at(z=0.295):
                        m.loft([[(a * 0.062, b * 0.062, 0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 0, 0.06)]], TIMBER)
        with m.at(z=UP):
            for s in (-1, 1):
                block(m, s * (wide / 2 + 0.05), -0.04, 0, 0.1, 0.1, high + 0.02, frame, 0.012)
                block(m, s * (wide / 2 + 0.012), 0.02, 0, 0.026, 0.12, high, frame_dark)
            block(m, 0, -0.05, high, wide + 0.24, 0.12, 0.09, frame, 0.012)
            block(m, 0, -0.065, high + 0.085, wide + 0.32, 0.17, 0.035, mixed(frame, "#ffffff", 0.25), 0.012)
            block(m, 0, 0.0, -0.002, wide, 0.14, 0.014, "#9a7b5c")
            if side < 0:
                with m.piece("door", -wide / 2, 0.02, 0):
                    leaf(m, wide, high)
            else:
                leaf(m, wide, high)
        # Before the frame, turned to the viewer a little.
        with m.at(0, -0.17, UP + high + 0.13, turn=side * 32):
            exit_sign(m, side)
    if side < 0:  # snow outside, for when it is open; the sky is what is behind the room
        drift = [p for p in ellipse(0.68, 0.95, 40, -W / 2, -1.1) if p[0] < -W / 2 + 0.001]
        m.flakes([([(*p, UP - 0.004) for p in drift], "#eef5fc")], material="glow")


def leaf(m, wide, high):
    """A door of dark wood with two sunk panels and a brass knob, its middle on the origin."""
    w = wide - 0.015
    with m.at(0, 0.035, 0.012):  # a little smaller than the boards before it, whose edges are seen when it is open
        m.box(w - 0.008, 0.02, high - 0.023, "#4c301e")
    for s in (-1, 1):
        with m.at(s * (w / 2 - 0.05), 0.02, 0.008):
            beam(m, 0.1, 0.045, high - 0.015, "#805437", 3 + s, 0.007, 2, sides=("front",))
    for k, (z, h) in enumerate(((0.008, 0.13), (0.44, 0.09), (high - 0.107, 0.1))):
        with m.at(0, 0.02, z):
            beam(m, w - 0.2, 0.045, h, "#80543a", k, 0.007, 2, sides=("front",))
    for z, h in ((0.165, 0.25), (0.56, 0.31)):
        with m.at(0, 0.024, z):
            m.box(w - 0.25, 0.024, h, "#6b442c", bevel=0.012)
    with m.at(w / 2 - 0.06, -0.006, 0.4):
        m.box(0.055, 0.012, 0.15, "#c9a23a", bevel=0.005)
        with m.at(0, -0.03, 0.085):
            m.ball(0.03, "#e6c24e", sides=12)


def exit_sign(m, side):
    m.box(0.44, 0.1, 0.23, "#1d4030", bevel=0.014)
    block(m, 0, -0.045, 0.02, 0.39, 0.02, 0.19, "#3cb850", 0.006, material="glow")
    ink = "#eafbe6"
    with m.at(0, -0.057, 0.115):  # an arrow out of a doorway
        for points in (
            [(0.06, 0.055), (0.13, 0.055), (0.13, -0.055), (0.06, -0.055)],
            [(0.08, 0), (-0.12, 0)],
            [(-0.07, 0.045), (-0.125, 0), (-0.07, -0.045)],
        ):
            m.tube([(-side * x, 0, z) for x, z in points], 0.008, ink, sides=6, material="glow")
    m.lamp(0, -0.12, 0.1, "#58e070", strength=0.45, reach=0.5)


def lockers(m):
    """Along the front, low enough to look over, their doors toward the viewer."""
    w, high, count = 2.74, 0.3, 9
    for s in (-1, 1):
        with m.at(s * 1.62, -2.09, LOW):
            m.box(w, 0.2, high, LOCKER, bevel=0.012)
            block(m, 0, 0, 0, w - 0.03, 0.215, 0.035, "#22332f")
            block(m, 0, 0, high, w + 0.06, 0.25, 0.03, lambda face: LOCKER_TOP if face.normal.z > 0.4 else "#46706a", 0.012)
            for k in range(count):
                one = (w - 0.05) / count
                with m.at((k + 0.5) * one - (w - 0.05) / 2, -0.102, 0.05):
                    m.box(one - 0.016, 0.018, high - 0.065, mixed("#3f635d", "#6fa096", 0.12 * (k * 5 % 3)), bevel=0.007)
                    for z in (0.15, 0.172, 0.194):
                        block(m, 0, -0.011, z, one * 0.5, 0.012, 0.011, "#1b2b28", 0.002)
                        block(m, 0, -0.014, z + 0.011, one * 0.54, 0.014, 0.005, "#7fb0a6")
                    block(m, one * 0.32, -0.014, 0.055, 0.022, 0.014, 0.055, "#b9c6c2", 0.004)


def low_walls(m):
    for x1, x2 in ((-3.08, -1.8), (-1.02, MID - 0.13)):
        w = x2 - x1
        with m.at((x1 + x2) / 2, EDGE + 0.1, LOW):
            m.box(w, 0.13, 0.27, BRICK, bevel=0.006)
            block(m, 0, 0, 0.27, w + 0.05, 0.165, 0.045, CAP, 0.012)
            block(m, 0, 0, 0.255, w + 0.02, 0.145, 0.02, mixed(CAP, BRICK_DARK, 0.45))
            with m.at(0, -0.065):
                for k in range(5):
                    loose_brick(m, w * (0.42 - 0.21 * k), 0.12 + 0.07 * (k * 2 % 3 - 1), 0.13)
            if x1 > -1.5:  # a grating for warm air
                with m.at(w / 2 - 0.3, -0.075, 0.105):
                    m.box(0.27, 0.03, 0.12, "#8d9296", bevel=0.006)
                    for k in range(4):
                        block(m, 0, -0.014, 0.018 + k * 0.024, 0.23, 0.008, 0.012, "#33383c")


# --- the arches ---


def capital(m, w, deep):
    """Pale worn stone in three layers, on which an arch rests."""
    for z, grow, h, color in ((0, 0.03, 0.05, "#a89684"), (0.05, 0.07, 0.1, "#c9b7a4"), (0.15, 0.12, 0.05, "#e0d0bd")):
        block(m, 0, 0, z, w + grow, deep + grow, h, color, 0.012)


def arch_foot(m, side, reach, w, low, back=0.02):
    """Where an arch begins beside a pillar `w` wide, `back` of which it covers. It is cut off level with the walls, as the whole
    room is."""
    deep, thick, count, far = 0.2, 0.09, 5, math.radians(72)

    def under(share, out=0.0):
        """A point on the line under it, or on the one so much over that."""
        turn = share * far
        x, z = reach * (1 - math.cos(turn)) / (1 - math.cos(far)), low + (H - low) * math.sin(turn) / math.sin(far)
        return x - out * math.cos(turn), min(H, z + out * math.sin(turn))

    def across(points, front):
        ring = [(side * (w / 2 + max(-back, x)), z) for x, z in points][::side]
        return [[(x, y, z) for x, z in ring] for y in (deep / 2, -front)]

    line = [under(k / 12) for k in range(13)]
    m.loft(across([*line, (-back, H), (-back, low)], deep / 2), lambda face: BRICK_LIGHT if face.normal.z < -0.05 else BRICK)
    for k in range(count):  # its lowest row of bricks stands out a little
        a, b = (k + 0.05) / count, (k + 0.95) / count
        brick = [under(a, -0.004), under((a + b) / 2, -0.004), under(b, -0.004), under(b, thick), under(a, thick)]
        m.loft(across(brick, deep / 2 + 0.015), mixed(BRICK, BRICK_LIGHT, 0.25 + 0.3 * (k % 2)))


def cap(m, w):
    """What lies on a pillar and the arches beside it where they are cut off, like that on the walls and a little over it."""
    with m.at(z=H):
        m.box(w, 0.25, 0.084, lambda face: "#a35a48" if face.normal.z > 0.3 else BRICK_DARK, bevel=0.02)


def arch_on_wall(m, x1, x2, low, top=H, deep=0.084):
    """The same arch again on the wall behind, which faces -Y: bricks over a curve from one side to the other. It ends a little
    behind the front of the wooden beam up there."""
    mid, a, b = (x1 + x2) / 2, (x2 - x1) / 2, top - 0.1 - low
    turns = [math.pi * k / 40 for k in range(41)]
    under = [(mid + a * math.cos(t), low + b * math.sin(t)) for t in turns]
    for p, q in itertools.pairwise(under):
        m.sheet([[(q[0], -deep, q[1]), (p[0], -deep, p[1])], [(q[0], -deep, top), (p[0], -deep, top)]], BRICK)
        m.sheet([[(p[0], 0, p[1]), (q[0], 0, q[1])], [(p[0], -deep, p[1]), (q[0], -deep, q[1])]], BRICK_DARK)
    count = round((x2 - x1) / 0.15)
    for k in range(count):  # a row of upright bricks along the curve
        outline = []
        for out, shares in ((0.0, (0.04, 0.96)), (0.095, (0.96, 0.04))):
            for e in shares:
                t = math.pi * (k + e) / count
                outline.append((mid + (a + out) * math.cos(t), low + (b + out) * math.sin(t)))
        ring = [(min(x2, max(x1, x)), min(top, z)) for x, z in outline]
        color = mixed(BRICK, BRICK_LIGHT, 0.25 + 0.3 * (k % 2))
        m.loft([[(x, -deep - y, z) for x, z in ring[::-1]] for y in (0, 0.022)], color, open_ends=(True, False))


def pillars(m):
    y = EDGE + 0.17
    for s in (-1, 1):  # half a pillar on either side wall
        with m.at(s * (W / 2 - 0.08), y):
            block(m, 0, 0, 0, 0.16, 0.22, 1.2, lambda face, s=s: BRICK_LIGHT if face.normal.x * s < -0.5 else BRICK, 0.012)
            block(m, 0, 0, LOW, 0.22, 0.28, 0.2, BRICK_DARK, 0.014)
            with m.at(0, -0.11):
                loose_brick(m, 0.0, 0.45, 0.1)
                loose_brick(m, 0.0, 0.86, 0.1)
            with m.at(z=1.18):
                capital(m, 0.17, 0.22)
            arch_foot(m, -s, 0.36, 0.16, 1.38, back=0.16)
            with m.at(-s * 0.18):
                cap(m, 0.55)
    with m.at(MID, y):
        w, deep = 0.3, 0.16
        block(m, 0, 0, LOW, w, deep, H - LOW, lambda face: BRICK if abs(face.normal.x) < 0.5 else BRICK_LIGHT, 0.018)
        for s in (-1, 1):
            arch_foot(m, s, 0.2, w, 1.5)
        cap(m, w + 0.43)
        with m.at(0, -deep / 2):
            for x, z in ((-0.08, 0.36), (0.07, 0.6), (-0.08, 1.72), (0.06, 1.55)):
                loose_brick(m, x, z, 0.12)
            with m.at(0, -0.008, 1.42):
                rosette(m, 0.105)
            with m.at(0, -0.01, 0.92):
                leaf_picture(m)
        with m.at(0, -0.24, LOW):
            m.box(0.36, 0.23, 0.24, BRICK, bevel=0.012)
            block(m, 0, 0, 0, 0.4, 0.26, 0.06, BRICK_DARK, 0.012)
            block(m, 0, 0, 0.24, 0.42, 0.275, 0.045, "#a55c4a", 0.014)
            with m.at(0, -0.115):
                loose_brick(m, -0.05, 0.11, 0.15)
            with m.at(z=0.285):
                trophy(m, 0.44)


def trophy(m, h):
    """A wide golden cup with two large handles, `h` high."""
    gold, light, dark = "#d9b23e", "#f3d974", "#a07a22"
    shape = ((0.24, 0), (0.25, 0.05), (0.2, 0.09), (0.18, 0.14), (0.08, 0.2), (0.06, 0.28), (0.11, 0.32), (0.07, 0.35), (0.17, 0.42))
    shape += ((0.26, 0.55), (0.3, 0.72), (0.31, 0.93), (0.345, 0.96), (0.345, 1.0), (0.3, 1.0), (0.27, 0.85), (0.2, 0.6), (0, 0.5))

    def shade(face):
        at = face.calc_center_median()
        if at.z > h * 0.5 and face.normal.x * at.x + face.normal.y * at.y < 0:
            return dark
        return light if face.normal.z > 0.5 or face.normal.x < -0.75 else gold

    m.lathe([(r * h, z * h) for r, z in shape], shade, sides=28)
    for s in (-1, 1):
        handle = [(0.325, 0.88), (0.42, 0.93), (0.5, 0.82), (0.46, 0.66), (0.37, 0.58), (0.285, 0.57)]
        m.tube(curve([(s * x * h, 0, z * h) for x, z in handle], 14), 0.034 * h, light, sides=10)
    with m.at(0, -0.31 * h, 0.67 * h, tilt=8):
        m.box(0.26 * h, 0.03 * h, 0.12 * h, "#4a3a20", bevel=0.004)
        with m.at(0, -0.018 * h, 0.02 * h):
            m.box(0.21 * h, 0.012 * h, 0.08 * h, light)


def rosette(m, r):
    """Of pleated green ribbon with two tails, on a wall that faces -Y."""
    for s in (-1, 1):
        with m.at(s * r * 0.3, -0.006, -r * 0.5, lean=-s * 9):
            tail = [(-r * 0.3, -r * 2.1), (0, -r * 1.8), (r * 0.3, -r * 2.1), (r * 0.26, 0), (-r * 0.26, 0)]
            m.slab(tail, 0.01, ("#238033", GREEN)[s > 0])
    for size, y, dark in ((1, -0.012, 0), (0.7, -0.026, 0.12)):
        count, faces = 36, []
        for k in range(count):
            a1, a2 = math.tau * k / count, math.tau * (k + 1) / count
            out1, out2 = (0.014 * ((k + e) % 2) for e in (0, 1))
            points = [
                (0, y - 0.012, 0),
                (size * r * math.cos(a1), y - out1, size * r * math.sin(a1)),
                (size * r * math.cos(a2), y - out2, size * r * math.sin(a2)),
            ]
            faces.append((points, mixed((GREEN, "#4cc258")[k % 2], "#0c4018", dark)))
        m.flakes(faces)
        with m.at(0, 0, 0, tilt=90):
            m.cyl(size * r * 0.97, -y, "#1f6e2c", sides=24)
    with m.at(0, -0.036, 0, tilt=90):
        m.lathe([(r * 0.38, 0), (r * 0.36, 0.012), (0, 0.014)], "#8be27e", sides=20)
        with m.at(z=0.014):
            f.star(m, r * 0.26, "#f2d65a", 0.005)


def leaf_picture(m, paper="#7fd05c", color="#2f8a34"):
    """A small one in a wooden frame: a leaf pressed on paper."""
    m.box(0.2, 0.02, 0.25, "#5f3d24", bevel=0.008)
    block(m, 0, -0.01, 0.022, 0.155, 0.014, 0.205, "#a06f42", 0.005)
    block(m, 0, -0.014, 0.035, 0.125, 0.012, 0.18, paper)
    with m.at(0, -0.022, 0.12):
        outline = [(0, -0.06), (0.022, -0.045), (0.04, -0.01), (0.03, 0.03), (0, 0.065), (-0.03, 0.03), (-0.04, -0.01), (-0.022, -0.045)]
        m.slab(outline, 0.004, color)
        m.tube([(0, -0.003, -0.075), (0, -0.003, 0.05)], 0.0028, mixed(color, "#ffffff", 0.6), sides=4)


# --- the classroom ---


def stone_window(m, w, h, ring=0.15, seed=0, rows=4):
    """An arched window with rough stones around it, in a rectangular opening of that size in a wall that faces -Y, from its bottom
    middle: wooden bars, and hills in the snow behind them."""
    luck, r = Random(seed), w / 2
    foot = h - r
    with m.at(0, 0.105, -0.02):
        m.box(w + 0.05, 0.02, h + 0.04, "#a5dcf5", material="glow")
    f.snowy_hills(m, w, h)
    for s in (-1, 1):
        block(m, s * (r - 0.012), 0.05, 0, 0.026, 0.1, h, "#77747c")
        block(m, s * (r - 0.04), 0.045, 0, 0.035, 0.04, foot, TIMBER)
    top = [((r - 0.04) * math.cos(a), 0.06, foot + (r - 0.04) * math.sin(a)) for a in (math.pi * k / 16 for k in range(17))]
    m.tube(top, 0.02, TIMBER, sides=6)
    for share in (0.0, 0.36, 0.7):
        block(m, 0, 0.045, h * share, w - 0.04, 0.045, 0.05, "#96603a", 0.006)
    block(m, 0, 0.03, h * 0.36 + 0.045, 0.05, 0.03, 0.03, "#3a2618", 0.006)

    outlines = []
    for s in (-1, 1):
        for k in range(rows):
            low, high = foot * k / rows, foot * (k + 1) / rows
            wide = ring * luck.uniform(0.88, 1.16)
            xs = sorted((s * (r - 0.012), s * (r + wide)))
            outlines.append([(xs[0], low), (xs[1], low), (xs[1], high), (xs[0], high)])
    count = max(5, round(math.pi * (r + ring / 2) / 0.2) // 2 * 2 + 1)
    for k in range(count):
        a1, a2, far = math.pi * k / count, math.pi * (k + 1) / count, r + ring * luck.uniform(0.95, 1.15)
        mid = (a1 + a2) / 2
        points = ((far, a1), (far, mid), (far, a2), (r - 0.012, a2), (r - 0.012, mid), (r - 0.012, a1))
        outlines.append([(q * math.cos(a), foot + q * math.sin(a)) for q, a in points])
    for k, outline in enumerate(outlines):
        cx, cz = (sum(p[i] for p in outline) / len(outline) for i in (0, 1))
        m.flakes([([(x, -0.012, z) for x, z in outline], "#55525a")])
        worn = [(cx + (x - cx) * 0.93, cz + (z - cz) * 0.93) for x, z in outline]
        color = STONES[(k * 3 + luck.randint(0, 1)) % 4]
        stone(m, worn, 0.075 * luck.uniform(0.8, 1.2), color, ((1, 0), (0.98, 0.55), (0.88, 0.9), (0.7, 1)))


def fish_skeleton(m):
    """A big one, with its teeth and round bones, that swims to the left and hangs from ropes. Its backbone goes through the origin."""

    def bone(face):
        return mixed(BONE_DARK, BONE, 0.75 + 0.6 * face.normal.z)

    head = [(0.04, -0.05), (0.06, 0.08), (-0.03, 0.2), (-0.18, 0.27), (-0.35, 0.23), (-0.49, 0.09), (-0.57, -0.1), (-0.62, -0.28)]
    head += [(-0.53, -0.33), (-0.44, -0.2), (-0.31, -0.12), (-0.14, -0.1)]
    with m.at(0, -0.12):
        cushion(m, loop(head, 40), 0.24, bone, 0.84)
        with m.at(-0.27, -0.002, 0.06, tilt=90):  # a hollow eye with a thick rim
            m.lathe(
                [(0.1, 0), (0.092, 0.024), (0.076, 0.026), (0.066, 0.004), (0, 0.002)],
                lambda face: "#38342f" if face.normal.z > 0.9 or math.hypot(*face.calc_center_median().xy) < 0.073 else BONE,
            )
    for x, z, long, y in (
        (-0.57, -0.31, 0.14, -0.05),
        (-0.42, -0.18, 0.13, -0.07),
        (-0.3, -0.11, 0.17, -0.07),
        (-0.16, -0.09, 0.15, -0.06),
    ):
        for s in (-1, 1):
            with m.at(x + 0.02 * s, y * s, z + 0.03, tilt=180, lean=8):
                m.lathe([(0.042, 0), (0.036, long * 0.4), (0.018, long * 0.8), (0, long)], "#efe8d4", sides=12)
    m.tube(curve([(0, 0, 0.03), (0.3, 0, 0.05), (0.62, 0, 0.0)], 8), 0.04, bone, sides=10)
    for k in range(4):
        x, size = 0.15 + 0.145 * k, 1 - 0.16 * k
        with m.at(x, 0, 0.045 - 0.008 * k):
            m.ball(0.062 * size, bone, scale=(0.75, 1.1, 1), sides=14)
            for s in (-1, 1):
                rib = [(-0.03, 0, 0.17), (0.03, s * 0.1, 0.09), (0.055, s * 0.12, -0.05), (0.02, s * 0.08, -0.17), (-0.04, s * 0.04, -0.23)]
                line = curve([(a * size, b * size, c * size) for a, b, c in rib], 9)
                tapered(m, line[:5:2] + line[5:], (0.062 * size, 0.042 * size), bone, 10)
            with m.at(-0.03 * size, 0, 0.2 * size):
                m.ball(0.058 * size, bone, scale=(1.2, 1, 0.75), sides=12)
    tail = [(0.6, -0.035), (0.68, -0.05), (0.82, -0.2), (0.9, -0.19), (0.85, -0.02), (0.92, 0.16), (0.84, 0.19), (0.68, 0.06), (0.6, 0.035)]
    with m.at(0, -0.03):
        cushion(m, tail, 0.06, bone, 0.9)
    for a, b in (((-0.18, 0.26), (-0.1, 0.56)), ((0.12, 0.23), (0.02, 0.56)), ((0.4, 0.17), (0.3, 0.54))):
        m.tube([(a[0], 0, a[1]), (b[0], 0, b[1])], 0.0085, "#6e4a2c", sides=6)
        with m.at(a[0], 0, a[1]):
            m.ball(0.02, "#855c38", sides=8)


STROKES = {
    "1": [[(0.2, 0.8), (0.5, 1), (0.5, 0)]],
    "2": [[(0.05, 0.8), (0.4, 1), (0.75, 0.75), (0.05, 0), (0.85, 0.02)]],
    "3": [[(0.1, 0.95), (0.7, 0.9), (0.3, 0.55), (0.8, 0.3), (0.4, 0), (0.05, 0.12)]],
    "4": [[(0.6, 0), (0.6, 1), (0.05, 0.35), (0.9, 0.35)]],
    "5": [[(0.8, 1), (0.2, 1), (0.15, 0.55), (0.7, 0.5), (0.7, 0.1), (0.1, 0.02)]],
    "7": [[(0.05, 1), (0.8, 1), (0.3, 0)]],
    "8": [[(0.5, 0.5), (0.1, 0.75), (0.5, 1), (0.8, 0.75), (0.1, 0.25), (0.45, 0), (0.85, 0.25), (0.5, 0.5)]],
    "+": [[(0.1, 0.45), (0.8, 0.48)], [(0.45, 0.8), (0.44, 0.12)]],
    "=": [[(0.1, 0.62), (0.8, 0.65)], [(0.1, 0.32), (0.8, 0.34)]],
    "x": [[(0.1, 0.65), (0.7, 0.1)], [(0.7, 0.68), (0.1, 0.08)]],
    "y": [[(0.1, 0.65), (0.4, 0.2)], [(0.75, 0.68), (0.2, -0.25)]],
    " ": [],
}
"""How the characters on the board are drawn, each line through its points, one wide and high."""


def chalk(m, points, r=0.0042, smooth=0):
    """A line by hand on a board that faces -Y."""
    line = [(x, 0, z) for x, z in points]
    m.tube(curve(line, smooth) if smooth else line, r, CHALK, sides=5)


def chalk_text(m, text, x, z, size, seed=0):
    """Characters of STROKES, none quite straight."""
    luck = Random(seed)
    for k, letter in enumerate(text):
        with m.at(x + k * size * 0.78, 0, z + luck.uniform(-0.06, 0.06) * size, lean=luck.uniform(-6, 6)):
            for line in STROKES[letter]:
                chalk(m, [(a * size * 0.6, b * size) for a, b in line], smooth=3 * len(line) if letter in "2358" else 0)


def blackboard(m, w, h):
    """On a wall that faces -Y, by its middle."""
    block(m, 0, -0.02, -h / 2 - 0.09, w + 0.18, 0.04, h + 0.18, "#4a2f1d", 0.012)
    for z in (-h / 2 - 0.09, h / 2):
        with m.at(0, -0.045, z):
            beam(m, w + 0.18, 0.06, 0.09, "#75492b", 3, 0.016, 4, 2, ("front",))
    for s in (-1, 1):
        with m.at(s * (w / 2 + 0.045), -0.045, -h / 2):
            beam(m, 0.09, 0.055, h, "#6c4226", 5 + s, 0.014, 3, 1, ("front",))
    rows = [[(-w / 2 + w * i / 12, -0.045, -h / 2 + h * k / 6) for i in range(13)] for k in range(7)]
    m.sheet(rows, lambda p: mixed("#2b3533", "#465450", 0.6 * max(0, 1 - math.hypot(p.x / w * 1.7, p.z / h * 1.6))), blend=True)
    with m.at(0, -0.047):
        chalk_text(m, "7+5=12", -0.42, 0.17, 0.13, 1)
        chalk(m, [(-0.44, 0.125), (0.02, 0.135), (0.12, 0.13)])
        chalk_text(m, "3x4=", -0.4, -0.05, 0.11, 2)
        chalk_text(m, "8x=2y", -0.42, -0.26, 0.095, 3)
        with m.at(0.4, 0, 0.13):  # a circle cut into pieces, like a pizza
            chalk(m, [(0.15 * math.cos(a), 0.145 * math.sin(a) + 0.004 * math.sin(3 * a)) for a in (math.tau * k / 26 for k in range(27))])
            for a in (0.3, 1.5, 3.9):
                chalk(m, [(0, 0), (0.15 * math.cos(a), 0.145 * math.sin(a))])
        with m.at(0.03, 0, -0.29):  # a curve between two axes
            chalk(m, [(0, 0.26), (0.002, 0), (0.42, 0.004)])
            chalk(m, [(-0.015, 0.235), (0, 0.262), (0.015, 0.235)])
            chalk(m, [(0.395, 0.02), (0.422, 0.004), (0.395, -0.012)])
            chalk(m, [(0.02, 0.03), (0.1, 0.17), (0.2, 0.2), (0.28, 0.08), (0.38, 0.13)], smooth=16)
        with m.at(0.68, 0, 0.02):  # the parts of a fish, with their names
            chalk(m, [(0.15, 0.03), (0.06, 0.08), (-0.05, 0.06), (-0.1, 0), (-0.04, -0.06), (0.06, -0.075), (0.15, 0.06)], smooth=22)
            chalk(m, [(-0.05, 0.02), (-0.045, 0.02)], 0.007)
            for k in range(3):
                chalk(m, [(0.03 + k * 0.035, 0.03), (0.025 + k * 0.035, -0.03)])
            for k, long in enumerate((0.19, 0.13, 0.2)):
                line = [(-0.09 + long * i / 9, -0.15 - k * 0.055 + 0.008 * math.sin(i * 2.4 + k)) for i in range(10)]
                chalk(m, line, 0.0034)
    with m.at(0, -0.1, -h / 2 - 0.04):
        beam(m, w + 0.06, 0.1, 0.03, "#8a5a36", 7, 0.008, 3)
        block(m, 0, -0.045, 0.02, w + 0.06, 0.015, 0.022, "#8a5a36", 0.004)
        for x, turn, color in ((-0.55, 8, "#f4f3ea"), (-0.42, -12, "#f0d870"), (0.32, 5, "#f4f3ea")):
            with m.at(x, 0, 0.041, turn=turn), m.at(-0.03, lean=90):
                m.cyl(0.0095, 0.07, color, sides=8)
        with m.at(0.6, 0, 0.03, turn=-6):  # a sponge
            m.box(0.13, 0.065, 0.02, "#7a4a2c", bevel=0.004)
            block(m, 0, 0, 0.02, 0.125, 0.06, 0.035, "#d8cfa8", 0.01)


def arched_bookcase(m, w, h):
    """Tall, with a round top, on the origin, its front toward -Y."""
    wood, light, deep, r = "#96633a", "#b57f4c", 0.24, w / 2
    foot = h - r
    round_top = [(r * math.cos(a), foot + r * math.sin(a)) for a in (math.pi * k / 16 for k in range(17))]
    outline = [(-r, 0), (r, 0), *round_top]
    with m.at(0, -0.03):
        m.slab([(x * 0.95, z * 0.98) for x, z in outline], 0.02, "#4e3220", back_face=True)
    inner = [(x * 0.87, foot + (z - foot) * 0.87) for x, z in round_top]
    around = [(r, 0.0), *round_top, (-r, 0.0)]
    within = [(r * 0.87, 0.0), *inner, (-r * 0.87, 0.0)]
    for (a, b), (c, e) in zip(itertools.pairwise(around), itertools.pairwise(within), strict=True):
        ring = [a, b, e, c]
        m.loft(
            [[(x, y, z) for x, z in ring] for y in (0, -deep)],
            lambda face: light if face.normal.y < -0.5 else wood,
            open_ends=(True, False),
        )
    block(m, 0, -deep / 2, 0, w + 0.03, deep + 0.03, 0.08, wood, 0.012)
    shelves = [0.08 + (foot + 0.03 - 0.08) * k / 3 for k in range(4)]
    colors = (
        ("#2f62b0", "#d8a83a", "#3f86c8"),
        ("#3aa648", "#2c7f3c", "#e0b84a"),
        ("#6a2f8c", "#8a4ab0", "#c04a3a"),
        ("#d8a83a", "#b8632e"),
    )
    for k, z in enumerate(shelves):
        block(m, 0, -deep / 2 + 0.005, z - 0.025, w * 0.88, deep - 0.02, 0.026, light, 0.004)
        room = 0.17 if k == 3 else shelves[1] - shelves[0] - 0.06
        luck, x, palette = Random(k * 3 + 2), -w * (0.27 if k == 3 else 0.41), colors[k]
        end = w * (0.22 if k == 3 else 0.1 if k == 1 else 0.3)
        while x < end:
            thick = luck.uniform(0.026, 0.046)
            with m.at(x + thick / 2, -0.13 + luck.uniform(-0.01, 0.01), z, lean=luck.uniform(-1, 1)):
                study.book(m, thick, 0.13, room * luck.uniform(0.74, 0.98), luck.choice(palette), luck.randint(0, 99))
            x += thick + 0.003
        if k == 1:
            with m.at(w * 0.28, -0.13, z):
                study.pile(m, palette, 2)
        elif k < 3:
            with m.at(x + 0.035, -0.13, z, lean=-16):
                study.book(m, 0.034, 0.13, room * 0.85, palette[0], 5)


def class_chair(m, kind):
    """Teal, on a frame of bent steel pipe, facing -Y."""
    steel = "#a9b2b8"
    for s in (-1, 1):
        x = s * 0.085
        m.tube(
            bent([(x, -0.1, 0.008), (x, -0.085, SEAT - 0.032), (x, 0.07, SEAT - 0.032), (x * 1.06, 0.12, 0.008)], 0.025, 3), 0.0105, steel
        )
        m.tube(bent([(x, -0.02, SEAT - 0.034), (x, 0.1, SEAT - 0.03), (x * 0.9, 0.135, SEAT + 0.12)], 0.03, 3), 0.0105, steel)
        for y in (-0.1, 0.12):
            with m.at(x * (1.06 if y > 0 else 1), y):
                m.cyl(0.015, 0.014, "#30363a", sides=10)
    with m.at(z=SEAT - 0.024):
        study.rounded(m, 0.235, 0.22, 0.024, 0.07, lambda face: TEAL_LIGHT if face.normal.z > 0.5 else "#2b8583")
    chair_back(m, ((-0.1, 0.05), (0.1, 0.05), (0.122, 0.21), (0.1, 0.235), (-0.1, 0.235), (-0.122, 0.21)), TEAL, "#2f7d77")
    m.spot(kind, y=-0.05, z=SEAT)


def chair_back(m, outline, color, edge):
    """A plate bent around whoever leans on it, by its outline (x, over the seat)."""

    def ring(out, share):
        return [(x * share, 0.13 - 2.6 * x * x + out + 0.12 * (z - 0.05), SEAT + 0.14 + (z - 0.14) * share) for x, z in outline]

    rings = [ring(out, share) for out, share in ((0.022, 0.95), (0.016, 1), (0.004, 1), (0, 0.95))]
    m.loft(rings, lambda face: color if abs(face.normal.y) > 0.75 else edge)


def canteen_chair(m, kind=None):
    """In one piece of bent blue wood with a slot in its back, on thin steel legs. Faces -Y."""
    light = mixed(BLUE_TEAL, "#ffffff", 0.22)
    for x, y in itertools.product((-0.085, 0.085), (-0.085, 0.085)):
        m.tube([(x * 0.85, y * 0.8, SEAT - 0.02), (x * 1.15, y * 1.2, 0.012)], 0.011, "#b4bcc0")
        with m.at(x * 1.15, y * 1.2):
            m.cyl(0.018, 0.018, "#4a5258", sides=10)
    side = [(-0.115, -0.028), (-0.12, -0.008), (-0.09, 0.0), (0.08, 0.0), (0.115, 0.03), (0.13, 0.08)]
    low = [(y + 0.02 * (k > 3), z - 0.022) for k, (y, z) in enumerate(side)]
    m.loft(
        [[(x, y, SEAT + z) for y, z in [*side, *low[::-1]]] for x in (0.112, -0.112)],
        lambda face: light if face.normal.z > 0.6 else BLUE_TEAL,
    )
    for x1, x2, z1, z2 in (
        (-0.112, 0.112, 0.07, 0.13),
        (-0.112, 0.112, 0.18, 0.245),
        (-0.112, -0.055, 0.12, 0.19),
        (0.055, 0.112, 0.12, 0.19),
    ):
        ring = [(x1, z1), (x2, z1), (x2, z2), (x1, z2)]
        m.loft(
            [[(x, 0.123 + 0.18 * (z - 0.07) + y, SEAT + z) for x, z in ring] for y in (0.024, 0)],
            lambda face: light if face.normal.z > 0.6 else BLUE_TEAL,
        )
    if kind:
        m.spot(kind, y=-0.05, z=SEAT)


def pencil(m, turn, color="#eaa82c"):
    """Lies on the origin."""
    with m.at(z=0.007, turn=turn), m.at(-0.05, lean=90):
        m.cyl(0.0065, 0.09, color, sides=6)
        with m.at(z=0.09):
            m.cyl(0.0065, 0.016, "#ecd2a4", top=0.0012, sides=6)
        with m.at(z=-0.012):
            m.cyl(0.0068, 0.012, "#d8685a", sides=6)


def crumpled(m, r, seed=0):
    """A ball of paper that lies on the origin."""
    luck, points = Random(seed), []
    for k in range(26):
        z, a = 1 - 2 * (k + 0.5) / 26, k * 2.4
        far = r * luck.uniform(0.78, 1.12)
        points.append((far * math.sqrt(1 - z * z) * math.cos(a), far * math.sqrt(1 - z * z) * math.sin(a), r * 0.85 + far * z * 0.85))
    m.hull(points, lambda face: mixed("#c9ccd0", "#ffffff", 0.5 + 0.5 * face.normal.z), lambda face: "#e3e3de", 0.002)


def class_desk(m, k):
    """For two, with what they left on it."""
    w, deep, wood = 0.98, 0.38, "#7a4c30"
    for x, y in itertools.product((-1, 1), repeat=2):
        with m.at(x * (w / 2 - 0.07), y * (deep / 2 - 0.05)):
            top, foot = 0.025, 0.018
            m.loft(
                [
                    [(a * r + x * out, b * r + y * out * 0.6, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    for r, out, z in ((foot, 0.035, 0), (top, 0, TABLE - 0.03))
                ],
                wood,
            )
    block(m, 0, 0, TABLE - 0.085, w - 0.12, deep - 0.09, 0.055, "#8a5a3a", 0.006)
    with m.at(z=TABLE - 0.032):
        study.rounded(m, w, deep, 0.03, 0.035, lambda face: "#d3caa8" if face.normal.z > 0.5 else "#a39a78")
    with m.at(z=TABLE):
        for x, y, turn, thing in (
            ((-0.3, 0.09, 12, "sheets"), (-0.05, -0.05, 24, "pencil"), (0.12, 0.1, 0, "ball"), (0.36, 0.05, -140, "plane")),
            ((-0.24, 0.02, -8, "open"), (0.1, 0.09, -40, "pencil"), (0.31, 0.05, 9, "sheets")),
            ((-0.31, 0.04, 6, "sheets"), (-0.03, 0.02, 68, "pencil"), (0.03, 0.03, 60, "pencil"), (0.32, 0.06, -14, "pile")),
            ((-0.3, 0.07, 14, "pile"), (-0.08, -0.05, 32, "pencil"), (0.26, 0.02, 6, "open")),
        )[k]:
            with m.at(x, y, turn=turn):
                if thing == "sheets":
                    study.sheets(m, 3, seed=k)
                elif thing == "open":
                    study.open_book(m, ("#7a3a8c", "#2f62b0")[k % 2], 0.95)
                elif thing == "pencil":
                    pencil(m, 0)
                elif thing == "ball":
                    crumpled(m, 0.036, 4)
                elif thing == "plane":
                    with m.at(z=0.008, scale=0.42):
                        paper_plane(m)
                else:
                    study.pile(m, (("#c9862e", "#2f5fae"), ("#a8702e", "#c0392e"))[k % 2], k)
    for s in (-1, 1):
        with m.at(s * 0.25, -0.32, turn=180 + (0, -7, 5, 0)[k] * s):
            class_chair(m, "study")


def bench(m):
    """Below the window, of red wood with a top of gray stone, and what a class finds out things with."""
    y1, y2 = -0.72, D / 2 - 0.02
    with m.at(-W / 2, (y1 + y2) / 2, turn=90):
        long = y2 - y1
        block(m, 0, -0.15, 0, long, 0.3, BENCH - 0.05, RED_WOOD)
        for k in range(8):
            with m.at((k + 0.5) * long / 8 - long / 2, -0.305, 0.06):
                m.box(long / 8 - 0.03, 0.02, BENCH - 0.15, mixed(RED_WOOD, "#d08a6a", 0.12 + 0.12 * (k % 2)), bevel=0.008)
                block(m, 0, -0.012, 0.16, 0.08, 0.02, 0.014, "#4a2418", 0.004)
        block(m, 0, -0.165, 0, long, 0.31, 0.05, "#5c2c1e")
        block(m, 0, -0.17, BENCH - 0.05, long, 0.36, 0.05, lambda face: "#b4b6b4" if face.normal.z > 0.5 else "#8b8d8d", 0.012)
        with m.at(-long / 2, -0.17, BENCH):
            for x, y, size, color, is_round in (
                (2.14, 0.02, 0.078, "#f0702a", False),
                (2.33, -0.05, 0.06, "#3a78d8", True),
                (2.45, 0.07, 0.062, "#46bcae", True),
                (2.66, -0.02, 0.085, "#a878c0", True),
            ):
                with m.at(x, y):
                    flask(m, size, color, is_round)
            with m.at(1.92, -0.06):
                pencil(m, 14)
            with m.at(1.62, 0.02, turn=5):
                study.open_book(m, "#2f8a5a", 0.95)
            with m.at(1.22, 0.02):  # tadpoles, or whatever lives in a jar
                m.lathe([(0.085, 0), (0.1, 0.02), (0.1, 0.13), (0, 0.13)], "#49c0b8", sides=20, material="glass")
                m.lathe([(0.105, 0), (0.108, 0.17), (0.09, 0.2)], "#bfe8e6", sides=20, material="glass", open_ends=(True, True))
                with m.at(z=0.2):
                    m.lathe([(0.094, 0), (0.096, 0.03), (0.02, 0.036), (0.018, 0.06), (0, 0.062)], "#6e7a80", sides=18)
            with m.at(0.72, 0.0):
                terrarium(m, 0.56, 0.26, 0.24)
            with m.at(0.2, 0.0, turn=-12):
                study.pile(m, ("#c0392e", "#d8a83a", "#2f62b0"), 1)


def terrarium(m, w, deep, h):
    """A glass box with earth, moss, stones and ferns, under a lid of wire that is half open."""
    luck, iron = Random(3), "#3f5046"
    block(m, 0, 0, 0, w, deep, 0.018, iron, 0.004)
    block(m, 0, 0, 0.018, w - 0.02, deep - 0.02, 0.045, "#6b4a30")
    for _ in range(16):
        with m.at(luck.uniform(-0.44, 0.44) * w, luck.uniform(-0.38, 0.38) * deep, 0.066):
            m.ball(luck.uniform(0.02, 0.042), luck.choice(("#5a9a3c", "#79b84c", "#4a8436")), scale=(1.2, 1, 0.6), sides=8)
    blades = []
    for _ in range(46):
        x, y, a = luck.uniform(-0.42, 0.42) * w, luck.uniform(-0.3, 0.35) * deep, luck.uniform(0, math.tau)
        high, out, wide = luck.uniform(0.07, 0.15), luck.uniform(0.01, 0.05), 0.008
        side = (wide * math.sin(a), -wide * math.cos(a))
        tip = (x + out * math.cos(a), y + out * math.sin(a), 0.07 + high)
        points = [(x - side[0], y - side[1], 0.06), (x + side[0], y + side[1], 0.06), tip]
        color = luck.choice(("#57b04a", "#3c8c3a", "#8acc5a"))
        blades += [(points, color), (points[::-1], mixed(color, "#1c4020", 0.3))]
    m.flakes(blades)
    with m.at(0.12, -0.05, 0.075):
        m.ball(0.04, "#9a9890", scale=(1.3, 0.9, 0.7), sides=10)
    block(m, 0, 0, 0.02, w - 0.008, deep - 0.008, h - 0.03, "#bfeadd", material="glass")
    for x, y in itertools.product((-1, 1), repeat=2):
        block(m, x * (w / 2 - 0.006), y * (deep / 2 - 0.006), 0, 0.014, 0.014, h, iron)
    for y in (-1, 1):
        block(m, 0, y * (deep / 2 - 0.006), h - 0.012, w, 0.016, 0.016, iron)
    for x in (-1, 1):
        block(m, x * (w / 2 - 0.006), 0, h - 0.012, 0.016, deep, 0.016, iron)
    with m.at(-0.1, 0.03, h + 0.006, turn=7):
        block(m, 0, 0, 0, w * 0.66, deep * 0.9, 0.012, "#52695a", 0.004)
        for k in range(9):
            block(m, (k - 4) * w * 0.07, 0, 0.012, 0.007, deep * 0.8, 0.004, "#88a290")


def teachers_desk(m):
    """Of red wood, its front with panels toward the class at -Y."""
    w, deep, dark = 0.74, 0.42, "#6e3222"
    block(m, 0, 0.01, 0, w - 0.08, deep - 0.1, 0.05, "#4e2418", 0.006)
    block(m, 0, 0.01, 0.04, w - 0.1, deep - 0.08, TABLE - 0.07, RED_WOOD, 0.01)
    for s in (-1, 1):
        for y in (-1, 1):
            block(m, s * (w / 2 - 0.055), 0.01 + y * (deep / 2 - 0.05), 0, 0.055, 0.055, TABLE - 0.03, dark, 0.008)
        with m.at(s * 0.155, -deep / 2 + 0.042, 0.07):
            m.box(0.25, 0.02, TABLE - 0.135, dark, bevel=0.006)
            with m.at(0, -0.008, 0.02):
                beam(m, 0.2, 0.016, TABLE - 0.175, "#a35a42", s + 3, 0.007, 3, sides=("front",))
    with m.at(z=TABLE - 0.035):
        beam(m, w, deep, 0.035, "#9c513c", 2, 0.012, 6, 1)
    with m.at(z=TABLE):
        with m.at(-0.26, 0.08):
            study.pencils(m, "#f1efe8")
        with m.at(0.08, -0.03, turn=-14):
            study.sheets(m, 3, seed=8)
        with m.at(0.28, 0.09, 0.036):
            m.ball(0.036, "#d6382c", scale=(1.05, 1.05, 0.92), sides=14)
            m.tube([(0, 0, 0.028), (0.006, 0, 0.05)], 0.004, "#5a3a20", sides=5)
            m.flakes([([(0.004, 0, 0.042), (0.03, -0.012, 0.05), (0.04, 0, 0.054), (0.03, 0.012, 0.05)], "#5aa83e")])


def wooden_chair(m, seat=0.2):
    """With a round back on four rods, facing -Y."""
    wood, light = "#8a5a30", "#b07c48"
    for x, y in itertools.product((-1, 1), repeat=2):
        m.tube([(x * 0.085, y * 0.08, seat - 0.01), (x * 0.12, y * 0.12, 0)], 0.015, wood)
    m.tube([(-0.105, -0.0, seat * 0.42), (0.105, 0, seat * 0.42)], 0.01, wood)
    with m.at(z=seat - 0.02):
        study.rounded(m, 0.27, 0.25, 0.028, 0.07, lambda face: light if face.normal.z > 0.5 else wood)
    hoop = [(-0.11, 0.1, seat), (-0.135, 0.13, seat + 0.17), (-0.08, 0.155, seat + 0.3), (0, 0.16, seat + 0.33)]
    m.tube(curve([*hoop, *((-x, y, z) for x, y, z in hoop[-2::-1])], 17), 0.018, light, sides=10)
    for x in (-0.06, -0.02, 0.02, 0.06):
        m.tube([(x * 0.9, 0.1, seat), (x * 1.15, 0.155, seat + 0.32 - 20 * x * x * 0.6)], 0.0085, wood, sides=6)


def ceiling_fan(m):
    """Blue. The game turns its blades."""
    m.cyl(0.018, 0.16, "#59616c", sides=10)
    with m.at(z=-0.06):
        m.lathe([(0.03, 0), (0.075, 0.012), (0.088, 0.05), (0.07, 0.085), (0.02, 0.1), (0, 0.1)], "#aeb8c4", sides=20)
        with m.at(z=-0.022):
            m.ball(0.036, "#dfe6ec", scale=(1, 1, 0.7), sides=12)
        with m.piece("fan"):
            for k in range(4):
                with m.at(turn=k * 90 + 45), m.at(0, 0, 0.035, tilt=9):
                    blade = loop(
                        [(0.07, -0.02), (0.17, -0.075), (0.36, -0.088), (0.42, 0.0), (0.36, 0.088), (0.17, 0.075), (0.07, 0.02)], 28
                    )
                    m.loft([[(x, y, z) for x, y in blade] for z in (0, 0.012)], "#3f74ac")
                    for z in (-0.002, 0.0125):
                        ring = [(0.24 + (x - 0.24) * 0.84, y * 0.76) for x, y in blade]
                        m.loft([[(x, y, a) for x, y in ring] for a in (z, z + 0.0015)], "#7db0dc")


# --- the canteen ---


def banner(m, text, w):
    """Green cloth hung up by two corners, which hang down in folds, on a wall that faces -Y. The origin is the middle of its top."""
    high, count, sag = 0.23, 24, 0.13

    def hang(x):
        return -sag * (1 - (2 * x / w) ** 2)

    def cloth(p):
        return mixed("#1f7a30", "#46b84e", 0.5 + 9 * (-0.035 - p.y))

    rows = []
    for j in range(6):
        row = []
        for i in range(count + 1):
            x = w * (i / count - 0.5)
            fold = 0.012 * math.sin(i * 1.9 + j * 0.5) * (1 - j / 9) + 0.02 * (abs(2 * x / w) ** 4) * math.sin(i * 2.9)
            row.append((x * (1 - 0.05 * (1 - j / 5)), -0.035 + fold, hang(x) - high * (1 - j / 5)))
        rows.append(row)
    m.sheet(rows, cloth, smooth=True, blend=True)
    for s in (-1, 1):
        long, rows = 0.36, []
        for j in range(5):
            t = 1 - j / 4
            row = [
                (
                    s * w / 2 + (i / 8 - 0.5) * (0.07 + 0.09 * t),
                    -0.045 + 0.02 * math.sin(i * 2.4),
                    0.02 - long * t * (1 - 0.3 * abs(i / 8 - 0.4)),
                )
                for i in range(9)
            ]
            rows.append(row)
        m.sheet(rows, cloth, smooth=True, blend=True)
        with m.at(s * w / 2, -0.05, 0.02):
            m.ball(0.036, "#58c85e", scale=(1.15, 0.8, 0.8), sides=12)
    step = (w - 0.26) / len(text)
    for k, letter in enumerate(text):
        x = (k + 0.5 - len(text) / 2) * step
        if letter != " ":
            with m.at(x, -0.062, hang(x) - high * 0.5, lean=-math.degrees(math.atan(8 * sag * x / w**2))):
                m.text(letter, 0.115, "#f3f5e6", depth=0.012, bold=0.022)


def notes(m):
    """Sheets of green and white paper, one with a heart and a ball, stuck over each other."""
    for x, z, w, h, lean, color, y in (
        (-0.27, 0.04, 0.3, 0.3, -7, "#8be07c", -0.006),
        (0.27, 0.05, 0.34, 0.36, 10, "#96d44c", -0.006),
        (-0.38, -0.17, 0.17, 0.2, 5, "#f1efe2", -0.008),
        (0.42, -0.2, 0.18, 0.16, -8, "#f4f2e6", -0.01),
        (0.02, -0.09, 0.46, 0.33, -4, "#4cae44", -0.014),
    ):
        with m.at(x, y, z, lean=lean):
            rows = [
                [(w * (i / 5 - 0.5), -0.022 * max(0, abs(i / 5 - 0.5) * 2 - 0.55) * (0.3 + k / 4), h * (k / 4 - 0.5)) for i in range(6)]
                for k in range(5)
            ]
            m.sheet(rows, color, smooth=True)
            with m.at(0, -0.006, h * 0.42, tilt=90):
                m.lathe([(0.013, 0), (0.012, 0.008), (0, 0.011)], ("#d8433a", "#e8c13c")[w > 0.2], sides=10)
            if color[1] == "f":  # some lines of writing
                for k in range(4):
                    long = w * (0.66 - 0.16 * (k % 2))
                    block(m, (long - w * 0.7) / 2, -0.006, h * (0.18 - 0.17 * k), long, 0.004, 0.009, "#7c8a80")
            if w > 0.4:
                turns = [math.tau * k / 28 for k in range(28)]
                heart = [
                    (
                        0.0062 * 16 * math.sin(a) ** 3,
                        0.0058 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)),
                    )
                    for a in turns
                ]
                with m.at(-0.1, -0.012, 0.01):
                    m.slab(heart[::-1], 0.008, "#e25a50")
                with m.at(0.13, -0.006, -0.01):
                    with m.at(tilt=90):
                        m.lathe([(0.075, 0), (0.072, 0.006), (0, 0.009)], "#f4f4f0", sides=24)
                    for k in range(6):
                        a = math.tau * k / 5 + 0.3
                        far = 0.052 if k < 5 else 0
                        with m.at(far * math.cos(a), -0.0092, far * math.sin(a)):
                            dot(m, 0.017 if k < 5 else 0.022, "#4a5058", corners=6)


def stage(m):
    """A round one against the back wall, with a microphone on a stand."""
    x, y, r, h = STAGE
    with m.at(x, y):
        around = [(r * math.cos(a), r * math.sin(a)) for a in (math.pi + math.pi * k / 40 for k in range(41))]
        outline = [(-r, D / 2 - y), *around, (r, D / 2 - y)]
        m.loft([[(a, b, z) for a, b in outline] for z in (0, h - 0.022)], "#7a4a2c")
        m.loft([[(a * 1.03, b * 1.03, z) for a, b in outline] for z in (h - 0.028, h - 0.006)], "#a8744a")
        planks = 7
        for k in range(planks):  # across, each cut to the curve
            a, b = (-r + 2 * r * (k + e) / planks for e in (0.012, 0.988))
            xs = [a + (b - a) * i / 5 for i in range(6)]
            low = [(v, -math.sqrt(max(0, (r * 1.02) ** 2 - v * v)), h) for v in xs]
            m.sheet([low, [(v, D / 2 - y, h) for v in xs]], PLANKS[k * 3 % 4])
        m.spot("announce", 0.06, -0.2, h)
        with m.at(0.02, -0.46, h):
            standing_microphone(m)


def standing_microphone(m):
    """As high as a penguin's beak, tilted toward whoever stands behind it at +Y, its red cord hanging down in a loop."""
    dark = "#3a3e46"
    m.lathe([(0.075, 0), (0.076, 0.012), (0.03, 0.024), (0.014, 0.03), (0, 0.03)], dark, sides=22)
    m.cyl(0.0095, 0.22, "#9aa2aa", sides=10)
    with m.at(z=0.21):
        m.cyl(0.015, 0.03, dark, sides=10)
    with m.at(0, 0.0, 0.245, tilt=-52):
        m.lathe([(0.012, -0.05), (0.017, 0.02), (0.022, 0.05), (0.031, 0.052), (0.031, 0.062)], dark, sides=16)
        with m.at(z=0.085):
            m.ball(0.036, "#6b727c", sides=16)
            m.lathe([(0.0365, -0.005), (0.038, 0), (0.0365, 0.005)], "#c3c9cf", sides=16)
    cord = [(0, -0.035, 0.21), (-0.05, -0.06, 0.2), (-0.09, -0.04, 0.1), (-0.05, -0.02, 0.03), (-0.13, 0.02, 0.008), (-0.24, 0.1, 0.008)]
    m.tube(curve([*cord, (-0.3, 0.34, 0.008), (-0.34, 0.7, 0.008)], 40), 0.0085, "#d8483e", sides=6)


def food(m, w, deep, kind, seed):
    """What fills a tray, its middle on the origin."""
    luck = Random(seed)
    if kind == "fries":
        block(m, 0, 0, 0, w * 0.94, deep * 0.94, 0.012, "#d8a938")
        for _ in range(85):
            place = (luck.uniform(-0.42, 0.42) * w, luck.uniform(-0.4, 0.4) * deep, luck.uniform(0.008, 0.035))
            with m.at(*place, turn=luck.uniform(0, 180), tilt=luck.uniform(-14, 14)):
                m.box(0.075, 0.012, 0.012, luck.choice(("#f2d25a", "#e8be42", "#f7e07e")))
        return
    colors = {"beans": ("#e0662a", "#c94f20", "#ee8a3c"), "salad": ("#6dbb45", "#4f9e38", "#8fd05a", "#dd4b33")}[kind]
    block(m, 0, 0, 0, w * 0.94, deep * 0.94, 0.012, mixed(colors[0], "#401808", 0.25))
    for _ in range(54):
        with m.at(luck.uniform(-0.43, 0.43) * w, luck.uniform(-0.42, 0.42) * deep, luck.uniform(0.008, 0.024)):
            m.ball(luck.uniform(0.016, 0.026), luck.choice(colors), scale=(1.25, 1, 0.75), sides=7)


def hot_counter(m, long):
    """Steel, open trays of hot food sunk into its top, with rails before it to push one's own along. Guests stand at -Y."""
    deep, h, red = 0.4, 0.38, "#99543f"
    block(m, 0, 0.0, 0, long - 0.04, deep - 0.06, 0.05, "#3c4246")
    m.box(long, deep - 0.05, h - 0.12, red, bevel=0.008)
    count = 5
    for k in range(count):
        with m.at((k + 0.5) * long / count - long / 2, -deep / 2 + 0.018, 0.06):
            m.box(long / count - 0.03, 0.018, h - 0.21, ("#b56a50", "#a85f47")[k % 2], bevel=0.006)
    block(m, 0, 0, h - 0.13, long + 0.01, deep - 0.02, 0.025, STEEL_DARK, 0.004)
    # The top around its three openings, and the sides and bottom of each.
    third = (long - 0.06) / 3
    holes = []
    for k in range(3):
        x, w, d2 = (k - 1) * third, third - 0.055, deep - 0.11
        outline = [(x - w / 2, -d2 / 2), (x + w / 2, -d2 / 2), (x + w / 2, d2 / 2), (x - w / 2, d2 / 2)]
        holes.append(outline)
        for (ax, ay), (bx, by) in itertools.pairwise([*outline, outline[0]]):
            m.sheet([[(bx, by, z), (ax, ay, z)] for z in (h - 0.08, h)], STEEL_DARK)
        with m.at(x, 0, h - 0.08):
            f.flat(m, w, d2, STEEL_DARK)
            food(m, w, d2, ("beans", "fries", "salad")[k], k)
        m.tube([(px, py, h + 0.001) for px, py in [*outline, outline[0]]], 0.0075, "#eef1f0", sides=6)
    xs, ys = ([-long / 2 + long * i / 10 for i in range(11)], [-deep / 2, -deep / 6, deep / 6, deep / 2])
    m.pierced([[(x, y, h) for x in xs] for y in ys], holes, STEEL)
    ring = [(-long / 2, -deep / 2), (long / 2, -deep / 2), (long / 2, deep / 2), (-long / 2, deep / 2)]
    m.loft(
        [[(x * k, y * k2, z) for x, y in ring] for k, k2, z in ((1, 1, h - 0.12), (1, 1, h - 0.0005))], "#a5acab", open_ends=(True, True)
    )
    m.tube([(x, y, h - 0.012) for x, y in [*ring, ring[0]]], 0.013, "#e2e6e4", sides=8)
    # Rails, on three arms, with a tray on them.
    for k in range(3):
        y = -deep / 2 - 0.03 - 0.034 * k
        m.tube([(-long / 2, y, h - 0.09), (long / 2, y, h - 0.09)], 0.0085, "#d5dad8", sides=8)
    for x in (-long / 2 + 0.12, 0, long / 2 - 0.12):
        block(m, x, -deep / 2 - 0.055, h - 0.115, 0.022, 0.11, 0.018, STEEL_DARK)
    with m.at(-long * 0.33, 0.02, h - 0.03, turn=24, lean=-24):
        tongs(m)
    with m.at(long * 0.34, 0.06, h - 0.02, turn=160, lean=-24):
        tongs(m)


def tongs(m):
    """Their tips on the origin, their handle toward +X."""
    for s in (-1, 1):
        m.tube([(0, s * 0.02, 0), (0.1, s * 0.017, 0.012), (0.21, s * 0.004, 0.0)], 0.0075, "#e6e9ea", sides=6)
    with m.at(0.21):
        m.ball(0.013, "#8a9296", sides=8)


def lunch_tray(m, w=0.24, deep=0.17, color="#a5683a"):
    """A brown one with a raised rim."""
    study.rounded(m, w, deep, 0.007, 0.025, color)
    line = [(w / 2 * a, deep / 2 * b, 0.009) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.tube(
        bent([(0, -deep / 2, 0.009), line[1], line[2], line[3], line[0], (0, -deep / 2, 0.009)], 0.022, 3),
        0.0065,
        mixed(color, "#ffffff", 0.2),
        sides=6,
    )


def kitchen(m):
    """The corner behind the counter: a worktop with a pot and bottles of sauce, a hood over it, and the round sign with a burger."""
    x1, x2, h = STAGE[0] + STAGE[2] + 0.05, W / 2, 0.46
    with m.at((x1 + x2) / 2, D / 2 - 0.15):
        w = x2 - x1
        m.box(w, 0.28, h - 0.04, "#8a8f8c", bevel=0.006)
        for s in (-1, 1):
            block(m, s * w / 4, -0.14, 0.05, w / 2 - 0.03, 0.016, h - 0.13, "#a3a9a6", 0.007)
            block(m, s * 0.06, -0.155, h * 0.45, 0.014, 0.016, 0.1, "#e2e6e4", 0.004)
        block(m, 0, -0.01, h - 0.04, w, 0.32, 0.04, "#d3d2c4", 0.01)
        with m.at(-0.19, -0.01, h):
            pot(m)
        for k, (x, y, color) in enumerate(
            ((0.02, 0.0, "#e8c832"), (0.12, 0.05, "#d8402c"), (0.2, -0.03, "#c96a2a"), (0.29, 0.04, "#d8402c"))
        ):
            with m.at(x, y - 0.02, h):
                if k % 2:
                    bath.jar(m, color, "#e9e4d4", 0.12, 0.085)
                else:
                    sauce(m, color)
    with m.at(W / 2, 0.98, 1.34, turn=-90):
        hood(m, 0.96)
    with m.at(2.82, D / 2 - 0.06, 1.29, turn=-14):
        burger_sign(m, 0.25)


def hood(m, w):
    """Of steel plates over a stove, on a wall that faces -Y, with a pipe that leads up and ladles hanging from its rim."""
    deep, rim, high = 0.42, 0.075, 0.32
    top = ((-w * 0.3, -0.17), (w * 0.3, -0.17), (w * 0.3, 0), (-w * 0.3, 0))
    foot = ((-w / 2, -deep), (w / 2, -deep), (w / 2, 0), (-w / 2, 0))

    def plate(face):
        return "#b9c0be" if face.normal.z > 0.5 else "#8f9998" if abs(face.normal.x) > 0.5 else "#a6aeac"

    m.loft([[(x, y, z) for x, y in ring] for ring, z in ((foot, rim), (top, high))], plate, open_ends=(True, False))
    block(m, 0, -deep / 2, 0.012, w - 0.02, deep - 0.01, rim, "#6a7375")
    for x, y, wide, long in ((0, -deep, w + 0.03, 0.02), (-w / 2, -deep / 2, 0.02, deep), (w / 2, -deep / 2, 0.02, deep)):
        block(m, x, y, 0, wide, long, 0.028, "#e4e8e6", 0.006)
        block(m, x, y, rim - 0.012, wide, long, 0.022, "#e4e8e6", 0.006)
    # Seams from the rim up to the pipe, with rivets beside them.
    for share in (-0.5, -0.17, 0.17, 0.5):
        a, b = Vector((share * w, -deep, rim)), Vector((share * w * 0.6, -0.17, high))
        m.tube([tuple(a), tuple(b)], 0.0075, "#d7dcda", sides=6)
        for k in range(1, 5) if abs(share) < 0.4 else ():
            for s in (-1, 1):
                with m.at(*(a.lerp(b, k / 5) + Vector((s * 0.022, -0.002, 0.002)))):
                    m.ball(0.0065, "#eef1f0", sides=6)
    with m.at(0, -0.09, high - 0.01):
        m.lathe([(0.085, 0), (0.085, 0.02), (0.07, 0.03), (0.07, 0.2), (0.08, 0.205), (0.08, 0.235), (0.07, 0.24)], plate, sides=20)
    for k in range(3):
        with m.at((k - 1) * 0.27, -deep + 0.03, -0.002):
            m.tube([(0, 0, 0), (0, 0, -0.17)], 0.006, "#cdd3d3", sides=5)
            with m.at(z=-0.19):
                m.ball(0.034, "#dfe4e4", scale=(1, 0.5, 0.8), sides=10)


def pot(m):
    """Of dark steel with two handles, something brown that has run over, and a ladle in it."""
    r, h = 0.095, 0.15
    m.lathe(
        [(r * 0.95, 0), (r, 0.012), (r, h), (r * 1.07, h + 0.006), (r * 1.04, h + 0.014), (r * 0.9, h + 0.008), (r * 0.9, h - 0.02)],
        "#5c6166",
        sides=24,
        open_ends=(True, True),
    )
    with m.at(z=h - 0.022):
        m.lathe([(r * 0.91, 0), (r * 0.5, 0.006), (0, 0.004)], "#a8561f", sides=20)
    drip = [(-0.02, 0.0), (-0.012, -0.05), (0, -0.075), (0.012, -0.04), (0.022, -0.055), (0.032, 0.0)]
    m.flakes([([(x, -r - 0.004, h + z) for x, z in drip], "#b5602a")])
    for s in (-1, 1):
        m.tube(
            bent(
                [
                    (s * r, -0.03, h - 0.035),
                    (s * (r + 0.035), -0.03, h - 0.03),
                    (s * (r + 0.035), 0.03, h - 0.03),
                    (s * r, 0.03, h - 0.035),
                ],
                0.012,
                3,
            ),
            0.008,
            "#8b9196",
            sides=6,
        )
    m.tube([(0.02, 0.02, h - 0.03), (-0.1, 0.03, h + 0.14), (-0.125, 0.03, h + 0.15), (-0.135, 0.03, h + 0.13)], 0.0075, "#cfd4d4", sides=6)


def sauce(m, color):
    """A bottle to squeeze, with a pointed lid."""
    m.lathe([(0.034, 0), (0.037, 0.012), (0.037, 0.09), (0.026, 0.115), (0, 0.115)], color, sides=16)
    with m.at(z=0.112):
        m.lathe([(0.028, 0), (0.026, 0.014), (0.008, 0.04), (0.006, 0.058), (0, 0.058)], mixed(color, "#ffffff", 0.45), sides=14)


def burger_sign(m, r):
    """Round and pale blue, with a burger that stands out, facing -Y."""
    with m.at(tilt=90):
        m.lathe(
            [(r, 0), (r * 1.04, 0.015), (r, 0.035), (r * 0.9, 0.035), (r * 0.88, 0.022), (0, 0.022)],
            lambda face: "#a9d3e6" if face.normal.z > 0.9 and math.hypot(*face.calc_center_median().xy) < r * 0.88 else "#4d86a4",
            sides=36,
        )

    def layer(points, y, color):
        cushion(m, loop([(x * r, z * r) for x, z in points], 30), y * r, color, 0.9)

    with m.at(0, -0.09, -0.02):
        layer([(-0.5, -0.36), (-0.4, -0.52), (0, -0.55), (0.4, -0.52), (0.5, -0.36), (0.4, -0.3), (0, -0.3), (-0.4, -0.3)], 0.3, "#d08a44")
        layer(
            [(-0.6, -0.24), (-0.5, -0.36), (0, -0.37), (0.5, -0.36), (0.6, -0.24), (0.5, -0.14), (0, -0.13), (-0.5, -0.14)], 0.34, "#74401f"
        )
        with m.at(0, -0.012):
            zigzag = [(0.64, -0.06), (0.62, -0.14), (0.3, -0.13), (0.14, -0.3), (-0.05, -0.13), (-0.62, -0.14), (-0.64, -0.06)]
            m.loft([[(x * r, y, z * r) for x, z in zigzag[::-1]] for y in (0.05, 0)], "#f6c232")
            leaf = [(x / 10 * 0.68, -0.1 + 0.05 * math.sin(x * 2.2)) for x in range(-10, 11)]
            m.loft([[(x * r, y, z * r) for x, z in [*leaf, (0.62, 0.04), (-0.62, 0.04)]] for y in (0.06, -0.006)], "#5cb83e")
        layer([(-0.55, 0.04), (0, 0.0), (0.55, 0.04), (0.58, 0.18), (0.42, 0.42), (0, 0.55), (-0.42, 0.42), (-0.58, 0.18)], 0.36, "#e0984c")
        for x, z in ((-0.25, 0.34), (0, 0.42), (0.24, 0.33), (-0.1, 0.22), (0.13, 0.2), (0.36, 0.18), (-0.36, 0.17)):
            with m.at(x * r, -0.004, z * r, lean=40 * x):
                m.ball(0.014, "#f8e2b0", scale=(0.6, 0.5, 1), sides=8)


def hanging_lamp(m, r):
    """Wide and black, its light in two rings, on a chain. Its rim is level with the origin."""
    m.lathe(
        [(r * 0.94, 0.004), (r, 0), (r * 1.03, 0.02), (r, 0.075), (r * 0.62, 0.12), (r * 0.5, 0.16), (r * 0.2, 0.185), (0, 0.185)],
        lambda face: "#50545c" if face.normal.z > 0.6 else "#31343b",
        sides=30,
        open_ends=(True, False),
    )
    m.lathe([(r * 1.04, 0.012), (r * 1.07, 0.02), (r * 1.04, 0.03)], "#7a7f88", sides=30, open_ends=(True, True))
    with m.at(z=0.012):
        m.ball(r * 0.86, "#fff4c4", scale=(1, 1, 0.34), sides=24, material="glow")
    m.tube([(0, 0, 0.18), (0, 0, 0.32)], 0.012, "#31343b", sides=8)
    m.lamp(0, 0, -0.05, "#ffdf9a", strength=0.7, reach=1.3)


def canteen_table(m, k):
    """Round and white on a stout foot with bolts, with a lunch that somebody has left at the side where nobody sits."""
    r = 0.32
    m.lathe(
        [(0.2, 0), (0.205, 0.02), (0.17, 0.05), (0.09, 0.075), (0.075, 0.11), (0.075, 0.19), (0.16, TABLE - 0.05), (0, TABLE - 0.05)],
        lambda face: "#aeb6b8" if face.normal.z > 0.3 else "#8d9699",
        sides=28,
    )
    for i in range(6):
        a = math.tau * i / 6 + 0.52
        with m.at(0.17 * math.cos(a), 0.17 * math.sin(a), 0.03):
            m.lathe([(0.024, 0), (0.024, 0.02), (0.016, 0.03), (0, 0.032)], "#c6cccd", sides=12)
    with m.at(z=TABLE - 0.05):
        m.lathe(
            [(r * 0.9, 0), (r * 0.99, 0.006), (r * 1.01, 0.025), (r, 0.042), (r * 0.965, 0.05), (0, 0.05)],
            lambda face: "#eef6f3" if face.normal.z > 0.6 else "#b9c8c8",
            sides=40,
        )
    with m.at(z=TABLE):
        with m.at(0, -0.2, turn=(12, -10)[k]):
            pizza_plate(m)
        with m.at(0, 0.12):
            bath.soft_drink(m, "#5b4a86", "#ef9a3e", 0.15)
    for _ in f.around(m, 0.46, TABLES[k][2]):
        canteen_chair(m, "eat")
    for _ in f.around(m, 0.44, (180,)):
        canteen_chair(m)


def pizza_plate(m):
    """A slice on a plate."""
    m.lathe([(0.045, 0), (0.078, 0.009), (0.075, 0.012), (0.05, 0.006), (0, 0.006)], "#fafaf6", sides=24)
    with m.at(0, 0, 0.007, turn=30):
        slice_ = [(0, -0.062), (0.048, 0.035), (0, 0.045), (-0.048, 0.035)]
        m.loft([[(x, y, z) for x, y in slice_] for z in (0, 0.009)], lambda face: "#f0c44a" if face.normal.z > 0.5 else "#c98a40")
        m.tube(curve([(-0.05, 0.036, 0.009), (0, 0.048, 0.01), (0.05, 0.036, 0.009)], 7), 0.0095, "#c9863c", sides=8)
        for x, y in ((0, -0.02), (-0.018, 0.016), (0.02, 0.018)):
            with m.at(x, y, 0.009):
                m.cyl(0.0095, 0.002, "#c33c2a", sides=10)


# --- where one goes ---


def ways(m):
    y, _, _ = DOOR
    m.aisle((-3.62, -0.6, UP), (-3.39, y, UP), (-2.93, y, UP), (-2.52, y, LOW), (-1.41, y, LOW), (1.3, y, LOW))
    m.aisle((1.3, -1.2, LOW), (1.3, -0.93), (1.3, -0.2), (1.55, 0.22), (1.92, 0.42), (1.9, 0.84))
    enter = ((-1.41, -1.2, LOW), (-1.41, -0.93))
    for k, (x, desk) in enumerate(DESKS):  # up in between the two who sit there, from behind
        behind = desk - 0.605
        front = () if k % 2 == 0 else ((-1.41, -0.745),)
        m.side_way("desk" + "abcd"[k], *enter, *front, (-1.41, behind), (x, behind), (x, desk - 0.335))
    # To each chair from its side, not through its back.
    m.side_way("lefta", (1.3, -0.2), (0.78, 0.0), (0.7, 0.36))
    m.side_way("righta", (1.55, 0.22), (1.61, 0.39))
    m.side_way("leftb", (1.3, -0.93), (1.9, -0.86))
    m.side_way("rightb", (1.92, 0.42), (2.35, 0.29), (2.77, 0.1), (2.81, -0.2))
    m.side_way("stage", (1.9, 0.84), (1.78, 1.12), (1.52, 1.26), (1.54, 1.52, STAGE[3]))


def build(m):
    shell(m)
    floors(m)
    for side in (-1, 1):
        way_out(m, side)
    lockers(m)
    low_walls(m)
    pillars(m)
    ways(m)
    with m.at(2.15, DOOR[0], LOW):
        d.chat(m)

    y, z, w, h = CLASS_WINDOW
    with m.at(-W / 2, y, z, turn=90):
        stone_window(m, w, h, 0.17, 2, 3)
    bench(m)
    with m.at(-1.25, D / 2, 1.06):
        blackboard(m, 1.72, 0.76)
    with m.at(0.15, 1.94, turn=-50):
        arched_bookcase(m, 0.52, 1.36)
    for k, (x, y) in enumerate(DESKS):
        with m.at(x, y):
            class_desk(m, k)
    with m.at(-0.68, 1.33, turn=-9):
        teachers_desk(m)
        with m.at(0.03, 0.36, turn=-10):
            wooden_chair(m)
    m.spot("teach", -1.45, 1.86)
    # Both clear of what is written on the board.
    with m.at(-2.5, 1.5, 1.53, turn=-7, scale=0.86):
        fish_skeleton(m)
    with m.at(-1.25, 1.61, 1.91, scale=0.75):  # so far from the wall that it clears the garland at Christmas
        ceiling_fan(m)
    with m.at(-1.0, 1.98):  # PAPER_BASKET in src/sim/lessons.ts
        d.waste_basket(m, 0.11, "#4f7f7a", 2)
    for x, y, turn, color, pocket in ((-1.62, 1.02, 25, "#d94b3a", "#f0c42f"), (0.12, 1.02, -30, "#3f78c4", "#f4f4f4")):
        with m.at(x, y, turn=turn, scale=0.66):
            rucksack(m, color, pocket)

    x, z, w, h = CANTEEN_WINDOW
    with m.at(x, D / 2, z):
        stone_window(m, w, h, 0.13, 6, 4)
    with m.at(1.92, D / 2, 1.68):
        banner(m, "WELL DONE", 1.08)
    with m.at(1.95, D / 2, 1.12):
        notes(m)
    # What hangs on the walls to the sides: pressed leaves for the class, prizes and a clock for the canteen.
    for k, colors in enumerate((("#ece4c8", "#c8642c"), ("#cfe6c0", "#3a8a3e"), ("#ece4c8", "#c99a2e"))):
        with m.at(MID - 0.06, 0.4 + 0.42 * k, 1.05 + 0.04 * (k % 2), turn=-90, scale=1.5):
            leaf_picture(m, *colors)
        with m.at(MID + 0.06, 0.1 + 0.4 * k, 1.3 - 0.06 * (k % 2), turn=90):
            rosette(m, 0.1)
    with m.at(W / 2, *CLOCK, turn=-90):
        d.clock(m, 0.15)
    stage(m)
    with m.at(2.6, 1.1, turn=-90):
        hot_counter(m, 1.3)
        with m.at(0.42, -0.255, 0.3, turn=4):
            lunch_tray(m)
    kitchen(m)
    d.staff(m, 2.99, 1.0, turn=-90)
    m.spot("order", 2.17, 1.0, turn=90)
    for k, (x, y, _) in enumerate(TABLES):
        with m.at(x, y):
            canteen_table(m, k)
    for x, y in zip(LAMPS, (1.75, 1.8), strict=True):
        with m.at(x, y, 1.74, tilt=-38):
            hanging_lamp(m, 0.17)
