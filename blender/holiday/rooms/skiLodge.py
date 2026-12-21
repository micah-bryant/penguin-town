"""The ski lodge at Christmas, as at the original's Christmas Party of 2008: a decorated tree with presents in the
corner by the skis, a wreath over the way in and a lit garland along the back wall, stockings and garland on the
fireplace, and the moose in a Santa hat."""

from furniture import D, H, W
from holiday.kit import FUR, GOLD, RED, christmas_tree, garland, gift, lit_garland, santa_hat, stocking, wreath


def build(m):
    # A lit garland under the beam along the back wall, from post to post, stopping short of the ladder.
    lit_garland(m, [(x, D / 2 - 0.24, H - 0.12) for x in (-3.05, -1.9, -0.75, 0.15, 1.0, 2.15)], droop=0.06)

    # A wreath over the way in (rooms/skiLodge.py: an opening at x -1.2, 1.2 high, its trim 1.27), well under the
    # garland and clear of the opening.
    with m.at(-1.2, D / 2 - 0.04, 1.4):
        wreath(m, 0.1, baubles=m.full)

    # The fireplace faces -X, away from the game's camera: garland along its mantel and a big stocking in the middle,
    # and two more under the near end of the mantel (rooms/skiLodge.py: 1.31 long, 0.44 deep, at y -0.35; the
    # fireplace below it 1.15 by 0.34), which the camera sees.
    with m.at(2.98, -0.35, turn=-90):
        garland(m, [(-0.6, -0.27, 0.93), (0, -0.27, 0.93), (0.6, -0.27, 0.93)], r=0.028, droop=0.04, baubles=m.full)
        with m.at(0, -0.26, 0.9, turn=-90, scale=1.25):
            stocking(m, "#2f7d3a")
    for x, color in ((2.86, RED), (3.06, RED)):
        with m.at(x, -0.35 - 0.575 - 0.065, 0.9, turn=180, scale=1.2):
            stocking(m, color)

    # The moose's Santa hat, between its antlers.
    with m.at(W / 2, 1.15, 1.35, turn=-90), m.at(0, -0.2, 0.13, tilt=-12):
        santa_hat(m, 0.085)

    # The tree in the back left corner, in front of the skis and clear of the side door, with presents before it.
    with m.at(-2.72, 1.6):
        christmas_tree(m, 0.9)
    for x, y, turn, size, color, ribbon in (
        (-2.32, 1.45, 20, 0.15, "#2f7fe6", GOLD),
        (-2.58, 1.2, -15, 0.13, RED, FUR),
        (-2.28, 1.17, 35, 0.11, "#a64fd6", GOLD),
    ):
        with m.at(x, y, turn=turn):
            gift(m, size, size, size * 0.8, color, ribbon)
