"""The surf shop at Christmas, after the Cove at the original's Christmas parties of 2008 and 2012: big bulbs along the
ragged edge of the thatch, bulbs wound up the two front bamboo posts, a string over the snowy bushes behind the
surfboards, snow on the top of the thatch, a Santa hat on the sign's corner and presents by the boards."""

import math

from holiday.kit import GOLD, GREEN, RED, bulbs_along, light_present, santa_hat
from lib import SNOW


def build(m):
    with m.at(0.5, 0.15):
        # Under the lowest tier of the thatch (models/surfShop.py: 0.97 across, squashed to 0.86 deep, its points at
        # the roof's height of 0.84).
        n = m.q(16, 10)
        eave = []
        for k in range(n + 1):
            a = 2 * math.pi * k / n - math.pi / 2
            eave.append((0.93 * math.cos(a), 0.86 * 0.93 * math.sin(a), 0.87))
        # Tucked up under the thatch and dipping little, so the bulbs clear the round windows in the sides.
        bulbs_along(m, eave, droop=0.02)

        # Bulbs wound up the bamboo posts at the open front.
        for side in (-1, 1):
            with m.at(side * 0.58, -0.5, 0.06):
                turns, r = 2.5, 0.07
                steps = m.q(40, 16)
                coil = [
                    (r * math.cos(side * 2 * math.pi * turns * t), r * math.sin(side * 2 * math.pi * turns * t), 0.12 + 0.68 * t)
                    for t in (i / steps for i in range(steps + 1))
                ]
                bulbs_along(m, coil, droop=0, spacing=m.q(0.08, 0.13), start=2 + side)

        # Snow on the top tier of the thatch (models/surfShop.py: a cone from 0.5 across at 0.56 to 0.06 at 1.0, on the
        # roof's height of 0.84, squashed to 0.86 deep).
        def cone(r):
            return 0.84 + 1.0 - (r - 0.06)

        profile = [(0.36, cone(0.36) - 0.01), (0.33, cone(0.33) + 0.035), (0.16, cone(0.16) + 0.05), (0, cone(0) - 0.01)]
        m.lathe(profile, SNOW, sides=m.q(40, 12), squash=0.86)

        # A Santa hat over the sign's top left corner (sign() in models/surfShop.py: an oval 0.47 by 0.27, leaning
        # back by 8 degrees).
        with m.at(0, -0.72, 1.2, tilt=-8), m.at(-0.3, 0.035, 0.2, lean=-35):
            santa_hat(m, 0.09, flop=0.8)

    # A short string over the snowy bushes behind the boards (bush() in lib.py, called from models/surfShop.py with
    # these numbers), resting on the front of each clump.
    w, d, h, seed = 0.9, 0.2, 0.22, 1
    count = max(2, round(w / h * m.q(1.9, 1.2)))
    over = []
    for i in range(count):
        size = h * (0.56 + 0.1 * math.sin(seed + i * 2.4))
        x, y = -0.84 - w / 2 + w * (i + 0.5) / count, 0.16 + 0.18 * d * math.sin(i * 3 + seed)
        over.append((x, y - size * 0.55, size * 0.8 + size * 0.95))
    bulbs_along(m, over, droop=0.03, start=4)

    # Presents by the boards in the snow.
    for x, y, size, color, ribbon, turn in ((-0.34, -0.2, 0.16, RED, GOLD, -18), (-0.5, -0.34, 0.12, GREEN, RED, 10)):
        with m.at(x, y, 0, turn=turn):
            light_present(m, size, color, ribbon)
