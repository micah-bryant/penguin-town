"""The log cabin of the forest at Christmas, after the original's Christmas Party of 2008: open to the front, with snow
heaped on its roof, a red wing chair, a blue-green Christmas tree with presents, a rug, and a fire under a garland. An old
camera on its three legs stands before it, by an arrow on a striped post, for a picture of whoever is in the chair. It
stands on the island only at Christmas: AT_CHRISTMAS in src/sim/layout.ts."""

import itertools
import math

from holiday.kit import BULBS, bulb_at, gift
from lib import SNOW, SNOW_SHADE, sag

BARK, BARK_DARK, PLANK = "#a5632f", "#7f471f", "#d6a659"
END, END_RING, POST = "#fff4cf", "#e6cc96", "#f2dcac"
STONE, STONE_DARK, COBBLE = "#a3a4a8", "#5c5d63", "#54555b"
HEARTH = "#a89a8d"
CHAIR, CHAIR_SHADE, CHAIR_DARK = "#fb211a", "#d81512", "#8e0808"
RUG, RUG_MIDDLE, RUG_RIM = "#ab2f31", "#842628", "#741719"
FIR, FIR_DARK, FIR_SHADE, TINSEL = "#31bdb5", "#28a5a0", "#1f8c88", "#f2ffff"
GREEN, BERRY, BOW = "#1f7a2c", "#ffffff", "#7c1420"
CYAN, WIRE = "#2fe0ea", "#26332a"
CAMERA_WOOD, IRON, SIGN = "#8a4524", "#4a4a50", "#ea1414"

SIDE, FRONT, BACK = 1.55, -0.72, 1.12
"""Where the middles of the side walls are, and the front and the back of the cabin."""
LOG, LOGS = 0.18, 5
"""How thick the logs are, from the middle, and how many lie on each other."""
BEHIND = 0.15
"""How far those of the side walls stick out behind, which closes the corners."""
TALL = 2 * LOG * LOGS
FLOOR = 0.04

CHAIR_AT, CHAIR_TURN = (-0.8, 0.0), 40
TREE_AT = (-0.28, 0.62)
FIRE_AT, FIRE_TURN = (0.88, 0.56), -24
CAMERA_AT = (0.7, -0.98)


def ribbon(m, path, wide, color):
    """A band `wide` high along a path, seen from its front: for what is too thin to need another side."""
    m.sheet([[(x, y, z + up) for x, y, z in path] for up in (-wide / 2, wide / 2)], color)


def walls(m):
    sides = m.q(28, 7)
    thick = LOG * 1.09  # with few sides they would not quite touch, and let the light through
    for k in range(LOGS):
        z = LOG * (2 * k + 1)
        for side in (-1, 1):
            # Their sawn ends show at the front, with a ring in the wood, and stick out behind over the back wall's.
            length = BACK + BEHIND - FRONT + 0.03 * math.sin(k * 2.3 + side)
            with m.at(side * SIDE, BACK + BEHIND, z, tilt=90):

                def paint(face, length=length):
                    if abs(face.normal.z) < 0.9:
                        return BARK if face.normal.y > -0.5 else BARK_DARK
                    x, y, _ = face.calc_center_median()
                    return END_RING if 0.09 < math.hypot(x, y) < 0.13 else END

                m.loft(
                    [
                        [(r * math.cos(a), r * math.sin(a), up) for a in (2 * math.pi * (i + 0.5) / sides for i in range(sides))]
                        for r, up in ((thick, 0), (thick, length), (LOG * 0.72, length), (LOG * 0.52, length))
                    ],
                    paint,
                )
    # The back wall, from both sides: each log is three facets.
    for face, y in ((1, BACK), (-1, BACK + 0.05)):
        rows = []
        for k in range(LOGS):
            for up, out in ((0.02, 0), (0.1, 0.07), (0.26, 0.07), (0.34, 0)):
                rows.append([(face * x, y - face * out, 2 * LOG * k + up) for x in (-SIDE, SIDE)])
        m.sheet(rows, lambda f: BARK if abs(f.normal.z) < 0.3 else BARK_DARK)
    for side in (-1, 1):
        with m.at(side * (SIDE - 0.21), FRONT + 0.03):
            m.box(0.08, 0.1, TALL, POST)
    # A floor of planks, each another shade.
    planks = 7
    wide = 2 * SIDE / planks
    m.box(2 * SIDE - 0.2, BACK - FRONT + 0.06, FLOOR - 0.004, BARK_DARK)
    for k in range(planks):
        x = -SIDE + wide * k
        rows = [[(x + 0.006, y, FLOOR), (x + wide - 0.006, y, FLOOR)] for y in (FRONT, BACK)]
        m.sheet(rows, (PLANK, "#e0b266", "#cc9b4f")[k % 3])


