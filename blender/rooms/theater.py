"""An old theater of carved wood: a stage behind a wide arch with two masks on it, a sunken pit with a piano, a balcony at either side and
two curved rows of red seats. What is painted on the stage, the curtain and the spotlights' beams are pieces that the game moves: see
src/render/theater.ts."""

import itertools
import math
from contextlib import contextmanager
from random import Random

import decor as d
import furniture as f
import study
from drawn import beam, cushion, dot, grained
from furniture import SEAT, D, W
from lib import curve, loop
from mathutils import Vector
from rooms.lighthouse import grand_piano
from rough import mixed, patchy
from shapes import ellipse, patch, swept
from stagecraft import loudspeaker, spotlight

H = 2.0
FRONT = -2.45
"""How high the walls are, and where the floor ends toward the viewer: farther out than in other rooms."""
STAGE = 0.26
"""How high the stage is."""
FACE, BEHIND = 0.6, 0.76
"""The front and the back of the wall with the arch."""
OPEN, SPRING, ARCH = 2.4, 1.2, 2.08
"""How far the stage opens to either side, and how high up its arch begins and ends."""
BAND = 0.42
"""How wide the carved band along the arch is."""
CLOSES = 0.84
"""Where the curtain hangs."""
MIDDLE, LANDING = 1.722, 0.56
"""How far the middle of the stage, which comes forward, goes to either side, and where the steps beside it end."""
WINGS = 3.1
"""How far to either side the room behind the arch goes."""
ACTORS = (0.3, 1.05)
"""The middle of where they act. They come from both sides, where the wall hides them: see src/sim/play.ts."""
PIT = -0.22
BALCONY = (-0.17, 0.97)
"""Where the balconies are on the side walls, and how high up their floors."""
MASKS = ((-0.28, 2.435, -7), (0.28, 2.412, 7))
"""The middles of both masks, and how far they lean."""
DOOR = (-0.94, 0.54, 0.98)
"""The middle of the way in on the left wall, and how wide and high it is: THEATER_DOOR in src/render/theater.ts."""
SEATS = (0.66, 1.1, 1.54, 1.98, 2.42)
ROWS = (-1.3, -2.1)
"""How far those of a row are to either side, and where its middle is. The rows bend toward the stage at their ends."""

DARK, TIMBER, PANEL, LIGHT = "#381a0f", "#673520", "#7c452f", "#935840"
WALL, SWIRL = "#7e5243", "#63382a"
COLUMN, COLUMN_LIGHT = "#55270f", "#7d4022"
GILT, GILT_LIGHT, GILT_DARK = "#ae8a40", "#d8b968", "#77571f"
CARPET, CARPET_DARK, THREAD = "#6e260d", "#561a08", "#a3761f"
RED, RED_DARK, RED_LIGHT = "#a3121f", "#6a0711", "#c62a34"
CLOTH, CLOTH_DARK = "#9c121c", "#5c060d"
IRON, IRON_LIGHT = "#5e6068", "#858891"
ARM, ARM_DARK = "#6b4a30", "#46301e"
SLATE, SLATE_DARK = "#3b4549", "#262d30"
APRON = ("#a5694a", "#99603f", "#b07553")
BONE, BONE_DARK = "#ece3c4", "#4a3524"


def bend(x):
    """How much nearer to the stage a row is so far from its middle."""
    return 0.05 * x * x


def edge(x):
    """Where the stage ends toward the viewer, between the steps up to it."""
    return 0.34 + 0.027 * x * x


def back_at(x):
    """How high the back of the stage is: just enough to fill the arch from low down, and not to be seen over it from high up."""
    return 0.7 + 1.12 * max(0, 1 - abs(x / 2.98) ** 2.2) ** 0.5


def opening(count=40, grow=0.0):
    """The points (x, z) of the arch from its left foot to its right one, or of a line around it."""
    top = [
        ((OPEN + grow) * math.cos(a), SPRING + (ARCH - SPRING + grow) * math.sin(a))
        for a in (math.pi * (1 - k / count) for k in range(count + 1))
    ]
    return [(-OPEN - grow, 0), *top, (OPEN + grow, 0)]


# --- carving ---


def normals(line):
    """Each point of a line (x, z) with the direction that is up from it when it leads to the right."""
    for i, (x, z) in enumerate(line):
        (ax, az), (bx, bz) = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        long = math.hypot(bx - ax, bz - az)
        yield x, z, -(bz - az) / long, (bx - ax) / long


def carved(m, line, profile, color):
    """A moulding along a line (x, z) on a wall that faces -Y. Its outline is (how far up from the line, how far out), counterclockwise."""
    m.loft([[(x + nx * up, -out, z + nz * up) for up, out in profile] for x, z, nx, nz in normals(line)], color)


def evenly(line, step):
    """Points along a line (x, z), each with the direction up from it."""
    points = list(normals(line))
    left = step / 2
    for (ax, az, nx, nz), (bx, bz, *_) in itertools.pairwise(points):
        long = math.hypot(bx - ax, bz - az)
        while left <= long:
            yield ax + (bx - ax) * left / long, az + (bz - az) * left / long, math.degrees(math.atan2(nx, nz))
            left += step
        left -= long


def lit_wood(color, light=LIGHT):
    """Wood that is lighter where it faces up or toward the viewer."""
    return lambda face: light if face.normal.z > 0.45 else color


def stud(m, r):
    """A round golden head of a nail, facing -Y."""
    with m.at(tilt=90):
        m.lathe([(r, 0), (r * 0.72, r * 0.45), (0, r * 0.62)], GILT_DARK, sides=8, smooth=True)


def cornice(m, w, z, deep=0.1, tall=0.2):
    """A ledge over a row of dentils, on a wall that faces -Y."""
    study.moulding(m, w, z, tall * 0.3, TIMBER, deep * 0.45)
    count = max(2, round(w / 0.075))
    for k in range(count):
        with m.at((k + 0.5) * w / count - w / 2, -deep * 0.3, z + tall * 0.3):
            m.box(w / count * 0.56, deep * 0.6, tall * 0.28, PANEL)
    study.moulding(m, w, z + tall * 0.58, tall * 0.16, DARK, deep * 0.72)
    study.moulding(m, w, z + tall * 0.7, tall * 0.3, LIGHT, deep)


def panel(m, w, h, seed=0, wood=PANEL):
    """A sunk panel in a frame, on a wall that faces -Y, its foot on the origin."""
    with m.at(0, -0.008):
        m.box(w, 0.016, h, DARK)
        with m.at(0, -0.006, 0.02):
            beam(m, w - 0.04, 0.02, h - 0.04, wood, seed, 0.007, 2, 1 if seed % 3 == 0 else 0, sides=("front",))
    for s in (-1, 1):
        with m.at(s * w / 2, -0.016):
            m.box(0.035, 0.042, h, lit_wood(TIMBER))
        with m.at(0, -0.016, (h if s > 0 else 0) - 0.0175):
            m.box(w + 0.035, 0.036, 0.035, LIGHT if s < 0 else lit_wood(TIMBER))


def gilded(m, r, z, up=True):
    """The capital of a column, or its foot, in golden rings."""
    rings = [
        (1.0, 0),
        (1.36, 0.015),
        (1.42, 0.055),
        (1.13, 0.1),
        (1.16, 0.135),
        (1.55, 0.2),
        (1.62, 0.24),
        (1.5, 0.27),
        (1.0, 0.27),
    ]
    with m.at(z=z):
        profile = [(r * a, b) for a, b in rings]
        m.lathe(
            profile if up else [(a, 0.27 - b) for a, b in reversed(profile)],
            lambda face: GILT_LIGHT if face.normal.z > 0.35 else GILT,
            sides=16,
        )
        for k in range(9):  # small leaves around it
            a = math.tau * k / 9
            with m.at(r * 1.22 * math.cos(a), r * 1.22 * math.sin(a), 0.16 if up else 0.11):
                m.lathe([(0, -r * 0.42), (r * 0.27, -r * 0.16), (r * 0.27, r * 0.16), (0, r * 0.42)], GILT_DARK, sides=6)


def column(m, r, h, seed=0):
    """With flutes, a golden foot and a golden capital."""
    around = 32
    flutes = [1 if k % 4 < 2 else 0.93 for k in range(around)]
    m.loft(
        [
            [(r * k * math.cos(a), r * k * math.sin(a), z) for a, k in ((math.tau * i / around, flutes[i]) for i in range(around))]
            for z in (0.2, h / 2, h - 0.2)
        ],
        lambda face: (
            mixed(COLUMN_LIGHT, COLUMN, 0.25 + 0.5 * patchy(face.calc_center_median().x * 9, seed, 1, seed))
            if face.normal.y < 0
            else COLUMN
        ),
    )
    gilded(m, r, 0, up=False)
    gilded(m, r, h - 0.27)


def spiral(x, z, r, turn, hand):
    """A curl of the pattern on the walls: the two edges of a line that gets thinner."""
    outer, inner = [], []
    for k in range(14):
        t = k / 13
        a, far, wide = turn + hand * t * 8.4, r * (1 - 0.86 * t), 0.0105 * (1 - 0.6 * t)
        outer.append((x + (far + wide) * math.cos(a), 0, z + (far + wide) * math.sin(a)))
        inner.append((x + (far - wide) * math.cos(a), 0, z + (far - wide) * math.sin(a)))
    return [inner, outer] if hand < 0 else [outer, inner]


# --- the house ---


def shell(m):
    with m.at(W / 2, D / 2):
        m.inside = m.here().x, m.here().y
    y, wide, high = DOOR
    for s in (-1, 1):
        with m.at(s * W / 2, 0, turn=-s * 90):
            x1, x2 = sorted((-s * FRONT, -s * BEHIND))
            holes = [(y - wide / 2, y + wide / 2, 0, high)] if s < 0 else []
            f.pierced(m, x1, x2, H, WALL, holes)
            side_wall(m, s)
    arch(m)
    # Behind the wall with the arch: a plain back and sides, too low to be seen over it.
    top = [(x * 1.025, back_at(x) + 0.05 * (1 - (x / 2.98) ** 2)) for x in (2.98 * math.cos(math.pi * k / 24) for k in range(25))]
    with m.at(0, D / 2 - 0.02):
        m.slab([(-WINGS, 0), (WINGS, 0), *top], 0.06, "#33191a", back_face=True)
    for s in (-1, 1):
        with m.at(s * WINGS, (BEHIND + D / 2) / 2):
            m.box(0.05, D / 2 - BEHIND, 0.86, "#451114")
            for k in range(9):
                with m.at(-s * 0.03, (k - 4) * 0.14):
                    m.cyl(0.055, 0.85, (CLOTH_DARK, "#4d0810")[k % 2], sides=6, smooth=True)
    # Where the room is cut open toward the viewer: a rounded edge of the floor, caps on the walls.
    ring = [(FRONT + 0.05 * math.cos(a) - 0.03, -0.03 + 0.075 * math.sin(a)) for a in (math.tau * k / 14 for k in range(14))]
    f.strip(m, W + 2 * f.WALL_THICK, ring, lit_wood(TIMBER))
    for s in (-1, 1):
        with m.at(s * (W / 2 + 0.05), (FRONT + BEHIND) / 2, H - 0.005):
            m.box(0.25, BEHIND - FRONT + 0.04, 0.06, lit_wood(TIMBER), bevel=0.016)


def roof(m):
    """Boards from the arch down to the back of the stage, so that nobody sees the sets from above. It is a piece, as it must not shade them."""

    def front(x):
        """How high the wall with the arch is there, a little below its top."""
        share = min(1, abs(x) / (OPEN + BAND))
        return max(H, SPRING + (ARCH - SPRING + BAND) * math.sqrt(1 - share * share)) - 0.18

    with m.piece("roof", 0, D / 2, STAGE):
        count, end = 28, WINGS + 0.03
        for k in range(count):
            a, b = (end * (2 * (k + i) / count - 1) for i in (0, 1))
            for x1, x2, up, color in ((a, b, 0, DARK), (a + 0.008, b - 0.008, 0.012, mixed(TIMBER, PANEL, (k * 7 % 5) / 5))):
                rows = [
                    [(x, y, z(x) + up) for x in (x1, x2)] for y, z in ((BEHIND - 0.02, front), (D / 2 + 0.05, lambda x: back_at(x) + 0.05))
                ]
                m.sheet(rows, color)
                if not up:
                    m.sheet([row[::-1] for row in rows], "#2a1512")
        for s in (-1, 1):  # what is open below it at the sides
            side = [[(s * end, y, z) for y in (BEHIND - 0.02, D / 2 + 0.05)] for z in (0, 0.7)]
            side.append([(s * end, BEHIND - 0.02, front(end)), (s * end, D / 2 + 0.05, back_at(end) + 0.05)])
            back = [row[::-1] for row in side]
            m.sheet(side if s > 0 else back, TIMBER)
            m.sheet(back if s > 0 else side, "#2a1512")


