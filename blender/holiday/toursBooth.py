"""The tours hut at Christmas: bulbs round the front of its roof, a bow on each post, and presents under its counter."""

import math

from holiday.kit import GOLD, GREEN, RED, bulbs_along, light_bow


def build(m):
    with m.at(0, 0.05):  # the base model's own placing
        # The roof is 0.33 high and 0.53 to each side, from 0.85 up; its front edge is at y = -0.42.
        n = m.q(16, 6)
        edge = [(0.5 * math.cos(math.pi * k / n), -0.435, 0.85 + 0.31 * math.sin(math.pi * k / n)) for k in range(n, -1, -1)]
        bulbs_along(m, edge, droop=0, spacing=m.q(0.11, 0.17), size=1.15)
        for side in (-1, 1):
            with m.at(side * 0.425, -0.37, 0.78):
                light_bow(m, 0.13)
        for x, size, color, turn in ((-0.16, 0.12, GREEN, 12), (0.02, 0.09, RED, -18)):
            with m.at(x, -0.41, 0, turn=turn):
                m.box(size, size, size, color)
                m.box(size + 0.006, size * 0.2, size + 0.004, GOLD)
