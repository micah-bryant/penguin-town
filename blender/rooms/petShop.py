"""Glass tubes for the pets along turquoise walls, a hutch, an ice cave and a workshop around a big round mat, and the till in
front on the left. The pets themselves are alive in the game: this marks where they live, and the round that some of them
race through the tubes."""

import itertools
import math

import decor as d
import furniture as f
import goods
from furniture import WALL_THICK, D, W
from lib import curve
from mathutils import Vector, noise
from plants import clumps
from rough import mixed
from shapes import (
    banister,
    beach_ball,
    bent,
    broad_step,
    corner,
    ellipse,
    flower,
    fuzzy,
    hazard,
    ice_around,
    icicle,
    lumps,
    lying,
    patch,
    round_bed,
    woolly,
)
from stagecraft import shades

H = 2.3
CREAM, CREAM_DARK = "#fbeab0", "#ead497"
TURQUOISE, TURQUOISE_DARK, TURQUOISE_LIGHT = "#5fe6d4", "#4accba", "#aaf8ea"
BLUE, YELLOW = "#6eb8e0", "#f2ca5c"
WOOD, WOOD_LIGHT, WOOD_DARK = "#a9713f", "#c98f57", "#6b4527"
GOLD, GOLD_LIGHT, GOLD_DARK = "#d9a52c", "#f4d468", "#8f640f"
STONE, STONE_SHADE = ("#ded8e8", "#d2cbde", "#c7bfd6"), "#75678c"
STEEL, STEEL_DARK = "#a3a5ab", "#5f6169"
RED = "#e0201c"
INK = "#1c1a20"

TUBE, HIGH = 0.23, 2.0
"""How thick the tubes are, from the middle, and how high they run."""
UP = 0.3
DOOR = (1.04, 1.24)
"""How high the front door is, and how wide and high its opening: PET_DOORS in src/render/roomParts.ts."""
MAT = (0.0, -0.45)
MAT_SIZE = (1.5, 1.12)


# --- walls and floor ---


def panels(x1, x2, holes):
    """What is left of a wall beside, below and above some openings, as (x1, x2, z1, z2)."""
    for a, b, low, high in holes:
        yield from ((x1, a, 0, H), (a, b, 0, low), (a, b, high, H))
        x1 = b
    yield x1, x2, 0, H


def wall(m, x1, x2, color, holes=()):
    """Painted in soft tones, along X and facing -Y."""
    for a, b, low, high in panels(x1, x2, holes):
        if b - a < 0.001 or high - low < 0.001:
            continue
        with m.at((a + b) / 2, WALL_THICK / 2, low):
            m.box(b - a, WALL_THICK, high - low, color(Vector((0, 0, 1.2))))
    # One sheet over all of them, or the shadows on it would change from one to the next.
    across, along = math.ceil((x2 - x1) / 0.18), math.ceil(H / 0.18)
    rows = [[(x1 + (x2 - x1) * i / across, H * k / along, 0) for i in range(across + 1)] for k in range(along + 1)]
    outlines = [[(a, low), (b, low), (b, high), (a, high)] for a, b, low, high in holes]
    with m.at(0, -0.004, tilt=90):
        m.pierced(rows, outlines, lambda point: color(Vector((point.x, 0, point.y))), blend=True)


def turquoise(point):
    """Lighter in broad slanting streaks, as behind glass."""
    streak = math.sin(point.x * 2.1 + point.z * 1.3) * 0.5 + 0.5
    color = mixed(TURQUOISE_DARK, TURQUOISE, 0.35 + point.z / 1.5)
    return mixed(color, TURQUOISE_LIGHT, 0.45 * streak**3)


def blue(point):
    return mixed(BLUE, "#a5dcf4", 0.6 * (math.sin(point.x * 1.7 + point.z * 0.9 + 1) * 0.5 + 0.5) ** 3)


def shell(m):
    """The walls, with openings for the front door, the ice cave and the workshop."""
    openings = [(-DOOR[0] / 2, DOOR[0] / 2, UP, UP + DOOR[1]), (0.74, 1.38, 0.34, 1.42), (1.56, 2.36, 0.05, 1.42)]
    with m.at(0, D / 2):
        wall(m, -W / 2, W / 2, turquoise, openings)
    with m.at(-W / 2, turn=90):
        wall(m, -D / 2, D / 2 + WALL_THICK, turquoise)
    with m.at(W / 2, turn=-90):
        wall(m, -D / 2 - WALL_THICK, D / 2, blue)
        for x1, x2 in ((-D / 2, -0.88), (-0.02, D / 2)):  # beside the yard's door
            with m.at((x1 + x2) / 2, -0.012):
                m.box(x2 - x1, 0.024, 0.74, YELLOW)
                with m.at(0, -0.012, 0.74):
                    m.box(x2 - x1, 0.05, 0.045, GOLD_LIGHT, bevel=0.012)
    for x1, x2 in ((-W / 2, -0.72), (0.72, 1.5), (2.42, W / 2)):
        with m.at((x1 + x2) / 2, D / 2 - 0.02):
            m.box(x2 - x1, 0.04, 0.11, WOOD_LIGHT, bevel=0.01)
    for s in (-1, 1):
        with m.at(s * (W / 2 - 0.02)):
            m.box(0.04, D, 0.11, WOOD_LIGHT, bevel=0.01)
        with m.at(s * (W / 2 - 0.02), 0, H - 0.13):
            m.box(0.05, D, 0.13, CREAM, bevel=0.012)
    with m.at(0, D / 2 - 0.02, H - 0.13):
        m.box(W, 0.05, 0.13, CREAM, bevel=0.012)
    f.edging(m, CREAM, "#c9ae6a", GOLD, H)


def ground(m, holes):
    """A warm floor, painted in wide swings, with openings for the tubes in it."""

    def color(point):
        swing = math.sin(math.hypot(point.x - 0.4, (point.y + 0.4) * 1.3) * 3.2 + 0.7 * math.sin(point.x * 0.9))
        near = 1 - math.hypot(point.x, point.y - 0.6) / 3.6
        return mixed(mixed(CREAM_DARK, CREAM, 0.62 + 0.3 * swing), "#fff3c4", 0.5 * near)

    edge = [(-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, D / 2), (-W / 2, D / 2)]
    m.loft([[(x, y, z) for x, y in edge] for z in (-0.1, 0)], CREAM_DARK, open_ends=(True, True))
    m.pierced([[(-W / 2 + W * i / 40, -D / 2 + D * k / 28, 0) for i in range(41)] for k in range(29)], holes, color, blend=True)


SUNK = ("#38a07c", "#98f6c4")
"""The tubes in the floor: where they are darkest and lightest."""
HALF, DEEP = 0.27, 0.27
"""How far they reach from their middle, and how deep they are."""


def deepest(x, y):
    """How deep something under the floor can be without being seen below the room's edge."""
    return min(DEEP, 0.1 + 0.2 * min(y + D / 2, (W / 2 - abs(x)) / 0.77))


def sunk_tube(m, points, under=(), half=HALF, mouth=0.0):
    """A round channel in the floor with glass over it, level with the floor. It goes on out of sight below the points `under`.
    `mouth` is how much of its beginning has no glass, and slopes up to a lip. Gives back the outline of its opening."""
    every = [(*p, 0) for p in (*points, *under)]
    line = [Vector(p) for p in curve(every, 24 * (len(every) - 1) + 1)]
    far = [0.0, *itertools.accumulate((b - a).length for a, b in itertools.pairwise(line))]
    long = far[24 * (len(points) - 1)]
    round_end = [half * (1 - math.cos(math.radians(15 * k))) for k in (0.3, 1, 2, 3, 4, 5)]
    count = max(1, round((long - 2 * half) / 0.09))
    middle = [half + (long - 2 * half) * k / count for k in range(count + 1)]
    stops = [*round_end, *middle, *(long - s for s in reversed(round_end))]

    def place(s):
        """The point so far along it, and the way to its right."""
        i = min(max(1, sum(f < s for f in far)), len(far) - 1)
        along = (line[min(i + 1, len(line) - 1)] - line[max(i - 2, 0)]).normalized()
        return line[i - 1].lerp(line[i], (s - far[i - 1]) / (far[i] - far[i - 1])), Vector((along.y, -along.x, 0))

    def width(s, is_dug=False):
        end = s if is_dug and under else min(s, long - s)
        return half * math.sqrt(1 - (1 - min(end, half) / half) ** 2)

    def across(s, share, z, half_wide):
        middle, side = place(s)
        p = middle + side * share * half_wide
        return (p.x, p.y, z)

    tones, rows = {}, []
    dug = [*stops[: len(stops) - (len(round_end) if under else 0)]]
    if under:
        dug += [dug[-1] + (far[-1] - dug[-1]) * k / 8 for k in range(1, 9)]
    for s in dug:
        wide = width(s, True)
        slope = min(1, s / (mouth * 1.5)) if mouth and s < long / 2 else wide / half
        row = []
        for k in range(11):
            turn = math.pi * k / 10
            x, y, _ = across(s, -math.cos(turn), 0, wide)
            row.append((x, y, -deepest(x, y) * slope * math.sin(turn) - (0.01 if under and s > long - half else 0)))
            tones[corner(row[-1])] = 0.12 + 0.88 * math.exp(-(((abs(math.cos(turn)) - 0.66) / 0.3) ** 2))
        rows.append(row)
    first = [(x, y, 0) for x, y, _ in rows[0]]
    tones.update({corner(p): 0.3 for p in first})
    m.sheet([first, *rows], lambda p: mixed(*SUNK, tones[corner(p)]), blend=True, smooth=True)

    # The glass is clear in the middle, but for some streaks of light, so that who runs below it is seen in its own colors.
    glazed = [s for s in stops if s >= mouth]
    for left, right in ((-1, -0.62), (0.62, 1)):
        m.sheet([[across(s, share, 0.003, width(s)) for share in (left, right)] for s in glazed], "#4fc496", material="glass")
    for k in (1, 2, 3) if long > 1 else ():
        s = mouth + k * (long - mouth) / 4 + 0.12
        for wide, after in ((0.05, 0), (0.025, 0.09)):
            streak = [[across(s + after + d + 0.22 * share, share, 0.0045, half) for share in (-0.62, 0, 0.62)] for d in (0, wide)]
            m.sheet(streak, "#d8fff0", material="glass")
    for share, thick in ((-1, 0.028), (1, 0.028), (0.8, 0.012)):
        m.sheet([[across(s, share - thick, 0.0065, width(s)), across(s, share + thick, 0.0065, width(s))] for s in glazed], "#e2fff2")
    for k in range(1, 7) if long > 1 else ():  # curls of light on the glass
        middle, side = place(mouth + k * (long - mouth) / 7)
        curl = [Vector((0.62 * math.cos(a), 0.5 * math.sin(a), 0)) * half for a in (math.radians(k * 70 + 20 * j) for j in range(11))]
        m.sheet([[tuple(middle + side * 0.12 * half + p * by + Vector((0, 0, 0.0062))) for p in curl] for by in (1, 0.93)], "#c2f7dc")
    if mouth:
        around = [across(s, -1, 0.006, width(s)) for s in stops if s <= glazed[0]][::-1]
        around += [across(s, 1, 0.006, width(s)) for s in stops if s <= glazed[0]]
        m.tube([*around, around[0]], 0.02, "#c4f7ea", sides=8)
    return [across(s, -1, 0, width(s))[:2] for s in stops] + [across(s, 1, 0, width(s))[:2] for s in reversed(stops)]


