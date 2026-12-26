"""Under the roof of the ski lodge, full of finds: a tree grows through it, and there are games on a green rug."""

import math

import decor as d
import furniture as f
import plants
import rough as r
from furniture import D, H, W
from models.pet import fluffball

WALL, BEAM, BEAM_DARK = "#8d7f72", "#7a5a38", "#4d3525"
PLANKS, PALE = ("#7f6a4c", "#8a7454", "#756145"), ("#cdb67c", "#c2aa70", "#d6c088")
TEAL, TEAL_DARK = "#7fa8a0", "#567f78"
ORANGE, ORANGE_DARK = "#b5652e", "#7f431c"
STONE, STONE_DARK = "#9a97a0", "#77747e"
PURPLE, GREEN = "#6a4a94", "#3f7a52"
LIFT = 0.15


TREE = (2.45, 1.62, LIFT)
CROWN = (
    ((-1.02, -0.08, 1.68), (0.5, 0.42, 0.36)),
    ((-0.74, -0.12, 1.47), (0.38, 0.34, 0.24)),
    ((-0.5, 0, 1.68), (0.36, 0.32, 0.24)),
    ((-0.15, 0, H + 0.36), (0.5, 0.42, 0.32)),
    ((0.12, 0.05, H + 0.2), (0.4, 0.36, 0.26)),
    ((0.42, -0.16, 1.26), (0.4, 0.34, 0.32)),
    ((0.52, -0.12, 1.06), (0.32, 0.28, 0.24)),
)
"""Where the tree stands, and its clumps of leaves around its foot, each its middle and its size."""


def tree(m):
    """Comes up through the floor and leans out over the room."""
    for a in (20, 130, 205, 250, 320):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        plants.bough(m, [(0.08 * c, 0.08 * s, 0.22, 0.09), (0.21 * c, 0.21 * s, 0.07, 0.07), (0.4 * c, 0.4 * s, -0.02, 0.03)], seed=a)
    trunk = ((0, 0.25, -0.02), (0.02, 0.19, 0.25), (0.01, 0.165, 0.6), (-0.02, 0.16, 0.95), (-0.12, 0.15, 1.45), (-0.1, 0.12, H + 0.3))
    plants.bough(m, [(x, 0, z, r) for x, r, z in trunk], sides=22)
    plants.bough(m, [(-0.03, 0, 1.08, 0.1), (-0.4, -0.05, 1.4, 0.075), (-0.7, -0.07, 1.52, 0.06), (-1.0, -0.08, 1.64, 0.035)], seed=1)
    plants.bough(m, [(-0.36, -0.04, 1.38, 0.05), (-0.45, 0, 1.55, 0.03), (-0.5, 0, 1.66, 0.02)], seed=2, sides=8)
    plants.bough(m, [(0.02, 0, 0.88, 0.07), (0.25, -0.09, 1.05, 0.05), (0.42, -0.14, 1.22, 0.03)], seed=3)
    with m.at(0.03, -0.165, 0.62, tilt=90):  # a knot
        r.cut_end(m, 0.055, "#b98c5a")
    plants.clumps(m, CROWN, ("#256a33", "#8ad468"), leaf=0.06)
    m.tube([(-0.5, -0.06, 1.42), (-0.5, -0.06, 1.0)], 0.012, "#d9c08a", sides=6)  # a sign on a rope
    with m.at(-0.5, -0.06, 0.75, lean=25):
        m.slab(
            [(-0.07, 0.3), (-0.07, 0.12), (-0.14, 0.12), (0, -0.06), (0.14, 0.12), (0.07, 0.12), (0.07, 0.3)],
            0.03,
            "#dcc794",
            back_face=True,
        )


