"""Two levels: a wooden deck with the bar and red sofas, and a sitting corner with a juice bar below it."""

import decor as d
import furniture as f
import plants
from furniture import D, H, W

WALL, WALL_LIGHT, TRIM = "#b88078", "#e2a47c", "#7a3338"
FLOOR = "#e3c096"
RED, RED_DARK = "#b82c36", "#7a1a24"
MOSS, MOSS_DARK = "#8a9c45", "#6f7f38"
PLANKS = ("#7d4f34", "#94603f", "#86583a", "#70452c")
DOOR = -0.1
DECK = 0.12
BEHIND = 0.17
"""How high those who work behind the counters stand, so that they reach what is on them."""
BAMBOO = "#f2dd9a"


def machine(m):
    """The espresso machine, with room for a cup below its spout, and its coffee grinder."""
    m.box(0.46, 0.28, 0.03, "#8c4438")
    with m.at(0, 0.06, 0.03):
        m.box(0.44, 0.14, 0.17, "#3f857c")
    with m.at(z=0.2):
        m.box(0.46, 0.28, 0.1, "#4f9f95")
    with m.at(0, -0.1, 0.16):
        m.cyl(0.03, 0.04, f.METAL_DARK, sides=8)
    with m.at(-0.42, 0):
        m.lathe([(0.09, 0), (0.07, 0.1)], "#8c3a30", sides=10)
        with m.at(z=0.1):
            m.lathe([(0.05, 0), (0.11, 0.07), (0.11, 0.18)], "#5fb3a8", sides=10)
        with m.at(z=0.28):
            m.lathe([(0.12, 0), (0.12, 0.03), (0.03, 0.08), (0, 0.08)], "#8c3a30", sides=10)


def slices(m, r):
    """What makes a round top look like half an orange."""
    for turn in (0, 60, 120):
        with m.at(turn=turn):
            m.box(r * 1.8, 0.012, 0.003, "#fff0c0")


def orange_stool(m, kind, turn):
    m.cyl(0.07, 0.015, f.METAL, sides=10)
    m.cyl(0.03, f.SEAT - 0.04, f.METAL, sides=6)
    with m.at(z=f.SEAT - 0.05):
        shape = [(0.11, 0), (0.125, 0.02), (0.125, 0.05), (0, 0.05)]
        m.lathe(shape, lambda face: "#f4b53c" if face.normal.z > 0.5 else "#c8701c", sides=14, smooth=False)
        with m.at(z=0.05):
            slices(m, 0.12)
    m.spot(kind, z=f.SEAT, turn=turn)


def bamboo(m, *points):
    m.tube(points, 0.03, BAMBOO, sides=6)
    for x, y, z in points:
        with m.at(x, y, z):
            m.ball(0.043, "#dcbd70", sides=6)


def behind_counter(m, who, x, y, z, turn):
    with m.at(x, y, z, turn=turn):
        m.box(0.4, 0.28, BEHIND, f.WOOD)
        m.spot(who, z=BEHIND)


def trolley(m):
    """It carries the sacks, and is pushed from its far end."""
    for x in (-0.2, 0.2):
        for y in (-0.3, 0.3):
            with m.at(x, y, 0.05), m.at(-0.02, tilt=90, turn=90):
                m.cyl(0.05, 0.04, "#2f3238", sides=8)
    with m.at(z=0.1):
        m.box(0.5, 0.8, 0.04, f.METAL_DARK)
    m.tube([(-0.22, 0.38, 0.12), (-0.22, 0.42, 0.5), (0.22, 0.42, 0.5), (0.22, 0.38, 0.12)], 0.018, f.METAL, sides=5)


def game_table(m, pieces, game):
    """A small table with a checkered board, and a stool on each side. The player opens the game by tapping it."""
    f.round_table(m, 0.2, "#e2a63a", leg="#7a4a22", rim="#a8662a")
    m.spot(game, 0, 0, f.TABLE)
    with m.at(z=f.TABLE):
        m.box(0.26, 0.26, 0.015, "#e9f4f8")
        for i in range(16):
            column, row = i % 4, i // 4
            x, y = -0.09 + column * 0.06, -0.09 + row * 0.06
            if (column + row) % 2 == 0:
                with m.at(x, y, 0.015):
                    m.box(0.06, 0.06, 0.002, "#5f9abb")
            if row != 1 and (column * 3 + row) % 4 != 1:
                with m.at(x, y, 0.016):
                    pieces(m, "#ff8552" if column < 2 else "#5a3fa8", i)
    for s in (-1, 1):
        with m.at(s * 0.36, 0):
            orange_stool(m, "game", -s * 90)


def chess_piece(m, color, i):
    m.lathe([(0.022, 0), (0.01, 0.02), (0.008, 0.045 + 0.02 * (i % 3)), (0, 0.06 + 0.02 * (i % 3))], color, sides=5)


