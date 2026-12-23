"""A bright round play floor, a hutch for the pets on the left and a till on the right. The pets themselves are alive in
the game: this marks where they live, and the round that some of them race through the tube along the back wall."""

import math

import decor as d
import furniture as f
from furniture import D, W

TEAL, TEAL_DARK = "#7fd6c2", "#4fae9c"
WALL, SKIRTING, DOOR = "#5b9fcf", "#d9944a", "#f5e08a"
RED, GREY, GREY_DARK = "#cf3328", "#9a9ca6", "#5d5f69"
FLOOR = "#f3e2a0"
TOYS = ("#e8d23a", "#e870ad", "#3f78c4", "#e8822e", "#8a5ac0")


def ice_corner(m):
    """A snowy recess with icicles, where a glass bowl stands."""
    with m.at(0.95, D / 2):
        with m.at(0, -0.03, 0.12):
            m.box(0.74, 0.06, 1.06, "#2f6fa8")
        with m.at(0, -0.14):
            m.box(0.8, 0.28, 0.16, "#e8f3fb")
            with m.at(z=0.16):
                m.snow(0.78, 0.28, 0.05, drip=0.03, seed=4)
        for k in range(6):
            with m.at(-0.31 + 0.125 * k, -0.08, 1.2, tilt=180):
                m.cyl(0.05, 0.16 + 0.1 * (k % 3 == 0) + 0.06 * (k % 2), "#cfeefb", top=0.004, sides=5)
        with m.at(0, -0.08, 1.16):
            m.box(0.82, 0.16, 0.08, "#f4f9ff")
        with m.at(0, -0.14, 0.2):
            m.lathe(
                [(0.07, 0), (0.15, 0.08), (0.16, 0.17), (0.1, 0.25), (0.12, 0.27)],
                "#d3ecf4",
                sides=12,
                open_ends=(False, True),
                material="glass",
            )


def cannon_booth(m):
    """A green booth with a red cannon that points up."""
    with m.at(1.86, D / 2):
        with m.at(0, -0.02):
            m.box(0.84, 0.04, 1.34, "#7a2420")
        for s in (-1, 1):
            with m.at(s * 0.43, -0.2):
                m.box(0.08, 0.44, 1.34, "#3f8f5a")
        with m.at(0, -0.2, 1.3):
            m.box(0.94, 0.46, 0.1, "#3f8f5a")
        for k in range(8):
            with m.at(-0.37 + 0.105 * k, -0.47):
                m.box(0.1, 0.12, 0.02, ("#f0c828", "#2c2c30")[k % 2])
        with m.at(0, -0.26):
            m.lathe([(0.27, 0), (0.29, 0.05), (0.24, 0.13)], RED, sides=14, open_ends=(True, True))
            with m.at(0, 0, 0.1, tilt=-10):
                m.lathe([(0.2, 0), (0.24, 0.1), (0.22, 0.24), (0.17, 0.3)], GREY, sides=14, open_ends=(True, True))
                m.lathe([(0.185, 0.27), (0.215, 0.3), (0.215, 0.4), (0.175, 0.44)], RED, sides=14, open_ends=(True, True))
                m.lathe([(0.16, 0.42), (0.14, 0.62)], GREY, sides=14, open_ends=(True, True))
                m.lathe([(0.15, 0.6), (0.2, 0.62), (0.2, 0.72), (0.14, 0.72), (0.13, 0.5), (0, 0.5)], GREY_DARK, sides=14)


