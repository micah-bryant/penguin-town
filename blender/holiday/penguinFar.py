"""The Santa hat of a penguin that is far away."""

import math

from holiday.kit import FUR, RED
from models.penguin import BODY_SHAPE, HEIGHT, radius_at


def build(m):
    with m.at(scale=HEIGHT), m.at(0, 0.02, 0.845, tilt=-8):
        r = radius_at(BODY_SHAPE, 0.845) * 1.15
        rings = [
            [(x + wide * math.cos(a), wide * math.sin(a), z) for a in (math.tau * k / 6 for k in range(6))]
            for x, z, wide in ((0, 0, r), (0, 0.06, r * 1.05), (0, 0.06, r * 0.95), (0.04, 0.2, r * 0.6))
        ]
        m.loft(rings[:2], FUR, open_ends=(True, False))
        m.loft([*rings[2:], [(0.24, 0, 0.16)]], RED, smooth=True, open_ends=(True, False))
        with m.at(0.24, 0, 0.13):
            m.ball(0.05, FUR, sides=4)
