"""Above the coffee shop: tall bookcases, floor cushions under a round window, and a table for games."""

import math

import decor as d
import furniture as f
from furniture import D, H, W

PLUM, CREAM, SAGE, MUSTARD = "#6d4a6b", "#f3e4cc", "#8fa888", "#e0a63a"
OAK, OAK_DARK = "#a97142", "#6f4628"
PLANKS = ("#c98f5f", "#bd8352", "#d49c6d")
SPINES = ("#b8503c", "#3f6f8f", "#e0a63a", "#6b8f5a", "#7a5a94", "#d9d2c0", "#2f4a5c")


def bookcase(m, w, h, rows, seed=0):
    """Against a wall, facing -Y, full of books."""
    for x in (-w / 2, w / 2):
        with m.at(x, -0.13):
            m.box(0.05, 0.26, h, OAK_DARK)
    with m.at(0, -0.01):
        m.box(w, 0.02, h, OAK_DARK)
    for j in range(rows + 1):
        z = 0.05 + (h - 0.08) * j / rows
        with m.at(0, -0.13, z):
            m.box(w, 0.26, 0.03, OAK)
        if j == rows:
            return
        shift = (j * 3 + seed) % len(SPINES)
        with m.at(-w * 0.12 + 0.24 * w * (j % 2), -0.13, z + 0.03):
            f.books(m, w * 0.66, SPINES[shift:] + SPINES[:shift], h=(h / rows) * 0.62)
        with m.at(w * (0.36 - 0.72 * (j % 2)), -0.14, z + 0.03):
            if (j + seed) % 2:
                d.fern(m, 0.12, pot=MUSTARD, count=5)
            else:
                m.lathe([(0.04, 0), (0.07, 0.06), (0.025, 0.13), (0.04, 0.17), (0, 0.17)], PLUM, sides=10)


