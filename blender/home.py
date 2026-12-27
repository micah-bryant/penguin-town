"""What penguins have at home: the red plush set, a television, a lava lamp, an inflatable chair, a bed, a kitchen and rugs.

Each stands on the origin and faces -Y. Their seats have the spots of those who sit there.
"""

import itertools
import math
from random import Random

import furniture as f
import plants
from drawn import dot
from finds import tapered
from lib import curve
from rough import lamp_shade, mixed
from shapes import ellipse, lying
from study import padded, rounded

RED, RED_DARK, RED_LIGHT = "#c9202c", "#86121f", "#e8505a"
STEEL, STEEL_DARK, STEEL_LIGHT = "#aab4bd", "#77828c", "#dde4e9"
PINE, PINE_DARK, PINE_LIGHT = "#b9703c", "#7c4424", "#d49a62"


def soft(rx, rz, count=14, power=2.6):
    """A round outline that is a little square, as (across, up)."""
    return [
        (math.copysign(abs(math.cos(a)) ** (2 / power), math.cos(a)) * rx, math.copysign(abs(math.sin(a)) ** (2 / power), math.sin(a)) * rz)
        for a in (math.tau * k / count for k in range(count))
    ]


def bolster(m, line, colors, count=14, tip=0.45):
    """Something stuffed along a line of points (x, y, z, how thick, how high): lit above and dark below."""
    dark, color, light = colors
    pts = curve([p[:3] for p in line], count)
    sizes = curve([(*p[3:], 0) for p in line], count)
    rings = []
    for k, ((x, y, z), (thick, high, _)) in enumerate(zip(pts, sizes)):
        (ax, ay, _), (bx, by, _) = pts[max(0, k - 1)], pts[min(count - 1, k + 1)]
        long = math.hypot(bx - ax, by - ay) or 1
        nx, ny = -(by - ay) / long, (bx - ax) / long
        end = min(k, count - 1 - k)
        size = 1 if end > 1 else (tip, 0.86)[end]
        rings.append([(x + nx * u * size, y + ny * u * size, z + v * size) for u, v in soft(thick / 2, high / 2)])
    low, top = min(p[2] for r in rings for p in r), max(p[2] for r in rings for p in r)

    def shade(p):
        up = (p.z - low) / (top - low)
        return mixed(dark, color, up * 2) if up < 0.5 else mixed(color, light, up * 2 - 1)

    m.loft(rings, shade, smooth=True, blend=True)


def puffed(m, w, deep, h, color, wider=1.0, back=0.0, material="body", power=3.0):
    """A fat cushion that stands on the origin, `wider` at its top by that share and leaning `back` there. Gives a function for the points
    on it: how far up, and how far around as an angle."""

    def at(t, a, out=1.0):
        size = max(0.62, (1 - abs(2 * t - 1) ** 5) ** 0.42) * (1 + (wider - 1) * t) * out
        x, y = (math.copysign(abs(c) ** (2 / power), c) for c in (math.cos(a), math.sin(a)))
        return x * w / 2 * size, y * deep / 2 * size + back * t * t, h * t

    steps = (0, 0.02, 0.07, 0.17, 0.32, 0.5, 0.68, 0.83, 0.93, 0.98, 1)
    m.loft([[at(t, math.tau * k / 28) for k in range(28)] for t in steps], color, smooth=True, blend=callable(color), material=material)
    return at


def feet(m, w, d, color=PINE_DARK, h=0.05):
    for x, y in itertools.product((-w / 2, w / 2), (-d / 2, d / 2)):
        with m.at(x, y):
            m.lathe([(0.014, 0), (0.024, h * 0.6), (0.022, h + 0.01), (0, h + 0.01)], color, sides=10)


# --- the red plush set ---


def plush_sofa(m, kinds):
    """Curved, with a back that is highest at both ends, from where it comes round to fat arms."""
    colors, w = (RED_DARK, RED, RED_LIGHT), len(kinds) * 0.4
    half = w / 2 + 0.05
    feet(m, w - 0.02, 0.26, PINE_LIGHT)
    m.loft(
        [[(x, y - 0.02, z) for x, y in ellipse(half - inward, 0.2 - inward, 32)] for z, inward in ((0.04, 0.02), (0.06, 0), (0.11, 0))],
        RED_DARK,
        smooth=True,
    )
    m.box(w, 0.3, 0.1, RED_DARK)
    for i, kind in enumerate(kinds):
        with m.at((i - (len(kinds) - 1) / 2) * 0.395, -0.03, f.SEAT - 0.055, turn=(i - (len(kinds) - 1) / 2) * 5):
            padded(m, 0.392, 0.33, 0.07, RED, i + 2, piping=RED_DARK, coarse=1.4)
        m.spot(kind, (i - (len(kinds) - 1) / 2) * 0.39, -0.05, f.SEAT)
    side = [
        (-half - 0.015, -0.18, 0.155, 0.11, 0.14),
        (-half - 0.01, -0.03, 0.185, 0.125, 0.21),
        (-half + 0.05, 0.125, 0.25, 0.135, 0.38),
        (-half * 0.55, 0.18, 0.235, 0.125, 0.35),
    ]
    back = [*side, (0, 0.2, 0.195, 0.115, 0.27), *((-x, *rest) for x, *rest in side[::-1])]
    bolster(m, back, colors, 34, 0.6)


def plush_chair(m, kind=None):
    """Without arms: a long fat seat, and a tall back that is round at its top."""
    feet(m, 0.27, 0.27, PINE_LIGHT)
    with m.at(0, -0.02, 0.045):
        puffed(m, 0.35, 0.39, f.SEAT - 0.045, lambda p: mixed(RED_DARK, "#90151f", (p.z - 0.03) * 13), power=3.6)
        around = soft(0.177, 0.197, 28, 3.6)
        m.tube([(x, y, 0.04) for x, y in [*around, around[0]]], 0.005, RED_DARK, sides=5)
    with m.at(0, 0.12, 0.1):
        puffed(
            m, 0.31, 0.115, 0.5, lambda p: mixed(RED_DARK, mixed("#84121b", "#a32029", p.z * 1.6), p.z * 5 + 0.2), 1.16, 0.075, power=2.5
        )
    if kind:
        m.spot(kind, y=-0.05, z=f.SEAT)


