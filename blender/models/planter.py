"""One of the big round planters at the ends of the town's pavement, after the original's: a low wall of brown stones with
a little fir in the middle, bushes round it, and snow on its rim."""

import math

from lib import SNOW

STONE, STONE_DARK, RIM = "#b89a7c", "#9a7d62", "#d6c2a4"
FIR, FIR_LIGHT = "#3f7a5c", "#5b9a74"
BUSH = ("#5d9478", "#4f8468", "#6fa587")


def build(m):
    def stone(face):
        a = math.atan2(face.calc_center_median().y, face.calc_center_median().x)
        return STONE if round(a / (math.tau / 14)) % 2 else STONE_DARK

    sides = 14
    m.lathe([(0.44, 0), (0.44, 0.05), (0.42, 0.05)], RIM, sides=sides, smooth=False, open_ends=(True, True))
    m.lathe([(0.42, 0.05), (0.5, 0.27)], stone, sides=sides, smooth=False, open_ends=(True, True))
    m.lathe([(0.5, 0.265), (0.55, 0.28), (0.55, 0.34), (0.47, 0.34), (0.46, 0.29)], RIM, sides=sides, smooth=False, open_ends=(True, True))
    m.lathe([(0.47, 0.3), (0.3, 0.35), (0, 0.38)], SNOW, sides=m.q(32, 8), open_ends=(True, True))
    with m.at(z=0.33):
        for low, r, high in ((0.02, 0.23, 0.34), (0.19, 0.18, 0.5), (0.36, 0.125, 0.68)):
            with m.at(z=low):
                m.lathe(
                    [(r * 0.7, 0), (r, 0.03), (0, high - low)], FIR if low != 0.19 else FIR_LIGHT, sides=m.q(24, 7), open_ends=(True, False)
                )
        with m.at(z=0.53):
            m.lathe([(0.075, 0), (0, 0.165)], SNOW, sides=m.q(24, 7), open_ends=(True, False))
    for k in range(7):
        a = math.tau * k / 7 + 0.3
        with m.at(0.35 * math.cos(a), 0.35 * math.sin(a), 0.36, turn=math.degrees(a)):
            color = BUSH[k % 3]
            m.ball(0.115, lambda f, c=color: SNOW if f.normal.z > 0.75 else c, scale=(0.9, 1.15, 0.95), sides=m.q(20, 6))
    with m.at(0.1, -0.5, 0.335, turn=12):  # snow left on the rim
        m.snow(0.34, 0.1, 0.04, drip=0.03, seed=2, detail=0.6)
    with m.at(z=0.001):
        m.lathe([(0.51, 0), (0.43, 0.05)], SNOW, sides=m.q(32, 10), open_ends=(True, True))
