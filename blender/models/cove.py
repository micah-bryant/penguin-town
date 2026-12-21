"""A snowy beach: logs around a fire, a hut for the lifeguard, a deck with a table, and the sea to surf in.

It stands on the shore: its back row on the island's snow and its front row in the sea itself, at SEA_LEVEL. Its own
ground is a little headland of the island's beach over the rows between, so it runs into the island's beach wherever
that falls. Penguins come in at the back down a low wooden staircase with handrails and lamps."""

import itertools
import math

from lib import SEA_LEVEL, SHORE_TOP, curve, loop, shore
from models.campfire import flame

from models import pineTree

PATH = "#b3a894"
WOOD, WOOD_DARK, WOOD_LIGHT = "#a5703c", "#7a4f2a", "#d9ae72"
TEAL, TEAL_DARK = "#4f9c94", "#3a7570"
ROCK, ROCK_LIGHT = "#4c4e58", "#70737f"
FOAM = "#c4ecfa"
BOARDWALK = 0.045
"""The top of the staircase's planks, where penguins walk in."""
LAND = [(-1.2, -0.6), (-0.6, -0.8), (0.1, -0.84), (0.8, -0.76), (1.25, -0.52), (1.45, -0.15), (1.58, 0.25)]
LAND += [(1.75, 0.6), (1.93, 0.88), (1.97, 1.15), (1.0, 1.2), (0.0, 1.17), (-1.0, 1.21), (-1.97, 1.15), (-1.92, 0.86)]
LAND += [(-1.72, 0.56), (-1.55, 0.2), (-1.42, -0.25)]
"""Points on the edge of the cove's own beach, counter-clockwise from above. Its sides curve in toward the sea, so
its bank is under the island's water by the sides of its tiles wherever the island's coast runs back across them; at
the back it stops just inside the back row, under the island's snow."""
FIRE = (-0.75, 0.05)
LOGS = ((-0.46, 0.24, 50, 0.56), (0.36, 0.42, -32, 0.6), (-0.1, -0.45, 15, 0.6))
"""Where each log lies from the fire, its turn and its length."""
HUT, CHAIR, DECK = (0.05, 1.42), (-0.6, 1.42, 10), (1.0, 0.25)
DECK_CHAIRS, DECK_FLOOR = 0.36, 0.045
"""How far each chair is from the middle of the round deck, to either side of its table, and the height of the deck
under its boards: low, for penguins to step up onto from the beach."""
DECK_RAIL = [math.radians(a) for a in (250, 270, 290)]
"""Where the posts of the round deck's railing stand round its front, leaving the way open to its chairs."""
PINES = ((-1.78, 1.8, 0.42), (-0.36, 1.76, 0.5), (1.62, 1.62, 0.5))
BACK_ROCKS = ((1.5, 1.3, 0.24), (1.78, 0.98, 0.16))
"""Dark rocks behind the beach on its right, with a pine, as in the original."""
LIGHTS_POST = (1.5, 0.56)
"""The post at the back of the round deck that the hut's string of coloured lights hangs to."""
PATH_X = -1.1
"""The middle of the staircase in from the back."""
FLAT = 0.008
"""How high things lying flat on the beach stand: over the island's snow at 0 wherever it reaches across the cove's own
ground, by enough not to flicker from far away."""
UMBRELLA = (-1.58, 0.7)
"""Out at the side by the chest, where from the front and from the side it hides neither the fire nor the staircase."""
TOWELS = ((0.0, -0.1, 4, ("#9a4ab0", "#d88ad8")), (0.36, -0.12, 12, ("#2fa85a", "#8fe8c0")))
"""Where each towel lies on the beach, its turn and its colours."""


def blob(m, points, z, color):
    m.loft([[(x, y, h) for x, y in points] for h in (0, z)], color)


def rounded(points):
    """A smooth outline through the points."""
    return [(x, y) for x, y, _ in curve([(x, y, 0) for x, y in [*points, points[0]]], len(points) * 3 + 1)[:-1]]


