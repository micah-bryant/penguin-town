"""What a study is furnished with, for any room: wooden panels, desks and what lies on them, books, leather seats, pictures, lamps and
fans. What hangs on a wall or stands against one faces -Y, like everything in furniture.py."""

import itertools
import math
from random import Random

import furniture as f
from decor import written
from drawn import arc, beam, dot, grained, tabletop, turns
from plants import broad_leaves, soil
from rough import mixed, mug, patchy

DARK, TIMBER, PANEL = "#4a2c20", "#7a4c34", "#684032"
SPINES = ("#a8402e", "#7a3a28", "#c9722e", "#3f5f7a", "#8f2f2a", "#6b7f4a", "#5a3326")


# --- walls and plates ---


def moulding(m, length, z, high, color, out=0.03):
    """A strip along a wall that faces -Y."""
    with m.at(0, -out / 2, z):
        m.box(length, out, high, color, bevel=min(out, high) * 0.35)


def wainscot(m, w, count, h=0.42, wood="#5d3a2c"):
    """Wooden panels along the foot of a wall that faces -Y, with a rail on top."""
    with m.at(0, -0.012):
        m.box(w, 0.024, h, DARK)
    for z, high, color, out in ((0, 0.07, "#3f241b", 0.05), (0.065, 0.018, "#6b4636", 0.04), (h - 0.05, 0.03, "#54332a", 0.045)):
        moulding(m, w, z, high, color, out)
    with m.at(0, -0.032, h - 0.02):
        beam(m, w, 0.064, 0.045, "#6b4636", 3, 0.014, 2, sides=("front",))
    step = w / count
    for k in range(count):
        with m.at((k + 0.5) * step - w / 2, -0.03, 0.1):
            beam(m, step - 0.06, 0.02, h - 0.165, wood, k, 0.007, 4, sides=("front",))
            with m.at(0, -0.013, 0.035):
                m.box(step - 0.145, 0.012, h - 0.235, "#3f241b")
                with m.at(0, -0.006, 0.008):
                    beam(m, step - 0.16, 0.016, h - 0.251, ("#7a5038", "#825840", "#744a34")[k % 3], k + 9, 0.008, 4, sides=("front",))


def rounded(m, w, depth, h, r, color):
    """A plate with round corners, its middle on the origin."""
    corners = (
        (w / 2 - r, depth / 2 - r, 0),
        (r - w / 2, depth / 2 - r, 90),
        (r - w / 2, r - depth / 2, 180),
        (w / 2 - r, r - depth / 2, 270),
    )
    ring = [
        (x + r * math.cos(math.radians(a + k * 18)), y + r * math.sin(math.radians(a + k * 18))) for x, y, a in corners for k in range(6)
    ]
    m.loft([[(x, y, z) for x, y in ring] for z in (0, h)], color)


def ledge(m, w, depth, h, r, color):
    """A plate against a wall that faces -Y, its two front corners round."""
    corner = [(r - r * math.cos(a), r - r * math.sin(a)) for a in (math.pi / 2 * k / 6 for k in range(7))]
    left = [(-w / 2 + x, -depth + y) for x, y in corner]
    ring = [(-w / 2, 0), *left, *((-x, y) for x, y in reversed(left)), (w / 2, 0)]
    m.loft([[(x, y, z) for x, y in ring] for z in (0, h)], color)


# --- furniture ---


def padded(m, w, d, h, color, seed=0, buttons=(), piping="", soft=0.3, coarse: float = 1):
    """A stuffed cushion lying on the origin and facing up: pulled down at its buttons, with pleats along its edge, piping around it and
    stitches beside that. `soft` is how much of its height bulges. A `coarse` one, above 1, has fewer triangles for a room with many."""
    dark, light = mixed(color, "#1a0a08", 0.42), mixed(color, "#ffd8a8", 0.09)
    across, along, low = max(8, round(w / 0.026 / coarse)), max(6, round(d / 0.028 / coarse)), h * (1 - soft)

    def place(u, v, lift=0.0):
        """A point of its top, each of `u` and `v` from -1 to 1."""
        x, y = w / 2 * u * (1 - 0.045 * abs(v) ** 7), d / 2 * v * (1 - 0.045 * abs(u) ** 7)
        full = max(0, (1 - abs(u) ** 5) * (1 - abs(v) ** 5)) ** 0.5
        edge = max(abs(u), abs(v))
        pleat = 0.05 * h * math.sin(19 * (u if abs(v) > abs(u) else v) + seed) * edge**4 * (1 - edge**12)
        z = low + h * soft * full * (0.9 + 0.2 * patchy(x, y, 0.13, seed)) + pleat
        z -= sum(h * 0.42 * math.exp(-((x - bx) ** 2 + (y - by) ** 2) / 0.0011) for bx, by in buttons)
        return x, y, z + lift

    def shade(at):
        up = (at.z - low) / max(1e-6, h * soft)
        return mixed(dark, light, 0.42 + 0.5 * max(-0.5, min(1, up)) * (0.7 + 0.5 * patchy(at.x, at.y, 0.1, seed + 2)))

    us, vs = ([2 * k / count - 1 for k in range(count + 1)] for count in (across, along))
    m.sheet([[place(u, v) for u in us] for v in vs], shade, smooth=True, blend=True)
    rim = [(u, -1) for u in us] + [(1, v) for v in vs[1:]] + [(u, 1) for u in us[-2::-1]] + [(-1, v) for v in vs[-2:0:-1]]
    edge = [place(u, v) for u, v in rim]
    m.loft(
        [
            [(x * k, y * k, z * up) for x, y, z in edge]
            for k, up in (((0.95, 0), (1.01, 0.25), (1.015, 0.7), (1, 1)) if coarse == 1 else ((0.97, 0), (1.015, 0.6), (1, 1)))
        ],
        lambda at: mixed(dark, color, 0.25 + 0.8 * at.z / h),
        open_ends=(False, True),
        smooth=True,
        blend=True,
    )
    if piping:
        m.tube([*edge[:: 2 if coarse == 1 else 1], edge[0]], 0.0065, piping, sides=6 if coarse == 1 else 3)
        thread = mixed(piping, "#ffe8c0", 0.35)
        for (u1, v1), (u2, v2) in itertools.pairwise(rim[:: 1 if coarse == 1 else 2]):
            a, b = place(u1 * 0.9, v1 * 0.9, 0.0012), place((u1 + u2) * 0.45, (v1 + v2) * 0.45, 0.0012)
            long = math.dist(a, b) or 1
            nx, ny = (b[1] - a[1]) / long * 0.0014, -(b[0] - a[0]) / long * 0.0014
            m.sheet([[(x + s * nx, y + s * ny, z) for x, y, z in (a, b)] for s in (1, -1)], thread)
    for x, y in buttons:
        z = place(2 * x / w, 2 * y / d)[2]
        with m.at(x, y, z + 0.006):
            m.ball(0.013, mixed(color, "#1a0a08", 0.6), scale=(1, 1, 0.55), sides=10 if coarse == 1 else 6)
        for k in range(6 if coarse == 1 else 5):
            a = math.radians(25 + 60 * k + 9 * math.sin(k * 5 + seed))
            line = [place(2 * (x + t * math.cos(a)) / w, 2 * (y + t * math.sin(a)) / d, 0.0008) for t in (0.012, 0.026, 0.04, 0.058)]
            wide = (0.0032, 0.0028, 0.0018, 0.0002)
            m.sheet(
                [[(px - s * t * math.sin(a), py + s * t * math.cos(a), pz) for (px, py, pz), t in zip(line, wide)] for s in (-1, 1)], dark
            )


