"""An electric guitar, lying across the player's belly with its neck toward the player's left. The origin is its middle."""

RED, DARK, METAL = "#e0241c", "#23232b", "#d3d6dd"


def build(m):
    for s in (-1, 1):  # two long points, like a V lying on its side
        wing = [(0.08, 0), (0.07, s * 0.035), (-0.17, s * 0.17), (-0.25, s * 0.13), (-0.05, 0)]
        m.slab(wing[::s], 0.035, RED, back_face=True)
    with m.at(0.0, -0.006, -0.03):
        m.box(0.05, 0.01, 0.06, DARK)
    with m.at(0.0, -0.008, 0.005, lean=90):
        m.box(0.03, 0.03, 0.25, METAL)
    with m.at(0.25, -0.008, 0.005, lean=90):
        m.box(0.055, 0.032, 0.07, RED)