# --- tubes for the pets ---


def glass_tube(m, points, r=TUBE, bend=0.45, curls=0.42):
    """A see-through tube with a lip at both ends, bright lines along it and curls of light. Between the two lines, toward the
    viewer, it has no glass, so that who runs through it is seen in its own colors."""
    path = bent(points, bend)

    def off(i, toward):
        """From the middle to the tube's side that faces a direction, and along the tube."""
        along = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        toward = Vector(toward)
        return (toward - along * toward.dot(along)).normalized(), along

    def line(degrees):
        """Along the tube, so far around it from what the viewer sees of it first."""
        result = []
        for i, p in enumerate(path):
            side, along = off(i, (-0.08 * p.x, -0.75, 0.65))
            a = math.radians(degrees)
            result.append(tuple(p + (side * math.cos(a) + along.cross(side) * math.sin(a)) * r))
        return result

    m.sheet(
        [line(CLEAR[1] + (360 + CLEAR[0] - CLEAR[1]) * k / 14) for k in range(15)],
        lambda face: mixed("#62ecd8", "#d8fff6", min(1, max(0, (face.normal.z - 0.2) / 0.7))),
        material="glass",
        smooth=True,
    )
    for degrees, thick, color in ((CLEAR[1], 0.011, "#eafffa"), (CLEAR[0], 0.007, "#a8f2e4")):
        m.tube(line(degrees), thick, color, sides=5)
    for i in (0, len(path) - 1):
        side, along = off(i, (0.3, -0.6, 0.8))
        other = along.cross(side)
        m.tube([tuple(path[i] + (side * a + other * b) * r) for a, b in ellipse(1, 1, 25, end=359.9)], 0.018, "#c4f7ea", sides=6)
    far, after = 0.0, curls / 2
    for i, (a, b) in enumerate(itertools.pairwise(path)):
        long = (b - a).length
        while far + long > after:
            side, along = off(i, (0.1, -0.8, 0.5))
            other = along.cross(side)
            middle = a.lerp(b, (after - far) / long)
            curl = [middle + (side * x + other * y) * r * 1.003 + along * 0.07 * x for x, y in ellipse(1, 1, 11, start=-75, end=75)]
            m.tube([tuple(p) for p in curl], 0.005, "#b4f5e8", sides=4)
            after += curls
        far += long


CLEAR = (-36, 72)
"""How far around a tube its clear front reaches, up and down, in degrees."""
LEFT, RIGHT, ACROSS = -2.9, 2.9, 1.92
MOUTH_LEFT, MOUTH_RIGHT, DOWN = 0.86, 1.42, -1.42
"""How far from the middle the tube comes down, where it runs along the back wall, how far back its mouths are, and where the
one on the right goes into the floor."""


def tubes(m):
    """Up at the left wall, along the back over the door, and down in the corner on the right. A second one goes on over the
    yard's door and down into the floor."""
    low, dip = TUBE + 0.03, HIGH - 0.08
    top = [(LEFT, ACROSS, HIGH), (-1.0, ACROSS, HIGH), (-0.6, ACROSS, dip), (0.6, ACROSS, dip), (1.0, ACROSS, HIGH), (RIGHT, ACROSS, HIGH)]
    up = [(-2.5, MOUTH_LEFT, low), (LEFT, MOUTH_LEFT, low), (LEFT, MOUTH_LEFT, HIGH)]
    glass_tube(m, [*up, *top, (RIGHT, ACROSS, low), (RIGHT, MOUTH_RIGHT, low)])
    glass_tube(m, [(RIGHT, ACROSS - TUBE, HIGH), (RIGHT, DOWN, HIGH), (RIGHT, DOWN, 0.01)])


def floor_tubes(m):
    """Those in the floor: one from the ice cave's tube along the right of the mat, one along its left up to an open mouth, and
    where the tube on the right wall goes down. Gives back their openings."""
    return [
        sunk_tube(m, RIGHT_TUBE, ((1.1, -1.66), (0.7, -1.56))),
        sunk_tube(m, LEFT_TUBE, mouth=0.42),
        sunk_tube(m, ((RIGHT, DOWN + 0.2), (RIGHT, DOWN), (RIGHT, DOWN - 0.2)), half=0.2),
    ]


CAVE = (1.06, D / 2)
BEND = (1.3, 1.66)
"""Where the ice cave is, and where the low tube from there goes into the floor."""
RIGHT_TUBE = ((1.35, 1.86), (1.42, 1.55), (1.44, 1.25), (1.44, 1.0), (1.5, 0.6), (1.66, 0.2))
RIGHT_TUBE += ((1.78, -0.3), (1.76, -0.8), (1.62, -1.25), (1.4, -1.62))
LEFT_TUBE = ((-1.62, 0.64), (-1.63, 0.3), (-1.72, -0.1), (-1.78, -0.6), (-1.66, -1.1), (-1.4, -1.5), (-1.1, -1.82), (-0.81, -2.09))


def round_of_pets(m):
    """What the pets that race run through, all in one: up the left wall, over the door, along the right wall and into the floor;
    unseen below it to the ice cave's low tube; from there through the floor on the right, below the mat, and through the floor on
    the left. They sit on the bottom of the tubes."""
    on, dips = HIGH - TUBE + 0.03, HIGH - 0.08 - TUBE + 0.03
    hidden = -0.5

    def sunk(points):
        return [(x, y, 0.02 - deepest(x, y)) for x, y in points]

    walls = [
        (-2.05, 0.8, 0.02), (-2.44, MOUTH_LEFT, 0.02), (-2.8, MOUTH_LEFT, 0.045), (LEFT, MOUTH_LEFT, 0.3), (LEFT, MOUTH_LEFT, 1.55),
        (LEFT, MOUTH_LEFT + 0.18, on), (LEFT, ACROSS - 0.18, on), (LEFT + 0.18, ACROSS, on), (-1.0, ACROSS, on), (-0.6, ACROSS, dips),
        (0.6, ACROSS, dips), (1.0, ACROSS, on), (RIGHT - 0.18, ACROSS, on), (RIGHT, ACROSS - 0.18, on), (RIGHT, DOWN + 0.18, on),
        (RIGHT, DOWN, 1.55), (RIGHT, DOWN, -0.14),
    ]  # fmt: skip
    below = [(2.4, DOWN, -0.18), (1.9, -0.6, hidden), (0.9, 1.6, hidden), (0.6, 2.06, -0.2), (0.6, 2.08, 0.036)]
    cave = [(1.17, 2.08, 0.036), (1.26, 2.03, 0.036), (1.3, 1.92, 0.036), (1.3, 1.72, 0.036), (*BEND, -0.01), (*BEND, 0.02 - DEEP)]
    right = sunk([(x, y) for x, y, _ in curve([(*p, 0) for p in RIGHT_TUBE[1:]], 14)[1:]])
    left = sunk([(x, y) for x, y, _ in curve([(*p, 0) for p in LEFT_TUBE[5:0:-1]], 10)])
    out = [(-1.64, 0.12, -0.2), (-1.62, 0.46, -0.055), (-1.64, 0.7, 0.02), (-2.05, 0.8, 0.02)]
    mat = sunk([(1.1, -1.6), (-0.9, -1.45)])
    for spot in (*walls, *below, *cave, *right, *mat, *left[:-2], *out):
        m.spot("petRound", *spot)
    for x, y, turn in ((-2.02, 0.54, 30), (-2.23, 0.62, 10)):
        m.spot("petRacer", x, y, turn=turn)


# --- soft things ---


def paw(m, size, color, z):
    """A paw's print on the floor, seen from the front."""
    pad = ((0.3, 0.02), (0.21, 0.13), (0.1, 0.2), (0, 0.22), (-0.1, 0.2), (-0.21, 0.13), (-0.3, 0.02), (-0.33, -0.12))
    pad += ((-0.25, -0.23), (-0.12, -0.23), (0, -0.19), (0.12, -0.23), (0.25, -0.23), (0.33, -0.12))
    smooth = curve([(*p, 0) for p in (*pad, pad[0])], 57)[:-1]
    lying(m, [(x * size, y * size) for x, y, _ in smooth], z, color)
    for x, y, r, turn in ((-0.43, 0.13, 0.11, 25), (-0.16, 0.34, 0.125, 8), (0.16, 0.34, 0.125, -8), (0.43, 0.13, 0.11, -25)):
        with m.at(x * size, y * size, turn=turn):
            lying(m, ellipse(r * 0.82 * size, r * 1.12 * size), z, color)


def mat(m):
    """A round mat: woolly tiles in orange and yellow, a lime ring, and a paw on light blue in the middle."""
    rx, ry = MAT_SIZE
    count, long, wide = 18, 12, 8
    lying(m, ellipse(rx + 0.015, ry + 0.015, 72), 0.008, "#a4661c", 0.006)
    for k in range(count):
        a, b = math.tau * (k + 0.012) / count, math.tau * (k + 0.988) / count
        turns = [a + (b - a) * i / long for i in range(long + 1)]
        ring = [(t, 1) for t in turns] + [(b, 1 - 0.2 * i / wide) for i in range(1, wide)]
        ring += [(t, 0.8) for t in turns[::-1]] + [(a, 0.8 + 0.2 * i / wide) for i in range(1, wide)]
        outline = [(rx * s * math.cos(t), ry * s * math.sin(t)) for t, s in ring]
        color, light = (("#efb544", "#f8cb6a"), ("#ffe67c", "#fff2a8"))[k % 2]
        lying(m, fuzzy(outline), 0.016, color, 0.012)
        x, y = rx * 0.9 * math.cos((a + b) / 2), ry * 0.9 * math.sin((a + b) / 2)
        lying(m, [(x + (px - x) * 0.86, y + (py - y) * 0.86) for px, py in fuzzy(outline, 0.004)], 0.0185, mixed(color, light, 0.45))
    lying(m, fuzzy(ellipse(rx * 0.797, ry * 0.797, 120), 0.004), 0.013, "#e2f08e", 0.006)
    tufts, blob = 15, []
    for k in range(tufts):
        size = 1 + 0.03 * math.sin(k * 2.4)
        for t, out in ((0, 0.6), (0.3, 0.64), (0.6, 0.665), (0.85, 0.685), (0.97, 0.69)):
            a = math.tau * (k + t) / tufts
            blob.append((rx * out * size * math.cos(a), ry * out * size * math.sin(a)))
    lying(m, [(x * 1.03, y * 1.03) for x, y in blob], 0.0145, "#d3f0fc")
    lying(m, blob, 0.016, "#a9ddf9")
    with m.at(0, -0.1):
        paw(m, 1.13, "#4b9fd8", 0.0172)
        paw(m, 1.1, "#74c0ee", 0.0186)


