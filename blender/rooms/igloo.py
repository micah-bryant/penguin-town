"""A penguin's home on the evening of a small party: a high dome of thick snow blocks, cut open in front along a row of blue ice. There is
a kitchen at the back, a wood stove under the pipe, a bed under the night sky, a red sofa before the television, and music on the left."""

import itertools
import math
from random import Random

import decor as d
import finds
import furniture as f
import goods
import home
import study
from bath import puddle
from drawn import dot
from holiday.kit import looped_present
from ice import wave
from lib import curve
from mathutils import Vector
from rooms.hotel import pet_bed
from rooms.lighthouse import drums
from rooms.petShop import bowl
from rooms.pizzaParlor import upright_piano
from rough import mixed, mug
from shapes import corner, lying

# The dome: how far it reaches to the side, back and up, and where its middle is.
RX, RY, RZ, MIDDLE = 2.6, 1.95, 2.85, -0.15
# It is cut open along a plane that leans back: where that is on the floor, and how far back it goes for each step up.
CUT, LEAN = -1.0, 0.6
FRONT = -2.12
"""How far the floor goes toward the viewer."""
WHITE, SHADE, BLUE, JOINT = "#fdfeff", "#c6dbf7", "#8fb6ec", "#3f6fbe"
FIRE = (0.2, 1.28)
"""Where the wood stove is."""


# --- the dome ---


def out(up):
    """How far out it is there, as a share of its foot: a little more at first, as a sack that is full."""
    return math.cos(up) + 0.075 * math.sin(2 * up)


def on_dome(a, up, deep=0.0):
    """A point on its inner side, so far around from the right and so far up, both as angles; `deep` is how far into the wall."""
    c, s = math.cos(a), math.sin(a)
    x, y, z = RX * out(up) * c, RY * out(up) * s, RZ * math.sin(up)
    if deep:
        way = Vector((x / RX**2, y / RY**2, z / RZ**2)).normalized()
        x, y, z = x + way.x * deep, y + way.y * deep, z + way.z * deep
    return x, y + MIDDLE, z


def edge(a):
    """How far up it goes there, as an angle, before it is cut."""
    low, high = 0.0, 1.5
    for _ in range(26):
        middle = (low + high) / 2
        _, y, z = on_dome(a, middle)
        low, high = (middle, high) if y > CUT + LEAN * z else (low, middle)
    return low


FOOT = math.asin((CUT - MIDDLE) / RY)
"""Where the cut meets the floor on the right, as an angle; on the left it is as far below."""


def spread(count, top=False):
    """Angles from the right to the left, evenly spread along its foot, or along the `top` where it is cut."""
    fine = [FOOT + 0.004 + (math.pi - 2 * FOOT - 0.008) * k / 400 for k in range(401)]
    points = [Vector(on_dome(a, edge(a) if top else 0)) for a in fine]
    far = [0.0, *itertools.accumulate((b - a).length for a, b in itertools.pairwise(points))]
    result, i = [], 0
    for k in range(count + 1):
        while i < 399 and far[i + 1] < far[-1] * k / count:
            i += 1
        t = (far[-1] * k / count - far[i]) / (far[i + 1] - far[i])
        result.append(fine[i] + (fine[i + 1] - fine[i]) * min(1, t))
    return result


def at_wall(around, z=0.0, away=0.0):
    """Where the wall is at so many degrees around from the right and so high, or so far before it, and how something that stands
    there is turned to face the room."""
    a = math.radians(around)
    x, y, _ = on_dome(a, math.asin(min(0.98, z / RZ)), -away)
    nx, ny = math.cos(a) / RX, math.sin(a) / RY
    return {"x": x, "y": y, "z": z, "turn": math.degrees(math.atan2(-nx, ny))}


def on_wall(around, z, away):
    """The same for something flat that hangs there, which leans into the room as the wall does."""
    a = math.radians(around)
    low, high = (Vector(on_dome(a, math.asin(up / RZ))).xy.length for up in (z - 0.1, z + 0.1))
    return {**at_wall(around, z, away), "tilt": math.degrees(math.atan2(low - high, 0.2))}


DOOR, DOOR_SCALE = at_wall(150), 1.2
WINDOW = at_wall(61, 0.92)
WINDOW_SIZE = 0.33, 0.62
"""Half as wide as it is, and how high; it is built 1.18 times as large."""
SHELF = at_wall(110, 0.5, 0.1)
BOOKCASE = at_wall(62, 0, 0.14)
HOLES = ((DOOR, 0.0, 0.42, 0.0, 1.02), (WINDOW, 0.0, 0.44, -0.06, 0.75))
"""What is cut out for the door and the window: where, how far to the side of that, how far to both sides, and from how low to how high."""


def is_open(p):
    for place, side, half, low, high in HOLES:
        turn = math.radians(place["turn"])
        dx, dy = p[0] - place["x"], p[1] - place["y"]
        across, z = dx * math.cos(turn) + dy * math.sin(turn) - side, p[2] - place["z"]
        if dx * p[0] + dy * p[1] < 9 and abs(across) < half and low <= z < high and abs(-dx * math.sin(turn) + dy * math.cos(turn)) < 0.7:
            return True
    return False


def sheet_with_holes(m, rows, tones):
    """Leaves out the faces where the door and the window are."""
    color = lambda p: tones[corner(p)]  # noqa: E731
    for low, high in itertools.pairwise(rows):
        runs, run = [], []
        for i in range(len(low) - 1):
            middle = [sum(p[k] for p in (low[i], low[i + 1], high[i], high[i + 1])) / 4 for k in range(3)]
            if is_open(middle):
                runs, run = [*runs, run], []
            else:
                run.append(i)
        for part in (each for each in (*runs, run) if each):
            m.sheet([[row[i] for i in (*part, part[-1] + 1)] for row in (low, high)], color, material="glow", blend=True)


def warm(p):
    """How much of the fire's light there is on the wall."""
    fire = math.exp(-((p[0] - FIRE[0]) ** 2 + (p[1] - FIRE[1]) ** 2 + (p[2] - 0.35) ** 2) / 0.5)
    return 0.62 * fire


def snow_tone(light, p):
    """From the blue of a joint at 0 over soft shade to white at 1."""
    light = max(0, min(1, light))
    color = mixed(BLUE, SHADE, light / 0.45) if light < 0.45 else mixed(SHADE, WHITE, (light - 0.45) / 0.55)
    color = mixed(color, "#ffdcb0", warm(p))
    for x, y, z, bulb in BULBS:  # each throws a little of its color on the snow behind it
        near = (p[0] - x) ** 2 + (p[1] - y) ** 2 + (p[2] - z) ** 2
        if near < 0.12:
            color = mixed(color, bulb, 0.11 * math.exp(-near / 0.03))
    return color


HOOKS = [on_dome(math.radians(k), min(0.98, edge(math.radians(k)) - 0.27), -0.12) for k in (16, 43, 70, 98, 126, 148, 169)]
BULB_COLORS = "#ff5548", "#4bd98a", "#ffd84a", "#58b8ff", "#e07aff"
BULBS = f.bulbs_between(HOOKS, BULB_COLORS)
"""The strings of lights over the room."""

STEPS = (0, 0.035, 0.1, 0.24, 0.42, 0.6, 0.78, 0.9, 0.965, 1)
FEW_STEPS = (0, 0.06, 0.2, 0.5, 0.8, 0.94, 1)


