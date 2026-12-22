"""The booth for tours in the ski village, after the original's: a small wooden stand under a heap of snow, with a bell, a
map and a spyglass on its counter."""

import math

from lib import SNOW, SNOW_SHADE

PLANK, PLANK_DARK, TRIM = "#a56a3e", "#8a5531", "#7a4a2c"
WOOD, WOOD_DARK, INSIDE = "#e2cf9a", "#6e4327", "#4a3022"
BRASS, MAP, SIGN, BLUE = "#d9a83a", "#f7efdc", "#e6cf8f", "#3a4fc0"
WIDE, DEEP, WALL = 0.92, 0.66, 0.78
FLOOR = 0.1
FRONT = -DEEP / 2


def vault(half, rise, low=0.0, count=8):
    """Points over a round roof, from its right eave to its left, in X and Z."""
    return [(half * math.cos(math.pi * k / count), low + rise * math.sin(math.pi * k / count)) for k in range(count + 1)]


def build(m):
    with m.at(0, 0.05):
        n = m.q(24, 8)
        for x in (-0.33, 0.33):  # the runners, curling up in front
            m.tube([(x, 0.4, 0.025), (x, -0.38, 0.025), (x, -0.47, 0.07), (x, -0.46, 0.13)], 0.025, WOOD_DARK, sides=m.q(10, 4))
            for y in (-0.22, 0.22):
                with m.at(x, y, 0.03):
                    m.box(0.05, 0.08, 0.08, WOOD_DARK)
        with m.at(z=FLOOR):
            # Walls: planks to counter height in front, open above.
            for k in range(6):
                with m.at(-WIDE / 2 + WIDE * (k + 0.5) / 6, FRONT + 0.03):
                    m.box(WIDE / 6, 0.06, 0.32, PLANK if k % 2 else PLANK_DARK)
            for side in (-1, 1):
                with m.at(side * (WIDE / 2 - 0.036), 0.0):
                    m.box(0.06, DEEP - 0.1, WALL, PLANK_DARK)
                with m.at(side * (WIDE / 2 - 0.035), FRONT + 0.02):
                    m.box(0.09, 0.09, WALL, TRIM)
            with m.at(0, DEEP / 2 - 0.03):
                m.box(WIDE, 0.06, WALL, PLANK)
            with m.at(0, DEEP / 2 - 0.066, 0.3):
                m.box(WIDE - 0.12, 0.01, WALL - 0.3, INSIDE)
            with m.at(z=0.26):
                m.box(WIDE - 0.1, DEEP - 0.1, 0.02, INSIDE)
            # The round ends of the roof, then the roof itself and its snow.
            ends = vault(WIDE / 2, 0.27, count=n)
            for y in (FRONT, DEEP / 2 - 0.05):
                with m.at(0, y, WALL):
                    m.slab(ends, 0.05, TRIM, back_face=True)
            for half, rise, low, front, back, color in (
                (0.53, 0.33, -0.04, FRONT - 0.09, DEEP / 2 + 0.05, WOOD),
                (0.545, 0.4, 0.0, FRONT - 0.07, DEEP / 2 + 0.03, None),
            ):
                shape = vault(half, rise, low, n)
                if color is None:  # a wavy edge to the snow
                    shape = [(x, z - 0.025 * (k % 2) * (k in (1, n - 1))) for k, (x, z) in enumerate(shape)]
                with m.at(0, front, WALL + 0.01):
                    paint = color or (lambda f: SNOW if f.normal.z > 0.15 else SNOW_SHADE)
                    m.slab(shape, back - front, paint, back_face=True)
            with m.at(0, FRONT - 0.095, WALL + 0.115):
                m.slab([(-0.3, -0.085), (0.3, -0.085), (0.35, 0), (0.3, 0.085), (-0.3, 0.085), (-0.35, 0)], 0.03, SIGN)
                with m.at(y=-0.003):
                    m.text("TOURS", 0.105, BLUE, depth=0.01, width=0.47)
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
