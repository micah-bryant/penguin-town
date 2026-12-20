"""One maraca, standing on its handle."""

import itertools
import math

STRIPES = ("#c8281e", "#f4d9a0", "#1f6b34", "#f4d9a0")


def build(m):
    sides = m.q(24, 9)
    m.cyl(0.012, 0.1, "#d9b98a", sides=m.q(10, 5))
    profile = [(0.02, 0.09), (0.045, 0.115), (0.056, 0.145), (0.052, 0.175), (0.03, 0.2)]
    angles = [2 * math.pi * k / sides for k in range(sides)]
    for (low, high), color in zip(itertools.pairwise(profile), STRIPES):
        m.loft([[(r * math.cos(a), r * math.sin(a), z) for a in angles] for r, z in (low, high)], color, smooth=True)