def eave(x):
    """How low the snow hangs over the front: in waves, lower at the ends."""
    return TALL + 0.02 - 0.1 * math.sin(x * 3.3 + 0.6) - 0.06 * math.sin(x * 7.1) - 0.1 * (abs(x) / SIDE) ** 4


def edge_of_snow(x):
    """How far to the front the snow hangs over."""
    return FRONT - 0.24 - 0.04 * math.sin(x * 5)


def roof(m):
    """Snow heaped over a roof that slopes to the front and the back."""
    with m.at(0, FRONT + 0.02, TALL):
        m.box(2 * SIDE - 0.1, 0.14, 0.16, BARK_DARK)
    n = m.q(40, 11)
    edge = SIDE + 0.32
    rings = []
    for k in range(n + 1):
        x = -edge + 2 * edge * k / n
        end = min(1, (edge - abs(x)) / 0.3)
        round_off = math.sqrt(1 - (1 - end) ** 2) if end < 1 else 1
        heap = 0.1 * math.sin(x * 2.7 + 1.1) + 0.06 * math.sin(x * 6.3)
        low = eave(x)
        front = edge_of_snow(x)
        ring = (
            (front + 0.16, low + 0.04),
            (front + 0.03, low),
            (front - 0.03, low + 0.16),
            (front + 0.16, low + 0.42 + heap * 0.4),
            (-0.2, 2.3 + heap),
            (0.2, 2.5 + heap * 1.4),
            (0.62, 2.32 + heap * 0.6),
            (BACK + 0.24, 1.95),
            (BACK + 0.2, 1.7 + 0.05 * math.sin(x * 4.4 + 2) + 0.03 * math.sin(x * 9)),
        )
        my, mz = 0.2, 2.0
        size = 0.55 + 0.45 * round_off
        rings.append([(x, my + (y - my) * size, mz + (z - mz) * size) for y, z in ring])
    m.loft(rings[::-1], lambda f: SNOW if f.normal.z > 0.25 else SNOW_SHADE, smooth=True)
    # Icicles, and a string of bulbs, all of one blue.
    for x, long in ((0.66, 0.55), (0.55, 0.2), (0.83, 0.26), (-1.12, 0.2)):
        with m.at(x, FRONT - 0.22, eave(x) + 0.02, tilt=180):
            m.lathe([(0.05, 0), (0, long)], "#dcecf8", sides=m.q(12, 4), open_ends=(True, False))
    hooks = [(x, FRONT - 0.31, eave(x) + 0.16) for x in (-1.5, -0.75, 0.05, 0.75, 1.5)]
    path = [(x, edge_of_snow(x) - 0.05, z) for x, _, z in sag(hooks, 0.09, m.q(6, 3))]
    ribbon(m, path, 0.02, WIRE)
    for a, b in itertools.pairwise(path):
        with m.at((a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2 - 0.05):
            bulb_at(m, 0.043, CYAN)


def cobbles(m, spots):
    """Round stones set in a wall that faces the front: how far to the right, how high, and how large."""
    for x, z, r in spots:
        with m.at(x, 0.004, z, tilt=90):
            m.lathe([(r, 0), (0, 0.025)], COBBLE, sides=m.q(14, 6), squash=1.25, open_ends=(True, False), smooth=False)


def chimney(m):
    with m.at(0.82, 0.42, 2.1):
        m.box(0.6, 0.5, 1.0, STONE, top=(0.92, 0.92))
        with m.at(0, -0.255, tilt=-1.2):
            cobbles(m, ((-0.17, 0.48, 0.09), (0.13, 0.56, 0.12), (-0.13, 0.75, 0.11), (0.15, 0.85, 0.09)))
        with m.at(0.305, turn=90):
            cobbles(m, ((-0.1, 0.55, 0.11), (0.1, 0.8, 0.1)))
        with m.at(-0.305, turn=-90):
            cobbles(m, ((0.08, 0.55, 0.12), (-0.1, 0.8, 0.1)))
        with m.at(z=1.0):
            m.snow(0.6, 0.5, 0.12, drip=0.05, seed=2, detail=0.6)


def scroll(m, r, long):
    """The rolled end of an arm or a wing, along Y, with its spiral at the front."""
    with m.at(0, long / 2, 0, tilt=90):
        m.cyl(r, long, CHAIR, sides=m.q(24, 7), open_ends=(True, False))
        for share, up, color, sides in ((0.66, 0.008, CHAIR_DARK, 7), (0.4, 0.016, CHAIR, 5)):
            with m.at(z=long):
                m.lathe([(r * share, up / 2), (0, up)], color, sides=m.q(16, sides), smooth=False, open_ends=(True, False))


SEAT = 0.34
"""How high the top of the chair's cushion is, where penguins sit in src/sim/plans/props.ts."""


SIDE_OF_CHAIR = [(-0.33, 0.05), (0.3, 0.05), (0.33, 1.02), (-0.04, 1.02), (0.02, 0.84), (0.06, 0.66), (-0.02, 0.5), (-0.33, 0.45)]
"""From its front, along the foot, as (how far back, how high)."""


def wing_chair(m):
    """A wing chair with rolled arms and rolled wings."""
    with m.at(0, 0.02, 0.03):
        m.box(0.62, 0.56, 0.18, CHAIR_SHADE)
    with m.at(0, -0.06, SEAT - 0.14):
        m.box(0.45, 0.56, 0.14, CHAIR, bevel=0.03, top=(0.94, 0.92))
    for side in (-1, 1):
        # A side in one sweep: the arm, up along the back, and out to a wing beside the head.
        with m.at(side * 0.29 + 0.055, turn=90):
            m.slab(SIDE_OF_CHAIR, 0.11, CHAIR_SHADE, back_face=True)
        with m.at(side * 0.32, -0.03, 0.45):
            scroll(m, 0.11, 0.66)
        with m.at(side * 0.34, 0.12, 0.98):
            scroll(m, 0.11, 0.34)
    back = [(-0.29, 0.2), (0.29, 0.2), (0.3, 0.98), (0.2, 1.05), (0, 1.07), (-0.2, 1.05), (-0.3, 0.98)]
    with m.at(0, 0.2, tilt=-4):
        m.slab(back, 0.13, CHAIR, back_face=True)


def is_in_chair(x, y):
    """Whether something on the tree, so far from its middle, would stick out of the chair before it."""
    x, y = TREE_AT[0] + x - CHAIR_AT[0], TREE_AT[1] + y - CHAIR_AT[1]
    a = math.radians(CHAIR_TURN)
    return abs(x * math.cos(a) + y * math.sin(a)) < 0.46 and y * math.cos(a) - x * math.sin(a) < 0.36


def tree(m):
    """A blue-green fir in five tiers with ragged edges, wound with pale tinsel, full of lights and baubles."""
    tiers = ((0.24, 0.66, 0.64), (0.52, 0.57, 0.58), (0.8, 0.47, 0.54), (1.08, 0.36, 0.5), (1.36, 0.25, 0.48))
    m.cyl(0.07, 0.3, BARK_DARK, sides=m.q(10, 5))
    for k, (z, r, h) in enumerate(tiers):
        n = m.q(28, 14)
        ring = []
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * k) / n
            out = r * (1.08 if i % 2 else 0.8)
            while is_in_chair(out * math.cos(a), out * math.sin(a)):
                out *= 0.9
            back = BACK - TREE_AT[1] - 0.08  # it stands against the wall
            ring.append((out * math.cos(a), min(back, out * math.sin(a)), z - (0.07 if i % 2 else -0.04)))
        m.loft(
            [ring, [(0, 0, z + h)]], lambda f: FIR_SHADE if f.normal.y > 0 else FIR if f.normal.x < 0 else FIR_DARK, open_ends=(True, False)
        )
        if k > 3:
            continue
        # Only round the front, as the back is by the wall.
        count = m.q(12, 6)
        arc = [math.radians(-195 + 210 * i / count) for i in range(count + 1)]
        reach = r * 0.86
        path = [(reach * math.cos(a), reach * math.sin(a), z + 0.13 + 0.05 * math.sin(a * 1.5 + k)) for a in arc]
        path = [(x, y, up) for x, y, up in path if not is_in_chair(x, y)]
        for end in (0, -1):  # tucked into the boughs
            x, y, up = path[end]
            path[end] = (x * 0.75, y * 0.75, up)
        ribbon(m, path, 0.065, TINSEL)
        for i in range(m.q(8, 5)):
            a = math.radians(-180 + 180 * (i + 0.3 + 0.4 * (k % 2)) / m.q(8, 5))
            if is_in_chair(r * 0.97 * math.cos(a), r * 0.97 * math.sin(a)):
                continue
            with m.at(r * 0.97 * math.cos(a), r * 0.97 * math.sin(a), z + 0.04):
                bulb_at(m, 0.026, (*BULBS, "#a9d3f2")[(i * 3 + k) % 8])
        a = math.radians((-118 if k else -80) + 57 * (k % 2) + 8 * k)
        with m.at(r * 0.9 * math.cos(a), r * 0.9 * math.sin(a), z + 0.09):
            m.lathe([(0, -0.042), (0.042, 0), (0, 0.042)], "#a9d3f2", sides=m.q(12, 5))