def plush_table(m, r=0.25):
    """Round and red, with a dark rim, on three short legs."""
    for k in range(3):
        a = math.tau * k / 3 + 0.5
        tapered(
            m,
            [
                (r * 0.8 * math.cos(a), r * 0.8 * math.sin(a), 0, 0.016),
                (r * 0.5 * math.cos(a), r * 0.5 * math.sin(a), f.TABLE - 0.03, 0.026),
            ],
            RED_DARK,
        )
    with m.at(z=f.TABLE - 0.045):
        m.lathe(
            [(r * 0.86, 0), (r, 0.012), (r, 0.036), (r * 0.965, 0.045), (0, 0.045)],
            lambda p: mixed(RED, RED_LIGHT, 0.5 + 0.5 * math.sin(p.x * 9 + p.y * 5)) if p.z > 0.044 else RED_DARK,
            sides=30,
            blend=True,
        )


def plush_bookcase(m, w, h, fill):
    """Red, low and wide, with round corners. `fill` puts things on each shelf: it gets how wide and high that is, and its number."""
    depth, rows = 0.2, 2
    for s in (-1, 1):
        with m.at(s * (w / 2 - 0.02), -depth / 2, 0.03):
            m.box(0.045, depth, h - 0.05, RED, bevel=0.012)
    with m.at(0, -0.012, 0.03):
        m.box(w - 0.03, 0.024, h - 0.05, "#6e0f1b")
    for k in range(rows + 1):
        with m.at(0, -depth / 2, 0.03 + (h - 0.08) * k / rows):
            m.box(
                w + (0.04 if k == rows else -0.05),
                depth + (0.03 if k == rows else -0.01),
                0.032,
                RED_LIGHT if k == rows else RED,
                bevel=0.01,
            )
        if k < rows:
            with m.at(0, -depth / 2 + 0.01, 0.063 + (h - 0.08) * k / rows):
                fill(m, w - 0.11, (h - 0.08) / rows - 0.04, k)
    with m.at(0, -depth / 2):
        feet(m, w - 0.06, depth - 0.05, h=0.03)


# --- the television, lamps and chairs of plastic ---


def television(m, w=0.86):
    """A great black one on a low cabinet, with a player and tapes in it. The game draws what is on."""
    h = w * 0.62
    m.box(w * 0.94, 0.27, 0.035, PINE_DARK, bevel=0.01)
    for x in (-w * 0.45, 0, w * 0.45):
        with m.at(x, 0, 0.03):
            m.box(0.03, 0.25, 0.11, PINE, bevel=0.006)
    with m.at(0, 0, 0.135):
        m.box(w, 0.3, 0.03, PINE, bevel=0.01)
    with m.at(-w * 0.23, -0.02, 0.035):
        m.box(0.27, 0.2, 0.05, "#3a3e48", bevel=0.006)
        with m.at(0.06, -0.101, 0.02):
            m.box(0.08, 0.003, 0.014, "#6ff0b0", material="glow")
        with m.at(-0.07, -0.101, 0.018):
            m.box(0.09, 0.004, 0.018, "#15161c")
    for k, color in enumerate(("#3f78c4", "#e9c22f", "#7d45b5", "#d94b3a", "#5aa845")):
        with m.at(0.09 + 0.052 * k, -0.02, 0.035, lean=0 if k < 4 else 14):
            m.box(0.04, 0.13, 0.085 - 0.008 * (k % 2), color, bevel=0.004)
    with m.at(z=0.165):
        for s in (-1, 1):
            with m.at(s * w * 0.3, -0.02):
                m.box(0.13, 0.18, 0.022, "#1b1c22", bevel=0.006)
        with m.at(0, 0, 0.02):
            with m.at(0, 0.05):
                m.box(w * 0.8, 0.16, h * 0.9, "#24262e", bevel=0.03, top=(0.92, 0.7))
            m.box(w, 0.09, h, "#2d2f38", bevel=0.022)
            with m.at(0, -0.043, 0.075):
                m.box(w - 0.09, 0.012, h - 0.12, "#101116", bevel=0.004)
                with m.at(0, -0.0075, 0.012):
                    m.sheet([[(x, 0, z) for x in (0.055 - w / 2, w / 2 - 0.055)] for z in (0, h - 0.144)], "#7cc4f0", material="glow")
                    with m.at(0, -0.001, (h - 0.144) / 2):
                        m.moving("cartoon", h - 0.144)
            for k in range(3):
                with m.at(w * 0.3 + 0.04 * k, -0.047, 0.036, tilt=90):
                    m.cyl(0.01, 0.006, "#8d929c", sides=10)
            with m.at(-w * 0.36, -0.047, 0.036):
                dot(m, 0.007, "#ff5a48", material="glow")
            with m.at(-w * 0.1, -0.0475, 0.03):
                m.box(w * 0.3, 0.004, 0.014, "#15161c")
        with m.at(-0.05, 0.02, h + 0.02):  # an aerial
            m.lathe([(0.05, 0), (0.045, 0.02), (0.015, 0.034), (0, 0.034)], "#3a3d47", sides=14)
            for s in (-1, 1):
                m.tube([(0, 0, 0.025), (s * 0.16, 0, 0.24)], 0.005, STEEL, sides=5)
                with m.at(s * 0.16, 0, 0.24):
                    m.ball(0.011, STEEL_LIGHT, sides=8)
        m.lamp(0, -0.22, h * 0.5, "#9fd4ff", strength=0.55, reach=0.8)


