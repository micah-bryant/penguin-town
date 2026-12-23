"""Above the coffee shop: on one side the newspaper is printed, on the other there are sofas and bean games."""

import math

import decor as d
import furniture as f
from furniture import D, H, W

BROWN, PLASTER, DARK = "#8f6b58", "#bba99e", "#4a2c20"
SAND, CARPET, CARPET_LINE = "#d8c8a0", "#8e2326", "#b9802f"
SOFA, SOFA_DARK = "#a83a26", "#6f2418"
LEATHER, LEATHER_DARK = "#c9a83f", "#8f7426"
PRESS, PRESS_DARK = "#5b5c6e", "#34343e"
SPLIT = 0.1
"""Where the carpet ends and the sand-colored floor begins."""
OFFICE = 0.14
"""How high the floor of the writers' corner is."""
SPINES = ("#b8503c", "#3f6f8f", "#d98a2e", "#6b8f5a", "#7a5a94", "#d9d2c0", "#2f4a5c")


def carpet(m, front, back):
    """Red, with golden lines that cross, on the left side."""
    left, right = -W / 2, SPLIT
    with m.at((left + right) / 2, (front + back) / 2, 0.002):
        f.flat(m, right - left, back - front, CARPET)
    for slope in (-0.62, 0.62):
        for k in range(-4, 6):
            c = k * 0.95 - 0.4 - slope * (left + right) / 2
            ends = sorted(max(left, min(right, (y - c) / slope)) for y in (front, back))
            (x1, y1), (x2, y2) = ((x, slope * x + c) for x in ends)
            if x2 - x1 > 0.1:
                m.sheet([[(x1, y1 + t, 0.005), (x2, y2 + t, 0.005)] for t in (-0.03, 0.03)], CARPET_LINE)


def newspaper(m):
    """Lies on the origin, readable from -Y."""
    m.box(0.22, 0.27, 0.02, "#f2f2ee")
    with m.at(0, 0.09, 0.021):
        f.flat(m, 0.17, 0.035, PRESS_DARK)
    with m.at(-0.045, -0.03, 0.021):
        f.flat(m, 0.08, 0.11, "#a9adb5")
    for k in range(4):
        with m.at(0.05, 0.01 - k * 0.03, 0.021):
            f.flat(m, 0.07, 0.012, "#7c8089")


def belt(m, length, papers):
    """Runs along +X from the origin, carrying newspapers."""
    with m.at(length / 2):
        m.box(length, 0.44, 0.07, PRESS)
        for s in (-1, 1):
            with m.at(0, s * 0.23, -0.02):
                m.box(length, 0.03, 0.13, PRESS_DARK)
    for i in range(papers):
        with m.at((i + 0.5) * length / papers, 0, 0.07, turn=-6 + i * 5):
            newspaper(m)


def printing_press(m):
    """Papers come in through the window, go under the roller and land in a bin."""
    with m.at(-3.05, -0.55, 0.64, turn=-42, lean=10):
        belt(m, 1.6, 4)
    for x, y, h in ((-2.75, -0.85, 0.5), (-2.2, -1.35, 0.42)):
        with m.at(x, y):
            m.box(0.1, 0.1, h, PRESS_DARK)
    with m.at(-1.72, -1.68):
        m.box(0.34, 0.62, 0.5, PRESS_DARK, bevel=0.02)
        with m.at(0, -0.34, 0.55), m.at(tilt=-90):
            m.cyl(0.13, 0.68, PRESS, sides=12)
    with m.at(-1.55, -1.7, 0.26):
        belt(m, 1.15, 3)
    for x in (-1.3, -0.6):
        with m.at(x, -1.7):
            m.box(0.08, 0.36, 0.26, PRESS_DARK)
    with m.at(-0.18, -1.7):
        m.box(0.42, 0.5, 0.03, PRESS_DARK)
        for s in (-1, 1):
            with m.at(s * 0.2):
                m.box(0.03, 0.5, 0.24, PRESS)
            with m.at(0, s * 0.24):
                m.box(0.42, 0.03, 0.24, PRESS)
        with m.at(0, 0, 0.08, turn=12):
            newspaper(m)
    for k in range(4):
        with m.at(-2.75, -1.85, k * 0.025, turn=k * 9 - 12):
            newspaper(m)


