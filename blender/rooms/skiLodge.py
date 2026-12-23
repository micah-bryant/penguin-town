"""A log cabin: stone path, a sunken wooden floor with a fireplace, armchairs and game tables."""

import math

import decor as d
import furniture as f
from furniture import D, H, W

LOG, LOG_DARK = "#8a6238", "#6b4a2a"
CREAM = "#efe0b4"
STONE = "#d3c7ad"


def log(m, length, r=0.07, color=LOG):
    """Lies along X, centered on the origin."""
    with m.at(-length / 2, lean=90):
        m.cyl(r, length, color, sides=10)


def moose(m):
    """A friendly trophy head on a wall, facing -Y."""
    with m.at(0, -0.01, -0.2):
        m.slab([(-0.2, 0.1), (0, -0.05), (0.2, 0.1), (0.2, 0.45), (-0.2, 0.45)], 0.04, LOG_DARK)
    with m.at(0, -0.16):
        m.ball(0.15, "#8a5a34", scale=(0.9, 1.1, 1.2), sides=12)
    with m.at(0, -0.33, -0.1):
        m.ball(0.13, "#a3724a", scale=(0.95, 1.1, 0.8), sides=12)
        for s in (-1, 1):
            with m.at(s * 0.05, -0.13, 0.03):
                m.ball(0.018, "#3a2418", sides=6)
    for s in (-1, 1):
        with m.at(s * 0.06, -0.3, 0.06):
            m.ball(0.035, "#ffffff", sides=7)
            with m.at(0, -0.026):
                m.ball(0.017, "#111111", sides=6)
        m.tube([(s * 0.1, -0.14, 0.12), (s * 0.28, -0.14, 0.18), (s * 0.44, -0.14, 0.36)], 0.035, "#e2c894", sides=6)
        for x, z in ((0.24, 0.34), (0.34, 0.4)):
            m.tube([(s * (x + 0.02), -0.14, 0.2), (s * x, -0.14, z)], 0.028, "#e2c894", sides=6)


