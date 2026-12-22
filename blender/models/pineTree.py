"""A pine for the banks and the wood: the tall pine's boughs on a short trunk, in the pine tree's own size."""

from lib import SNOW
from models.tallPine import BARK, boughs


def build(m):
    m.cyl(0.07, 0.24, BARK, sides=m.q(16, 5))
    for i, (z, r, h) in enumerate(((0.19, 0.45, 0.46), (0.47, 0.35, 0.42), (0.73, 0.25, 0.42))):
        boughs(m, z, r, h, m.q(9, 8 - i), turn=i * 0.55)
    with m.at(z=1.08):
        m.lathe([(0.065, -0.02), (0.035, 0.07), (0, 0.13)], SNOW, sides=m.q(16, 5))