def rocking_horse(m):
    """Gray, with a green saddle, facing -X."""
    for y in (-0.12, 0.12):
        m.tube([(-0.36, y, 0.12), (-0.2, y, 0.03), (0, y, 0.0), (0.2, y, 0.03), (0.36, y, 0.12)], 0.025, STONE_DARK, sides=5)
        for x in (-0.17, 0.17):
            m.tube([(x * 1.2, y, 0.03), (x, y * 0.6, 0.3)], 0.032, STONE, sides=5)
    with m.at(0, 0, 0.36):
        m.ball(0.16, STONE, scale=(1.5, 0.8, 0.8), sides=10)
        with m.at(0.02, 0, 0.1):
            m.box(0.2, 0.22, 0.04, "#8a8a3a", bevel=0.015)
    m.tube([(-0.17, 0, 0.4), (-0.28, 0, 0.6)], 0.075, STONE, sides=7)
    with m.at(-0.35, 0, 0.62, lean=-25):
        m.ball(0.1, STONE, scale=(1.5, 0.8, 0.85), sides=9)
    for k in range(4):
        with m.at(-0.14 - k * 0.04, 0, 0.48 + k * 0.07):
            m.ball(0.05, "#3f5f4a", sides=6)


def pizza_box(m):
    m.box(0.36, 0.36, 0.06, "#b9b6b2", bevel=0.008)
    with m.at(0.02, 0, 0.061):
        m.sheet([[(-0.12, -0.1, 0), (0.1, -0.1, 0)], [(-0.01, 0.12, 0), (-0.005, 0.12, 0)]], "#8d8a88")


def octopus(m):
    """A huge plush one, slumped in the corner."""
    with m.at(0, 0, 0.26):
        m.ball(0.3, PURPLE, scale=(1, 0.95, 1.05), sides=13)
    for s in (-1, 1):
        with m.at(0.2, s * 0.1 + 0.08, 0.36):
            m.ball(0.045, "#ffffff", sides=7)
            with m.at(0.03):
                m.ball(0.022, "#22222a", sides=6)
    for a in (-70, -35, 0, 35, 70, 110):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.tube(
            [(0.2 * c, 0.2 * s, 0.12), (0.4 * c, 0.4 * s, 0.07), (0.52 * c, 0.52 * s, 0.1), (0.58 * c, 0.58 * s, 0.17)],
            0.06,
            "#7a5aa6",
            sides=6,
        )


def carpet_roll(m):
    """Lies along X."""
    with m.at(-0.5, 0, 0.17, lean=90):
        m.cyl(0.17, 1.0, "#b8432e", sides=12)
        for z in (0.0, 0.94):
            with m.at(z=z):
                m.cyl(0.178, 0.06, f.GOLD, sides=12)
        with m.at(z=0.42):
            m.cyl(0.18, 0.12, "#9a6f5c", sides=12)


