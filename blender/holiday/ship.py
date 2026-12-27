"""The Pirate Ship at Christmas: strings of big bulbs along its rail and from the mast to both ends, a wreath over the gangway's side, a
bow under the crow's nest, and candy canes where one comes aboard."""

import ship as s
from holiday.kit import bulbs_along, candy_cane, light_bow, light_wreath, small_tree
from models.ship import GANGWAY, LOW_DECK, MAST, MAST_TOP, MIDDLE, SHARE


def build(m):
    with m.at(*MIDDLE, LOW_DECK, scale=SHARE):
        for side in (-1, 1):
            for x1, x2 in ((s.STERN + 0.05, 0.3), (1.15, 3.1)) if side < 0 else ((s.STERN + 0.05, 3.1),):
                line = [s.hull(x, s.sheer(x, side) + 0.08, side, 0.09 if side < 0 else 0.03) for x in s.steps(x1, x2, 0.42)]
                bulbs_along(m, line, droop=0.05, spacing=0.3, size=2.2, web_wire=0.015)
        x, y = MAST
        top, tip = (x, y, MAST_TOP - 0.05), (1.82, 0.17, 2.62)  # of the yard
        for start, end, droop in ((top, tip, 0.12), (tip, (4.0, 0.14, 0.92), 0.2), (top, (-2.35, 1.4, 1.5), 0.35)):
            bulbs_along(m, [start, end], droop=droop, spacing=0.36, size=2.4, web_wire=0.015)
        with m.at(x, y - 0.4, 2.62):
            light_bow(m, 0.4)
        with s.before(m, 1.2, -0.12, -1, 0.05):
            light_wreath(m, 0.17)
        with m.at(2.15, 0.7, s.HIGH):
            small_tree(m, 1.0)
        for side in (-1, 1):
            with m.at(GANGWAY + side * 0.52, -2.38, -LOW_DECK / SHARE, turn=0 if side > 0 else 180):
                candy_cane(m, 0.62, 0.045, steps=8, sides=4)
