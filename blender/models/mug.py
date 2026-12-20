"""A mug of something warm."""


def build(m):
    sides = m.q(24, 10)
    m.lathe([(0.032, 0), (0.042, 0.07), (0.036, 0.07), (0, 0.058)], "#f4efe6", sides=sides)
    with m.at(z=0.06):
        m.cyl(0.036, 0.004, "#6b3f22", sides=sides)
    m.tube([(0.04, 0, 0.055), (0.066, 0, 0.045), (0.062, 0, 0.022), (0.037, 0, 0.018)], 0.007, "#f4efe6", sides=m.q(8, 4))
