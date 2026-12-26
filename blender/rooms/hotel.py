"""A grand lobby: reception and coat check at the back, a fountain with a pet, a small cafe, and beds for pets."""

import math

import decor as d
import furniture as f
import plants
from furniture import D, H, W

from models import pet

WALL, WALL_DARK = "#7d9148", "#525f2c"
GREEN, GREEN_LIGHT = "#6d8a34", "#8aa548"
WOOD = "#9a5a30"
PURPLE = "#8a62b4"
CYPRESS = {"w": 0.31, "h": 0.98, "up": 0.12}
"""The trees by the columns: how wide and high they are, and how high they stand in their pots."""
RAINBOW = ("#7fc8f0", "#5fe0c8", "#7fe06a", "#ffe24a", "#ff9a2e", "#f0452e")
"""From the bottom of the pet in the fountain to its hair."""


def carving(m, size, color=WOOD):
    """A pet's head, carved or cast, facing -Y."""
    m.ball(size, color, scale=(1.1, 0.7, 0.9), sides=10)
    for k in range(5):
        with m.at((k - 2) * size * 0.42, 0, size * 0.55, lean=(k - 2) * 24):
            m.cyl(size * 0.24, size * 0.75, color, top=0.002, sides=5)
    for s in (-1, 1):
        with m.at(s * size * 0.32, -size * 0.66, size * 0.12):
            m.ball(size * 0.2, "#4a2c18", scale=(1, 0.5, 1.3), sides=6)


def rainbow_pet(m):
    """Large, in the colors of the rainbow, and spouting water."""

    def color(face):
        height = sum(v.co.z for v in face.verts) / len(face.verts)
        return RAINBOW[min(5, max(0, int((height - 0.02) / 0.034)))]

    pet.body(m, color, "body", behind=False)
    pet.eyes(m)
    pet.mouth(m, 0.03, 0.062, 0.01)


