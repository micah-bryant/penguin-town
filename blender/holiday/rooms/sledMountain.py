"""The top of the sled hill at Christmas, after the original's parties of 2008 and 2012: a pole striped like a candy
cane with a golden ball capped in snow, presents around its foot, bulbs and stars on the firs at the summit, and
bulbs along the hut's roof."""

import math

from holiday.kit import BULBS, GOLD, RED, WHITE, bulb_at, light_string, looped_present, star
from rooms.sledMountain import TOP

POLE = (-0.25, 1.6)
"""Just in front of the gap between the two firs at the back, clear of the bench and of the place to chat."""
SIT = (-0.95 + 0.2 * math.cos(math.radians(12)), 1.5 + 0.2 * math.sin(math.radians(12)))
"""The right-hand seat of the bench (rooms/sledMountain.py), which the firs' bulbs keep clear of."""
SIGN = "#ead9a0"


def candy_pole(m, r, h, turns):
    """An upright pole from the ground to h, striped red and white like a candy cane."""
    rings = m.q(64, 14)

    def stripe(face):
        c = face.calc_center_median()
        around = math.atan2(c.y, c.x) / (2 * math.pi)
        return RED if math.floor(2 * (around + turns * c.z / h)) % 2 else WHITE

    m.lathe([(0, 0), *((r, h * k / rings) for k in range(rings + 1)), (0, h)], stripe, sides=m.q(24, 6), smooth=False)


def lit_fir(m, x, y, h, count):
    """Bulbs around the lower two layers of a fir from furniture.tree standing at (x, y), none near the bench's seat,
    and a star on top."""
    for i in range(2):
        z, r = (0.16 + i * 0.25) * h, (0.34 - i * 0.085) * h
        for k in range(count - i):
            a = 2 * math.pi * (k + 0.5 * i) / (count - i)
            at = (x + 0.86 * r * math.cos(a), y + 0.86 * r * math.sin(a))
            if math.dist(at, SIT) > 0.4:
                with m.at(*at, TOP + z + 0.03 * h):
                    bulb_at(m, 0.03, BULBS[(k + 3 * i) % len(BULBS)])
    with m.at(x, y, TOP + h * 0.98):
        star(m, h * 0.1)


def arrow(m, length, color=SIGN):
    """A blank pointing board, from the origin toward +X, standing on its edge and facing -Y."""
    w = 0.05
    m.slab([(0, -w), (length - w, -w), (length, 0), (length - w, w), (0, w)], 0.025, color, back_face=True)


def build(m):
    # The pole, its golden ball and the snow on it.
    with m.at(*POLE, TOP):
        candy_pole(m, 0.06, 1.15, 6)
        with m.at(z=1.15 + 0.1):
            m.ball(0.12, GOLD, sides=m.q(24, 8), material="glow")
        with m.at(z=1.15 + 0.2):
            m.ball(0.1, "#ffffff", scale=(1.1, 1.1, 0.55), sides=m.q(20, 7))
        m.cyl(0.13, 0.04, "#ffffff", top=0.07, sides=m.q(20, 8))
        # Blank arms pointing different ways, as on the original's signpost.
        for z, turn in ((0.98, 20), (0.86, 160), (0.74, -35)):
            with m.at(0, 0, z, turn=turn), m.at(0.05):
                arrow(m, 0.36)
        for a, d, w, h, color, ribbon in ((200, 0.24, 0.14, 0.1, RED, GOLD), (245, 0.24, 0.12, 0.13, "#2f8a45", RED)):
            with m.at(d * math.cos(math.radians(a)), d * math.sin(math.radians(a)), turn=a):
                looped_present(m, w, h, color, ribbon)

    # Bulbs and stars on the two firs at the back of the summit (rooms/sledMountain.py).
    for x, y, h in ((-0.45, 1.85, 0.75), (0.0, 1.8, 0.95)):
        lit_fir(m, x, y, h, m.q(9, 6))

    # Bulbs along the front edges and the eaves of the hut's roof (a gable 0.95 wide and 0.3 high, rooms/sledMountain.py).
    with m.at(1.5, 1.25, TOP + 0.6):
        front = -0.4
        light_string(m, [(-0.52, front, -0.03), (0, front, 0.33), (0.52, front, -0.03)], droop=0.02, spacing=0.11, bulb=0.024)
        for s in (-1, 1):
            light_string(m, [(s * 0.53, front, -0.03), (s * 0.53, 0.4, -0.03)], droop=0.03, spacing=0.11, bulb=0.024, start=3)
