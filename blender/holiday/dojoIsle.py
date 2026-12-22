"""The Dojo's courtyard at Christmas, after the original's Christmas parties of 2008 and 2012: a tall tree of green light
strings under a big gold star behind the garden's wall, a Santa hat and beard on one stone pet and a hat on the other,
lights on the red gate, the wall and the railing, baubles on the garden's little trees, bulbs and a star on the pines,
and presents in the snow."""

import math

from holiday import torii as torii_lights
from holiday.kit import BULBS, FUR, GOLD, GREEN, PINE_TIERS, RED, bauble, bulb_at, bulbs_along, hanging_bulb, light_present, star
from models.dojoIsle import COURT, GATE, LITTLE_TREES, PETS, PINES, RAILING, TOP, WALL, mound


def light_mast(m):
    """Strings of green bulbs from the top of a pole down to a circle round it, under a big star."""
    high, reach = 2.7, 0.52
    m.cyl(0.03, high, "#3a4048", sides=m.q(10, 4))
    strings = m.q(9, 6)
    for k in range(strings):
        a = math.tau * (k + 0.5) / strings
        foot = (reach * math.cos(a), reach * math.sin(a), 0.1)
        m.tube([foot, (0, 0, high - 0.06)], 0.012, GREEN, sides=3)
        count = m.q(16, 7)
        for i in range(count):
            t = (i + 0.3) / count
            with m.at(foot[0] * (1 - t), foot[1] * (1 - t), foot[2] + (high - 0.16) * t):
                bulb_at(m, 0.034, RED if (i * 5 + k * 3) % 11 == 0 else "#3ecb4c")
    with m.at(z=high + 0.2):
        star(m, 0.34)


def pet_hat(m, beard):
    """A Santa hat for a stone pet, over the tufts on its head, and a white beard if asked."""
    with m.at(0, 0.02, 0.87):
        m.lathe([(0.23, 0), (0.255, 0.045), (0.215, 0.09)], FUR, sides=m.q(24, 7))
        rings = []
        for reach, x, z in ((0.225, 0, 0.07), (0.17, 0.03, 0.21), (0.09, 0.16, 0.29)):
            rings.append(
                [(x + reach * math.cos(a), reach * math.sin(a), z) for a in (math.tau * k / m.q(20, 7) for k in range(m.q(20, 7)))]
            )
        m.loft([*rings, [(0.33, -0.06, 0.2)]], RED, smooth=True, open_ends=(True, False))
        with m.at(0.34, -0.06, 0.18):
            m.ball(0.065, FUR, sides=m.q(16, 6))
    if beard:
        outline = [
            (-0.2, 0.62),
            (-0.17, 0.48),
            (-0.08, 0.38),
            (-0.03, 0.3),
            (0.06, 0.4),
            (0.17, 0.48),
            (0.2, 0.62),
            (0.07, 0.6),
            (0, 0.62),
            (-0.07, 0.6),
        ]
        with m.at(y=-0.31):
            m.slab(outline, 0.12, FUR)
        for side in (-1, 1):
            with m.at(side * 0.055, -0.32, 0.615, lean=side * 20):
                m.ball(0.07, "#ffffff", scale=(1, 0.5, 0.42), sides=m.q(14, 5))


def build(m):
    with m.at(-2.2, 2.32, TOP - 0.02):
        light_mast(m)
    for (x, y, turn), beard in zip(PETS, (True, False), strict=True):
        with m.at(x, y, COURT - 0.22, turn=turn):
            pet_hat(m, beard)
    x, y, turn = GATE
    with m.at(x, y, TOP + mound(x, y) - 0.06, turn=turn):
        torii_lights.build(m)

    # Along the front of the wall's roof, and along the railing.
    x, y, z = WALL
    ends = [(x - 0.8, y - 0.33, z + 0.66), (x, y - 0.33, z + 0.66), (x + 0.8, y - 0.33, z + 0.66)]
    bulbs_along(m, ends, droop=0.03, spacing=m.q(0.11, 0.23), size=1.2)
    x, y, z = RAILING
    bulbs_along(
        m,
        [(x - 0.6, y - 0.05, z + 0.3), (x, y - 0.05, z + 0.3), (x + 0.6, y - 0.05, z + 0.3)],
        droop=0.05,
        spacing=m.q(0.11, 0.24),
        start=2,
    )

    for x, y, lean, size in LITTLE_TREES:
        with m.at(x, y, TOP - 0.02, scale=size):
            for k, (side, front, up) in enumerate(((0.2, -0.12, 0.3), (-0.22, -0.13, 0.36), (0.03, -0.16, 0.47))):
                with m.at(side * lean, front, up):
                    bauble(m, 0.035, BULBS[k * 2])
    for n, (x, y, size) in enumerate(PINES):
        with m.at(x, y, TOP + mound(x, y) - 0.06, scale=size):
            for i, (height, r) in enumerate(PINE_TIERS):
                count = m.q(9, 4 - i)
                for k in range(count):
                    a = -math.pi / 2 + math.tau * (k + 0.4 * i + 0.3 * n) / count
                    with m.at(r * 0.86 * math.cos(a), r * 0.86 * math.sin(a), height + 0.06):
                        hanging_bulb(m, BULBS[(k + 2 * i + n) % len(BULBS)], 1.4)
            with m.at(z=1.27):
                star(m, 0.1)
    for x, y, turn, size, color, ribbon in ((2.62, -0.05, 20, 0.24, "#2f4fb5", RED), (1.85, 0.45, -15, 0.2, RED, GOLD)):
        with m.at(x, y, TOP + mound(x, y) - 0.03, turn=turn):
            light_present(m, size, color, ribbon)
