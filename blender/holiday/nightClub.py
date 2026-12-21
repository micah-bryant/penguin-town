"""The night club at Christmas, as the Town's dance club was at the original's Christmas Party of 2008: a candy-cane
frame round the door, following the canopy's poles and arch, big bulbs round the jukebox's crown and along both roofs,
and a wreath on top of the jukebox like the one on the dance club's gable in 2012."""

import itertools
import math

from holiday.kit import BULBS, DARK_GREEN, RED, WHITE, WIRE, bulb_at, corner_lights, wreath
from mathutils import Vector

BULB = 0.032


def candy_frame(m, points, r, stripe):
    """A red and white striped bar along the points, resampled so each stripe is one length of bar."""
    path = [Vector(p) for p in points]
    length = sum((b - a).length for a, b in itertools.pairwise(path))
    count = max(2, round(length / stripe))
    even, walked, i = [path[0]], 0.0, 0
    for k in range(1, count):
        target = length * k / count
        while i < len(path) - 2 and walked + (path[i + 1] - path[i]).length < target:
            walked += (path[i + 1] - path[i]).length
            i += 1
        even.append(path[i].lerp(path[i + 1], (target - walked) / (path[i + 1] - path[i]).length))
    even.append(path[-1])
    middles = [(a + b) / 2 for a, b in itertools.pairwise(even)]

    def color(face):
        center = face.calc_center_median()
        k = min(range(len(middles)), key=lambda j: (middles[j] - center).length)
        return RED if k % 2 == 0 else WHITE

    m.tube([tuple(p) for p in even], r, color, sides=m.q(10, 4))


def build(m):
    m.flare = 0.02
    w, d = 2.5, 1.9
    with m.at(0, 0.36):
        front = -d / 2
        # Round the upper storey's roof, outside its hanging snow, from one side of the jukebox to the other.
        x, y0, y1, z = (w - 0.1) / 2 + 0.03, 0.25 - (d - 0.4) / 2 - 0.02, 0.25 + (d - 0.4) / 2 + 0.03, 2.04
        corner_lights(
            m, [(0.6, y0, z), (x, y0, z), (x, y1, z), (-x, y1, z), (-x, y0, z), (-0.6, y0, z)], 2, droop=0.02, spacing=0.18, bulb=BULB
        )
        # Round the wide ledge below, from one end of the sign's letters to the other.
        x, y, z = (w + 0.14) / 2 + 0.01, (d + 0.14) / 2 + 0.01, 1.2
        corner_lights(m, [(1.17, -y, z), (x, -y, z), (x, y, z), (-x, y, z), (-x, -y, z), (-1.17, -y, z)], 0, spacing=0.18, bulb=BULB)

        with m.at(0, front + 0.14, 1.28), m.at(scale=1.2):  # the jukebox's own placing
            # Bulbs standing out round the crown of its arch, on the rim behind the gold clamps, on a wire.
            n = m.q(30, 10)
            wire = [(0.432 * math.cos(math.pi * k / n), 0.22, 0.62 + 0.432 * math.sin(math.pi * k / n)) for k in range(n + 1)]
            m.tube(wire, m.q(0.005, 0.007), WIRE, sides=m.q(5, 3))
            count = m.q(15, 10)
            for k in range(count):
                a = math.pi * (k + 0.5) / count
                reach = 0.42 + BULB * 1.2
                with m.at(reach * math.cos(a), 0.22, 0.62 + reach * math.sin(a), lean=90 - math.degrees(a)):
                    bulb_at(m, BULB / 1.2, BULBS[k % len(BULBS)])
            # A wreath standing on top of the crown, its bow over the front, on a dark green disc so it has a back.
            with m.at(0, -0.005, 1.04 + 0.11, tilt=-90):
                m.cyl(0.15, 0.035, DARK_GREEN, sides=m.q(24, 8))
            with m.at(0, -0.04, 1.04 + 0.11):
                wreath(m, 0.13, baubles=m.full)

        # The candy-cane frame: up the canopy's right pole, over its arch and down the left pole.
        n = m.q(28, 12)
        half, rise, y = 0.465, 0.41, front - 0.49
        arch = [(half * math.cos(math.pi * k / n), y, 0.64 + rise * math.sin(math.pi * k / n)) for k in range(n + 1)]
        candy_frame(m, [(half, y, 0.0), (half, y, 0.64), *arch[1:-1], (-half, y, 0.64), (-half, y, 0.0)], 0.03, 0.13)
