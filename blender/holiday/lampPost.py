"""The street lamp at Christmas: a rope of fir wound up the post, and a red bow tied under the lantern, as the
lamp posts had at the original's Christmas parties."""

import itertools
import math

from holiday.kit import DARK_GREEN, DARK_RED, GREEN, RED, bow

# The post's outline (radius, height), from blender/models/lampPost.py.
POST = ((0.075, 0), (0.07, 0.1), (0.04, 0.14), (0.032, 0.5), (0.028, 0.98))


def radius_at(z):
    for (r1, z1), (r2, z2) in itertools.pairwise(POST):
        if z <= z2:
            return r1 + (r2 - r1) * (z - z1) / (z2 - z1)
    return POST[-1][0]


def build(m):
    thick = 0.022
    low, high, turns = 0.17, 0.86, 2.6
    count = m.q(60, 10)
    points = []
    for k in range(count + 1):
        t = k / count
        z = low + (high - low) * t
        a = -math.pi / 2 + math.tau * turns * t
        reach = radius_at(z) + thick * 0.7
        points.append((reach * math.cos(a), reach * math.sin(a), z))
    m.tube(points, thick, lambda f: GREEN if f.normal.z > -0.2 else DARK_GREEN, sides=m.q(8, 3))
    if m.full:  # tufts of needles along the rope
        for x, y, z in points[1::3]:
            with m.at(x, y, z):
                m.ball(thick * 0.9, DARK_GREEN, scale=(1, 1, 0.8), sides=6)
    with m.at(0, -radius_at(0.9) - 0.012, 0.9):
        if m.full:
            bow(m, 0.15)
        else:
            lamp_bow(m, 0.15)


def lamp_bow(m, size):
    """The kit's bow in a few triangles, for the web, where a lamp post is only a few dots wide."""
    for side in (-1, 1):
        with m.at(side * size * 0.27, 0, 0, lean=90 + side * 18):
            m.lathe([(0, -size * 0.26), (size * 0.14, 0), (0, size * 0.26)], RED, sides=4, squash=0.5, smooth=False)
        with m.at(side * size * 0.1, 0.002, -size * 0.06, lean=side * -20):
            m.slab([(-size * 0.06, 0), (size * 0.06, 0), (0, -size * 0.4)], -size * 0.03, DARK_RED)
