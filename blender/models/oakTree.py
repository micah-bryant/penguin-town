"""The big tree beside the school, after the original's: a bare reddish trunk with thick limbs, and a crown of dark green
leaves high above the penguins."""

import math

from mathutils import Vector

BARK = "#8a5540"
BARK_DARK = "#6e4132"
LEAF = "#2f6d45"
LEAF_LIGHT = "#4b9159"
LEAF_DARK = "#22523a"
# The clumps of the crown: x, y, z and radius.
CROWN = (
    (0.0, 0.05, 2.42, 0.62),
    (-0.72, 0.02, 2.02, 0.5),
    (0.74, 0.1, 2.08, 0.52),
    (-0.2, -0.5, 1.94, 0.46),
    (0.42, -0.42, 1.86, 0.42),
    (0.12, 0.58, 1.98, 0.5),
    (-1.05, -0.08, 1.7, 0.32),
    (1.1, -0.06, 1.74, 0.33),
)


def branch(m, points, radii, sides):
    """A tapering limb through the points."""
    rings = []
    for k, p in enumerate(points):
        along = Vector(points[min(k + 1, len(points) - 1)]) - Vector(points[max(k - 1, 0)])
        frame = along.to_track_quat("Z", "Y").to_matrix()
        angles = [math.tau * i / sides for i in range(sides)]
        rings.append([Vector(p) + frame @ Vector((radii[k] * math.cos(a), radii[k] * math.sin(a), 0)) for a in angles])
    m.loft(rings, BARK, smooth=True)


def build(m):
    n = m.q(40, 10)
    rings = []
    # The trunk: its foot runs out into five roots, and it leans a little on its way up.
    for z, r, rooted in ((0, 0.3, 0.42), (0.09, 0.23, 0.25), (0.34, 0.165, 0.08), (0.8, 0.14, 0), (1.3, 0.15, 0), (1.7, 0.1, 0)):
        ring = []
        for k in range(n):
            a = math.tau * k / n
            reach = r * (1 + rooted * math.cos(5 * a))
            ring.append((reach * math.cos(a) + 0.05 * math.sin(z * 2.2), reach * math.sin(a), z))
        rings.append(ring)
    m.loft(rings, lambda f: BARK_DARK if f.normal.x + f.normal.y > 0.75 else BARK, smooth=True, open_ends=(True, True))
    around = m.q(14, 5)
    branch(m, [(0.05, 0, 1.12), (-0.35, 0, 1.42), (-0.8, 0, 1.78)], (0.085, 0.065, 0.04), around)
    branch(m, [(0.05, 0, 1.05), (0.5, -0.03, 1.3), (1.1, -0.06, 1.62)], (0.09, 0.07, 0.04), around)
    branch(m, [(0.05, 0, 1.25), (-0.1, -0.25, 1.55), (-0.2, -0.45, 1.85)], (0.07, 0.055, 0.04), around)
    for i, (x, y, z, r) in enumerate(CROWN):

        def leaves(f, i=i):
            c = f.calc_center_median()
            tuft = f.normal.z + 0.22 * math.sin(c.x * 19 + c.y * 13 + i)
            return LEAF_LIGHT if tuft > 0.35 else LEAF if tuft > -0.3 else LEAF_DARK

        with m.at(x, y, z, turn=i * 37):
            m.ball(r, leaves, scale=(1.05, 1, 0.8), sides=m.q(26, 9))
