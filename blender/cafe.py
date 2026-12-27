"""What a café is furnished with: tufted leather seats, mugs, bottles, machines and sacks of coffee, a juice bar's fruit and stools like
halves of oranges.

What is a little different each time comes from `seed`.
"""

import itertools
import math
from random import Random

import furniture as f
from drawn import beam
from goods import hoop
from lib import curve
from mathutils import Vector, noise
from rough import mixed, mug
from shapes import bent, lying, swept
from study import padded, rounded

LEATHER = "#b5343c"
ARMREST, STRUT = "#84776c", "#5c544e"
BEAN = "#5b3320"
BURLAP = ("#8a6340", "#c49a68")
CREAM = "#f3dccd"
TEAL, TEAL_DARK = "#3fa893", "#2b7768"
RIND, RIND_DARK, PULP = "#d27a22", "#9a4c14", "#f0a828"


def berry(m, r, color, scale=(1, 1, 1)):
    """A small ball of few triangles, for what there is a lot of."""
    rings = [[(0, 0, -r)]]
    for up in (-0.72, 0.0, 0.72):
        out = r * math.sqrt(1 - up * up)
        rings.append([(out * math.cos(a), out * math.sin(a), r * up) for a in (math.tau * k / 8 for k in range(8))])
    rings.append([(0, 0, r)])
    m.loft([[tuple(at * by for at, by in zip(point, scale)) for point in ring] for ring in rings], color, smooth=True)


# --- seats ---


def tufted_sofa(m, kinds, color=LEATHER):
    """Cushions with four buttons each, on thin legs between two padded armrests. Faces -Y. Each seat has the spot of whoever sits there,
    if it has a kind."""
    w, dark = len(kinds) * 0.42, mixed(color, "#200408", 0.45)
    with m.at(z=0.055):
        m.box(w, 0.35, 0.03, dark, bevel=0.01)
    with m.at(0, 0.142, 0.075, tilt=-13):
        m.box(w - 0.01, 0.035, 0.38, dark, bevel=0.014)
    for i, kind in enumerate(kinds):
        with m.at(-w / 2 + 0.42 * (i + 0.5)):
            tone = mixed(color, ("#ff9080", "#30080c", "#ff9080")[i % 3], 0.05)
            with m.at(y=-0.03, z=f.SEAT - 0.1):
                padded(m, 0.414, 0.36, 0.105, tone, i + 1, piping=dark, soft=0.34, coarse=1.9)
            with m.at(y=0.178, z=f.SEAT + 0.165, tilt=77):
                buttons = [(x, y) for x in (-0.095, 0.095) for y in (-0.075, 0.085)]
                padded(m, 0.414, 0.375, 0.1, mixed(tone, "#ffb0a0", 0.03), i + 5, buttons, dark, soft=0.44, coarse=1.45)
            if kind:
                m.spot(kind, y=-0.04, z=f.SEAT)
    for s in (-1, 1):
        x = s * (w / 2 + 0.035)
        for y, lean in ((-0.13, -0.02), (0.13, 0.02)):
            m.tube([(s * (w / 2 - 0.02), y, 0.07), (x, y, 0.09), (x, y + lean, 0.262)], 0.014, STRUT, sides=6)
            with m.at(s * (w / 2 - 0.05), y * 1.1):
                m.lathe([(0.012, 0), (0.021, 0.06)], STRUT, sides=6)
        with m.at(x, -0.01, 0.256, tilt=3):
            rounded(m, 0.07, 0.37, 0.02, 0.03, mixed(ARMREST, "#1c1410", 0.25))
            with m.at(z=0.016):
                padded(m, 0.076, 0.38, 0.03, ARMREST, s + 9, soft=0.6, coarse=3)


def tufted_stool(m, size=0.35, color=LEATHER):
    """A square cushion for the feet, on four legs."""
    dark = mixed(color, "#200408", 0.45)
    for x, y in itertools.product((-1, 1), (-1, 1)):
        with m.at(x * size * 0.36, y * size * 0.36):
            m.cyl(0.013, 0.06, STRUT, top=0.02, sides=8)
    with m.at(z=0.05):
        m.box(size * 0.94, size * 0.94, 0.04, dark, bevel=0.012)
        with m.at(z=0.02):
            buttons = [(x * size * 0.23, y * size * 0.23) for x in (-1, 1) for y in (-1, 1)]
            padded(m, size, size, 0.115, color, 3, buttons, dark, soft=0.4, coarse=1.45)


