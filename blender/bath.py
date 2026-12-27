"""What stands about in a bathroom or at a hairdresser's: bottles, jars, brushes, towels, foam and woolly rugs. Everything stands on the
origin and faces -Y."""

import math
from random import Random

import furniture as f
from drawn import arc
from goods import hoop
from lib import curve
from rough import mixed, patchy
from shapes import bent, ellipse, lying, patch

WATER, WATER_LIGHT, WATER_EDGE = "#8fd6f6", "#c4eefd", "#5fb4dc"


def label(m, r, low, high, color, half=48.0):
    """Paper around the front of something round."""
    turns = [math.radians(-90 + half * (k / 3 - 1)) for k in range(7)]
    m.sheet([[(r * math.cos(a), r * math.sin(a), z) for a in turns] for z in (low, high)], color, smooth=True)


def bottle(m, color, h=0.2, lid="#3a3f58", paper="", r=0.0):
    """Round shoulders and a cap, and a label if there is a color for it."""
    r = r or h * 0.2
    dark, light = mixed(color, "#101828", 0.22), mixed(color, "#ffffff", 0.25)
    side = [(r * 0.9, 0), (r, h * 0.03), (r, h * 0.6), (r * 0.82, h * 0.7), (r * 0.45, h * 0.76), (r * 0.42, h * 0.82)]
    m.lathe(side, lambda p: mixed(dark, light, p.z / h * 1.2), sides=14, blend=True, open_ends=(False, True))
    with m.at(z=h * 0.8):
        m.lathe([(r * 0.52, 0), (r * 0.52, h * 0.17), (r * 0.44, h * 0.2), (0, h * 0.2)], lid, sides=12)
    if paper:
        label(m, r * 1.02, h * 0.14, h * 0.48, paper)


def pump(m, color, h=0.24, r=0.0, metal="#6a727a"):
    """A bottle of soap that one presses on. Its spout points to its left."""
    r = r or h * 0.2
    dark, light = mixed(color, "#100c20", 0.25), mixed(color, "#ffffff", 0.22)
    side = [(r * 0.92, 0), (r, h * 0.03), (r * 0.97, h * 0.5), (r * 0.7, h * 0.62), (r * 0.42, h * 0.66)]
    m.lathe(side, lambda p: mixed(dark, light, p.z / h * 1.3), sides=14, blend=True)
    with m.at(z=h * 0.65):
        m.lathe([(r * 0.5, 0), (r * 0.5, h * 0.07), (r * 0.17, h * 0.08), (r * 0.17, h * 0.24)], mixed(metal, "#202830", 0.3), sides=10)
    with m.at(-r * 0.22, 0, h * 0.88):
        m.box(r * 1.35, r * 0.55, h * 0.085, metal, bevel=h * 0.014)
        with m.at(-r * 0.6, 0, -h * 0.035):
            m.box(r * 0.26, r * 0.36, h * 0.07, metal)


def jar(m, color, lid, h=0.12, w=0.1):
    """Of glass with eight sides and a broad lid."""
    edge = [(w / 2 * math.cos(a), w / 2 * math.sin(a)) for a in (math.tau * (k + 0.5) / 8 for k in range(8))]
    rings = ((0.93, 0), (1, 0.05), (1, 0.62), (0.8, 0.74))
    m.loft([[(x * k, y * k, h * z) for x, y in edge] for k, z in rings], lambda p: mixed(color, "#ffffff", 0.3 * p.z / h), blend=True)
    with m.at(z=h * 0.74):
        side = [(w * 0.44, 0), (w * 0.45, h * 0.04), (w * 0.45, h * 0.2), (w * 0.4, h * 0.26), (0, h * 0.26)]
        m.lathe(side, lambda face: mixed(lid, "#ffffff", 0.18) if face.normal.z > 0.6 else lid, sides=14)
    patch(
        m,
        [(-w * 0.17, h * 0.14), (w * 0.17, h * 0.14), (w * 0.17, h * 0.5), (-w * 0.17, h * 0.5)],
        mixed(color, "#ffffff", 0.5),
        -w * 0.464,
        0.002,
    )


def squeezed(m, color, h=0.17):
    """A tube of cream that stands on its cap."""
    m.cyl(h * 0.13, h * 0.14, "#5a4a8a", sides=10)
    rows = ((0.14, 0.13, 0.13), (0.2, 0.2, 0.17), (0.6, 0.215, 0.1), (0.93, 0.225, 0.015), (1, 0.225, 0.015))
    m.loft(
        [[(x, y, h * z) for x, y in ellipse(h * a, h * b, 14)] for z, a, b in rows],
        lambda p: mixed(color, "#ffffff", p.z / h * 0.5),
        blend=True,
    )


