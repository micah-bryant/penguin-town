"""The dock: a wooden pier on snow-capped posts running out into the sea, a stack of inner tubes and two snowboards in
the snow on the shore, and a picnic table and a bench inland. The speedboat that lies beside the pier is a model of its
own, blender/models/speedboat.py, since it goes out on the sea.

It stands on the island's own shore, which swells out under it (coastRadius in src/sim/coast.ts): the snow is at 0 and
ends about y = -1, and the sea is at SEA."""

import math

from lib import SEA_LEVEL, SNOW, SNOW_SHADE, sag
from models.cove import FOAM, ROCK, ROCK_LIGHT

from models import bench, pineTree

PLANK, PLANK_DARK, BEAM, POST, POST_TOP = "#93704f", "#7d5c40", "#5e4330", "#6e5038", "#8a6a4c"
ROPE = "#cdb57e"
STRIPE = "#d42a2f"
IRON = "#26282e"
ICE = "#e8f4fc"

SIZE = 1.5
"""How large it stands on the island beside this model: its size in src/sim/catalog.ts."""
SEA = SEA_LEVEL / SIZE
"""The top of the sea, in the units of this model."""
GROUND = -0.006
"""Where things on the snow begin: just under it, so that no gap shows."""
DECK = 0.08
"""The top of the pier's planks, a step up from the snow."""
PIER_X, PIER_W, PIER_FRONT, PIER_BACK = -1.22, 1.05, -2.93, -0.15
PIER_POSTS = [(PIER_X + s * (PIER_W / 2 - 0.02), y) for y in (PIER_FRONT + 0.1, -1.2, -0.3) for s in (-1, 1)]
POST_TOP_Z = DECK + 0.24
POST_FOOT = SEA - 0.25
"""How far down the posts reach, under the water."""
BOAT = (-2.28, -2.1)
"""Where the middle of the speedboat is while it lies in the sea beside the pier, its bow toward the shore: BERTH in
src/sim/boat.ts."""
CLEATS_ALONG = (-0.075, 0.6)
"""How far along the boat its cleats are, that ropes run to from the bollards."""
BOLLARDS = tuple((-1.62, BOAT[1] + y) for y in CLEATS_ALONG)
TUBES = (0.72, -0.28)
BOARDS = ((1.38, -0.5, -8, 12), (1.8, -0.42, 6, 24))  # x, y, lean and turn of the yellow and the pink
BOARD_SCALE = 1.45
TABLE = (1.5, 1.3)
TABLE_TOP, TABLE_SEAT, TABLE_REACH = 0.34, 0.19, 0.38
BENCH, BENCH_SCALE = (-2.1, 1.45), 0.8
"""Facing the shore end of the pier, its seat 0.188 high."""
LANTERN = (0.12, -0.62)
"""On the snow by the shore, between the pier and the tubes."""
SHORE_POSTS, SHORE_SAG = ((2.2, -0.45), (2.38, 0.12), (2.46, 0.7), (2.5, 1.32)), 0.08
BUOY_POSTS, BUOY_SAG = ((-2.2, 0.38), (-1.92, -0.1)), 0.05
"""Two fences of short posts, with how far the rope between each pair sags."""
ROPE_HIGH = 0.3
PINES = ((-2.5, 2.5, 1.0), (2.58, 2.02, 0.8))
ROCKS = ((0.3, -1.5, 0.27), (0.8, -1.72, 0.2), (2.66, -1.7, 0.27), (-2.62, -0.55, 0.26), (1.75, -2.3, 0.34))
"""At the water's edge, and the largest out in the sea: x, y and how big."""


def ripples(m):
    """Round the posts at the front of the pier."""
    for x, y in PIER_POSTS[:2]:
        with m.at(x, y, SEA + 0.004):
            m.lathe([(0.158, 0), (0.144, 0)], FOAM, sides=m.q(48, 14), open_ends=(True, True))