def head(m, r, color, light, ears="cat", sleeping=False, ink=INK):
    """The round woolly head of a made-up animal, facing -Y, centered on the origin."""
    tones, rows = {}, []
    around, up = 32, 15
    for j in range(1, up):
        b = math.pi * j / up - math.pi / 2
        row = []
        for k in range(around + 1):
            a = math.tau * (k % around) / around
            is_face = math.sin(a) < -0.75 and abs(b) < 0.9
            tuft = (0.5 if (k + j) % 2 else -0.5) * (0.008 if is_face else 0.05)
            size = r * (1 + tuft)
            p = (size * math.cos(b) * math.cos(a) * 1.06, size * math.cos(b) * math.sin(a) * 0.62, size * math.sin(b) * 0.95)
            row.append(p)
            tones[corner(p)] = 0.5 * max(0, math.sin(b)) + 3 * max(0, tuft)
        rows.append(row)
    m.sheet(rows, lambda p: mixed(color, light, tones[corner(p)]), blend=True, smooth=True)
    for k, lean in enumerate((-26, 4, 30)):  # a tuft on top
        with m.at(0.02 * (k - 1), 0, r * 0.88, lean=lean, tilt=-8):
            m.lathe([(r * 0.12, 0), (r * 0.1, r * 0.16), (0, r * (0.42 - 0.08 * abs(k - 1)))], light, sides=7)
    for s in (-1, 1):
        x, z, lean, outer, inner = {
            "cat": (0.62, 0.62, 32, ((0.33, 0), (0.22, 0.3), (0, 0.62)), ((0.2, 0.04), (0.13, 0.26), (0, 0.46))),
            "bear": (0.62, 0.66, 36, ((0.2, 0), (0.3, 0.2), (0.26, 0.38), (0, 0.48)), ((0.12, 0.06), (0.18, 0.2), (0.15, 0.32), (0, 0.38))),
            "bunny": (0.36, 0.7, 14, ((0.14, 0), (0.22, 0.4), (0.17, 0.8), (0, 1)), ((0.08, 0.1), (0.12, 0.4), (0.09, 0.66), (0, 0.8))),
            "dog": (0.98, 0.62, 166, ((0.12, 0), (0.28, 0.4), (0.24, 0.75), (0, 0.95)), ()),
        }[ears]
        with m.at(s * r * x, 0, r * z, lean=s * lean):
            m.lathe([(r * a, r * b) for a, b in outer], color if inner else mixed(color, INK, 0.25), sides=12, squash=0.5)
            with m.at(0, -r * 0.09):
                if inner:
                    m.lathe([(r * a, r * b) for a, b in inner], light, sides=10, squash=0.45)

    def on(x, z, over=0.012):
        """A point on its face."""
        deep = math.sqrt(max(0, 1 - (x / 1.06) ** 2 - (z / 0.95) ** 2))
        return x * r, -r * (0.62 * deep + over), z * r

    for s in (-1, 1):
        if sleeping:
            m.tube([on(s * 0.34 + 0.17 * t, 0.12 - 0.09 * (1 - t * t), 0.03) for t in (-1, -0.5, 0, 0.5, 1)], r * 0.035, ink, sides=5)
        else:
            with m.at(*on(s * 0.27, 0.2)):
                m.ball(r * 0.13, ink, scale=(0.72, 0.35, 1.25), sides=12)
                with m.at(r * 0.03, -r * 0.045, r * 0.07):
                    m.ball(r * 0.035, "#ffffff", scale=(1, 0.4, 1.2), sides=6)
    m.tube([on(0.36 * t, -0.34 + 0.16 * t * t, 0.02) for t in (-1, -0.7, -0.35, 0, 0.35, 0.7, 1)], r * 0.032, ink, sides=5)
    with m.at(*on(0, 0, 0.01)):
        m.ball(r * 0.07, mixed(ink, "#e88a9a", 0.35), scale=(1.3, 0.6, 0.8), sides=8)


# --- the back wall ---


def entry(m):
    """Broad steps up to a double door in a curved golden frame. The leaves themselves open: roomParts.ts."""
    rise = UP / 4
    for k, half in enumerate((0.7, 0.72, 0.74, 0.76)):
        broad_step(m, -half, half, 1.9 - 0.14 * k, D / 2 + (0.12 if k == 0 else 0), UP - rise * k, rise)
    with m.at(0, 2.06, UP):
        m.box(1.12, 0.27, 0.012, "#8f9096", bevel=0.005)
    with m.at(0, D / 2 + 0.07, UP - 0.004):
        m.box(DOOR[0], 0.16, 0.012, "#c9b48a")
    for s in (-1, 1):
        banister(m, [(s * 0.68, 2.1, UP), (s * 0.68, 1.92, UP), (s * 0.73, 1.52, 0.09), (s * 0.75, 1.42, 0.0)])
    half, high = DOOR[0] / 2, DOOR[1]
    # Outside, so far off that nobody comes through the doors as they open, or through the back of the ice cave.
    m.aisle((DOOR[0], D / 2 + 0.79, UP), (0, D / 2 + 0.79, UP), (0, 1.98, UP), (0, 1.4, 0), (0, 1.02))
    m.aisle((1.05, 0.7), (1.32, 0.1), (1.36, -0.45), (0.66, -1.35), (-0.55, -1.36), (-1.36, -0.45), (-1.05, 0.7), (0, 1.02))
    with m.at(0, D / 2 + 1.13, UP - 0.1):  # what is outside: snow, hills and the sky
        m.box(3.0, 0.05, 1.35, "#cbeafa", material="glow")
        hills = [(-1.5, 0), (1.5, 0), (1.5, 0.55), (0.8, 0.85), (0.3, 0.6), (-0.4, 0.95), (-1.1, 0.6), (-1.5, 0.75)]
        patch(m, hills, "#a5cbe8", -0.05, material="glow")
        patch(m, [(-1.5, 0), (1.5, 0), (1.5, 0.3), (0.5, 0.42), (-0.5, 0.3), (-1.5, 0.45)], "#eaf4fd", -0.07, material="glow")
    with m.at(0, D / 2 + 0.62, UP - 0.1):
        m.box(3.0, 1.0, 0.098, "#e6effa")
    with m.at(0, D / 2, UP):
        for s in (-1, 1):
            edge = [(s * (0.62 + 0.085 * math.sin(math.pi * (0.08 + 0.084 * k))), (high + 0.02) * k / 10) for k in range(11)]
            jamb = [(s * half, 0), *edge, (s * half, high + 0.02)]
            patch(m, jamb[::s], "#fbe996", thick=0.06)
            with m.at(s * (half - 0.008), 0.03):
                m.box(0.018, 0.2, high, "#fbe996")
            m.tube([(x, -0.05, z) for x, z in edge], 0.036, GOLD_LIGHT, sides=10)
            m.tube([(x - s * 0.034, -0.068, z) for x, z in edge], 0.013, GOLD_DARK, sides=6)
            for z in (0.2, 0.92):
                with m.at(s * (half + 0.03), -0.066, z):
                    m.box(0.045, 0.02, 0.16, STEEL, bevel=0.006)
        with m.at(0, -0.045, high):
            m.box(1.34, 0.12, 0.075, GOLD_LIGHT, bevel=0.02)
            with m.at(0, -0.02, 0.07):
                m.box(1.22, 0.1, 0.03, GOLD, bevel=0.01)


def garden(m):
    """A green wall behind glass between golden rings, with golden flowers and a medallion."""
    r = 0.33
    with m.at(-0.985, D / 2 + 0.06):

        def at_y(x):
            return -math.sqrt(max(0, (r - 0.05) ** 2 - x * x))

        m.sheet([[(x, y, z) for x, y in ellipse(r - 0.05, r - 0.05, 17, start=180)] for z in (0.1, 0.55, 1.0, 1.5)], "#2c7a22", smooth=True)
        clumps(m, [((0, -0.08, 0.42 + 0.17 * k), (0.56, 0.44, 0.36)) for k in range(6)], ("#3c9428", "#a4e35c"), seed=4, leaf=0.045)
        places = ((-0.17, 0.52), (0.02, 0.62), (0.18, 0.5), (-0.1, 0.76), (0.13, 0.82), (-0.2, 0.98), (0.03, 1.0), (0.2, 1.08))
        for i, (x, z) in enumerate(places):
            with m.at(x, at_y(x) - 0.055, z, turn=x * 160):
                flower(m, 0.055 + 0.008 * (i % 2))
        m.sheet([[(x, y, z) for x, y in ellipse(r, r, 21, start=180)] for z in (0.4, 1.0, 1.5)], "#b8f5c8", smooth=True, material="glass")
        for x in (-0.24, -0.21):
            y = -math.sqrt(r * r - x * x) - 0.003
            m.tube([(x, y, 0.46), (x, y, 1.15)], 0.005, "#f2fff4", sides=4)
        for z, h, big in ((0.26, 0.14, 0.035), (1.42, 0.05, 0.025), (1.5, 0.12, 0.03)):
            with m.at(z=z):
                ring = [(r + big * 0.4, 0), (r + big, h * 0.2), (r + big, h * 0.8), (r + big * 0.4, h), (0, h)]
                m.lathe(ring, lambda face: GOLD_LIGHT if face.normal.z > 0.4 else GOLD, sides=32, open_ends=(True, False))
        with m.at(0, -r - 0.06, 1.52):
            with m.at(tilt=90):
                m.lathe([(0.27, 0), (0.285, 0.02), (0.27, 0.045), (0.235, 0.05), (0.22, 0.03), (0, 0.03)], GOLD, sides=32)
            for x, z in ellipse(0.28, 0.28, 28):
                with m.at(x, -0.035, z):
                    m.ball(0.018, GOLD_DARK, sides=6)
            with m.at(-0.03, -0.07, -0.02):
                head(m, 0.155, "#dca92f", "#fbe27c", "cat", ink="#6b470a")
            with m.at(0.17, -0.1, 0.12):
                flower(m, 0.075)