def block(m, sides, low, high, seed, thick=0.085, is_outside=False):
    """A block of the wall between two joints and two courses: a soft cushion of snow, lit from above on the left, with dents. A joint is
    its angle below, its angle above and how far it bows between them; a course is a function of the angle."""
    luck = Random(seed)
    (a1, a2, bow_a), (b1, b2, bow_b) = sides
    tilt, tone, thick = luck.uniform(-0.03, 0.03), luck.uniform(-0.07, 0.05), thick * luck.uniform(0.75, 1.3)
    middle = (a1 + a2 + b1 + b2) / 4
    long = (Vector(on_dome((b1 + b2) / 2, 0.3)) - Vector(on_dome((a1 + a2) / 2, 0.3))).length
    tall = RZ * (high(middle) - low(middle))
    if tall < 0.1:
        return
    steps = FEW_STEPS if is_outside else STEPS
    gap_u, gap_w = 0.004 / long, 0.004 / tall
    rows, tones = [], {}
    grid = {}
    for j, w in enumerate(steps):
        for i, u in enumerate(steps):
            # Its corners are worn round.
            u1 = 0.5 + (u - 0.5) * (1 - 2 * gap_u) * (1 - 0.07 * abs(2 * w - 1) ** 9)
            w1 = 0.5 + (w - 0.5) * (1 - 2 * gap_w) * (1 - 0.07 * abs(2 * u - 1) ** 9)
            bow = math.sin(math.pi * w1)
            a = (a1 + (a2 - a1) * w1 + bow_a * bow) * (1 - u1) + (b1 + (b2 - b1) * w1 + bow_b * bow) * u1
            up = low(a) + (high(a) - low(a)) * w1
            round_off = ((1 - abs(2 * u - 1) ** 6) * (1 - abs(2 * w - 1) ** 6)) ** 0.45
            dent = 0.02 * wave(a * 5, up * 6, seed * 0.37) + tilt * (2 * u - 1)
            grid[i, j] = on_dome(a, up, 0.24 + 0.6 * thick * round_off if is_outside else -(thick + dent) * round_off)
    count, fall = len(steps), luck.uniform(0.7, 1.4)
    across = range(count) if is_outside else range(count - 1, -1, -1)  # from the left, as one sees it
    for j in range(count):
        row = []
        for i in across:
            p = grid[i, j]
            du = Vector(grid[min(i + 1, count - 1), j]) - Vector(grid[max(i - 1, 0), j])
            dw = Vector(grid[i, min(j + 1, count - 1)]) - Vector(grid[i, max(j - 1, 0)])
            normal = du.cross(dw).normalized() if is_outside else dw.cross(du).normalized()
            u, w = steps[i], steps[j]
            # A soft fall of light over each, as in the original: white toward the top on one side, blue toward the bottom on the other.
            flow = 0.5 * (w - 0.5) * fall + 0.42 * (u - 0.5) * math.copysign(1, math.sin(seed * 2.7) + 0.4)
            rim = min(u, 1 - u, w, 1 - w)
            light = 0.5 + tone + flow + 0.4 * normal.dot(Vector((-0.45, -0.3, 0.84))) - 0.5 * math.exp(-rim / 0.03)
            light += 0.1 * wave(p[0] * 2.5, p[2] * 3.5, p[1] * 2.5 + seed)
            row.append(p)
            tones[corner(p)] = snow_tone(light, p)
        rows.append(row)
    sheet_with_holes(m, rows, tones)


def pits(m, a, up, seed, count=6):
    """Scratches and small holes in a block, on its surface."""
    luck = Random(seed)
    for _ in range(count):
        b, high = a + luck.uniform(-0.07, 0.07), up + luck.uniform(-0.035, 0.035)
        long, wide = luck.uniform(0.012, 0.05), luck.uniform(0.007, 0.013)
        p = Vector(on_dome(b, high, -0.122))
        if is_open(p):
            continue
        side = (Vector(on_dome(b + 0.01, high, -0.122)) - p).normalized()
        rise = (Vector(on_dome(b, high + 0.01, -0.122)) - p).normalized()
        turn = luck.uniform(-0.5, 0.2)
        along, across = side * math.cos(turn) + rise * math.sin(turn), rise * math.cos(turn) - side * math.sin(turn)
        points = [p + along * math.cos(t) * long + across * math.sin(t) * wide for t in (math.tau * i / 8 for i in range(8))]
        m.flakes([(tuple(tuple(q) for q in points[::-1]), "#7fa2d6")], material="glow")


def dome(m):
    """Five courses of blocks, each a little wavy, with some long and some low ones among them, and a sixth of larger ones that follows
    the cut."""
    luck = Random(11)
    band = lambda a: edge(a) - min(0.235, 0.52 * edge(a))  # noqa: E731
    course = 0.176

    def line(j):
        """Between two courses, up to where the largest blocks begin."""
        if j == 0:
            return lambda _: 0.0
        return lambda a: min(band(a), course * j + 0.034 * wave(a * 2.1, j * 2.3) + 0.026 * wave(a * 5.5, j * 1.7))

    around = [FOOT + (math.pi - 2 * FOOT) * k / 90 for k in range(91)]
    rows = [[on_dome(a, edge(a) * t, 0.012) for a in reversed(around)] for t in (k / 20 for k in range(21))]
    sheet_with_holes(m, rows, {corner(p): mixed(JOINT, "#e0a878", 0.5 * warm(p)) for row in rows for p in row})
    seed = 0
    for j, count in enumerate((13, 14, 13, 11, 9, 7)):
        joints = spread(count * 2)
        stops = joints[1 + j % 2 : -1 : 2]
        width = joints[count + 1] - joints[count]
        first, last = ((stop, stop, 0) for stop in (joints[0], joints[-1]))
        shaken = [(*(stop + width * luck.uniform(-0.36, 0.36) for _ in range(2)), width * luck.uniform(-0.14, 0.14)) for stop in stops]
        ends, was_long = [first], False
        for each in shaken:
            was_long = not was_long and luck.random() < 0.16  # no joint here: one long block instead of two
            if not was_long:
                ends.append(each)
        low, high = line(j), line(j + 1) if j < 5 else band
        for one, other in itertools.pairwise([*ends, last]):
            seed += 1
            if j < 5 and luck.random() < 0.11:  # two low ones on top of each other
                share, slope = luck.uniform(0.42, 0.6), luck.uniform(-0.12, 0.12)
                between = lambda a, one=one, low=low, high=high, share=share, slope=slope: (  # noqa: E731
                    low(a) + (high(a) - low(a)) * (share + slope * math.sin((a - one[0]) * 7))
                )
                block(m, (one, other), low, between, seed)
                block(m, (one, other), between, high, seed + 100)
            else:
                block(m, (one, other), low, high, seed)
            block(m, (one, other), low, high, seed, is_outside=True)
    tops = top_joints()
    for one, other in itertools.pairwise((a, a, 0) for a in tops):
        seed += 1
        block(m, (one, other), band, lambda a: edge(a) + 0.02, seed, 0.1)
        block(m, (one, other), band, lambda a: edge(a) - 0.03, seed, is_outside=True)
    for k, (one, other) in enumerate(itertools.pairwise(tops)):
        if k % 3 != 1:
            a = one + (other - one) * (0.3 + 0.4 * (k % 2))
            pits(m, a, (edge(a) + band(a)) / 2, k, 7)
    for k, (a, up) in enumerate(((2.35, 0.62), (1.75, 0.44), (0.62, 0.3), (0.2, 0.42), (2.0, 0.2), (0.95, 0.75))):
        pits(m, a, up, k + 40, 4)
    # Between the blocks on its outer side, for whoever looks round the edge.
    rows = [[on_dome(a, edge(a) * t, 0.25) for a in around] for t in (0, 0.2, 0.4, 0.6, 0.8, 1)]
    sheet_with_holes(m, rows, {corner(p): "#7ea6de" for row in rows for p in row})


def top_joints():
    """Where the large blocks along the cut meet, and the ice on them."""
    luck = Random(3)
    joints = spread(15, top=True)
    step = [b - a for a, b in itertools.pairwise(joints)]
    return [joints[0], *(a + min(step[k], step[k + 1]) * luck.uniform(-0.16, 0.16) for k, a in enumerate(joints[1:-1])), joints[-1]]


