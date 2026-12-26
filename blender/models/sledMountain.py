"""Tubing hill of our own design: three winding runs between snow banks, basalt columns with a frozen waterfall on the
left, a chairlift, a tow belt that carries tubes up, and a hut at the top."""

import itertools
import math

from lib import SNOW, SNOW_SHADE
from mathutils import Vector, noise

from models import pineTree

SHADE = "#d3e2f6"
ROCK, ROCK_LIGHT = "#4c4e58", "#70737f"
ICE, ICE_LIGHT = "#9fd0ea", "#c9e8f5"
STEEL = "#8b929e"
IRON, IRON_LIGHT = "#4c4f58", "#6d717c"
WOOD = "#8a5a3a"
BLUE, GREEN, BLACK = "#3f7fd0", "#4fae4a", "#2f3138"
TUBE = "#d8353b"
HEIGHT = 3.8
SUMMIT, BACK = 1.55, 1.15
"""How far the top reaches from its middle, and how much farther back that is than the middle of the foot."""
FOOT = ((-145, 3.25), (-45, 3.25), (-30, 2.85), (-14, 2.55), (4, 2.6), (24, 3.0), (46, 3.45), (72, 3.1), (96, 2.95),
        (124, 3.45), (146, 3.35), (172, 2.85), (196, 2.95))  # fmt: skip
"""How far the foot of the hill reaches, by the angle around it: -90 degrees is the front."""
RUNS = ((-125, 6, 1), (-91, 5, 0), (-60, 5, 0.6))
"""The runs: the angle each winds about, how far it swings to either side, and where in its swing it starts."""
BENDS = 2.2
FLOOR = 7.5
"""Half the width of a run, in degrees."""
BANK = 18
"""How wide the banks on the outside of the outer runs are, in degrees."""
LIFT = ((Vector((2.92, -2.35, 0.0)), 1.2, 0.46), (Vector((1.5, 0.9, HEIGHT + 0.03)), 1.6, 0.33))
"""The chairlift's two wheels: where each stands, how tall it is, and how far out it reaches. They are tall enough for
the chairs, which src/render/lift.ts hangs there, to clear the slope on both sides."""
BELT = (Vector((3.12, -0.5, 0.1)), Vector((1.54, 2.04, HEIGHT + 0.16)))
"""The two ends of the tow belt. src/render/lift.ts draws the tubes and bars that go up it, from one heap to the other."""
HEAPS = ((2.9, -1.3, 0.0), (0.98, 1.62, HEIGHT + 0.06))
"""Where the tubes for the belt lie at its foot, and those it has brought up."""
GETTING_ON = (3.05, -3.06)
"""Where penguins wait for a chair: CHAIRLIFT in src/sim/plans/snow.ts."""
HUT, HUT_SCALE = (0.0, 1.9), 1.55
PINES = ((-108, 0.25, 0.62), (-149, 0.16, 0.8), (128, 0.24, 0.95))
"""The pine trees down the slopes: the angle around the hill, how far up, and the scale of each."""
SUMMIT_PINES = ((-0.92, 2.05, 0.72), (0.82, 2.22, 0.6))
"""The pine trees at the top: where each stands, and its scale."""


def pine_spots():
    """Where each pine tree stands, and its scale."""
    slopes = [(ground(math.radians(angle), up), size) for angle, up, size in PINES]
    return [(x * 0.97, y * 0.97, z - 0.1, size) for (x, y, z), size in slopes] + [(x, y, HEIGHT, size) for x, y, size in SUMMIT_PINES]


def lift_cables():
    """The two cables of the chairlift, each from its bottom end to its top: the one going up, then the one coming down."""
    tops = [spot + Vector((0, 0, height + 0.05)) for spot, height, _ in LIFT]
    across = (tops[1] - tops[0]).cross(Vector((0, 0, 1))).normalized()
    return [tuple(top + across * side * (reach - 0.01) for top, (_, _, reach) in zip(tops, LIFT)) for side in (1, -1)]


def run_middle(run, up):
    """The angle of the middle of a run, so far up the hill, in degrees."""
    angle, swing, start = run
    return angle + swing * math.sin(math.pi * (BENDS * up + start))


def banks(up):
    """The snow banks beside the runs, so far up the hill: the angles each lies between, in degrees."""
    middles = [run_middle(run, up) for run in RUNS]
    lefts = [middles[0] - FLOOR - BANK, *(middle + FLOOR for middle in middles)]
    rights = [*(middle - FLOOR for middle in middles), middles[-1] + FLOOR + BANK]
    return list(zip(lefts, rights))


