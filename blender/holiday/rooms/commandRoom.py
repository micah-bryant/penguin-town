"""The command room at Christmas, as at the original's agents' headquarters and command room at the Christmas Party
of 2008: red tinsel with bulbs over the great screen and the cell, garlands along the side walls and on the railings of
the lift, stockings hanging from the table, a decorated tree with presents, and one in the cell."""

import math

from furniture import SEAT, D, H, W
from holiday.kit import DARK_RED, FUR, GOLD, RED, bow, christmas_tree, gift, lit_garland, santa_hat, stocking, wreath
from rooms.commandRoom import CELL, DECK, HIGH, LIFT, LIFT_AT

TINSEL = "#d23a3a"


def build(m):
    # Across the top of the great screen, below the monitors, with a wreath around the sign in its middle.
    lit_garland(m, [(x, D / 2 - 0.2, 1.43) for x in (-1.0, -0.33, 0.33, 1.0)], droop=0.05, r=0.036, start=4, color=TINSEL)
    with m.at(0, D / 2 - 0.16, 1.125):
        wreath(m, 0.27, thick=0.032, twisted=True, bow_at=128)

    # From the pipes along both side walls, and around the front of the cell with a bow at its corner.
    for s in (-1, 1):
        ends = (-2.1, -1.4, -0.7, 0) if s < 0 else (-2.1, -1.5, -0.9, -0.3, 0.3)
        lit_garland(m, [(s * (W / 2 - 0.13), y, H - 0.31) for y in ends], droop=0.1, r=0.035, start=2 + s)
    a, b, c = ((x, y - 0.07, 0.8) for x, y in CELL)
    lit_garland(
        m, [a, tuple((p + q) / 2 for p, q in zip(a, b)), b, tuple((p + q) / 2 for p, q in zip(b, c)), c], droop=0.05, r=0.03, color=TINSEL
    )
    with m.at(b[0], b[1] - 0.03, 0.79):
        bow(m, 0.24, RED, DARK_RED)

    # On the railings to both sides of the lift.
    x, y = LIFT_AT
    for start, end in ((206, 150), (-26, 30)):
        around = [math.radians(start + (end - start) * k / 3) for k in range(4)]
        lit_garland(m, [(x + 0.56 * math.cos(t), y + 0.56 * math.sin(t), LIFT + 0.2) for t in around], droop=0.04, r=0.022, color=TINSEL)

    # Stockings along the front of the table.
    with m.at(0, 0.86 - 0.7 - 0.02, DECK + 0.225):
        for x, color in ((-0.25, RED), (0.0, "#2f9a48"), (0.25, RED)):
            with m.at(x, scale=0.75):
                stocking(m, color)

    # A Santa hat on the white dish that watches the cell.
    with m.at(-2.61, 0.68, HIGH + 0.385, turn=24, tilt=-8):
        santa_hat(m, 0.11)

    # A tree in front, with presents, and one that somebody has sent into the cell.
    with m.at(-1.42, -1.86):
        christmas_tree(m, 0.8)
    for x, y, z, turn, size, color, ribbon in (
        (-1.7, -2.04, 0, 10, 0.17, RED, GOLD),
        (-1.12, -2.03, 0, -15, 0.13, "#2f7fe6", FUR),
        (-2.8, 0.17, SEAT + 0.051, 12, 0.13, "#2f9a48", GOLD),
    ):
        with m.at(x, y, z, turn=turn):
            gift(m, size, size, size * 0.75, color, ribbon)