def ice_row(m):
    """Fat, rounded blocks of light blue ice along the cut, each a little different."""
    ahead = Vector((0, -1, LEAN)).normalized()
    core = []  # what one sees between them
    for a in spread(48, top=True)[1:-1]:
        p, along = Vector(on_dome(a, edge(a))), Vector(on_dome(a + 0.01, edge(a + 0.01))) - Vector(on_dome(a - 0.01, edge(a - 0.01)))
        outward = ahead.cross(along).normalized()
        outward = outward if outward.dot(p - Vector((0, 0, 0.9))) > 0 else -outward
        core.append([tuple(p + outward * (0.17 + 0.15 * u) + ahead * (0.13 * v - 0.04)) for u, v in home.soft(1, 1, 12, 3)])
    m.loft(core[::-1], "#3f86dc", smooth=True, material="glow")
    for k, (one, other) in enumerate(itertools.pairwise(top_joints())):
        luck = Random(k + 5)
        wide, deep = 0.4 * luck.uniform(0.9, 1.16), 0.34 * luck.uniform(0.94, 1.1)
        spots = [Vector(on_dome(a, edge(a))) for a in (one + (other - one) * t / 12 for t in range(13))]
        long = sum((b - a).length for a, b in itertools.pairwise(spots))
        rings, known = [], {}
        steps = (0, 0.02, 0.07, 0.16, 0.3, 0.5, 0.7, 0.84, 0.93, 0.98, 1)
        for t in steps:
            share = (0.004 + (long - 0.008) * t) / long * 12
            i = min(11, int(share))
            p = spots[i].lerp(spots[i + 1], share - i)
            along = (spots[min(12, i + 2)] - spots[max(0, i - 1)]).normalized()
            outward = along.cross(ahead)
            outward = outward if outward.dot(p - Vector((0, 0, 0.9))) > 0 else -outward
            size = (1 - abs(2 * t - 1) ** 5) ** 0.4 if 0 < t < 1 else 0.3
            size = max(size, 0.3)
            grow = 1 + 0.07 * math.sin(t * 4 + k * 2.1)
            ring = []
            for u, v in home.soft(0.5, 0.5, 20, 4.2):
                q = p + outward * (wide * grow * (u * (0.55 + 0.45 * size) + 0.42)) + ahead * (deep * (v * (0.5 + 0.5 * size) - 0.12))
                q += outward * 0.012 * wave(k + t * 2, v * 2, u)
                q.z = max(q.z, -0.09)
                ring.append(tuple(q))
                way = outward * u * 1.3 + ahead * v + along * (2 * t - 1) ** 5 * 0.8
                light = 0.34 + 0.75 * way.dot(Vector((-0.42, -0.42, 0.8))) + 0.34 * (2 * t - 1) * math.sin(k * 1.7 + 0.8)
                known[corner(q)] = light - (0.3 if size < 0.6 else 0)
            rings.append(ring)
        color = lambda p, known=known: mixed("#4a9eee", "#bfe3fd", max(0, min(1, known[corner(p)])))  # noqa: E731
        m.loft(rings[::-1], color, smooth=True, blend=True, material="glow")


def snow_block(m, w, deep, h, seed=0, power=3.6):
    """A loose block of snow with round edges and dents, its middle on the origin."""
    known, rings = {}, []
    steps = (0, 0.03, 0.1, 0.25, 0.5, 0.75, 0.9, 0.97, 1)
    for t in steps:
        size = max(0.35, (1 - abs(2 * t - 1) ** 5) ** 0.42)
        ring = []
        for u, v in home.soft(0.5, 0.5, 18, power):
            swell = 1 + 0.12 * wave(t * 2.2 + seed, u * 1.6, v * 1.6 + seed)
            p = (w * (t - 0.5), deep * u * (0.6 + 0.4 * size) * swell, h * v * (0.55 + 0.45 * size) * swell)
            ring.append(p)
            known[corner(p)] = 0.48 + 0.9 * v - 0.25 * u + 0.12 * wave(p[0] * 5, p[2] * 6, seed) - (0.45 if size < 0.75 else 0)
        rings.append(ring)
    m.loft(rings, lambda p: snow_tone(known[corner(p)], (9, 9, 9)), smooth=True, blend=True, material="glow")


# --- the door, the window and the pipe ---

DOOR_HALF, DOOR_HIGH = 0.275, 0.76


def way_in(m):
    """A crooked door of red-brown boards, deep in an arch of snow blocks, and the tunnel of snow behind it. Faces -Y."""
    half, high = DOOR_HALF + 0.03, DOOR_HIGH + 0.03

    def opening(grow=0.0, y=0.0):
        arc = [math.pi * k / 14 for k in range(15)]
        flat = high - half
        side = [(half + grow, y, 0.0)]
        return [*side, *(((half + grow) * math.cos(t), y, flat + (half + grow) * math.sin(t)) for t in arc), (-half - grow, y, 0.0)]

    def tunnel(y, grow=0.0):
        """Behind the door it is wider, with room for it when it stands open."""
        wide, tall, bends = 0.34 + grow, 0.81 + grow, 1 / 3
        arc = [math.pi * k / 14 for k in range(15)]
        round_on = [
            (math.copysign(abs(math.cos(t)) ** bends, math.cos(t)), math.sin(t) ** bends if 0 < k < 14 else 0) for k, t in enumerate(arc)
        ]
        return [(wide, y, 0.0), *((wide * a, y, 0.4 + (tall - 0.4) * b) for a, b in round_on), (-wide, y, 0.0)]

    rows = [opening(0, -0.2), opening(0, 0.045), *(tunnel(y) for y in (0.06, 0.35, 0.65, 0.95))]
    m.sheet(rows, lambda p: mixed("#c4daf6", "#33539c", (p.y + 0.2) / 1.15), material="glow", blend=True)
    # Its outside, which one sees past the dome: blocks of snow like those of that, over the blue between them.
    m.sheet([row[::-1] for row in (tunnel(y, 0.03) for y in (0.05, 0.99))], JOINT, material="glow")
    for ring, y in enumerate((0.42, 0.78)):
        for s, k in itertools.product((-1, 1), range(2)):
            with m.at(s * 0.4, y + 0.1 * k * ring, 0.14 + 0.27 * k, turn=90):
                snow_block(m, 0.35, 0.13, 0.28, 31 + 7 * ring + 2 * k + s)
        for k, (x, z, lean) in enumerate(((0.35, 0.72, 48), (0.12, 0.85, 8), (-0.13, 0.86, -8), (-0.35, 0.72, -48))):
            with m.at(x, y, z, lean=lean):
                snow_block(m, 0.27, 0.36, 0.15 + 0.02 * ((k + ring) % 2), 50 + 9 * ring + k)
    # Where it ends: dark as one looks in from the room, and from outside.
    outer = [tunnel(0.99, 0.03)[::-1], [(0.0, 0.99, 0.0)] * 17]
    m.sheet([tunnel(0.95), [(0.0, 0.95, 0.0)] * 17], lambda p: mixed("#7f9ed8", "#1d2c66", p.z / high), material="glow", blend=True)
    m.sheet(outer, lambda p: mixed("#4a68ac", "#1d2c66", p.z / high), material="glow", blend=True)
    lying(
        m,
        [
            (-half - 0.05, -0.2),
            (half + 0.05, -0.2),
            (half + 0.05, 0.05),
            (0.37, 0.05),
            (0.37, 0.99),
            (-0.37, 0.99),
            (-0.37, 0.05),
            (-half - 0.05, 0.05),
        ],
        0.0035,
        lambda p: "#aec4e8",
        material="glow",
    )
    for k, (x, y, r) in enumerate(((-0.4, 0.94, 0.014), (0.3, 0.94, 0.011), (0.05, 0.94, 0.016))):
        with m.at(x * half, y, high * (0.52 - 0.08 * (k % 3))):
            dot(m, r, "#fff6d0", material="glow")
    # The arch, of thick blocks that stand out from the wall.
    count = 7
    for k in range(count):
        t = math.pi * (k + 0.5) / count
        far = half + 0.1
        with m.at(far * math.cos(t), -0.1, high - half + far * math.sin(t), lean=90 - math.degrees(t)):
            snow_block(m, 0.205 + 0.03 * (k % 2), 0.36 + 0.03 * (k % 3), 0.2 + 0.035 * ((k * 2) % 3), k + 2)
    for s, k in itertools.product((-1, 1), range(2)):
        with m.at(s * (half + 0.095 + 0.012 * k), -0.1, 0.12 + 0.24 * k):
            snow_block(m, 0.21, 0.38 - 0.03 * k, 0.245, 20 + k * 3 + s)
    with m.at(0, -0.12, 0):
        lying(m, [(-half + 0.01, -0.1), (half - 0.01, -0.1), (half - 0.01, 0.1), (-half + 0.01, 0.1)], 0.005, "#c3d2ec", material="glow")
    with m.piece("door", -DOOR_HALF, 0.02, 0.012), m.at(0, 0.02, 0.012):
        boards_of_door(m)