def target_machine(m):
    """A golden game with a round target on the floor in front of it, and its trumpet on a green barrel."""
    with m.at(-0.9, 1.74):
        m.box(0.36, 0.24, 0.3, GOLD, bevel=0.03, top=(0.92, 0.85))
        with m.at(0, 0.01, 0.29, tilt=-14):
            m.box(0.32, 0.1, 0.2, "#7a4a2e", bevel=0.02)
            with m.at(0, -0.052, 0.035):
                m.box(0.23, 0.01, 0.13, "#f7ecd0", material="glow")
            patch(m, ellipse(0.03, 0.03, 12, -0.05, 0.1), "#e0562e", -0.058)
            patch(m, ellipse(0.022, 0.022, 12, 0.03, 0.12), "#4fae3a", -0.058)
            patch(m, [(-0.08, 0.055), (0.08, 0.055), (0.08, 0.066), (-0.08, 0.066)], "#c9a24a", -0.058)
            for s in (-1, 1):
                with m.at(s * 0.138, -0.052, 0.095):
                    m.ball(0.014, "#8ad050", sides=8, material="glow")
        with m.at(0.06, -0.13, 0.17):
            m.box(0.13, 0.02, 0.09, GOLD_DARK, bevel=0.008)
            m.tube([(0, -0.01, 0.045), (0, -0.05, 0.05), (-0.06, -0.06, 0.05)], 0.012, STEEL, sides=6)
            with m.at(-0.08, -0.06, 0.05), m.at(lean=90):
                m.cyl(0.02, 0.09, RED, sides=10, smooth=True)
    with m.at(-0.93, 1.2, scale=1.3):
        lying(m, ellipse(0.25, 0.2, 40), 0.014, "#a4741c", 0.012)
        lying(m, ellipse(0.215, 0.17, 40), 0.018, "#f2dc84")
        for k, share in enumerate((0.66, 0.5, 0.35, 0.2, 0.09)):
            lying(m, ellipse(0.215 * share, 0.17 * share, 28), 0.019 + 0.0008 * k, ("#3f9a34", "#f2dc84")[k % 2])
    with m.at(-1.19, 1.8, 0.17), m.at(lean=90):  # between the hutch and the game
        m.lathe([(0, 0), (0.12, 0), (0.135, 0.03), (0.135, 0.11), (0.12, 0.14), (0, 0.14)], "#2f8a48", sides=20)
        for z in (0.02, 0.085):
            with m.at(z=z):
                m.lathe([(0.135, 0), (0.145, 0.008), (0.145, 0.022), (0.135, 0.03)], GOLD, sides=20, open_ends=(True, True))
    horn = (
        (0.045, 0),
        (0.05, 0.1),
        (0.075, 0.2),
        (0.13, 0.28),
        (0.185, 0.32),
        (0.195, 0.335),
        (0.18, 0.34),
        (0.115, 0.28),
        (0.055, 0.17),
        (0, 0.12),
    )
    with m.at(-1.08, 1.64, 0.27, tilt=60, lean=8, scale=0.76):
        m.lathe(horn, lambda face: "#6b4a1c" if face.normal.z > 0.1 and out(face) < 0.16 else GOLD_LIGHT, sides=28)


def out(face):
    """How far a face is from the middle of what it belongs to, seen from above."""
    return math.hypot(*face.calc_center_median().xy)


def ice_cave(m):
    """A cave of ice in the wall, where a glass bowl stands on a golden grating under the end of a tube."""
    with m.at(*CAVE):

        def color(point):
            """Darkest at the top in the back, with a glow from below."""
            deep = mixed("#1f6fb4", "#0f3f6e", point.y / 0.4)
            return mixed("#5fc3b8" if abs(point.x) < 0.2 else "#3f9ad6", deep, (point.z - 0.3) / 0.75)

        inside = [(-0.34, 0.0), (-0.33, 0.2), (-0.24, 0.38), (0, 0.44), (0.24, 0.38), (0.33, 0.2), (0.34, 0.0)]
        m.sheet([[(x, y, 0.3 + 0.2 * k) for x, y in inside] for k in range(7)], color, blend=True, smooth=True)
        with m.at(0, 0.2, 0.3):
            m.box(0.68, 0.5, 0.06, "#3f9ad6")
        with m.at(0, 0.22, 1.4):
            m.box(0.72, 0.5, 0.03, "#16507f")
        with m.at(0, 0.03, 0.36):
            m.lathe([(0.27, 0), (0.28, 0.02), (0.27, 0.035), (0, 0.035)], shades("#e8d878", "#8f7a2c"), sides=28, squash=0.62)
            for k in range(-4, 5):
                for turn in (35, -35):
                    with m.at(k * 0.052, 0, 0.036, turn=turn):
                        m.box(0.007, 0.3 * math.sqrt(1 - (k / 5) ** 2), 0.004, "#a08a34")
        with m.at(0, 0, 0.4):  # the bowl, and its lid that stands open
            glass = [(0.07, 0), (0.15, 0.06), (0.185, 0.15), (0.165, 0.25), (0.115, 0.3)]
            m.lathe(glass, "#e8fbff", sides=24, open_ends=(False, True), material="glass")
            m.lathe([(0.115, 0.295), (0.13, 0.3), (0.128, 0.322), (0.108, 0.32)], "#dfeef0", sides=24, open_ends=(True, True))
            for k in range(8):
                with m.at(turn=45 * k + 12), m.at(0, -0.183, 0.15):
                    m.box(0.012, 0.006, 0.05, "#b9d9de")
            m.lathe([(0.187, 0.115), (0.19, 0.12), (0.187, 0.125)], "#cfe9ec", sides=24, open_ends=(True, True))
            with m.at(0.135, 0.02, 0.38, lean=24, tilt=70):
                m.cyl(0.1, 0.012, "#e4f4f6", sides=20)
        glass_tube(m, [(0, 0.06, 1.42), (0, 0.06, 1.16), (0, 0.06, 0.99)], 0.15, curls=0.3)
        around = ((-0.32, 0.3), (-0.33, 0.6), (-0.3, 0.85), (-0.32, 1.1), (-0.24, 1.29), (-0.08, 1.34))
        around += ((0.09, 1.33), (0.24, 1.28), (0.32, 1.1), (0.3, 0.88), (0.33, 0.6), (0.32, 0.3))
        ice_around(m, around)
        hanging = ((-0.3, 0.3, 0.05), (-0.23, 0.16, 0.035), (-0.15, 0.24, 0.045), (-0.06, 0.13, 0.03), (0.04, 0.2, 0.04))
        hanging += ((0.13, 0.12, 0.03), (0.2, 0.33, 0.05), (0.29, 0.2, 0.045))
        for i, (x, long, wide) in enumerate(hanging):
            with m.at(x, -0.085, 1.33):
                icicle(m, long, wide, ("#a6e2fa", "#7cccf2", "#c9f0fd")[i % 3])
        for x, tall, wide in ((-0.31, 0.3, 0.06), (-0.22, 0.14, 0.045), (0.24, 0.18, 0.05), (0.32, 0.4, 0.07)):
            with m.at(x, -0.07, 0.36):
                m.lathe([(wide, 0), (wide * 0.75, tall * 0.35), (wide * 0.4, tall * 0.7), (0, tall)], "#6cc8f2", sides=8)
        lumps(m, [(-0.36 + 0.09 * k, -0.05, 1.42 + 0.06 * math.sin(math.pi * k / 8)) for k in range(9)], 0.08)
        with m.at(0, -0.1, 0.2):  # a beam with snow on it, and a tube below that
            m.box(0.86, 0.2, 0.12, "#c98a34", bevel=0.03)
        lumps(m, [(-0.4 + 0.1 * k, -0.13, 0.335) for k in range(9)], 0.075, 2)
        x, y = BEND[0] - CAVE[0], BEND[1] - CAVE[1]
        glass_tube(m, [(-0.34, -0.12, 0.135), (0.18, -0.12, 0.135), (x, y, 0.135), (x, y, 0.004)], 0.125, 0.14, 0.25)
        with m.at(-0.343, -0.12, turn=90):  # where the pets come from: an opening in the side of the steps
            patch(m, ellipse(0.12, 0.12, 24, 0, 0.135), "#123c3a")


def cannon(m):
    """Red and gray, pointing up, with a round window."""
    for profile, color in (
        ([(0.3, 0), (0.33, 0.03), (0.32, 0.1), (0.24, 0.17)], RED),
        ([(0.26, 0.16), (0.29, 0.18), (0.27, 0.22)], "#eadcd0"),
        ([(0.2, 0.18), (0.29, 0.25), (0.33, 0.35), (0.335, 0.37)], STEEL),
        ([(0.335, 0.36), (0.352, 0.375), (0.35, 0.48), (0.325, 0.5)], RED),
        ([(0.33, 0.49), (0.315, 0.6), (0.27, 0.72), (0.21, 0.79)], "#8f9198"),
        ([(0.2, 0.77), (0.225, 0.785), (0.225, 0.87), (0.2, 0.885)], RED),
    ):
        m.lathe(profile, color, sides=28, open_ends=(True, True))
    muzzle = [(0.18, 0.88), (0.235, 0.895), (0.255, 0.93), (0.255, 1.0), (0.235, 1.035), (0.18, 1.04), (0.165, 1.0), (0.16, 0.8), (0, 0.8)]
    m.lathe(muzzle, lambda face: "#3a3b42" if out(face) < 0.17 else STEEL, sides=28)
    with m.at(turn=-42), m.at(0, -0.24, 0.62, tilt=66):
        window = [(0.1, 0), (0.115, 0.05), (0.1, 0.085), (0.07, 0.085), (0.065, 0.05), (0, 0.05)]
        m.lathe(window, lambda face: "#4a4b52" if out(face) < 0.05 else RED, sides=24)
    for turn in (-100, 100):  # its feet
        with m.at(turn=turn), m.at(0, -0.33):
            m.box(0.1, 0.16, 0.36, STEEL_DARK, bevel=0.02, top=(0.8, 0.45))
    for k in range(10):
        with m.at(turn=36 * k), m.at(0, -0.353, 0.43):
            m.ball(0.013, "#ff7a70", sides=6)


