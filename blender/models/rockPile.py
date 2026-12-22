"""A few smaller rocks leaning together, the tallest at the back with snow on it."""

from models.boulder import rock


def build(m):
    with m.at(-0.08, 0.14, turn=20):
        rock(m, 0.56, 0.5, 0.46, seed=3)
    with m.at(0.29, 0.02, turn=-35):
        rock(m, 0.42, 0.4, 0.29, seed=8)
    with m.at(-0.3, -0.13, turn=70):
        rock(m, 0.38, 0.34, 0.23, seed=21)
    with m.at(0.06, -0.22, turn=10):
        rock(m, 0.24, 0.22, 0.13, seed=14, snow=False, sides=6)