def orange_top(m, r, thick):
    """Half of an orange, cut side up: its rind, and pale skin around pieces of pulp."""
    profile = [(r * 0.8, 0), (r * 0.96, thick * 0.3), (r, thick * 0.65), (r * 0.985, thick * 0.94), (r * 0.95, thick)]
    m.lathe([*profile, (0, thick)], lambda p: mixed(RIND_DARK, RIND, 0.1 + p.z / thick), sides=20, blend=True)
    with m.at(z=thick):
        m.cyl(r * 0.94, 0.002, "#f8dc9a", sides=20)
        for k in range(8):
            a, gap = math.tau * k / 8, 0.07
            far = [(r * 0.86 * math.cos(b), r * 0.86 * math.sin(b)) for b in (a + gap + (math.tau / 8 - 2 * gap) * i / 4 for i in range(5))]
            middle = a + math.tau / 16
            tip = r * 0.14 * math.cos(middle), r * 0.14 * math.sin(middle)
            m.loft(
                [[(x, y, z) for x, y in (tip, *far)] for z in (0, 0.005)],
                lambda p: mixed("#fbc650", PULP, math.hypot(p.x, p.y) / r * 1.2),
                blend=True,
                open_ends=(True, False),
            )


def orange_stool(m, kind, turn=0):
    with m.at(turn=8):
        m.box(0.14, 0.14, 0.014, f.METAL_DARK, bevel=0.004)
        m.lathe([(0.045, 0.012), (0.026, 0.03), (0.024, f.SEAT - 0.06), (0.05, f.SEAT - 0.05)], f.METAL, sides=12)
    with m.at(z=f.SEAT - 0.065):
        orange_top(m, 0.13, 0.065)
    m.spot(kind, z=f.SEAT, turn=turn)


def orange_table(m, r):
    m.lathe([(r * 0.5, 0), (r * 0.48, 0.02), (0.05, 0.04), (0.04, f.TABLE - 0.1), (0.1, f.TABLE - 0.075)], "#5e3a26", sides=20)
    with m.at(z=f.TABLE - 0.08):
        orange_top(m, r, 0.075)


# --- counters ---


def counter_along(m, line, wide, top, front, h=0.36, plinth="#3a3032", ribs=0.09):
    """A counter that follows a line on the floor, with a thick round-edged top and thin ribs down its front, which is on the right of
    the line."""
    half = wide / 2
    dark, light = mixed(top, "#1a0c10", 0.38), mixed(top, "#ffffff", 0.22)

    def layer(near, far, low, high, color):
        swept(m, line, [(near, low), (far, low), (far, high), (near, high)], color)

    layer(0.05 - half, half - 0.045, 0, 0.045, plinth)
    # These touch but don't overlap, or their ends would flicker in one plane.
    layer(0.02 - half, half - 0.02, 0.045, h - 0.05, front)
    layer(half - 0.02, half - 0.008, h - 0.085, h - 0.05, mixed(front, "#ffffff", 0.25))
    out = half + 0.032
    edge = [(out - 0.01, h - 0.05), (out, h - 0.042), (out, h - 0.014), (out - 0.012, h)]
    profile = [*edge, *((-x, z) for x, z in reversed(edge))]
    swept(m, line, profile, lambda face: top if face.normal.z > 0.9 else light if face.normal.z > 0.2 else dark)
    for a, b in itertools.pairwise(Vector((*p[:2], 0)) for p in line):
        way = b - a
        count = round(way.length / ribs)
        for k in range(count):
            with m.at(*a.lerp(b, (k + 0.5) / count), turn=math.degrees(math.atan2(way.y, way.x))), m.at(0, 0.018 - half, 0.05):
                m.box(0.014, 0.014, h - 0.14, mixed(front, "#10181c", 0.3))


def drawer_counter(m, w, depth, top, front, count, h=0.36):
    """Wooden, with doors and a drawer above each, facing -Y."""
    dark = mixed(front, "#180a08", 0.45)
    m.box(w - 0.02, depth - 0.05, 0.05, dark)
    with m.at(z=0.04):
        m.box(w, depth - 0.02, h - 0.075, front, bevel=0.006)
    with m.at(z=h - 0.04):
        beam(m, w + 0.04, depth + 0.03, 0.04, top, 4, 0.012, 5)
    wide = w / count
    for k in range(count):
        with m.at(-w / 2 + wide * (k + 0.5), -depth / 2 + 0.004, 0.06):
            tone = mixed(front, "#ffb890", 0.07 + 0.05 * (k % 2))
            for z, high in ((0, h - 0.205), (h - 0.193, 0.075)):
                is_drawer = high < 0.1
                with m.at(z=z):
                    m.box(wide - 0.025, 0.02, high, dark)
                    with m.at(0, -0.005, 0.008):
                        beam(m, wide - 0.045, 0.02, high - 0.016, tone, k + round(z * 9), 0.006, 2, sides=("front",))
                    with m.at(0 if is_drawer else wide * 0.3, -0.024, high * (0.5 if is_drawer else 0.8)):
                        berry(m, 0.012, "#c98a4a")


# --- coffee ---


