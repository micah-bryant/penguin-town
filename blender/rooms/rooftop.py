"""The hotel's roof, in the open air: a pool shaped like a fluffy pet, soft sofas, a bar and music."""

import itertools
import math

import decor as d
import furniture as f
import plants
from furniture import D, W

SAND, CREAM, PLANKS = "#d6c684", "#ebe3d0", ("#c08a4c", "#ab763c", "#cc9a5c")
STONE, STONE_LIGHT, STONE_DARK = "#d9733a", "#ec9256", "#a8502a"
GREEN, GREEN_DARK, GREEN_LIGHT = "#8fa845", "#5c7028", "#a9c060"
GLASS, WATER, WATER_LIGHT = "#5fd4cc", "#22c8ee", "#8fe8fa"
PURPLE, PURPLE_DARK, WOOD = "#46489c", "#2f3070", "#c9803c"
POOL = (0.85, 0.5)


def pool_edge(grow):
    """An egg lying on its side, with the pet's tufts of hair at the back and the right."""
    points = []
    first, last, tufts = math.radians(-62), math.radians(108), 7
    for k in range(96):
        a = math.tau * k / 96
        turned = (a + math.pi / 2) % math.tau - math.pi / 2
        along = (turned - first) / (last - first)
        tuft = 0.0
        if 0 < along < 1:
            share = along * tufts % 1
            tuft = 0.21 * math.sin(math.pi * share**1.3) ** 0.7
        points.append(((1.0 + grow + tuft) * math.cos(a), (0.6 + grow + tuft * 0.8) * math.sin(a)))
    return points


def pool(m):
    for grow, z, color in ((0.1, 0.05, "#f4f0fa"), (0.03, 0.052, "#8a86a8"), (0.0, 0.054, WATER)):
        edge = pool_edge(grow)
        m.loft([[(x, y, h) for x, y in edge] for h in (0, z)], color)
    with m.at(0.1, 0.0, 0.056):  # a star on the bottom
        for k in range(4):
            with m.at(turn=k * 90):
                m.sheet(
                    [[(-0.07, 0.17, 0), (0.07, 0.17, 0)], [(-0.005, 0.42 if k % 2 else 0.5, 0), (0.005, 0.42 if k % 2 else 0.5, 0)]],
                    WATER_LIGHT,
                )
        ring = [[(r * math.cos(a), r * math.sin(a), 0) for a in (math.tau * k / 20 for k in range(21))] for r in (0.21, 0.16)]
        m.sheet(ring, WATER_LIGHT)
    for x, y in ((-0.55, -0.3), (-0.45, 0.32), (0.75, 0.2)):  # ripples
        with m.at(x, y, 0.057):
            f.flat(m, 0.26, 0.018, "#c8f6ff")
    for x in (-0.42, -0.2):  # rails to climb out
        m.tube([(x, -0.72, 0.04), (x, -0.7, 0.24), (x, -0.55, 0.26), (x, -0.48, 0.05)], 0.022, "#c8ccd8", sides=6)
    with m.at(-0.92, 0.35, 0.05, turn=-28):  # something to float on
        m.box(0.5, 0.3, 0.06, "#7ad8b8", bevel=0.02)
        with m.at(0.02, 0, 0.06):
            m.box(0.34, 0.27, 0.025, "#8a3a70", bevel=0.01)


def stones(m, w, h, seed=0):
    """A wall of big orange stones facing -Y."""
    with m.at(0, 0.06):
        m.box(w, 0.14, h, STONE_DARK)
    rows = round(h / 0.22)
    for j in range(rows):
        x, k = -w / 2, 0
        while x < w / 2 - 0.05:
            wide = min(w / 2 - x, 0.22 + 0.16 * ((j * 7 + k * 5 + seed) % 4) / 3)
            with m.at(x + wide / 2, -0.015, j * h / rows + 0.01):
                m.box(wide - 0.025, 0.06, h / rows - 0.025, (STONE, STONE_LIGHT, "#b85a30")[(j * 2 + k + seed) % 3])
            x += wide
            k += 1