def boards_of_door(m):
    """Five upright boards of different reds with a round top, a crooked brace over them, hinges and a round handle."""
    half, high, edges = DOOR_HALF, DOOR_HIGH, (-1, -0.63, -0.2, 0.17, 0.62, 1)
    top_at = lambda x: high - half + math.sqrt(max(0, half * half - x * x))  # noqa: E731
    colors = ("#b5472a", "#c65c39", "#a83d24", "#c8643f", "#b04527")
    for k, (a, b) in enumerate(itertools.pairwise(edges)):
        a, b = a * half + 0.004, b * half - 0.004
        xs = [a + (b - a) * i / 4 for i in range(5)]
        for y, thick, back in ((-0.022, 0.044, True),):
            with m.at(0, y):
                m.slab(
                    [(a, 0), (b, 0), *((x, top_at(x)) for x in reversed(xs))],
                    thick,
                    lambda face, k=k: colors[k] if abs(face.normal.y) > 0.5 else "#6b2414",
                    back_face=back,
                )
        luck = Random(k)
        for side in (-0.0232, 0.0232):
            for _ in range(3):  # its grain
                x, low = luck.uniform(a + 0.012, b - 0.012), luck.uniform(0.03, 0.35)
                long = min(luck.uniform(0.14, 0.32), top_at(x) - low - 0.05)
                line = [(x + 0.004 * math.sin(i * 1.3 + k), low + long * i / 6) for i in range(7)]
                order = 1 if side < 0 else -1
                m.sheet([[(px + s * 0.0022 * order, side, pz) for s in (-1, 1)] for px, pz in line], mixed(colors[k], "#5a1a0c", 0.45))
    for side in (-1, 1):
        for (x1, z1, x2, z2, wide), shade in zip(
            ((-0.2, 0.62, 0.17, 0.07, 0.062), (-0.255, 0.16, 0.255, 0.13, 0.05)), ("#a8765a", "#8f5b40")
        ):
            turn = math.atan2(z2 - z1, x2 - x1)
            nx, nz = -math.sin(turn) * wide / 2, math.cos(turn) * wide / 2
            outline = [(x1 - nx, z1 - nz), (x2 - nx, z2 - nz), (x2 + nx, z2 + nz), (x1 + nx, z1 + nz)]
            with m.at(0, -0.031 if side < 0 else 0.013):
                m.slab(outline, 0.018, shade, back_face=True)
            for x, z in ((x1 + 0.03, z1), (x2 - 0.03, z2)):
                with m.at(x, side * 0.034 if side > 0 else -0.032, z):
                    m.ball(0.008, "#3a3f4a", scale=(1, 0.6, 1), sides=6)
        with m.at(half - 0.08, side * 0.036, 0.4):
            m.ball(0.02, "#5c6b80", scale=(1.3, 0.5, 1), sides=10)
            with m.at(0, side * 0.026):
                m.ball(0.028, "#8fa3bd", sides=14)
                with m.at(-0.008, side * 0.02, 0.01):
                    m.ball(0.01, "#dfe9f5", sides=8)


def window(m):
    """Deep in the wall, with a thick sill and lintel of snow and curtains tied back; outside it is a clear night. Faces -Y."""
    (w, h), back = WINDOW_SIZE, 0.34
    corners = [(-w, 0), (w, 0), (w, h), (-w, h)]
    for (x1, z1), (x2, z2) in itertools.pairwise([*corners, corners[0]]):  # its inner sides
        m.sheet(
            [[(x1, -0.16, z1), (x2, -0.16, z2)], [(x1, back, z1), (x2, back, z2)]],
            lambda p: mixed("#e4eefc", "#6f92d8", p.y / back),
            material="glow",
            blend=True,
        )
    with m.at(0, back + 0.02, -0.03):  # its outer side
        m.box(2 * w + 0.12, 0.03, h + 0.06, "#dbe8fb", material="glow", bevel=0.01)
    for x in (-w - 0.03, w + 0.03):  # and boards from there to the wall, or its inside shows from beside the igloo
        with m.at(x, 0.2, -0.03):
            m.box(0.05, 0.3, h + 0.06, "#dbe8fb", material="glow")
    for z in (-0.03, h + 0.005):
        with m.at(0, 0.2, z):
            m.box(2 * w + 0.02, 0.3, 0.025, "#dbe8fb", material="glow")
    sky = lambda p: mixed("#6f7fd0", "#18205c", (p.z / h) ** 0.8)  # noqa: E731
    m.sheet([[(x, back - 0.002, z) for x in (-w, 0, w)] for z in (0, h / 3, 2 * h / 3, h)], sky, material="glow", blend=True)
    hills = ((0.27, 0.05, 2.2, "#8fa8e0"), (0.17, 0.045, 3.6, "#c9dcf8"), (0.08, 0.03, 5.0, "#f2f8ff"))
    for k, (z, high, often, color) in enumerate(hills):
        top = [(x, z + high * math.sin(often * 4 * x + k * 2)) for x in (w - 2 * w * i / 14 for i in range(15))]
        with m.at(0, back - 0.008 - 0.006 * k):
            m.slab([(-w, 0), (w, 0), *top], 0.004, color, material="glow")
    with m.at(0.16, back - 0.006, 0.5):
        dot(m, 0.052, "#fff3c4", material="glow", corners=20)
    luck = Random(8)
    for _ in range(12):
        with m.at(luck.uniform(-0.3, 0.3), back - 0.005, luck.uniform(0.34, 0.6)):
            dot(m, luck.uniform(0.004, 0.009), "#fffbe6", material="glow", corners=6)
    for x in (-0.12, 0.05):  # firs on the hill
        with m.at(x, back - 0.03, 0.13):
            for z, wide in ((0, 0.05), (0.04, 0.038), (0.08, 0.025)):
                m.slab([(-wide, z), (wide, z), (0, z + 0.075)], 0.003, "#3a5a8a", material="glow")
    with m.at(0, back - 0.06):  # a frame with a cross
        for x in (-w + 0.015, 0, w - 0.015):
            with m.at(x):
                m.box(0.03, 0.03, h, home.PINE)
        for z in (0, h / 2 - 0.015, h - 0.03):
            with m.at(z=z):
                m.box(2 * w, 0.034, 0.03, home.PINE)
    with m.at(0.02, -0.17, -0.07, lean=2):
        snow_block(m, 0.98, 0.5, 0.19, 31, 3)
    with m.at(-0.02, -0.12, h + 0.105, lean=0.5):
        snow_block(m, 1.04, 0.72, 0.27, 34, 3.4)
    for s in (-1, 1):
        with m.at(s * (w + 0.09), -0.05, h / 2):
            snow_block(m, 0.2, 0.3, 0.34, 40 + s)
            for z in (-0.2, 0.2):
                with m.at(0.01 * s, 0.02, z):
                    snow_block(m, 0.19, 0.3, 0.2, 44 + s + (z > 0) * 3)
        curtain(m, s, h)
    m.tube([(-w - 0.09, -0.27, h - 0.035), (w + 0.09, -0.27, h - 0.035)], 0.013, home.PINE_DARK, sides=8)
    # On the sill.
    with m.at(-0.02, -0.3, 0.028):
        m.lathe([(0.03, 0), (0.042, 0.055), (0.046, 0.06), (0.036, 0.062), (0, 0.05)], "#3f78c4", sides=16)
        with m.at(z=0.055):
            for a in range(5):
                with m.at(turn=72 * a, tilt=26):
                    m.lathe([(0.008, 0), (0.016, 0.035), (0, 0.075)], ("#5aa05a", "#7cc070")[a % 2], sides=8)
    with m.at(0.18, -0.3, 0.026):
        candle(m)


def curtain(m, s, h):
    """One side of the orange curtains: in deep folds, tied close to its lower end, where it swings out again."""
    rows, known, count = [], {}, 30
    for z, inner, outer, deep in (
        (0.045, 0.12, 0.36, 0.03),
        (0.1, 0.19, 0.36, 0.028),
        (0.16, 0.245, 0.345, 0.014),
        (0.19, 0.25, 0.342, 0.012),
        (0.24, 0.215, 0.35, 0.02),
        (0.33, 0.15, 0.37, 0.028),
        (0.46, 0.09, 0.385, 0.03),
        (h - 0.03, 0.06, 0.395, 0.026),
    ):
        row = []
        for k in range(count + 1):
            t = k / count
            fold = math.cos(math.tau * 5 * t + 2.2 * z)
            x = s * (inner + (outer - inner) * t)
            p = (x, -0.27 - deep * fold, z + (0.014 * math.sin(k * 0.9) if z < 0.05 else 0))
            row.append(p)
            known[corner(p)] = 0.5 + 0.5 * fold
        rows.append(row if s > 0 else row[::-1])

    def color(p):
        fold = 2 * known[corner(p)]
        return mixed("#c96200", "#fb950e", fold) if fold < 1 else mixed("#fb950e", "#ffba55", fold - 1)

    m.sheet(rows, color, blend=True, material="glow")
    m.sheet([row[::-1] for row in rows], color, blend=True, material="glow")
    m.tube(
        [(s * 0.238, -0.275, 0.17), (s * 0.27, -0.3, 0.172), (s * 0.32, -0.3, 0.178), (s * 0.355, -0.27, 0.185)], 0.013, "#e07a08", sides=7
    )