def workshop(m):
    """A green frame with round corners around a dark red room, where a cannon for pets is worked on."""
    green, green_dark = "#55ab68", "#357a48"
    half, high, deep = 0.4, 1.4, 0.3
    with m.at(1.96, D / 2):
        with m.at(0, 0.36):
            m.box(1.0, 0.04, 1.5, "#9c2a22")
        with m.at(0, 0.1):
            m.box(0.86, 0.75, 0.06, "#ecd8cc")
        with m.at(-0.1, 0.33, 0.52):  # a shutter in a wooden frame
            m.box(0.58, 0.04, 0.72, WOOD, bevel=0.012)
            for k in range(5):
                with m.at(0, -0.03, 0.17 + 0.1 * k):
                    m.box(0.48, 0.022, 0.09, ("#d6c4bd", "#c3afa8")[k % 2], bevel=0.008)
            with m.at(0, -0.02, 0.105), m.at(tilt=90):
                hazard(m, 0.48, 0.09, 5)
        # The frame: posts, and a front whose opening has round corners.
        for s in (-1, 1):
            with m.at(s * (half + 0.012), 0.21):  # a little before the wall's opening and the frame, which it would flicker with
                m.box(0.04, 0.38, 1.5, "#7a1c18")
            with m.at(s * (half + 0.055), -deep / 2 + 0.02):
                m.box(0.11, deep, high + 0.12, green, bevel=0.012)
                with m.at(0, -0.07):
                    m.box(0.14, deep - 0.06, 0.1, green_dark, bevel=0.012)
            arc = [(s * (half - 0.28 + x), high - 0.3 + z) for x, z in ellipse(0.28, 0.24, 9, end=90)]
            piece = [*arc, (s * (half - 0.28), high + 0.12), (s * half, high + 0.12)]
            with m.at(0, -deep + 0.02):
                m.slab(piece[::-s], 0.1, green_dark, back_face=True)
                m.tube([(s * half, -0.006, 0.12), *((x, -0.006, z) for x, z in arc), (0, -0.006, high - 0.06)], 0.02, "#8fd49a", sides=8)
        with m.at(0, -deep + 0.07, high - 0.06):
            m.box(0.26, 0.1, 0.18, green_dark)
        with m.at(0, -deep / 2 + 0.02, high + 0.1):
            m.box(1.1, deep + 0.05, 0.05, "#7cc98a", bevel=0.015)
            m.tube([(-0.52, -0.15, 0.13), (0.52, -0.15, 0.13)], 0.014, STEEL, sides=8)
            for k in range(7):
                with m.at(-0.48 + 0.16 * k, -0.15, 0.04):
                    m.cyl(0.012, 0.09, "#d8dade", sides=8, smooth=True)
        with m.at(0, -deep - 0.09):
            m.box(0.98, 0.2, 0.03, "#8a7a6e", bevel=0.01)
            with m.at(z=0.028):
                hazard(m, 0.94, 0.17, 7)
        with m.at(0.1, 0, 0.06):
            cannon(m)
        with m.at(-0.3, -0.05, 0.06):  # a stool
            m.lathe([(0.075, 0.15), (0.085, 0.16), (0.08, 0.18), (0, 0.18)], "#d8b070", sides=16)
            for x, y in ellipse(1, 1, 3, start=30, end=270):
                m.tube([(0.045 * x, 0.045 * y, 0.155), (0.075 * x, 0.075 * y, 0)], 0.011, WOOD_DARK, sides=6)


# --- the hutch ---


def planks(m, w, h, count, colors, thick=0.03):
    """Upright boards side by side, facing -Y, standing on the origin."""
    for k in range(count):
        with m.at(-w / 2 + w * (k + 0.5) / count):
            m.box(w / count - 0.008, thick, h, colors[k * 7 % len(colors)], bevel=0.005)


def roof(m, w, deep, rise, boards, count, over=0.1, dark=WOOD_DARK):
    """Boards with nails, down both sides from a ridge that runs front to back. The origin is between the eaves."""
    angle, slope = math.degrees(math.atan2(rise, w / 2)), math.hypot(w / 2, rise) + over
    with m.at(z=rise):
        for s in (-1, 1):
            with m.at(lean=s * angle):
                for k in range(count):
                    with m.at(s * slope / 2, deep * ((k + 0.5) / count - 0.5)):
                        m.box(slope, deep / count - 0.008, 0.038, boards[(k * 5 + (s > 0) * 2) % len(boards)], bevel=0.006)
                        for x in (-0.42, 0.42):
                            with m.at(x * slope, 0, 0.039):
                                m.ball(0.01, dark, sides=6)
        with m.at(z=0.018):
            m.box(0.09, deep + 0.02, 0.04, dark, bevel=0.012)


def hutch(m):
    """A wooden house for the pets: a sign on its roof, a ledge, and a front of glass that is pushed half open."""
    w, deep = 1.36, 0.7
    with m.at(0, -deep / 2):
        m.box(w, deep, 0.09, WOOD, bevel=0.012)
        with m.at(z=0.088):
            m.box(w - 0.12, deep - 0.08, 0.012, "#8fa863")
    with m.at(0, -deep - 0.012):
        m.box(w + 0.05, 0.05, 0.085, WOOD_LIGHT, bevel=0.014)
    for i, (x, y, size) in enumerate(
        ((-0.45, -0.2, 0.06), (-0.2, -0.55, 0.05), (0.2, -0.12, 0.07), (0.5, -0.4, 0.05), (0.05, -0.32, 0.04))
    ):
        lying(m, ellipse(size, size * 0.6, 12, x, y), 0.1025, ("#7b9450", "#a3ba76")[i % 2])
    with m.at(0.02, -0.5, 0.1, turn=20):
        for size, z, color in ((1, 0.005, "#e8703a"), (0.72, 0.007, "#f59a5e")):
            lying(m, [(x * 0.16 * size, y * 0.09 * size) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], z, color, 0.002)
    with m.at(0, -0.03, 0.1):
        m.box(w - 0.08, 0.02, 0.98, WOOD_DARK)
        planks(m, w - 0.1, 0.98, 9, ("#d9b583", "#cfa974", "#dfbd8d"))
        with m.at(0.34, -0.03, 0.12):  # a window with a view of the snow
            m.box(0.42, 0.03, 0.44, WOOD_LIGHT, bevel=0.01)
            with m.at(0, -0.012, 0.04):
                m.box(0.33, 0.012, 0.36, "#cfeefb", material="glow")
                patch(m, [(-0.165, 0), (0.165, 0), (0.165, 0.13), (0.02, 0.17), (-0.165, 0.1)], "#ffffff", -0.007, 0.002, material="glow")
                patch(m, [(0.02, 0.13), (0.14, 0.13), (0.08, 0.29)], "#4f8f86", -0.009, 0.002, material="glow")
            with m.at(0, -0.025, 0.04):
                m.box(0.022, 0.012, 0.36, WOOD_LIGHT)
    with m.at(-0.36, -0.24, 0.1):
        round_bed(m, 0.215, ("#b83a38", "#ee7a70"), "#96302f", 0.15, 3)
    for s in (-1, 1):  # posts, with glass in the sides
        with m.at(s * (w / 2 - 0.03), -deep / 2):
            for y in (-0.31, 0.3):
                with m.at(0, y):
                    m.box(0.075, 0.075, 1.08, WOOD, bevel=0.012)
            for z, h in ((0, 0.24), (0.94, 0.1)):
                with m.at(z=z):
                    m.box(0.05, deep - 0.1, h, WOOD_DARK, bevel=0.01)
            with m.at(z=0.24):
                m.box(0.012, deep - 0.12, 0.7, "#d8f6fb", material="glass")
    with m.at(-0.31, -deep + 0.045, 0.1):  # the glass in front, pushed to the left
        for s in (-1, 1):
            with m.at(s * 0.3):
                m.box(0.022, 0.018, 0.93, WOOD_LIGHT, bevel=0.005)
            with m.at(z=0.455 + s * 0.455):
                m.box(0.62, 0.018, 0.022, WOOD_LIGHT, bevel=0.005)
        for x, wide in ((-0.14, 0.05), (-0.02, 0.022)):
            m.slab([(x, 0.16), (x + wide, 0.16), (x + wide + 0.2, 0.82), (x + 0.2, 0.82)], 0.003, "#ffffff", material="glass")
        with m.at(0.27, -0.015, 0.4):
            m.box(0.014, 0.014, 0.1, STEEL, bevel=0.005)
    with m.at(0, -deep, 1.04):  # the ledge, a tray with a rim
        m.box(w + 0.16, 0.34, 0.035, WOOD_DARK)
        with m.at(z=0.03):
            m.box(w + 0.1, 0.28, 0.012, "#c9a06c")
        for s in (-1, 1):
            with m.at(0, s * 0.165, -0.03):
                m.box(w + 0.2, 0.035, 0.12, WOOD_LIGHT if s < 0 else WOOD, bevel=0.01)
            with m.at(s * (w / 2 + 0.085), 0, -0.03):
                m.box(0.035, 0.34, 0.12, WOOD, bevel=0.01)
            for x in (0.0, 0.2):
                with m.at(s * (w / 2 + 0.05 - x), -0.186, 0.03):
                    m.ball(0.011, WOOD_DARK, sides=6)
    with m.at(0, -0.3, 1.08):
        m.slab([(-w / 2, 0), (w / 2, 0), (0, 0.42)], 0.03, "#c49a66", back_face=True)
        with m.at(0, 0.05):
            roof(m, w, 0.86, 0.42, (WOOD, "#b57d49", "#9e6838", "#ad7643"), 5)
    with m.at(0.02, -0.72, 1.47, lean=-7):
        m.box(1.02, 0.05, 0.42, "#b89018", bevel=0.012)
        with m.at(0, -0.022, 0.018):
            m.box(0.985, 0.03, 0.384, "#ffe558", bevel=0.01)
        for x in (-0.45, 0.45):
            with m.at(x, -0.042, 0.21):
                m.ball(0.012, INK, sides=8)
        for text, z, wide in (("ADOPT", 0.29, 0.5), ("A PET", 0.115, 0.44)):
            with m.at(0, -0.04, z):
                m.text(text, 0.115, INK, depth=0.008, bold=0.02, width=wide)
    with m.at(-0.66, -deep - 0.02, 0.5, turn=8):  # a list of the pets, on a clipboard
        m.box(0.24, 0.02, 0.36, "#6b2f2c", bevel=0.008)
        with m.at(0, -0.013, 0.02):
            m.box(0.2, 0.008, 0.3, "#fbfbf6")
        colors = ("#5fc3f0", "#f07a5a", "#f5c83a", "#6ac545", "#b86ad0", "#e8922e", "#f07ab8")
        dots = ((-0.05, 0.25), (0.03, 0.25), (-0.06, 0.18), (0.0, 0.19), (0.06, 0.18), (-0.03, 0.12), (0.04, 0.11))
        for (x, z), color in zip(dots, colors):
            patch(m, ellipse(0.018, 0.015, 10, x, z), color, -0.017, 0.003)
        patch(m, [(-0.07, 0.05), (0.07, 0.05), (0.07, 0.06), (-0.07, 0.06)], "#9a9aa2", -0.017, 0.002)
        with m.at(0, -0.02, 0.33):
            m.box(0.1, 0.025, 0.04, STEEL_DARK, bevel=0.01)
    with m.at(-0.6, -deep - 0.15, turn=-24), m.at(tilt=-38):  # an album, leaning on the sill
        m.box(0.24, 0.06, 0.3, "#f4eee4")
        for y in (-0.035, 0.035):
            with m.at(0.005, y, -0.005):
                m.box(0.26, 0.012, 0.32, "#7a4470", bevel=0.005)
        with m.at(0, -0.042, 0.17), m.at(tilt=90):
            m.lathe([(0.06, 0), (0.055, 0.008), (0, 0.008)], "#c48ab8", sides=18)
            m.cyl(0.036, 0.012, "#a05f94", sides=16)
        patch(m, [(-0.09, 0.265), (0.09, 0.265), (0.09, 0.28), (-0.09, 0.28)], "#c48ab8", -0.042, 0.003)
    for x, y, z, turn in (
        (-0.44, -0.27, 0.15, 20), (-0.29, -0.22, 0.15, -10), (0.02, -0.18, 0.1, 5), (0.5, -0.2, 0.1, -30),
        (-0.5, -0.7, 1.083, 10), (0.12, -0.7, 1.083, -5), (0.52, -0.7, 1.083, -20),
    ):  # fmt: skip
        m.spot("petHome", x, y, z, turn=turn)
    # Those in front can come out, and are for sale.
    for x, y, turn in ((0.24, -0.4, -25), (-0.02, -0.55, 15), (0.46, -0.56, -15)):
        m.spot("petForSale", x, y, 0.105, turn=turn)
    m.spot("petCare", 0.11, -0.64, 0.1)
    for x in (-0.2, 0.42):
        m.spot("browse", x, -0.94, turn=180)