def side_wall(m, s):
    """The panels, the pattern and the carved beam of a side wall, seen as if it faced -Y. `s` is 1 on the right."""
    at = lambda y: -s * y  # noqa: E731
    y, wide, _ = DOOR
    spans = [(FRONT + 0.3, FACE - 0.02)] if s > 0 else [(FRONT + 0.3, y - wide / 2 - 0.1), (y + wide / 2 + 0.1, FACE - 0.02)]
    for low, high in spans:
        with m.at(at((low + high) / 2)):
            long = high - low
            study.moulding(m, long, 0, 0.09, DARK, 0.05)
            study.moulding(m, long, 0.085, 0.022, LIGHT, 0.036)
            count = max(1, round(long / 0.4))
            for k in range(count):
                with m.at((k + 0.5) * long / count - long / 2, 0, 0.13):
                    panel(m, long / count - 0.075, 0.34, k + 3)
            study.moulding(m, long, 0.5, 0.05, TIMBER, 0.045)
            study.moulding(m, long, 0.545, 0.022, LIGHT, 0.06)
    # The pattern: large and small curls in rows, each second row between those of the first.
    luck = Random(4 + s)
    for j in range(5):
        for k in range(12):
            u, z = FRONT + 0.36 + 0.265 * (k + 0.5 * (j % 2)), 0.69 + 0.245 * j
            if u > FACE - 0.14 or (s < 0 and abs(u - y) < wide / 2 + 0.2 and z < 1.45):
                continue
            hand = (-1) ** (k + j)
            with m.at(y=-0.005):
                m.sheet(spiral(at(u), z, 0.098, luck.uniform(0, 6), hand), SWIRL)
                m.sheet(spiral(at(u) + 0.125, z + 0.11, 0.042, luck.uniform(0, 6), -hand), mixed(SWIRL, WALL, 0.3))
    with m.at(at((FRONT + FACE) / 2), 0, H - 0.24):
        cornice(m, FACE - FRONT, 0, 0.13, 0.24)
    # A flat arch from the column at the front to the one by the stage, under that beam.
    a, b, foot, high = FRONT + 0.2, FACE - 0.05, 1.42, H - 0.26
    line = [(at(a + (b - a) * t), foot + (high - foot) * math.sin(math.pi * t) ** 0.55) for t in (k / 24 for k in range(25))]
    line = line if s < 0 else line[::-1]
    carved(m, line, [(0, 0), (0.05, 0), (0.05, 0.035), (0, 0.05)], LIGHT)
    carved(m, line, [(0.05, 0), (0.13, 0), (0.13, 0.025), (0.05, 0.025)], TIMBER)
    for x, z, lean in evenly(line, 0.16):
        with m.at(x, -0.03, z, lean=lean), m.at(z=0.09):
            stud(m, 0.016)


def arch(m):
    """The wall before the stage, with its opening and what is carved around that."""
    outer = [(x, z) for x, z in opening(40, BAND) if z > H]
    x1, foot = W / 2, -0.001
    inner = opening(40)
    outline = [(OPEN, foot), (x1, foot), (x1, H), *outer[::-1], (-x1, H), (-x1, foot), (-OPEN, foot), *inner[1:-1]]
    m.painted(outline, [], PANEL, lambda x, z: (x, FACE, z), 0.11)
    with m.at(0, FACE):
        # From the opening outward: a round lip, a flat band with studs, a ledge, dentils, and a crown over all.
        carved(m, inner, [(-0.012, -0.16), (0.05, -0.16), (0.05, 0.05), (0.035, 0.068), (0.008, 0.068), (-0.012, 0.05)], LIGHT)
        carved(m, opening(40, 0.05), [(0, 0), (0.17, 0), (0.17, 0.03), (0, 0.03)], TIMBER)
        carved(m, opening(40, 0.05), [(0.014, 0.03), (0.034, 0.03), (0.034, 0.04), (0.014, 0.04)], PANEL)
        carved(m, opening(40, 0.05), [(0.136, 0.03), (0.156, 0.03), (0.156, 0.04), (0.136, 0.04)], PANEL)
        for x, z, lean in evenly(opening(80, 0.135), 0.125):
            if z > 0.35:
                with m.at(x, -0.032, z, lean=lean):
                    stud(m, 0.024)
        carved(m, opening(40, 0.22), [(0, 0), (0.05, 0), (0.05, 0.075), (0.025, 0.09), (0, 0.075)], LIGHT)
        for x, z, lean in evenly(opening(80, 0.29), 0.078):
            if z > 1.55:
                with m.at(x, -0.03, z, lean=lean), m.at(z=-0.022):
                    m.box(0.045, 0.06, 0.05, PANEL)
        # Its crown ends on the ledges at both sides.
        crown = [(-x1 - 0.12, H), (outer[0][0] - 0.05, H), *outer, (outer[-1][0] + 0.05, H), (x1 + 0.12, H)]
        carved(
            m,
            crown,
            [(-0.075, -0.16), (0.0, -0.16), (0.012, 0.09), (0.0, 0.115), (-0.03, 0.115), (-0.045, 0.075), (-0.075, 0.06)],
            lit_wood(TIMBER),
        )


def pier(m, s):
    """Three columns beside the stage under a carved block, with a loudspeaker before them. `s` is 1 on the right."""
    tall = 1.46
    for k, (x, y) in enumerate(((2.57, 0.48), (3.0, 0.48), (2.79, 0.34))):
        with m.at(s * x, y):
            column(m, 0.095, tall, k + s)
    with m.at(s * 2.79, 0.41):
        m.box(0.68, 0.4, 0.05, DARK, bevel=0.012)
        with m.at(z=tall):
            m.box(0.72, 0.4, 0.05, TIMBER, bevel=0.012)
            m.box(0.62, 0.34, H - tall, PANEL)
            with m.at(0, -0.17):
                cornice(m, 0.66, 0.03, 0.09, 0.24)
            with m.at(-s * 0.31, 0, turn=-s * 90):
                cornice(m, 0.42, 0.03, 0.08, 0.24)
            for x, y, turn, w in ((0, -0.17, 0, 0.52), (-s * 0.31, 0, -s * 90, 0.26)):
                with m.at(x, y, 0.3, turn=turn):
                    panel(m, w, 0.19, 6 + s)
            with m.at(z=H - tall - 0.005):
                m.box(0.74, 0.46, 0.065, lit_wood(TIMBER), bevel=0.018)
    with m.at(s * 2.47, 0.2, 1.1, turn=s * 26, tilt=9):
        loudspeaker(m, 0.44)
    m.tube(
        curve(
            [
                (s * 2.52, 0.3, 1.16),
                (s * 2.56, 0.26, 1.02),
                (s * 2.62, 0.24, 1.06),
                (s * 2.67, 0.24, 0.9),
                (s * 2.68, 0.22, 0.6),
                (s * 2.7, 0.2, 0.06),
            ],
            26,
        ),
        0.011,
        "#c81a24",
        sides=7,
    )


def front_column(m, s):
    """A thick one where a side wall ends toward the viewer, up to its beam."""
    with m.at(s * (W / 2 - 0.03), FRONT + 0.14):
        m.box(0.42, 0.42, 0.06, DARK, bevel=0.014)
        column(m, 0.145, 1.5, 9 + s)
        with m.at(z=1.5):
            m.box(0.44, 0.42, 0.06, TIMBER, bevel=0.014)
            m.box(0.36, 0.36, H - 1.5, PANEL)
            for x, y, turn, w in ((0, -0.18, 0, 0.36), (-s * 0.18, 0, -s * 90, 0.36)):
                with m.at(x, y, 0.08, turn=turn):
                    cornice(m, w, 0, 0.07, 0.2)
                with m.at(x, y, 0.3, turn=turn):
                    panel(m, 0.27, 0.15, 5)
            with m.at(z=H - 1.5 - 0.005):
                m.box(0.48, 0.48, 0.065, lit_wood(TIMBER), bevel=0.018)


def red_curl(m, r):
    """Half of a round arch with cloth in it, on a wall that faces -Y: the way to a balcony."""
    with m.at(0, -0.01):
        m.slab(
            [(-r, 0), (r, 0), *[(r * math.cos(a), 0.3 + r * math.sin(a)) for a in (math.pi * k / 14 for k in range(15))]], 0.01, "#2a0a0c"
        )
    for k in range(9):
        u = (k + 0.5) / 9 * 2 - 1
        top = 0.3 + r * math.sqrt(1 - u * u) - 0.01
        with m.at(u * r, -0.025):
            m.cyl(r / 9 * 1.25, top, (CLOTH, CLOTH_DARK)[k % 2], sides=8, smooth=True)
    line = [(-r, 0), *[(-r * math.cos(a), 0.3 + r * math.sin(a)) for a in (math.pi * k / 14 for k in range(15))], (r, 0)]
    carved(m, line, [(0, 0), (0.055, 0), (0.055, 0.05), (0, 0.07)], LIGHT)


def balcony_edge(w=0.8, deep=0.5):
    """How a balcony goes around, on a wall that faces -Y."""
    return [(-w / 2, 0), (-w / 2, -deep * 0.6), (-w / 2 + 0.13, -deep), (w / 2 - 0.13, -deep), (w / 2, -deep * 0.6), (w / 2, 0)]


def balcony(m, s):
    """Two seats over the audience, behind a parapet of boards that bulges. It hangs on a side wall, seen as if that faced -Y."""
    up = BALCONY[1]
    with m.at(z=up + 0.02):
        red_curl(m, 0.3)
    shape = balcony_edge()
    middle = (0, -0.25)

    def ring(k, z):
        return [(middle[0] + (x - middle[0]) * k, y * k if y else 0, z) for x, y in shape]

    m.loft([ring(0.55, up - 0.2), ring(0.8, up - 0.12), ring(0.97, up - 0.05), ring(1.0, up)], lit_wood(TIMBER))
    m.loft([ring(1.0, up), ring(1.0, up + 0.012)], PANEL)
    line = [Vector((*p, 0)) for p in shape]
    for a, b in itertools.pairwise(line):  # boards all around, between two rails
        long, way = (b - a).length, math.degrees(math.atan2((b - a).y, (b - a).x))
        with m.at(*((a + b) / 2).xy, up, turn=way):
            m.box(long, 0.02, 0.2, DARK)
            count = max(2, round(long / 0.075))
            for k in range(count):
                with m.at((k + 0.5) * long / count - long / 2, -0.016, 0.02):
                    m.box(long / count - 0.012, 0.022, 0.17, (PANEL, TIMBER, "#7f4a36")[(k * 2 + s) % 3], bevel=0.006)
    for z, out, color in ((up - 0.005, 0.03, LIGHT), (up + 0.19, 0.035, LIGHT)):
        swept(m, [p[:2] for p in shape], [(-0.03, z), (out, z), (out + 0.006, z + 0.02), (out, z + 0.036), (-0.03, z + 0.036)], color)
    for k in (-1, 1):
        with m.at(k * 0.175 - 0.015 * s, -0.255 - 0.025 * k * s, up + 0.04, turn=s * -40, scale=0.9):
            armchair(m)
    for k in (-1, 1):  # the brackets below it
        with m.at(k * 0.256, 0, up - 0.34):
            m.loft([[(x, y, z) for y, z in ((0, 0), (-0.05, 0.02), (-0.1, 0.12), (-0.24, 0.2), (0, 0.2))] for x in (0.03, -0.03)], GILT)


def wall_lamp(m):
    """A round lit globe on a golden arm of leaves, on a wall that faces -Y."""
    with m.at(0, -0.01, -0.12):
        m.ball(0.055, GILT, scale=(0.8, 0.35, 1.5), sides=12)
    m.tube(curve([(0, -0.02, -0.16), (0, -0.08, -0.2), (0, -0.13, -0.15), (0, -0.13, -0.07)], 12), 0.014, GILT_LIGHT, sides=8)
    for s in (-1, 1):
        m.tube(
            curve([(0, -0.05, -0.18), (s * 0.05, -0.06, -0.14), (s * 0.06, -0.07, -0.07), (s * 0.03, -0.07, -0.06)], 10),
            0.009,
            GILT,
            sides=6,
        )
    with m.at(0, -0.13, -0.08):
        m.lathe([(0.015, 0), (0.05, 0.02), (0.056, 0.035), (0.03, 0.04)], GILT_LIGHT, sides=16)
        with m.at(z=0.095):
            m.ball(0.075, lambda face: "#fffbe0" if face.normal.z > 0.1 else "#fff0a8", sides=18, material="glow")
            m.lamp(0, -0.05, 0, "#ffe29a", strength=0.9, reach=1.1)
            m.moving("lampGlow", 0.2)


