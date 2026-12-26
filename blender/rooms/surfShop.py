"""A beach hut: sand, bamboo walls, a wall of boards, a juice bar and hammocks."""

import math

import decor as d
import furniture as f
import plants
from furniture import D, H, W
from rooms.sportShop import surfboard

BAMBOO, BAMBOO_DARK = "#d9b45c", "#a37c34"
SAND, SAND_DARK = "#f0d698", "#e4c47e"
THATCH = ("#cfa548", "#c0933a", "#dcb45e")
BOARDS = (("#f0568a", "#ffffff"), ("#3fb8c8", "#f5e04a"), ("#f5c32f", "#d9382c"), ("#5aa845", "#ffffff"), ("#e8702e", "#3f78c4"))


def hammock(m, color):
    """Hangs between two posts along X."""
    for s in (-1, 1):
        with m.at(s * 0.62, 0):
            m.cyl(0.04, 0.62, f.WOOD, sides=7)
    rows = [(-0.6, 0.02, 0.5), (-0.34, 0.2, 0.2), (0, 0.24, 0.12), (0.34, 0.2, 0.2), (0.6, 0.02, 0.5)]
    m.loft([[(x, -w, z + 0.06), (x, 0, z), (x, w, z + 0.06), (x, 0, z + 0.02)] for x, w, z in rows], color)
    m.spot("sleep", 0, -0.02, 0.14)


