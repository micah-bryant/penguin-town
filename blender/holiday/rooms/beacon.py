"""The top of the lighthouse at Christmas, after the original's party of 2008: garland with red berries swagged along
the railing, garland wound around the telescope, a wreath on the railing, presents, and bulbs around the roof."""

import itertools
import math

from holiday.kit import GOLD, GREEN, RED, bauble, sag, wreath
from rooms.beacon import HIGH, MIDDLE, RAIL, TOWER, corners, on_telescope

BERRY = "#e0262e"
RAIL_TOP = RAIL + 0.03
"""A little above the middle of the railing's upper bar, which the garland hangs just outside of."""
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


def build(m):
    with m.at(MIDDLE):
        decorate(m)


def decorate(m):
    # Garland swagged from post to post along the railing, except beside the launch pad, as rooms/beacon.py leaves
    # the railing out there too.
    posts = corners(-0.05)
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

    # Garland wound around the telescope, with its berries.
    with on_telescope(m):
        turns, count = 3, m.q(60, 40)
        path = []
        for k in range(count + 1):
            z = 0.12 + 0.82 * k / count
            a = 2 * math.pi * turns * k / count
            reach = 0.07 + 0.2 * z + 0.035
            path.append((reach * math.cos(a), reach * math.sin(a), z))
        m.tube(path, 0.032, GREEN, sides=m.q(8, 6))
        for x, y, z in path[2::3]:
            with m.at(x * 1.18, y * 1.18, z):
                bauble(m, 0.024, BERRY, smooth=False)

    # A wreath on the railing at the front right, facing out.
    (x1, y1), (x2, y2) = posts[1], posts[2]
    with m.at((x1 + x2) / 2 + 0.1, (y1 + y2) / 2 - 0.09, 0.2, turn=49):
        wreath(m, 0.17, baubles=False)

    # Bulbs of many colors around the light's roof.
    with m.at(0, TOWER, HIGH):
        for k in range(28):
            a = 2 * math.pi * k / 28
            with m.at(1.39 * math.cos(a), 1.39 * math.sin(a), -0.08):
                m.ball(0.035, (RED, "#ffd23e", "#3fbf5a", "#4fa8f0")[k % 4], sides=10, material="glow")

    # Presents at the back right, where nobody walks.
    for x, y, turn, w, dp, h, color, ribbon in (
        (2.3, 0.95, 20, 0.36, 0.3, 0.24, RED, "#2f9a48"),
        (2.02, 1.22, -12, 0.26, 0.26, 0.2, "#2f9a48", RED),
        (2.42, 0.62, -20, 0.2, 0.18, 0.13, "#f4efe0", RED),
    ):
        with m.at(x, y, turn=turn):
            wide_present(m, w, dp, h, color, ribbon)