def lava_lamp(m, h=0.78):
    """Tall, on a foot like a cone, and lit from below. The blobs in it are the game's."""
    metal, dark, light = "#b8bcc8", "#7b8092", "#e9ebf2"
    tone = lambda face: light if face.normal.x < -0.35 else dark if face.normal.x > 0.55 else metal  # noqa: E731
    m.lathe(
        [(0.115, 0), (0.12, 0.02), (0.075, h * 0.16), (0.055, h * 0.24), (0.085, h * 0.34), (0.075, h * 0.35), (0, h * 0.35)],
        tone,
        sides=24,
    )
    glass = [(0.076, h * 0.34), (0.092, h * 0.46), (0.078, h * 0.68), (0.048, h * 0.88)]
    m.lathe(
        [(r * 0.62, z) for r, z in glass],
        lambda p: mixed("#ff5ac8", "#5a1fb0", (p.z / h - 0.34) * 1.9),
        sides=20,
        material="glow",
        blend=True,
    )
    with m.at(z=h * 0.36):
        m.moving("lavaLamp", h * 0.5)
    m.lathe(glass, "#a45cf0", sides=24, material="glass")
    with m.at(z=h * 0.87):
        m.lathe([(0.052, 0), (0.054, 0.012), (0.024, h * 0.11), (0, h * 0.125)], tone, sides=24)
    m.lamp(0, 0, h * 0.5, "#c060ff", strength=1.1, reach=0.85)


def arc_lamp(m, h=0.78, reach=0.42):
    """A grey one on a heavy foot, whose bow holds its shade out over whoever sits before it, with a chain to pull."""
    m.lathe([(0.11, 0), (0.115, 0.012), (0.1, 0.026), (0.025, 0.034), (0.018, 0.05), (0, 0.05)], "#6d7380", sides=22)
    bow = curve([(0, 0, 0.04), (0, 0.01, h * 0.55), (0, -reach * 0.2, h * 0.92), (0, -reach * 0.65, h * 1.02), (0, -reach, h * 0.86)], 18)
    m.tube(bow, 0.0105, "#9aa1ad", sides=8)
    with m.at(0, -reach, h * 0.86 - 0.1, tilt=-8):
        lamp_shade(m, 0.105, 0.11)
    m.lamp(0, -reach, h * 0.72, "#ffd890", strength=0.25, reach=0.75)


def inflatable_chair(m, kind=None, color="#a4e4e4"):
    """Of clear plastic: a fat seat on two feet and a fat back, wide at its top, that shine where they are round."""
    pale, line = "#f6ffff", mixed(color, "#2f6f78", 0.5)

    def shines(at, places):
        """Bright slivers on it, each from how far up and around to where."""
        for t1, t2, a1, a2, wide in places:
            spots = [(t1 + (t2 - t1) * k / 8, a1 + (a2 - a1) * k / 8, wide * math.sin(math.pi * (k + 0.3) / 8.6)) for k in range(9)]
            for way in (1, -1):
                m.sheet([[at(t + s * w, a, 1.015) for t, a, w in spots] for s in (-way, way)], pale, material="glow", smooth=True)

    for s in (-1, 1):
        with m.at(s * 0.12, -0.02, 0.022):
            m.ball(0.05, color, scale=(1.3, 1.6, 0.6), sides=12, material="glass")
    with m.at(0, -0.03, 0.03):
        seat = puffed(m, 0.42, 0.4, f.SEAT - 0.03, color, material="glass", power=2.8)
        shines(seat, ((0.72, 0.78, 3.5, 4.5, 0.09), (0.72, 0.75, 5.1, 5.5, 0.07), (0.7, 0.76, 0.3, 1.2, 0.08), (0.3, 0.34, 4.0, 4.4, 0.05)))
        m.tube([seat(0.45, math.tau * k / 28, 1.01) for k in range(29)], 0.004, line, sides=4)
    with m.at(0, 0.17, 0.09):
        back = puffed(m, 0.38, 0.17, 0.44, color, 1.25, 0.09, "glass", 2.6)
        shines(
            back, ((0.66, 0.86, 4.0, 4.16, 0.05), (0.88, 0.89, 4.4, 5.0, 0.035), (0.6, 0.8, 2.25, 2.1, 0.05), (0.87, 0.88, 1.7, 1.1, 0.035))
        )
        shines(back, ((0.3, 0.42, 5.7, 5.5, 0.03), (0.25, 0.4, 0.55, 0.8, 0.03)))
        for a in (math.pi / 2, -math.pi / 2):  # where it is welded together, in folds
            m.tube([back(0.02 + 0.96 * k / 12, a + 1.45, 1.01) for k in range(13)], 0.004, line, sides=4)
            for turn, long in ((0, 0.13), (0.09, -0.06), (-0.09, -0.06)):
                m.tube([back(0.56, a + turn * 0.3, 1.012), back(0.56 + long, a + turn * 3, 1.012)], 0.0045, line, sides=4)
    if kind:
        m.spot(kind, y=-0.05, z=f.SEAT)


# --- the bed ---


