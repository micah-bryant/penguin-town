"""The hotel lobby at Christmas, dressed in the style of the original's rooms at its Christmas parties: lit garland
winding up the two columns by the entrance and over the reception and coat check signs, the slender trees by the
columns lit like little trees with stars on top, a wreath beside the lift, presents by the columns and a Santa hat
on the pet in the fountain."""

import math

from furniture import D, H, W
from holiday.kit import BULBS, FUR, GOLD, GREEN, RED, bulb_at, gift, lit_garland, santa_hat, star, wreath
from plants import cypress_radius
from rooms.hotel import CYPRESS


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

        # The tree beside it: bulbs in a spiral round its front, and a star on top.
        with m.at(s * 1.15, 2.0, CYPRESS["up"]):
            for k in range(30):
                t, a = 0.06 + 0.86 * k / 30, k * 0.86
                if math.sin(a) < 0.35:
                    r = cypress_radius(CYPRESS["w"], t) * 1.08 + 0.02
                    with m.at(r * math.cos(a), r * math.sin(a), CYPRESS["h"] * t):
                        bulb_at(m, 0.022, BULBS[k % len(BULBS)])
            with m.at(z=CYPRESS["h"] + 0.055):
                star(m, 0.08)

        # A present before the column, clear of the trolley.
        with m.at(s * 0.68, 1.69, turn=s * 15):
            gift(m, 0.15, 0.15, 0.11, RED if s < 0 else "#2f7fe6", GOLD if s < 0 else FUR)

    # Garland over each sign, from lamp to lamp (signs 1.35 wide, 1.5 up, with lamps 0.8 either side).
    for x in (-2.1, 2.1):
        lit_garland(m, [(x + dx, D / 2 - 0.08, 1.72) for dx in (-0.8, 0, 0.8)], droop=0.04, r=0.026, start=round(x))

    # A wreath in the left wall beside the lift (at y 0.6, 1.15 wide), above the wall lamp and out of the way of those
    # who come out of it upstairs.
    with m.at(-W / 2, 1.38, 1.65, turn=90), m.at(y=-0.045):
        wreath(m, 0.1)

    # A Santa hat on the hair of the pet in the fountain.
    with m.at(0.03, 0.1, 0.88, tilt=-8, lean=9):
        santa_hat(m, 0.17)
