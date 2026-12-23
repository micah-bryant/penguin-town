"""Lavender walls, a wide sandy floor, gear on the back wall and the till on the right."""

import math

import decor as d
import furniture as f
from furniture import D, H, W

WALL, TRIM = "#a5a3de", "#6b6aa8"
GEAR = ("#d9482f", "#f0c42f", "#3f78c4", "#4e9a46", "#e8822e")


def surfboard(m, color, stripe):
    outline = [(0.13 * math.sin(math.pi * t) ** 0.7, t) for t in (k / 9 for k in range(1, 9))]
    points = [(0, 0), *((x, z * 1.15) for x, z in outline), (0, 1.15), *((-x, z * 1.15) for x, z in outline[::-1])]
    m.slab(points, 0.04, color)
    with m.at(0, -0.005, 0.1):
        m.box(0.035, 0.01, 0.95, stripe)


def snowboard(m, color, stripe):
    """Stands upright on the origin, facing -Y."""
    ends = [(0.085 * math.cos(t), math.sin(t) * 0.085) for t in (math.pi * k / 5 for k in range(6))]
    m.slab([*((x, 0.67 + z) for x, z in ends), *((-x, 0.085 - z) for x, z in ends)], 0.03, color)
    for z in (0.2, 0.5):
        with m.at(0, -0.005, z):
            m.box(0.12, 0.01, 0.06, stripe)


def bike(m):
    """An exercise bike facing -Y, with the spot of its rider."""
    white, dark = "#e9e9ef", "#2c2c34"
    for y in (-0.26, 0.24):
        with m.at(0, y):
            m.box(0.3, 0.06, 0.03, dark)
    with m.at(0, -0.02, 0.03):
        m.box(0.1, 0.5, 0.05, white)
    with m.at(0.05, -0.16, 0.17, lean=-90), m.at(z=-0.05):
        m.cyl(0.13, 0.1, white, sides=18)
        for z in (-0.006, 0.1):
            with m.at(z=z):
                m.cyl(0.06, 0.006, "#d9482f", sides=10)
    with m.at(0, 0.12, 0.05):
        m.cyl(0.03, 0.1, white, sides=8)
        with m.at(z=0.08):
            m.box(0.15, 0.17, 0.04, dark, bevel=0.015)
    m.tube([(0, -0.18, 0.1), (0, -0.28, 0.38)], 0.025, white, sides=6)
    with m.at(0, -0.28, 0.38, tilt=-35):
        m.box(0.16, 0.03, 0.12, dark)
    m.tube([(-0.16, -0.16, 0.36), (-0.1, -0.27, 0.36), (0.1, -0.27, 0.36), (0.16, -0.16, 0.36)], 0.015, dark, sides=5)
    m.spot("ride", 0, 0.1, 0.17)


