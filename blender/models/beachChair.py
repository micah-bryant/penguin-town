"""A folding deck chair: a red cloth slung in a crossed wooden frame."""

WOOD = "#d8a867"
WOOD_DARK = "#b9854b"
CLOTH = "#d63c35"
CLOTH_DARK = "#b32c2b"
TRIM = "#ffe9c9"

HALF = 0.2
CLOTH_LINE = ((-0.27, 0.27), (-0.13, 0.17), (0.03, 0.13), (0.15, 0.23), (0.24, 0.42), (0.31, 0.62))
"""The sling's shape from the side, from its front bar to its top bar: (y, z)."""


def bar(m, a, b, thick, color):
    m.tube([a, b], thick, color, sides=m.q(10, 4))


def build(m):
    with m.at(z=0.019):  # the poles are round, and their middles start at 0
        chair(m)


def chair(m):
    for side in (-1, 1):
        x = side * (HALF + 0.03)
        # The long pole leans back to the top bar; the short one crosses it, up to the front bar.
        bar(m, (x, -0.2, 0.0), (x, 0.32, 0.65), 0.021, WOOD)
        bar(m, (x - side * 0.035, 0.27, 0.0), (x - side * 0.035, -0.28, 0.29), 0.021, WOOD_DARK)
        # A prop behind, down to the ground.
        bar(m, (x, 0.2, 0.5), (x, 0.38, 0.0), 0.016, WOOD_DARK)
    for y, z in ((-0.28, 0.275), (0.32, 0.635), (0.375, 0.03)):
        bar(m, (-HALF - 0.05, y, z), (HALF + 0.05, y, z), 0.019, WOOD)
    # The cloth, thin and seen from both sides, with a pale stripe down each edge.
    for left, right, color in ((-1, -0.72, CLOTH), (-0.72, -0.5, TRIM), (-0.5, 0.5, CLOTH), (0.5, 0.72, TRIM), (0.72, 1, CLOTH)):
        m.sheet([[(left * HALF, y, z + 0.004), (right * HALF, y, z + 0.004)] for y, z in CLOTH_LINE], color, smooth=True)
        m.sheet(
            [[(right * HALF, y + 0.004, z - 0.006), (left * HALF, y + 0.004, z - 0.006)] for y, z in CLOTH_LINE],
            CLOTH_DARK if color == CLOTH else TRIM,
        )
