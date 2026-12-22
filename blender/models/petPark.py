"""A playground for pets: a hollow tree trunk with a boardwalk, a slide, a tire swing and a ride on ropes."""

import math

from lib import curve

from models import pineTree

BARK, BARK_DARK, BARK_LIGHT = "#8a5a34", "#5e3a22", "#b98350"
ROPE, GOLD, GRASS, TEAL = "#d8c06a", "#d9a83a", "#8cc24a", "#3f9c94"
ROCK, ROCK_LIGHT, BRICK = "#4c4e58", "#70737f", "#a0524a"
OAK, OAK_DARK, LEAF, LEAF_LIGHT, LEAF_DARK = "#5f4531", "#4a3525", "#28603c", "#3c7f50", "#1b472c"
WIDE = 0.47
"""Half the width of the boardwalk."""
PLANK = 0.06
"""How thick its planks are, on top of the heights in boardwalk_sides()."""
RAIL = 0.3
"""How far the boardwalk's posts stand up over the underside of its planks."""
COURT, COURT_LINE, EDGE = "#7f7cc0", "#5f5aa4", "#3f3a44"


def post(m, h):
    """A log standing upright, with rope around it."""
    r = 0.09
    m.cyl(r, h, BARK_DARK, sides=6)
    with m.at(z=h):
        m.cyl(r * 0.8, 0.01, "#dcb87a", sides=6)
    with m.at(z=h - 0.13):
        m.cyl(r * 1.2, 0.075, ROPE, sides=6)


def rock(m, r):
    m.lathe(
        [(r, 0), (r * 1.05, r * 0.5), (r * 0.65, r), (0, r * 1.1)],
        lambda f: ROCK_LIGHT if f.normal.z > 0.5 else ROCK,
        sides=6,
        smooth=False,
    )


def small_pet(m, color):
    """The fluffy pet again, simpler and as big as it is on its walks, for statues."""
    with m.at(z=0.09):
        m.ball(0.11, color, scale=(1, 0.95, 0.88), sides=8)
    for lean in (-55, -18, 18, 55):
        with m.at(z=0.1, lean=lean), m.at(z=0.07):
            m.cyl(0.03, 0.08, color, top=0.004, sides=4)
    for s in (-1, 1):
        with m.at(s * 0.035, -0.097, 0.11):
            m.ball(0.03, "#ffffff", scale=(0.9, 0.5, 1.2), sides=5)
            with m.at(0, -0.018):
                m.box(0.016, 0.01, 0.024, "#16161c")


def grass(m, x, y, rx, ry):
    with m.at(x, y):
        edge = [(1 + 0.08 * math.sin(k * 2.6), math.tau * k / 20) for k in range(20)]
        m.loft([[(rx * r * math.cos(a), ry * r * math.sin(a), z) for r, a in edge] for z in (0, 0.015)], GRASS)


def fence(m):
    """Low, on both sides of the opening at the back, with a brick post at each side of that."""
    for s in (-1, 1):
        with m.at(s * GAP, 0.12):
            m.box(0.28, 0.28, 0.34, BRICK)
            with m.at(z=0.34):
                m.box(0.36, 0.36, 0.07, "#b9bcc4")
        with m.at(s * (GAP + 0.95), 0.12):
            m.box(1.65, 0.18, 0.22, BRICK)
            for k in range(7):
                with m.at(-0.7 + k * 0.235, 0, 0.22):
                    m.box(0.075, 0.055, 0.29, BARK_DARK)
            with m.at(0, 0, 0.38):
                m.box(1.62, 0.045, 0.05, BARK_DARK)


