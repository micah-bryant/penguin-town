"""The pet shop at Christmas, dressed like the original's rooms at its Christmas parties: a lit garland swagged under
the pets' tube along the back wall, a decorated tree with presents in the front corner by the beds, and a wreath over
the doorway."""

from furniture import D
from holiday.kit import FUR, GOLD, christmas_tree, gift, lit_garland, wreath


def build(m):
    # Swags along the front of the tube on the back wall (rooms/petShop.py: 0.19 thick, its middle at y 1.98, 1.58 up).
    lit_garland(m, [(x, 1.74, 1.44 if x == 0 else 1.37) for x in (-1.75, -0.9, 0.0, 0.9, 1.7, 2.6)], droop=0.1)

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
