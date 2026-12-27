"""The Cave Mine at Christmas. The original never decorated it, so it is dressed like the shack above it, with what miners have: fir and
bulbs over both ways through the rock, bulbs along the rails of the great drill, a tree in the light, and a big bow around the secret."""

import math

from holiday.kit import GOLD, RED, bauble, candy_cane, gift, light_string, lit_garland, room_bow, santa_hat, small_tree, stocking, wreath
from rooms.caveMine import CLOTH_AT, ENTRANCE, HIGH, MOUTH, RAILS, STEP, TROUGH, TURNED, UP

TEAL, PURPLE, CREAM = "#2f8f8a", "#8f5fd0", "#efe2c4"


def build(m):
    # Over the way up, and over the way of the cart.
    with m.at(*ENTRANCE, turn=TURNED):
        lit_garland(m, [(x, -0.25, 1.3) for x in (-0.66, -0.22, 0.22, 0.66)], droop=0.07, r=0.028)
        for x in (-0.66, 0.66):
            with m.at(x, -0.29, 1.29):
                room_bow(m, 0.2)
        with m.at(0.51, -0.17, 0.74):
            stocking(m, RED)
    with m.at(*MOUTH, turn=-90):
        lit_garland(m, [(-0.5, -0.29, 0.87), (0, -0.29, 0.88), (0.5, -0.29, 0.87)], droop=0.06, r=0.024, start=2)
        with m.at(0, -0.3, 0.9):
            wreath(m, 0.11)

    # Along the rails that the drill hangs from, with baubles.
    light_string(m, [(x, 0.64, RAILS + 0.02) for x in (0.95, 1.55, 2.15, 2.75, 3.2)], droop=0.05, spacing=0.12, bulb=0.026)
    for x, color in ((1.35, GOLD), (1.85, RED), (2.36, TEAL)):
        with m.at(x, 0.63, RAILS - 0.08):
            bauble(m, 0.05, color)

    # What is under the cloth is a present, too.
    with m.at(CLOTH_AT[0] - 0.112, CLOTH_AT[1] - 0.774, 0.695, turn=-16, tilt=-42):
        room_bow(m, 0.52)

    # Candy canes at the foot of the stair into the light, and a tree and presents up there.
    for s in (-1, 1):
        a = math.radians(UP[2])
        x, y = UP[0] + s * 0.56 * math.cos(a) + 0.62 * math.sin(a), UP[1] + s * 0.56 * math.sin(a) - 0.62 * math.cos(a)
        with m.at(x, y, STEP):
            candy_cane(m, 0.46, hook_to=s)
    with m.at(-0.92, 1.56, HIGH):
        small_tree(m, 0.86, 0.34)
    for x, y, w, h, turn, color in (
        (-1.16, 1.42, 0.15, 0.12, 16, RED),
        (-0.72, 1.36, 0.13, 0.15, -14, PURPLE),
        (-1.24, 1.66, 0.17, 0.1, -8, TEAL),
    ):
        with m.at(x, y, HIGH, turn=turn):
            gift(m, w, w * 0.9, h, color, CREAM)

    # Along the notice board and the trough.
    lit_garland(m, [(TROUGH[0] + x, TROUGH[1] - 0.2 + 0.07 * x, 0.32) for x in (-0.42, -0.14, 0.14, 0.42)], droop=0.05, r=0.02, start=1)
    lit_garland(m, [(-0.58, 1.33, 1.11), (-0.18, 1.35, 1.12), (0.16, 1.37, 1.11)], droop=0.035, r=0.02)
    for x, y in ((0.5, 1.42), (-1.98, 0.5)):  # for the lanterns
        with m.at(x, y, 0.86):
            santa_hat(m, 0.1)
