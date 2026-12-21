"""The hotel lobby at Christmas, dressed in the style of the original's rooms at its Christmas parties: lit garland
winding up the two columns by the entrance and over the reception and coat check signs, the topiaries by the
columns lit like little trees with stars on top, a wreath beside the lift, presents by the columns and a Santa hat
hung on the luggage trolley."""

import math

from furniture import D, H, W
from holiday.kit import BULBS, FUR, GOLD, GREEN, RED, bulb_at, gift, lit_garland, santa_hat, star, wreath

# The topiary by each column (rooms/hotel.py, furniture.plant at height 1.1): its six balls, as (x, y, z, size).
PLANT_H = 1.1
BALLS = [
    (0.05 * math.sin(i * 2.3), 0.05 * math.cos(i * 2.3), 0.18 + (PLANT_H - 0.25) * i / 5, 0.13 * (1.1 - 0.6 * i / 5)) for i in range(6)
]


def build(m):
    for s in (-1, 1):
        # Garland winding up the column (0.14 thick, standing on a base 0.1 high, its capital 0.17 below the top).
        turns, r, low, high = 2.5, 0.165, 0.16, H - 0.22
        n = round(turns * m.q(14, 8))
        helix = [
            (r * math.cos(s * 2 * math.pi * turns * k / n), r * math.sin(s * 2 * math.pi * turns * k / n), low + (high - low) * k / n)
            for k in range(n + 1)
        ]
        with m.at(s * 0.72, 1.95):
            m.tube(helix, 0.03, GREEN, sides=m.q(8, 4))
            for k, (x, y, z) in enumerate(helix[1::2]):
                with m.at(x * 1.2, y * 1.2, z - 0.035):
                    bulb_at(m, 0.022, BULBS[(k + 2 * s) % len(BULBS)])

        # The topiary: bulbs on the front of each ball, and a star on top.
        with m.at(s * 1.15, 2.0):
            for i, (x, y, z, size) in enumerate(BALLS):
                for k in range(3 if i < 4 else 2):
                    a = math.radians(-90 + (k - (1 if i < 4 else 0.5)) * 55 + 20 * i)
                    with m.at(x + size * 1.02 * math.cos(a), y + size * 1.02 * math.sin(a), z + 0.02 * (k % 2)):
                        bulb_at(m, 0.022, BULBS[(i * 3 + k) % len(BULBS)])
            with m.at(BALLS[-1][0], BALLS[-1][1], BALLS[-1][2] + BALLS[-1][3] + 0.08):
                star(m, 0.08)

        # A present between the column and the topiary.
        with m.at(s * 0.95, 1.72, turn=s * 15):
            gift(m, 0.15, 0.15, 0.11, RED if s < 0 else "#2f7fe6", GOLD if s < 0 else FUR)

    # Garland over each sign, from lamp to lamp (signs 1.35 wide, 1.5 up, with lamps 0.8 either side).
    for x in (-2.1, 2.1):
        lit_garland(m, [(x + dx, D / 2 - 0.08, 1.72) for dx in (-0.8, 0, 0.8)], droop=0.04, r=0.026, start=round(x))

    # A wreath in the left wall beside the lift (at y 0.6, 1.15 wide), above the wall lamp and out of the way of those
    # who come out of it upstairs.
    with m.at(-W / 2, 1.38, 1.65, turn=90), m.at(y=-0.045):
        wreath(m, 0.1)

    # A Santa hat hung on top of the luggage trolley's handle.
    with m.at(-1.12, 1.15, turn=25), m.at(0, 0, 0.8, tilt=-10):
        santa_hat(m, 0.07)