def way_in(m):
    """A panelled door, a piece that the game turns, in a frame with a lit sign over it."""
    y, wide, high = DOOR
    with m.at(-W / 2, y, turn=90):
        for s in (-1, 1):
            with m.at(s * (wide / 2 + 0.045), -0.02):
                beam(m, 0.1, 0.1, high + 0.02, LIGHT, s + 4, 0.012, 3, sides=("front",))
                m.box(0.13, 0.12, 0.11, TIMBER, bevel=0.012)
        with m.at(0, -0.02, high):
            beam(m, wide + 0.2, 0.1, 0.09, LIGHT, 2, 0.012, 3, sides=("front",))
        with m.at(0, -0.03, high + 0.085):
            m.box(wide + 0.3, 0.14, 0.035, lit_wood(TIMBER, "#bd8468"), bevel=0.01)
        with m.at(0, 0.05, -0.002):
            m.box(wide, 0.16, 0.012, GILT_DARK)
        with m.piece("door", -wide / 2, 0.03, 0):
            with m.at(0, 0.05, 0.008):
                m.box(wide - 0.012, 0.03, high - 0.016, DARK)
            for s in (-1, 1):
                with m.at(s * (wide / 2 - 0.05), 0.035, 0.008):
                    beam(m, 0.09, 0.05, high - 0.016, "#9a5b44", 3 + s, 0.008, 2, sides=("front",))
            for k, (z, h) in enumerate(((0.008, 0.12), (0.4, 0.09), (high - 0.105, 0.097))):
                with m.at(0, 0.035, z):
                    beam(m, wide - 0.18, 0.05, h, "#9a5b44", k, 0.008, 2, sides=("front",))
            for z, h in ((0.155, 0.215), (0.52, 0.33)):
                with m.at(0, 0.036, z):
                    m.box(wide - 0.22, 0.03, h, "#7c4532", bevel=0.014)
            with m.at(wide / 2 - 0.055, 0.004, 0.42):
                m.box(0.05, 0.014, 0.13, "#59595f", bevel=0.006)
                m.tube([(0, 0, 0.08), (0, -0.045, 0.08), (-0.075, -0.05, 0.078)], 0.0115, "#9a9ca4", sides=8)
        with m.at(0.02, -0.14, high + 0.27, turn=-24, lean=-5):
            m.box(0.42, 0.09, 0.2, "#1f4a22", bevel=0.016)
            with m.at(0, -0.042, 0.018):
                m.box(0.375, 0.02, 0.164, "#49b13f", bevel=0.008, material="glow")
            with m.at(0, -0.054, 0.1):
                m.text("EXIT", 0.095, "#e6ffd8", depth=0.008, bold=0.02, width=0.3, material="glow")
            m.lamp(0, -0.16, 0.1, "#6fe060", strength=0.6, reach=0.6)
            m.tube([(0, 0.04, 0.1), (0, 0.14, 0.12)], 0.02, "#26262c", sides=8)
        with m.at(0, 0.075, 0):  # snow outside, for when it is open
            m.flakes([([(x, y0, -0.004) for x, y0 in ((-0.45, 0), (0.45, 0), (0.45, 0.5), (-0.45, 0.5))], "#eef5fc")], material="glow")


# --- the floor and the pit ---


def pit_outline():
    """Counterclockwise from its left corner toward the viewer."""
    front = [(x, -0.58 + 0.12 * x * x) for x in (-1.98 + 3.96 * k / 20 for k in range(21))]
    back = [(x, edge(x) + 0.03) for x in (1.66 - 3.32 * k / 16 for k in range(17))]
    return [*front, (1.74, 0.13), *back, (-1.74, 0.13)]


