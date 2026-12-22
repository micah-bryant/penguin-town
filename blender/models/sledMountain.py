"""Snowy hill with sled runs down the front, a chairlift, and a hut at the top."""

import math

from lib import SNOW, SNOW_SHADE
from mathutils import Vector, noise

from models import pineTree

SHADE = "#dbe6f6"
ROCK = "#6b6f7c"
RUBBER = "#d8353b"
STEEL = "#8b929e"
WOOD = "#8a5a3a"
BLUE, GREEN, BLACK = "#3f7fd0", "#4fae4a", "#2f3138"
HEIGHT = 3.8
FOOT, SUMMIT, BACK = 3.25, 1.55, 1.15
"""How far the hill reaches from its middle at the bottom and at the top, and how much farther back the top's middle is."""
LIFT = ((Vector((2.88, -2.35, 0.0)), 0.9), (Vector((1.28, 1.2, HEIGHT + 0.03)), 1.3))
"""The chairlift's two wheels: where each stands, and how tall it is. The one at the top stands high enough for the
cable going up to stay above the heads of the penguins riding under it as they come over the summit's edge."""
WHEEL = 0.33
"""How far out the wheels reach."""
CHAIR_DROP = 0.62
"""How far below the cable the seats of the chairs are."""
HUT, HUT_SCALE = (0.0, 1.9), 1.55
PINES = ((-3, 0.14, 0.88), (-150, 0.4, 0.85), (172, 0.2, 1.0), (35, 0.25, 0.94), (110, 0.35, 0.85))
"""The pine trees down the slopes: the angle around the hill, how far up, and the scale of each."""


def lift_cables():
    """The two cables of the chairlift, each from its bottom end to its top: the one going up, then the one coming down."""
    tops = [spot + Vector((0, 0, height + 0.05)) for spot, height in LIFT]
    across = (tops[1] - tops[0]).cross(Vector((0, 0, 1))).normalized() * (WHEEL - 0.01)
    return [(tops[0] + across * side, tops[1] + across * side) for side in (1, -1)]


def ridge(around):
    """1 on the snow banks between the runs, 0 on the runs themselves."""
    return max(0, math.cos(12 * (around + math.pi / 2) + math.pi)) ** 2


def ground(around, up):
    """A point on the hill: the angle around it (-90 degrees is the front), and how far up, 0 to 1."""
    front = max(0, -math.sin(around)) ** 2
    # Crags all round but the front, which is smooth across all three runs, so sledding penguins can follow it.
    crags = noise.noise(Vector((math.cos(around) * 2.6, math.sin(around) * 2.6, up * 3.1))) * max(0, 1 - front / 0.6)
    reach = SUMMIT + (FOOT - SUMMIT) * (1 - up) ** (1.5 - 0.35 * front)
    reach *= 1 + (0.3 * crags + 0.09 * ridge(around) * front) * math.sin(math.pi * up)
    return (reach * math.cos(around), reach * math.sin(around) + BACK * up, HEIGHT * up)


def hill(m):
    n = m.q(144, 48)
    levels = m.q(20, 7)
    rings = [[ground(2 * math.pi * k / n, i / levels) for k in range(n)] for i in range(levels + 1)]

    def color(face):
        x, y, z = face.calc_center_median()
        around = math.atan2(y - BACK * z / HEIGHT, x)
        return SHADE if -math.sin(around) > 0.6 and ridge(around) < 0.2 else SNOW

    m.loft(rings, color, smooth=True)
    with m.at(0, BACK, HEIGHT - 0.03):
        m.snow(2 * SUMMIT + 0.12, 2 * SUMMIT + 0.12, 0.1, drip=0.16, seed=3, corner=0.5, detail=1.25)
    # Rock breaks through the snow everywhere but the front.
    for i, (angle, up, size) in enumerate(
        ((-23, 0.2, 0.72), (-8, 0.55, 0.6), (14, 0.36, 0.8), (48, 0.6, 0.65), (66, 0.22, 0.8), (92, 0.5, 0.72),
         (124, 0.26, 0.72), (140, 0.62, 0.6), (166, 0.42, 0.75), (-168, 0.66, 0.58), (-160, 0.18, 0.7))
    ):  # fmt: skip
        x, y, z = ground(math.radians(angle), up)
        with m.at(x * 0.9, y * 0.9, z - size * 0.35, turn=angle * 3, lean=(-1) ** i * 9):
            shape = [(size * 0.95, 0), (size, size * 0.5), (size * 0.68, size * 0.95), (0, size * 1.05)]
            m.lathe(shape, lambda f: SNOW if f.normal.z > 0.75 else (ROCK if f.normal.x > 0 else "#858a97"), sides=6, smooth=False)