def coffee_bean(m, r, color=BEAN):
    """Lies on the origin along X, with the slit in its middle up."""
    with m.at(z=r * 0.4):
        berry(m, r, color, (1, 0.7, 0.45))
        slit = []
        for t in (k / 3 - 1 for k in range(7)):
            slit.append((r * t * 0.86, r * 0.09 * math.sin(3.1 * t), r * (0.02 + 0.44 * math.sqrt(1 - t * t * 0.74))))
        m.tube(slit, r * 0.055, mixed(color, "#120604", 0.7), sides=4)


def cup_and_saucer(m, cup="#e3bfae", saucer=CREAM, r=0.034, drink="#5a3420"):
    m.lathe([(r * 0.9, 0), (r * 1.75, r * 0.3), (r * 1.7, r * 0.36), (r * 0.9, r * 0.16), (0, r * 0.16)], saucer, sides=12)
    with m.at(z=r * 0.16, turn=-25):
        mug(m, cup, r, drink)


def pump_bottle(m, syrup, h=0.3):
    """Of glass, with syrup in it, a label and a pump whose spout points toward -Y."""
    r = h * 0.21
    dark = mixed(syrup, "#30100c", 0.25)
    m.lathe([(r * 0.86, 0.004), (r * 0.9, h * 0.52), (0, h * 0.52)], lambda p: mixed(dark, syrup, p.z / h * 2.6), sides=16, blend=True)
    m.lathe(
        [(r * 0.95, 0), (r, h * 0.03), (r, h * 0.56), (r * 0.9, h * 0.66), (r * 0.45, h * 0.74), (r * 0.42, h * 0.8)],
        "#a8dcd8",
        sides=14,
        material="glass",
        open_ends=(True, True),
    )
    for z in (0.012, h * 0.6):
        with m.at(z=z):
            hoop(m, [(r, 0), (r * 1.03, 0.004), (r, 0.008)], "#5f9a9a", sides=18)
    turns = [math.radians(a) for a in (-125, -108, -90, -72, -55)]
    m.sheet([[(r * 1.015 * math.cos(a), r * 1.015 * math.sin(a), z) for a in turns] for z in (h * 0.2, h * 0.44)], "#f0d9b4")
    with m.at(z=h * 0.74):
        m.lathe([(r * 0.5, 0), (r * 0.55, 0.008), (r * 0.5, h * 0.07), (r * 0.2, h * 0.08), (r * 0.18, h * 0.2)], "#8a4038", sides=14)
        with m.at(0, -r * 0.35, h * 0.17):
            m.box(r * 0.75, r * 1.9, h * 0.075, CREAM, bevel=0.006)
            with m.at(0, -r * 0.78, -h * 0.035):
                m.box(r * 0.4, r * 0.32, h * 0.05, mixed(CREAM, "#a07060", 0.2), bevel=0.003)


def espresso_machine(m, body="#8f4338"):
    """With room for a cup below its spout, which is 0.1 before its middle and 0.15 up, and a glass full of beans on top."""
    dark, light = mixed(body, "#180808", 0.45), mixed(body, "#ffc0a0", 0.2)
    chrome, black = "#8f8a8c", "#3a3234"
    m.box(0.46, 0.3, 0.022, dark, bevel=0.006)
    with m.at(0, -0.09, 0.02):
        m.box(0.42, 0.13, 0.006, "#4a4246")
        for k in range(13):
            with m.at(-0.18 + k * 0.03, 0, 0.005):
                m.box(0.013, 0.112, 0.004, "#a89c98")
    with m.at(0, 0.075, 0.02):
        m.box(0.43, 0.13, 0.2, body, bevel=0.012)
    with m.at(0, 0.005, 0.195):
        m.box(0.45, 0.275, 0.085, body, bevel=0.022)
        with m.at(z=0.083):
            rounded(m, 0.4, 0.23, 0.012, 0.03, light)
        with m.at(0, -0.139, 0.02):
            m.box(0.38, 0.01, 0.045, "#c8c0b8", bevel=0.004)
        for k, color in enumerate(("#e8b83a", "#d9453a", "#5fb08a")):
            with m.at(0.1 + k * 0.035, -0.145, 0.043):
                m.ball(0.009, color, sides=8)
        with m.at(-0.12, -0.143, 0.043, tilt=90):  # how hot it is
            m.cyl(0.024, 0.006, "#5a5054", sides=16)
            m.cyl(0.019, 0.008, "#f4ecdc", sides=16)
            with m.at(0, 0, 0.008, turn=35):
                m.box(0.022, 0.003, 0.001, "#c8302a")
    for x in (0, 0.14):  # where the coffee comes out, each with its handle
        with m.at(x, -0.1, 0.155):
            m.cyl(0.036, 0.04, chrome, sides=16, smooth=True)
            with m.at(z=-0.012):
                m.lathe([(0.03, 0), (0.034, 0.016)], "#5c565a", sides=14)
            m.tube([(0, -0.02, 0.0), (0.04, -0.09, -0.004)], 0.011, black, sides=8)
    m.tube([(-0.17, -0.12, 0.19), (-0.18, -0.15, 0.15), (-0.18, -0.145, 0.06)], 0.006, "#c8c0b8", sides=6)
    with m.at(0.215, -0.1, 0.22, lean=20):
        m.cyl(0.008, 0.07, chrome, sides=6)
        with m.at(z=0.075):
            m.ball(0.016, black, sides=8)
    with m.at(-0.1, 0.02, 0.285):
        m.lathe([(0.05, 0), (0.05, 0.014), (0.078, 0.03)], dark, sides=18)
        with m.at(z=0.03):
            m.lathe([(0.074, 0), (0.08, 0.075), (0, 0.082)], BEAN, sides=16)
            luck = Random(3)
            for k in range(16):
                a, up = k * 2.4, luck.uniform(0.012, 0.075)
                with m.at(0.077 * math.cos(a), 0.077 * math.sin(a), up, turn=math.degrees(a) + 90, tilt=90):
                    berry(m, 0.013, mixed(BEAN, "#c08050", luck.uniform(0, 0.4)), (1, 0.7, 0.4))
            m.lathe([(0.084, 0), (0.092, 0.1)], "#8fd4e0", sides=20, material="glass", open_ends=(True, True))
        with m.at(z=0.128):
            lid = [(0.098, 0), (0.102, 0.012), (0.098, 0.028), (0.03, 0.062), (0.018, 0.068), (0.022, 0.082), (0.012, 0.092), (0, 0.093)]
            m.lathe(lid, body, sides=22)
    for x, y in ((0.085, 0.05), (0.165, 0.055), (0.125, -0.015)):
        with m.at(x, y, 0.29, turn=x * 900):
            mug(m, CREAM, 0.028, "#6a5650")


