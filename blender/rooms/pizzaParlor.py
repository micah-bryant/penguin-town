"""Checkered floor, an oven line and curved counter on the left, round tables, booths in front and a stage."""

import math

import decor as d
import furniture as f
from furniture import D, W

GREEN, GREEN_DARK = "#bcd8d6", "#7f9e95"
WALL, WALL_DARK = "#e08a4a", "#8f4a35"
BRICK, BRICK_LIGHT = "#b06a56", "#d99a82"
ORANGE, RED, RED_DARK = "#ee8a2c", "#b3322f", "#6d1a1e"
DOOR = 0.15


def oven(m, w=1.1):
    """Brick oven with a glowing mouth, facing -Y."""
    m.box(w, 0.6, 0.72, BRICK)
    with m.at(z=0.72):
        m.box(w + 0.08, 0.68, 0.06, "#8a3f35")
    with m.at(0, -0.305, 0.2):
        arch = [(0.26 * math.cos(t), 0.02 + 0.28 * math.sin(t)) for t in (math.pi * k / 10 for k in range(11))]
        m.slab([(-0.26, 0), (0.26, 0), *arch[:-1]], 0.02, "#ffb13a", material="glow")
        m.lamp(0, -0.06, 0.13, "#ff9a3e", strength=1, reach=1.3)
        for k in range(9):
            t = math.pi * (k + 0.5) / 9
            with m.at(0.31 * math.cos(t), -0.02, 0.02 + 0.33 * math.sin(t), lean=90 - math.degrees(t)):
                m.box(0.1, 0.07, 0.09, BRICK_LIGHT)
    f.bricks(m, w, 0.2, BRICK_LIGHT, 5)


def boiler(m):
    """The big red sauce tank."""
    m.lathe([(0.04, 0), (0.06, 0.14), (0.24, 0.28), (0.27, 0.4), (0.27, 0.95), (0.2, 1.05), (0, 1.08)], "#d8392c", sides=20)
    with m.at(z=0.4):
        m.lathe([(0.28, 0), (0.285, 0.12), (0.27, 0.13)], "#8f4a35", sides=20)
    with m.at(0, -0.27, 0.74):
        m.lathe([(0.03, -0.12), (0.09, -0.04), (0.05, 0.08), (0, 0.18)], "#f7b52c", sides=10, squash=0.3)


def piano(m):
    dark = "#4b4450"
    m.box(0.85, 0.3, 0.62, dark)
    with m.at(0, 0, 0.62):
        m.box(0.92, 0.36, 0.04, "#6a5f6c")
    with m.at(0, -0.2, 0.24):
        m.box(0.85, 0.2, 0.06, dark)
        with m.at(0, -0.02, 0.06):
            m.box(0.76, 0.13, 0.012, "#f7f4ea")
            for i in range(10):
                if i % 7 not in (2, 6):
                    with m.at(-0.33 + i * 0.073, 0.02, 0.012):
                        m.box(0.03, 0.08, 0.012, "#1c1a20")