def turned_right(outline):
    """An outline counterclockwise, whichever way it was drawn."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in itertools.pairwise([*outline, outline[0]]))
    return outline if area > 0 else outline[::-1]


def is_in(points, x, y):
    inside = False
    for (ax, ay), (bx, by) in zip(points, [*points[1:], points[0]]):
        if (ay > y) != (by > y) and x < ax + (bx - ax) * (y - ay) / (by - ay):
            inside = not inside
    return inside


def carpet(m):
    """Dark red-brown with golden diamonds and a dot in each, cut out for the pit."""
    hole = pit_outline()

    def tone(at):
        light = max(0, 1 - math.hypot(at.x / 3.0, (at.y + 0.7) / 1.7))
        return mixed(mixed(CARPET_DARK, CARPET, 0.45 + 0.9 * light), "#8a3a1a", 0.35 * patchy(at.x, at.y, 0.35, 3) * light)

    xs, ys = [-W / 2 + W * i / 32 for i in range(33)], [FRONT + (1.0 - FRONT) * j / 17 for j in range(18)]
    m.pierced([[(x, y, 0) for x in xs] for y in ys], [hole], tone, blend=True)
    # The threads: lines at a slant, a little uneven, in short pieces that end at the pit and the stage.
    luck, strands = Random(8), []
    size, step = 0.4, 0.1

    def is_free(x, y):
        return abs(x) < W / 2 - 0.03 and FRONT + 0.02 < y < (LANDING if abs(x) > MIDDLE else edge(x)) and not is_in(hole, x, y)

    for hand in (-1, 1):
        for k in range(-16, 17):
            way = (math.cos(0.72), hand * math.sin(0.72))
            across = (-way[1], way[0])
            line = []
            for i in range(-48, 49):
                off = k * size * 0.86 + 0.008 * math.sin(i * 0.8 + k * 2) + luck.uniform(-0.004, 0.004)
                line.append((way[0] * i * step + across[0] * off, -0.7 + way[1] * i * step + across[1] * off))
            for (ax, ay), (bx, by) in itertools.pairwise(line):
                if is_free(ax, ay) and is_free(bx, by):
                    half = 0.0085 + luck.uniform(-0.002, 0.003)
                    ox, oy = across[0] * half, across[1] * half
                    shade = mixed(THREAD, CARPET, 0.15 + 0.4 * patchy(ax, ay, 0.4, 1))
                    strands.append(
                        (
                            [(ax - ox, ay - oy, 0.004), (bx - ox, by - oy, 0.004), (bx + ox, by + oy, 0.004), (ax + ox, ay + oy, 0.004)],
                            shade,
                        )
                    )
    # A dot in the middle of each diamond, where two lines half a step on would cross.
    for i in range(-16, 17):
        for k in range(-16, 17):
            a, b = (i + 0.5) * size * 0.86, (k + 0.5) * size * 0.86
            x, y = (a - b) / (2 * math.sin(0.72)), -0.7 + (a + b) / (2 * math.cos(0.72))
            if is_free(x, y) and is_free(x, y + 0.05):
                strands.append(([(x + px, y + py, 0.004) for px, py in ellipse(0.026, 0.02, 8)], mixed(THREAD, CARPET, 0.25)))
    m.flakes(strands)


def pit(m):
    """Sunk before the stage, with a step around it, stairs down to it, stands for music and a piano with whoever plays it."""
    outline = pit_outline()
    front, back = outline[:21], outline[21:]
    ring = [*outline, outline[0]]
    m.sheet([[(x, y, z) for x, y in ring[::-1]] for z in (PIT, 0)], SLATE_DARK)
    m.pierced(
        [[(x, y, PIT) for x in (-2.0 + 0.2 * i for i in range(21))] for y in (-0.7 + 0.15 * j for j in range(10))],
        [],
        lambda at: mixed(SLATE_DARK, "#465257", 1.2 - 0.9 * math.hypot(at.x / 2.0, (at.y + 0.1) / 0.6) + 0.25 * patchy(at.x, at.y, 0.3)),
        outline,
        blend=True,
    )
    # A ledge halfway up along its front and its sides, and a wooden edge around it.
    inner = [(x * 0.93, y + 0.085) for x, y in front]
    m.sheet([[(x, y, PIT + 0.1) for x, y in line] for line in (front, inner)], "#4a565a")
    m.sheet([[(x, y, z) for x, y in inner[::-1]] for z in (PIT, PIT + 0.1)], SLATE)
    line = [*back[1::-1], *front[::-1], *back[:-3:-1]]
    swept(
        m,
        line,
        [(-0.035, -0.02), (0.03, -0.02), (0.034, 0.008), (0.02, 0.022), (-0.024, 0.022), (-0.035, 0.008)],
        lit_wood(ARM_DARK, "#7d573b"),
    )
    for k in range(2):
        with m.at(0.52, -0.46 + 0.11 * k, PIT):
            m.box(0.5 - 0.06 * k, 0.16, 0.15 - 0.075 * k, lit_wood(SLATE, "#5a676b"), bevel=0.008)
    with m.at(0, -0.08, PIT, turn=-90, scale=1.06):
        grand_piano(m, ("#302f5c", "#1f1e3e", "#5b5c8e", "#3d3c6c", "#4a4a7c"), "pianist", 0.44)
    for x, y, turn in ((-1.56, 0.02, 24), (-1.14, -0.16, 14), (1.02, -0.18, -10), (1.5, 0.02, -26)):
        with m.at(x, y, PIT, turn=turn + 180):
            music_stand(m)


def music_stand(m):
    """Faces -Y with its back, as whoever would play from it looks at the audience; with a few sheets on it."""
    steel = "#4b5058"
    for k in range(3):
        a = math.tau * k / 3 + 0.5
        m.tube(
            [(0, 0, 0.07), (0.05 * math.cos(a), 0.05 * math.sin(a), 0.035), (0.085 * math.cos(a), 0.085 * math.sin(a), 0.006)],
            0.008,
            steel,
            sides=6,
        )
    m.cyl(0.009, 0.24, steel, sides=8)
    with m.at(z=0.21):
        m.cyl(0.014, 0.035, "#2f333a", sides=10)
    with m.at(0, 0, 0.23, tilt=-28):
        m.box(0.25, 0.014, 0.155, "#3a3f47", bevel=0.005)
        with m.at(0, 0.016, 0.006):
            m.box(0.25, 0.045, 0.012, steel, bevel=0.004)
        with m.at(0, 0.011, 0.014):
            for s in (-1, 1):
                with m.at(s * 0.056, 0, 0, lean=s * 2):
                    m.box(0.104, 0.006, 0.135, "#f3eedd")


# --- the stage ---


def stage(m):
    # Boards that run away from the viewer, up to its curved edge.
    count, luck, wide = 36, Random(6), 2 * WINGS / 36
    for k in range(count):
        a, b = k * wide - WINGS, (k + 1) * wide - WINGS

        def low(x):
            return edge(x) if abs(x) < MIDDLE + 0.001 else LANDING - 0.02 if abs(x) < 2.33 else FACE

        cut = luck.uniform(0.7, 1.0)
        mid = (a + b) / 2
        starts = [low(x) if (abs(x) < MIDDLE + 0.001) == (abs(mid) < MIDDLE + 0.001) else low(mid) for x in (a, b)]
        for j, (one, two) in enumerate(((starts, (cut, cut)), ((cut + 0.006,) * 2, (D / 2,) * 2))):
            color = mixed(luck.choice(APRON), APRON[(k + j) % 3], 0.5)
            m.sheet(
                [[(a + 0.004, one[0], STAGE), (b - 0.004, one[1], STAGE)], [(a + 0.004, two[0], STAGE), (b - 0.004, two[1], STAGE)]], color
            )
            if j == 0:
                for x in (a + 0.03, b - 0.03):
                    with m.at(x, max(one) + 0.05, STAGE + 0.001):
                        m.cyl(0.007, 0.001, DARK, sides=6)
    line = [(x, edge(x)) for x in (MIDDLE * (k / 12 - 1) for k in range(25))]
    m.sheet([[(x, y + 0.012, STAGE - 0.004) for x, y in line], [(x, D / 2, STAGE - 0.004) for x, _ in line]], DARK)
    for s in (-1, 1):
        for xs, y in (((1.6, 1.96, 2.34), LANDING - 0.02), ((2.3, 2.7, 3.1), FACE)):  # small pieces, as long thin ones flicker
            rows = [[(s * x, y + (D / 2 - y) * k / 6, STAGE - 0.004) for x in xs[::s]] for k in range(7)]
            m.sheet(rows, DARK)
    # Its front, in panels above the pit, and a rounded lip along the top.
    m.sheet(
        [[(x, y + 0.02, z) for x, y in line] for z in (PIT - 0.02, STAGE - 0.01)],
        lambda at: mixed("#5f3e31", "#8d6553", (at.z - PIT) / 0.48),
        blend=True,
    )
    for k in range(9):
        x = (k - 4) * 0.38
        way = math.degrees(math.atan(0.054 * x))
        with m.at(x, edge(x) + 0.02, -0.01, turn=way):
            m.box(0.34, 0.024, 0.2, "#6b4738", bevel=0.007)
            with m.at(0, -0.012, 0.025):
                m.box(0.285, 0.012, 0.15, "#93695a", bevel=0.005)
    path = [(-MIDDLE, LANDING), *line, (MIDDLE, LANDING)]
    lip = [
        (-0.04, STAGE - 0.05),
        (0.012, STAGE - 0.05),
        (0.03, STAGE - 0.035),
        (0.034, STAGE - 0.012),
        (0.02, STAGE + 0.004),
        (-0.04, STAGE + 0.004),
    ]
    swept(m, path, lip, lit_wood(TIMBER, "#b57d60"))
    for s in (-1, 1):
        sides = (LANDING, edge(MIDDLE)) if s < 0 else (edge(MIDDLE), LANDING)
        m.sheet([[(s * MIDDLE, y, z) for y in sides] for z in (0, STAGE - 0.02)], "#7c5747")
        with m.at(s * (MIDDLE + 0.29), LANDING - 0.39):  # steps up at its ends
            for k in range(3):
                with m.at(0, 0.13 * k + 0.065):
                    m.box(0.56, 0.13, 0.087 * (k + 1) - 0.02, "#5f3a2c")
                    with m.at(0, -0.008, 0.087 * (k + 1) - 0.022):
                        beam(m, 0.57, 0.15, 0.022, "#9a6248", k, 0.007, 3, sides=("top",))
            with m.at(s * 0.31, 0.2):
                m.box(0.06, 0.42, STAGE + 0.03, TIMBER, bevel=0.012)
                with m.at(0, 0, STAGE + 0.025):
                    m.box(0.085, 0.45, 0.022, LIGHT, bevel=0.007)
        with m.at(s * 2.34, FACE + 0.02):  # between the steps and the arch, where the sky showed under the stage
            m.box(0.14, 0.02, STAGE - 0.006, DARK)
    for k in range(7):  # footlights in brass shells
        x = (k - 3) * 0.5
        with m.at(x, edge(x) + 0.055, STAGE, turn=math.degrees(math.atan(0.054 * x))):
            m.ball(0.042, GILT, scale=(1.15, 0.8, 0.95), sides=12)
            with m.at(0, 0.022, 0.016):
                m.ball(0.03, "#fff3b8", scale=(1.1, 0.7, 1), sides=10, material="glow")


def folds(u, count, deep):
    """How far cloth comes forward at a share of its width."""
    return -deep * (0.5 + 0.5 * math.cos(math.tau * u * count))


def curtains(m):
    """The two halves that close, which are pieces, others tied back before them, and a short one along the arch."""
    half = 2.65
    for s, name in ((-1, "curtainLeft"), (1, "curtainRight")):
        with m.piece(name, s * half, CLOSES, STAGE):
            across = [k / 72 for k in range(73)]
            rows = []
            for z in (0.012, 0.05, 0.6, 1.2, None):
                row = [
                    (s * half * (1 - u * 1.012), CLOSES + folds(u, 12, 0.085 + 0.02 * (z == 0.012)), STAGE + (z or 1.42 + 0.36 * u**0.6))
                    for u in across
                ]
                rows.append(row if s < 0 else row[::-1])

            def cloth(at):
                deep = (CLOSES - at.y) / 0.095
                return mixed(mixed(CLOTH_DARK, RED_LIGHT, deep**1.4 * 0.85), "#3a0408", 0.35 * max(0, (at.z - 1.1) / 0.9))

            m.sheet(rows, cloth, blend=True, smooth=True)
            m.tube([(x, y - 0.006, STAGE + 0.05) for x, y, _ in rows[1]], 0.013, GILT_LIGHT, sides=6)
        # Tied back at the side: wide at its top, narrow at the cord, and wide again at its foot.
        shape = [(0.262, 2.04), (0.34, 2.08), (0.6, 2.2), (0.8, 2.27), (0.9, 2.28), (1.05, 2.21), (1.35, 2.08), (1.65, 1.88), (1.95, 1.64)]
        rows = []
        for z, inner in shape:
            row = []
            for k in range(33):
                u = k / 32
                tight = 1 - 0.55 * math.exp(-(((z - 0.86) / 0.13) ** 2))
                row.append((s * (inner + (2.48 - inner) * u), 0.78 + folds(u, 5, 0.07 * tight), z))
            rows.append(row if s > 0 else row[::-1])
        m.sheet(rows, lambda at: mixed(CLOTH_DARK, RED_LIGHT, max(0, min(1, (0.78 - at.y) / 0.07)) ** 1.3 * 0.9), blend=True, smooth=True)
        m.tube([(x, y - 0.012, z + 0.02) for x, y, z in rows[0]], 0.012, GILT_LIGHT, sides=6)
        for z in (0.835, 0.865):
            m.tube(curve([(s * 2.255, 0.73, z), (s * 2.35, 0.695, z - 0.005), (s * 2.47, 0.72, z + 0.03)], 9), 0.014, GILT_LIGHT, sides=8)
        with m.at(s * 2.31, 0.68, 0.82):  # a tassel
            m.ball(0.024, GILT, sides=10)
            m.lathe([(0.03, -0.12), (0.026, -0.05), (0.012, -0.012), (0, 0)], GILT_LIGHT, sides=12)
    # The short one hangs in nine bows.
    rows, count = [], 126
    points = []
    for k in range(count + 1):
        a = math.pi * (0.965 - 0.93 * k / count)
        points.append((OPEN * math.cos(a), SPRING + (ARCH - SPRING) * math.sin(a), k / count))
    for t in (0, 0.45, 1):
        row = []
        for x, z, u in points:
            bow = abs(math.sin(math.pi * u * 9)) ** 0.7
            row.append((x * (1 - 0.02 * t), 0.74 + folds(u, 31.5, 0.045) - 0.03 * t * bow, z + 0.05 - (1 - t) * (0.13 + 0.12 * bow)))
        rows.append(row)
    m.sheet(rows, lambda at: mixed(CLOTH_DARK, CLOTH, 0.25 + 0.8 * max(0, min(1, (0.74 - at.y) / 0.06))), blend=True, smooth=True)
    m.tube([(x, y - 0.006, z) for x, y, z in rows[0]], 0.0125, GILT_LIGHT, sides=6)


def lamps(m):
    """Three spotlights under the arch, each with a beam in three colors, of which the game shows one: `beamsWarm` and so on."""
    places = ((-1.5, 1.83), (0.0, 1.95), (1.5, 1.83))
    for x, z in places:
        with m.at(x, FACE - 0.06, z - 0.05, turn=x * -12, scale=0.95):
            m.tube([(0, 0.03, 0.13), (0, 0.05, 0.24)], 0.012, "#2a2c33", sides=7)
            spotlight(m, "#ffe9a0", 0.075)
    arc = [math.pi * (1.05 + 0.9 * i / 14) for i in range(15)]  # what faces the viewer of each beam
    for name, color in (("beamsWarm", "#2e2712"), ("beamsBlue", "#12203a"), ("beamsRose", "#34152c")):
        with m.piece(name, 0, ACTORS[1], STAGE):
            for k, (x, z) in enumerate(places):
                start = Vector((x, FACE + 0.02, z - 0.12))
                end = Vector((ACTORS[0] + (k - 1) * 0.95, ACTORS[1] + 0.02, STAGE + 0.011))
                rim = [end + Vector((0.46 * math.cos(a), 0.2 * math.sin(a), 0)) for a in arc]
                top = [start + Vector((0.05 * math.cos(a), 0, 0.012 * math.sin(a))) for a in arc]
                low = [tuple(p) for p in rim]

                def fade(at, start=start, color=color):
                    return mixed(color, "#000000", 0.15 + 0.75 * (start.z - at.z) / (start.z - STAGE))

                mid = [tuple(a.lerp(b, 0.5)) for a, b in zip(rim, top)]
                m.sheet([low, mid, [tuple(p) for p in top]], fade, blend=True, material="lampshine")
                pool = [tuple(end + Vector((0.46 * math.cos(a), 0.2 * math.sin(a), 0))) for a in (math.tau * i / 28 for i in range(28))]
                m.flakes([(pool, mixed(color, "#ffffff", 0.12))], material="lampshine")


# --- what is painted ---


def flat(m, outline, color, patches=(), deep=0.025, y=0.0, **kw):
    """Something sawn out of a board and painted, standing up and facing -Y: `patches` are what is painted on it."""
    with m.at(y=y):
        m.slab(turned_right(outline), deep, color, **kw)
        for k, (shape, shade) in enumerate(patches):
            patch(m, turned_right(shape), shade, y=-0.0015 * k, thick=0.003, **kw)


def ropes(m, xs, low, high=1.72):
    for x in xs:
        m.tube([(x, 0.01, low), (x, 0.01, high)], 0.006, "#c9b083", sides=5)


def backdrop(m, colors, seed=0):
    """A painted sky across the whole back, up to a round top."""

    def sky(at):
        t = (at.z - STAGE) / 1.3
        return mixed(colors[0], colors[1], t + 0.07 * patchy(at.x, at.z * 3, 0.5, seed))

    across = [-2.98 * math.cos(math.pi * i / 24) for i in range(25)]
    m.sheet([[(x, 2.14, STAGE + (back_at(x) - STAGE) * j / 10) for x in across] for j in range(11)], sky, blend=True)


def cloth_floor(m, name, colors, patches):
    """What lies on the boards: a painted cloth up to the footlights. It is a piece, which the game draws back under the curtain when that
    closes."""
    corner, side = (MIDDLE - 0.03, LANDING + 0.05), OPEN - 0.05
    front = [(x, edge(x) + 0.1) for x in (corner[0] * (k / 12 - 1) for k in range(25))]
    right = [corner, (side, corner[1]), (side, BEHIND + 0.04), (WINGS - 0.05, BEHIND + 0.04), (WINGS - 0.05, 2.13)]
    with m.piece(name, 0, 2.13, STAGE):
        m.painted([*front, *right, *[(-x, y) for x, y in right[::-1]]], patches, colors, lambda x, y: (x, y, STAGE + 0.006), 9)


@contextmanager
def larger(m, much=1.18):
    """What stands on the stage grows from the foot of the painted sky, so that it fills the arch."""
    with m.at(0, 2.13, STAGE, scale=much), m.at(0, -2.13, -STAGE):
        yield


def wave_row(m, w, count, color, light, seed=0, high=1.0):
    """A row of curling waves sawn out of a board, on round stands, facing -Y."""
    outline = [(-w / 2, 0.02), (w / 2, 0.02)]
    crest = []
    step = w / count
    for k in range(count):
        x = w / 2 - k * step
        tall = high * (1 + 0.12 * math.sin(k * 2.3 + seed))
        crest += [
            (x - step * a, 0.02 + b * tall)
            for a, b in (
                (0.0, 0.085),
                (0.18, 0.08),
                (0.34, 0.1),
                (0.3, 0.135),
                (0.2, 0.145),
                (0.28, 0.175),
                (0.46, 0.18),
                (0.62, 0.15),
                (0.78, 0.105),
            )
        ]
    flat(m, [*outline, *crest, (-w / 2, 0.02 + 0.085 * high)], color)
    for k in range(count):
        x, tall = w / 2 - k * step, high * (1 + 0.12 * math.sin(k * 2.3 + seed))
        comb = [
            (0.26, 0.146),
            (0.2, 0.143),
            (0.28, 0.175),
            (0.46, 0.18),
            (0.62, 0.15),
            (0.78, 0.105),
            (0.64, 0.128),
            (0.48, 0.155),
            (0.36, 0.158),
        ]
        patch(m, [(x - step * a, 0.02 + b * tall) for a, b in comb], light, y=-0.001, thick=0.004)
        line = [
            (x - step * a, 0.02 + b * high)
            for a, b in ((0.1, 0.03), (0.3, 0.05), (0.5, 0.035), (0.75, 0.055), (0.9, 0.04), (0.7, 0.04), (0.5, 0.02), (0.3, 0.035))
        ]
        patch(m, turned_right(line), mixed(color, light, 0.45), y=-0.001, thick=0.003)
    for x in (-w * 0.3, w * 0.3):
        with m.at(x, 0.012):
            m.cyl(0.085, 0.022, "#5b5e66", sides=16)
            with m.at(z=0.022):
                m.cyl(0.05, 0.02, "#7d818a", sides=14)


def sun(m, r):
    """With flames around a face of light, sawn out of two boards."""
    for k in range(10):
        with m.at(0, 0.012, lean=36 * k):
            ray = [(-0.3, 0.86), (0.3, 0.86), (0.24, 1.18), (0.36, 1.42), (0.08, 1.56), (-0.14, 1.32), (-0.26, 1.08)]
            m.slab([(x * r, z * r) for x, z in ray], 0.018, ("#f39a1e", "#e8821a")[k % 2], back_face=True)
            patch(m, [(x * r * 0.5, 0.14 * r + z * r * 0.86) for x, z in ray], "#fbc23a", y=-0.001, thick=0.003)
    with m.at(0, 0.004, tilt=90):
        m.lathe([(r, 0), (r * 1.0, 0.014), (r * 0.93, 0.02), (0, 0.024)], "#ffd438", sides=32)
    with m.at(0, -0.024):
        m.slab([(x - r * 0.12, z + r * 0.12) for x, z in ellipse(r * 0.62, r * 0.62, 24)], 0.004, "#fff08a")


def cloud(m, size, color="#ffffff", shade="#d5e6f2"):
    outline = loop(
        [(-1, 0), (0, -0.1), (1, 0), (1.12, 0.28), (0.74, 0.44), (0.5, 0.78), (0.02, 0.92), (-0.36, 0.62), (-0.78, 0.6), (-1.1, 0.26)], 40
    )
    flat(
        m,
        [(x * size, z * size) for x, z in outline],
        shade,
        [([(x * size * 0.86 + size * 0.04, 0.12 * size + z * size * 0.82) for x, z in outline], color)],
        0.02,
    )


def peak(m, x, w, h, color, seed=0, y=0.0):
    """A mountain in light and shade, with snow that runs down from its top."""
    dark, luck = mixed(color, "#26365c", 0.32), Random(seed)
    top = (x + w * luck.uniform(-0.05, 0.05), STAGE + h)
    left, right = (x - w / 2, STAGE), (x + w / 2, STAGE)
    ridge = [(x + w * 0.24, STAGE + h * 0.52), (x + w * 0.17, STAGE + h * 0.6)]
    slope = [(x - w * 0.2, STAGE + h * 0.56), (x - w * 0.29, STAGE + h * 0.42)]
    lower = (x + w * 0.09, STAGE)
    snow = [
        slope[0],
        (x - w * 0.13, STAGE + h * 0.55),
        (x - w * 0.1, STAGE + h * 0.66),
        (x - w * 0.03, STAGE + h * 0.5),
        (x + w * 0.03, STAGE + h * 0.64),
    ]
    snow += [(x + w * 0.09, STAGE + h * 0.54), (x + w * 0.12, STAGE + h * 0.62), ridge[1], top]
    shadow = [lower, right, *ridge, top, (x + w * 0.04, STAGE + h * 0.7), (x + w * 0.07, STAGE + h * 0.4)]
    flat(
        m,
        [left, right, *ridge, top, *slope],
        color,
        [(shadow, dark), (snow, "#ffffff"), ([(x + w * 0.03, STAGE + h * 0.64), *snow[5:]], "#cfe0f2")],
        y=y,
    )


def hill(m, x1, x2, h, color, light, seed=0, y=0.0, tufts=0.03):
    """A bushy hill sawn out of a board, with a lighter back."""
    luck, count = Random(seed), max(8, round((x2 - x1) / 0.07))
    blunt = 0.04 if tufts > 0.01 else 0
    top = []
    for k in range(count + 1):
        t = 1 - k / count
        z = STAGE + 0.02 + h * math.sin(math.pi * min(1, max(0, blunt + (1 - 2 * blunt) * t))) ** 0.7
        top.append((x1 + (x2 - x1) * t, z + tufts * (0.6 if k % 2 else -0.4) * luck.uniform(0.6, 1.3)))
    flat(m, [(x1, STAGE), (x2, STAGE), *top], color, y=y)
    middle, foot = (x1 + x2) / 2, STAGE + h * 0.42
    band = [((x - middle) * 0.84 + middle, foot + (z - foot) * 0.84) for x, z in top if z > foot]
    low = [
        ((x - middle) * 0.8 + middle, foot + (z - foot) * 0.42 + tufts * 0.5 * (-1) ** i)
        for i, (x, z) in enumerate(p for p in top if p[1] > foot)
    ]
    with m.at(y=y):
        patch(m, turned_right([*low[::-1], *band]), light, thick=0.004)


def painted_fir(m, h, color="#2f7a5a", snow="#f4faff", y=0.0, stand=True):
    """A fir sawn out of a board, with snow painted on its three tiers, on a foot."""
    half = [(0.05, 0.0), (0.05, 0.1), (0.36, 0.1), (0.2, 0.38), (0.28, 0.37), (0.14, 0.64), (0.21, 0.63), (0, 1)]
    outline = [*[(x * h, z * h) for x, z in half], *[(-x * h, z * h) for x, z in half[-2::-1]]]
    dark = mixed(color, "#0c2a30", 0.35)
    snows = []
    for z, w, up in ((0.1, 0.36, 0.13), (0.37, 0.28, 0.12), (0.63, 0.21, 0.14)):
        teeth = [
            (-w * h, z * h),
            *[((-w + 2 * w * (k + 0.5) / 5) * h, (z + (0.055 if k % 2 else 0.0)) * h) for k in range(5)],
            (w * h, z * h),
        ]
        snows.append(([*teeth, (w * 0.62 * h, (z + up) * h), (-w * 0.62 * h, (z + up) * h)], snow))
    shade = [
        (0, 0.1 * h),
        (0.36 * h, 0.1 * h),
        (0.2 * h, 0.38 * h),
        (0.28 * h, 0.37 * h),
        (0.14 * h, 0.64 * h),
        (0.21 * h, 0.63 * h),
        (0, h),
    ]
    flat(m, outline, color, [(shade, dark), *snows], y=y)
    if stand:
        with m.at(0, y + 0.012):
            m.box(0.2 * h + 0.06, 0.1, 0.02, "#8a6440", bevel=0.005)


def little_boat(m):
    """Of painted planks, with a mast and a striped sail that hangs in bows, facing right, with a carved swan at its bow."""
    hull = [(-0.62, 0.3), (-0.5, 0.08), (-0.34, 0.0), (0.36, 0.0), (0.54, 0.1), (0.62, 0.27), (0.4, 0.2), (0.0, 0.165), (-0.42, 0.2)]
    m.slab(hull, 0.05, "#8a5236", back_face=True)
    for k in range(3):
        z = 0.045 + 0.05 * k
        line = [(-0.47 - 0.035 * k, z + 0.03), (-0.3, z), (0.3, z), (0.5 + 0.03 * k, z + 0.03)]
        m.tube([(x, -0.004, zz) for x, zz in line], 0.006, "#5a3020", sides=5)
    m.tube([(x, -0.004, z) for x, z in [hull[0], *hull[:5:-1], hull[5]]], 0.014, "#d9b37a", sides=6)
    for x in (-0.3, -0.1, 0.1, 0.3):
        with m.at(x, -0.012, 0.135):
            m.ball(0.035, ("#d8a83c", "#c23a34")[round((x + 0.3) * 5) % 2], scale=(1, 0.35, 1), sides=12)
    m.tube([(0.02, 0.03, 0.12), (0.02, 0.03, 0.92)], 0.016, "#7a4c2e", sides=8)
    m.tube([(-0.36, 0.01, 0.8), (0.4, 0.01, 0.84)], 0.012, "#7a4c2e", sides=8)
    for k in range(6):  # the sail, in stripes that swell
        x1, x2 = -0.33 + k * 0.118, -0.33 + (k + 1) * 0.118
        rows = []
        for t in (0, 0.25, 0.5, 0.75, 1):
            swell = -0.075 * math.sin(math.pi * t)
            rows.append([(x * (0.88 + 0.12 * t) + 0.03, swell, 0.38 + 0.05 * abs(x) + t * (0.42 + 0.05 * x)) for x in (x1, x2)])
        m.sheet(rows, ("#f6f7f2", "#2f6cc0")[k % 2], smooth=True)
        m.sheet([row[::-1] for row in rows], "#c9d4dc")
    m.tube([(-0.6, 0.0, 0.29), (-0.68, -0.0, 0.42), (-0.62, 0.0, 0.5), (-0.55, 0.0, 0.46)], 0.022, "#d8a83c", sides=8)
    neck = curve([(0.55, 0, 0.17), (0.64, 0, 0.28), (0.65, 0, 0.42), (0.56, 0, 0.55), (0.57, 0, 0.68), (0.66, 0, 0.73)], 15)
    m.tube(neck, 0.05, "#efe6cd", sides=12)
    with m.at(0.55, 0, 0.17):
        m.ball(0.066, "#d8a83c", sides=14)
    for k in (3, 7, 11):
        (ax, y, az), (bx, _, bz) = neck[k], neck[k + 1]
        with m.at(ax, y, az, lean=math.degrees(math.atan2(bx - ax, bz - az))):
            m.cyl(0.056, 0.018, "#d8a83c", sides=14)
    with m.at(0.67, 0, 0.735):
        m.ball(0.062, "#f7f0da", scale=(1.15, 0.85, 1), sides=14)
        with m.at(0.055, 0, -0.006, lean=104):
            m.lathe([(0.03, 0), (0.026, 0.03), (0.02, 0.075), (0, 0.095)], "#ef8a2c", sides=10)
        with m.at(0.018, -0.052, 0.018):
            dot(m, 0.012, "#2a2230", corners=12)
    flat(m, [(0.02, 0.92), (0.2, 0.96), (0.02, 1.0)], "#d8342e", deep=0.008, y=0.03)


def ribbon(points, wide, count=26):
    """The outline of a painted stripe along some points (x, y), thin at both ends."""
    line = [(x, y) for x, y, _ in curve([(*p, 0) for p in points], count)]
    ends = [(x + nx * way, y + ny * way) for way in (1, -1) for x, y, nx, ny in ribs(line, wide)[::way]]
    return turned_right(ends)


def ribs(line, wide):
    """The points of a line, each with how far a stripe goes to its side there."""
    return [
        (x, y, nx * wide * math.sin(math.pi * (k + 0.2) / (len(line) - 0.6)), ny * wide * math.sin(math.pi * (k + 0.2) / (len(line) - 0.6)))
        for k, (x, y, nx, ny) in enumerate(normals(line))
    ]


def beach(m):
    """The painted cloth of the coast: the sea with swirls in it, foam, wet and dry sand with shells and pebbles, and snow."""

    def line(points):
        return [(x, y) for x, y, _ in curve([(*p, 0) for p in points], 44)]

    shore = line([(-0.78, 0.3), (-0.7, 0.55), (-0.98, 0.85), (-0.8, 1.15), (-0.98, 1.45), (-0.5, 1.75), (-0.3, 2.2)])
    snow = line([(1.28, 0.3), (1.02, 0.6), (1.3, 0.9), (1.08, 1.2), (1.3, 1.5), (0.9, 1.8), (0.95, 2.2)])
    foam = [(x - 0.13 + 0.045 * math.sin(k * 0.62), y) for k, (x, y) in enumerate(shore)]
    wet = [(x + 0.14 + 0.025 * math.sin(k * 0.45), y) for k, (x, y) in enumerate(shore)]
    rim = [(x - 0.05 + 0.02 * math.sin(k * 0.9), y) for k, (x, y) in enumerate(snow)]
    swirls = [
        (ribbon([(x + px * long, y + py) for px, py in ((-1, 0.03), (-0.45, -0.05), (0.1, 0.04), (0.55, -0.03), (1, 0.03))], wide), color)
        for x, y, long, wide, color in (
            (-1.95, 0.78, 0.4, 0.04, "#1c62b6"),
            (-1.35, 0.55, 0.34, 0.035, "#1c62b6"),
            (-1.5, 0.98, 0.45, 0.045, "#1c62b6"),
            (-2.4, 1.2, 0.5, 0.05, "#1c62b6"),
            (-1.4, 1.3, 0.4, 0.03, "#1c62b6"),
            (-1.35, 0.72, 0.26, 0.022, "#79c3f2"),
            (-1.9, 1.12, 0.3, 0.022, "#79c3f2"),
            (-1.2, 1.14, 0.2, 0.018, "#79c3f2"),
            (-2.05, 0.66, 0.2, 0.016, "#d9f1fc"),
            (-1.12, 0.92, 0.16, 0.016, "#d9f1fc"),
        )
    ]
    grass = [(0.02 + 0.055 * k, 1.72 - 0.16 * math.sin(k * 0.19) + (0.028 if k % 2 else -0.028)) for k in range(26)]
    luck, pebbles = Random(21), []
    for _ in range(46):
        x, y, r = luck.uniform(-0.6, 0.95), luck.uniform(0.46, 1.7), luck.uniform(0.007, 0.017)
        shade = luck.choice(("#c98f58", "#b97f4c", "#f3dcae", "#f8ead0"))
        pebbles.append(([(x + px, y + py) for px, py in ellipse(r, r * 0.7, 7)], shade))
    drifts = [
        (loop([(x - 0.32, y), (x, y - 0.045), (x + 0.34, y + 0.01), (x, y + 0.05)], 16), "#cfe0f0")
        for x, y in ((1.75, 0.72), (2.2, 1.12), (1.65, 1.32))
    ]
    cloth_floor(
        m,
        "coastCloth",
        "#e2ab72",
        [
            (turned_right([*grass, (3.2, 2.2), (-0.1, 2.2)]), "#1d7169"),
            (turned_right([*snow, (3.2, 2.2), (3.2, 0.3)]), "#eaf3fa"),
            (turned_right([*rim, *snow[::-1]]), "#c9945f"),
            *drifts,
            (turned_right([*shore, *wet[::-1]]), "#cd935c"),
            *pebbles,
            (turned_right([(-3.2, 0.3), *shore, (-3.2, 2.2)]), "#2b85d8"),
            *swirls,
            (turned_right([*foam, *shore[::-1]]), "#fdfeff"),
        ],
    )


def coast(m):
    """A bay on a bright winter's day: waves on stands, a boat, a beach, a hill and mountains, and the sun on ropes. What moves is a
    piece."""
    beach(m)
    with m.piece("coast", 0, D / 2, STAGE):
        backdrop(m, ("#fbe7b4", "#58b9da"), 1)
        with larger(m):
            peak(m, -1.6, 1.35, 0.56, "#6f8dbb", 1, 2.09)
            peak(m, -0.55, 1.2, 0.46, "#86a2ca", 2, 2.1)
            peak(m, 1.72, 1.75, 0.98, "#5f7fb0", 4, 2.06)
            peak(m, 0.75, 1.3, 0.52, "#7894c2", 3, 2.08)
            hill(m, 0.0, 2.5, 0.46, "#1f7f76", "#38a08c", 5, 1.94)
            hill(m, 0.8, 2.52, 0.3, "#15655f", "#2a8a7c", 6, 1.8)
            for x, y, h in ((1.24, 1.66, 0.42), (2.02, 1.56, 0.54), (1.64, 1.74, 0.38)):
                with m.at(x, y, STAGE):
                    painted_fir(m, h)
        for x, y, turn, color in ((-0.12, 1.24, 0, "#ef8a3a"), (0.78, 1.34, 40, "#f0a050")):
            with m.at(x, y, STAGE + 0.012, turn=turn):
                f.star(m, 0.07, color, 0.02)
    with m.piece("sun", 0.72, 2.0, 1.13), m.at(0.72, 2.0, 1.13):
        sun(m, 0.21)
    with m.piece("sunRopes", 0.72, 2.0, 1.66), m.at(0.72, 2.0, 1.66):  # they get longer as it sinks
        ropes(m, (-0.1, 0.1), -0.53, 0)
    with m.piece("clouds", 0, 2.02, 1.2):
        for x, z, size in ((-0.42, 1.3, 0.24), (1.5, 1.4, 0.16)):
            with m.at(x, 2.02 if x > 0 else 2.0, z):
                cloud(m, size)
                ropes(m, (-size * 0.5, size * 0.5), size * 0.6, 1.62 - z)
    with m.piece("wavesFar", -1.75, 1.78, STAGE), m.at(-1.75, 1.78, STAGE):
        wave_row(m, 2.2, 5, "#2f86cc", "#d9f0fb", 1, 1.6)
    with m.piece("boat", -1.62, 1.6, STAGE), m.at(-1.62, 1.6, STAGE + 0.06, scale=1.5):
        little_boat(m)
    with m.piece("wavesNear", -1.78, 1.36, STAGE), m.at(-1.78, 1.36, STAGE):
        wave_row(m, 1.7, 3, "#1d5cae", "#eaf8ff", 2, 1.9)


def cabin(m):
    """The front of a log cabin painted on a board, with a lit window and snow on its roof."""
    flat(m, [(-0.34, 0), (0.34, 0), (0.34, 0.34), (-0.34, 0.34)], "#8c5636", deep=0.05)
    for k in range(5):
        m.tube([(-0.37, -0.004, 0.035 + k * 0.066), (0.37, -0.004, 0.035 + k * 0.066)], 0.033, ("#9a6240", "#875032")[k % 2], sides=8)
    with m.at(0, -0.03):
        m.slab([(-0.5, 0.31), (0.5, 0.31), (0.44, 0.4), (0, 0.66), (-0.44, 0.4)], 0.09, "#e6f0fa", back_face=True)
        patch(
            m,
            loop([(-0.42, 0.37), (-0.2, 0.34), (0, 0.39), (0.22, 0.34), (0.42, 0.37), (0.3, 0.47), (0, 0.63), (-0.3, 0.47)], 30),
            "#ffffff",
            thick=0.012,
        )
        with m.at(0.24, 0.0, 0.48):
            m.box(0.1, 0.08, 0.2, "#7d7f8b", bevel=0.01)
            with m.at(z=0.19):
                m.ball(0.065, "#ffffff", scale=(1.1, 1, 0.5), sides=12)
    with m.at(-0.12, -0.04):
        m.box(0.16, 0.02, 0.27, "#4a2a1a", bevel=0.006)
        with m.at(0, -0.012, 0.02):
            m.box(0.115, 0.012, 0.225, "#a8402e", bevel=0.005)
    with m.at(0.15, -0.04, 0.11):
        m.box(0.2, 0.02, 0.16, "#4a2a1a", bevel=0.006)
        with m.at(0, -0.012, 0.02):
            m.box(0.16, 0.01, 0.12, "#ffe07a", material="glow")
        for w, h in ((0.16, 0.012), (0.012, 0.12)):
            with m.at(0, -0.02, 0.08 - h / 2):
                m.box(w, 0.006, h, "#4a2a1a")


def woods(m):
    """The same friends in the woods at night: rows of firs, a cabin, and the moon on ropes."""
    with m.piece("woods", 0, D / 2, STAGE):
        backdrop(m, ("#4a62a8", "#121a44"), 2)
        luck = Random(12)
        with m.at(0, 2.13):
            for _ in range(46):
                x, z = luck.uniform(-2.6, 2.6), luck.uniform(0.85, 1.62)
                if z < back_at(x) - 0.04:
                    with m.at(x, 0, z):
                        dot(m, luck.uniform(0.006, 0.014), "#fdf6c8", "glow", 6)
        with larger(m):
            hill(m, -2.5, -0.1, 0.34, "#7f98cc", "#a9bfe6", 7, 2.07, 0.008)
            hill(m, -0.7, 2.5, 0.44, "#6d86bd", "#93abd9", 8, 2.09, 0.008)
            for x, y, h, color in (
                (-2.2, 2.0, 0.62, "#27566a"),
                (-1.75, 2.02, 0.5, "#2c5f70"),
                (-0.35, 2.02, 0.46, "#2c5f70"),
                (0.1, 2.0, 0.58, "#27566a"),
                (0.62, 2.03, 0.48, "#2c5f70"),
                (1.35, 2.0, 0.64, "#27566a"),
                (2.2, 2.02, 0.56, "#2c5f70"),
                (-2.05, 1.62, 0.7, "#2a7a5c"),
                (-1.62, 1.8, 0.56, "#256b54"),
                (0.35, 1.8, 0.5, "#256b54"),
                (1.0, 1.72, 0.62, "#2a7a5c"),
                (1.72, 1.8, 0.56, "#256b54"),
                (2.1, 1.56, 0.74, "#2a7a5c"),
            ):
                with m.at(x, y, STAGE):
                    painted_fir(m, h, color, "#e8f2ff" if y < 1.9 else "#b9cdea", stand=y < 1.9)
            with m.at(-0.7, 1.76, STAGE):
                cabin(m)
            for x1, x2, y, h in ((-2.45, -1.1, 1.48, 0.1), (0.5, 2.45, 1.44, 0.11), (-0.1, 0.9, 1.62, 0.07)):
                hill(m, x1, x2, h, "#d3e2f6", "#ffffff", round(x1 * 7), y, 0.004)
    path = curve([(-0.95, 1.7, 0), (-0.75, 1.35, 0), (-0.9, 1.0, 0), (-0.45, 0.7, 0), (-0.5, 0.3, 0)], 24)
    drifts = [
        (loop([(x - 0.34, y), (x, y - 0.05), (x + 0.34, y), (x, y + 0.05)], 16), color)
        for x, y, color in (
            (-1.9, 0.8, "#c3d5ef"),
            (-1.6, 1.24, "#d2e0f4"),
            (0.75, 1.3, "#c3d5ef"),
            (1.2, 0.62, "#cbdaf2"),
            (2.05, 0.95, "#c3d5ef"),
            (0.2, 0.6, "#d2e0f4"),
        )
    ]
    steps = [(x + s * 0.045, y + 0.03 * s) for x, y, _ in path[3:-1:2] for s in (-1, 1)]
    prints = [([(x + px, y + py) for px, py in ellipse(0.022, 0.03, 8)], "#8f86a6") for x, y in steps]
    trodden = turned_right([*[(x - 0.12, y) for x, y, _ in path], *[(x + 0.12, y) for x, y, _ in path[::-1]]])
    cloth_floor(m, "woodsCloth", "#e3edfa", [*drifts, (trodden, "#bfb6cb"), *prints])
    with m.piece("moon", 1.15, 2.05, 1.05), m.at(1.15, 2.05, 1.05, scale=1.25):
        with m.at(tilt=90):
            m.lathe([(0.15, 0), (0.152, 0.012), (0.14, 0.018), (0, 0.02)], "#f6f0cc", sides=32, material="glow")
        for x, z, r in ((-0.05, 0.04, 0.032), (0.05, -0.03, 0.024), (0.03, 0.07, 0.016), (-0.04, -0.07, 0.018)):
            with m.at(x, -0.022, z):
                dot(m, r, "#d8cf9e", "glow", 14)
        ropes(m, (-0.08, 0.08), 0.12, 0.5)


# --- the masks ---


def mask(m, laughs):
    """The face of a penguin carved in bone, facing -Y: it laughs, or it cries."""
    r = 0.2
    m.ball(r, BONE, scale=(1, 0.42, 1.06), sides=26)
    face = lambda x, z: -0.42 * math.sqrt(max(0, r * r - x * x - (z / 1.06) ** 2))  # noqa: E731
    # The darker feathers around its face, down to a point between its eyes.
    cap = [
        (-0.196, 0.01),
        (-0.15, 0.03),
        (-0.12, 0.09),
        (-0.05, 0.105),
        (0, 0.05),
        (0.05, 0.105),
        (0.12, 0.09),
        (0.15, 0.03),
        (0.196, 0.01),
    ]
    rows = []
    for t in (0, 0.25, 0.5, 0.75, 0.98):
        row = []
        for x, _, z in curve([(x, 0, z) for x, z in cap], 33):
            a = math.atan2(z / 1.06, x)
            ex, ez = r * 0.995 * math.cos(a), r * 1.055 * math.sin(a)
            px, pz = x + (ex - x) * t, z + (ez - z) * t
            row.append((px, face(px, pz) - 0.007, pz))
        rows.append(row)
    m.sheet(rows, "#cdbf98", smooth=True)

    def line(points, wide=0.0095, color=BONE_DARK):
        m.tube([(x, face(x, z) - 0.008, z) for x, _, z in curve([(x, 0, z) for x, z in points], 13)], wide, color, sides=7)

    for s in (-1, 1):
        if laughs:
            line([(s * 0.1, 0.035), (s * 0.072, 0.072), (s * 0.044, 0.035)], 0.012)
            line([(s * 0.115, 0.1), (s * 0.075, 0.128), (s * 0.04, 0.115)], 0.007)
        else:
            line([(s * 0.11, 0.03), (s * 0.077, 0.012), (s * 0.046, 0.042)], 0.012)
            line([(s * 0.12, 0.075), (s * 0.08, 0.108), (s * 0.04, 0.125)], 0.007)
    if not laughs:
        for x, z in ((-0.095, -0.035), (0.1, -0.055)):
            with m.at(x, face(x, z) - 0.012, z):
                m.lathe([(0, -0.03), (0.016, -0.018), (0.014, -0.004), (0, 0.022)], "#7fb8d6", sides=10)
    # The beak, wide open or with its corners down.
    s = 1 if laughs else -1
    dark = loop(
        [(-0.085, -0.035 + 0.02 * s), (0, -0.05 + 0.012 * (1 - s)), (0.085, -0.035 + 0.02 * s), (0.05, -0.1), (0, -0.125), (-0.05, -0.1)],
        30,
    )
    with m.at(0, face(0, -0.06) - 0.004):
        m.slab(turned_right(dark), 0.03, "#3a1c14")
        up = [
            (-0.1, -0.03 + 0.03 * s),
            (-0.045, -0.012),
            (0, 0.008),
            (0.045, -0.012),
            (0.1, -0.03 + 0.03 * s),
            (0.05, -0.055),
            (0, -0.066),
            (-0.05, -0.055),
        ]
        with m.at(0, -0.045):
            cushion(m, loop(up[::-1], 30), 0.07, "#d9983c")
        low = [(-0.07, -0.09), (0, -0.112), (0.07, -0.09), (0.045, -0.128), (0, -0.145), (-0.045, -0.128)]
        low = [(x, z + (0 if laughs else 0.018)) for x, z in low]
        with m.at(0, -0.03):
            cushion(m, loop(low[::-1], 26), 0.05, "#c07f2e")


def shield(m):
    """Carved wood on the arch, with curls at its sides, a shell under it and both masks."""
    half = [
        (0, 0.3),
        (0.2, 0.285),
        (0.4, 0.33),
        (0.56, 0.27),
        (0.53, 0.12),
        (0.56, -0.04),
        (0.6, -0.2),
        (0.46, -0.27),
        (0.24, -0.24),
        (0.1, -0.33),
        (0, -0.35),
    ]
    outline = loop([*[(-x, z) for x, z in half[1:-1]], *half[:0:-1]], 88)
    outline = turned_right(outline)
    for k, out, color in ((1, 0.05, DARK), (0.965, 0.085, LIGHT), (0.9, 0.095, TIMBER)):
        with m.at(0, -out):
            m.loft([[(x * k, y, z * k) for x, z in outline] for y in (out, 0)], color)
    with m.at(0, -0.097, 0, tilt=90):
        grained(m, 1.0, 0.5, TIMBER, 5, 9, 2)
    for s in (-1, 1):
        for x, z, r, hand in ((0.56, 0.24, 0.075, 1), (0.6, -0.17, 0.085, -1)):
            curl = []
            for k in range(22):
                t = k / 21
                a, far = (0.4 + hand * 0.3) + hand * t * 8.5, r * (1 - 0.8 * t)
                curl.append((s * (x + far * math.cos(a)), -0.085, z + far * math.sin(a)))
            m.tube(curl, 0.019, LIGHT, sides=8)
            with m.at(s * x, -0.09, z):
                m.ball(0.026, GILT, scale=(1, 0.7, 1), sides=10)
    with m.at(0, -0.1, -0.32):  # a shell
        for k in range(7):
            a = math.radians(-66 + 22 * k)
            with m.at(0, 0, 0, lean=math.degrees(a)), m.at(z=0.065):
                m.ball(0.03, (GILT_LIGHT, GILT)[k % 2], scale=(0.62, 0.7, 2.2), sides=9)
        m.ball(0.035, GILT, scale=(1.3, 0.9, 0.8), sides=10)
    for s in (-1, 1):
        with m.at(s * 0.25, -0.11, 0.03 - 0.01 * s, lean=s * 7):
            mask(m, s < 0)


# --- the audience ---


def stuffed(m, w, d, h):
    """The cushion of a seat, round at its edge, lighter in its middle. There are many of them, so it is plainer than `study.padded`."""
    around = [
        (math.copysign(abs(math.cos(a)) ** 0.42, math.cos(a)), math.copysign(abs(math.sin(a)) ** 0.42, math.sin(a)))
        for a in (math.tau * (k + 0.5) / 16 for k in range(16))
    ]
    rings = [
        [(w / 2 * k * x, d / 2 * k * y, h * z) for x, y in around] for k, z in ((0.95, 0), (1, 0.3), (0.94, 0.68), (0.74, 0.92), (0.36, 1))
    ]
    m.loft(rings, lambda at: mixed(RED_DARK, RED, 0.35 + 0.75 * at.z / h), smooth=True, blend=True)


def armchair(m):
    """A red seat with a round back, without its arms, facing -Y."""
    with m.at(0, 0, 0):
        m.box(0.09, 0.22, SEAT - 0.05, "#3a3b42", bevel=0.008)
    with m.at(0, -0.005, SEAT - 0.06):
        m.box(0.34, 0.3, 0.045, RED_DARK, bevel=0.016)
        with m.at(z=0.022):
            stuffed(m, 0.335, 0.3, 0.056)

    def outline(w, low, high, r):
        corner = [(w / 2 - r + r * math.cos(a), high - r + r * math.sin(a)) for a in (math.pi / 2 * k / 3 for k in range(4))]
        dome = [(x, z + 0.022 * (1 - (2 * x / w) ** 2)) for x, z in corner]
        return [(-w / 2 + 0.02, low), (w / 2 - 0.02, low), *dome, (0, high + 0.022), *[(-x, z) for x, z in dome[::-1]]]

    with m.at(0, 0.165, 0, tilt=-1):
        shape = outline(0.365, 0.075, 0.45, 0.085)
        rounded = ((0.07, 0.95), (0.055, 1.0), (0.02, 1.0), (0.0, 0.9))
        middle = 0.26
        m.loft(
            [[(x * k, y - 0.035, middle + (z - middle) * k) for x, z in shape] for y, k in rounded],
            lambda face: RED_LIGHT if face.normal.z > 0.5 else RED if face.normal.y < 0.5 else RED_DARK,
        )
        plate = outline(0.31, 0.1, 0.41, 0.05)  # the metal behind it, which bulges
        m.loft(
            [[(-x * k, y, 0.25 + (z - 0.25) * k) for x, z in plate] for y, k in ((0.03, 1.0), (0.044, 0.985), (0.053, 0.9), (0.06, 0.5))],
            lambda face: (
                IRON_LIGHT if face.normal.z > 0.4 else mixed(IRON, IRON_LIGHT, 0.45 * max(0, (face.calc_center_median().x + 0.14) / 0.28))
            ),
            smooth=True,
        )
        for x in (-0.12, 0.12):
            for z in (0.14, 0.36):
                with m.at(x, 0.0545, z, turn=180):
                    dot(m, 0.011, "#2c2d33", corners=7)


def seat_arm(m):
    """Of wood, on a foot, between two seats."""
    outline = [
        (-0.15, 0.0),
        (-0.09, 0.0),
        (-0.07, 0.03),
        (-0.05, 0.13),
        (0.09, 0.13),
        (0.1, 0.03),
        (0.12, 0),
        (0.17, 0),
        (0.16, 0.16),
        (0.12, 0.2),
        (-0.13, 0.2),
        (-0.155, 0.15),
    ]
    m.loft([[(x, y, z) for y, z in outline] for x in (-0.02, 0.02)], ARM_DARK)
    with m.at(0, -0.01, 0.195):
        m.box(0.06, 0.32, 0.028, lit_wood(ARM, "#8e6545"), bevel=0.011)
        with m.at(0, -0.15, 0.012):
            m.lathe([(0.03, -0.024), (0.036, 0), (0.026, 0.02), (0, 0.027)], ARM, sides=10)


def seat_places():
    """Every seat as (x, y, how far it is turned)."""
    for row in ROWS:
        for s in (-1, 1):
            for x in SEATS:
                yield s * x, row + bend(x), 180 + math.degrees(math.atan(0.1 * s * x))


def audience(m):
    for x, y, turn in seat_places():
        with m.at(x, y, turn=turn):
            armchair(m)
            m.spot("watch", 0, -0.03, SEAT)
    for row in ROWS:
        for s in (-1, 1):
            for x in (SEATS[0] - 0.22, *[x + 0.22 for x in SEATS]):
                with m.at(s * x, row + bend(x), turn=180 + math.degrees(math.atan(0.1 * s * x))):
                    seat_arm(m)


def switch_box(m):
    """For the lights of the stage, worked from the viewer's side. Its lever is a piece."""
    w, deep, low, high = 0.6, 0.3, 0.2, 0.27
    side = [(-deep / 2, 0.03), (deep / 2, 0.03), (deep / 2, high), (-deep / 2, low)]
    m.loft([[(x, y, z) for y, z in side] for x in (-w / 2, w / 2)], lambda face: "#c9ccd0" if face.normal.z > 0.5 else "#7d8188")
    for x in (-w / 2 + 0.05, w / 2 - 0.05):
        for y in (-0.1, 0.1):
            with m.at(x, y):
                m.cyl(0.024, 0.035, "#26272c", sides=12)
    for x in (-w / 2, w / 2):
        m.tube([(x, -deep / 2, 0.035), (x, -deep / 2, low), (x, deep / 2, high), (x, deep / 2, 0.035)], 0.011, "#9da1a8", sides=8)
    with m.at(-0.02, -deep / 2 - 0.004, 0.115):
        m.text("LIGHTS", 0.07, "#24262c", depth=0.006, bold=0.03, width=0.36)
    with m.at(0, 0, (low + high) / 2, tilt=math.degrees(math.atan2(high - low, deep))):
        for k, (x, color) in enumerate(((-0.25, "#3f9a56"), (-0.2, "#d8a83c"), (0.1, "#3a78c8"), (0.15, "#c23a78"))):  # sliders
            with m.at(x, 0):
                m.box(0.017, 0.2, 0.004, "#2b2d33")
                with m.at(0, (0.05, -0.04, 0.02, -0.06)[k]):
                    m.box(0.034, 0.03, 0.026, color, bevel=0.006)
        for x, y, color in ((-0.11, 0.05, "#e0453c"), (-0.01, 0.05, "#46c26a"), (-0.06, -0.05, "#4a7fe0")):
            with m.at(x, y):
                m.lathe([(0.034, 0), (0.036, 0.008), (0.03, 0.01)], "#3a3c43", sides=18)
                with m.at(z=0.008):
                    m.lathe([(0.028, 0), (0.028, 0.01), (0.018, 0.02), (0, 0.023)], color, sides=18)
        with m.at(0.235, 0.0):
            m.box(0.05, 0.2, 0.006, "#2b2d33", bevel=0.002)
    with m.piece("lever", 0.235, -0.07, 0.215), m.at(0.235, -0.07, 0.215):
        m.tube([(0, 0, 0), (0, 0, 0.065)], 0.011, "#b9bdc4", sides=8)
        with m.at(-0.045, 0, 0.07, lean=90):
            m.lathe([(0.012, 0), (0.021, 0.006), (0.021, 0.084), (0.012, 0.09), (0, 0.09)], "#f2c62a", sides=14)
    # Cables: a green one coiled up at its side, a thick black one to the front and a red one under it.
    coil = [(0.33 + 0.012 * math.sin(k * 0.21), 0.055 * math.cos(k * 0.7), 0.1 + 0.05 * math.sin(k * 0.7)) for k in range(30)]
    m.tube(coil, 0.0085, "#3fae4a", sides=6)
    m.tube(
        curve(
            [
                (0.27, -0.14, 0.09),
                (0.31, -0.2, 0.03),
                (0.24, -0.32, 0.012),
                (0.3, -0.46, 0.012),
                (0.2, -0.62, 0.012),
                (0.26, -0.76, 0.012),
                (0.22, -0.9, 0.012),
            ],
            36,
        ),
        0.0125,
        "#1d1d22",
        sides=7,
    )
    m.tube(
        curve([(-0.2, -0.15, 0.04), (-0.17, -0.24, 0.01), (-0.05, -0.27, 0.01), (0.03, -0.21, 0.01), (0.02, -0.14, 0.03)], 18),
        0.009,
        "#d3282e",
        sides=6,
    )


