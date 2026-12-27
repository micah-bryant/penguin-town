"""The sport shop at Christmas, dressed in the style of the original's shops at its Christmas parties: a decorated tree
with presents beside the door, lit garlands along the till and over the fitting rooms' sign with stockings hung
under it, a wreath over the cups, and a Santa hat on the backboard."""

from furniture import D, W
from holiday.kit import GOLD, RED, christmas_tree, gift, lit_garland, santa_hat, stocking, wreath
from rooms.sportShop import HUT, TILL


def build(m):
    # Where the wall is bare, between the surfboards and the door.
    with m.at(0.98, 1.89):
        christmas_tree(m, 0.9)
    for x, y, turn, size, color, ribbon in (
        (2.86, 1.86, 20, 0.2, RED, GOLD),
        (2.56, 1.96, -12, 0.15, "#2f7d3a", RED),
        (2.95, 1.55, 40, 0.14, "#f0892a", "#2f7d3a"),
    ):
        with m.at(x, y, turn=turn):
            gift(m, size, size, size * 0.75, color, ribbon)

    # On the right wall, over the cups.
    with m.at(W / 2, -0.62, 1.66, turn=-90), m.at(0, -0.04):
        wreath(m, 0.16)

    # Along the front of the till, under both of its tops.
    with m.at(*TILL[:2], turn=TILL[2]):
        lit_garland(m, [(x, -0.26, 0.36) for x in (-0.66, -0.16)], droop=0.05, r=0.024, every=3)
        lit_garland(m, [(x, -0.285, 0.275) for x in (-0.1, 0.27, 0.64)], droop=0.05, r=0.024, every=3)

    # Along the top of the fitting rooms' sign, and stockings under it, on the posts between the curtains, which move.
    with m.at(*HUT[:2], turn=HUT[2]):
        lit_garland(m, [(x, -0.1, 1.65 + 0.02 * x) for x in (-0.86, -0.01, 0.84)], droop=0.025, r=0.026, every=2, start=3)
        for x, color in ((-0.31, RED), (0.31, "#2f9a48")):
            with m.at(x, -0.075, 1.32):
                stocking(m, color)

    # On the top corner of the backboard, flopping in toward the middle.
    with m.at(0.27, D / 2 - 0.045, 1.76, turn=180):
        santa_hat(m, 0.075)
