"""The dock: a wooden pier on snow-capped posts stepping out into a bay, a red and white speedboat tied up beside it, a
stack of inner tubes and two snowboards in the snow on the shore, and a picnic table and a bench inland."""

import math

from lib import SNOW, SNOW_SHADE, curve, sag
from models.cove import FOAM, ROCK, ROCK_LIGHT, WATER, WATER_LIGHT, blob, rounded

from models import bench, pineTree

PLANK, PLANK_DARK, BEAM, POST, POST_TOP = "#93704f", "#7d5c40", "#5e4330", "#6e5038", "#8a6a4c"
ROPE = "#cdb57e"
HULL, HULL_SHADE, STRIPE, SEAT, SEAT_DARK, COCKPIT = "#f7f7f4", "#d6dbe4", "#d42a2f", "#d8262e", "#a51d23", "#3f434c"
IRON = "#26282e"
ICE = "#e8f4fc"

GROUND = 0.03
"""The top of the snow the dock stands on, where penguins walk."""
DECK = 0.15
"""The top of the pier's planks."""
PIER_X, PIER_W, PIER_FRONT, PIER_BACK = -0.72, 0.72, -1.22, 0.8
PIER_POSTS = [(PIER_X + s * (PIER_W / 2 - 0.02), y) for y in (PIER_FRONT + 0.05, -0.35, 0.42) for s in (-1, 1)]
POST_TOP_Z = DECK + 0.15
BOAT = (-1.47, -0.66)
"""The middle of the boat at the water; its bow points back, toward the shore."""
GUNWALE = 0.21
"""The top of the hull and of the cockpit floor; the rail round the cockpit stands 0.025 higher."""
CUSHION = 0.04
"""How high the boat's cushions are over its floor: low enough to step over."""
FRONT_SEATS, BACK_SEAT, WINDSCREEN = -0.05, -0.37, 0.31
"""How far along the boat its seats and the foot of its windscreen are, from its middle toward the bow."""
WINDSCREEN_TILT, WINDSCREEN_HEIGHT, WINDSCREEN_WIDTH = 30, 0.16, 0.38
"""It leans back toward the stern by the tilt, in degrees."""
BOLLARDS = ((-1.02, -1.08), (-1.02, -0.24))
TUBES = (0.55, -0.16)
BOARDS = ((1.0, -0.34, -8, 12), (1.27, -0.27, 6, 24))  # x, y, lean and turn of the yellow and the pink
TABLE = (1.25, 0.82)
TABLE_TOP, TABLE_SEAT, TABLE_REACH = 0.38, 0.235, 0.33
BENCH = (-1.38, 1.12)
"""Facing the shore end of the pier, its seat 0.17 high."""
SHORE_POSTS, SHORE_SAG = ((0.76, -0.76), (1.27, -0.8), (1.8, -0.78)), 0.05
BUOY_POSTS, BUOY_SAG = ((-1.85, 0.66), (-1.42, 0.72)), 0.03
"""Two fences of short posts, with how far the rope between each pair sags."""
ROPE_HIGH = 0.23
PINES = ((-1.78, 1.3, 0.45), (1.76, 1.26, 0.5))

# The water's edge, counter-clockwise from above: a bay at the front left, running on along the front.
BAY = [(-1.86, 0.36), (-1.9, -0.5), (-1.84, -1.3), (-1.2, -1.44), (0.0, -1.45), (1.0, -1.45), (1.62, -1.42), (1.84, -1.28)]
BAY += [(1.86, -1.05), (1.55, -0.88), (0.95, -0.86), (0.45, -0.7), (0.2, -0.32), (0.08, 0.16), (-0.28, 0.46), (-0.9, 0.55), (-1.5, 0.54)]


def inset(points, by):
    """The outline moved `by` inward (outward if negative), each point along the normal of the line between its two
    neighbours."""
    result = []
    for i, (x, y) in enumerate(points):
        (ax, ay), (bx, by_) = points[i - 1], points[(i + 1) % len(points)]
        nx, ny = -(by_ - ay), bx - ax  # pointing inward for a counter-clockwise outline
        length = math.hypot(nx, ny) or 1
        result.append((x + nx / length * by, y + ny / length * by))
    return result