def lounger(m):
    """A purple sofa for dozing, with a headboard that says so."""
    with m.at(0, 0.24, 0.1):
        arch = [(0.42 * math.cos(a), 0.5 + 0.22 * math.sin(a)) for a in (math.pi * k / 8 for k in range(9))]
        m.slab([(-0.42, 0), (0.42, 0), *arch], 0.06, "#7fc0a8", back_face=True)
        for x, z, size in ((-0.1, 0.58, 0.14), (0.07, 0.52, 0.11), (0.2, 0.47, 0.085)):
            with m.at(x, -0.008, z):
                m.text("Z", size, "#2f5f58", depth=0.008)
    f.sofa(m, 2, PURPLE, "sleep", dark=PURPLE_DARK, wood=PURPLE_DARK)


def drink(m):
    m.cyl(0.032, 0.1, "#f08ad0", top=0.038, sides=8)
    with m.at(z=0.1):
        m.cyl(0.04, 0.012, "#f8f4fc", sides=8)


def side_table(m):
    m.box(0.24, 0.3, 0.2, "#5f8a98")
    with m.at(z=0.2):
        m.box(0.28, 0.34, 0.04, WOOD)
        with m.at(0, 0, 0.04):
            drink(m)


def booth(m):
    """A round table under see-through glass, inside a green bench that is open toward -Y."""
    for k in range(9):
        a = math.radians(-32 + k * 30.5)
        with m.at(0.66 * math.cos(a), 0.6 * math.sin(a), turn=math.degrees(a) - 90):
            m.box(0.37, 0.16, 0.36, GREEN, bevel=0.03)
            with m.at(0, -0.14):
                m.box(0.3, 0.2, f.SEAT, GREEN_DARK)
                with m.at(z=f.SEAT - 0.01):
                    m.box(0.3, 0.22, 0.03, GREEN_LIGHT)
    for _ in f.around(m, 0.46, (95, 265)):
        m.spot("drink", z=f.SEAT + 0.02)
    m.cyl(0.3, f.TABLE - 0.03, "#a8a0a8", sides=20)
    with m.at(z=f.TABLE - 0.03):
        m.cyl(0.33, 0.03, "#f4f0ec", sides=20)
        with m.at(z=0.03):
            for x, y in ((-0.17, -0.08), (0.17, -0.02)):
                with m.at(x, y):
                    m.cyl(0.1, 0.008, "#ffffff", sides=12)
                    m.cyl(0.07, 0.011, "#d9d6e4", sides=12)
            for x, y in ((0.02, -0.2), (0.06, 0.17)):
                with m.at(x, y):
                    drink(m)
        m.cyl(0.018, 0.78, "#e8ecf4", sides=6)
    with m.at(z=0.92):
        m.lathe(
            [(0.42, 0), (0.34, 0.08), (0.17, 0.15), (0, 0.17)],
            "#0fa8a6",
            sides=14,
            smooth=False,
            material="glass",
        )
        m.ring(0.42, 0.014, "#1f8f90")
        for k in range(7):
            with m.at(turn=k * 360 / 7), m.at(0.27, 0, 0.1, lean=28):
                m.box(0.15, 0.028, 0.012, "#0d7f80")


