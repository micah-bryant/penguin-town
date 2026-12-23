"""A round, fluffy pet, as sold in the Pet Shop and taken for walks outside. A little over
half as tall as a penguin, wider than tall, with plump locks that fan out round its face from a parting, and hair behind
that hangs close to its body and ends in a zigzag of soft tips."""

import itertools
import math

from mathutils import Vector

INK, WHITE = "#16161c", "#ffffff"
FLAT = "glow"
"""The material of its face, which looks the same from all sides, as if drawn."""
SHAPE = (
    (0, 0),
    (0.05, 0.003),
    (0.086, 0.02),
    (0.108, 0.047),
    (0.118, 0.085),
    (0.114, 0.12),
    (0.097, 0.162),
    (0.077, 0.188),
    (0.036, 0.206),
    (0, 0.211),
)
"""The body from the ground up: how far out, and how high."""
SIDES = 16
"""How many flat sides it has."""
LOCKS = (
    # Each lock on the right: where it grows from, a point it arches toward, its tip, where its broad side faces, and half of
    # how wide and how thick it is. The left has the same.
    ((0.016, -0.05, 0.184), (0.036, -0.045, 0.248), (0.07, 0.004, 0.234), (0.1, -0.8, 0.6), 0.031, 0.018),
    ((0.044, -0.042, 0.174), (0.086, -0.018, 0.224), (0.118, 0.03, 0.2), (0.25, -0.8, 0.6), 0.034, 0.02),
    ((0.072, -0.044, 0.166), (0.116, -0.036, 0.186), (0.144, -0.006, 0.152), (0.4, -0.8, 0.5), 0.0295, 0.017),
    ((0.086, -0.014, 0.13), (0.124, -0.01, 0.136), (0.142, 0.012, 0.1), (0.6, -0.7, 0.4), 0.028, 0.016),
)
MOP = (
    # The hair behind lies close to the body, in two layers. For each: how far its locks swell, how high the notch in the
    # middle and its upper edge are, and for each lock on the right its tip and the notch after it, as degrees from the middle and heights.
    (0.008, 0.114, 0.162, ((34, 0.083), (39, 0.114)), ((62, 0.083), (67, 0.114)), ((82, 0.092), (92, 0.125))),
    (0.018, 0.158, 0.2075, ((20, 0.132), (25, 0.158)), ((50, 0.13), (55, 0.157)), ((79, 0.134), (92, 0.16))),
)
RIM = 0.0018
"""How thick the line round its eyes is."""
WHITE_OVER = 0.0055
"""How far the white of its eyes is over the body, which has corners that it cuts."""
PITCH = 18
"""How many degrees it looks up. The camera always looks down on it, by 14 or more and mostly about 40, which would hide its mouth."""
EYES = (
    # The right half of the white: how far to the side, and from how low to how high.
    (0, 0.0862, 0.162),
    (0.0084, 0.0785, 0.1715),
    (0.022, 0.069, 0.1775),
    (0.0366, 0.0665, 0.1758),
    (0.0519, 0.0699, 0.1685),
    (0.0664, 0.0776, 0.156),
    (0.0778, 0.089, 0.1395),
    (0.086, 0.1035, 0.1205),
)
LIDDED = (
    (0, 0.0833, 0.1266),
    (0.0084, 0.0774, 0.1275),
    (0.023, 0.0721, 0.1298),
    (0.0397, 0.0701, 0.1301),
    (0.058, 0.0729, 0.1294),
    (0.0733, 0.08, 0.118),
    (0.0825, 0.0897, 0.1095),
    (0.0858, 0.0955, 0.1035),
)
"""The same with the lids half closed."""


CUTS = ((0, 0.95), (0.4, 1.05), (0.74, 0.86), (0.93, 0.5))
"""Where a lock is cut across, from 0 at its root to 1 at its tip, and how much of its full width it has there."""


def mirrored(side, start, bend, tip, broad):
    """A lock's points as given for the right (side 1), or the same on the left (side -1)."""
    a, b, c, d = ((side * x, y, z) for x, y, z in (start, bend, tip, broad))
    return a, b, c, d


def lock(m, start, bend, tip, broad, wide, thick, color, fur, cuts=CUTS, around=6):
    """A lock of hair like a plump petal: as broad where it grows from the head as in its middle, arched, and round at its
    end, which droops."""
    a, b, c = (Vector(p) for p in (start, bend, tip))
    rings = []
    for t, w in cuts:
        at = a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t
        along = ((b - a) * (1 - t) + (c - b) * t).normalized()
        across = Vector(broad).cross(along).normalized()
        up = along.cross(across)
        turns = [2 * math.pi * k / around for k in range(around)]
        rings.append([tuple(at + across * wide * w * math.cos(g) + up * thick * w * math.sin(g)) for g in turns])
    m.loft([*rings, [tip]], color, smooth=True, open_ends=(True, True), material=fur)


