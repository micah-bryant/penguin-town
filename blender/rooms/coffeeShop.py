"""Two levels: a wooden deck with the bar and red sofas, and a sitting corner with a juice bar below it."""

import decor as d
import furniture as f
from furniture import D, H, W

WALL, WALL_LIGHT, TRIM = "#b88078", "#e2a47c", "#7a3338"
FLOOR = "#e3c096"
RED, RED_DARK = "#b82c36", "#7a1a24"
MOSS, MOSS_DARK = "#8a9c45", "#6f7f38"
PLANKS = ("#7d4f34", "#94603f", "#86583a", "#70452c")
DOOR = -0.1
DECK = 0.12


def machine(m):
    """The espresso machine and its coffee grinder."""
    m.box(0.42, 0.22, 0.1, "#8c4438")
    with m.at(z=0.1):
        m.box(0.38, 0.18, 0.2, "#4f9f95", bevel=0.02)
    with m.at(0.36, 0):
        m.lathe([(0.09, 0), (0.07, 0.1), (0.11, 0.16), (0.11, 0.3), (0.05, 0.38), (0, 0.4)], "#8c3a30", sides=14)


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
            f.stool(m, "#e29a2c", "game", turn=-s * 90)


def chess_piece(m, color, i):
    m.lathe([(0.022, 0), (0.01, 0.02), (0.008, 0.045 + 0.02 * (i % 3)), (0, 0.06 + 0.02 * (i % 3))], color, sides=7)


def checkers_piece(m, color, i):
    m.cyl(0.024, 0.012 + 0.012 * (i % 5 == 0), color, sides=9)


