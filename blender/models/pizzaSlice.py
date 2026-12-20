"""One of six slices that make a pizza. Its tip, at the origin, is the middle of the pizza."""

import math

CRUST, CHEESE, SAUCE = "#d9a04a", "#f2c14e", "#c8402e"


def build(m):
    count = m.q(12, 4)
    edge = [math.radians(60 + 60 * k / count) for k in range(count + 1)]
    for r, z, color in ((0.15, 0.014, CRUST), (0.128, 0.02, CHEESE)):
        m.loft([[(0, 0, h), *((r * math.cos(a), r * math.sin(a), h) for a in edge)] for h in (0, z)], color)
    for x, y in ((0.0, 0.1), (0.03, 0.065)):
        with m.at(x, y, 0.02):
            m.cyl(0.018, 0.004, SAUCE, sides=m.q(16, 7))
