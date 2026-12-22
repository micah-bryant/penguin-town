"""The snack stand at Christmas: garland along the counter with a bow in the middle, bulbs under the awning, a candy cane
at each end of the counter, and more bulbs along the top of the sign."""

from holiday.kit import GREEN, bulbs_along, candy_cane, light_bow
from models.snackStand import COUNTER, FRONT, WIDE


def build(m):
    half = WIDE / 2
    # Under the awning's front edge, which is 0.21 in front of the wall and 0.66 up.
    edge = FRONT - 0.225
    bulbs_along(m, [(-half, edge, 0.63), (0, edge, 0.63), (half, edge, 0.63)], droop=0.03, size=1.1, start=3)
    # Behind the lamps.
    top = [(-half, FRONT - 0.05, 1.225), (half, FRONT - 0.05, 1.225)]
    bulbs_along(m, top, droop=0, size=1.1, start=1)
    points = [(-0.63 + 0.14 * k, FRONT - 0.105, COUNTER - 0.02 - 0.045 * (k % 2)) for k in range(10)]
    m.tube(points, 0.026, GREEN, sides=m.q(8, 4))
    with m.at(0, FRONT - 0.13, COUNTER - 0.04):
        light_bow(m, 0.18)
    for side in (-1, 1):
        with m.at(side * (half - 0.05), FRONT - 0.075, COUNTER + 0.03):
            candy_cane(m, 0.24, hook_to=-side, steps=m.q(48, 10), stripe=m.q(3, 2), sides=m.q(10, 3))
