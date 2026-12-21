"""The igloo at Christmas: big bulbs round the arch of its way in, a string of them laid round the dome in a seam
between its blocks, a wreath with a red bow on the door, and a small present beside it. An island can hold a hundred
igloos, so the web version is kept to a few hundred triangles."""

import math

from holiday.kit import BULBS, GOLD, GREEN, RED, WIRE, bulb_at, wreath
from models.igloo import RADIUS, SQUASH

# The front row of the arch's blocks, from blender/models/igloo.py: their face is at y = -0.88, and they run from
# the opening (radius 0.26, 1.85 times as tall) out to radius 0.38, 0.86 times as tall again.
FACE = -0.88
INNER, OUTER, TALL = 0.26, 0.38, 1.85
# The seam between the third and fourth rows of the dome's blocks, as an angle up from the ground.
SEAM = 0.88


def arch(t, grow=0.0):
    """A point on the middle of the arch's face, t from 0 at the right foot to 1 at the left one."""
    a = math.pi * t
    rx = (INNER + OUTER) / 2 + grow
    rz = (INNER * TALL + OUTER * TALL * 0.86) / 2 + grow
    return rx * math.cos(a), rz * math.sin(a)


def build(m):
    # Bulbs round the arch, sitting on the blocks' face.
    count = m.q(13, 7)
    for k in range(count):
        x, z = arch(0.06 + 0.88 * k / (count - 1))
        with m.at(x, FACE - 0.022, z):
            bulb_at(m, 0.024, BULBS[k % len(BULBS)])
    if m.full:
        m.tube([(x, FACE - 0.01, z + 0.02) for x, z in (arch(0.04 + 0.92 * k / 24, 0.01) for k in range(25))], 0.005, WIRE, sides=5)

    # A string of bulbs all round the dome, its wire laid in the seam above the windows, between the third and fourth
    # rows of blocks, and the bulbs resting on the blocks just below it.
    def dome(t, reach, up):
        around = math.tau * t - math.pi / 2
        across = RADIUS * reach * math.cos(up)
        return (across * math.cos(around), 0.14 + across * math.sin(around), RADIUS * reach * SQUASH * math.sin(up))

    steps = m.q(48, 12)
    m.tube([dome(k / steps, 1.012, SEAM) for k in range(steps + 1)], m.q(0.006, 0.009), WIRE, sides=m.q(5, 3))
    count = m.q(14, 10)
    for k in range(count):
        with m.at(*dome((k + 0.5) / count, 1.055, SEAM - 0.07)):
            bulb_at(m, 0.024, BULBS[(k + 3) % len(BULBS)])

    # A wreath on the door, above its handle and clear of the brace across it.
    with m.at(0, -0.858, 0.34):
        if m.full:
            wreath(m, 0.075, 0.02, baubles=False)
        else:  # a hundred igloos can stand on an island: a ring of seven sides, and a bow of two loops
            ring = [(0.075 * math.cos(a), 0, 0.075 * math.sin(a)) for a in (math.tau * k / 7 for k in range(8))]
            m.tube(ring, 0.022, GREEN, sides=3)
            for side in (-1, 1):
                with m.at(side * 0.02, -0.02, -0.075, lean=90 + side * 18):
                    m.lathe([(0, -0.03), (0.016, 0), (0, 0.03)], RED, sides=4, squash=0.5, smooth=False)

    # A small present at the right foot of the arch.
    with m.at(0.5, -0.82, 0, turn=-20):
        m.box(0.13, 0.12, 0.1, "#2f9a48")
        m.box(0.134, 0.025, 0.104, RED)
        if m.full:
            m.box(0.025, 0.124, 0.104, RED)
            for side in (-1, 1):
                with m.at(side * 0.025, 0, 0.112, lean=side * 35):
                    m.ball(0.022, RED, scale=(1.2, 0.6, 0.8), sides=10)
            with m.at(0, 0, 0.104):
                m.cyl(0.01, 0.01, GOLD, sides=8)