def mop(m, flare, middle, top, *locks, color, fur):
    """A layer of the hair behind: one piece, which falls from the crown over the body and ends in a zigzag of soft tips."""
    half, last = [(0, middle, 0)], (0, middle)
    for tip, notch in locks:
        wide, deep = tip[0] - last[0], last[1] - tip[1]
        half += [(last[0] + wide * 0.38, tip[1] + deep * 0.32, 1), (last[0] + wide * 0.78, tip[1], 1)]
        half += [(tip[0], tip[1] + deep * 0.22, 0.8), (*notch, 0)]
        last = notch
    # From under the ends up to the crown: how much of the way up, and how far over the body between the locks and on them.
    # They swell in the middle and lie close at both ends, or they would look like quills from the side.
    shape = [(0, 0.003, flare * 0.55), (0.35, 0.004, flare), (1, -0.001, 0)]
    if top > 0.18:
        shape.insert(2, (0.64, 0.0035, flare * 0.8))
    rows = [[] for _ in range(len(shape) + 1)]
    for side, columns in ((1, half[::-1]), (-1, half[1:])):
        for degrees, edge, full in columns:
            a, ends = math.radians(degrees) * side, degrees == last[0]
            heights = [(edge + 0.012, -0.004), *((edge + (top - edge) * t, low + more * full) for t, low, more in shape)]
            for row, (z, over) in zip(rows, heights):
                r = out(z) + (-0.003 if ends else over)
                row.append((r * math.sin(a), r * math.cos(a), z))
    m.sheet(rows, color, smooth=True, material=fur)


def strand(m, side, color, fur):
    """One of the two thin hairs in the parting."""
    at = [(side * 0.002, 0, 0.2, 0.0034), (side * 0.007, 0, 0.23, 0.0026)]
    rings = [[(x + r * math.cos(g), y + r * math.sin(g), z) for g in (0, 2 * math.pi / 3, 4 * math.pi / 3)] for x, y, z, r in at]
    m.loft([*rings, [(side * 0.024, 0, 0.254)]], color, smooth=True, open_ends=(True, True), material=fur)


def out(z):
    """How far the body reaches at a height."""
    for (a, low), (b, high) in itertools.pairwise(SHAPE):
        if low <= z <= high:
            return a + (b - a) * (z - low) / (high - low)
    raise ValueError(f"no body at {z}")


