"""The penguin at Christmas: everyone wears the original's Santa Hat, and the parts for Santa himself, who also has
its Santa Suit, Santa Beard and Santa's Present Bag, are limbs that the game draws only for him.

The suit's parts are named "santa", "santaLeftFlipper" and "santaRightFlipper": they move with the body and the
flippers of the same names in blender/models/penguin.py.
"""

import math

from holiday.kit import FUR, FUR_SHADE, GOLD, RED, present, santa_hat
from lib import curve
from models.penguin import BODY_SHAPE, HEIGHT, SQUASH, radius_at

COAT = "#c41f26"
BELT = "#151515"
SACK = "#b31b24"
ROPE = "#d9a12a"


def build(m):
    with m.at(scale=HEIGHT):
        # The hat sits low over the head, its fur band just above the eyes, tipped back a little.
        with m.at(0, 0.02, 0.83, tilt=-8):
            santa_hat(m, radius_at(BODY_SHAPE, 0.83) * 1.08)
        with m.limb("santa", 0, 0, 0):
            suit(m)
            beard(m)
            sack(m)
        for side in (-1, 1):
            name = "santaRightFlipper" if side < 0 else "santaLeftFlipper"
            with m.limb(name, side * 0.15, 0, 0.74):
                mitten(m, side)


def suit(m):
    """The coat over the body, from just above the feet to the shoulders, with fur down the front and along the hem,
    and a black belt with a gold buckle."""
    shape = [(r, z) for r, z, _ in curve([(r, z, 0) for r, z in BODY_SHAPE], m.q(32, 7)) if 0.1 <= z <= 0.62]
    grow = m.q(0.012, 0.03)
    m.lathe([(0, 0.1), *((r + grow, z) for r, z in shape), (0, shape[-1][1])], COAT, sides=m.q(48, 12), squash=SQUASH)
    # Fur along the hem and the collar, and down the middle of the front.
    for z, extra in ((0.13, 0.04), (0.6, 0.03)):
        r = radius_at(BODY_SHAPE, z) + grow + extra * 0.5
        with m.at(z=z - extra * 0.6), m.at(scale=1):
            m.lathe(
                [(0, 0), (r * 0.97, 0), (r, extra * 0.5), (r * 0.97, extra * 1.2), (0, extra * 1.2)], FUR, sides=m.q(40, 10), squash=SQUASH
            )
    for z0, z1 in ((0.15, 0.6),):
        points = []
        for k in range(m.q(10, 3)):
            z = z0 + (z1 - z0) * k / (m.q(10, 3) - 1)
            points.append((0, -(radius_at(BODY_SHAPE, z) + grow) * SQUASH - 0.012, z))
        m.tube(points, 0.05, FUR, sides=m.q(10, 5))
    # The belt, its buckle at the front.
    z = 0.33
    r = radius_at(BODY_SHAPE, z) + grow + 0.008
    with m.at(z=z - 0.035):
        m.lathe([(r, 0), (r, 0.07)], BELT, sides=m.q(48, 12), squash=SQUASH, smooth=False)
    with m.at(0, -r * SQUASH - 0.012, z - 0.05):
        m.box(0.13, 0.025, 0.1, GOLD)
        with m.at(y=-0.006, z=0.025):
            m.box(0.075, 0.025, 0.05, BELT)


def beard(m):
    """A big white beard under the beak, in soft rounded tufts."""
    front = -radius_at(BODY_SHAPE, 0.62) * SQUASH
    tufts = ((0, 0.585, 0.1), (-0.08, 0.6, 0.075), (0.08, 0.6, 0.075), (-0.045, 0.53, 0.08), (0.045, 0.53, 0.08), (0, 0.49, 0.075))
    for x, z, r in tufts:
        with m.at(x, front - 0.03, z):
            m.ball(r, FUR, scale=(1, 0.6, 0.9), sides=m.q(16, 5))
    # A moustache across the bottom of the beak.
    for side in (-1, 1):
        with m.at(side * 0.06, front - 0.1, 0.625, lean=side * -15):
            m.ball(0.06, FUR_SHADE, scale=(1.3, 0.6, 0.6), sides=m.q(14, 5))


def sack(m):
    """Santa's Present Bag: a red sack slung over the left shoulder, tied with gold rope, presents peeping out."""
    back = radius_at(BODY_SHAPE, 0.6) * SQUASH
    with m.at(0.14, back + 0.06, 0.5, lean=-24, tilt=-12), m.at(scale=0.62):
        m.lathe([(0, 0), (0.14, 0.02), (0.22, 0.14), (0.23, 0.3), (0.17, 0.44), (0.12, 0.5), (0, 0.5)], SACK, sides=m.q(28, 7))
        with m.at(z=0.47):
            m.ring(0.11, 0.024, ROPE)
            present(m, 0.12, 0.1, 0.1, "#2f9a48", GOLD)
            with m.at(0.06, 0.04, 0.02, turn=30):
                present(m, 0.1, 0.09, 0.09, "#f0892a", RED)


def mitten(m, side):
    """A red sleeve over the flipper, the same shape a little larger, with a fur cuff and a red mitten at the end."""
    path = curve([(0.12, 0, 0.77), (0.3, -0.01, 0.66), (0.43, -0.03, 0.5), (0.51, -0.05, 0.33)], m.q(16, 5))
    widths = curve([(0.08, 0.07, 0), (0.135, 0.06, 0), (0.12, 0.045, 0), (0.012, 0.01, 0)], len(path))
    count = m.q(20, 6)
    grow = m.q(1.1, 1.25)
    rings = []
    for (x, y, z), (wide, thick, _) in zip(path, widths):
        ring = []
        for k in range(count):
            a = 2 * math.pi * k / count
            ring.append(
                (side * (x + thick * grow * math.cos(a) * 0.8), y + wide * grow * math.sin(a), z + thick * grow * math.cos(a) * 0.6)
            )
        rings.append(ring if side < 0 else ring[::-1])
    m.loft(rings, COAT, smooth=True)
    with m.at(side * 0.45, -0.035, 0.47, lean=side * -50):
        m.ring(0.07, 0.028, FUR)