def mixer(m):
    """Teal, with a mug on a plate below its head."""
    m.box(0.16, 0.22, 0.03, "#6a6266", bevel=0.008)
    with m.at(0, 0.055, 0.03):
        m.box(0.12, 0.09, 0.17, "#8f8a8c", bevel=0.02, top=(0.85, 0.9))
    with m.at(0, -0.01, 0.19):
        m.box(0.17, 0.25, 0.115, TEAL, bevel=0.034)
        with m.at(0, -0.126, 0.035):
            m.box(0.1, 0.008, 0.045, "#b8ccc8", bevel=0.003)
        with m.at(-0.09, -0.04, 0.07):
            m.ball(0.032, "#e0b52e", scale=(0.6, 1, 1), sides=12)
    with m.at(0, -0.06, 0.15):
        m.lathe([(0.02, 0), (0.045, 0.01), (0.04, 0.045)], "#a8a0a4", sides=14)
    with m.at(0, -0.055, 0.03):
        cup_and_saucer(m, CREAM, TEAL, 0.036)


def coffee_sack(m, size, seed=0, is_open=False):
    """Of burlap, about 1.3 of its size high, with folds and a bean in a ring on its front, which is toward -Y. Beans show in one that is
    open."""
    dark, light = BURLAP
    shape = [(0.62, 0), (0.8, 0.06), (0.88, 0.3), (0.86, 0.6), (0.7, 0.88), (0.42, 1.02)]
    shape += (
        [(0.62, 1.12), (0.66, 1.17), (0.56, 1.15), (0.5, 1.06)]
        if is_open
        else [(0.24, 1.09), (0.23, 1.13), (0.42, 1.28), (0.36, 1.31), (0.1, 1.2)]
    )
    rings = []
    for r, z in shape:
        ring = []
        for a in (math.tau * k / 22 for k in range(22)):
            soft = 0.1 * noise.noise(Vector((2 * math.cos(a), 2 * math.sin(a), z * 1.6 + seed * 3)))
            out = size * r * (1 + soft + 0.06 * math.sin(a * 9 + seed) * max(0, z - 0.7))
            ring.append((out * math.cos(a), out * math.sin(a) * (1 - 0.12 * max(0, -math.sin(a)) * (z < 0.9)), size * z))
        rings.append(ring)

    def shade(p):
        weave = 0.5 + 0.5 * noise.noise(Vector((p.x, p.y, p.z)) * (9 / size) + Vector((seed, 0, 0)))
        return mixed(dark, light, 0.3 + 0.5 * weave + 0.3 * p.z / size)

    m.loft(rings, shade, smooth=True, blend=True)
    if is_open:
        luck = Random(seed)
        with m.at(z=size * 1.07):
            m.lathe([(size * 0.52, 0), (size * 0.3, size * 0.07), (0, size * 0.1)], BEAN, sides=16)
            for k in range(11):
                a, far = k * 2.4, 0.44 * math.sqrt((k + 0.5) / 11)
                x, y, z = size * far * math.cos(a), size * far * math.sin(a), size * 0.1 * (1 - far / 0.5)
                with m.at(x, y, z, turn=luck.uniform(0, 360)):
                    coffee_bean(m, size * 0.125, mixed(BEAN, "#b87848", luck.uniform(0, 0.35)))
    else:
        with m.at(z=size * 1.07):
            hoop(m, [(size * 0.25, 0), (size * 0.29, size * 0.025), (size * 0.25, size * 0.05)], "#e8d0a0", sides=12)
    with m.at(0, -size * 0.76, size * 0.47, tilt=92):
        m.cyl(size * 0.33, size * 0.05, "#a8744a", sides=20)
        with m.at(z=size * 0.05):
            m.cyl(size * 0.28, size * 0.01, "#d3ac7c", sides=20)
            with m.at(turn=62):
                coffee_bean(m, size * 0.2)