def desk(m, w, depth, drawers, seed=0):
    """Drawers in its front, which faces -Y, below a top that stands out."""
    h, leg, edge = f.TABLE, "#5a3628", mixed(TIMBER, "#e0b080", 0.22)
    with m.at(z=h - 0.032):
        m.box(w, depth, 0.032, TIMBER, bevel=0.009)
        with m.at(z=0.0325):
            tabletop(m, w - 0.022, depth - 0.022, TIMBER, seed, planks=3 if depth > 0.25 else 2, rings=seed % 3)
        m.tube([(-w / 2 + 0.012, -depth / 2 + 0.004, 0.024), (w / 2 - 0.012, -depth / 2 + 0.004, 0.024)], 0.0065, edge, sides=5)
    with m.at(z=h - 0.045):
        m.box(w - 0.04, depth - 0.04, 0.018, DARK)
    for x in (-1, 1):
        for y in (-1, 1):
            with m.at(x * (w / 2 - 0.045), y * (depth / 2 - 0.045)):
                beam(m, 0.05, 0.05, h - 0.03, leg, seed + x + 2 * y, 0.008, 2, sides=("front",))
                m.box(0.062, 0.062, 0.03, DARK, bevel=0.008)
    high = 0.4 * h
    with m.at(z=h - 0.045 - high):
        m.box(w - 0.09, depth - 0.07, high, leg)
        for k in range(drawers):
            wide = (w - 0.13) / drawers
            with m.at((k + 0.5) * wide - (w - 0.13) / 2, -(depth - 0.07) / 2 - 0.006, 0.012):
                beam(m, wide - 0.025, 0.02, high - 0.024, PANEL, seed + k, 0.007, 3, sides=("front",))
                handle(m, min(0.09, wide * 0.4), high / 2 - 0.012, 0.012)


def handle(m, w, z, out=0.0):
    """Of brass, bent, on a drawer that faces -Y."""
    m.tube(
        [(-w / 2, -out, z), (-w * 0.42, -out - 0.018, z - 0.004), (w * 0.42, -out - 0.018, z - 0.004), (w / 2, -out, z)],
        0.0065,
        f.GOLD,
        sides=6,
    )


def bookcase(m, w, h):
    """Against a wall, facing -Y: books above, and doors and drawers in a deeper part below."""
    base, side, inside, top = h * 0.45, "#74402f", "#5a3024", "#96684a"
    ledge(m, w + 0.05, 0.4, 0.05, 0.08, "#54301f")
    ledge(m, w + 0.02, 0.375, base, 0.07, side)
    for depth, z, thick in (
        (0.38, base - 0.02, 0.02),
        (0.41, base, 0.03),
        (0.33, h - 0.095, 0.025),
        (0.36, h - 0.07, 0.03),
        (0.39, h - 0.04, 0.04),
    ):
        with m.at(z=z):
            ledge(m, w + (depth - 0.33), depth, thick, 0.09, top if thick > 0.025 else side)
    with m.at(0, -0.2, h):
        grained(m, w - 0.1, 0.34, top, 5, 12, 3)
    for k in range(22):  # a row of small blocks below its top
        with m.at((k + 0.5) * (w - 0.06) / 22 - (w - 0.06) / 2, -0.338, h - 0.093):
            m.box(0.024, 0.018, 0.022, mixed(top, side, 0.25 + 0.2 * (k % 3)))
    third = w / 3
    for k in range(3):
        with m.at((k - 1) * (third - 0.015), -0.378, 0.065):
            wide = third - 0.055
            if k == 1:
                for z in (0, 0.115, 0.23):
                    with m.at(z=z):
                        beam(m, wide, 0.025, 0.105, "#84503a", round(z * 9), 0.008, 3, sides=("front",))
                        handle(m, 0.09, 0.056, 0.012)
            else:
                m.box(wide, 0.025, base - 0.12, "#84503a", bevel=0.008)
                with m.at(0, -0.016, 0.045):
                    beam(m, wide - 0.09, 0.014, base - 0.21, "#96604a", k, 0.007, 4, sides=("front",))
                with m.at((1 - k) * (wide / 2 - 0.03), -0.03, base * 0.4):
                    m.ball(0.015, f.GOLD, sides=8)
    with m.at(0, -0.02, base):
        m.box(w, 0.04, h - base - 0.05, "#43241a")
    for k in range(4):
        with m.at(-w / 2 + 0.022 + k * (w - 0.044) / 3, -0.16, base):
            beam(m, 0.04, 0.3, h - base - 0.08, side if k % 3 == 0 else inside, k, 0.008, 3, sides=("left", "right") if k % 3 == 0 else ())
    high = h - base - 0.13
    for k in range(3):
        with m.at((k - 1) * third, -0.21, base + 0.03):
            if k < 2:
                books(m, third - 0.12, high * 0.93, k * 5 + 2)
                continue
            with m.at(0, 0.05, high * 0.52):  # one more shelf in the bay on the right
                m.box(third - 0.05, 0.28, 0.02, side)
                with m.at(0, -0.04, 0.02):
                    books(m, third - 0.12, high * 0.42, 9)
            books(m, third - 0.16, high * 0.45, 13)


def filing_cabinet(m):
    """Tall, of painted metal, with two drawers, a label on each and a note stuck to it."""
    color = "#8c7c96"
    dark, light = mixed(color, "#2c2036", 0.3), mixed(color, "#ffffff", 0.16)
    m.box(0.33, 0.37, 0.03, mixed(color, "#1c1424", 0.6), bevel=0.008)
    m.box(0.32, 0.36, 0.62, dark, bevel=0.014)
    for z in (0.045, 0.335):
        with m.at(0, -0.178, z):
            m.box(0.29, 0.012, 0.265, mixed(color, "#1c1424", 0.5))
            with m.at(0, -0.006, 0.006):
                m.box(0.278, 0.022, 0.253, color, bevel=0.01)
            with m.at(0, -0.02, 0.17):
                m.box(0.115, 0.008, 0.055, light, bevel=0.004)
                with m.at(0, -0.005, 0.008):
                    m.box(0.09, 0.004, 0.038, f.PAPER)
                    with m.at(0, -0.003, 0.014):
                        m.box(0.06, 0.002, 0.008, "#8a8494")
            m.tube([(-0.06, -0.016, 0.1), (-0.052, -0.045, 0.094), (0.052, -0.045, 0.094), (0.06, -0.016, 0.1)], 0.011, "#4f6a78")
    with m.at(-0.07, -0.205, 0.36, lean=-28):
        m.box(0.085, 0.004, 0.1, "#e8b9a0")


