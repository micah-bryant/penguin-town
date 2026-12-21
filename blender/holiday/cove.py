"""The cove at Christmas, after the original's Cove at its 2008 Christmas Party (garland with a red bow along the fire's
edge, a candy cane by the fire, strings of big bulbs) and in 2012 (a Santa hat on a statue, baubles hung about):
bulbs under the edges of the lifeguard hut's roof, garland along the front of the log before the fire, a candy cane by
the fire, a swag of garland on the right of the deck's railing, a Santa hat left on the lifeguard's chair, and gold
stars on the pines. The surf shack has a decoration of its own."""

import math

from holiday.kit import DARK_GREEN, GREEN, RED, bow, candy_cane, light_string, sag, santa_hat, star

# Where the base script puts its pieces, from blender/models/cove.py.
FIRE = (-1.2, -0.45)
FRONT_LOG = (-0.12, -0.5, -22, 0.6)  # where it lies from the fire, its turn, and its length
HUT = (0.36, 0.92)
CHAIR = (-0.42, 0.72, 10)
DECK = (1.42, 0.1)
PINES = ((-1.7, 1.2, 0.6), (-1.76, -1.12, 0.42), (-0.36, 1.26, 0.5))
PINE_TOP = 1.25  # the top of a pine of size 1, from blender/holiday/pineTree.py


def rope(m, points, r, droop, per_span):
    """A sagging rope of fir, lighter than the kit's garland."""
    path = sag(points, droop, per_span)
    m.tube(path, r, lambda f: GREEN if f.normal.z > -0.3 else DARK_GREEN, sides=m.q(8, 4))
    return path


def build(m):
    # Bulbs under all four edges of the hut's roof.
    x, y = HUT
    half_w, half_d = 0.58, 0.58 * 0.66
    middle_y = y + 0.14
    corners = [(x + sx * half_w, middle_y + sy * half_d) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k, (a, b) in enumerate(zip(corners, [*corners[1:], corners[0]])):
        middle = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        light_string(m, [(*a, 0.97), (*middle, 0.97), (*b, 0.97)], 0.05, m.q(0.11, 0.13), bulb=0.026, start=2 * k)

    # Garland along the top of the log in front of the fire, a bow at its end.
    fx, fy = FIRE
    lx, ly, turn, length = FRONT_LOG
    with m.at(fx + lx, fy + ly, turn=turn):
        # On its front face, away from the fire, as a penguin sits on its top.
        face, z = -0.095, 0.09
        # It stops short of the log's right end, which the walk past the fire comes near; the bow is on the left.
        rope(m, [(-length * 0.42, face, z), (length * 0.25, face, z)], 0.026, 0.0, m.q(8, 3))
        for k in range(m.q(5, 3)):
            with m.at(-length * 0.3 + length * 0.5 * k / (m.q(5, 3) - 1), face - 0.025, z - 0.025):
                m.ball(0.022, (RED, "#f6c431", "#2f7fe6")[k % 3], sides=m.q(10, 5))
        with m.at(-length * 0.42, face - 0.03, z + 0.01):
            bow(m, 0.13)
    # A candy cane stuck in the snow beside the fire.
    # Outside the fire's stones, clear of the walk past it, hooked away from the flames.
    with m.at(fx + 0.4, fy, turn=-90):
        candy_cane(m, 0.42, 0.022, steps=m.q(40, 12), stripe=m.q(3, 2), sides=m.q(10, 5))

    # Swags of garland between the posts of the deck's railing, which stand round its front at 0.45.
    dx, dy = DECK
    posts = [(dx + 0.45 * math.cos(a), dy + 0.45 * math.sin(a), 0.12 + 0.17) for a in (math.radians(195 + 37.5 * k) for k in range(5))]
    # Only on the right: penguins step onto the deck past the first posts and stand at the rail by the middle one.
    rope(m, posts[3:], 0.022, 0.06, m.q(6, 3))
    for k, (px, py, pz) in enumerate(posts):
        if k >= 3:
            with m.at(px, py, pz + 0.01):
                m.ball(0.028, RED, sides=m.q(10, 5))

    # A Santa hat hung on the top of the lifeguard chair's back.
    cx, cy, turn = CHAIR
    with m.at(cx, cy, turn=turn), m.at(0, 0.23, 0.84, tilt=-18):
        santa_hat(m, 0.08, flop=1.0)

    for x, y, size in PINES:
        with m.at(x, y, PINE_TOP * size):
            star(m, 0.1 * size + 0.03)
