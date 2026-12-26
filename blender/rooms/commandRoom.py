"""Hidden behind the phones: a round of chairs at a great screen, consoles, a laboratory and a cell that stands open."""

import itertools
import math

import decor as d
import furniture as f
import plants
from furniture import D, H, W
from lib import curve

WALL, SIDE, TRIM = "#9fe0c0", "#5fb0b0", "#2f7f8c"
STEEL, STEEL_LIGHT, DARK = "#6f8794", "#a9bcc6", "#2a3f4a"
BLUE, ICE, GREEN, TEAL = "#3fb4ea", "#8fe0f4", "#5fe09a", "#3fd0c0"
YELLOW = "#ffe23f"
LEATHER, LEATHER_DARK = "#cf9152", "#8f5f30"
STAGE, SIDES = 0.12, 0.24


def glow(m, w, h, color):
    """A bright flat shape on a screen facing -Y, centered on the origin."""
    with m.at(z=-h / 2):
        m.box(w, 0.006, h, color, material="glow")


def chart(m, w, h, color, kind):
    """Lines, bars or waves, for screens that look busy."""
    if kind == "bars":
        for k in range(5):
            tall = h * (0.35 + 0.6 * abs(math.sin(k * 1.9)))
            with m.at((k - 2) * w / 5, 0, (tall - h) / 2):
                glow(m, w / 7, tall, color)
    elif kind == "lines":
        for k in range(4):
            wide = w * (0.95 - 0.2 * (k % 3))
            with m.at((wide - w) / 2, 0, h * (0.38 - 0.25 * k)):
                glow(m, wide, h * 0.1, color)
    else:
        m.tube([((k - 4) * w / 8, 0, h * 0.4 * math.sin(k * 1.7)) for k in range(9)], 0.012, color, sides=4, material="glow")


def monitor(m, w, h, back, parts):
    """A screen facing -Y, centered on the origin. `parts` are (x, z, w, h, color, kind)."""
    with m.at(0, 0, -h / 2):
        m.box(w, 0.08, h, STEEL, bevel=0.015)
        with m.at(0, -0.04, 0.04):
            m.box(w - 0.08, 0.012, h - 0.08, back, material="glow")
    for x, z, wide, high, color, kind in parts:
        with m.at(x, -0.052, z):
            chart(m, wide, high, color, kind)


def console(m, w, color, ink, kind):
    """A tall screen with a sloping desk full of keys below it, against a wall and facing -Y."""
    with m.at(0, -0.05, 1.02):
        monitor(m, w, 0.98, color, ((-0.12 * w, 0.05, w * 0.4, 0.4, ink, kind), (0.28 * w, 0.02, w * 0.22, 0.45, ink, "lines")))
    with m.at(0, -0.25):
        m.box(w, 0.42, 0.3, STEEL, bevel=0.02)
        for s in (-1, 1):
            with m.at(s * w * 0.3, -0.215, 0.1):
                m.box(0.16, 0.01, 0.04, YELLOW, material="glow")
        with m.at(0, -0.02, 0.3, tilt=16):
            m.box(w - 0.06, 0.34, 0.05, STEEL_LIGHT)
            for i in range(round(w / 0.13) - 2):
                for j in range(2):
                    with m.at(-w / 2 + 0.2 + i * 0.13, -0.08 + j * 0.11, 0.05):
                        m.box(0.09, 0.07, 0.015, "#f0e6b8")


def chair(m):
    """A padded swivel chair, facing -Y."""
    m.cyl(0.1, 0.02, STEEL_LIGHT, sides=10)
    m.cyl(0.025, f.SEAT - 0.03, STEEL, sides=6)
    with m.at(z=f.SEAT - 0.04):
        m.box(0.26, 0.25, 0.05, LEATHER, bevel=0.025)
    with m.at(0, 0.13, f.SEAT, tilt=-10):
        m.box(0.25, 0.06, 0.3, LEATHER, bevel=0.03)
        with m.at(0, 0.035, 0.05):
            m.box(0.12, 0.02, 0.2, LEATHER_DARK)
    m.spot("study", y=-0.03, z=f.SEAT)