# --- around ---


def trunk(m):
    """Red, for costumes, with a round lid, patches and a scarf that hangs out. Faces -Y."""
    w, deep, h = 0.66, 0.36, 0.23
    m.box(w, deep, h, "#a81c1c", bevel=0.012)
    lid = [(deep / 2 * math.cos(a), h + 0.012 + 0.135 * math.sin(a)) for a in (math.pi * k / 14 for k in range(15))]
    m.loft(
        [[(x, y, z) for y, z in lid] for x in (-w / 2, w / 2)], lambda face: "#cf2f2c" if face.normal.z > 0.4 else "#b32221", smooth=True
    )
    for x in (-w / 2 + 0.02, -0.2, 0.2, w / 2 - 0.02):
        arch_ = [(x, y * 1.02, z + 0.004) for y, z in lid]
        m.tube(arch_, 0.012, "#7a1213", sides=6)
        with m.at(x, -deep / 2 - 0.004):
            m.box(0.035, 0.014, h, "#7a1213", bevel=0.004)
    with m.at(0, 0, h - 0.004):
        m.box(w + 0.016, deep + 0.016, 0.02, "#7a1213", bevel=0.005)
    for s in (-1, 1):
        for z in (0, h - 0.05):
            with m.at(s * (w / 2 - 0.02), -deep / 2 + 0.018, z):
                m.box(0.058, 0.056, 0.05, GILT_LIGHT, bevel=0.01)
    with m.at(0, -deep / 2 - 0.012, h - 0.055):
        m.box(0.08, 0.02, 0.085, GILT_LIGHT, bevel=0.008)
        with m.at(0, -0.012, 0.03):
            dot(m, 0.012, "#2a1a10", corners=10)
    with m.at(0, -deep / 2 - 0.008, 0.082):
        m.text("COSTUMES", 0.082, "#f6e8c8", depth=0.007, bold=0.025, width=0.54)
    for x, a, color, points in ((-0.26, 62, "#b45fc0", 7), (0.02, 48, "#6fbf4a", 8), (0.28, 68, "#5a8fd0", 6), (-0.08, 104, "#e8b23a", 5)):
        a = math.radians(180 - a)
        spot = Vector((x, deep / 2 * 1.02 * math.cos(a), h + 0.016 + 0.138 * math.sin(a)))
        with m.at(*spot, tilt=90 - math.degrees(math.atan2(math.sin(a) / 0.135, -math.cos(a) / (deep / 2))) + 0):
            star = [
                (
                    0.052 * (1 if k % 2 else 0.68) * math.cos(math.pi * k / points),
                    0.052 * (1 if k % 2 else 0.68) * math.sin(math.pi * k / points),
                )
                for k in range(2 * points)
            ]
            m.loft([[(px, py, z) for px, py in star] for z in (-0.004, 0.006)], color)
    m.tube(
        curve([(0.29, -0.17, h + 0.02), (0.3, -0.21, h - 0.02), (0.285, -0.215, 0.1), (0.31, -0.24, 0.02), (0.27, -0.33, 0.014)], 16),
        0.02,
        "#3f9ab0",
        sides=7,
    )