def checkers_piece(m, color, i):
    m.cyl(0.024, 0.012 + 0.012 * (i % 5 == 0), color, sides=9)


def build(m):
    f.floor(m, (FLOOR,), tile=W)
    f.walls(
        m, WALL_LIGHT, TRIM, door=(DOOR, 0.62, 1.2), side=WALL, step=DECK, windows=(f.Window("back", -1.55, 0.62, 1.5, 0.95, bars=(0, 0)),)
    )
    m.aisle((DOOR, 1.3, DECK), (DOOR, 0.5, DECK), (DOOR, -0.1), (-0.95, -0.55), (-0.97, -0.9), (-1.0, -1.5), (-1.5, -1.55))
    # Before the sofas and between the tables. A waiter who stands before a guest leaves room to pass.
    m.side_way("sofa", (-0.95, 1.5, DECK), (-1.13, 1.5, DECK), (-1.55, 1.5, DECK), (-1.97, 1.5, DECK))
    m.side_way("news", (-1.0, 0.5, DECK), (-1.9, 0.5, DECK), (-2.0, 0.9, DECK))
    m.side_way("lounge", (0.45, -0.37), (1.62, -0.37), (1.7, -0.73), (1.7, -1.15), (1.7, -1.57))
    m.side_way("armchair", (0.45, -0.37), (0.45, -1.12))
    m.side_way("stools", (-1.1, -0.9), (-1.65, -1.25))
    m.side_way("games", (-1.0, -1.8), (-0.75, -2.05), (0.305, -2.05), (1.19, -2.05))

    with m.at(-0.1, 1.25):
        f.platform(m, 4.9, 1.9, DECK, PLANKS[0], "#5a3524", planks=PLANKS)
    with m.at(-0.1, 0.2):
        m.box(3.2, 0.2, DECK / 2, PLANKS[1])

    # Back wall: the window with a cup on it, the chalk board and lamps.
    with m.at(-1.55, D / 2, 0.62), m.at(0, 0.02, 0.36):
        m.lathe([(0.12, 0), (0.24, 0.12), (0.27, 0.34), (0, 0.34)], "#5c5f7c", sides=18, squash=0.12)
        with m.at(z=-0.04):
            m.lathe([(0.1, 0), (0.34, 0.04), (0, 0.05)], "#5c5f7c", sides=18, squash=0.12)
        m.tube([(0.24, 0, 0.27), (0.36, 0, 0.26), (0.36, 0, 0.14), (0.22, 0, 0.1)], 0.025, "#5c5f7c", sides=6)
    with m.at(1.85, D / 2, 0.62):
        with m.at(0, -0.03):
            m.box(0.66, 0.06, 1.0, "#54683e", bevel=0.02)
            with m.at(0, -0.02, 0.06):
                m.box(0.54, 0.06, 0.8, "#3c3a44")
        for i, width in enumerate((0.36, 0.42, 0.3, 0.4, 0.34)):
            with m.at(0, -0.085, 0.2 + i * 0.12):
                m.box(width, 0.01, 0.025, f.PAPER)
    with m.at(2.78, D / 2):
        f.stairway(m, 0.48, 1.15, "#6b4a35", "#2f1c1c")
        m.way_to("bookRoom", 0, -0.1, 0.7)
        with m.at(0, 0, 1.4):
            f.sign(m, "BOOKS", 0.6, 0.28, "#c3cfe0", "#2f333c", border="#6b4a35")
    for x, y in ((-1.95, 1.9), (-1.15, 1.9), (0.95, 1.05), (1.15, 1.3)):
        with m.at(x, y, H):
            f.hanging_lamp(m, 0.2 if x < 0 else 0.12, "#4b6b76", size=0.14 if x < 0 else 0.09)

    # The bar, with a barista between it and the machines, and a waiter at its end by the door.
    with m.at(1.1, 1.15, DECK, turn=-90):
        f.counter(m, 1.4, 0.32, "#8f6a78", "#8d99a6")
        with m.at(0.45, 0, 0.36):
            f.register(m, "#3fa08e")
        with m.at(-0.05, 0.1, 0.36):
            m.lathe([(0.02, 0), (0.028, 0.05), (0.02, 0.05), (0.028, 0.1), (0, 0.1)], "#6fc0ae", sides=8)
    with m.at(1.9, 1.2, DECK, turn=-90):
        f.counter(m, 1.5, 0.34, "#6a3c2a", "#8a4c34", "#74402c")
        with m.at(-0.1, 0, 0.36):
            machine(m)
        for i, color in enumerate(("#c98f3a", "#c24a4a", "#c9a64a")):
            with m.at(0.32 + i * 0.16, 0.05, 0.36):
                m.lathe([(0.06, 0), (0.065, 0.16), (0.03, 0.2), (0.03, 0.24), (0, 0.24)], color, sides=10)
                with m.at(z=0.24):
                    m.box(0.09, 0.05, 0.03, "#f2ded2")
    behind_counter(m, "barista", 1.495, 1.3, DECK, -90)
    m.spot("order", 0.75, 0.72, DECK, turn=90)
    m.spot("order", 0.75, 1.1, DECK, turn=90)
    m.spot("wait", 0.63, 1.5, DECK, turn=90)

    # Upstairs sitting corner.
    with m.at(-1.55, 0.87, DECK):
        f.rug(m, 0.72, 0.5, MOSS, MOSS_DARK, sides=20)
        f.table(m, 0.55, 0.32, f.WOOD_LIGHT, h=0.22)
        with m.at(-0.12, 0.02, 0.22):
            f.cup(m)
        with m.at(0.12, 0, 0.22, turn=20):
            m.box(0.16, 0.12, 0.01, f.PAPER)
    with m.at(-1.55, 1.85, DECK):
        f.sofa(m, 3, RED, "drink", dark=RED_DARK)
    with m.at(-2.4, 1.15, DECK, turn=90):
        f.sofa(m, 2, RED, None, dark=RED_DARK)
        for s in (-1, 1):
            m.spot("news", s * 0.21, -0.04, f.SEAT, turn=-s * 60)  # turned to each other
    with m.at(-2.4, 1.95, DECK):
        plants.pot(m, 0.11, "#5f7a62")
        with m.at(z=0.14):
            plants.little_tree(m, 0.86, ("#35626a", "#7fb0a4"), ("#57907a", "#b2dca6"), seed=2)
    for i, (y, w, h, wood, picture, mark) in enumerate(
        (
            (0.4, 0.5, 0.7, f.WOOD_DARK, "#c06a3a", "#8f4526"),
            (1.0, 0.26, 0.55, "#5f3325", "#4f7a4a", "#2f5a34"),
            (1.5, 0.4, 0.4, "#6a4030", "#7a4a86", "#a35a9a"),
        )
    ):
        with m.at(-W / 2, y, 1.2 - i * 0.05, turn=90):
            f.frame(m, w, h, wood, picture, mark)
    for s, x in ((-1, -2.1), (1, 2.1)):
        with m.at(x, 0.32, DECK):
            f.rail(m, [(-0.3 * s, 0, 0), (0, 0, 0), (0.2 * s, 0, 0)], f.GOLD, h=0.2, r=0.02)

    # Downstairs: a juice bar with fruit, where smoothies are mixed, and a lounge on the mossy rug.
    with m.at(-2.55, -1.1, turn=90):
        f.counter(m, 1.5, 0.42, "#a3a33a", "#6d7f86")
        with m.at(0.57, 0, 0.36):
            f.register(m)
        with m.at(-0.55, 0, 0.36):
            f.fruit(m, 0.28)
    with m.at(-2.67, -0.95, 0.36):
        m.box(0.19, 0.19, 0.06, "#3f8f78")
        with m.at(0, -0.14, 0.09):
            m.box(0.03, 0.12, 0.03, f.METAL_DARK)
        with m.at(z=0.06):
            m.lathe([(0.085, 0), (0.085, 0.2)], "#bfe6dc", sides=12)
        with m.at(z=0.26):
            m.lathe([(0.1, 0), (0.1, 0.03), (0.05, 0.03), (0.05, 0.05), (0, 0.05)], "#3f8f78", sides=12)
    behind_counter(m, "mixer", -2.98, -1.15, 0, 90)
    for y in (-1.0, -1.5):
        with m.at(-2.12, y):
            orange_stool(m, "smoothie", -90)
    for x, y, seed in ((-2.75, -2.0, 0), (-2.35, -1.98, 2)):
        with m.at(x, y):
            f.crate(m, 0.34)
            with m.at(z=0.2):
                f.fruit(m, 0.3, seed=seed)
    with m.at(0.85, -1.15):
        m.box(3.0, 1.85, 0.015, MOSS)
        for x, y, r in ((-0.9, 0.3, 0.5), (0.7, -0.35, 0.45), (0.2, 0.55, 0.3)):
            with m.at(x, y, 0.015):
                f.rug(m, r, r * 0.7, MOSS_DARK, sides=16)
        with m.at(0.05, 0.0):
            f.round_table(m, 0.3, "#e2a63a", leg="#7a4a22", rim="#a8662a")
            with m.at(z=f.TABLE):
                slices(m, 0.3)
                f.fruit(m, 0.22)
        with m.at(-0.9, 0.05, turn=70):
            f.sofa(m, 1, RED, "read", dark=RED_DARK)
        with m.at(1.2, 0.0, turn=-90):
            f.sofa(m, 3, RED, "drink", dark=RED_DARK)
    for x, pieces, game in ((-0.22, chess_piece, "chess"), (0.83, checkers_piece, "checkers")):
        with m.at(x, -1.74):
            game_table(m, pieces, game)
    with m.at(2.72, -1.1):
        trolley(m)
    for x, y, z in ((2.7, -0.92, 0.14), (2.74, -1.3, 0.14), (2.93, -1.85, 0)):
        with m.at(x, y, z):
            f.sack(m, 0.22)
    m.spot("coffeeCatch", 2.72, -1.1, 0.4)  # tapping the sacks of beans opens the game, as in the original
    with m.at(W / 2, -0.5, 0.9, turn=-90):
        f.sign(m, "BEANS", 0.7, 0.3, "#ffa514", "#7a3f1c")
        with m.at(0, -0.05, -0.15):
            m.slab([(-0.3, 0), (0, -0.3), (0.3, 0)], 0.05, "#ffa514")

    # Loose bricks, pictures, signs and a clock on the walls.
    for s in (-1, 1):
        with m.at(s * W / 2, 0, turn=-s * 90):
            f.bricks(m, 4.2, 1.75, "#cf8a78", 15, seed=s)
    for x, w in ((-2.75, 0.7), (0.5, 0.9)):
        with m.at(x, D / 2):
            f.bricks(m, w, 1.7, "#e0a890", 5, seed=x)
    with m.at(DOOR, D / 2, 1.42):
        f.sign(m, "EXIT", 0.44, 0.15, "#1f9a3a", "#eaffea", glow=True)
    with m.at(0.5, D / 2, 1.5):
        d.clock(m)
    with m.at(0.85, D / 2, 1.0):
        d.wall_shelf(m, 0.75, ("#c98f3a", "#8c4438", "#e8dcc0", "#4f9f95"))
    with m.at(-W / 2, -1.1, 1.2, turn=90):
        f.sign(m, "SMOOTHIES", 1.35, 0.4, "#7a4a2c", "#f6d13c")
        # In a frame of bamboo, with a thatch of straw below.
        for z in (-0.23, 0.23):
            bamboo(m, (-0.74, -0.07, z), (0, -0.07, z), (0.74, -0.07, z))
        for x in (-0.68, 0.68):
            bamboo(m, (x, -0.08, -0.3), (x, -0.08, 0.3))
        for y, low, straw in ((-0.13, -0.5, "#c49a48"), (-0.17, -0.42, "#ecd083")):
            tips = [(-0.8 + k * 0.1, y, low - 0.07 * (k % 2)) for k in range(17)]
            m.sheet([tips, [(x, -0.03, -0.25) for x, *_ in tips]], straw)
    with m.at(W / 2, 1.0, 1.15, turn=-90):
        d.poster(m, 0.7, 0.55, "#bfe0ee", "hills", border=f.WOOD_DARK)
    with m.at(W / 2, -1.6, 1.1, turn=-90):
        d.poster(m, 0.5, 0.6, "#f0d9a8", "penguin", color="#b82c36")

    # More to eat and drink on the counters and tables.
    for x, y, size in ((-2.42, -1.75, 0.24), (-2.6, -2.0, 0.26)):
        with m.at(x, y, 0.36 if y > -1.9 else 0.2):
            d.pineapple(m, size)
    with m.at(1.08, 0.98, DECK + 0.36):
        m.box(0.26, 0.32, 0.02, "#e8dcc0")
        for i in range(6):
            with m.at(-0.06 + 0.12 * (i % 2), -0.11 + 0.11 * (i // 2), 0.04):
                m.ball(0.05, ("#d9943f", "#8c4a2a", "#f0b8c8")[i % 3], scale=(1, 1, 0.6), sides=8)
    with m.at(-1.43, 0.86, DECK + 0.22):
        d.papers(m)
    with m.at(0.8, -1.02, f.TABLE), m.at(0.18, -0.16):
        f.cup(m)

    # A mat, a footstool, plants, a reading lamp, parcels and sacks on a trolley.
    with m.at(DOOR, 1.85, DECK + 0.006):
        m.box(0.62, 0.3, 0.012, "#5a5f86")
    with m.at(-2.3, 0.5, DECK):
        m.cyl(0.15, 0.12, RED, sides=14)
    for x, y, z, size in ((2.95, 0.1, 0, 0.42), (-0.75, 1.98, DECK, 0.28)):
        with m.at(x, y, z):
            d.fern(m, size, pot="#8c4438")
    with m.at(2.03, -0.26):
        d.lamp_table(m)
    with m.at(1.95, -0.2, f.TABLE):
        d.book_pile(m, ("#3f78c4", "#e9c22f", "#5aa845"), 2)
    with m.at(2.45, -0.35, turn=10):
        d.boxes(m)
    with m.at(2.48, -1.98):
        d.barrel(m)
    with m.at(-1.5, -1.95):
        d.chat(m)