def hoop(m, r, thick, color, sides):
    """A ring like Model.ring, lying flat, with as many `sides` round it as asked: `r` to the middle of the tube."""
    n = m.q(16, 6)
    turns = [math.pi + 2 * math.pi * k / n for k in range(n + 1)]
    m.lathe([(r + thick * math.cos(a), thick + thick * math.sin(a)) for a in turns], color, sides=sides, open_ends=(True, True))


def post(m, x, y, top, size, icicles=0, foot=0.0):
    """A square wooden post from `foot` up to `top` with a cap of snow, and icicles hanging from the cap."""
    with m.at(x, y):
        with m.at(z=foot):
            m.box(size, size, top - foot, POST, bevel=0.018)
        with m.at(z=top - 0.03):
            m.box(size + 0.006, size + 0.006, 0.03, POST_TOP)
        with m.at(z=top):
            m.snow(size * 1.45, size * 1.45, size * 0.5, drip=size * 0.3, seed=x * 3 + y, corner=0.38, detail=0.6)
        for k in range(icicles):
            a = math.radians(-120 + 60 * k)
            with m.at(size * 0.72 * math.cos(a), size * 0.72 * math.sin(a), top - 0.03):
                icicle(m, 0.11 + 0.045 * (k % 2))


def icicle(m, length):
    """Hanging down from the origin, narrowing to a point."""
    with m.at(tilt=180):
        m.cyl(0.021, length, ICE, top=0.001, sides=m.q(8, 3))


def pier(m):
    """Planks across two beams, on posts that stand in the sea and up past the deck, its end resting on the snow."""
    length = PIER_BACK - PIER_FRONT
    middle = (PIER_BACK + PIER_FRONT) / 2
    for s in (-1, 1):
        with m.at(PIER_X + s * (PIER_W / 2 - 0.07), middle - 0.04, DECK - 0.15):
            m.box(0.09, length - 0.09, 0.115, BEAM)
    with m.at(PIER_X, PIER_FRONT + 0.07, DECK - 0.17):
        m.box(PIER_W, 0.09, 0.12, BEAM)
    count = round(length / 0.185)
    step = length / count
    for k in range(count):
        with m.at(PIER_X + 0.01 * (-1) ** k, PIER_FRONT + step * (k + 0.5), DECK - 0.04):
            m.box(PIER_W + 0.02, step - 0.018, 0.04, (PLANK, PLANK_DARK)[k % 2])
    for k, (x, y) in enumerate(PIER_POSTS):
        front = k < 2
        post(m, x, y, POST_TOP_Z + (0.05 if front else 0), 0.2 if front else 0.15, icicles=(3, 3, 1, 1, 0, 0)[k], foot=POST_FOOT)
    # A crate at the shore end, with snow on its lid.
    with m.at(PIER_X - 0.32, PIER_BACK - 0.47, DECK, turn=8):
        m.box(0.27, 0.27, 0.24, "#b98a4e", bevel=0.015)
        for s in (-1, 1):
            with m.at(-s * 0.09, -0.139, 0.03, lean=s * 45):
                m.box(0.035, 0.008, 0.255, "#8c6232")
        with m.at(z=0.24):
            m.snow(0.3, 0.3, 0.08, drip=0.045, seed=2, corner=0.4, detail=0.6)
    with m.at(PIER_X - 0.32, PIER_BACK - 0.84, DECK - 0.005):  # and a low drift on the planks before it, by the edge
        drift(m, 0.32, 0.22, 0.07, seed=3, sides=m.q(20, 10))
    # Bollards along the boat's side, a coil of rope by the one nearer the shore.
    for x, y in BOLLARDS:
        with m.at(x, y, DECK):
            m.cyl(0.065, 0.1, IRON, top=0.05, sides=m.q(16, 8))
            with m.at(z=0.1):
                m.cyl(0.088, 0.045, IRON, top=0.055, sides=m.q(16, 8))
    with m.at(BOLLARDS[1][0] + 0.09, BOLLARDS[1][1] + 0.18, DECK):
        hoop(m, 0.07, 0.018, ROPE, sides=m.q(28, 10))