def presents(m):
    for x, y, turn, w, h, color, ribbon in (
        (-0.22, -0.06, 25, 0.24, 0.15, "#dd78a8", "#6a2fb0"),
        (0.0, 0.13, -14, 0.17, 0.13, "#d81f1f", "#f6c431"),
        (0.24, 0.26, 12, 0.18, 0.17, "#2c63d8", "#f6c431"),
    ):
        with m.at(x, y, FLOOR, turn=turn):
            gift(m, w, w * 0.8, h, color, ribbon, knot=color != "#dd78a8")


def bow(m, size):
    """Two flat loops and a knot, facing the front."""
    for side in (-1, 1):
        loop = [(0, 0), (side * 0.5 * size, -0.3 * size), (side * 0.5 * size, 0.3 * size)]
        tail = [(0, 0), (side * 0.1 * size, -0.6 * size), (side * 0.32 * size, -0.5 * size)]
        for outline in (loop, tail):
            m.slab(outline if side > 0 else outline[::-1], size * 0.1, BOW)


def fireplace(m):
    """A stone hearth that widens to its foot, with an arched mantel, a garland on it and a big fire inside."""
    for side in (-1, 1):
        with m.at(side * 0.43, 0.12):
            left, right = (-0.19, 0.1) if side < 0 else (-0.13, 0.13)
            m.slab([(left, 0), (right, 0), (0.1, 0.8), (-0.1, 0.8)], 0.2, HEARTH)
            cobbles(m, ((0, 0.15, 0.085), (0.03, 0.37, 0.07), (-0.03, 0.57, 0.08)))
    n = m.q(12, 6)
    top = [(0.62 * math.cos(math.pi * k / n), 0.78 + 0.24 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    with m.at(0, 0.06):
        m.slab(top, 0.26, STONE_DARK)
    with m.at(0, 0.2, 0.98):
        m.box(0.5, 0.2, 0.95, HEARTH, top=(0.9, 1))
    # The bricks inside, lit by the fire.
    with m.at(0, 0.36):
        m.slab([(-0.34, 0), (0.34, 0), (0.34, 0.8), (-0.34, 0.8)], 0.02, "#e8bd48", material="glow")
    with m.at(0, 0.1, FLOOR):
        m.box(0.7, 0.5, 0.02, "#6b5a3a")
    for k, (a, b) in enumerate((((-0.26, 0.2), (0.2, 0.26)), ((-0.18, 0.28), (0.27, 0.18)), ((-0.05, 0.16), (0.1, 0.3)))):
        m.tube([(*a, 0.1 + 0.03 * k), (*b, 0.1 + 0.03 * (2 - k))], 0.04, BARK_DARK, sides=m.q(10, 4))
    for x, y, r, h, color in (
        (0.03, 0.27, 0.23, 0.62, "#ff9417"),
        (-0.07, 0.21, 0.17, 0.42, "#ffd21f"),
        (0.11, 0.2, 0.14, 0.5, "#ffd21f"),
        (0.02, 0.12, 0.14, 0.3, "#fffbe0"),
    ):
        with m.at(x, y, 0.13):
            m.lathe(
                [(r * 0.6, 0), (r, h * 0.24), (r * 0.55, h * 0.62), (0, h)],
                color,
                sides=m.q(14, 5),
                material="glow",
                open_ends=(True, False),
            )
    # The garland along the mantel, white berries in it, and four dark red bows.
    hooks = [(-0.55, 0.02, 0.95), (0, -0.02, 0.86), (0.55, 0.02, 0.95)]
    path = sag(hooks, 0.12, m.q(6, 3))
    m.tube(path, 0.065, GREEN, sides=m.q(10, 5))
    for k, (x, y, z) in enumerate(path):
        with m.at(x + 0.03, y - 0.065, z + (0.035 if k % 2 else -0.03)):
            m.lathe([(0, -0.03), (0.03, 0), (0, 0.03)], BERRY, sides=4, material="glow")
    for x, y, z in path[:: (len(path) - 1) // 3]:
        with m.at(x, y - 0.08, z):
            bow(m, 0.2)


def camera(m):
    """An old wooden camera on three legs, its lens toward the chair."""
    top = 0.44
    for a in (90, 210, 330):
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.tube([(0.2 * x, 0.2 * y, 0), (0.03 * x, 0.03 * y, top)], 0.018, "#8f9096", sides=m.q(8, 3))
    with m.at(z=top):
        m.box(0.36, 0.2, 0.035, "#6d1f14")
        with m.at(0.1, 0, 0.035):
            m.box(0.12, 0.17, 0.2, CAMERA_WOOD)
        with m.at(-0.02, 0, 0.05):  # the bellows
            m.box(0.13, 0.13, 0.15, "#cbb98c")
        with m.at(-0.12, 0, 0.035):
            m.box(0.05, 0.17, 0.19, CAMERA_WOOD)
        with m.at(-0.14, 0, 0.13, lean=-90):
            m.cyl(0.05, 0.08, IRON, sides=m.q(16, 6), open_ends=(True, False))
        with m.at(0.1, 0.05, 0.235):  # the flash
            m.box(0.02, 0.02, 0.1, IRON)
            with m.at(-0.03, 0, 0.1, lean=-14):
                m.box(0.24, 0.13, 0.03, IRON)


def sign(m):
    """A red arrow on a post striped red and white, pointing to the camera."""
    bands = 5
    for k in range(bands):
        with m.at(z=0.5 * k / bands):
            m.cyl(0.035, 0.5 / bands, "#ea1414" if k % 2 == 0 else "#ffffff", sides=m.q(12, 5), open_ends=(True, k < bands - 1))
    with m.at(0, -0.05, 0.64, lean=-4):
        m.slab([(-0.4, 0), (-0.2, -0.17), (-0.2, -0.1), (0.3, -0.12), (0.3, 0.12), (-0.2, 0.1), (-0.2, 0.17)], 0.04, SIGN, back_face=True)
        with m.at(0.04, -0.002, 0):
            m.text("SMILE!", 0.12, "#2a0606", depth=0.004, bold=0.0, width=0.44)


def build(m):
    walls(m)
    roof(m)
    chimney(m)
    n = m.q(40, 16)
    for z, across, deep, color in ((0.052, 0.88, 0.46, RUG_RIM), (0.056, 0.82, 0.41, RUG), (0.06, 0.5, 0.2, RUG_MIDDLE)):
        # Only its top, as it is as good as flat.
        rows = [
            [(0.16 + s * across * math.sqrt(1 - t * t), -0.22 + t * deep, z) for s in (-1, 1)]
            for t in (-math.cos(math.pi * k / (n // 2)) * 0.999 for k in range(n // 2 + 1))
        ]
        m.sheet(rows, color)
    with m.at(*CHAIR_AT, 0.01, turn=CHAIR_TURN):
        wing_chair(m)
    with m.at(*TREE_AT, FLOOR):
        tree(m)
    presents(m)
    with m.at(*FIRE_AT, turn=FIRE_TURN):
        fireplace(m)
    with m.at(*CAMERA_AT, turn=-8):
        camera(m)
    with m.at(1.55, -0.98):
        sign(m)
    # Snow blown against its foot at both ends.
    for x, y, long, deep, h in ((-1.45, -0.86, 0.7, 0.42, 0.2), (1.5, -0.8, 0.66, 0.42, 0.14)):
        with m.at(x, y):
            drift(m, long, deep, h)


def drift(m, long, deep, h):
    sides = m.q(24, 8)
    angles = [2 * math.pi * k / sides for k in range(sides)]
    rings = [[(r * long / 2 * math.cos(a), r * deep / 2 * math.sin(a), up * h) for a in angles] for r, up in ((1, 0), (0.7, 0.75))]
    m.loft([*rings, [(0, 0, h)]], SNOW, smooth=True, open_ends=(True, False))