def finds(m):
    """A crown, a globe, a little dinosaur, books, a spyglass and more along a bench 2.3 wide, in the order they stand."""
    with m.at(-1.0):
        m.lathe([(0.11, 0), (0.12, 0.08), (0.1, 0.08), (0, 0.03)], f.GOLD, sides=12)
        for k in range(6):
            a = math.tau * k / 6
            with m.at(0.11 * math.cos(a), 0.11 * math.sin(a), 0.07):
                m.cyl(0.03, 0.09, f.GOLD, top=0.004, sides=4)
    with m.at(-0.72):
        m.cyl(0.06, 0.02, f.WOOD_DARK, sides=9)
        m.cyl(0.012, 0.06, f.GOLD, sides=5)
        with m.at(z=0.15):
            m.ball(0.1, "#4f9fc4", sides=11)
            for a, z in ((200, 0.03), (290, -0.02), (330, 0.05)):
                with m.at(0.075 * math.cos(math.radians(a)), 0.075 * math.sin(math.radians(a)), z):
                    m.ball(0.04, "#6a9a4a", scale=(1, 1, 1.2), sides=6)
    with m.at(-0.42):
        m.ball(0.08, GREEN, scale=(1.4, 0.8, 1), sides=8)
        m.tube([(0.07, 0, 0.04), (0.14, 0, 0.16), (0.2, 0, 0.2)], 0.028, GREEN, sides=6)
        m.tube([(-0.07, 0, 0.03), (-0.2, 0, 0.01)], 0.022, GREEN, sides=5)
    d.book_pile(m, ("#3f5f4a", "#5a6a5a", "#4f5a66"), 3)
    with m.at(0.2, 0, 0.05, lean=80, turn=-25):
        m.cyl(0.035, 0.2, "#3a3a46", top=0.055, sides=9)
    with m.at(0.5, 0, 0.1):
        m.ball(0.1, f.GOLD, sides=9)
        for k in range(8):
            a = math.tau * k / 8
            m.tube(
                [(0.08 * math.cos(a), -0.02, 0.08 * math.sin(a)), (0.14 * math.cos(a), -0.02, 0.14 * math.sin(a))], 0.018, f.GOLD, sides=4
            )
    with m.at(0.78):
        m.lathe([(0.07, 0), (0.09, 0.1), (0.05, 0.2), (0.06, 0.26), (0, 0.3)], STONE_DARK, sides=9)
    with m.at(1.04, 0.05, 0.14, tilt=-14):  # a footprint in stone
        m.ball(0.17, STONE, scale=(0.9, 0.3, 1.1), sides=10)
        for x, z in ((0, -0.03), (-0.07, 0.07), (0, 0.1), (0.07, 0.07)):
            with m.at(x, -0.045, z):
                m.ball(0.035, STONE_DARK, scale=(1, 0.4, 1.2), sides=6)


def pin_board(m, w, h, seed):
    """Full of notes about mysteries."""
    f.frame(m, w, h, BEAM_DARK, "#a98a60")
    for i, color in enumerate(("#3f5f7a", "#d9d2c0", "#8fbfe0", "#c9b48a", "#5a8fae", "#e6dfc8")):
        x, z = (-0.32 + 0.32 * (i % 3)) * w, (0.2 if i < 3 else -0.2) * h
        with m.at(x, -0.045, z - 0.1 * h), m.at(lean=(i * 37 + seed) % 24 - 12):
            m.box(w * 0.25, 0.006, h * 0.32, color)


def flower_frame(m):
    """A thick frame with lobes around a round window, and panes in the shape of a fir tree."""
    n = 56

    def around(r, lobes=0.0, y=0.0):
        points = []
        for k in range(n + 1):
            a = math.tau * k / n
            out = r + lobes * abs(math.sin(a * 4 + 0.4)) * (1 if math.sin(a) > -0.35 else 0.15)
            points.append((out * math.cos(a), y, out * math.sin(a)))
        return points

    for inner, outer, color in (
        (around(0.47, y=-0.05), around(0.68, 0.13, -0.03), BEAM_DARK),
        (around(0.45, y=-0.07), around(0.54, 0.05, -0.06), BEAM),
    ):
        m.sheet([outer, inner], color)
    tree = [(0, 0.46), (0.14, 0.2), (0.07, 0.2), (0.22, -0.04), (0.1, -0.04), (0.28, -0.26), (0.05, -0.26), (0.05, -0.45)]
    for s in (-1, 1):
        m.tube([(s * x, -0.03, z) for x, z in tree], 0.014, BEAM_DARK, sides=4)
        m.tube([(s * 0.28, -0.03, -0.26), (s * 0.44, -0.03, -0.1)], 0.014, BEAM_DARK, sides=4)


