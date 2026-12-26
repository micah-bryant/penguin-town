"""Two levels: shops around a kiosk upstairs, escalators beside a fountain, and the entrance and a cafe below."""

import math

import decor as d
import furniture as f
import plants
from furniture import D, H, W

SCALE = 1.7
"""Penguins were drawn a little smaller in here."""

WHITE, TEAL, TEAL_DARK = "#eef4f6", "#8fd3d0", "#5fa9ae"
BLUE = "#9fc0de"
UP = 0.62
EDGE = 0.75
TOPIARY = 0.82
"""How high the clipped trees downstairs are, over their pots."""


FOOT, HEAD = -0.42, 0.74
"""Where the escalators start and end. Their steps move, so the game draws them: ESCALATORS in src/render/roomParts.ts."""
DOOR = -2.2
ROUND = [(0.4 * math.sin(math.radians(a)), EDGE + 0.03 - 0.24 * math.cos(math.radians(a))) for a in range(-90, 91, 20)]
"""The rim of the balcony over the fountain, from left to right."""
TABLES = ((0.2, -1.6, (90, -90)), (1.5, -1.6, (90, -90)), (1.42, -0.52, (130, 0)))
"""Where they are, and which way from the back the seats are turned."""


def escalator(m):
    """Climbs toward +Y from the origin."""
    run = HEAD - FOOT
    m.loft([[(x, y, z) for y, z in ((0, 0.002), (run, 0.002), (run, UP - 0.1), (0.18, 0.002))] for x in (-0.24, 0.24)], "#3c424c")
    for s in (-1, 1):
        with m.at(s * 0.28, 0):
            side = [(0, 0), (0.1, 0), (run, UP - 0.06), (run, UP + 0.2), (0, 0.24)]
            m.loft([[(x, y, z) for y, z in side] for x in (-0.03, 0.03)], BLUE)
            m.tube([(0, -0.02, 0.25), (0, run, UP + 0.22)], 0.035, "#8e9dbb", sides=6)


def entrance(m):
    """Below the balcony: an opening with snow behind it, and glass doors that have slid to either side."""
    deep = 0.8
    with m.at(DOOR, EDGE + deep, 0):
        m.box(1.5, 0.03, UP - 0.02, f.OUTSIDE, material="glow")
    with m.at(DOOR, EDGE + deep / 2, 0.001):
        m.sheet([[(-0.75, y, 0), (0.75, y, 0)] for y in (-deep / 2, deep / 2)], "#f6faff", material="glow")
    for s in (-1, 1):
        with m.at(DOOR + s * 0.555, EDGE + 0.02):
            m.box(0.39, 0.04, UP - 0.02, TEAL)
        with m.at(DOOR + s * 0.38, EDGE - 0.01):
            m.box(0.05, 0.07, UP - 0.06, TEAL_DARK)
        with m.at(DOOR + s * 0.55, EDGE - 0.015, 0.02):
            m.box(0.29, 0.02, UP - 0.1, "#a8dcf2")
            with m.at(-s * 0.02, -0.015, 0.17):
                m.box(0.13, 0.02, 0.16, WHITE)
    with m.at(DOOR, EDGE - 0.01, UP - 0.09):
        m.box(0.81, 0.07, 0.07, TEAL_DARK)


def round_balcony(m):
    """It comes forward over the fountain, with a railing of its own."""
    rim = [(x, y, UP) for x, y in ROUND]
    m.sheet([rim, [(x, EDGE + 0.01, z) for x, _, z in rim]], "#f4f8fa")
    for low, high, out, color in ((-0.14, 0.08, -0.004, "#a9b4c4"), (0.08, 0.35, 0.01, "#8fb2dc")):
        m.sheet([[(x, y + out, z + up) for x, y, z in rim] for up in (low, high)], color)
    m.tube([(x, y, z + 0.36) for x, y, z in rim], 0.022, TEAL_DARK, sides=6)
    for x, y, z in (rim[0], rim[-1]):
        with m.at(x, y, z):
            m.cyl(0.028, 0.36, TEAL_DARK, sides=6)


