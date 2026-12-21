"""The sport shop at Christmas, dressed in the style of the original's shops at its Christmas parties: a decorated tree
with presents in the corner past the till, a lit garland along the till and over the fitting rooms' sign with
stockings hung under it, a wreath between the hoop and the skis, and a Santa hat on the backboard."""

from furniture import D
from holiday.kit import GOLD, RED, christmas_tree, gift, lit_garland, santa_hat, stocking, wreath


def build(m):
    # The tree in the back right corner, between the door and the wall, where nobody walks, forward of the poster on
    # the wall behind it.
    with m.at(2.7, 1.67):
        christmas_tree(m, 0.9)
    for x, y, turn, size, color, ribbon in ((2.3, 1.98, 25, 0.15, RED, GOLD), (3.0, 1.2, 40, 0.14, "#f0892a", "#2f7d3a")):
        with m.at(x, y, turn=turn):
            gift(m, size, size, size * 0.75, color, ribbon)

    # A wreath on the back wall, between the hoop and the skis, under the flags.
    with m.at(0.56, D / 2 - 0.045, 1.5):
        wreath(m, 0.14)

    # A lit garland along the front of the till (rooms/sportShop.py: 1.1 long, 0.36 deep and high).
    with m.at(2.45, 0.55, turn=-90):
        lit_garland(m, [(x, -0.24, 0.31) for x in (-0.55, 0, 0.55)], droop=0.06, r=0.024, every=3)

    # Along the top of the fitting rooms' sign (1.6 wide, its top 1.43 up).
    with m.at(-2.5, 1.15, turn=65):
        lit_garland(m, [(x, -0.05, 1.46) for x in (-0.8, 0, 0.8)], droop=0.025, r=0.026, every=2, start=3)

    # Stockings hung under the sign, in front of the curtain, where the camera sees them.
    with m.at(-2.5, 1.15, turn=65):
        for x, color in ((-0.5, RED), (0.0, "#2f9a48"), (0.5, RED)):
            with m.at(x, -0.06, 1.17):
                stocking(m, color)

    # A Santa hat on the top corner of the backboard (0.56 wide, its top 1.87 up), flopping in toward the middle.
    with m.at(0.2, D / 2 - 0.08, 1.87, turn=180):
        santa_hat(m, 0.075)
