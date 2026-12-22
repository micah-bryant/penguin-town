"""A skateboard with turned-up ends, as in the heap of them at the Skate Park. It stands on its wheels, along -Y."""

DECK, STRIPE, WHEEL, TRUCK = "#e040c0", "#3fd0ee", "#f6f2e6", "#6a7080"
THICK = 0.014
# From one end to the other: how far along, how wide, and how high the underside is.
SHAPE = (
    (-0.235, 0.05, 0.075),
    (-0.215, 0.1, 0.063),
    (-0.165, 0.14, 0.043),
    (-0.13, 0.145, 0.041),
    (0.13, 0.145, 0.041),
    (0.165, 0.14, 0.043),
    (0.215, 0.1, 0.063),
    (0.235, 0.05, 0.075),
)


def build(m):
    rings = [[(-w / 2, y, z), (-w / 2, y, z + THICK), (w / 2, y, z + THICK), (w / 2, y, z)] for y, w, z in SHAPE]
    m.loft(rings, DECK)
    m.sheet([[(x * w, y, z + THICK + 0.002) for x in (-0.14, 0.14)] for y, w, z in SHAPE], STRIPE)
    for y in (-0.125, 0.125):
        with m.at(0, y, 0.024):
            m.box(0.05, 0.03, 0.02, TRUCK)
            for x in (-0.045, 0.045):
                with m.at(x - 0.014, 0, 0.0, lean=90):
                    m.cyl(0.024, 0.028, WHEEL, sides=6)
