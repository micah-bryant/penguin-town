"""The village gate at Christmas: a Santa hat on the reindeer, fir garland and bulbs along the beam, and a bow on each post."""

import math

from holiday.kit import FUR, GREEN, RED, bauble, bulbs_along, light_bow, santa_hat


def deer_hat(m):
    """The kit's Santa hat in a third of its triangles, for the web."""
    if m.full:
        santa_hat(m, 0.1, flop=0.6)
        return
    rings = [
        [(x + r * math.cos(a), r * math.sin(a), z) for a in (math.tau * k / 7 for k in range(7))]
        for r, x, z in ((0.1, 0, 0), (0.06, 0.02, 0.1))
    ]
    m.loft([*rings, [(0.12, 0, 0.14)]], RED, open_ends=(True, False), smooth=True)
    m.lathe([(0.1, -0.03), (0.118, 0), (0.095, 0.026)], FUR, sides=8, open_ends=(True, True))
    with m.at(0.125, 0, 0.135):
        bauble(m, 0.03, FUR)


def build(m):
    with m.at(0, -0.01, 1.7):
        deer_hat(m)
    for y in (-0.085, 0.085):  # seen from both sides, as penguins come and go
        xs = [-0.78 + 1.56 * k / 6 for k in range(7)]
        points = [(x, y, 1.02 - 0.035 * (k % 2)) for k, x in enumerate(xs)]
        m.tube(points, 0.028, GREEN, sides=m.q(8, 3))
        if y < 0:
            bulbs_along(m, [(x, y - 0.02, z) for x, _, z in points], droop=0, spacing=0.23, wire=False, size=1.2)
    for side in (-1, 1):
        with m.at(side * 0.6, -0.105, 0.84):
            light_bow(m, 0.2)
