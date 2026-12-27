"""The hotel's roof at Christmas. The original had no roof to copy, so it is dressed in the style of its 2008 party:
big bulbs under the edge of the round roof and around the glass domes over the booths, fir with bulbs along the glass
and over the beams of the bar, a wreath on the stone pillar, Santa hats on the fountains, and a tree with presents."""

import math

import plants
from holiday.kit import BAUBLES, BULBS, GOLD, RED, bauble, bulb_at, hang_bulbs, looped_present, santa_hat, small_wreath, star
from holiday.rooms.spa import lit_fir
from rooms.rooftop import BOOTHS, DOME, DOME_AT, PILLAR, ROOF, roof_loop


def tree(m, h):
    """A fir with baubles and bulbs on the tips of its boughs."""
    plants.fir(m, h, seed=4)
    for k, (z, out) in enumerate(plants.fir_tiers(h)):
        for i in range(count := max(3, 7 - k)):
            a = math.tau * (i + 0.5 * (k % 2)) / count - 1.2
            with m.at(out * 0.9 * math.cos(a), out * 0.9 * math.sin(a), z + 0.012):
                if (i + k) % 2:
                    bauble(m, h * 0.034, BAUBLES[(i + k) % 4])
                else:
                    bulb_at(m, h * 0.027, BULBS[(i + 2 * k) % len(BULBS)])
    with m.at(z=h * 1.02):
        star(m, h * 0.09)


def build(m):
    # Bulbs under the edge of the round roof, where it is over the terrace, from the wall to the pillar.
    edge = [(x, y, ROOF["low"] + 0.01) for x, y in roof_loop(0.02) if y < 1.76 and x > -2.9]
    edge.sort(key=lambda p: math.atan2(p[1] - ROOF["y"], p[0] - ROOF["x"]))
    hang_bulbs(m, edge, droop=0.0, spacing=0.17, r=0.03, start=3)

    lit_fir(m, [(x, 2.09, 0.4) for x in (1.95, 2.3, 2.68)], 0.03)
    lit_fir(m, [(3.12, y, 0.4) for y in (-1.5, -1.04, -0.5, 0.04, 0.58, 1.12, 1.66)], 0.035, start=1, wall=(1, 0, 0))
    lit_fir(m, [(-3.12, y, 0.4) for y in (-1.5, -1.0, -0.5)], 0.035, start=2, wall=(-1, 0, 0))
    lit_fir(m, [(x, 1.9, z) for x, z in ((-2.68, 0.8), (-2.32, 0.8), (-2.12, 0.6), (-1.9, 0.8), (-1.52, 0.8), (-1.3, 0.6))], 0.035, start=1)

    for x, y in BOOTHS:
        with m.at(x, y, DOME_AT - 0.06):
            rim = [(DOME * math.cos(a), DOME * math.sin(a), 0) for a in (math.tau * k / 14 for k in range(15))]
            hang_bulbs(m, rim, droop=0.0, spacing=0.2, r=0.024, start=round(x * 3))

    with m.at(PILLAR[0], PILLAR[1] - 0.24, 0.66):
        small_wreath(m, 0.13)
    for x in (-2.78, 2.8):  # on the fish in the fountains
        with m.at(x, -1.84, 0.61, turn=-22 if x > 0 else 22, tilt=8):
            santa_hat(m, 0.075)

    with m.at(-0.59, 1.86, -0.03):
        tree(m, 0.86)
        for x, y, w, h, color, ribbon in ((-0.2, -0.36, 0.13, 0.1, RED, GOLD), (0.13, -0.38, 0.11, 0.12, "#2f8a45", RED)):
            with m.at(x, y, turn=x * 70):
                looped_present(m, w, h, color, ribbon)
