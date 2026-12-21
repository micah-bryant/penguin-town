"""The hotel at Christmas, dressed in the style of the original's Christmas Party of 2008: strings of big bulbs swagged
all round the top of the tower, running up its front corners and round the top of the stone base, a snow cap on the
dome, a wreath round the star over the front, and garland over the way in."""

import math

from holiday.kit import garland, light_string, wreath
from lib import SNOW, SNOW_SHADE

# From blender/models/hotel.py: the stone base's ledge, the tower (radius, foot and top of its walls), and the
# cornice over it.
LEDGE_W, LEDGE_D, LEDGE_Z = 1.78, 1.5, 0.92
DOOR = 0.5
TOWER = 0.76
TOWER_FOOT, TOWER_TOP = 1.17, 2.3
CORNICE_FOOT = 2.37
DOME_FOOT, DOME_R, DOME_H = 2.51, 0.78, 0.62
SPACING = 0.12


def corner(r, k, z):
    """The k-th corner of an octagon of radius r at height z, as the base script's lathe puts them."""
    a = 2 * math.pi * (k + 0.5) / 8
    return (r * math.cos(a), r * math.sin(a), z)


def build(m):
    with m.at(0.02, 0.1, scale=0.96):
        # Swagged from corner to corner all round, tucked under the cornice: inside its edge, clear of the hanging
        # sign, and behind the wreath at the front.
        swag = [corner(0.86, k % 8, CORNICE_FOOT - 0.01) for k in range(6, 6 + 9)]
        light_string(m, swag, droop=0.05, spacing=SPACING)
        # Running up the tower's two front corners (corners 5 and 6).
        for k, start in ((5, 2), (6, 5)):
            low, high = corner(TOWER + 0.03, k, TOWER_FOOT + 0.06), corner(TOWER + 0.03, k, TOWER_TOP)
            light_string(m, [low, high], droop=0, spacing=SPACING, start=start)

        # Under the top edge of the stone base, all round but for the way in, which stands out in front.
        x, y, z = LEDGE_W / 2 + 0.03, LEDGE_D / 2 + 0.03, LEDGE_Z + 0.005
        corners = [(-DOOR, -y, z), (-x, -y, z), (-x, y, z), (x, y, z), (x, -y, z), (DOOR, -y, z)]
        light_string(m, corners, droop=0.03, spacing=SPACING, start=4)

        # Snow lying on the top of the dome, over its ribs, its edge wavy.
        with m.at(z=DOME_FOOT):
            snow_cap(m)

        # A wreath round the star over the front.
        with m.at(0, -0.92, 2.45):
            wreath(m, 0.2, thick=0.045, baubles=m.full)

        # Garland along the top of the way in, above the arched door.
        y = -0.67 - 0.03 - 0.1 - 0.035
        garland(m, [(-0.47, y, 0.86), (0.47, y, 0.86)], r=0.03, droop=0.06, baubles=m.full)


def snow_cap(m):
    """A cap of snow on the top of the dome, a little thicker than the dome's ribs, with a wavy lower edge."""
    sides, rows = m.q(48, 16), m.q(6, 2)
    rings = []
    for i in range(rows + 1):
        t = math.radians(52 + 34 * i / rows)
        ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides
            drip = 0.05 * (1 + math.sin(5 * a)) if i == 0 else 0
            r, z = (DOME_R + 0.045) * math.cos(t), (DOME_H + 0.04) * math.sin(t) - drip
            ring.append((r * math.cos(a), r * math.sin(a), z))
        rings.append(ring)
    rings.append([(0, 0, DOME_H + 0.05)])
    m.loft(rings, lambda f: SNOW_SHADE if f.normal.z < 0.3 else SNOW, smooth=True)