# --- the side walls ---


def pits(m, places, y):
    """Small hollows in a stone that faces -Y."""
    for i, (x, z) in enumerate(places):
        with m.at(x, y, z, tilt=90):
            m.lathe([(0.019 + 0.007 * (i % 2), 0), (0, 0.003)], "#a79dbb", sides=9, squash=0.75)


def stone(m, w, h, deep, seed):
    """A rough block that stands out from a wall facing -Y, standing on the origin."""
    outline = []
    for k, (a, b) in enumerate(ellipse(1, 1, 20, start=9, end=351)):
        rough = 1 + 0.035 * noise.noise(Vector((k * 0.9, seed * 3.1, 0.4)))
        outline.append((math.copysign(abs(a) ** 0.35, a) * w / 2 * rough, math.copysign(abs(b) ** 0.35, b) * h / 2 * rough))
    rings = [
        [(x * by, y, h / 2 + z * by) for x, z in outline] for y, by in ((0, 1), (-deep + 0.035, 1), (-deep + 0.01, 0.965), (-deep, 0.88))
    ]
    color = STONE[seed * 5 % 3]
    m.loft([*rings, [(0, -deep - 0.008, h / 2)]], lambda face: color if face.normal.y < -0.45 or face.normal.z > 0.4 else STONE_SHADE)
    pits(
        m, [(0.34 * w * math.sin(seed * 2.7 + k * 2.1), h / 2 + 0.34 * h * math.sin(seed * 4.3 + k * 2.1)) for k in range(3)], -deep - 0.002
    )


def side_door(m, w, h, leaf, border, glass):
    """A door facing -Y in a stepped frame, with a window: `glass` is the pane's width, foot and height."""
    m.box(w + 0.16, 0.05, h + 0.08, border, bevel=0.012)
    with m.at(0, -0.02):
        m.box(w + 0.06, 0.05, h + 0.03, mixed(border, INK, 0.3), bevel=0.008)
    with m.at(0, -0.035):
        m.box(w, 0.05, h, leaf, bevel=0.01)
        wide, low, high = glass
        with m.at(0, -0.016, low):
            m.box(wide + 0.1, 0.045, high + 0.1, border, bevel=0.012)
            with m.at(0, -0.008, 0.05):
                m.box(wide, 0.045, high, "#8fd9f0", material="glow")
                for x, broad in ((-0.4, 0.2), (-0.1, 0.08)):
                    streak = ((x, 0.1), (x + broad, 0.1), (x + broad + 0.35, 0.9), (x + 0.35, 0.9))
                    patch(m, [(a * wide, b * high) for a, b in streak], "#e4f8fd", -0.023, 0.002, material="glow")


def stone_front(m):
    """A wall of purple stone at the left with a door in it, and a sleeping stone head over that."""
    with m.at(-W / 2 + 0.12, -0.36, turn=80):
        with m.at(0, 0.1):
            m.box(1.8, 0.24, 1.45, "#8d80a6")
        for s, x, w in ((-1, -0.68, 0.42), (1, 0.66, 0.44)):  # two pillars of blocks
            z = 0.0
            for k, tall in enumerate((0.29, 0.25, 0.3, 0.25)):
                with m.at(x + 0.012 * math.sin(k * 2.2 + s), 0, z):
                    stone(m, w + 0.03 * math.cos(k * 1.9 + s), tall, 0.27, 3 + k * 2 + (s > 0))
                z += tall + 0.004
        with m.at(0, 0, 1.1):  # the heavy stone over the door, round at the top
            top = [
                (0.93, 0),
                (0.95, 0.24),
                (0.86, 0.4),
                *ellipse(0.62, 0.26, 11, y=0.38, start=15, end=165),
                (-0.86, 0.4),
                (-0.95, 0.24),
                (-0.93, 0),
            ]
            rings = [[(x * by, y, 0.3 + (z - 0.3) * by) for x, z in top] for y, by in ((0, 1), (-0.3, 1), (-0.33, 0.985), (-0.345, 0.95))]
            m.loft(rings, lambda face: STONE[0] if face.normal.y < -0.4 else "#b4aac6" if face.normal.z > 0.3 else STONE_SHADE)
            pits(m, ((-0.78, 0.12), (-0.6, 0.3), (0.72, 0.1), (0.62, 0.32), (0.84, 0.28), (-0.42, 0.08), (0.45, 0.06)), -0.346)
            for s in (-1, 1):
                m.tube([(s * 0.5, -0.343, 0.0), (s * 0.53, -0.345, 0.28), (s * 0.58, -0.338, 0.49)], 0.009, STONE_SHADE, sides=6)
            with m.at(0, -0.34, 0.3):
                with m.at(tilt=90):
                    niche = [(0.27, 0), (0.275, 0.025), (0.24, 0.04), (0.225, 0.02), (0, 0.02)]
                    m.lathe(niche, lambda face: GOLD if out(face) < 0.23 else "#8d80a6", sides=32)
                with m.at(0, -0.06, -0.01, turn=-24):
                    head(m, 0.19, "#a79dbd", "#bdb3cf", "dog", sleeping=True, ink="#54486a")
        with m.at(-0.01, -0.14):
            side_door(m, 0.6, 1.02, "#e8a55c", "#f6bd45", (0.26, 0.22, 0.6))
            with m.at(0, -0.09, 0.8):  # a blind
                m.box(0.26, 0.012, 0.1, "#fbe8c0")
            with m.at(-0.2, -0.075, 0.46):
                m.box(0.09, 0.02, 0.2, "#b9bcc4", bevel=0.008)
                with m.at(0, -0.02, 0.07):
                    m.box(0.016, 0.03, 0.09, STEEL_DARK, bevel=0.005)
    with m.at(-2.56, -0.43, turn=-10):  # a mat before the door
        m.box(0.42, 0.62, 0.013, "#b9591a", bevel=0.005)
        with m.at(0.01, 0, 0.012):
            m.box(0.2, 0.62, 0.004, "#e88330")


def yard_door(m):
    """A yellow door with a flap for the pets at the right, up some steps with copper rails."""
    y, up = 0.45, 0.3
    with m.at(W / 2, y, up, turn=-90):
        side_door(m, 0.62, 1.14, "#ffd98c", "#f5d02a", (0.3, 0.62, 0.36))
        with m.at(0, -0.062, 0.53):
            m.text("YARD", 0.085, INK, depth=0.008, bold=0.025, width=0.34)
        with m.at(0.2, -0.062, 0.42):
            with m.at(tilt=90):
                m.cyl(0.038, 0.012, STEEL, sides=16)
            m.tube([(0, 0, 0), (0, -0.035, 0), (-0.12, -0.035, 0)], 0.013, STEEL, sides=8)
        with m.at(-0.02, -0.058, 0.08):
            m.box(0.26, 0.03, 0.27, "#e8a81c", bevel=0.012)
            with m.at(0, -0.014, 0.035):
                m.box(0.18, 0.012, 0.2, "#54545e", bevel=0.006)
                m.box(0.18, 0.02, 0.02, "#8a8c96")
    half, rise = 0.4, up / 3
    with m.at(W / 2, y, turn=-90):
        for k, reach in enumerate((0.38, 0.58, 0.78)):
            broad_step(m, -half - 0.012 * k, half + 0.012 * k, -reach, 0, up - rise * k, rise)
        with m.at(0, -0.2, up):
            m.box(0.6, 0.34, 0.012, "#a9aab0", bevel=0.005)
        for s in (-1, 1):
            banister(m, [(s * 0.38, -0.06, up), (s * 0.38, -0.34, up), (s * 0.4, -0.76, 0.1), (s * 0.44, -0.88, 0.0)], 0.28)


# --- what stands on the floor ---


def cart(m):
    """A green cart with tins of fish."""
    green, light = "#3f9443", "#66bb62"
    with m.at(z=0.13):
        m.box(0.6, 0.36, 0.022, "#28652e")
        for s in (-1, 1):
            with m.at(0, s * 0.18, tilt=-s * 7):
                m.box(0.64, 0.022, 0.17, green, bevel=0.007)
                with m.at(z=0.155):
                    m.box(0.67, 0.04, 0.026, light, bevel=0.009)
            with m.at(s * 0.3, lean=s * 9):
                m.box(0.022, 0.38, 0.17, green, bevel=0.007)
                with m.at(z=0.155):
                    m.box(0.04, 0.41, 0.026, light, bevel=0.009)
    wheel = [(0.09, 0), (0.095, 0.015), (0.095, 0.045), (0.085, 0.06), (0.05, 0.06), (0.045, 0.05), (0, 0.05)]
    for x, s in itertools.product((-0.21, 0.21), (-1, 1)):
        with m.at(x, s * 0.17, 0.095, tilt=s * -90):
            m.lathe(wheel, "#4a4a50", sides=20)
            with m.at(z=0.05):
                m.lathe([(0.042, 0), (0.036, 0.012), (0, 0.014)], "#ece9e4", sides=12)
    m.tube([(-0.32, 0, 0.13), (-0.42, 0, 0.12), (-0.52, 0, 0.3)], 0.014, STEEL, sides=8)
    m.tube([(-0.52, -0.09, 0.3), (-0.52, 0.09, 0.3)], 0.018, "#c9ccd2", sides=8)
    for i, (x, y, lean) in enumerate(((-0.14, 0.05, -8), (0.06, -0.06, 6), (0.19, 0.07, 12), (0.0, 0.1, 0))):
        with m.at(x, y, 0.15, lean=lean, tilt=5 * (i % 3) - 5):
            tall = 0.26 + 0.04 * (i % 2)
            tin = [(0.075, 0), (0.075, tall), (0.08, tall + 0.008), (0.07, tall + 0.016), (0, tall + 0.008)]
            m.lathe(tin, ("#b6c3cd", "#9fb0bd")[i % 2], sides=18)
            for z in (0.07, tall - 0.05):
                with m.at(z=z):
                    m.lathe([(0.075, 0), (0.081, 0.008), (0.075, 0.016)], "#d9e3ea", sides=18, open_ends=(True, True))


