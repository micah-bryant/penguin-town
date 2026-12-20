"""Street lamp with a snow-capped lantern."""

import math

from lib import SNOW

IRON = "#4d5263"
IRON_LIGHT = "#6b7185"


def build(m):
    m.snow(0.4, 0.38, 0.07, drip=0.0, seed=3, corner=0.5, detail=0.6)
    m.lathe([(0.075, 0), (0.07, 0.1), (0.04, 0.14), (0.032, 0.5), (0.028, 0.98)], IRON, sides=m.q(24, 6))
    with m.at(z=0.44):
        m.cyl(0.05, 0.05, IRON_LIGHT, sides=m.q(24, 6))
    with m.at(z=0.96):
        m.lathe([(0.03, 0), (0.075, 0.06), (0.085, 0.08)], IRON, sides=4, smooth=False)
        with m.at(z=0.08):
            m.lathe([(0.085, 0), (0.14, 0.2)], "#ffe9a0", sides=4, smooth=False, material="glow")
            for k in range(4):
                a = math.pi / 2 * (k + 0.5)
                m.tube(
                    [(0.088 * math.cos(a), 0.088 * math.sin(a), 0), (0.14 * math.cos(a), 0.14 * math.sin(a), 0.19)],
                    0.012,
                    IRON,
                    sides=m.q(8, 4),
                )
            with m.at(z=0.2):
                m.lathe([(0.17, 0), (0.17, 0.02), (0.05, 0.09)], IRON, sides=4, smooth=False)
            with m.at(z=0.22):
                m.snow(0.3, 0.3, 0.1, drip=0.03, seed=5, corner=0.45, detail=0.8)
            with m.at(z=0.3):
                m.lathe([(0.07, 0), (0.05, 0.06), (0, 0.09)], SNOW, sides=m.q(20, 6))