def build(m):
    f.floor(m, (FLOOR,), tile=W)
    f.walls(
        m, WALL_LIGHT, TRIM, door=(DOOR, 0.62, 1.2), side=WALL, step=DECK, windows=(f.Window("back", -1.55, 0.62, 1.5, 0.95, bars=(0, 0)),)
    )
    m.aisle((DOOR, 0.5, DECK), (DOOR, -0.1), (-0.95, -0.55), (-0.95, -1.75))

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
    for x, y in ((-1.95, 1.9), (-1.15, 1.9), (0.75, 1.0), (1.0, 1.0), (0.87, 1.25)):
        with m.at(x, y, H):
            f.hanging_lamp(m, 0.2 if x < 0 else 0.12, "#4b6b76", size=0.14 if x < 0 else 0.09)

    # The bar, with a barista between it and the machines.
    with m.at(0.95, 1.15, DECK, turn=-90):
        f.counter(m, 1.4, 0.32, "#8f6a78", "#8d99a6")
        with m.at(0.5, 0, 0.36, turn=0):
            f.register(m, "#3fa08e")
        for i in range(4):
            with m.at(-0.55 + i * 0.15, 0.02 * (i % 2), 0.36):
                f.cup(m, "#e8cfc2")
    with m.at(1.95, 1.2, DECK, turn=-90):
        f.counter(m, 1.5, 0.34, "#6a3c2a", "#8a4c34", "#74402c")
        with m.at(-0.45, 0, 0.36):
            machine(m)
        for i, color in enumerate(("#c98f3a", "#c24a4a", "#c9a64a")):
            with m.at(0.25 + i * 0.18, 0, 0.36):
                m.lathe([(0.06, 0), (0.065, 0.16), (0.03, 0.2), (0.03, 0.24), (0, 0.24)], color, sides=12)
                with m.at(z=0.24):
                    m.box(0.09, 0.05, 0.03, "#f2ded2")
    d.staff(m, 1.42, 1.1, DECK, turn=-90)
    m.spot("order", 0.6, 1.35, DECK, turn=90)
    m.spot("order", 0.6, 0.85, DECK, turn=90)

    # Upstairs sitting corner.
    with m.at(-1.55, 1.2, DECK):
        f.rug(m, 0.72, 0.5, MOSS, MOSS_DARK)
        f.table(m, 0.55, 0.36, f.WOOD_LIGHT, h=0.22)
        with m.at(-0.12, 0.02, 0.22):
            f.cup(m)
        with m.at(0.12, 0, 0.22, turn=20):
            m.box(0.16, 0.12, 0.01, f.PAPER)
    with m.at(-1.55, 1.85, DECK):
        f.sofa(m, 3, RED, "drink", dark=RED_DARK)
    with m.at(-2.4, 1.15, DECK, turn=90):
        f.sofa(m, 2, RED, "read", dark=RED_DARK)
    with m.at(-2.4, 1.95, DECK):
        f.plant(m, 0.95)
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

    # Downstairs: a juice bar with fruit, and a lounge on the mossy rug.
    with m.at(-2.55, -1.1, turn=90):
        f.counter(m, 1.5, 0.42, "#a3a33a", "#6d7f86")
        with m.at(0.45, 0, 0.36):
            f.register(m)
        with m.at(-0.3, 0.02, 0.36):
            m.box(0.2, 0.2, 0.06, "#3f8f78")
            with m.at(z=0.06):
                m.lathe([(0.08, 0), (0.12, 0.24), (0.12, 0.28), (0, 0.3)], "#8fd6c0", sides=14)
        with m.at(0.1, 0, 0.36):
            f.fruit(m, 0.28)
    for y in (-0.75, -1.35):
        with m.at(-1.85, y):
            f.stool(m, "#e29a2c", "drink", turn=-90)
    for x, y, seed in ((-2.75, -2.0, 0), (-2.35, -1.98, 2)):
        with m.at(x, y):
            f.crate(m, 0.34)
            with m.at(z=0.2):
                f.fruit(m, 0.3, seed=seed)
    with m.at(0.85, -1.15):
        m.box(3.0, 1.85, 0.015, MOSS)
        for x, y, r in ((-0.9, 0.3, 0.5), (0.7, -0.35, 0.45), (0.2, 0.55, 0.3)):
            with m.at(x, y, 0.015):
                f.rug(m, r, r * 0.7, MOSS_DARK)
        with m.at(0.05, 0.0):
            f.round_table(m, 0.3, "#e2a63a", leg="#7a4a22", rim="#a8662a")
            with m.at(z=f.TABLE):
                f.fruit(m, 0.22)
        with m.at(-0.75, 0.05, turn=70):
            f.sofa(m, 1, RED, "read", dark=RED_DARK)
        with m.at(0.95, 0.0, turn=-90):
            f.sofa(m, 3, RED, "drink", dark=RED_DARK)
    for x, pieces, game in ((-0.1, chess_piece, "chess"), (0.95, checkers_piece, "checkers")):
        with m.at(x, -1.82):
            game_table(m, pieces, game)
    for x, y in ((2.85, -0.55), (2.8, -1.9), (2.9, -1.1)):
        with m.at(x, y):
            f.sack(m, 0.24)
    m.spot("coffeeCatch", 2.85, -1.1, 0.3)  # tapping the sacks of beans opens the game, as in the original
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
        f.sign(m, "SMOOTHIES", 1.35, 0.4, "#f0cf7a", "#5a3a1c", border="#9a7430")
    with m.at(W / 2, 1.0, 1.15, turn=-90):
        d.poster(m, 0.7, 0.55, "#bfe0ee", "hills", border=f.WOOD_DARK)
    with m.at(W / 2, -1.6, 1.1, turn=-90):
        d.poster(m, 0.5, 0.6, "#f0d9a8", "penguin", color="#b82c36")

    # More to eat and drink on the counters and tables.
    for x, y, size in ((-2.5, -1.75, 0.24), (-2.65, -0.95, 0.2), (-2.4, -1.15, 0.2)):
        with m.at(x, y, 0.36 if y > -1.9 else 0):
            d.pineapple(m, size)
    with m.at(0.95, 1.0, DECK + 0.36):
        m.box(0.26, 0.36, 0.02, "#e8dcc0")
        for i in range(6):
            with m.at(-0.06 + 0.12 * (i % 2), -0.11 + 0.11 * (i // 2), 0.04):
                m.ball(0.05, ("#d9943f", "#8c4a2a", "#f0b8c8")[i % 3], scale=(1, 1, 0.6), sides=8)
    with m.at(-1.45, 1.1, DECK + 0.22):
        d.papers(m)
    with m.at(0.8, -1.02, f.TABLE), m.at(0.18, -0.16):
        f.cup(m)

    # A mat, a footstool, plants, a reading lamp, parcels and sacks on a trolley.
    with m.at(DOOR, 1.85, DECK + 0.006):
        m.box(0.62, 0.3, 0.012, "#5a5f86")
    with m.at(-1.95, 0.55, DECK):
        m.cyl(0.18, 0.12, RED, sides=14)
    for x, y, z, size in ((0.42, 1.95, DECK, 0.34), (2.95, 0.1, 0, 0.42), (-0.75, 1.98, DECK, 0.28)):
        with m.at(x, y, z):
            d.fern(m, size, pot="#8c4438")
    with m.at(1.8, -0.34):
        d.lamp_table(m)
    with m.at(1.72, -0.28, f.TABLE):
        d.book_pile(m, ("#3f78c4", "#e9c22f", "#5aa845"), 2)
    with m.at(2.45, -0.35, turn=10):
        d.boxes(m)
    with m.at(2.35, -1.95):
        d.barrel(m)
    with m.at(-1.5, -1.95):
        d.chat(m)