def bean_board(m):
    """A round table with a big upright board full of holes, for four in a row."""
    f.round_table(m, 0.22, "#8a9a4a", leg=BEAM_DARK)
    with m.at(z=f.TABLE):
        m.box(0.4, 0.04, 0.32, "#dca83a")
        for s in (-1, 1):
            with m.at(s * 0.19):
                m.slab([(-0.03, 0), (0.03, 0), (0.0, 0.3)], 0.14, "#b98a2a", back_face=True)
        for k in range(12):
            with m.at(-0.135 + (k % 4) * 0.09, -0.021, 0.08 + (k // 4) * 0.085, tilt=90):
                m.cyl(0.028, 0.004, ("#d9382c", "#4a3418", "#fff4d8", "#4a3418")[k * 5 % 4], sides=7)


def build(m):
    f.floor(m, PLANKS, tile=0.34, planks=True)
    f.walls(m, WALL, BEAM_DARK, windows=(f.Window("back", -0.15, 0.78, 1.0, 1.0, bars=(0, 0)),))
    with m.at(-0.15, D / 2 - 0.05, 1.28):
        flower_frame(m)
    with m.at(2.35, D / 2 - 0.02):  # a light alcove behind the tree, with a round window
        m.box(1.5, 0.03, H, "#c9ae78")
        with m.at(-0.42, -0.02, 1.15, tilt=90):
            m.cyl(0.27, 0.03, "#8a5a34", sides=18)
            with m.at(z=0.03):
                m.cyl(0.2, 0.006, "#8fd0f4", sides=18, material="glow")
    # The gable, under heavy beams that follow the roof.
    with m.at(0, D / 2, H + 0.05):
        m.slab([(-W / 2, 0), (W / 2, 0), (0, 0.62)], 0.1, WALL)
    for y, size in ((D / 2 - 0.1, 0.18), (1.72, 0.22)):
        for s in (-1, 1):
            with m.at(s * 1.62, y, H + 0.36, lean=s * 11):
                m.box(3.36, size * 0.8, size, BEAM_DARK)
                with m.at(0, -size * 0.4, 0):
                    m.box(3.36, 0.03, size * 0.45, BEAM)
    with m.at(0, 1.74, H + 0.5):
        m.box(0.2, 0.26, 0.42, "#a5804a", top=(1.35, 1))
    for x in (-1.75, 1.5):
        with m.at(x, D / 2 - 0.06):
            m.box(0.16, 0.14, H + 0.2, BEAM)

    # A higher floor of pale boards: by the window, and on past the tree to the map table.
    for x1, x2, y1, y2 in ((-1.6, 1.0, 0.72, D / 2), (1.0, W / 2, -1.28, D / 2)):
        with m.at((x1 + x2) / 2, (y1 + y2) / 2):
            m.box(x2 - x1, y2 - y1, LIFT - 0.01, "#8f7a4c")
            count = round((y2 - y1) / 0.21)
            for k in range(count):
                with m.at(0, (y1 - y2) / 2 + (k + 0.5) * (y2 - y1) / count, LIFT - 0.01):
                    m.box(x2 - x1, (y2 - y1) / count - 0.012, 0.01, PALE[k * 5 % 3])
    with m.at(-0.38, 0.64):
        m.box(2.44, 0.16, LIFT / 2, PALE[1])
    with m.at(0.92, -0.32):
        m.box(0.16, 1.92, LIFT / 2, PALE[1])
    for x, y, turn in ((0.86, 0.78, 90), (0.98, -0.02, 0), (-1.5, 0.82, 35)):  # short wooden rails at the steps
        with m.at(x, y, turn=turn):
            for k in (-0.17, 0.17):
                with m.at(k):
                    m.box(0.06, 0.06, 0.36, BEAM_DARK)
            with m.at(z=0.34):
                m.box(0.52, 0.09, 0.07, BEAM)

    # The way down is through the floor, beside the tree.
    with m.at(1.5, 0.35, LIFT):
        f.hatch(m, 0.5, 0.75, ("#6b553c", "#57442f", "#403222", "#2a2118"))
        for x in (-0.16, 0.16):
            m.tube([(x, -0.22, 0), (x, -0.16, 0.38)], 0.022, "#c9a24a", sides=6)
        m.tube([(-0.16, -0.18, 0.26), (0.16, -0.18, 0.26)], 0.016, "#c9a24a", sides=5)
        f.rail(m, [(0.32, -0.38, 0), (0.36, 0, 0), (0.3, 0.36, 0), (0, 0.48, 0), (-0.28, 0.42, 0)], BEAM, h=0.28, r=0.03)
    m.aisle(
        (1.5, 0.62, -0.5), (1.5, -0.15, LIFT), (1.2, -0.35, LIFT), (0.62, -0.2), (0.4, 0.42), (-0.75, 0.42), (-1.44, 0.42), (-1.75, 0.42)
    )
    for name, x in (("findsa", -0.75), ("findsb", 0.37)):  # up the step
        m.side_way(name, (x, 0.62, 0.03), (x, 0.84, LIFT))
    m.side_way("chat", (1.5, -0.3, LIFT), (1.95, -0.36, LIFT))
    m.side_way("cushions", (-1.44, 0.3), (-1.44, -0.57), (-2.3, -0.6))
    m.side_way("chair", (-2.25, 0.3))
    m.way_to("skiLodge", 1.5, 0.3, 0.5)
    with m.at(-0.2, 1.98, LIFT):
        for s in (-1, 1):  # its ends come forward
            with m.at(s * 1.18, -0.34):
                m.box(0.3, 0.36, 0.3, "#6b4f34")
                with m.at(z=0.3):
                    m.box(0.36, 0.4, 0.04, "#c99a5c")
        m.box(2.6, 0.36, 0.3, "#6b4f34")
        with m.at(z=0.3):
            m.box(2.66, 0.42, 0.04, "#c99a5c")
            with m.at(z=0.04):
                finds(m)
    for x in (-1.28, 0.98):
        with m.at(x, D / 2 - 0.1, 1.22):
            m.box(0.48, 0.22, 0.035, BEAM)
            with m.at(z=0.035):
                if x < 0:  # a tusk, a duck and a helmet
                    with m.at(-0.16):
                        m.lathe([(0.045, 0), (0.04, 0.16), (0, 0.32)], "#e9e4d4", sides=8)
                    with m.at(0, 0, 0.05):
                        m.ball(0.055, "#f2c42e", scale=(1.2, 1, 0.9), sides=8)
                        with m.at(0.03, 0, 0.065):
                            m.ball(0.036, "#f2c42e", sides=7)
                    with m.at(0.15, 0, 0.06):
                        m.ball(0.085, "#2c3440", scale=(1.1, 1, 0.9), sides=9)
                else:  # potions and a green book
                    d.bottles(m, 3, ("#c86ad0", "#5fd0a8", "#e9d07a"))
                    with m.at(0.15):
                        m.box(0.14, 0.06, 0.22, "#2f8a5a")
    m.spot("browse", -0.75, 1.5, LIFT, turn=180)
    m.spot("browse", 0.35, 1.5, LIFT, turn=180)
    with m.at(-1.38, 1.0, LIFT):
        f.round_table(m, 0.16, GREEN, leg=BEAM_DARK)
        with m.at(z=f.TABLE):
            m.lathe([(0.055, 0), (0.05, 0.05), (0.034, 0.14), (0.052, 0.21), (0.04, 0.205), (0, 0.15)], "#8a4a94", sides=20)
            for k, (long, turn, lean, color) in enumerate(
                ((0.29, -30, 26, "#c43a6c"), (0.2, 65, 34, "#3f6cc8"), (0.16, -75, 36, "#d9a0c0"))
            ):
                with m.at(z=0.17):
                    plants.flower(m, long, 0.075, color, turn, lean, seed=k)
    with m.at(1.1, 1.3, LIFT):
        m.lathe([(0.17, 0), (0.15, 0.4), (0.07, 0.62), (0, 0.66)], STONE, sides=9)  # something under a sheet
    for k in range(2):  # pizza boxes, and one left open
        with m.at(0.72, 1.02, LIFT + k * 0.06, turn=k * 9 - 4):
            pizza_box(m)
    with m.at(-0.2, 0.95, LIFT, turn=14):
        pizza_box(m)
        with m.at(0, 0.18, 0.06, tilt=-62):
            m.box(0.36, 0.02, 0.36, "#a5a2a0")
    with m.at(*TREE):
        tree(m)
    # The left side: notes, a lamp on a desk and an armchair.
    for x, y, turn, w, seed in ((-2.45, D / 2, 0, 0.95, 3), (-W / 2, 1.2, 90, 0.75, 11)):
        with m.at(x, y, 1.25, turn=turn):
            pin_board(m, w, 0.62, seed)
    with m.at(-W / 2, 0.05, 1.2, turn=90):
        d.poster(m, 0.8, 0.6, "#6fb8dc", "hills", color="#d9d2c0")
    with m.at(-2.5, 1.92):
        f.counter(m, 0.95, 0.4, GREEN, "#2f5c42", panel="#386a4a", h=0.4)
        with m.at(-0.28, 0, 0.4):
            f.books(m, 0.26, ("#b5652e", PURPLE, "#8a4a3a"))
        with m.at(0.2, 0, 0.4), m.at(scale=0.8):
            m.lathe([(0.05, 0), (0.08, 0.08), (0.03, 0.18), (0, 0.18)], TEAL, sides=9)
            with m.at(z=0.18):
                m.lathe([(0.13, 0), (0.07, 0.16), (0, 0.16)], "#fff0b8", sides=10, material="glow")
                m.lamp(z=0.08, reach=1.1)
    with m.at(-1.93, 1.4):
        f.stool(m, PURPLE, leg=f.GOLD)
    with m.at(-2.1, 1.1):
        d.book_pile(m, (GREEN, "#2f5c42", GREEN), 3)
    with m.at(-2.72, 0.4, turn=60):
        f.sofa(m, 1, TEAL, "read", dark=TEAL_DARK, wood=TEAL_DARK)
        with m.at(0, 0.12, 0.42):
            m.box(0.36, 0.14, 0.05, "#c9c6c0", bevel=0.02)
    with m.at(-2.9, -0.15):
        d.lamp_table(m, GREEN)

    # Games on the green rug, with cushions around them.
    with m.at(-1.35, -0.6):
        f.rug(m, 1.5, 1.02, "#6fae3a", "#1f7a5f")
        for (x, y), colors in (
            ((-0.75, 0.4), (ORANGE, TEAL_DARK)),
            ((0.55, 0.42), (ORANGE, "#8a5a4a")),
            ((-0.45, -0.38), (TEAL_DARK, "#8a5a4a")),
            ((0.75, -0.34), ("#8a5a4a", ORANGE)),
        ):
            with m.at(x, y):
                bean_board(m)
                for s, color in zip((-1, 1), colors, strict=True):
                    with m.at(s * 0.4):
                        d.cushion(m, color, 0.15)
                        m.spot("game", z=0.1, turn=-s * 90)
    with m.at(-2.78, -0.98, turn=62):
        carpet_roll(m)
    with m.at(-2.75, -1.8, turn=25):
        octopus(m)
    for k in range(3):
        with m.at(-1.55, -1.92, k * 0.06, turn=k * 11 - 8):
            pizza_box(m)
    with m.at(-0.02, -1.6, turn=148, scale=1.25):
        f.sofa(m, 2, ORANGE, "read", dark=ORANGE_DARK, wood=ORANGE)
        with m.at(-0.1, 0.17, 0.36):  # a lace blanket over its back
            m.box(0.42, 0.2, 0.14, "#d9d6d0", bevel=0.03)
            for k in range(7):
                with m.at(-0.18 + k * 0.06, 0.1, 0.02):
                    m.ball(0.025, "#eeece8", sides=5)
    with m.at(0.62, -1.9):
        f.sack(m, 0.26, GREEN, "#f4efe0")
        with m.at(-0.02, -0.25, 0.2, tilt=-8):
            m.text("10", 0.15, "#f4efe0", depth=0.012)

    # A map of the sea on the table, and more finds along the right.
    with m.at(z=LIFT), m.at(2.0, -0.85, turn=12):
        f.table(m, 0.95, 0.75, "#a98450", leg=BEAM_DARK)
        with m.at(0.06, 0, f.TABLE):
            m.box(0.72, 0.62, 0.008, "#3f78a8")
            with m.at(0.12, -0.05, 0.009):
                m.ball(0.12, "#e9f2f6", scale=(1.2, 0.8, 0.06), sides=9)
            m.tube([(-0.28, -0.2, 0.012), (-0.2, 0.0, 0.012), (-0.05, 0.12, 0.012), (0.1, 0.05, 0.012)], 0.008, "#b8323a", sides=3)
        with m.at(-0.32, 0.22, f.TABLE):
            m.box(0.2, 0.16, 0.05, "#d98a2e")
        with m.at(-0.12, 0.28, f.TABLE + 0.05):
            m.ball(0.055, "#c8323a", sides=8)
        for x, y, color in ((0.12, 0.3, "#d9582e"), (-0.38, -0.2, "#4fc4c0")):
            with m.at(x, y, f.TABLE):
                m.cyl(0.04, 0.11, color, sides=9)
                m.tube([(0, 0, 0.1), (0.02, 0, 0.19), (0.06, 0, 0.2)], 0.008, "#ffffff", sides=4)
        for y in (-0.2, 0.22):
            with m.at(-0.68, y):
                f.stool(m, PURPLE, "study", turn=90, leg=f.GOLD)

    with m.at(0.55, -0.85, turn=20):
        for s in (-1, 1):
            with m.at(s * 0.1, 0, 0.01, lean=s * 6):
                m.box(0.2, 0.28, 0.02, "#e9e4d4")
        m.box(0.44, 0.32, 0.012, GREEN)
    with m.at(2.75, 0.02, LIFT, turn=-35):
        rocking_horse(m)
    with m.at(2.35, 0.62, LIFT), m.at(scale=0.8):  # a stone pet
        fluffball(m, "#8d9098")
    with m.at(2.85, -0.95, turn=-8):  # an anvil
        m.box(0.4, 0.3, 0.14, STONE_DARK, top=(0.6, 0.7))
        with m.at(z=0.14):
            m.box(0.2, 0.18, 0.12, STONE_DARK)
            with m.at(z=0.12):
                m.box(0.52, 0.26, 0.14, STONE, bevel=0.02)
    for y, z, kind, sky, lean in ((0.75, 0.4, "boat", "#5a4a7a", -14), (0.5, 0.32, "hills", "#c9a0a0", -20)):
        with m.at(W / 2 - 0.12, y, z, turn=-90), m.at(tilt=lean):
            d.poster(m, 0.6, 0.62, sky, kind, color="#8a5aa0")
    with m.at(W / 2, -0.2, 1.3, turn=-90):
        d.poster(m, 0.42, 0.55, "#4f6f9a", "penguin", color="#22262e")
    for x, y, turn in ((2.85, -1.45, 80), (2.35, -1.92, 10)):  # rolled sleeping bags
        with m.at(x, y, 0.1, turn=turn), m.at(-0.28), m.at(lean=90):
            m.cyl(0.11, 0.56, "#7a2430", sides=10)
            for z in (0.12, 0.4):
                with m.at(z=z):
                    m.cyl(0.117, 0.035, "#2c2c34", sides=10)
    with m.at(2.9, -1.95):
        d.barrel(m, "#8a2a2e")
    for x, y, size in ((1.15, -1.88, 0.3), (1.75, -1.92, 0.26)):
        with m.at(x, y):
            d.boxes(m, ("#7d6a45", "#8a7650", "#6b5a3a"), size=size)
    with m.at(1.95, 0.0, LIFT):
        d.chat(m)
