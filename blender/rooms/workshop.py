"""Hidden behind the phone box: the den of penguins who invent things, with a machine that makes snowballs."""

import math

import decor as d
import furniture as f
from furniture import D, H, W

BRICK, BRICK_LIGHT = "#7d5a52", "#96706a"
COPPER, COPPER_DARK, MINT, AMBER = "#c9793f", "#8f5128", "#8fd0b4", "#ffc65a"
SLATE, INK = "#4a5560", "#274a6a"


def gear(m, r, color, depth=0.05):
    """A cogwheel on a wall, facing -Y, centered on the origin."""
    with m.at(0, -0.01, tilt=90):
        m.cyl(r * 0.82, depth, color, sides=18)
        with m.at(z=depth):
            m.cyl(r * 0.3, 0.015, SLATE, sides=10)
        for k in range(9):
            with m.at(turn=k * 40), m.at(r * 0.86):
                m.box(r * 0.3, r * 0.26, depth, color)


def gauge(m, r=0.1, angle=40):
    """A dial on something that faces -Y."""
    with m.at(tilt=90):
        m.cyl(r, 0.04, COPPER_DARK, sides=14)
        with m.at(z=0.035):
            m.cyl(r * 0.82, 0.012, "#fff6dc", sides=14, material="glow")
    with m.at(0, -0.052, 0, lean=angle):
        m.box(0.014, 0.008, r * 0.7, "#c4483c")


def snowball_machine(m):
    """A copper boiler with a funnel for snow, pipes, and a tray where the snowballs roll out."""
    m.box(1.5, 0.7, 0.12, SLATE, bevel=0.02)
    with m.at(-0.3, 0.02, 0.12):
        m.lathe([(0.34, 0), (0.38, 0.1), (0.38, 0.62), (0.28, 0.8), (0.12, 0.86), (0, 0.86)], COPPER, sides=20)
        for z in (0.12, 0.58):
            with m.at(z=z):
                m.ring(0.385, 0.02, COPPER_DARK)
        with m.at(0, -0.38, 0.36):
            gauge(m, 0.13)
        with m.at(z=0.86):
            m.lathe([(0.1, 0), (0.1, 0.1), (0.3, 0.34), (0.26, 0.34), (0, 0.16)], MINT, sides=16)
            with m.at(z=0.28):
                m.ball(0.22, "#ffffff", scale=(1, 1, 0.5), sides=10)
    with m.at(0.42, 0.05, 0.12):
        m.box(0.5, 0.5, 0.5, MINT, bevel=0.03)
        for x, color in ((-0.14, "#ff7a5a"), (0, AMBER), (0.14, "#8fe08a")):
            with m.at(x, -0.26, 0.38):
                m.ball(0.035, color, sides=8, material="glow")
        with m.at(0, -0.25, 0.12):
            m.box(0.3, 0.02, 0.16, SLATE)
    m.tube([(-0.02, 0.1, 0.8), (0.2, 0.1, 0.95), (0.42, 0.1, 0.9), (0.42, 0.1, 0.6)], 0.05, COPPER_DARK, sides=8)
    with m.at(0.42, -0.42, 0.12, tilt=-12):
        m.box(0.34, 0.36, 0.03, COPPER)
    for x, y, z in ((0.34, -0.36, 0.2), (0.5, -0.42, 0.19), (0.42, -0.52, 0.17), (0.6, -0.85, 0.07), (0.15, -0.8, 0.07)):
        with m.at(x, y, z):
            m.ball(0.065, "#ffffff", sides=9)


def rocket_sled(m):
    """Not finished yet: a wooden sled with a rocket strapped on top, standing on blocks."""
    for x in (-0.45, 0.45):
        with m.at(x):
            m.box(0.14, 0.5, 0.2, f.WOOD_DARK)
    for y in (-0.2, 0.2):
        m.tube([(-0.75, y, 0.24), (0.6, y, 0.24), (0.8, y, 0.32), (0.84, y, 0.46)], 0.025, "#c4483c", sides=6)
    for i in range(4):
        with m.at(0, -0.18 + i * 0.12, 0.3):
            m.box(1.2, 0.1, 0.03, f.WOOD_LIGHT)
    with m.at(-0.65, 0, 0.48, lean=90):
        m.lathe([(0.1, 0), (0.15, 0.08), (0.15, 0.75), (0.09, 1.0), (0, 1.12)], MINT, sides=14)
        with m.at(z=0.3):
            m.ring(0.15, 0.018, COPPER)
        with m.at(z=-0.1):
            m.lathe([(0.14, 0), (0.07, 0.1), (0, 0.1)], COPPER_DARK, sides=12)
    for turn in (0, 180):
        with m.at(-0.5, 0, 0.48), m.at(turn=turn):
            m.slab([(-0.16, 0.1), (0.14, 0.1), (-0.16, 0.32)], 0.02, "#c4483c", back_face=True)


def bench(m, w, seed=0):
    """A workbench facing +Y, covered in parts."""
    f.table(m, w, 0.46, f.WOOD, leg=SLATE)
    with m.at(z=f.TABLE):
        for i in range(5):
            x, y = -w * 0.4 + i * w * 0.2, 0.1 * math.sin(i * 2.3 + seed)
            with m.at(x, y):
                if (i + seed) % 3 == 0:
                    m.box(0.12, 0.1, 0.09, MINT, bevel=0.01)
                    with m.at(0, 0, 0.09):
                        m.ball(0.03, AMBER, sides=7, material="glow")
                elif (i + seed) % 3 == 1:
                    m.cyl(0.055, 0.02, COPPER, sides=9)
                    with m.at(0.07, 0.05):
                        m.cyl(0.035, 0.02, SLATE, sides=7)
                else:
                    with m.at(turn=i * 35):
                        m.box(0.17, 0.02, 0.02, "#c4483c")
                        with m.at(0.08, 0):
                            m.box(0.05, 0.05, 0.025, f.METAL)


