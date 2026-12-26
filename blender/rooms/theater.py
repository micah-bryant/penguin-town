"""A stage with red curtains at the back, and rows of seats in front of it."""

import math

import decor as d
import furniture as f
import plants
from furniture import D, H, W

RED, RED_DARK = "#b02a34", "#7c1a26"
WALL, WALL_DARK = "#7a3a44", "#4f222c"
STAGE = 0.26
FIR = 0.8
"""How high the firs on the stage are."""


def build(m):
    f.floor(m, ("#8a3a3e",), tile=W)
    f.walls(m, WALL, WALL_DARK, door=(-2.65, 0.6, 1.2))
    m.aisle((-2.65, 0.6), (-2.6, 0.14), (-2.6, -0.46), (-2.6, -1.08), (-2.6, -2.08), (-1.35, -2.08), (0.32, -2.08))
    for j, y in enumerate((0.14, -0.46, -1.08)):  # along each row, in from the left and from between the blocks
        m.side_way(f"left{'abc'[j]}", *((x, y) for x in (-2.3, -1.55, -0.83, -0.11)))
        m.side_way(f"right{'abc'[j]}", (0.32, -1.6), *((x, y) for x in (0.32, 0.75, 1.47, 2.19)))
    with m.at(-2.6, -0.1):
        m.box(0.6, 4.1, 0.012, RED_DARK)
        with m.at(z=0.012):
            m.box(0.44, 4.1, 0.004, "#d9a83a")

    # The stage: boards, curtains, footlights and a painted snowy set. The game draws the curtain in front, which opens and
    # closes (src/render/roomParts.ts).
    with m.at(0.55, 1.35):
        f.platform(m, 5.2, 1.6, STAGE, "#c48a52", f.WOOD_DARK, planks=("#c48a52", "#b87c46", "#cd955e"))
        with m.at(0, -0.81):
            for i in range(11):
                with m.at(-2.4 + i * 0.48, -0.03, STAGE - 0.05):
                    m.ball(0.055, "#ffe68a", sides=8, material="glow")
                    m.lamp(0, 0.02, 0.06, strength=0.7, reach=0.6)
    with m.at(0.55, D / 2 - 0.04, STAGE):
        m.box(4.2, 0.04, 1.2, "#6fb4e0")
        for x, r, h in ((-1.2, 0.75, 0.38), (0.1, 0.95, 0.5), (1.4, 0.7, 0.33)):
            with m.at(x, -0.04 - 0.008 * (x + 1.2)):
                m.slab([(-r, 0), (r, 0), (0, h)], 0.02, "#a9b8d0")
                with m.at(0, -0.012, h * 0.62):
                    m.slab([(-r * 0.38, 0), (-r * 0.1, -0.04), (r * 0.12, 0.03), (r * 0.38, 0), (0, h * 0.38)], 0.02, "#ffffff")
    for x in (-0.95, 1.95):
        with m.at(x, 1.75, STAGE):
            plants.fir(m, FIR, seed=round(x))
    for s in (-1, 1):
        with m.at(0.55 + s * 2.15, 1.75, STAGE):
            f.curtain(m, 0.75, H - STAGE - 0.28, (RED, "#c23a42"), folds=6)
    with m.at(0.55, 0.78, H - 0.3):
        m.box(5.2, 0.12, 0.34, RED_DARK)
        for i in range(9):
            with m.at(-2.3 + i * 0.575, -0.07, 0.02):
                m.slab(
                    [(0.28 * math.cos(math.pi + math.pi * k / 6), 0.18 * math.sin(math.pi + math.pi * k / 6)) for k in range(7)], 0.03, RED
                )
        with m.at(0, -0.1, 0.18):
            m.text("SNOW SHOW", 0.15, f.GOLD, depth=0.02)
    # Where the actors dance in the end: the first of them in the middle.
    m.spot("act", 0.55, 1.15, STAGE)
    m.spot("act", -0.45, 1.15, STAGE)
    m.spot("snowman", 1.55, 1.15, STAGE)

    # Seats in two blocks, facing the stage.
    for j in range(3):
        y = -0.15 - j * 0.62
        for i in range(6):
            x = -1.55 + i * 0.72 + (0.14 if i > 2 else 0)
            with m.at(x, y, turn=180):
                m.box(0.4, 0.3, f.SEAT - 0.03, RED_DARK)
                with m.at(z=f.SEAT - 0.04):
                    m.box(0.4, 0.3, 0.05, RED, bevel=0.012)
                with m.at(0, 0.15, 0.08, tilt=-8):
                    m.box(0.4, 0.07, 0.25, RED, bevel=0.025)
                for s in (-1, 1):
                    with m.at(s * 0.22, 0.02):
                        m.box(0.04, 0.3, 0.24, f.GOLD)
                m.spot("watch", 0, -0.03, f.SEAT)
    # Posters and lamps at the sides.
    for s, y, kind, sky, color in (
        (1, 0.35, "penguin", "#f5d83a", "#2f4a8a"),
        (1, -0.9, "boat", "#8fc8ea", ""),
        (-1, -0.15, "hills", "#cfe4f4", ""),
        (-1, -1.4, "penguin", "#f0a8b8", "#3f8a5a"),
    ):
        with m.at(s * W / 2, y, 1.1, turn=-s * 90):
            d.poster(m, 0.6, 0.8, sky, kind, color=color)
    for s, y in ((1, -0.28), (1, -1.6), (-1, -0.78), (-1, -2.0)):
        with m.at(s * W / 2, y, 1.2, turn=-s * 90):
            d.wall_lamp(m)

    # The set gets a moon, stars and a painted house.
    with m.at(0.55, D / 2 - 0.09, STAGE):
        with m.at(0.8, 0, 0.58):
            m.ball(0.13, "#fff2b0", scale=(1, 0.2, 1), sides=12, material="glow")
        for x, z in ((-1.1, 0.72), (-0.45, 0.85), (0.3, 0.78), (1.4, 0.62), (-0.1, 0.62)):
            with m.at(x, 0, z):
                m.ball(0.025, "#ffffff", scale=(1, 0.3, 1), sides=6, material="glow")
    with m.at(-0.45, 1.75, STAGE):
        m.box(0.55, 0.06, 0.34, "#b5693c")
        m.slab([(-0.36, 0.32), (0.36, 0.32), (0, 0.6)], 0.07, "#f4f9ff")
        for x, w, h, color in ((-0.13, 0.12, 0.2, "#6b3c22"), (0.12, 0.14, 0.13, "#ffe27a")):
            with m.at(x, -0.035, 0 if h > 0.15 else 0.1):
                m.box(w, 0.01, h, color)
    # Spotlights on a bar, lights around the sign, and flowers at the edge of the stage.
    for i, color in enumerate(("#ffd84a", "#5fd8f0", "#f07ab8", "#5fd8f0", "#ffd84a")):
        with m.at(-1.25 + i * 0.9, 0.45, H + 0.3, tilt=40):
            m.cyl(0.09, 0.16, "#2c2c34", top=0.06, sides=10)
            with m.at(z=-0.012):
                m.cyl(0.078, 0.012, color, sides=10, material="glow")
                m.lamp(z=-0.05, color=color, strength=0.9, reach=2.2)
    with m.at(0.55, 0.45, H + 0.38):
        m.box(4.6, 0.04, 0.04, f.METAL_DARK)
    for x in (-1.9, 3.0):
        with m.at(x, 0.62, STAGE):
            d.flowers(m, ("#e0564a", "#f4f4f4", "#f07ab8"), pot=f.GOLD)
    # Golden ropes beside the aisle, one at the end of each row, and gold along the walls.
    for j in range(3):
        with m.at(-2.24, -0.17 - j * 0.62):
            for y in (-0.16, 0.16):
                with m.at(0, y):
                    m.cyl(0.07, 0.02, f.GOLD, sides=10)
                    m.cyl(0.018, 0.36, f.GOLD, sides=6)
                    with m.at(z=0.37):
                        m.ball(0.035, f.GOLD, sides=8)
            m.tube([(0, -0.16, 0.32), (0, 0, 0.24), (0, 0.16, 0.32)], 0.022, RED, sides=6)
    for s in (-1, 1):
        with m.at(s * (W / 2 - 0.02), 0, 0.5):
            m.box(0.03, 4.3, 0.05, f.GOLD)
    with m.at(-2.65, D / 2, 1.5):
        f.sign(m, "EXIT", 0.44, 0.15, "#1f9a3a", "#eaffea", glow=True)
    # Popcorn for the break, and some of it on the floor already.
    with m.at(2.9, -1.85, turn=-35):
        m.box(0.46, 0.34, 0.28, RED)
        for x in (-0.15, 0, 0.15):
            with m.at(x, -0.175, 0.02):
                m.box(0.07, 0.01, 0.24, "#f4f4f4")
        with m.at(z=0.28):
            m.box(0.42, 0.3, 0.2, "#ffe89a", bevel=0.02)
        with m.at(z=0.5):
            m.box(0.5, 0.38, 0.05, RED)
        for x in (-0.22, 0.22):
            with m.at(x, 0.0, 0.28):
                m.box(0.03, 0.34, 0.24, f.GOLD)
    with m.at(2.55, -2.0):
        m.lathe([(0.05, 0), (0.07, 0.12), (0, 0.11)], "#f4f4f4", sides=8)
        with m.at(z=0.12):
            m.ball(0.065, "#ffe89a", scale=(1, 1, 0.6), sides=7)
    with m.at(2.95, 0.1):
        d.fern(m, 0.45, pot=f.GOLD)
    with m.at(-1.35, -1.78):
        d.chat(m)
