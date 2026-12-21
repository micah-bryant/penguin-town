"""The dock at Christmas, after the original's Dock at its 2008 Christmas Party: a frozen pond to skate on, with a rim
of snow and skate lines scratched into it, heaps of snow on the pier with icicles along its edge, hot cocoa on the table
(an urn, a stack of cups and mugs), and a snowman in a blue scarf lifting his top hat with a stick arm. Strings of big
bulbs hang along the rope fences, on the pier's left side and along the top of the speedboat's windscreen, a wreath
stands on its bow, a candy cane by the snowboards, and the pines have bulbs and stars."""

import math

from holiday import pineTree as christmas_pine
from holiday.kit import bulbs_along, candy_cane, light_wreath
from lib import SNOW, SNOW_SHADE, inset
from models.cove import blob, rounded
from models.dock import (
    BOARDS,
    BOAT,
    BOAT_Z,
    BUOY_POSTS,
    BUOY_SAG,
    DECK,
    GROUND,
    GUNWALE,
    PIER_BACK,
    PIER_FRONT,
    PIER_POSTS,
    PIER_W,
    PIER_X,
    PINES,
    POST_TOP_Z,
    ROPE_HIGH,
    SHORE_POSTS,
    SHORE_SAG,
    TABLE,
    TABLE_TOP,
    WINDSCREEN,
    WINDSCREEN_HEIGHT,
    WINDSCREEN_TILT,
    WINDSCREEN_WIDTH,
    drift,
    icicle,
)

SNOWMAN = (0.16, 1.3)
COAL, STICK, SCARF, SCARF_DARK = "#26282e", "#6b4a32", "#2f8fe0", "#1f6db8"
STEEL, STEEL_DARK = "#c9ced6", "#8d939e"
COCOA = "#6b3a1e"


def snowman(m):
    """Three balls of snow, a blue scarf, one stick arm out and the other lifting his top hat."""
    sides = m.q(32, 6)
    for z, r in ((0.17, 0.19), (0.4, 0.14), (0.6, 0.1)):
        with m.at(z=z):
            m.ball(r, SNOW, scale=(1, 1, 0.92), sides=sides)
    with m.at(z=0.495):
        m.lathe([(0.09, 0), (0.108, 0.012), (0.108, 0.04), (0.088, 0.054)], SCARF, sides=m.q(24, 6))
    scarf_tail(m)
    for side in (-1, 1):
        with m.at(side * 0.035, -0.09, 0.63):
            m.ball(0.014, COAL, sides=m.q(10, 3))
    with m.at(0, -0.09, 0.6, tilt=90):
        m.cyl(0.018, 0.1, "#ee8d12", top=0.003, sides=m.q(10, 4))
    for z in (0.36, 0.43):
        with m.at(0, -0.136 + (z - 0.4) * 0.1, z):
            m.ball(0.015, COAL, sides=m.q(10, 3))
    # One arm out to the side, the other raised to tip his hat, which is lifted on that side.
    m.tube([(-0.12, 0, 0.42), (-0.24, -0.02, 0.48), (-0.32, -0.02, 0.5)], 0.011, STICK, sides=m.q(8, 3))
    m.tube([(-0.24, -0.02, 0.48), (-0.27, -0.02, 0.56)], 0.008, STICK, sides=m.q(8, 3))
    m.tube([(0.12, 0, 0.43), (0.22, -0.01, 0.56), (0.135, -0.01, 0.65)], 0.014, STICK, sides=m.q(8, 4))
    with m.at(0.03, 0, 0.68, lean=15):  # tipped toward the arm that holds its brim
        m.cyl(0.1, 0.014, COAL, sides=m.q(24, 6))
        with m.at(z=0.014):
            m.cyl(0.065, 0.11, COAL, top=0.07, sides=m.q(24, 6))
            m.cyl(0.068, 0.022, SCARF, sides=m.q(24, 6))


def scarf_tail(m):
    """The end of the scarf, hanging from its knot down the front of the middle ball and narrowing."""
    x, thick = -0.05, 0.012
    stations = ((0.5, -0.1, 0.05), (0.44, -0.131, 0.046), (0.37, -0.131, 0.04), (0.33, -0.115, 0.034))
    rings = [[(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y - thick, z), (x - w / 2, y - thick, z)] for z, y, w in stations]
    m.loft(rings, SCARF_DARK)


