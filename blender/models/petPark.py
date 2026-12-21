"""A playground for pets: a hollow tree trunk with a boardwalk, a slide, a tire swing and a ride on ropes."""

import math

from lib import curve

from models import pineTree

BARK, BARK_DARK, BARK_LIGHT = "#8a5a34", "#5e3a22", "#b98350"
ROPE, GOLD, GRASS, TEAL = "#d8c06a", "#d9a83a", "#8cc24a", "#3f9c94"
ROCK, ROCK_LIGHT, BRICK = "#4c4e58", "#70737f", "#a0524a"
WIDE = 0.31
"""Half the width of the boardwalk."""
COURT, COURT_LINE, EDGE = "#7f7cc0", "#5f5aa4", "#3f3a44"


def post(m, h):
    """A log standing upright, with rope around it."""
    r = 0.06
    m.cyl(r, h, BARK_DARK, sides=6)
    with m.at(z=h):
        m.cyl(r * 0.8, 0.008, "#dcb87a", sides=6)
    with m.at(z=h * 0.74):
        m.cyl(r * 1.2, 0.05, ROPE, sides=6)


def rock(m, r):
    m.lathe(
        [(r, 0), (r * 1.05, r * 0.5), (r * 0.65, r), (0, r * 1.1)],
        lambda f: ROCK_LIGHT if f.normal.z > 0.5 else ROCK,
        sides=6,
        smooth=False,
    )


def small_pet(m, color):
    """The fluffy pet again, simpler, for statues too small to see closely."""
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
        edge = [(1 + 0.08 * math.sin(k * 2.6), math.tau * k / 16) for k in range(16)]
        m.loft([[(rx * r * math.cos(a), ry * r * math.sin(a), z) for r, a in edge] for z in (0, 0.015)], GRASS)


def gate(m):
    """A golden arch between two brick posts, each with a pet on top."""
    for s, color in ((-1, "#f07a6a"), (1, "#6ad86a")):
        with m.at(s * 0.56):
            m.box(0.24, 0.24, 0.26, BRICK)
            with m.at(z=0.26):
                m.box(0.3, 0.3, 0.05, "#b9bcc4")
                with m.at(0, -0.03, 0.05):
                    small_pet(m, color)
        for shift in (-0.05, 0.05):
            m.tube([(s * 0.56 + shift, 0.1, 0.3), (s * 0.56 + shift, 0.1, 0.72), (s * 0.5 + shift, 0.1, 0.98)], 0.022, GOLD, sides=4)
        with m.at(s * 0.47, 0.06, 0.96, tilt=90):
            m.cyl(0.1, 0.06, GOLD, sides=8)
            m.cyl(0.055, 0.065, "#6a5420", sides=6)
        with m.at(s * 0.47, 0.05, 1.04, lean=s * 14):
            m.cyl(0.07, 0.15, "#5fae3a", top=0.01, sides=4)
    arch = [(0.45 * math.cos(a), 0.98 + 0.16 * math.sin(a)) for a in (math.pi * k / 6 for k in range(7))]
    with m.at(y=0.06):
        m.slab([*arch, *[(x * 0.95, z - 0.2) for x, z in arch[::-1]]], 0.06, "#6a5420", back_face=True)
        with m.at(0, -0.012, 1.02):
            m.text("PETS", 0.14, "#f4dc7a", depth=0.01, width=0.5)
    for s in (-1, 1):  # a fence to both sides
        with m.at(s * 1.2, 0.08):
            m.box(1.0, 0.12, 0.15, BRICK)
            for k in range(5):
                with m.at(-0.4 + k * 0.2, 0, 0.15):
                    m.box(0.05, 0.04, 0.19, BARK_DARK)
            with m.at(0, 0, 0.25):
                m.box(0.98, 0.03, 0.035, BARK_DARK)