def bookcase(m, w, h, rows):
    """Against a wall, facing -Y, full of books."""
    for x in (-w / 2, w / 2):
        with m.at(x, -0.15):
            m.box(0.05, 0.3, h, DARK)
    with m.at(0, -0.02):
        m.box(w, 0.03, h, DARK)
    for j in range(rows + 1):
        with m.at(0, -0.15, 0.04 + (h - 0.07) * j / rows):
            m.box(w + 0.04, 0.31, 0.03, "#7a4c34")
            if j < rows:
                with m.at(-w * 0.1 + 0.2 * w * (j % 2), 0, 0.03):
                    f.books(m, w * 0.7, SPINES[j * 3 % 7 :] + SPINES[: j * 3 % 7], h=h / rows * 0.6)


def mancala(m):
    """A stool with a board full of little pits."""
    m.cyl(0.1, 0.02, f.METAL_DARK, sides=10)
    m.cyl(0.03, 0.2, f.METAL_DARK, sides=7)
    with m.at(z=0.18):
        m.cyl(0.21, 0.06, "#8a5348", sides=18)
    with m.at(z=0.24):
        m.box(0.36, 0.17, 0.045, "#f0a326", bevel=0.02)
        for i in range(5):
            for s in (-1, 1):
                with m.at(-0.11 + i * 0.055, s * 0.04, 0.046):
                    m.cyl(0.019, 0.003, "#a8621a", sides=7)


def fan(m):
    """Hangs from a ceiling that isn't drawn."""
    m.cyl(0.02, 0.3, DARK, sides=6)
    m.cyl(0.08, 0.08, DARK, sides=10)
    with m.at(z=-0.04):
        m.ball(0.07, "#ffe9a8", scale=(1, 1, 0.6), sides=9, material="glow")
    for k in range(4):
        with m.at(0, 0, 0.04, turn=k * 90 + 20), m.at(0.27):
            m.box(0.36, 0.13, 0.015, "#6b5646")


