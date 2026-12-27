"""The shape of the Pirate Ship, which the building on the island and its deck as a room share: the lines of the hull, and planks,
rails and rows of posts that follow them.

It lies along X, its bow at +X and its front side at -Y, and is measured in the room's units: its low deck is at 0.
"""

import itertools
import math
from random import Random

from lib import curve
from mathutils import Vector
from rough import mixed, patchy

STERN, BOW = -3.35, 3.3
HIGH = 0.34
"""How high the decks at both ends are over the one in the middle, which lies between the bulkheads."""
BULKHEADS = (-1.45, 1.5)
SEA = -1.05
KEEL = SEA - 0.25
"""As far down as the hull is made."""

PLANKS = ("#8d5744", "#7b4b3b", "#7c5b41", "#93614a", "#6d4436", "#835a41")
"""The hull's red browns."""
INNER = ("#6d463d", "#5e3a34", "#77504a")
"""The boards inside its walls, and those before the high decks."""
DARK = "#3a211b"
"""What is seen between planks."""
PALE, PALE_DARK = "#e8cd9b", "#c8a36a"
RED, RED_DARK = "#b0673f", "#8a4a30"
GOLD = "#f2c12c"
IRON, IRON_LIGHT = "#5c5f68", "#8d9099"

HALF = ((-3.35, 1.16), (-2.9, 1.3), (-2.3, 1.42), (-1.4, 1.52), (-0.3, 1.56), (0.8, 1.54), (1.6, 1.42), (2.2, 1.2), (2.7, 0.88))
HALF += ((3.05, 0.55), (3.24, 0.24), (3.3, 0.0))


def through(points, x):
    """How high a line through points (x, height) is at `x`: level at every one, and soft between them."""
    if x <= points[0][0]:
        return points[0][1]
    for (x1, a), (x2, b) in itertools.pairwise(points):
        if x <= x2:
            t = (x - x1) / (x2 - x1)
            return a + (b - a) * t * t * (3 - 2 * t)
    return points[-1][1]


_OUTLINE = curve([(x, y, 0) for x, y in HALF], 160)


def half(x):
    """How far the ship reaches from its middle line at the height of its decks."""
    for a, b in itertools.pairwise(_OUTLINE):
        if x <= b[0]:
            return a[1] + (b[1] - a[1]) * max(0.0, x - a[0]) / ((b[0] - a[0]) or 1)
    return 0.0


def sheer(x, side=-1):
    """How high the thick pale rail lies: low along the middle, so that one can step over it from the gangway, and higher at the back
    and at both ends."""
    low = 0.03 if side < 0 else 0.17
    return through(
        ((-3.35, 0.72), (-2.62, 0.62), (-2.3, 0.4), (-1.72, 0.38), (-1.3, low), (1.3, low), (1.72, 0.39), (2.4, 0.43), (3.3, 0.6)), x
    )


def swing(x):
    """How high the topmost of the long planks reaches, which all swing up toward both ends."""
    return through(((-3.35, 0.02), (-1.4, -0.01), (0, -0.01), (1.3, -0.01), (3.3, 0.24)), x)


def hull(x, z, side=-1, out=0.0):
    """A point on the hull's side, `out` before it. `x` is where it is at deck height: the bow leans forward and the stern back."""
    down = max(0.0, (0.4 - z) / (0.4 - KEEL))
    wide = half(x)
    slope = (half(min(x + 0.03, BOW)) - half(max(x - 0.03, STERN))) / 0.06
    away = math.hypot(1, slope)
    lean = -0.75 * max(0.0, (x - 1.4) / 1.9) ** 2 * down + 0.42 * max(0.0, (-2.2 - x) / 1.15) ** 1.5 * down
    return (x + lean - slope / away * out, side * (wide * (1 - 0.07 * down * down) + out / away), z)


def facing(x, out):
    """How far the carving stands out: more toward the bow, so that it faces those beside the ship and not the sea ahead."""
    return out + (0.17 * math.sin(math.pi * min(1.0, max(0.0, (x - 2.4) / 0.82)) ** 1.4) if out > 0 else 0)


def before(m, x, z, side=-1, out=0.0):
    """Where to make something that is on the hull there: with the hull behind it, as a wall that faces -Y."""
    a, b, up = (Vector(hull(*p, side, out)) for p in ((x - 0.02, z), (x + 0.02, z), (x, z + 0.04)))
    way, middle = (b - a) * -side, (a + b) / 2
    rise = up - middle
    return m.at(*middle, turn=math.degrees(math.atan2(way.y, way.x)), tilt=math.degrees(math.atan2(rise.y * -side, rise.z)) * -1)