def trunk(m):
    """Hollow, with a doorway, a lookout on top and a tire hanging from a beam."""
    n = 12

    def ring(r, z, ragged=0.0):
        return [(r * math.cos(a), r * math.sin(a), z + ragged * math.sin(k * 2.2)) for k, a in ((k, math.tau * k / n) for k in range(n))]

    m.loft([ring(0.48, 0), ring(0.36, 0.22), ring(0.34, 0.8), ring(0.4, 1.1, 0.08), ring(0.33, 1.08, 0.06), ring(0.31, 0.93)], BARK)
    with m.at(z=0.935):
        m.cyl(0.31, 0.01, "#dcb87a", sides=n)
    with m.at(-0.08, -0.42, 0, turn=-8, tilt=8):
        m.slab([(-0.22, 0), (0.22, 0), (0.2, 0.44), (0.09, 0.64), (-0.09, 0.64), (-0.2, 0.44)], 0.05, "#2f1f16")
    for x, z, size in ((-0.08, 0.95, 0.13), (0.06, 0.86, 0.1), (0.16, 0.78, 0.075)):
        with m.at(x, -0.37, z):
            m.text("Z", size, "#3a2416", depth=0.01)
    m.tube([(-0.26, -0.14, 0.7), (-0.5, -0.24, 0.8)], 0.07, BARK, sides=6)  # a sawn-off branch
    with m.at(-0.5, -0.24, 0.8, turn=-64, tilt=70):
        m.cyl(0.062, 0.008, "#dcb87a", sides=6)
    with m.at(-0.3, 0.08, 0.95):  # moss, and a ball on a spring
        m.cyl(0.07, 0.3, "#6fae3a", top=0.05, sides=6)
        with m.at(z=0.3):
            m.cyl(0.025, 0.1, "#9a9ea8", sides=5)
            with m.at(z=0.14):
                m.ball(0.06, "#e8602a", sides=7)
    m.tube([(0.1, -0.1, 1.2), (0.72, -0.14, 1.2)], 0.05, BARK_DARK, sides=6)
    m.tube([(0.62, -0.13, 1.2), (0.62, -0.13, 0.5)], 0.016, ROPE, sides=4)
    with m.at(0.62, -0.08, 0.3, tilt=90):
        m.ring(0.15, 0.06, "#33343c")
    with m.at(0.3, -0.42, 0.06, turn=18):
        m.box(0.26, 0.04, 0.28, BARK_LIGHT)
        with m.at(0, -0.02, 0.14, tilt=90):
            m.cyl(0.09, 0.008, "#3a2416", sides=8)
            m.cyl(0.04, 0.012, "#e0a860", sides=6)


def slide(m):
    """A trough that bends to the right on its way down, with its lip turned up."""
    for x, y, h in ((-0.26, 0.5, 0.9), (0.26, 0.5, 0.9), (-0.16, -0.5, 0.28), (0.42, -0.56, 0.28)):
        with m.at(x, y):
            post(m, h)
    with m.at(0.26, 0.5, 0.9):
        small_pet(m, "#8a5ae0")
    path = curve([(0, 0.56, 0.78), (0, 0.3, 0.52), (0.02, 0, 0.24), (0.08, -0.35, 0.09), (0.16, -0.68, 0.1)], 7)

    def trough(r, down=0.0):
        rows = []
        for x, y, z in path[::-1]:
            around = [math.pi * (1 - k / 5) for k in range(6)]
            rows.append([(x + r * math.cos(a), y, z - down + 0.2 - 0.2 * math.sin(a)) for a in around])
        return rows

    m.sheet(trough(0.2), "#9a6238")
    m.sheet([row[::-1] for row in trough(0.215, 0.015)], BARK_DARK)


def court(m):
    """A purple pool with a dark rim, and a round of sand with the post that the ropes run to."""
    n = 16
    for r, z, color in ((1.0, 0.07, EDGE), (0.92, 0.075, COURT)):
        edge = [(r * math.cos(a), 0.9 * r * math.sin(a)) for a in (math.pi + math.pi * k / n for k in range(n + 1))]
        edge += [(r * 0.96, 0.3), (-r * 0.8, 0.3)]
        m.loft([[(x, y, h) for x, y in edge] for h in (0, z)], color)
    for x, y in ((-0.8, -0.3), (-0.3, -0.76), (0.5, -0.64), (0.84, -0.2)):
        m.tube([(0, 0.15, 0.078), (x, y, 0.078)], 0.012, COURT_LINE, sides=3)
    with m.at(0.25, -0.86):
        m.cyl(0.26, 0.08, EDGE, sides=12)
        m.cyl(0.21, 0.088, "#ecd08a", sides=12)
        m.cyl(0.03, 0.8, BARK_DARK, sides=5)
        m.tube([(-0.24, 0.02, 0.76), (0.24, -0.02, 0.82)], 0.03, BARK_LIGHT, sides=5)


