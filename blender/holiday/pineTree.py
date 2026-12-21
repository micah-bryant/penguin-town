"""The pine tree at Christmas: big bulbs round its layers and a gold star on top, as the trees by the Town's paths
had at the original's Christmas parties. An island holds a hundred pines, so the web version has fewer bulbs."""

import math

from holiday.kit import BULBS, PINE_TIERS, bulb_at, star


def build(m):
    for i, (z, r) in enumerate(PINE_TIERS):
        count = m.q(14, 7 - i)
        for k in range(count):
            a = 2 * math.pi * (k + 0.5 * i) / count
            reach = r * 0.86
            with m.at(reach * math.cos(a), reach * math.sin(a), z + 0.02):
                bulb_at(m, 0.028, BULBS[(k + 2 * i) % len(BULBS)])
    with m.at(0, 0, 1.25):
        star(m, 0.1)