def quilted_bed(m, w=0.62, long=1.08):
    """A bed of round pine logs, its head at +Y, with a thick quilt of patches turned back from two pillows."""
    top = 0.2
    for y, high in ((long / 2, 0.5), (-long / 2, 0.32)):
        for s in (-1, 1):
            with m.at(s * w / 2, y):
                m.lathe(
                    [(0.04, 0), (0.045, 0.05), (0.042, high), (0.05, high + 0.02), (0.035, high + 0.05), (0, high + 0.055)], PINE, sides=14
                )
        for k in range(3 if high > 0.4 else 2):
            z = high - 0.03 - 0.105 * k
            m.tube([(-w / 2, y, z), (0, y, z + 0.018), (w / 2, y, z)], 0.036, mixed(PINE, PINE_DARK, 0.18 * k), sides=12)
    for s in (-1, 1):
        m.tube([(s * w / 2, -long / 2, 0.11), (s * w / 2, long / 2, 0.11)], 0.036, PINE, sides=12)
    with m.at(0, 0, 0.09):
        padded(m, w - 0.05, long - 0.09, top - 0.09, "#efe9da", 3, piping="#cfc4a8", soft=0.25, coarse=2)
    for s in (-1, 1):
        with m.at(s * 0.14, long / 2 - 0.15, top - 0.012, turn=s * 6):
            padded(m, 0.25, 0.18, 0.075, ("#f7f4ec", "#f4e3e0")[s > 0], 7 + s, piping="#d9cfc0", soft=0.75, coarse=1.6)
    patches = ("#b8303a", "#f0e2c4", "#2f6fa8", "#e8a83a", "#3f8a6a", "#e9d8b8", "#8a4a9a")
    across, along = 5, 5
    half, low, high = w / 2 + 0.045, -long / 2 + 0.05, long / 2 - 0.3

    def place(u, v):
        """`u` goes across from one hem to the other, and `v` along the bed."""
        x = half * u
        puff = 0.028 * (abs(math.sin(math.pi * (u + 1) / 2 * across)) * abs(math.sin(math.pi * v * along))) ** 0.5
        over = max(0, abs(u) - 0.78) / 0.22
        z = top + 0.035 + puff * (1 - 0.5 * over) - 0.12 * over**1.5 + 0.006 * math.sin(v * 9 + u * 3) * (1 + 2 * over)
        return x - math.copysign(0.03 * over * over, u), low + (high - low) * v, z

    for i, j in itertools.product(range(across), range(along)):
        color = patches[(i * 3 + j * 5 + (i * j) % 3) % len(patches)]
        us = [2 * (i + k / 5) / across - 1 for k in range(6)]
        vs = [(j + k / 5) / along for k in range(6)]
        rows = [[place(u, v) for u in us] for v in vs]
        dark = mixed(color, "#1a1020", 0.38)

        def shade(p, color=color, dark=dark, i=i, j=j):
            u, v = p.x / half, (p.y - low) / (high - low)
            seam = min(1, 3.2 * abs(math.sin(math.pi * (u + 1) / 2 * across)) * abs(math.sin(math.pi * v * along)) + 0.05)
            return mixed(dark, mixed(color, "#ffffff", 0.1 * ((i + j) % 2)), 0.35 + 0.65 * seam)

        m.sheet(rows, shade, smooth=True, blend=True)
    fold = [[place(-1 + k / 10, 1) for k in range(21)]]  # turned back, with its pale lining
    for up, along_y in ((0.03, 0.012), (0.045, -0.02), (0.044, -0.07), (0.022, -0.1)):
        fold.append([(x, y + along_y, z + up) for x, y, z in fold[0]])
    m.sheet(fold[0:1] + fold[1:], "#f4e6c8", smooth=True)
    m.sheet([[(x, y, z - 0.12) for x, y, z in reversed(fold[0])], list(reversed(fold[0]))], "#e0cfa8", smooth=True)
    front = [place(-1 + k / 15, 0) for k in range(31)]
    m.sheet([[(x * 0.99, y + 0.01, top - 0.05) for x, y, _ in front], front], mixed("#b8303a", "#1a1020", 0.2), smooth=True)
    return top + 0.06


# --- the kitchen ---


def steel(face):
    """Lit above and at its left, darker at its right."""
    n = face.normal
    return STEEL_LIGHT if n.z > 0.6 else STEEL if n.y < -0.5 else STEEL_DARK if n.x > 0 else mixed(STEEL, STEEL_LIGHT, 0.4)


def handle(m, long):
    """An upright black bar on two feet."""
    m.tube([(0, 0, 0), (0, -0.026, 0.012), (0, -0.026, long - 0.012), (0, 0, long)], 0.009, "#23252c", sides=7)


def fridge(m, w=0.4, h=0.78):
    """Of steel, with a freezer above, magnets and a drawing. Its lower door is a piece that the game opens."""
    depth, low = 0.34, h * 0.62
    with m.at(0, 0.0, 0.03):
        with m.at(0, -0.02):
            m.box(w, 0.03, h - 0.03, STEEL_DARK)  # its back
        for s in (-1, 1):
            with m.at(s * (w / 2 - 0.012), -depth / 2):
                m.box(0.024, depth - 0.05, h - 0.03, steel, bevel=0.006)
        for z in (0, low - 0.03, h - 0.06):
            with m.at(0, -depth / 2, z):
                m.box(w, depth - 0.05, 0.03, steel, bevel=0.006)
        with m.at(0, -0.037, 0.03):
            m.box(w - 0.05, 0.004, low - 0.06, "#e9f6ff", material="glow")
        for k, z in enumerate((0.15, 0.3)):
            with m.at(0, -depth / 2, z):
                m.box(w - 0.05, depth - 0.1, 0.01, "#cfe4ee")
            things = (("#e0564a", 0.09), ("#f4f4f0", 0.12), ("#5aa845", 0.075), ("#e9c22f", 0.1))
            for i in range(4):
                color, tall = things[(i + k * 2) % 4]
                with m.at(-0.12 + 0.08 * i, -0.17, z + 0.01):
                    m.lathe([(0.027, 0), (0.03, tall * 0.6), (0.014, tall * 0.8), (0.014, tall), (0, tall)], color, sides=10)
        with m.at(0, -0.19, 0.03):
            m.ball(0.06, "#f0a08a", scale=(1.8, 0.9, 0.7), sides=12)
    for x in (-w / 2 + 0.05, w / 2 - 0.05):
        with m.at(x, -depth / 2):
            m.cyl(0.02, 0.035, "#23252c", sides=10)
    front = 0.032 - depth
    with m.at(0, front + 0.01, low + 0.035):
        m.box(w - 0.004, 0.045, h - low - 0.04, steel, bevel=0.014)
        with m.at(w / 2 - 0.05, -0.022, 0.04):
            handle(m, 0.16)
    with m.piece("fridge", -w / 2, front + 0.01, 0.045), m.at(0, front + 0.01, 0.045):
        m.box(w - 0.004, 0.045, low - 0.03, steel, bevel=0.014)
        with m.at(w / 2 - 0.05, -0.022, low - 0.29):
            handle(m, 0.2)
        with m.at(-0.05, -0.0245, 0.27):  # a drawing of its family, and magnets
            m.box(0.13, 0.002, 0.11, "#fbf6e6")
            for x, z, r, color in ((-0.035, 0.05, 0.02, "#3f78c4"), (0.005, 0.045, 0.016, "#d94b3a"), (0.036, 0.04, 0.012, "#5aa845")):
                with m.at(x, -0.0022, z):
                    m.ball(r, color, scale=(0.85, 0.08, 1.2), sides=10)
                    with m.at(0, -0.001, -r * 0.3):
                        m.ball(r * 0.6, "#ffffff", scale=(0.9, 0.12, 1.1), sides=8)
            with m.at(0, -0.004, 0.1):
                m.ball(0.013, "#e9c22f", scale=(1, 0.4, 1), sides=8)
        for x, z, color in ((0.06, 0.4, "#e0564a"), (-0.13, 0.2, "#5aa845"), (0.02, 0.2, "#7d45b5")):
            with m.at(x, -0.024, z):
                m.ball(0.014, color, scale=(1, 0.4, 1), sides=8)


