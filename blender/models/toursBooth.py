"""The booth for tours in the ski village, after the original's: a counter between four open posts under a steep snowy
gable, with question marks painted round its skirt, and a bell, a map and a spyglass on the counter."""

from lib import SNOW, SNOW_SHADE

PLANK, PLANK_DARK, TRIM = "#a56a3e", "#8a5531", "#7a4a2c"
WOOD, WOOD_DARK, INSIDE = "#e2cf9a", "#6e4327", "#4a3022"
BRASS, MAP, SIGN, BLUE = "#d9a83a", "#f7efdc", "#e6cf8f", "#26607c"
SKIRT = "#f3e6c4"
WIDE, DEEP, WALL = 0.92, 0.66, 0.78
FLOOR = 0.1
FRONT = -DEEP / 2
ROOF = ((0.53, 0.0), (0.0, 0.5))
"""The right half of the front of the roof: its eave and its ridge, over the posts."""


def build(m):
    with m.at(0, 0.05):
        for x in (-0.33, 0.33):  # the runners, curling up in front
            m.tube([(x, 0.4, 0.025), (x, -0.38, 0.025), (x, -0.47, 0.07), (x, -0.46, 0.13)], 0.025, WOOD_DARK, sides=m.q(10, 4))
            for y in (-0.22, 0.22):
                with m.at(x, y, 0.03):
                    m.box(0.05, 0.08, 0.08, WOOD_DARK)
        with m.at(z=FLOOR - 0.02):
            m.box(WIDE, DEEP, 0.04, PLANK_DARK)
        with m.at(z=FLOOR):
            for x in (-1, 1):
                for y in (-1, 1):
                    with m.at(x * (WIDE / 2 - 0.04), y * (DEEP / 2 - 0.04)):
                        m.box(0.07, 0.07, WALL, TRIM)
            # The skirt, open at the back, and a rail along its foot.
            for turn, out, width in (
                (0, DEEP / 2 - 0.02, WIDE - 0.1),
                (90, WIDE / 2 - 0.02, DEEP - 0.1),
                (-90, WIDE / 2 - 0.02, DEEP - 0.1),
            ):
                with m.at(turn=turn), m.at(y=-out):
                    m.box(width, 0.025, 0.31, SKIRT)
                    with m.at(y=-0.012):
                        m.box(width, 0.025, 0.03, BLUE)
                    with m.at(y=-0.013, z=0.14):
                        m.text("? ? ? ? ?", 0.15, BLUE, depth=0.006, width=width - 0.12)
            # The gable: boards at each end, two steep slopes, and a thick heap of snow on them.
            (eave, low), (_, high) = ROOF
            for y in (FRONT + 0.02, DEEP / 2 - 0.06):
                with m.at(0, y, WALL):
                    m.slab([(-eave + 0.05, 0), (eave - 0.05, 0), (0, high - 0.04)], 0.04, PLANK, back_face=True)
            front, back = FRONT - 0.08, DEEP / 2 + 0.04
            with m.at(0, front, WALL):
                m.slab([(eave, low - 0.04), (eave, low + 0.01), (0, high + 0.03), (-eave, low + 0.01), (-eave, low - 0.04), (0, high - 0.03)],
                       back - front, WOOD, back_face=True)  # fmt: skip
            over = [
                (0.545, -0.03),
                (0.53, 0.09),
                (0.3, 0.33),
                (0.1, 0.57),
                (0, 0.61),
                (-0.13, 0.55),
                (-0.32, 0.31),
                (-0.53, 0.08),
                (-0.545, -0.04),
            ]
            with m.at(0, front + 0.025, WALL):
                snow = [*over, (-0.4, 0.13), (0, high + 0.02), (0.4, 0.13)]
                m.slab(snow, back - front - 0.04, lambda f: SNOW if f.normal.z > 0.1 else SNOW_SHADE, back_face=True)
            with m.at(0, FRONT - 0.06, WALL + 0.12):
                m.slab([(-0.27, -0.085), (0.27, -0.085), (0.32, 0), (0.27, 0.085), (-0.27, 0.085), (-0.32, 0)], 0.03, SIGN)
                with m.at(y=-0.003):
                    m.text("TOURS", 0.105, BLUE, depth=0.01, width=0.44)
            with m.at(0, FRONT - 0.05, 0.32):
                m.box(WIDE + 0.08, 0.24, 0.04, WOOD, bevel=0.01)
                for x in (-0.36, 0.36):
                    with m.at(x, 0.03, -0.13, tilt=-28):
                        m.box(0.04, 0.03, 0.14, WOOD_DARK)
            with m.at(z=0.36):
                with m.at(0.3, FRONT - 0.07):  # the bell
                    m.cyl(0.05, 0.012, WOOD_DARK, sides=m.q(20, 7))
                    m.lathe([(0.042, 0.012), (0.036, 0.036), (0, 0.052)], BRASS, sides=m.q(20, 7), open_ends=(True, False))
                    with m.at(z=0.05):
                        m.box(0.012, 0.012, 0.016, INSIDE)
                with m.at(-0.02, FRONT - 0.07, 0.003, turn=-8):  # a map spread out, one end still rolled
                    m.box(0.24, 0.15, 0.006, MAP)
                    m.tube([(0.12, -0.085, 0.018), (0.12, 0.085, 0.018)], 0.018, TRIM, sides=m.q(12, 5))
                    for x, y, w, d, c in (
                        (-0.05, 0.02, 0.09, 0.06, "#8fc6d2"),
                        (0.03, -0.03, 0.06, 0.05, "#a9cf9a"),
                        (-0.07, -0.045, 0.018, 0.018, BLUE),
                    ):
                        with m.at(x, y, 0.006):
                            m.box(w, d, 0.003, c)
                with m.at(-0.3, FRONT - 0.03):  # the spyglass on its stand
                    m.cyl(0.035, 0.07, WOOD_DARK, top=0.01, sides=m.q(14, 5))
                    m.tube([(0.05, 0.05, 0.075), (-0.02, -0.04, 0.095)], 0.02, WOOD_DARK, sides=m.q(14, 6))
                    m.tube([(-0.02, -0.04, 0.095), (-0.075, -0.11, 0.11)], 0.028, BRASS, sides=m.q(14, 6))