def lift(m):
    """A glass tube, open in front, with the sign of the way out."""
    m.lathe([(0.56, 0), (0.56, 0.05), (0.48, 0.08), (0, 0.08)], DARK, sides=18)
    for r, z in ((0.44, 0.083), (0.36, 0.086)):
        with m.at(z=z):
            m.cyl(r, 0.002, f.GOLD if r > 0.4 else "#8fb4a8", sides=18)
    arc = [math.radians(a) for a in range(-20, 201, 20)]
    m.sheet([[(0.44 * math.cos(a), 0.44 * math.sin(a), z) for a in arc[::-1]] for z in (0.08, 1.45)], GREEN, material="glow")
    m.lamp(0, -0.42, 0.55, GREEN, strength=0.9, reach=1.1)
    m.sheet([[(0.46 * math.cos(a), 0.46 * math.sin(a), z) for a in arc] for z in (0.08, 1.45)], "#3fae7c")
    for a in (arc[0], arc[-1]):
        with m.at(0.45 * math.cos(a), 0.45 * math.sin(a), 0.08):
            m.cyl(0.04, 1.4, STEEL_LIGHT, sides=7)
    with m.at(z=1.45):
        m.lathe([(0.38, 0), (0.52, 0), (0.52, 0.12), (0.38, 0.12)], STEEL, sides=18)
    with m.at(0, -0.5, 1.5):
        m.box(0.42, 0.05, 0.22, DARK, bevel=0.01)
        with m.at(0, -0.026, 0.11):
            glow(m, 0.34, 0.15, "#fff0a0")
            for x, z, w, h in ((0.1, 0, 0.022, 0.1), (0.05, 0.05, 0.12, 0.022), (0.05, -0.05, 0.12, 0.022), (-0.02, 0, 0.12, 0.024)):
                with m.at(x, -0.008, z - h / 2):
                    m.box(w, 0.006, h, DARK)
            with m.at(0, -0.008):
                m.slab([(-0.14, 0), (-0.07, -0.045), (-0.07, 0.045)], 0.006, DARK)


def flask(m, color, size=0.1):
    m.lathe(
        [(size * 0.7, 0), (size, size * 0.5), (size * 0.3, size * 1.3), (size * 0.3, size * 1.9), (0, size * 1.9)],
        color,
        sides=10,
        material="glow",
    )


