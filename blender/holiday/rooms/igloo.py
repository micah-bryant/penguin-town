"""Home at Christmas: a tall decorated tree beside the wood stove with a heap of presents under it, stockings on the kitchen shelf, a
wreath and lit garlands on the snow over the door and the window, and a garland along the bookcase."""

import math

from holiday.kit import FUR, GOLD, RED, candy_cane, christmas_tree, lit_garland, looped_present, room_bow, stocking, wreath
from rooms.igloo import BOOKCASE, DOOR, DOOR_HALF, DOOR_HIGH, DOOR_SCALE, SHELF, WINDOW, WINDOW_SIZE

TREE = (-0.24, 1.18)
GREEN, BLUE = "#2f8a45", "#2f7fe6"


def build(m):
    with m.at(*TREE):
        christmas_tree(m, 0.86)
    for x, y, w, h, color, ribbon in (
        (-0.16, -0.23, 0.13, 0.1, RED, GOLD),
        (-0.02, -0.31, 0.15, 0.09, BLUE, FUR),
        (0.17, -0.26, 0.11, 0.14, GREEN, RED),
        (0.01, -0.3, 0.09, 0.07, GOLD, RED),
    ):
        with m.at(TREE[0] + x, TREE[1] + y, 0.09 if color == GOLD else 0, turn=x * 90 + 8):
            looped_present(m, w, h, color, ribbon)
    for x, y, w, h, color, ribbon in ((-0.41, -1.76, 0.14, 0.1, GREEN, GOLD), (-0.72, -1.52, 0.13, 0.12, RED, FUR)):  # before the drums
        with m.at(x, y, turn=x * 60):
            looped_present(m, w, h, color, ribbon)

    # Round the arch of the door, on the front of its blocks, with a wreath where it is highest.
    far, flat = DOOR_HALF + 0.13, DOOR_HIGH - DOOR_HALF
    with m.at(**DOOR, scale=DOOR_SCALE):
        arch = [(far * math.cos(t), -0.33, flat + far * math.sin(t)) for t in (math.radians(a) for a in (176, 135, 45, 4))]
        lit_garland(m, arch, droop=-0.04, r=0.026)
        with m.at(0, -0.33, flat + far - 0.01, tilt=-6):
            wreath(m, 0.1)

    w, h = WINDOW_SIZE
    with m.at(**WINDOW, scale=1.18):
        lit_garland(m, [(-w - 0.1, -0.5, h + 0.17), (0, -0.5, h + 0.18), (w + 0.1, -0.5, h + 0.17)], droop=0.05, r=0.028)
        for s in (-1, 1):
            with m.at(s * (w + 0.1), -0.53, h + 0.17):
                room_bow(m, 0.17)

    with m.at(**SHELF):
        for k, color in enumerate((RED, GREEN, BLUE)):
            with m.at(-0.2 + 0.18 * k, -0.075, 0.018, scale=0.8):
                stocking(m, color)
    with m.at(**BOOKCASE):
        lit_garland(m, [(-0.39, -0.25, 0.45), (0, -0.25, 0.45), (0.39, -0.25, 0.45)], droop=0.05, r=0.022)
    for x, y, way in ((-0.9, -1.66, 1), (-0.58, -1.86, -1)):  # beside the presents in front
        with m.at(x, y):
            candy_cane(m, 0.24, hook_to=way)