def boardwalk(m):
    """Planks from the rocks to the trunk, and on around the pool to the boulder, with ropes along both sides."""
    line = curve([(-0.24, 0.68, 0.36), (0.22, 0.7, 0.36), (0.6, 0.42, 0.33), (0.9, 0.12, 0.26), (1.16, -0.2, 0.2)], 12)
    sides = []
    for k, (x, y, z) in enumerate(line):
        (x1, y1, _), (x2, y2, _) = line[max(k - 1, 0)], line[min(k + 1, len(line) - 1)]
        length = math.hypot(x2 - x1, y2 - y1)
        across = (-(y2 - y1) / length * WIDE, (x2 - x1) / length * WIDE)
        sides.append(((x - across[0], y - across[1], z), (x + across[0], y + across[1], z)))
    for k in range(len(line) - 1):
        (a, b), (c, d) = sides[k], sides[k + 1]
        near = [tuple(p + (q - p) * 0.97 for p, q in zip(a, c, strict=True)), tuple(p + (q - p) * 0.97 for p, q in zip(b, d, strict=True))]
        m.loft([[(x, y, z + up) for x, y, z in (a, near[0], near[1], b)] for up in (0, 0.04)], ("#b98350", "#a0693a", "#c49260")[k % 3])
    for k in (0, 5, 11):
        x, y, z = sides[k][0]
        with m.at(x, y):
            post(m, z + 0.2)
    tops = [(x, y, z + 0.17) for x, y, z in (sides[k][0] for k in (0, 2, 5))]
    m.tube([tops[0], (tops[1][0], tops[1][1], tops[1][2] - 0.07), tops[2]], 0.016, ROPE, sides=4)
    for k in (0, 3):
        x, y, z = sides[k][1]
        with m.at(x, y):
            post(m, z + 0.2)
    (x1, y1, z1), (x2, y2, z2) = sides[0][1], sides[3][1]
    m.tube([(x1, y1, z1 + 0.17), ((x1 + x2) / 2, (y1 + y2) / 2, z1 + 0.1), (x2, y2, z2 + 0.17)], 0.016, ROPE, sides=4)
    x, y, z = sides[11][0]
    with m.at(x, y, z + 0.2):
        small_pet(m, "#d070d8")


ROPE_TOP, ROPE_SAG = 1.28, 0.08
"""How high the ropes leave the bar, and how far they sag in the middle, high enough for a penguin to hang below."""
ROPES = (((-0.74, 0.36), (0.12, -0.79, 0.78)), ((-0.52, 0.29), (0.54, -0.82, 0.84)))
"""Where each rope leaves the bar, and where it is tied to the post in the sand."""
ALONG = 0.2
"""How far along the first rope its seat hangs."""
SEAT = (*(start + ALONG * (end - start) for start, end in zip(ROPES[0][0], ROPES[0][1])), 0.5)
"""The seat, where penguins sit down to ride: the rope ride in petPark in src/sim/outdoors.ts starts from it."""


def lowest(rope):
    """The middle of a rope, where it sags lowest."""
    (x, y), (end_x, end_y, end_z) = rope
    return (x + end_x) / 2, (y + end_y) / 2, (ROPE_TOP + end_z) / 2 - ROPE_SAG


def rope_ride(m):
    """Two ropes from a bar above the rocks down to the post in the sand, with a seat hanging from one of them."""
    with m.at(-0.66, 0.35, 0.33):
        m.cyl(0.23, 0.05, BARK_LIGHT, sides=10)
    with m.at(-1.45, 0.6, 0.1):  # a ball left on the grass
        m.ball(0.1, "#c4dcea", sides=8)
    with m.at(-0.9, 0.44):
        post(m, ROPE_TOP + 0.08)
    m.tube([(-1.0, 0.47, ROPE_TOP + 0.02), (-0.4, 0.26, ROPE_TOP + 0.06)], 0.035, BARK_DARK, sides=5)
    for (x, y), end in ROPES:
        m.tube([(x, y, ROPE_TOP), lowest(((x, y), end)), end], 0.014, ROPE, sides=4)
        with m.at(x, y - 0.02, ROPE_TOP - 0.14):
            m.box(0.05, 0.05, 0.15, TEAL)
    # The seat is wide enough for a penguin between its ropes, which hang from a bar above its head.
    (x, y), (ex, ey, _) = ROPES[0]
    turn = math.degrees(math.atan2(ey - y, ex - x)) + 90
    sx, sy, sz = SEAT
    hook = ROPE_TOP + 2 * ALONG * (lowest(ROPES[0])[2] - ROPE_TOP)  # the rope above the seat, on its way to the middle
    with m.at(sx, sy, sz, turn=turn):
        m.box(0.38, 0.12, 0.03, TEAL)
        for dx in (-0.17, 0.17):
            m.tube([(dx, 0, 0.02), (dx, 0, 0.55)], 0.01, ROPE, sides=3)
        m.tube([(-0.17, 0, 0.55), (0.17, 0, 0.55)], 0.012, TEAL, sides=4)
        m.tube([(0, 0, 0.55), (0, 0, hook - sz)], 0.01, ROPE, sides=3)


