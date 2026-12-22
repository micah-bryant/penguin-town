"""The tours hut at Christmas: bulbs round the front of its roof, a bow on each post, and presents in front of its counter."""

from holiday.kit import GOLD, GREEN, RED, bulbs_along, light_bow
from models.toursBooth import ROOF


def build(m):
    with m.at(0, 0.05):  # the base model's own placing
        # Along the edge of the gable, whose front is at y = -0.41 and whose posts are 0.88 tall.
        (eave, low), (_, high) = ROOF
        edge = [(-eave, -0.425, 0.86 + low), (0, -0.425, 0.86 + high), (eave, -0.425, 0.86 + low)]
        bulbs_along(m, edge, droop=0, spacing=m.q(0.11, 0.17), size=1.15)
        for side in (-1, 1):
            with m.at(side * 0.425, -0.37, 0.78):
                light_bow(m, 0.13)
        for x, size, color, turn in ((-0.16, 0.12, GREEN, 12), (0.02, 0.09, RED, -18)):
            with m.at(x, -0.41, 0, turn=turn):
                m.box(size, size, size, color)
                m.box(size + 0.006, size * 0.2, size + 0.004, GOLD)