def leather_chair(m, high, kind=None, has_arms=True):
    """A broad back of two cushions, each so high, which its sides wrap around, and dark arms. Whoever gets up to the side needs one without
    those. Faces -Y."""
    color, dark, edge = "#cda545", "#8a6a28", "#c0983a"
    with m.at(z=0.035):
        m.box(0.4, 0.35, 0.075, dark, bevel=0.015)
    for x in (-0.17, 0.17):
        for y in (-0.14, 0.14):
            with m.at(x, y):
                m.cyl(0.022, 0.05, DARK, sides=8)
    with m.at(y=-0.03, z=f.SEAT - 0.05):
        padded(m, 0.37, 0.33, 0.075, color, 1, piping=edge)
    with m.at(y=0.15, z=f.SEAT - 0.02, tilt=-12):
        top = 2 * high
        arch = [(0.2 * math.cos(a), top - 0.06 + 0.09 * math.sin(a)) for a in (math.pi * k / 12 for k in range(13))]
        m.slab([(-0.2, 0), (0.2, 0), *arch], 0.075, dark, back_face=True)
        for j in range(2):
            with m.at(0, 0.03, (j + 0.5) * high, tilt=90):
                padded(m, 0.37, high * 1.0, 0.09, color, 3 + j, [(x, 0.02 * (high > 0.2)) for x in (-0.09, 0.09)], edge, 0.36)
        for s in (-1, 1):  # the sides come forward from the back, and get narrower downward
            outline = [
                (-0.02, 0.02),
                (0.07, 0.02),
                (0.1, top * 0.5),
                (0.115, top * 0.82),
                (0.08, top * 0.98),
                (0.0, top * 1.0),
                (-0.03, top * 0.9),
            ]
            with m.at(s * 0.205 - 0.03, 0.0, turn=-90):
                m.slab(outline, 0.06, edge, back_face=True)
            m.tube([(s * 0.205, -x, z) for x, z in outline[1:6]], 0.03, edge)
    for s in (-1, 1) if has_arms else ():
        with m.at(s * 0.225, -0.02, 0.05):
            m.box(0.045, 0.32, 0.17, dark, bevel=0.015)
        m.tube([(s * 0.23, -0.21, 0.2), (s * 0.23, -0.19, 0.238), (s * 0.23, -0.05, 0.242), (s * 0.23, 0.13, 0.25)], 0.033, "#4a3026")
    if kind:
        m.spot(kind, y=-0.04, z=f.SEAT)


def couch(m, kinds):
    """With piped cushions, dark arms and wooden feet. Faces -Y. Each seat has the spot of whoever sits there."""
    color, dark, side, piping = "#92301f", "#672116", "#8a2f1f", "#b04a30"
    w = len(kinds) * 0.42
    with m.at(z=0.045):
        m.box(w + 0.02, 0.36, 0.07, dark, bevel=0.012)
    with m.at(0, -0.175, 0.035):
        m.box(w + 0.04, 0.03, 0.06, "#55362a", bevel=0.01)
    for x in (-w / 2, w / 2):
        for y in (-0.15, 0.14):
            with m.at(x, y):
                m.lathe([(0.018, 0), (0.028, 0.03), (0.024, 0.06), (0, 0.06)], DARK, sides=10)
    for i, kind in enumerate(kinds):
        with m.at(-w / 2 + 0.42 * (i + 0.5)):
            tone = mixed(color, ("#ffb080", "#30100c", "#ffb080")[i % 3], 0.05)
            with m.at(y=-0.025, z=f.SEAT - 0.05, turn=0.8 * math.sin(i * 4 + w)):
                padded(m, 0.41, 0.345, 0.075, tone, i + 1, piping=piping)
            with m.at(y=0.2, z=f.SEAT + 0.145, tilt=78, lean=1.2 * math.sin(i * 5 + w)):
                padded(m, 0.412, 0.335, 0.115, mixed(tone, "#ffb080", 0.015), i + 5, piping=piping, soft=0.4)
            m.spot(kind, y=-0.04, z=f.SEAT)
    with m.at(0, 0.21, 0.05, tilt=-12):
        m.box(w + 0.03, 0.04, 0.36, dark, bevel=0.015)
    for s in (-1, 1):
        with m.at(s * (w / 2 + 0.02), -0.01, 0.04):
            m.box(0.05, 0.36, 0.19, side, bevel=0.014)
        curve = [(-0.215, 0.185), (-0.205, 0.225), (-0.16, 0.243), (0.0, 0.246), (0.17, 0.262)]
        m.tube([(s * (w / 2 + 0.02), y, z) for y, z in curve], 0.029, "#55362a")
        with m.at(s * (w / 2 + 0.02), -0.196, 0.05):
            beam(m, 0.045, 0.03, 0.16, "#55362a", 3, 0.01, 2, sides=("front",))
        for k in range(9):  # brass tacks that hold the cloth
            with m.at(s * (w / 2 + 0.046), -0.165 + k * 0.038, 0.205):
                m.ball(0.0055, "#c99a3a", sides=6)


def stool(m, kind):
    """A tufted cushion on a foot with four legs."""
    m.cyl(0.028, 0.1, f.METAL_DARK, sides=10)
    for k in range(4):
        with m.at(turn=45 + k * 90):
            m.tube([(0, 0, 0.055), (0.07, 0, 0.045), (0.115, 0, 0.012)], 0.014, "#3f434c")
            with m.at(0.115, 0, 0.012):
                m.ball(0.018, "#2c2f36", sides=8)
    with m.at(z=f.SEAT - 0.055):
        dark = "#5f431a"
        rings = []
        for r, z in ((0.1, 0), (0.127, 0.012), (0.131, 0.034), (0.118, 0.05), (0.085, 0.059), (0.05, 0.061), (0.022, 0.056), (0.0, 0.05)):
            fold = 0.0035 * min(1, r / 0.05)  # drawn together toward the button
            rings.append(
                [
                    ((r + fold * math.cos(9 * a)) * math.cos(a), (r + fold * math.cos(9 * a)) * math.sin(a), z + fold * math.cos(18 * a))
                    for a in turns(36)
                ]
                if r
                else [(0, 0, z)]
            )
        m.loft(
            rings, lambda at: mixed(dark, "#ab8238", 0.25 + 9 * at.z + 0.6 * (patchy(at.x, at.y, 0.07, 3) - 0.5)), smooth=True, blend=True
        )
        with m.at(z=0.05):
            m.ball(0.013, dark, scale=(1, 1, 0.6), sides=10)
        for z in (0.012, 0.047):
            r = 0.13 if z < 0.02 else 0.122
            m.tube([(r * math.cos(a), r * math.sin(a), z) for a in (*turns(28), 0)], 0.005, "#6b4d1e", sides=6)
        for a in turns(4):  # and four deep creases
            a += 0.5
            line = [(k, 0.0605 - 9 * (k - 0.055) ** 2 * (k > 0.055)) for k in (0.014, 0.04, 0.07, 0.1)]
            m.tube([(k * math.cos(a), k * math.sin(a), z) for k, z in line], 0.003, dark, sides=5)
    m.spot(kind, z=f.SEAT)


