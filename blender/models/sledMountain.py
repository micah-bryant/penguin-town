"""Snowy hill with sled runs down the front, a chairlift, and a hut at the top."""

import math

from lib import SNOW
from mathutils import Vector, noise

from models import pineTree

SHADE = "#dbe6f6"
ROCK = "#6b6f7c"
RUBBER = "#d8353b"
STEEL = "#8b929e"
WOOD = "#8a5a3a"
HEIGHT = 2.6
LIFT = ((Vector((2.05, -1.75, 0.0)), 0.75), (Vector((0.56, 0.86, HEIGHT + 0.03)), 1.14))
"""The chairlift's two wheels: where each stands, and how tall it is. The one at the top stands high enough for the
cable going up to stay above the heads of the penguins riding under it as they come over the summit's edge."""


def lift_cables():
    """The two cables of the chairlift, each from its bottom end to its top: the one going up, then the one coming down."""
    tops = [spot + Vector((0, 0, height + 0.035)) for spot, height in LIFT]
    across = (tops[1] - tops[0]).cross(Vector((0, 0, 1))).normalized() * 0.23
    return [(tops[0] + across * side, tops[1] + across * side) for side in (1, -1)]


def ridge(around):
    """1 on the snow banks between the runs, 0 on the runs themselves."""
    return max(0, math.cos(12 * (around + math.pi / 2) + math.pi)) ** 2


def ground(around, up):
    """A point on the hill: the angle around it (-90 degrees is the front), and how far up, 0 to 1."""
    front = max(0, -math.sin(around)) ** 2
    # Crags all round but the front, which is smooth across all three runs, so sledding penguins can follow it.
    crags = noise.noise(Vector((math.cos(around) * 2.6, math.sin(around) * 2.6, up * 3.1))) * max(0, 1 - front / 0.6)
    reach = 0.8 + 1.5 * (1 - up) ** (1.5 - 0.35 * front)
    reach *= 1 + (0.3 * crags + 0.09 * ridge(around) * front) * math.sin(math.pi * up)
    return (reach * math.cos(around), reach * math.sin(around) + 0.62 * up, HEIGHT * up)


def hill(m):
    n = m.q(144, 48)
    levels = m.q(20, 7)
    rings = [[ground(2 * math.pi * k / n, i / levels) for k in range(n)] for i in range(levels + 1)]

    def color(face):
        x, y, z = face.calc_center_median()
        around = math.atan2(y - 0.62 * z / HEIGHT, x)
        return SHADE if -math.sin(around) > 0.6 and ridge(around) < 0.2 else SNOW

    m.loft(rings, color, smooth=True)
    with m.at(0, 0.62, HEIGHT - 0.03):
        m.snow(1.72, 1.72, 0.1, drip=0.2, seed=3, corner=0.5)
    # Rock breaks through the snow everywhere but the front.
    for i, (angle, up, size) in enumerate(
        ((-18, 0.2, 0.5), (-8, 0.55, 0.42), (14, 0.36, 0.55), (48, 0.6, 0.45), (66, 0.22, 0.55), (92, 0.5, 0.5),
         (124, 0.26, 0.5), (140, 0.62, 0.42), (166, 0.42, 0.52), (-168, 0.66, 0.4), (-160, 0.18, 0.48))
    ):  # fmt: skip
        x, y, z = ground(math.radians(angle), up)
        with m.at(x * 0.9, y * 0.9, z - size * 0.35, turn=angle * 3, lean=(-1) ** i * 9):
            shape = [(size * 0.95, 0), (size, size * 0.5), (size * 0.68, size * 0.95), (0, size * 1.05)]
            m.lathe(shape, lambda f: SNOW if f.normal.z > 0.75 else (ROCK if f.normal.x > 0 else "#858a97"), sides=6, smooth=False)


def wheel(m, height):
    """The big pulley at each end of the lift."""
    m.cyl(0.1, 0.2, "#c9a23a", sides=m.q(16, 7))
    m.cyl(0.04, height, STEEL, sides=m.q(12, 6))
    with m.at(z=height):
        m.lathe([(0.24, 0), (0.2, 0.035), (0.24, 0.07)], "#5f6570", sides=m.q(32, 12), smooth=False)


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
        with m.at(z=0.05):
            m.gable(0.48, 0.56, 0.24, SNOW, thick=0.12, over=0.05)


