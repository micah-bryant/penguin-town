"""The green blanket in the school's yard, after the original's: a thick blue book and a mug on it, and a guitar in its
black case lying alongside."""

import math

from lib import loop

GREEN, GREEN_LIGHT = "#5f9438", "#8dbb55"
CASE = "#3a3640"
CASE_DARK = "#26232b"
BRASS = "#8c8f98"
MUG = "#e4e6ea"


def build(m):
    with m.at(-0.14, 0, turn=6):
        blanket(m)
        with m.at(-0.2, -0.12, 0.018, turn=24):
            book(m)
        with m.at(0.24, 0.16, 0.018, turn=-35):
            mug(m)
    with m.at(0.63, 0.02, 0, turn=-9):
        case(m)


def blanket(m):
    """Flat on the snow, its edges a little askew, with a lighter wave down each side."""
    m.loft([[(-0.5, -0.4, z), (0.46, -0.42, z), (0.44, 0.38, z), (-0.45, 0.4, z)] for z in (0, 0.012)], GREEN)
    count = m.q(24, 9)
    for middle, phase in ((-0.24, 0), (0.2, 1.4)):
        rows = []
        for k in range(count + 1):
            y = -0.4 + 0.78 * k / count
            x = middle + 0.055 * math.sin(k / count * math.tau * 1.1 + phase)
            rows.append([(x - 0.085, y, 0.0135), (x + 0.085, y, 0.0135)])
        m.sheet(rows, GREEN_LIGHT)


def book(m):
    """Closed, with a blue cover."""
    m.box(0.25, 0.19, 0.012, "#2f5f9e")
    with m.at(0.006, 0, 0.012):
        m.box(0.235, 0.175, 0.045, "#e8e4da")
    with m.at(z=0.057):
        m.box(0.25, 0.19, 0.012, "#3a70b5")


def mug(m):
    m.lathe(
        [(0.045, 0), (0.052, 0.1), (0.042, 0.1), (0.042, 0.082), (0, 0.082)],
        lambda f: "#6b4026" if f.normal.z > 0.9 and f.calc_center_median().z < 0.09 else MUG,
        sides=m.q(28, 9),
        smooth=False,
    )
    m.tube([(0.048, 0, 0.082), (0.085, 0, 0.075), (0.085, 0, 0.035), (0.048, 0, 0.025)], 0.011, MUG, sides=m.q(10, 4))


def case(m):
    """A guitar case on its back, its neck away from us."""
    half = [(0, -0.42), (0.13, -0.4), (0.17, -0.27), (0.115, -0.14), (0.135, -0.03), (0.06, 0.07), (0.05, 0.32), (0.07, 0.42), (0, 0.45)]
    outline = loop([*half, *[(-x, y) for x, y in half[1:-1][::-1]]], m.q(80, 22))

    def ring(grow, z):
        return [(x * grow, y * (1 - (1 - grow) * 0.4), z) for x, y in outline]

    m.loft([ring(1, 0), ring(1, 0.06)], CASE_DARK, open_ends=(True, True))
    m.loft([ring(1.03, 0.055), ring(1.03, 0.07)], BRASS, open_ends=(True, False))
    m.loft([ring(1, 0.07), ring(1, 0.1), ring(0.86, 0.125)], CASE, open_ends=(True, False))
    for y in (-0.3, -0.06):
        x = 0.172 if y < -0.2 else 0.136
        for side in (-1, 1):
            with m.at(side * x, y, 0.045):
                m.box(0.022, 0.05, 0.045, BRASS)
    m.tube([(-0.12, -0.2, 0.05), (-0.18, -0.19, 0.05), (-0.18, -0.12, 0.05), (-0.115, -0.11, 0.05)], 0.012, CASE_DARK, sides=m.q(8, 4))
    with m.at(-0.02, -0.24, 0.126, turn=30):  # a patch stuck on the lid
        m.box(0.09, 0.07, 0.004, "#4f86c9")
