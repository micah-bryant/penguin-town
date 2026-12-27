"""Old toys, finds from far away and what else ends up in an attic, each standing on the origin and facing -Y."""

import itertools
import math
from random import Random

import furniture as f
import plants
from drawn import arc, beam, dot, grained
from lib import curve
from mathutils import Vector
from rough import lamp_shade, mixed

CARDBOARD = ("#8a744c", "#7a6542", "#96805a")
WORN = "#a9a5a4"
"""Old, grey cardboard."""
STONE, STONE_DARK = "#8b8893", "#64616d"
MANE = ("#2c4a3c", "#5f8a6a")


def tapered(m, line, color, sides=10, count=0, squash=1.0, **kw):
    """Something round that bends along a smooth curve through points (x, y, z, radius)."""
    points = [Vector(p) for p in curve(line, count or 3 * len(line) - 2)]
    along = (points[1] - points[0]).xyz.normalized()
    frame, rings = along.to_track_quat("Z", "Y").to_matrix(), []
    for k, p in enumerate(points):
        before, along = along, (points[min(k + 1, len(points) - 1)] - points[max(k - 1, 0)]).xyz.normalized()
        frame = before.rotation_difference(along).to_matrix() @ frame
        turns = [math.tau * i / sides for i in range(sides)]
        rings.append([p.xyz + frame @ Vector((p.w * math.cos(a), p.w * squash * math.sin(a), 0)) for a in turns])
    m.loft(rings, color, smooth=True, **kw)


def stitches(m, line, color, size=0.012):
    """Short threads across a seam along points, which face away from the origin."""
    m.tube(line, size * 0.22, color, sides=4)
    for k, p in enumerate(line[1:-1:2]):
        a, b = Vector(line[2 * k]), Vector(line[2 * k + 2])
        side = (b - a).cross(Vector(p)).normalized() * size
        m.tube([tuple(Vector(p) - side), tuple(Vector(p) + side)], size * 0.28, color, sides=4)


# --- toys ---