def ground(m):
    """Snow over the whole footprint, and the bay set into it, with a foamy edge."""
    corner = m.q(10, 4)
    outline = []
    for cx, cy, start in ((1.66, -1.16, -90), (1.66, 1.16, 0), (-1.66, 1.16, 90), (-1.66, -1.16, 180)):
        outline += [
            (cx + 0.32 * math.cos(math.radians(start + 90 * k / corner)), cy + 0.32 * math.sin(math.radians(start + 90 * k / corner)))
            for k in range(corner + 1)
        ]
    m.loft(
        [[(x, y, 0) for x, y in outline], [(x * 0.995, y * 0.99, GROUND) for x, y in outline]],
        lambda f: SNOW if f.normal.z > 0.5 else SNOW_SHADE,
    )
    edge = rounded(BAY)
    for by, z, color in ((0.0, 0.034, FOAM), (0.035, 0.038, WATER_LIGHT), (0.1, 0.042, WATER)):
        blob(m, inset(edge, by), z, color)
    # Ripples round the posts and the boat.
    for x, y in [p for p in PIER_POSTS if p[1] < 0.3] + [(BOAT[0], BOAT[1] - 0.58)]:
        with m.at(x, y, 0.042):
            m.ring(0.09, 0.004, FOAM)


def post(m, x, y, top, size=0.1, icicles=0):
    """A square wooden post `top` high with a cap of snow, and icicles hanging from the cap."""
    with m.at(x, y):
        m.box(size, size, top, POST, bevel=0.012)
        with m.at(z=top - 0.02):
            m.box(size + 0.006, size + 0.006, 0.02, POST_TOP)
        with m.at(z=top):
            m.snow(size + 0.05, size + 0.05, 0.06, drip=0.05, seed=x * 3 + y, corner=0.45, detail=0.6)
        for k in range(icicles):
            a = math.radians(-120 + 60 * k)
            with m.at((size / 2 + 0.01) * math.cos(a) * 1.3, (size / 2 + 0.01) * math.sin(a) * 1.3, top - 0.02):
                icicle(m, 0.07 + 0.03 * (k % 2))


def icicle(m, length):
    """Hanging down from the origin, narrowing to a point."""
    with m.at(tilt=180):
        m.cyl(0.014, length, ICE, top=0.001, sides=m.q(8, 3))


def pier(m):
    """Planks across two beams, on posts that stand up past the deck, resting on a bank of snow at the shore."""
    length = PIER_BACK - PIER_FRONT
    middle = (PIER_BACK + PIER_FRONT) / 2
    with m.at(PIER_X, 0.82, GROUND - 0.01):  # the bank of snow its end rests on, behind the water's edge
        drift(m, 0.74, 0.32, DECK - 0.05, sides=m.q(20, 10))
    for s in (-1, 1):
        with m.at(PIER_X + s * (PIER_W / 2 - 0.05), middle, DECK - 0.1):
            m.box(0.06, length, 0.075, BEAM)
    with m.at(PIER_X, PIER_FRONT + 0.05, DECK - 0.12):
        m.box(PIER_W, 0.06, 0.08, BEAM)
    count = round(length / 0.12)
    step = length / count
    for k in range(count):
        with m.at(PIER_X + 0.008 * (-1) ** k, PIER_FRONT + step * (k + 0.5), DECK - 0.026):
            m.box(PIER_W + 0.02, step - 0.014, 0.026, (PLANK, PLANK_DARK)[k % 2])
    for k, (x, y) in enumerate(PIER_POSTS):
        front = y < PIER_FRONT + 0.1
        post(m, x, y, POST_TOP_Z + (0.03 if front else 0), 0.11 if front else 0.09, icicles=3 if front else (1 if k < 4 else 0))
    # A crate at the back, with snow on its lid.
    with m.at(PIER_X - 0.2, 0.58, DECK, turn=8):
        m.box(0.17, 0.17, 0.15, "#b98a4e", bevel=0.01)
        for s in (-1, 1):
            with m.at(0, -0.087, 0.075, lean=s * 45):
                m.box(0.2, 0.006, 0.025, "#8c6232")
        with m.at(z=0.15):
            m.snow(0.17, 0.17, 0.05, drip=0.03, seed=2, corner=0.4, detail=0.6)
    with m.at(PIER_X - 0.2, 0.4, DECK - 0.005):  # and a low drift on the planks before it, by the edge
        drift(m, 0.2, 0.14, 0.045, seed=3, sides=m.q(20, 10))
    # Bollards along the boat's side, a coil of rope by one.
    for x, y in BOLLARDS:
        with m.at(x, y, DECK):
            m.cyl(0.04, 0.07, IRON, top=0.032, sides=m.q(14, 6))
            with m.at(z=0.07):
                m.cyl(0.05, 0.025, IRON, top=0.03, sides=m.q(14, 6))
    with m.at(BOLLARDS[0][0] + 0.1, BOLLARDS[0][1] + 0.12, DECK):
        m.ring(0.045, 0.012, ROPE)