def build(m):
    f.floor(m, (FLOOR,), tile=W)
    f.walls(m, WALL, SKIRTING, door=(0.0, 0.85, 1.2))
    m.aisle((0, 1.1), (1.1, 0.75), (1.28, 0.1), (1.35, -0.4), (0.7, -1.35), (-0.7, -1.35), (-1.35, -0.4), (-1.1, 0.75), (0, 1.1))
    m.side_way("hutch", (-1.1, 0.75), (-1.7, 1.0), (-2.1, 1.0), (-2.45, 1.0))
    m.side_way("counter", (1.28, 0.1), (2.72, 0.2), (2.75, 0.6))
    # The two leaves of the front door, standing open.
    for s in (-1, 1):
        with m.at(s * 0.44, D / 2 - 0.02, turn=s * 68), m.at(-s * 0.2):
            m.door(0.4, 1.18, DOOR, DOOR, pane="#8fd0ea", glass=(0.26, 0.62), handle=f.METAL)
    # See-through tubes for the pets to run through, along the wall and down to the floor.
    tube = [
        (-2.98, 1.98, 0.1),
        (-2.98, 1.98, 1.36),
        (-2.77, 1.98, 1.58),
        (-0.8, 1.98, 1.58),
        (0, 1.98, 1.66),
        (0.8, 1.98, 1.58),
        (2.75, 1.98, 1.58),
        (2.96, 1.98, 1.36),
        (2.96, 1.98, 0.1),
    ]
    m.tube(tube, 0.19, "#a5ece2", sides=10, material="glass")
    for x in (-2.6, -1.7, -0.9, 0.9, 1.7, 2.5):
        with m.at(x - 0.03, 1.98, 1.58, lean=90):
            m.lathe([(0.185, 0), (0.215, 0), (0.215, 0.06), (0.185, 0.06)], TEAL_DARK, sides=10, open_ends=(True, True))
    # The round of the pets that race: up the tube on the left, along and down it, and back behind the play floor.
    for spot in (
        (-2.98, 1.85, 0.02), (-2.98, 1.98, 1.2), (-2.77, 1.98, 1.42), (0, 1.98, 1.5), (2.75, 1.98, 1.42), (2.96, 1.98, 1.2),
        (2.96, 1.85, 0.02), (2.3, 1.66, 0.02), (-2.2, 1.6, 0.02),
    ):  # fmt: skip
        m.spot("petRound", *spot)
    for x, y, turn in ((-2.95, 1.42, 40), (-2.7, 1.12, 20)):
        m.spot("petRacer", x, y, turn=turn)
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
    for x, y, turn in ((-0.05, -0.3, 30), (-0.5, 0.0, -60), (0.5, -0.6, 120)):
        m.spot("petFloor", x, y, 0.02, turn=turn)
    m.spot("pet", 0.4, -0.95, 0.02, turn=150)
    m.spot("pet", -0.85, 0.1, 0.02, turn=100)
    m.spot("pet", 0.95, -0.5, 0.02, turn=-70)
    m.spot("pet", 0.2, 0.15, 0.02, turn=0)
    m.spot("fetch", -0.88, -0.55, 0.02, turn=90)

    # Left: a little house for the pets, open in front, with a bed on its floor and a ledge under the sign.
    with m.at(-2.08, D / 2):
        with m.at(0, -0.35):
            m.box(1.36, 0.7, 0.1, f.WOOD_LIGHT)
            with m.at(0, -0.02, 0.1):
                f.rug(m, 0.52, 0.27, "#7f9a5a")
        with m.at(0, -0.02, 0.1):
            m.box(1.3, 0.04, 1.05, "#8a6a4a")
            with m.at(0.33, -0.025, 0.55):
                m.box(0.4, 0.02, 0.34, "#bfe4f4")
        for s in (-1, 1):
            with m.at(s * 0.66, -0.3):
                m.box(0.07, 0.56, 1.14, f.WOOD)
            with m.at(s * 0.37, -0.3, 1.16, lean=s * 22):
                m.box(0.84, 0.68, 0.05, f.WOOD)
        with m.at(-0.34, -0.28, 0.1):
            m.lathe([(0.2, 0), (0.22, 0.05), (0.22, 0.12), (0.18, 0.13), (0.17, 0.05), (0, 0.04)], RED, sides=14)
        with m.at(0, -0.66, 1.04):
            m.box(1.46, 0.2, 0.05, f.WOOD)
        with m.at(0, -0.6, 1.38):
            f.sign(m, "ADOPT A PET", 1.15, 0.2, "#f5e04a", "#3a2a1a", size=0.1)
        for x, y, z, turn in (
            (-0.4, -0.3, 0.15, 25), (-0.26, -0.24, 0.15, -10), (0.02, -0.18, 0.1, 5), (0.5, -0.2, 0.1, -30),
            (-0.5, -0.66, 1.09, 10), (0.12, -0.66, 1.09, -5), (0.52, -0.66, 1.09, -20),
        ):  # fmt: skip
            m.spot("petHome", x, y, z, turn=turn)
        # Those in front can come out, and are for sale.
        for x, y, turn in ((0.24, -0.4, -25), (-0.02, -0.55, 15), (0.46, -0.56, -15)):
            m.spot("petForSale", x, y, 0.1, turn=turn)
    m.spot("browse", -2.45, 1.3, turn=180)
    m.spot("browse", -1.7, 1.3, turn=180)
    # Where the keeper brushes a pet: in front of the hutch, on the rims of two beds, and on the play floor.
    for x, y, z, turn in ((-2.1, 1.56, 0.1, 0), (2.43, -0.85, 0.19, -147), (-1.624, -1.282, 0.19, 162), (-0.35, -0.55, 0.02, -37)):
        m.spot("petCare", x, y, z, turn=turn)
    for x, y, r, color in ((-2.66, -0.15, 0.42, "#b86ad0"), (2.66, -1.2, 0.46, "#4b68c9"), (-1.75, -1.68, 0.46, "#f07ab8")):
        with m.at(x, y):
            m.lathe([(r * 0.9, 0), (r, 0.07), (r, 0.19), (r * 0.82, 0.2), (r * 0.77, 0.07), (0, 0.06)], color, sides=18)

    # Right: the till, food sacks and a little house.
    with m.at(2.35, 0.95, turn=-90):
        f.counter(m, 1.1, 0.36, "#fff2c8", "#3f9a8a", "#5fb8a6")
        with m.at(0.25, 0, 0.36):
            f.register(m, "#e8822e")
    d.staff(m, 2.75, 0.95, turn=-90)
    m.spot("order", 1.9, 1.2, turn=90)
    m.spot("order", 1.9, 0.66, turn=90)
    ice_corner(m)
    cannon_booth(m)
    for y in (-0.2, -0.55):
        with m.at(2.85, y):
            f.sack(m, 0.2, ("#d94b3a", "#3f78c4")[y < -0.3], "#ffffff")
    with m.at(1.7, -1.78, scale=1.25):
        m.box(0.6, 0.5, 0.36, "#e8822e")
        with m.at(z=0.36):
            m.gable(0.6, 0.6, 0.2, "#f4b23c", thick=0.04, over=0.06)
        with m.at(0, -0.255, 0):
            m.slab([(-0.13, 0), (0.13, 0), (0.13, 0.18), (0.08, 0.26), (-0.08, 0.26), (-0.13, 0.18)], 0.02, "#4a2c1c")
    f.string_lights(
        m, [(-3.1, 1.92, 1.95), (-1.2, 1.9, 2.0), (1.2, 1.9, 2.0), (3.1, 1.92, 1.95)], ("#ffe36a", "#ff9ac4", "#9ae0ff", "#b8f08a")
    )

    # A leafy wall with flowers, balloons, flags and pictures.
    with m.at(-1.02, D / 2 - 0.02):
        m.box(0.62, 0.06, 1.4, "#6fae45")
        for i in range(12):
            with m.at(-0.22 + 0.15 * (i % 4), -0.05, 0.2 + 0.45 * (i // 4) + 0.08 * (i % 2)):
                m.ball(0.06, ("#f5d83a", "#ffffff", "#f07ab8")[i % 3], scale=(1, 0.4, 1), sides=8)
    for x, y, color, h in (
        (-0.75, 1.9, "#f07ab8", 1.3),
        (2.5, 2.0, "#8a5ac0", 1.25),
    ):
        with m.at(x, y):
            d.balloon(m, color, h)
    for y, kind, color in ((-1.45, "penguin", "#e870ad"), (0.35, "hills", "")):
        with m.at(-W / 2, y, 1.15, turn=90):
            d.poster(m, 0.6, 0.6, "#fff2c8" if color else "#bfe8f4", kind, color=color)
    with m.at(W / 2, 1.2, 1.2, turn=-90):
        d.poster(m, 0.6, 0.5, "#dff4e0", "fish", color="#e8822e")
    # Things to play with: an easel, blocks, a sandpit and balls.
    with m.at(-2.85, 0.6, turn=60):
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
    for i, color in enumerate(TOYS):
        with m.at(-2.5 + 0.15 * (i % 3) + 0.05 * (i // 3), -0.95, 0.12 * (i // 3), turn=i * 13):
            m.box(0.11, 0.11, 0.11, color, bevel=0.008)
    with m.at(0.5, -1.95, turn=4):
        m.box(0.8, 0.36, 0.1, f.WOOD_LIGHT)
        with m.at(z=0.1):
            m.box(0.7, 0.27, 0.012, "#f0d698")
        with m.at(0.18, 0, 0.1):
            m.lathe([(0.09, 0), (0.06, 0.12), (0, 0.12)], "#e4c47e", sides=8)
        with m.at(-0.2, 0, 0.1):
            d.bucket(m, "#e0564a", 0.06)
    with m.at(-2.8, -0.9, 0.12):
        m.ball(0.12, "#e04438", sides=12)
    # Bowls of food, more places for pets, and flowers.
    for x, y in ((-0.3, -1.98), (-1.1, 1.18)):
        with m.at(x, y):
            m.lathe([(0.15, 0), (0.18, 0.08), (0.15, 0.08), (0, 0.06)], "#e0564a", sides=12)
            with m.at(z=0.06):
                m.ball(0.12, "#a8703f", scale=(1, 1, 0.4), sides=8)
    for x, y, turn in ((2.66, -1.2, -50), (-1.75, -1.68, 5)):
        m.spot("petHome", x, y, 0.06, turn=turn)
    # Cushions to sit on with a pet.
    for x, y, turn, color in ((-1.85, 0.2, 70, "#8a5ac0"), (1.95, -0.28, -80, "#3f78c4"), (-0.95, -1.74, 20, "#e8822e")):
        with m.at(x, y):
            m.lathe([(0.2, 0), (0.25, 0.05), (0.21, 0.11), (0, 0.12)], color, sides=14)
        m.spot("cuddle", x, y, 0.12, turn=turn)
    with m.at(2.35, 1.38, 0.36):
        d.flowers(m, ("#f5d83a", "#f07ab8"))
    for x, y in ((2.9, -1.8),):
        with m.at(x, y):
            d.fern(m, 0.32, pot="#e8822e")
    with m.at(1.3, 1.36):
        d.chat(m)
