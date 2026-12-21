"""The sled mountain at Christmas, after the Ski Hill at the original's Christmas parties of 2008 and 2012: a red and
white striped pole with blank yellow arms, topped with a gold ball and snow, on the summit; a present on the top and
one by the tubes at the bottom; big bulbs along the chairlift's down cable and around the hut's roof, a wreath on the
hut, and bulbs and stars on the pine trees down the slopes."""

import math

from holiday.kit import BULBS, GOLD, GREEN, PINE_TIERS, RED, WHITE, bulbs_along, gable_edge, hanging_bulb, light_present, light_wreath, star
from lib import SNOW
from mathutils import Vector
from models.sledMountain import HEIGHT, ground

TOP = HEIGHT + 0.05  # as `top` in models/sledMountain.py


def striped_pole(m, h, r):
    """A pole in slanting red and white bands, standing on its origin, with a gold ball and a cap of snow on top."""
    bands = m.q(12, 8)
    sides = m.q(16, 6)
    slant = r * 0.9

    def ring(z):
        return [
            (r * math.cos(a), r * math.sin(a), z + slant * math.sin(a)) for a in (2 * math.pi * (k + 0.5) / sides for k in range(sides))
        ]

    for i in range(bands):
        low, high = h * i / bands, h * (i + 1) / bands
        m.loft([ring(max(low, slant)), ring(min(high, h - slant))], RED if i % 2 == 0 else WHITE, smooth=True)
    with m.at(z=h + r * 1.3):
        m.ball(r * 2.2, GOLD, sides=m.q(20, 7))
        with m.at(z=r * 1.4):
            m.lathe([(r * 2.0, 0), (r * 1.6, r * 0.9), (0, r * 1.5)], SNOW, sides=m.q(20, 7))


def build(m):
    # The pole and a present on the summit, clear of the signs, the tubes, the hut and the way penguins walk from the
    # chairlift to the top of the runs (sledRuns in src/sim/outdoors.ts).
    with m.at(-0.3, 0.52, TOP - 0.06):
        striped_pole(m, 0.82, 0.042)
        # Blank yellow arms near the top, as on the reference's signpost.
        for z, turn, reach in ((0.72, 25, 0.2), (0.66, 145, 0.18), (0.6, -70, 0.16)):
            with m.at(0, 0, z, turn=turn):
                arrow = [(0.03, -0.03), (reach, -0.03), (reach + 0.035, 0), (reach, 0.03), (0.03, 0.03)]
                with m.at(y=-0.01):
                    m.slab(arrow, 0.02, "#e8c75a", back_face=True)
    with m.at(-0.45, 0.43, TOP - 0.04, turn=15):
        light_present(m, 0.16, GREEN, RED)

    # The hut: bulbs under the front and back of its roof, a wreath on its gable.
    with m.at(0.06, 0.92, TOP - 0.02, turn=-8):
        # The front string stops halfway down, above the heads of penguins walking past from the chairlift.
        for y, start, share in ((-0.304, 0, 0.5), (0.304, 3, 0.97)):
            gable_edge(m, 0.5, 0.24, 0.1, y, 0.5, start, share)
        with m.at(0, -0.245, 0.61):
            light_wreath(m, 0.05)

    # Bulbs along the chairlift, its cables worked out as in models/sledMountain.py.
    low, high = Vector((2.05, -1.75, 0.0)), Vector((0.56, 0.86, TOP - 0.02))
    tops = [low + Vector((0, 0, 0.75 + 0.035)), high + Vector((0, 0, 0.86 + 0.035))]
    across = (tops[1] - tops[0]).cross(Vector((0, 0, 1))).normalized() * 0.23
    # Only on the cable coming down: penguins ride up the other one, their heads level with it.
    a, b = tops[0] - across, tops[1] - across
    # Seated on top of the cable (0.014 thick), short of the wheel at the bottom, and stopping before the cable passes
    # low over the summit, where penguins walk from the chairlift to the runs. A bulb hangs from its top, which is
    # m.q(2.7, 2.95) of its radius above its bottom.
    size = 1.4
    up = Vector((0, 0, 0.012 + 0.022 * size * m.q(2.7, 2.95)))
    middle = (a + b) / 2 - Vector((0, 0, 0.05))
    cable = [a.lerp(middle, 0.12), middle, middle.lerp(b, 0.56)]
    bulbs_along(m, [p + up for p in cable], droop=0, spacing=m.q(0.11, 0.15), size=size, wire=False)

    # Bulbs and a star on each pine tree down the slopes (placed as in models/sledMountain.py).
    for n, (angle, up, size) in enumerate(((-28, 0.3, 0.62), (-150, 0.4, 0.6), (172, 0.2, 0.7), (35, 0.25, 0.66), (110, 0.35, 0.6))):
        x, y, z = ground(math.radians(angle), up)
        with m.at(x * 0.97, y * 0.97, z - 0.08, scale=size):
            for i, (height, r) in enumerate(PINE_TIERS):
                count = m.q(10, 2)
                for k in range(count):
                    a = 2 * math.pi * (k + 0.5 * i + 0.3 * n) / count
                    with m.at(r * 0.86 * math.cos(a), r * 0.86 * math.sin(a), height + 0.06):
                        hanging_bulb(m, BULBS[(k + 2 * i + n) % len(BULBS)], 1.3)
            if n != 0:  # the first stands under the chairlift, where a star would catch the riders
                with m.at(0, 0, 1.27):
                    star(m, 0.1)

    # A present behind the heap of tubes at the bottom, off the way back from the runs to the chairlift.
    with m.at(1.5, -1.9, 0, turn=20):
        light_present(m, 0.16, RED, GOLD)
