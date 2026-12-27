"""The ski lodge at Christmas, as at the original's Christmas Party of 2008: a decorated tree with presents in the
corner by the map, a wreath over the way in and a lit garland along the back wall, stockings and garland on the
fireplace, and the moose in a Santa hat."""

from furniture import D, H
from holiday.kit import FUR, GOLD, RED, christmas_tree, garland, gift, lit_garland, santa_hat, stocking, wreath
from rooms.skiLodge import HEARTH, LOW, MOOSE


def build(m):
    with m.at(z=LOW):
        room(m)


def room(m):
    # A lit garland under the beam along the back wall, from post to post, going up into the beam short of the tree.
    lit_garland(m, [*((x, D / 2 - 0.26, H - 0.17) for x in (-3.05, -0.55, 1.02)), (1.8, D / 2 - 0.13, H - 0.04)], droop=0.1, every=1)

    # A wreath before the roof over the way in (rooms/skiLodge.py: door_logs), clear of the opening.
    with m.at(-1.2, D / 2 - 0.27, 1.4):
        wreath(m, 0.1, baubles=m.full)

    # On the fireplace (rooms/skiLodge.py: hearth), garland along the log that is its mantel, and three stockings on that, clear
    # of the fire.
    with m.at(**HEARTH):
        garland(m, [(-0.6, -0.31, 0.96), (0, -0.31, 0.96), (0.6, -0.31, 0.96)], r=0.028, droop=0.04, baubles=m.full)
        for x, color in ((-0.5, RED), (-0.3, "#2f7d3a"), (0.42, RED)):
            with m.at(x, -0.335, 0.9, scale=1.1):
                stocking(m, color)

    # The moose's Santa hat, between its horns.
    with m.at(**MOOSE), m.at(0, -0.16, 0.25, tilt=-12):
        santa_hat(m, 0.13)

    # The tree in the back left corner, in front of the shelf and clear of the side door, with presents before it.
    with m.at(-2.72, 1.6):
        christmas_tree(m, 0.9)
    for x, y, turn, size, color, ribbon in (
        (-2.26, 1.66, 20, 0.15, "#2f7fe6", GOLD),
        (-2.42, 1.4, -15, 0.13, RED, FUR),
        (-2.2, 1.42, 35, 0.11, "#a64fd6", GOLD),
    ):
        with m.at(x, y, turn=turn):
            gift(m, size, size, size * 0.8, color, ribbon)
