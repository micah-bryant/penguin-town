"""Inside the lighthouse at Christmas: garland with big bulbs along the gallery's railing and the top of the wall, bulbs
around the stage, a decorated tree with presents by the stairs, a wreath, and a Santa hat on a buoy."""

import math

from holiday.kit import FUR, GOLD, RED, christmas_tree, gift, hang_bulbs, lit_garland, santa_hat, wreath
from rooms.lighthouse import EDGE, STAGE, TOP, UP, WALL, gallery_at, on_line, on_wall, reach


def build(m):
    # Along the gallery's railing, between its two flights of stairs.
    lit_garland(m, [(*gallery_at(s, reach(s) + 0.07)[:2], UP + 0.33) for s in (-1.7 + k * 0.6 for k in range(7))], droop=0.07)
    # Along the top of the round wall, on both sides of where the stairs go through it.
    for start, count in ((-6.6, 5), (-1.95, 9)):
        lit_garland(m, [(*on_line(WALL, start + k * 0.8, 0.09)[:2], TOP + 0.04) for k in range(count)], droop=0.07, start=3)

    # Around the stage, on both sides of its front steps.
    lip = [(x + 0.09 * max(0, 1 + y), y - 0.05 * max(0, -y), STAGE - 0.01) for x, y, _ in EDGE]
    for part in ([p for p in lip if p[1] < 0.6 and p[0] > -1.6], [p for p in lip if -2.75 < p[0] < -2.22 and p[1] < 0]):
        hang_bulbs(m, part[::5], droop=0.0, spacing=0.17, r=0.024, start=5)

    with m.at(2.82, -1.4):
        christmas_tree(m, 1.08)
    for x, y, size, high, color, ribbon in (
        (2.86, -1.94, 0.17, 0.12, RED, GOLD),
        (2.64, -1.74, 0.16, 0.16, "#2f8a45", RED),
        (3.02, -1.78, 0.12, 0.09, FUR, RED),
    ):
        with m.at(x, y, turn=math.degrees(x)):
            gift(m, size, size, high, color, ribbon)

    with on_wall(m, -3.35, 1.62, 0.08):
        wreath(m, 0.19, baubles=False)
    # On the buoy that stands on a crate.
    with m.at(1.94, 0.7, 0.935, turn=-30):
        santa_hat(m, 0.115)
