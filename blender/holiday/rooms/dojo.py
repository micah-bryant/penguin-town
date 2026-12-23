"""The dojo at Christmas, after the original's party of 2008: blue-green garland with icy blue lights along the walls,
white snowflakes hanging high over the back, the little tree by the gate strung with blue lights, and wreaths over
the doors of fire and snow."""

import itertools
import math

from furniture import D, H, W
from holiday.kit import bulb_at, sag, wreath
from mathutils import Vector

FIR = "#3f7f86"
"""The garland's frosty blue-green."""
ICY = ("#4fd6f4", "#eaf8ff", "#2fa8e8")
FLAKE = "#f4f9ff"
DOOR_Y = 0.35
"""Where the doors of fire and snow are, on the side walls (rooms/dojo.py)."""


def lights(m, points, droop=0.05, spacing=0.15, r=0.028, colors=ICY, start=0, clear=None):
    """Bulbs in the given colors hanging from a garland through `points`, evenly spread over each span. The garland
    carries them, so they need no wire of their own. None hangs within 0.25 of `clear`, a point seen from above."""
    k = start
    for a, b in itertools.pairwise(points):
        a, b = Vector(a), Vector(b)
        count = max(1, round((b - a).length / spacing))
        for i in range(count):
            t = (i + 0.5) / count
            p = a.lerp(b, t)
            k += 1
            if clear and math.dist(p.xy, clear) < 0.25:
                continue
            with m.at(p.x, p.y, p.z - droop * 4 * t * (1 - t) - r * 1.1):
                bulb_at(m, r, colors[k % len(colors)])


def garland(m, points, r=0.06, droop=0.1, spacing=0.2, clear=None):
    """A rope of frosty fir sagging between `points`, with icy bulbs hanging under it."""
    m.tube(sag(points, droop, m.q(8, 3)), r, FIR, sides=m.q(8, 4))
    lights(m, [(x, y, z - r * 0.8) for x, y, z in points], droop, spacing, r * 0.7, clear=clear)


def snowflake(m, r):
    """Six spokes with little branches, standing up and facing -Y, centered on the origin."""
    thick = r * 0.16
    for k in range(3):
        with m.at(lean=60 * k), m.at(z=-r):
            m.box(thick, thick * 0.6, 2 * r, FLAKE)
    if m.full:
        for k in range(6):
            with m.at(lean=60 * k), m.at(z=r * 0.6):
                for s in (-1, 1):
                    with m.at(lean=s * 45), m.at(z=0):
                        m.box(thick * 0.8, thick * 0.5, r * 0.38, FLAKE)


def build(m):
    # Garland along the beam under the high windows at the back, and along the tops of the side walls.
    beam = H - 0.42
    garland(m, [(-W / 2 + 0.1 + k * (W - 0.2) / 8, D / 2 - 0.2, beam) for k in range(9)])  # clear of the door's frame
    for s in (-1, 1):  # held up over the side doors, with no bulbs there, so the wreaths hang clear of it
        garland(m, [(s * (W / 2 - 0.08), y, H - 0.08) for y in (-2.1, -0.9, DOOR_Y, 1.25, 2.12)], clear=(s * (W / 2 - 0.08), DOOR_Y))

    # Snowflakes hanging on threads above the doors and the gate, high enough to look over.
    for x, y, z, r in (
        (-2.6, 1.7, 1.6, 0.17),
        (-1.85, 1.5, 1.66, 0.13),
        (-0.6, 1.85, 1.5, 0.16),
        (0.55, 1.65, 1.6, 0.2),
        (1.3, 1.9, 1.48, 0.14),
        (2.6, 1.6, 1.6, 0.16),
    ):
        with m.at(x, y, z):
            snowflake(m, r)
        if m.full:
            m.tube([(x, y, z + r), (x, y, H)], 0.004, "#c9d6e6", sides=3)

    # Icy blue lights wound through the little tree by the gate (rooms/dojo.py puts it at (0.76, 0.95, 0.1), 1.4 times).
    with m.at(0.76, 0.95, 0.1), m.at(scale=1.4):
        for k, (x, z, a) in enumerate(((-0.06, 0.3, 0), (0.08, 0.24, 1), (0.02, 0.36, 2))):
            for i in range(m.q(7, 4)):
                t = 2 * math.pi * (i + 0.3 * a) / m.q(7, 4)
                with m.at(x + 0.1 * math.cos(t), 0.085 * math.sin(t), z + 0.015):
                    bulb_at(m, 0.016, ICY[(i + k) % 3])

    # Wreaths over the doors of fire and snow, on the side walls.
    for s in (-1, 1):
        with m.at(s * (W / 2 - 0.06), DOOR_Y, 1.58, turn=-s * 90):
            wreath(m, 0.15, baubles=False)