def trunk(m):
    """Hollow, with a doorway, a lookout on top and a tire hanging from a beam."""
    n = 14

    def ring(r, z, ragged=0.0):
        return [(r * math.cos(a), r * math.sin(a), z + ragged * math.sin(k * 2.2)) for k, a in ((k, math.tau * k / n) for k in range(n))]

    m.loft([ring(0.72, 0), ring(0.55, 0.33), ring(0.52, 1.2), ring(0.61, 1.65, 0.12), ring(0.5, 1.62, 0.09), ring(0.47, 1.4)], BARK)
    with m.at(z=1.405):
        m.cyl(0.47, 0.012, "#dcb87a", sides=n)
    with m.at(-0.12, -0.63, 0, turn=-8, tilt=8):
        m.slab(
            [(-0.31, 0), (0.31, 0), (0.29, 0.52), (0.22, 0.74), (0.09, 0.87), (-0.09, 0.87), (-0.22, 0.74), (-0.29, 0.52)], 0.07, "#2f1f16"
        )
    for x, z, size in ((-0.12, 1.26, 0.19), (0.09, 1.11, 0.15), (0.24, 0.99, 0.11)):
        with m.at(x, -0.56, z):
            m.text("Z", size, "#3a2416", depth=0.015)
    m.tube([(-0.4, -0.21, 1.05), (-0.75, -0.36, 1.2)], 0.105, BARK, sides=7)  # a sawn-off branch
    with m.at(-0.75, -0.36, 1.2, turn=-64, tilt=70):
        m.cyl(0.093, 0.012, "#dcb87a", sides=7)
    with m.at(-0.45, 0.12, 1.42):  # moss, and a ball on a spring
        m.cyl(0.105, 0.45, "#6fae3a", top=0.075, sides=6)
        with m.at(z=0.45):
            m.cyl(0.038, 0.15, "#9a9ea8", sides=5)
            with m.at(z=0.21):
                m.ball(0.09, "#e8602a", sides=8)
    m.tube([(0.15, -0.15, 1.8), (1.1, -0.21, 1.8)], 0.075, BARK_DARK, sides=6)
    m.tube([(0.94, -0.2, 1.8), (0.94, -0.2, 0.8)], 0.024, ROPE, sides=4)
    with m.at(0.94, -0.11, 0.49, tilt=90):
        m.ring(0.225, 0.09, "#33343c")
    with m.at(0.45, -0.63, 0.09, turn=18):
        m.box(0.4, 0.06, 0.42, BARK_LIGHT)
        with m.at(0, -0.03, 0.21, tilt=90):
            m.cyl(0.14, 0.012, "#3a2416", sides=9)
            m.cyl(0.06, 0.018, "#e0a860", sides=6)


SLIDE = (-2.2, -0.72, 0, 24)
"""Where the slide stands, and how far it is turned: it runs down toward the front and the right."""


def slide(m):
    """A trough of three lengths that bends to the right on its way down, with its lip turned up."""
    for x, y, h in ((-0.37, 0.75, 1.3), (0.37, 0.75, 1.3), (-0.25, -0.75, 0.42), (0.64, -0.84, 0.42)):
        with m.at(x, y):
            post(m, h)
    with m.at(0.37, 0.75, 1.3):
        small_pet(m, "#8a5ae0")
    path = curve([(0, 0.84, 1.12), (0, 0.45, 0.75), (0.03, 0, 0.35), (0.12, -0.52, 0.13), (0.24, -1.0, 0.14)], 8)

    def trough(r, down=0.0):
        rows = []
        for x, y, z in path[::-1]:
            around = [math.pi * (1 - k / 6) for k in range(7)]
            rows.append([(x + r * math.cos(a), y, z - down + 0.3 - 0.3 * math.sin(a)) for a in around])
        return rows

    rows = trough(0.3)
    for k, color in enumerate(("#9a6238", "#8a5630", "#a56b3e")):
        first, last = (0, 2, 4, 7)[k : k + 2]
        m.sheet(rows[first : last + 1], color)
    m.sheet([row[::-1] for row in trough(0.325, 0.022)], BARK_DARK)


SAND = (0.52, -1.22)
"""The middle of the round of sand."""


def court(m):
    """A purple pool with a dark rim, and a round of sand with the post that the ropes run to."""
    with m.at(0.15, 0.08):
        n = 20
        for r, z, color in ((1.5, 0.09, EDGE), (1.38, 0.096, COURT)):
            edge = [(r * math.cos(a), 0.9 * r * math.sin(a)) for a in (math.pi + math.pi * k / n for k in range(n + 1))]
            edge += [(r * 0.96, 0.45), (-r * 0.8, 0.45)]
            m.loft([[(x, y, h) for x, y in edge] for h in (0, z)], color)
        for x, y in ((-1.2, -0.45), (-0.45, -1.14), (0.75, -0.96), (1.26, -0.3)):
            m.tube([(0, 0.22, 0.098), (x, y, 0.098)], 0.016, COURT_LINE, sides=3)
    with m.at(*SAND):
        m.cyl(0.44, 0.1, EDGE, sides=14)
        m.cyl(0.36, 0.11, "#ecd08a", sides=14)
        m.cyl(0.045, 1.04, BARK_DARK, sides=6)
        m.tube([(-0.39, 0.03, 0.99), (0.39, -0.03, 1.08)], 0.045, BARK_LIGHT, sides=5)


