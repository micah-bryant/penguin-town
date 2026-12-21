"""The book room at Christmas, after the original's Christmas Party of 2008: garland with red bows and pale baubles
along the top of the walls, a tall candy cane beside the door, advent candles on the news desk, lights along
the bookcase and a Santa hat on the corner of the newspaper's sign."""

import math

from furniture import D, H, W
from holiday.kit import DARK_GREEN, RED, candy_cane, light_string, santa_hat, swag
from rooms.bookRoom import OFFICE

PALE = ("#bfe6f2", "#e8f4fa")


def candles(m):
    """Three red candles of different heights in a ring of holly, lit."""
    for k in range(m.q(10, 6)):
        a = math.tau * k / m.q(10, 6)
        with m.at(0.075 * math.cos(a), 0.075 * math.sin(a), 0.02):
            m.ball(0.035, DARK_GREEN, scale=(1.2, 0.7, 0.45), sides=m.q(8, 4))
    for x, y, h in ((-0.035, 0.02, 0.12), (0.04, 0.03, 0.09), (0.0, -0.035, 0.07)):
        with m.at(x, y):
            m.cyl(0.02, h, RED, sides=m.q(10, 5))
            with m.at(z=h + 0.018):
                m.ball(0.012, "#ffd35a", scale=(1, 1, 1.6), sides=m.q(8, 4), material="glow")


def build(m):
    top = H - 0.1
    back = D / 2 - 0.08
    side = W / 2 - 0.09
    # Garland on the back wall: the hooks keep clear of the art's sign, the partition and the newspaper's sign, and
    # one hangs on each fan's beam.
    swag(m, (-side, back, top), (-1.97, back, top), 2, bows=(1,), baubles=PALE)
    swag(m, (-1.02, back, top), (-0.02, back, top), 1, baubles=PALE)
    swag(m, (1.55, back, top), (side, back, top), 2, bows=(1,), baubles=PALE)
    for s in (-1, 1):
        swag(m, (s * side, back - 0.06, top), (s * side, -D / 2 + 0.1, top), 4, bows=(1, 3), droop=0.06, baubles=PALE)

    # A tall candy cane against the wall right of the door, hooked toward it.
    with m.at(2.62, D / 2 - 0.1):
        candy_cane(m, 0.8, r=0.04)

    # Advent candles on the free end of the news desk, beside the reporter.
    with m.at(0.95 + 0.557, 1.05 + 0.096, 0.36, scale=1.4):
        candles(m)

    # Bulbs along the front of the bookcase's top in the writers' corner.
    edge = D / 2 - 0.31
    light_string(
        m, [(-3.0, edge, OFFICE + 0.95), (-2.55, edge, OFFICE + 0.95), (-2.1, edge, OFFICE + 0.95)], droop=0.05, spacing=0.13, bulb=0.026
    )

    # A Santa hat on the top left corner of the newspaper's sign.
    with m.at(1.0 - 0.4, D / 2 - 0.07, 1.42 + 0.17, lean=-20):
        santa_hat(m, 0.1)