def crates(m):
    """Two open boxes of laths, one with a feather boa in it and a golden cup on top."""

    def lath_box(w, deep, h, seed):
        m.box(w - 0.03, deep - 0.03, h - 0.02, "#7a5c38")
        for y in (-1, 1):
            for k in range(3):
                with m.at(0, y * (deep / 2 - 0.008), 0.01 + k * h / 3):
                    beam(
                        m, w, 0.018, h / 3 - 0.012, ("#d3b27c", "#c5a26a", "#dcc08e")[(k + seed) % 3], k + seed, 0.004, 2, sides=("front",)
                    )
        for x in (-1, 1):
            for k in range(3):
                with m.at(x * (w / 2 - 0.008), 0, 0.01 + k * h / 3):
                    m.box(0.018, deep, h / 3 - 0.012, ("#c5a26a", "#b8955c", "#cdaf78")[(k + seed) % 3], bevel=0.004)
            for y in (-1, 1):
                with m.at(x * (w / 2 - 0.004), y * (deep / 2 - 0.004)):
                    m.box(0.04, 0.04, h + 0.006, "#e0c48e", bevel=0.007)
        with m.at(0, -deep / 2 - 0.012, h / 2, lean=62), m.at(z=-w * 0.46):
            m.box(0.035, 0.012, w * 0.92, "#e0c48e", bevel=0.004)

    with m.at(-0.1, 0.16, turn=8):
        lath_box(0.36, 0.28, 0.25, 0)
        for k in range(3):
            with m.at(0, (k - 1) * 0.09, 0.235):
                m.box(0.35, 0.08, 0.014, ("#d3b27c", "#c5a26a", "#dcc08e")[k], bevel=0.004)
        with m.at(0.07, -0.02, 0.25):
            m.lathe(
                [(0.035, 0), (0.03, 0.01), (0.008, 0.02), (0.008, 0.055), (0.03, 0.075), (0.045, 0.12), (0.04, 0.12), (0, 0.08)],
                "#e07a72",
                sides=18,
            )
    with m.at(-0.05, -0.1, turn=-14):
        lath_box(0.34, 0.26, 0.18, 1)
        luck, feathers = Random(3), []
        line = curve(
            [
                (-0.14, 0.03, 0.18),
                (-0.06, -0.06, 0.225),
                (0.04, 0.05, 0.23),
                (0.12, -0.05, 0.2),
                (0.16, -0.14, 0.12),
                (0.17, -0.165, 0.03),
                (0.24, -0.22, 0.02),
            ],
            40,
        )
        for (ax, ay, az), (bx, by, bz) in itertools.pairwise(line):
            along = Vector((bx - ax, by - ay, bz - az)).normalized()
            for _ in range(16):
                out = Vector((luck.uniform(-1, 1), luck.uniform(-1, 1), luck.uniform(-0.6, 1))).normalized()
                foot = Vector((ax, ay, az)).lerp(Vector((bx, by, bz)), luck.random())
                tip = foot + (out + along * 0.4) * luck.uniform(0.035, 0.06)
                tip.z = max(0.006, tip.z)
                across = out.cross(along).normalized() * 0.009
                shade = mixed("#157c78", "#5fd0c0", luck.random())
                feathers += [([foot - across, foot + across, tip], shade), ([foot + across, foot - across, tip], shade)]
        m.flakes(feathers)


