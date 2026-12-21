"""The coffee shop at Christmas, as the Town's cafe was at the original's Christmas Party of 2008: a Santa hat on the
tall sign, a reindeer pulling a sleigh with a sack of presents across the lower roof, big bulbs along the eaves, and a
wreath on the back wall."""

from holiday.kit import DARK_RED, GOLD, RED, WHITE, corner_lights, present, santa_hat, small_wreath

SACK = "#9a7a45"
ROPE = "#d9a12a"
DEER = "#8a5a32"
ANTLER = "#e0c08a"


def build(m):
    with m.at(0.03, 0, scale=0.94):  # the base model's own placing
        shop(m)


def shop(m):
    m.flare = 0.03
    m.stretch = 1.08
    with m.at(0, 0.3, 0):
        # All the way round the taller right wing's trim (1.1 by 1.24 around x 0.36, top at 1.76).
        x0, x1, y0, y1, z = 0.36 - 0.565, 0.36 + 0.565, -0.635, 0.635, 1.735
        corner_lights(m, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0, y0, z)], 0, spacing=0.14, bulb=0.028)
        # Round the lower left wing, outside its overhanging snow: along the front as far as the tall sign, then from
        # behind the sign along the left side and the back to the right wing's wall.
        corner_lights(m, [(-0.16, -0.6, 1.39), (-0.65, -0.6, 1.39)], 5, droop=0.015, spacing=0.14, bulb=0.028)
        corner_lights(m, [(-0.95, -0.45, 1.37), (-0.95, 0.635, 1.37), (-0.16, 0.635, 1.37)], 2, spacing=0.14, bulb=0.028)
        # On the right wing's bare back wall, beside its window.
        with m.at(0.69, 0.57, 1.2, turn=180), m.at(y=-0.03):
            small_wreath(m, 0.1)
        # The sleigh crosses the lower roof toward the front-left corner, its reindeer ahead of it.
        with m.at(-0.45, 0.32, 1.48, turn=225, scale=0.8):
            sleigh(m)
            with m.at(0.56):
                reindeer(m)
            for y in (-0.08, 0.08):
                m.tube([(0.28, y, 0.13), (0.45, y * 0.6, 0.15)], 0.008, DARK_RED, sides=m.q(6, 3))

    # The hat sits on the snow capping the tall sign, flopping back and to the right so its point shows from either side.
    with m.at(-0.81, -0.36, 1.66, turn=50):
        santa_hat(m, 0.16, flop=0.8)


def sleigh(m):
    """A red sleigh pointing toward +X on gold runners, a sack of presents on its seat."""
    width = 0.26
    body = [
        (-0.25, 0.07),
        (0.15, 0.07),
        (0.23, 0.11),
        (0.27, 0.19),
        (0.24, 0.24),
        (0.19, 0.2),
        (0.14, 0.15),
        (-0.06, 0.15),
        (-0.13, 0.25),
        (-0.25, 0.28),
    ]
    with m.at(y=-width / 2):
        m.slab(body, width, RED, back_face=True)
    # Gold bands along both sides.
    for y in (-width / 2 - 0.004, width / 2 + 0.004):
        m.tube(
            [(-0.25, y, 0.27), (-0.14, y, 0.245), (-0.07, y, 0.155), (0.14, y, 0.155), (0.2, y, 0.205), (0.245, y, 0.24)],
            0.011,
            GOLD,
            sides=m.q(8, 3),
        )
    # Runners curling up at the front, on two struts each.
    for y in (-width / 2 + 0.03, width / 2 - 0.03):
        m.tube([(-0.29, y, 0.01), (0.2, y, 0.0), (0.3, y, 0.05), (0.31, y, 0.11), (0.26, y, 0.12)], 0.014, GOLD, sides=m.q(8, 4))
        for x in (-0.17, 0.08):
            with m.at(x, y, 0.0):
                m.box(0.025, 0.02, 0.075, DARK_RED)
    # The sack, tied with rope, with a present peeping out.
    with m.at(-0.12, 0, 0.27):
        m.ball(0.14, SACK, scale=(0.95, 0.9, 1.05), sides=m.q(16, 7))
        with m.at(0.03, 0, 0.11):
            m.cyl(0.05, 0.05, SACK, top=0.065, sides=m.q(12, 6))
            with m.at(z=0.01):
                m.cyl(0.056, 0.018, ROPE, sides=m.q(12, 6))
        with m.at(0.06, -0.02, 0.15, turn=20):
            if m.full:
                present(m, 0.08, 0.07, 0.07, "#2f9a48", GOLD)
            else:
                m.box(0.08, 0.07, 0.07, "#2f9a48")
                m.box(0.084, 0.016, 0.074, GOLD)


def reindeer(m):
    """A small reindeer walking toward +X, standing on its origin, with a red nose."""
    for x in (-0.06, 0.06):
        for y in (-0.035, 0.035):
            with m.at(x, y):
                m.box(0.022, 0.022, 0.13, DEER)
    with m.at(0, 0, 0.16):
        m.ball(0.07, DEER, scale=(1.5, 0.8, 0.85), sides=m.q(16, 6))
    m.tube([(0.07, 0, 0.17), (0.12, 0, 0.27)], 0.026, DEER, sides=m.q(8, 4))
    with m.at(0.14, 0, 0.29):
        m.ball(0.042, DEER, scale=(1.4, 0.9, 0.9), sides=m.q(14, 6))
    with m.at(0.2, 0, 0.285):
        m.ball(0.016, RED, sides=m.q(10, 4), material="glow")
    for side in (-1, 1):
        m.tube([(0.12, side * 0.02, 0.32), (0.1, side * 0.05, 0.39), (0.07, side * 0.065, 0.43)], 0.008, ANTLER, sides=m.q(6, 3))
        m.tube([(0.105, side * 0.042, 0.37), (0.14, side * 0.06, 0.41)], 0.007, ANTLER, sides=m.q(6, 3))
    with m.at(-0.1, 0, 0.19):
        m.ball(0.02, WHITE, sides=m.q(10, 4))
