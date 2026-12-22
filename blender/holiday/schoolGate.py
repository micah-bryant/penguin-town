"""The school's gate at Christmas: a rope of fir with bulbs along the arch, a bow under the sign, and a bow on each
pillar."""

from holiday.kit import DARK_GREEN, GREEN, hang_bulbs, light_bow
from models.schoolGate import PILLAR, arc


def build(m):
    path = [(x, -0.03, z) for x, _, z in arc(0.47, 0.5, m.q(28, 12))]
    m.tube(path, 0.032, lambda f: GREEN if f.normal.z > -0.2 else DARK_GREEN, sides=m.q(8, 3))
    left, right = path[: len(path) // 3 + 1], path[-(len(path) // 3) - 1 :]
    for start, part in enumerate((left, right)):  # clear of the sign in the middle
        hang_bulbs(m, [(x, -0.07, z + 0.02) for x, _, z in part], droop=0, spacing=0.15, r=0.02, start=start * 3)
    with m.at(0, -0.07, 1.03):
        light_bow(m, 0.2)
    for side in (-1, 1):
        with m.at(side * PILLAR, -0.17, 0.5):
            light_bow(m, 0.2)