def build(m):
    f.floor(m, ("#e2c48a",), tile=W)
    f.walls(m, WALL, TRIM, door=(1.7, 0.6, 1.2))
    m.aisle((1.6, 0.9), (0.9, 0.2), (-0.2, 0.0), (-1.2, -0.1), (-1.2, -1.2), (0.8, -1.2))
    m.side_way("bikes", (1.6, -1.2), (2.42, -1.2))
    with m.at(-0.1, -0.25):
        f.rug(m, 2.0, 1.35, "#efd9a6", "#e8cd92")

    # Fitting rooms behind a red curtain, with a sign above.
    with m.at(-2.5, 1.15, turn=65):
        with m.at(0, 0.1):
            f.curtain(m, 1.7, 1.15, ("#a8453a", "#93382f"), folds=10)
        with m.at(0, -0.02, 1.3):
            f.sign(m, "TRY IT ON", 1.6, 0.26, "#e8872e", "#fff2c8", size=0.13)
        with m.at(0, 0.1, 1.15):
            m.box(1.8, 0.1, 0.06, f.WOOD)
        for s in (-1, 1):
            with m.at(s * 0.88, 0.22):
                m.box(0.05, 0.25, 1.2, "#9c8272")
    # Back wall: coats, snowboards, surfboards and a hoop.
    with m.at(-1.5, D / 2):
        f.clothes_rail(m, 1.1, GEAR, h=0.7)
        for i in range(5):
            with m.at(-0.5 + i * 0.22, -0.03, 0.85, lean=12):
                snowboard(m, GEAR[i], "#f4efe6")
    for i, (color, stripe) in enumerate((("#f08aa8", "#ffffff"), ("#f5d83a", "#e8822e"), ("#d9382c", "#f5c32f"))):
        with m.at(-0.35 + i * 0.36, D / 2 - 0.12, 0.05, tilt=-4):
            surfboard(m, color, stripe)
    with m.at(0.0, D / 2, 1.45):
        with m.at(0, -0.03):
            m.box(0.56, 0.06, 0.42, "#f7f7f7", bevel=0.02)
        with m.at(0, -0.065, 0.1):
            m.box(0.24, 0.01, 0.17, "#d9382c")
            with m.at(0, -0.004, 0.025):
                m.box(0.19, 0.01, 0.12, "#f7f7f7")
        with m.at(0, -0.22, 0.04):
            m.ring(0.12, 0.012, "#e8622e")
            for k in range(8):
                a = math.pi * k / 4
                m.tube(
                    [(0.12 * math.cos(a), 0.12 * math.sin(a), 0), (0.07 * math.cos(a + 0.4), 0.07 * math.sin(a + 0.4), -0.16)],
                    0.005,
                    "#ffffff",
                    sides=3,
                )
    m.spot("browse", -1.7, 1.55, turn=180)
    m.spot("browse", -1.15, 1.55, turn=180)
    m.spot("browse", 0.0, 1.5, turn=180)
    with m.at(2.6, D / 2, 1.1):
        f.frame(m, 0.5, 0.65, "#2f78a8", "#5fc0e0", "#f5d83a")

    # Right: till, exercise bikes and a ball.
    with m.at(2.45, 0.55, turn=-90):
        f.counter(m, 1.1, 0.36, "#c9a27a", "#9a6a48", "#ad7c58")
        with m.at(0.25, 0, 0.36):
            f.register(m, "#d8d8e2")
    d.staff(m, 2.85, 0.55, turn=-90)
    m.spot("order", 2.0, 0.72, turn=90)
    m.spot("order", 2.0, 0.3, turn=90)
    for y in (-0.8, -1.6):
        with m.at(2.4, y, turn=-90, scale=0.8):
            bike(m)
    with m.at(2.85, -0.25, 0.13):
        m.ball(0.14, "#c93a78", sides=14)

    # Left front: a tube to sit in.
    with m.at(-2.3, -1.75):
        m.ring(0.26, 0.08, "#d9382c")
    m.spot("sit", -2.3, -1.75, 0.06, turn=35)
    for x, y, color in ((-2.0, 1.7, "#e0643a"), (-2.75, 0.8, "#e0643a"), (2.45, 0.45, "#f2d65a")):
        with m.at(x, y, H):
            f.hanging_lamp(m, 0.22, color)

    # Left: helmets and gloves on a rack, and a loudspeaker above it.
    with m.at(-W / 2, -0.55, turn=90):
        f.shelf(m, 1.2, 1.2, 3, "#c9a27a", GEAR, per_row=5, seed=1)
    with m.at(-W / 2 + 0.12, 0.35, 1.42, turn=70):
        m.box(0.24, 0.24, 0.03, f.METAL)
        with m.at(z=0.03):
            f.speaker(m, 0.36)
    # Back: boots below the coats, an emblem, skis by the door and flags above it all.
    for i in range(6):
        with m.at(-1.98 + i * 0.19, 1.98, turn=8 * (-1) ** i):
            d.boot(m, GEAR[i % 5])
    with m.at(-0.7, D / 2, 1.5, tilt=90):
        m.cyl(0.24, 0.03, "#3a2c22", sides=20)
        with m.at(z=0.03):
            f.star(m, 0.2, "#f0a83c")
    for i in range(3):
        with m.at(0.82 + i * 0.2, 2.0):
            d.skis(m, GEAR[(i * 2 + 1) % 5])
    d.bunting(m, (-3.1, 2.1, 1.88), (-0.2, 2.1, 1.88), GEAR)
    d.bunting(m, (0.4, 2.1, 1.88), (3.1, 2.1, 1.88), GEAR)
    # Right: cups on a shelf and a portrait of the champion.
    with m.at(W / 2, 0.55, 1.2, turn=-90):
        d.wall_shelf(m, 0.9, ("#c9a27a",))
        for x, size in ((-0.28, 0.24), (0, 0.32), (0.28, 0.2)):
            with m.at(x, -0.08, 0.03):
                d.trophy(m, size)
    with m.at(W / 2, -1.2, 1.15, turn=-90):
        d.poster(m, 0.6, 0.75, "#f4e6b0", "penguin", color="#d9482f")
    with m.at(1.7, D / 2, 1.5):
        f.sign(m, "EXIT", 0.44, 0.15, "#1f9a3a", "#eaffea", glow=True)
    # On the floor: weights, a basket of balls, parcels, a kit bag and a mat.
    for i in range(4):
        with m.at(0.35 + i * 0.24, -1.95):
            with m.at(-0.08, 0, 0.06, lean=90):
                m.cyl(0.015, 0.16, f.METAL, sides=5)
            for x in (-0.09, 0.06):
                with m.at(x, 0, 0.06, lean=90):
                    m.cyl(0.06, 0.04, GEAR[i], sides=10)
    with m.at(1.7, -1.9):
        m.lathe([(0.17, 0), (0.22, 0.24), (0.2, 0.24), (0, 0.1)], "#b98350", sides=14)
        for i, color in enumerate(("#f0722e", "#f4f4f4", "#5aa845", "#f5d83a")):
            with m.at(0.09 * math.cos(i * 1.6), 0.09 * math.sin(i * 1.6), 0.24 + 0.02 * i):
                m.ball(0.085, color, sides=10)
    with m.at(-2.95, 0.2):
        d.boxes(m, size=0.24)
    with m.at(0.95, 1.6):
        d.backpack(m, "#3f78c4", "#f0c42f")
    with m.at(1.7, 1.8, 0.004):
        m.box(0.62, 0.32, 0.012, "#6b6aa8")
    with m.at(2.45, 0.25, 0.36):
        d.papers(m)
    for x, y in ((-0.75, -1.8), (0.1, 0.45)):
        with m.at(x, y):
            d.chat(m)
