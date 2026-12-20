"""A bright round play floor with fluffy pets, their hutch on the left and a till on the right."""

import math

import decor as d
import furniture as f
from furniture import D, W
from models.pet import fluffball

TEAL, TEAL_DARK = "#7fd6c2", "#4fae9c"
FLOOR = "#f3e2a0"
TOYS = ("#e8d23a", "#e870ad", "#3f78c4", "#e8822e", "#8a5ac0")


PETS = ("#3f8fe0", "#f07ab8", "#5aa845", "#8a5ac0", "#f5d030", "#d9382c", "#3a3a46", "#f4f4f4", "#f08a2e", "#8a5a34")


def build(m):
    f.floor(m, (FLOOR,), tile=W)
    f.walls(m, TEAL, TEAL_DARK, door=(0.0, 0.85, 1.2))
    m.aisle((0, 1.1), (1.1, 0.75), (1.35, -0.4), (0.7, -1.35), (-0.7, -1.35), (-1.35, -0.4), (-1.1, 0.75))
    for s in (-1, 1):
        with m.at(s * 0.56, D / 2 - 0.06):
            m.box(0.2, 0.12, 1.3, "#f5e08a")
    # See-through tubes for the pets to run through, along the wall and down to the floor.
    tube = [
        (-3.05, 2.06, 1.62),
        (-0.8, 2.06, 1.62),
        (0, 2.06, 1.7),
        (0.8, 2.06, 1.62),
        (2.85, 2.06, 1.62),
        (3.04, 2.06, 1.4),
        (3.04, 2.06, 0.1),
    ]
    m.tube(tube, 0.1, "#a5ece2", sides=10)
    for x in (-2.6, -1.7, -0.9, 0.9, 1.7, 2.6):
        with m.at(x - 0.03, 2.06, 1.62, lean=90):
            m.cyl(0.118, 0.06, TEAL_DARK, sides=10)
    with m.at(0, -0.3, -0.009):
        f.rug(m, 1.55, 1.2, "#7fd0a8", sides=32)
    # Doors to other places in the side walls.
    with m.at(W / 2, -0.9, turn=-90):
        m.door(0.6, 1.1, "#f5e08a", "#f2c83e", pane="#bfe8f0", glass=(0.5, 0.3), handle=f.METAL)
    with m.at(-W / 2, 0.75, turn=90):
        m.door(0.6, 1.1, "#f5e08a", TEAL_DARK, pane="#bfe8f0", glass=(0.5, 0.3), handle=f.METAL)

    # The play floor: a ring of yellow tiles around a blue pond with a fish on it.
    with m.at(0, -0.3):
        n = 20
        for k in range(n):
            a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 0.92) / n
            corners = [(r * math.cos(t) * 1.15, r * math.sin(t) * 0.85) for r, t in ((0.95, a), (1.22, a), (1.22, b), (0.95, b))]
            m.loft([[(x, y, z) for x, y in corners] for z in (0, 0.02)], ("#e9b63c", "#f4cf62")[k % 2])
        f.rug(m, 1.06, 0.78, "#9adcf5", "#cfe88a")
        with m.at(-0.05, z=0.016, scale=1.35):
            m.ball(0.3, "#4f9fd8", scale=(1.2, 0.7, 0.03), sides=18)
            m.loft([[(0.22, -0.05, z), (0.5, -0.18, z), (0.43, 0, z), (0.5, 0.18, z), (0.22, 0.05, z)] for z in (0, 0.01)], "#4f9fd8")
    for x, y, turn, color in (
        (-0.05, -0.3, 30, PETS[0]),
        (-0.45, 0.0, -60, PETS[4]),
        (0.5, -0.65, 120, PETS[5]),
        (-0.35, -0.75, -20, PETS[2]),
    ):
        with m.at(x, y, 0.02, turn=turn):
            fluffball(m, color)
    m.spot("pet", 0.4, -0.95, 0.02, turn=150)
    m.spot("pet", -0.85, 0.1, 0.02, turn=100)
    m.spot("pet", 0.95, -0.5, 0.02, turn=-70)
    m.spot("pet", 0.2, 0.15, 0.02, turn=0)

    # Left: a hutch with three shelves of pets, and a sign.
    with m.at(-2.45, D / 2):
        for x in (-0.6, 0.6):
            with m.at(x, -0.2):
                m.box(0.08, 0.4, 1.2, f.WOOD)
        for j, z in enumerate((0.1, 0.5, 0.9)):
            with m.at(0, -0.2, z - 0.04):
                m.box(1.2, 0.42, 0.05, f.WOOD_LIGHT)
            for i in range(3):
                with m.at(-0.38 + i * 0.38, -0.22, z, turn=(i - 1) * 20):
                    fluffball(m, PETS[(i * 3 + j) % 10])
        for s in (-1, 1):
            with m.at(s * 0.34, -0.24, 1.32, lean=s * 24):
                m.box(0.78, 0.6, 0.05, f.WOOD)
        with m.at(0, -0.56, 1.5):
            f.sign(m, "ADOPT A PET", 1.15, 0.2, "#f5e04a", "#3a2a1a", size=0.1)
    m.spot("browse", -2.6, 1.4, turn=180)
    m.spot("browse", -2.1, 1.4, turn=180)
    for x, y, r, color in ((-2.5, -0.1, 0.26, "#b86ad0"), (2.5, -1.3, 0.3, "#4b68c9"), (-1.9, -1.7, 0.3, "#f07ab8")):
        with m.at(x, y):
            m.lathe([(r * 0.9, 0), (r, 0.05), (r, 0.13), (r * 0.8, 0.14), (r * 0.75, 0.06), (0, 0.05)], color, sides=18)
    with m.at(-2.5, -0.1, 0.05, turn=70):
        fluffball(m, PETS[6])
    with m.at(-2.65, -1.0, 0.12):
        m.ball(0.13, "#e04438", sides=12)

    # Right: the till, food sacks and a little house.
    with m.at(2.35, 0.95, turn=-90):
        f.counter(m, 1.1, 0.36, "#fff2c8", "#3f9a8a", "#5fb8a6")
        with m.at(0.25, 0, 0.36):
            f.register(m, "#e8822e")
    d.staff(m, 2.75, 0.95, turn=-90)
    m.spot("order", 1.9, 1.12, turn=90)
    m.spot("order", 1.9, 0.7, turn=90)
    with m.at(1.75, D / 2):
        f.shelf(m, 1.3, 1.1, 3, "#f7f0d8", TOYS, per_row=6)
    for y in (0.05, -0.35):
        with m.at(2.85, y):
            f.sack(m, 0.2, ("#d94b3a", "#3f78c4")[y < 0], "#ffffff")
    with m.at(1.75, -1.75):
        m.box(0.6, 0.5, 0.36, "#e8822e")
        with m.at(z=0.36):
            m.gable(0.6, 0.6, 0.2, "#f4b23c", thick=0.04, over=0.06)
        with m.at(0, -0.255, 0):
            m.slab([(-0.13, 0), (0.13, 0), (0.13, 0.18), (0.08, 0.26), (-0.08, 0.26), (-0.13, 0.18)], 0.02, "#4a2c1c")
    f.string_lights(
        m, [(-3.1, 1.92, 1.95), (-1.2, 1.9, 2.0), (1.2, 1.9, 2.0), (3.1, 1.92, 1.95)], ("#ffe36a", "#ff9ac4", "#9ae0ff", "#b8f08a")
    )

    # A leafy wall with flowers, balloons, flags and pictures.
    with m.at(-1.28, D / 2 - 0.02):
        m.box(0.62, 0.06, 1.4, "#6fae45")
        for i in range(12):
            with m.at(-0.22 + 0.15 * (i % 4), -0.05, 0.2 + 0.45 * (i // 4) + 0.08 * (i % 2)):
                m.ball(0.06, ("#f5d83a", "#ffffff", "#f07ab8")[i % 3], scale=(1, 0.4, 1), sides=8)
    for x, y, color, h in (
        (-1.75, 1.75, "#f5d83a", 1.15),
        (-0.75, 1.9, "#f07ab8", 1.3),
        (0.8, 1.9, "#e0564a", 1.2),
        (2.95, 1.75, "#8a5ac0", 1.25),
        (2.75, 1.85, "#5fc0e0", 1.05),
    ):
        with m.at(x, y):
            d.balloon(m, color, h)
    for y, kind, color in ((-1.45, "penguin", "#e870ad"), (0.35, "hills", "")):
        with m.at(-W / 2, y, 1.15, turn=90):
            d.poster(m, 0.6, 0.6, "#fff2c8" if color else "#bfe8f4", kind, color=color)
    with m.at(W / 2, 1.2, 1.2, turn=-90):
        d.poster(m, 0.6, 0.5, "#dff4e0", "fish", color="#e8822e")
    # Things to play with: an easel, a ring tower, blocks, a sandpit and balls.
    with m.at(-2.85, 0.75, turn=50):
        for x in (-0.18, 0.18):
            m.tube([(x, -0.08, 0), (x * 0.3, 0, 0.75)], 0.014, f.WOOD, sides=5)
        m.tube([(0, 0.2, 0), (0, 0, 0.75)], 0.014, f.WOOD, sides=5)
        with m.at(0, -0.07, 0.48, tilt=-8):
            m.box(0.5, 0.03, 0.02, f.WOOD)
            with m.at(0, 0, 0.02):
                m.box(0.46, 0.025, 0.36, "#ffffff")
                for x, z, color in ((-0.1, 0.2, "#f07ab8"), (0.08, 0.14, "#3f9fd8"), (0.05, 0.27, "#f5d83a")):
                    with m.at(x, -0.015, z):
                        m.ball(0.06, color, scale=(1, 0.1, 1), sides=9)
    with m.at(2.85, 1.85):
        for i in range(5):
            with m.at(z=0.05 + i * 0.1):
                m.ring(0.2 - 0.015 * i, 0.055, ("#e0564a", "#f4f4f4")[i % 2])
    for i, color in enumerate(TOYS):
        with m.at(-1.75 + 0.15 * (i % 3) + 0.05 * (i // 3), 0.85, 0.12 * (i // 3), turn=i * 13):
            m.box(0.11, 0.11, 0.11, color, bevel=0.008)
    with m.at(0.55, -1.95, turn=4):
        m.box(0.8, 0.36, 0.1, f.WOOD_LIGHT)
        with m.at(z=0.1):
            m.box(0.7, 0.27, 0.012, "#f0d698")
        with m.at(0.18, 0, 0.1):
            m.lathe([(0.09, 0), (0.06, 0.12), (0, 0.12)], "#e4c47e", sides=8)
        with m.at(-0.2, 0, 0.1):
            d.bucket(m, "#e0564a", 0.06)
    for x, y, color in ((1.7, 0.25, "#f07ab8"), (-0.9, -2.0, "#3fb8c8"), (-2.9, -0.55, "#f5d83a")):
        with m.at(x, y, 0.09):
            m.ball(0.09, color, sides=10)
    # Bowls of food, more pets and flowers.
    for x, y in ((-2.0, -0.45), (-1.25, -1.95), (2.2, -0.9), (1.35, 1.9)):
        with m.at(x, y):
            m.lathe([(0.1, 0), (0.12, 0.06), (0.1, 0.06), (0, 0.045)], "#e0564a", sides=12)
            with m.at(z=0.045):
                m.ball(0.08, "#a8703f", scale=(1, 1, 0.4), sides=8)
    for x, y, turn, color in (
        (-2.15, -0.75, 40, PETS[8]),
        (2.5, -1.28, -30, PETS[3]),
        (1.45, 1.65, -20, PETS[1]),
        (-1.9, -1.68, 10, PETS[7]),
    ):
        with m.at(x, y, 0.05, turn=turn):
            fluffball(m, color)
    with m.at(2.35, 0.6, 0.36):
        d.flowers(m, ("#f5d83a", "#f07ab8"))
    for x, y in ((2.9, -1.8), (-2.85, 1.3)):
        with m.at(x, y):
            d.fern(m, 0.32, pot="#e8822e")
    with m.at(1.35, 1.3):
        d.chat(m)