def build(m):
    f.floor(m, (SAND,), tile=W)
    f.walls(m, BAMBOO, "#3f8f84", door=(0.2, 0.85, 1.2))
    m.aisle((0.2, 0.9), (-0.6, 0.35), (-0.6, -0.9), (0.2, -1.05), (1.1, 0.2))
    m.side_way("boards", (0.9, 1.3))
    m.side_way("barrel", (0.75, -0.98), (1.25, -1.3))
    with m.at(0.1, -0.4, 0.001):
        f.rug(m, 2.4, 1.5, "#f6e2ae", SAND_DARK)
    for i in range(32):
        x = -3.1 + i * 0.2
        if abs(x - 0.2) > 0.5:
            with m.at(x, D / 2 - 0.02):
                m.box(0.17, 0.05, H, (BAMBOO, "#e4c274", "#cda64c")[i % 3])
    for i in range(16):
        with m.at(-3.0 + i * 0.4, D / 2 - 0.22, H - 0.12, tilt=-32):
            m.box(0.44, 0.06, 0.42, THATCH[i % 3])

    # The boards, and a shelf of sun cream and masks.
    for i, (color, stripe) in enumerate(BOARDS):
        with m.at(-2.75 + i * 0.42, D / 2 - 0.14, 0.05, tilt=-4):
            surfboard(m, color, stripe)
    with m.at(-1.9, D / 2 - 0.1, 0.5):
        m.box(2.2, 0.05, 0.05, f.WOOD)
    m.spot("browse", -2.4, 1.45, turn=180)
    m.spot("browse", -1.5, 1.45, turn=180)
    with m.at(1.75, D / 2):
        f.shelf(m, 1.3, 1.05, 3, BAMBOO_DARK, ("#f5e04a", "#3fb8c8", "#f0568a", "#ffffff"), per_row=6)
        with m.at(0, 0, 1.4):
            f.sign(m, "SURF", 0.9, 0.34, "#a8743f", "#fff2c8", border=f.WOOD_DARK)
    m.spot("browse", 1.5, 1.6, turn=180)

    # The juice bar, under its own thatched roof.
    with m.at(2.25, 0.15, turn=-90):
        f.counter(m, 1.5, 0.4, f.WOOD_LIGHT, BAMBOO_DARK, BAMBOO)
        with m.at(0.5, 0, 0.36):
            f.register(m, "#3fb8c8")
        with m.at(-0.1, 0, 0.36):
            f.fruit(m, 0.3, ("#e8a32e", "#f0722e", "#8ab84a", "#e9c22f"))
        for s in (-1, 1):
            with m.at(s * 0.75, 0.3):
                m.cyl(0.04, 1.14, BAMBOO_DARK, sides=7)
        for layer in range(3):
            with m.at(0, 0.36 - layer * 0.2, 1.3 - layer * 0.075):
                for i in range(12):
                    with m.at(-0.82 + i * 0.149, 0, 0.004 * (i % 2), tilt=21):
                        m.box(0.155, 0.3 + 0.04 * (i % 3), 0.04, THATCH[(i * 2 + layer) % 3])
    d.staff(m, 2.75, 0.15, turn=-90)
    m.spot("order", 1.75, 0.35, turn=90)
    m.spot("order", 1.75, -0.1, turn=90)

    # Hammocks, deck stools around a barrel, and palms.
    with m.at(-2.2, 0.15, turn=80):
        hammock(m, "#e0564a")
    with m.at(-2.2, -1.4, turn=100):
        hammock(m, "#3f9ab8")
    with m.at(0.9, -1.75):
        f.round_table(m, 0.22, "#d9b36a", leg=BAMBOO_DARK, rim=f.WOOD)
        for _ in f.around(m, 0.42, (90, 200, 300)):
            f.stool(m, "#f5c32f", "drink", leg=BAMBOO_DARK)
    for x, y, h in ((-2.95, -0.7, 1.3), (2.5, -1.8, 1.2)):
        with m.at(x, y):
            plants.palm(m, h, seed=round(x))
    with m.at(-1.2, -1.85, 0.12):
        m.ball(
            0.14,
            lambda face: ("#d9382c", "#ffffff", "#f5e04a")[int((math.atan2(face.normal.y, face.normal.x) + math.pi) * 0.95) % 3],
            sides=12,
        )

    # Along the top: lights and flags. On the walls: carved masks, a life ring and pictures.
    f.string_lights(
        m, [(-3.1, 1.85, 1.75), (-1.0, 1.85, 1.8), (0.95, 1.85, 2.0), (3.1, 1.85, 2.0)], ("#ffd84a", "#ff8a5a", "#5fe0d0", "#f07ab8")
    )
    for x, y, turn, color in ((-W / 2, 0.75, 90, "#a8622e"), (W / 2, 1.5, -90, "#8a4a2a")):
        with m.at(x, y, 0.85, turn=turn), m.at(0, -0.05):
            m.box(0.36, 0.1, 0.7, color, bevel=0.03)
            for s in (-1, 1):
                with m.at(s * 0.085, -0.06, 0.42):
                    m.box(0.1, 0.03, 0.09, "#f4efe0")
                    with m.at(0, -0.016, 0.02):
                        m.box(0.04, 0.01, 0.05, "#22222a")
            with m.at(0, -0.07, 0.28):
                m.box(0.08, 0.06, 0.16, "#d9382c")
            with m.at(0, -0.06, 0.1):
                m.box(0.22, 0.03, 0.1, "#f4efe0")
            for i in range(5):
                with m.at(-0.14 + i * 0.07, 0, 0.68, lean=(i - 2) * 12):
                    m.box(0.06, 0.03, 0.2, ("#3f9a5a", "#f5c32f", "#e0564a")[i % 3])
    with m.at(-0.55, D / 2 - 0.05, 1.3):
        d.life_ring(m)
    with m.at(-W / 2, -1.3, 1.2, turn=90):
        d.poster(m, 0.75, 0.6, "#9fdcf0", "boat", border=BAMBOO_DARK)
    with m.at(W / 2, -1.1, 1.2, turn=-90):
        d.poster(m, 0.6, 0.7, "#f9d8a0", "penguin", border=BAMBOO_DARK, color="#3fb8c8")
    # The beach: an umbrella over a towel, a sandcastle, shells and a cool box.
    with m.at(-0.55, -1.75):
        d.umbrella(m, ("#e0564a", "#f4f4f4"), h=0.95, r=0.46)
        with m.at(0.15, 0.22, 0.004, turn=12):
            m.box(0.36, 0.66, 0.012, "#3fb8c8")
            for y in (-0.2, 0, 0.2):
                with m.at(0, y, 0.012):
                    m.box(0.36, 0.07, 0.002, "#f4f4f4")
    with m.at(1.75, -1.95):
        m.box(0.34, 0.3, 0.12, SAND_DARK)
        for x, y, h in ((-0.15, -0.12, 0.24), (0.15, -0.12, 0.24), (0.15, 0.12, 0.28), (-0.15, 0.12, 0.28), (0, 0, 0.34)):
            with m.at(x, y):
                m.cyl(0.07, h, SAND_DARK, sides=9)
                with m.at(z=h):
                    m.cyl(0.08, 0.07, "#d9b468", top=0.005, sides=9)
    with m.at(1.4, -1.98):
        d.bucket(m, "#e0564a", 0.07)
    for x, y, color in ((-1.75, -2.0, "#f0722e"), (0.35, -0.45, "#f07ab8"), (-1.0, 0.75, "#f0722e"), (2.35, -0.95, "#f5c32f")):
        with m.at(x, y, 0.004, turn=x * 70):
            f.star(m, 0.09, color, h=0.025)
    with m.at(2.85, -0.75, turn=-80):
        m.box(0.42, 0.26, 0.2, "#3f78c4", bevel=0.015)
        with m.at(z=0.2):
            m.box(0.44, 0.28, 0.06, "#f4f4f4", bevel=0.015)
    # Towels, flippers and parcels by the shelves, drinks, and more green.
    with m.at(0.95, 1.95):
        for i, color in enumerate(("#f07ab8", "#3fb8c8", "#f5d83a", "#f4f4f4", "#e0564a")):
            with m.at(z=i * 0.055):
                m.box(0.34, 0.24, 0.05, color, bevel=0.015)
    with m.at(2.65, 1.85):
        d.boxes(m, size=0.24)
    for x, y, color in ((-3.0, 1.1, "#f5d83a"), (-2.85, 1.2, "#f07ab8")):
        with m.at(x, y, 0.14):
            m.ball(0.14, color, sides=10)
    with m.at(2.25, 0.35, 0.36), m.at(0, 0, 0, turn=90):
        d.bottles(m, 4, ("#f0722e", "#8ab84a", "#f07ab8"), h=0.16)
    with m.at(0.9, -1.75, f.TABLE):
        d.pineapple(m, 0.2)
    for x, y, size in ((-2.85, 1.75, 0.4), (-0.35, 1.9, 0.34), (2.9, -1.4, 0.32), (-2.85, -1.85, 0.34)):
        with m.at(x, y):
            d.fern(m, size)
    with m.at(0.25, 0.1):
        d.chat(m)
