"""A round reception desk under a wide window, rows of phones and screens, and a lounge corner."""

import math

import decor as d
import furniture as f
from furniture import D, W

WALL, WALL_SIDE, WALL_DARK = "#8ccbc8", "#3f7fa8", "#2f6a76"
STEEL = "#b4c4cc"
CHAIR = "#e09a42"


def desk(m):
    """A desk facing +Y with a screen and a telephone, and the chair in front of it."""
    f.table(m, 0.8, 0.4, f.WOOD, leg=f.METAL_DARK)
    with m.at(-0.14, 0.08, f.TABLE):
        f.screen(m, light="#7fd8e8")
    with m.at(0.24, 0, f.TABLE, turn=15):
        f.telephone(m)
    with m.at(0.02, -0.36, turn=180):
        f.chair(m, CHAIR, "work")


def build(m):
    f.floor(m, ("#5f7a87",), tile=W)
    f.walls(m, WALL, WALL_DARK, door=(-2.5, 0.6, 1.2), side=WALL_SIDE, windows=(f.Window("back", 0.15, 0.7, 2.5, 0.95, bars=(2, 0)),))
    m.aisle((-2.5, 1.0), (-1.75, 0.2), (-0.2, 0.05), (0.7, 0.05), (0.45, -0.8), (-0.36, -0.8), (-0.36, -2.04), (2.05, -2.04))
    m.side_way("desk", (2.05, -1.84))
    m.side_way("sofa", (-1.7, -0.7), (-1.72, -1.27), (-2.0, -1.27), (-2.4, -1.27))
    with m.at(0.15, 1.05, 0.002):
        f.rug(m, 1.8, 1.0, "#3f7486", "#4f8ea0")

    # Brown panels along the bottom of the walls.
    with m.at(0.55, D / 2 - 0.02):
        m.box(5.3, 0.03, 0.4, "#6b4a33")
    for s in (-1, 1):
        with m.at(s * (W / 2 - 0.02)):
            m.box(0.03, D, 0.4, "#6b4a33")

    # The window with a telephone sign, and bushes below it.
    with m.at(0.15, D / 2, 0.7):
        with m.at(0, -0.02, 0.5), m.at(tilt=90):
            m.cyl(0.32, 0.04, "#3d5c6c", sides=20)
        with m.at(0, -0.07, 0.52):
            m.tube([(-0.16, 0, -0.06), (-0.15, 0, 0.08), (0, 0, 0.13), (0.15, 0, 0.08), (0.16, 0, -0.06)], 0.035, "#dfeaf0", sides=7)
            for x in (-0.16, 0.16):
                with m.at(x, 0, -0.08):
                    m.ball(0.06, "#dfeaf0", sides=9)
    with m.at(0.15, 2.0):
        m.box(2.6, 0.3, 0.42, STEEL)
        with m.at(z=0.4):
            m.bush(2.5, 0.28, 0.28, "#4f9a55", "#8acb7a")
    # A giant telephone handset on either side, its cups toward the window.
    for s in (-1, 1):
        with m.at(0.15 + s * 1.92, D / 2 - 0.22):
            with m.at(z=0.2):
                m.box(0.2, 0.22, 1.45, "#b9c6c8", bevel=0.06)
            for z in (0.45, 1.4):
                with m.at(0, 0, z, lean=-s * 90), m.at(z=0.05):
                    m.lathe([(0.12, 0), (0.17, 0.12), (0.24, 0.24), (0.24, 0.32), (0.19, 0.32), (0, 0.27)], "#8fa0a6", sides=18)

    # Reception: a curved desk with screens.
    n = 12
    angles = [math.radians(200 + 140 * k / n) for k in range(n + 1)]
    with m.at(0.15, 1.55):
        for inner, outer, low, high, color in ((0.85, 1.05, 0, 0.32, "#3d5c6c"), (0.78, 1.14, 0.32, 0.36, "#c4d4dc")):
            rim = [(inner, high), (outer, high), (outer, low), (inner, low)]
            m.loft([[(r * math.cos(a), r * 0.72 * math.sin(a), z) for r, z in rim] for a in angles], color)
        for x in (-0.35, 0.35):
            with m.at(x, -0.64, 0.36, turn=180):
                f.screen(m)
            with m.at(x * 2.1, -0.5, 0.36, turn=x * 100):
                f.telephone(m)
    d.staff(m, -0.15, 1.45)
    d.staff(m, 0.5, 1.45)
    m.spot("order", -0.15, 0.55, turn=180)
    m.spot("order", 0.45, 0.55, turn=180)

    # A phone box, a notice board and an armchair on the right.
    with m.at(2.8, 1.85):
        m.box(0.62, 0.5, 1.5, "#5c6f7c", bevel=0.02)
        with m.at(0, -0.26, 0.08):
            m.box(0.48, 0.02, 1.05, "#2c3a44")
        with m.at(0, -0.3, 0.45):
            m.box(0.26, 0.08, 0.36, "#8d99a2", bevel=0.015)
            with m.at(-0.07, -0.05, 0.06):
                m.box(0.05, 0.04, 0.26, "#20262c", bevel=0.01)
            with m.at(0.05, -0.042, 0.16):
                m.box(0.09, 0.01, 0.12, "#dfe8ec")
        with m.at(0, -0.25, 1.32):
            f.sign(m, "PHONE", 0.56, 0.2, "#e8f4f8", "#b8352a")
        with m.at(0, 0, 1.5):
            m.ball(0.12, "#d8232a", scale=(1, 1, 0.8), sides=12, material="glow")
    m.spot("call", 2.8, 1.35, turn=180)
    m.way_to("commandRoom", 2.8, 1.55, 1.1)
    with m.at(W / 2, 0.75, 1.15, turn=-90):
        f.frame(m, 0.9, 0.7, f.WOOD, "#c99a62")
        for i in range(5):
            with m.at(-0.3 + i * 0.15, -0.045, 0.12 - (i * 2 % 3) * 0.14, lean=(i * 13) % 20 - 10):
                m.box(0.12, 0.008, 0.14, (f.PAPER, "#8fd0f0", "#f4e06a")[i % 3])
    with m.at(2.65, 0.15, turn=-90):
        f.sofa(m, 1, CHAIR, "read", wood=f.WOOD_DARK, dark="#b8742a")

    # Two rows of desks in front.
    for x in (0.35, 1.45, 2.5):
        with m.at(x, -1.35):
            desk(m)
    with m.at(1.35, -0.35):
        desk(m)

    # The lounge on the left: coffee machine, water, rug and low table.
    with m.at(-2.35, -0.95):
        m.box(1.5, 1.5, 0.014, "#3f8a55")
    with m.at(-2.2, -0.95):
        f.table(m, 0.6, 0.45, f.WOOD_DARK, h=0.2)
        with m.at(-0.1, 0, 0.2):
            f.cup(m)
        with m.at(0.14, 0.03, 0.2, turn=12):
            m.box(0.18, 0.14, 0.03, "#d9a83a")
    with m.at(-2.2, -1.6, turn=180):
        f.sofa(m, 2, "#c8744f", "drink", dark="#8f4a30")
    with m.at(-2.85, 0.1, turn=55):
        m.box(0.55, 0.4, 1.0, "#a8542e", bevel=0.02)
        with m.at(0, -0.205, 0.45):
            m.box(0.4, 0.02, 0.36, "#f4d8a0", material="glow")
        with m.at(0, -0.27, 0.45):
            m.box(0.36, 0.16, 0.03, f.METAL_DARK)
            with m.at(z=0.03):
                f.cup(m, "#ffffff", r=0.06)
    with m.at(-0.75, -1.55):
        m.box(0.22, 0.22, 0.42, "#e8f0f4")
        with m.at(z=0.42):
            m.lathe([(0.06, 0), (0.1, 0.05), (0.1, 0.22), (0, 0.24)], "#6fc4ee", sides=12)
    for x, y in ((-2.95, 1.35), (2.95, -0.62)):
        with m.at(x, y):
            f.plant(m, 0.8, pot="#3f6fa8")

    # Every desk has its mess: papers, mugs and a plant.
    for i, (x, y) in enumerate(((0.35, -1.35), (1.45, -1.35), (2.5, -1.35), (1.35, -0.35))):
        with m.at(x + 0.06, y - 0.08, f.TABLE):
            d.papers(m, seed=i)
        with m.at(x - 0.33, y - 0.08, f.TABLE):
            f.cup(m, ("#f4efe6", "#e0564a", "#5fc0e0", "#f5d83a")[i])
        with m.at(x + 0.35, y + 0.1, f.TABLE):
            d.flowers(m, ("#f4f4f4", "#f5d83a"), pot="#3f6fa8", h=0.16) if i % 2 else d.book_pile(m, ("#d94b3a", "#3f9a5a"), 2)
    for x, y, seed in ((0.0, -1.75, 1), (2.0, -0.75, 3), (0.75, -1.8, 5)):
        with m.at(x, y):
            d.papers(m, seed)
    # Filing cabinets, a bookcase, a big map screen, a clock and pictures.
    with m.at(-3.0, 0.75, turn=90):
        m.box(0.36, 0.34, 0.62, "#8fa3ae")
        for z in (0.04, 0.23, 0.42):
            with m.at(0, -0.175, z):
                m.box(0.31, 0.02, 0.16, "#b4c4cc")
                with m.at(0, -0.015, 0.09):
                    m.box(0.1, 0.02, 0.02, f.METAL_DARK)
        with m.at(z=0.62):
            d.fern(m, 0.28, pot="#3f6fa8")
    with m.at(W / 2, -0.55, 1.0, turn=-90):
        with m.at(0, -0.06):
            f.screen(m, 0.95, 0.6, light="#9fe0c4")
        for x, z, r in ((-0.2, 0.42, 0.14), (0.15, 0.36, 0.1), (0.25, 0.52, 0.07)):
            with m.at(x, -0.1, z):
                m.ball(r, "#3f8a55", scale=(1.3, 0.1, 0.8), sides=9)
    with m.at(-2.5, D / 2, 1.55):
        d.clock(m, 0.17, STEEL)
    with m.at(-W / 2, 1.2, 1.25, turn=90):
        d.poster(m, 0.75, 0.6, "#f4e6b0", "penguin", color="#3f9a5a")
    with m.at(-W / 2, -1.1, 1.2, turn=90):
        d.poster(m, 0.95, 0.6, "#bfe8f4", "hills", border=f.WOOD)
    with m.at(-W / 2, -0.4, 1.2, turn=90):
        f.board(m, 0.5, 0.6, "#f4efe0", "#5a6a7a", rows=5)
    # Potted plants, post waiting to go out, and a bin.
    for x, y, size in ((-2.8, -1.85, 0.34), (-1.4, -1.85, 0.32), (2.85, -1.9, 0.3), (-1.75, 1.35, 0.3)):
        with m.at(x, y):
            d.fern(m, size, pot="#3f6fa8")
    with m.at(-2.95, -0.6, turn=90):
        d.boxes(m, size=0.24)
    with m.at(0.82, -1.0):
        d.bucket(m, "#5c6f7c", 0.1)
        with m.at(z=0.15):
            m.ball(0.07, f.PAPER, sides=6)
    with m.at(0.15, 1.02, 0.36):
        d.flowers(m, ("#e0564a", "#f5d83a", "#f4f4f4"), pot=STEEL)
    with m.at(-1.1, -0.5):
        d.chat(m)
