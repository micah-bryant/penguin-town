"""A wooden gate in the snow beside the Dojo's courtyard, tall enough to walk under: two leaning red posts on stone
feet, and a curved roof beam under snow."""

RED = "#b5302c"
RED_DARK = "#8e2422"
SLATE = "#4c4e58"
STONE = "#a8b0bc"
HALF = 0.62


def beam(m, wide, tall, deep, rise, color, z, count):
    """A beam whose ends curve up by `rise` and are cut at a slant."""
    rings = []
    for k in range(count + 1):
        t = 2 * k / count - 1
        x, up = t * wide / 2, z + rise * abs(t) ** 2.4
        out = t * tall * 0.35
        rings.append([(x, -deep / 2, up), (x, deep / 2, up), (x + out, deep / 2, up + tall), (x + out, -deep / 2, up + tall)])
    m.loft(rings, color)


def build(m):
    for side in (-1, 1):
        with m.at(side * HALF):
            m.lathe([(0.14, 0), (0.13, 0.1), (0.1, 0.13)], STONE, sides=m.q(32, 8), smooth=False)
            with m.at(z=0.11, lean=side * -3):
                m.cyl(0.075, 0.12, SLATE, sides=m.q(28, 8), smooth=True)
                m.cyl(0.066, 1.34, RED, top=0.056, sides=m.q(28, 8), smooth=True)
    count = m.q(28, 8)
    with m.at(z=1.12):
        m.box(1.5, 0.075, 0.1, RED, bevel=0.008)
    for side in (-1, 1):  # wedges where the posts pass through
        with m.at(side * 0.69, 0, 1.2):
            m.box(0.05, 0.1, 0.04, RED_DARK)
    with m.at(z=1.2):
        m.box(0.09, 0.05, 0.26, RED_DARK)
    beam(m, 1.7, 0.09, 0.13, 0.06, RED, 1.42, count)
    beam(m, 1.84, 0.055, 0.2, 0.065, RED_DARK, 1.51, count)
    # Snow along the roof beam, following its curve.
    rows = []
    for k in range(count + 1):
        t = 2 * k / count - 1
        x, z = t * 0.93, 1.563 + 0.065 * abs(t) ** 2.4
        h = 0.055 * (1 - abs(t) ** 6) + 0.004 + 0.008 * (k % 2)
        rows.append([(x, -0.105, z - 0.016 * (k % 3)), (x, 0.105, z - 0.016 * ((k + 1) % 3)), (x, 0.05, z + h), (x, -0.05, z + h)])
    m.loft(rows, lambda f: "#f6faff" if f.normal.z > 0.3 else "#cfdcf2", smooth=True)
