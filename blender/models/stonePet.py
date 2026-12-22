"""One of the two pets carved in stone at the dojo's steps, after the original's: a big round head with tufts of fur, asleep,
on a square pedestal that widens to its foot."""

import math

STONE, STONE_LIGHT, STONE_DARK, CARVED = "#8f9096", "#a9aab0", "#707178", "#45464d"


def shade(f):
    return STONE_LIGHT if f.normal.z > 0.5 else STONE if f.normal.z > -0.25 else STONE_DARK


def build(m):
    m.box(
        0.92,
        0.72,
        0.4,
        lambda f: STONE_LIGHT if f.normal.z > 0.5 else STONE if f.normal.y < -0.5 else STONE_DARK,
        bevel=0.03,
        top=(0.86, 0.86),
    )
    with m.at(0, 0.02, 0.66):
        m.ball(0.31, shade, scale=(1, 0.92, 0.9), sides=m.q(40, 12))
        for side in (-1, 0, 1):  # tufts on top, and one leaning out at each side
            with m.at(side * 0.1, 0, 0.22, lean=side * 28):
                m.cyl(0.085, 0.2, STONE, top=0.012, sides=m.q(14, 5))
        for side in (-1, 1):
            with m.at(side * 0.22, 0.02, 0.13, lean=side * 62):
                m.cyl(0.08, 0.18, STONE, top=0.012, sides=m.q(14, 5))
            # A closed eye: a line that droops toward the outside.
            lid = [(side * (0.045 + 0.028 * k), -0.274 + 0.006 * k * k, 0.045 - 0.007 * k) for k in range(5)]
            m.tube(lid, 0.012, CARVED, sides=m.q(8, 3))
        mouth = [(0.05 * math.sin(a), -0.288, -0.07 - 0.008 * math.cos(a)) for a in (-1.4, 0, 1.4)]
        m.tube(mouth, 0.009, CARVED, sides=m.q(8, 3))