def boardwalk_sides():
    """Both edges of the boardwalk under its planks, as (toward the pool, away from it), from the rocks to the boulder."""
    line = curve([(-0.36, 1.02, 0.51), (0.33, 1.05, 0.51), (0.9, 0.63, 0.47), (1.35, 0.18, 0.37), (1.74, -0.3, 0.27)], 12)
    sides = []
    for k, (x, y, z) in enumerate(line):
        (x1, y1, _), (x2, y2, _) = line[max(k - 1, 0)], line[min(k + 1, len(line) - 1)]
        length = math.hypot(x2 - x1, y2 - y1)
        across = (-(y2 - y1) / length * WIDE, (x2 - x1) / length * WIDE)
        sides.append(((x - across[0], y - across[1], z), (x + across[0], y + across[1], z)))
    return sides


def boardwalk(m):
    """Planks from the rocks to the trunk, and on around the pool to the boulder, with ropes along both sides."""
    sides = boardwalk_sides()
    for k in range(len(sides) - 1):
        (a, b), (c, d) = sides[k], sides[k + 1]
        near = [tuple(p + (q - p) * 0.97 for p, q in zip(a, c, strict=True)), tuple(p + (q - p) * 0.97 for p, q in zip(b, d, strict=True))]
        m.loft([[(x, y, z + up) for x, y, z in (a, near[0], near[1], b)] for up in (0, PLANK)], ("#b98350", "#a0693a", "#c49260")[k % 3])
    for k in (0, 5, 11):
        x, y, z = sides[k][0]
        with m.at(x, y):
            post(m, z + RAIL)
    tops = [(x, y, z + 0.25) for x, y, z in (sides[k][0] for k in (0, 2, 5))]
    m.tube([tops[0], (tops[1][0], tops[1][1], tops[1][2] - 0.1), tops[2]], 0.024, ROPE, sides=4)
    for k in (0, 3):
        x, y, z = sides[k][1]
        with m.at(x, y):
            post(m, z + RAIL)
    (x1, y1, z1), (x2, y2, z2) = sides[0][1], sides[3][1]
    m.tube([(x1, y1, z1 + 0.25), ((x1 + x2) / 2, (y1 + y2) / 2, z1 + 0.15), (x2, y2, z2 + 0.25)], 0.024, ROPE, sides=4)
    x, y, z = sides[11][0]
    with m.at(x, y, z + RAIL):
        small_pet(m, "#d070d8")


ROPE_TOP, ROPE_SAG = 1.75, 0.1
"""How high the ropes leave the bar, and how far they sag in the middle, high enough for a penguin to hang below."""
ROPES = (((-1.11, 0.54), (0.18, -1.19, 1.0)), ((-0.78, 0.43), (0.81, -1.24, 1.07)))
"""Where each rope leaves the bar, and where it is tied to the post in the sand."""
ALONG = 0.2
"""How far along the first rope its seat hangs."""
SEAT = (*(start + ALONG * (end - start) for start, end in zip(ROPES[0][0], ROPES[0][1])), 0.76)
"""The seat, where penguins sit down to ride: the rope ride in petPark in src/sim/plans/parks.ts starts from it."""


def lowest(rope):
    """The middle of a rope, where it sags lowest."""
    (x, y), (end_x, end_y, end_z) = rope
    return (x + end_x) / 2, (y + end_y) / 2, (ROPE_TOP + end_z) / 2 - ROPE_SAG


