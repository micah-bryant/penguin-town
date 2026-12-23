"""The school at Christmas, dressed in the style of the original's Christmas Party of 2008 (it has no picture of its
own): garland with red bows above the board, paper snowflakes on the classroom's windows, garland and a wreath on the
right wall, a decorated tree with a present beside the desks, and a Santa hat on the trophy."""

from furniture import D, H, W
from holiday.kit import GOLD, RED, christmas_tree, present, room_bow, santa_hat, snowflake, swag, wreath

PAPER = "#ffffff"


def build(m):
    top = H - 0.08
    # Above the board and the door, up to the half wall; the canteen has its flags.
    swag(m, (-W / 2 + 0.07, D / 2 - 0.06, top), (0.9, D / 2 - 0.06, top), 4, bows=(1, 3))

    # Paper snowflakes stuck on the windows of the left wall, in front of the bars.
    for y in (0.9, -0.3):
        with m.at(-W / 2, y, 0.75, turn=90):
            for x, z, r in ((-0.12, 0.3, 0.075), (0.11, 0.62, 0.065)):
                with m.at(x, 0.012, z):
                    snowflake(m, r, PAPER)

    # The tree beside the desks, clear of the way in.
    with m.at(-0.15, -0.5):
        christmas_tree(m, 0.75)
    with m.at(-0.2, -0.12, turn=-15):
        present(m, 0.17, 0.17, 0.13, RED, GOLD)

    # Garland along the top of the right wall, and a wreath by the counter.
    swag(m, (W / 2 - 0.09, D / 2 - 0.1, top), (W / 2 - 0.09, -D / 2 + 0.1, top), 4, bows=(1, 3), droop=0.08)
    with m.at(W / 2 - 0.03, 0.85, 1.25, turn=-90):
        wreath(m, 0.18, ribbon=False, baubles=False)
        with m.at(0, -0.08, -0.18):
            room_bow(m, 0.28)

    # A Santa hat on the trophy on top of the half wall, sitting on its rim.
    with m.at(0.95, 1.7 - 0.3, 1.1 + 0.05 + 0.34 + 0.01):
        santa_hat(m, 0.13)