def tube_stack(m):
    """Inner tubes, blue under two red ones, 0.42 high."""
    for k, color in enumerate(("#3d55b8", "#d8323a", "#e03c3c")):
        with m.at(0.016 * (-1) ** k, 0.018 * k, GROUND + k * 0.138, turn=11 * k):
            hoop(m, 0.225, 0.073, color, sides=m.q(40, 16))


def snowboard(m, color, decorate):
    """Standing up in the snow facing -Y, its bottom buried: rounded at both ends and a little narrower at the waist."""
    length, half = 0.66, 0.1
    n = m.q(32, 16)
    outline = []
    for a in (2 * math.pi * (k + 0.5) / n for k in range(n)):
        c, s = math.cos(a), math.sin(a)
        along = math.copysign(abs(s) ** 0.5, s)  # squarish, so the ends are round and the sides long
        outline.append((half * math.copysign(abs(c) ** 0.5, c) * (0.88 + 0.12 * abs(along)), length / 2 * (1 + along)))
    with m.at(0, 0.015):
        m.slab(outline, 0.03, color, back_face=True)
    with m.at(0, -0.002):
        decorate()


def yellow_board(m):
    def arrow():
        m.slab([(-0.014, 0.12), (0.014, 0.12), (0.014, 0.42), (-0.014, 0.42)], 0.004, "#2f3e9e")
        m.slab([(-0.055, 0.4), (0.055, 0.4), (0, 0.5)], 0.004, "#2f3e9e")
        for z in (0.12, 0.2):
            m.slab([(-0.06, z), (0, z + 0.05), (0.06, z), (0.06, z + 0.035), (0, z + 0.085), (-0.06, z + 0.035)], 0.004, "#7a52c8")

    snowboard(m, "#f4dc3c", arrow)


def pink_board(m):
    def stripes():
        for x in (-0.03, 0.03):
            m.slab([(x - 0.008, 0.06), (x + 0.008, 0.06), (x + 0.008, 0.56), (x - 0.008, 0.56)], 0.004, "#ffffff")
        m.slab([(-0.05, 0.3), (0.05, 0.3), (0.05, 0.36), (-0.05, 0.36)], 0.004, STRIPE)

    snowboard(m, "#f29ab8", stripes)


def drift(m, w, d, h, seed=0.0, sides=None):
    """A low heap of snow, standing on the ground."""
    n = sides or m.q(20, 8)
    rings = []
    for share, z in ((1.0, 0), (0.75, h * 0.7), (0.35, h)):
        rings.append(
            [
                (w / 2 * share * math.cos(a) * (1 + 0.1 * math.sin(3 * a + seed)), d / 2 * share * math.sin(a), z)
                for a in (2 * math.pi * (k + 0.5) / n for k in range(n))
            ]
        )
    m.loft(rings, lambda f: SNOW if f.normal.z > 0.3 else SNOW_SHADE, smooth=True)


def picnic_table(m):
    """A table of planks with a bench along each side, on legs that meet under the table in an A."""
    length, legs = 1.1, 0.4
    with m.at(z=TABLE_TOP - 0.05):
        for k in range(3):
            with m.at(0, (k - 1) * 0.13):
                m.box(length, 0.12, 0.05, (PLANK, PLANK_DARK)[k % 2])
    for s in (-1, 1):
        with m.at(0, s * TABLE_REACH, TABLE_SEAT - 0.045):
            m.box(length, 0.15, 0.045, PLANK_DARK)
        for x in (-legs, legs):
            m.tube([(x, s * (TABLE_REACH - 0.04), GROUND), (x, 0, TABLE_TOP - 0.05)], 0.028, BEAM, sides=m.q(8, 4))
            m.tube([(x, s * TABLE_REACH, GROUND), (x, s * TABLE_REACH, TABLE_SEAT - 0.045)], 0.028, BEAM, sides=m.q(8, 4))
    for x in (-legs, legs):
        with m.at(x, 0, TABLE_SEAT - 0.1):
            m.box(0.045, TABLE_REACH * 2 + 0.09, 0.045, BEAM)