def trough(m):
    """Full of food, with a bowl on its back board."""
    m.box(0.6, 0.24, 0.16, BARK, top=(1.12, 1.25))
    with m.at(0, 0.13):
        m.slab([(-0.22, 0), (0.22, 0), (0.22, 0.3), (0.13, 0.42), (-0.13, 0.42), (-0.22, 0.3)], 0.04, BARK_DARK, back_face=True)
        with m.at(0, -0.06, 0.27):
            m.box(0.16, 0.02, 0.07, "#e0a860", top=(1.3, 1))
    for k in range(5):
        with m.at(-0.24 + k * 0.12, 0.03 * (-1) ** k, 0.17 + 0.03 * (k % 2)):
            m.ball(0.07, ("#e0822a", "#c8602a")[k % 2], sides=5)


def notice_board(m):
    for x in (-0.26, 0.26):
        with m.at(x):
            m.box(0.06, 0.06, 0.4, BARK_DARK)
    with m.at(0, 0, 0.26):
        m.slab([(-0.33, 0), (0.33, 0), (0.33, 0.38), (0.12, 0.42), (0, 0.5), (-0.12, 0.42), (-0.33, 0.38)], 0.05, BARK, back_face=True)
        with m.at(0, -0.055, 0.04):
            m.box(0.56, 0.01, 0.31, "#ecc98a")
        for x, z, color in ((-0.15, 0.13, "#6ad86a"), (0.02, 0.23, "#5fc0f0"), (0.18, 0.27, "#f07a6a")):
            with m.at(x, -0.062, z):
                with m.at(tilt=90):
                    m.cyl(0.065, 0.01, color, sides=8)
                for s in (-1, 1):
                    with m.at(s * 0.02, -0.012, 0.0):
                        m.box(0.018, 0.006, 0.035, "#16161c")
                    with m.at(s * 0.028, -0.004, 0.05, lean=s * 25):
                        m.box(0.03, 0.008, 0.045, color, top=(0.2, 1))


def build(m):
    for x, y, rx, ry in ((-1.3, 0.85, 0.55, 0.36), (1.4, 0.3, 0.55, 0.75)):
        grass(m, x, y, rx, ry)
    with m.at(-0.2, 1.74):
        gate(m)
    with m.at(0.1, 0.05):
        court(m)
    for x, y, r in ((-0.68, 0.32, 0.3), (-0.38, 0.4, 0.28), (-0.1, 0.38, 0.22), (-0.2, 0.68, 0.3), (1.5, -0.4, 0.27), (1.3, -0.5, 0.18)):
        with m.at(x, y):
            rock(m, r)
    boardwalk(m)
    with m.at(1.14, 0.86):
        trunk(m)
    rope_ride(m)
    with m.at(-1.6, -0.5, turn=6):
        slide(m)
    for k in range(3):  # stone steps
        with m.at(-1.05, 0.12 - k * 0.15):
            m.box(0.46, 0.16, 0.24 - k * 0.08, ("#a5a7ac", "#b4b6ba")[k % 2])

    with m.at(0.02, 1.3):  # a hydrant
        m.lathe([(0.1, 0), (0.1, 0.04), (0.075, 0.05), (0.075, 0.24), (0.1, 0.26), (0.06, 0.34), (0, 0.37)], "#d0323a", sides=7)
        with m.at(-0.13, 0, 0.17, lean=90):
            m.cyl(0.035, 0.26, "#a8242c", sides=6)
    with m.at(-1.2, 1.28, turn=10):
        trough(m)
    with m.at(0.7, -1.08, 0.14):  # a beach ball
        m.ball(0.14, lambda f: "#d9444c" if math.atan2(f.normal.y, f.normal.x) % 2.1 < 1.05 else "#f4ecc8", sides=10)
    with m.at(1.56, -1.25, turn=24):
        notice_board(m)
    for x, y, size in ((-1.72, 1.3, 0.55), (-1.7, -1.6, 0.5), (0.62, 1.42, 0.5)):
        with m.at(x, y, scale=size):
            pineTree.build(m)
    with m.at(1.62, 1.6):  # an old tree behind the trunk
        m.tube([(0, 0, 0), (0.02, 0, 0.7), (-0.06, 0, 1.25)], 0.17, "#6b4a32", sides=7)
        m.tube([(0, 0, 0.75), (0.16, -0.1, 1.15)], 0.06, "#6b4a32", sides=5)
        for x, y, z, r in ((-0.2, -0.02, 1.4, 0.3), (0.12, -0.04, 1.5, 0.26), (-0.02, 0.1, 1.62, 0.26)):
            with m.at(x, y, z):
                m.ball(r, lambda f: "#3a7a4e" if f.normal.z > 0.4 else "#25583a", scale=(1, 0.9, 0.75), sides=8)
    for x, seed in ((-0.75, 1), (0.35, 4)):
        with m.at(x, -1.72):
            m.bush(0.6, 0.26, 0.26, "#4f8a6a", "#eaf6f0", seed=seed)
