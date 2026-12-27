"""What one trains with: mats, dumbbells, weights and treadmills. Everything stands on the origin and faces -Y."""

import math

import furniture as f
from drawn import arc
from rough import mixed
from shapes import bent, ellipse, lying, patch
from study import rounded

MINT, MINT_DARK, MINT_LIGHT = "#81dec1", "#5f9484", "#b8f4e0"
MAT, MAT_DARK, MAT_LIGHT = "#565d8c", "#2c3068", "#8288bc"
IRON, IRON_LIGHT = "#3d4147", "#666c74"
BELT = "#46494d"
BELT_TOP = 0.112
"""How high one runs on a `treadmill`."""


def emblem(m, r, ring, back, front):
    """Our flower with its three petals in a ring, lying on the origin."""
    m.sheet([arc(0, 0, r * k, r * k, 180, 540, 28, 0.001) for k in (1, 0.84)], ring)
    lying(m, ellipse(r * 0.84, r * 0.84, 28), 0.001, back)
    for s in (-1, 1):
        lying(
            m, [(s * x * r, y * r) for x, y in ((0.06, -0.06), (0.42, 0.08), (0.62, 0.52), (0.3, 0.38), (0.16, 0.22))][::s], 0.0022, front
        )
        lying(m, [(s * x * r, y * r) for x, y in ((0.05, -0.62), (0.34, -0.5), (0.5, -0.2), (0.24, -0.3))][::s], 0.0022, front)
    lying(m, [(x * r, y * r) for x, y in ((0, 0.02), (0.15, 0.36), (0, 0.7), (-0.15, 0.36))], 0.0022, front)
    lying(m, [(-0.035 * r, -0.66 * r), (0.035 * r, -0.66 * r), (0.035 * r, 0.0), (-0.035 * r, 0.0)], 0.0022, front)


def exercise_mat(m, w=0.68, d=0.44):
    """Thick, on two feet, with sloping edges in mint: gives back how high its top is."""
    for s in (-1, 1):
        with m.at(s * w * 0.31):
            m.box(w * 0.24, d * 0.94, 0.03, mixed(MINT_DARK, "#1c3034", 0.35), bevel=0.006)
    ring = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    m.loft(
        [[(x * a, y * b, z) for x, y in ring] for a, b, z in ((0.98, 0.98, 0.024), (1, 1, 0.032), (1, 1, 0.05), (0.89, 0.96, 0.078))],
        lambda face: MINT_LIGHT if face.normal.z > 0.75 else mixed(MINT, MINT_DARK, 0.35) if face.normal.z > 0.2 else MINT_DARK,
    )
    with m.at(z=0.072):
        rounded(m, w * 0.83, d * 0.93, 0.016, 0.02, lambda face: MAT if face.normal.z > 0.5 else MAT_DARK)
        with m.at(z=0.0165):
            emblem(m, d * 0.29, MAT_LIGHT, MAT_DARK, MAT_LIGHT)
    return 0.089


def weight(m, r, thick, color, light):
    """One round disc, from the origin up."""
    m.lathe(
        [
            (r * 0.9, 0),
            (r, thick * 0.14),
            (r, thick * 0.86),
            (r * 0.93, thick),
            (r * 0.6, thick),
            (r * 0.55, thick * 0.84),
            (0, thick * 0.84),
        ],
        lambda face: light if face.normal.z > 0.6 or (abs(face.normal.z) < 0.2 and face.normal.y < -0.3) else color,
        sides=24,
        smooth=False,
    )


def barbell(m, long, r, color=IRON, light=IRON_LIGHT, pairs=2):
    """Lies on the floor along X, with so many discs at either end, the larger ones inside."""
    with m.at(z=r):
        with m.at(-long / 2, lean=90):
            m.cyl(r * 0.13, long, "#8b939c", sides=12, smooth=True)
        for s in (-1, 1):
            with m.at(s * long / 2, lean=90 * s):
                m.cyl(r * 0.22, r * 0.12, "#a5adb5", sides=12)
                for k in range(pairs):
                    size, thick = r * (1 if k == pairs - 1 else 0.7), r * 0.42
                    with m.at(z=-(k + 1) * thick * 1.06):
                        weight(m, size, thick, color, light)


def dumbbell(m, size, color="#8f2434", light="#bf4650"):
    barbell(m, size, size * 0.23, color, light, pairs=1)


