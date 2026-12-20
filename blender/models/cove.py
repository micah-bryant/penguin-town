"""A snowy beach: logs around a fire, a hut for the lifeguard, a deck with a table, and water to surf in."""

import itertools
import math

from lib import curve
from models.campfire import flame

from models import pineTree

BEACH, BEACH_LIGHT, PATH = "#d9d9e8", "#f1f0f8", "#b3a894"
WOOD, WOOD_DARK, WOOD_LIGHT = "#a5703c", "#7a4f2a", "#d9ae72"
TEAL, TEAL_DARK = "#4f9c94", "#3a7570"
ROCK, ROCK_LIGHT = "#4c4e58", "#70737f"
WATER, WATER_LIGHT, FOAM = "#1c90cc", "#48b8e4", "#c4ecfa"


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
    with m.at(0.66, -0.3, 0.62, tilt=80):
        m.cyl(0.15, 0.05, "#f2ead0", sides=14)
        for w, h in ((0.17, 0.05), (0.05, 0.17)):
            with m.at(z=0.05):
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
    with m.at(-0.16, -0.3, 0.17, tilt=70):
        m.ring(
            0.12,
            0.042,
            lambda f: "#d9323a" if math.atan2(f.calc_center_median().y, f.calc_center_median().x) % (math.pi / 2) < 0.8 else "#f6f2ea",
        )


def stairs(m):
    """Lead up and away between the rocks, with a lamp beside them."""
    for x, y, size in ((-0.28, 0.34, 0.26), (0.3, 0.34, 0.24), (0, 0.38, 0.23)):
        with m.at(x, y):
            rock(m, size)
    for k in range(7):
        with m.at(0, k * 0.085, 0.05 + k * 0.075):
            m.box(0.34, 0.1, 0.03, ("#b98350", "#a5703c")[k % 2])
    for s in (-1, 1):
        m.tube([(s * 0.19, -0.04, 0.02), (s * 0.19, 0.55, 0.54)], 0.03, WOOD_DARK, sides=4)
        m.tube([(s * 0.19, -0.04, 0.2), (s * 0.19, 0.55, 0.72)], 0.026, WOOD, sides=4)
        for y in (-0.03, 0.26, 0.54):
            with m.at(s * 0.19, y, 0.02 + (y + 0.04) * 0.88):
                m.box(0.04, 0.04, 0.2, WOOD)
    m.tube([(0.3, 0.05, 0), (0.3, 0.05, 0.72), (0.27, 0.02, 0.8), (0.2, -0.02, 0.8), (0.18, -0.03, 0.74)], 0.018, "#5c606a", sides=5)
    with m.at(0.18, -0.03, 0.66):
        m.ball(0.06, "#ffe89a", sides=7, material="glow")
        with m.at(z=0.04):
            m.cyl(0.07, 0.035, "#5c606a", top=0.02, sides=7)


def umbrella(m):
    with m.at(tilt=-6, lean=-14):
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
    m.cyl(0.5, 0.12, "#7d4a2a", sides=20)
    with m.at(z=0.12):
        m.cyl(0.47, 0.008, "#a5683a", sides=20)
        m.cyl(0.06, 0.16, WOOD_DARK, sides=6)
        with m.at(z=0.16):
            m.box(0.34, 0.28, 0.03, "#e6d49a")
            with m.at(-0.07, 0.02, 0.03):
                m.ball(0.05, "#5fa83a", sides=7)
            with m.at(0.08, -0.02, 0.03):
                m.cyl(0.02, 0.09, "#3fb4a4", top=0.035, sides=7)
        around = [(0.45 * math.cos(a), 0.45 * math.sin(a)) for a in (math.radians(195 + 37.5 * k) for k in range(5))]
        for x, y in around:
            with m.at(x, y):
                m.cyl(0.018, 0.16, "#6a6e78", sides=5)
        for (x1, y1), (x2, y2) in itertools.pairwise(around):
            m.tube([(x1, y1, 0.15), ((x1 + x2) * 0.51, (y1 + y2) * 0.51, 0.09), (x2, y2, 0.15)], 0.012, "#d9b878", sides=3)
        for s in (-1, 1):
            with m.at(s * 0.3, 0, turn=s * -90):
                for x in (-0.1, 0.1):
                    with m.at(x, 0.08):
                        m.cyl(0.018, 0.36, "#d9c27a", sides=5)
                with m.at(z=0.12):
                    m.box(0.2, 0.17, 0.03, "#c23a3a")
                with m.at(0, 0.08, 0.22):
                    m.box(0.18, 0.025, 0.1, "#c23a3a")


