"""The attic at Christmas: big bulbs strung under the beams of the roof and on the tree that grows through the room, a lit garland
along the bench of finds, presents, a bow on the round window, a small fir, and the plush octopus in a Santa hat. The original's attic
stayed undecorated at its Christmas parties, so this follows the ski lodge below it."""

from furniture import D, W
from holiday.kit import BULBS, bow, bulb_at, gift, light_string, lit_garland, santa_hat, small_tree
from rooms.attic import CROWN, EAVES, LIFT, OCTOPUS, ROUND_WINDOW, TREE, roof


def build(m):
    # Under the heavy beams along the back, and along the tops of the side walls.
    for s in (-1, 1):
        ends = [(s * x, D / 2 - 0.27, roof(x) - low) for x, low in ((0.07, 0.13), (1.1, 0.25), (2.1, 0.25), (3.0, 0.25))]
        light_string(m, ends[::s], droop=0.05, spacing=m.q(0.12, 0.2), bulb=0.03, start=s + 1)
        side = [(s * (W / 2 - 0.05), y, EAVES - 0.04) for y in (-2.0, -0.7, 0.6, 1.7)]
        light_string(m, side, droop=0.08, spacing=m.q(0.12, 0.2), bulb=0.03, start=s + 2)

    # Bulbs on the front of the tree's leaves.
    with m.at(*TREE):
        for i, ((x, y, z), (w, d, h)) in enumerate(CROWN):
            for k, (dx, dz) in enumerate(((-0.27, 0.02), (0.22, -0.08), (0.0, 0.2))):
                with m.at(x + dx * w, y - 0.5 * d, z + dz * h):
                    bulb_at(m, 0.03, BULBS[(i * 3 + k) % len(BULBS)])

    # A lit garland along the front of the bench of finds.
    lit_garland(
        m, [(x, y, LIFT + 0.33) for x, y in ((-1.08, 1.87), (-0.85, 2.21), (-0.2, 2.21), (0.45, 2.21), (0.68, 1.87))], droop=0.06, r=0.026
    )

    # Presents beside the thing under a sheet and in front of the sofa's back, and a small fir on the way to the stair.
    for x, y, z, turn, size, color in (
        (0.92, 1.74, LIFT, 15, 0.16, "#d8262e"),
        (0.8, 1.56, LIFT, -20, 0.12, "#2f7fe6"),
        (-1.86, -2.0, 0, 12, 0.2, "#2f7fe6"),
        (0.36, -1.98, 0.23, 20, 0.13, "#d8262e"),
        (-2.3, 1.94, 0.24, 20, 0.13, "#3fa35a"),
    ):
        with m.at(x, y, z, turn=turn):
            gift(m, size, size, size * 0.75, color)
    with m.at(-2.0, 1.86):
        small_tree(m, 0.62)

    # A bow on top of the round window's frame.
    x, y, z = ROUND_WINDOW
    with m.at(x, y - 0.085, z + 0.6):
        bow(m, 0.34)

    # The octopus in the corner, in a Santa hat flopping back, away from its eyes.
    with m.at(**OCTOPUS), m.at(-0.01, 0.05, 0.53, turn=160, tilt=-8):
        santa_hat(m, 0.2)