def treadmill(m):
    """The belt runs toward -Y, where one steps up. At its far end are the controls, and on its left is a wheel under a round cover. The
    game draws the bars of the belt and what is on the screen."""
    for x in (-0.23, 0.23):
        with m.at(x, -0.03, 0.022):
            m.box(0.1, 0.98, 0.078, lambda face: MINT if face.normal.z > 0.5 else MINT_DARK, bevel=0.012)
            with m.at(0, 0, 0.0785):
                f.flat(m, 0.045, 0.9, MINT_LIGHT)
        for y in (-0.42, 0.36):
            with m.at(x, y):
                m.box(0.075, 0.075, 0.03, "#a4663c", bevel=0.006)
    ends = [(-0.5 - 0.032 * math.sin(a), 0.07 + 0.032 * math.cos(a)) for a in (math.pi * k / 6 for k in range(7))]
    f.strip(m, 0.37, [(0.44, 0.102), *ends, (0.44, 0.038)], lambda face: BELT if face.normal.z > 0.5 else "#33363a")
    # The wheel.
    with m.at(-0.31, -0.06, 0.03):
        m.box(0.16, 0.3, 0.075, MINT_DARK)
    with m.at(-0.42, -0.06, 0.025, tilt=5, lean=-4):
        m.lathe(
            [(0.18, 0), (0.2, 0.02), (0.2, 0.085), (0.186, 0.108), (0, 0.11)],
            lambda face: MINT if face.normal.z > 0.4 else MINT_DARK,
            sides=30,
            smooth=False,
        )
        with m.at(z=0.1105, turn=-12):
            emblem(m, 0.14, "#ffffff", "#24485a", MINT_LIGHT)
    with m.at(-0.47, -0.16):
        m.box(0.07, 0.07, 0.03, "#a4663c", bevel=0.006)
    # The controls, on two posts, with a bar to hold on to.
    steel, pale = "#6d747c", "#99a1a9"
    for s in (-1, 1):
        m.tube([(s * 0.21, 0.36, 0.06), (s * 0.205, 0.365, 0.485)], 0.03, steel, sides=12)
    m.tube(bent([(0.24, 0.35, 0.5), (0.24, 0.27, 0.56), (0.285, 0.05, 0.44), (0.25, -0.06, 0.09)], 0.09, 5), 0.029, pale, sides=12)
    m.tube(bent([(-0.24, 0.35, 0.5), (-0.24, 0.27, 0.56), (-0.27, 0.12, 0.47), (-0.24, 0.1, 0.4)], 0.05, 4), 0.025, pale, sides=12)
    with m.at(0, 0.3, 0.45, tilt=-36):
        half, high = 0.3, 0.27
        top = [(half * math.cos(a) * 0.97, high * 0.68 + high * 0.32 * math.sin(a)) for a in (math.pi * k / 14 for k in range(15))]
        outline = [(-half * 0.93, 0), (half * 0.93, 0), (half, 0.03), *top, (-half, 0.03)]
        cz = high / 2
        rounds = ((0.96, 0.1), (1, 0.08), (1, 0.012), (0.965, 0))
        m.loft(
            [[(x * k, y, cz + (z - cz) * k) for x, z in outline] for k, y in rounds],
            lambda face: MINT if face.normal.y < -0.5 or face.normal.z > 0.4 else MINT_DARK,
        )
        inner = [(x * 0.86, cz + 0.012 + (z - cz) * 0.74) for x, z in outline]
        patch(m, inner, "#e6faf3", thick=0.006)
        with m.at(0, -0.006):
            patch(m, [(-0.085, 0.125), (0.085, 0.125), (0.085, 0.205), (-0.085, 0.205)], "#2c4a48", thick=0.006)
            patch(m, [(-0.075, 0.133), (0.075, 0.133), (0.075, 0.197), (-0.075, 0.197)], "#3f7a6c", y=-0.005, thick=0.002, material="glow")
            with m.at(0, -0.0085, 0.165):
                m.moving("waveTeal", 0.14)
            blue, grey, red = "#2f62b4", "#5f8a80", "#c8323a"
            buttons = [(-0.2, 0.12, blue), (-0.16, 0.155, blue), (-0.205, 0.17, blue), (-0.155, 0.2, blue), (0.19, 0.185, "#3fd45a")]
            buttons += [(-0.095 + 0.056 * k, 0.082, grey if k < 3 else red) for k in range(5)]
            for x, z, color in buttons:
                with m.at(x, 0, z), m.at(tilt=90):
                    m.lathe([(0.0195, 0), (0.0195, 0.006), (0.014, 0.011), (0, 0.012)], color, sides=12)


def punch_bag(m, high, r=0.18, long=0.62):
    """Hangs from a chain, so high up over the origin where that begins."""
    blue, dark, light = "#2f6e9a", "#1c4460", "#5a9cc4"
    low = high - long - 0.56
    with m.at(z=low):
        side = [
            (r * 0.72, 0),
            (r * 0.95, 0.03),
            (r, 0.1),
            (r * 1.02, long * 0.5),
            (r, long * 0.9),
            (r * 0.93, long * 0.97),
            (r * 0.6, long),
            (0, long),
        ]
        m.lathe(side, lambda p: mixed(dark, blue, 0.35 + p.z / long - 0.5 * p.y / r), sides=22, blend=True)
        for z in (0.16, long * 0.84):
            with m.at(z=z):
                m.lathe([(r * 1.02, 0), (r * 1.045, 0.006), (r * 1.045, 0.034), (r * 1.02, 0.04)], light, sides=22)
        for k in range(3):
            a = math.radians(-90 + 120 * k)
            m.tube([(r * 0.8 * math.cos(a), r * 0.8 * math.sin(a), long * 0.98), (0, 0, long + 0.13)], 0.008, IRON_LIGHT, sides=6)
    start = low + long + 0.12
    count = round((high - start) / 0.052)
    for k in range(count):
        with m.at(0, 0, start + (k + 0.5) * (high - start) / count, turn=35 + 90 * (k % 2)):
            link = [(0.019 * math.cos(a), 0, 0.034 * math.sin(a)) for a in (math.tau * i / 10 for i in range(11))]
            m.tube(link, 0.0085, ("#9aa2aa", "#7b838b")[k % 2], sides=6)
