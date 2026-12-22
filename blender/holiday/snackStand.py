"""The snack stand at Christmas: garland round the counter, bulbs under the awning, a bow on the front, and a candy
cane at each end of the counter."""

from holiday.kit import GREEN, bulbs_along, candy_cane, light_bow


def build(m):
    with m.at(0, 0.045):  # the base model's own placing
        # The awning's front edge is at y = -0.5 and 0.82 up, 0.69 to each side.
        bulbs_along(m, [(-0.68, -0.52, 0.82), (0, -0.52, 0.82), (0.68, -0.52, 0.82)], droop=0.03, size=1.15, start=3)
        points = [(-0.42 + 0.14 * k, -0.385, 0.34 - 0.045 * (k % 2)) for k in range(7)]
        m.tube(points, 0.026, GREEN, sides=m.q(8, 4))
        for side in (-1, 1):
            with m.at(side * 0.56, -0.2, 0.4):
                candy_cane(m, 0.24, hook_to=-side, steps=m.q(48, 10), stripe=m.q(3, 2), sides=m.q(10, 3))
        with m.at(0, -0.4, 0.33):
            light_bow(m, 0.17)
