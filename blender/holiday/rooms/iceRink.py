"""The rink at Christmas, after the original's parties of 2008 and 2012: the firs behind it strung with big bulbs and
topped with stars, the lamp posts wound with garland and tied with red bows, and garland with bulbs along the top
of the boards. The ice stays clear."""

import itertools
import math

from furniture import D
from holiday.kit import BULBS, DARK_RED, GREEN, RED, bulb_at, star
from rooms.iceRink import MIDDLE, outline

CAP = 0.28
"""The top of the boards around the ice (rooms/iceRink.py)."""


def along_top(m, points, spacing, r, z):
    """Big bulbs standing upright at height z, evenly spread along the path through `points` seen from above."""
    k = 0
    for a, b in itertools.pairwise(points):
        count = max(1, round(math.dist(a[:2], b[:2]) / spacing))
        for i in range(count):
            t = (i + 0.5) / count
            with m.at(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z):
                bulb_at(m, r, BULBS[k % len(BULBS)])
            k += 1


def rink_bow(m, size):
    """A light ribbon bow facing -Y: two loops, a knot and two tails."""
    for s in (-1, 1):
        with m.at(s * size * 0.27, 0, 0, lean=s * 18):
            m.ball(size * 0.26, RED, scale=(1, 0.45, 0.62), sides=m.q(16, 4))
        with m.at(s * size * 0.12, 0, -size * 0.3, lean=s * -18):
            m.box(size * 0.13, size * 0.04, size * 0.32, DARK_RED)
    m.ball(size * 0.11, DARK_RED, scale=(1, 0.7, 1), sides=m.q(12, 4))


def lit_fir(m, h, count):
    """Bulbs around the lower two layers of a fir from furniture.tree, and a star on top."""
    for i in range(2):
        z, r = (0.16 + i * 0.25) * h, (0.34 - i * 0.085) * h
        for k in range(count - i):
            a = 2 * math.pi * (k + 0.5 * i) / (count - i)
            with m.at(0.98 * r * math.cos(a), 0.98 * r * math.sin(a), z):
                bulb_at(m, 0.035, BULBS[(k + 3 * i) % len(BULBS)])
    with m.at(z=h * 0.98):
        star(m, h * 0.09)


def build(m):
    # The firs behind the snowy banks, where rooms/iceRink.py plants them.
    for i in range(0, 9, 2):
        with m.at(-2.95 + i * 0.75, D / 2 + 0.7):
            lit_fir(m, 1.2 + 0.2 * (i % 4), m.q(10, 6))

    # Garland around the lamp posts (furniture.lamp_ball, 1.15 high), with a red bow under each lamp.
    for x, y in ((-3.3, 2.05), (3.3, 2.0), (-3.3, -1.95), (3.3, -1.95)):
        with m.at(x * 0.95, y):
            count = m.q(36, 12)
            turns = [2 * math.pi * 3 * k / count for k in range(count + 1)]
            path = [(0.05 * math.cos(a), 0.05 * math.sin(a), 0.1 + 0.9 * k / count) for k, a in enumerate(turns)]
            m.tube(path, 0.022, GREEN, sides=m.q(8, 4))
            with m.at(0, -0.06, 1.02):
                rink_bow(m, 0.2)

    # Garland along the top of the boards, with bulbs, on every stretch of them that rooms/iceRink.py builds.
    with m.at(0, MIDDLE):
        inside, outside = outline(0), outline(0.07)
        count = len(inside)
        middle = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, CAP + 0.015) for a, b in zip(inside, outside)]
        pairs = [(inside[k], inside[(k + 1) % count]) for k in range(count)]
        built = [not (abs(a[0] + b[0]) < 0.75 and a[1] + b[1] > 0) for a, b in pairs]
        if all(built):
            runs = [[*middle, middle[0]]]
        else:
            first = next(k for k in range(count) if built[k] and not built[k - 1])
            runs, run = [], []
            for k in range(first, first + count):
                if built[k % count]:
                    run = run or [middle[k % count]]
                    run.append(middle[(k + 1) % count])
                elif run:
                    runs.append(run)
                    run = []
            if run:
                runs.append(run)
        for run in runs:
            m.tube(run, 0.03, GREEN, sides=m.q(8, 4))
            r = m.q(0.026, 0.032)
            along_top(m, run, m.q(0.26, 0.18), r, CAP + 0.03 + r * 1.5)