def build(m):
    beach = [(-1.88, -0.6), (-1.5, -1.3), (-0.5, -1.46), (0.9, -1.48), (1.75, -1.3), (1.92, -0.5), (1.85, 0.4), (1.2, 0.62), (0.2, 0.52)]
    beach += [(-0.6, 0.78), (-1.5, 0.66), (-1.86, 0.2)]
    for grow, z, color in ((1.0, 0.02, BEACH), (0.96, 0.026, BEACH_LIGHT)):
        blob(m, [(x * grow, y * grow) for x, y in rounded(beach)], z, color)
    blob(m, rounded([(-1.45, 0.42), (-0.6, 0.16), (0.5, 0.2), (0.95, 0.34), (0.1, 0.5), (-0.6, 0.72), (-1.3, 0.6)]), 0.03, PATH)
    # The water comes in at the front right, with a rope of floats across.
    bay = [(-0.35, -1.2), (0.1, -1.4), (0.9, -1.44), (1.6, -1.28), (1.84, -0.75), (1.4, -0.42), (0.85, -0.6), (0.2, -0.72), (-0.2, -0.92)]
    for grow, z, color in ((1.0, 0.032, FOAM), (0.95, 0.036, WATER_LIGHT), (0.84, 0.04, WATER)):
        blob(m, [(0.8 + (x - 0.8) * grow, -0.95 + (y + 0.95) * grow) for x, y in rounded(bay)], z, color)
    floats = curve([(0.05, -1.3, 0.05), (0.8, -1.34, 0.05), (1.5, -1.18, 0.05), (1.72, -0.75, 0.05)], 8)
    m.tube(floats, 0.01, "#e8e4d8", sides=3)
    for k, (x, y, z) in enumerate(floats):
        with m.at(x, y, z):
            m.ball(0.035, ("#f4f4f0", "#2f62c8")[k % 2], sides=6)
    with m.at(0.85, -0.98, 0.042, turn=-24):
        surfboard(m, "#f2e23a", "#d9323a")
    for x, y, r in ((-0.35, -1.2, 0.24), (-0.1, -1.28, 0.17), (1.78, -0.45, 0.17), (-1.75, 0.85, 0.16)):
        with m.at(x, y):
            rock(m, r)

    with m.at(-1.2, -0.45):
        fire(m)
        for x, y, turn, length in ((-0.46, 0.24, 50, 0.56), (0.36, 0.42, -32, 0.6), (-0.2, -0.5, -22, 0.6)):
            with m.at(x, y, turn=turn):
                log(m, length)
    with m.at(0.62, 0.92):
        hut(m)
    with m.at(-0.2, 0.75, turn=10):
        chair(m)
    with m.at(-1.2, 0.5):
        umbrella(m)
        with m.at(-0.35, 0.12, turn=15):
            chest(m)
    for x, y, turn, colors in ((-0.35, -0.2, 18, ("#9a4ab0", "#d88ad8")), (0.08, -0.22, 14, ("#2fa85a", "#8fe8c0"))):  # towels
        with m.at(x, y, 0.028, turn=turn):
            m.sheet([[(-0.15, v, 0), (0.15, v, 0)] for v in (-0.3, 0.3)], colors[0])
            for k in range(3):
                with m.at(-0.05 + 0.08 * (k % 2), -0.18 + k * 0.18, 0.004):
                    m.cyl(0.055, 0.002, colors[1], sides=8)
    # Boards standing in the snow, a boardwalk, and lights on a string.
    for x, color, stripe in ((1.42, "#e0301e", "#f9a01b"), (1.7, "#ee6f8e", "#ffffff")):
        with m.at(x, 0.84, 0.43, tilt=80), m.at(turn=90):
            surfboard(m, color, stripe, 0.85)
    for k in range(5):
        with m.at(0.44 + k * 0.12, 0.08 + 0.02 * (-1) ** k, 0.022, turn=3 * (-1) ** k):
            m.box(0.105, 0.34, 0.035, (WOOD, "#8f6030")[k % 2])
    with m.at(1.42, 0.14):
        deck(m)
    for x in (1.15, 1.85):
        with m.at(x, 0.42 if x > 1.5 else 1.35):
            m.cyl(0.025, 1.05, WOOD, sides=5)
    wire = [(1.15 + 0.7 * t, 1.35 - 0.93 * t, 1.04 - 0.7 * t * (1 - t)) for t in (k / 6 for k in range(7))]
    m.tube(wire, 0.01, "#2c2c34", sides=3)
    for k, (x, y, z) in enumerate(wire[1:-1]):
        with m.at(x, y, z - 0.05):
            m.ball(0.045, ("#f04ab0", "#c8f03a", "#3fe0d0", "#a04af0")[k % 4], sides=7, material="glow")
    with m.at(-0.82, 0.86):
        stairs(m)
    for x, y, size in ((-1.6, 1.18, 0.68), (-1.66, -0.95, 0.45)):
        with m.at(x, y, scale=size):
            pineTree.build(m)
    with m.at(-0.62, -0.36, 0.03):  # a starfish
        for k in range(5):
            with m.at(turn=k * 72), m.at(0.035):
                m.box(0.07, 0.035, 0.015, "#f09a3a", top=(0.6, 0.6))
    with m.at(0.5, -0.42, 0.03):  # a shell
        fan = [(0.07 * math.cos(a), 0.07 * math.sin(a)) for a in (math.pi * k / 5 for k in range(6))]
        for k, (p, q) in enumerate(itertools.pairwise(fan)):
            blob(m, [(0, -0.03), p, q], 0.02, ("#f6ded0", "#e0b8a4")[k % 2])