def rope_ride(m):
    """Two ropes from a bar above the rocks down to the post in the sand, with a seat hanging from one of them."""
    with m.at(-0.99, 0.52, 0.49):
        m.cyl(0.36, 0.08, BARK_LIGHT, sides=12)
    with m.at(-2.2, 0.95, 0.14):  # a ball left on the grass
        m.ball(0.14, "#c4dcea", sides=9)
    with m.at(-1.36, 0.67):
        post(m, ROPE_TOP + 0.12)
    m.tube([(-1.52, 0.72, ROPE_TOP + 0.03), (-0.6, 0.39, ROPE_TOP + 0.09)], 0.052, BARK_DARK, sides=6)
    for (x, y), end in ROPES:
        m.tube([(x, y, ROPE_TOP), lowest(((x, y), end)), end], 0.02, ROPE, sides=4)
        with m.at(x, y - 0.03, ROPE_TOP - 0.2):
            m.box(0.075, 0.075, 0.22, TEAL)
    # The seat is wide enough for a penguin between its ropes, which hang from a bar above its head.
    (x, y), (ex, ey, _) = ROPES[0]
    turn = math.degrees(math.atan2(ey - y, ex - x)) + 90
    sx, sy, sz = SEAT
    hook = ROPE_TOP + 2 * ALONG * (lowest(ROPES[0])[2] - ROPE_TOP)  # the rope above the seat, on its way to the middle
    with m.at(sx, sy, sz, turn=turn):
        m.box(0.44, 0.2, 0.04, TEAL)
        for dx in (-0.2, 0.2):
            m.tube([(dx, 0, 0.03), (dx, 0, 0.6)], 0.014, ROPE, sides=3)
        m.tube([(-0.2, 0, 0.6), (0.2, 0, 0.6)], 0.018, TEAL, sides=4)
        m.tube([(0, 0, 0.6), (0, 0, hook - sz)], 0.014, ROPE, sides=3)


def trough(m):
    """Full of food, with a bowl on its back board."""
    m.box(0.92, 0.37, 0.25, BARK, top=(1.12, 1.25))
    with m.at(0, 0.2):
        m.slab([(-0.34, 0), (0.34, 0), (0.34, 0.46), (0.2, 0.64), (-0.2, 0.64), (-0.34, 0.46)], 0.06, BARK_DARK, back_face=True)
        with m.at(0, -0.09, 0.42):
            m.box(0.25, 0.03, 0.11, "#e0a860", top=(1.3, 1))
    for k in range(6):
        with m.at(-0.39 + k * 0.156, 0.045 * (-1) ** k, 0.26 + 0.04 * (k % 2)):
            m.ball(0.1, ("#e0822a", "#c8602a")[k % 2], sides=5)


def notice_board(m):
    for x in (-0.42, 0.42):
        with m.at(x):
            m.box(0.095, 0.095, 0.6, BARK_DARK)
    with m.at(0, 0, 0.4):
        m.slab([(-0.54, 0), (0.54, 0), (0.54, 0.61), (0.2, 0.68), (0, 0.8), (-0.2, 0.68), (-0.54, 0.61)], 0.08, BARK, back_face=True)
        with m.at(0, -0.087, 0.06):
            m.box(0.92, 0.015, 0.5, "#ecc98a")
        for x, z, color in ((-0.25, 0.2, "#6ad86a"), (0.03, 0.36, "#5fc0f0"), (0.29, 0.43, "#f07a6a")):
            with m.at(x, -0.098, z):
                with m.at(tilt=90):
                    m.cyl(0.105, 0.015, color, sides=9)
                for s in (-1, 1):
                    with m.at(s * 0.032, -0.019, 0.0):
                        m.box(0.029, 0.01, 0.057, "#16161c")
                    with m.at(s * 0.045, -0.006, 0.08, lean=s * 25):
                        m.box(0.05, 0.013, 0.073, color, top=(0.2, 1))


OPENING, GAP = (-0.3, 2.6), 0.72
"""The opening in the fence: where its middle is, and how far from that the post on each side."""
TRUNK = (1.71, 1.29)
OAKS = (
    ((1.18, 2.36), 0.17, (((-0.32, -0.03, 2.1), 0.45), ((0.2, -0.1, 2.25), 0.42), ((-0.05, 0.1, 2.45), 0.42))),
    (
        (2.52, 2.24),
        0.27,
        (((-0.1, 0.02, 2.62), 0.56), ((-0.66, 0.1, 2.36), 0.5), ((-0.3, -0.55, 2.3), 0.52), ((-0.42, 0.15, 2.95), 0.46)),
    ),
)
"""The two old oaks at the back: where each stands, how thick its trunk is, and its clumps of leaves: the middle of each
from the foot of the trunk, and how big."""
PINES = ((-2.57, 1.95, 0.84), (-2.55, -2.45, 0.8), (0.48, 2.12, 0.7))
"""Each pine's place and size."""