def candle(m):
    m.lathe([(0.04, 0), (0.045, 0.008), (0.012, 0.012), (0, 0.012)], f.GOLD, sides=14)
    m.lathe([(0.016, 0.01), (0.016, 0.085), (0.012, 0.09), (0, 0.086)], "#fbf3de", sides=10)
    with m.at(z=0.086):
        m.lathe([(0.004, 0), (0.0095, 0.012), (0, 0.04)], "#ffd76a", sides=8, material="glow")
    m.lamp(0, 0, 0.1, "#ffb75a", strength=0.6, reach=0.45)


PIPE = "#8c9ba6", "#5b6874", "#d6e0e6"


def stovepipe(m):
    """Up from the stove, bent forward under the dome and out through its top, with a hat like a cone."""
    x, y = FIRE
    metal, dark, light = PIPE

    def tone(face):
        n = face.normal
        shine = math.exp(-((n.x + 0.45) ** 2) / 0.05) * (n.y < 0.3)  # a bright streak, as on metal
        return mixed(mixed(metal, dark, max(0, min(1, 0.35 + 0.8 * n.x))), light, shine)

    bend = curve(
        [
            (x, y, 0.6),
            (x, y, 1.25),
            (x + 0.03, y - 0.05, 1.45),
            (x + 0.3, y - 0.4, 2.2),
            (x + 0.44, y - 0.58, 2.66),
            (x + 0.52, y - 0.62, 3.0),
            (x + 0.58, y - 0.64, 3.17),
        ],
        26,
    )
    m.tube(bend, 0.082, tone, sides=26)
    for k in (3, 8, 12, 17):
        a, b = Vector(bend[k]), Vector(bend[k + 1])
        m.tube([a, a.lerp(b, 0.35)], 0.092, tone, sides=26)
    a, b = Vector(bend[-2]), Vector(bend[-1])
    way = (b - a).normalized()
    with m.at(*b, lean=math.degrees(math.atan2(way.x, way.z)), tilt=6):
        for k in range(3):
            t = math.tau * k / 3 + 0.4
            m.tube([(0.07 * math.cos(t), 0.07 * math.sin(t), -0.03), (0.07 * math.cos(t), 0.07 * math.sin(t), 0.07)], 0.009, dark, sides=5)
        m.lathe(
            [(0.17, 0.05), (0.19, 0.056), (0.185, 0.075), (0.03, 0.16), (0, 0.165)],
            lambda face: light if face.normal.x < -0.2 else dark if face.normal.x > 0.45 else metal,
            sides=22,
        )
        m.lathe([(0.1, -0.12), (0.1, -0.1), (0.08, -0.1)], tone, sides=18, open_ends=(True, True))
    # Snow that has been pressed round it where it goes through.
    for k in range(6):
        t = math.tau * k / 6
        with m.at(x + 0.5 + 0.12 * math.cos(t), y - 0.62 + 0.1 * math.sin(t), 2.93):
            m.ball(0.075, "#f4f9ff", scale=(1.2, 0.9, 0.7), sides=10)