def hull_ring(half, keel, chine, stripe, top):
    """A cross section of the hull, from the left gunwale round under the keel to the right one."""
    side = [(-half, top), (-half, stripe + 0.035), (-half, stripe), (-half * 0.9, chine), (-half * 0.35, keel + 0.01)]
    return [*side, (0, keel), *[(-x, z) for x, z in reversed(side)]]


def boat(m):
    """A speedboat in white with a red stripe: two seats behind a windscreen and a bench of cushions at the stern."""
    stations = [(-0.55, 0.22, 0.03), (-0.2, 0.245, 0.0), (0.14, 0.23, 0.0), (0.36, 0.17, 0.03), (0.5, 0.08, 0.08)]
    rings = []
    for y, half, keel in stations:
        rise = 0.02 * max(0, y) / 0.5
        rings.append([(x, y, z) for x, z in hull_ring(half, keel, 0.07, 0.13 + rise * 0.5, GUNWALE + rise)])
    rings.append([(0, 0.58, GUNWALE + 0.03)])
    rings = [ring[::-1] for ring in rings]

    def paint(face):
        z = face.calc_center_median().z
        if 0.125 < z < 0.175 and abs(face.normal.z) < 0.6:
            return STRIPE
        return HULL if face.normal.z > -0.2 else HULL_SHADE

    m.loft(rings, paint)
    # The cockpit, from the stern to the windscreen.
    with m.at(0, -0.17, GUNWALE):
        m.box(0.4, 0.68, 0.006, COCKPIT)
    for s in (-1, 1):  # the gunwale round it
        with m.at(s * 0.215, -0.17, GUNWALE):
            m.box(0.035, 0.7, 0.025, HULL)
    # The two seats at the front, with low backs leaning back, so a penguin sits on the front of the cushion clear of
    # them. Penguins step aboard between the seats and the dashboard.
    for x in (-0.1, 0.1):
        with m.at(x, FRONT_SEATS, GUNWALE):
            m.box(0.14, 0.16, CUSHION, SEAT, bevel=0.012)
            with m.at(0, -0.085, CUSHION - 0.01, tilt=12):
                m.box(0.14, 0.035, 0.09, SEAT, bevel=0.012)
    with m.at(0, BACK_SEAT, GUNWALE):  # the bench at the stern: three cushions and their backs on a dark frame
        m.box(0.38, 0.24, CUSHION - 0.01, SEAT_DARK)
        with m.at(0, -0.11, 0.0, tilt=14):
            m.box(0.38, 0.03, 0.12, SEAT_DARK)
        for k in (-1, 0, 1):
            with m.at(k * 0.122, 0.02, 0.0):
                m.box(0.108, 0.19, CUSHION, SEAT, bevel=0.02)
            with m.at(k * 0.122, -0.095, 0.03, tilt=14):
                m.box(0.108, 0.04, 0.1, SEAT, bevel=0.015)
    # A dashboard with a wheel, under the windscreen, which leans back over it.
    half = WINDSCREEN_WIDTH / 2
    with m.at(0, WINDSCREEN - 0.05, GUNWALE):
        m.box(WINDSCREEN_WIDTH - 0.02, 0.08, 0.07, HULL)
        with m.at(-0.1, -0.025, 0.07, tilt=60):
            m.ring(0.035, 0.008, IRON)
    with m.at(0, WINDSCREEN, GUNWALE + 0.02):
        with m.at(tilt=WINDSCREEN_TILT):
            m.box(WINDSCREEN_WIDTH, 0.014, WINDSCREEN_HEIGHT, "#a6d8ee")
            with m.at(z=WINDSCREEN_HEIGHT):
                m.tube([(-half - 0.01, 0, 0), (half + 0.01, 0, 0)], 0.012, HULL, sides=m.q(8, 4))
        lean = math.radians(WINDSCREEN_TILT)
        top = (-WINDSCREEN_HEIGHT * math.sin(lean), WINDSCREEN_HEIGHT * math.cos(lean))
        for s in (-1, 1):  # struts up its sides to the top
            m.tube([(s * half, 0.02, 0), (s * half, *top)], 0.012, HULL, sides=m.q(8, 4))
    # A green light on the bow, and a cleat for the rope on the side.
    with m.at(0, 0.52, GUNWALE + 0.04):
        m.ball(0.022, "#3fd06a", sides=m.q(10, 5), material="glow")
    for y in (-0.42, 0.42):
        with m.at(0.215, y * 0.95, GUNWALE + 0.025):
            m.box(0.03, 0.08, 0.02, "#b8bcc4")