def glass_jar(m, h=0.24):
    """With cotton in it, under a round metal lid with a knob."""
    r = h * 0.3
    m.lathe([(r, 0), (r, h * 0.05), (r * 0.9, h * 0.06)], "#dfe8ee", sides=16)
    for k in range(5):
        with m.at(r * 0.45 * math.cos(k * 2.4), r * 0.45 * math.sin(k * 2.4), h * (0.16 + 0.08 * k)):
            m.ball(r * 0.42, "#f4fbff", sides=8)
    hoop(m, [(r * 0.93, h * 0.05), (r * 0.93, h * 0.62)], "#a8e4f4", sides=16, material="glass")
    with m.at(z=h * 0.6):
        m.lathe([(r * 1.1, 0), (r * 1.14, h * 0.03), (r * 1.05, h * 0.1), (r * 0.6, h * 0.22), (0, h * 0.25)], "#d6dce4", sides=16)
        with m.at(z=h * 0.27):
            m.ball(r * 0.24, "#eef2f6", sides=10)


def sport_bottle(m, color, lid, paper="", h=0.2):
    """With a waist to hold it by, and a nozzle."""
    r = h * 0.2
    side = [(r * 0.9, 0), (r, h * 0.04), (r, h * 0.34), (r * 0.82, h * 0.42), (r * 0.82, h * 0.48), (r, h * 0.56), (r * 0.86, h * 0.7)]
    m.lathe(side, lambda p: mixed(mixed(color, "#20304a", 0.2), color, p.z / h * 1.8), sides=14, blend=True)
    with m.at(z=h * 0.69):
        m.lathe([(r * 0.96, 0), (r * 1.0, h * 0.02), (r * 0.94, h * 0.12), (r * 0.4, h * 0.16), (r * 0.34, h * 0.16)], lid, sides=14)
        with m.at(z=h * 0.16):
            m.lathe([(r * 0.3, 0), (r * 0.42, h * 0.08), (r * 0.36, h * 0.13), (0, h * 0.13)], "#f2f5f8", sides=10)
    if paper:
        label(m, r * 1.02, h * 0.07, h * 0.31, paper)


def soft_drink(m, color, band, h=0.17):
    """In a cup with a slanted band, a lid and a bent straw."""
    r = h * 0.27

    def shade(face):
        at = face.calc_center_median()
        return band if 0.25 < at.z / h + at.x / r * 0.2 < 0.5 else color

    rows = [(r * (0.72 + 0.28 * t), h * 0.74 * t) for t in (k / 6 for k in range(7))]
    m.lathe(rows, shade, sides=20, smooth=False)
    with m.at(z=h * 0.73):
        m.lathe([(r * 1.1, 0), (r * 1.12, h * 0.05), (r * 0.95, h * 0.09), (0, h * 0.09)], "#8fb4dc", sides=16)
        m.tube(bent([(0, 0, h * 0.08), (0.006, 0, h * 0.32), (r, 0, h * 0.44)], 0.01, 3), h * 0.032, "#6a7c98", sides=6)


def round_brush(m, size, handle, bristles):
    """Lies on its back, its bristles up, with its handle toward +X."""
    r = size * 0.3
    grip = [(-r, 0), (-r * 0.75, r * 0.7), (0, r), (r * 0.8, r * 0.62), (size * 0.5, r * 0.3), (size * 0.72, r * 0.36), (size * 0.76, 0)]
    round_grip = [(x, max(0, y)) for x, y, _ in curve([(x, y, 0) for x, y in grip], 25)]
    outline = [*((x, -y) for x, y in round_grip), *round_grip[-2:0:-1]]
    m.loft([[(x * k, y * k, z) for x, y in outline] for k, z in ((0.94, 0), (1, 0.008), (1, r * 0.22), (0.93, r * 0.32))], handle)
    with m.at(z=r * 0.3):
        m.lathe([(r * 0.8, 0), (r * 0.84, r * 0.5), (r * 0.76, r * 0.62), (0, r * 0.64)], bristles, sides=18)
        specks = []
        for k in range(16):
            a, far = k * 2.4, r * 0.7 * math.sqrt((k + 0.5) / 16)
            points = ellipse(r * 0.05, r * 0.05, 5, far * math.cos(a), far * math.sin(a))
            specks.append(([(x, y, r * 0.65) for x, y in points], mixed(bristles, "#201c18", 0.4)))
        m.flakes(specks)


def hand_mirror(m, size, color):
    """Lies with its glass up and its handle toward -Y."""
    r = size * 0.36
    m.lathe([(r * 0.94, 0), (r, 0.006), (r, 0.018), (r * 0.8, 0.022), (r * 0.8, 0.018), (0, 0.018)], color, sides=20)
    with m.at(z=0.0195):
        m.sheet(
            [arc(0, 0, r * 0.8 * k, r * 0.8 * k, 180, 540, 20) for k in (1, 0.5, 0.01)],
            lambda p: mixed("#9fdcee", "#eafaff", 0.5 + p.x / r * 0.6),
            blend=True,
            material="glow",
        )
    m.tube([(0, -r * 0.95, 0.011), (0, -r * 1.5, 0.011), (0, -size, 0.011)], size * 0.055, color, sides=8)


