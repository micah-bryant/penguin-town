"""A split pillar of grey rock at the water's edge, its two halves leaning apart, with snow on both and a slab at its
foot. It goes down to below the water, so it can stand partly in the sea."""

import math

from lib import SNOW
from models.beachRocks import GREY, GREY_LIGHT, LOW, WET


def pillar(m, r, h, lean, seed):
    n = m.q(9, 6)

    def ring(share, z):
        return [
            (
                r * share * (1 + 0.16 * math.sin(2.7 * k + seed)) * math.cos(a) + lean * max(0, z),
                0.8 * r * share * (1 + 0.14 * math.sin(3.9 * k + seed)) * math.sin(a),
                z,
            )
            for k, a in enumerate(math.tau * (k + 0.2) / n for k in range(n))
        ]

    def paint(face):
        return WET if face.calc_center_median().z < -0.06 else GREY_LIGHT if face.normal.x < -0.35 else GREY

    m.loft([ring(1.05, LOW), ring(1.0, 0.06), ring(0.82, h * 0.55), ring(0.6, h)], paint, open_ends=(True, False))
    m.loft([ring(0.66, h - 0.03), ring(0.52, h + 0.05), [(lean * h, 0, h + 0.07)]], SNOW, open_ends=(True, False), smooth=True)


def build(m):
    with m.at(-0.17, 0.08):
        pillar(m, 0.26, 0.86, -0.1, 1.4)
    with m.at(0.2, 0.0):
        pillar(m, 0.21, 0.55, 0.16, 3.2)
    with m.at(0.02, -0.3):
        pillar(m, 0.17, 0.12, 0, 5.0)
