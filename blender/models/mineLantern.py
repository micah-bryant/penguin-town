"""The lantern outside the mine, after the original's: round and yellow in an iron cage, lit, beside two planks left lying on the snow."""

import math

TIN = "#4a4038"
TIN_DARK = "#332c28"
COPPER = "#5a4d42"
FLAME = "#ffd23c"


def build(m):
    with m.at(-0.2, -0.04):
        m.lathe([(0.1, 0), (0.1, 0.045), (0.075, 0.065)], TIN, sides=m.q(32, 8), smooth=False)
        with m.at(z=0.065):
            m.lathe([(0.062, 0), (0.075, 0.07), (0.06, 0.145)], FLAME, sides=m.q(28, 8), material="glow", open_ends=(True, True))
            for k in range(4):
                a = math.tau * (k + 0.5) / 4
                m.tube(
                    [(r * math.cos(a), r * math.sin(a), z) for r, z in ((0.074, 0), (0.086, 0.07), (0.07, 0.15))],
                    0.007,
                    TIN_DARK,
                    sides=m.q(8, 3),
                )
        with m.at(z=0.205):
            m.lathe(
                [(0.092, 0), (0.088, 0.02), (0.045, 0.055), (0.03, 0.06), (0.03, 0.085), (0, 0.095)], COPPER, sides=m.q(32, 8), smooth=False
            )
        handle = [(0.1 * math.cos(a), 0, 0.22 + 0.15 * math.sin(a)) for a in (math.pi * k / m.q(16, 5) for k in range(m.q(16, 5) + 1))]
        m.tube(handle, 0.008, TIN_DARK, sides=m.q(8, 3))
    for x, y, z, turn, lean, color in ((0.13, 0.05, 0, 12, 0, "#b98a5e"), (0.16, -0.02, 0.034, -24, 0, "#cda274")):
        with m.at(x, y, z, turn=turn, lean=lean):
            m.box(0.62, 0.11, 0.034, color, bevel=0.006)
            for end in (-0.26, 0.26):
                with m.at(end, 0, 0.034):
                    m.box(0.018, 0.018, 0.004, "#5c6472")
    with m.at(0.29, -0.07, 0.066, turn=-24):
        m.snow(0.2, 0.09, 0.025, drip=0.012, seed=6, detail=0.5)