def swivel_chair(m, kind):
    """Wooden, on casters, its back bent around whoever sits there. Faces -Y."""
    for k in range(5):
        with m.at(turn=k * 72):
            m.tube([(0, 0, 0.06), (0.11, 0, 0.035)], 0.014, DARK)
            with m.at(0.115, 0, 0.018):
                m.ball(0.018, "#2c2520", sides=8)
    m.cyl(0.022, f.SEAT - 0.03, DARK, sides=10)
    with m.at(z=f.SEAT - 0.035):
        m.lathe([(0.1, 0), (0.125, 0.012), (0.12, 0.034), (0, 0.03)], TIMBER, sides=18)
    bend = [math.radians(42 + k * 12) for k in range(9)]
    for z, r in ((0.13, 0.016), (0.27, 0.022)):
        m.tube([(0.125 * math.cos(a), 0.01 + 0.12 * math.sin(a), f.SEAT + z - 0.02 * abs(math.cos(a))) for a in bend], r, "#8a5a3c")
    for a in bend[::2]:
        x, y = math.cos(a), math.sin(a)
        m.tube([(0.1 * x, 0.01 + 0.1 * y, f.SEAT - 0.01), (0.125 * x, 0.01 + 0.12 * y, f.SEAT + 0.25)], 0.01, TIMBER)
    m.spot(kind, y=-0.05, z=f.SEAT)