def foot(degrees):
    """How far the foot of the hill reaches at an angle, smoothly between those listed in FOOT."""
    at = (degrees + 145) % 360 - 145
    ends = [*FOOT, (FOOT[0][0] + 360, FOOT[0][1])]
    for (a, low), (b, high) in itertools.pairwise(ends):
        if a <= at <= b:
            return low + (high - low) * (1 - math.cos(math.pi * (at - a) / (b - a))) / 2
    raise ValueError(f"no foot at {degrees} degrees")


def ground(around, up):
    """A point on the hill: the angle around it (-90 degrees is the front), and how far up, 0 to 1."""
    degrees = (math.degrees(around) + 180) % 360 - 180
    front = max(0, -math.sin(around)) ** 2
    reach = SUMMIT + (foot(degrees) - SUMMIT) * (1 - up) ** (1.5 - 0.35 * front)
    edges = banks(up)
    swell = math.sin(math.pi * up)
    if edges[0][0] < degrees < edges[-1][1]:
        # The runs themselves are smooth, so sledding penguins can follow them, and the snow between them heaps up.
        for k, (left, right) in enumerate(edges):
            if left < degrees < right:
                heap = math.sin(math.pi * (degrees - left) / (right - left)) ** 0.7
                reach += heap * (0.3 + 0.09 * math.sin(9 * up + 2.1 * k)) * max(0, swell) ** 0.6
    elif not -45 < degrees < 40:  # level under the tow belt and the chairlift
        reach *= 1 + 0.32 * noise.noise(Vector((math.cos(around) * 2.6, math.sin(around) * 2.6, up * 3.1))) * swell
    return (reach * math.cos(around), reach * math.sin(around) + BACK * up, HEIGHT * up)


def hill(m):
    levels = m.q(27, 9)  # HILL_RINGS in src/sim/plans/snow.ts
    on_run, on_bank, behind = m.q(8, 2), m.q(12, 4), m.q(80, 13)
    rings = []
    for i in range(levels + 1):
        edges = banks(i / levels)
        angles = []
        for k, (left, right) in enumerate(edges):
            angles += [left + (right - left) * j / on_bank for j in range(on_bank)]
            if k < len(RUNS):
                angles += [right + 2 * FLOOR * j / on_run for j in range(on_run)]
        start, end = edges[-1][1], edges[0][0] + 360
        angles += [start + (end - start) * j / behind for j in range(behind)]
        rings.append([ground(math.radians(angle), i / levels) for angle in angles])

    def color(face):
        x, y, z = face.calc_center_median()
        degrees, up = math.degrees(math.atan2(y - BACK * z / HEIGHT, x)), z / HEIGHT
        return SHADE if any(abs(degrees - run_middle(run, up)) < FLOOR for run in RUNS) else SNOW

    m.loft(rings, color, smooth=True, open_ends=(False, True))
    # The level snow of the summit, hanging a little over the slopes.
    n = m.q(96, 24)
    rim = []
    for grow, z in ((0.035, -0.07), (0.03, 0.02), (-0.09, 0.06)):
        turns = [2 * math.pi * k / n for k in range(n)]
        rim.append([((SUMMIT + grow) * math.cos(a), BACK + (SUMMIT + grow) * math.sin(a), HEIGHT + z) for a in turns])
    m.loft([*rim, [(0, BACK, HEIGHT + 0.06)]], lambda f: SNOW_SHADE if f.normal.z < 0.2 else SNOW, smooth=True, open_ends=(True, False))


def column(m, r, height):
    """A six-sided column of basalt with snow lying on it, sunk a little into the ground."""
    m.lathe([(r, -0.02), (r, height)], lambda f: ROCK if f.normal.x > -0.3 else ROCK_LIGHT, sides=6, smooth=False, open_ends=(True, True))
    with m.at(z=height):
        m.lathe([(r * 1.04, 0), (0, 0.1)], SNOW, sides=6, smooth=False)


