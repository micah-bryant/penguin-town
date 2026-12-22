"""The sled mountain at Christmas, after the Ski Hill at the original's Christmas parties of 2008 and 2012: a red and
white striped pole with blank yellow arms, topped with a gold ball and snow, on the summit; a present on the top and
one by the tubes at the bottom; big bulbs along the chairlift's down cable and around the hut's roof, a wreath on the
hut, and bulbs and stars on the pine trees down the slopes."""

import math

from holiday.kit import BULBS, GOLD, GREEN, PINE_TIERS, RED, WHITE, bulbs_along, gable_edge, hanging_bulb, light_present, light_wreath, star
from lib import SNOW
from mathutils import Vector
from models.sledMountain import HEIGHT, HUT, HUT_SCALE, PINES, ground, lift_cables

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
        m.ball(r * 1.8, GOLD, sides=m.q(20, 7))
        with m.at(z=r * 1.4):
            m.lathe([(r * 1.6, 0), (r * 1.3, r * 0.7), (0, r * 1.2)], SNOW, sides=m.q(20, 7))


def build(m):
    # The pole and a present on the summit, clear of the signs, the tubes, the hut and the way penguins walk from the
    # chairlift to the top of the runs (sledRuns in src/sim/plans/snow.ts).
    with m.at(-0.6, 0.95, TOP - 0.06):
        striped_pole(m, 1.35, 0.075)
        # Blank yellow arms near the top, as on the reference's signpost.
        for z, turn, reach in ((1.16, 25, 0.42), (1.02, 145, 0.4), (0.88, -70, 0.36)):
            with m.at(0, 0, z, turn=turn):
                arrow = [(0.05, -0.07), (reach, -0.07), (reach + 0.08, 0), (reach, 0.07), (0.05, 0.07)]
                with m.at(y=-0.02):
                    m.slab(arrow, 0.04, "#e8c75a", back_face=True)
    with m.at(-0.3, 1.1, TOP - 0.04, turn=15):
        light_present(m, 0.25, GREEN, RED)

    # The hut: bulbs under the front and back of its roof, a wreath on its gable.
    with m.at(*HUT, TOP - 0.02, turn=-8, scale=HUT_SCALE):
        for y, start in ((-0.304, 0), (0.304, 3)):
            gable_edge(m, 0.5, 0.24, 0.1, y, 0.5, start)
        with m.at(0, -0.245, 0.61):
            light_wreath(m, 0.06)

    # Bulbs along the chairlift, only on the cable coming down: penguins ride up under the other one.
    _, (a, b) = lift_cables()
    # Seated on top of the cable (0.018 thick), short of the wheel at the bottom, and stopping before the cable passes
    # low over the summit, where penguins walk from the chairlift to the runs. A bulb hangs from its top, which is
    # m.q(2.7, 2.95) of its radius above its bottom.
    size = 2.0
    up = Vector((0, 0, 0.016 + 0.022 * size * m.q(2.7, 2.95)))
    middle = (a + b) / 2 - Vector((0, 0, 0.05))
    cable = [a.lerp(middle, 0.12), middle, middle.lerp(b, 0.56)]
    bulbs_along(m, [p + up for p in cable], droop=0, spacing=m.q(0.15, 0.21), size=size, wire=False)

    # Bulbs and a star on each pine tree down the slopes (placed as in models/sledMountain.py).
    for n, (angle, up, size) in enumerate(PINES):
        x, y, z = ground(math.radians(angle), up)
        with m.at(x * 0.97, y * 0.97, z - 0.1, scale=size):
            for i, (height, r) in enumerate(PINE_TIERS):
                count = m.q(10, 2)
                for k in range(count):
                    a = 2 * math.pi * (k + 0.5 * i + 0.3 * n) / count
                    with m.at(r * 0.86 * math.cos(a), r * 0.86 * math.sin(a), height + 0.06):
                        hanging_bulb(m, BULBS[(k + 2 * i + n) % len(BULBS)], 1.3)
            with m.at(0, 0, 1.27):
                star(m, 0.1)

    # A present beside the heap of tubes at the bottom, in front of the race banner.
    with m.at(-2.36, -3.3, 0, turn=-35):
        light_present(m, 0.24, RED, GOLD)