def folded_towel(m, w, d, h, color):
    """Folded over in front, with its layers seen at the sides."""
    dark = mixed(color, "#5a5048", 0.3)
    side = [
        (d / 2 * math.copysign(abs(math.cos(a)) ** 0.55, math.cos(a)), h / 2 + h / 2 * math.copysign(abs(math.sin(a)) ** 0.7, math.sin(a)))
        for a in (math.tau * (k + 0.5) / 14 for k in range(14))
    ]
    rings = [
        [(x, y * k, h / 2 + (z - h / 2) * k) for y, z in side]
        for x, k in ((-w / 2, 0.8), (-w / 2 + 0.012, 1), (w / 2 - 0.012, 1), (w / 2, 0.8))
    ]
    m.loft(rings, lambda p: mixed(dark, color, 0.35 + p.z / h), blend=True, smooth=True)
    for s in (-1, 1):  # where the cloth lies on itself
        line = [(s * (w / 2 + 0.001), y, h * (0.5 + 0.06 * math.sin(k))) for k, y in enumerate((d * 0.42, d * 0.1, -d * 0.2, -d * 0.38))]
        m.tube(line, 0.0035, dark, sides=4)
    m.tube(
        [(-w * 0.46, -d / 2 - 0.0005, h * 0.42), (0, -d / 2 - 0.0005, h * 0.36), (w * 0.46, -d / 2 - 0.0005, h * 0.44)],
        0.0035,
        dark,
        sides=4,
    )


def towels(m, count, w=0.3, d=0.22, colors=("#f6f1e2", "#ece5d2"), seed=0):
    """A pile of them, none quite straight."""
    luck = Random(seed)
    for k in range(count):
        with m.at(luck.uniform(-0.012, 0.012), luck.uniform(-0.01, 0.01), k * 0.056, turn=luck.uniform(-7, 7)):
            folded_towel(m, w * luck.uniform(0.92, 1.04), d * luck.uniform(0.95, 1.05), 0.06, colors[k % len(colors)])


def hanging_towel(m, w, long, color, band):
    """Hangs over a rail at the origin, before a wall that faces -Y."""
    rows = []
    for t in (k / 8 for k in range(9)):
        wave = 0.008 * t
        rows.append(
            [(w * (u - 0.5) * (1 - 0.06 * t), -0.022 - wave * (1 + math.sin(u * 17)), -long * t) for u in (k / 12 for k in range(13))]
        )
    m.sheet(
        rows[::-1],
        lambda p: band if 0.74 < -p.z / long < 0.88 else mixed(color, "#8a8478", 0.12 * (1 + math.sin(p.x / w * 17))),
        smooth=True,
        blend=True,
    )
    with m.at(-w / 2, 0, 0, lean=90):
        m.cyl(0.0225, w, color, sides=12)


def puddle(m, size, seed=0):
    """Water on the floor in a loose shape, with a paler middle."""
    luck = Random(seed)
    waves = [(luck.uniform(0.05, 0.13), k, luck.uniform(0, 6)) for k in (2, 3, 5)]

    def ring(k):
        return [
            (
                size * k * (1 + sum(high * math.sin(often * a + start) for high, often, start in waves)) * math.cos(a),
                size * 0.62 * k * (1 + sum(high * math.sin(often * a + start) for high, often, start in waves)) * math.sin(a),
            )
            for a in (math.tau * i / 36 for i in range(36))
        ]

    lying(m, ring(1), 0.005, WATER_EDGE)
    lying(m, ring(0.95), 0.0065, WATER)
    with m.at(size * 0.08, size * 0.05):
        lying(m, ring(0.55), 0.0078, WATER_LIGHT)


def foam(m, size, seed=0):
    """A heap of bubbles in a puddle, each with some light on it."""
    luck = Random(seed)
    puddle(m, size, seed)
    for k in range(13):
        a, far = k * 2.4 + seed, size * 0.36 * math.sqrt(k / 13)
        r = size * luck.uniform(0.11, 0.2) * (1.25 - 0.5 * k / 13)
        with m.at(far * 1.3 * math.cos(a), far * 0.75 * math.sin(a) + size * 0.08, r * 0.75 + size * 0.2 * max(0, 1 - k / 6)):
            m.ball(r, lambda p, r=r: mixed("#7cc0ec", "#ffffff", 0.45 + 0.72 * p.z / r), sides=10, blend=True, material="glow")
            with m.at(-r * 0.35, -r * 0.62, r * 0.6):
                m.ball(r * 0.2, "#ffffff", sides=6, material="glow")