POND = [(0.22, 0.24), (0.52, 0.2), (0.74, 0.34), (0.78, 0.62), (0.7, 0.9), (0.5, 0.98), (0.27, 1.04), (0.02, 1.04)]
POND += [(-0.14, 0.86), (-0.12, 0.6), (0.04, 0.38)]
"""The ice's edge, counter-clockwise from above: in the open snow between the tubes, the snowman and the picnic table.
The dock's middle, where penguins meet, is on it, and the way in at the back runs straight across it: penguins walk
over the ice."""
POND_ICE, ICE_LIGHT, ICE_LINE = "#cfeaf6", "#e2f4fb", "#eef9fd"
ICE_TOP, LIP = 0.01, 0.018
"""The heights of the ice and of the soft lip of snow round it. Both are less than 0.02 over the island's snow, where
penguins walk across it: the decorations test checks that with UNDERFOOT, in tests/unit/walks.ts."""
SHEEN, LINES = ICE_TOP + 0.004, ICE_TOP + 0.008
"""The lighter middle of the ice and the skate lines, each a little higher than what is under it."""


def pond(m):
    """Pale blue ice set in a soft white lip of snow, a lighter sheen in its middle, and loops scratched by skates."""
    edge = rounded(POND)[:: m.q(1, 2)]
    rings = [[(x, y, z) for x, y in inset(edge, by)] for by, z in ((-0.12, GROUND - 0.004), (-0.06, LIP), (0.0, ICE_TOP))]

    def paint(face):  # ice only across the top; the lip's slopes, inside and out, are snow
        if face.normal.z > 0.99 and abs(face.calc_center_median().z - ICE_TOP) < 0.001:
            return POND_ICE
        return SNOW if face.normal.z > 0.3 else SNOW_SHADE

    m.loft(rings, paint)
    middle = (sum(x for x, _ in edge) / len(edge), sum(y for _, y in edge) / len(edge))
    sheen = [(middle[0] + (x - middle[0]) * 0.45 + 0.05, middle[1] + (y - middle[1]) * 0.35 + 0.06) for x, y in edge]
    blob(m, sheen, SHEEN, ICE_LIGHT)
    # Skate lines, near white: a loop, a figure of eight and two open curves, each somewhere else on the ice.
    for cx, cy, rx, ry, turn, start, end, eight in (
        (0.42, 0.7, 0.26, 0.17, 20, 0, 360, False),
        (0.24, 0.5, 0.16, 0.09, -35, 0, 360, True),
        (0.5, 0.42, 0.18, 0.12, 10, 200, 340, False),
        (0.18, 0.84, 0.2, 0.12, -15, 30, 220, False),
    ):
        a, closed = math.radians(turn), end - start == 360
        count = m.q(48, 12) * (end - start) // 360
        path = []
        for k in range(count + (0 if closed else 1)):
            t = math.radians(start + (end - start) * k / count)
            x, y = rx * math.sin(t), ry * (math.sin(2 * t) if eight else math.cos(t))
            path.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
        ribbon(m, path, 0.008, LINES, ICE_LINE, closed)


def ribbon(m, path, width, z, color, closed):
    """A flat strip `width` wide along a path of points, facing up, joined round to its start if `closed`."""
    left, right = [], []
    for i, (x, y) in enumerate(path):
        (ax, ay), (bx, by) = (path[i - 1], path[(i + 1) % len(path)]) if closed else (path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)])
        length = math.hypot(bx - ax, by - ay) or 1
        nx, ny = -(by - ay) / length * width / 2, (bx - ax) / length * width / 2
        right.append((x - nx, y - ny, z))
        left.append((x + nx, y + ny, z))
    if closed:
        right, left = [*right, right[0]], [*left, left[0]]
    m.sheet([right, left], color)


def cocoa(m):
    """On the picnic table: an urn of hot cocoa at one end, a stack of paper cups and three mugs."""
    with m.at(0.28, 0.05, TABLE_TOP):
        m.cyl(0.065, 0.02, STEEL_DARK, sides=m.q(16, 6))
        with m.at(z=0.02):
            m.cyl(0.055, 0.16, STEEL, sides=m.q(16, 6))
        with m.at(z=0.18):
            m.cyl(0.058, 0.025, COAL, top=0.03, sides=m.q(16, 6))
            with m.at(z=0.025):
                m.ball(0.018, COAL, sides=m.q(8, 3))
        with m.at(0, -0.055, 0.05, tilt=90):
            m.cyl(0.012, 0.04, COAL, sides=m.q(8, 4))
        handle(m, (0, 0.055, 0.17), (0, 0.055, 0.09), 0.03, 0.008, COAL)
    cups = m.q(6, 1)  # one tall cup on the web
    with m.at(0.12, 0.08, TABLE_TOP):  # cups stacked one inside the next
        for k in range(cups):
            with m.at(z=0.22 * k / cups):
                m.cyl(0.03, 0.22 / cups + 0.004, "#f4f4f0", top=0.036, sides=m.q(12, 6))
    for x, y in ((-0.2, -0.1), (0.03, -0.11), (0.0, 0.1)):
        with m.at(x, y, TABLE_TOP):
            m.cyl(0.03, 0.06, "#f4f4f0", sides=m.q(12, 5))
            with m.at(z=0.052):
                m.cyl(0.025, 0.009, COCOA, sides=m.q(12, 5))
            if m.q(True, False):  # too small to see on the web
                handle(m, (0.028, 0, 0.048), (0.028, 0, 0.014), 0.018, 0.005, "#f4f4f0")


