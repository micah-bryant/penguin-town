"""The top of the sled hill: a round snowy summit with four runs fanning out below it, a ski lift and a hut."""

import math

import decor as d
import furniture as f
from furniture import D, W

from models import tube

SNOW, SHADE, BANK, ROCK = "#f4f9ff", "#c5cad8", "#e6edf8", "#5b616e"
TOP = 0.9
RUNS = (226, 256, 284, 314)  # degrees around the summit


def edge(angle, out):
    """A point on the hill's surface: `out` is 0 at the summit's edge and 1 at the foot."""
    a = math.radians(angle)
    x = (2.2 + 0.75 * out) * math.cos(a)
    y = 0.75 - 0.6 * out + (1.1 + 0.6 * out) * math.sin(a)
    return x, y, TOP * (1 - out)


def pine(m, h):
    f.tree(m, h, leaf="#2f7a4d")


def build(m):
    with m.at(z=-0.1):
        m.box(W, D, 0.098, BANK)

    # In and out through the hut. The line passes the top of the runs, then goes down the steps and along the foot.
    m.aisle(
        (1.5, 1.3, TOP),
        (1.5, 1.25, TOP),
        (1.5, 0.75, TOP),
        (0.2, 0.3, TOP),
        (2.0, 0.45, TOP + 0.04),
        (2.95, -0.75, 0.06),
        (2.5, -1.95),
        (-2.6, -1.95),
    )

    # The hill: snow on top, shaded at the sides.
    around = [360 * k / 36 for k in range(36)]
    m.loft([[edge(a, 1) for a in around], [edge(a, 0) for a in around]], lambda face: SNOW if face.normal.z > 0.9 else BANK)
    for a in RUNS:
        x, y, z = edge(a, 0)
        m.spot("start", x * 0.98, y + 0.02, z + 0.02)
        x, y, z = edge(a, 1.04)
        m.spot("slide", x, y, 0.01, turn=a - 270)
        # Compared with the hill, the run lies a little higher and the banks beside it higher still.
        rows = [[(x, y, z + 0.015) for x, y, z in (edge(a + s * 11, t) for s in (-1, -0.5, 0, 0.5, 1))] for t in (1, 0.75, 0.5, 0.25, 0)]
        m.sheet(rows, "#d3deee")
    for a in (211, 241, 270, 299, 329):
        m.tube([(x, y, z - 0.08) for x, y, z in (edge(a, t) for t in (0, 0.25, 0.5, 0.75, 1))], 0.12, SNOW, sides=9)
    for a in (*(r - 10 for r in RUNS), *(r + 10 for r in RUNS)):  # orange bars where the runs begin
        x, y, z = edge(a, 0.04)
        with m.at(x, y, z - 0.01, turn=a - 270):
            m.box(0.05, 0.3, 0.06, "#e08a1e")

    # Two places for a snowball fight, and steps back up on the right.
    m.spot("throw", -1.15, 0.75, TOP, turn=90)
    m.spot("throw", 0.5, 1.0, TOP, turn=-98)
    for i in range(9):
        t = (i + 0.5) / 9
        with m.at(2.95 - 0.95 * t, -0.75 + 1.2 * t, TOP * t - 0.03, turn=40):
            m.box(0.62, 0.17, 0.05, (f.WOOD, f.WOOD_LIGHT)[i % 2])
    for s in (-1, 1):  # beams along both sides
        x, y = 0.32 * s * math.cos(math.radians(40)), 0.32 * s * math.sin(math.radians(40))
        m.tube([(2.95 + x, -0.75 + y, 0), (2.0 + x, 0.45 + y, TOP)], 0.035, f.WOOD_DARK, sides=5)

    # Rock showing through at the front left.
    for x, y, r in ((-2.55, -0.75, 0.3), (-2.85, -0.35, 0.34), (-2.95, -1.0, 0.22)):
        with m.at(x, y, turn=x * 90):
            m.lathe([(r, 0), (r * 1.05, r * 0.6), (r * 0.6, r * 1.3), (0, r * 1.4)], ROCK, sides=6, smooth=False)
            with m.at(z=r * 1.2):
                m.ball(r * 0.6, SNOW, scale=(1.2, 1.1, 0.5), sides=9)

    # The ski lift: a post with a great wheel, and cables running down to the right.
    with m.at(0.4, 1.9, TOP):
        m.cyl(0.14, 0.22, f.GOLD, sides=12)
        m.cyl(0.05, 0.95, f.METAL, sides=10)
        with m.at(z=0.95):
            m.lathe([(0.36, 0), (0.4, 0.04), (0.4, 0.1), (0.36, 0.14), (0, 0.14)], f.METAL_DARK, sides=24, smooth=False)
    for y in (1.65, 2.12):
        m.tube([(0.4, y, TOP + 1.02), (3.15, y, 1.1)], 0.014, "#2f333c", sides=4)
        with m.at(3.15, y):
            m.cyl(0.035, 1.12, f.METAL, sides=6)

    # The hut people arrive from, open at the front.
    mound = [(1.55 + 0.95 * math.cos(a), 1.2 + 0.75 * math.sin(a)) for a in (math.radians(20 * k) for k in range(18))]
    m.loft([[(1.55 + (x - 1.55) * r, 1.2 + (y - 1.2) * r, z) for x, y in mound] for r, z in ((1.25, 0), (1, TOP - 0.004))], SNOW)
    with m.at(1.5, 1.25, TOP):
        for s in (-1, 1):
            with m.at(s * 0.4):
                m.box(0.08, 0.62, 0.62, f.WOOD)
        with m.at(0, 0.28):
            m.box(0.86, 0.06, 0.62, "#3a2a22")
        with m.at(z=0.6):
            m.gable(0.95, 0.75, 0.3, "#6d5a34", thick=0.05, over=0.08)
        with m.at(z=0.67):
            m.gable(0.92, 0.66, 0.3, SNOW, thick=0.08, over=0.02)
        with m.at(0, -0.5, 0.56):
            f.sign(m, "SLED RACE", 0.8, 0.17, "#c8323a", "#ffffff")

    # A bench and rings at the back left, trees and signs.
    with m.at(-0.95, 1.5, TOP, turn=12):
        f.table(m, 0.95, 0.26, f.WOOD_LIGHT, h=f.SEAT)
        for x in (-0.28, 0.2):
            m.spot("sit", x, 0, f.SEAT)
    for x, y, tilt in ((-1.75, 1.05, 12), (-1.95, 0.6, 0), (-1.55, 1.55, 55), (-1.15, 1.8, 60)):
        with m.at(x, y, TOP + 0.05 + tilt * 0.002, tilt=tilt, scale=1.13):
            tube.build(m)
    for x, y, z, h in (
        (-0.45, 1.85, TOP, 0.75),
        (0.0, 1.8, TOP, 0.95),
        (2.75, 1.2, 0.1, 0.95),
        (3.0, 0.3, 0, 0.8),
        (-2.95, 1.7, 0, 1.0),
        (-2.85, 0.75, 0, 0.8),
    ):
        with m.at(x, y, z):
            pine(m, h)
    with m.at(*edge(270, 0.72)):
        pine(m, 0.6)
    for a, color in ((241, "#3f78c4"), (299, "#3fa45c"), (206, "#2c2c34")):
        x, y, z = edge(a, 0.05)
        with m.at(x, y, z):
            m.cyl(0.03, 0.22, f.WOOD, sides=6)
            with m.at(0, -0.02, 0.18):
                m.box(0.36, 0.05, 0.16, "#e9e4c8")
                for k in (-1, 0, 1):
                    with m.at(k * 0.1, -0.03, 0.045):
                        m.box(0.06, 0.01, 0.07, color)

    # Flags where the runs end.
    for x in (-2.1, 2.1):
        with m.at(x, -1.72):
            m.cyl(0.035, 0.95, "#d8323a", sides=8)
            with m.at(z=0.95):
                m.ball(0.055, f.GOLD, sides=8)
    d.bunting(m, (-2.1, -1.72, 0.92), (0, -1.72, 0.92), ("#d8323a", "#f4f4f4", "#3f78c4", "#f5d83a"))
    d.bunting(m, (0, -1.72, 0.92), (2.1, -1.72, 0.92), ("#d8323a", "#f4f4f4", "#3f78c4", "#f5d83a"))
    # Ammunition: a low wall of snow and a heap of snowballs for each side.
    for x, y, turn in ((-0.75, 0.75, 80), (0.12, 0.92, -98)):
        with m.at(x, y, TOP, turn=turn):
            for i in range(5):
                with m.at(-0.3 + i * 0.15, 0.02 * (i % 2)):
                    m.box(0.14, 0.12, 0.12, (SNOW, SHADE)[i % 2], bevel=0.02)
    for x, y in ((-1.45, 0.6), (0.72, 1.15)):
        with m.at(x, y, TOP):
            for bx, by, bz in ((0, 0, 0), (0.1, 0, 0), (0.05, 0.09, 0), (0.05, 0.03, 0.08)):
                with m.at(bx, by, bz + 0.045):
                    m.ball(0.052, "#ffffff", sides=8)
    # Snowmen, sledges, skis in the snow, lanterns, parcels and a rope by the hut.
    for x, y, z, h in ((-2.55, -1.85, 0, 0.75), (2.9, -1.35, 0, 0.6), (-0.65, 1.75, TOP, 0.45)):
        with m.at(x, y, z):
            d.snowman(m, h)
    for x, y, z, turn, color in ((0.95, 1.65, TOP, 70, "#b5472a"), (2.35, -1.8, 0, 160, "#3f78c4")):
        with m.at(x, y, z, turn=turn):
            for s in (-1, 1):
                m.tube([(-0.26, s * 0.1, 0.02), (0.2, s * 0.1, 0.02), (0.3, s * 0.1, 0.1)], 0.015, f.WOOD_DARK, sides=5)
            for i in range(4):
                with m.at(-0.2 + i * 0.12, 0, 0.07):
                    m.box(0.09, 0.26, 0.025, color)
    for x, y, color in ((2.12, 1.55, "#d8323a"), (2.28, 1.45, "#3f9a5a")):
        with m.at(x, y, TOP - 0.15):
            d.skis(m, color)
    with m.at(2.1, 1.0, TOP):
        d.barrel(m)
        with m.at(z=0.34):
            d.lantern(m)
    with m.at(0.95, 0.98, TOP, turn=10):
        f.crate(m, 0.26)
    for a in RUNS:  # a little flag beside each start
        x, y, z = edge(a + 9, 0.0)
        with m.at(x, y, z):
            m.cyl(0.012, 0.42, f.WOOD, sides=5)
            with m.at(0, 0, 0.3):
                m.slab([(0, 0), (0.2, 0.055), (0, 0.11)], 0.01, "#d8323a", back_face=True)
    for x, y, r in ((3.0, -1.95, 0.14), (-3.0, 0.15, 0.16), (2.7, -0.15, 0.12), (-1.5, -2.05, 0.1)):
        with m.at(x, y, turn=x * 50):
            m.lathe([(r, 0), (r * 0.8, r * 0.8), (0, r * 1.1)], ROCK, sides=6, smooth=False)
    for x, y, h in ((-3.0, -0.1, 0.6), (3.05, 0.95, 0.65), (3.0, 1.85, 0.8), (-2.5, 1.95, 0.75)):
        with m.at(x, y):
            pine(m, h)
    with m.at(0.2, 1.4, TOP):
        d.chat(m)
