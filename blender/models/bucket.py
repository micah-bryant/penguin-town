"""A green bucket of sand with a spade stuck in it, and a starfish and two shells beside it."""

import math

GREEN = "#3fae62"
GREEN_DARK = "#2d8a4c"
SAND = "#ead9ae"
SPADE = "#f2b632"
STAR = "#f08a55"
STAR_LIGHT = "#f9b085"
SHELL = "#f7e3dc"
SHELL_PINK = "#eab0a8"


def starfish(m, r):
    """Five blunt arms lying flat."""
    edge = [
        (r * (1 if k % 2 == 0 else 0.42) * math.cos(a), r * (1 if k % 2 == 0 else 0.42) * math.sin(a))
        for k, a in ((k, math.tau * k / 10) for k in range(10))
    ]
    m.loft(
        [[(x, y, 0) for x, y in edge], [(0, 0, 0.018)]],
        lambda f: STAR_LIGHT if f.normal.x + f.normal.y < 0 else STAR,
        open_ends=(True, False),
    )


def shell(m, r):
    """A ribbed fan, lying flat."""
    n = m.q(12, 6)
    edge = [(r * math.cos(a), r * math.sin(a), 0) for a in (math.radians(-20 + 220 * k / n) for k in range(n + 1))]
    for k in range(n):
        m.loft([[(0, -r * 0.6, 0), edge[k], edge[k + 1]], [(0, r * 0.15, 0.018)]], SHELL if k % 2 else SHELL_PINK, open_ends=(True, False))


def build(m):
    n = m.q(28, 10)
    with m.at(0.02, 0.05):
        m.lathe([(0.075, 0), (0.105, 0.17)], GREEN, sides=n, open_ends=(True, True))
        m.lathe(
            [(0.105, 0.155), (0.116, 0.16), (0.116, 0.185), (0.098, 0.185), (0.095, 0.165)], GREEN_DARK, sides=n, open_ends=(True, True)
        )
        with m.at(z=0.16):
            m.cyl(0.098, 0.012, SAND, top=0.05, sides=n)
        # The handle has fallen to the front.
        arc = [
            (0.115 * math.cos(a), -0.105 * math.sin(a) - 0.01, 0.17 - 0.06 * math.sin(a))
            for a in (math.pi * k / m.q(12, 6) for k in range(m.q(13, 7)))
        ]
        m.tube(arc, 0.008, "#f3f5f7", sides=m.q(8, 3))
        with m.at(0.025, 0.025, 0.12, lean=16, tilt=-8):
            m.cyl(0.012, 0.2, SPADE, sides=m.q(12, 5))
            with m.at(z=0.2):
                m.box(0.085, 0.024, 0.024, SPADE, bevel=0.006)
    with m.at(-0.19, -0.09, turn=12):
        starfish(m, 0.1)
    with m.at(0.19, -0.1, turn=-25):
        shell(m, 0.058)
    with m.at(0.07, -0.19, turn=35):
        shell(m, 0.042)