def stove(m, w=0.44):
    """Of steel, with a dark top, a window in its oven and four knobs, a pan, and a pot of soup that steams."""
    h, depth = f.TABLE + 0.0, 0.34
    with m.at(0, -depth / 2, 0.02):
        m.box(w, depth - 0.02, h - 0.045, steel, bevel=0.008)
    with m.at(0, -depth / 2):
        m.box(w - 0.04, depth - 0.06, 0.03, "#23252c")
    with m.at(0, -depth / 2, h - 0.028):
        m.box(w + 0.012, depth, 0.028, "#2c2f38", bevel=0.008)
    with m.at(0, -0.02, h):
        m.box(w, 0.035, 0.09, steel, bevel=0.01)
        with m.at(0, -0.019, 0.03):
            m.box(0.11, 0.004, 0.034, "#15161c")
            with m.at(0, -0.003, 0.009):
                m.box(0.06, 0.002, 0.015, "#7dffb0", material="glow")
    front = 0.01 - depth
    with m.at(0, front - 0.006, 0.05):
        m.box(w - 0.03, 0.02, h - 0.14, STEEL_LIGHT, bevel=0.008)
        with m.at(0, -0.011, 0.025):
            m.box(w - 0.13, 0.004, h - 0.21, "#4a1f10")
            with m.at(0, -0.003, 0.006):
                m.box(w - 0.15, 0.003, h - 0.222, lambda p: mixed("#ffb04a", "#8a3410", p.z / (h - 0.222)), material="glow", blend=True)
        m.tube(
            [(-0.15, -0.01, h - 0.165), (-0.15, -0.034, h - 0.16), (0.15, -0.034, h - 0.16), (0.15, -0.01, h - 0.165)],
            0.008,
            "#23252c",
            sides=7,
        )
    for k in range(4):
        with m.at(-0.15 + 0.1 * k, front, h - 0.058, tilt=90):
            m.cyl(0.018, 0.016, "#23252c", sides=12)
            with m.at(0, 0.006, 0.016):
                m.box(0.005, 0.016, 0.003, "#f4f4f0")
    for x, y, r in ((-0.11, -0.1, 0.055), (0.11, -0.1, 0.065), (-0.11, -0.24, 0.065), (0.11, -0.24, 0.055)):
        with m.at(x, y, h):
            m.tube([(px, py, 0.004) for px, py in [*ellipse(r, r, 18), (r, 0)]], 0.005, "#9a3a2c", sides=5)
            m.tube([(px, py, 0.004) for px, py in [*ellipse(r * 0.5, r * 0.5, 12), (r * 0.5, 0)]], 0.005, "#9a3a2c", sides=5)
    with m.at(0.11, -0.1, h + 0.008):  # a pot of soup
        m.lathe([(0.055, 0), (0.062, 0.01), (0.062, 0.085), (0.067, 0.09), (0.058, 0.092), (0.057, 0.07), (0, 0.07)], "#c2402c", sides=20)
        with m.at(z=0.0705):
            lying(m, ellipse(0.056, 0.056, 18), 0, "#f0a03a")
        for s in (-1, 1):
            m.tube(
                [(s * 0.06, -0.02, 0.07), (s * 0.085, -0.012, 0.074), (s * 0.085, 0.012, 0.074), (s * 0.06, 0.02, 0.07)],
                0.007,
                "#23252c",
                sides=6,
            )
        with m.at(z=0.08):
            m.moving("steam", 0.4)
    with m.at(-0.06, -0.24, h + 0.008):
        frying_pan(m)


def frying_pan(m):
    """Its handle is toward the right flipper of whoever stands before the stove."""
    m.lathe([(0.062, 0), (0.082, 0.024), (0.086, 0.026), (0.079, 0.026), (0.062, 0.007), (0, 0.007)], "#3a3d47", sides=22)
    m.tube([(0.08, -0.002, 0.02), (0.13, -0.006, 0.034), (0.2, -0.012, 0.036)], 0.0095, "#23252c", sides=7)


def sink_counter(m, w=0.5):
    """A cupboard of pine with a worktop and a sink, and dishes that dry beside it."""
    h, depth = f.TABLE, 0.32
    with m.at(0, -depth / 2, 0.03):
        m.box(w, depth - 0.03, h - 0.06, PINE_DARK)
    for k in range(2):
        with m.at((k - 0.5) * w / 2, 0.012 - depth, 0.045):
            m.box(w / 2 - 0.02, 0.022, h - 0.09, PINE, bevel=0.007)
            with m.at(0, -0.012, 0.03):
                m.box(w / 2 - 0.08, 0.008, h - 0.15, mixed(PINE, "#ffd8a0", 0.2), bevel=0.005)
            with m.at((0.5 - k) * (w / 2 - 0.07), -0.02, h * 0.42):
                m.ball(0.011, STEEL_LIGHT, sides=8)
    with m.at(0, -depth / 2, h - 0.03):
        m.box(w + 0.02, depth + 0.02, 0.03, "#e6d3ad", bevel=0.008)
    with m.at(0.1, -0.17, h):
        rounded(m, 0.21, 0.19, 0.006, 0.03, STEEL_LIGHT)
        with m.at(z=0.0065):
            rounded(m, 0.17, 0.15, 0.001, 0.025, "#6e7a86")
        m.tube([(0, 0.085, 0), (0, 0.085, 0.1), (0, 0.06, 0.125), (0, 0.02, 0.115), (0, 0.01, 0.09)], 0.009, STEEL, sides=8)
        for s in (-1, 1):
            with m.at(s * 0.035, 0.085):
                m.cyl(0.012, 0.024, ("#d94b3a", "#3f78c4")[s > 0], sides=8)
    for k in range(4):  # plates in a rack
        with m.at(-0.2 + 0.035 * k, -0.15, h + 0.065, turn=90), m.at(tilt=80):
            m.lathe([(0.03, 0), (0.06, 0.008), (0.055, 0.01), (0, 0.004)], ("#f4f6fa", "#cfe0f4")[k % 2], sides=16)
    for y in (-0.2, -0.1):
        m.tube([(-0.23, y, h + 0.012), (-0.06, y, h + 0.012)], 0.005, STEEL, sides=5)


