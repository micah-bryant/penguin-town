"""The theater at Christmas, after the Plaza's theater at the original's Holiday Party of 2012: a big wreath with a
red bow on an arched board over the name (and a smaller one on the board's back), lit garland swagged from it to the
corners of the front wall, big bulbs all round the roof's edge, and a little decorated tree at the right pillar."""

import math

from holiday.kit import BULBS, bulb_at, corner_lights, garland, sag, small_tree, small_wreath, wreath

BOARD = "#8f4630"
BOARD_EDGE = "#6f3423"


def board(half, straight, n):
    """An upright outline with a round top, from bottom right counter-clockwise."""
    return [(-half, 0), (half, 0), *((half * math.cos(math.pi * k / n), straight + half * math.sin(math.pi * k / n)) for k in range(n + 1))]


def build(m):
    w, d, h = 3.3, 2.2, 2.15
    with m.at(0, 0.27):
        front = -d / 2
        # All round the roof's edge, just under the top of its trim: across the front it runs under the name board and
        # clear of the snow on the marquee's ridge.
        x, y, z = w / 2 + 0.09, d / 2 + 0.09, h + 0.1
        corner_lights(m, [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z), (-x, -y, z)], 0, droop=0.015, spacing=0.22, bulb=0.032)

        # The raised front wall: its cap runs from 2.81 to 2.87, 2.6 wide; the snow on it hangs out to front - 0.13.
        cap = h + 0.1 + 0.6
        middle, r = 0.32, 0.3  # over the middle of the name
        # An arched board standing in the snow behind the wreath, so the wreath has a back.
        n = m.q(20, 8)
        with m.at(middle, front + 0.01, cap):
            m.slab(board(0.47, 0.5, n), 0.07, BOARD_EDGE, back_face=True)
            with m.at(y=-0.012, z=0.03):
                m.slab(board(0.42, 0.47, n), 0.07, BOARD, back_face=True)
        with m.at(middle, front - 0.06, cap + 0.16 + r):
            wreath(m, r, baubles=m.full)
            if not m.full:  # bulbs for its baubles, which cost a quarter as much
                for k in range(8):
                    a = 2 * math.pi * (k + 0.3) / 8
                    with m.at(r * math.cos(a), -r * 0.3, r * math.sin(a)):
                        bulb_at(m, 0.03, BULBS[k % len(BULBS)])
        # And a smaller one on the back of the board, which shows above the roof from behind.
        with m.at(middle, front + 0.08, cap + 0.5, turn=180), m.at(y=-0.06):
            small_wreath(m, 0.2)
        # Garland swagged in front of the hanging snow, from under the wreath's sides to the corners of the cap, where
        # the snow comes in round the corner; bulbs hang from it.
        for side in (-1, 1):
            points = [(middle + side * 0.2, front - 0.155, cap + 0.22), (side * 1.27, front - 0.115, cap + 0.03)]
            garland(m, points, r=0.035, droop=0.12, baubles=False)
            for k, p in enumerate(sag(points, 0.12)[1:-1]):
                with m.at(p[0], p[1] - 0.01, p[2] - 0.07):
                    bulb_at(m, 0.026, BULBS[(2 * k + side) % len(BULBS)])

        # A slim tree in front of the right pillar, clear of the door's step; wider, it would leave the theater's ground.
        with m.at(1.5, front - 0.52):
            small_tree(m, 0.6, width=0.25, web_garland=False)
