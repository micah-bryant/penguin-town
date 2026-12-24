"""The phone office at Christmas, after the original's agency lobby at its Holiday Party of 2012: a wire of giant
colored bulbs along the top of each side wall, a wreath around the telephone sign in the window, a lit garland along
the reception desk, a Santa hat on the phone box's lamp and presents."""

import itertools
import math

from furniture import D, H, W
from holiday.kit import BULBS, DARK_GREEN, FUR, GOLD, WIRE, gift, lit_garland, sag, santa_hat, wreath
from mathutils import Vector


def giant_bulbs(m, points, droop, xs, size):
    """A thick wire through `points` with giant bulbs in green sockets hanging from it at the given x, swinging a
    little."""
    path = [Vector(p) for p in sag(points, droop)]
    m.tube([tuple(p) for p in path], size * 0.14, WIRE, sides=m.q(6, 3))
    for k, x in enumerate(xs):
        a, b = next((a, b) for a, b in itertools.pairwise(path) if a.x <= x <= b.x)
        p = a.lerp(b, (x - a.x) / (b.x - a.x))
        with m.at(p.x, p.y, p.z, lean=(-14, 10, -6, 16)[k % 4]):
            with m.at(z=-size * 0.6):
                m.cyl(size * 0.4, size * 0.6, DARK_GREEN, sides=m.q(10, 5))
            m.lathe(
                [(0, -size * 2.4), (size * 0.5, -size * 2.15), (size * 0.75, -size * 1.5), (size * 0.48, -size * 0.6), (0, -size * 0.55)],
                BULBS[k % len(BULBS)],
                sides=m.q(14, 6),
                material="glow",
            )


def build(m):
    # Along the top of both side walls, clear of the board and the doors (see rooms/phoneOffice.py).
    for side in (-1, 1):
        with m.at(side * W / 2, turn=-side * 90):
            giant_bulbs(
                m,
                [(x, -0.1, H - 0.02) for x in (-2.1, -0.7, 0.7, 2.1)],
                droop=0.06,
                xs=(-1.75, -1.05, -0.35, 0.35, 1.05, 1.75),
                size=0.1,
            )

    # A wreath around the telephone sign in the window.
    with m.at(0, D / 2 - 0.09, 1.14):
        wreath(m, 0.375, thick=0.045, twisted=True, bow_at=128)

    # A lit garland under the lip of the curved reception desk.
    arc = [(1.5 * math.cos(a), 1.55 + 0.9 * math.sin(a), 0.31) for a in (math.radians(d) for d in range(200, 341, 20))]
    lit_garland(m, arc, droop=0.05, r=0.024, every=2)

    # A Santa hat on the red lamp on top of the phone box.
    with m.at(1.92, 1.71, 1.71, tilt=-6):
        santa_hat(m, 0.145)

    # Presents beside the desk and the sofa.
    for x, y, turn, size, color, ribbon in ((-1.66, 1.66, 20, 0.2, "#d8262e", GOLD), (-1.5, -1.85, -25, 0.19, "#2f9a48", FUR)):
        with m.at(x, y, turn=turn):
            gift(m, size, size, size * 0.75, color, ribbon)