def build(m):
    f.floor(m, PLANKS, tile=0.4, planks=True)
    f.walls(m, CREAM, OAK_DARK, door=(2.55, 0.6, 1.2), side=SAGE, hall="#4a3226")
    m.aisle((2.45, 0.9), (1.2, 0.45), (0.0, 0.35), (-1.5, 0.45), (-0.6, -0.9), (1.0, -1.15))
    m.spot("door", 2.55, 2.0, 0.6)

    # Bookcases along the back, and a ladder to reach the top shelf.
    for x, seed in ((-2.6, 0), (1.35, 3)):
        with m.at(x, D / 2):
            bookcase(m, 1.1, 1.6, 4, seed)
    with m.at(1.0, 1.82, tilt=-12):
        for s in (-1, 1):
            with m.at(s * 0.14):
                m.cyl(0.02, 1.5, OAK, sides=6)
        for i in range(6):
            with m.at(-0.14, 0, 0.18 + i * 0.22, lean=90):
                m.cyl(0.016, 0.28, OAK, sides=5)
    with m.at(0.45, 1.8):
        d.book_pile(m, SPINES, 5)
    m.spot("browse", 1.5, 1.45, turn=180)
    m.spot("browse", -2.5, 1.45, turn=180)

    # A round window with a deep seat full of cushions.
    with m.at(-0.85, D / 2 - 0.01, 1.12, tilt=90):
        m.cyl(0.58, 0.06, OAK_DARK, sides=28)
        with m.at(z=0.055):
            m.cyl(0.49, 0.02, "#a9d8ee", sides=28, material="glow")
        with m.at(0, 0, 0.08):
            for turn in (0, 90):
                with m.at(turn=turn):
                    m.box(1.0, 0.035, 0.02, OAK_DARK)
    with m.at(-0.85, 1.9):
        m.box(2.0, 0.52, f.SEAT, OAK)
        with m.at(z=f.SEAT - 0.01):
            m.box(1.94, 0.48, 0.05, PLUM, bevel=0.02)
        for x, color in ((-0.82, MUSTARD), (0.0, SAGE), (0.82, "#d9806a")):
            with m.at(x, 0.14, f.SEAT + 0.05, tilt=-60):
                d.cushion(m, color, 0.15)
        for x in (-0.42, 0.42):
            m.spot("read", x, -0.02, f.SEAT + 0.04)

    # Cushions around a low tea table.
    with m.at(-1.95, -0.55):
        f.rug(m, 1.05, 0.95, PLUM, "#8d6a8a")
        f.round_table(m, 0.3, OAK, leg=OAK_DARK)
        with m.at(z=f.TABLE):
            m.lathe([(0.07, 0), (0.1, 0.05), (0.08, 0.12), (0, 0.14)], MUSTARD, sides=12)
            m.tube([(0.08, 0, 0.04), (0.15, 0, 0.07), (0.18, 0, 0.13)], 0.018, MUSTARD, sides=6)
            m.tube([(-0.08, 0, 0.1), (-0.15, 0, 0.1), (-0.15, 0, 0.04), (-0.08, 0, 0.03)], 0.012, MUSTARD, sides=6)
            with m.at(z=0.15):
                m.ball(0.02, PLUM, sides=7)
            for x, y in ((0.17, 0.05), (-0.14, 0.12), (-0.05, -0.18)):
                with m.at(x, y):
                    f.cup(m, CREAM)
        for i, _ in enumerate(f.around(m, 0.66, (20, 110, 200, 290))):
            d.cushion(m, (MUSTARD, SAGE, "#d9806a", "#7fa9c4")[i], 0.19)
            m.spot("drink", z=0.1)

    # Two armchairs by a lamp.
    with m.at(2.2, -0.35, turn=-70):
        f.sofa(m, 1, "#d9806a", "read", dark="#a8543f", wood=OAK_DARK)
    with m.at(2.3, -1.35, turn=-110):
        f.sofa(m, 1, MUSTARD, "read", dark="#a87820", wood=OAK_DARK)
    with m.at(2.72, -0.85):
        d.lamp_table(m, OAK)

    # A game of towers on a square table.
    with m.at(0.55, -1.5):
        f.table(m, 0.6, 0.5, OAK, leg=OAK_DARK)
        with m.at(z=f.TABLE):
            m.box(0.36, 0.36, 0.015, CREAM)
            for k in range(8):
                a, size = k * 2.4, 0.035 + 0.012 * (k % 3)
                with m.at(0.13 * math.cos(a), 0.13 * math.sin(a), 0.015):
                    m.cyl(size * 0.7, size * 1.6, PLUM if k % 2 else SAGE, sides=8)
        for s in (-1, 1):
            with m.at(s * 0.52):
                f.stool(m, MUSTARD, "game", turn=-s * 90, leg=OAK_DARK)

    # Plants and paper lanterns hanging from the beams, and things on the walls.
    for i, (x, y) in enumerate(((-2.2, 0.75), (-0.2, 1.0))):
        with m.at(x, y, H - 0.02):
            f.hanging_lamp(m, 0.24, MUSTARD, size=0.13)
        with m.at(x + 0.6, y + 0.3, H - 0.4):
            m.cyl(0.006, 0.4, OAK_DARK, sides=4)
            d.fern(m, 0.26, pot=(PLUM, SAGE)[i])
    f.string_lights(m, [(-3.1, 2.0, 1.78), (-0.9, 2.0, 1.8), (1.9, 2.0, 1.78)], ("#ffe08a", "#ffc46a"))
    for s, y, kind, sky in (
        (-1, 0.7, "hills", "#f4d8b0"),
        (-1, -1.2, "boat", "#bfe0ee"),
        (1, 0.9, "fish", "#d8e4c8"),
        (1, -0.9, "hills", "#cfd8f0"),
    ):
        with m.at(s * W / 2, y, 1.25, turn=-s * 90):
            d.poster(m, 0.6, 0.5, sky, kind, border=OAK_DARK, color="#d9806a")
    for x, y, seed in ((-2.9, -1.8, 0), (-0.55, -1.85, 2), (1.75, -1.9, 4)):
        with m.at(x, y, turn=seed * 20):
            d.book_pile(m, SPINES[seed:] + SPINES[:seed], 4)
    for x, y in ((2.95, 0.6), (-2.95, 0.3), (2.95, -2.0)):
        with m.at(x, y):
            d.fern(m, 0.36, pot=PLUM)
    with m.at(0.75, -0.3):
        d.chat(m)
