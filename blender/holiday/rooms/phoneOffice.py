"""The phone office at Christmas, after the original's agency lobby at its Holiday Party of 2012: a wire of giant
colored bulbs along the top of the back wall, a wreath around the telephone sign in the window, a lit garland along
the reception desk, a Santa hat on the phone box's lamp and presents by the desk."""

import itertools
import math

from furniture import D, H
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
    # Anchored above the clock and the giant handsets, with the bulbs hanging clear of them, of the window's wreath and of
    # the phone box (see rooms/phoneOffice.py).
    giant_bulbs(
        m,
        [(x, D / 2 - 0.2, H - 0.02) for x in (-3.15, -2.5, -1.77, 0.15, 2.07, 3.15)],
        droop=0.07,
        xs=(-2.85, -2.12, -1.15, -0.55, 0.85, 1.42, 2.3),
        size=0.115,
    )

    # A wreath around the telephone sign in the window (a disc 0.32 across, 1.2 up).
    with m.at(0.15, D / 2 - 0.07, 1.2):
        wreath(m, 0.37, thick=0.045)

    # A lit garland under the lip of the curved reception desk.
    arc = [
        (0.15 + 1.15 * math.cos(a), 1.55 + 1.15 * 0.72 * math.sin(a), 0.31) for a in (math.radians(d) for d in (205, 240, 270, 300, 335))
    ]
    lit_garland(m, arc, droop=0.05, r=0.024, every=2)

    # A Santa hat on the red lamp on top of the phone box.
    with m.at(2.8, 1.85, 1.55, tilt=-6):
        santa_hat(m, 0.12)

    # Presents beside the ends of the desk.
    for x, y, turn, size, color, ribbon in ((-0.95, 1.62, 20, 0.17, "#d8262e", GOLD), (1.25, 1.62, -25, 0.15, "#2f9a48", FUR)):
        with m.at(x, y, turn=turn):
            gift(m, size, size, size * 0.75, color, ribbon)
