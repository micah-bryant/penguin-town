"""The cart by the stadium that sells fish in buns, after the original's: a white grill on two wheels under a red and
purple sunshade."""

import math

from lib import SNOW

BODY, BODY_DARK, TRIM = "#dfe2e8", "#9aa0ac", "#f4f5f8"
SHADE = ("#d2283c", "#7a4aa8")
WOOD, DARK, STEEL = "#8a6248", "#3a3f4c", "#aab2c2"
BUN, FISH = "#dba05a", "#8aa6cc"


def fish_bun(m):
    """Along X: a long bun with a fish looking out at one end and its tail at the other."""
    for y in (-0.024, 0.024):
        with m.at(0, y, 0.022):
            m.ball(0.032, BUN, scale=(2.0, 0.75, 0.9), sides=m.q(16, 5))
    with m.at(0, 0, 0.04, lean=90):
        m.lathe([(0, -0.09), (0.024, -0.02), (0, 0.085)], FISH, sides=m.q(12, 4))
    with m.at(-0.075, -0.006, 0.04):
        m.slab([(0, 0), (-0.035, 0.035), (-0.035, -0.02)], 0.012, FISH, back_face=True)


def wheel(m):
    """Standing up, its flat side to -Y."""
    with m.at(tilt=90), m.at(z=-0.02):
        m.cyl(0.13, 0.04, lambda f: TRIM if abs(f.normal.z) > 0.5 else DARK, sides=m.q(32, 11))
        with m.at(z=0.036):
            m.cyl(0.095, 0.008, BODY_DARK, sides=m.q(32, 8))
            m.cyl(0.03, 0.022, "#f2bf45", sides=m.q(16, 6))


def build(m):
    with m.at(-0.075, -0.08):
        # The half barrel along X, open at the top.
        n = m.q(20, 6)
        half = [(0.2 * math.cos(a), 0.36 + 0.2 * math.sin(a)) for a in (math.pi + math.pi * k / n for k in range(n + 1))]
        m.loft([[(x, y, z) for y, z in half] for x in (-0.36, 0.36)], BODY)
        for x in (-0.24, 0.24):
            m.loft([[(x + e, y * 1.04, 0.36 + (z - 0.36) * 1.04) for y, z in half] for e in (-0.02, 0.02)], TRIM)
        with m.at(z=0.355):
            m.box(0.8, 0.44, 0.03, STEEL)
            with m.at(-0.1, 0, 0.03):
                m.box(0.5, 0.36, 0.008, DARK)
                for y in (-0.105, 0.0, 0.105):
                    with m.at(0.02 * (y > 0), y, 0.008):
                        fish_bun(m)
            with m.at(0.3, -0.13, 0.03):  # sauce bottles
                for x, color in ((-0.03, "#d9503f"), (0.04, "#f2bf45")):
                    with m.at(x):
                        m.lathe([(0.022, 0), (0.022, 0.06), (0, 0.095)], color, sides=m.q(14, 5), open_ends=(True, False))
        for y in (-0.2, 0.2):
            with m.at(-0.16, y, 0.13, turn=0 if y < 0 else 180):
                wheel(m)
        m.tube([(0.26, 0.09, 0.24), (0.26, 0.12, 0)], 0.02, WOOD, sides=m.q(10, 4))
        m.tube([(0.26, -0.09, 0.24), (0.26, -0.12, 0)], 0.02, WOOD, sides=m.q(10, 4))
        m.tube([(0.36, 0.12, 0.33), (0.52, 0.12, 0.4), (0.52, -0.12, 0.4), (0.36, -0.12, 0.33)], 0.018, WOOD, sides=m.q(10, 4))
        # The sunshade, leaning a little.
        with m.at(0.18, 0.1, 0.37, lean=-5, tilt=2):
            m.cyl(0.017, 0.72, WOOD, sides=m.q(12, 5))
            with m.at(z=0.56):

                def panel(face):
                    middle = face.calc_center_median()
                    return SHADE[int((math.atan2(middle.y, middle.x) % math.tau) / (math.tau / 8)) % 2]

                def ring(r, z, dip=0.0):
                    count = 16
                    return [
                        (r * math.cos(a), r * math.sin(a), z - dip * (k % 2)) for k, a in ((k, math.tau * k / count) for k in range(count))
                    ]

                m.loft([ring(0.42, 0.0, -0.035), ring(0.41, 0.05), ring(0.24, 0.15), [(0, 0, 0.2)]], panel, open_ends=(True, False))
                m.loft([ring(0.405, 0.045)[::-1], [(0, 0, 0.185)]][::-1], TRIM, open_ends=(False, True))
                with m.at(z=0.185):
                    m.lathe([(0.12, -0.025), (0.06, 0.02), (0, 0.035)], SNOW, sides=m.q(20, 8), open_ends=(True, False))
