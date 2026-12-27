"""The hotel lobby at Christmas, dressed in the style of the original's rooms at its Christmas parties: lit garland winding up the two
columns by the entrance, under the reception and coat check signs and along the rail of the fountain, the slender trees by the door lit
like little trees with stars on top, wreaths on both desks, presents by the columns and a Santa hat on the pet in the fountain."""

import math

from furniture import D
from holiday.kit import BULBS, FUR, GOLD, GREEN, RED, bulb_at, gift, lit_garland, santa_hat, star, wreath
from plants import cypress_radius
from rooms.hotel import COLUMN, CYPRESS, FOUNTAIN


def build(m):
    for s in (-1, 1):
        # Garland winding up the column, from its foot to its capital.
        turns, r, low, high = 2.5, COLUMN["r"] + 0.022, 0.27, 1.36
        n = round(turns * m.q(14, 8))
        helix = [
            (r * math.cos(s * math.tau * turns * k / n), r * math.sin(s * math.tau * turns * k / n), low + (high - low) * k / n)
            for k in range(n + 1)
        ]
        with m.at(s * COLUMN["x"], COLUMN["y"]):
            m.tube(helix, 0.03, GREEN, sides=m.q(8, 4))
            for k, (x, y, z) in enumerate(helix[1::2]):
                with m.at(x * 1.2, y * 1.2, z - 0.035):
                    bulb_at(m, 0.022, BULBS[(k + 2 * s) % len(BULBS)])

        # The tree beside it: bulbs in a spiral round its front, and a star on top.
        with m.at(s * CYPRESS["x"], CYPRESS["y"], CYPRESS["up"]):
            for k in range(30):
                t, a = 0.06 + 0.86 * k / 30, k * 0.86
                if math.sin(a) < 0.35:
                    r = cypress_radius(CYPRESS["w"], t) * 1.08 + 0.02
                    with m.at(r * math.cos(a), r * math.sin(a), CYPRESS["h"] * t):
                        bulb_at(m, 0.022, BULBS[k % len(BULBS)])
            with m.at(z=CYPRESS["h"] + 0.055):
                star(m, 0.08)

        # A present beside the strip of carpet, clear of the trolley and of those who come in.
        with m.at(s * 0.64, 1.62, turn=s * 15):
            gift(m, 0.15, 0.15, 0.11, RED if s < 0 else "#2f7fe6", GOLD if s < 0 else FUR)

        # Garland along the lower edge of the curved sign, and a wreath on the curved desk below it.
        edge = [
            (s * 2.1 + dx, D / 2 - 0.275 + 0.09 * (dx / 0.76) ** 2, 1.17 + 0.05 * (dx / 0.76) ** 2) for dx in (-0.74, -0.37, 0, 0.37, 0.74)
        ]
        lit_garland(m, edge, droop=0.02, r=0.026, start=s)
        with m.at(s * 2.1, 1.12, 0.2):
            wreath(m, 0.09)

    # Garland along the outside of the fountain's rail.
    far, up = FOUNTAIN["r"] + 0.045, FOUNTAIN["rim"] + 0.1
    turns = [math.radians(-36 + 252 * k / 9) for k in range(10)]
    lit_garland(m, [(far * math.cos(a), FOUNTAIN["y"] + far * math.sin(a), up) for a in turns], droop=0.05, r=0.024)

    # A Santa hat on the hair of the pet in it.
    with m.at(-0.02, FOUNTAIN["y"] + FOUNTAIN["back"] + 0.06, FOUNTAIN["stand"] + 0.23 * FOUNTAIN["pet"], tilt=-8, lean=9):
        santa_hat(m, 0.17)
