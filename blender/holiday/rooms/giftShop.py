"""The gift shop at Christmas, as at the original's Holiday Party of 2010: big bulbs along the top of the back wall,
red tinsel along the till, stockings under a garland on the brick wall behind the stage, a wreath over the door, a Santa hat on the
hat stand and presents in the corners."""

from furniture import D, H
from holiday.kit import FUR, GOLD, garland, gift, light_string, lit_garland, santa_hat, stocking, wreath

TINSEL = "#d23a3a"


def build(m):
    # Big bulbs along the top of the back wall, above the spotlights.
    light_string(m, [(x, D / 2 - 0.04, H - 0.05) for x in (-3.15, -1.6, 0, 1.6, 3.15)], droop=0.08, spacing=m.q(0.13, 0.19), bulb=0.03)

    # A wreath over the door (rooms/giftShop.py: at x 1.35, 1.2 tall).
    with m.at(1.35, D / 2 - 0.045, 1.56):
        wreath(m, 0.13, baubles=m.full)

    # Fat red tinsel with bulbs along the front edge of the till's top, as in the original's shop in 2010
    # (rooms/giftShop.py: 1.2 long and 0.36 deep, its top 0.36 up).
    with m.at(2.35, 0.75, turn=-90):
        lit_garland(m, [(x, -0.19, 0.38) for x in (-0.6, 0, 0.6)], droop=0.015, r=0.04, every=2, color=TINSEL)

    # Garland along the top of the brick wall behind the stage, with stockings hung from it like a mantel's
    # (rooms/giftShop.py: 1.1 wide at x -0.35, 1.5 high).
    with m.at(-0.35, D / 2 - 0.06):
        garland(m, [(-0.55, -0.03, 1.5), (0, -0.03, 1.5), (0.55, -0.03, 1.5)], r=0.026, droop=0.04, baubles=m.full)
        for x, color in ((-0.32, "#d8262e"), (0.0, "#2f7d3a"), (0.32, "#d8262e")):
            with m.at(x, -0.05, 1.45):
                stocking(m, color)

    # A Santa hat on top of the hat stand.
    with m.at(-2.85, -1.9, 1.0):
        santa_hat(m, 0.075)

    # Presents in the corners, by the hat stand and the costume chest.
    for x, y, turn, size, color, ribbon in (
        (-2.45, -1.95, 20, 0.2, "#2f9a48", GOLD),
        (-2.6, -1.62, -10, 0.14, "#a64fd6", FUR),
        (2.98, -1.98, 30, 0.16, "#2f7fe6", FUR),
    ):
        with m.at(x, y, turn=turn):
            gift(m, size, size, size * 0.75, color, ribbon)
