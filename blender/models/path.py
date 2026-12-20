"""One tile of trodden path with a few paving stones. It has to look right beside copies of itself."""

BASE = "#cdbfae"
STONE = "#dccfbd"
EDGE = "#a89683"


def build(m):
    m.box(1, 1, 0.05, BASE)
    for x, y, turn in ((-0.22, 0.2, 8), (0.04, 0.12, 8), (0.18, -0.26, -6)):
        with m.at(x, y, 0.04, turn=turn):
            m.box(0.24, 0.12, 0.013, EDGE)
            m.box(0.215, 0.095, 0.017, STONE)
