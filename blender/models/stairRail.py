"""A short steel handrail for a few steps, sloping down to the front, its lower end rolled into a coil."""

import math

STEEL = "#9fb0c0"
STEEL_DARK = "#74869a"
FOOT = "#5d6c80"


def build(m):
    # In the Y and Z of its side: a coil at the low end, then the rail up to the back and down again as a hoop.
    turns = m.q(26, 11)
    coil = []
    for k in range(turns + 1):
        t = k / turns
        a = math.radians(-470 * t + 380)
        r = 0.035 + 0.05 * t
        coil.append((0, -0.27 + r * math.cos(a), 0.36 + r * math.sin(a)))
    rail = [(0, -0.12, 0.475), (0, 0.24, 0.63), (0, 0.33, 0.62), (0, 0.36, 0.55), (0, 0.36, 0)]
    m.tube([*coil, *rail], 0.02, STEEL, sides=m.q(14, 5))
    m.tube([(0, -0.1, 0), (0, -0.1, 0.48)], 0.018, STEEL, sides=m.q(14, 5))
    m.tube([(0, -0.1, 0.24), (0, 0.36, 0.4)], 0.013, STEEL_DARK, sides=m.q(10, 4))
    for y in (-0.1, 0.36):
        with m.at(y=y):
            m.cyl(0.05, 0.02, FOOT, sides=m.q(20, 8))
    with m.at(0, 0.09, 0.578, tilt=23.3):
        m.snow(0.045, 0.26, 0.022, drip=0.008, seed=2, corner=0.5, detail=0.5)