def kennel(m):
    """A little house of orange boards with a cloud and a rainbow on its side. Faces -Y."""
    w, deep, h, rise = 0.58, 0.72, 0.45, 0.24
    boards, dark = ("#c46a1c", "#b85f16", "#cf7526"), "#6b3a22"
    with m.at(0, 0.15):  # behind the room that one looks into
        m.box(w - 0.06, deep - 0.36, h, "#5a3010")
    for z in (0, h - 0.03):
        with m.at(0, -deep / 2 + 0.17, z):
            m.box(w - 0.06, 0.32, 0.03, "#6b3a16")
    for s in (-1, 1):
        with m.at(s * (w / 2 - 0.02), turn=s * 90):
            planks(m, deep, h, 6, boards)
        with m.at(s * (w / 2 - 0.045), -deep / 2 + 0.17):
            m.box(0.02, 0.32, h, "#6b3a16")
        with m.at(0, s * (deep / 2 - 0.02), turn=0 if s < 0 else 180):
            if s > 0:
                planks(m, w - 0.04, h, 5, boards)
            m.slab([(-w / 2, h), (w / 2, h), (0, h + rise)], 0.03, "#b85f16", back_face=True)
    with m.at(0, -deep / 2 - 0.005):  # boards around a round door
        m.slab([(-0.05, 0.4), (0.05, 0.4), (0.05, h), (-0.05, h)], 0.03, boards[2])
        for s in (-1, 1):
            m.slab([(s * 0.058, 0.4), (s * 0.158, 0.335), (s * 0.158, h), (s * 0.058, h)][::s], 0.03, boards[s])
            with m.at(s * 0.216, 0.015):
                m.box(0.1, 0.03, h, boards[0], bevel=0.005)
            frame = [(0, 0.41), (0.11, 0.37), (0.17, 0.28), (0.17, 0.02), (0.2, 0.012), (0.2, 0.295), (0.13, 0.393), (0, 0.437)]
            with m.at(0, -0.02):
                m.slab([(s * x, z) for x, z in frame][::s], 0.05, "#8a4a1c", back_face=True)
    with m.at(z=h + 0.01):
        roof(m, w, deep + 0.14, rise, ("#dc6a26", "#f29a18", "#e98330", "#cf5822", "#f0902a", "#df7228"), 6, 0.05, dark)
    with m.at(-w / 2 - 0.012, turn=-90):  # on the side that is seen
        for k, color in enumerate(("#e8322e", "#f5922e", "#f8dc3a", "#3fae58", "#4668c8")):
            r = 0.2 - 0.019 * k
            m.tube([(x, -0.01, z) for x, z in ellipse(r, r, 15, -0.1, 0.1, end=180)], 0.0105, color, sides=6)
        cloud = (
            (0.02, 0.09, 0.085),
            (0.1, 0.17, 0.1),
            (0.21, 0.15, 0.095),
            (0.28, 0.08, 0.075),
            (0.15, 0.07, 0.09),
            (-0.29, 0.08, 0.05),
            (-0.23, 0.1, 0.055),
        )
        for i, (x, z, r) in enumerate(cloud):
            with m.at(x, -0.02, z):
                m.ball(r, ("#b9b4c6", "#cbc7d6")[i % 2], scale=(1, 0.3, 0.85), sides=14)


def bowl(m, color, light, dark, r=0.15):
    """A heavy bowl of food, with a thick lip."""
    m.lathe([(r, 0), (r * 1.06, 0.015), (r * 0.93, 0.045), (r * 0.98, 0.06)], dark, sides=28, open_ends=(True, True))
    lip = [(r * 0.95, 0.05), (r * 1.1, 0.07), (r * 1.12, 0.09), (r * 1.02, 0.108), (r * 0.82, 0.1), (r * 0.72, 0.06), (0, 0.055)]
    m.lathe(lip, lambda face: dark if out(face) < r * 0.78 else light if face.normal.z > 0.75 else color, sides=28)
    for k in range(9):
        a, far = k * 2.4, r * 0.6 * math.sqrt(k / 9)
        with m.at(far * math.cos(a), far * math.sin(a), 0.062):
            m.ball(0.026, ("#a8703f", "#8f5a30", "#bd8450")[k % 3], scale=(1, 1, 0.7), sides=7)


def painter(m):
    """An easel with a picture of paws, a palette, a woolly block with a ball on a spring, and a little sledge."""
    with m.at(-0.16, 0.12):
        line = [-1 + k / 4 for k in range(8)]
        square = [*((t, -1) for t in line), *((1, t) for t in line), *((-t, 1) for t in line), *((-1, -t) for t in line)]
        block = [(x * 0.1, y * 0.1) for x, y in square]
        rings = [[(x, y, 0.42 * k / 8) for x, y in fuzzy(block, 0.004 if k % 2 else -0.004)] for k in range(9)]
        m.loft(rings, lambda face: "#8fe03c" if face.normal.z > 0.5 else "#5cab22" if face.normal.x > 0.4 else "#437f18")
        with m.at(z=0.42):
            m.tube([(0.022 * math.cos(a), 0.022 * math.sin(a), 0.008 * a) for a in (k * 0.6 for k in range(28))], 0.0055, STEEL, sides=5)
            with m.at(z=0.16):
                m.ball(0.045, "#f0562a", sides=14)
    with m.at(0.12, 0.02, turn=38):
        for x in (-0.17, 0.17):
            m.tube([(x, -0.07, 0), (x * 0.25, 0.02, 0.66)], 0.014, WOOD, sides=8)
        m.tube([(0, 0.2, 0), (0, 0.02, 0.66)], 0.014, WOOD_DARK, sides=8)
        with m.at(0, -0.06, 0.16, tilt=-9):
            m.box(0.42, 0.045, 0.024, WOOD_LIGHT, bevel=0.007)
            with m.at(z=0.024):
                m.box(0.42, 0.024, 0.32, "#fdfbf6", bevel=0.006)
                for x, z, color in ((-0.1, 0.1, "#f07ab8"), (0.02, 0.18, "#3f9fd8"), (0.12, 0.25, "#f5a83a")):
                    patch(m, ellipse(0.034, 0.029, 14, x, z), color, -0.012, 0.003)
                    for a, b in ellipse(0.051, 0.05, 3, x, z, 50, 130):
                        patch(m, ellipse(0.012, 0.014, 9, a, b), color, -0.012, 0.003)
    with m.at(0.22, -0.2, tilt=-52, turn=16):  # the palette
        corners = ((0.13, 0.09), (0.08, 0.21), (-0.06, 0.22), (-0.13, 0.15), (-0.13, 0.04), (-0.03, 0.0), (0.03, 0.04), (0.09, 0.01))
        m.slab([(x, z) for x, z, _ in curve([(*p, 0) for p in (*corners, corners[0])], 33)[:-1]], 0.016, "#f0dfa0", back_face=True)
        blobs = ((-0.08, 0.17), (-0.02, 0.19), (0.05, 0.17), (0.08, 0.11), (-0.09, 0.1), (-0.04, 0.06))
        for (x, z), color in zip(blobs, ("#e8402e", "#f5a82a", "#3f8fe0", "#a84ae0", "#f5e03a", "#5ad04a")):
            patch(m, ellipse(0.02, 0.017, 10, x, z), color)
        patch(m, ellipse(0.013, 0.013, 10, 0.01, 0.12), "#5a4a2a", 0, 0.002)
    with m.at(-0.12, -0.24):
        for s in (-1, 1):
            m.tube([(-0.12, s * 0.06, 0.012), (0.1, s * 0.06, 0.012), (0.15, s * 0.06, 0.05)], 0.009, "#d8dde4", sides=6)
        with m.at(z=0.03):
            seat = [(0.09, 0), (0.115, 0.03), (0.12, 0.09), (0.105, 0.105), (0.09, 0.09), (0.08, 0.05), (0, 0.04)]
            m.lathe(seat, shades("#e87a90", "#c94a66"), sides=24, squash=0.75)


def slide(m):
    """A woolly half-pipe on a purple post, to climb and scratch."""
    purple = ("#6a45a8", "#a07ae0")
    woolly(m, [(0.13, 0, 0.1), (0.14, 0.03, 0.3), (0.12, 0.05, 0.5), (0.06, 0.055, 0.5)], purple, 0.006, 40)
    woolly(m, [(0.052, z * 0.052, 0.3 + 0.3 * (z % 2)) for z in range(1, 7)], purple, 0.005, 28)
    with m.at(0, 0, 0.48, turn=-28, tilt=-24):
        for r, color, order in ((0.15, "#d85cb8", -1), (0.118, "#6d3474", 1)):
            rows = [[(x, 0.095 * k, z) for x, z in fuzzy(ellipse(r, r, 19, start=-195, end=15), 0.003)] for k in range(-2, 3)]
            m.sheet(rows[::order], color, smooth=True)
        edge = ellipse(0.134, 0.134, 19, start=-195, end=15)
        for y in (-0.19, 0.19):
            m.tube([(x, y * (1 + 0.02 * (i % 2)), z) for i, (x, z) in enumerate(edge)], 0.021, "#f486dc", sides=8)
        for x, z in (edge[0], edge[-1]):
            m.tube([(x, y, z) for y in (-0.19, -0.06, 0.06, 0.19)], 0.024, "#f79ce4", sides=8)


def skateboard(m):
    deck = ((-0.28, 0.115, 0.035), (-0.25, 0.1, 0.065), (-0.19, 0.08, 0.075), (0.19, 0.08, 0.075), (0.25, 0.1, 0.065), (0.28, 0.115, 0.035))
    m.loft([[(x, -b, z), (x, b, z), (x, b, z + 0.016), (x, -b, z + 0.016)] for x, z, b in deck], shades("#a4e044", "#6aa422"))
    for x, y in itertools.product((-0.15, 0.15), (-0.06, 0.06)):
        with m.at(x, y, 0.035, tilt=90), m.at(z=-0.014):
            m.cyl(0.034, 0.028, "#f2f0ea", sides=14)


def surfboard(m):
    """Leans against a wall behind the origin."""
    right = [(0.165 * math.sin(math.pi * k / 14) ** 0.62, 1.2 * k / 14) for k in range(15)]
    outline = [*right, *((-x, z) for x, z in right[-2:0:-1])]
    with m.at(tilt=-9):
        m.slab(outline, 0.035, "#ffe62e", back_face=True)
        for x in (-0.07, 0.045):
            patch(m, [(x, 0.09), (x + 0.03, 0.09), (x + 0.03, 1.1), (x, 1.1)], "#e0281e", 0, 0.004)
        m.tube([(x, 0.017, z) for x, z in (*outline, outline[0])], 0.018, "#d8a81a", sides=6)


