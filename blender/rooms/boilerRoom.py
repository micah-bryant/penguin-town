"""Below the night club: an old red boiler, crates, and cabinets full of old newspapers."""

import math

import decor as d
import furniture as f
from furniture import D, H, W

BACK, LEFT, RIGHT, SKIRT = "#7db4de", "#3d8cbd", "#7f93bd", "#2f7fb5"
FLOOR, FLOOR_LIGHT, FLOOR_LIGHTER = "#cdb568", "#eed57a", "#f5e3a0"
RED, RED_DARK, RED_LIGHT = "#a8363a", "#7a252c", "#c9564a"
BRASS, STEEL, PIPE = "#d08a44", "#9d9fc0", "#5f86b4"
GREEN, GREEN_DARK, GREEN_LIGHT = "#5f9a6a", "#3f7a50", "#8fb8a0"


def boiler(m):
    """Riveted, with a fire burning behind its door."""
    for k in range(4):
        a = math.tau * (k + 0.5) / 4
        with m.at(0.38 * math.cos(a), 0.38 * math.sin(a), turn=math.degrees(a)):
            m.box(0.14, 0.26, 0.12, RED_DARK)
    with m.at(z=0.1):
        m.lathe(
            [(0.49, 0), (0.43, 0.14), (0.4, 0.15), (0.4, 0.8), (0.44, 0.82), (0.44, 0.9), (0.36, 1.04), (0.22, 1.14), (0, 1.14)],
            RED,
            sides=20,
        )
    for z in (0.3, 0.84):
        for k in range(14):
            a = math.tau * k / 14
            with m.at(0.402 * math.cos(a), 0.402 * math.sin(a), z):
                m.ball(0.016, RED_DARK, sides=5)
    # The chimney leans to the left, and goes straight up through the ceiling.
    m.tube([(0, 0, 1.2), (0, 0, 1.34), (-0.17, 0.06, 1.8), (-0.2, 0.08, 1.96), (-0.2, 0.08, 2.6)], 0.17, RED_LIGHT, sides=12)
    for x, y, z, lean, r in ((0, 0, 1.22, 0, 0.23), (0, 0, 1.34, -12, 0.205), (-0.17, 0.06, 1.78, -20, 0.21), (-0.2, 0.08, 1.97, 0, 0.21)):
        with m.at(x, y, z, lean=lean):
            m.cyl(r, 0.06, RED_DARK, sides=14)
    # The door, half open.
    with m.at(0.12, -0.39, 0.36, turn=14):
        m.box(0.34, 0.06, 0.4, "#6f7488", bevel=0.02)
        with m.at(0, -0.035, 0.06):
            m.box(0.2, 0.01, 0.28, "#ffc93f", material="glow")
            m.lamp(0, -0.1, 0.12, "#ff9a3e", strength=1, reach=1.1)
            with m.at(-0.02, -0.008, 0.03):
                m.slab([(-0.06, 0), (0.07, 0), (0.05, 0.12), (0.01, 0.2), (-0.03, 0.1)], 0.005, "#fff6c0", material="glow")
        for z in (0.08, 0.27):
            with m.at(-0.19, -0.04, z):
                m.box(0.07, 0.05, 0.05, "#a9aec0")
    m.spot("aDarkRoom", 0.12, -0.45, 0.45)  # the fire behind the door, where the game begins
    # Brass: a gauge, a valve with a wheel, and steam.
    with m.at(-0.28, -0.22, 0.96):
        m.cyl(0.035, 0.2, BRASS, sides=7)
        with m.at(0, -0.03, 0.3, tilt=90):
            m.cyl(0.13, 0.05, BRASS, sides=14)
            with m.at(z=0.05):
                m.cyl(0.095, 0.006, "#f4f4ec", sides=14)
        with m.at(0, -0.095, 0.3):
            m.box(0.012, 0.006, 0.08, "#c8202a")
    m.tube(
        [
            (-0.28, -0.2, 1.36),
            (-0.25, -0.18, 1.5),
            (0.1, -0.16, 1.5),
            (0.45, -0.05, 1.62),
            (0.6, 0.3, 1.72),
            (0.3, 0.85, 1.74),
            (-0.8, 0.95, 1.74),
        ],
        0.04,
        BRASS,
        sides=7,
    )
    with m.at(0.1, -0.2, 1.5):
        m.ball(0.085, BRASS, sides=9)
        with m.at(0, -0.1), m.at(tilt=90):
            m.ring(0.09, 0.014, "#8f9a5a")
            for turn in (0, 90):
                with m.at(turn=turn):
                    m.box(0.17, 0.018, 0.018, "#8f9a5a")
    for x, z, r in ((0.3, 1.72, 0.04), (0.34, 1.79, 0.055), (0.31, 1.88, 0.065), (0.35, 1.97, 0.05), (0.32, 2.06, 0.035)):
        with m.at(x, -0.2, z):
            m.ball(r, "#ffffff", sides=7, material="glass")
    # Water pipes to the wall on the left, and a puddle.
    with m.at(-0.1, -0.41, 0.38):
        for lean in (45, -45):
            with m.at(lean=lean), m.at(z=-0.11):
                m.box(0.06, 0.05, 0.22, GREEN)
    m.tube([(-0.1, -0.5, 0.38), (-0.2, -0.66, 0.32), (-0.42, -0.72, 0.3), (-0.5, -0.76, 0.22), (-0.5, -0.76, 0)], 0.045, PIPE, sides=7)
    m.tube([(-0.42, -0.2, 0.5), (-0.56, -0.2, 0.5), (-0.56, -0.2, 0.75), (-0.74, -0.2, 0.75)], 0.04, PIPE, sides=7)
    for x, y, rx, ry in ((0.62, -0.28, 0.22, 0.1), (0.86, -0.42, 0.09, 0.045), (0.7, -0.5, 0.12, 0.05)):
        with m.at(x, y, 0.004):
            m.sheet([[(-rx, 0, 0), (0, -ry, 0), (rx, 0, 0)], [(-rx * 0.8, ry * 0.4, 0), (0, ry, 0), (rx * 0.8, ry * 0.4, 0)]], "#c4d8ee")


