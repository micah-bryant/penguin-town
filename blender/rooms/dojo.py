"""Dark wood and straw mats, a red gate with the master's cushion, stone doors and training mats."""

import math

import decor as d
import furniture as f
from furniture import D, H, W

WOOD, WOOD_DARK = "#6b4a38", "#4a3226"
STRAW, STRAW_DARK = "#d9bd74", "#c4a65c"
RED, RED_BRICK = "#a8323a", "#9a6a5c"
STONE, STONE_DARK = "#5f7a84", "#3f5660"


def statue(m, color, dark, raised=-1):
    """A stone penguin in a robe and a headband, one flipper raised: its right one, or its left one for 1."""
    m.box(0.5, 0.42, 0.3, STONE_DARK)
    with m.at(z=0.3):
        for s in (-1, 1):
            with m.at(s * 0.1, -0.13, 0.03):
                m.ball(0.08, dark, scale=(1, 1.4, 0.5), sides=8)
        m.lathe([(0.22, 0.02), (0.25, 0.08), (0.23, 0.22), (0.2, 0.36), (0.13, 0.48)], color, sides=14)
        m.lathe([(0.24, 0.17), (0.255, 0.19), (0.25, 0.23), (0.22, 0.25)], dark, sides=14)
        with m.at(0, 0, 0.58):
            m.ball(0.165, color, scale=(1, 0.95, 1), sides=12)
        with m.at(0, 0, 0.62):
            m.lathe([(0.15, -0.02), (0.17, 0), (0.168, 0.05), (0.14, 0.06)], dark, sides=12)
        for s in (-1, 1):
            m.tube([(0.02, 0.15, 0.64), (0.08 * s, 0.24, 0.56), (0.12 * s, 0.27, 0.45)], 0.02, dark, sides=4)
            with m.at(s * 0.055, -0.15, 0.6, lean=s * 20):  # narrow eyes
                m.box(0.06, 0.02, 0.022, dark)
            with m.at(s * 0.06, -0.205, 0.33, lean=-s * 32):  # the collar
                m.box(0.035, 0.03, 0.17, dark)
        with m.at(0, -0.17, 0.555):
            m.ball(0.075, color, scale=(1.3, 1.2, 0.55), sides=10)
        for points in (
            [(-0.17, -0.02, 0.4), (-0.24, -0.14, 0.3), (-0.1, -0.26, 0.27)],
            [(0.17, -0.02, 0.4), (0.29, -0.12, 0.42), (0.31, -0.2, 0.6)],
        ):
            m.tube([(x * raised, y, z) for x, y, z in points], 0.055, color, sides=6)


def flame(m, color, material="glow"):
    outline = [
        (0, -0.15),
        (0.09, -0.12),
        (0.12, -0.03),
        (0.08, 0.06),
        (0.07, 0),
        (0.01, 0.17),
        (-0.05, 0.03),
        (-0.08, 0.08),
        (-0.12, -0.03),
        (-0.09, -0.12),
    ]
    m.slab(outline, 0.02, color, material=material)


def waves(m, color, material="glow"):
    for z in (-0.06, 0.04):
        m.tube([(-0.13 + 0.0325 * k, 0, z + 0.022 * math.sin(k * math.pi / 2)) for k in range(9)], 0.013, color, sides=4, material=material)


def snowflake(m, color, material="glow"):
    for k in range(3):
        with m.at(lean=60 * k), m.at(z=-0.15):
            m.box(0.025, 0.02, 0.3, color, material=material)
        for s in (-1, 1):
            for side in (-1, 1):
                with m.at(lean=60 * k), m.at(z=s * 0.09), m.at(lean=side * 50 + (180 if s < 0 else 0)):
                    m.box(0.02, 0.018, 0.06, color, material=material)