def build(m):
    f.floor(m, ("#aebfc9", "#b7c8d1"), tile=0.8)
    f.walls(m, WALL, TRIM, side=SIDE)
    right = [(2.4, 1.4, SIDES + 0.08), (2.2, 0.75, SIDES), (1.5, 0.35, STAGE), (0.95, -0.35)]
    left = [(0.0, -0.95), (-1.3, -1.0), (-1.35, -0.3), (-1.5, 0.35, STAGE), (-2.1, 0.8, SIDES)]
    m.aisle(*right, *left)
    m.side_way("lab", (0.85, -0.6), (0.77, -1.25), (0.85, -2.12), (1.6, -2.12))  # past the bench to its front
    m.side_way("gauge", (1.9, -0.6))
    for side, s in (("left", -1), ("right", 1)):  # before the chairs at the table, and in between them
        for k, y in enumerate((0.02, 0.57, 1.07)):
            m.side_way(f"{side}{'abc'[k]}", (s * 1.15, max(y, 0.12), STAGE), (s * 0.74, y, STAGE))
    m.way_to("phoneOffice", 2.4, 1.05, 1.15)

    # Higher floors at both sides, with blue steps down to the middle.
    for s in (-1, 1):
        edge = [(s * 1.85, 2.2), (s * 1.85, 0.62), (s * 2.15, 0.38), (s * 3.2, 0.38), (s * 3.2, 2.2)]
        m.loft([[(x, y, z) for x, y in edge[::s]] for z in (0, SIDES)], lambda face: "#9ab0bc" if face.normal.z > 0.5 else "#4a6a78")
        m.tube([(x, y, SIDES) for x, y in edge[:4]], 0.014, "#7af0f4", sides=4, material="glow")
        for k in range(2):
            with m.at(s * (1.72 - k * 0.13), 0.42 + k * 0.02, turn=s * 28):
                m.box(0.2, 0.62, SIDES - 0.05 - k * 0.06, (ICE, "#63c6f0")[k])

    # The stage with its table, under the great screen.
    outline = [(-1.85, 2.2), (-1.85, 0.2), (-1.0, -0.1), (1.0, -0.1), (1.85, 0.2), (1.85, 2.2)]
    m.loft([[(x, y, z) for x, y in outline] for z in (0, STAGE)], lambda face: "#a3b8c8" if face.normal.z > 0.5 else STEEL)
    m.tube([(x, y, STAGE) for x, y in outline[1:5]], 0.014, "#7af0f4", sides=4, material="glow")
    for x in (-0.9, 0.9):
        with m.at(x, -0.1, 0.03):
            m.box(0.2, 0.02, 0.05, YELLOW, material="glow")
    for k in range(3):
        with m.at(0, -0.1, 0):
            r = 0.78 - k * 0.16
            m.loft(
                [
                    [(r * math.cos(a), 0.7 * r * math.sin(a), z) for a in (math.pi + math.pi * j / 12 for j in range(13))]
                    for z in (0, 0.035 * (k + 1))
                ],
                (BLUE, "#63c6f0", ICE)[k],
            )
    with m.at(0, 0.8, STAGE):
        m.box(0.9, 1.25, 0.26, STEEL_LIGHT, bevel=0.02)
        with m.at(z=0.262):
            f.flat(m, 0.78, 1.12, DARK)
            for k in range(1, 6):
                with m.at(0, -0.56 + k * 0.187, 0.003):
                    f.flat(m, 0.78, 0.012, TEAL)
            for k in range(1, 5):
                with m.at(-0.39 + k * 0.156, 0, 0.003):
                    f.flat(m, 0.012, 1.12, TEAL)
        for s in (-1, 1):
            for y in (-0.52, 0, 0.51):
                with m.at(s * 0.72, y, turn=-s * 90):
                    chair(m)
    with m.at(0, D / 2 - 0.06, 1.0):
        monitor(
            m,
            2.1,
            0.8,
            "#1f4a50",
            ((-0.72, 0.18, 0.4, 0.2, TEAL, "bars"), (-0.72, -0.14, 0.4, 0.2, TEAL, "waves"), (0.72, 0.05, 0.42, 0.5, TEAL, "lines")),
        )
        with m.at(0, -0.062, 0), m.at(tilt=90):  # our own sign: a snowflake on a shield
            m.cyl(0.24, 0.01, TEAL, sides=6, material="glow")
            for k in range(3):
                with m.at(0, 0, 0.012, turn=k * 60):
                    m.box(0.36, 0.035, 0.008, "#eafffb", material="glow")
    for s in (-1, 1):
        with m.at(s * 1.28, 1.95, STAGE, turn=-s * 12):
            m.box(0.36, 0.3, 0.42, STEEL, bevel=0.02)
            with m.at(z=0.42):
                f.speaker(m, 0.8)
    for k in range(5):
        x = (k - 2) * 0.58
        with m.at(x, D / 2 - 0.16 - 0.03 * abs(k - 2), 1.68, turn=-(k - 2) * 7), m.at(tilt=-14):
            monitor(m, 0.54, 0.34, "#8fd4f0", ())
            with m.at(0, -0.05):
                m.slab([(-0.2, -0.12), (0.2, -0.12), (0.2, -0.04), (0, 0.02), (-0.2, -0.05)], 0.004, "#ffffff", material="glow")
                with m.at((k % 3 - 1) * 0.1, -0.004, -0.01):
                    glow(m, 0.1, 0.09, ("#e0762b", "#c43a8a", "#f2c42e")[k % 3])

    d.staff(m, 0, 1.68, STAGE, what="teach")

    # Consoles at the back left.
    with m.at(z=SIDES):
        with m.at(-W / 2, 1.05, turn=90):
            console(m, 1.35, "#e3c23a", "#6b5410", "bars")
        with m.at(-2.2, D / 2):
            console(m, 1.15, "#b83a3e", "#ffd0c8", "waves")
        m.spot("tinker", -2.45, 1.0, turn=-90)
        m.spot("tinker", -2.05, 1.5, turn=180)

    # The lift, with water falling behind it.
    with m.at(z=SIDES):
        for i, (x, w) in enumerate(((1.75, 0.6), (2.95, 0.5))):
            with m.at(x, D / 2 - 0.03):
                m.box(w, 0.04, H - SIDES, "#57c4ee", material="glow")
                for k in range(4):
                    with m.at((k - 1.5) * w * 0.24, -0.025, 0.25 * ((k + i) % 2)):
                        m.box(0.04, 0.01, H - 0.6, "#c9f2ff", material="glow")
        around = [(0.78 * math.cos(a), 0.78 * math.sin(a)) for a in (math.radians(-32 + 244 * k / 14) for k in range(15))]
        with m.at(2.4, 1.4):
            m.loft([[(x, y, z) for x, y in around] for z in (0, 0.03)], "#3fb4ea")
            m.loft([[(x * 0.9, y * 0.9, z) for x, y in around] for z in (0, 0.034)], "#8fe0f8")
            f.rail(m, [(x * 1.02, y * 1.02, 0) for x, y in around[:4]], DARK, h=0.3, r=0.02)
            f.rail(m, [(x * 1.02, y * 1.02, 0) for x, y in around[11:]], DARK, h=0.3, r=0.02)
            lift(m)
        for x, w in ((1.72, 0.5), (2.98, 0.4)):
            with m.at(x, D / 2 - 0.16):
                bed = [((-w * 0.25, 0, 0.13), (w * 0.62, 0.24, 0.38)), ((w * 0.24, -0.01, 0.1), (w * 0.6, 0.24, 0.29))]
                plants.clumps(m, bed, ("#32905f", "#9cf0ac"), seed=round(x), leaf=0.045)
        # A golden shield with our own sign over the bush, from which water springs into the pool.
        with m.at(1.72, D / 2 - 0.24, 0.62):
            shield = [(0, -0.26), (0.14, -0.14), (0.19, 0.05), (0.19, 0.17), (0, 0.21), (-0.19, 0.17), (-0.19, 0.05), (-0.14, -0.14)]
            m.slab(shield, 0.06, f.GOLD, back_face=True)
            for k in range(3):
                with m.at(0, -0.012, 0.02, lean=60 * k), m.at(z=-0.11):
                    m.box(0.028, 0.02, 0.22, "#fff3c0")
            m.tube(
                curve([(0.12, -0.04, 0.1), (0.24, -0.16, 0.12), (0.32, -0.28, -0.1), (0.34, -0.32, -0.57)], 8),
                0.024,
                "#9fe6ff",
                sides=5,
                material="glow",
            )

    # The cell, with planks on chains, and the guard's desk in front of it.
    with m.at(-2.42, -0.35):
        wide, deep, high = 0.78, 0.56, 1.0
        front = [(-wide, -deep), (wide - 0.22, -deep), (wide, -deep + 0.22), (wide, deep)]
        m.loft([[(x, y, z) for x, y in [*front, (-wide, deep)]] for z in (0, 0.02)], "#4f7f92")
        for x, y in front:
            with m.at(x, y):
                m.box(0.1, 0.1, high, STEEL_LIGHT)
        for (x1, y1), (x2, y2) in itertools.pairwise(front):
            m.tube([(x1, y1, high), (x2, y2, high)], 0.07, STEEL_LIGHT, sides=4)
            count = round(math.hypot(x2 - x1, y2 - y1) / 0.18)
            for k in range(1, count):
                with m.at(x1 + (x2 - x1) * k / count, y1 + (y2 - y1) * k / count):
                    m.cyl(0.018, high, "#5fe0f4", sides=6, material="glow")
        with m.at(0, deep - 0.02):
            m.box(2 * wide, 0.05, high, "#2f5566")
        for x, y, turn in ((-0.5, -0.05, 90), (0.1, 0.36, 0)):  # benches on chains
            with m.at(x, y, 0.3, turn=turn):
                m.box(0.62, 0.28, 0.05, f.WOOD_LIGHT)
                for s in (-0.27, 0.27):
                    for k in range(5):
                        with m.at(s, -0.1 + k * 0.05, 0.05 + k * 0.09, turn=90 * (k % 2)):
                            m.box(0.045, 0.02, 0.08, STEEL_LIGHT)
        with m.at(wide + 0.06, -0.2, 0.42, turn=40):  # the lock, below a screen
            m.box(0.22, 0.1, 0.34, STEEL_LIGHT, bevel=0.015)
            for k in range(9):
                with m.at(-0.06 + (k % 3) * 0.06, -0.055, 0.08 + (k // 3) * 0.07):
                    m.box(0.04, 0.01, 0.045, "#5fe09a", material="glow")
            with m.at(0, 0, 0.62):
                monitor(m, 0.42, 0.42, "#1f5a44", ((0, 0, 0.28, 0.3, GREEN, "lines"),))
        with m.at(-0.45, 0.2, high + 0.06):
            m.cyl(0.05, 0.1, STEEL, sides=8)
            with m.at(0, 0, 0.18, tilt=50):
                m.lathe([(0.04, 0), (0.2, 0.06), (0.28, 0.16), (0.25, 0.16), (0, 0.04)], "#eef4f6", sides=14)
                m.cyl(0.012, 0.22, STEEL, sides=5)
                with m.at(z=0.23):
                    m.ball(0.035, "#e0382c", sides=7, material="glow")
    with m.at(-2.35, -1.6, turn=180):
        f.table(m, 0.95, 0.4, STEEL_LIGHT, leg=STEEL)
        with m.at(0.18, 0.05, f.TABLE):
            f.screen(m, 0.28, 0.22, light=TEAL)
        with m.at(-0.1, 0.04, f.TABLE):
            f.telephone(m)
        with m.at(-0.34, 0, f.TABLE):
            f.cup(m)
        with m.at(0.15, -0.12, f.TABLE):
            m.box(0.26, 0.08, 0.015, DARK)
        with m.at(0.12, -0.36, turn=180):
            f.chair(m, "#b5655a", "work", frame=STEEL)

    # The laboratory: a bench with bubbling flasks, and green screens of light along the wall.
    with m.at(1.55, -1.4):
        f.table(m, 1.15, 0.44, "#dfe8ec", leg=STEEL)
        with m.at(z=f.TABLE):
            for x, y, color, size in ((-0.46, 0.04, "#5fe06a", 0.1), (-0.28, -0.1, "#e05ad0", 0.085), (0.44, 0.02, "#4fd0e0", 0.1)):
                with m.at(x, y):
                    flask(m, color, size)
            m.tube(
                [(-0.46 + 0.1 * math.cos(k * 0.9), 0.04 + 0.1 * math.sin(k * 0.9), 0.2 + k * 0.02) for k in range(22)], 0.02, GREEN, sides=5
            )
            with m.at(0.14, 0.08):
                m.box(0.24, 0.07, 0.07, f.WOOD)
                for k in range(3):
                    with m.at(-0.07 + k * 0.07, 0, 0.05):
                        m.cyl(0.018, 0.12, ("#e05ad0", "#5fe06a", "#f2c42e")[k], sides=6, material="glow")
            with m.at(0.1, -0.1, 0.002):
                m.box(0.3, 0.16, 0.006, "#b9ccd4")
        for x in (-0.25, 0.3):
            m.spot("experiment", x, -0.42, turn=180)
        with m.at(0.08, 0.34, 0.72, tilt=-16):  # the large screen behind it
            monitor(
                m,
                1.15,
                0.72,
                "#1f5a5c",
                ((-0.36, 0.0, 0.2, 0.5, TEAL, "waves"), (0.0, 0.1, 0.3, 0.28, TEAL, "bars"), (0.3, 0.0, 0.3, 0.5, TEAL, "lines")),
            )
            for s in (-1, 1):
                with m.at(s * 0.4, 0.08, -0.72):
                    m.box(0.07, 0.07, 0.5, STEEL)
    for y, w, h, kind in ((-0.1, 0.42, 0.6, "lines"), (-0.6, 0.42, 0.6, "bars"), (-1.35, 0.82, 1.15, "waves")):  # pictures made of light
        with m.at(W / 2 - 0.22, y, 0.36 + h / 2, turn=-90):
            with m.at(z=-h / 2):
                m.box(w, 0.02, h, "#1fd07a", material="glass")
            for x, z, wide, high in ((0, h / 2, w, 0.02), (0, -h / 2, w, 0.02), (-w / 2, 0, 0.02, h), (w / 2, 0, 0.02, h)):
                with m.at(x, 0, z):
                    glow(m, wide, high, GREEN)
            with m.at(0, -0.02, 0.1 * h):
                chart(m, w * 0.6, h * 0.45, "#2fae6a", kind)
            with m.at(0, -0.02, -0.28 * h):
                chart(m, w * 0.7, h * 0.22, "#2fae6a", "lines")
    with m.at(W / 2 - 0.4, 0.2):  # a lever
        m.box(0.24, 0.24, 0.3, STEEL)
        m.tube([(0, 0, 0.3), (0.05, 0, 0.42), (-0.04, 0, 0.52), (0.02, 0, 0.64)], 0.02, DARK, sides=5)
        with m.at(0.02, 0, 0.68):
            m.ball(0.05, "#e0382c", sides=8, material="glow")
    with m.at(W / 2 - 0.3, -0.85, turn=-90):
        m.box(1.95, 0.42, 0.3, STEEL, bevel=0.02)
        with m.at(0, -0.03, 0.3, tilt=14):
            m.box(1.85, 0.32, 0.045, "#3f9a78")
            for i in range(12):
                for j in range(2):
                    with m.at(-0.8 + i * 0.145, -0.07 + j * 0.11, 0.045):
                        m.box(0.1, 0.07, 0.015, "#d8f0c8" if (i + j) % 5 else "#f2c42e")
    m.spot("tinker", 2.42, -0.7, turn=90)

    # A cable across the floor, files and a box of spare parts.
    m.tube(curve([(-1.5, -0.7, 0.03), (-1.2, -0.85, 0.03), (-1.15, -0.45, 0.03), (-1.3, 0.05, 0.03)], 12), 0.022, "#b8323a", sides=5)
    with m.at(2.85, -1.95):
        d.boxes(m, (STEEL, STEEL_LIGHT, "#8fa3ae"), size=0.26)
    for s in (-1, 1):
        with m.at(s * 1.28, 1.55, STAGE):
            m.box(0.24, 0.4, 0.3, "#b99a78")
            with m.at(z=0.3):
                if s < 0:  # a reel of film, and notes
                    with m.at(0, 0.09):
                        for k in range(3):
                            with m.at(z=k * 0.03):
                                m.cyl(0.09, 0.022, ("#8f8a5a", "#a8a26c")[k % 2], sides=14)
                        m.cyl(0.02, 0.12, STEEL_LIGHT, sides=8)
                    for y, turn in ((-0.1, 12), (-0.12, -14)):
                        with m.at(0.01, y, 0.002 if turn > 0 else 0.006, turn=turn):
                            m.box(0.13, 0.16, 0.004, f.PAPER)
                else:  # a radio, and a disc in its case
                    with m.at(0, 0.07):
                        m.box(0.2, 0.22, 0.09, STEEL_LIGHT, bevel=0.01)
                        for x in (-0.03, 0.05):
                            with m.at(x, -0.112, 0.045, tilt=90):
                                m.cyl(0.018, 0.012, YELLOW, sides=8)
                    with m.at(0, -0.13, 0):
                        m.box(0.12, 0.12, 0.01, DARK)
                        with m.at(z=0.01):
                            m.cyl(0.045, 0.004, "#d8e6ee", sides=12)
    with m.at(-0.55, -1.75):
        d.chat(m)
    m.spot("gadget", 0.4, -1.4)