def octopus(m, color="#5b3a86"):
    """A huge plush one that has sunk to one side, with stitched seams, a patch and arms that curl. About 1.1 wide and 0.62 high."""
    dark, light, thread = mixed(color, "#180a28", 0.45), mixed(color, "#b89ae0", 0.28), mixed(color, "#120820", 0.7)
    cloth = lambda at: mixed(dark, light, 0.25 + at.z * 1.15 - 0.25 * at.y)  # noqa: E731
    for a, far, curl in ((-82, 0.6, 1), (-48, 0.62, -1), (-12, 0.6, 1), (90, 0.45, 1), (-120, 0.52, -1), (-155, 0.46, 1)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        line = [
            (0.14 * c, 0.14 * s, 0.13, 0.1),
            (0.32 * c, 0.32 * s, 0.09, 0.09),
            (far * 0.8 * c, far * 0.8 * s, 0.07, 0.07),
            (far * c - curl * 0.09 * s, far * s + curl * 0.09 * c, 0.055, 0.05),
            (far * 0.86 * c - curl * 0.17 * s, far * 0.86 * s + curl * 0.17 * c, 0.05, 0.03),
            (far * 0.76 * c - curl * 0.12 * s, far * 0.76 * s + curl * 0.12 * c, 0.05, 0.012),
        ]
        tapered(m, line, cloth, sides=8 if a == 90 else 10, blend=True)  # that one is behind it
        for j, share in enumerate((0.4, 0.52, 0.64)):  # pale suckers along the side that is seen
            with m.at(far * share * 1.1 * c, far * share * 1.1 * s - 0.05 + 0.01 * j, 0.115 - 0.012 * j, tilt=52):
                m.lathe([(0.018 - 0.002 * j, 0), (0.013, 0.012), (0, 0.008)], light, sides=8)
    with m.at(0.0, 0.03, 0.3, lean=-8):
        m.ball(0.29, cloth, scale=(1, 0.95, 1.08), sides=22, blend=True)
        for a in (-125, -60, 10):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            line = [
                (0.293 * math.cos(t) * c, 0.279 * math.cos(t) * s, 0.316 * math.sin(t))
                for t in (math.pi * k / 26 - 0.35 for k in range(17))
            ]
            stitches(m, line, thread)
        with m.at(0.02, 0, 0.3):  # where it was sewn up
            m.lathe([(0.03, 0), (0.045, 0.03), (0.032, 0.055), (0, 0.06)], dark, sides=12)
        for s, size in ((-1, 0.05), (1, 0.042)):  # odd buttons for eyes
            a = math.radians(-90 + s * 19)
            with m.at(0.288 * math.cos(a), 0.274 * math.sin(a), 0.05, turn=math.degrees(a) + 90, tilt=80):
                m.lathe([(size, 0), (size * 1.05, 0.01), (size * 0.75, 0.018), (size * 0.6, 0.012), (0, 0.012)], "#1d1a26", sides=16)
                for turn in (45, 135):
                    with m.at(z=0.012, turn=turn):
                        m.box(size * 0.6, 0.007, 0.006, "#d8d2e6")
        with m.at(0.22, -0.135, 0.13, turn=52, tilt=-24):
            m.box(0.1, 0.012, 0.09, "#8a6a3e", bevel=0.004)
            for x in (-0.045, 0.045):
                for z in (0.02, 0.045, 0.07):
                    with m.at(x, -0.007, z):
                        m.box(0.018, 0.004, 0.004, "#e8d8b0")


ROCKER = 0.8
"""The radius of the runners of a rocking horse, which roll on the floor: HORSE in src/sim/rockingHorse.ts."""


def rocking_horse(m):
    """Of grey wood, facing -Y, with a mane of wool, a cloth for a saddle and a bar to hold on to. Its seat is 0.47 high."""
    coat = lambda at: mixed(STONE_DARK, "#a5a3ad", 0.15 + 1.5 * at.z)  # noqa: E731
    for s in (-1, 1):
        turns = [0.6 * (k / 14 * 2 - 1) for k in range(15)]
        for low, high, wide, color in ((0.0, 0.034, 0.02, STONE_DARK), (0.034, 0.044, 0.024, "#9b98a3")):
            m.loft(
                [
                    [
                        (s * 0.14 + x, (ROCKER - z) * math.sin(a), ROCKER - (ROCKER - z) * math.cos(a))
                        for x, z in ((-wide, low), (-wide, high), (wide, high), (wide, low))
                    ]
                    for a in turns
                ],
                color,
            )
        for y in (-0.2, 0.2):  # its legs, with hooves
            foot = ROCKER - math.sqrt((ROCKER - 0.04) ** 2 - (y * 1.35) ** 2)
            tapered(
                m, [(s * 0.14, y * 1.35, foot, 0.028), (s * 0.12, y * 1.1, 0.2, 0.03), (s * 0.06, y * 0.85, 0.36, 0.06)], coat, blend=True
            )
            with m.at(s * 0.14, y * 1.35, foot - 0.006):
                m.cyl(0.04, 0.045, "#4a4752", top=0.032, sides=12)
    for y in (-0.33, 0.33):  # rungs between the runners
        z = ROCKER - math.sqrt((ROCKER - 0.03) ** 2 - y**2)
        m.tube([(-0.15, y, z), (0.15, y, z)], 0.017, STONE_DARK, sides=8)
    body = (
        (0.29, 0.05, 0.39),
        (0.26, 0.095, 0.385),
        (0.16, 0.115, 0.37),
        (0, 0.105, 0.36),
        (-0.15, 0.115, 0.37),
        (-0.25, 0.09, 0.39),
        (-0.29, 0.04, 0.4),
    )
    turns = [math.tau * k / 16 for k in range(16)]
    m.loft([[(r * math.cos(a), y, z + r * math.sin(a)) for a in turns] for y, r, z in body], coat, smooth=True, blend=True)
    tapered(m, [(0, -0.2, 0.38, 0.1), (0, -0.28, 0.5, 0.078), (0, -0.33, 0.62, 0.062), (0, -0.35, 0.69, 0.055)], coat, 14, blend=True)
    tapered(
        m,
        [(0, -0.3, 0.71, 0.05), (0, -0.36, 0.7, 0.068), (0, -0.43, 0.65, 0.055), (0, -0.5, 0.6, 0.048), (0, -0.525, 0.585, 0.03)],
        coat,
        14,
        blend=True,
    )
    m.tube([(0.0, -0.5, 0.632), (0.04, -0.495, 0.61), (0.05, -0.49, 0.58), (0.03, -0.49, 0.555)], 0.006, STONE_DARK, sides=5)
    for s in (-1, 1):
        with m.at(s * 0.035, -0.335, 0.755, lean=s * 14, tilt=12):
            m.lathe([(0.02, 0), (0.024, 0.02), (0, 0.065)], coat, sides=8, squash=0.6, blend=True)
        with m.at(s * 0.058, -0.385, 0.685, turn=s * 90 - 20 * s):
            m.ball(0.02, "#f4f0e8", scale=(1, 0.4, 1), sides=10)
            with m.at(0, -0.006):
                m.ball(0.011, "#1b1820", scale=(1, 0.5, 1.1), sides=8)
        m.tube(
            [(s * 0.052, -0.47, 0.645), (s * 0.066, -0.42, 0.655), (s * 0.068, -0.34, 0.62), (s * 0.1, -0.24, 0.53)],
            0.007,
            "#7a4a2c",
            sides=5,
        )
    m.tube([(-0.16, -0.245, 0.56), (0.16, -0.245, 0.56)], 0.016, "#a9804e", sides=10)  # the bar
    for s in (-1, 1):
        with m.at(s * 0.16, -0.245, 0.56):
            m.ball(0.024, "#8a6238", sides=10)
    luck, locks = Random(4), []
    for _ in range(120):  # its mane and tail, of loose wool
        t, side = luck.random(), luck.uniform(-1, 1)
        foot = Vector((side * 0.03, -0.33 + 0.18 * t + 0.02 * luck.random(), 0.79 - 0.33 * t))
        way = Vector((side * 0.9, 0.75, 0.15 - 0.7 * abs(side))).normalized()
        locks += plants.blade(foot, way, Vector((side, 0.4, 0.8)).normalized(), luck.uniform(0.09, 0.14), MANE, luck.uniform(0.1, 1), 0.2)
    for _ in range(50):
        side = luck.uniform(-1, 1)
        foot = Vector((side * 0.018, 0.29 + 0.045 * luck.random(), 0.42 - 0.17 * luck.random()))
        way = Vector((side * 0.35, 0.35, -0.8)).normalized()
        locks += plants.blade(foot, way, Vector((side, 1, 0.2)).normalized(), luck.uniform(0.1, 0.16), MANE, luck.uniform(0.1, 1), 0.17)
    m.flakes(locks + plants.under(locks, MANE))
    # A cloth over its back, with a border and tassels.
    olive = "#86843c"
    for grow, half, color in ((0.0085, 0.15, mixed(olive, "#d9c25a", 0.55)), (0.0125, 0.127, olive)):
        rows = [
            [
                (-(0.113 + grow) * math.cos(a), y, 0.363 + (0.113 + grow) * math.sin(a))
                for a in (math.pi * (k / 12 * 1.24 - 0.12) for k in range(13))
            ]
            for y in (-half, 0, half)
        ]
        m.sheet(rows, color, smooth=True)
    for s in (-1, 1):
        for k in range(7):
            with m.at(s * 0.116, -0.141 + 0.047 * k, 0.285):
                m.cyl(0.009, 0.035, "#d9c25a", top=0.004, sides=6)


def dinosaur(m, color="#3f9a56"):
    """A toy with a long neck, facing right, 0.3 high."""
    dark, light = mixed(color, "#123a24", 0.4), mixed(color, "#d8f0a0", 0.35)
    skin = lambda at: mixed(dark, light, 0.3 + 1.8 * at.z - 1.2 * at.y)  # noqa: E731
    line = [
        (-0.25, 0.02, 0.03, 0.007),
        (-0.17, 0.01, 0.045, 0.024),
        (-0.07, 0, 0.1, 0.06),
        (0.03, 0, 0.11, 0.063),
        (0.1, 0, 0.17, 0.034),
        (0.115, 0, 0.24, 0.026),
        (0.14, 0, 0.285, 0.03),
        (0.2, 0, 0.28, 0.022),
        (0.215, 0, 0.278, 0.01),
    ]
    tapered(m, line, skin, sides=12, blend=True)
    for x, y in ((-0.075, -0.04), (-0.075, 0.04), (0.045, -0.042), (0.045, 0.042)):
        with m.at(x, y):
            m.lathe([(0.027, 0), (0.022, 0.03), (0.03, 0.09), (0, 0.11)], dark if y > 0 else color, sides=10)
    for x, z, size in (
        (-0.1, 0.13, 0.016),
        (-0.05, 0.155, 0.02),
        (0.01, 0.165, 0.018),
        (0.05, 0.15, 0.013),
        (-0.02, 0.12, 0.013),
        (0.095, 0.2, 0.011),
    ):
        with m.at(x, -0.064 + 1.6 * abs(z - 0.115), z, tilt=50):
            m.ball(size, dark, scale=(1, 1, 0.35), sides=8)
    with m.at(0.155, -0.024, 0.297):
        m.ball(0.011, "#ffffff", sides=8)
        with m.at(0.003, -0.007):
            m.ball(0.006, "#1b1820", sides=6)


def rubber_duck(m):
    yellow = "#f2c22e"
    m.lathe([(0.03, 0), (0.055, 0.02), (0.06, 0.045), (0.045, 0.07), (0, 0.075)], yellow, sides=16, squash=0.8)
    tapered(m, [(-0.04, 0, 0.05, 0.03), (-0.075, 0, 0.075, 0.008)], yellow, sides=8)
    with m.at(0.03, 0, 0.095):
        m.ball(0.036, yellow, sides=14)
        with m.at(0.038, 0, -0.004):
            m.ball(0.017, "#e87a22", scale=(1.2, 1, 0.45), sides=8)
        with m.at(0.015, -0.031, 0.01):
            m.ball(0.006, "#22202a", sides=6)


# --- finds ---


def crown(m):
    """Bent gold, with points and stones, 0.26 wide."""
    gold, dark = "#d9a72e", "#8a641a"
    n = 40
    turns = [math.tau * k / n for k in range(n)]
    tall = [0.15 if k % 8 == 0 else 0.055 + 0.03 * abs(math.cos(math.pi * k / 8)) ** 3 for k in range(n)]
    ring = lambda r, zs: [(r * math.cos(a), r * math.sin(a), z) for a, z in zip(turns, zs)]  # noqa: E731
    out = [0.1 + 0.18 * z for z in tall]
    top = [((r + 0.004) * math.cos(a), (r + 0.004) * math.sin(a), z) for r, a, z in zip(out, turns, tall)]
    inner = [((r - 0.008) * math.cos(a), (r - 0.008) * math.sin(a), z) for r, a, z in zip(out, turns, tall)]
    m.loft(
        [ring(0.098, [0] * n), ring(0.108, [0.03] * n), top, inner, ring(0.092, [0.012] * n)],
        lambda at: mixed(dark, "#f4cc58", 0.4 + 5 * at.z - 1.6 * at.y),
        blend=True,
    )
    m.lathe([(0.1, 0), (0.113, 0.006), (0.113, 0.02), (0.104, 0.026)], gold, sides=32, open_ends=(True, True))
    for k in range(0, n, 8):
        with m.at(*top[k]):
            m.ball(0.013, "#f4d878", sides=8)
        a = turns[k] + math.pi / 5
        with m.at(0.113 * math.cos(a), 0.113 * math.sin(a), 0.034):
            m.ball(0.013, ("#c22f3a", "#2f6fc2")[k // 8 % 2], sides=8)


def globe(m):
    """On a stand with a golden arm around it, 0.27 high."""
    m.lathe([(0.07, 0), (0.066, 0.014), (0.025, 0.025), (0.014, 0.05)], "#6b4324", sides=18)
    with m.at(z=0.155, lean=22):
        m.tube([(-0.115 * math.sin(a), 0, -0.115 * math.cos(a)) for a in (math.pi * k / 14 for k in range(15))], 0.007, f.GOLD, sides=6)
        lands = [
            (200, 25, 0.055),
            (225, 5, 0.045),
            (240, -18, 0.036),
            (285, 30, 0.05),
            (300, 8, 0.05),
            (320, -14, 0.03),
            (268, 52, 0.045),
            (340, 40, 0.04),
            (180, -10, 0.045),
            (262, -52, 0.04),
        ]
        ways = [
            (
                math.cos(math.radians(up)) * math.cos(math.radians(a)),
                math.cos(math.radians(up)) * math.sin(math.radians(a)),
                math.sin(math.radians(up)),
                size,
            )
            for a, up, size in lands
        ]

        def shade(face):
            at = face.calc_center_median().normalized()
            land = min(math.dist(at, way[:3]) - way[3] * 7 for way in ways)
            return "#7fae4e" if land < 0 else "#a9d4e4" if land < 0.05 else "#3f8fc0"

        m.ball(0.1, shade, sides=32)
        for s in (-1, 1):
            with m.at(z=s * 0.108):
                m.ball(0.012, f.GOLD, sides=8)


def spyglass(m):
    """Lying along X, with brass rings and a dark lens toward the right."""
    with m.at(-0.13, 0, 0.055, lean=84):
        for r, low, high, color in ((0.024, 0, 0.09, "#3a3844"), (0.032, 0.085, 0.17, "#4a4856"), (0.042, 0.165, 0.25, "#3a3844")):
            with m.at(z=low):
                m.cyl(r, high - low, color, sides=18)
                m.lathe([(r, 0), (r + 0.005, 0.003), (r + 0.005, 0.014), (r, 0.018)], f.GOLD, sides=18, open_ends=(True, True))
        with m.at(z=0.245):
            m.lathe(
                [(0.042, 0), (0.05, 0.004), (0.05, 0.02), (0.042, 0.024), (0.038, 0.01), (0, 0.012)],
                lambda face: "#7fc4e8" if face.calc_center_median().xy.length < 0.03 else f.GOLD,
                sides=18,
            )


def spiky_shell(m):
    """Yellow, full of blunt spikes."""
    turn = math.pi * (3 - math.sqrt(5))
    with m.at(z=0.105):
        m.ball(0.085, "#d9a81e", sides=16)
        for k in range(46):
            up = 1 - 1.75 * (k + 0.5) / 46
            flat = math.sqrt(max(0, 1 - up * up))
            way = Vector((flat * math.cos(k * turn), flat * math.sin(k * turn), up))
            tapered(
                m, [(*(way * 0.07), 0.021), (*(way * 0.1), 0.017), (*(way * 0.128), 0.007)], ("#f4cc2e", "#e8b81e")[k % 2], sides=5, count=3
            )


def stone_owl(m):
    """Carved, 0.24 high."""
    m.box(0.15, 0.13, 0.03, STONE_DARK, bevel=0.006)
    with m.at(z=0.03):
        m.lathe(
            [(0.055, 0), (0.075, 0.05), (0.07, 0.1), (0.055, 0.13), (0.062, 0.16), (0.05, 0.195), (0, 0.205)], STONE, sides=18, squash=0.85
        )
        for s in (-1, 1):
            with m.at(s * 0.036, 0, 0.18, lean=s * 18):
                m.lathe([(0.018, 0), (0, 0.045)], STONE, sides=6)
            with m.at(s * 0.024, -0.048, 0.155, tilt=84):
                m.lathe([(0.023, 0), (0.021, 0.008), (0.014, 0.005), (0.008, 0.01), (0, 0.011)], mixed(STONE, "#ffffff", 0.18), sides=14)
            with m.at(s * 0.066, -0.004, 0.02, lean=s * 7):
                m.lathe([(0.012, 0), (0.024, 0.05), (0.018, 0.1), (0, 0.115)], STONE_DARK, sides=8, squash=1.6)
        with m.at(0, -0.06, 0.135, tilt=20):
            m.lathe([(0.0, -0.02), (0.012, 0.005), (0, 0.015)], STONE_DARK, sides=6)


def stone_fish(m):
    """A big carved one that stands on its tail, 0.4 high."""
    m.box(0.26, 0.2, 0.05, STONE_DARK, bevel=0.012)
    coat = lambda at: mixed(STONE_DARK, "#b3b0ba", 0.3 + 1.3 * at.z - 1.2 * at.y)  # noqa: E731
    tapered(
        m,
        [
            (0.02, 0, 0.05, 0.05),
            (0.03, 0, 0.12, 0.045),
            (0, 0, 0.22, 0.095),
            (-0.02, 0, 0.32, 0.09),
            (-0.01, -0.02, 0.4, 0.045),
            (-0.01, -0.03, 0.42, 0.02),
        ],
        coat,
        sides=18,
        blend=True,
        squash=0.8,
    )
    for s in (-1, 1):
        with m.at(s * 0.06 + 0.02, 0, 0.05, lean=s * 52):
            m.lathe([(0.02, 0), (0.045, 0.06), (0.03, 0.11), (0, 0.12)], STONE, sides=10, squash=0.45)
        with m.at(s * 0.08, 0, 0.24, lean=s * 48):
            m.lathe([(0.02, 0), (0.035, 0.05), (0, 0.1)], STONE, sides=8, squash=0.4)
        with m.at(s * 0.05 - 0.01, -0.062, 0.345, tilt=72, turn=s * 22):
            m.lathe([(0.02, 0), (0.018, 0.008), (0.009, 0.004), (0, 0.006)], "#c5c2cc", sides=12)
    m.tube([(-0.035, -0.055, 0.395), (-0.01, -0.066, 0.388), (0.015, -0.055, 0.395)], 0.006, "#4a4752", sides=5)
    for k in range(7):  # scales
        x, z = (-0.045 + 0.045 * (k % 3), 0.2 + 0.05 * (k // 3))
        m.tube(arc_up(x, -0.093 + 6 * x * x + abs(z - 0.25) * 0.3, z, 0.022), 0.004, STONE_DARK, sides=4)


def arc_up(x, y, z, r):
    """Points on a half circle that hangs down, before something that faces -Y."""
    return [(x + r * math.cos(a), y, z + r * math.sin(a)) for a in (math.pi * (1 + k / 6) for k in range(7))]


def fossil(m):
    """A slab of stone with the print of a foot with three toes, leaning back, 0.34 high."""
    edge = [
        (
            0.13 * (1 + 0.1 * math.sin(3 * a + 1) + 0.05 * math.sin(7 * a)) * math.cos(a),
            0.17 + 0.17 * (1 + 0.06 * math.sin(4 * a)) * math.sin(a),
        )
        for a in (math.tau * k / 26 for k in range(26))
    ]
    with m.at(tilt=-17):
        x, z = 0, 0.17
        rounds = ((1, 0.05), (1.02, 0.02), (1, -0.012), (0.93, -0.026), (0.88, -0.022), (0.85, -0.01))  # with a rim before the print
        m.loft([[(x + (px - x) * k, y, z + (pz - z) * k) for px, pz in edge] for k, y in rounds], STONE, open_ends=(True, False))
        toes = (
            [(-0.03, 0.08), (0.03, 0.08), (0.045, 0.13), (0.0, 0.16), (-0.045, 0.13)],
            [(-0.045, 0.14), (-0.015, 0.155), (-0.055, 0.24), (-0.085, 0.225)],
            [(-0.018, 0.165), (0.018, 0.165), (0.014, 0.275), (-0.014, 0.275)],
            [(0.015, 0.155), (0.045, 0.14), (0.085, 0.225), (0.055, 0.24)],
        )
        for toe in toes:
            cx, cz = (sum(p[i] for p in toe) / len(toe) for i in (0, 1))
            m.loft(
                [
                    [(cx + (px - cx) * k, y, cz + (pz - cz) * k) for px, pz in toe]
                    for k, y in ((1.22, -0.0095), (1.12, -0.017), (0.95, -0.011))
                ],
                lambda at: mixed("#3f3c48", "#a9a6b2", (at.y + 0.011) * -170),
                open_ends=(True, False),
                blend=True,
            )


def tusk(m):
    """A great tooth with a notched edge, 0.32 high."""
    ivory = lambda at: mixed("#b5ab92", "#f4eedd", 0.3 + 2.2 * at.z)  # noqa: E731
    tapered(
        m,
        [(0, 0, 0, 0.055), (-0.005, 0, 0.1, 0.05), (0.01, 0, 0.21, 0.032), (0.045, 0, 0.32, 0.004)],
        ivory,
        sides=12,
        squash=0.6,
        blend=True,
    )
    for k in range(7):
        with m.at(0.03 - 0.002 * k + 0.0005 * k * k, 0, 0.03 + 0.033 * k, lean=75):
            m.lathe([(0.012, -0.008), (0, 0.012)], "#efe6cf", sides=5, squash=0.6)


def helmet(m, color="#2c3038"):
    """Round and dark, with a visor and light on it."""
    m.lathe([(0.085, 0), (0.098, 0.03), (0.098, 0.07), (0.075, 0.12), (0.035, 0.143), (0, 0.147)], color, sides=22)
    m.lathe([(0.085, 0), (0.102, 0.004), (0.102, 0.018), (0.095, 0.022)], "#8b93a0", sides=22, open_ends=(True, True))
    turns = [math.radians(-150 + 10 * k) for k in range(13)]
    m.sheet(
        [[(0.103 * math.cos(a) * k, 0.103 * math.sin(a) * k, z) for a in turns] for z, k in ((0.03, 1), (0.055, 1.03), (0.08, 0.96))],
        lambda at: mixed("#5f7f9a", "#e8f4fb", 0.5 + 9 * at.x),
        blend=True,
    )
    with m.at(-0.035, -0.055, 0.118, tilt=48, lean=-20):
        m.ball(0.018, "#8f98a6", scale=(1.5, 0.7, 0.25), sides=8)


def potion(m, color, kind=0):
    """A flask with a cork, half full: 0 is round, 1 tall and 2 a cone."""
    glass = mixed(color, "#e4f4f4", 0.62)
    side = (
        [(0.022, 0), (0.05, 0.02), (0.056, 0.045), (0.045, 0.075), (0.017, 0.095), (0.015, 0.125), (0.021, 0.13), (0.016, 0.134)],
        [(0.03, 0), (0.034, 0.01), (0.034, 0.1), (0.016, 0.125), (0.015, 0.16), (0.021, 0.165), (0.016, 0.17)],
        [(0.058, 0), (0.06, 0.008), (0.02, 0.085), (0.016, 0.12), (0.022, 0.125), (0.016, 0.13)],
    )[kind]
    full = side[len(side) // 2 - 1][1]
    m.lathe(side, lambda face: color if face.calc_center_median().z < full * 0.8 else glass, sides=18)
    with m.at(z=side[-1][1] - 0.008):
        m.cyl(0.013, 0.028, "#a9804e", top=0.016, sides=10)
    with m.at(-side[2][0] * 0.55, -side[2][0] * 0.78, side[2][1]):
        m.ball(0.009, "#ffffff", scale=(0.6, 0.5, 1.6), sides=6)


def hourglass(m):
    for z in (0, 0.125):
        with m.at(z=z):
            m.cyl(0.042, 0.014, "#6b4324", sides=16)
    for a in (30, 150, 270):
        with m.at(0.034 * math.cos(math.radians(a)), 0.034 * math.sin(math.radians(a)), 0.012):
            m.cyl(0.0045, 0.115, "#8a5a34", sides=6)
    m.lathe(
        [(0.027, 0.014), (0.029, 0.035), (0.005, 0.068), (0.029, 0.1), (0.027, 0.125)],
        lambda face: "#e2c078" if face.calc_center_median().z < 0.05 or 0.07 < face.calc_center_median().z < 0.09 else "#dcecee",
        sides=14,
    )


def glowing_book(m, color="#2f7d5b"):
    """Leaning back against a wall, with signs that nobody can read, in a faint light of its own."""
    with m.at(tilt=-12, lean=9):
        with m.at(0, 0.02):
            m.box(0.17, 0.045, 0.235, "#e4dcc0")
        for y, deep in ((-0.008, 0.012), (0.045, 0.01)):
            with m.at(0, y):
                m.box(0.185, deep, 0.25, color, bevel=0.004)
        with m.at(0, -0.0147, 0.012):
            m.box(0.16, 0.002, 0.226, mixed(color, "#8fe8a8", 0.25))
        for k in range(4):
            line = [
                (-0.055 + 0.011 * i, -0.0165, 0.2 - 0.045 * k + 0.009 * math.sin(i * (1.7 + k * 0.6) + k)) for i in range(9 - k % 2 * 2)
            ]
            m.tube(line, 0.0035, "#c8ffd0", sides=4, material="glow")
        m.lamp(0, -0.12, 0.12, "#7dffb0", strength=0.9, reach=0.42)


# --- boxes and other clutter ---


def carton(m, w, d, h, color=CARDBOARD[0], seed=0, is_open=False):
    """A cardboard box with tape over its seam and a bent corner or two; an open one has its flaps out."""
    dark, light = mixed(color, "#2c1f10", 0.35), mixed(color, "#ffe8b8", 0.16)
    shade = lambda at: mixed(dark, light, 0.45 + 0.9 * at.z / h * 0.5 + 0.12 * math.sin(at.x * 21 + seed) * math.sin(at.z * 17))  # noqa: E731
    if is_open:
        for s in (-1, 1):
            with m.at(s * (w / 2 - 0.006)):
                m.box(0.012, d, h, color)
            with m.at(0, s * (d / 2 - 0.006)):
                m.box(w, 0.012, h, color)
            with m.at(s * w / 2, 0, h, lean=s * 62):
                m.box(0.01, d * 0.94, w * 0.45, light)
            with m.at(0, s * d / 2, h, tilt=-s * 55):
                m.box(w * 0.94, 0.01, d * 0.42, mixed(color, light, 0.5))
        m.box(w - 0.02, d - 0.02, 0.012, dark)
        return
    m.box(w, d, h, color, bevel=0.008)
    m.sheet([[(x, -d / 2 - 0.0008, z) for x in (-w / 2 + 0.01, 0, w / 2 - 0.01)] for z in (0.01, h / 2, h - 0.01)], shade, blend=True)
    tape = mixed(color, "#e8dcc4", 0.5)
    m.sheet([[(x, y, h + 0.0012) for x in (-0.032, 0.032)] for y in (-d / 2, d / 2)], tape)
    m.sheet([[(x, -d / 2 - 0.0016, z) for x in (-0.032, 0.032)] for z in (h - 0.07, h)], tape)
    # This side up, in our own hand.
    with m.at(w * 0.27 * (-1) ** seed, -d / 2 - 0.0016, h * 0.3):
        for x in (-0.022, 0.022):
            m.slab(
                [
                    (x - 0.005, 0),
                    (x + 0.005, 0),
                    (x + 0.005, 0.035),
                    (x + 0.014, 0.035),
                    (x, 0.055),
                    (x - 0.014, 0.035),
                    (x - 0.005, 0.035),
                ],
                0.001,
                dark,
            )


def pizza_box(m, color=WORN, is_open=False, w=0.38):
    """Old and grey, with a slice printed on its lid. An open one has crumbs in it and its lid behind."""
    dark, light = mixed(color, "#35323c", 0.45), mixed(color, "#ffffff", 0.18)

    def lid():
        m.box(w, w, 0.02, light, bevel=0.005)
        with m.at(0.02, -0.02, 0.0208, turn=24):
            piece = [(0, -0.12), (0.095, 0.075), (0.05, 0.1), (0, 0.108), (-0.05, 0.1), (-0.095, 0.075)]
            for size, z, shade in ((1.0, 0, dark), (0.84, 0.0008, color)):
                m.flakes([(tuple((x * size, y * size, z) for x, y in piece), shade)])
            for x, y, r in ((0.0, 0.045, 0.021), (-0.032, 0.03, 0.014), (0.02, -0.02, 0.016)):
                with m.at(x, y, 0.0014):
                    m.lathe([(r, 0), (r * 0.7, 0.0006), (0, 0.0006)], dark, sides=10)

    m.box(w - 0.012, w - 0.012, 0.045, dark if is_open else color, bevel=0.004)
    if not is_open:
        with m.at(z=0.038):
            lid()
        return
    for x, y, a, b in ((-1, 0, 0.012, w), (1, 0, 0.012, w), (0, -1, w, 0.012), (0, 1, w, 0.012)):
        with m.at(x * (w / 2 - 0.006), y * (w / 2 - 0.006)):
            m.box(a, b, 0.062, color, bevel=0.002)
    luck = Random(3)
    for _ in range(16):
        with m.at(luck.uniform(-0.13, 0.13), luck.uniform(-0.13, 0.13), 0.048):
            m.ball(luck.uniform(0.005, 0.011), ("#b98a4a", "#8a4a2a", "#d9b87a")[luck.randint(0, 2)], scale=(1.3, 1, 0.6), sides=6)
    with m.at(-0.05, 0.03, 0.0465):  # a stain
        m.lathe([(0.075, 0), (0, 0.0008)], mixed(dark, "#6a4a3a", 0.4), sides=14)
    with m.at(0, w / 2, 0.055, tilt=-112 + 180), m.at(0, w / 2, 0):
        lid()


def pizza_boxes(m, count, seed=0):
    """A stack that somebody never took down."""
    luck = Random(seed)
    for k in range(count):
        with m.at(luck.uniform(-0.03, 0.03), luck.uniform(-0.03, 0.03), k * 0.059, turn=luck.uniform(-14, 14)):
            pizza_box(m, mixed(WORN, "#8a8492", 0.35 * (k % 2)))


def carpet_roll(m, long=1.0, r=0.17):
    """A red carpet rolled up along X, tied with a cloth, with golden borders and fringes at both ends."""
    red, dark, gold = "#ad4030", "#6e2620", "#d9a02e"
    bands = [
        (0, gold),
        (0.045, dark),
        (0.06, "#c8543a"),
        (0.13, dark),
        (0.145, red),
        (0.855, dark),
        (0.87, "#c8543a"),
        (0.94, dark),
        (0.955, gold),
    ]
    turns = 26
    with m.at(-long / 2, 0, r, lean=90):
        shade = lambda color: lambda at: mixed(mixed(color, "#1c0a08", 0.42), mixed(color, "#ffd090", 0.16), 0.55 - at.x / r * 0.5)  # noqa: E731
        for (low, color), (high, _) in itertools.pairwise([*bands, (1, "")]):
            m.lathe([(r, low * long), (r, high * long)], shade(color), sides=turns, blend=True, open_ends=(True, True))
        for k in range(9):  # lozenges along what is seen of it
            z = long * (0.2 + 0.075 * k)
            if abs(z / long - 0.5) < 0.09:
                continue
            for a in (150, 205, 95, 260):
                spots = [(a, z - 0.026), (a + 9, z), (a, z + 0.026), (a - 9, z)]
                m.flakes(
                    [
                        (
                            tuple(
                                ((r + 0.0025) * math.cos(math.radians(b)), (r + 0.0025) * math.sin(math.radians(b)), h) for b, h in spots
                            ),
                            ("#e0a03a", "#7a2a22")[k % 2],
                        )
                    ]
                )
        with m.at(z=0.43 * long):  # the cloth, with a knot on top
            m.lathe(
                [(r, 0), (r + 0.018, 0.015), (r + 0.012, 0.05), (r + 0.021, 0.075), (r + 0.012, 0.11), (r, 0.13)],
                "#a87868",
                sides=turns,
                open_ends=(True, True),
            )
            with m.at(-r - 0.02, -0.02, 0.065):
                m.ball(0.036, "#b98a78", sides=10)
                for s in (-1, 1):
                    tapered(
                        m,
                        [(0, 0, 0, 0.016), (-0.02, -0.03, s * 0.05, 0.026), (0.01, -0.07, s * 0.09, 0.012)],
                        "#a87868",
                        sides=8,
                        squash=0.5,
                    )
        for end, s in ((0, -1), (long, 1)):
            line = [
                ((0.026 + (r - 0.034) * k / 60) * math.cos(k * 0.36), (0.026 + (r - 0.034) * k / 60) * math.sin(k * 0.36), end + s * 0.004)
                for k in range(61)
            ]
            with m.at(z=end - (0.02 if s > 0 else -0.004)):
                m.cyl(r - 0.006, 0.016, "#4a1a18", sides=turns)
            m.tube(line, 0.012, "#a8503c", sides=5)
            luck, threads = Random(end), []
            for k in range(64):
                a, out = math.tau * k / 64, r - 0.012 * (k % 2)
                foot = Vector((out * math.cos(a), out * math.sin(a), end - s * 0.01))
                way = Vector((0.45 * math.cos(a), 0.45 * math.sin(a), s)).normalized()
                threads += plants.blade(
                    foot,
                    way,
                    Vector((math.cos(a), math.sin(a), 0)),
                    luck.uniform(0.055, 0.08),
                    ("#8a5f1a", "#f0c050"),
                    luck.uniform(0.2, 1),
                    0.28,
                )
            m.flakes(threads + plants.under(threads, ("#8a5f1a", "#f0c050")))


def sleeping_bag(m, long=0.56, r=0.105, color="#7a2430"):
    """Rolled up along X, quilted, with two straps."""
    dark = mixed(color, "#12060a", 0.5)
    with m.at(-long / 2, 0, r, lean=90):
        profile = [(r * (1 - 0.06 * (k % 2)), long * k / 14) for k in range(15)]
        m.lathe(
            [(r * 0.8, -0.012), *profile, (r * 0.8, long + 0.012)],
            lambda at: mixed(dark, mixed(color, "#ff9a90", 0.12), 0.5 - at.x / r * 0.55),
            sides=20,
            blend=True,
        )
        for end, s in ((-0.012, -1), (long + 0.012, 1)):
            line = [
                (
                    (0.015 + (r * 0.8 - 0.02) * k / 20) * math.cos(k * 0.75),
                    (0.015 + (r * 0.8 - 0.02) * k / 20) * math.sin(k * 0.75),
                    end + s * 0.002,
                )
                for k in range(21)
            ]
            m.tube(line, 0.007, dark, sides=3)
        for z in (0.24, 0.72):
            with m.at(z=z * long):
                m.lathe([(r, 0), (r + 0.008, 0.004), (r + 0.008, 0.03), (r, 0.034)], "#2a2730", sides=20, open_ends=(True, True))
                with m.at(-r - 0.006, 0, 0.004):
                    m.box(0.012, 0.045, 0.026, "#a9a6b0", bevel=0.003)


def old_barrel(m, color="#8a2f2e"):
    """Of red staves with iron hoops and a wooden lid, 0.36 high."""
    count = 16
    for k in range(count):
        a, b = math.tau * k / count + 0.012, math.tau * (k + 1) / count - 0.012
        rows = [
            [(r * math.cos(t), r * math.sin(t), z) for t in (a, (a + b) / 2, b)]
            for r, z in ((0.13, 0), (0.158, 0.1), (0.165, 0.18), (0.158, 0.26), (0.132, 0.36))
        ]
        m.sheet(rows, mixed(color, ("#3a1010", "#d9705a", "#5a1a1a")[k % 3], 0.22), smooth=True)
    m.lathe([(0.127, 0), (0.153, 0.1), (0.16, 0.18), (0.153, 0.26), (0.127, 0.355)], "#3a1414", sides=count, open_ends=(True, True))
    for r, z in ((0.147, 0.04), (0.162, 0.1), (0.162, 0.235), (0.145, 0.3)):
        with m.at(z=z):
            m.lathe([(r, 0), (r + 0.007, 0.003), (r + 0.006, 0.026), (r - 0.003, 0.03)], "#4a4652", sides=24, open_ends=(True, True))
    with m.at(z=0.35):
        m.cyl(0.13, 0.012, "#c87a64", sides=20)
        for y in (-0.06, 0, 0.06):
            with m.at(0, y, 0.0125):
                f.flat(m, 0.22 - abs(y) * 0.9, 0.004, "#5a1f1c")


def anvil(m):
    """Of dark iron on a block of wood, with a hammer that somebody forgot. 0.36 high."""
    beam(m, 0.3, 0.24, 0.13, "#6b4c30", seed=5)
    dark, light = "#3c3d49", "#6f7280"
    iron = lambda at: mixed(dark, light, 0.2 + 1.9 * max(0, at.z))  # noqa: E731
    with m.at(z=0.13):
        for low, high, a, b, top in (
            (0, 0.035, 0.27, 0.2, (0.9, 0.85)),
            (0.035, 0.12, 0.16, 0.12, (0.85, 0.9)),
            (0.12, 0.2, 0.3, 0.16, (1.08, 1.05)),
        ):
            with m.at(0.02 if low > 0.1 else 0, 0, low):
                m.box(a, b, high - low, iron, top=top, bevel=0.008, blend=True)
        with m.at(-0.13, 0, 0.165, lean=-90):
            m.lathe([(0.052, 0), (0.045, 0.07), (0.025, 0.14), (0, 0.18)], light, sides=14)
        with m.at(0.03, 0.0, 0.222, turn=28):
            m.tube([(-0.14, 0, 0), (0.05, 0, 0.005)], 0.013, "#a9804e", sides=8)
            with m.at(0.06, 0, -0.018):
                m.box(0.045, 0.12, 0.045, dark, bevel=0.007)


def old_tire(m, r=0.17, wide=0.12):
    """Lying on its side, with thick lugs."""
    side = [(r * 0.62, 0), (r * 0.95, 0), (r, wide * 0.2), (r, wide * 0.8), (r * 0.95, wide), (r * 0.62, wide), (r * 0.55, wide * 0.7)]
    m.lathe([*side, (r * 0.55, wide * 0.3), (0, wide * 0.25)], "#33303a", sides=28)
    for k in range(22):
        for row in (0, 1):
            with m.at(turn=360 * (k + row / 2) / 22), m.at(r, 0, wide * (0.1 + 0.45 * row)):
                m.box(0.022, 0.028, wide * 0.36, "#4a4654", top=(0.7, 0.8))
    with m.at(z=wide * 0.25):
        m.lathe([(r * 0.4, 0), (r * 0.36, 0.012), (r * 0.1, 0.02), (0, 0.03)], "#7d7a86", sides=18)


def draped(m, h=0.66, r=0.2, color="#8e8796", seed=0):
    """Something tall under a sheet, whose folds reach the floor."""
    dark, light = mixed(color, "#3a3442", 0.5), mixed(color, "#ffffff", 0.22)
    rings = []
    for z, wide, folds in (
        (0, 1.12, 0.16),
        (0.12, 1, 0.13),
        (0.35, 0.86, 0.08),
        (0.58, 0.74, 0.035),
        (0.66, 0.68, 0.015),
        (0.74, 0.44, 0),
        (0.86, 0.4, 0),
        (0.95, 0.27, 0),
        (1, 0.03, 0),
    ):
        ring = []
        for k in range(44):
            a = math.tau * k / 44
            out = r * wide * (1 + folds * math.sin(9 * a + seed + 0.8 * math.sin(2 * a)) + 0.04 * math.sin(2 * a + seed))
            ring.append((out * math.cos(a), out * math.sin(a) * 0.88, z * h))
        rings.append(ring)

    def shade(at):
        a = math.atan2(at.y, at.x)
        fold = math.sin(9 * a + seed + 0.8 * math.sin(2 * a)) * max(0, 1 - at.z / h / 0.66)
        return mixed(dark, light, 0.35 + 0.45 * at.z / h + 0.3 * fold)

    m.loft(rings, shade, smooth=True, blend=True)


def money_bag(m, text, size=0.24, color="#2f6b4a", ink="#e4e0cc"):
    """A full sack with a tied neck and something written on it."""
    dark, light = mixed(color, "#0c2418", 0.4), mixed(color, "#a8e0b0", 0.2)
    rings = []
    for wide, z, folds in (
        (0.7, 0, 0),
        (0.98, 0.18, 0),
        (1, 0.45, 0.01),
        (0.82, 0.85, 0.02),
        (0.5, 1.12, 0.06),
        (0.25, 1.26, 0.1),
        (0.3, 1.36, 0.14),
        (0.4, 1.5, 0.2),
        (0.1, 1.47, 0),
    ):
        rings.append(
            [
                (
                    size * wide * (1 + folds * math.sin(8 * a)) * math.cos(a),
                    size * wide * (1 + folds * math.sin(8 * a)) * math.sin(a),
                    size * z,
                )
                for a in (math.tau * k / 32 for k in range(32))
            ]
        )
    m.loft(rings, lambda at: mixed(dark, light, 0.3 + 0.55 * at.z / size - 0.5 * at.y / size * 0.5), smooth=True, blend=True)
    with m.at(z=size * 1.24):
        m.lathe(
            [(size * 0.27, 0), (size * 0.32, 0.01), (size * 0.32, 0.026), (size * 0.27, 0.036)], "#c9a24a", sides=16, open_ends=(True, True)
        )
    with m.at(-0.01, -size * 0.98, size * 0.8, tilt=-22, lean=-8):
        m.text(text, size * 0.5, ink, depth=0.014, bold=0.03)


# --- on walls and tables ---


def table_lamp(m, glass="#7fb0a4", strength=0.75, reach=1.0):
    """A bulb under a pleated shade, on a round glass foot. 0.36 high."""
    m.lathe(
        [(0.05, 0), (0.05, 0.012), (0.03, 0.02), (0.06, 0.05), (0.068, 0.085), (0.05, 0.125), (0.022, 0.15), (0.02, 0.175)],
        lambda at: mixed(mixed(glass, "#123a34", 0.35), "#d4f0e6", 0.35 - 6 * at.x - 4 * at.y),
        sides=18,
        blend=True,
    )
    with m.at(z=0.018):
        m.lathe([(0.033, 0), (0.037, 0.004), (0.033, 0.01)], f.GOLD, sides=18, open_ends=(True, True))
    with m.at(z=0.17):
        lamp_shade(m, 0.13, 0.17)
        m.lamp(z=0.05, color="#ffd08a", strength=strength, reach=reach)


def note(m, w, h, color, lean=0.0, pin="#c8403a", draw=None):
    """A sheet of paper pinned to a wall, a little askew, with one corner up. `draw` puts something on it."""
    with m.at(lean=lean):
        m.sheet(
            [
                [(-w / 2, -0.004, -h / 2), (w / 2 - 0.02, -0.004, -h / 2), (w / 2, -0.014, -h / 2 + 0.004)],
                [(-w / 2, -0.003, h / 2), (w / 2 - 0.02, -0.003, h / 2), (w / 2, -0.004, h / 2)],
            ],
            color,
        )
        if draw:
            with m.at(y=-0.0075):
                draw(m, w, h)
        with m.at(0, -0.008, h / 2 - 0.014):
            m.ball(0.009, pin, sides=6)


def ink_line(m, points, color, thick=0.004):
    """A line along points (x, z) on something that faces -Y."""
    for (x1, z1), (x2, z2) in itertools.pairwise(points):
        long = math.hypot(x2 - x1, z2 - z1) or 1
        nx, nz = -(z2 - z1) / long * thick / 2, (x2 - x1) / long * thick / 2
        m.sheet(
            [[(x1 - nx, 0, z1 - nz), (x2 - nx, 0, z2 - nz)], [(x1 + nx, 0, z1 + nz), (x2 + nx, 0, z2 + nz)]]
            if x2 >= x1
            else [[(x2 + nx, 0, z2 + nz), (x1 + nx, 0, z1 + nz)], [(x2 - nx, 0, z2 - nz), (x1 - nx, 0, z1 - nz)]],
            color,
        )


def writing(ink="#6a6a72", lines=4):
    def draw(m, w, h):
        for k in range(lines):
            z = h * (0.24 - 0.17 * k)
            ink_line(m, [(-w * 0.36 + w * 0.12 * i, z + 0.003 * math.sin(i * 2.1 + k)) for i in range(7 - k % 2)], ink, 0.005)

    return draw


def question(m, w, h):
    with m.at(z=-0.004):
        m.text("?", min(w, h) * 0.55, "#4a5a6a", depth=0.002)


def footprints(m, w, h):
    for k in range(4):
        with m.at(w * (-0.27 + 0.18 * k), 0, h * (-0.25 + 0.15 * k) + 0.016 * (-1) ** k):
            for a in (60, 90, 120):
                c, s = math.cos(math.radians(a - 25)), math.sin(math.radians(a - 25))
                ink_line(m, [(0, 0), (0.026 * c, 0.026 * s)], "#4a3a30", 0.007)


def tentacles(m, w, h):
    """Something large in the deep sea."""
    for k, x in enumerate((-0.26, -0.09, 0.09, 0.26)):
        ink_line(m, [(w * (x + 0.05 * math.sin(i * 1.1 + k)), h * (0.02 - 0.085 * i)) for i in range(6)], "#173a5c", 0.014)
    m.slab([(w * 0.27 * math.cos(a), h * (0.17 + 0.24 * math.sin(a))) for a in (math.tau * k / 14 for k in range(14))], 0.001, "#173a5c")


def strange_light(m, w, h):
    """A saucer over a wood at night."""
    m.slab([(w * -0.12, h * 0.1), (w * -0.3, h * -0.4), (w * 0.3, h * -0.4), (w * 0.12, h * 0.1)], 0.001, "#5a7a8c")
    with m.at(y=-0.0012):
        m.slab(
            [(w * 0.34 * math.cos(a), h * (0.16 + 0.09 * math.sin(a))) for a in (math.tau * k / 14 for k in range(14))], 0.0015, "#c9d4da"
        )
    with m.at(y=-0.0024):
        m.slab([(w * 0.15 * math.cos(a), h * (0.22 + 0.12 * math.sin(a))) for a in (math.pi * k / 8 for k in range(9))], 0.002, "#8fb0bf")


def fir_tree(m, w, h):
    for z, wide in ((-0.28, 0.32), (-0.08, 0.25), (0.12, 0.18)):
        m.flakes([(((-w * wide, 0, h * z), (w * wide, 0, h * z), (0, 0, h * (z + 0.28))), "#3f7a52")])


def peaks(m, w, h):
    """Mountains, on a map with a marked way."""
    for k, (x, tall, shade) in enumerate(((-0.22, 0.62, "#7a9ab0"), (0.2, 0.5, "#8fb0c2"), (0.02, 0.36, "#a9784a"))):
        with m.at(y=-0.0012 * k):
            m.flakes([(((w * (x - 0.27), 0, -h * 0.42), (w * (x + 0.27), 0, -h * 0.42), (w * x, 0, h * (tall - 0.42))), shade)])
        with m.at(y=-0.0012 * k - 0.0006):
            m.flakes(
                [
                    (
                        (
                            (w * (x - 0.08), 0, h * (tall * 0.7 - 0.42)),
                            (w * (x + 0.08), 0, h * (tall * 0.7 - 0.42)),
                            (w * x, 0, h * (tall - 0.42)),
                        ),
                        "#eef4f6",
                    )
                ]
            )


def pin_board(m, w, h, notes, wood="#5b4230"):
    """Cork in a frame of heavy boards, facing -Y and centered on the origin, with `notes` as (x, z, w, h, color, lean, drawing), and a
    red thread between some of them."""
    dark, light = mixed(wood, "#160c08", 0.4), mixed(wood, "#e0b888", 0.25)
    with m.at(0, -0.02, -h / 2):
        m.box(w, 0.04, h, "#a98d5e")
    luck = Random(len(notes))
    for _ in range(round(w * h * 110)):
        with m.at(luck.uniform(-0.48, 0.48) * w, -0.0405, luck.uniform(-0.48, 0.48) * h):
            dot(m, luck.uniform(0.004, 0.009), ("#8a6e44", "#c2a878")[luck.randint(0, 1)], corners=6)
    for s in (-1, 1):
        with m.at(0, -0.032, s * (h / 2 + 0.02) - 0.035):
            beam(m, w + 0.15, 0.065, 0.07, wood, seed=s + 2, sides=("top", "front"))
        with m.at(s * (w / 2 + 0.035), -0.034, -h / 2 - 0.05):
            beam(m, 0.07, 0.07, h + 0.1, mixed(wood, light, 0.35), seed=s + 5, sides=("front", "left", "right"))
        for z in (-1, 1):
            with m.at(s * (w / 2 + 0.035), -0.071, z * (h / 2 + 0.02)):
                dot(m, 0.01, dark)
    for k, (x, z, wide, high, color, lean, draw) in enumerate(notes):
        with m.at(x, -0.042 - 0.004 * (k % 3), z):
            note(m, wide, high, color, lean, ("#c8403a", "#3f7ac0", "#e0b030")[k % 3], draw)
    for a, b in itertools.pairwise(notes[:4]):
        ends = [(p[0], -0.062, p[1] + p[3] / 2 - 0.014) for p in (a, b)]
        middle = tuple((p + q) / 2 - (0.012 if i == 2 else 0) for i, (p, q) in enumerate(zip(*ends)))
        m.tube([ends[0], middle, ends[1]], 0.0025, "#b8322e", sides=3)


def pencil(m, color="#e09a2e", long=0.15):
    """Lying along X, its point to the right."""
    with m.at(-long / 2, 0, 0.0085, lean=90):
        m.cyl(0.0085, long * 0.12, "#d9808a", sides=8)
        with m.at(z=long * 0.12):
            m.cyl(0.0092, long * 0.07, "#b9bcc4", sides=8)
        with m.at(z=long * 0.19):
            m.cyl(0.0085, long * 0.64, color, sides=6)
        with m.at(z=long * 0.83):
            m.cyl(0.0085, long * 0.13, "#ecd2a0", top=0.0026, sides=6)
        with m.at(z=long * 0.96):
            m.cyl(0.0026, long * 0.04, "#2a2830", top=0.0004, sides=6)


def soda(m, color, label, straw):
    """A can with a bent straw."""
    m.lathe(
        [(0.03, 0), (0.036, 0.008), (0.036, 0.095), (0.03, 0.106), (0.028, 0.102), (0, 0.102)],
        lambda face: label if 0.03 < face.calc_center_median().z < 0.04 else color if face.normal.z < 0.8 else "#c9ccd4",
        sides=18,
    )
    with m.at(z=0.036):
        m.lathe([(0.0365, 0), (0.0365, 0.03)], label, sides=18, open_ends=(True, True))
    m.tube([(0.004, 0, 0.09), (0.01, 0, 0.17), (0.022, 0, 0.187), (0.062, 0, 0.192)], 0.0065, straw, sides=8)


def apple(m):
    m.lathe(
        [(0.012, 0.006), (0.032, 0), (0.052, 0.022), (0.056, 0.05), (0.045, 0.078), (0.022, 0.088), (0.0, 0.074)],
        lambda at: mixed("#8a1a1c", "#ee5a3a", 0.35 - 8 * at.x + 5 * at.z),
        sides=20,
        blend=True,
    )
    m.tube([(0, 0, 0.07), (0.004, 0, 0.09), (0.013, 0, 0.105)], 0.0045, "#5a3a22", sides=6)
    leaf = plants.blade(
        Vector((0.006, 0, 0.094)), Vector((0.9, -0.2, 0.35)).normalized(), Vector((-0.3, 0, 1)), 0.05, ("#2f6a2e", "#8fc858"), 0.7
    )
    m.flakes(leaf + plants.under(leaf, ("#2f6a2e", "#8fc858")))


def treasure_map(m, w, d):
    """Lying on the origin: the sea with a white island, a star that shows north, lines, a dotted way and a cross."""
    paper, line = "#4a83b0", "#2f5f88"

    def height(x, y):
        """Its corners curl up."""
        near = max(0, abs(2 * x / w) + abs(2 * y / d) - 1.55)
        return 0.003 + 0.09 * near**2

    xs, ys = ([side * (k / 12 - 0.5) for k in range(13)] for side in (w, d))
    m.sheet(
        [[(x, y, height(x, y)) for x in xs] for y in ys],
        lambda at: mixed(paper, "#7fb4d4", 0.5 + 0.5 * math.sin(at.x * 9 + 2) * math.sin(at.y * 8 + 1)),
        blend=True,
    )
    m.sheet([[(x, y, height(x, y) - 0.0022) for x in xs[::-1]] for y in ys], "#c9b88a")
    for s in (-1, 1):  # its pale border
        m.sheet([[(x * 0.97, s * d * 0.485 + e * 0.004, height(x, s * d / 2) * 0.92 + 0.0012) for x in xs] for e in (-1, 1)], "#cfe4ee")
        m.sheet([[(s * w * 0.485 + e * 0.004, y * 0.97, height(s * w / 2, y) * 0.92 + 0.0012) for e in (-1, 1)] for y in ys], "#cfe4ee")

    def on_map(points, color, wide=0.004, z=0.0038):
        for (x1, y1), (x2, y2) in itertools.pairwise(points):
            (ax, ay), (bx, by) = sorted(((x1, y1), (x2, y2)))
            long = math.hypot(bx - ax, by - ay) or 1
            nx, ny = -(by - ay) / long * wide / 2, (bx - ax) / long * wide / 2
            m.sheet([[(ax - nx, ay - ny, z), (bx - nx, by - ny, z)], [(ax + nx, ay + ny, z), (bx + nx, by + ny, z)]], color)

    for k in (-0.25, 0.02, 0.28):
        on_map([(k * w, -d * 0.44), (k * w + 0.02, 0), (k * w, d * 0.44)], line)
        on_map([(-w * 0.44, k * d), (0, k * d + 0.012), (w * 0.44, k * d)], line)
    coast = [
        (0.13, 0.0),
        (0.09, 0.055),
        (0.1, 0.1),
        (0.03, 0.09),
        (-0.03, 0.115),
        (-0.05, 0.05),
        (-0.12, 0.04),
        (-0.09, -0.02),
        (-0.13, -0.075),
        (-0.03, -0.07),
        (0.02, -0.11),
        (0.06, -0.05),
    ]
    with m.at(w * 0.2, -d * 0.12, 0.0045):
        for size, z, color in ((1.12, 0, "#8fc4de"), (1, 0.0008, "#e8f0f2"), (0.55, 0.0016, "#c5dbe4")):
            m.flakes([(tuple((x * size, y * size, z) for x, y in coast), color)])
        for x, y in ((0.17, 0.09), (0.18, -0.06), (-0.17, 0.12)):
            with m.at(x, y):
                m.lathe([(0.016, 0), (0, 0.001)], "#e8f0f2", sides=7)
    way = curve(
        [
            (-w * 0.36, -d * 0.36, 0),
            (-w * 0.3, -d * 0.05, 0),
            (-w * 0.12, d * 0.1, 0),
            (-w * 0.02, -d * 0.12, 0),
            (w * 0.03, -d * 0.34, 0),
            (w * 0.16, -d * 0.3, 0),
            (w * 0.2, -d * 0.14, 0),
        ],
        34,
    )
    for a, b in zip(way[::2], way[1::2]):
        on_map([a[:2], b[:2]], "#a8322e", 0.011, 0.0068)
    x, y, _ = way[-1]
    for s in (-1, 1):
        on_map([(x - 0.026, y - s * 0.026), (x + 0.026, y + s * 0.026)], "#c8322a", 0.013, 0.0078)
    with m.at(-w * 0.06 + 0.02, d * 0.31, 0.005):
        for turn, long, color in ((45, 0.045, "#d9b45a"), (0, 0.075, "#8a5f1e")):
            for k in range(4):
                with m.at(turn=turn + 90 * k, z=0.0006 * (turn == 0)):
                    m.flakes(
                        [
                            (((0, 0, 0), (0.012, 0.012, 0), (0, long, 0)), color),
                            (((0, 0, 0), (0, long, 0), (-0.012, 0.012, 0)), mixed(color, "#f4dc98", 0.5)),
                        ]
                    )
        m.tube(arc(0, 0, 0.034, 0.034, 0, 360, 20, 0.001), 0.002, "#8a5f1e", sides=3)


def rough_table(m, w, d, color="#b08c58", h=f.TABLE):
    """Of thick planks on square legs, with rails between them."""
    dark = mixed(color, "#2c1a10", 0.45)
    for x, y in itertools.product((-1, 1), repeat=2):
        with m.at(x * (w / 2 - 0.07), y * (d / 2 - 0.07)):
            beam(m, 0.07, 0.07, h - 0.04, dark, seed=x + 2 * y, sides=("front", "left", "right"), lines=2)
    for y in (-1, 1):
        with m.at(0, y * (d / 2 - 0.07), h - 0.12):
            m.box(w - 0.18, 0.035, 0.07, dark, bevel=0.005)
    for x in (-1, 1):
        with m.at(x * (w / 2 - 0.07), 0, h - 0.12):
            m.box(0.035, d - 0.18, 0.07, dark, bevel=0.005)
    count = 5
    for k in range(count):
        wide = d / count
        with m.at(0.006 * math.sin(k * 2.3), -d / 2 + wide * (k + 0.5), h - 0.045):
            tone = mixed(color, ("#e8c890", "#7a5a34", "#ffffff")[k % 3], 0.13)
            m.box(w + 0.012 * math.sin(k * 4), wide - 0.005, 0.045, tone, bevel=0.006)
            with m.at(z=0.045):
                grained(m, w - 0.03, wide - 0.02, tone, k, 3, k % 2)


def tufted_stool(m, kind=None, turn=0, color="#6a4a86", legs="#5b3d28"):
    """A round purple cushion between two golden cords, with a button, on four bent legs."""
    gold = "#c9a03a"
    for a in (45, 135, 225, 315):
        with m.at(turn=a):
            m.tube([(0.02, 0, 0.07), (0.07, 0, 0.055), (0.115, 0, 0.012)], 0.016, legs, sides=8)
    high = f.SEAT
    dark, light = mixed(color, "#180a28", 0.4), mixed(color, "#d8b8f0", 0.22)
    m.lathe(
        [
            (0.1, high - 0.085),
            (0.125, high - 0.078),
            (0.132, high - 0.05),
            (0.125, high - 0.02),
            (0.1, high - 0.004),
            (0.05, high - 0.004),
            (0.018, high - 0.016),
            (0, high - 0.018),
        ],
        lambda at: mixed(dark, light, 0.25 + 5 * (at.z - high + 0.09)),
        sides=26,
        blend=True,
    )
    for z in (high - 0.076, high - 0.022):
        with m.at(z=z):
            m.lathe([(0.12, 0), (0.133, 0.004), (0.133, 0.011), (0.12, 0.015)], gold, sides=26, open_ends=(True, True))
    with m.at(z=high - 0.017):
        m.ball(0.014, gold, scale=(1, 1, 0.6), sides=10)
        for k in range(6):  # folds toward the button
            c, s = math.cos(math.tau * k / 6), math.sin(math.tau * k / 6)
            m.tube([(0.02 * c, 0.02 * s, 0.002), (0.05 * c, 0.05 * s, 0.0125), (0.085 * c, 0.085 * s, 0.0125)], 0.0025, dark, sides=4)
    if kind:
        m.spot(kind, z=high, turn=turn)


def tassels(m, w, h, color="#d9a03a"):
    """At the corners of a square cushion so wide."""
    for x, y in itertools.product((-1, 1), repeat=2):
        with m.at(x * w * 0.54, y * w * 0.54, h * 0.46, turn=math.degrees(math.atan2(y, x)), lean=112):
            m.ball(0.014, color, sides=6)
            m.lathe([(0.009, 0), (0.017, 0.03), (0.02, 0.058), (0, 0.05)], color, sides=6)


def beanbag(m, r, h, color, seed=0):
    """A soft bag with a hollow where one sits, `h` high there."""
    dark, light = mixed(color, "#140c10", 0.4), mixed(color, "#ffe8d0", 0.16)
    rings = []
    for wide, z in ((0.72, 0), (0.98, 0.25), (1.02, 0.6), (0.9, 1.0), (0.62, 1.12), (0.3, 1.03), (0.05, 1.0)):
        turns = [math.tau * k / 24 for k in range(24)]
        rings.append(
            [
                (
                    r * wide * (1 + 0.06 * math.sin(3 * a + seed)) * math.cos(a),
                    r * wide * (1 + 0.05 * math.sin(2 * a + seed * 2)) * math.sin(a),
                    h * z * (1 + 0.05 * math.sin(4 * a + seed)),
                )
                for a in turns
            ]
        )
    m.loft(rings, lambda at: mixed(dark, light, 0.25 + 0.6 * at.z / h), smooth=True, blend=True)
    for k in range(5):  # seams
        a = math.tau * k / 5 + seed
        line = [
            (r * wide * 1.02 * math.cos(a), r * wide * 1.02 * math.sin(a), h * z + 0.003)
            for wide, z in ((0.98, 0.3), (1.02, 0.6), (0.9, 1.0), (0.62, 1.12), (0.3, 1.04))
        ]
        m.tube(line, 0.003, dark, sides=4)


def old_book(m, color, gold="#e0b45a"):
    """Thick, lying down, with a golden fish on its lid."""
    m.box(0.2, 0.15, 0.01, color, bevel=0.003)
    with m.at(0.004, 0, 0.01):
        m.box(0.186, 0.138, 0.034, "#efe4c6")
        for z in (0.008, 0.016, 0.024):
            with m.at(0, -0.0692, z):
                m.box(0.186, 0.001, 0.0015, "#c9b88e")
    with m.at(z=0.044):
        m.box(0.2, 0.15, 0.01, color, bevel=0.003)
        with m.at(z=0.0106):
            m.lathe([(0.036, 0), (0, 0.0012)], gold, sides=16, squash=0.6)
            m.flakes([(((-0.03, 0, 0.0008), (-0.062, 0.024, 0.0008), (-0.062, -0.024, 0.0008)), gold)])
    with m.at(-0.098, 0, 0.027):
        m.box(0.012, 0.15, 0.054, mixed(color, "#2c1408", 0.25), bevel=0.004)