def rock(m, r):
    m.lathe(
        [(r, 0), (r * 1.05, r * 0.5), (r * 0.6, r), (0, r * 1.1)], lambda f: ROCK_LIGHT if f.normal.z > 0.5 else ROCK, sides=6, smooth=False
    )


def log(m, length):
    with m.at(0, 0, 0.085):
        m.tube([(-length / 2, 0, 0), (length / 2, 0, 0)], 0.085, WOOD_DARK, sides=8)
        for s in (-1, 1):
            with m.at(s * length / 2, lean=s * 90):
                m.cyl(0.068, 0.008, WOOD_LIGHT, sides=8)


def fire(m):
    for k in range(9):
        a = math.tau * k / 9
        with m.at(0.24 * math.cos(a), 0.24 * math.sin(a), turn=math.degrees(a)):
            m.box(0.09, 0.14, 0.08, ("#7d7f88", "#6b6d76")[k % 2], top=(0.7, 0.8))
    for k in range(4):
        a = math.tau * k / 4 + 0.4
        m.tube([(0.17 * math.cos(a), 0.17 * math.sin(a), 0.03), (0, 0, 0.14)], 0.03, WOOD_DARK)
    flame(m, 0.12, 0.42, "#ffd84a", 0, 0)
    for k in range(3):
        with m.at(0.08 * math.cos(2.1 * k), 0.08 * math.sin(2.1 * k)):
            flame(m, 0.07, 0.3, "#f5841f", 8, 120 * k)