def tube_stack(m):
    """Inner tubes, blue under two red ones, 0.36 high."""
    for k, color in enumerate(("#3d55b8", "#d8323a", "#e03c3c")):
        with m.at(0.01 * (-1) ** k, 0.012 * k, GROUND + k * 0.108, turn=20 * k):
            m.ring(0.15, 0.056, color)


def snowboard(m, color, decorate):
    """Standing up in the snow facing -Y, its bottom buried: rounded at both ends and a little narrower at the waist."""
    length, half = 0.66, 0.1
    n = m.q(32, 12)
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
    length = 0.8
    with m.at(z=TABLE_TOP - 0.035):
        for k in range(3):
            with m.at(0, (k - 1) * 0.11):
                m.box(length, 0.1, 0.035, (PLANK, PLANK_DARK)[k % 2])
    for s in (-1, 1):
        with m.at(0, s * TABLE_REACH, TABLE_SEAT - 0.03):
            m.box(length, 0.11, 0.03, PLANK_DARK)
        for x in (-0.3, 0.3):
            m.tube([(x, s * 0.3, GROUND), (x, 0, TABLE_TOP - 0.035)], 0.018, BEAM, sides=m.q(8, 4))
            m.tube([(x, s * TABLE_REACH, GROUND), (x, s * TABLE_REACH, TABLE_SEAT - 0.03)], 0.018, BEAM, sides=m.q(8, 4))
    for x in (-0.3, 0.3):
        with m.at(x, 0, TABLE_SEAT - 0.07):
            m.box(0.03, TABLE_REACH * 2 + 0.06, 0.03, BEAM)


def rope_posts(m, posts, sag_by):
    """Short posts with a rope swung between them, ROPE_HIGH at the posts."""
    for x, y in posts:
        post(m, x, y, ROPE_HIGH + 0.04, 0.06)
    m.tube(sag([(x, y, ROPE_HIGH) for x, y in posts], sag_by, m.q(8, 3)), 0.011, ROPE, sides=m.q(6, 3))


def lifebuoy(m):
    """Red and white, standing up and facing -Y."""
    with m.at(tilt=90), m.at(z=-0.035):
        m.ring(
            0.085,
            0.035,
            lambda f: STRIPE if math.atan2(f.calc_center_median().y, f.calc_center_median().x) % (math.pi / 2) < 0.78 else "#f6f2ea",
        )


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
    ground(m)
    pier(m)
    with m.at(*BOAT):
        boat(m)
    # Ropes from the bollards to the boat's cleats.
    for (x, y), end in zip(BOLLARDS, (-0.42, 0.42)):
        tie = (BOAT[0] + 0.215, BOAT[1] + end * 0.95, GUNWALE + 0.03)
        low = ((x + tie[0]) / 2, (y + tie[1]) / 2, DECK - 0.05)
        m.tube(curve([(x, y, DECK + 0.06), low, tie], m.q(8, 5)), m.q(0.011, 0.015), ROPE, sides=m.q(6, 4))
    with m.at(*TUBES):
        tube_stack(m)
    for (x, y, lean, turn), board in zip(BOARDS, (yellow_board, pink_board)):
        with m.at(x, y, 0, turn=turn), m.at(lean=lean):
            board(m)
        with m.at(x, y + 0.01, GROUND - 0.01):
            drift(m, 0.3, 0.2, 0.08, seed=x)
    with m.at(*TABLE):
        picnic_table(m)
    with m.at(*BENCH, turn=90, scale=0.72):
        bench.build(m)
    rope_posts(m, SHORE_POSTS, SHORE_SAG)
    rope_posts(m, BUOY_POSTS, BUOY_SAG)
    with m.at(BUOY_POSTS[1][0], BUOY_POSTS[1][1] - 0.045, 0.16):
        lifebuoy(m)
    # Rocks along the water's edge, as on the original's shore.
    for x, y, r in (
        (-1.76, 0.5, 0.15),
        (-1.6, 0.58, 0.1),
        (0.26, -0.6, 0.13),
        (0.38, -0.78, 0.09),
        (1.8, -0.88, 0.11),
        (1.0, -0.84, 0.08),
        (-1.8, -1.3, 0.11),
    ):
        with m.at(x, y, -0.02):
            rock(m, r, seed=x * 5 + y)
    for x, y, size in PINES:
        with m.at(x, y, scale=size):
            pineTree.build(m)
    with m.at(0.02, 1.22, GROUND - 0.01):
        drift(m, 0.42, 0.28, 0.05, seed=1)
