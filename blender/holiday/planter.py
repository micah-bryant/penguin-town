"""The planter's fir at Christmas: a gold star, bulbs on its branches, and two presents in the snow."""

import math

from holiday.kit import BULBS, GOLD, RED, bulb_at, star

# From blender/models/planter.py: the fir stands at this height, and its three rims are this high up it and this wide.
FOOT = 0.33
RIMS = ((0.05, 0.23, 3), (0.22, 0.18, 4), (0.39, 0.125, 3))


def build(m):
    with m.at(z=FOOT):
        for row, (z, r, count) in enumerate(RIMS):
            for k in range(count):
                a = math.tau * (k + 0.5 * row) / count - 1.2
                with m.at((r + 0.012) * math.cos(a), (r + 0.012) * math.sin(a), z - 0.005):
                    bulb_at(m, 0.024, BULBS[(k * 2 + row) % len(BULBS)])
        with m.at(z=0.73):
            star(m, 0.07)
    for x, y, size, color, ribbon, turn in ((-0.13, -0.3, 0.1, RED, GOLD, 20), (0.2, -0.24, 0.08, "#2f7fe6", "#ffffff", -15)):
        with m.at(x, y, 0.35, turn=turn):
            m.box(size, size, size, color)
            m.box(size + 0.006, size * 0.24, size + 0.004, ribbon)
