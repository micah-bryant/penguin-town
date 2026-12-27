"""The Pizza Parlor at Christmas: garland with red bows along the top of the walls, a wreath over the door, garland wound around the grey
pillars, along the arch of the kitchen and the edge of the stage, a tree between the door and the second oven, and Santa hats on the
kitchen's sign and the sauce tank."""

import math

from furniture import D, H, W
from holiday.kit import GREEN, christmas_tree, room_bow, sag, santa_hat, swag, wreath
from rooms.pizzaParlor import DOOR, STAGE

SILVER = ("#dfe6ee", "#d8a93a")


def build(m):
    side, top = W / 2 - 0.12, H - 0.06
    swag(m, (-1.25, D / 2 - 0.16, top), (2.1, D / 2 - 0.16, top), 4, bows=(1, 2, 3), droop=0.1, baubles=SILVER, is_twisted=True)
    # No bow in the middle, where the sauce tank is.
    swag(m, (-side, D / 2 - 0.4, top), (-side, -D / 2 + 0.1, top), 4, bows=(1, 3), droop=0.12, baubles=SILVER)
    swag(m, (side, 0.1, top), (side, -D / 2 + 0.1, top), 3, bows=(1, 2), droop=0.12, baubles=SILVER)

    with m.at(DOOR, D / 2 - 0.28, 1.47):
        wreath(m, 0.16, ribbon=False, baubles=False, twisted=True)
        with m.at(0, -0.09, -0.14):
            room_bow(m, 0.24)

    turns, steps = 2.5, 26
    for s in (-1, 1):
        x, y = DOOR + s * 0.63, D / 2 - 0.14
        around = [(math.tau * turns * k / steps, 0.24 + 0.64 * k / steps) for k in range(steps + 1)]
        m.tube([(x + 0.12 * math.sin(a) * s, y - 0.12 * math.cos(a), z) for a, z in around], 0.03, GREEN, sides=5)

    # Along the front of the kitchen's arch.
    middle, half = -2.27, 0.86
    arch = [(middle - half * math.cos(a), D / 2 - 0.3, 0.92 + 0.85 * math.sin(a)) for a in (math.pi * k / 12 for k in range(13))]
    m.tube(arch, 0.045, GREEN, sides=6)
    for k, (x, y, z) in enumerate(arch[1:-1]):
        with m.at(x, y - 0.045, z):
            m.ball(0.026, ("#d42a2a", "#d8a93a", "#2f6fd0")[k % 3], sides=6)

    # Along the edge of the stage, but for where its step is.
    r = STAGE[2] + 0.03
    edge = [math.radians(a) for a in range(120, 227, 15)]
    m.tube(sag([(STAGE[0] + r * math.cos(a), STAGE[1] + r * math.sin(a), 0.115) for a in edge], 0.05, per_span=4), 0.03, GREEN, sides=5)

    with m.at(1.16, 1.86):  # just fits between the steps and the oven
        christmas_tree(m, 0.7)
    with m.at(-2.13 - 0.35, D / 2 - 0.06, 1.35, lean=-25):
        santa_hat(m, 0.1)
    with m.at(-2.93, 0.12, 1.72, lean=8):
        santa_hat(m, 0.2)