def on(x, z, over=0.0):
    """The point on the front of its body so far to the side and up, or so far over that."""
    r = out(z)
    corners = [(r * math.sin(a), r * math.cos(a)) for a in (math.pi * (2 * k + 1) / SIDES for k in range(-SIDES // 4 - 1, SIDES // 4 + 1))]
    for (a, near), (b, far) in itertools.pairwise(corners):
        if a <= x <= b:
            return (x, -(near + (far - near) * (x - a) / (b - a)) - over, z)
    raise ValueError(f"the body is not so wide: {x} at {z}")


def body(m, color, fur, behind=True):
    """Round, a little flat below, with hair parted in the middle of its crown."""
    m.lathe(SHAPE, color, sides=SIDES, material=fur)
    for s in (-1, 1):
        for start, bend, tip, broad, wide, thick in LOCKS:
            lock(m, *mirrored(s, start, bend, tip, broad), wide, thick, color, fur)
        strand(m, s, color, fur)
    for layer in MOP if behind else ():
        mop(m, *layer, color=color, fur=fur)


def patch(m, columns, color, over, rows=3):
    """A patch on its front, given as how far to the side, how low and how high it reaches from left to right."""
    m.sheet([[on(x, low + (high - low) * k / rows, over) for x, low, high in columns] for k in range(rows + 1)], color, material=FLAT)


def dot(m, x, z, wide, tall, color, over, corners):
    """An oval on its front. `wide` and `tall` are from its middle."""
    turns = [2 * math.pi * k / corners for k in range(corners)]
    m.loft(
        [[on(x + wide * math.cos(a), z + tall * math.sin(a), over) for a in turns], [on(x, z, over + 0.0005)]],
        color,
        open_ends=(True, True),
        material=FLAT,
    )


def eyes(m, white=EYES, shine=0.1205):
    """One large white shape with two tall pupils close together."""
    columns = [*((-x, low, high) for x, low, high in reversed(white[1:])), *white]
    patch(m, columns, WHITE, WHITE_OVER)
    rim = [(x, low) for x, low, _ in columns] + [(x, high) for x, _, high in reversed(columns)]
    grown = []
    for k, (x, z) in enumerate(rim):
        (a, b), (c, d) = rim[k - 1], rim[(k + 1) % len(rim)]
        long = math.hypot(c - a, d - b)
        grown.append((x + (d - b) / long * RIM, z - (c - a) / long * RIM))
    # Its outer edge lies closer to the body, so that there is hardly a gap under the white from the side.
    m.sheet([[on(x, z, over) for x, z in [*ring, ring[0]]] for ring, over in ((grown, 0.0041), (rim, WHITE_OVER))], INK, material=FLAT)
    for s in (-1, 1):
        dot(m, s * 0.021, 0.1105, 0.013, 0.0205, INK, 0.0069, m.q(24, 12))
        dot(m, s * 0.021, shine, 0.0048, 0.0064, WHITE, 0.0081, m.q(12, 8))


def line(m, points, thick=0.0045, over=0.0022):
    """A drawn line through points on its front, from left to right."""
    m.sheet([[on(x, z + side * thick / 2, over) for x, z in points] for side in (-1, 1)], INK, material=FLAT)


def mouth(m, wide, middle, curve):
    """A line `wide` from corner to corner, whose corners are so much higher than its middle, each with a dimple."""
    line(m, [(wide / 2 * t, middle + curve * t * t) for t in (-1, -0.66, -0.33, 0, 0.33, 0.66, 1)])
    for s in (-1, 1):
        x, z = s * wide / 2, middle + curve
        up = math.copysign(0.0035, curve)
        line(m, sorted([(x - s * 0.003, z + up), (x + s * 0.003, z - up)]), 0.005)


def looking_up(m):
    """Everything is made level, then turned back about the middle of the body."""
    return m.at(y=-0.1 * math.sin(math.radians(PITCH)), z=0.096 - 0.1 * math.cos(math.radians(PITCH)), tilt=-PITCH)


def face(m):
    eyes(m)
    mouth(m, 0.084, 0.0375, 0.0137)


def grumpy(m):
    """Half-closed eyes under flat brows, and a frown."""
    eyes(m, LIDDED, 0.1185)
    brow = ((0.0, 0.1268), (0.012, 0.1285), (0.028, 0.1318), (0.055, 0.1316), (0.076, 0.1268))
    line(m, [*((-x, z) for x, z in reversed(brow[1:])), *brow], 0.0045, 0.0085)
    mouth(m, 0.05, 0.0485, -0.0095)


def toothy(m):
    """Two big teeth under its smile."""
    face(m)
    for grow, color, over in ((0.0016, INK, 0.002), (0, WHITE, 0.0032)):
        half = 0.0217 + grow
        across = [half * t for t in (-1, -0.75, -0.4, 0, 0.4, 0.75, 1)]
        patch(
            m,
            [
                (x, 0.0375 - (0.0155 + grow) * (1 - (x / half) ** 2) ** 0.6 + 0.0035 * (x / half) ** 2, 0.0375 + 0.0035 * (x / half) ** 2)
                for x in across
            ],
            color,
            over,
            1,
        )
    m.sheet([[on(x, z, 0.0044) for x in (-0.0009, 0.0009)] for z in (0.0225, 0.0375)], INK, material=FLAT)


def fluffball(m, color, fur="body", behind=True):
    """A whole pet. Faces -Y. `fur` is the material of its fur, and `behind` whether it has hair there."""
    with looking_up(m):
        body(m, color, fur, behind)
        face(m)


def likeness(m, color, white: str | None = WHITE):
    """The pet again with a third of the faces, for statues and as carved in snow or stone. Its eyes are open if `white` has
    a color."""
    few = ((0, 0.95), (0.5, 1.08), (0.88, 0.62))
    beside = ((0.05, 0.03, 0.18), (0.114, 0.076, 0.176), (0.084, 0.076, 0.09), (0.7, 0.7, 0.4), 0.045, 0.02)
    with looking_up(m):
        m.lathe([SHAPE[k] for k in (1, 3, 5, 7, 9)], color, sides=10)
        for s in (-1, 1):
            for start, bend, tip, broad, wide, thick in (*LOCKS, beside):
                lock(m, *mirrored(s, start, bend, tip, broad), wide, thick, color, "body", few, 4)
        lock(m, (0, 0.05, 0.19), (0, 0.128, 0.176), (0, 0.108, 0.09), (0, 1, 0.4), 0.05, 0.02, color, "body", few, 4)
        if white:
            half = EYES[1::2]
            patch(m, [*((-x, low, high) for x, low, high in reversed(half)), EYES[0], *half], white, 0.0055, 2)
            for s in (-1, 1):
                dot(m, s * 0.021, 0.1105, 0.013, 0.0205, INK, 0.0075, 6)


def flat_picture(m, size, color):
    """A pet drawn on a board that faces -Y, so much across: a round body with eight locks round its top."""
    outline = []
    for k in range(25):
        a = math.radians(-20 + 220 * k / 24)
        bump = abs(math.sin(math.pi * 8 * k / 24)) ** 0.6
        outline.append(((0.4 + 0.11 * bump) * math.cos(a), (0.36 + 0.11 * bump) * math.sin(a)))
    outline += [(0.4 * math.cos(a), 0.36 * math.sin(a)) for a in (math.radians(225 + 22.5 * k) for k in range(5))]
    m.slab([(x * size, z * size) for x, z in outline], 0.012, color)
    with m.at(y=-0.004):
        eyes = [(0.29 * math.cos(a), 0.02 + (0.17 - 0.05 * abs(math.cos(a))) * math.sin(a)) for a in (math.tau * k / 12 for k in range(12))]
        m.slab([(x * size, z * size) for x, z in eyes], 0.012, WHITE)
    for s in (-1, 1):
        with m.at(s * 0.075 * size, -0.012, -0.03 * size):
            m.box(0.07 * size, 0.012, 0.13 * size, INK)


def build(m):
    fluffball(m, "#ffffff", fur="tint")  # the game gives each pet its own color