def wood_stove(m):
    """Of black iron on bent legs, on a slab of stones, its round door open on the fire; a kettle on it, and firewood beside it."""
    iron, dark, light = "#4a4e5a", "#2b2d36", "#737a8a"
    tone = lambda face: light if face.normal.z > 0.6 else dark if face.normal.z < -0.3 or face.normal.x > 0.6 else iron  # noqa: E731
    luck = Random(2)
    for k in range(9):  # the slab
        x, y = (k % 3 - 1) * 0.29 + luck.uniform(-0.02, 0.02), (k // 3 - 1) * 0.24 + luck.uniform(-0.02, 0.02) - 0.06
        with m.at(x, y, turn=luck.uniform(-6, 6)):
            study.rounded(m, 0.27, 0.225, 0.022 + 0.004 * (k % 2), 0.05, ("#a7a9b8", "#8f92a4", "#b9bac6")[k * 2 % 3])
    for x, y in itertools.product((-0.17, 0.17), (-0.12, 0.12)):
        m.tube([(x * 1.35, y * 1.3, 0.02), (x * 1.2, y * 1.15, 0.07), (x, y, 0.13)], 0.02, dark, sides=7)
    shape = lambda grow: home.soft(0.23 + grow, 0.17 + grow, 28, 3.4)  # noqa: E731
    m.loft(
        [
            [(x, y, z) for x, y in shape(g)]
            for z, g in ((0.11, -0.03), (0.12, 0.01), (0.145, 0.012), (0.15, 0), (0.46, 0), (0.465, 0.018), (0.495, 0.02), (0.505, 0.0))
        ],
        tone,
    )
    with m.at(z=0.5):
        m.lathe([(0.11, 0), (0.105, 0.025), (0.085, 0.03), (0.085, 0.12)], tone, sides=18, open_ends=(True, True))
    with m.at(0, -0.171, 0.305):  # the fire behind a round door with bars
        m.tube([(0.118 * math.cos(t), -0.006, 0.118 * math.sin(t)) for t in (math.tau * k / 24 for k in range(25))], 0.016, light, sides=7)
        with m.at(0, -0.002):
            dot(m, 0.112, "#ff8a26", material="glow", corners=24)
            with m.at(0, -0.001, -0.03):
                dot(m, 0.078, "#ffc24a", material="glow", corners=20)
        with m.at(0, -0.012, -0.095):
            m.moving("fire", 0.17)
        for x in (-0.055, 0, 0.055):
            m.tube([(x, -0.034, -0.105), (x, -0.036, 0.105)], 0.0065, dark, sides=5)
        for z in (-0.045, 0.045):
            m.tube([(-0.105, -0.034, z), (0.105, -0.034, z)], 0.0055, dark, sides=5)
        with m.at(0.135, -0.03):
            m.ball(0.018, f.GOLD, sides=10)
    with m.at(0, -0.175, 0.155):
        m.box(0.24, 0.02, 0.03, dark, bevel=0.006)
        with m.at(0, -0.014, 0.008):
            m.ball(0.011, f.GOLD, sides=8)
    m.lamp(0, -0.32, 0.3, "#ff9440", strength=1.5, reach=1.15)
    with m.at(-0.13, -0.08, 0.507):  # a blue kettle
        m.lathe([(0.052, 0), (0.066, 0.02), (0.06, 0.065), (0.036, 0.09), (0.03, 0.095), (0, 0.105)], "#3f78c4", sides=18)
        m.tube([(-0.05, -0.02, 0.035), (-0.085, -0.035, 0.06), (-0.095, -0.04, 0.085)], 0.012, "#3f78c4", sides=8)
        m.tube([(-0.04, 0, 0.08), (-0.035, 0, 0.125), (0.035, 0, 0.125), (0.04, 0, 0.08)], 0.007, dark, sides=6)
        with m.at(z=0.108):
            m.ball(0.011, dark, sides=8)
        with m.at(-0.095, -0.04, 0.09):
            m.moving("steam", 0.35)


def firewood(m):
    """In a basket, with cut ends."""
    m.lathe(
        [(0.13, 0), (0.165, 0.13), (0.175, 0.14), (0.172, 0.155), (0.15, 0.15), (0.13, 0.06), (0, 0.05)],
        lambda face: ("#c98f4e", "#a87038")[int(face.calc_center_median().z * 60) % 2],
        sides=26,
    )
    luck = Random(4)
    for k in range(7):
        a = k * 2.4
        r = luck.uniform(0.026, 0.036)
        with m.at(0.085 * math.cos(a) * (k > 0), 0.085 * math.sin(a) * (k > 0), 0.06, tilt=luck.uniform(-9, 9), lean=luck.uniform(-9, 9)):
            m.cyl(r, 0.2 + 0.02 * (k % 3), "#80543a", sides=9)
            with m.at(z=0.2005 + 0.02 * (k % 3)):
                m.lathe([(r * 0.86, 0), (0, 0.001)], "#e0bb86", sides=9)
                m.lathe([(r * 0.45, 0.0012), (0, 0.002)], "#c99a5e", sides=8)


# --- the floor ---


def floor_edge(a):
    """The floor goes on in front of the dome, in a flatter bow."""
    x, y = RX * math.cos(a), RY * math.sin(a) + MIDDLE
    return x * 1.015, y if y > MIDDLE else MIDDLE + (y - MIDDLE) * (FRONT - MIDDLE) / -RY


def floor(m):
    """Snow that has been packed by many feet: pale, darker toward its edge, with worn tracks, scuffs and a sheen."""
    around, shares = 96, (0, 0.05, *(k / 20 for k in range(2, 20)), 0.975, 1.0)

    def tone(p):
        far = math.hypot(p.x / RX, (p.y - MIDDLE) / 2.2)
        patchy = 0.5 + 0.5 * wave(p.x * 1.6, p.y * 1.9) + 0.25 * wave(p.x * 5, p.y * 5, 3)
        color = mixed("#dcdeef", "#b4b8d1", max(0, min(1, far**2.2 * 0.95 + 0.2 * (patchy - 0.5))))
        return mixed(color, "#ffcf9a", 0.75 * warm((p.x, p.y, 0.1)))

    rows = [
        [(x * s, MIDDLE + (y - MIDDLE) * s, 0) for x, y in (floor_edge(-math.tau * k / around) for k in range(around + 1))] for s in shares
    ]
    m.sheet(rows[1:], tone, blend=True)
    m.flakes([(tuple(rows[1][:-1][::-1]), "#dcdeef")])
    rim = rows[-1]
    down = [rim, [(x * 1.008, y * 1.008, -0.025) for x, y, _ in rim], [(x * 1.004, y * 1.004, -0.13) for x, y, _ in rim]]
    m.sheet(down, lambda p: mixed("#dfe6f6", "#7f9ccf", -p.z / 0.13), smooth=True, blend=True)
    luck = Random(9)
    for _ in range(46):  # scuffs, and light on the ice between them
        x, y = luck.uniform(-2.5, 2.5), luck.uniform(-2.1, 1.3)
        if (x / 2.6) ** 2 + ((y - MIDDLE) / 1.95) ** 2 > 1:
            continue
        long, turn = luck.uniform(0.05, 0.2), luck.uniform(-0.6, 0.6)
        bow = luck.uniform(-0.25, 0.25)
        line = [
            (x + math.cos(turn) * long * t - math.sin(turn) * bow * long * t * t, y + math.sin(turn) * long * t + bow * long * t * t)
            for t in (-1, -0.5, 0, 0.5, 1)
        ]
        wide = [0.0006, 0.005, 0.007, 0.005, 0.0006]
        m.sheet(
            [[(px, py + s * w, 0.0016) for (px, py), w in zip(line, wide)] for s in (-1, 1)],
            ("#fbfcff", "#b3bcd8", "#fbfcff")[luck.randint(0, 2)],
        )
    moonlight(m)
    for (x, y), turn in zip(
        (
            (-1.6, 0.36),
            (-1.55, 0.2),
            (-1.42, 0.12),
            (-1.34, -0.04),
            (-1.16, -0.08),
            (0.42, -0.35),
            (0.35, -0.52),
            (0.45, -0.68),
            (0.36, -0.84),
        ),
        (-60, -62, -75, -80, -85, 5, 2, -4, 0),
    ):
        with m.at(x, y, 0.0019, turn=turn):  # the tracks of feet with three toes
            for a in (-26, 0, 26):
                t = math.radians(a - 90)
                tip, side = Vector((math.cos(t), math.sin(t))) * 0.05, Vector((-math.sin(t), math.cos(t))) * 0.011
                m.flakes([(((0, 0.008, 0), (*(tip * 0.75 - side), 0), (*tip, 0), (*(tip * 0.75 + side), 0)), "#b9c2dc")])


def moonlight(m):
    """What falls through the window onto the floor: bright, sharp at its sides, and lost toward the viewer."""
    top, foot = ((0.5, 0.78), (1.02, 0.66)), ((-0.12, -0.25), (0.52, -0.42))
    rows = [[tuple(Vector(top[i]).lerp(Vector(foot[i]), 1 - k / 8)) for i in (0, 1)] for k in range(9)]
    m.sheet(
        [[(x, y, 0.0024) for x, y in ((a[0] + (b[0] - a[0]) * i / 4, a[1] + (b[1] - a[1]) * i / 4) for i in range(5))] for a, b in rows],
        lambda p: mixed("#dcdeef", "#ffffff", max(0, min(1, (p.y + 0.4) / 0.6))),
        blend=True,
    )


# --- the corners of the room ---


def snapshots(m):
    """On a string along the wall between the coats and the kitchen: photographs of friends, held by pegs."""
    a, b = (Vector(on_dome(math.radians(x), 0.42, -0.13)) for x in (126, 101))
    line = []
    for k in range(25):
        t = k / 24
        p = Vector(on_dome(math.radians(126 + (101 - 126) * t), 0.42 - 0.13 * t * (1 - t), -0.15))
        line.append(tuple(p))
    m.tube(line, 0.005, "#c8a878", sides=5)
    for p in (a, b):
        with m.at(*p):
            m.ball(0.02, "#8a5a34", sides=8)
    draws = (study.penguin("#3f78c4"), study.fish("#f08a3a"), study.penguin("#e070a8"), study.mountains, study.penguin("#4aa05a"))
    for k, draw in enumerate(draws):
        x, y, z = line[3 + round(k * 4.5)]
        around = 126 + (101 - 126) * (3 + round(k * 4.5)) / 24
        with m.at(x, y - 0.012, z, turn=at_wall(around)["turn"], lean=3 * math.sin(k * 2.2)):
            home.snapshot(m, draw, 0.15)


def poster(m, w, h, sky, ground, draw):
    """Paper with a band of color below, pinned to the wall. Faces -Y, its middle on the origin."""
    with m.at(0, 0, -h / 2):
        m.box(w, 0.006, h, "#fbf6ea")
    with m.at(0, -0.006):
        m.sheet(
            [[(x, 0, z) for x in (0.02 - w / 2, w / 2 - 0.02)] for z in (0.02 - h / 2, h / 2 - 0.02)],
            lambda p: mixed(sky[1], sky[0], p.z / h + 0.5),
            blend=True,
        )
        with m.at(0, -0.003):
            m.slab(
                [
                    (0.02 - w / 2, 0.02 - h / 2),
                    (w / 2 - 0.02, 0.02 - h / 2),
                    (w / 2 - 0.02, -h * 0.22),
                    (0, -h * 0.16),
                    (0.02 - w / 2, -h * 0.24),
                ],
                0.001,
                ground,
            )
        with m.at(0, -0.004):
            draw(m)
    for x, z in itertools.product((-1, 1), repeat=2):
        with m.at(x * (w / 2 - 0.014), -0.008, z * (h / 2 - 0.014)):
            m.ball(0.009, "#d94b3a", sides=6)


def band_poster(m):
    """The band that plays here tonight."""
    for x, color, size in ((-0.09, "#d94b3a", 0.9), (0.09, "#3f9a5a", 0.9), (0, "#3f78c4", 1.12)):
        with m.at(x, -0.004 * size, -0.045, scale=size):
            study.penguin(color)(m, 0.19, 0.19)
    m_top = 0.15
    with m.at(0, -0.004, m_top):
        for k in range(5):
            with m.at(-0.1 + 0.05 * k, 0, 0.012 * math.sin(k * 1.6)):
                m.ball(0.011, "#ffd83a", scale=(1.2, 0.3, 0.85), sides=8)
                with m.at(0.01, 0, 0.0):
                    m.box(0.005, 0.003, 0.042, "#ffd83a")


def surf_poster(m):
    """A penguin on a wave before the sun."""
    with m.at(0.07, -0.002, 0.08):
        dot(m, 0.055, "#ffd23c", corners=20)
    m.slab(
        [(-0.14, -0.13), (0.14, -0.13), (0.14, -0.05), (0.06, -0.04), (0.0, 0.0), (-0.05, 0.06), (-0.1, 0.07), (-0.14, 0.04)],
        0.003,
        "#2f7fc4",
    )
    with m.at(-0.02, -0.004, 0.06, lean=14):
        study.penguin("#7d45b5")(m, 0.13, 0.13)
        with m.at(0, -0.002, -0.055):
            m.ball(0.08, "#f2c43a", scale=(1, 0.05, 0.14), sides=12)


def by_the_door(m):
    """Coats on pegs, boots and skis that drip, and a mat."""
    with m.at(**at_wall(130, 0.66, 0.1)):
        home.peg_rail(m, 0.3, (scarf, lambda m: goods.coat(m, "#2f6fa8", 2)))
    with m.at(-1.54, 1.13, turn=40, tilt=-9, lean=-2):
        home.skis(m, "#e0a62e")
    with m.at(-1.62, 0.95, turn=30):
        puddle(m, 0.17, 3)
    with m.at(-1.65, 0.84, 0.006, turn=40):
        home.boots(m, "#a8432f", "#f4f4f4")
    with m.at(-1.8, 0.46, 0.004, turn=DOOR["turn"]):
        m.box(0.44, 0.27, 0.014, "#3f6fb0", bevel=0.005)
        with m.at(z=0.0142):
            for k in range(5):
                with m.at(-0.16 + 0.08 * k):
                    m.box(0.035, 0.23, 0.001, "#8fb4e0")


def scarf(m):
    """Striped, over a peg."""
    for s, long in ((-1, 0.36), (1, 0.27)):
        for k in range(9):
            z = -long * k / 9
            with m.at(s * 0.018, -0.008 * s - 0.004 * math.sin(k), z - long / 9 - 0.002):
                m.box(0.045, 0.014, long / 9 + 0.003, ("#e8b83a", "#8a3f9a")[k % 2], bevel=0.004)


def kitchen(m):
    """A fridge, a stove and a sink along the wall, a shelf with mugs over them, and a clock."""
    small = 0.74
    with m.at(**at_wall(124, 0, 0.12), scale=small):
        home.fridge(m)
        m.spot("fridge", 0.15, -0.72, turn=192)
        with m.at(0.02, -0.16, 0.782):
            finds.pizza_box(m, "#d8b07a", w=0.3)
            with m.at(z=0.062, turn=14):
                finds.pizza_box(m, "#c99a62", w=0.3)
    with m.at(**at_wall(115.5, 0, 0.1), scale=small):
        home.sink_counter(m, 0.46)
    with m.at(**at_wall(106.5, 0, 0.11), scale=small):
        home.stove(m)
        m.spot("fry", -0.06, -0.49, turn=180)
    with m.at(**SHELF):
        m.box(0.62, 0.13, 0.025, home.PINE, bevel=0.006)
        for x in (-0.22, 0.22):
            with m.at(x, 0.02, -0.07):
                m.box(0.025, 0.07, 0.07, home.PINE_DARK, bevel=0.005)
        with m.at(z=0.025):
            for k, color in enumerate(("#d94b3a", "#3f78c4", "#e9c22f", "#f4f0e6")):
                with m.at(-0.25 + 0.085 * k, -0.01, turn=160 + 35 * k):
                    mug(m, color, 0.03)
            for x, color, tall in ((0.12, "#c9d8a0", 0.1), (0.19, "#e8a060", 0.085), (0.26, "#b06a4a", 0.115)):
                with m.at(x):
                    m.lathe(
                        [(0.026, 0), (0.028, tall * 0.8), (0.02, tall * 0.86), (0.024, tall * 0.88), (0.024, tall), (0, tall)],
                        lambda face, color=color, tall=tall: home.PINE if face.calc_center_median().z > tall * 0.86 else color,
                        sides=14,
                    )


def tables(m):
    """The round red table with pizza, for two."""
    with m.at(*TABLE):
        home.plush_table(m, 0.24)
        m.table(0.23)
        with m.at(z=f.TABLE):
            with m.at(-0.09, 0.13):
                m.lathe([(0.026, 0), (0.03, 0.055), (0.027, 0.055), (0, 0.045)], "#9fd8f0", sides=12)
            with m.at(0.1, 0.12):
                m.lathe([(0.026, 0), (0.03, 0.055), (0.027, 0.055), (0, 0.045)], "#f0a8c0", sides=12)
            with m.at(0.0, 0.17):
                d.flowers(m, ("#f5d83a", "#f07ab8", "#ffffff"), pot="#3f78c4", h=0.15)
        for s in (-1, 1):
            with m.at(s * 0.42, 0, turn=-s * 90):
                f.chair(m, "#c9202c", frame="#5a2a20")
                m.spot("eat", y=-0.015, z=f.SEAT)  # far enough apart for two pizzas


TABLE = (-0.87, 0.28)


def by_the_window(m):
    """The red bookcase with a fish, and a lamp of lava."""
    with m.at(**BOOKCASE):

        def fill(m, w, h, row):
            if row:
                study.books(m, w, min(h, 0.15), 5)
                return
            with m.at(-w * 0.22):
                study.books(m, w * 0.55, min(h, 0.145), 9)
            with m.at(w * 0.27, 0.0):
                m.box(0.16, 0.13, 0.1, "#3f78c4", bevel=0.01)
                with m.at(0, -0.066, 0.045):
                    m.box(0.05, 0.004, 0.03, "#f4efe0")

        home.plush_bookcase(m, 0.76, 0.46, fill)
        with m.at(0.24, -0.1, 0.46):
            home.fish_bowl(m, 0.095)
        with m.at(-0.06, -0.09, 0.46, turn=12):
            study.pile(m, ("#3f78c4", "#e9c22f", "#b8453c"), 3)


def tv_corner(m):
    """The television on the right, and before it a sofa for two, a red bean bag and a chair full of air."""
    with m.at(**TELEVISION):
        home.television(m)
    with m.at(**SOFA):
        home.plush_sofa(m, ("television", "television"))
        with m.at(0.33, -0.02, 0.17, tilt=68, turn=-24):
            study.padded(m, 0.2, 0.2, 0.07, "#f0a02e", 3, piping="#c8741a", soft=0.7, coarse=1.6)
    with m.at(1.5, -1.42, turn=138):
        finds.beanbag(m, 0.2, f.SEAT, "#d0302c", 2)
        m.spot("television", z=f.SEAT, y=-0.02)
    with m.at(1.08, 0.06, turn=48):
        home.inflatable_chair(m, "television")
    with m.at(2.3, 0.0):
        home.lava_lamp(m, 0.72)


SOFA = {"x": 0.85, "y": -0.69, "turn": 84}
TELEVISION = {"x": 2.0, "y": -0.72, "turn": -62}
"""Where they are, and which way they face."""


def bed(m):
    with m.at(1.68, 0.53, turn=-17):
        home.quilted_bed(m, 0.54, 0.88)
        m.spot("nap", 0, -0.08, 0.235)
        with m.at(0.17, -0.32, 0.25):
            teddy(m)


def teddy(m):
    """A small bear of brown cloth, sitting."""
    brown, pale = "#a8703c", "#e0b880"
    m.ball(0.05, brown, scale=(1, 0.85, 1.1), sides=12)
    with m.at(0, -0.02, 0.0):
        m.ball(0.034, pale, scale=(1, 0.9, 1.1), sides=10)
    for s in (-1, 1):
        with m.at(s * 0.035, -0.045, -0.035):
            m.ball(0.022, brown, scale=(1, 1.4, 1), sides=8)
        with m.at(s * 0.05, -0.015, 0.012):
            m.ball(0.018, brown, scale=(1.2, 1, 0.8), sides=8)
        with m.at(s * 0.032, 0.0, 0.112):
            m.ball(0.017, brown, sides=8)
        with m.at(s * 0.015, -0.04, 0.09):
            m.ball(0.005, "#1c1c22", sides=6)
    with m.at(0, 0, 0.08):
        m.ball(0.041, brown, sides=12)
        with m.at(0, -0.034, -0.008):
            m.ball(0.018, pale, sides=8)
            with m.at(0, -0.016, 0.006):
                m.ball(0.0065, "#1c1c22", sides=6)


PIANO = {**at_wall(189, 0, 0.21), "turn": 97}
DRUMS = {"x": -1.4, "y": -1.25, "turn": 38}


def party(m):
    """An old piano, drums and a guitar round an orange rug, under a ball of mirrors and strings of lights."""
    with m.at(*RUG):
        home.braided_rug(m, 0.72, 0.46)
    for x, y in ((-0.3, 0.16), (0.24, 0.17), (-0.08, -0.2), (0.45, -0.16)):
        m.spot("dance", RUG[0] + x, RUG[1] + y, 0.012)
    with m.at(**PIANO):
        upright_piano(m)
        with m.at(0.25, 0.02, 0.69):
            candle(m)
        with m.at(-0.28, 0.02, 0.69, turn=8):
            study.lying(m, 0.2, 0.15, 0.02, "#b8453c", 3)
            with m.at(z=0.02):
                mug(m, "#5aa845", 0.03)
        with m.at(0, -0.46):
            f.stool(m, "#c9202c", "play", turn=180, leg="#5a2a20")
    with m.at(**DRUMS):
        m.lathe(
            [(0.49, 0), (0.495, 0.006), (0.47, 0.01), (0.43, 0.01), (0, 0.01)],
            lambda face: "#5b6fa6" if math.hypot(*face.calc_center_median().xy) < 0.43 else "#a9bbdf",
            sides=36,
        )
        with m.at(z=0.01):
            drums(m, head="#f4f3f0", letters="#c0222c", brass="#f2c52e")
        with m.at(0, 0.28, 0.01):  # so near and so high that the sticks reach the drums
            m.lathe([(0.15, 0), (0.155, 0.012), (0.155, 0.125), (0.145, 0.14), (0, 0.14)], "#c9202c", sides=24)
            m.spot("drum", z=0.14)
    with m.at(-1.98, -1.02, turn=58):
        home.guitar_on_stand(m)
    with m.at(2.2, 0.56):
        home.ficus(m, 0.92)
    a, up = math.radians(118), 0.93
    x, y, z = on_dome(a, up, -0.03)
    ball = (x, y, z - 0.72)
    m.tube([(x, y, z), (x, y, z - 0.6)], 0.006, "#7b8092", sides=5)
    with m.piece("mirrorBall", *ball), m.at(*ball):
        mirror_ball(m)
    with m.at(*ball):
        m.moving("mirrorLight")
    f.string_lights(m, HOOKS, BULB_COLORS, 0.7)
    for hook in HOOKS:
        with m.at(*hook):
            m.ball(0.016, "#8a5a34", sides=6)


RUG = (-0.72, -0.57, 0.0)


def mirror_ball(m, r=0.13):
    """In small tiles of many greys and a few colors, that shine."""
    m.ball(r - 0.004, "#59606e", sides=20)
    with m.at(z=r - 0.004):
        m.cyl(0.03, 0.03, "#8d929c", sides=12)
    rows, around, luck = 10, 20, Random(5)
    for j in range(rows):
        low, high = (math.pi * ((j + t) / rows - 0.5) for t in (0.06, 0.94))
        for k in range(around):
            a, b = (math.tau * (k + t) / around for t in (0.06, 0.94))
            tile = [[(r * math.cos(v) * math.cos(u), r * math.cos(v) * math.sin(u), r * math.sin(v)) for u in (a, b)] for v in (low, high)]
            tone = luck.random()
            color = ("#ffd0f0", "#c8f0ff", "#fff2c0")[k % 3] if tone > 0.8 else mixed("#7a8296", "#ffffff", tone)
            m.sheet(tile, color, material="glow")


def in_front(m):
    """The map rug with a pet's basket, its bowl and toys, two at a board game, and what the guests have brought."""
    with m.at(0.22, -1.52, turn=4):
        home.map_rug(m, 0.98, 0.62)
    with m.at(0.98, -1.66):
        with m.at(scale=0.72):
            pet_bed(m, 0.24)
        m.spot("petHome", z=0.06, turn=-8)
    m.spot("pet", 0.724, -1.606, turn=78)
    with m.at(1.22, -1.68, scale=0.55):
        bowl(m, "#3f9ac8", "#8fd0ec", "#2a6a94")
    with m.at(1.26, -1.83), m.at(z=0.045):
        m.ball(0.045, "#ff7a3c", sides=14)
        m.ring(0.0445, 0.004, "#fff0d0")
    with m.at(0.76, -1.86, turn=-30):
        for s in (-1, 1):  # a bone to chew
            m.tube([(-0.04, 0, 0.014), (0.04, 0, 0.014)], 0.011, "#f2e8d0", sides=7)
            for t in (-1, 1):
                with m.at(s * 0.045, t * 0.011, 0.014):
                    m.ball(0.015, "#f2e8d0", sides=8)


def by_the_fire(m):
    """A board game on a low box between two cushions."""
    x, y = GAME
    with m.at(x, y):
        m.box(0.27, 0.27, 0.1, home.PINE, bevel=0.012)
        with m.at(z=0.1):
            m.box(0.25, 0.25, 0.012, "#7a3f1c", bevel=0.004)
            for i, k in itertools.product(range(6), repeat=2):
                with m.at(-0.0917 + 0.0367 * i, -0.0917 + 0.0367 * k, 0.0125):
                    m.sheet([[(a, b, 0) for a in (-0.018, 0.018)] for b in (-0.018, 0.018)], ("#f4e6c8", "#2f6a4a")[(i + k) % 2])
            for k, (i, j) in enumerate(((0, 1), (1, 4), (2, 0), (4, 5), (5, 2), (3, 3), (4, 1), (1, 2))):
                with m.at(-0.0917 + 0.0367 * i, -0.0917 + 0.0367 * j, 0.0127):
                    m.lathe([(0.013, 0), (0.013, 0.01), (0.007, 0.016), (0.009, 0.026), (0, 0.032)], ("#d94b3a", "#fbfbf6")[k % 2], sides=9)
        for s, color in ((-1, "#e9a82f"), (1, "#3f8a8a")):
            with m.at(s * 0.33, 0, turn=-s * 90):
                study.padded(
                    m, 0.26, 0.26, 0.075, color, 5 + s, buttons=((0, 0),), piping=mixed(color, "#201008", 0.35), soft=0.6, coarse=1.5
                )
                m.spot("game", z=0.075)


GAME = (0.01, 0.63)


def gifts(m):
    """What the guests have brought: a heap of presents in front, with balloons tied to the largest."""
    with m.at(-0.55, -1.6):
        for x, y, z, w, h, color, ribbon, turn in (
            (0, 0, 0, 0.21, 0.15, "#8a5ac0", "#ffd84a", 14),
            (0.21, -0.05, 0, 0.15, 0.12, "#e8463c", "#ffffff", -20),
            (0.02, 0.01, 0.15, 0.13, 0.1, "#4bb8c8", "#ffffff", -16),
            (-0.19, -0.07, 0, 0.13, 0.17, "#f2b632", "#d8322e", 32),
        ):
            with m.at(x, y, z, turn=turn):
                looped_present(m, w, h, color, ribbon)
        for x, y, h, color in ((-0.1, 0.05, 0.22, "#ff5a4a"), (-0.06, 0.09, 0.35, "#ffc93a"), (-0.13, 0.1, 0.29, "#4aa8f0")):
            with m.at(x, y, 0.1):
                home.balloon(m, color, h, (x + 0.09) * 3)


def reading(m):
    """The red chair by the fire, under a lamp on a long bow."""
    with m.at(0.72, 0.93, turn=-20):
        home.plush_chair(m, "read")
    with m.at(1.02, 1.08, turn=-60):
        home.arc_lamp(m, 1.02, 0.34)
    with m.at(1.27, 0.98, turn=20):
        study.pile(m, ("#3f8a6a", "#e8a83a", "#7d45b5"), 5)


def build(m):
    floor(m)
    dome(m)
    ice_row(m)
    with m.at(**DOOR, scale=DOOR_SCALE):
        way_in(m)
    with m.at(**WINDOW, scale=1.18):
        window(m)
    stovepipe(m)
    with m.at(*FIRE):
        wood_stove(m)
    with m.at(0.6, 1.24):
        firewood(m)
    by_the_door(m)
    kitchen(m)
    tables(m)
    by_the_window(m)
    tv_corner(m)
    bed(m)
    party(m)
    in_front(m)
    by_the_fire(m)
    gifts(m)
    reading(m)
    snapshots(m)
    with m.at(**on_wall(174, 1.05, 0.19)):
        poster(m, 0.36, 0.44, ("#f6a83a", "#f7dc7a"), "#7d45b5", band_poster)
    with m.at(**on_wall(33, 0.98, 0.17)):
        poster(m, 0.33, 0.4, ("#7fd0f0", "#d9f2fa"), "#e9d8a0", surf_poster)
    with m.at(**on_wall(97, 1.12, 0.13)):
        d.clock(m, 0.13, rim="#c9202c")
    ways(m)


def ways(m):
    """Where penguins walk: in from the door, along the middle of the room, and between the rug and the sofa to the front."""
    x, y = DOOR["x"], DOOR["y"]
    m.aisle(
        (x - 0.85, y + 0.65),  # beyond the reach of the door
        (x - 0.1, y + 0.08),
        (-1.72, 0.42),
        (-1.4, -0.06),
        (-0.2, -0.05),
        (0.36, 0.16),
        (0.36, -0.6),
        (0.36, -1.1),
        (-0.3, -1.14),
    )
    m.side_way("kitchen", (-1.62, 0.36), (-1.5, 0.6), (-1.1, 0.61), (-0.69, 0.7))
    m.side_way("left", (-1.24, 0.0))
    m.side_way("right", (-0.56, 0.0))
    m.side_way("game", (0.1, 0.2), (-0.04, 0.33))
    m.side_way("bed", (0.64, 0.34), (0.95, 0.52), (1.26, 0.56))
    m.side_way("television", (0.58, -1.3), (1.16, -1.33), (1.32, -0.95), (1.34, -0.42), (1.34, -0.12))
    m.side_way("basket", (0.4, -1.3), (0.46, -1.55))
    m.side_way("music", (-1.58, -0.08), (-1.58, -0.42), (-1.62, -0.74))
