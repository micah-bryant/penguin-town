"""The gate to the Pet Park at Christmas: a Santa hat on each pet, a wreath on each post, and a garland with big bulbs
along the foot of the board between them."""

from holiday.kit import GREEN, hang_bulbs, light_wreath, santa_hat
from models.petGate import CAP_TOP, PET, POST, REACH, arch


def build(m):
    for side in (-1, 1):
        # On top of its hair and tipped back as its head is, with the bobble on the side away from the way through.
        with m.at(side * POST, -0.03 + 0.01 * PET, CAP_TOP + 0.238 * PET, turn=0 if side > 0 else 180, tilt=-14 * side):
            santa_hat(m, 0.085 * PET, flop=0.8)
        with m.at(side * POST, -0.18, 0.24):
            light_wreath(m, 0.11)
    xs = [REACH * 0.8 * k / m.q(8, 4) for k in range(-m.q(8, 4), m.q(8, 4) + 1)]
    line = [(x, 0.02, arch(x, 0.31)) for x in xs]
    m.tube(line, 0.028, GREEN, sides=m.q(8, 4))
    hang_bulbs(m, [(x, y, z - 0.025) for x, y, z in line], droop=0, spacing=0.15, r=0.022)