def box(m, size, color, dark):
    """A crate with corner boards and a plank across its front."""
    m.box(size, size * 0.9, size * 0.8, color)
    with m.at(z=size * 0.78):
        m.box(size * 1.06, size * 0.96, size * 0.12, dark)
    with m.at(0, -size * 0.45, size * 0.1):
        m.slab([(-size * 0.42, 0), (-size * 0.28, 0), (size * 0.42, size * 0.66), (size * 0.28, size * 0.66)], -0.02, dark, back_face=True)
    for x in (-1, 1):
        with m.at(x * size * 0.46, -size * 0.44):
            m.box(size * 0.1, size * 0.06, size * 0.8, dark)


def cabinet(m):
    """Six drawers of newspapers."""
    for s in (-1, 1):
        with m.at(s * 0.31, -0.23):
            m.box(0.6, 0.46, 0.84, GREEN_DARK)
            for k in range(3):
                with m.at(0, -0.235, 0.05 + k * 0.265):
                    m.box(0.52, 0.025, 0.23, GREEN)
                    with m.at(0, -0.02, 0.1):
                        m.box(0.2, 0.03, 0.045, "#dfe4ee", bevel=0.01)
    with m.at(0, -0.23, 0.84):
        m.box(1.28, 0.5, 0.07, "#9db8b4")


def newspapers(m, count, seed=0):
    """A pile tied up with string."""
    for k in range(count):
        with m.at(0, 0, k * 0.03, turn=(k * 41 + seed) % 14 - 7):
            m.box(0.3, 0.22, 0.027, ("#ece8dc", "#dcd8ca")[k % 2])
    with m.at(0, 0, count * 0.03):
        m.box(0.2, 0.05, 0.004, "#55555f")
        for turn in (0, 90):
            with m.at(turn=turn):
                m.box(0.28 if turn == 0 else 0.2, 0.012, 0.007, "#a8783f")