def plank(m, xs, low, high, color, side=-1, out=0.0, thick=0.014, edge=0.007, place=hull, is_inner=False, **kw):
    """One on the hull, over the given places along it and from the height `low(x)` to `high(x)`, with worn edges. One that `is_inner`
    is seen from the deck."""
    edge_x = min(edge, (xs[-1] - xs[0]) / 6)
    ends = [xs[0], xs[0] + edge_x, *xs[1:-1], xs[-1] - edge_x, xs[-1]]
    ends = ends if (side < 0) != is_inner else ends[::-1]
    thick = -thick if is_inner else thick
    rows = []
    for k in range(4):
        row = []
        for i, x in enumerate(ends):
            a, b = low(x), high(x)
            z = (a, a + edge, b - edge, b)[k]
            row.append(place(x, z, side, out if k in (0, 3) or i in (0, len(ends) - 1) else out + thick))
        rows.append(row)
    m.sheet(rows, color, **kw)


def steps(a, b, long):
    """Places from one to another, about so far apart."""
    count = max(1, round((b - a) / long))
    return [a + (b - a) * k / count for k in range(count + 1)]


def long_planks(m, x1, x2, count, side=-1, out=0.0, long=1.2, fine=0.16, seed=0, low=SEA + 0.17):
    """Rows of planks along the hull, from the height of `swing` down to `low`, their ends not above each other."""
    luck = Random(seed)
    last = ""
    for k in range(count):

        def level(x, share):
            return swing(x) + (low - swing(x)) * share

        x = x1
        while x < x2 - 0.02:
            end = min(x2, x + long * luck.uniform(0.55, 1.3))
            end = x2 if x2 - end < 0.35 else end
            last = luck.choice([each for each in PLANKS if each != last])
            under, over = (k + 0.96) / count, (k + 0.02) / count
            xs = steps(x + 0.004, end - 0.004, fine)
            plank(m, xs, lambda x, s=under: level(x, s), lambda x, s=over: level(x, s), grained(last, luck), side, out, blend=True)
            x = end


def round_bow(x1, x2, wide):
    """Places along the hull about so far apart, measured along its side: closer in X where that turns toward the bow."""
    xs = steps(x1, x2, 0.005)
    far = [0.0]
    for a, b in itertools.pairwise(xs):
        far.append(far[-1] + math.hypot(b - a, half(b) - half(a)))
    return [next(x for x, f in zip(xs, far) if f >= at - 1e-9) for at in steps(0, far[-1], wide)]


def short_planks(m, x1, x2, low, high, side=-1, out=0.0, wide=0.14, seed=0, colors=PLANKS, places=steps, **kw):
    """Upright planks beside each other on the hull, from the height `low(x)` to `high(x)`."""
    luck, last = Random(seed), ""
    for a, b in itertools.pairwise(places(x1, x2, wide)):
        last = luck.choice([each for each in colors if each != last])
        gap = min(0.004, (b - a) / 12)
        plank(m, [a + gap, (a + b) / 2, b - gap], low, high, grained(last, luck, True), side, out, blend=True, **kw)


def skin(m, x1, x2, low, high, color, side=-1, out=0.0, fine=0.15, place=hull, is_inner=False, places=steps):
    """A plain sheet on the hull, as behind the planks."""
    xs = places(x1, x2, fine)[:: 1 if (side < 0) != is_inner else -1]
    m.sheet([[place(x, edge(x), side, out) for x in xs] for edge in (low, high)], color, smooth=True)


def rim(m, line, outline, color, open_ends=(False, False), **kw):
    """A rail along a line that goes from the stern to the bow on the front side, and on around: its outline is given as (how far outside
    the line, how high over it), counter-clockwise as seen from the stern."""
    points, rings = [Vector(p) for p in line], []
    for k, p in enumerate(points):
        way = (points[min(k + 1, len(points) - 1)] - points[max(k - 1, 0)]).normalized()
        out = Vector((way.y, -way.x, 0)).normalized()
        up = out.cross(way)
        rings.append([tuple(p + out * a + up * b) for a, b in outline[::-1]])
    m.loft(rings, color, open_ends=open_ends, smooth=True, **kw)


def around(height, x1=STERN, x2=STERN, out=0.0, fine=0.12):
    """The line at `height(x, side)` along the hull: on the front side from `x1` to the bow, and back to `x2` behind. Closer where the bow
    is round and where the rail swings."""
    xs = [x for x in _places(fine) if x > x1]
    others = [x for x in _places(fine) if x > x2]
    front = [hull(x, height(x, -1), -1, out) for x in (x1, *xs)]
    back = [hull(x, height(x, 1), 1, out) for x in (*others[::-1], x2)]
    return [*front, *back[1:]]


def _places(fine):
    """Places along the ship, up to its bow."""
    return [*steps(STERN, 2.7, fine)[1:], *steps(2.7, 3.05, 0.7 * fine)[1:], *steps(3.05, 3.26, 0.4 * fine)[1:], 3.29, BOW]


def inside(x, gap=0.06):
    """How far a deck reaches from the ship's middle line there."""
    return max(0.0, half(x) - gap)


def grained(color, luck, is_upright=False):
    """The color of a plank at a point: lighter and darker along its grain."""
    far = luck.uniform(0, 40)

    def at(p):
        along, across = (p.z, p.x + p.y) if is_upright else (p.x, p.z)
        return mixed(mixed(color, "#2e1812", 0.16), mixed(color, "#e0a27a", 0.14), patchy(along * 1.5 + far, across * 11, 1, far))

    return at
