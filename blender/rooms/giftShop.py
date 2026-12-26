"""A clothes shop with a star stage in the middle, racks on the left and the till on the right."""

import math

import decor as d
import furniture as f
import plants
from furniture import D, H, W

PURPLE, PURPLE_DARK = "#4b3a5c", "#33263f"
BRICK = "#a9604c"
TEAL = ("#2f6474", "#3b7685")
CLOTHES = ("#d9482f", "#e8a32e", "#3f78c4", "#8a3fa0", "#4e9a46", "#c93a78")


def build(m):
    f.floor(m, ("#a8693c", "#94592f", "#b5744a"), tile=0.32, planks=True)
    f.walls(m, PURPLE, PURPLE_DARK, door=(1.35, 0.6, 1.2))
    m.aisle((1.35, 1.0), (1.4, 0.55), (1.45, 0.1), (1.2, -0.85), (-0.9, -0.85), (-1.35, 0.2), (-1.3, 1.2))
    m.side_way("chat", (1.1, 0.55), (0.72, 0.62))
    for name, y in (("mirrora", -0.4), ("mirrorb", -1.1)):  # between the chairs and around to their front
        m.side_way(name, (-1.95, -0.75), (-2.66, -0.75), (-2.68, y))

    # The tiled floor and stage, with pools of light from the spotlights on it.
    for x, y, r, color in (
        (-1.35, 0.05, 0.3, "#4f9a92"),
        (-1.15, 0.95, 0.28, "#6f8a78"),
        (0.62, 1.35, 0.22, "#5a7fb0"),
        (0.55, 0.55, 0.26, "#7d8f6a"),
    ):
        with m.at(x, y, 0.012):
            m.cyl(r, 0.002, color, sides=20)
    with m.at(-0.35, 0.35):
        for s, shade, z in ((1.0, "#264f5d", 0.008), (0.96, TEAL[1], 0.012)):
            corners = [(-1.6, -0.7), (-0.95, -1.35), (0.95, -1.35), (1.6, -0.7), (1.6, 1.8), (-1.6, 1.8)]
            m.loft([[(x * s, y * s, h) for x, y in corners] for h in (0, z)], shade)
        m.cyl(0.62, 0.1, f.METAL_DARK, sides=28)
        with m.at(z=0.1):
            m.cyl(0.58, 0.02, "#8e8e92", sides=28)
            with m.at(z=0.02):
                f.star(m, 0.48, f.GOLD)
        with m.at(0, 1.2):
            m.box(0.75, 1.3, 0.1, "#8e8e92")
        for _ in range(3):  # they take turns on it (src/sim/show.ts)
            m.spot("model", z=0.14)
    with m.at(-0.35, D / 2):
        with m.at(0, -0.03):
            m.box(1.1, 0.06, 1.5, BRICK)
        with m.at(0, -0.06):
            f.bricks(m, 0.9, 1.4, "#c47c66", 9)
        # The way out onto the runway, with a curtain drawn to its sides.
        with m.at(0, -0.075, 0.1):
            m.box(0.62, 0.02, 0.78, "#1d1626")
            for s in (-1, 1):
                for k in range(3):
                    with m.at(s * (0.33 - k * 0.06), -0.025 - 0.01 * (k % 2)):
                        m.cyl(0.035, 0.8, ("#6a3f9a", "#7d4fb0")[k % 2], sides=8)
            with m.at(0, -0.04, 0.8):
                m.box(0.82, 0.05, 0.05, f.GOLD)
    for s in (-1, 1):
        with m.at(-0.35 + s * 0.82, 1.85):
            f.speaker(m, 0.62)
            with m.at(z=0.62):
                f.speaker(m, 0.42)
    for x, color in ((-1.45, "#f07ab8"), (-0.85, "#5fd8d0"), (0.15, "#ff9a2e"), (0.75, "#f5d83a")):
        with m.at(x, 1.9, H - 0.1, tilt=-45):
            m.cyl(0.09, 0.16, f.METAL_DARK, top=0.06, sides=10)
            with m.at(z=-0.01):
                m.cyl(0.075, 0.01, color, sides=10, material="glow")

    for x in (-1.62, 0.88):
        with m.at(x, 1.8):
            m.lathe([(0.1, 0), (0.15, 0.2), (0.12, 0.2), (0, 0.17)], "#a85a45", sides=10)
            with m.at(z=0.15, scale=0.62):
                plants.palm(m, 1.7, seed=round(x))

    # A great golden fish hangs at the upper left, in glasses for films in three dimensions.
    with m.at(-2.3, 0.42, H - 0.32, turn=-25):
        for x in (-0.25, 0.25):
            with m.at(x):
                m.cyl(0.008, 0.6, f.METAL, sides=4)
        m.ball(0.42, "#f2c42e", scale=(1.35, 0.55, 0.82), sides=18)
        with m.at(0.5, 0, 0.06, tilt=90):
            m.loft([[(0, 0, z), (0.34, -0.3, z), (0.22, 0, z), (0.34, 0.26, z)] for z in (-0.03, 0.03)], "#d9a01c")
        with m.at(0.02, 0, 0.3):
            m.slab([(-0.2, 0), (0.24, 0), (0.3, 0.16), (0.05, 0.13)], 0.03, "#d9a01c", back_face=True)
        with m.at(-0.3, -0.22, 0.08):
            m.box(0.44, 0.02, 0.17, "#f7f7f7")
            for x, color in ((-0.11, "#d8322e"), (0.11, "#2f62c8")):
                with m.at(x, -0.012, 0.035):
                    m.box(0.16, 0.012, 0.1, color, material="glow")
        with m.at(-0.34, -0.17, -0.13):
            m.box(0.2, 0.02, 0.02, "#b9820f")

    # Left: clothes on the walls, and a make-up mirror with two chairs.
    with m.at(-2.1, D / 2):
        f.clothes_rail(m, 1.5, CLOTHES)
        with m.at(z=0.65):
            f.clothes_rail(m, 1.5, CLOTHES[2:] + CLOTHES[:2])
    with m.at(-W / 2, 1.15, turn=90):
        f.clothes_rail(m, 1.2, CLOTHES[1:])
    m.spot("browse", -1.9, 1.55, turn=180)
    m.spot("browse", -2.5, 1.5, turn=180)
    with m.at(-W / 2, -0.75, turn=90):
        with m.at(0, -0.2):
            m.box(1.6, 0.4, 0.32, "#2f8f88", bevel=0.05)
        with m.at(0, -0.02, 0.4):
            m.box(1.3, 0.05, 0.75, "#cfe6ea")
            for i in range(6):
                for z in (0.02, 0.72):
                    with m.at(-0.6 + i * 0.24, -0.04, z):
                        m.ball(0.045, "#ffe9a0", sides=8, material="glow")
        for x in (-0.38, 0.38):
            with m.at(x, -0.9, turn=180):
                f.sofa(m, 1, "#9c2f3c", "salon" if x > 0 else "sit", dark="#6f1f2b")

    d.staff(m, -2.24, 0.06, what="style")  # beside the chair, on a box to reach over its arm

    # Front: two round racks.
    for x in (-1.1, 0.35):
        with m.at(x, -1.6):
            f.clothes_rack(m, CLOTHES if x < 0 else CLOTHES[::-1])
    m.spot("browse", -0.4, -1.3, turn=90)
    m.spot("browse", 0.95, -1.35, turn=-60)

    # Right: the till and lit shelves.
    with m.at(2.35, 0.75, turn=-90):
        f.counter(m, 1.2, 0.36, f.WOOD_LIGHT, "#7a4630", "#8f573c")
        with m.at(0.3, 0, f.TABLE + 0.06):
            f.register(m, "#6a5a8a")
    d.staff(m, 2.75, 0.75, turn=-90)
    m.spot("order", 1.9, 0.95, turn=90)
    m.spot("order", 1.9, 0.5, turn=90)
    with m.at(2.45, D / 2):
        f.shelf(m, 1.1, 1.35, 3, "#f1dfb0", ("#d94b3a", "#e9c22f", "#3f9a5a", "#4b78c9", "#e870ad"), per_row=4)
    with m.at(W / 2, -0.7, turn=-90):
        f.shelf(m, 1.2, 1.1, 3, f.WOOD, ("#f1dfb0", "#c93a78", "#3fa3b8", "#e8a32e"), per_row=5, seed=2)
    m.spot("browse", 2.65, -0.7, turn=90)
    # Two poufs beside the star, and room for whoever takes pictures.
    with m.at(0.68, -0.28, turn=-65):
        m.lathe([(0.17, 0), (0.21, 0.05), (0.21, 0.17), (0.16, 0.22), (0, 0.21)], "#6b8f3a", sides=14)
        m.spot("watch", z=0.21)
    with m.at(0.88, 0.2, turn=-85):
        m.box(0.36, 0.36, 0.21, "#5a5638", bevel=0.03)
        m.spot("watch", z=0.21)
    m.spot("photograph", -0.62, -0.5, 0.012, turn=165)
    for x in (2.0, 2.6):
        with m.at(x, -0.25, H):
            f.hanging_lamp(m, 0.15, "#e8a32e")

    # A costume chest, hats on a stand, parcels and seats to try things on.
    with m.at(2.6, -1.65, turn=-20, scale=0.65):
        m.box(0.55, 0.36, 0.26, "#a8323a")
        for x in (-0.2, 0.2):
            with m.at(x):
                m.box(0.05, 0.37, 0.265, f.GOLD)
        with m.at(0, 0.2, 0.26, tilt=-25):
            m.box(0.55, 0.05, 0.3, "#8a2630")
        for i, color in enumerate(CLOTHES):
            with m.at(-0.2 + i * 0.08, 0.02 * (-1) ** i, 0.27):
                m.ball(0.075, color, sides=7)
    with m.at(-2.85, -1.9):
        m.cyl(0.14, 0.03, f.WOOD_DARK, sides=12)
        m.cyl(0.022, 1.0, f.WOOD, sides=6)
        for i, color in enumerate(CLOTHES):
            a = i * 1.05
            with m.at(0.15 * math.cos(a), 0.15 * math.sin(a), 0.55 + 0.4 * (i % 2)):
                d.hat(m, color)
    with m.at(1.75, 1.95, turn=5):
        d.boxes(m, ("#e870ad", "#f1dfb0", "#4b78c9"), 0.22)
    # Bottles and brushes by the mirror, bags and a book on the counter.
    with m.at(-2.98, -0.75, 0.32, turn=90):
        d.bottles(m, 9, ("#e870ad", "#f1dfb0", "#8a3fa0", "#5fd8d0"), h=0.15, gap=0.15)
    with m.at(2.35, 0.45, 0.36):
        d.book_pile(m, ("#3f78c4", "#d9482f"), 2)
    with m.at(2.35, 0.7, 0.36):
        d.flowers(m, ("#f07ab8", "#f4efe0"))
    # Portraits, a pin board of bows, lights along the beams and a mat.
    with m.at(-W / 2, 0.3, 1.4, turn=90):
        d.poster(m, 0.55, 0.65, "#e8a0c8", "penguin", color="#8a3fa0")
    with m.at(W / 2, 0.75, 1.3, turn=-90):
        d.poster(m, 0.6, 0.75, "#5a4a9a", "penguin", color="#3f9a5a")
    with m.at(W / 2, -1.7, 1.25, turn=-90):
        d.poster(m, 0.55, 0.5, "#bfe0ee", "boat")
    with m.at(1.35, 1.75, 0.004):
        m.box(0.6, 0.32, 0.012, "#4a3f6a")
    f.string_lights(m, [(-3.15, 1.9, 1.85), (-3.1, 0.2, 1.8), (-3.1, -1.9, 1.85)], ("#ffe36a", "#ff9ac4", "#9ae0ff"))
    f.string_lights(m, [(3.15, 1.9, 1.85), (3.1, 0.2, 1.8), (3.1, -1.9, 1.85)], ("#ffe36a", "#ff9ac4", "#9ae0ff"))
    with m.at(0.72, 1.0, 0.012):
        d.chat(m)
