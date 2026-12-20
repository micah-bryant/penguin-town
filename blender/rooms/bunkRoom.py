"""Under the roof of the ski lodge: bunk beds, a blanket fort and a little train on its track."""

import math

import decor as d
import furniture as f
from furniture import D, H, W

PINE, PINE_DARK = "#c79a66", "#7f5532"
BLUE, RED, GREEN, SNOW = "#3f6f9f", "#c4483c", "#5b8a5a", "#f2f4f0"
PLANKS = ("#a9784a", "#b98656", "#9c6c40")


def bed(m, color):
    """Along X, with its pillow at the left."""
    m.box(1.26, 0.54, 0.06, PINE)
    with m.at(z=0.06):
        m.box(1.2, 0.5, 0.07, SNOW, bevel=0.02)
    with m.at(0.2, 0, 0.07):
        m.box(0.8, 0.53, 0.075, color, bevel=0.02)
        for x in (-0.2, 0.15):
            with m.at(x, 0, 0.072):
                m.box(0.06, 0.532, 0.006, SNOW)
    with m.at(-0.45, 0, 0.12):
        m.box(0.22, 0.36, 0.07, "#ffffff", bevel=0.03)


def bunk(m, lower, upper):
    """Two beds above each other along X, with a ladder."""
    for x in (-0.62, 0.62):
        for y in (-0.27, 0.27):
            with m.at(x, y):
                m.box(0.06, 0.06, 1.15, PINE_DARK)
    for z, color in ((0.12, lower), (0.72, upper)):
        with m.at(z=z):
            bed(m, color)
    for x in (0.36, 0.58):
        with m.at(x, -0.31):
            m.box(0.03, 0.03, 1.05, PINE)
    for i in range(4):
        with m.at(0.47, -0.31, 0.18 + i * 0.2):
            m.box(0.22, 0.03, 0.03, PINE)
    m.spot("sleep", -0.12, 0, 0.26)


def train(m):
    """A wooden engine and two wagons going round an oval track."""
    count = 28
    points = [(0.95 * math.cos(a), 0.6 * math.sin(a), 0.02) for a in (2 * math.pi * k / count for k in range(count + 1))]
    for scale in (0.94, 1.06):
        m.tube([(x * scale, y * scale, z) for x, y, z in points], 0.012, f.METAL, sides=4)
    for k in range(0, count, 2):
        x, y, _ = points[k]
        with m.at(x, y, turn=360 * k / count), m.at(z=0.018):
            m.box(0.2, 0.045, 0.01, PINE_DARK)
    for k, color in ((19, RED), (21, BLUE), (23, f.GOLD)):
        x, y, _ = points[k]
        with m.at(x, y, 0.04, turn=360 * k / count + 90):
            m.box(0.2, 0.11, 0.09, color, bevel=0.01)
            if k == 19:
                with m.at(0.05, 0, 0.09):
                    m.box(0.09, 0.1, 0.07, f.GOLD)
                with m.at(-0.06, 0, 0.09):
                    m.cyl(0.018, 0.08, f.METAL_DARK, top=0.03, sides=8)