def rope_posts(m, posts, sag_by):
    """Short posts with a rope swung between them, ROPE_HIGH at the posts."""
    for x, y in posts:
        post(m, x, y, ROPE_HIGH + 0.055, 0.1)
    m.tube(sag([(x, y, ROPE_HIGH) for x, y in posts], sag_by, m.q(8, 4)), 0.017, ROPE, sides=m.q(6, 3))


def lantern(m):
    """On a wooden post with an arm, lit all day."""
    x, y = LANTERN
    post(m, x, y, 0.98, 0.1)
    with m.at(x, y):
        m.tube([(0, 0, 0.84), (-0.24, 0, 0.88)], 0.022, BEAM, sides=4)
        with m.at(-0.21, 0, 0.62):
            m.cyl(0.07, 0.025, IRON, sides=6)
            with m.at(z=0.025):
                m.cyl(0.052, 0.12, "#ffe08a", sides=6, material="glow")
            with m.at(z=0.145):
                m.cyl(0.085, 0.07, IRON, top=0.015, sides=6)


def lifebuoy(m):
    """Red and white, standing up and facing -Y."""

    def paint(face):
        middle = face.calc_center_median()
        return STRIPE if math.atan2(middle.y, middle.x) % (math.pi / 2) < 0.78 else "#f6f2ea"

    with m.at(tilt=90), m.at(z=-0.048):
        hoop(m, 0.142, 0.048, paint, sides=16)


def rock(m, r, seed):
    """A lumpy dark rock, slanted and wider than it is high."""
    n = m.q(9, 6)

    def ring(share, z, shift=0.0):
        return [
            (
                r * share * (1 + 0.22 * math.sin(3 * a + seed) + 0.1 * math.sin(5 * a - seed)) * math.cos(a) + shift,
                r * share * (1 + 0.18 * math.sin(2 * a + seed * 1.7)) * math.sin(a) * 0.85,
                z * (1 + 0.25 * math.sin(a + seed)),
            )
            for a in (2 * math.pi * (k + 0.3) / n for k in range(n))
        ]

    rings = [ring(1.0, 0.0), ring(1.08, r * 0.38), ring(0.72, r * 0.78, r * 0.08), [(r * 0.15, r * 0.05, r * 0.95)]]
    m.loft(rings, lambda f: ROCK_LIGHT if f.normal.z > 0.55 else ROCK)


def build(m):
    ripples(m)
    pier(m)
    lantern(m)
    with m.at(*TUBES):
        tube_stack(m)
    for (x, y, lean, turn), board in zip(BOARDS, (yellow_board, pink_board)):
        with m.at(x, y, 0, turn=turn), m.at(lean=lean, scale=BOARD_SCALE):
            board(m)
        with m.at(x, y + 0.015, GROUND - 0.01):
            drift(m, 0.46, 0.31, 0.12, seed=x)
    with m.at(*TABLE):
        picnic_table(m)
    with m.at(*BENCH, turn=90, scale=BENCH_SCALE):
        bench.build(m)
    rope_posts(m, SHORE_POSTS, SHORE_SAG)
    rope_posts(m, BUOY_POSTS, BUOY_SAG)
    with m.at(BUOY_POSTS[1][0], BUOY_POSTS[1][1] - 0.1, 0.21):
        lifebuoy(m)
    for x, y, r in ROCKS:
        with m.at(x, y, SEA - 0.1):
            rock(m, r, seed=x * 5 + y)
    for x, y, size in PINES:
        with m.at(x, y, scale=size):
            pineTree.build(m)
    with m.at(-0.4, 2.3, GROUND - 0.01):
        drift(m, 0.65, 0.42, 0.075, seed=1)