def french_press(m, color="#e3bfae"):
    with m.at(z=0.008):
        m.lathe([(0.03, 0), (0.031, 0.052), (0, 0.052)], "#5a3420", sides=14)
        m.lathe([(0.034, 0), (0.034, 0.085)], "#cfe6e4", sides=16, material="glass", open_ends=(True, True))
    for z in (0, 0.082):
        with m.at(z=z):
            hoop(m, [(0.036, 0), (0.037, 0.005), (0.036, 0.01)], color, sides=16)
    with m.at(z=0.092):
        m.lathe([(0.038, 0), (0.03, 0.014), (0.006, 0.02), (0.005, 0.04), (0.013, 0.045), (0.012, 0.058), (0, 0.06)], color, sides=16)
    m.tube([(0.035, 0, 0.08), (0.068, 0, 0.075), (0.066, 0, 0.03), (0.035, 0, 0.022)], 0.006, color, sides=6)


def cash_register(m, color, w=0.22):
    """Tall toward the guests at -Y, with a sloping row of round keys toward whoever stands behind it."""
    dark, light = mixed(color, "#0c1418", 0.4), mixed(color, "#ffffff", 0.2)
    m.box(w + 0.03, 0.2, 0.04, mixed("#b9c4c4", dark, 0.15), bevel=0.006)
    side = [(0.09, 0.04), (0.09, 0.062), (0.005, 0.115), (-0.015, 0.19), (-0.082, 0.19), (-0.092, 0.18), (-0.092, 0.04)]
    f.strip(m, w, side, lambda face: light if face.normal.z > 0.6 else dark if abs(face.normal.x) > 0.8 else color)
    with m.at(0, -0.0925, 0.125):
        m.box(0.085, 0.006, 0.034, dark, bevel=0.002)
        with m.at(0, -0.003, 0.006):
            m.box(0.07, 0.003, 0.022, "#c8dcd2")
    with m.at(-w * 0.24, -0.05, 0.19):
        m.box(0.06, 0.012, 0.004, dark)
    for i, k in itertools.product(range(3), range(4)):
        with m.at((k - 1.5) * w * 0.2, 0.075 - i * 0.026, 0.069 + i * 0.016):
            m.cyl(0.006, 0.014, dark, sides=6)
            with m.at(z=0.012):
                m.cyl(0.0105, 0.006, CREAM if (i + k) % 5 else "#d9453a", sides=10)


def notepad(m):
    """With a pencil across it."""
    m.box(0.12, 0.15, 0.01, CREAM, bevel=0.002)
    for k in range(5):
        with m.at(-0.045 + k * 0.02, -0.074, 0.006, lean=90):
            hoop(m, [(0.008, -0.002), (0.0095, 0), (0.008, 0.002)], "#d9b03a", sides=8)
    for k in range(3):
        line = [(-0.04 + t * 0.012, 0.045 - k * 0.026 + 0.004 * math.sin(t * 2.2 + k), 0.0112) for t in range(6 - k % 2)]
        m.sheet([[(x, y + s, z) for x, y, z in line] for s in (-0.0016, 0.0016)], "#4a3c3c")
    with m.at(0.02, -0.03, 0.018, turn=-52), m.at(-0.07, lean=90):
        m.cyl(0.0075, 0.125, "#efb52c", sides=6)
        m.cyl(0.0078, 0.016, "#d9453a", sides=6)
        with m.at(z=0.125):
            m.cyl(0.0075, 0.02, "#f0d3a8", top=0.001, sides=6)


