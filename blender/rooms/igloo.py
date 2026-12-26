"""Home: a dome of snow blocks, cut open at the front, with a fire, a sofa, a bed and a small table."""

import math

import decor as d
import furniture as f
import plants

SCALE = 1.2
"""Penguins were drawn a third larger in igloos."""

SNOW, SHADE, LINE, CUT = "#eaf3ff", "#d6e4f7", "#a9cbf2", "#6db8f5"
RX, RY, RZ = 3.0, 2.15, 2.4
ROWS, BLOCKS = 6, 16
DOOR_TURN = 60


def at(k, j, grow=0.0):
    """A point on the dome: `k` blocks around from the right, `j` rows up, `grow` outside the inner face."""
    a = math.pi * k / BLOCKS
    highest = 14 + 48 * math.sin(a) ** 0.8  # lower toward the front, so the cut edge is one smooth arch
    up = math.radians(highest * j / ROWS)
    r = math.cos(up) + grow
    return RX * r * math.cos(a), RY * r * math.sin(a), RZ * math.sin(up)


def dome(m):
    """Rows of snow blocks in front of a closed shell, with blue ice where the dome is cut open."""
    m.sheet([[at(k, j, 0.03) for k in range(BLOCKS, -1, -1)] for j in range(ROWS + 1)], LINE, material="glow")
    gap = 0.04
    for j in range(ROWS):
        for k in range(BLOCKS + 1):
            start = k - (0.5 if j % 2 else 0)
            k1, k2 = max(start, 0) + gap, min(start + 1, BLOCKS) - gap
            if k2 - k1 > 0.2:
                rings = [[at(k2, j + gap, g), at(k1, j + gap, g), at(k1, j + 1 - gap, g), at(k2, j + 1 - gap, g)] for g in (0.035, 0)]
                m.loft(rings, (SNOW, SHADE, "#e1ecfb")[(k * 2 + j) % 3], material="glow")
    for k in range(BLOCKS):  # along the top
        ends = [(at(e, ROWS, -0.01), at(e, ROWS, 0.11)) for e in (k + 0.03, k + 0.97)]
        m.loft([[(x, y, z + up) for (x, y, z) in (ends[0][0], ends[0][1], ends[1][1], ends[1][0])] for up in (-0.06, 0.07)], CUT)
    for k in (0, BLOCKS):  # down both sides
        for j in range(ROWS):
            low, high = [(at(k, e, -0.01), at(k, e, 0.11)) for e in (j + 0.03, j + 0.97)]
            s = 1 if k == 0 else -1
            ring = [low[0], low[1], high[1], high[0]][::s]
            m.loft([[(x, y + back, z) for x, y, z in ring] for back in (0.04, -0.08)], CUT)


def way_in(m):
    """An arch of snow with a red door standing open. Faces -Y."""
    arch = [(0.27 * math.cos(t), 0.42 + 0.27 * math.sin(t)) for t in (math.pi * k / 8 for k in range(9))]
    m.slab([(-0.27, 0), (0.27, 0), *arch], 0.02, f.OUTSIDE, material="glow")
    for k in range(9):
        t = math.pi * k / 8
        with m.at(0.33 * math.cos(t), 0.05, 0.42 + 0.33 * math.sin(t), lean=90 - math.degrees(t)), m.at(z=-0.06):
            m.box(0.14, 0.24, 0.13, (SNOW, SHADE)[k % 2], bevel=0.0)
    for s in (-1, 1):
        for k in range(3):
            with m.at(s * 0.34, 0.05, k * 0.14):
                m.box(0.14, 0.24, 0.13, (SHADE, SNOW)[k % 2])
    with m.at(-0.27, -0.07, 0, turn=-165), m.at(0.26):
        half = [(0.25 * math.cos(t), 0.42 + 0.25 * math.sin(t)) for t in (math.pi * k / 8 for k in range(9))]
        m.slab([(-0.25, 0), (0.25, 0), *half], 0.05, "#b5472a", back_face=True)
        for x in (-0.12, 0, 0.12):
            with m.at(x, -0.004):
                m.box(0.012, 0.01, 0.6, "#8a3018")


