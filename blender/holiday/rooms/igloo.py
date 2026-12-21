"""Home at Christmas: a small decorated tree beside the fire with presents under it, stockings hung from the mantel
under a garland of lights, and a wreath on the chimney."""

from holiday.kit import FUR, GOLD, GREEN, RED, bauble_tree, bow, hang_bulbs, looped_present, sag, wreath

# Where rooms/igloo.py puts the fireplace, and its size (furniture.fireplace).
FIRE_X, FIRE_Y, FIRE_W, FIRE_H = -0.55, 1.5, 0.95, 0.75
MANTEL_FRONT = FIRE_Y - 0.03 - 0.22
STOCKINGS = ("#d8262e", "#2f8a45", "#2f6fd6")


def box_stocking(m, color):
    """A stocking hanging from the origin by its white cuff, its toe pointing toward -X."""
    m.box(0.11, 0.05, 0.05, FUR, top=(1, 1))
    with m.at(z=-0.19):
        m.box(0.09, 0.045, 0.2, color)
    with m.at(-0.03, 0, -0.19):
        m.ball(0.055, color, scale=(1.3, 0.45, 0.75), sides=m.q(12, 5))


def build(m):
    # A garland of bulbs along the front of the mantel, and stockings hanging from it, clear of the fire.
    top = FIRE_H
    ends = (FIRE_X - FIRE_W / 2 - 0.06, FIRE_X + FIRE_W / 2 + 0.06)
    y = MANTEL_FRONT - 0.03
    rope = [(ends[0], y, top + 0.02), (FIRE_X, y, top + 0.02), (ends[1], y, top + 0.02)]
    m.tube(sag(rope, 0.07, m.q(8, 3)), 0.03, GREEN, sides=m.q(8, 4))
    hang_bulbs(m, [(ends[0], y, top - 0.01), (FIRE_X, y, top - 0.01), (ends[1], y, top - 0.01)], 0.07, 0.12, 0.02)
    for k, x in enumerate((-0.34, 0, 0.34)):
        with m.at(FIRE_X + x, MANTEL_FRONT - 0.04, top - 0.02):
            box_stocking(m, STOCKINGS[k])

    # A wreath on the chimney, above the trophies.
    with m.at(FIRE_X, FIRE_Y + 0.05, 1.3):
        wreath(m, 0.15, baubles=False)

    # The tree between the fire and the window, with presents.
    with m.at(0.3, 1.62):
        bauble_tree(m, 0.78)
    for x, y, w, h, color, ribbon in (
        (0.08, 1.38, 0.14, 0.1, RED, GOLD),
        (0.5, 1.4, 0.12, 0.13, "#2f8a45", RED),
        (0.32, 1.32, 0.1, 0.07, "#2f7fe6", FUR),
    ):
        with m.at(x, y, turn=x * 60):
            looped_present(m, w, h, color, ribbon)
    # A red bow on the door's arch.
    with m.at(-2.1, 1.21, turn=60), m.at(0, -0.12, 0.8):
        bow(m, 0.18)