def coat_rack(m):
    m.lathe([(0.13, 0), (0.13, 0.015), (0.05, 0.035), (0.025, 0.08), (0.021, 0.8), (0.03, 0.86), (0.018, 0.9), (0, 0.91)], DARK, sides=14)
    for k in range(4):
        with m.at(0, 0, 0.78, turn=k * 90 + 30):
            m.tube([(0, 0, 0), (0.07, 0, -0.01), (0.12, 0, 0.03), (0.135, 0, 0.09)], 0.013, "#5a3628")
            with m.at(0.135, 0, 0.095):
                m.ball(0.02, "#5a3628", sides=8)
    # A striped scarf over one of its hooks, with fringes.
    stripes, near = ("#3f7f78", "#e8dcc0", "#3f7f78", "#d9a83a"), (0.115, -0.075)
    for side, long in ((-1, 0.42), (1, 0.3)):
        rows = [
            [
                (
                    near[0] + side * 0.018 + x + 0.01 * math.sin(k * 0.7 + side),
                    near[1] - 0.02 * side + 0.006 * math.sin(k + x * 60),
                    0.8 - long * k / 14,
                )
                for x in (-0.034, -0.012, 0.012, 0.034)
            ]
            for k in range(15)
        ]
        for k, (high, low) in enumerate(itertools.pairwise(rows)):
            for part in ([low, high], [low[::-1], high[::-1]]):
                m.sheet(part, stripes[k // 2 % 4])
        for x, y, z in rows[-1]:
            m.tube([(x, y, z), (x + 0.003 * side, y, z - 0.035)], 0.0035, "#e8dcc0", sides=5)
    with m.at(near[0], near[1], 0.79):
        m.ball(0.036, "#357068", scale=(1.3, 1, 0.8), sides=10)
    with m.at(-0.12, -0.07, 0.86, tilt=14, lean=-16):  # a pink hat with a ribbon
        m.lathe([(0.12, 0), (0.125, 0.008), (0.068, 0.02), (0.06, 0.085), (0.035, 0.105), (0, 0.1)], "#d978a8", sides=18)
        with m.at(z=0.018):
            m.lathe([(0.068, 0), (0.066, 0.022)], "#8a3a6a", sides=18)


# --- on desks, shelves and walls ---


def book(m, thick, deep, high, color, seed=0):
    """Upright on the origin, its back to -Y: two covers around the pages, and a rounded back with bands and a title."""
    dark, gold, pages = mixed(color, "#140a08", 0.35), mixed("#d9b45a", color, 0.15), mixed("#efe6cc", "#cbb890", (seed * 37 % 10) / 14)
    for s in (-1, 1):
        with m.at(s * (thick / 2 - 0.0022)):
            m.box(0.0044, deep, high, color)
    with m.at(0, 0.001, 0.005):
        m.box(thick - 0.0088, deep - 0.012, high - 0.011, pages)
        for k in range(3):  # the edges of single pages
            x = (thick - 0.012) * ((k + 0.5 + 0.3 * math.sin(seed + k)) / 3 - 0.5)
            with m.at(x, 0, high - 0.0105):
                f.flat(m, 0.0012, deep - 0.014, "#b5a67e")

    def back(z1, z2, out, shade, share=1.0):
        """A part of its back, from one height to another."""
        turns = [math.pi * (k / 6 - 0.5) * share for k in range(7)]
        m.sheet(
            [[((thick / 2 + out) * math.sin(a), -deep / 2 - (0.0065 + out) * math.cos(a), z) for a in turns] for z in (z1, z2)],
            shade,
            smooth=True,
        )

    back(0, high, 0, lambda face: color)
    bands = ((0.1, 0.88), (0.08, 0.16, 0.8, 0.9), (0.5,), (0.07, 0.3, 0.52, 0.74, 0.92))[seed % 4]
    for band in bands:
        back(high * band, high * band + 0.006, 0.0016, gold if seed % 3 else dark)
    if seed % 5 != 1:  # its title, on a label or straight on the leather
        low, tall = high * 0.55, high * 0.17
        if seed % 2:
            back(low, low + tall, 0.0008, ("#e8dcc0", dark, "#7a1f1c")[seed % 3], 0.8)
        for k in range(2):
            back(
                low + tall * (0.25 + 0.36 * k),
                low + tall * (0.42 + 0.36 * k),
                0.0018,
                gold if seed % 2 == 0 or seed % 3 else dark,
                0.55 - 0.12 * k,
            )


def lying(m, w, deep, thick, color, seed=0):
    """The same book flat on the origin, its back still to -Y."""
    with m.at(-w / 2, 0, thick / 2, lean=90):
        book(m, thick, deep, w, color, seed)


def pile(m, colors, seed=0):
    """Closed books, one on the other, each turned a little."""
    z = 0
    for k, color in enumerate(colors):
        size, high = 1 - 0.09 * ((k * 7 + seed) % 3), 0.032 + 0.009 * ((k * 5 + seed) % 3)
        with m.at(0.006 * ((k + seed) % 3 - 1), 0.005 * ((k * 2 + seed) % 3 - 1), z, turn=(k * 37 + seed * 11) % 34 - 17):
            lying(m, 0.19 * size, 0.14 * size, high, color, k + seed)
        z += high


def sheets(m, count=4, color=f.PAPER, seed=0):
    """Loose pages, one on the other, some with a corner that curls up."""
    luck = Random(seed)
    for k in range(count):
        curl, corner = luck.uniform(0.004, 0.02) if k > count - 3 else 0.0, luck.choice((-1, 1))
        with m.at(luck.uniform(-0.008, 0.008), luck.uniform(-0.006, 0.006), k * 0.0035 + 0.001, turn=luck.uniform(-13, 13)):

            def bent(x, y, curl=curl, corner=corner):
                return x, y, curl * max(0, corner * x / 0.06 + y / 0.08 - 0.9) ** 1.6

            rows = [[bent(-0.06 + 0.02 * i, -0.08 + 0.02 * j) for i in range(7)] for j in range(9)]
            tone = mixed(color, "#c8bfa8", luck.uniform(0, 0.4))
            m.sheet(rows, lambda at, tone=tone: mixed(tone, "#ffffff", 18 * at.z), smooth=True, blend=True)
            m.sheet([row[::-1] for row in rows], mixed(tone, "#8a8270", 0.4))
            if k == count - 1:
                written(m, 0.11, 0.14, 0.0012, seed)


def pencils(m, color, seed=0):
    """In a mug."""
    mug(m, color, 0.034, "#2c2f36")
    for k, shade in enumerate(("#d9a83a", "#b8322a", "#3f6f8f")):
        with m.at(0.008 * k - 0.008, 0.006, 0.03, tilt=8 - 8 * k, lean=12 - 11 * k + 5 * seed):
            m.cyl(0.006, 0.09, shade, sides=6)
            with m.at(z=0.09):
                m.cyl(0.006, 0.014, "#e8cfa0", top=0.0015, sides=6)


def brass_lamp(m, turn: float = 0):
    """On a square foot, with a bent neck and a shade like half a tube, which it holds toward -X, over a lit bulb."""
    with m.at(turn=turn):
        m.box(0.092, 0.092, 0.014, "#b98a28", bevel=0.005)
        m.box(0.07, 0.07, 0.02, f.GOLD, bevel=0.005)
        m.tube([(0, 0, 0.012), (0.03, 0, 0.09), (0.012, 0, 0.16), (-0.05, 0, 0.19)], 0.01, "#b98a28")
        with m.at(-0.075, 0, 0.17, lean=-14):
            half = arc(0, 0, 0.034, 0.034, 0, 180, 10)
            outline = [(x, z) for x, z, _ in half] + [(x * 0.8, z * 0.8) for x, z, _ in reversed(half)]
            with m.at(0, -0.075):
                m.slab(outline, 0.15, lambda face: "#fff0b8" if face.normal.z < -0.3 else "#e0b040", back_face=True)
            for y in (-0.077, 0.069):
                with m.at(0, y):
                    m.slab([(x * 1.08, z * 1.08) for x, z, _ in half], 0.008, "#b98a28", back_face=True)
            with m.at(0, -0.055, 0.008, tilt=-90):
                m.cyl(0.012, 0.11, "#fff0b8", sides=8, material="glow")
            m.lamp(z=0.008, strength=1, reach=0.6)


def mouse(m):
    """On a round pad, with its cable going off toward +Y."""
    m.cyl(0.045, 0.004, "#4f7a5c", sides=18)
    m.lathe([(0.045, 0.002), (0.047, 0.004), (0.043, 0.006)], "#7aa386", sides=18)
    with m.at(z=0.012):
        m.ball(0.021, "#e4e6ea", scale=(0.8, 1.2, 0.62), sides=12)
        m.tube([(0, 0.02, 0), (0.008, 0.05, -0.004), (-0.006, 0.09, -0.008), (-0.02, 0.13, -0.008)], 0.003, "#3a3f4a", sides=5)


def books(m, w, h, seed):
    """A row of different books, backs to -Y. Some lean on the others, and where there is room a few lie on top of each other."""
    luck, x = Random(seed), -w / 2
    colors = list(SPINES)
    while x < w / 2 - 0.045:
        luck.shuffle(colors)
        if w / 2 - x > 0.2 and luck.random() < 0.22:  # a small pile
            z = 0.0
            for k in range(luck.randint(2, 3)):
                thick = luck.uniform(0.018, 0.03)
                with m.at(x + 0.055, -0.005, z, turn=luck.uniform(-7, 7)):
                    lying(m, luck.uniform(0.09, 0.105), 0.12, thick, colors[k], luck.randint(0, 99))
                z += thick
            x += 0.118
        thick, high = luck.uniform(0.015, 0.036), h * luck.uniform(0.66, 1)
        lean = luck.uniform(-1.2, 0.6)
        with m.at(x + thick / 2, luck.uniform(-0.008, 0.018), lean=lean):
            book(m, thick, luck.uniform(0.11, 0.135), high, mixed(colors[0], "#2c1a14", luck.uniform(0, 0.25)), luck.randint(0, 99))
        x += thick + 0.0025
    with m.at(x + 0.014, lean=-13):
        book(m, 0.024, 0.12, h * 0.85, colors[1], seed)


def open_book(m, color, size: float = 1):
    """Lies open on the origin, its pages in two waves, with a ribbon between them."""

    def height(x, share=1.0):
        """How high the pages are so far from the fold."""
        return 0.012 + share * (0.026 * math.sin(math.pi * min(1, x / 0.105) ** 0.6) * (1 - 0.35 * x / 0.12) + 0.004)

    with m.at(scale=size):
        for s in (-1, 1):
            with m.at(s * 0.066):
                m.box(0.13, 0.185, 0.008, color, bevel=0.002)
            xs = [0.001, 0.008, 0.02, 0.035, 0.055, 0.08, 0.105, 0.12]
            for k, share in enumerate((0.35, 0.6, 0.8, 1.0)):  # layers of pages, each a little shorter
                reach = 1 - 0.018 * k
                rows = [
                    [(s * x * reach, y, height(x, share)) for x in (xs if s > 0 else xs[::-1])]
                    for y in (-0.085 + 0.001 * k, 0.085 - 0.001 * k)
                ]
                m.sheet(rows, "#f6f1e2" if k == 3 else ("#d8cba8", "#e9dfc4")[k % 2], smooth=True)
            for y in (-0.085, 0.085):  # their edges
                line = [(s * x, y, height(x)) for x in xs]
                low = [(s * x, y, 0.008) for x in xs]
                m.sheet([low, line] if (s > 0) == (y < 0) else [low[::-1], line[::-1]], "#d8cba8")
            m.sheet([[(s * 0.12, y, z) for y in ((-0.085, 0.085) if s > 0 else (0.085, -0.085))] for z in (0.008, height(0.12))], "#cdbf98")
            for k in range(7):  # lines of different length that follow the pages
                y, end = 0.062 - k * 0.0195, 0.106 - 0.022 * ((k * 5 + (s > 0)) % 3 == 0)
                if s > 0 and k < 3:
                    continue
                line = [0.018 + (end - 0.018) * i / 5 for i in range(6)]
                m.sheet(
                    [[(s * x, y + add, height(x) + 0.0014) for x in (line if s > 0 else line[::-1])] for add in (-0.0028, 0.0028)],
                    "#97917f",
                )
        mid = [0.03 + 0.012 * i for i in range(6)]  # a picture on one of them
        m.sheet(
            [[(x, y, height(x) + 0.0014) for x in mid] for y in (0.022, 0.066)],
            lambda at: mixed("#6f9ac0", "#cfe4ee", (at.y - 0.02) / 0.05),
            blend=True,
        )
        m.sheet([[(x, 0.022 + add * (1 + 0.6 * math.sin(x * 160)), height(x) + 0.002) for x in mid] for add in (0, 0.014)], "#6f8f5a")
        m.tube(
            [(0.002, 0.09, 0.02), (0.003, 0, 0.018), (0.004, -0.088, 0.016), (0.012, -0.115, 0.004), (0.008, -0.13, 0.003)],
            0.0028,
            "#b8322a",
            sides=5,
        )


def typewriter(m):
    """Seen from behind. The game puts the page in it: see TYPEWRITER in src/render/held.ts."""
    body, dark, steel = "#3f4a5c", "#262c38", "#8d99ac"
    m.box(0.27, 0.19, 0.028, dark, bevel=0.01)
    for x in (-0.115, 0.115):
        for y in (-0.075, 0.075):
            with m.at(x, y, -0.004):
                m.cyl(0.014, 0.008, "#16181e", sides=10)
    m.loft(  # its rounded hood
        [
            [(x * w, y0 + y * d, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for w, d, y0, z in (
                (0.127, 0.05, -0.034, 0.024),
                (0.125, 0.049, -0.034, 0.05),
                (0.117, 0.041, -0.031, 0.072),
                (0.1, 0.028, -0.026, 0.083),
            )
        ],
        lambda face: mixed(body, "#aebbd0", 0.3 if face.normal.z > 0.5 else 0),
        smooth=True,
    )
    for k in range(5):  # slots in its back
        with m.at(-0.05 + k * 0.025, -0.0845, 0.036):
            m.box(0.016, 0.002, 0.005, "#1a1e26")
    with m.at(0, -0.081, 0.054, tilt=80):
        m.lathe([(0.013, 0), (0.013, 0.002), (0, 0.003)], f.GOLD, sides=14)
    for j in range(4):  # keys on their stalks, toward whoever types
        for i in range(9 if j < 3 else 1):
            x, y, z = (i - 4) * 0.0255 + 0.006 * (j % 2) if j < 3 else 0, 0.032 + j * 0.0175, 0.05 - j * 0.0085
            m.tube([(x, y - 0.012, z - 0.016), (x, y, z)], 0.0022, steel, sides=5)
            with m.at(x, y, z):
                if j == 3:
                    m.box(0.12, 0.011, 0.005, "#e8e2d2", bevel=0.002)
                else:
                    m.lathe([(0.0092, 0), (0.0095, 0.002), (0.0088, 0.0045), (0.007, 0.0042), (0, 0.004)], steel, sides=10)
                    with m.at(z=0.0043):
                        m.cyl(0.0068, 0.0006, "#f0eada", sides=10)
    for k in range(11):  # the fan of its type bars
        a = math.radians(-58 + k * 11.6)
        m.tube(
            [(0.052 * math.sin(a), 0.026 - 0.018 * math.cos(a) * 0.2, 0.058), (0.012 * math.sin(a), 0.026, 0.092 + 0.004 * math.cos(a))],
            0.0018,
            steel,
            sides=4,
        )
    with m.at(0, 0.03, 0.07):  # the roller with its knobs and the lever for the next line
        with m.at(-0.14, lean=90):
            m.cyl(0.02, 0.28, "#22262e", sides=16)
        for z in (-0.02, 0.022):
            m.tube([(-0.13, z * 0.9, 0.012), (0.13, z * 0.9, 0.012)], 0.003, steel, sides=6)
        for x in (-0.07, 0.07):
            with m.at(x, 0, 0.0, lean=90):
                m.cyl(0.0225, 0.012, "#4a5260", sides=14)
        for s in (-1, 1):
            with m.at(s * 0.141, lean=s * 90):
                m.lathe([(0.012, 0), (0.026, 0.003), (0.027, 0.015), (0.02, 0.019), (0, 0.019)], "#5d6a80", sides=16)
        m.tube([(0.138, 0.0, 0.018), (0.15, 0.03, 0.03), (0.146, 0.06, 0.034)], 0.0035, steel, sides=6)
    for s in (-1, 1):  # the spools of its ribbon
        with m.at(s * 0.07, -0.03, 0.081):
            m.lathe(
                [(0.032, 0), (0.033, 0.003), (0.024, 0.004), (0.024, 0.01), (0.032, 0.011), (0.031, 0.014), (0.006, 0.015), (0, 0.018)],
                dark,
                sides=18,
            )
            for a in turns(6):
                with m.at(0.02 * math.cos(a), 0.02 * math.sin(a), 0.0145):
                    m.cyl(0.0035, 0.0008, steel, sides=6)


# --- pictures ---


def picture(m, w, h, style, wood, sky, draw):
    """In a frame of its own style, on a wall facing -Y, centered on the origin. `sky` are the colors of the paper at its top and
    bottom, and `draw` puts something on it, facing -Y too."""
    light, dark = mixed(wood, "#f6d29a", 0.4), mixed(wood, "#24120a", 0.45)
    if style == "oval":
        steps = ((0.06, 0.02, dark), (0.05, 0.034, wood), (0.03, 0.044, light), (0.01, 0.046, dark))
        for grow, out, shade in (*steps, (0, 0.048, sky[0])):
            with m.at(0, -out):
                m.slab([(x, z) for x, z, _ in arc(0, 0, w / 2 + grow, h / 2 + grow, 0, 348.75, 31)], out, shade)
    else:
        for grow, out, shade in ((0.06, 0.02, dark), (0.05, 0.036, wood), (0.03, 0.046, light), (0.008, 0.0475, dark)):
            with m.at(0, -out / 2, -h / 2 - grow):
                m.box(w + 2 * grow, out, h + 2 * grow, shade, bevel=0.007)
        for s in (-1, 1):  # grain on its sides and along its top
            with m.at(0, -0.0365, s * (h / 2 + 0.04), tilt=90):
                grained(m, w + 0.08, 0.016, wood, s + 3, 2)
            with m.at(s * (w / 2 + 0.04), -0.0365, 0, tilt=90), m.at(turn=90):
                grained(m, h + 0.08, 0.016, wood, s + 5, 2)
        m.sheet(
            [[(x, -0.049, z) for x in (-w / 2, w / 2)] for z in (-h / 2, h / 2)],
            lambda at: mixed(sky[1], sky[0], at.z / h + 0.5),
            blend=True,
        )
    if style == "blocks":
        for x in (-1, 1):
            for z in (-1, 1):
                with m.at(x * (w / 2 + 0.035), -0.03, z * (h / 2 + 0.035) - 0.04):
                    m.box(0.08, 0.06, 0.08, light, bevel=0.012)
                    with m.at(0, -0.031, 0.04):
                        dot(m, 0.018, dark)
    if style == "scrolls":
        for x, z in ((0, h / 2 + 0.05), (0, -h / 2 - 0.05), (w / 2 + 0.05, 0), (-w / 2 - 0.05, 0)):
            with m.at(x, -0.03, z):
                m.ball(0.05, light, scale=(1, 0.45, 1), sides=14)
                with m.at(0, -0.018):
                    m.ball(0.024, wood, scale=(1, 0.5, 1), sides=10)
    with m.at(0, -0.05):
        draw(m, w, h)


def penguin(color):
    """A portrait, with its flippers out, on snow."""

    def draw(m, w, h):
        size = min(w, h) * 0.38
        with m.at(z=-h * 0.03):
            m.ball(size, color, scale=(0.9, 0.1, 1.08), sides=16)
            for s in (-1, 1):
                with m.at(s * size * 0.92, 0, -size * 0.1, lean=s * -38):
                    m.ball(size * 0.42, mixed(color, "#101018", 0.15), scale=(0.42, 0.18, 1), sides=10)
                with m.at(s * size * 0.36, -0.008, -size * 1.02):
                    m.ball(size * 0.26, "#ee8d12", scale=(1.1, 0.2, 0.5), sides=10)
            with m.at(0, -0.016, -size * 0.3):
                m.ball(size * 0.68, "#ffffff", scale=(0.95, 0.14, 0.95), sides=14)
            with m.at(0, -0.03, size * 0.22):
                m.ball(size * 0.28, "#ee8d12", scale=(1.2, 0.3, 0.55), sides=10)
            for s in (-1, 1):
                with m.at(s * size * 0.25, -0.03, size * 0.55):
                    m.ball(size * 0.17, "#ffffff", scale=(0.9, 0.2, 1.2), sides=8)
                    with m.at(-s * size * 0.03, -0.005):
                        m.ball(size * 0.08, "#22262e", scale=(1, 0.4, 1.2), sides=8)

    return draw


def fish(color):
    def draw(m, w, h):
        size, dark = min(w, h) * 0.42, mixed(color, "#3a1030", 0.35)
        m.slab([(size * 0.7, 0), (size * 1.2, -size * 0.55), (size * 1.02, 0)], 0.008, dark)
        m.slab([(size * 0.7, 0), (size * 1.02, 0), (size * 1.2, size * 0.55)], 0.008, dark)
        m.slab([(-size * 0.35, size * 0.45), (size * 0.45, size * 0.35), (size * 0.3, size * 0.95)], 0.008, dark)
        m.ball(size, color, scale=(0.98, 0.09, 0.62), sides=18)
        with m.at(-size * 0.1, -0.012, -size * 0.18):
            m.ball(size * 0.6, mixed(color, "#ffffff", 0.45), scale=(1, 0.09, 0.42), sides=14)
        for x in (0.1, 0.35, 0.58):
            m.tube(
                [
                    (size * x, -0.022, size * 0.36 * (1 - x * 0.5)),
                    (size * (x + 0.08), -0.026, 0),
                    (size * x, -0.022, -size * 0.3 * (1 - x * 0.5)),
                ],
                0.004,
                dark,
                sides=5,
            )
        with m.at(-size * 0.52, -0.02, size * 0.16):
            m.ball(size * 0.18, "#ffffff", scale=(1, 0.2, 1), sides=10)
            with m.at(-0.004, -0.004):
                m.ball(size * 0.09, "#22262e", scale=(1, 0.4, 1), sides=8)
        for x, z, k in ((-1.05, 0.45, 0.1), (-0.9, 0.8, 0.14), (-1.1, 1.05, 0.08)):
            with m.at(size * x, -0.002, size * z):
                dot(m, size * k, "#8fc8e8")

    return draw


def mountains(m, w, h):
    """Snowy tops over hills with trees, and the sun."""
    with m.at(w * 0.31, -0.001, h * 0.28):
        dot(m, h * 0.15, "#fff0b0", corners=16)
        with m.at(0, -0.001):
            dot(m, h * 0.1, "#ffd84d", corners=16)
    for k, (x, tall, wide, shade) in enumerate(
        ((-0.24, 0.66, 0.24, "#86a2ca"), (0.05, 0.84, 0.3, "#6f8dba"), (0.27, 0.56, 0.21, "#93add2"))
    ):
        foot, top = -h / 2, -h / 2 + h * tall
        with m.at(x * w, -0.003 * k):
            m.slab([(-w * wide, foot), (w * wide, foot), (0, top)], 0.003, shade)
            with m.at(0, -0.001):
                m.slab([(0, foot), (w * wide, foot), (0, top)], 0.004, mixed(shade, "#2c3a5c", 0.22))
            snow = [
                (-w * wide * 0.3, top - h * tall * 0.3),
                (-w * wide * 0.1, top - h * tall * 0.22),
                (w * wide * 0.08, top - h * tall * 0.34),
                (w * wide * 0.3, top - h * tall * 0.3),
            ]
            with m.at(0, -0.002):
                for a, b in itertools.pairwise(snow):
                    m.slab([a, b, (0, top)], 0.006, "#ffffff")
    hill = [(-w / 2, -h / 2), (w / 2, -h / 2)] + [(w * (0.5 - k / 10), -h * 0.27 + h * 0.05 * math.sin(k * 0.9)) for k in range(11)]
    with m.at(0, -0.008):
        m.slab(hill, 0.004, "#eef5fb")
    for x, size in ((-0.38, 0.24), (-0.29, 0.17), (0.4, 0.22), (0.12, 0.13)):
        with m.at(x * w, -0.011, -h * 0.36):
            for k in range(3):
                m.slab(
                    [
                        (-h * size * (0.42 - k * 0.1), h * size * k * 0.3),
                        (h * size * (0.42 - k * 0.1), h * size * k * 0.3),
                        (0, h * size * (k * 0.3 + 0.5)),
                    ],
                    0.004,
                    "#3f7a5a",
                )


def boat(m, size):
    """Of wood, with two sails."""
    m.slab([(-size * 0.6, 0), (size * 0.6, 0), (size * 0.95, size * 0.38), (-size * 0.85, size * 0.38)], 0.008, "#9a4a2c")
    with m.at(0, -0.001, size * 0.26):
        m.box(size * 1.6, 0.004, size * 0.08, "#f0d9a8")
    m.tube([(0, 0, size * 0.38), (0, 0, size * 1.45)], 0.005, "#5a3628", sides=6)
    m.slab([(-size * 0.62, size * 0.5), (-size * 0.05, size * 0.5), (-size * 0.05, size * 1.4)], 0.006, "#f7f3e6")
    m.slab([(size * 0.05, size * 0.5), (size * 0.75, size * 0.5), (size * 0.05, size * 1.25)], 0.006, "#e2674a")


def sailing_boat(m, w, h):
    """On waves, below a cloud."""
    for k, (z, shade) in enumerate(((-0.16, "#5f9fd0"), (-0.27, "#4c8cc0"), (-0.38, "#3f7cb0"))):
        crest = [(w * (0.5 - i / 12), h * z + h * 0.025 * math.sin(i * 1.9 + k)) for i in range(13)]
        with m.at(0, -0.004 * (2 * k + 1) if k else -0.001):
            m.slab([(-w / 2, -h / 2), (w / 2, -h / 2), *crest], 0.004, shade)
    size = min(w, h) * 0.5
    with m.at(-w * 0.08, -0.008, -h * 0.27):
        boat(m, size)
    for x, z, r in ((0.3, 0.27, 0.09), (0.37, 0.3, 0.11), (0.43, 0.26, 0.08)):
        with m.at(w * x, -0.001, h * z):
            dot(m, h * r, "#ffffff", corners=12)


def boat_in_oval(m, w, h):
    """A `sailing_boat` on a sea as round below as its frame."""
    for k, (z, shade) in enumerate(((-0.12, "#5f9fd0"), (-0.24, "#4c8cc0"), (-0.36, "#3f7cb0"))):
        a = math.asin(-2 * z)
        shore = [(w / 2 * math.cos(t), h / 2 * math.sin(t)) for t in (math.pi + a + (math.pi - 2 * a) * i / 14 for i in range(15))]
        wide = shore[-1][0]
        crest = [(wide * (1 - i / 5), h * z + h * 0.02 * math.sin(i * 1.9 + k)) for i in range(1, 10)]
        with m.at(0, -0.004 * (2 * k + 1) if k else -0.001):
            m.slab([*shore, *crest], 0.004, shade)
    size = min(w, h) * 0.4
    with m.at(-w * 0.05, -0.008, -h * 0.24):
        boat(m, size)
    for x, z, r in ((0.12, 0.29, 0.05), (0.2, 0.31, 0.065), (0.28, 0.28, 0.045)):
        with m.at(w * x, -0.001, h * z):
            dot(m, h * r, "#ffffff", corners=12)


def three_pets(m, w, h):
    """Round and shaggy, one above the other."""
    for k, shade in enumerate(("#4f9a4a", "#3f6fc4", "#c93a34")):
        with m.at(0, 0, h * (0.31 - 0.31 * k)):
            for a in turns(11):
                x, z = w * 0.25 * math.cos(a) * 1.1, w * 0.25 * math.sin(a) * 0.95
                m.slab(
                    [(x * 0.7 - z * 0.25, z * 0.7 + x * 0.25), (x * 0.7 + z * 0.25, z * 0.7 - x * 0.25), (x * 1.28, z * 1.28)],
                    0.004,
                    mixed(shade, "#101018", 0.15),
                )
            m.ball(w * 0.26, shade, scale=(1.1, 0.12, 0.95), sides=14)
            for s in (-1, 1):
                with m.at(s * w * 0.09, -0.025, w * 0.05):
                    m.ball(w * 0.075, "#ffffff", scale=(1, 0.2, 1.2), sides=8)
                    with m.at(0, -0.01):
                        m.ball(w * 0.034, "#22262e", scale=(1, 0.3, 1), sides=6)
            m.tube([(-w * 0.08, -0.028, -w * 0.08), (0, -0.031, -w * 0.12), (w * 0.08, -0.028, -w * 0.08)], 0.004, "#22262e", sides=5)


# --- plants, fans and lamps ---


def planter(m, angles):
    """A box of nailed planks with a broad-leaved plant in it."""
    m.box(0.34, 0.3, 0.2, "#6b4c38")
    for k in range(3):
        color = mixed("#a8835c", ("#7a5a40", "#e0b888", "#8a6648")[k], 0.25)
        with m.at(0.003 * (k % 2), 0, 0.01 + 0.075 * k, turn=0.7 * (k - 1)):
            beam(m, 0.36, 0.32, 0.066, color, k, 0.008, 4, 1, sides=("front", "right", "left"))
    for x in (-1, 1):
        for y in (-1, 1):
            with m.at(x * 0.165, y * 0.145):
                beam(m, 0.045, 0.045, 0.25, "#86644a", x + 2 * y, 0.008, 2, sides=("front", "right"))
                for z in (0.045, 0.12, 0.195):
                    with m.at(0.004 * math.sin(z * 90 + x), -0.0235, z), m.at(tilt=90):
                        m.lathe([(0.0065, 0), (0.005, 0.003), (0, 0.004)], "#4a3426", sides=8)
    with m.at(z=0.212):
        soil(m, 0.31, 0.27, 3)
        broad_leaves(m, 0.42, angles, seed=3)


def fan(m):
    """Hangs from a ceiling that isn't drawn."""
    m.cyl(0.02, 0.3, DARK, sides=8)
    with m.at(z=-0.02):
        m.lathe([(0.05, 0), (0.095, 0.025), (0.1, 0.06), (0.06, 0.1), (0.028, 0.11), (0.026, 0.15), (0, 0.15)], "#432920", sides=18)
    with m.at(z=-0.065):
        m.ball(0.1, "#ffe9a8", scale=(1, 1, 0.7), sides=16, material="glow")
        m.lamp(strength=0.8, reach=1.5)
    end = [(0.4 + 0.085 * math.cos(a), 0.12 * math.sin(a)) for a in (math.radians(-90 + k * 18) for k in range(11))]
    blade = [(0.12, -0.035), (0.24, -0.09), *end, (0.24, 0.09), (0.12, 0.035)]
    for k in range(4):
        with m.at(0, 0, 0.045, turn=k * 90 + 20, tilt=7):
            m.loft([[(x, y, z) for x, y in blade] for z in (0, 0.014)], "#ab9b7d")
            m.loft([[(x * 0.95 + 0.01, y * 0.88, z) for x, y in blade] for z in (0.014, 0.018)], "#6f5b4a")
            with m.at(0.32, 0, 0.018):
                grained(m, 0.28, 0.14, "#6f5b4a", k, 4)
            with m.at(0.12, 0, -0.012):
                m.box(0.13, 0.045, 0.012, "#432920", bevel=0.004)


def bracket_lamp(m):
    """On a wall facing -Y: a neck that bends down to a wide shade."""
    m.box(0.13, 0.025, 0.15, "#8a7468", bevel=0.01)
    with m.at(0, -0.02, 0.03):
        m.box(0.08, 0.02, 0.09, "#a89488", bevel=0.008)
    m.tube([(0, -0.03, 0.08), (0, -0.09, 0.13), (0, -0.16, 0.13), (0, -0.19, 0.08)], 0.016, "#6a5850")
    with m.at(0, -0.19, -0.04):
        m.lathe([(0.15, 0), (0.152, 0.01), (0.09, 0.07), (0.035, 0.1), (0.03, 0.125), (0, 0.125)], "#c99a8a", sides=24)
        with m.at(z=0.002):
            m.lathe([(0.15, 0), (0.157, 0.006), (0.15, 0.012)], "#8a5c50", sides=24)
        with m.at(z=-0.012):
            m.ball(0.068, "#fff0c0", scale=(1, 1, 0.9), sides=14, material="glow")
            m.lamp(strength=0.8)