def newspaper(m, seed=0):
    """Lies open on the origin, one sheet over the other, with a picture and columns of print."""

    def up(x, y):
        return 0.006 + 0.007 * math.cos(x * 22 + seed) + 0.003 * math.sin(y * 14)

    def printed(left, low, long, high, color):
        m.sheet([[(x, y, up(x, y) + 0.0014) for x in (left + long * t / 6 for t in range(7))] for y in (low, low + high)], color)

    for k, (x, y, turn) in enumerate(((0.045, -0.035, -16), (0, 0, 8))):
        with m.at(x, y, 0.002 + 0.006 * k, turn=turn):
            rows = [[(px, py, up(px, py)) for px in (0.015 * i - 0.12 for i in range(17))] for py in (-0.085, -0.03, 0.03, 0.085)]
            m.sheet(rows, "#efe8da", smooth=True)
            m.sheet([[(px, -0.085, 0) for px, _, _ in rows[0]], rows[0]], "#c9beb0")
            printed(-0.108, 0.058, 0.094, 0.014, "#4c4648")
            printed(0.018, 0.012, 0.09, 0.056, "#9a9088")
            for i in range(6):
                printed(-0.108, 0.034 - 0.017 * i, 0.09 - 0.02 * (i % 3 == 2), 0.005, "#8f867e")
            for i in range(4):
                printed(0.018, -0.006 - 0.017 * i, 0.09 - 0.016 * (i % 2), 0.005, "#8f867e")


def hand_cart(m):
    """Two shelves between four posts on casters, pushed from its far end. The upper one is 0.3 up."""
    dark, light = "#4f4b52", "#8a848c"
    for x, y in itertools.product((-0.2, 0.2), (-0.29, 0.29)):
        with m.at(x, y):
            with m.at(-0.013, 0, 0.034, lean=90):
                m.cyl(0.034, 0.026, "#26262c")
                with m.at(z=-0.003):
                    m.cyl(0.015, 0.032, "#a8a4aa", sides=10)
            m.tube([(0, 0, 0.05), (0, 0, 0.29 if y < 0 else 0.46)], 0.014, light, sides=6)
    for z in (0.085, 0.28):
        with m.at(z=z):
            m.box(0.44, 0.64, 0.018, dark, bevel=0.005)
            for s in (-1, 1):
                with m.at(s * 0.215):
                    m.box(0.018, 0.65, 0.05, light, bevel=0.005)
                with m.at(0, s * 0.317):
                    m.box(0.44, 0.018, 0.05, light, bevel=0.005)
    m.tube(bent([(-0.2, 0.29, 0.44), (-0.2, 0.36, 0.5), (0.2, 0.36, 0.5), (0.2, 0.29, 0.44)], 0.04, 4), 0.016, light, sides=8)


# --- fruit ---


def apple(m, r, color="#7fc02e"):
    dark, light = mixed(color, "#2c1a08", 0.25), mixed(color, "#fff6b0", 0.25)
    shape = [(0, -0.78), (0.5, -0.9), (0.92, -0.35), (1, 0.15), (0.8, 0.72), (0.35, 0.9), (0, 0.72)]
    with m.at(z=r * 0.92):
        m.lathe([(r * x, r * z) for x, z in shape], lambda p: mixed(dark, light, 0.5 + p.z / r * 0.6), sides=14, blend=True)
        m.tube([(0, 0, r * 0.7), (r * 0.12, 0, r * 1.25)], r * 0.07, "#5a3a20", sides=5)
        leaf = [(0.1, 0, 1), (0.45, -0.2, 1.12), (0.85, 0, 1.05), (0.45, 0.22, 1.18)]
        m.flakes([([(x * r, y * r, z * r) for x, y, z in leaf], "#4f9a34")])


def orange(m, r, color="#f58f1e"):
    with m.at(z=r):
        m.ball(r, color, sides=14)
        with m.at(z=r * 0.95):
            m.cyl(r * 0.13, r * 0.07, "#5a8a2c", sides=6)


def grapes(m, size, color="#6d3a86", seed=0):
    """A bunch that lies on the origin with its stem toward +X."""
    luck = Random(seed)
    for k in range(19):
        t, a = (k + 0.5) / 19, k * 2.4
        wide = size * 0.36 * math.sin(math.pi * min(1, 0.2 + 0.75 * t)) ** 0.8
        with m.at(size * (t - 0.5), math.cos(a) * wide, size * 0.13 + abs(math.sin(a)) * wide * 0.8):
            berry(m, size * 0.145, mixed(color, ("#ffffff", "#1c0a2c")[k % 2], luck.uniform(0, 0.22)))
    m.tube([(size * 0.4, 0, size * 0.25), (size * 0.62, 0, size * 0.42), (size * 0.72, size * 0.1, size * 0.45)], size * 0.03, "#6a7a34")