# --- rugs ---


def braided_rug(m, rx, ry, colors=("#f09a2a", "#f7c24a", "#d9641e", "#f7e0a0"), rows=9):
    """An oval of thick braids round and round, orange and yellow."""
    luck = Random(4)
    m.loft([[(x, y, z) for x, y in ellipse(rx, ry, 48)] for z in (0.001, 0.005)], mixed(colors[2], "#4a2010", 0.4))
    kinds = [(0, 1), (1, 3), (2, 0), (0, 2), (1, 0), (3, 1), (2, 0), (0, 1), (1, 3), (2, 0)]
    step = 0.93 / rows
    for k in range(rows):
        far = 1 - step * k
        around = max(10, round(math.tau * (rx + ry) / 2 * far / 0.055))
        one, other = (colors[i] for i in kinds[k % len(kinds)])
        for i in range(around):
            a, b = math.tau * i / around, math.tau * (i + 0.94) / around
            tone = mixed(one if i % 2 else other, "#6a3010", luck.uniform(0, 0.16))
            skew = 0.35 * math.tau / around

            def at(turn, share, z, far=far, skew=skew):
                out = far - step * (1 - share)
                return rx * out * math.cos(turn + skew * share), ry * out * math.sin(turn + skew * share), z

            rowz = [[at(a, s, z), at(b, s, z)] for s, z in ((0.98, 0.005), (0.75, 0.012), (0.3, 0.012), (0.04, 0.005))]
            m.sheet(rowz, tone, smooth=True)
    lying(m, ellipse(rx * 0.075, ry * 0.075, 14), 0.0115, colors[0])


ISLAND = (  # how far the coast is from the island's middle, every 6 degrees from the east by the south (src/sim/coast.ts)
    *(36.2, 38.7, 40.0, 37.7, 38.2, 36.1, 34.0, 33.8, 34.2, 33.8, 33.2, 32.5, 30.9, 28.6, 27.9, 27.3, 27.4, 26.8, 25.8, 24.4),
    *(26.1, 28.8, 29.9, 30.0, 30.4, 30.7, 29.7, 29.2, 31.3, 34.0, 35.2, 34.2, 32.7, 35.0, 38.4, 36.4, 31.4, 31.4, 32.1, 29.0),
    *(25.6, 25.0, 26.3, 25.5, 25.7, 25.3, 25.9, 26.4, 26.8, 27.7, 28.9, 30.7, 30.8, 30.8, 31.0, 33.2, 38.7, 40.1, 39.2, 36.5),
)


def map_rug(m, w, d):
    """With a map of the island in the sea, a compass, a red border and fringes."""
    lying(m, [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)], 0.006, "#b52a2e", 0.006)
    z = 0.0075
    for inward, color in ((0.028, "#f0dca0"), (0.04, "#2f7fc4")):
        a, b = w / 2 - inward, d / 2 - inward
        lying(m, [(-a, -b), (a, -b), (a, b), (-a, b)], z, color)
        z += 0.0012
    a, b = w / 2 - 0.045, d / 2 - 0.045
    luck = Random(6)
    for _ in range(26):  # waves
        x, y = luck.uniform(-a + 0.05, a - 0.05), luck.uniform(-b + 0.03, b - 0.03)
        line = [(x + 0.012 * k, y + 0.006 * math.sin(k * 1.6)) for k in range(5)]
        m.sheet([[(px, py + s * 0.0022, z) for px, py in line] for s in (-1, 1)], "#6fb0e4")
    size = d * 0.4 / 34
    coast = [(r * size * math.cos(math.tau * k / 60) * 1.02, -r * size * math.sin(math.tau * k / 60)) for k, r in enumerate(ISLAND)][::-1]
    with m.at(-w * 0.07):
        for grow, color, up in ((1.09, "#8fcbee", 0.0008), (1.03, "#b9d4ec", 0.0016), (0.99, "#f7fafd", 0.0024)):
            m.flakes(
                [
                    (((0, 0, z + up), (*[c * grow for c in p], z + up), (*[c * grow for c in q], z + up)), color)
                    for p, q in zip(coast, [*coast[1:], coast[0]])
                ]
            )
        z += 0.0034
        with m.at(-0.1, d * 0.17, z):  # the mountain
            m.flakes(
                [
                    (((-0.07, -0.03, 0), (0.07, -0.03, 0), (0, 0.065, 0)), "#7f9cc4"),
                    (((-0.027, 0.028, 0.0008), (0, 0.018, 0.0008), (0.027, 0.028, 0.0008), (0, 0.065, 0.0008)), "#dfeaf8"),
                ]
            )
        for x, y in ((0.13, -0.12), (0.165, -0.095), (0.15, -0.15), (0.19, -0.13), (0.1, -0.15)):  # the forest
            with m.at(x * d * 1.3, y * d * 1.5, z):
                m.flakes([(((-0.013, -0.01, 0), (0.013, -0.01, 0), (0, 0.024, 0)), "#3f8a5a")])
        for x, y, color in (
            (-0.12, -0.02, "#d9503a"),
            (-0.06, -0.06, "#e9a82f"),
            (0.0, 0.01, "#3f78c4"),
            (0.07, 0.09, "#8a4ab0"),
            (0.15, 0.03, "#e0702a"),
            (-0.17, -0.09, "#4a9a6a"),
        ):
            with m.at(x, y, z):
                m.box(0.022, 0.017, 0.001, color)
                m.flakes([(((-0.015, 0.0085, 0.0012), (0.015, 0.0085, 0.0012), (0, 0.022, 0.0012)), mixed(color, "#201018", 0.4))])
        way = curve([(-0.17, -0.07, 0), (-0.09, -0.035, 0), (0.0, -0.02, 0), (0.08, 0.04, 0), (0.15, 0.045, 0)], 18)
        for (x1, y1, _), (x2, y2, _) in zip(way[::2], way[1::2]):
            nx, ny = (y1 - y2), (x2 - x1)
            long = math.hypot(nx, ny) / 0.0025
            m.sheet([[(x + s * nx / long, y + s * ny / long, z) for x, y in ((x1, y1), (x2, y2))] for s in (-1, 1)], "#9a7a5a")
    with m.at(w * 0.37, d * 0.22, z):
        for turn, long, color in ((45, 0.045, "#f0dca0"), (0, 0.075, "#c8302e")):
            for k in range(4):
                with m.at(turn=turn + 90 * k, z=0.0008 * (turn == 0)):
                    m.flakes(
                        [
                            (((0, 0, 0), (0.013, 0.013, 0), (0, long, 0)), color),
                            (((0, 0, 0), (0, long, 0), (-0.013, 0.013, 0)), mixed(color, "#ffffff", 0.4)),
                        ]
                    )
    for s in (-1, 1):
        for k in range(round(d / 0.03)):
            y = -d / 2 + 0.015 + 0.03 * k
            m.tube([(s * w / 2, y, 0.005), (s * (w / 2 + 0.035), y + 0.004 * math.sin(k * 2.3), 0.004)], 0.004, "#f0dca0", sides=4)


