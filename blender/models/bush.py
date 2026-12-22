"""A round snowy bush: leafy clumps in mixed greens, paler toward the light, with snow lying on the highest."""

import math

from lib import SNOW, SNOW_SHADE

LEAF = "#438f58"
LEAF_LIGHT = "#5fa868"
LEAF_DARK = "#2f6b49"
TIP = "#9bd08f"


def leaves(face):
    """Mixed greens, as if leaves caught the light by turns: more pale ones on top, more dark ones below."""
    middle = face.calc_center_median()
    speckle = math.sin(middle.x * 97 + middle.y * 61 + middle.z * 43)
    light = face.normal.z + 0.45 * speckle
    return TIP if light > 0.72 else LEAF_LIGHT if light > 0.3 else LEAF if light > -0.25 else LEAF_DARK


def clump(m, r, snow=True):
    """One round clump standing on the origin, about `r` wide to each side."""
    n = m.q(18, 9)
    rows = []
    for row, (out, z) in enumerate(((0.8, 0.0), (1.0, 0.45), (0.94, 0.95), (0.6, 1.4))):
        angles = [math.tau * (k + 0.5 * (row % 2)) / n for k in range(n)]
        rows.append([(r * out * (1 + 0.05 * math.sin(4 * a + row)) * math.cos(a), r * out * math.sin(a), r * z) for a in angles])
    m.loft([*rows, [(0, 0, r * 1.6)]], leaves, open_ends=(True, False))
    if snow:
        with m.at(z=r * 1.4):
            m.lathe(
                [(r * 0.66, -r * 0.08), (r * 0.5, r * 0.2), (0, r * 0.34)],
                lambda f: SNOW if f.normal.z > 0.3 else SNOW_SHADE,
                sides=m.q(20, 7),
                open_ends=(True, False),
            )


def build(m):
    for x, y, r, turn, snow in (
        (0.0, 0.07, 0.23, 0, True),
        (-0.18, -0.04, 0.165, 25, True),
        (0.19, -0.03, 0.155, 50, True),
        (0.03, -0.17, 0.12, 10, False),
    ):
        with m.at(x, y, turn=turn):
            clump(m, r, snow)