def hut(m):
    """On short legs, open at the front, with a red roof and a map on its back wall."""
    for x in (-0.42, 0.42):
        for y in (-0.3, 0.3):
            with m.at(x, y):
                m.box(0.08, 0.08, 0.2, TEAL)
    with m.at(z=0.16):
        m.box(1.04, 0.82, 0.05, WOOD)
    with m.at(0, 0.33, 0.21):
        m.box(0.96, 0.06, 0.8, "#8a8a3a")
        with m.at(-0.08, -0.035, 0.14):
            m.box(0.5, 0.02, 0.36, "#6fc4e4")
            for x, z, r in ((-0.1, 0.2, 0.1), (0.1, 0.14, 0.08)):
                with m.at(x, -0.012, z):
                    m.ball(r, "#f4f9ff", scale=(1.2, 0.1, 0.7), sides=8)
    for x in (-0.45, 0.45):
        m.tube([(x, -0.34, 0.2), (x * 1.04, -0.16, 1.0)], 0.04, TEAL, sides=4)
        with m.at(x, 0, 0.21):
            m.box(0.05, 0.6, 0.2, TEAL_DARK)
    with m.at(0.2, 0.05, 0.21):  # a desk with a radio and a first-aid box
        m.box(0.38, 0.24, 0.17, TEAL_DARK)
        with m.at(0.06, 0, 0.17):
            m.box(0.15, 0.1, 0.1, "#f2f2ea")
            with m.at(0, -0.053, 0.05):
                for w, h in ((0.06, 0.02), (0.02, 0.06)):
                    with m.at(z=-h / 2):
                        m.box(w, 0.004, h, "#d9323a")
    with m.at(-0.22, 0.05, 0.21):
        m.box(0.24, 0.2, 0.1, WOOD_DARK)
        with m.at(z=0.1):
            m.box(0.22, 0.14, 0.14, "#5f5a44")
            for x, w, color in ((-0.05, 0.08, "#5fe06a"), (0.03, 0.03, "#f0922e"), (0.08, 0.03, "#d9323a")):
                with m.at(x, -0.072, 0.07):
                    m.box(w, 0.01, 0.035, color)
    m.loft(
        [
            [(sx * x, 0.14 + sy * x * 0.66, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for x, z in ((0.58, 0.98), (0.4, 1.18), (0.16, 1.32))
        ],
        "#a8383c",
    )
    for z, x in ((1.05, 1.05), (1.13, 0.9), (1.21, 0.72)):
        with m.at(0, 0.14, z):
            m.box(x, x * 0.66, 0.016, "#7f282e")
    for k in range(2):  # steps
        with m.at(0.12, -0.46 - k * 0.1, 0.1 - k * 0.07):
            m.box(0.36, 0.1, 0.03, TEAL)
    for s in (-1, 1):
        m.tube([(0.12 + s * 0.2, -0.42, 0.2), (0.12 + s * 0.2, -0.64, 0.02)], 0.03, TEAL_DARK, sides=4)
    with m.at(0.49, -0.36, 0.66, tilt=84):  # the sign on its front post
        m.cyl(0.13, 0.04, "#f2ead0", sides=14)
        for w, h in ((0.15, 0.045), (0.045, 0.15)):
            with m.at(z=0.04):
                m.box(w, h, 0.006, "#d9323a")


def chair(m):
    """The lifeguard's, high up, with a ring leaning on it."""
    white = "#f2efe2"
    for x in (-0.15, 0.15):
        m.tube([(x, -0.2, 0), (x * 0.85, -0.08, 0.45)], 0.03, white, sides=4)
        m.tube([(x, 0.2, 0), (x * 0.85, 0.1, 0.45)], 0.03, white, sides=4)
        with m.at(x, 0, 0.57):
            m.box(0.06, 0.3, 0.03, white)
    for z in (0.14, 0.29):
        with m.at(0, -0.15 + z * 0.15, z):
            m.box(0.28, 0.06, 0.025, white)
    with m.at(z=0.44):
        m.box(0.34, 0.3, 0.03, white)
    for k in range(3):
        with m.at(-0.1 + k * 0.1, 0.14, 0.46, tilt=-12):
            m.box(0.085, 0.025, 0.36 + (0.05 if k == 1 else 0), white)
    with m.at(0, -0.24, 0.17), m.at(tilt=72):  # leaning on its front
        m.ring(
            0.12,
            0.042,
            lambda f: "#d9323a" if math.atan2(f.calc_center_median().y, f.calc_center_median().x) % (math.pi / 2) < 0.8 else "#f6f2ea",
        )


def lamp(m):
    """A lantern on top of a post: a cap over a warm light."""
    m.box(0.05, 0.05, 0.03, "#5c606a")
    with m.at(z=0.065):
        m.ball(0.045, "#ffe89a", sides=6, material="glow")
    with m.at(z=0.1):
        m.cyl(0.055, 0.03, "#5c606a", top=0.015, sides=6)


def staircase(m):
    """The way in at the back, after the original's wooden staircase: low planks between side boards, with a handrail
    on posts down each side, rising toward the back, and a lantern on the posts at each end. Its planks are only a
    little over the snow, so penguins walk in on the level."""
    for k in range(9):
        with m.at(PATH_X + 0.01 * (-1) ** k, 0.98 + k * 0.11):
            m.box(0.4, 0.1, BOARDWALK, ("#b98350", "#a5703c")[k % 2])
    for s in (-1, 1):
        with m.at(PATH_X + s * 0.22, 1.42):  # no higher than the planks, for penguins to step past their ends
            m.box(0.04, 0.96, BOARDWALK, WOOD_DARK)
        x = PATH_X + s * 0.27
        rail = [(x, y, 0.36 + 0.12 * (y - 1.16) / 0.74) for y in (1.16, 1.53, 1.9)]
        for px, py, pz in rail:
            with m.at(px, py):
                m.box(0.05, 0.05, pz, WOOD)
        m.tube([(px, py, pz + 0.01) for px, py, pz in rail], 0.018, WOOD_LIGHT, sides=4)
        for px, py, pz in (rail[0], rail[-1]):
            with m.at(px, py, pz + 0.02):
                lamp(m)


def umbrella(m):
    with m.at(tilt=-6, lean=-5):
        m.cyl(0.018, 1.0, "#c4c8d0", sides=5)
        with m.at(z=0.82):
            for k in range(8):
                a, b = math.tau * k / 8, math.tau * (k + 1) / 8
                m.loft(
                    [[(0.46 * math.cos(t), 0.46 * math.sin(t), 0) for t in (a, b)] + [(0, 0, 0.14)], [(0, 0, 0.22)]],
                    ("#e0382c", "#f2c23a")[k % 2],
                )


def surfboard(m, color, stripe, length=0.8):
    """Lies flat, pointing along X."""
    edge = [(length / 2 * math.cos(a), 0.13 * math.sin(a) * (1 - 0.2 * math.cos(a))) for a in (math.tau * k / 12 for k in range(12))]
    blob(m, edge, 0.03, color)
    with m.at(z=0.031):
        m.sheet([[(-length * 0.4, y, 0), (length * 0.4, y, 0)] for y in (-0.022, 0.022)], stripe)


def chest(m):
    m.box(0.36, 0.22, 0.15, "#6f9440")
    with m.at(z=0.15):
        m.box(0.3, 0.16, 0.03, "#f2c23a")
        for x in (-0.08, 0.04, 0.1):
            with m.at(x, 0, 0.03):
                m.ball(0.04, "#f2c23a", sides=6)
    with m.at(0, 0.1, 0.15, tilt=-60):
        m.box(0.37, 0.05, 0.2, "#587a30")


def deck(m):
    """Round, with a table, two red chairs and a drink."""
    m.cyl(0.5, DECK_FLOOR, "#7d4a2a", sides=20)
    with m.at(z=DECK_FLOOR):
        m.cyl(0.47, 0.008, "#a5683a", sides=20)
        m.cyl(0.06, 0.16, WOOD_DARK, sides=6)
        with m.at(z=0.16):
            m.box(0.24, 0.28, 0.03, "#e6d49a")
            with m.at(-0.07, 0.02, 0.03):
                m.ball(0.05, "#5fa83a", sides=7)
            with m.at(0.08, -0.02, 0.03):
                m.cyl(0.02, 0.09, "#3fb4a4", top=0.035, sides=7)
        around = [(0.45 * math.cos(a), 0.45 * math.sin(a)) for a in DECK_RAIL]
        for x, y in around:
            with m.at(x, y):
                m.cyl(0.018, 0.16, "#6a6e78", sides=5)
        for (x1, y1), (x2, y2) in itertools.pairwise(around):
            m.tube([(x1, y1, 0.15), ((x1 + x2) * 0.51, (y1 + y2) * 0.51, 0.09), (x2, y2, 0.15)], 0.012, "#d9b878", sides=3)
        for s in (-1, 1):
            with m.at(s * DECK_CHAIRS, 0, turn=s * -90):
                for x in (-0.1, 0.1):  # set back, clear of a penguin on the seat
                    with m.at(x, 0.12):
                        m.cyl(0.018, 0.36, "#d9c27a", sides=5)
                with m.at(0, 0.02, 0.12):
                    m.box(0.2, 0.2, 0.03, "#c23a3a")
                with m.at(0, 0.12, 0.22):
                    m.box(0.18, 0.025, 0.1, "#c23a3a")


def build(m):
    shore(m, LAND)
    with m.at(z=SHORE_TOP):
        blob(
            m,
            loop([(-1.3, 0.95), (-0.6, 0.72), (0.3, 0.7), (0.6, 0.82), (0.1, 1.02), (-0.6, 1.1), (-1.25, 1.1)], 24),
            FLAT - SHORE_TOP,
            PATH,
        )
    # A rope of floats across the sea in front, a board floating by it, and rocks at the water's edge.
    floats = curve([(-0.3, -1.9, 0), (0.6, -1.94, 0), (1.4, -1.86, 0), (1.85, -1.55, 0)], 8)
    floats = [(x, y, SEA_LEVEL + 0.01) for x, y, _ in floats]
    m.tube(floats, 0.01, "#e8e4d8", sides=3)
    for k, (x, y, z) in enumerate(floats):
        with m.at(x, y, z):
            m.ball(0.035, ("#f4f4f0", "#2f62c8")[k % 2], sides=6)
    with m.at(-1.35, -1.45, SEA_LEVEL - 0.01, turn=20):
        surfboard(m, "#f2e23a", "#d9323a")
    for x, y, r in ((-0.5, -1.22, 0.3), (-0.15, -1.34, 0.2), (1.62, -0.72, 0.22)):
        with m.at(x, y, SEA_LEVEL - 0.1):
            rock(m, r)
    for x, y, r in ((-0.2, 1.6, 0.2), (0.96, 1.55, 0.24)):
        with m.at(x, y):
            rock(m, r)

    with m.at(*FIRE):
        fire(m)
        for x, y, turn, length in LOGS:
            with m.at(x, y, turn=turn):
                log(m, length)
    with m.at(*HUT):
        hut(m)
    with m.at(*CHAIR[:2], turn=CHAIR[2]):
        chair(m)
    with m.at(*UMBRELLA, scale=0.8):
        umbrella(m)
    with m.at(-1.72, 1.0, turn=15):
        chest(m)
    for x, y, turn, colors in TOWELS:
        with m.at(x, y, FLAT, turn=turn):
            m.sheet([[(-0.14, v, 0), (0.14, v, 0)] for v in (-0.27, 0.27)], colors[0])
            for k in range(3):
                with m.at(-0.05 + 0.08 * (k % 2), -0.18 + k * 0.18, 0.004):
                    m.cyl(0.055, 0.002, colors[1], sides=8)
    # Boards standing in the snow, in colours of their own, not the Surf Shop's; a boardwalk to the deck; and lights on
    # a string from the hut to a post behind the deck.
    for x, color, stripe in ((0.82, "#2f8fd8", "#ffffff"), (0.97, "#3fb48a", "#f2e23a")):
        with m.at(x, 1.45, 0.47, tilt=80), m.at(turn=90):
            surfboard(m, color, stripe, 0.75)
    for k in range(3):
        with m.at(0.33 + k * 0.12, 0.64 - 0.03 * k, 0, turn=3 * (-1) ** k - 20):
            m.box(0.105, 0.34, 0.035, (WOOD, "#8f6030")[k % 2])
    with m.at(*DECK):
        deck(m)
    for x, y, r in BACK_ROCKS:
        with m.at(x, y):
            rock(m, r)
    px, py = LIGHTS_POST
    with m.at(px, py):
        m.cyl(0.03, 0.98, WOOD_DARK, sides=5)
    start = (HUT[0] + 0.6, 1.12, 1.08)
    wire = [
        (start[0] + (px - start[0]) * t, start[1] + (py - start[1]) * t, 1.08 - 0.12 * t - 0.4 * t * (1 - t))
        for t in (k / 5 for k in range(6))
    ]
    m.tube(wire, 0.01, "#2c2c34", sides=3)
    for k, (x, y, z) in enumerate(wire[1:-1]):
        with m.at(x, y, z - 0.05):
            m.ball(0.045, ("#f04ab0", "#c8f03a", "#3fe0d0", "#a04af0")[k % 4], sides=7, material="glow")
    staircase(m)
    for x, y, size in PINES:
        with m.at(x, y, scale=size):
            pineTree.build(m)
    with m.at(-0.32, -0.48, FLAT):  # a starfish
        for k in range(5):
            with m.at(turn=k * 72), m.at(0.035):
                m.box(0.07, 0.035, 0.015, "#f09a3a", top=(0.6, 0.6))
    with m.at(0.02, -0.55, FLAT):  # a shell
        fan = [(0.07 * math.cos(a), 0.07 * math.sin(a)) for a in (math.pi * k / 5 for k in range(6))]
        for k, (p, q) in enumerate(itertools.pairwise(fan)):
            blob(m, [(0, -0.03), p, q], 0.02, ("#f6ded0", "#e0b8a4")[k % 2])
