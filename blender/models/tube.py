"""A red ring to slide down the hill on."""


def build(m):
    m.ring(0.15, 0.055, "#d8323a")
    for s in (-1, 1):
        with m.at(s * 0.15, 0, 0.1):
            m.box(0.03, 0.09, 0.03, "#c9ced6")