def stone_door(m, color, mark, sign, frame=STONE_DARK):
    """A double door facing -Y, under a heavy lintel and up two steps, with the sign of its element."""
    m.box(1.0, 0.12, 1.35, frame)
    with m.at(z=1.35):
        m.box(1.12, 0.2, 0.09, frame)
    for s in (-1, 1):
        with m.at(s * 0.21, -0.07, 0.1):
            m.box(0.4, 0.06, 1.14, color)
        with m.at(s * 0.46, -0.08):
            m.box(0.1, 0.14, 1.35, frame)
    for k in (0, 1):
        with m.at(0, -0.2 + 0.06 * k, 0.05 * k):
            m.box(0.98 - 0.06 * k, 0.34 - 0.12 * k, 0.05, frame)
    with m.at(0, -0.1, 0.74, tilt=90):
        m.lathe([(0.27, 0), (0.27, 0.04), (0.22, 0.05), (0, 0.03)], STONE_DARK, sides=20)
    with m.at(0, -0.155, 0.74):
        sign(m, mark)


def drop(r, far):
    """The outline of a round drop `far` ahead of its tip, which is at the origin."""
    turn = math.acos(r / far)
    return [(0, 0)] + [(r * math.sin(a), far - r * math.cos(a)) for a in (turn + (math.tau - 2 * turn) * k / 14 for k in range(15))]


def badge(m):
    """The signs of the three elements on the floor, water behind, fire and snow in front, in one ring of stone."""
    for k, (rim, r, far) in enumerate((("#8f979c", 0.33, 0.36), (RED_BRICK, 0.28, 0.35), (None, 0.24, 0.34))):
        for turn, own in ((0, "#6f95c5"), (120, "#a8505a"), (-120, "#e8f0f8")):
            with m.at(turn=turn), m.at(z=0.01 * (k + 1), tilt=-90):
                m.slab(drop(r, far), 0.01, rim or own)
    for turn, sign, color in ((0, waves, "#a9c4e6"), (120, flame, "#6f2f3a"), (-120, snowflake, "#9fb3c8")):
        with m.at(turn=turn), m.at(0, 0.35, 0.034, turn=-turn), m.at(tilt=-90):
            sign(m, color, material="body")