def decks(m):
    """Two turntables between loudspeakers, played from +Y."""
    with m.at(z=0.0):
        m.box(1.0, 0.36, 0.24, "#5f8a98", bevel=0.02)
        with m.at(z=0.24):
            m.box(1.04, 0.4, 0.05, "#4a4458")
            for s in (-1, 1):
                with m.at(s * 0.3, 0, 0.05):
                    m.cyl(0.15, 0.015, "#1c1c24", sides=18)
                    m.cyl(0.05, 0.02, "#e08ad0", sides=10)
            for k in range(6):
                with m.at(-0.08 + (k % 3) * 0.08, -0.06 + (k // 3) * 0.1, 0.05):
                    m.cyl(0.025, 0.03, "#f0722e", sides=7)
    for s in (-1, 1):
        with m.at(s * 0.72, 0.02, turn=-s * 15):
            f.speaker(m, 0.46)
    with m.at(0, 0.38):
        m.box(0.4, 0.26, 0.12, WOOD)
        m.spot("play", z=0.12)


def fountain(m):
    m.box(0.72, 0.4, 0.2, "#8a8890", bevel=0.02)
    with m.at(0, 0, 0.2):
        m.box(0.6, 0.3, 0.01, GLASS)
        with m.at(0, 0.02, 0.18):
            m.ball(0.19, "#9a98a2", scale=(1.05, 0.95, 0.9), sides=10)
            for lean in (-50, -22, 8, 38):
                with m.at(lean=lean), m.at(z=0.13):
                    m.cyl(0.05, 0.15, "#9a98a2", top=0.004, sides=5)
            for s in (-1, 1):
                with m.at(s * 0.06, -0.165, 0.04):
                    m.ball(0.04, "#c4c2cc", scale=(1, 0.5, 1.2), sides=6)


def build(m):
    # The floor: sand at the left, cream around the pool, and boards in front.
    with m.at(z=-0.1):
        m.box(W, D, 0.098, SAND)
    cream = [(-0.9, 0.3), (-0.55, -0.3), (0.3, -0.62), (1.6, -0.6), (2.3, -0.2), (3.2, -0.1), (3.2, 2.2), (-0.75, 2.2)]
    m.loft([[(x, y, z) for x, y in cream] for z in (-0.001, 0.004)], CREAM)
    for k in range(11):
        with m.at(-0.95 + k * 0.28, -1.5, 0.003):
            f.flat(m, 0.265, 1.35, PLANKS[k * 5 % 3])
    with m.at(0, 0, -0.45):  # the front of the building
        m.box(W + 0.02, D + 0.02, 0.35, "#6f6a94")
    for k in range(9):
        with m.at(-2.9 + k * 0.725, -D / 2 - 0.012, -0.34):
            m.box(0.36, 0.02, 0.17, "#ffe98c", material="glow")
    m.aisle((-2.95, 0.2), (-2.35, 0.2), (-1.0, 0.0), (-0.45, -0.55), (1.55, -0.6), (2.2, -0.1), (2.2, 1.15), (1.1, 1.38))
    m.side_way("bar", (-1.1, -0.35), (-1.12, -0.8), (-1.5, -1.0))

    # The way in at the left, in a stone wall under a round roof.
    with m.at(-W / 2 + 0.02, 0.45, turn=90):
        with m.at(0.75):
            stones(m, 1.95, 1.5)
        with m.at(-0.68):
            stones(m, 0.5, 1.5, 2)
    with m.at(-1.0, D / 2 - 0.12):  # the pillar at the end of the roof
        stones(m, 0.44, 1.56, 1)
    with m.at(-W / 2 + 0.2, 0.2, turn=66):
        d.golden_lift(m)
    roof = [math.radians(a) for a in range(-88, 1, 8)]

    def along_roof(r, z):
        return [(-3.2 + r * 0.95 * math.cos(a), 2.25 + r * 0.75 * math.sin(a), z) for a in roof]

    # A wide round roof over the corner, with lights in it and a bright band below.
    m.sheet([along_roof(2.5, 1.72), along_roof(1.78, 1.76)], "#5a4c58")
    m.sheet([along_roof(2.5, 1.56), along_roof(2.5, 1.72)], "#6b5c68")
    m.sheet([along_roof(2.46, 1.46), along_roof(2.46, 1.56)], "#d4fbfa", material="glow")
    m.tube(along_roof(1.78, 1.72), 0.05, "#4a3e48", sides=5)
    for k in (2, 5, 8):
        x, y, _ = along_roof(2.16, 0)[k]
        with m.at(x, y, 1.74):
            m.cyl(0.1, 0.012, "#4a3e48", sides=12)
            m.cyl(0.07, 0.018, "#eafffb", sides=12, material="glow")
            m.lamp(z=-0.12, color="#eafff4", strength=0.6, reach=1.7)
    with m.at(-3.15, 0.75):
        m.box(0.18, 0.18, 1.6, STONE)
    with m.at(-1.6, 0.98, 1.02):  # to the food
        for x in (-0.07, 0.07):
            m.tube([(x, 0.03, 0.28), (x, 0.03, 0.56)], 0.024, "#5a4c58", sides=5)
        m.slab(
            [(0, -0.18), (0.24, 0.06), (0.16, 0.06), (0.16, 0.3), (-0.16, 0.3), (-0.16, 0.06), (-0.24, 0.06)],
            0.05,
            "#8a3a70",
            back_face=True,
        )
        with m.at(0, -0.02, 0.1):
            m.cyl(0.08, 0.06, "#bfe4f8", top=0.1, sides=10)
    for x, y in ((-W / 2 + 0.12, 1.45), (-W / 2 + 0.12, -0.23), (-1.0, 2.0)):  # lamps shaped like bowls
        with m.at(x, y, 1.0):
            m.lathe([(0.03, 0), (0.15, 0.14), (0, 0.12)], "#4a4458", sides=10)

    # Green benches on two levels, in front of a hedge.
    with m.at(-1.85, 1.72):
        m.box(1.9, 0.62, 0.2, "#5f7f88")
        with m.at(z=0.2):
            m.box(1.96, 0.68, 0.035, WOOD)
    for y, z, kind in ((1.72, 0.235, "sit"), (1.2, 0, "sit")):
        for k in range(4):
            with m.at(-2.5 + k * 0.43, y, z):
                m.box(0.41, 0.28, 0.09, "#5f7f88")
                with m.at(z=0.085):
                    m.box(0.41, 0.3, 0.055, (GREEN, GREEN_LIGHT)[k % 2], bevel=0.02)
                if k % 2 == (z > 0):
                    m.spot(kind, 0, -0.02, 0.14)
    with m.at(-1.85, 1.39, 0.2):
        m.box(1.9, 0.03, 0.14, GLASS)
    for k in range(4):
        with m.at(-2.5 + k * 0.43, 1.92, 0.23):
            m.box(0.34, 0.05, 0.42 if k % 2 else 0.56, "#dca850", bevel=0.015)
            with m.at(0, -0.03, 0.24):
                m.box(0.16, 0.02, 0.1 if k % 2 else 0.2, "#8a5f2a")
    line = [(-2.86 + 0.52 * k, 0.03 * (-1) ** k, 0.7 + 0.13 * math.sin(k * 2.3)) for k in range(12)]
    with m.at(0.0, 2.32):
        hedge = [((x, y, h * 0.33 - 0.18), (0.74, 0.3, h)) for x, y, h in line]
        plants.clumps(m, hedge, ("#3a9478", "#c4f6c6"), seed=1, leaf=0.075)

    # The pool, with sofas behind it.
    with m.at(*POOL):
        pool(m)
        for x, y, turn in ((-0.2, 0.22, 20), (0.5, -0.12, -70), (-0.5, -0.12, 60), (0.45, 0.28, 10)):
            m.spot("swim", x, y, -0.1, turn=turn)
    m.side_way("sofa", (0.76, 1.5), (0.34, 1.5))
    for x in (0.55, 1.75):
        with m.at(x, 1.88):
            lounger(m)
    for x in (-0.07, 1.15, 2.35):
        with m.at(x, 1.92):
            side_table(m)
    with m.at(2.82, 1.35):
        m.box(0.44, 0.34, 0.24, "#5f8a98")
        with m.at(z=0.24):
            m.box(0.48, 0.38, 0.05, WOOD)
            for k in range(4):
                with m.at(0, 0, 0.05 + k * 0.05, turn=k * 5 - 8):
                    m.box(0.3, 0.22, 0.045, "#5c2a4c", bevel=0.015)
    with m.at(-0.5, 0.0, turn=-35):  # a low tiled wall with a towel
        m.box(0.46, 0.14, 0.26, "#6fc8b8")
        for k in range(8):
            with m.at(-0.17 + (k % 4) * 0.115, -0.072, 0.03 + (k // 4) * 0.12):
                m.box(0.1, 0.008, 0.1, "#8fe0d0")
        with m.at(-0.06, 0, 0.1):
            m.box(0.2, 0.17, 0.175, "#6f2f58")

    # Glass along the edges, with the sky and treetops beyond.
    for points in ([(0.1, 2.16), (1.6, 2.16), (3.14, 2.16)], [(3.14, 2.16), (3.14, 0.9), (3.14, -0.3), (3.14, -2.1)]):
        for (x1, y1), (x2, y2) in itertools.pairwise(points):
            with m.at((x1 + x2) / 2, (y1 + y2) / 2, turn=math.degrees(math.atan2(y2 - y1, x2 - x1))):
                length = math.hypot(x2 - x1, y2 - y1)
                m.box(length, 0.1, 0.16, "#9a8ab4")
                with m.at(z=0.16):
                    m.box(length - 0.04, 0.03, 0.22, "#1fb8b4", material="glass")
    for x, y, z, size in ((-0.2, 3.2, 1.1, 0.5), (2.4, 3.1, 1.4, 0.4)):
        for dx, dz, r in ((-0.8, 0, 0.6), (0, 0.15, 1.0), (0.85, -0.05, 0.7)):
            with m.at(x + dx * size, y, z + dz * size):
                m.ball(size * r, "#ffffff", scale=(1.15, 0.7, 0.65), sides=10)
    for k, color in enumerate(("#e0382c", "#f0922e", "#ffe23f", "#4fc43a", "#3f78e0", "#8a4ad0")):  # the end of a rainbow
        with m.at(2.18 + k * 0.045, 3.12, 0.72):
            m.box(0.045, 0.02, 0.62, color, material="glow")

    # The big copper pot that keeps the food warm, on a striped base.
    with m.at(2.72, 0.45):
        m.cyl(0.42, 0.07, "#2f2c34", sides=24)
        for k in range(12):
            a = math.tau * k / 12
            with m.at(0.425 * math.cos(a), 0.425 * math.sin(a), turn=math.degrees(a) + 90):
                m.box(0.12, 0.02, 0.07, "#f2cf2e")
        with m.at(z=0.07):
            m.lathe(
                [
                    (0.26, 0),
                    (0.33, 0.12),
                    (0.31, 0.24),
                    (0.17, 0.38),
                    (0.15, 0.46),
                    (0.21, 0.48),
                    (0.22, 0.58),
                    (0.15, 0.58),
                    (0.13, 0.46),
                    (0, 0.46),
                ],
                "#7f7a84",
                sides=16,
            )
            with m.at(0, -0.33, 0.2):  # a medal, and clamps at the sides
                m.box(0.17, 0.03, 0.19, "#e0762b", bevel=0.01)
                with m.at(0, -0.02, 0.1, tilt=90):
                    f.star(m, 0.07, f.GOLD)
            for s in (-1, 1):
                with m.at(s * 0.34, 0, 0):
                    m.box(0.09, 0.14, 0.26, "#5a565e", top=(0.6, 0.8))
            with m.at(z=0.42):
                for k, color in enumerate(("#e0382c", "#f0c22e", "#4fae4a")):
                    with m.at(z=k * 0.025):
                        m.lathe([(0.14, 0), (0.185, 0), (0.185, 0.025), (0.14, 0.025)], color, sides=16)
            for z, color in ((0.1, "#4fae4a"), (0.15, "#f0c22e"), (0.2, "#e0622e")):
                with m.at(z=z):
                    m.lathe([(0.28, 0), (0.345, 0), (0.345, 0.045), (0.28, 0.045)], color, sides=16)

    # The bar on the left, facing the pool.
    with m.at(-2.42, -1.15, turn=90):
        for k in range(5):
            a = math.radians(-50 + k * 25)
            with m.at(0.62 * math.sin(a), 0.3 - 0.4 * math.cos(a), turn=math.degrees(a) * 0.8):
                f.counter(m, 0.32, 0.3, WOOD, "#5f8a98", h=0.36)
        with m.at(-0.1, -0.1, 0.36, turn=180):
            f.screen(m, 0.28, 0.2)
        with m.at(0.2, -0.06, 0.36):
            f.register(m)
        with m.at(0.46, 0.06, 0.36):
            m.lathe([(0.04, 0), (0.1, 0.07), (0, 0.05)], "#3a3640", sides=10)
            with m.at(z=0.02):
                f.fruit(m, 0.12)
        with m.at(-0.44, 0.06, 0.36):
            for x in (0, 0.09):
                with m.at(x):
                    drink(m)
        d.staff(m, 0, 0.36)
        for x in (-0.25, 0.25):
            m.spot("order", x, -0.5, turn=180)
    for x in (-2.75, 2.8):  # stone pets in front, spouting water
        with m.at(x, -1.98):
            fountain(m)
    with m.at(0.22, -2.12):
        m.box(3.7, 0.14, 0.34, "#7a78d4")
        for k in (-1.82, -0.22, 0.22, 1.82):
            with m.at(k, 0.05):
                m.box(0.2, 0.2, 0.38, "#8f8de4", bevel=0.02)
    for i, x in enumerate((-0.6, 1.05)):
        with m.at(x, -1.42, turn=180):
            booth(m)
        for side, s in (("left", -1), ("right", 1)):  # in by its opening, and to either side of the table
            m.side_way(f"{side}{'ab'[i]}", (x, -0.95), (x + s * 0.31, -1.06))
    with m.at(2.45, -1.15, turn=-28):
        decks(m)
    with m.at(2.78, -0.32, turn=90):  # between the pot and the music
        d.chat(m)
    with m.at(-1.6, -0.55):
        d.chat(m)