def tools(m):
    """A hammer and a spanner on the carpet."""
    with m.at(0, 0, 0.018, turn=38), m.at(-0.1, lean=90):
        m.lathe([(0.012, 0), (0.014, 0.05), (0.01, 0.15), (0.011, 0.2)], "#b07c46", sides=10)
        with m.at(0, 0, 0.2, tilt=90), m.at(0, 0, -0.045):
            m.lathe(
                [(0.014, 0), (0.02, 0.006), (0.02, 0.022), (0.013, 0.03), (0.013, 0.055), (0.005, 0.09), (0, 0.09)], "#6d727b", sides=12
            )
    with m.at(0.02, -0.14, 0.008, turn=16):
        bar = [
            (-0.07, -0.011),
            (0.07, -0.011),
            (0.085, -0.028),
            (0.12, -0.026),
            (0.105, -0.008),
            (0.105, 0.008),
            (0.12, 0.026),
            (0.085, 0.028),
            (0.07, 0.011),
            (-0.07, 0.011),
        ]
        bar += [(-0.085, 0.028), (-0.12, 0.026), (-0.105, 0.008), (-0.105, -0.008), (-0.12, -0.026), (-0.085, -0.028)]
        m.loft([[(x, y, z) for x, y in bar] for z in (0, 0.012)], lambda face: "#c3c8ce" if face.normal.z > 0.5 else "#878c95")