def build(m):
    f.floor(m, (GREEN, GREEN_DARK), tile=0.55)
    windows = [f.Window("back", DOOR + s * 1.0, 0.3, 0.42, 0.85, bars=(0, 1)) for s in (-1, 1)]
    f.walls(m, WALL, WALL_DARK, door=(DOOR, 0.9, 1.15), step=0.08, windows=tuple(windows))
    m.aisle((-0.75, 1.1), (-0.95, 0.1), (-0.95, -0.85), (0.1, -0.95), (0.6, -0.85), (1.75, -0.85), (2.35, -0.95))
    m.side_way("booth", (-1.72, -1.05))
    # To the chairs of the round tables past their backs, between those who chat, and to the stage.
    m.side_way("tablea", (-0.08, 0.9))
    m.side_way("tableb", (0.68, -0.5))
    m.side_way("tablec", (1.66, 0.03), (1.62, 0.41))
    m.side_way("chat", (0.9, 1.5))
    m.side_way("stage", (2.32, -0.12), (2.42, 0.25, 0.1))

    # Entrance: steel columns with red rings, and two wooden steps.
    for s in (-1, 1):
        with m.at(DOOR + s * 0.62, 2.08):
            m.cyl(0.1, 1.3, f.METAL, sides=16)
            for z in (1.02, 1.12, 1.22):
                with m.at(z=z):
                    m.cyl(0.115, 0.035, "#e03030", sides=16, material="glow")
    with m.at(DOOR, 2.0):
        m.box(1.5, 0.4, 0.05, f.WOOD_LIGHT)
    with m.at(DOOR, 2.1):
        m.box(1.5, 0.2, 0.1, f.WOOD)

    # Kitchen: red floor, ovens, tank and swing doors.
    with m.at(-2.6, 0.2):
        m.box(1.4, 3.9, 0.012, "#a8584a")
    with m.at(-2.85, 0.35, turn=90):
        oven(m)
    with m.at(-2.95, 0.9, 0.78):
        boiler(m)
    with m.at(-2.95, -0.75, turn=90):
        f.counter(m, 0.9, 0.5, f.METAL, "#c79a3a", "#e2bb4e")
        with m.at(-0.28, 0, 0.36):
            f.pizza(m)
        with m.at(0.15, 0, 0.36):
            m.lathe([(0.1, 0), (0.2, 0.12), (0.16, 0.12), (0, 0.06)], f.WOOD, sides=16)
            with m.at(z=0.1):
                f.fruit(m, 0.22, ("#5da845", "#79c257", "#d94b3a"))
    with m.at(-2.1, D / 2):
        with m.at(0, -0.02):
            arch = [(0.5 * math.cos(t), 0.85 + 0.4 * math.sin(t)) for t in (math.pi * k / 8 for k in range(9))]
            m.slab([(-0.5, 0), (0.5, 0), *arch], 0.05, "#f3d27a", material="glow")
        for s in (-1, 1):
            with m.at(s * 0.21, -0.07, 0.15):
                m.box(0.4, 0.04, 0.72, f.WOOD_LIGHT, bevel=0.02)
                with m.at(s * 0.1, -0.03, 0.4):
                    m.box(0.16, 0.02, 0.09, f.METAL_DARK)
        with m.at(0, 0, 1.4):
            f.sign(m, "KITCHEN", 0.8, 0.2, "#3f7d3a", "#f6f3c8")

    # The curved counter, with stools in front and a cook behind it.
    n = 14
    angles = [math.radians(62 - 150 * k / n) for k in range(n + 1)]

    def band(inner, outer, low, high, color):
        rim = [(inner, low), (outer, low), (outer, high), (inner, high)]
        m.loft([[(r * math.cos(a), r * 1.15 * math.sin(a), z) for r, z in rim] for a in angles], color)

    with m.at(-2.35, 0.1):
        band(0.55, 0.75, 0, 0.3, "#d9a83a")
        band(0.5, 0.82, 0.3, 0.36, f.METAL)
        for k in range(1, n * 2, 2):
            a = math.radians(62 - 150 * k / (2 * n))
            with m.at(0.757 * math.cos(a), 0.757 * 1.15 * math.sin(a), 0.04, turn=math.degrees(a)):
                m.box(0.012, 0.015, 0.24, "#8a6220")
        with m.at(0.38, 0.62, 0.36, turn=150):
            f.register(m)
        for a in (12, -28):
            with m.at(0.66 * math.cos(math.radians(a)), 0.76 * math.sin(math.radians(a)), 0.36):
                f.pizza(m, 0.12)
    d.staff(m, -2.2, 0.25, turn=80, what="cook")
    m.spot("wait", -1.2, -0.72, turn=60)
    m.spot("order", -1.35, 0.32, turn=-90)
    m.spot("order", -1.4, -0.12, turn=-90)
    for y in (0.78, -0.55):
        with m.at(-1.35, y):
            f.stool(m, ORANGE)

    # Round tables.
    for x, y, chairs in ((0.15, 0.25, (150, 250)), (1.15, -0.05, (180, 265))):
        with m.at(x, y):
            f.round_table(m, 0.36, "#a3bf52")
            m.table(0.36)
            for _ in f.around(m, 0.47, chairs):
                f.chair(m, ORANGE, "eat")

    # Booths along the front: pairs of benches with a table between them.
    for x in (-1.45, 0.35, 2.15):
        with m.at(x, -1.65):
            f.table(m, 0.36, 0.66, "#dfa92c", leg=f.METAL_DARK)
            for s in (-1, 1):
                with m.at(s * 0.46, 0.05, turn=-s * 90):
                    f.booth(m, RED, RED_DARK, "eat", w=0.6)
            for dx, color in ((-0.08, "#c5281f"), (0.0, "#e8b424"), (0.1, f.METAL)):
                with m.at(dx, -0.24, f.TABLE):
                    m.lathe([(0.03, 0), (0.032, 0.08), (0.01, 0.13), (0, 0.13)], color, sides=8)
    for x in (-0.55, 1.25):
        with m.at(x, -2.0):
            f.lamp_ball(m, 0.6)

    # Stage with the piano and a green curtain.
    with m.at(2.65, 0.95):
        edge = [(0.95 * math.cos(2 * math.pi * k / 28), 0.95 * math.sin(2 * math.pi * k / 28)) for k in range(28)]
        edge = [(min(x, W / 2 - 2.66), y) for x, y in edge]
        m.loft([[(x, y, z) for x, y in edge] for z in (0, 0.11)], f.WOOD_DARK)
        m.loft([[(x * 1.01, y * 1.01, z) for x, y in edge] for z in (0.11, 0.135)], "#dfae80")
        with m.at(0.3, 0.35, 0.135, turn=-58):
            piano(m)
        with m.at(0.02, 0.0, 0.135):
            f.stool(m, f.WOOD, "play", turn=122, leg=f.WOOD_DARK)
    for i in range(7):
        with m.at(3.22, 0.1 + i * 0.1):
            m.cyl(0.075, 1.6, ("#2f8a4a", "#3fa45c")[i % 2], top=0.06, sides=8)
    with m.at(3.2, 0.4, 1.6, tilt=-90), m.at(z=-0.5):
        m.cyl(0.03, 1.1, f.GOLD, sides=8)

    # Second oven with its glass sauce bowl, by the stage.
    with m.at(1.95, 1.9):
        with m.at(scale=0.8):
            oven(m, 0.95)
        with m.at(z=0.64):
            m.cyl(0.3, 0.06, f.GOLD, sides=20)
            m.lathe([(0.27, 0.06), (0.3, 0.4), (0.22, 0.52), (0, 0.54)], "#8fd0c8", sides=20)
    with m.at(1.2, D / 2, 1.35):
        f.sign(m, "SLICES", 0.5, 0.26, "#8fb583", "#f6f3d8", border="#4f7a58")
    colors = ("#f03838", "#35c47a", "#ffd83a", "#8fd13a")
    f.string_lights(m, [(-3.2, 2.1, 1.85), (-1.6, 2.05, 1.9), (0, 2.05, 1.88), (1.6, 2.05, 1.9), (3.2, 2.1, 1.85)], colors)

    # Glasses, plates and napkins on the tables.
    for x, color in ((-1.45, "#f07ab8"), (0.35, "#8fd0c8"), (2.15, "#f0d060")):
        for dx, dy in ((-0.1, 0.22), (0.11, 0.1)):
            with m.at(x + dx, -1.65 + dy, f.TABLE):
                m.lathe([(0.022, 0), (0.04, 0.12), (0, 0.13)], color, sides=8)
                m.tube([(0, 0, 0.1), (0.025, 0, 0.19)], 0.006, "#d9382c", sides=4)
    # Above the kitchen: jars and pans. Beside it, boxes ready to go and firewood.
    with m.at(-W / 2, -0.75, 1.0, turn=90):
        d.wall_shelf(m, 1.1, ("#d9382c", "#79c257", "#e8b424", "#f4efe0"))
    with m.at(-W / 2, -1.55, 1.15, turn=90):
        d.poster(m, 0.75, 0.6, "#f4e6b0", "fish", border=f.WOOD_DARK, color="#d9622e")
    for i in range(3):
        with m.at(-2.95, -1.75, i * 0.055, turn=(i * 31) % 14 - 7):
            m.box(0.4, 0.4, 0.05, ("#e8dcc0", "#d9c49a")[i % 2])
            with m.at(0, 0, 0.05):
                m.box(0.12, 0.12, 0.003, RED)
    for i in range(5):
        with m.at(-2.5 + 0.11 * (i % 3) + 0.05 * (i // 3), 1.85, 0.055 + 0.1 * (i // 3), tilt=90):
            m.cyl(0.055, 0.4, f.WOOD, sides=8)
    with m.at(-1.45, 1.75):
        d.barrel(m, "#a8683a")
    # A shelf with a cup on it, a dart board, pictures and lamps.
    with m.at(-1.33, D / 2, 1.0):
        d.wall_shelf(m, 0.4, ("#e8dcc0",))
        with m.at(0, -0.08, 0.03):
            d.trophy(m, 0.26)
    with m.at(2.72, D / 2, 1.3, tilt=90):
        for r, z, color in (
            (0.27, 0.03, f.WOOD_DARK),
            (0.24, 0.036, "#f4efe0"),
            (0.18, 0.042, "#2f8a4a"),
            (0.12, 0.048, "#f4efe0"),
            (0.06, 0.054, RED),
        ):
            m.cyl(r, z, color, sides=20)
    for y, kind, color in ((-0.75, "penguin", "#2f8a4a"), (-1.6, "hills", "")):
        with m.at(W / 2, y, 1.2, turn=-90):
            d.poster(m, 0.6, 0.7, "#f6dc9a" if color else "#bfe0ee", kind, color=color)
    # On the stage: a microphone, a gramophone horn and a helmet left on the piano.
    with m.at(1.98, 0.5, 0.135):
        d.microphone(m)
    with m.at(2.35, 1.6, 0.135):
        m.box(0.2, 0.2, 0.22, f.WOOD)
        with m.at(0, 0, 0.2, tilt=35):
            m.lathe([(0.02, 0), (0.04, 0.12), (0.17, 0.28), (0.15, 0.28), (0, 0.14)], f.GOLD, sides=14)
    with m.at(2.95, 1.3, 0.85):
        m.ball(0.1, "#5a3fa0", sides=10)
    with m.at(3.0, -0.35):
        d.fern(m, 0.45, pot="#c79a3a")
    with m.at(0.85, 1.2):
        d.chat(m)
