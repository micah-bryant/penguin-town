"""The snow forts at Christmas, after the original's Snow Forts at its 2008 Christmas Party: big candy canes in the
snow, here two hooked together into an arch in front of the red fort with a bow where they meet and two more behind
the blue fort, back from the path, strings of big bulbs all round the clock tower's roof, a Santa hat on the snowman of
pets, and gold stars on the pines."""

import itertools

from holiday.kit import bow, candy_cane, light_string, santa_hat, star

# Where the base script puts its pieces, from blender/models/snowForts.py.
TOWER = (0.72, 1.44, -6)
ROOF_LOW, ROOF_HALF = 1.3, 0.58  # the eaves' height, and half their width; they are 0.85 as deep as wide
RED_FORT = (-0.42, -0.95)
SNOW_PETS = (1.1, -1.45)
PINES = ((-1.1, 1.5, 0.78), (-0.5, 1.68, 0.5), (1.28, 1.72, 0.48))
PINE_TOP = 1.25  # the top of a pine of size 1, from blender/holiday/pineTree.py


def build(m):
    x, y, turn = TOWER
    with m.at(x, y, turn=turn):
        half_w, half_d = ROOF_HALF - 0.04, ROOF_HALF * 0.85 - 0.04  # ending a little inside the corners
        corners = [(-half_w, half_d), (-half_w, -half_d), (half_w, -half_d), (half_w, half_d), (-half_w, half_d)]
        for k, (a, b) in enumerate(itertools.pairwise(corners)):
            if k != 1:  # the sign hangs in front of the front eave
                eave = [(*a, ROOF_LOW - 0.01), (*b, ROOF_LOW - 0.01)]
                light_string(m, eave, droop=0.05, spacing=m.q(0.12, 0.17), bulb=0.026, start=3 * k)
        # The front's string lies higher up the roof instead, above the sign.
        light_string(m, [(-0.44, -0.425, 1.455), (0.44, -0.425, 1.455)], droop=0.02, spacing=m.q(0.1, 0.1), bulb=0.026, start=5)

    # Two candy canes hooked together into an arch at the front of the red fort, with a bow where they meet.
    h = 0.95
    hook = h * 0.18
    x, y = RED_FORT[0] - 0.02, RED_FORT[1] - 0.72
    for side in (-1, 1):
        with m.at(x + side * 2 * hook, y):
            candy_cane(m, h, 0.03, hook_to=-side, steps=m.q(40, 12), stripe=m.q(3, 2), sides=m.q(10, 5))
    with m.at(x, y - 0.03, h - hook + 0.03):
        bow(m, 0.16)

    # Two more candy canes stuck in the snow behind the blue fort, leaning, as behind the original's forts.
    for x, y, h, lean, turn in ((-0.3, 1.3, 0.72, -10, 15), (0.0, 1.3, 0.56, 12, -25)):
        with m.at(x, y, -0.04, turn=turn, lean=lean):
            candy_cane(m, h, 0.03, steps=m.q(40, 12), stripe=m.q(3, 2), sides=m.q(10, 5))

    # The snowman of pets gets a Santa hat over its spikes.
    with m.at(SNOW_PETS[0] + 0.01, SNOW_PETS[1] + 0.01, 0.72, lean=-8):
        santa_hat(m, 0.12, flop=0.8)

    for x, y, size in PINES:
        with m.at(x, y, PINE_TOP * size):
            star(m, 0.1 * size + 0.03)
