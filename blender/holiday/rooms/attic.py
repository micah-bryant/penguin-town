"""The attic at Christmas: big bulbs strung under the front roof beams and on the tree that grows through the room, a
lit garland along the bench of finds, presents, a bow on the round window, and the plush octopus in a Santa hat. The original's
attic stayed undecorated at its Christmas parties, so this follows the ski lodge below it."""

import math

from furniture import D, H
from holiday.kit import BULBS, bow, bulb_at, gift, light_string, lit_garland, santa_hat
from rooms.attic import CROWN, LIFT, TREE


def build(m):
    # Under the front pair of roof beams (y 1.72, 0.22 tall, leaning 11 degrees, 3.36 long, around x = +-1.62).
    for s in (-1, 1):
        a = math.radians(11)
        ends = [(s * (1.62 + t * math.cos(a)), 1.72, H + 0.36 - t * math.sin(a) - 0.01) for t in (-1.6, 0, 1.6)]
        light_string(m, ends, droop=0.06, spacing=m.q(0.12, 0.18), bulb=0.03, start=s + 1)

    # Bulbs on the front of the tree's leaves.
    with m.at(*TREE):
        for i, ((x, y, z), (w, d, h)) in enumerate(clump for clump in CROWN if clump[0][2] < H):
            for k, (dx, dz) in enumerate(((-0.27, 0.02), (0.22, -0.08), (0.0, 0.2))):
                with m.at(x + dx * w, y - 0.5 * d, z + dz * h):
                    bulb_at(m, 0.03, BULBS[(i * 3 + k) % len(BULBS)])

    # A lit garland along the front of the bench of finds (rooms/attic.py: 2.66 wide at x -0.2, its ends coming forward).
    lit_garland(m, [(x, 1.75, LIFT + 0.33) for x in (-1.18, -0.2, 0.78)], droop=0.07, r=0.026)

    # Presents beside the thing under a sheet, out of the way of the browsing spots.
    for x, y, turn, size, color in ((1.42, 1.8, 15, 0.16, "#d8262e"), (1.66, 1.62, -20, 0.12, "#2f7fe6")):
        with m.at(x, y, LIFT, turn=turn):
            gift(m, size, size, size * 0.75, color)

    # A bow on top of the round window's frame.
    with m.at(-0.15, D / 2 - 0.13, 1.28 + 0.6):
        bow(m, 0.3)

    # The octopus in the corner, in a Santa hat flopping back, away from its eyes.
    with m.at(-2.75, -1.8, turn=25), m.at(-0.03, 0, 0.53, turn=180, tilt=-6):
        santa_hat(m, 0.19)
