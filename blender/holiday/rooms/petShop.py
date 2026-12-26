"""The pet shop at Christmas, dressed like the original's rooms at its Christmas parties: a lit garland swagged under
the pets' tube over the door and along the hutch, a wreath on the workshop, a small tree on the crate by the till, and presents."""

from furniture import D
from holiday.kit import FUR, GOLD, christmas_tree, gift, lit_garland, wreath


def build(m):
    # Swags under the front of the tube over the door, as far as the workshop (rooms/petShop.py: 0.23 thick, 2 up).
    lit_garland(m, [(-0.64, 1.68, 1.74), (0.0, 1.68, 1.66), (0.7, 1.68, 1.74), (1.43, 1.86, 1.6)], droop=0.07)
    with m.at(-1.95, 2.06, turn=8):  # along the hutch's ledge
        lit_garland(m, [(x, -0.9, 1.1) for x in (-0.76, -0.25, 0.25, 0.76)], droop=0.06)

    # On the green front over the cannon.
    with m.at(1.96, D / 2 - 0.3, 1.43):
        wreath(m, 0.11, baubles=m.full)

    with m.at(-2.36, -1.97, 0.588):  # on the crate
        christmas_tree(m, 0.46)
    for x, y, z, turn, size, color, ribbon in (
        (2.6, -0.2, 0, 15, 0.17, "#d8262e", GOLD),
        (2.79, -0.13, 0, -20, 0.12, "#2f7fe6", FUR),
        (-2.38, -1.41, 0.365, 40, 0.11, "#f6c431", "#d8262e"),
    ):
        with m.at(x, y, z, turn=turn):
            gift(m, size, size, size * 0.75, color, ribbon)