def wheel(m, height):
    """The big pulley at each end of the lift."""
    m.cyl(0.14, 0.28, "#c9a23a", sides=m.q(16, 7))
    m.cyl(0.055, height, STEEL, sides=m.q(12, 6))
    with m.at(z=height):
        m.lathe([(WHEEL, 0), (WHEEL - 0.05, 0.05), (WHEEL, 0.1)], "#5f6570", sides=m.q(32, 14), smooth=False)


def hut(m):
    m.box(0.5, 0.46, 0.5, "#a0705a")
    with m.at(y=-0.235, z=0.16):
        m.box(0.3, 0.02, 0.24, "#3d2a24")
        with m.at(y=-0.04, z=-0.03):
            m.box(0.38, 0.1, 0.03, "#d59a55")
    with m.at(0.255, 0, 0.14, turn=90):
        m.box(0.2, 0.02, 0.28, "#dfe08c")
    with m.at(y=-0.23, z=0.5):
        m.slab([(-0.25, 0), (0.25, 0), (0, 0.24)], 0.46, "#a0705a", back_face=True)
    with m.at(z=0.5):
        m.gable(0.5, 0.6, 0.24, "#6b6238")
    # A thick heap of snow over the roof, rounded at the top and thin at the eaves.
    under = [(-0.27, 0.51), (0, 0.79), (0.27, 0.51)]
    over = [(0.3, 0.56), (0.21, 0.76), (0.09, 0.9), (-0.09, 0.9), (-0.21, 0.76), (-0.3, 0.56)]
    rings = []
    for y, thick in ((0.3, 0.55), (0.2, 1), (-0.2, 1), (-0.3, 0.55)):
        rings.append([(x, y, z) for x, z in under] + [(x * (0.94 + 0.06 * thick), y, z - (z - 0.5) * 0.3 * (1 - thick)) for x, z in over])
    m.loft(rings, lambda f: SNOW_SHADE if f.normal.z < 0.1 else SNOW, smooth=True)


def chair(m, drop=CHAIR_DROP):
    """A chair hanging from the origin, which is on the cable, facing -Y, with its seat so far below."""
    m.tube([(0, 0, 0), (0, 0.13, -0.12), (0, 0.13, 0.2 - drop)], 0.018, STEEL, sides=m.q(8, 4))
    with m.at(z=-drop - 0.05):
        m.box(0.44, 0.26, 0.05, "#c2453f")
        with m.at(y=0.13, z=0.05):
            m.box(0.44, 0.04, 0.26, "#c2453f")


def run_sign(m, tint, mark):
    """A board on a post at the start of a run, facing -Y, with three marks for how hard it is, each given as half its
    width at some heights."""
    m.box(0.045, 0.045, 0.34, WOOD)
    with m.at(y=-0.045, z=0.26):
        m.slab([(-0.2, 0), (0.14, 0), (0.22, 0.1), (0.14, 0.2), (-0.2, 0.2)], 0.04, "#e9e2c8", back_face=True)
        with m.at(-0.03, 0.02, 0.18):
            m.box(0.38, 0.09, 0.05, SNOW, top=(0.8, 0.5))
        for k in range(3):
            with m.at(-0.125 + 0.105 * k, -0.004, 0.095):
                m.sheet([[(x * side, 0, z) for side in (-1, 1)] for x, z in mark], tint)


