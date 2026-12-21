"""The theater at Christmas, dressed in the style of the original's Christmas Party of 2008 (it has no picture of its
own): the two firs of the snowy set get bulbs and gold stars, with presents at their feet, the snowman a red scarf,
garland with red bows runs along the top of the side walls and of the valance, garland with baubles along the front of the stage below
the footlights, and bulbs hang over the exit."""

import math

from furniture import D, H, W
from holiday.kit import BULBS, GOLD, RED, WHITE, bulb_at, light_string, present, star, swag
from rooms.theater import STAGE

TREE = 0.8
"""The height of the firs on the stage in blender/rooms/theater.py, whose tiers come from furniture.tree."""


def dress(m, h, seed):
    """Bulbs round the rim of each tier of a furniture.tree, and a star on top."""
    for i in range(3):
        z = (0.16 + i * 0.25) * h
        r = (0.34 - i * 0.085) * h * 0.92
        count = m.q(12, 6) - i
        for k in range(count):
            a = math.tau * (k + 0.5 * i) / count
            with m.at(r * math.cos(a), r * math.sin(a), z + 0.012):
                bulb_at(m, 0.024, BULBS[(k + 2 * i + seed) % len(BULBS)])
    with m.at(z=0.96 * h + 0.06):
        star(m, 0.07)


def build(m):
    for x, seed in ((-0.95, 0), (1.95, 3)):
        with m.at(x, 1.75, STAGE):
            dress(m, TREE, seed)
    for x, y, turn, w, h, color, ribbon in ((-0.7, 1.58, 15, 0.16, 0.12, RED, GOLD), (2.22, 1.62, -20, 0.15, 0.12, "#2f7fe6", WHITE)):
        with m.at(x, y, STAGE, turn=turn):
            present(m, w, w, h, color, ribbon)

    # A red scarf round the snowman's neck (decor.snowman, 0.5 tall), its end hanging down the front.
    snowman = 0.5
    with m.at(1.6, 1.55, STAGE + 0.69 * snowman):
        m.ring(0.05, 0.02, RED)
        with m.at(0.025, -0.06, -0.08, lean=-10):
            m.box(0.035, 0.02, 0.1, RED)

    side = W / 2 - 0.07
    top = H - 0.08
    # On the right the valance over the stage reaches the wall, so the garland starts in front of it.
    swag(m, (-side, D / 2 - 0.12, top), (-side, -D / 2 + 0.1, top), 4, bows=(1, 3), droop=0.1)
    swag(m, (side, 1.2, top), (side, -D / 2 + 0.1, top), 3, bows=(1,), droop=0.1)

    # Bulbs over the exit door, below its sign.
    light_string(m, [(-2.65 - 0.34, D / 2 - 0.04, 1.31), (-2.65 + 0.34, D / 2 - 0.04, 1.31)], droop=0.04, spacing=0.12, bulb=0.028)
    # Along the top of the valance over the stage, either side of its name.
    for x1, x2 in ((-1.95, -0.6), (1.5, 3.05)):
        swag(m, (x1, 1.3 - 0.1, H - 0.3 + 0.32), (x2, 1.3 - 0.1, H - 0.3 + 0.32), 2, bows=(0, 2), droop=0.08)

    # Along the front of the stage, below the footlights.
    front = 1.35 - 0.8 - 0.06
    swag(m, (0.55 - 2.55, front, 0.11), (0.55 + 2.55, front, 0.11), 6, droop=0.04, baubles=("#d9a83a", "#f4f4f4", "#e0564a"))
