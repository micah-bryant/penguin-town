"""The book room at Christmas, after the original's Christmas Party of 2008: garland with red bows and pale baubles
along the top of the walls, a tall candy cane beside the door, advent candles on the news desk, lights along
the bookcase, a Santa hat on the penguin that holds the newspaper's sign, and presents."""

import math

from furniture import D, H, W
from holiday.kit import DARK_GREEN, FUR, GOLD, RED, candy_cane, gift, light_string, santa_hat, swag
from rooms.bookRoom import BOOKCASE, NEWS_DESK, NEWS_TOP, OFFICE, SIGN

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
    swag(m, (-side, back, top), (-1.97, back, top), 2, bows=(1,), baubles=PALE, is_twisted=True)
    swag(m, (-1.02, back, top), (-0.02, back, top), 1, baubles=PALE, is_twisted=True)
    swag(m, (1.46, back, top), (side, back, top), 2, bows=(1,), baubles=PALE, is_twisted=True)
    for s in (-1, 1):
        swag(m, (s * side, back - 0.06, top), (s * side, -D / 2 + 0.1, top), 4, bows=(1, 3), droop=0.06, baubles=PALE, is_twisted=True)

    # A tall candy cane against the wall right of the door, hooked toward it.
    with m.at(2.62, D / 2 - 0.1):
        candy_cane(m, 0.8, r=0.04)

    # Advent candles on the free end of the news desk.
    with m.at(NEWS_DESK[0] + 0.585, NEWS_DESK[1] + 0.15, NEWS_TOP):
        candles(m)

    # Bulbs along the front of the bookcase's top in the writers' corner.
    along, long, high = BOOKCASE
    edge, top = -W / 2 + 0.405, OFFICE + high - 0.012
    light_string(m, [(edge, along + s * (long / 2 - 0.05), top) for s in (-1, 0, 1)], droop=0.05, spacing=0.13, bulb=0.026)

    with m.at(**SIGN), m.at(0.025, -0.06, 0.385, lean=10):
        santa_hat(m, 0.12)

    # Presents beside the candy cane and by the coat rack in the writers' corner.
    for x, y, z, turn, size, color, ribbon in (
        (2.98, 1.98, 0, -20, 0.19, "#2f7fe6", GOLD),
        (2.8, 1.86, 0, 25, 0.13, RED, FUR),
        (-0.82, 2.0, OFFICE, 15, 0.17, "#2f9a48", GOLD),
    ):
        with m.at(x, y, z, turn=turn):
            gift(m, size, size, size * 0.8, color, ribbon)
