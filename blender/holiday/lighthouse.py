"""The lighthouse at Christmas, after the Beach at the original's Christmas parties of 2008 and 2012: a string of big
bulbs and a green garland winding up the tower along its stripes and round its windows, bulbs around the gallery
railing, candy canes on both sides of the door with a bow over it, and a decorated tree beside the steps."""

import math

from holiday.kit import GREEN, RED, bauble, bulbs_along, candy_cane, light_bow, light_tree
from models.lighthouse import RAIL, TOWER, radius

PITCH = TOWER / 2.5  # one turn of the stripes, from spiral() in models/lighthouse.py
BOTTOM = 0.72  # the strings start above the door


# The round windows, as (turn, height) from build() in models/lighthouse.py, and how far round them the strings keep.
PORTHOLES = ((-18, 0.98), (20, 1.62), (120, 0.75), (165, 1.45), (-100, 1.2), (-140, 1.9))
FLAT, REACH = 0.16, 0.75  # fully round a window's frame out to FLAT, then a gentle swoop back to the stripe by REACH


def helix(m, lift, out, start, end, below, above, tuck=False):
    """Points on the tower along the edge of a stripe, which rises one PITCH a turn; `lift` is its height at +X.

    Where the edge passes a round window too closely, the line swoops under it (to `below` its middle) or over it (to
    `above`), whichever is nearer, so nothing crosses the glass or its frame. Whether and how far is decided by where
    the edge would pass the window's middle, so the line moves by one even amount there and eases back on both sides.
    `tuck` runs the top end into the wall, so it doesn't stop as a cut end in the air. The web version keeps fewer
    points, except round the swoops."""
    dense = []
    n = 240
    for k in range(n + 1):
        z = start + (end - start) * k / n
        a = 2 * math.pi * (z - lift) / PITCH
        bend = False
        shift = 0.0
        for turn, middle in PORTHOLES:
            side = (a - math.radians(turn - 90) + math.pi) % (2 * math.pi) - math.pi
            across = abs(side) * radius(middle)
            passing = z - PITCH * side / (2 * math.pi)  # the edge's height as it passes the window's middle
            if across < REACH and middle - below < passing < middle + above:
                weight = 1 if across < FLAT else 0.5 + 0.5 * math.cos(math.pi * (across - FLAT) / (REACH - FLAT))
                target = middle - below if passing - middle < (above - below) / 2 else middle + above
                shift += (target - passing) * weight
                bend = True
        reach = radius(z + shift) + out
        if tuck and z > end - 0.1:
            reach -= (out + 0.05) * (z - (end - 0.1)) / 0.1
        if m.full or k % 6 == 0 or k == n or (bend and k % 2 == 0):
            dense.append((reach * math.cos(a), reach * math.sin(a), z + shift))
    return dense


def build(m):
    with m.at(0.02, 0.12):
        # A string of bulbs along the bottom edge of the white stripe, the garland along the top one. Both start above
        # the door, so nothing crosses it, and keep about 0.05 clear of each window's frame (0.095 round): the bulbs
        # hang 0.065 below their wire, the garland is 0.035 thick and its baubles hang below it.
        top = TOWER - 0.22  # tucked under the gallery
        bulbs_along(m, helix(m, 0, 0.022, BOTTOM, top, 0.155, 0.21), droop=0)
        garland = helix(m, PITCH / 2, 0.03, BOTTOM, top, 0.18, 0.24, tuck=True)
        m.tube(garland, 0.035, GREEN, sides=m.q(8, 4))
        if m.full:  # on the web they would read as loose bulbs
            for k, p in enumerate(garland[10:-5:25]):
                with m.at(p[0], p[1], p[2] - 0.057):
                    bauble(m, 0.026, (RED, "#f6c431", "#2f7fe6")[k % 3])

        # Bulbs hung between the posts of the gallery, just under its top rail.
        with m.at(z=TOWER):
            corners = [(RAIL * math.cos(2 * math.pi * (i + 0.5) / 8), RAIL * math.sin(2 * math.pi * (i + 0.5) / 8), 0.32) for i in range(9)]
            bulbs_along(m, corners, droop=0.03, spacing=m.q(0.11, 0.2), start=2)

        # Candy canes either side of the door, hooks turned toward it, and a bow over the arch.
        for side in (-1, 1):
            with m.at(side * 0.33, -0.72, 0, turn=0 if side > 0 else 180):
                candy_cane(m, 0.78, 0.032, steps=m.q(48, 12), sides=m.q(10, 4))
        with m.at(0, -0.675, 0.66):
            light_bow(m, 0.16)

        # A decorated tree by the steps, clear of the rocks and the door.
        with m.at(-0.7, -0.8):
            light_tree(m, 0.7, garland=m.full)