def strawberry(m, r, color="#d92c34"):
    """Lies on its side, its leaves toward +X."""
    shape = [(0, -0.32), (0.4, -0.3), (0.8, -0.05), (0.82, 0.35), (0.42, 1.05), (0, 1.3)]
    with m.at(z=r * 0.8, lean=-105):
        m.lathe([(r * x, r * z) for x, z in shape], color, sides=12)
        for k in range(12):
            a, t = k * 2.4, (k % 4) / 4
            with m.at(r * (0.86 - 0.42 * t) * math.cos(a), r * (0.86 - 0.42 * t) * math.sin(a), r * (0.1 + 0.85 * t)):
                m.ball(r * 0.06, "#f6d878", sides=4)
        leaves = []
        for a in (math.tau * k / 6 for k in range(6)):
            points = [
                (0, 0, -0.4),
                *((far * math.cos(b), far * math.sin(b), -0.4) for far, b in ((0.3, a - 0.5), (0.9, a), (0.3, a + 0.5))),
            ]
            leaves.append(([(x * r, y * r, z * r) for x, y, z in points[::-1]], "#4f9a34"))
        m.flakes(leaves)


def raspberry(m, r, color="#d82a56"):
    with m.at(z=r * 0.8):
        berry(m, r * 0.8, mixed(color, "#400818", 0.3))
        for k in range(13):
            up, a = 0.95 - 1.25 * (k + 0.5) / 13, k * 2.4
            flat = math.sqrt(1 - up * up)
            with m.at(r * 0.78 * flat * math.cos(a), r * 0.78 * flat * math.sin(a), r * 0.78 * up):
                m.ball(r * 0.33, mixed(color, "#ff9ab0", 0.25 * (k % 3) / 2), sides=5)


def bananas(m, size, count=4):
    """A bunch that lies on the origin, its stem toward +X, its tips up."""
    line = curve([(0.5, 0, 0.3), (0.3, 0, 0.12), (0, 0, 0.05), (-0.32, 0, 0.14), (-0.55, 0, 0.36)], 11)
    thick = (0.3, 0.42, 0.75, 0.95, 1, 1, 1, 0.92, 0.75, 0.45, 0.22)
    rings = []
    for i, (x, _, z) in enumerate(line):
        (x1, _, z1), (x2, _, z2) = line[max(0, i - 1)], line[min(10, i + 1)]
        long, r = math.hypot(x2 - x1, z2 - z1), 0.1 * thick[i]
        ux, uz = (z2 - z1) / long, (x1 - x2) / long
        turns = [math.tau * j / 7 for j in range(7)]
        rings.append([(size * (x + ux * r * math.sin(a)), size * r * math.cos(a), size * (z + uz * r * math.sin(a))) for a in turns])
    rings = [ring[::-1] for ring in rings]
    for k in range(count):
        yellow = ("#f4cf2c", "#eabf22")[k % 2]
        with m.at(size * 0.5, 0, 0, turn=(k - (count - 1) / 2) * 13), m.at(-size * 0.5):
            m.loft(
                rings, lambda p, y=yellow: "#6a5420" if abs(p.x) > size * 0.47 else mixed(y, "#fff0a0", p.z / size), blend=True, smooth=True
            )


def bowl(m, r, color, inside="", zigzag=0.0):
    """Round and deep. A `zigzag` edge is cut like that of a melon."""
    turns = [math.tau * k / 28 for k in range(28)]
    shape = ((0.4, 0), (0.75, 0.16), (0.96, 0.42), (1.0, 0.62), (0.93, 0.62), (0.7, 0.24), (0.3, 0.12))
    rings = [
        [(r * out * math.cos(a), r * out * math.sin(a), r * (z + (z > 0.6) * zigzag * (-1) ** k)) for k, a in enumerate(turns)]
        for out, z in shape
    ]
    m.loft([*rings, [(0, 0, r * 0.1)]], lambda face: (inside or color) if face.normal.z > 0.3 else color, smooth=True)


def splash(m, r, color, seed=0, thick=0.006):
    """Squashed fruit: a flat blob with drops around it."""
    luck = Random(seed)
    ring = [(r * k * math.cos(a), r * 0.8 * k * math.sin(a)) for a, k in ((math.tau * i / 14, luck.uniform(0.7, 1.15)) for i in range(14))]
    m.loft([[(x * k, y * k, z) for x, y in ring] for k, z in ((1, 0), (0.9, thick), (0.3, thick * 1.5))], color, smooth=True)
    for _ in range(3):
        a, far = luck.uniform(0, math.tau), r * luck.uniform(1.25, 1.6)
        with m.at(far * math.cos(a), far * math.sin(a)):
            m.lathe([(r * 0.14, 0), (r * 0.11, thick), (0, thick * 1.2)], color, sides=8)


