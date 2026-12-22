"""The commentators' stand at Christmas: bulbs under the awning, garland along the desk and a wreath on the back wall."""

from holiday.kit import GREEN, RED, bulbs_along, light_bow, small_wreath


def build(m):
    with m.at(-0.13, 0.05):  # the base model's own placing
        # The awning's front edge is at y = -0.63 and 1.21 up, 0.9 to each side.
        bulbs_along(
            m,
            [(-0.9, -0.65, 1.21), (-0.3, -0.65, 1.21), (0.3, -0.65, 1.21), (0.9, -0.65, 1.21)],
            droop=0.03,
            spacing=m.q(0.11, 0.2),
            size=1.2,
        )
        points = [(-0.78 + 0.26 * k, -0.55, 0.6 - 0.06 * (k % 2)) for k in range(7)]
        m.tube(points, 0.03, GREEN, sides=m.q(8, 4))
        for x in (-0.52, 0.52):
            with m.at(x, -0.58, 0.6):
                light_bow(m, 0.13, RED)
        with m.at(0, 0.5, 0.95, turn=180):
            small_wreath(m, 0.17)