def build(m):
    f.floor(m, ("#6b6f78", "#747983"), tile=0.64)
    f.walls(m, BRICK, SLATE, door=(2.5, 0.6, 1.2), side=BRICK, hall="#20262e")
    m.aisle((2.4, 1.0), (1.2, 0.6), (0.0, 0.2), (-0.9, -0.7), (0.4, -1.15), (1.9, -1.15))
    m.spot("door", 2.5, 2.0, 0.6)
    with m.at(-0.3, D / 2):
        f.bricks(m, 5.0, 1.75, BRICK_LIGHT, 22, seed=2)
    for s in (-1, 1):
        with m.at(s * W / 2, 0, turn=-s * 90):
            f.bricks(m, 4.2, 1.75, BRICK_LIGHT, 18, seed=s)

    # The snowball machine, with pipes along the wall and cogs that drive it.
    with m.at(-1.9, 1.65):
        snowball_machine(m)
    for z, color in ((1.62, COPPER), (1.74, MINT)):
        m.tube([(-3.1, 2.1, z), (3.1, 2.1, z)], 0.035, color, sides=7)
    m.tube([(-2.75, 2.1, 1.62), (-2.75, 2.1, 0.95), (-2.65, 1.9, 0.8), (-2.4, 1.75, 0.75)], 0.035, COPPER, sides=7)
    for x, z, r, color in ((-0.5, 1.25, 0.28, COPPER), (-0.09, 1.02, 0.2, f.GOLD), (0.2, 1.27, 0.17, MINT)):
        with m.at(x, D / 2, z):
            gear(m, r, color)
    m.spot("tinker", -2.45, 0.95, turn=165)
    m.spot("tinker", -0.95, 1.35, turn=-105)

    # Plans on the wall, with a bench below them.
    with m.at(1.25, D / 2, 1.2):
        f.frame(m, 1.1, 0.7, f.WOOD_DARK, INK)
        for points in (
            [(-0.4, -0.1), (0.1, -0.1), (0.3, 0.02), (0.1, 0.14), (-0.4, 0.14), (-0.4, -0.1)],
            [(-0.45, -0.2), (0.3, -0.2), (0.42, -0.1)],
        ):
            m.tube([(x, -0.05, z) for x, z in points], 0.008, "#dff0ff", sides=3)
    with m.at(0.95, 1.8):
        bench(m, 1.2, 1)
    m.spot("browse", 0.95, 1.3, turn=180)

    # The rocket sled in the middle of the floor, on a chalk circle.
    with m.at(0.75, -0.3, turn=14):
        f.rug(m, 1.1, 0.62, "#7f858f", "#dfe6ea")
        rocket_sled(m)
    m.spot("tinker", 0.3, 0.42, turn=10)
    m.spot("tinker", 1.35, -0.95, turn=195)

    # Desks along the left for drawing.
    for y, seed in ((0.15, 0), (-1.15, 2)):
        with m.at(-2.8, y, turn=90):
            bench(m, 1.05, seed)
        with m.at(-2.35, y, turn=-90):
            f.stool(m, COPPER, "study", leg=SLATE)
        with m.at(-W / 2, y, 1.15, turn=90):
            f.board(m, 0.8, 0.5, INK, "#dff0ff", rows=4, trim=COPPER_DARK)

    # A tool wall and shelves of spare parts on the right.
    with m.at(W / 2, 0.45, 0.75, turn=-90):
        m.box(1.0, 0.04, 0.8, f.WOOD_LIGHT)
        for i in range(5):
            with m.at(-0.38 + i * 0.19, -0.06, 0.2 + 0.05 * (i % 2)):
                m.box(0.03, 0.03, 0.34, ("#c4483c", MINT, f.GOLD)[i % 3])
                with m.at(z=0.32):
                    m.box(0.11, 0.035, 0.07, f.METAL)
    with m.at(W / 2, -1.15, turn=-90):
        f.shelf(m, 1.3, 1.35, 4, SLATE, (COPPER, MINT, AMBER, "#c4483c", "#8fb4d0"), per_row=6)
    m.spot("browse", 2.6, -1.15, turn=90)

    # A corner to think, with cocoa.
    with m.at(-1.0, -1.75, turn=180):
        f.sofa(m, 2, "#4f7f78", "drink", dark="#33564f", wood=COPPER_DARK)
    with m.at(-1.75, -1.7):
        d.lamp_table(m, f.WOOD)
    for x, y in ((-1.6, 0.6), (0.4, 1.0), (1.2, -0.6)):
        with m.at(x, y, H):
            f.hanging_lamp(m, 0.22, MINT, size=0.14)
    for x, y, size in ((2.85, 1.4, 0.24), (2.72, -1.95, 0.24)):
        with m.at(x, y):
            d.boxes(m, size=size)
    with m.at(0.35, -1.85):
        d.barrel(m, COPPER_DARK)
    with m.at(0.75, -1.8):
        d.bucket(m, MINT)
    with m.at(1.2, -1.8):
        d.papers(m, 3)
    d.speaker_cable(m, [(-1.4, 1.25), (-1.1, 0.95), (-0.7, 0.8), (-0.3, 0.75), (0.0, 0.55), (0.1, 0.2), (0.25, -0.1)])
    with m.at(-0.95, 0.15):
        d.chat(m)
