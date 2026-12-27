"""The mall at Christmas, dressed in the style of the original's Christmas Party of 2008 (it has no picture of its
own): garland with red bows along the gallery's railing, the two trees downstairs with bulbs, a star and a present each,
a Santa hat on the dummy, and upstairs garland along the beam and the back wall, bulbs along the roof of the kiosk and a
wreath over the doors."""

import itertools
import math

from furniture import D, H
from goods import DUMMY
from holiday.kit import BULBS, GOLD, RED, WHITE, bulb_at, garland, light_string, present, room_bow, santa_hat, star, swag, wreath
from rooms.mall import BAY, BENDS, CROWN, KIOSK, ROUND, STAND, TREES, UP, between, mirrored

RAIL = UP + 0.335


def tree_lights(m, seed):
    """Bulbs around each clump of a tree's crown, and a star on top."""
    for i, (z, wide, _) in enumerate(CROWN):
        count = 7 - i
        for k in range(count):
            a = math.tau * (k + 0.5 * (i % 2)) / count
            with m.at(wide * 0.52 * math.cos(a), wide * 0.52 * math.sin(a), z + 0.02 * (-1) ** k):
                bulb_at(m, 0.022, BULBS[(k + 2 * i + seed) % len(BULBS)])
    with m.at(z=CROWN[-1][0] + 0.13):
        star(m, 0.075)


def build(m):
    for line in (BENDS, mirrored(BENDS)):
        for (x1, y1), (x2, y2) in itertools.pairwise(line):
            swag(m, (x1, y1 - 0.07, RAIL), (x2, y2 - 0.07, RAIL), 2, bows=(1,) if abs(x1 + x2) > 5 else (), droop=0.03, is_twisted=True)
    for (x1, y1), (x2, y2) in itertools.pairwise(ROUND[::4]):
        swag(m, (x1, y1 - 0.07, RAIL), (x2, y2 - 0.07, RAIL), 1, droop=0.03, is_twisted=True)

    for k, x in enumerate(TREES):
        with m.at(x, 0.6):
            tree_lights(m, 3 * k)
        with m.at(x * 0.93, 0.3, turn=x * 10):
            present(m, 0.15, 0.15, 0.12, (RED, "#2f7fe6")[k], (GOLD, WHITE)[k])

    with m.at(STAND[0], STAND[1], UP + 0.24 + DUMMY + 0.035):  # on the dummy's head
        santa_hat(m, 0.062)

    # Bulbs along the front edge of the kiosk's roof.
    half, eave = KIOSK["wide"] / 2 - 0.02, (KIOSK["y"] - KIOSK["deep"] / 2 - 0.005, KIOSK["roof"] + 0.03)
    light_string(m, [(-half, *eave), (half, *eave)], droop=0.03, spacing=0.12, bulb=0.035)

    # Garland along the beam over the middle shops, and high on the wall in the two at the sides.
    for (x1, y1), (x2, y2) in itertools.pairwise(BAY[1:5]):
        swag(m, (x1, y1 - 0.03, H + 0.02), (x2, y2 - 0.03, H + 0.02), 2, bows=(1,) if x1 < 0 < x2 else (), droop=0.05, is_twisted=True)
    swag(m, (-3.14, D / 2 - 0.06, H - 0.02), (-2.0, D / 2 - 0.06, H - 0.02), 2, droop=0.05, is_twisted=True)
    # Over the shelf of hats there is no room for baubles.
    garland(m, [(x, D / 2 - 0.06, H - 0.02) for x in (2.0, 2.57, 3.14)], r=0.065, droop=0.05, baubles=False)

    # A wreath over the doors, on the gallery.
    with between(m, BENDS[1], BENDS[2]), m.at(0, -0.02, UP + 0.12):
        wreath(m, 0.13, ribbon=False, baubles=False)
        with m.at(0, -0.08, -0.13):
            room_bow(m, 0.22)
