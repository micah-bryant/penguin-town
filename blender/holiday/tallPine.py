"""The tall pine at Christmas: a big bulb at the tip of every other bough and a gold star on top. The wood has many of
these pines, so the web version is kept to this; the full one also has a bow round the trunk."""

import math

from holiday.kit import BULBS, RED, bulb_at, light_bow, star
from models.tallPine import TIERS


def build(m):
    for i, (z, r, _) in enumerate(TIERS):
        points = m.q(9, 8 - i)  # as many boughs as the model has there
        for k in range(0, points, m.q(1, 2)):
            a = math.tau * k / points + i * 0.55
            reach = r * 0.99
            with m.at(reach * math.cos(a), reach * math.sin(a), z - 0.2 * r - 0.01):
                bulb_at(m, 0.048, BULBS[(k // 2 + 2 * i) % len(BULBS)])
    with m.at(z=2.86):
        star(m, 0.15)
    if m.full:
        with m.at(z=0.22):
            m.cyl(0.108, 0.055, RED, sides=20)
        with m.at(0, -0.12, 0.25):
            light_bow(m, 0.2)
