"""Low, flat slabs of grey rock that lie half in the water, one on another."""

import math

from models.beachRocks import GREY, GREY_LIGHT, LOW, WET


def slab(m, w, d, low, high, seed):
    n = m.q(12, 7)
    around = [(math.tau * k / n, 1 + 0.12 * math.sin(2.3 * k + seed)) for k in range(n)]

    def ring(share, z, tip=0.0):
        return [(w / 2 * share * r * math.cos(a), d / 2 * share * r * math.sin(a), z + tip * math.cos(a)) for a, r in around]

    def paint(face):
        return GREY_LIGHT if face.normal.z > 0.6 else WET if face.calc_center_median().z < -0.05 else GREY

    m.loft([ring(1, low), ring(1.04, (low + high) / 2, 0.02), ring(0.88, high, 0.03)], paint, open_ends=(True, False))


def build(m):
    slab(m, 1.0, 0.72, LOW, -0.06, 0.6)
    with m.at(-0.12, 0.06, turn=24):
        slab(m, 0.66, 0.46, -0.1, 0.07, 2.2)
    with m.at(0.52, -0.2, turn=-30):
        slab(m, 0.42, 0.34, LOW, -0.12, 4.0)
    with m.at(-0.5, 0.26, turn=50):
        slab(m, 0.36, 0.3, LOW, 0.0, 5.1)
