"""The hotel's roof at Christmas. The original had no roof to copy, so it is dressed in the style of its 2008 party:
big bulbs under the edge of the round roof and around the glass domes over the booths, garland with bulbs along the
glass at the back, a wreath on the stone pillar, and a decorated tree with presents in the corner."""

import math

from furniture import D
from holiday.kit import GOLD, GREEN, RED, bauble_tree, hang_bulbs, looped_present, sag, wreath


def build(m):
    # Bulbs hanging from the bright band at the edge of the round roof over the corner (rooms/rooftop.py, along_roof).
    edge = [(-3.2 + 2.5 * 0.95 * math.cos(a), 2.25 + 2.5 * 0.75 * math.sin(a), 1.45) for a in (math.radians(d) for d in range(-88, 1, 8))]
    hang_bulbs(m, edge, droop=0.0, spacing=0.17, r=0.03)

    # Garland with bulbs along the front of the hedge at the back (rooms/rooftop.py: 6.2 wide, about 0.5 high).
    hedge = [(-3.05 + k * 6.1 / 10, D / 2 - 0.06, 0.47) for k in range(11)]
    m.tube(sag(hedge, 0.08, m.q(8, 3)), 0.04, GREEN, sides=m.q(8, 4))
    hang_bulbs(m, [(x, y, z - 0.03) for x, y, z in hedge], droop=0.08, spacing=0.2, r=0.028, start=2)

    # Bulbs around the rims of the glass domes over the booths (rooms/rooftop.py: radius 0.42, 0.92 high).
    for x in (-0.6, 1.05):
        with m.at(x, -1.42, 0.92):
            count = m.q(14, 10)
            rim = [(0.43 * math.cos(2 * math.pi * k / count), 0.43 * math.sin(2 * math.pi * k / count), 0) for k in range(count + 1)]
            hang_bulbs(m, rim, droop=0.0, spacing=0.14, r=0.026, start=round(x * 3))

    # A wreath on the front of the stone pillar at the end of the round roof.
    with m.at(-1.0, D / 2 - 0.12 - 0.09, 1.05):
        wreath(m, 0.15, baubles=False)

    # The tree in the corner at the back right, inside the glass, with presents.
    with m.at(2.84, 1.86):
        bauble_tree(m, 0.75)
    for x, y, w, h, color, ribbon in ((2.6, 1.6, 0.13, 0.1, RED, GOLD), (2.95, 1.52, 0.11, 0.12, "#2f8a45", RED)):
        with m.at(x, y, turn=x * 50):
            looped_present(m, w, h, color, ribbon)