def build(m):
    hill(m)
    top = HEIGHT + 0.05

    with m.at(*HUT, top - 0.02, turn=-8, scale=HUT_SCALE):
        hut(m)
    # Chairlift from the village up to the top. The game draws the penguins riding up, so only the chairs coming down
    # are modelled.
    for spot, height in LIFT:
        with m.at(*spot):
            wheel(m, height)
    for k, (a, b) in enumerate(lift_cables()):
        m.tube([a, (a + b) / 2 - Vector((0, 0, 0.05)), b], 0.018, "#4a4d57", sides=m.q(8, 4))
        for along in (0.11, 0.25, 0.39, 0.53) if k else ():
            x, y, z = a.lerp(b, along) - Vector((0, 0, 0.1 * min(along, 1 - along)))
            with m.at(x, y, z, turn=math.degrees(math.atan2(a.x - b.x, b.y - a.y))):
                chair(m)

    # Starting posts at the top of each run, then tubes left on the banks between them.
    for angle in (-135, -105, -75, -45):
        x, y, z = ground(math.radians(angle), 0.94)
        with m.at(x, y, z, turn=angle + 90, tilt=18):
            m.box(0.06, 0.42, 0.1, "#d9922f")
    for angle, up, tint in ((-105, 0.55, RUBBER), (-75, 0.4, BLUE), (-135, 0.25, GREEN)):
        x, y, z = ground(math.radians(angle), up)
        with m.at(x, y, z, turn=angle + 90, tilt=50):
            m.ring(0.21, 0.08, tint)
    for i, (x, y, lean) in enumerate(((-1.0, 1.55, 0), (-1.2, 1.0, 0), (-1.12, 1.3, 12))):
        with m.at(x, y, top - 0.02 + (0.15 if i == 2 else 0), lean=lean):
            m.ring(0.2, 0.08, RUBBER)

    # How hard each run is, on the bank to the left of its start.
    circle = [(0.045 * math.cos(a), 0.045 * math.sin(a)) for a in (math.pi * (k / m.q(12, 4) - 0.5) for k in range(m.q(13, 5)))]
    diamond = [(0, -0.05), (0.05, 0), (0, 0.05)]
    square = [(0.038, -0.038), (0.038, 0.038)]
    for angle, tint, mark in ((-135, BLACK, diamond), (-105, BLUE, square), (-75, GREEN, circle)):
        x, y, _ = ground(math.radians(angle), 1)
        with m.at(x, y, top - 0.08, turn=(angle + 90) * 0.5):
            run_sign(m, tint, mark)

    # Race banner and a heap of tubes in front of it, in the corner at the bottom, out of the way of the runs.
    with m.at(-2.66, -2.66, turn=-45):
        for x in (-0.76, 0.76):
            with m.at(x):
                m.cyl(0.05, 1.0, "#555a66", sides=m.q(12, 6))
        with m.at(y=-0.03, z=0.42):
            m.box(1.48, 0.04, 0.5, "#b3121a")
            with m.at(y=-0.02, z=0.25):
                m.text("SLED RACE", 0.24, "#f4b63a", depth=0.015, bold=0.03, width=1.28)
    for x, y, z in ((-2.78, -3.2, 0), (-3.2, -2.78, 0), (-3.06, -3.06, 0.155)):
        with m.at(x, y, z):
            m.ring(0.2, 0.08, RUBBER)

    for angle, up, size in PINES:
        x, y, z = ground(math.radians(angle), up)
        with m.at(x * 0.97, y * 0.97, z - 0.1, scale=size):
            pineTree.build(m)
