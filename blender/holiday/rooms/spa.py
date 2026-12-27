"""The spa at Christmas. The original had no spa to copy, so it is dressed in the style of its other rooms: lit garland along the ceiling
and the rail of the gym, fir around the salon's round mirrors, a wreath in the window over the bench, a Santa hat on the
punching bag, and a decorated tree with presents among the tiles."""

import math
from random import Random

from furniture import D
from holiday.kit import BULBS, DARK_GREEN, FIR, GOLD, GREEN, RED, bauble, bauble_tree, bow, bulb_at, fir_rope, gift, santa_hat, wreath
from lib import sag
from rooms.spa import MIRRORS, TILED

NEEDLES = GREEN, FIR, "#3b8a42", "#6fb768"


def lit_fir(m, points, droop, r=0.05, start=0, wall=(0, 1, 0)):
    """Fir with needles between `points`, with a colored bulb under every other of its bends."""
    fir_rope(m, points, r, droop, DARK_GREEN, NEEDLES, wall, 0.003)
    for k, (x, y, z) in enumerate(sag(points, droop)[1:-1:2]):
        with m.at(x, y, z - r * 0.9):
            bulb_at(m, 0.018, BULBS[(k + start) % len(BULBS)])


def fir_ring(m, r, thick, count):
    """A ring of fir on a wall that faces -Y, around the origin, its needles all leaning the same way around."""
    luck, needles = Random(5), []
    m.tube(
        [(r * math.cos(a), -thick * 0.5, r * math.sin(a)) for a in (math.tau * k / 40 for k in range(41))],
        thick * 0.55,
        DARK_GREEN,
        sides=6,
    )
    for k in range(count):
        a, b = math.tau * k / count, math.radians(luck.uniform(-100, 100))  # b goes from its inner to its outer edge
        far, long = r + thick * 0.5 * math.sin(b), thick * luck.uniform(0.9, 1.3)
        out, turn = math.sin(b) * long * 0.75, long * 0.75 / r
        foot, tip = -thick * (0.5 + 0.55 * math.cos(b)), -thick * (0.55 + 0.85 * math.cos(b))
        half = thick * 0.13
        needles.append(
            (
                [
                    ((far - half) * math.cos(a), foot, (far - half) * math.sin(a)),
                    ((far + half) * math.cos(a), foot, (far + half) * math.sin(a)),
                    ((far + out) * math.cos(a + turn), tip, (far + out) * math.sin(a + turn)),
                ],
                NEEDLES[k % len(NEEDLES)],
            )
        )
    m.flakes(needles)


def build(m):
    # Along the cream edge of the ceiling, on both sides of the green niche, and on down both side walls.
    y, z = D / 2 - 0.1, 1.79
    lit_fir(m, [(x, y, z) for x in (-2.3, -1.75, -1.2, -0.66)], 0.05)
    lit_fir(m, [(x, y, z) for x in (0.56, 1.14, 1.72, 2.3)], 0.05, start=2)
    for s in (-1, 1):
        lit_fir(m, [(s * 3.09, y, z) for y in (1.2, 0.54, -0.12, -0.78, -1.44, -2.1)], 0.05, start=s, wall=(s, 0, 0))

    # Around the gym's rail.
    lit_fir(m, [(-3.1 + 0.575 * k, -0.385, 0.345) for k in range(5)], 0.07, 0.042, start=1)
    with m.at(0.63, -2.18, 0.17):
        wreath(m, 0.08)

    # Fir around the two round mirrors of the salon, with a bow on top.
    for x in MIRRORS:
        with m.at(x, D / 2 - 0.03, 0.98):
            fir_ring(m, 0.288, 0.045, 260)
            for k in range(12):
                a = math.tau * (k + 0.5) / 12
                with m.at(0.295 * math.cos(a), -0.035, 0.295 * math.sin(a)):
                    if k % 2:
                        bulb_at(m, 0.018, BULBS[k // 2 % len(BULBS)])
                    else:
                        bauble(m, 0.022, (RED, GOLD)[k // 2 % 2], smooth=False)
            with m.at(0.0, -0.045, -0.3):
                bow(m, 0.17)

    with m.at(-0.05, D / 2 - 0.02, 1.1):  # against the lath across the window
        fir_ring(m, 0.15, 0.07, 200)
        with m.at(0, -0.1, -0.16):
            bow(m, 0.14)
    with m.at(-2.93, -0.98, 0.79, tilt=-6, lean=8):
        santa_hat(m, 0.23)

    with m.at(2.9, 0.44, TILED):
        bauble_tree(m, 0.8)
    for x, y, w, h, color, ribbon in ((2.62, 0.3, 0.13, 0.1, RED, GOLD), (2.63, 0.52, 0.12, 0.13, "#2f7fe6", RED)):
        with m.at(x, y, TILED, turn=x * 50):
            gift(m, w, w, h, color, ribbon)
