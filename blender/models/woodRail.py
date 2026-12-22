"""A length of the thick timber border round the ski village's clearing, after the original's, to be laid end to end: it
runs from -LONG / 2 to LONG / 2 along X."""

LONG = 1.5
WOOD, WOOD_LIGHT = "#9a6440", "#bd8656"


def build(m):
    half = LONG / 2
    low, high, wide, cut = 0, 0.17, 0.12, 0.025
    profile = [(wide, low), (wide, high - cut), (wide - cut, high), (cut - wide, high), (-wide, high - cut), (-wide, low)]
    m.loft([[(x, y, z) for y, z in profile] for x in (0.002 - half, half - 0.002)], lambda f: WOOD_LIGHT if f.normal.z > 0.3 else WOOD)
    for x in (-0.25, 0.25):  # where one plank ends and the next begins
        with m.at(x, 0, high):
            m.box(0.012, 2 * (wide - cut), 0.004, "#74482b")