# --- small things ---


def fish_bowl(m, r=0.1):
    """Round, with pebbles, a weed and an orange fish."""
    m.lathe(
        [(r * 0.55, 0), (r * 0.9, r * 0.35), (r, r * 0.85), (r * 0.88, r * 1.35), (r * 0.7, r * 1.6), (r * 0.78, r * 1.68)],
        "#bfe6f6",
        sides=26,
        material="glass",
        open_ends=(False, True),
    )
    m.lathe(
        [(r * 0.52, r * 0.03), (r * 0.86, r * 0.35), (r * 0.95, r * 0.85), (r * 0.86, r * 1.28), (0, r * 1.28)],
        "#a4dcf6",
        sides=24,
        material="glass",
    )
    luck = Random(2)
    for k in range(14):
        a, far = k * 2.4, r * 0.62 * math.sqrt(k / 14)
        with m.at(far * math.cos(a), far * math.sin(a), r * 0.12):
            m.ball(r * luck.uniform(0.1, 0.16), ("#e9c46a", "#d98a5a", "#f4efe0", "#7fa0c8")[k % 4], scale=(1, 1, 0.7), sides=6)
    for x in (-0.35, -0.2):
        m.tube(
            [(r * x, r * 0.3, r * 0.15), (r * (x - 0.1), r * 0.3, r * 0.5), (r * (x + 0.06), r * 0.3, r * 0.85)],
            r * 0.05,
            "#3f9a4a",
            sides=5,
        )
    with m.at(r * 0.1, -r * 0.35, r * 0.75):
        m.ball(r * 0.26, "#ff7a1e", scale=(1.35, 0.6, 0.9), sides=12, material="glow")
        for up in (-1, 1):
            m.flakes(
                [
                    (((r * 0.25, 0, 0), (r * 0.6, 0, up * r * 0.3), (r * 0.5, 0, 0))[::up], "#ffa24a"),
                    (((r * 0.25, 0, 0), (r * 0.6, 0, up * r * 0.3), (r * 0.5, 0, 0))[::-up], "#ffa24a"),
                ],
                material="glow",
            )
        with m.at(-r * 0.2, -r * 0.13, r * 0.06):
            m.ball(r * 0.05, "#1c1c22", sides=6)


def snapshot(m, draw, size=0.13):
    """A photograph with a white edge that hangs from a peg on a string, its top on the origin."""
    m.box(0.012, 0.014, 0.03, "#d9a86a", bevel=0.002)
    with m.at(0, -0.005, 0.008 - size * 1.2):
        m.box(size, 0.004, size * 1.2, "#fdfdfb")
        with m.at(0, -0.0035, size * 0.68):
            m.sheet(
                [[(x, 0, z) for x in (-size * 0.42, size * 0.42)] for z in (-size * 0.42, size * 0.42)],
                lambda p: mixed("#e8f2fc", "#6fb4e8", 0.5 + p.z / size),
                blend=True,
            )
            draw(m, size * 0.8, size * 0.8)


def guitar_on_stand(m, wood="#d98a3a"):
    """An acoustic guitar that leans back on a stand of black tubes."""
    for s in (-1, 1):
        m.tube([(s * 0.09, -0.08, 0.008), (0, 0.03, 0.17), (0, 0.05, 0.3)], 0.008, "#2a2c34", sides=6)
        m.tube([(s * 0.05, -0.01, 0.1), (s * 0.055, -0.075, 0.1), (s * 0.055, -0.08, 0.13)], 0.009, "#2a2c34", sides=6)
    m.tube([(0, 0.13, 0.008), (0, 0.03, 0.2)], 0.008, "#2a2c34", sides=6)
    with m.at(0, -0.02, 0.105, tilt=-13):
        outline = []
        for k in range(32):
            a = math.tau * k / 32 - math.pi / 2
            up = math.sin(a)
            wide = 0.112 - 0.028 * up - 0.034 * math.exp(-((up - 0.15) ** 2) / 0.05)
            outline.append((wide * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), 0.15 + 0.15 * up))
        m.slab(outline, 0.055, lambda face: mixed(wood, "#ffd898", 0.25) if face.normal.y < -0.5 else "#7a3f1c", back_face=True)
        with m.at(0, -0.002, 0.185):
            dot(m, 0.034, "#7a3f1c", corners=16)
            with m.at(0, -0.001):
                dot(m, 0.027, "#22140c", corners=16)
        with m.at(0, -0.006, 0.075):
            m.box(0.075, 0.01, 0.015, "#4a2614", bevel=0.003)
        with m.at(0, -0.006, 0.2):
            m.box(0.03, 0.02, 0.33, "#4a2614", bevel=0.004)
            for k in range(8):
                with m.at(0, -0.0105, 0.07 + 0.032 * k):
                    m.box(0.03, 0.002, 0.003, STEEL_LIGHT)
        with m.at(0, 0.0, 0.53, tilt=-10):
            m.box(0.05, 0.016, 0.085, "#8a4a22", bevel=0.005, top=(1.2, 1))
            for s in (-1, 1):
                for k in range(3):
                    with m.at(s * 0.032, 0.004, 0.018 + 0.025 * k):
                        m.ball(0.008, STEEL_LIGHT, sides=6)
        for k in range(4):
            x = -0.0095 + 0.0063 * k
            m.tube([(x, -0.013, 0.085), (x, -0.0185, 0.3), (x, -0.017, 0.54)], 0.0011, "#f4efe0", sides=3)