def tools(m):
    """A shop of heavy things: an anvil, a barrel, pots of paint and a hammer."""
    with m.at(-1.35, D / 2 - 0.02, UP):
        f.shelf(m, 0.95, 0.75, 2, "#a8562e", (), per_row=0)
        with m.at(-0.25, -0.12, 0.07):
            m.box(0.16, 0.1, 0.05, "#5b616b")
            with m.at(z=0.05):
                m.box(0.08, 0.07, 0.08, "#5b616b")
            with m.at(-0.02, 0, 0.13):
                m.box(0.28, 0.11, 0.07, "#6d747f")
        with m.at(0.22, -0.12, 0.07, scale=0.75):
            d.barrel(m)
        for x, color in ((-0.3, "#d94b3a"), (-0.08, "#5fd0e8")):
            with m.at(x, -0.12, 0.405):
                d.bucket(m, color, 0.075)
        with m.at(0.24, -0.13, 0.405, lean=20):
            m.cyl(0.018, 0.22, f.WOOD_LIGHT, sides=6)
            with m.at(z=0.2):
                m.box(0.16, 0.07, 0.07, "#5b616b")


def build(m):
    f.floor(m, (WHITE, "#c4e6e6"), tile=0.55)
    f.walls(m, "#dfe9f2", TEAL_DARK, h=H + 0.25, windows=(f.Window("left", -0.3, 0.3, 1.1, 1.1),))
    # In from the left, and then a ring: up the left escalator and down the right one.
    ring = (-0.75, -0.8)
    m.aisle((DOOR + 0.6, EDGE + 0.4), (DOOR, EDGE + 0.4), (DOOR, 0.3), (-1.75, -0.6), ring)
    m.aisle((-0.75, FOOT), (-0.75, HEAD, UP), (-0.75, 1.08, UP), (0, 1.08, UP), (0.75, 1.08, UP), (0.75, HEAD, UP))
    m.aisle((0.75, FOOT), (0.75, -0.8), (0, -0.95), ring)
    m.side_way("shirts", (-1.12, 1.08, UP), (-1.58, 1.08, UP), (-2.27, 1.08, UP))
    m.side_way("hats", (1.08, 1.08, UP), (1.62, 1.08, UP), (2.32, 1.08, UP))
    m.side_way("cafe", (0.62, -1.15), (1.0, -1.13), (1.36, -1.05), (1.75, -1.08), (1.92, -0.8), (1.92, -0.1))
    m.side_way("bench", (-2.05, -1.2), (-1.95, -1.65))

    # Upstairs, with a white railing.
    for x1, x2 in ((-W / 2, DOOR - 0.75), (DOOR + 0.75, W / 2)):
        with m.at((x1 + x2) / 2, (EDGE + D / 2) / 2):
            m.box(x2 - x1, D / 2 - EDGE, UP - 0.02, TEAL)
    with m.at(0, (EDGE + D / 2) / 2, UP - 0.02):
        m.box(W, D / 2 - EDGE, 0.02, "#f4f8fa")
    entrance(m)
    for x1, x2 in ((-3.1, -1.1), (1.1, 3.1)):
        f.rail(m, [(x1, EDGE + 0.03, UP), ((x1 + x2) / 2, EDGE + 0.03, UP), (x2, EDGE + 0.03, UP)], TEAL_DARK, h=0.36, r=0.022)
        with m.at((x1 + x2) / 2, EDGE + 0.03, UP):
            m.box(x2 - x1, 0.03, 0.08, "#a9b4c4")
            with m.at(z=0.08):
                m.box(x2 - x1, 0.02, 0.27, "#8fb2dc")
    round_balcony(m)
    for x in (-3.0, -1.55, 1.55, 3.0):
        with m.at(x, EDGE - 0.08):
            f.column(m, 0.09, UP - 0.02, "#f4f8fa", TEAL)
    for s in (-1, 1):
        with m.at(s * 0.75, FOOT):
            escalator(m)
    for x in (-1.92, -0.76, 0.76, 1.95):
        with m.at(x, D / 2 - 0.1, UP):
            f.column(m, 0.085, H + 0.22 - UP, "#e8dfcf", "#8ccfc4")

    # The fountain, in front of a wall of glass.
    with m.at(0, 0.28):
        m.lathe([(0.42, 0), (0.43, 0.16), (0.36, 0.16), (0.35, 0.1), (0, 0.1)], "#c4b9b0", sides=24, smooth=False)
        with m.at(z=0.1):
            m.cyl(0.355, 0.03, "#5fc6e8", sides=24)
        # Water falls from below the balcony into the pool, and foams where it lands.
        fall = [(0.16, 0.0), (0.2, 0.14), (0.26, 0.28), (0.34, 0.4), (0.44, 0.47)]
        for half, ahead, color in ((0.24, 0, "#7fd0ee"), (0.13, 0.02, "#c9f0fa")):
            m.sheet([[(-half, y - ahead, z + 0.12), (half, y - ahead, z + 0.12)] for y, z in fall], color)
        for i in range(7):
            with m.at(-0.24 + i * 0.08, 0.1 - 0.05 * (i % 2), 0.13):
                m.ball(0.06, "#f4fcff", scale=(1, 1, 0.7), sides=7)
    with m.at(0, EDGE - 0.02, 0.05):
        m.box(0.9, 0.04, UP - 0.1, "#7fdcf2", material="glow")

    # Along the back wall: shirts, a kiosk in front of a great window, hats and toys.
    for x, w, color in ((-2.5, 1.2, "#c43a86"), (-1.35, 1.1, "#d9743f"), (1.35, 1.1, "#2a6fcb"), (2.55, 1.1, "#8a5ac0")):
        with m.at(x, D / 2 - 0.01, UP):
            m.box(w, 0.02, H + 0.2 - UP, color)
    with m.at(-2.5, D / 2, UP):
        f.clothes_rail(m, 1.05, ("#e9c22f", "#3f78c4", "#f4efe6", "#3f9a5a"), h=0.8)
        with m.at(z=0.42):
            f.clothes_rail(m, 1.05, ("#f4efe6", "#8a5ac0", "#e9c22f", "#d94b3a"), h=0.0)
    tools(m)
    with m.at(2.55, D / 2 - 0.02, UP):
        f.shelf(m, 0.95, 0.75, 2, "#f2ead2", ("#e9c22f", "#d94b3a", "#5aa845", "#3f78c4"), per_row=4)
    with m.at(1.35, D / 2 - 0.02, UP):
        f.shelf(m, 0.95, 0.75, 2, "#f2ead2", (), per_row=0)
    for i in range(6):
        with m.at(1.08 + 0.27 * (i % 3), D / 2 - 0.14, UP + 0.07 + 0.335 * (i // 3)):
            d.hat(m, ("#f07ab8", "#5fd0e8", "#e9c22f", "#8a5ac0")[i % 4])
    for x, name, color in ((-2.5, "SHIRTS", "#c43ac0"), (-1.35, "TOOLS", "#6e3b2c"), (1.35, "HATS", "#b8402e"), (2.55, "TOYS", "#d9a83a")):
        with m.at(x, D / 2 - 0.02, UP + 1.0):
            f.sign(m, name, 0.8, 0.24, color, "#ffffff")
        if name == "HATS":
            for s in (-1, 1):
                m.spot("tryHat", x + s * 0.27, D / 2 - 0.62, UP, turn=s * 90 + 180)
        else:
            m.spot("browse", x - 0.23, D / 2 - 0.55, UP, turn=180)
            m.spot("browse", x + 0.23, D / 2 - 0.55, UP, turn=180)
    with m.at(0, D / 2, UP + 0.1):
        m.window(1.35, 1.0, TEAL_DARK, pane="#35b5e0", bars=(0, 0))
        for i, color in enumerate(("#7fe06a", "#f0a03a", "#f07ab8", "#e9e23a", "#7fe06a")):
            with m.at(-0.5 + i * 0.25, -0.07, 0.12 + 0.08 * (i % 2)):
                m.ball(0.12, color, scale=(1, 0.2, 1), sides=10)
    with m.at(0, 1.76, UP):
        f.counter(m, 0.8, 0.28, "#a8683a", "#7a3f9a", h=0.3)
        with m.at(0, -0.145, 0.13):  # a golden fish
            m.ball(0.1, f.GOLD, scale=(1.3, 0.2, 0.55), sides=9)
            with m.at(0.17, 0, 0):
                m.box(0.09, 0.03, 0.02, f.GOLD)
                for s in (-1, 1):
                    with m.at(0.01, 0, s * 0.03):
                        m.ball(0.045, f.GOLD, scale=(0.8, 0.4, 0.9), sides=6)
        for s in (-1, 1):
            with m.at(s * 0.36, 0.05, 0.3):
                m.cyl(0.025, 0.55, "#5b4a78", sides=6)
        with m.at(0, 0.05, 0.85):
            m.box(1.0, 0.46, 0.12, "#a8683a", top=(0.5, 0.3))
        with m.at(0.22, 0, 0.3):
            f.register(m)
    d.staff(m, 0, 2.02, UP)
    m.spot("order", -0.2, 1.42, UP, turn=180)
    m.spot("order", 0.2, 1.42, UP, turn=180)

    # Downstairs: plants, tables and a food counter.
    for s in (-1, 1):
        with m.at(s * 1.35, 0.45):
            plants.pot(m, 0.1, "#e6edf0")
            with m.at(z=0.13):
                plants.topiary(m, TOPIARY, ("#2f6e45", "#84c894"), seed=s)
    for x, y, seats in TABLES:
        with m.at(x, y):
            m.table(0.28)
            f.round_table(m, 0.28, "#f7fafc", leg=f.METAL)
            for seat in seats:
                with m.at(turn=seat), m.at(0, 0.42):
                    f.chair(m, "#c4562e", "lunch", frame="#8a3c20")
    d.staff(m, 3.0, -0.15, turn=-90)
    for y in (0.1, -0.45):
        m.spot("buyLunch", 2.22, y, turn=90)
    with m.at(2.68, -0.2, turn=-90):
        f.counter(m, 1.4, 0.4, "#eaf2d8", "#5f9a5a", "#7ab874")
        with m.at(0.3, 0, 0.36):
            # Food on show under a glass top.
            for x in (-0.23, 0.23):
                with m.at(x):
                    m.box(0.02, 0.24, 0.2, f.METAL)
            with m.at(z=0.2):
                m.box(0.5, 0.26, 0.02, "#c8ecf2")
            for i, color in enumerate(("#d9943f", "#f0b8c8", "#8c4a2a", "#f4e0a0")):
                with m.at(-0.15 + 0.1 * i, -0.03, 0.04):
                    m.ball(0.05, color, scale=(1, 1, 0.7), sides=8)
        with m.at(-0.35, 0, 0.36):
            f.fruit(m, 0.26)
    with m.at(-2.2, -0.2):
        m.box(1.3, 0.9, 0.012, "#4f8a84")
    for x in (-2.7, -1.35):
        with m.at(x, -1.6):
            f.clothes_rack(m, ("#8a5ac0", "#3f9a5a", "#e9c22f", "#d94b3a"), r=0.26)
    m.spot("browse", -1.35, -1.12)

    # White beams under a glass roof, with flags between them.
    for x in (-3.1, -1.05, 1.05, 3.1):
        m.tube([(x, D / 2, H + 0.25), (x * 0.9, 1.3, H + 0.5)], 0.035, "#f4f8fa", sides=6)
    d.bunting(m, (-3.1, 2.0, H + 0.2), (0, 2.0, H + 0.2), ("#f07ab8", "#f5d83a", "#5fd0e8", "#8a5ac0"))
    d.bunting(m, (0, 2.0, H + 0.2), (3.1, 2.0, H + 0.2), ("#f07ab8", "#f5d83a", "#5fd0e8", "#8a5ac0"))
    # A shelf below the balcony, a menu over the food counter, pictures on the walls.
    with m.at(2.28, EDGE):
        f.shelf(m, 1.1, 0.5, 2, "#f2ead2", ("#8ab84a", "#e8a32e", "#f4efe0"), depth=0.16, per_row=6, seed=4)
    with m.at(W / 2, -0.2, 1.2, turn=-90):
        f.board(m, 1.1, 0.55, "#2f4a3f", "#f4efe0", rows=4)
    with m.at(W / 2, -1.45, 1.2, turn=-90):
        d.poster(m, 0.6, 0.75, "#f4c8dc", "penguin", color="#5fa9ae")
    with m.at(-W / 2, -1.45, 1.2, turn=90):
        d.poster(m, 0.7, 0.6, "#bfe8f4", "hills")
    # Upstairs: a chest of costumes, shoe boxes, popcorn and juice on the kiosk.
    with m.at(2.95, 1.2, UP, turn=-70):
        m.box(0.46, 0.3, 0.2, "#b8323a")
        for i, color in enumerate(("#f5d83a", "#5fd0e8", "#f07ab8", "#5aa845")):
            with m.at(-0.15 + i * 0.1, 0, 0.2):
                m.ball(0.07, color, sides=7)
    with m.at(-3.0, 1.35, UP):
        d.boxes(m, ("#f4efe0", "#5fd0e8", "#f07ab8"), 0.16)
    with m.at(-0.18, 1.76, UP + 0.3):
        d.bottles(m, 4, ("#f0722e", "#5aa845", "#f07ab8"), h=0.15)
    for x, color, h in ((-0.5, "#f07ab8", 0.95), (0.46, "#f5d83a", 0.85), (0.68, "#5fd0e8", 1.1)):
        with m.at(x, 1.8, UP):
            d.balloon(m, color, h)
    # Downstairs: a dummy wearing a coat, a bench, a map of the mall, a bin, drinks and plants.
    for x, y, color in ((-2.9, 0.4, "#e0564a"), (-2.9, -0.7, "#3f78c4")):
        with m.at(x, y, turn=40):
            m.cyl(0.11, 0.02, f.METAL_DARK, sides=10)
            m.cyl(0.015, 0.75, f.METAL, sides=5)
            with m.at(z=0.72, scale=1.35):
                f.garment(m, color)
            with m.at(z=0.83):
                m.ball(0.09, "#f2ead2", sides=9)
    with m.at(-1.95, -1.9):
        f.table(m, 0.8, 0.24, f.WOOD_LIGHT, leg=f.METAL_DARK, h=f.SEAT)
        for s in (-1, 1):
            m.spot("parcels", s * 0.23, -0.02, f.SEAT)
    with m.at(-0.6, -2.0, turn=10):
        for s in (-1, 1):
            with m.at(s * 0.22):
                m.cyl(0.018, 0.8, f.METAL, sides=6)
        with m.at(0, -0.01, 0.58):
            f.sign(m, "MAP", 0.5, 0.42, "#5fa9ae", "#ffffff", size=0.13)
    with m.at(0.85, -2.02):
        d.bucket(m, "#5f9a5a", 0.12)
    for x, y, _ in TABLES:
        for dy, color in ((0.18, "#e0564a"), (-0.18, "#5fd0e8")):
            with m.at(x + dy * 0.4, y + dy, f.TABLE):
                m.lathe([(0.025, 0), (0.035, 0.1), (0, 0.11)], color, sides=8)
    for x, y, size in ((2.85, -1.85, 0.34), (-2.85, -1.85, 0.2)):
        with m.at(x, y):
            d.fern(m, size, pot="#f4f8fa")
    with m.at(2.55, -1.28, turn=90):
        d.chat(m)
    for s in (-1, 1):
        m.spot("balloon", s * 0.2, -0.5, turn=180)