def build(m):
    f.floor(m, ("#d8c67c",), tile=W)
    f.walls(m, WALL, WALL_DARK, door=(0.0, 0.8, 1.35))
    # A ring round the fountain, also before the sofa.
    m.aisle(
        (0, 1.25),
        (-1.2, 0.72),
        (-1.3, -0.35),
        (-1.2, -0.9),
        (-0.95, -1.3),
        (-0.42, -1.33),
        (0, -1.33),
        (0.42, -1.33),
        (0.95, -1.3),
        (1.3, -0.35),
        (1.2, 0.72),
        (0, 1.25),
    )
    # Along the reception, to the lift, to the coats, between the tables of the cafe, and to the sofa.
    m.side_way("desk", (-1.55, 0.62), (-2.3, 0.64))
    m.side_way("lift", (-1.6, 0.38), (-2.05, 0.38))
    m.side_way("coats", (1.68, 0.76), (2.1, 0.71))
    m.side_way("cafe", (-1.45, -0.95), (-1.54, -1.13), (-2.2, -0.93), (-2.42, -0.85), (-2.45, -0.4))
    m.side_way("sofaa", (-0.86, -1.55), (-0.86, -2.05), (-0.42, -2.07), (0, -2.07))  # around its ends to the front
    m.side_way("sofab", (0.86, -1.55), (0.86, -2.05), (0.42, -2.07))
    f.rug(m, 1.65, 1.5, GREEN, GREEN_LIGHT, sides=36)
    with m.at(0, 1.7, 0.002):
        m.box(0.8, 1.0, 0.016, GREEN)

    # The entrance: golden doors standing open, under a pointed gable.
    for size, y, color in ((1.0, -0.05, "#7a4a2c"), (0.8, -0.065, "#d9a514")):
        with m.at(0, D / 2 + y, 1.35):
            m.slab([(-0.56 * size, 0), (0.56 * size, 0), (0.56 * size, 0.08), (0, 0.46 * size), (-0.56 * size, 0.08)], 0.04, color)
    for s in (-1, 1):
        with m.at(s * 0.4, D / 2 + 0.1, turn=90 - s * 20), m.at(0.18):
            m.box(0.36, 0.04, 1.3, "#d9a514")
            with m.at(0, 0, 0.25):
                m.box(0.22, 0.06, 0.9, "#7cc8e8", material="glow")

    # Columns, a chandelier and the two signs.
    for s in (-1, 1):
        with m.at(s * 0.72, 1.95):
            f.column(m, 0.14, H - 0.05, "#b5713c", f.WOOD_DARK)
        with m.at(s * 1.15, 2.0):
            plants.pot(m, 0.1, "#6b4246")
            with m.at(z=0.12):
                plants.cypress(m, CYPRESS["w"], CYPRESS["h"], ("#225041", "#6fb088"), seed=s)
    with m.at(0, 1.5, H - 0.15):
        for r, z in ((0.3, 0), (0.2, -0.1)):
            with m.at(z=z + 0.04):
                m.ring(r, 0.012, f.GOLD)
            for a in (0, math.pi / 2):
                x, y = r * math.cos(a), r * math.sin(a)
                m.tube([(-x, -y, z + 0.04), (x, y, z + 0.04)], 0.012, f.GOLD, sides=4)
            for k in range(8):
                with m.at(r * math.cos(k * math.pi / 4), r * math.sin(k * math.pi / 4), z):
                    m.ball(0.045, "#fdf6d0", sides=7, material="glow")
        m.cyl(0.02, 0.3, f.GOLD, sides=6)
        m.lamp(z=-0.1, color="#ffe0a8", strength=0.9, reach=1.7)
    for x, text, kind in ((-2.1, "RECEPTION", "#c9b23a"), (2.1, "COATS", "#c9b23a")):
        with m.at(x, D / 2, 1.5):
            f.sign(m, text, 1.35, 0.3, "#6a6a3a", kind, border=f.GOLD)
            with m.at(0, -0.06, 0.22):
                carving(m, 0.075)
        for s in (-1, 1):
            with m.at(x + s * 0.8, D / 2 - 0.1, 1.5):
                m.ball(0.07, "#fff0a8", sides=10, material="glow")
                m.lamp(strength=0.8)
        with m.at(x, 1.35):
            f.counter(m, 1.3, 0.4, WOOD, "#5c8a96", "#79a9b4")
        d.staff(m, x, 1.78, 0.08)
    with m.at(-2.35, 1.35, 0.36):
        f.books(m, 0.2, ("#8a5ac0", "#b8453c"), h=0.1)
    with m.at(-1.8, 1.4, 0.36, turn=180):
        f.screen(m)
    with m.at(2.1, D / 2):
        f.clothes_rail(m, 1.2, ("#3f5f8a", "#b8453c", "#d9a83a", "#4e7a46"), h=1.0)
    m.spot("order", -2.3, 0.95, turn=180)
    m.spot("order", -1.85, 0.95, turn=180)
    m.spot("order", 2.1, 0.95, turn=180)
    # The lift, with golden doors.
    with m.at(-W / 2, 0.6, turn=90):
        m.box(1.15, 0.08, 1.45, f.GOLD)
        for s in (-1, 1):
            with m.at(s * 0.245, -0.045, 0.04):
                m.box(0.46, 0.02, 1.28, "#e3bf55")
        with m.at(0, -0.06, 0.82):
            carving(m, 0.17, "#f0d070")
        with m.at(0, -0.35):
            m.box(1.0, 0.5, 0.008, "#4a4a52")
        for to, z in (("spa", 0.25), ("rooftop", 1.5)):
            m.way_to(to, 0, -0.1, z)

    # The fountain: a pool with a pet in it, spouting water.
    with m.at(0, 0.05):
        m.lathe([(0.78, 0), (0.8, 0.2), (0.86, 0.24), (0.7, 0.24), (0.68, 0.14), (0, 0.14)], WOOD, sides=28, smooth=False)
        with m.at(z=0.15):
            m.cyl(0.69, 0.02, "#5fc6e8", sides=28)
        m.lathe([(0.3, 0), (0.26, 0.24), (0.31, 0.3), (0, 0.3)], "#a8b4b8", sides=16)
        with m.at(0, 0.02, 0.3, scale=2.5):
            rainbow_pet(m)
        m.tube(
            [(0.06, -0.27, 0.45), (0.2, -0.42, 0.51), (0.32, -0.49, 0.39), (0.36, -0.51, 0.16)], 0.035, "#7fd4f4", sides=6, material="glow"
        )
        # A board with notices before it, between two carved heads.
        with m.at(0, -0.83):
            m.box(0.72, 0.05, 0.34, f.WOOD_DARK)
            with m.at(0, -0.03, 0.05):
                m.box(0.64, 0.012, 0.24, "#c9a45a")
                for k in range(4):
                    with m.at(-0.23 + k * 0.15, -0.01, 0.03, lean=(-5, 4, -2, 6)[k]):
                        m.box(0.11, 0.006, 0.17, f.PAPER)
            with m.at(0, -0.01, 0.4):
                carving(m, 0.07)
        for s in (-1, 1):
            with m.at(s * 0.57, -0.57, 0.31):
                carving(m, 0.075)
    with m.at(0, -1.75):
        f.sofa(m, 3, "#4f86a8", "sit", wood=WOOD, dark="#3a6a88")

    for s in (-1, 1):
        with m.at(s * 1.2, -1.95):
            bed = [((-0.1, 0, 0.1), (0.29, 0.27, 0.28)), ((0.11, 0.03, 0.09), (0.27, 0.25, 0.24))]
            plants.clumps(m, bed, ("#2a5546", "#78b096"), seed=round(s) + 4, leaf=0.04)

    # Cafe on blue tiles, front left.
    with m.at(-2.2, -1.1):
        m.box(1.9, 1.9, 0.01, "#bcd8ea")
        for i in range(4):
            for j in range(4):
                if (i + j) % 2:
                    with m.at(-0.71 + i * 0.475, -0.71 + j * 0.475, 0.01):
                        m.box(0.475, 0.475, 0.004, "#7fa9c8")
        for x, y in ((0.2, 0.52), (0.35, -0.55)):
            with m.at(x, y):
                f.round_table(m, 0.26, "#e8a64a", leg=f.METAL_DARK)
                for _ in f.around(m, 0.38, (90, 200)):
                    f.chair(m, "#e0622e", "drink")
        with m.at(-0.72, 0.1, turn=90):
            f.counter(m, 1.5, 0.3, WOOD, "#6a3c22")
            with m.at(-0.45, 0, 0.36):
                f.fruit(m, 0.28)
            with m.at(0.3, 0, 0.36):
                d.bottles(m, 4, ("#f0722e", "#5aa845", "#f07ab8"))

    # Where pets sleep, front right.
    with m.at(2.25, -1.05, 0.001):
        f.rug(m, 0.85, 1.12, "#6a7196")
    # Each lies near the edge, where it can be petted without coming out.
    for x, y, pet_x, pet_y in ((2.4, -0.5, -0.3, -0.058), (2.15, -1.65, -0.265, 0.115)):
        with m.at(x, y):
            m.lathe([(0.42, 0), (0.46, 0.1), (0.43, 0.16), (0.385, 0.15), (0.36, 0.11), (0, 0.11)], PURPLE, sides=24)
            with m.at(z=0.105):
                m.cyl(0.36, 0.01, "#b79ad8", sides=24)
            with m.at(0.1, 0.22, 0.17):
                m.ball(0.14, "#f4ecff", scale=(1.3, 0.8, 0.5), sides=10)
            m.spot("petHome", pet_x, pet_y, 0.115, turn=-60)
    m.spot("pet", 1.88, -0.6, turn=100)
    m.spot("pet", 1.66, -1.44, turn=67)
    # Low curved railings set off the cafe and the beds.
    for s, y in ((-1, -0.02), (1, 0.12)):
        points = [(s * 3.05, y + 0.06, 0), (s * 2.6, y + 0.08, 0), (s * 2.15, y + 0.04, 0), (s * 1.8, y - 0.08, 0), (s * 1.6, y - 0.28, 0)]
        f.rail(m, points, "#b5692e", h=0.26, r=0.025)
        f.rail(m, [(s * 1.45, -1.7, 0), (s * 1.5, -1.95, 0), (s * 1.65, -2.12, 0)], "#b5692e", h=0.26, r=0.025)
    # The front of the hotel's pet shop.
    with m.at(W / 2, 1.0, turn=-90):
        m.box(1.15, 0.1, 1.15, "#8f949c")
        with m.at(0.25, -0.05):
            m.door(0.4, 0.85, "#6b5a2a", "#f2c83e", pane="#bfe8f0")
        with m.at(-0.27, -0.06, 0.3):
            m.window(0.42, 0.5, "#6d727c", pane="#bfe8f0", bars=(0, 0))
        with m.at(0, -0.05, 1.2):
            m.awning(1.2, 0.34, 0.22, ("#e0762b", "#4e9a3c"), 8)

    # The bellhop with a golden trolley between the door and the lift, and more luggage.
    m.spot("bellhop", -1.06, 1.3, turn=-40)
    m.spot("lift", -2.3, 0.38, turn=-90)
    for x, y, turn, color in ((1.22, 1.16, -15, "#8a5ac0"), (1.33, 1.0, 20, "#b8453c")):
        with m.at(x, y, turn=turn):
            d.suitcase(m, color, 0.28, 0.2)
    # Keys behind reception, and a bell, papers and flowers on the counters.
    with m.at(-2.65, D / 2, 1.0):
        f.frame(m, 0.6, 0.42, f.WOOD_DARK, "#8a6a3a")
        for i in range(10):
            with m.at(-0.2 + 0.1 * (i % 5), -0.05, 0.08 - 0.16 * (i // 5)):
                m.ball(0.022, f.GOLD, sides=6)
    for x in (-2.1, 1.75):
        with m.at(x, 1.25, 0.36):
            m.lathe([(0.05, 0), (0.045, 0.025), (0, 0.05)], f.GOLD, sides=10)
    for x, color in ((-1.55, "#f07ab8"), (2.6, "#f5d83a")):
        with m.at(x, 1.35, 0.36):
            d.flowers(m, (color, "#f4f4f4"), pot="#5c8a96")
    with m.at(2.15, 1.35, 0.36):
        d.papers(m)
    # Cafe: drinks on the tables, crates of fruit and a menu.
    for x, y in ((-2.0, -0.58), (-1.85, -1.65)):
        for dx, dy, color in ((-0.08, -0.12, "#8a5ac0"), (0.1, 0.1, "#5aa845")):
            with m.at(x + dx, y + dy, f.TABLE):
                m.lathe([(0.025, 0), (0.035, 0.1), (0, 0.11)], color, sides=8)
    for x, seed in ((-2.95, 0), (-2.6, 3)):
        with m.at(x, -2.02):
            f.crate(m, 0.32)
            with m.at(z=0.19):
                f.fruit(m, 0.28, seed=seed)
    with m.at(-2.92, -1.5, 0.36):
        d.pineapple(m, 0.24)
    with m.at(-W / 2, -1.0, 1.15, turn=90):
        f.board(m, 0.8, 0.6, "#2f4a3f", "#f4e6b0", rows=5)
    # Pictures, lamps and plants all around.
    with m.at(-W / 2, -1.8, 1.2, turn=90):
        d.poster(m, 0.5, 0.6, "#e8d8a0", "penguin", color="#b8453c")
    with m.at(W / 2, -0.35, 1.2, turn=-90):
        d.poster(m, 0.85, 0.6, "#bfe0ee", "boat")
    with m.at(W / 2, -1.5, 1.2, turn=-90):
        d.poster(m, 0.65, 0.6, "#d8c8ec", "hills")
    for s, y in ((-1, -0.3), (1, -0.95), (1, 1.85), (-1, 1.5)):
        with m.at(s * W / 2, y, 1.25, turn=-s * 90):
            d.wall_lamp(m)
    with m.at(2.98, -1.95):
        d.lamp_table(m, WOOD)
    with m.at(2.95, -1.0, 0.012):
        d.cushion(m, "#d9a83a", 0.15)
    for x, y in ((-2.95, 1.95), (2.95, 1.95)):
        with m.at(x, y):
            d.fern(m, 0.4, "#3f7a45", pot=f.GOLD)
    with m.at(1.86, 0.39):
        d.chat(m)
