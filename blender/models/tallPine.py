"""The forest's tall pine: a bare brown trunk that penguins walk right up to, and snowy boughs from above their heads."""

import math

from lib import SNOW, SNOW_SHADE

BARK = "#7a5539"
BARK_DARK = "#5e402c"
NEEDLES = "#34694a"
NEEDLES_LIGHT = "#4f8c5a"

TIERS = ((0.72, 0.72, 0.8), (1.16, 0.58, 0.72), (1.58, 0.44, 0.64), (1.96, 0.3, 0.72))
"""Each layer of boughs: the height of its rim, its reach and its own height."""


def boughs(m, z, r, h, points, turn, snow=0.8):
    """A layer of drooping boughs, with snow lying along each one and bare green tips. `snow` is how far out it lies."""

    def star(out, dip, low, high, twist=0.0):
        """A ring that reaches `out` along each bough and `dip` between them, at those two heights."""
        ring = []
        for k in range(points * 2):
            a = math.pi * k / points + turn + twist
            tip = k % 2 == 0
            # Boughs differ a little in length, so that the tree doesn't look turned on a lathe.
            reach = r * (out * (1 + 0.06 * math.sin(k * 2.3 + turn * 5)) if tip else dip)
            ring.append((reach * math.cos(a), reach * math.sin(a), z + (low if tip else high)))
        return ring

    m.loft(
        [[(0, 0, z + h * 0.16)], star(1, 0.68, -0.09 * r / 0.45, 0.05), [(0, 0, z + h * 0.9)]],
        lambda f: NEEDLES_LIGHT if f.normal.z > 0.3 else NEEDLES,
    )
    lift = 0.055 * r / 0.45
    m.loft(
        [
            star(snow, 0.52, h * (1 - snow) * 0.62 - 0.01, h * 0.36),
            star(snow * 0.62, 0.34, h * 0.42 + lift, h * 0.56 + lift),
            [(0, 0, z + h * 1.02)],
        ],
        lambda f: SNOW if f.normal.z > 0.22 else SNOW_SHADE,
        open_ends=(True, False),
        smooth=True,
    )


def build(m):
    n = m.q(20, 7)
    m.lathe(
        [(0.15, 0), (0.105, 0.1), (0.085, 0.5), (0.07, 0.95)], lambda f: BARK_DARK if f.normal.x > 0.55 else BARK, sides=n, smooth=False
    )
    for k in range(3):  # roots
        with m.at(turn=k * 120 + 40):
            m.tube([(0.06, 0, 0.09), (0.15, 0, 0.05), (0.24, 0.02, 0.034)], 0.035, BARK, sides=m.q(8, 4))
    for i, (z, r, h) in enumerate(TIERS):
        boughs(m, z, r, h, m.q(9, 8 - i), turn=i * 0.55)
    with m.at(z=2.58):
        m.lathe([(0.1, -0.04), (0.055, 0.09), (0, 0.2)], SNOW, sides=m.q(16, 6))