def handle(m, top, bottom, reach, radius, color):
    """A handle bowing out by `reach` from a side, from `top` down to `bottom`."""
    (x, y, high), (_, _, low) = top, bottom
    out = (x / (abs(x) + abs(y)), y / (abs(x) + abs(y)))
    bow = [
        (x + out[0] * reach * share, y + out[1] * reach * share, high + (low - high) * t)
        for t, share in ((0, 0), (0.2, 1), (0.8, 1), (1, 0))
    ]
    m.tube(bow, radius, color, sides=m.q(6, 3))


def icicles(m, a, b, count):
    """Icicles hanging under an edge of the pier's planks, from a to b."""
    for k in range(count):
        t = (k + 0.5) / count
        with m.at(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, DECK - 0.02):
            icicle(m, 0.05 + 0.035 * ((k * 7) % 3) / 2)


def build(m):
    # Snow on the planks of the pier, away from the middle that penguins walk along and the spots they sit on.
    left = PIER_X - PIER_W / 2
    with m.at(left + 0.14, -0.78, DECK):
        drift(m, 0.24, 0.42, 0.12, 1, sides=m.q(20, 7))
    with m.at(left + 0.12, -1.1, DECK):
        drift(m, 0.22, 0.22, 0.05, 2, sides=m.q(20, 6))
    # A layer of snow along the pier's front and left edges, as thin as a rug, hanging over them with icicles below.
    front, right, end = PIER_FRONT, PIER_X + PIER_W / 2, PIER_BACK - 0.3
    with m.at(PIER_X, front + 0.05, DECK):
        m.snow(PIER_W + 0.03, 0.12, 0.014, drip=0.04, seed=3, corner=0.3)
    with m.at(left + 0.06, (front + end) / 2, DECK):
        m.snow(0.14, end - front + 0.02, 0.014, drip=0.04, seed=4, corner=0.3)
    icicles(m, (left, front - 0.02), (right, front - 0.02), m.q(9, 5))
    icicles(m, (left - 0.01, front), (left - 0.01, end), m.q(12, 6))

    # Bulbs along the pier's left side, from beside the boat's bow back to the shore, shoreward of where penguins step
    # aboard.
    back_left = [(x, y) for x, y in PIER_POSTS if x < PIER_X and y > BOAT[1] + 0.2]
    bulbs_along(m, [(x, y, POST_TOP_Z - 0.03) for x, y in back_left], droop=0.06, start=1)
    # And along the ropes between the posts on the shore.
    for posts, droop, start in ((SHORE_POSTS, SHORE_SAG, 0), (BUOY_POSTS, BUOY_SAG, 3)):
        bulbs_along(m, [(x, y, ROPE_HIGH) for x, y in posts], droop=droop, start=start, wire=False)

    # Bulbs on the top of the speedboat's windscreen.
    bx, by = BOAT
    windscreen = by + WINDSCREEN - WINDSCREEN_HEIGHT * math.sin(math.radians(WINDSCREEN_TILT))
    top = BOAT_Z + GUNWALE + 0.02 + WINDSCREEN_HEIGHT * math.cos(math.radians(WINDSCREEN_TILT))
    half = WINDSCREEN_WIDTH / 2
    bulbs_along(m, [(bx - half, windscreen, top), (bx + half, windscreen, top)], droop=0.0, wire=False, spacing=m.q(0.09, 0.11))
    # A wreath on the boat's bow, in front of the windscreen.
    with m.at(bx, by + 0.42, BOAT_Z + GUNWALE + 0.08):
        light_wreath(m, 0.055)

    pond(m)
    with m.at(*TABLE):
        cocoa(m)
    with m.at(*SNOWMAN, turn=-10):
        snowman(m)
    x, y, _, _ = BOARDS[0]
    with m.at(x - 0.22, y - 0.08):  # between the tubes and the boards, away from the walk to the shore
        candy_cane(m, 0.34, 0.018, hook_to=1, steps=m.q(36, 8), stripe=m.q(3, 2), sides=m.q(10, 4))
    for x, y, size in PINES:
        with m.at(x, y, scale=size):
            christmas_pine.build(m)
