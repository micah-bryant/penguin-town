"""The command room at Christmas, as at the original's agents' headquarters and command room at the Christmas Party
of 2008: red tinsel with bulbs along the top of the back wall and over the great screen, stockings hanging from the
stage's table, a decorated tree with presents in the front corners, and a big red bow in the cell."""

from furniture import D, H
from holiday.kit import DARK_RED, FUR, GOLD, RED, bow, christmas_tree, gift, lit_garland, stocking
from rooms.commandRoom import STAGE

TINSEL = "#d23a3a"


def build(m):
    # Red tinsel along the top of the back wall on either side of the row of monitors (which spans x -1.43 to 1.43).
    for s in (-1, 1):
        lit_garland(m, [(s * x, D / 2 - 0.1, H - 0.06) for x in (3.15, 2.3, 1.5)], droop=0.05, r=0.045, start=2 + s, color=TINSEL)
    # Swags across the top of the great screen (2.1 wide, its face at y 2.1 and its top 1.4 up), below the monitors and
    # clear of the sign in its middle.
    lit_garland(m, [(x, D / 2 - 0.22, 1.42) for x in (-1.05, 0, 1.05)], droop=0.08, r=0.05, start=4, color=TINSEL)

    # Stockings along the front of the stage's table (rooms/commandRoom.py: 0.9 by 1.25, 0.26 high, at y 0.8).
    with m.at(0, 0.8 - 0.625 - 0.02, STAGE + 0.25):
        for x, color in ((-0.28, RED), (0.0, "#2f9a48"), (0.28, RED)):
            with m.at(x, scale=0.85):
                stocking(m, color)

    # The tree in the front right corner, past the laboratory, with presents.
    with m.at(2.42, -1.88):
        christmas_tree(m, 0.85)
    for x, y, turn, size, color, ribbon in ((-3.02, -1.92, 10, 0.18, RED, GOLD), (-3.02, -1.66, -15, 0.13, "#2f7fe6", FUR)):
        with m.at(x, y, turn=turn):
            gift(m, size, size, size * 0.75, color, ribbon)

    # A big red bow on the back wall of the cell.
    with m.at(-2.42, 0.15, 0.82):
        bow(m, 0.34, RED, DARK_RED)
