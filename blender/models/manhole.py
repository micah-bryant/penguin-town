"""A round cover set in the pavement: waves round its rim and a plump fish leaping in the middle. Under 0.02 high."""

import math

IRON, IRON_DARK, IRON_LIGHT = "#6f6f62", "#55564b", "#8d8d7e"


def build(m):
    sides = m.q(48, 18)
    m.lathe([(0.27, 0), (0.262, 0.01), (0.235, 0.01)], IRON_LIGHT, sides=sides, smooth=False, open_ends=(True, True))
    m.lathe([(0.235, 0.008), (0, 0.008)], IRON, sides=sides, smooth=False, open_ends=(True, False))
    for k in range(9):  # the waves
        with m.at(z=0.0125, turn=k * 40), m.at(y=0.2, tilt=-90):
            m.slab([(-0.058, -0.014), (0.05, -0.014), (0.02, 0.0), (0.035, 0.022), (-0.012, 0.018)], 0.005, IRON_DARK)
    n = m.q(24, 6)
    top = [(0.115 * math.cos(math.pi * k / n), 0.062 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    belly = [(x, -z * 0.95) for x, z in reversed(top[1:-1])]
    with m.at(0.015, 0, 0.0155, turn=24), m.at(tilt=-90):
        m.slab([*top, *belly], 0.008, IRON_LIGHT)
        with m.at(y=0.0005):
            m.slab([(-0.1, 0), (-0.165, 0.055), (-0.145, 0), (-0.165, -0.055)], 0.008, IRON_LIGHT)
        with m.at(y=0.001):
            m.slab([(0.03, 0.05), (-0.02, 0.095), (-0.05, 0.045)], 0.008, IRON_LIGHT)
        with m.at(0.065, -0.002, 0.017):
            m.slab([(-0.011, -0.011), (0.011, -0.011), (0.011, 0.011), (-0.011, 0.011)], 0.004, IRON_DARK)
        for x in (0.02, -0.03):  # scales
            with m.at(x, -0.002):
                m.slab([(-0.008, -0.034), (0.008, 0), (-0.008, 0.034), (0.0, 0)], 0.004, IRON_DARK)
