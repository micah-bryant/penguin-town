"""The gift shop at Christmas, as at the original's Holiday Party of 2010: big bulbs along the truss over the stage, red tinsel
along the till, a wreath, garland and stockings on the brick wall behind the runway, and presents. The green wig and the golden fish
wear Santa hats."""

from furniture import D
from holiday.kit import FUR, GOLD, garland, gift, light_string, lit_garland, santa_hat, stocking, wreath

TINSEL = "#d23a3a"


def build(m):
    # Big bulbs along the front of the truss (rooms/giftShop.py), which bows out from the wall.
    bow = [(-1.77, 2.06), (-1.3, 1.76), (-0.82, 1.66), (-0.35, 1.64), (0.12, 1.66), (0.6, 1.76), (1.07, 2.06)]
    light_string(m, [(x, y, 1.93) for x, y in bow], droop=0.03, spacing=m.q(0.11, 0.15), bulb=0.032)

    # On the brick wall: a wreath, and garland along the steel bar with a stocking on either side of the way out.
    with m.at(-0.35, D / 2 - 0.09):
        with m.at(z=1.2):
            wreath(m, 0.15, baubles=m.full)
        garland(m, [(-0.54, -0.04, 0.82), (0, -0.05, 0.82), (0.54, -0.04, 0.82)], r=0.028, droop=0.02, baubles=m.full)
        for x, color in ((-0.46, "#d8262e"), (0.46, "#2f7d3a")):
            with m.at(x, -0.05, 0.76):
                stocking(m, color)

    # Fat red tinsel with bulbs along the front edge of the till's top, as in the original's shop in 2010.
    with m.at(2.35, 0.75, turn=-90):
        lit_garland(m, [(x, -0.25, 0.36) for x in (-0.6, 0, 0.6)], droop=0.015, r=0.04, every=2, color=TINSEL)

    with m.at(2.45, -1.62, 0.76):
        santa_hat(m, 0.09)
    with m.at(-2.72, -0.12, 1.45, turn=-12, scale=1.15), m.at(0.02, -0.12, 0.2, tilt=8):
        santa_hat(m, 0.13)

    # Presents by the mirror, before the glasses and on the ledge.
    for x, y, z, turn, size, color, ribbon in (
        (-2.98, 0.24, 0, 20, 0.2, "#2f9a48", GOLD),
        (-2.76, 0.3, 0, -10, 0.13, "#a64fd6", FUR),
        (2.06, -1.92, 0, 30, 0.18, "#2f7fe6", FUR),
        (1.84, -1.98, 0, -12, 0.12, "#d8262e", GOLD),
        (-2.62, 1.05, 1.13, 15, 0.16, "#d8262e", GOLD),
    ):
        with m.at(x, y, z, turn=turn):
            gift(m, size, size, size * 0.75, color, ribbon)
