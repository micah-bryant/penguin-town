"""The coffee shop at Christmas, after the original's Christmas Party of 2008: green garland with baubles and big red bows along the top
of the walls, a light string over the door, a wreath and decorated trees: one between the door and the bar, and the one in its pot.
The coffee machine wears a Santa hat."""

import itertools
import math

from furniture import D, H, W
from holiday.kit import (
    BULBS,
    FUR,
    GOLD,
    SWAG_BAUBLES,
    bulb_at,
    christmas_tree,
    gift,
    light_string,
    lit_garland,
    room_bow,
    santa_hat,
    star,
    stocking,
    swag,
    wreath,
)
from rooms.coffeeShop import BARISTA, CORNER, DECK, DOORWAY, WELL, WELL_FRONT


def baubles(first):
    """The colors of the baubles, from one of them on."""
    first %= len(SWAG_BAUBLES)
    return SWAG_BAUBLES[first:] + SWAG_BAUBLES[:first]


def build(m):
    top = H - 0.1
    back, side = D / 2 - 0.1, W / 2 - 0.09
    # Along the back wall, the slanted one and those around the stairs, then down both side walls.
    line = [
        (-side, back),
        (CORNER[0] - 0.03, back),
        (WELL - 0.1, CORNER[1] - 0.03),
        (WELL - 0.1, WELL_FRONT - 0.09),
        (side, WELL_FRONT - 0.09),
    ]
    at = 0
    for (a, b), spans, bows in zip(itertools.pairwise(line[:-1]), (7, 1, 2), ((2, 6), (), ())):
        # Above the sign over the door. Where two of them meet, both have the same bauble.
        swag(m, (*a, top + 0.07), (*b, top + 0.07), spans, bows=bows, droop=0.07, baubles=baubles(at))
        at += spans
    # Over the lamp on the newspaper's sign.
    over = [(line[3][0], top + 0.07), (2.36, top + 0.21), (2.86, top + 0.21), (side, top + 0.07)]
    for k, ((x1, z1), (x2, z2)) in enumerate(itertools.pairwise(over)):
        y = line[3][1]
        swag(m, (x1, y, z1), (x2, y, z2), 1, droop=0.02, baubles=baubles(at + k))
    swag(m, (-side, back - 0.06, top), (-side, -D / 2 + 0.1, top), 4, bows=(2,))
    swag(m, (side, WELL_FRONT - 0.1, top), (side, -D / 2 + 0.1, top), 3, bows=(2,))

    # Bulbs around the way out to the snow.
    x1, x2, high = DOORWAY[0] - 0.13, DOORWAY[1] + 0.13, DOORWAY[3] + 0.09
    corners = [(x1, DECK + 0.45), (x1, high), (x2, high), (x2, DECK + 0.45)]
    light_string(m, [(x, D / 2 - 0.1, z) for x, z in corners], droop=0.03, spacing=0.13, bulb=0.028)

    with m.at(W / 2 - 0.03, 0.3, 1.0, turn=-90):  # between the stairs and the arrow
        wreath(m, 0.16, ribbon=False, baubles=False)
        with m.at(0, -0.08, -0.16):
            room_bow(m, 0.24)

    with m.at(0.48, 1.99, DECK):
        christmas_tree(m, 0.68, lights=m.full)
    # On the crown of the tree in the pot, as rooms/coffeeShop.py has it.
    with m.at(-2.86, 1.86, DECK + 0.14):
        for k in range(12):
            a, up = k * 2.4, 0.42 + 0.045 * k
            out = 0.19 - 0.08 * (k / 12)
            with m.at(out * math.cos(a), out * math.sin(a), up):
                bulb_at(m, 0.028, BULBS[k % len(BULBS)])
        with m.at(z=1.1):
            star(m, 0.1)

    x, y = BARISTA
    with m.at(x + 0.405, y, DECK + 0.36, turn=-90), m.at(-0.1, 0.02, 0.46):  # on the glass with the beans
        santa_hat(m, 0.075)
    # Along the guests' side of the bar and of the fruit's counter, with stockings.
    edge = x - 0.395 - 0.2
    lit_garland(m, [(edge, y, DECK + 0.32) for y in (2.05, 1.7, 1.35, 1.0)], droop=0.04, r=0.026)
    with m.at(edge - 0.01, 1.87, DECK + 0.33, turn=-90, scale=0.8):
        stocking(m)
    lit_garland(m, [(-2.32, y, 0.32) for y in (-0.4, -0.72, -1.04, -1.36)], droop=0.04, r=0.026, start=2)

    for x, y, z, turn, size, color, ribbon in (
        (0.75, 2.06, DECK, 10, 0.1, "#2f7fe6", FUR),
        (0.3, 1.8, DECK, 25, 0.1, "#a64fd6", GOLD),
        (0.62, 1.78, DECK, -15, 0.09, "#2f9a48", FUR),
        (3.04, 0.38, 0, 12, 0.15, "#2f9a48", GOLD),
        (3.06, -2.06, 0, -20, 0.15, "#d8262e", GOLD),
    ):
        with m.at(x, y, z, turn=turn):
            gift(m, size, size, size * 0.8, color, ribbon)