def barrel(m, r, h, wood="#8a5038", inside="#4a261a"):
    """Of staves in iron hoops, open at its top, standing on the origin."""
    luck, count, rows = Random(5), 18, 8

    def out(t):
        return r * (0.84 + 0.16 * math.sin(math.pi * t))

    for k in range(count):
        a, b = math.tau * (k + 0.03) / count, math.tau * (k + 0.97) / count
        tone = mixed(wood, luck.choice(("#2a120a", "#e8a878")), luck.uniform(0.02, 0.2))
        ring = []
        for t in (i / rows for i in range(rows + 1)):
            corners = ((out(t), b), (out(t) * 0.86, b), (out(t) * 0.86, a), (out(t), a))
            ring.append([(far * math.cos(c), far * math.sin(c), h * t) for far, c in corners])

        def shade(face, tone=tone):
            x, y, _ = face.calc_center_median()
            return inside if x * face.normal.x + y * face.normal.y < -0.01 else tone

        m.loft(ring, shade)
    with m.at(z=0.03):
        m.cyl(r * 0.76, 0.02, inside, sides=18)
    for t in (0.1, 0.32, 0.68, 0.9):
        with m.at(z=h * t - 0.014):
            hoop(m, [(out(t), -0.002), (out(t) * 1.025, 0), (out(t) * 1.03, 0.028), (out(t), 0.03)], "#4c4448", sides=18)


def blender_jug(m, r, h):
    """A big teal blender: `r` wide inside its glass, which begins 0.07 up and is `h` high. The game shows what is in it."""
    m.box(r * 2.5, r * 2.5, 0.055, TEAL_DARK, bevel=0.014, top=(0.86, 0.86))
    with m.at(z=0.05):
        m.lathe([(r * 1.06, 0), (r * 1.08, 0.012), (r * 1.02, 0.02), (0, 0.02)], "#a8b4b0", sides=22)
    with m.at(0, -r * 1.2, 0.028, tilt=84):
        m.cyl(0.018, 0.012, CREAM, sides=12)
    with m.at(z=0.07):
        m.lathe([(r * 1.05, 0), (r * 1.14, h)], "#86d6c2", sides=24, material="glass", open_ends=(True, True))
        # Three blades on a short axle, one end of each bent up.
        m.cyl(r * 0.1, h * 0.3, "#8f9a9c", sides=6)
        for a in (20, 140, 260):
            with m.at(z=h * 0.3, turn=a, lean=-16):
                lying(m, [(0, -r * 0.2), (r * 0.45, -r * 0.2), (r * 0.8, r * 0.12), (0, r * 0.12)], 0.006, "#f2f6f6", 0.006)
        for s in (-1, 1):
            m.tube([(s * r * 1.07, 0, 0.01), (s * r * 1.16, 0, h)], 0.006, "#7cc4b4", sides=6)
        with m.at(z=h):
            rounded(m, r * 2.7, r * 2.7, 0.035, r * 0.6, TEAL)
            with m.at(z=0.034):
                rounded(m, r * 2.45, r * 2.45, 0.008, r * 0.5, mixed(TEAL, "#ffffff", 0.18))
                with m.at(z=0.006):
                    m.lathe([(r * 0.42, 0), (r * 0.42, 0.028), (r * 0.34, 0.034), (0, 0.034)], CREAM, sides=16)


# --- brass ---


def brass_rail(m, line, posts, h=0.2, color="#c99a34"):
    """A thick rail along a line of points (x, y, z) on the floor, with so many stout posts."""
    light, dark = mixed(color, "#fff0b0", 0.4), mixed(color, "#3a2408", 0.35)
    points = [Vector(p) for p in line]
    m.tube([p + Vector((0, 0, h)) for p in points], 0.023, color, sides=12)
    for p, way in ((points[0], -90), (points[-1], 90)):
        with m.at(p.x, p.y, p.z + h, lean=way):
            m.lathe([(0.026, -0.03), (0.03, -0.02), (0.03, 0.006), (0.022, 0.014), (0, 0.016)], light, sides=12)
    shape = [
        (0.04, 0),
        (0.04, 0.03),
        (0.032, 0.04),
        (0.032, 0.06),
        (0.021, 0.072),
        (0.021, h - 0.05),
        (0.032, h - 0.035),
        (0.032, h - 0.01),
    ]
    for t in ((k + 0.5) / posts * (len(points) - 1) for k in range(posts)):
        with m.at(*points[int(t)].lerp(points[int(t) + 1], t % 1)):
            m.lathe(shape, lambda q: mixed(dark, light, q.z / h), sides=12, blend=True)


def bulb(m, r):
    """Clear and round, hanging from its socket at the origin, with a filament that glows."""
    with m.at(z=-0.045):
        m.lathe([(r * 0.42, 0), (r * 0.48, 0.02), (r * 0.44, 0.05), (r * 0.2, 0.055)], "#a87820", sides=14)
    with m.at(z=-0.045 - r * 0.85):
        m.ball(r, "#ffeeaa", sides=14, material="glow")
        line = [(-0.3, 0.3), (-0.35, -0.2), (-0.12, -0.4), (0, 0.05), (0.12, -0.4), (0.35, -0.2), (0.3, 0.3)]
        m.tube([(x * r, -1.01 * r * math.sqrt(1 - x * x - z * z), z * r) for x, z in line], r * 0.045, "#e0a63a", material="glow")
        m.lamp(strength=0.8, reach=1.1)