def soap(m, color="#e8fbfd"):
    m.box(0.15, 0.09, 0.05, color, bevel=0.016)
    with m.at(z=0.0505):
        lying(m, ellipse(0.045, 0.02, 14), 0.0005, mixed(color, "#70b8cc", 0.3))


def shaggy_rug(m, r, colors=("#3f5a18", "#69862a", "#8fb03c"), seed=0):
    """Round, of long wool, dark at its edge and under its tufts."""
    luck = Random(seed)
    m.lathe(
        [(r * 0.95, 0), (r * 0.97, 0.018), (r * 0.8, 0.03), (0, 0.032)],
        lambda p: mixed(colors[0], colors[1], 1.3 - math.hypot(p.x, p.y) / r),
        sides=36,
        blend=True,
    )
    tufts = []
    for far, long, wide, count, tone in (
        (0.93, 0.08, 0.02, 150, 0.1),
        (0.91, 0.06, 0.019, 140, 0.45),
        (0.84, 0.06, 0.019, 130, 0.6),
        (0.76, 0.06, 0.019, 115, 0.75),
        (0.67, 0.06, 0.019, 100, 0.9),
    ):
        for k in range(count):
            a = math.tau * (k + luck.uniform(-0.3, 0.3)) / count
            lean, out = a + luck.uniform(-0.5, 0.5), long * luck.uniform(0.75, 1.25)
            x, y = far * r * math.cos(a), far * r * math.sin(a)
            z = 0.034 if tone > 0.3 else 0.02
            tip = (x + out * math.cos(lean), y + out * math.sin(lean), 0.004 if tone < 0.3 else 0.02 if tone < 0.6 else 0.036)
            side = (-math.sin(a) * wide / 2, math.cos(a) * wide / 2)
            shade = (
                mixed(colors[0], colors[1], tone * 2) if tone < 0.5 else mixed(colors[1], colors[2], tone * 2 - 1 + luck.uniform(-0.2, 0.2))
            )
            tufts.append(([(x - side[0], y - side[1], z), tip, (x + side[0], y + side[1], z)], shade))
    for k in range(330):
        a, far = k * 2.4, r * 0.66 * math.sqrt(k / 330)
        x, y, turn = far * math.cos(a), far * math.sin(a), luck.uniform(0, math.tau)
        points = [
            (x + size * math.cos(turn + b), y + size * math.sin(turn + b), z)
            for b, size, z in ((0, 0.045, 0.042), (1.9, 0.011, 0.034), (4.4, 0.011, 0.034))
        ]
        tufts.append((points, mixed(colors[1], colors[2], patchy(x, y, 0.2, seed) * 1.2 - 0.2)))
    m.flakes(tufts)


def robe(m, color, trim, long=0.62):
    """Hangs from a hook at the origin, before a wall that faces -Y, with a belt."""
    rows = []
    for t in (k / 7 for k in range(8)):
        wide, out = 0.05 + 0.09 * min(1, t * 3.2) + 0.03 * t, 0.03 + 0.03 * min(1, t * 3)
        rows.append(
            [
                (
                    wide * math.cos(a) * (1 + 0.1 * t * math.sin(5 * a)),
                    -0.045 - out * math.sin(a) * (1 + 0.18 * t * math.sin(7 * a)),
                    -0.03 - long * t,
                )
                for a in (math.pi * k / 16 for k in range(17))
            ]
        )
    m.sheet([row[::-1] for row in rows[::-1]], lambda p: mixed(color, "#8a90a0", 0.18 * (1 + math.sin(p.x * 70))), smooth=True, blend=True)
    for s in (-1, 1):
        m.tube([(s * 0.05, -0.06, -0.05), (s * 0.034, -0.096, -0.2), (0.004, -0.116, -0.34)], 0.014, trim, sides=6)
        arm = [(s * 0.08, -0.05, -0.08), (s * 0.15, -0.055, -0.22), (s * 0.158, -0.06, -0.36)]
        m.tube(arm, 0.036, mixed(color, "#8a90a0", 0.12), sides=10)
        with m.at(s * 0.158, -0.06, -0.375):
            m.lathe([(0.042, 0), (0.044, 0.05)], mixed(color, "#8a90a0", 0.3), sides=12)
        m.tube([(s * 0.006, -0.124, -0.36), (s * 0.028, -0.135, -0.48)], 0.011, trim, sides=6)
    m.tube(
        [(-0.11, -0.095, -0.355), (-0.06, -0.115, -0.36), (0, -0.124, -0.36), (0.06, -0.115, -0.36), (0.11, -0.095, -0.355)],
        0.014,
        trim,
        sides=6,
    )
    with m.at(0, -0.03, 0.0):
        m.ball(0.02, f.GOLD, sides=8)
