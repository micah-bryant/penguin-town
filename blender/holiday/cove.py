"""The cove at Christmas, after the original's Cove at its 2008 Christmas Party (garland with a red bow along the fire's
edge, a candy cane by the fire, strings of big bulbs) and in 2012 (a Santa hat on a statue, baubles hung about):
bulbs under the edges of the lifeguard hut's roof, garland along the front of the log before the fire, a candy cane by
the fire, a swag of garland along the deck's railing, a Santa hat left on the lifeguard's chair, and gold
stars on the pines."""

import math

from holiday.kit import DARK_GREEN, GREEN, RED, bow, candy_cane, light_string, sag, santa_hat, star
from models.cove import CHAIR, DECK, DECK_FLOOR, DECK_RAIL, FIRE, HUT, HUT_SCALE, LOG, LOGS, PINES, RAIL, RAIL_RADIUS

FRONT_LOG = LOGS[2]
PINE_TOP = 1.25  # the top of a pine of size 1, from blender/holiday/pineTree.py


def rope(m, points, r, droop, per_span):
    """A sagging rope of fir, lighter than the kit's garland."""
    path = sag(points, droop, per_span)
    m.tube(path, r, lambda f: GREEN if f.normal.z > -0.3 else DARK_GREEN, sides=m.q(8, 4))
    return path


def build(m):
    # Bulbs under all four edges of the hut's roof, as hut() in blender/models/cove.py has it.
    with m.at(*HUT, scale=HUT_SCALE):
        half_w, half_d = 0.58, 0.58 * 0.66
        corners = [(sx * half_w, 0.14 + sy * half_d) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for k, (a, b) in enumerate(zip(corners, [*corners[1:], corners[0]])):
            middle = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            light_string(m, [(*a, 0.97), (*middle, 0.97), (*b, 0.97)], 0.05, m.q(0.11, 0.13), bulb=0.026, start=2 * k)

    # Garland along the log in front of the fire, a bow at its end.
    fx, fy = FIRE
    lx, ly, turn, length = FRONT_LOG
    with m.at(fx + lx, fy + ly, turn=turn):
        # High on its front face, away from the fire, as a penguin sits on its top.
        face, z = -LOG * 0.85, LOG * 1.8
        # Only on its left half: a penguin comes up to the log from the front to sit right of its middle.
        rope(m, [(-length * 0.44, face, z), (-length * 0.08, face, z)], 0.034, 0.0, m.q(8, 3))
        for k in range(m.q(5, 3)):
            with m.at(-length * 0.34 + length * 0.24 * k / (m.q(5, 3) - 1), face - 0.034, z - 0.034):
                m.ball(0.03, (RED, "#f6c431", "#2f7fe6")[k % 3], sides=m.q(10, 5))
        with m.at(-length * 0.44, face - 0.04, z + 0.015):
            bow(m, 0.2)
    # A candy cane stuck in the snow beside the fire.
    # Outside the fire's stones, clear of the walk past it, turned so its hook shows from the front and the side.
    with m.at(fx + 0.56, fy - 0.05, turn=-45):
        candy_cane(m, 0.66, 0.035, steps=m.q(40, 12), stripe=m.q(3, 2), sides=m.q(10, 5))

    # Swags of garland between the posts of the deck's railing, which stand round its front.
    dx, dy = DECK
    posts = [(dx + RAIL_RADIUS * math.cos(a), dy + RAIL_RADIUS * math.sin(a), DECK_FLOOR + RAIL + 0.015) for a in DECK_RAIL]
    rope(m, posts, 0.034, 0.09, m.q(6, 3))
    for px, py, pz in posts:
        with m.at(px, py, pz + 0.015):
            m.ball(0.045, RED, sides=m.q(10, 5))

    # A Santa hat hung on the top of the lifeguard chair's back.
    cx, cy, turn = CHAIR
    with m.at(cx, cy, turn=turn), m.at(0, 0.27, 0.97, tilt=-18):
        santa_hat(m, 0.13, flop=1.0)

    for x, y, size in PINES:
        with m.at(x, y, PINE_TOP * size):
            star(m, 0.1 * size + 0.03)