def build(m):
    f.floor(m, (STONE,), tile=W)
    f.walls(m, CREAM, LOG_DARK, door=(-1.2, 0.6, 1.2), windows=(f.Window("left", -0.9, 0.85, 0.85, 0.75, curtains="#b8503c"),))
    m.aisle((-1.2, 1.15), (-1.15, 0.2), (-0.6, -0.2), (0.3, -0.95), (0.9, -1.6), (1.95, -1.5), (2.2, -0.8))
    m.side_way("bench", (-0.5, 1.45), (-0.1, 1.42), (0.2, 1.4))
    m.side_way("games", (0.75, -0.55), (1.34, -0.5))
    m.side_way("desk", (-2.0, -0.6))
    # Clusters of flat stones.
    for x, y in ((-2.2, 1.2), (-1.3, 1.1), (-1.6, 0.3), (-1.2, -0.7), (-1.5, -1.7)):
        for k in range(5):
            a = k * 1.3 + x
            with m.at(x + 0.24 * math.cos(a), y + 0.2 * math.sin(a), turn=k * 40):
                m.cyl(0.115, 0.008, ("#cfc2ab", "#c2b498")[k % 2], sides=6)

    # Log walls: posts, beams and panels along the back.
    for x in (-3.1, -0.75, 1.0, 3.1):
        with m.at(x, D / 2 - 0.08):
            m.cyl(0.1, H, LOG, sides=10)
    for s in (-1, 1):
        for y in (-2.1, 0.2):
            with m.at(s * 3.12, y):
                m.cyl(0.1, H, LOG, sides=10)
    with m.at(0, D / 2 - 0.1, H):
        log(m, W, 0.1)
    for x, w in ((0.35, 1.95), (2.5, 1.2)):
        with m.at(x, D / 2 - 0.04, 0.5):
            m.box(w, 0.05, 0.05, LOG)
    for i in range(18):
        if not 10 <= i <= 12:  # the green door
            with m.at(-0.62 + i * 0.21, D / 2 - 0.03):
                m.box(0.19, 0.04, 0.48, "#dcc894")

    # A prize fish, a green door and a bench.
    with m.at(0.15, D / 2 - 0.04, 1.2):
        m.ball(0.5, "#5c4590", scale=(1.15, 0.06, 0.6), sides=20)
        with m.at(0, -0.06):
            m.ball(0.34, "#c8523a", scale=(1.1, 0.25, 0.5), sides=14)
            with m.at(0.38, 0, 0, tilt=90):
                m.loft([[(0, 0, z), (0.16, -0.16, z), (0.1, 0, z), (0.16, 0.16, z)] for z in (-0.03, 0.03)], "#c8523a")
            with m.at(-0.24, -0.07, 0.05):
                m.ball(0.035, "#ffffff", sides=8)
            with m.at(-0.245, -0.1, 0.05):
                m.ball(0.016, "#111111", sides=6)
    with m.at(1.65, D / 2):  # the way to the fishing hole, as in the original
        m.door(0.52, 1.1, LOG_DARK, "#4f8a5a", pane="#b8d8c0", glass=(0.5, 0.25), handle=f.GOLD)
        with m.at(0, -0.01, 1.36):
            f.sign(m, "GONE FISHING", 0.62, 0.16, "#4f8a5a", "#ffffff", border=LOG_DARK)
        m.spot("fishingHole", 0, -0.1, 0.6)
    with m.at(-W / 2, 1.0, turn=90):
        m.door(0.52, 1.1, LOG_DARK, "#4f8a5a", pane="#b8d8c0", glass=(0.5, 0.25), handle=f.GOLD)
    # A ladder to the attic.
    with m.at(2.5, D / 2 - 0.16, tilt=-4):
        for s in (-1, 1):
            with m.at(s * 0.2):
                m.cyl(0.035, H, LOG, sides=8)
        for i in range(8):
            with m.at(-0.2, 0, 0.18 + i * 0.22, lean=90):
                m.cyl(0.022, 0.4, LOG_DARK, sides=6)
        m.way_to("attic", 0, 0, 1.2)
    with m.at(W / 2, 1.15, 1.35, turn=-90):
        moose(m)
    with m.at(0.2, 1.7):
        f.table(m, 1.2, 0.26, LOG, h=f.SEAT)
        m.spot("sit", -0.3, 0, f.SEAT)
        m.spot("sit", 0.3, 0, f.SEAT)

    # The wooden floor with a rail of logs around it.
    with m.at(1.3, -0.5):
        m.box(3.7, 3.1, 0.012, "#dcbf85")
        for i in range(13):
            with m.at(-1.78 + i * 0.296, 0, 0.012):
                m.box(0.015, 3.1, 0.002, "#b8975c")
        with m.at(z=0.014):
            f.rug(m, 0.95, 0.78, "#6d2f63", "#7f3f74")
        for x, y in ((-0.5, 0.35), (0.58, 0.3), (0.05, -0.4)):
            with m.at(x, y):
                f.four_table(m, leg=LOG_DARK)
                m.spot("frostyFour", 0, 0, 0.4)
                for s in (-1, 1):
                    with m.at(s * 0.36):
                        f.stool(m, "#c8622e", "game", turn=-s * 90, leg=LOG_DARK)
    with m.at(0.9, 1.12, 0.24):
        log(m, 2.7, 0.05)
    for x in (-0.4, 0.9, 2.2):
        with m.at(x, 1.12):
            m.cyl(0.06, 0.3, LOG_DARK, sides=8)
    with m.at(2.98, -0.35, turn=-90):
        f.fireplace(m, mantel=LOG, w=1.15, h=0.9)
        with m.at(0, 0, 0.96):
            m.box(0.7, 0.34, H - 0.6, "#8f9290")
            with m.at(0, -0.17):
                f.bricks(m, 0.75, H - 0.6, "#a9aba8", 20)
        with m.at(0, -0.36):
            m.box(1.2, 0.3, 0.03, "#6d727c")
    for x, y, turn, color, dark in (
        (-0.15, 0.55, 35, "#5c4590", "#41306a"),
        (0.0, -1.65, 140, "#3f8a74", "#2d6a58"),
        (2.5, -1.65, 215, "#b8453c", "#8a2f2a"),
    ):
        with m.at(x, y, turn=turn):
            f.sofa(m, 1, color, "read", wood=color, dark=dark)
    for x, y in ((0.35, 0.85), (2.95, -1.3)):
        with m.at(x, y):
            d.lamp_table(m, LOG)

    # A desk with a computer and a telephone.
    with m.at(-2.65, -0.9, turn=90):
        f.table(m, 1.4, 0.55, "#7a5a34", leg=LOG_DARK)
        with m.at(0.3, 0.1, f.TABLE, turn=180):
            f.screen(m, light="#7a8fc0")
        with m.at(-0.15, 0, f.TABLE, turn=180):
            f.telephone(m)
        with m.at(-0.45, 0.05, f.TABLE):
            f.books(m, 0.24, ("#2f7d5b", "#b8453c", "#d9a83a"))
    with m.at(-2.1, -1.1, turn=-90):
        f.chair(m, "#3f8a74", "work")
    for x in (-2.75, -2.2):
        with m.at(x, -2.0):
            m.bush(0.5, 0.3, 0.28, "#1f5a30", "#3f7a45")

    # By the door: skis, boots, a map, a rope and a barrel.
    for i, color in enumerate(("#b8453c", "#3f78c4", "#d9a83a")):
        with m.at(-2.85 + i * 0.24, 1.98):
            d.skis(m, color)
    for i in range(4):
        with m.at(-2.1 + i * 0.16, 1.95, turn=10 * (-1) ** i):
            d.boot(m, ("#8a5a34", "#4f8a5a")[i // 2])
    with m.at(-1.95, D / 2, 1.25):
        f.frame(m, 0.6, 0.5, LOG_DARK, "#e6d3a0")
        for k, (x, z) in enumerate(((-0.18, -0.1), (-0.05, 0.05), (0.08, -0.02), (0.18, 0.12))):
            with m.at(x, -0.05, z):
                m.ball(0.025, "#b8453c" if k == 3 else "#6b4a2a", scale=(1, 0.3, 1), sides=6)
    with m.at(-2.9, 0.4):
        d.barrel(m, LOG)
    with m.at(-2.5, 0.2):
        d.rope(m)
    with m.at(-1.2, 1.8, 0.006):
        m.box(0.62, 0.34, 0.012, "#8a3f48")
    with m.at(-2.75, 0.75):
        d.backpack(m, "#6a4a9a", "#d9a83a")
    # A clock, pictures and a lamp.
    with m.at(2.06, D / 2, 1.45):
        d.clock(m, 0.13, LOG_DARK)
    with m.at(-W / 2, 0.15, 1.2, turn=90):
        d.poster(m, 0.55, 0.45, "#cfe4c0", "fish", border=LOG_DARK, color="#4f8a9a")
    with m.at(W / 2, -1.65, 1.2, turn=-90):
        d.poster(m, 0.65, 0.5, "#bfe0ee", "hills", border=LOG_DARK)
    with m.at(-0.95, D / 2, 1.5):
        d.wall_lamp(m)
    # Firewood, pokers and a basket of cones by the fire; a tackle box and rod by the green door.
    for i in range(7):
        row = 0 if i < 4 else 1
        with m.at(2.78, 0.42 + 0.13 * (i - 4 * row) + 0.06 * row, 0.06 + 0.11 * row), m.at(lean=90), m.at(z=-0.2):
            m.cyl(0.06, 0.42, (LOG, "#9c7244")[i % 2], sides=8)
    with m.at(2.55, -1.12):
        m.lathe([(0.1, 0), (0.14, 0.14), (0.12, 0.14), (0, 0.06)], "#a8783f", sides=12)
        f.fruit(m, 0.22, ("#7a4a2c", "#8f5a34"))
    with m.at(1.12, 1.95):
        m.box(0.26, 0.15, 0.13, "#c8323a", bevel=0.015)
        with m.at(z=0.13):
            m.box(0.12, 0.03, 0.03, f.METAL)
        m.tube([(0.2, 0.1, 0), (0.26, 0.16, 1.2)], 0.01, LOG_DARK, sides=4)
    # Mugs, books, a newspaper, cushions and lanterns.
    with m.at(-2.65, -1.2, f.TABLE):
        f.cup(m, "#b8453c")
    with m.at(-2.6, -0.95, f.TABLE, turn=90):
        d.papers(m)
    for x, y in ((0.45, 0.85), (3.0, -1.22)):
        with m.at(x - 0.03, y - 0.09, f.TABLE):
            f.cup(m)
    for x, y, color in ((0.45, -1.75, "#d9a83a"), (2.0, 0.65, "#3f8a74"), (1.75, 0.75, "#b8453c")):
        with m.at(x, y, 0.014):
            d.cushion(m, color)
    for x in (-0.4, 2.2):
        with m.at(x, 1.12, 0.3):
            d.lantern(m)
    with m.at(0.35, -1.95, 0.014):
        d.book_pile(m, ("#2f7d5b", "#b8453c", "#d9a83a", "#5c4590"))
    with m.at(-2.1, 0.75):
        d.chat(m)
