"""A heap of snow to slide down on the belly: packed steps up its back, and an icy run down its front between two low
banks."""

import itertools

from lib import SNOW, SNOW_SHADE

ICE, ICE_LIGHT = "#bcdcf3", "#d7ebf9"
HIGH = 0.62
TOP, FOOT = 0.2, -1.4
"""Where the run starts and ends, from back to front."""
HALF = 0.27
"""Half the width of the run."""
STAIRS = ((0.6, 0.62), (0.83, 0.465), (1.06, 0.31), (1.29, 0.155), (1.5, 0))
"""Where each step begins, from the top one to the ground behind, and how high it is."""


def run(y):
    """The height of the run: steep at first, then flatter and flatter. RUN in src/sim/plans/props.ts follows it."""
    return HIGH * max(0, (y - FOOT) / (TOP - FOOT)) ** 1.8


def build(m):
    count = m.q(16, 7)
    # From front to back: (y, height).
    line = [(FOOT + (TOP - FOOT) * k / count, run(FOOT + (TOP - FOOT) * k / count)) for k in range(count + 1)]
    line.append((STAIRS[0][0], HIGH))
    for (y, _), (behind, below) in itertools.pairwise(STAIRS):
        line.append((y + 0.001, below))
        line.append((behind, below))
    rows = []
    for k, (y, z) in enumerate(line):
        bank = 0.1 * min(1, 2.2 * z / HIGH + 0.25) + 0.012 * (-1) ** k
        out = 0.42 + 0.33 * (z / HIGH) ** 0.7
        rows.append((y, z, bank, out))

    def points(row, side):
        """Across one side, from the edge of the run out to the ground."""
        y, z, bank, out = row
        return [(side * HALF, y, z), (side * (HALF + 0.05), y, z + bank), (side * (HALF + 0.14), y, z + bank * 0.85), (side * out, y, 0)]

    m.sheet(
        [[(-HALF, y, z + 0.001), (HALF, y, z + 0.001)] for y, z, _, _ in rows[: count + 2]],
        lambda f: ICE if f.normal.z < 0.93 else ICE_LIGHT,
    )
    m.sheet([[(-HALF, y, z), (HALF, y, z)] for y, z, _, _ in rows[count + 1 :]], lambda f: SNOW if f.normal.z > 0.5 else SNOW_SHADE)

    def paint(face):
        return SNOW if face.normal.z > 0.8 else "#c9d3e8"

    m.sheet([points(row, 1) for row in rows], paint)
    m.sheet([points(row, -1)[::-1] for row in rows], paint)