def peg_rail(m, w, hung):
    """A board with pegs on a wall, and what hangs from each: functions that draw it from the origin down."""
    m.box(w, 0.022, 0.05, PINE, bevel=0.006)
    for k, draw in enumerate(hung):
        with m.at((k + 0.5) * w / len(hung) - w / 2, -0.012, 0.02):
            m.tube([(0, 0, 0), (0, -0.035, 0), (0, -0.045, 0.018)], 0.007, PINE_DARK, sides=6)
            with m.at(0, -0.045, -0.002):
                draw(m)


def skis(m, color, long=0.92):
    """A pair with turned-up tips that lean on a wall behind the origin, with two poles and snow that still lies on them."""
    for s in (-1, 1):
        heights = [(0, 0), (long * 0.45, 0), (long * 0.86, 0), (long * 0.95, -0.02), (long, -0.05)]
        wide = (0.026, 0.024, 0.027, 0.02, 0.006)
        rings = [
            [(s * 0.036 + x * w, y + out, z) for x, y in ((-1, -0.006), (1, -0.006), (1, 0.006), (-1, 0.006))]
            for (z, out), w in zip(heights, wide)
        ]
        m.loft(rings, lambda face: color if abs(face.normal.y) > 0.5 else "#6b4a1a")
        for z in (0.12, long * 0.68):
            with m.at(s * 0.036, -0.0068, z):
                m.box(0.046, 0.001, 0.05, "#c8322e")
        with m.at(s * 0.036, -0.018, long * 0.4):
            m.box(0.044, 0.026, 0.09, "#2c2f38", bevel=0.006)
        with m.at(s * 0.036, -0.01, 0.02):
            m.ball(0.026, "#fbfdff", scale=(1, 0.6, 0.7), sides=8)
        m.tube([(s * 0.105, -0.01, 0.0), (s * 0.09, 0.0, long * 0.74)], 0.006, STEEL, sides=6)
        with m.at(s * 0.103, -0.01, 0.06):
            m.lathe([(0.026, 0), (0.026, 0.005), (0, 0.006)], "#2c2f38", sides=12)
        m.tube([(s * 0.0925, -0.002, long * 0.64), (s * 0.09, 0.0, long * 0.76)], 0.011, "#2c2f38", sides=7)


def boots(m, color, trim="#e9dcc0"):
    """A pair, one fallen a little against the other, with wool at their tops and snow on their toes."""
    for s in (-1, 1):
        with m.at(s * 0.052, 0.02 * s, turn=-s * 9, lean=-3 * (s > 0)):
            m.box(0.075, 0.16, 0.018, "#3a2418", bevel=0.006)
            with m.at(0, -0.03, 0.045):
                m.ball(0.043, color, scale=(0.88, 1.35, 0.85), sides=12)
            with m.at(0, 0.035, 0.015):
                m.lathe([(0.04, 0), (0.036, 0.08), (0.041, 0.125), (0, 0.12)], color, sides=14)
            with m.at(0, 0.035, 0.135):
                m.lathe([(0.04, -0.012), (0.05, 0.0), (0.05, 0.02), (0.038, 0.028), (0, 0.012)], trim, sides=14)
            with m.at(0, -0.065, 0.078):
                m.ball(0.022, "#fbfdff", scale=(1.2, 1, 0.45), sides=8)


def ficus(m, h=0.85):
    """A little tree: a bare trunk of boughs that wind round each other, in a pot of clay, under a wide loose crown of many greens."""
    plants.pot(m, 0.12, "#c8683c", "#dd8656")
    with m.at(z=0.15):
        for s in (-1, 1):
            line = [(s * 0.02 * math.cos(k * 1.1), s * 0.02 * math.sin(k * 1.1), h * 0.065 * k, 0.0165 - 0.0006 * k) for k in range(9)]
            plants.bough(m, line, "#a08a56", 3 + s, 7)
        around = [
            (0.15 * math.cos(t), 0.14 * math.sin(t), h * (0.56 + 0.02 * math.sin(3 * t))) for t in (math.tau * k / 6 for k in range(6))
        ]
        greens = ("#2f6b38", "#7cc04e"), ("#4f6a26", "#b2c452")
        plants.clumps(
            m, [((0, 0, h * 0.63), (0.32, 0.3, h * 0.26)), *((p, (0.23, 0.22, h * 0.2)) for p in around[::2])], greens[0], 4, 0.055
        )
        plants.clumps(m, [(p, (0.22, 0.22, h * 0.19)) for p in around[1::2]], greens[1], 9, 0.055)


def balloon(m, color, h, sway=0.05):
    """On a string from the origin, with a light on it."""
    m.tube(curve([(0, 0, 0), (sway * 0.7, 0.01, h * 0.45), (sway, 0, h)], 7), 0.003, "#f4efe0", sides=3)
    with m.at(sway, 0, h):
        m.lathe([(0.012, -0.008), (0.006, 0.006), (0, 0.01)], mixed(color, "#200818", 0.25), sides=8)
        with m.at(z=0.105):
            m.ball(
                0.1, lambda p: mixed(color, "#ffffff", max(0, -p.x * 2.4 + p.z * 3 - 0.12)), scale=(0.9, 0.9, 1.08), sides=20, blend=True
            )