def cliff(m):
    """Basalt columns in steps up the left of the hill, and a waterfall frozen between them."""
    for x, y, r, height in (
        (-2.92, 0.98, 0.24, 0.75), (-3.02, 0.55, 0.25, 1.15), (-2.98, -0.52, 0.24, 1.05), (-2.86, -0.93, 0.22, 0.6),
        (-2.62, 1.22, 0.27, 1.4), (-2.6, 0.8, 0.28, 1.95), (-2.56, -0.28, 0.27, 1.8), (-2.62, -0.7, 0.25, 1.35),
        (-2.2, 1.3, 0.28, 2.3), (-2.16, 0.86, 0.28, 2.75), (-2.12, 0.0, 0.28, 2.6),
        (-1.95, 1.75, 0.27, 2.0), (-2.4, 1.72, 0.26, 1.25),
    ):  # fmt: skip
        with m.at(x, y, turn=x * 40):
            column(m, r, height)
    # The ice, in ribs that spread toward the foot.
    ribs = m.q(28, 8)
    rows = []
    for out, z, half in ((-3.12, 0, 0.36), (-2.95, 0.5, 0.3), (-2.66, 1.35, 0.26), (-2.4, 2.1, 0.24), (-2.05, 2.5, 0.22)):
        wave = [0.05 * math.cos(math.pi * k * 8 / ribs) for k in range(ribs + 1)]
        rows.append([(out - wave[k], 0.36 + half * (1 - 2 * k / ribs), z) for k in range(ribs + 1)])
    m.sheet(rows, lambda f: ICE_LIGHT if f.normal.y > 0 else ICE, smooth=False)


def wheel(m, height, reach):
    """The big pulley at each end of the lift. Its spokes turn, so src/render/lift.ts draws them."""
    m.cyl(0.16, 0.3, "#d9a032", sides=m.q(16, 7))
    m.cyl(0.055, height + 0.08, STEEL, sides=m.q(12, 6))
    with m.at(z=height):
        rim = [(reach - 0.08, 0.0), (reach, 0.0), (reach - 0.03, 0.05), (reach, 0.1), (reach - 0.08, 0.1)]
        m.lathe(rim, IRON, sides=m.q(32, 14), smooth=False, open_ends=(True, True))
        m.cyl(0.1, 0.1, IRON_LIGHT, sides=m.q(16, 7))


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


def chair(m, drop, out):
    """A chair facing -Y, with its seat so far under the origin, hanging from a cable that far to its left, so that it
    clears the wheels."""
    m.tube([(out, 0, 0), (out, 0.13, -0.12), (0, 0.13, 0.2 - drop)], 0.018, STEEL, sides=m.q(8, 4))
    with m.at(z=-drop - 0.05):
        for k, (tint, thick) in enumerate((("#c2453f", 0.05), ("#a93731", 0.043), ("#c2453f", 0.05))):
            with m.at(y=-0.0867 + 0.0867 * k, z=0.05 - thick):
                m.box(0.44, 0.0867, thick, tint)
            with m.at(y=0.13, z=0.05 + 0.0867 * k):
                m.box(0.44, thick - 0.01, 0.0867, tint)
        for side in (-0.13, 0.13):
            with m.at(side, 0.155, -0.01):
                m.box(0.035, 0.02, 0.3, STEEL)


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


def snow_tube(m, color):
    """A tube to slide on, lying flat, as large as those that penguins ride."""
    r, t = 0.15, 0.055
    across = [(r + t, 0.3 * t), (r + 0.5 * t, 1.9 * t), (r - 0.5 * t, 1.9 * t), (r - t, 0.3 * t)]
    if m.full:
        across = [(r + t * math.cos(a), t + t * math.sin(a)) for a in (math.pi * (k / 10 * 1.3 - 0.15) for k in range(11))]
    m.lathe(across, color, sides=m.q(28, 8), open_ends=(True, True))
    for side in (-1, 1):
        with m.at(side * r, 0, 1.8 * t):
            m.box(0.03, 0.09, 0.03, "#c9ced6")


def tube_heap(m):
    """Nine tubes dropped in a heap at either end of the tow belt."""
    for x, y, z, lean in (
        (-0.19, -0.17, 0, 0), (0.18, -0.2, 0, 0), (-0.17, 0.2, 0, 0), (0.2, 0.18, 0, 0),
        (-0.12, -0.06, 0.11, 6), (0.16, -0.05, 0.115, -7), (0.01, 0.17, 0.12, 4),
        (0.03, 0.0, 0.225, -5), (-0.02, 0.03, 0.335, 9),
    ):  # fmt: skip
        with m.at(x, y, z, lean=lean):
            snow_tube(m, TUBE)


