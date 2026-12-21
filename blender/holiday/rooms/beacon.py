"""The top of the lighthouse at Christmas, after the original's party of 2008: garland with red berries swagged along
the railing, garland wound around the telescope, a wreath on the railing and presents piled on the crate."""

import itertools
import math

from holiday.kit import GOLD, GREEN, RED, bauble, sag, wreath
from rooms.beacon import corners

BERRY = "#e0262e"
RAIL_TOP = 0.4
"""A little above the railing's upper bar (rooms/beacon.py), which the garland hangs just outside of."""
OUT = 0.07
"""How far outside the railing the garland hangs, so the bar never shows through it where it dips."""


def garland(m, points, out, r=0.05, droop=0.07, spacing=0.2):
    """A rope of fir sagging between `points`, dotted with red berries on its top and its outer side, toward `out`
    (a direction seen from above)."""
    m.tube(sag(points, droop, m.q(8, 3)), r, GREEN, sides=m.q(8, 4))
    for a, b in itertools.pairwise(points):
        count = max(1, round(math.dist(a, b) / spacing))
        for i in range(count):
            t = (i + 0.5) / count
            x, y, z = (a[j] + (b[j] - a[j]) * t for j in range(3))
            with m.at(x + out[0] * r * 0.8, y + out[1] * r * 0.8, z - droop * 4 * t * (1 - t) + r * 0.6):
                bauble(m, 0.017, BERRY, smooth=False)


def wide_present(m, w, d, h, color, ribbon=GOLD):
    """A wrapped box w by d with crossed ribbons and two loops on top, standing on its origin; unlike the kit's
    looped_present, it need not be square."""
    m.box(w, d, h, color)
    m.box(w + 0.004, d * 0.2, h + 0.004, ribbon)
    m.box(w * 0.2, d + 0.004, h + 0.004, ribbon)
    for s in (-1, 1):
        with m.at(s * w * 0.12, 0, h + d * 0.06, lean=s * 30):
            m.ball(d * 0.16, ribbon, scale=(1, 0.5, 0.7), sides=m.q(10, 4))


def telescope_radius(z):
    """How thick the telescope's tube is, along it (rooms/beacon.py)."""
    return 0.05 if z < 0.23 else 0.085 if z < 0.48 else 0.13


def build(m):
    # Garland swagged from post to post along the railing, except beside the launch pad, as rooms/beacon.py leaves
    # the railing out there too.
    posts = corners(-0.06)
    for i, (x1, y1) in enumerate(posts):
        if i == 2:
            continue
        x2, y2 = posts[(i + 1) % 8]
        length = math.hypot(x2 - x1, y2 - y1)
        out = ((y2 - y1) / length, -(x2 - x1) / length)
        spans = max(1, round(length / 0.8))
        points = [
            (x1 + (x2 - x1) * k / spans + out[0] * OUT, y1 + (y2 - y1) * k / spans + out[1] * OUT, RAIL_TOP) for k in range(spans + 1)
        ]
        garland(m, points, out)

    # Garland wound around the telescope, as rooms/beacon.py builds it, with its berries.
    with m.at(-1.95, 1.62, turn=35), m.at(0, 0, 0.55, tilt=-62), m.at(z=-0.4):
        turns, count = 2.6, m.q(48, 18)
        path = []
        for k in range(count + 1):
            z = 0.08 + 0.78 * k / count
            a = 2 * math.pi * turns * k / count
            reach = telescope_radius(z) + 0.026
            path.append((reach * math.cos(a), reach * math.sin(a), z))
        m.tube(path, 0.03, GREEN, sides=m.q(8, 4))
        for x, y, z in path[2::3]:
            with m.at(x * 1.25, y * 1.25, z):
                bauble(m, 0.024, BERRY, smooth=False)

    # A wreath on the railing at the front right, facing out.
    (x1, y1), (x2, y2) = posts[1], posts[2]
    with m.at((x1 + x2) / 2 + 0.09, (y1 + y2) / 2 - 0.09, 0.2, turn=45):
        wreath(m, 0.15, baubles=False)

    # Presents piled on the crate by the stairs (rooms/beacon.py: at (-2.2, 1.05), turned 48 degrees, 0.24 high).
    with m.at(-2.2, 1.05, 0.24, turn=48):
        with m.at(-0.1, 0, 0, turn=6):
            wide_present(m, 0.24, 0.2, 0.16, RED, "#2f9a48")
        with m.at(0.14, 0.01, 0, turn=-10):
            wide_present(m, 0.15, 0.15, 0.12, "#2f9a48", RED)