def till(m):
    """A dark counter in front on the left. Whoever works there stands by the wall."""
    top, front = "#6b5038", "#54402e"
    long = 1.06
    with m.at(-2.36, -1.61, turn=90):
        with m.at(z=0.03):
            m.box(long, 0.34, 0.3, front, bevel=0.01)
        m.box(long - 0.04, 0.3, 0.04, "#33271c")
        for k in range(4):
            with m.at(-long / 2 + (k + 0.5) * long / 4, -0.17, 0.075):
                m.box(long / 4 - 0.03, 0.02, 0.22, "#7a5c40", bevel=0.008)
                with m.at(0, -0.008, 0.035):
                    m.box(long / 4 - 0.09, 0.012, 0.15, "#64492f", bevel=0.006)
        with m.at(z=0.325):
            m.box(long + 0.08, 0.44, 0.04, top, bevel=0.014)
        for k in range(3):
            with m.at(0, -0.12 + 0.12 * k, 0.3655):
                m.box(long + 0.04, 0.004, 0.0015, "#4a3725")
        with m.at(0.02, 0.03, 0.365, turn=180):
            goods.till(m, "#e8822e")
        with m.at(0.36, -0.06, 0.365):  # a bell
            m.lathe([(0.05, 0), (0.052, 0.012), (0.045, 0.03), (0.02, 0.05), (0, 0.052)], GOLD_LIGHT, sides=16)
            with m.at(z=0.05):
                m.ball(0.01, GOLD_DARK, sides=6)
        with m.at(-0.36, 0, 0.365, turn=12):  # a crate with a cross on its lid
            m.box(0.27, 0.27, 0.22, "#8d8676", bevel=0.01)
            for z in (0.0, 0.19):
                with m.at(z=z):
                    m.box(0.285, 0.285, 0.035, "#a59d8a", bevel=0.008)
            for turn in (45, -45):
                with m.at(z=0.223, turn=turn):
                    m.box(0.035, 0.33, 0.008, "#c6beaa", bevel=0.003)
    with m.at(-W / 2, -1.72, 1.0, turn=90):  # food on a shelf over it, and leads on hooks
        d.wall_shelf(m, 0.7, ("#e8a02e", "#4f9fd8", "#e870ad", "#6ac545", "#8a5ac0"))
        for k, color in enumerate(("#e0402e", "#3f8fe0", "#f0b82a", "#6a45a8")):
            x = -0.27 + 0.18 * k
            loop = [(x + 0.045 * a, -0.04, -0.24 + 0.16 * b) for a, b in ellipse(1, 1, 21, start=90, end=449)]
            m.tube(loop, 0.009, color, sides=6)
            with m.at(x, -0.03, -0.09):
                m.box(0.018, 0.05, 0.03, STEEL, bevel=0.004)
    d.staff(m, -2.76, -1.6, turn=90)
    for y in (-1.2, -1.85):
        m.spot("order", -1.96, y, turn=-90)
    m.side_way("counter", (-1.36, -0.45), (-2.2, -0.86), (-2.76, -0.9), (-2.76, -1.25))
    m.side_way("till", (-1.36, -0.45), (-1.62, -1.0), (-1.7, -1.52))


def balls(m):
    """A blue basket full of them."""
    m.lathe(
        [(0.12, 0), (0.16, 0.16), (0.175, 0.17), (0.175, 0.2), (0.155, 0.2), (0.15, 0.12), (0, 0.12)],
        shades("#8fc4ee", "#4f8fd0"),
        sides=24,
    )
    for k, color in enumerate(("#f0562a", "#ffd63a", "#8fe03c", "#e870ad", "#f4f0e6")):
        a = 1.257 * k + 0.4
        with m.at(0.085 * math.cos(a), 0.085 * math.sin(a), 0.19 + 0.012 * (k % 2)):
            m.ball(0.056, color, sides=14)
    with m.at(z=0.25):
        m.ball(0.056, "#a468e6", sides=14)


def mirror_ball(m):
    """Hangs from an arm on a wall that faces -Y, and shines in many greys."""
    r, rows, around = 0.21, 10, 20
    m.tube([(0, 0, 0), (0, -0.26, 0.02), (0, -0.3, -0.03)], 0.016, STEEL_DARK, sides=8)
    with m.at(0, -0.02, -0.06):
        m.box(0.07, 0.04, 0.12, STEEL_DARK, bevel=0.01)
    with m.at(0, -0.3, -0.08 - r):
        with m.at(z=r - 0.005):
            m.cyl(0.05, 0.045, STEEL, sides=14)
        m.ball(r - 0.006, "#6b6f78", sides=20)
        for j in range(rows):
            low, high = (math.pi * ((j + t) / rows - 0.5) for t in (0.05, 0.95))
            for k in range(around):
                tone = (
                    0.45
                    + 0.3 * math.sin(k * 0.9 + 1) * math.cos(low)
                    + 0.3 * math.sin(low)
                    + 0.35 * noise.cell(Vector((k + 0.5, j + 0.5, 0.5)))
                )
                a, b = (math.tau * (k + t) / around for t in (0.05, 0.95))
                tile = [
                    [(r * math.cos(v) * math.cos(u), r * math.cos(v) * math.sin(u), r * math.sin(v)) for u in (a, b)] for v in (low, high)
                ]
                m.sheet(tile, mixed("#7d828e", "#f8faff", tone))


def pet_places(m):
    """Beds, cushions, and the places of the pets and their friends on the mat."""
    with m.at(-1.14, -1.79):
        round_bed(m, 0.46, ("#d9649c", "#ffb4d4"), "#b5608f", seed=1)
        m.spot("petHome", z=0.06, turn=5)
        m.spot("petCare", -0.108, 0.404, 0.19, turn=195)  # where the keeper brushes it: on the rim
    with m.at(2.42, -0.92):
        round_bed(m, 0.46, ("#3f5fb0", "#8fb0f2"), "#3a559c", seed=2)
        m.spot("petHome", z=0.06, turn=-50)
        m.spot("petCare", -0.23, 0.35, 0.19, turn=-147)
    m.spot("petCare", -0.35, -0.65, 0.02, turn=-37)
    for x, y, turn in ((-0.05, -0.4, 30), (-0.5, -0.1, -60), (0.5, -0.7, 120)):
        m.spot("petFloor", x, y, 0.02, turn=turn)
    for x, y, turn in ((0.42, -0.97, 150), (-0.85, 0.02, 100), (0.8, -0.55, -70), (0.2, 0.08, 0)):
        m.spot("pet", x, y, 0.02, turn=turn)
    m.spot("fetch", -0.72, -0.6, 0.02, turn=90)
    cushion = [(0.19, 0, 0.1), (0.245, 0.035, 0.3), (0.25, 0.06, 0.6), (0.21, 0.1, 0.8), (0.1, 0.118, 0.7), (0.03, 0.12, 0.7)]
    for x, y, turn, colors in (
        (-1.84, 0.03, 70, ("#8a5ac0", "#b892e6")),
        (1.98, 0.08, -80, ("#3f78c4", "#86b4ee")),
        (-0.06, -1.7, 10, ("#ee8a30", "#ffbe78")),
    ):
        with m.at(x, y):
            woolly(m, cushion, colors, 0.007, 56)
        m.spot("cuddle", x, y, 0.12, turn=turn)


def build(m):
    shell(m)
    ground(m, floor_tubes(m))
    with m.at(*MAT):
        mat(m)
    entry(m)
    garden(m)
    target_machine(m)
    ice_cave(m)
    workshop(m)
    with m.at(-1.95, 2.06, turn=8):
        hutch(m)
    m.side_way("hutch", (-1.05, 0.7), (-1.55, 0.8), (-2.0, 0.76))
    stone_front(m)
    yard_door(m)
    tubes(m)
    round_of_pets(m)
    till(m)
    pet_places(m)
    for x, r, color, light, ears in (
        (-2.42, 0.2, "#f7e04a", "#fff6a8", "bear"),
        (-1.38, 0.19, "#f5a8d6", "#ffd6ee", "bunny"),
        (1.3, 0.19, "#f2605c", "#ff9c94", "dog"),
        (2.44, 0.21, "#a468e6", "#cfa2fa", "cat"),
    ):
        with m.at(x, 1.6, 2.05, lean=5 if x > 0 else -5):
            head(m, r, color, light, ears)
    with m.at(1.84, 0.72):
        d.chat(m)
    with m.at(-2.4, 0.3):
        painter(m)
    with m.at(-0.6, -1.97):  # out of the way from the pink bed to the cushion
        slide(m)
    with m.at(2.32, 1.16, turn=8):  # clear of the stairs and their railing
        cart(m)
    with m.at(2.08, -1.74, turn=42, scale=1.05):
        kennel(m)
    with m.at(1.27, -1.86, turn=14):
        skateboard(m)
    with m.at(0.69, -1.92, turn=12):  # two sorts of food in a wooden tray
        m.box(0.5, 0.26, 0.05, "#c07c14", bevel=0.012)
        with m.at(z=0.048):
            for s in (-1, 1):
                with m.at(0, s * 0.09):
                    m.box(0.44, 0.03, 0.035, "#eda82c", bevel=0.008)
            for x, wide in ((-0.205, 0.03), (0, 0.04), (0.205, 0.03)):
                with m.at(x):
                    m.box(wide, 0.16, 0.035, "#eda82c", bevel=0.008)
        for s in (-1, 1):
            with m.at(s * 0.105, 0, 0.0505):
                m.box(0.17, 0.15, 0.002, "#7a4a0c")
                for k in range(8):
                    with m.at(-0.055 + 0.037 * (k % 4), -0.032 + 0.064 * (k // 4), 0.004):
                        m.ball(0.022, mixed("#9c641c", "#e0a860", 0.2 * (k % 3) + 0.1 * s), scale=(1, 1, 0.6), sides=7)
    with m.at(0.96, 1.49):
        bowl(m, "#3fae4a", "#7ada74", "#24742e")
    with m.at(1.17, 1.24):
        bowl(m, "#eda020", "#ffcf60", "#a8640c")
    with m.at(-0.5, 1.27):
        beach_ball(m, 0.13, ("#e0322c", "#fff2a0"))
    with m.at(2.96, -0.32, turn=-68):
        surfboard(m)
    with m.at(2.95, -1.93):  # a barrel of food on a glass foot
        m.lathe([(0.15, 0), (0.16, 0.02), (0.16, 0.2), (0.15, 0.22)], "#8fdcee", sides=24, open_ends=(True, True))
        barrel = [
            (0.17, 0.21),
            (0.19, 0.23),
            (0.18, 0.27),
            (0.175, 0.42),
            (0.195, 0.45),
            (0.2, 0.49),
            (0.18, 0.51),
            (0.15, 0.5),
            (0.14, 0.44),
            (0, 0.44),
        ]
        m.lathe(barrel, lambda face: "#2b2622" if out(face) < 0.145 else "#6d645e", sides=28)
    with m.at(-2.98, -2.0):
        balls(m)
    with m.at(-W / 2, -1.6, 2.08, turn=90):
        mirror_ball(m)
