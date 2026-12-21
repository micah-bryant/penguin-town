"""The pet shop at Christmas, dressed like the original's rooms at its Christmas parties: a lit garland swagged under
the pets' tube along the back wall, a decorated tree with presents in the front corner by the beds, a wreath over the
doorway, and Santa hats on two of the pets on the play floor."""

from furniture import D
from holiday.kit import FUR, GOLD, christmas_tree, gift, lit_garland, santa_hat, wreath


def build(m):
    # Swags under the tube along the back wall (rooms/petShop.py: at y 2.06, 1.62 up, 0.1 thick), clear of the hutch.
    # Over the doorway they meet higher, up under the tube where it rises, to leave room for the wreath below.
    lit_garland(m, [(x, 2.0, 1.57 if x == 0 else 1.5) for x in (-1.75, -0.9, 0.0, 0.9, 1.7, 2.6)], droop=0.1)

    # A wreath over the doorway (at x 0, 1.2 high, its trim 0.07 deeper), between the swags.
    with m.at(0, D / 2 - 0.08, 1.35):
        wreath(m, 0.11, baubles=m.full)

    # The tree in the front corner, past the pink bed, where nobody walks.
    with m.at(-2.8, -1.82):
        christmas_tree(m, 1.0)
    for x, y, turn, size, color, ribbon in (
        (-2.4, -1.98, 15, 0.16, "#d8262e", GOLD),
        (-2.47, -1.62, -20, 0.12, "#2f7fe6", FUR),
        (-2.92, -1.38, 40, 0.13, "#f6c431", "#d8262e"),
    ):
        with m.at(x, y, turn=turn):
            gift(m, size, size, size * 0.75, color, ribbon)

    # Santa hats on the blue pet and the red one on the play floor (models/pet.py: a ball 0.11 across, 0.09 up).
    for x, y, turn in ((-0.05, -0.3, 30), (0.5, -0.65, 120)):
        with m.at(x, y, 0.02, turn=turn), m.at(0, 0.01, 0.18, tilt=-10, turn=90):
            santa_hat(m, 0.085)
