"""A sawn stump on spreading roots, its rings showing and snow on the back of the cut."""

import math

from lib import SNOW, SNOW_SHADE

BARK = "#7a5539"
BARK_DARK = "#5e402c"
CUT = "#e3bd86"
RING = "#c4965c"


def build(m):
    n = m.q(28, 10)

    def ring(r, z):
        return [
            (r * (1 + 0.07 * math.sin(3 * a + 1)) * math.cos(a), r * math.sin(a), z + 0.05 * math.cos(a - 1.2) * (z > 0.2))
            for a in (math.tau * k / n for k in range(n))
        ]

    m.loft([ring(0.27, 0), ring(0.21, 0.12), ring(0.2, 0.3)], lambda f: BARK_DARK if f.normal.x > 0.5 else BARK, open_ends=(True, True))
    m.loft([ring(0.2, 0.3), ring(0.175, 0.302)], BARK_DARK, open_ends=(True, True))
    for r, z, color in ((0.175, 0.302, CUT), (0.115, 0.305, RING), (0.09, 0.308, CUT), (0.04, 0.311, RING)):
        m.loft([ring(r, z - 0.004), ring(r, z)], color, open_ends=(True, False))
    for k, (turn, reach) in enumerate(((-100, 0.4), (-35, 0.37), (25, 0.41), (95, 0.36), (160, 0.4), (215, 0.38))):
        with m.at(turn=turn):
            thick = 0.06
            m.loft(
                [
                    [(0.14, -thick, 0), (0.14, thick, 0), (0.14, 0, 0.2)],
                    [(0.26, -thick * 0.8, 0), (0.26, thick * 0.8, 0), (0.26, 0.01, 0.08)],
                    [(reach, 0.04 * (-1) ** k, 0)],
                ],
                lambda f: BARK if f.normal.z > 0.3 else BARK_DARK,
                open_ends=(True, False),
            )
    # Snow left on the back half of the cut, hanging over the edge.
    rim = [
        (0.215 * math.cos(a), 0.215 * math.sin(a), 0.27 + 0.05 * math.cos(a - 1.2))
        for a in (math.radians(20 + 150 * k / 6) for k in range(7))
    ]
    inner = [(-0.13, 0.05, 0.315), (0.0, 0.075, 0.325), (0.12, 0.04, 0.33)]
    low = [*rim, *inner]
    high = [(x * 0.92, y * 0.92 + 0.008, 0.36 + 0.05 * math.cos(math.atan2(y, x) - 1.2)) for x, y, _ in low]
    m.loft([low, high], lambda f: SNOW if f.normal.z > 0.3 else SNOW_SHADE, open_ends=(True, False))