def window(m):
    """A small window with orange curtains. Faces -Y."""
    m.box(0.62, 0.12, 0.5, SHADE)
    with m.at(0, -0.065, 0.06):
        m.box(0.48, 0.02, 0.38, "#9fdcf4", material="glow")
    for s in (-1, 1):
        with m.at(s * 0.2, -0.08, 0.04):
            m.box(0.15, 0.03, 0.42, "#ff9a0a", top=(1.5, 1))
    with m.at(0, -0.06, 0.46):
        m.box(0.7, 0.16, 0.07, SNOW, bevel=0.0)


def build(m):
    with m.at(z=-0.1):
        rim = [(RX * 1.06 * math.cos(a), RY * 1.06 * math.sin(a)) for a in (2 * math.pi * k / 36 for k in range(36))]
        m.loft([[(x, y, z) for x, y in rim] for z in (0, 0.098)], "#c9cbe0")
    # Around the rug, where the party is, to the bed.
    m.aisle((-2.55, 1.5), (-2.1, 1.2), (-1.88, 1.05), (-1.2, 0.75), (-0.92, -0.1), (-0.8, -0.8), (-0.35, -1.06), (0.95, -1.06), (1.3, -0.3))
    m.side_way("sofa", (1.25, 0.12), (0.97, 0.12), (0.55, 0.12), (0.13, 0.12))
    m.side_way("basket", (-1.3, -0.98), (-1.8, -1.0))
    m.side_way("chair", (-1.6, 0.5), (-2.1, 0.05))
    dome(m)
    with m.at(-2.1, 1.21, turn=DOOR_TURN):
        way_in(m)
    with m.at(0.72, 1.82, 0.75, turn=-20):
        window(m)
    with m.at(-0.55, 1.62, 0.8):
        m.cyl(0.07, 1.5, f.METAL, sides=10)

    with m.at(0.15, -0.35):
        f.rug(m, 1.35, 0.85, "#c9504a", "#f1c27a")
    with m.at(-0.55, 1.5):
        f.fireplace(m, stone="#8a94a6", w=0.95, h=0.75)
    with m.at(0.55, 0.55):
        f.sofa(m, 3, "#4b78c9", "television", dark="#35589a")
    # A television on a box, seen from the sofa.
    with m.at(0.5, -1.6, turn=180):
        m.box(0.6, 0.3, 0.16, f.WOOD)
        with m.at(z=0.16):
            f.screen(m, 0.56, 0.36)
    # A bed on the right.
    with m.at(2.0, 0.05, turn=8):
        m.box(0.7, 1.15, 0.14, f.WOOD)
        with m.at(0, -0.05, 0.14):
            m.box(0.66, 1.0, 0.08, "#f4f7fb", bevel=0.05)
        with m.at(0, -0.22, 0.17):
            m.box(0.7, 0.68, 0.09, "#7d5ac0", bevel=0.05)
        with m.at(0, 0.36, 0.24):
            m.ball(0.2, "#ffffff", scale=(1.2, 0.7, 0.4), sides=10)
        with m.at(0, 0.58):
            m.box(0.74, 0.06, 0.48, f.WOOD, bevel=0.02)
        m.spot("sleep", 0, 0.12, 0.2)
    # A table for two on the left, and music by the wall.
    with m.at(-1.75, -0.45):
        f.round_table(m, 0.3, f.WOOD_LIGHT, leg=f.WOOD_DARK)
        m.table(0.3)
        for s in (-1, 1):
            with m.at(s * 0.44, 0, turn=-s * 90):
                f.chair(m, "#e0622e", "eat")
    with m.at(1.35, 1.35, turn=-15):
        f.speaker(m, 0.6)
    with m.at(-2.55, 0.3):
        plants.pot(m, 0.1, "#4f7d78")
        with m.at(z=0.13):
            plants.topiary(m, 0.56, ("#3a7560", "#a0d6b0"))
    # The party is on the rug.
    for x, y in ((-0.38, -0.3), (0.68, -0.3), (-0.1, -0.64), (0.4, -0.64)):
        m.spot("dance", x, y, 0.018)
    lights = [at(k, 5.2, -0.04) for k in (3, 6, 10, 13)]
    f.string_lights(m, lights, ("#f03838", "#35c47a", "#ffd83a", "#4bb8f0"))

    # More of a home: books, a fish in a bowl, lamps, and treasures above the fire.
    with m.at(2.25, 0.95, turn=-58):
        f.shelf(m, 0.65, 0.8, 3, f.WOOD, ("#d94b3a", "#3f78c4", "#e9c22f", "#5aa845", "#f4efe0"), per_row=4)
    with m.at(1.4, 0.65):
        f.round_table(m, 0.17, f.WOOD_LIGHT, leg=f.WOOD_DARK)
        with m.at(z=f.TABLE):
            m.lathe([(0.07, 0), (0.125, 0.07), (0.12, 0.15), (0.085, 0.2), (0.095, 0.215), (0.08, 0.2), (0, 0.17)], "#a9e0f4", sides=14)
            with m.at(0.01, -0.118, 0.1):
                m.ball(0.035, "#f0722e", scale=(1.3, 0.4, 0.8), sides=8)
                m.slab([(-0.03, 0), (-0.08, 0.035), (-0.08, -0.035)], 0.012, "#f0722e")
    with m.at(-0.3, 0.72):
        d.lamp_table(m)
    for x, size in ((-0.85, 0.2), (-0.25, 0.16)):
        with m.at(x, 1.42, 0.81):
            d.trophy(m, size)
    with m.at(-0.55, 1.42, 0.81):
        d.flowers(m, ("#f07ab8", "#f5d83a"), h=0.18)
    # By the door: a mat, boots, a coat stand and skis.
    with m.at(-1.72, 0.92, 0.004, turn=DOOR_TURN):
        m.box(0.5, 0.3, 0.012, "#4b78c9")
    with m.at(-1.35, 1.4):
        m.cyl(0.1, 0.02, f.WOOD_DARK, sides=10)
        m.cyl(0.02, 0.85, f.WOOD, sides=6)
        for k, color in enumerate(("#b8453c", "#3f9a5a")):
            with m.at(0.09 * (-1) ** k, -0.04, 0.8):
                f.garment(m, color, h=0.34)
    for x in (-1.2, -1.07):
        with m.at(x, 1.2):
            d.boot(m, "#8a4a30")
    # On the floor: cushions, a game, books and a basket for a pet.
    for x, y, color in ((-1.47, -1.42, "#e9c22f"), (-0.87, -1.42, "#3f9a5a"), (1.72, -0.98, "#f07ab8")):
        with m.at(x, y):
            d.cushion(m, color)
    for s in (-1, 1):
        m.spot("game", -1.17 + s * 0.3, -1.42, 0.135, turn=-s * 90)
    with m.at(-1.17, -1.42, 0.004, turn=4):
        m.box(0.26, 0.26, 0.025, "#2f6a4a")
        for i in range(6):
            with m.at(-0.09 + 0.09 * (i % 3), -0.06 + 0.12 * (i // 3), 0.025):
                m.cyl(0.02, 0.025, ("#d94b3a", "#f4f4f4")[i % 2], sides=7)
    m.spot("petHome", -2.35, -0.95, 0.09, turn=70)  # in its basket
    m.spot("pet", -2.05, -1.12, turn=-110)
    with m.at(1.3, -1.35):
        d.book_pile(m, ("#3f78c4", "#e9c22f", "#b8453c"))
    with m.at(-2.35, -0.95):
        m.lathe([(0.2, 0), (0.24, 0.1), (0.2, 0.12), (0.16, 0.05), (0, 0.04)], "#b98350", sides=14)
        with m.at(z=0.06):
            m.ball(0.15, "#f4c8dc", scale=(1, 1, 0.35), sides=10)
    for x, y, size in ((2.45, -0.75, 0.34), (1.75, 1.2, 0.24)):
        with m.at(x, y):
            d.fern(m, size, pot="#4b78c9")
    with m.at(-1.75, -0.45, f.TABLE), m.at(0.02, 0.14):
        d.flowers(m, ("#f5d83a", "#f4f4f4"), h=0.16)
    with m.at(0.5, -1.62, 0.02), m.at(0.42, 0):
        d.boxes(m, ("#8a5ac0", "#e0564a", "#e9c22f"), 0.14)