def build(m):
    f.floor(m, (FLOOR,), tile=W)
    for scale, color, z in ((1, FLOOR_LIGHT, 0.004), (0.66, FLOOR_LIGHTER, 0.007)):
        with m.at(0.3, -0.35, z):
            m.sheet(
                [
                    [(s * 2.5 * scale * math.cos(a), 1.7 * scale * math.sin(a), 0) for s in (-1, 1)]
                    for a in (math.pi * (k / 14 - 0.5) for k in range(1, 14))
                ],
                color,
            )
    f.walls(m, BACK, SKIRT, door=(-1.0, 0.62, 1.2), side=LEFT, skirting=0.28, hall="#a9cdea")
    with m.at(W / 2 - 0.01, 0, 0.28, turn=-90), m.at(0, -0.005):  # the right wall has another color
        m.box(D, 0.01, H - 0.28, RIGHT)
    m.aisle((-0.6, 0.7), (0.9, 0.35), (1.1, -0.5), (0.0, -1.0), (-1.2, -0.7))

    # The green door to the pool stands open.
    for s in (-1, 1):
        with m.at(-1.0 + s * 0.37, D / 2 - 0.05):
            m.box(0.1, 0.1, 1.24, GREEN_LIGHT)
    with m.at(-1.0, D / 2 - 0.05, 1.22):
        m.box(0.9, 0.12, 0.12, GREEN_LIGHT)
    with m.at(-1.31, D / 2 - 0.06, turn=-140), m.at(0.3):
        m.box(0.58, 0.04, 1.18, GREEN)
        for k in range(4):
            with m.at(-0.2 + k * 0.135, 0.024, 0.16):
                m.box(0.015, 0.006, 0.86, GREEN_DARK)
        for z in (0.06, 1.02):
            with m.at(0, 0.025, z):
                m.box(0.56, 0.01, 0.1, GREEN_LIGHT)
        with m.at(0.21, 0.05, 0.55):
            m.box(0.1, 0.03, 0.03, "#dfe4ee")
    m.way_to("nightClub", 2.2, D / 2 - 0.2, 1.15)
    m.way_to("undergroundPool", -1.0, D / 2 - 0.1, 0.5)

    with m.at(-2.4, -0.45):
        boiler(m)
    m.spot("tinker", -1.85, -1.05, turn=-40)
    for x, y, z, size, turn, color, dark in (
        (-2.5, 0.95, 0, 0.56, 4, "#c9a66a", "#a8834a"),
        (-1.82, 0.62, 0, 0.5, 14, "#c9a66a", "#a8834a"),
        (-1.62, 1.2, 0, 0.42, -12, "#cfccc0", "#a8a598"),
        (-2.45, 0.95, 0.5, 0.52, -3, "#c9a66a", "#a8834a"),
    ):
        with m.at(x, y, z, turn=turn):
            box(m, size, color, dark)

    with m.at(1.0, D / 2):
        cabinet(m)
        with m.at(0.1, -0.22, 0.91, turn=-8):
            box(m, 0.36, "#d8c89a", "#b0a070")
        with m.at(-0.4, -0.22, 0.91):
            newspapers(m, 4)
    for x in (0.7, 1.3):
        m.spot("browse", x, 1.35, turn=180)
    # The ladder up into the loudspeaker.
    with m.at(2.2, D / 2 - 0.14):
        for s in (-1, 1):
            m.tube([(s * 0.2, 0, 0), (s * 0.2, 0, H + 0.4)], 0.04, STEEL, sides=7)
            for z in (0.5, 1.5):
                with m.at(s * 0.2, 0.07, z):
                    m.box(0.16, 0.12, 0.16, "#7f84a4")
            with m.at(s * 0.2):
                m.cyl(0.085, 0.04, "#7f84a4", sides=8)
        for k in range(9):
            m.tube([(-0.2, -0.01, 0.22 + k * 0.24), (0.2, -0.01, 0.22 + k * 0.24)], 0.028, "#c8cade", sides=5)

    # A switch at the end of a pipe, a lamp and a round of light below it.
    m.tube([(-1.75, 2.15, H + 0.1), (-1.75, 2.15, 1.5), (-0.4, 2.15, 1.5), (-0.4, 2.15, 0.85)], 0.03, "#7585b8", sides=6)
    with m.at(-0.4, D / 2 - 0.03, 0.68):
        m.box(0.17, 0.06, 0.22, "#8f9ac0", bevel=0.01)
        with m.at(0, -0.04, 0.07):
            m.box(0.04, 0.03, 0.09, "#e8ecf4")
    m.tube([(0.35, D / 2, H), (0.35, 1.5, H)], 0.02, "#7585b8", sides=5)
    with m.at(0.35, 1.5, H):
        f.hanging_lamp(m, 0.28, "#a0607a", size=0.26)

    # Notes on the right wall, a socket and what is plugged into it.
    with m.at(W / 2 - 0.02, 0.75, 1.15, turn=-90):
        f.frame(m, 1.1, 0.75, "#c9954a", "#7f7068")
        for x, z, lean in ((-0.22, 0.02, 8), (-0.14, 0.06, -6)):
            with m.at(x, -0.046, z - 0.14, lean=lean):
                m.box(0.24, 0.006, 0.28, "#f4f6fa")
        for k in range(4):
            with m.at(-0.16, -0.054, 0.12 - k * 0.05):
                m.box(0.16, 0.004, 0.012, "#5a6478")
        for x, z in ((0.2, 0.1), (0.24, 0.0), (0.32, -0.12)):
            with m.at(x, -0.055, z):
                m.ball(0.025, "#c8202a", sides=6)
    with m.at(W / 2 - 0.02, -0.55, 0.42, turn=-90):
        m.box(0.14, 0.05, 0.24, "#c4c8dc", bevel=0.01)
        for z in (0.08, 0.17):
            with m.at(0, -0.028, z), m.at(tilt=90):
                m.cyl(0.036, 0.008, "#5a6080", sides=8)
    m.tube([(3.16, -0.55, 0.42), (3.13, -0.55, 0.2), (3.15, -0.55, 0.08)], 0.016, "#5a6080", sides=5)
    with m.at(2.1, 1.0, 0.009):  # light falling through the hole above the ladder
        m.sheet([[(-0.2, -0.45, 0), (0.6, -0.35, 0)], [(-0.3, 0.3, 0), (0.25, 0.35, 0)]], "#fdf3cc")
    # Old newspapers to sit on and read, below the notes.
    for x, y, turn, count, seed in ((2.8, 0.95, -75, 6, 1), (2.85, 0.4, -100, 7, 5), (2.7, -1.35, -60, 6, 3)):
        with m.at(x, y, turn=turn):
            newspapers(m, count, seed)
            m.spot("read", 0, -0.03, count * 0.03)
    for x, y in ((-0.1, -0.35), (0.35, 0.95)):
        with m.at(x, y):
            d.chat(m)