def build(m):
    hill(m)
    top = HEIGHT + 0.05

    with m.at(0.06, 0.92, top - 0.02, turn=-8):
        hut(m)
    # Chairlift from the village up to the top. The game draws the penguins riding up, so only the chairs coming down
    # are modelled.
    for spot, height in LIFT:
        with m.at(*spot):
            wheel(m, height)
    for k, (a, b) in enumerate(lift_cables()):
        m.tube([a, (a + b) / 2 - Vector((0, 0, 0.05)), b], 0.014, "#4a4d57", sides=m.q(8, 4))
        for along in (0.24, 0.38, 0.5, 0.64) if k else ():
            x, y, z = a.lerp(b, along) - Vector((0, 0, 0.04))
            with m.at(x, y, z, turn=-23):
                m.tube([(0, 0, 0), (0.03, 0, -0.1), (0, 0, -0.2)], 0.012, STEEL, sides=m.q(8, 4))
                with m.at(z=-0.38):
                    m.box(0.26, 0.16, 0.035, "#c2453f")
                    with m.at(y=0.07):
                        m.box(0.26, 0.03, 0.18, "#c2453f")

    # Starting posts at the top of each run, then tubes left on the banks between them.
    for angle in (-135, -105, -75, -45):
        x, y, z = ground(math.radians(angle), 0.94)
        with m.at(x, y, z, turn=angle + 90, tilt=18):
            m.box(0.04, 0.28, 0.07, "#d9922f")
    for angle, up, tint in ((-105, 0.55, RUBBER), (-75, 0.4, "#3f7fd0"), (-135, 0.25, "#4fae4a")):
        x, y, z = ground(math.radians(angle), up)
        with m.at(x, y, z, turn=angle + 90, tilt=38):
            m.ring(0.13, 0.055, tint)
    for i, (x, y, lean) in enumerate(((-0.5, 0.75, 0), (-0.72, 0.6, 0), (-0.6, 0.7, 12))):
        with m.at(x, y, top - 0.02 + (0.1 if i == 2 else 0), lean=lean):
            m.ring(0.12, 0.05, RUBBER)

    # How hard each run is, back from its start and to its left, leaving room in front to sit down on a tube.
    for x, y, tint in ((-0.55, 0.28, "#3f7fd0"), (-0.15, 0.3, "#4fae4a"), (0.2, 0.33, "#2f3138")):
        with m.at(x, y, top - 0.04, turn=x * 30):
            m.box(0.03, 0.03, 0.2, WOOD)
            with m.at(y=-0.02, z=0.13):
                m.box(0.24, 0.03, 0.12, "#e9e2c8")
                with m.at(y=-0.012, z=0.03):
                    m.box(0.13, 0.02, 0.06, tint)

    # Race banner and a heap of tubes behind it, in the corner at the bottom, out of the way of the runs.
    with m.at(-2.0, -2.0, turn=-45):
        for x in (-0.55, 0.55):
            with m.at(x):
                m.cyl(0.035, 0.72, "#555a66", sides=m.q(12, 6))
        with m.at(y=-0.02, z=0.3):
            m.box(1.06, 0.03, 0.36, "#b3121a")
            with m.at(y=-0.015, z=0.18):
                m.text("SLED RACE", 0.17, "#f4b63a", depth=0.015, bold=0.03, width=0.92)
    for x, y, z in ((-2.12, -2.28, 0), (-2.28, -2.12, 0), (-2.2, -2.2, 0.1)):
        with m.at(x, y, z):
            m.ring(0.12, 0.05, RUBBER)

    for angle, up, size in ((-34, 0.3, 0.62), (-150, 0.4, 0.6), (172, 0.2, 0.7), (35, 0.25, 0.66), (110, 0.35, 0.6)):
        x, y, z = ground(math.radians(angle), up)
        with m.at(x * 0.97, y * 0.97, z - 0.08, scale=size):
            pineTree.build(m)
