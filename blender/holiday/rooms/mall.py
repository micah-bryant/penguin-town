"""The mall at Christmas, dressed in the style of the original's Christmas Party of 2008 (it has no picture of its
own): garland with red bows along the balcony's railing, the two round topiaries downstairs turned into little trees
with bulbs, a star and a present each, Santa hats on the two dummies, and upstairs garland along the top of the back wall,
bulbs along the roof of the kiosk and a wreath over the doors."""

import itertools
import math

from furniture import D, H
from holiday.kit import BULBS, GOLD, RED, WHITE, bulb_at, light_string, present, room_bow, santa_hat, star, swag, wreath
from plants import clipped_balls
from rooms.mall import DOOR, EDGE, ROUND, TOPIARY, UP


def dress(m, seed):
    """Bulbs on the balls of the topiary, and a star on top."""
    for i, (z, size) in enumerate(clipped_balls(TOPIARY)):
        count = 9 - 2 * i
        for k in range(count):
            a = math.tau * (k + 0.5 * (i % 2)) / count
            with m.at(size * 0.55 * math.cos(a), size * 0.55 * math.sin(a), z + 0.05 * size * (-1) ** k):
                bulb_at(m, 0.022, BULBS[(k + 2 * i + seed) % len(BULBS)])
    with m.at(z=TOPIARY + 0.08):
        star(m, 0.075)


def build(m):
    rail = (EDGE + 0.03 - 0.04, UP + 0.36)
    for x1, x2, spans, bows in ((-3.1, -1.1, 3, (2,)), (1.1, 3.1, 3, (1,))):
        swag(m, (x1, rail[0], rail[1]), (x2, rail[0], rail[1]), spans, bows=bows, droop=0.08)
    for (x1, y1), (x2, y2) in itertools.pairwise(ROUND[::3]):
        swag(m, (x1, y1 - 0.04, rail[1]), (x2, y2 - 0.04, rail[1]), 1, droop=0.04)

    for s, seed in ((-1, 0), (1, 3)):
        with m.at(s * 1.35, 0.45, 0.13):
            dress(m, seed)
        with m.at(s * 1.6, 0.27, turn=s * 15):
            present(m, 0.16, 0.16, 0.13, (RED, "#2f7fe6")[s > 0], (GOLD, WHITE)[s > 0])

    # Santa hats on the dummies wearing coats downstairs, whose heads are 0.83 up.
    for y in (0.4, -0.7):
        with m.at(-2.9, y, 0.83 + 0.045, turn=40):
            santa_hat(m, 0.095)

    # Bulbs along the front edge of the kiosk's roof.
    eave = (1.76 + 0.05 - 0.23 - 0.01, UP + 0.85)
    light_string(m, [(-0.48, eave[0], eave[1]), (0.48, eave[0], eave[1])], droop=0.03, spacing=0.13, bulb=0.04)

    # Garland along the top of the back wall upstairs, hung from the columns between the shops, behind the flags.
    hooks = (-3.11, -1.97, -0.76, 0.76, 1.95, 3.11)
    for k, (x1, x2) in enumerate(itertools.pairwise(hooks)):
        swag(m, (x1, D / 2 - 0.08, H + 0.1), (x2, D / 2 - 0.08, H + 0.1), 1, bows=(1,) if k == 2 else (), droop=0.1)

    # A wreath over the doors, on the balcony.
    with m.at(DOOR, EDGE - 0.02, UP + 0.16):
        wreath(m, 0.14, ribbon=False, baubles=False)
        with m.at(0, -0.08, -0.14):
            room_bow(m, 0.24)