def oak(m, thick, clumps):
    """An old tree: a stout, dark trunk with roots, a limb to each clump of leaves."""
    n = m.q(24, 9)
    rings = []
    for z, r, rooted in ((0, 1.3, 0.26), (0.12, 1.1, 0.14), (0.7, 0.92, 0), (1.5, 0.95, 0), (2.1, 0.6, 0)):
        around = [math.tau * k / n for k in range(n)]
        rings.append([(thick * r * (1 + rooted * math.cos(3 * a)) * math.cos(a), thick * r * math.sin(a), z) for a in around])
    m.loft(rings, lambda f: OAK_DARK if f.normal.x > 0.4 else OAK, smooth=True, open_ends=(True, True))
    for (x, y, z), _ in clumps[1:3]:
        m.tube([(0, 0, 1.2), (x * 0.5, y * 0.5, 1.55), (x * 0.9, y * 0.9, z - 0.15)], thick * 0.42, OAK, sides=5)
    for k, ((x, y, z), r) in enumerate(clumps):
        with m.at(x, y, z, turn=k * 40):
            m.ball(r, lambda f: LEAF_LIGHT if f.normal.z > 0.45 else LEAF if f.normal.z > -0.2 else LEAF_DARK, scale=(1, 1, 0.75), sides=9)


def build(m):
    for x, y, rx, ry in ((-2.0, 1.12, 0.9, 0.95), (2.08, 0.5, 0.84, 1.62)):
        grass(m, x, y, rx, ry)
    with m.at(*OPENING):
        fence(m)
    court(m)
    for x, y, r in (
        (-1.02, 0.48, 0.45),
        (-0.57, 0.6, 0.42),
        (-0.15, 0.57, 0.33),
        (-0.3, 1.02, 0.45),
        (2.3, -0.56, 0.42),
        (1.86, -0.78, 0.27),
    ):
        with m.at(x, y):
            rock(m, r)
    boardwalk(m)
    with m.at(*TRUNK):
        trunk(m)
    rope_ride(m)
    with m.at(*SLIDE):
        slide(m)
    with m.at(-2.36, 0.52):  # a stump to hop up from the steps to the slide's top
        m.cyl(0.13, 0.8, BARK, sides=6)
        with m.at(z=0.8):
            m.cyl(0.105, 0.01, "#dcb87a", sides=6)
    for k in range(3):  # stone steps
        with m.at(-1.6, 0.2 - k * 0.24):
            m.box(0.72, 0.25, 0.45 - k * 0.15, ("#a5a7ac", "#b4b6ba")[k % 2])
    for k in range(3):  # and more behind the rocks, down to the opening in the fence
        with m.at(-0.95, 0.94 + k * 0.23):
            m.box(0.6, 0.24, 0.42 - k * 0.14, ("#b4b6ba", "#a5a7ac")[k % 2])

    with m.at(0.0, 2.0):  # a hydrant
        m.lathe([(0.13, 0), (0.13, 0.05), (0.1, 0.065), (0.1, 0.31), (0.13, 0.335), (0.08, 0.44), (0, 0.48)], "#d0323a", sides=8)
        with m.at(-0.17, 0, 0.22, lean=90):
            m.cyl(0.046, 0.34, "#a8242c", sides=6)
    with m.at(-1.65, 1.95, turn=10):
        trough(m)
    with m.at(1.15, -1.55, 0.19):  # a beach ball
        m.ball(0.19, lambda f: "#d9444c" if math.atan2(f.normal.y, f.normal.x) % 2.1 < 1.05 else "#f4ecc8", sides=12)
    with m.at(2.32, -1.85, turn=24):
        notice_board(m)
    for x, y, size in PINES:
        with m.at(x, y, scale=size):
            pineTree.build(m)
    for foot, thick, clumps in OAKS:
        with m.at(*foot):
            oak(m, thick, clumps)
    for x, seed in ((-1.15, 1), (0.55, 4)):
        with m.at(x, -2.6, 0.02):
            m.bush(0.9, 0.39, 0.39, "#4f8a6a", "#eaf6f0", seed=seed)