def build(m):
    f.floor(m, (WOOD, "#75523e", "#614232"), tile=0.4, planks=True)
    f.walls(m, "#4f6a72", WOOD_DARK, door=(-1.35, 0.65, 1.2), side=WOOD_DARK)
    m.aisle((-1.35, 1.0), (-1.45, 0.55), (-0.95, 0.1), (-0.95, -1.55), (0.95, -1.55), (0.95, 0.1))
    for s, color in ((-1, "#b0683c"), (1, "#8fabc8")):  # the side of fire and the side of snow
        with m.at(s * (W / 2 - 0.005), 0, 0.12):
            m.box(0.01, D, H - 0.12, color)
    for i in range(22):
        with m.at(-3.1 + i * 0.295, D / 2 - 0.03, H - 0.4):
            m.box(0.03, 0.04, 0.4, WOOD_DARK)
    with m.at(0, D / 2 - 0.03, H - 0.42):
        m.box(W, 0.08, 0.06, WOOD)
    with m.at(0, D / 2 - 0.015, H - 0.36):
        m.box(W - 0.1, 0.02, 0.34, "#f3e7c4", material="glow")

    # Straw mats in the middle.
    for i in range(5):
        for j in range(4):
            with m.at(-1.76 + i * 0.88, -1.35 + j * 0.85):
                m.box(0.86, 0.83, 0.015, (STRAW, STRAW_DARK)[(i + j) % 2])

    # The gate, with a cushion for the master, a drum and a small tree.
    with m.at(0, 0.95):
        m.box(1.9, 0.75, 0.1, "#b5875a")
        for s in (-1, 1):
            with m.at(s * 0.5, 0.05, 0.1):
                m.cyl(0.05, 0.9, RED, sides=10)
        with m.at(0, 0.05, 0.82):
            m.box(1.15, 0.08, 0.07, RED)
        with m.at(0, 0.05, 1.0):
            m.box(1.4, 0.12, 0.09, RED, top=(1.08, 1))
            with m.at(0, -0.065, 0.045):
                m.text("DOJO", 0.07, f.GOLD, depth=0.01)
        with m.at(0, 0, 0.1):
            m.box(0.42, 0.36, 0.07, "#4f9a86", bevel=0.05)
        with m.at(0.76, 0, 0.1, scale=1.4):
            m.box(0.22, 0.18, 0.07, WOOD_DARK)
            m.tube([(0, 0, 0.07), (0.04, 0, 0.18), (-0.02, 0, 0.28)], 0.02, f.WOOD, sides=6)
            for x, z in ((-0.06, 0.3), (0.08, 0.24), (0.02, 0.36)):
                with m.at(x, 0, z):
                    m.ball(0.09, "#4f9a45", scale=(1.2, 1, 0.6), sides=8)
        with m.at(-0.78, 0, 0.1):
            m.lathe([(0.06, 0), (0.12, 0.06), (0.13, 0.14), (0.1, 0.14), (0, 0.11)], "#77757a", sides=12)
            for x in (-0.03, 0.03):
                with m.at(x, 0, 0.1, lean=x * 300):
                    m.cyl(0.006, 0.2, f.WOOD_DARK, sides=4)
    m.spot("master", 0, 0.92, 0.17)

    # Three doors: fire, water and snow, each with statues.
    with m.at(0, D / 2):
        stone_door(m, STONE, "#5fc6ee", waves)
    for s, color, mark, sign, body, dark, frame in (
        (-1, "#8a4a30", "#ff9a2e", flame, "#a3603a", "#6b3a24", "#5f2f20"),
        (1, "#8f9ab4", "#eaf6ff", snowflake, "#a9b4c8", "#71809c", "#b9bfd4"),
    ):
        with m.at(s * W / 2, 0.35, turn=-s * 90):
            stone_door(m, color, mark, sign, frame)
        for y in (1.25, -0.6):
            with m.at(s * 2.85, y, turn=-s * 90):
                statue(m, body, dark)
    for s in (-1, 1):
        with m.at(s * 0.8, 1.93):
            statue(m, STONE, STONE_DARK, raised=-s)  # the inner one, clear of the doorway
        with m.at(s * 2.1, 2.08):
            f.column(m, 0.09, 1.45, RED, f.GOLD)

    # Blue training mats, and the round sign of the three elements.
    for s in (-1, 1):
        for y in (-0.35, -1.1):
            with m.at(s * 1.75, y, 0.002):
                m.box(0.95, 0.5, 0.05, "#2f62a8", bevel=0.02)
                with m.at(0, 0, 0.05):
                    m.box(0.02, 0.46, 0.003, "#4f86cc")
                for k in (-1, 1):
                    m.spot("duel", k * 0.28, 0, 0.05, turn=-k * 90)
    with m.at(0, -0.65, 0.013):
        badge(m)
    for x in (-0.5, 0.5):
        m.spot("sit", x, 0.15, 0.015, turn=180)

    # Paper lanterns by the gates, and long scrolls on the walls.
    for s in (-1, 1):
        with m.at(s * 1.72, 1.1, H):
            m.cyl(0.007, 0.25, WOOD_DARK, sides=4)
        with m.at(s * 1.72, 1.1, H - 0.4):
            m.ball(0.16, "#ffb060", scale=(1, 1, 0.8), sides=12, material="glow")
            for z in (-0.13, 0.11):
                with m.at(z=z):
                    m.cyl(0.07, 0.025, RED, sides=10)
    for x, color in ((1.45, "#3f5f9a"), (-2.65, "#a8323a"), (2.65, "#6f95c5")):
        with m.at(x, D / 2 - 0.02, 0.5):
            m.box(0.4, 0.03, 0.9, "#f0e2bc")
            for z in (-0.02, 0.88):
                with m.at(0, -0.01, z):
                    m.box(0.48, 0.05, 0.04, WOOD_DARK)
            with m.at(0, -0.02, 0.5):
                m.ball(0.11, color, scale=(1, 0.1, 1), sides=12)
            for z in (0.14, 0.24):
                with m.at(0, -0.018, z):
                    m.box(0.2, 0.01, 0.03, WOOD_DARK)
    # A gong, a post to practice on, staffs on the wall and bamboo.
    with m.at(-2.7, -1.75, turn=35):
        for s in (-1, 1):
            with m.at(s * 0.36):
                m.box(0.08, 0.2, 0.95, RED)
        with m.at(0, 0, 0.92):
            m.box(0.95, 0.1, 0.08, RED)
        with m.at(0, 0.02, 0.5, tilt=90):
            m.lathe([(0.27, 0), (0.27, 0.04), (0.1, 0.055), (0, 0.08)], f.GOLD, sides=22)
        for x in (-0.14, 0.14):
            m.tube([(x, 0, 0.72), (x * 1.3, 0, 0.94)], 0.012, f.PAPER, sides=5)
    with m.at(2.7, -1.75):
        m.cyl(0.22, 0.06, WOOD_DARK, sides=14)
        m.cyl(0.08, 0.95, f.WOOD, sides=12)
        for z, turn in ((0.35, 20), (0.55, -35), (0.75, 10)):
            with m.at(0, 0, z, turn=turn), m.at(0.26, lean=-90):
                m.cyl(0.025, 0.52, f.WOOD_LIGHT, sides=6)
    with m.at(-W / 2, -1.6, 0.7, turn=90):
        for i in range(4):
            with m.at(0, -0.06, i * 0.18), m.at(-0.45, lean=90):
                m.cyl(0.02, 0.9, (f.WOOD_LIGHT, "#8a3f2c")[i % 2], sides=6)
        for x in (-0.3, 0.3):
            with m.at(x, -0.03, -0.06):
                m.box(0.05, 0.06, 0.7, WOOD_DARK)
    for x in (-2.55, 2.55):
        with m.at(x, 1.8):
            m.lathe([(0.1, 0), (0.14, 0.16), (0.1, 0.26), (0, 0.24)], "#4f7a9a", sides=12)
            for i in range(4):
                lean = 0.07 * (i - 1.5)
                m.tube([(0.02 * i - 0.03, 0, 0.2), (lean, 0.02 * i, 0.95 + 0.1 * (i % 2))], 0.016, "#7fae4a", sides=5)
                with m.at(lean, 0.02 * i, 0.85 + 0.1 * (i % 2)):
                    d.fern(m, 0.16, "#5f9a3a", count=4)
    # Cushions along the front, candles by the seat, and tea.
    for i in range(5):
        with m.at(-0.8 + i * 0.4, -1.98):
            d.cushion(m, (RED, "#3f5f9a", "#4f9a86")[i % 3])
    for x in (-0.42, 0.42):
        with m.at(x, 0.62):
            m.cyl(0.03, 0.14, f.PAPER, sides=8)
            with m.at(z=0.17):
                m.ball(0.022, "#ffc84a", scale=(1, 1, 1.6), sides=6, material="glow")
    with m.at(1.55, 0.72):
        f.table(m, 0.5, 0.3, WOOD, leg=WOOD_DARK, h=0.15)
        with m.at(z=0.15):
            m.lathe([(0.05, 0), (0.07, 0.05), (0.03, 0.09), (0, 0.1)], "#4f9a86", sides=10)
            for x in (-0.15, 0.15):
                with m.at(x, -0.04):
                    f.cup(m, "#e8f0e8", r=0.03)
    with m.at(-2.1, 0.35):
        d.chat(m)