def tow_belt(m):
    """A belt on wooden trestles that carries tubes from the heap at its foot to the one on the summit."""
    low, high = BELT
    way = high - low
    flat = math.hypot(way.x, way.y)
    turn, steep = math.degrees(math.atan2(-way.x, way.y)), math.degrees(math.atan2(way.z, flat))
    for along in (0.22, 0.48, 0.74):
        x, y, z = low.lerp(high, along)
        with m.at(x, y, turn=turn):
            for side in (-0.17, 0.17):
                with m.at(side):
                    m.box(0.055, 0.055, z - 0.04, WOOD)
    with m.at(*low, turn=turn, tilt=steep), m.at(y=way.length / 2):
        for side in (-0.2, 0.2):
            with m.at(side, z=-0.06):
                m.box(0.05, way.length + 0.1, 0.1, IRON_LIGHT)
        with m.at(z=-0.03):
            m.box(0.36, way.length, 0.03, "#666870")


def bench(m):
    """A split log on two stumps, with a back rest, facing -Y."""
    for x in (-0.2, 0.2):
        with m.at(x):
            m.box(0.1, 0.14, 0.13, "#6e4327")
    with m.at(z=0.13):
        m.box(0.62, 0.2, 0.05, "#c08a55")
    with m.at(y=0.11, z=0.2, tilt=-8):
        m.box(0.62, 0.035, 0.14, "#c08a55")
        with m.at(z=0.14):
            m.box(0.6, 0.06, 0.03, SNOW, top=(0.95, 0.5))


def build(m):
    hill(m)
    cliff(m)
    top = HEIGHT + 0.05

    with m.at(*HUT, top - 0.02, turn=-8, scale=HUT_SCALE):
        hut(m)
    for spot, height, reach in LIFT:
        with m.at(*spot):
            wheel(m, height, reach)
    for a, b in lift_cables():
        m.tube([a, (a + b) / 2 - Vector((0, 0, 0.05)), b], 0.018, "#4a4d57", sides=m.q(8, 4))
    # An uneven heap of snow to get on from, or it would be a leap twice as high as a penguin.
    with m.at(*GETTING_ON):
        n = m.q(36, 18)
        uneven = [1 - 0.1 * math.sin(2 * a + 0.6) + 0.05 * math.sin(3 * a + 2) for a in (2 * math.pi * k / n for k in range(n))]
        rings = [
            [(r * u * math.cos(2 * math.pi * k / n), r * u * math.sin(2 * math.pi * k / n), z) for k, u in enumerate(uneven)]
            for r, z in ((0.42, 0), (0.32, 0.022), (0.21, 0.065), (0.1, 0.12))
        ]
        m.loft([*rings, [(0, 0, 0.14)]], SNOW, smooth=True, open_ends=(True, False))

    tow_belt(m)
    for spot, size in zip(HEAPS, (1.2, 1)):
        with m.at(*spot, turn=20, scale=size):
            tube_heap(m)

    # Starting posts between the tops of the runs, and a bench to look out from.
    gaps = [(left + right) / 2 for left, right in banks(1)]
    for angle in (*gaps[:-1], gaps[-1] - 6):  # the last one clear of the chairs coming down
        x, y, z = ground(math.radians(angle), 0.96)
        with m.at(x, y, z, turn=angle + 90, tilt=58):
            m.box(0.06, 0.42, 0.1, WOOD)
    with m.at(-0.98, 1.42, top, turn=-24):
        bench(m)

    # How hard each run is, on the bank to the left of its start.
    circle = [(0.045 * math.cos(a), 0.045 * math.sin(a)) for a in (math.pi * (k / m.q(12, 4) - 0.5) for k in range(m.q(13, 5)))]
    diamond = [(0, -0.05), (0.05, 0), (0, 0.05)]
    square = [(0.038, -0.038), (0.038, 0.038)]
    for angle, tint, mark in zip(gaps, (BLACK, BLUE, GREEN), (diamond, square, circle)):
        x, y, _ = ground(math.radians(angle), 1)
        with m.at(x, y, top - 0.08, turn=(angle + 90) * 0.5):
            run_sign(m, tint, mark)

    # Race banner in the corner at the bottom, out of the way of the runs.
    with m.at(-2.66, -2.66, turn=-45):
        for x in (-0.76, 0.76):
            with m.at(x):
                m.cyl(0.05, 1.0, "#555a66", sides=m.q(12, 6))
        with m.at(y=-0.03, z=0.42):
            m.box(1.48, 0.04, 0.5, "#b3121a")
            with m.at(y=-0.02, z=0.25):
                m.text("SLED RACE", 0.24, "#f4b63a", depth=0.015, bold=0.03, width=1.28)

    for x, y, z, size in pine_spots():
        with m.at(x, y, z, scale=size):
            pineTree.build(m)
