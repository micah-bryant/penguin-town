"""The dojo at Christmas, after the Dojo courtyard at the original's Christmas parties of 2008 and 2012: strings of
big bulbs along the eaves of every roof and under the front gable, a wreath with a red bow on each door leaf, baubles
on the bushes by the door, and a decorated tree with a star at the front corner of the terrace."""

import math

from holiday.kit import RED, bauble, bulbs_along, light_tree, light_wreath
from models.dojo import GROUND

# The hip roofs, as (height of the eave above the terrace frame, width, depth), from upper_floors in models/dojo.py.
# On the web the strings' wire is thicker and a lighter green, which shows against the dark blue tiles, and the bulbs
# hang closer together, so that each eave reads as one string rather than scattered dots.
LIFT = GROUND - 0.82
ROOFS = ((LIFT + 0.86, 2.8, 2.36), (LIFT + 1.39, 2.74, 2.26), (LIFT + 2.26, 1.76, 1.46), (LIFT + 2.78, 1.3, 1.1))


SPACING = (0.11, 0.13)  # between the bulbs, full and web


def dojo_string(m, points, droop, start):
    """A string of lights. On the web its bulbs are closer, on a lighter and thicker wire that shows on the dark roofs."""
    if m.full:
        bulbs_along(m, points, droop=droop, start=start, spacing=SPACING[0])
    else:
        bulbs_along(m, points, droop=droop, start=start, spacing=SPACING[1], wire_color="#6fae62", web_wire=0.013)


def eave_lights(m, w, d, z, start):
    """Bulbs along a hip roof's eave, following its corners as they turn up."""
    for k, ((x1, y1), (x2, y2)) in enumerate((((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)), ((-1, -1), (1, -1)))):
        length = abs(x2 - x1) * w / 2 + abs(y2 - y1) * d / 2
        spans = max(m.q(2, 1), round(length / m.q(0.4, 0.9)))
        # Stop short of the gold balls on the corners, and a bulb's gap more, so two sides' strings don't bunch there.
        end = 0.07 + m.q(*SPACING) / length
        points = []
        for i in range(spans + 1):
            s = end + (1 - 2 * end) * i / spans
            curl = 0.16 * abs(2 * s - 1) ** 4
            points.append(((x1 + (x2 - x1) * s) * w / 2 * 0.99, (y1 + (y2 - y1) * s) * d / 2 * 0.99, z - 0.05 + curl))
        dojo_string(m, points, droop=0.035, start=start + 2 * k)


def build(m):
    with m.at(0, 0.2, 0.1):
        # Lights strung along every roof, as at the original's Christmas parties.
        for i, (z, w, d) in enumerate(ROOFS):
            eave_lights(m, w, d, z, start=i)
        # Along the underside of the front gable.
        with m.at(0, -0.965, LIFT + 1.6):
            edge = [(-0.78, 0.24), (-0.46, 0.31), (0, 0.6), (0.46, 0.31), (0.78, 0.24)]
            dojo_string(m, [(x, 0, z - 0.01) for x, z in edge], droop=0.03, start=3)
        # A wreath on each door leaf, below its window.
        for x in (-0.15, 0.15):
            with m.at(x, -1.012, 0.52):
                light_wreath(m, 0.085, bow=1.45)
    # Red and blue baubles on the two bush beds by the door, as on the reference's little trees (bush() in lib.py,
    # called from models/dojo.py with these numbers).
    w, d, h = 0.68, 0.26, 0.17
    for side in (-1, 1):
        count = max(2, round(w / h * m.q(1.9, 1.2)))
        for i in range(0, count, m.q(1, 2)):
            size = h * (0.56 + 0.1 * math.sin(side + i * 2.4))
            x, y = -w / 2 + w * (i + 0.5) / count, 0.18 * d * math.sin(i * 3 + side)
            with m.at(side * 0.86 + x, 0.2 - 0.9 - 0.2 + y - size * 0.8, 0.1 + 0.04 + size * 1.25):
                bauble(m, 0.028, (RED, "#2f7fe6")[(i + (side > 0)) % 2])
    # The tree at the front corner of the terrace, out of the way of the steps and the bushes.
    with m.at(-1.11, -1.13, 0.1):
        light_tree(m, 0.92)
