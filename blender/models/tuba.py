"""A tuba, wrapped around its player, with the bell above the player's right shoulder. The origin is where the player stands."""

import math

BRASS, BRASS_DARK, INSIDE = "#f2cf22", "#d0a914", "#8a6a12"


def build(m):
    sides = m.q(24, 9)
    # All the way around, rising a little, then up to the bell.
    loop = [
        (0.25 * math.cos(a), -0.02 + 0.25 * math.sin(a), 0.11 + 0.06 * k / 14)
        for k, a in enumerate(math.pi * (0.95 - 2 * k / 14) for k in range(15))
    ]
    m.tube(loop, 0.045, BRASS, sides=sides)
    m.tube([loop[-1], (-0.29, 0.03, 0.3), (-0.27, 0.05, 0.42)], 0.05, BRASS_DARK, sides=sides)
    with m.at(-0.27, 0.05, 0.4, tilt=35, lean=-8):
        m.lathe(
            [(0.05, 0), (0.07, 0.08), (0.18, 0.19), (0.16, 0.19), (0.05, 0.08), (0, 0.06)],
            lambda face: INSIDE if face.normal.z > 0.3 else BRASS,
            sides=m.q(28, 14),
            smooth=False,
        )
    m.tube([(0.2, -0.17, 0.16), (0.15, -0.25, 0.25), (0, -0.19, 0.3)], 0.014, BRASS_DARK, sides=m.q(10, 5))
