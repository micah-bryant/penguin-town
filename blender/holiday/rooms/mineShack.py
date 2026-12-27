"""The Mine Shack at Christmas, after the original's party of 2008, when the mine was made of sweets: the posts of the cart rides striped
like candy canes, bulbs along the shed's roof and below the snow, a wreath over the way in, and a tree on the yellow deck."""

import math

from furniture import D
from holiday.kit import RED, WHITE, gift, light_string, lit_garland, room_bow, santa_hat, small_tree, stocking, wreath
from rooms.mineShack import CORNERS, DECK, RIGHT, SHED

TEAL, PURPLE, CREAM = "#2f8f8a", "#8f5fd0", "#efe2c4"


def candy_sleeve(m, r, h, turns):
    """Thin, red and white, around a post, striped like a candy cane."""
    for color, start in ((RED, 0), (WHITE, math.pi)):  # each a band that winds up around it
        rows = []
        for k in range(31):
            turned = start + math.tau * turns * k / 30
            rows.append([(r * math.cos(turned + math.pi * j / 9), r * math.sin(turned + math.pi * j / 9), h * k / 30) for j in range(10)])
        m.sheet(rows, color, smooth=True)


def build(m):
    for x, y, r, h in ((1.27, 1.62, 0.069, 1.44), (2.86, 1.24, 0.118, 1.66)):  # the posts of the sign
        with m.at(x, y):
            candy_sleeve(m, r, h, 5)

    # Along the edges of the shed's roof, and a wreath below its ridge.
    eave, low, ridge, front = 0.87, 1.24, 1.9, 1.44
    light_string(m, [(SHED - eave, front, low), (SHED, front, ridge), (SHED + eave, front, low)], droop=0.02, spacing=0.13, bulb=0.028)
    with m.at(SHED, front - 0.03, 1.66):
        wreath(m, 0.13, twisted=True)

    # From the snow along the back wall, over the pictures, and along the beams of both decks.
    light_string(m, [(-0.45, D / 2 - 0.16, 2.1), (-1.95, D / 2 - 0.11, 2.1)], droop=0.08, spacing=0.17, bulb=0.026)
    lit_garland(m, [(-2.02, 1.86, 1.4), (-1.52, 1.89, 1.41), (-1.04, 1.93, 1.42)], droop=0.05, r=0.022)
    for (ax, ay), (bx, by) in (CORNERS[2:4], RIGHT[1:3]):
        stops = (0.13, 0.34) if by < ay else (0.13, 0.5, 0.87)  # up to the log under the right one
        ends = [(ax + (bx - ax) * t, ay + (by - ay) * t - 0.125, DECK - 0.015) for t in stops]
        lit_garland(m, ends, droop=0.05, r=0.022)
    for x, y, h in ((*CORNERS[1], 0.24), (*CORNERS[3], 0.24), (*RIGHT[1], 0.24)):
        with m.at(x, y - 0.155, h):
            room_bow(m, 0.17)
    with m.at(-1.72, 1.86, 0.74, scale=0.8):
        stocking(m, RED)

    # A tree and presents on the yellow deck, and one more by the telephone.
    with m.at(2.97, -0.2, DECK):
        small_tree(m, 0.74, 0.3)
    for x, y, z, w, h, turn, color in ((2.98, -1.14, DECK, 0.18, 0.15, 14, TEAL), (2.7, -1.2, DECK, 0.13, 0.11, -20, RED), (-1.98, 1.42, DECK, 0.16, 0.13, 20, PURPLE)):  # fmt: skip
        with m.at(x, y, z, turn=turn):
            gift(m, w, w * 0.9, h, color, CREAM)
    with m.at(1.48, 1.44, 1.511, turn=-52), m.at(0, -0.04, 0.345):  # for the carved penguin over the sign
        santa_hat(m, 0.052)
