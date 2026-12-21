"""Inside the lighthouse at Christmas: garland with big bulbs along the balcony's railing and the top of the back
wall, a decorated tree with presents at the quiet end of the balcony, a wreath on the left wall and a Santa hat on
the green buoy."""

import math

from holiday.kit import GOLD, RED, bauble_tree, bulb_garland, hang_bulbs, looped_present, santa_hat, wreath
from rooms.lighthouse import STAGE, UP

from furniture import D, H, W

TOP = H + 0.25
"""The walls' height in rooms/lighthouse.py."""
RAIL = 1.36
"""Where the balcony's railing runs, and how high it is above the balcony (rooms/lighthouse.py)."""
RAIL_H = 0.3


def build(m):
    # Garland along the top of the balcony's railing, from its left end to the stairs.
    bulb_garland(m, [(-2.9 + k * 0.6, RAIL, UP + RAIL_H + 0.02) for k in range(9)], droop=0.07)
    # And along the top of the back wall, above the round windows.
    bulb_garland(m, [(-W / 2 + 0.1 + k * (W - 0.2) / 7, D / 2 - 0.06, TOP - 0.08) for k in range(8)], droop=0.1, start=3)

    # Bulbs along the lip of the stage, between its two flights of steps (the stage's outline is from
    # rooms/lighthouse.py).
    angles = [math.radians(-55 + 11.5 * k) for k in range(9)]
    lip = [(-W / 2 + 2.07 * math.cos(a), -0.1 + 1.27 * math.sin(a), STAGE - 0.005) for a in angles]
    hang_bulbs(m, lip, droop=0.0, spacing=0.17, r=0.024, start=5)

    # The tree at the left end of the balcony, past the telescope, with presents under it.
    with m.at(-2.55, 1.85, UP):
        bauble_tree(m, 0.82)
    for x, y, w, h, color, ribbon in ((-2.2, 1.62, 0.14, 0.1, RED, GOLD), (-2.2, 2.02, 0.12, 0.14, "#2f8a45", RED)):
        with m.at(x, y, UP, turn=x * 40):
            looped_present(m, w, h, color, ribbon)

    # A wreath on the left wall, ahead of the pictures.
    with m.at(-W / 2 + 0.06, -1.75, 1.4, turn=90):
        wreath(m, 0.17, baubles=False)

    # A Santa hat on the green buoy under the balcony (rooms/lighthouse.py puts it at (-0.12, 1.85), 0.47 tall).
    with m.at(-0.12, 1.85, 0.46, turn=-30):
        santa_hat(m, 0.085)