def painting_things(m):
    """A roller on a long stick that leans on a column, a tray of blue paint, and drops of it on the carpet."""
    blue = "#2f86d8"
    luck = Random(9)
    for _ in range(13):
        x, y, r = luck.uniform(-0.2, 0.3), luck.uniform(-0.16, 0.02), luck.uniform(0.008, 0.028)
        m.flakes([([(x + px, y + py, 0.0065) for px, py in ellipse(r, r * 0.8, 10)], blue)])
    m.tube([(0.02, 0.24, 0.62), (0.0, 0.0, 0.1)], 0.012, "#e0b23c", sides=8)
    m.tube(
        [(0.0, 0.0, 0.11), (-0.005, -0.02, 0.07), (0.09, -0.03, 0.06), (0.09, -0.04, 0.03), (0.06, -0.04, 0.03)], 0.007, "#8b9099", sides=6
    )
    with m.at(-0.09, -0.045, 0.031, lean=90):
        m.cyl(0.03, 0.17, "#3f95e4", sides=16)
        with m.at(z=-0.003):
            m.cyl(0.02, 0.176, "#d9dde2", sides=12)
    with m.at(0.33, 0.02, turn=-8):
        study.rounded(m, 0.27, 0.2, 0.012, 0.03, "#9ba0a8")
        for x, y, w, long in ((0, -0.095, 0.27, 0.012), (0, 0.095, 0.27, 0.012), (-0.13, 0, 0.012, 0.19), (0.13, 0, 0.012, 0.19)):
            with m.at(x, y):
                m.box(w, long, 0.045, "#c6cad0", bevel=0.004)
        patch_ = loop([(-0.1, -0.07), (0.02, -0.08), (0.1, -0.05), (0.07, 0.02), (0.1, 0.07), (-0.02, 0.05), (-0.1, 0.075)], 24)
        m.loft([[(x, y, z) for x, y in patch_] for z in (0.01, 0.016)], blue)


def on_the_apron(m):
    """What the painters left before the curtain: planks with a brush on them, and a pot that has dripped."""
    with m.at(1.02, 0.54, STAGE + 0.007, turn=12):
        for k, (x, y, z, turn) in enumerate(((0, 0, 0, 0), (0.03, 0.05, 0.026, 4))):
            with m.at(x, y, z, turn=turn):
                beam(m, 0.46, 0.09, 0.026, ("#cf9a68", "#dca97a")[k], k + 2, 0.005, 3, sides=("top", "front"))
        with m.at(-0.03, 0.05, 0.062, turn=20):
            m.tube([(0, 0, 0), (0.11, 0, 0)], 0.009, "#e8c23a", sides=8)
            with m.at(-0.035):
                m.box(0.07, 0.044, 0.014, "#8f949c", bevel=0.004)
            with m.at(-0.09):
                m.box(0.05, 0.042, 0.012, "#1f8a7c", bevel=0.004)
    with m.at(1.38, 0.54, STAGE + 0.007):
        m.lathe([(0.05, 0), (0.056, 0.01), (0.056, 0.095), (0.06, 0.1), (0.052, 0.1), (0.05, 0.08), (0, 0.08)], "#51555d", sides=20)
        with m.at(z=0.082):
            m.cyl(0.05, 0.003, "#1f8a7c", sides=20)
        for k in range(4):
            a = -2.1 + k * 0.5
            m.tube(
                [(0.057 * math.cos(a), 0.057 * math.sin(a), 0.1), (0.06 * math.cos(a), 0.06 * math.sin(a), 0.07 - 0.02 * (k % 2))],
                0.009,
                "#27a090",
                sides=6,
            )
        for x, y, r in ((-0.09, -0.06, 0.028), (-0.05, -0.1, 0.016), (0.08, -0.07, 0.02)):
            m.flakes([([(x + px, y + py, 0.0035) for px, py in ellipse(r, r * 0.7, 12)], "#1f8a7c")])


# --- where one goes ---


def ways(m):
    y, *_ = DOOR
    before = [(x, ROWS[0] + bend(x) + 0.39) for x in (-2.42, *(-x for x in SEATS[-2::-1]), 0, *SEATS)]
    m.aisle((-3.66, -1.45), (-3.45, y), (-2.95, y), (-2.86, -0.6), *before)
    for s, name in ((-1, "left"), (1, "right")):
        start = (-2.95, y) if s < 0 else before[-1]
        round_the_end = [(s * 2.95, -0.8), (s * 2.95, -1.5)]
        m.side_way(
            f"row{name}", start, *round_the_end, *[(s * x, ROWS[1] + bend(x) + 0.375) for x in (*SEATS[::-1], 0)[: 6 if s < 0 else 5]]
        )


def build(m):
    shell(m)
    roof(m)
    carpet(m)
    pit(m)
    stage(m)
    curtains(m)
    lamps(m)
    coast(m)
    woods(m)
    way_in(m)
    with m.at(0, FACE - 0.05, 2.39, scale=1.12):
        shield(m)
    for s in (-1, 1):
        pier(m, s)
        front_column(m, s)
        with m.at(s * W / 2, BALCONY[0], turn=-s * 90):
            balcony(m, s)
        for y, z in ((-1.54, 1.0), (-0.49, 0.64)):
            with m.at(s * W / 2, y, z, turn=-s * 90):
                wall_lamp(m)
    audience(m)
    with m.at(0, ROWS[0] + 0.04):
        with m.at(scale=1.27):
            switch_box(m)
        with m.at(0.19, -0.29):  # a step, to reach the lever from
            m.box(0.2, 0.2, 0.1, lit_wood(TIMBER), bevel=0.012)
            m.spot("lights", z=0.1, turn=180)
    with m.at(2.88, -0.22, turn=-52):
        trunk(m)
    with m.at(2.37, -0.144, scale=0.9):
        crates(m)
    with m.at(1.96, -0.4, scale=0.9):
        tools(m)
    with m.at(-2.72, -0.02):
        painting_things(m)
    on_the_apron(m)
    ways(m)
    with m.at(-2.1, -0.33):
        d.chat(m)
    x, y = ACTORS
    m.spot("act", x, y, STAGE)
    m.spot("act", x - 1, y, STAGE)
    m.spot("snowman", x + 1, y, STAGE)