def build(m):
    f.floor(m, (SAND,), tile=W)
    f.walls(
        m,
        BROWN,
        DARK,
        door=(1.95, 0.62, 1.2),
        side="#82503a",
        hall="#5a2230",
        windows=(f.Window("left", 0.85, 0.5, 0.85, 1.1, arch=0.42), f.Window("left", -0.5, 0.5, 0.85, 1.1, arch=0.42)),
    )
    m.aisle((2.2, 0.6), (0.5, 0.35), (0.3, 0.0), (-0.55, -0.05))
    m.side_way("sofa", (2.3, 0.55), (2.44, -0.5), (2.44, -1.0), (2.44, -1.5))
    m.side_way("games", (0.6, -0.55), (1.45, -0.72))
    m.side_way("press", (-0.6, -0.1), (-1.1, -0.3))
    # Up the slope and around the writers' desk. It ends a little high, to be as high as the seat there.
    m.stairs("desk", (-0.65, 0.3), (-0.7, 0.75, OFFICE), (-0.7, 1.5, OFFICE + 0.03))
    m.way_to("coffeeShop", 1.95, 2.0, 0.6)
    carpet(m, -D / 2, 0.3)
    with m.at((SPLIT - W / 2) / 2, (0.72 + D / 2) / 2):
        m.box(W / 2 + SPLIT, D / 2 - 0.72, OFFICE, "#5f7f74")
    with m.at(z=OFFICE):
        carpet(m, 0.72, D / 2)
    m.sheet([[(-W / 2, 0.3, 0.004), (SPLIT, 0.3, 0.004)], [(-W / 2, 0.72, OFFICE), (SPLIT, 0.72, OFFICE)]], "#6f9488")
    for x, y in ((SPLIT, 0.72), (SPLIT, 0.3)):  # a short rail beside the slope
        with m.at(x, y):
            m.cyl(0.045, 0.46 if y > 0.5 else 0.34, DARK, sides=8)
            with m.at(z=0.48 if y > 0.5 else 0.36):
                m.ball(0.06, DARK, sides=8)
    m.tube([(SPLIT, 0.72, 0.4), (SPLIT, 0.3, 0.28)], 0.03, DARK, sides=6)
    for s in (-1, 1):
        with m.at(s * W / 2, 0, turn=-s * 90):
            f.bricks(m, 4.2, 1.8, "#a06a4c", 14, seed=s * 3)
    with m.at(1.95, D / 2 - 0.05, 1.27):  # a wooden fan over the door
        m.slab([(0.4 * math.cos(a), 0.34 * math.sin(a)) for a in (math.pi * k / 10 for k in range(11))], 0.05, DARK)
        for k in range(1, 5):
            a = math.pi * k / 5
            m.tube([(0, -0.01, 0.02), (0.33 * math.cos(a), -0.01, 0.28 * math.sin(a))], 0.014, "#7a4c34", sides=4)

    # The writers' corner: pictures over a desk with a typewriter, books and a filing cabinet.
    with m.at(-1.4, D / 2 - 0.01, 0.45):
        m.box(2.9, 0.02, H - 0.65, PLASTER)
    for x, z, w, h, kind, sky, color in (
        (-1.95, 1.4, 0.34, 0.4, "fish", "#ffffff", "#d94b8a"),
        (-1.45, 1.45, 0.5, 0.36, "hills", "#e9f4fb", "#3f78c4"),
        (-0.95, 1.45, 0.34, 0.36, "penguin", "#f6e9c0", "#d9382c"),
        (-1.6, 1.03, 0.46, 0.32, "boat", "#bfe6f7", "#3f78c4"),
        (-0.95, 1.0, 0.32, 0.4, "penguin", "#ffffff", "#3f9a5a"),
    ):
        with m.at(x, D / 2 - 0.02, z):
            d.poster(m, w, h, sky, kind, border="#9a6a3a", color=color)
    with m.at(-1.45, D / 2 - 0.02, 1.75):
        f.sign(m, "OUR ART", 0.6, 0.17, "#f4f4fa", "#2f56a8", border="#9a6a3a", size=0.075)
    with m.at(-2.98, 0.0, turn=90):
        m.box(0.4, 0.34, 0.62, "#7d6f86", bevel=0.01)
        for z in (0.06, 0.34):
            with m.at(0, -0.175, z):
                m.box(0.34, 0.02, 0.24, "#93859c")
                with m.at(0, -0.02, 0.12):
                    m.box(0.12, 0.02, 0.03, "#5a6f7c")
        with m.at(z=0.62):
            d.book_pile(m, ("#7a3f8a",), 1)
    with m.at(z=OFFICE):
        with m.at(-2.55, D / 2):
            bookcase(m, 1.0, 0.95, 2)
            with m.at(-0.2, -0.16, 0.96):
                d.book_pile(m, ("#d98a2e", "#3f7f78", "#d9d2c0"), 3)
            with m.at(0.22, -0.16, 0.96):
                d.book_pile(m, ("#4f8a3a", "#2f5c3a"), 2)
        with m.at(-1.35, 1.2):
            f.table(m, 0.95, 0.46, "#7a4c34", leg=DARK)
            with m.at(z=f.TABLE):
                with m.at(-0.08):
                    m.box(0.5, 0.34, 0.008, "#4f6b3a")
                with m.at(-0.1, 0.02):
                    m.box(0.24, 0.17, 0.07, "#3d4654", top=(0.9, 0.5), bevel=0.01)
                    with m.at(0, 0.03, 0.06):
                        m.box(0.16, 0.01, 0.1, f.PAPER)
                with m.at(0.32, 0.04):
                    m.cyl(0.05, 0.015, f.GOLD, sides=9)
                    m.tube([(0, 0, 0.01), (0.02, 0, 0.14), (-0.06, 0, 0.18)], 0.012, f.GOLD, sides=5)
                    with m.at(-0.1, 0, 0.14):
                        m.box(0.14, 0.06, 0.035, f.GOLD, top=(0.8, 0.5))
        with m.at(-1.35, 1.62):
            f.sofa(m, 1, LEATHER, "study", dark=LEATHER_DARK, wood=DARK)
            with m.at(0, 0.17, 0.4, tilt=-12):
                m.box(0.4, 0.1, 0.3, LEATHER, bevel=0.04)
        with m.at(-0.45, 1.95):
            m.cyl(0.12, 0.025, DARK, sides=8)
            m.cyl(0.02, 0.85, DARK, sides=6)
            for k in range(3):
                with m.at(0, 0, 0.78, turn=k * 120 + 30):
                    m.tube([(0, 0, 0), (0.11, 0, 0.03), (0.13, 0, 0.1)], 0.013, DARK, sides=4)
            with m.at(-0.1, -0.06, 0.84):
                d.hat(m, "#d978a8")
        with m.at(-0.35, 1.1):
            m.box(0.36, 0.32, 0.24, "#a8835c", bevel=0.01)
            with m.at(z=0.24):
                d.fern(m, 0.34, leaf="#5f8a5c")

    # The press, its proofs on a board, and the reporters.
    printing_press(m)
    with m.at(-2.0, -0.42, turn=40):
        for s in (-1, 1):
            m.tube([(s * 0.3, 0, 0.7), (s * 0.34, 0, 0)], 0.02, DARK, sides=5)
            m.tube([(s * 0.3, 0, 0.5), (s * 0.3, 0.22, 0)], 0.016, DARK, sides=5)
        with m.at(0, 0, 0.5):
            f.frame(m, 0.76, 0.5, DARK, "#b59a78")
            with m.at(-0.18, -0.045, -0.16):
                m.box(0.2, 0.006, 0.3, "#a8483a")
            with m.at(0.14, -0.045, -0.18):
                m.box(0.26, 0.006, 0.36, "#f4f4f0")
                with m.at(0, -0.005, 0.06):
                    m.box(0.18, 0.004, 0.18, "#8d929b")
            with m.at(0.14, -0.06, 0.13):
                m.text("LOST", 0.07, "#2c2c34", depth=0.008, bold=0.01, width=0.2)
    for x in (-1.35, -0.85):
        with m.at(x, -0.95):
            f.stool(m, "#8a6238", "read", leg=f.METAL_DARK)
    with m.at(-0.2, -0.85, turn=-90):
        f.table(m, 0.8, 0.42, "#7a4c34", leg=DARK)
        with m.at(0.05, 0.08, f.TABLE, turn=180), m.at(turn=180):
            f.screen(m, 0.28, 0.2)
        with m.at(0.02, -0.12, f.TABLE):
            m.box(0.24, 0.08, 0.015, "#4f6f8a")
        with m.at(-0.28, 0.08, f.TABLE):
            d.flowers(m, ("#4f8a3a", "#6fae45"), h=0.14)
        with m.at(0, -0.34, turn=180):
            f.chair(m, "#7a4c34", "study", frame=DARK)

    # A half-open partition between the two sides.
    for y1, y2, high in ((D / 2 - 0.05, 1.0, H - 0.1), (-0.45, -1.25, 0.85)):
        for y in (y1, y2):
            with m.at(SPLIT, y):
                m.box(0.16, 0.12, high, "#a88a70")
        for z in (high * 0.45, high * 0.7, high - 0.08):
            with m.at(SPLIT, (y1 + y2) / 2, z):
                m.box(0.14, y1 - y2, 0.07, "#a88a70")
    for k in range(5):
        with m.at(SPLIT, 1.18 + k * 0.2, H * 0.62, tilt=20):
            m.box(0.14, 0.04, 0.62, "#86664f")

    # The news desk, below the name of the paper.
    with m.at(1.0, D / 2, 1.42):
        with m.at(0, -0.01), m.at(tilt=90):
            m.cyl(0.42, 0.03, "#44545c", sides=20)
        for s in (-1, 1):
            m.slab([(s * 0.1, 0.2), (s * 0.34, 0.3), (s * 0.3, 0.5), (s * 0.16, 0.42)][::s], 0.03, f.GOLD, back_face=True)
        with m.at(0, -0.02):
            f.sign(m, "ICE NEWS", 0.95, 0.36, "#f4f4f0", "#22262e", border="#5f7a7c", size=0.15)
    with m.at(0.85, 2.0):
        f.table(m, 1.15, 0.3, "#7a4c34", leg=DARK)
        with m.at(-0.1, 0.03, f.TABLE):
            f.screen(m)
        with m.at(-0.42, 0, f.TABLE):
            f.cup(m, "#c22f2f")
        with m.at(0.36, 0, f.TABLE):
            d.book_pile(m, ("#a8623a",), 1)
    with m.at(0.95, 1.05):
        for k in range(5):
            a = math.radians(-64 + k * 32)
            with m.at(0.62 * math.sin(a), 0.28 - 0.42 * math.cos(a), turn=math.degrees(a) * 0.8):
                f.counter(m, 0.34, 0.26, "#7a4c34", DARK, h=0.36)
        with m.at(0.3, -0.06, 0.36, turn=-30):
            f.telephone(m)
        with m.at(-0.3, -0.06, 0.36):
            f.cup(m, "#6a3f9a")
        with m.at(0, -0.14, 0.37):
            d.papers(m, 1)
        d.staff(m, 0, 0.3)

    # Sofas, a table with a book, and games on stools.
    with m.at(2.88, 0.55, turn=-90):
        f.sofa(m, 3, SOFA, "read", dark=SOFA_DARK, wood=DARK)
    with m.at(2.85, -1.5, turn=-78):
        f.sofa(m, 2, SOFA, "read", dark=SOFA_DARK, wood=DARK)
    with m.at(2.85, -0.55):
        f.round_table(m, 0.22, "#7a4c34", leg=DARK)
        with m.at(0.05, 0.05, f.TABLE):
            d.book_pile(m, ("#d98a2e", "#d9d2c0"), 2)
    with m.at(2.95, -0.3):
        d.fern(m, 0.4, leaf="#5f8a5c", pot="#a8623a")
    with m.at(W / 2, 0.75, 1.3, turn=-90):
        f.frame(m, 0.75, 0.8, "#b59a78", "#e3d3ae")
        with m.at(0, -0.05, 0.22):
            m.text("MANCALA", 0.12, "#5a3a24", depth=0.008, bold=0.012, width=0.69)
        for k in range(4):
            with m.at(-0.05 * (k % 2), -0.046, 0.05 - k * 0.1):
                m.box(0.5 - 0.08 * (k % 2), 0.005, 0.025, "#7a5a3c")
    for x, y, sides in ((1.3, -0.3, (-1, 1)), (0.85, -1.05, (-1, 1)), (1.8, -1.0, (1,)), (1.35, -1.75, ())):
        with m.at(x, y):
            mancala(m)
            m.spot("mancala", 0, 0, 0.27)
            for s in sides:
                with m.at(s * 0.38):
                    m.spot("game", turn=-s * 90)
    for x in (-2.55, 2.75):  # fans, hanging from a beam each
        m.tube([(x, D / 2, H), (x, 1.35, H)], 0.04, DARK, sides=4)
        with m.at(x, 1.35, H):
            fan(m)
    with m.at(W / 2 - 0.02, 1.75, 1.5, turn=-90):
        d.wall_lamp(m)
    m.spot("browse", -2.45, 1.45, OFFICE, turn=180)
    with m.at(1.75, 0.15):
        d.chat(m)