def build(m):
    f.floor(m, PLANKS, tile=0.36, planks=True)
    f.walls(m, "#d9b184", PINE_DARK, door=(0.0, 0.6, 1.1), side="#cfa576", hall="#3a281c")
    m.aisle((0.0, 0.7), (-0.75, -0.75), (-0.75, -1.9), (1.0, -1.95))
    m.spot("door", 0.0, 2.0, 0.6)

    # Rafters along the walls, and a window with falling snow.
    for x in (-3.08, -1.9, 1.9, 3.08):
        with m.at(x, D / 2 - 0.07):
            m.box(0.12, 0.12, H, PINE_DARK)
    for s in (-1, 1):
        for y in (-2.05, -0.1):
            with m.at(s * 3.1, y):
                m.box(0.12, 0.12, H, PINE_DARK)
        m.tube([(s * 1.9, D / 2 - 0.07, 1.2), (s * 1.25, D / 2 - 0.07, H - 0.06)], 0.045, PINE_DARK, sides=6)
    with m.at(0, D / 2 - 0.07, H - 0.12):
        m.box(6.2, 0.12, 0.12, PINE_DARK)
    with m.at(W / 2, -1.05, 0.75, turn=-90):
        m.window(1.3, 0.85, PINE_DARK, pane="#8fc4e6", bars=(1, 0))
        for i in range(9):
            with m.at(-0.5 + i * 0.125, -0.06, 0.14 + (i * 0.35) % 0.58):
                m.ball(0.018 + 0.006 * (i % 2), "#ffffff", sides=5, material="glow")

    # Bunks in both back corners.
    for x, lower, upper in ((-2.42, RED, GREEN), (2.42, BLUE, f.GOLD)):
        with m.at(x, 1.72):
            bunk(m, lower, upper)
    with m.at(-2.75, 0.3, turn=-90):
        for x in (-0.6, 0.6):
            with m.at(x):
                m.box(0.06, 0.56, 0.34, PINE_DARK)
        with m.at(z=0.1):
            bed(m, BLUE)
        m.spot("sleep", 0.05, 0, 0.24, turn=90)

    # A fort of blankets with a lantern in it.
    with m.at(-2.1, -1.3, turn=55):
        f.rug(m, 0.85, 0.65, "#8a5a7a", "#a9789a")
        for x, color in ((-0.35, RED), (0.35, SNOW)):
            m.sheet([[(x - 0.35, y, z), (x + 0.35, y, z)] for y, z in ((0.62, 0), (0.3, 0.42), (0.05, 0.8), (-0.12, 0.56))], color)
        m.tube([(-0.75, 0.05, 0.78), (0.75, 0.05, 0.78)], 0.02, PINE, sides=6)
        for x in (-0.72, 0.72):
            m.tube([(x, 0.05, 0.78), (x, -0.3, 0)], 0.018, PINE, sides=5)
            m.tube([(x, 0.05, 0.78), (x, 0.64, 0)], 0.018, PINE, sides=5)
        with m.at(0, 0.22):
            d.lantern(m)
        for x, color in ((-0.35, BLUE), (0.38, f.GOLD)):
            with m.at(x, -0.08):
                d.cushion(m, color, 0.2)
                m.spot("read", z=0.11)

    # The train on a rug, with two who play beside it.
    with m.at(1.35, -0.55):
        f.rug(m, 1.35, 0.95, GREEN, "#79a577")
        train(m)
        with m.at(0.05, 0.05, 0.01):
            for x, y, h in ((-0.3, 0.1, 0.22), (-0.12, 0.22, 0.3), (0.2, 0.05, 0.2)):
                with m.at(x, y):
                    f.tree(m, h, leaf="#2f6a4a")
            with m.at(0.42, -0.1):
                m.box(0.16, 0.12, 0.1, RED)
                with m.at(z=0.1):
                    m.gable(0.16, 0.12, 0.08, SNOW, thick=0.02, over=0.02)
    for x, y, turn in ((0.35, -1.45, 160), (2.35, -1.45, 200)):
        with m.at(x, y, turn=turn):
            d.cushion(m, (RED, BLUE)[x > 1], 0.19)
            m.spot("game", z=0.1)

    # Trunks, old skis and everything else that ends up in an attic.
    for x, y, color, turn in ((-0.95, 1.8, "#7a4a3a", 4), (0.95, 1.8, "#4a6a5a", -6)):
        with m.at(x, y, turn=turn):
            m.box(0.56, 0.36, 0.26, color, bevel=0.02)
            with m.at(z=0.26):
                m.box(0.58, 0.38, 0.08, color, bevel=0.03)
            for s in (-0.18, 0.18):
                with m.at(s, -0.003):
                    m.box(0.05, 0.38, 0.342, f.GOLD)
    m.spot("browse", -0.95, 1.35, turn=180)
    m.spot("browse", 0.95, 1.35, turn=180)
    with m.at(0.95, 1.8, 0.34):
        d.trophy(m, 0.26)
    for i, color in enumerate((RED, GREEN)):
        with m.at(2.65 + i * 0.22, 0.95, turn=-90):
            d.suitcase(m, color)
    with m.at(3.0, 0.45, turn=-90):
        d.skis(m, BLUE)
    with m.at(2.7, 0.1):
        d.boxes(m)
    with m.at(-0.55, -1.95):
        d.book_pile(m, (RED, BLUE, f.GOLD), 3)
    with m.at(2.85, -1.95):
        d.snowman(m, 0.4)
    for x, kind, sky in ((-0.75, "hills", "#cfe4ee"), (0.75, "penguin", "#f0d9a8")):
        with m.at(x, D / 2, 0.95):
            d.poster(m, 0.42, 0.42, sky, kind, border=PINE_DARK, color=GREEN)
    with m.at(-W / 2, -1.35, 1.2, turn=90):
        d.poster(m, 0.8, 0.55, "#bfd4ee", "hills", border=PINE_DARK)
    f.string_lights(m, [(-3.0, 1.35, 1.6), (-1.0, 2.0, 1.72), (1.0, 2.0, 1.72), (3.0, 1.35, 1.6)], ("#ffd84a", "#ff9a5a", "#9fe0ff"))
    with m.at(-0.1, -0.5):
        d.chat(m)
