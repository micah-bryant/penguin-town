"""Phone office: giant handsets beside the door, a round phone badge on the roofline, and a lattice mast with a dish on
the roof."""

import math

from lib import GLASS

WALL = "#d9c070"
WALL_DARK = "#b79a4b"
TRIM = "#a85f3c"
SIGN = "#5a4fd0"
PHONE = "#c8dcd8"
PHONE_DARK = "#8fa9a6"
MAST_STEEL = "#6d7686"


def handset(m, length, r):
    """A telephone receiver standing on end, both cups facing the front."""
    m.tube([(0, -0.02, 0.0), (0, 0.06, length * 0.2), (0, 0.06, length * 0.8), (0, -0.02, length)], r * 0.52, PHONE, sides=m.q(16, 6))
    for z in (0, length):
        with m.at(0, 0.03, z, tilt=90):
            m.lathe([(r * 0.8, 0), (r, 0.06), (r, 0.15), (r * 0.8, 0.18), (0, 0.18)], PHONE, sides=m.q(28, 9))
            with m.at(z=0.181):
                m.cyl(r * 0.5, 0.008, PHONE_DARK, sides=m.q(20, 7))


MAST, MAST_HEIGHT = (0.38, 0.5, 2.02), 1.15
"""Where the mast stands on the roof, and how tall it is."""


def mast(m):
    """Three legs leaning together, braced in zigzags, with a dish halfway up that faces the front and the sky."""

    def leg(k, up):
        angle = math.radians(120 * k + 90)
        reach = 0.2 - 0.15 * up
        return (reach * math.cos(angle), reach * math.sin(angle), MAST_HEIGHT * up)

    bays = 4
    for k in range(3):
        m.tube([leg(k, 0), leg(k, 1)], 0.018, MAST_STEEL, sides=m.q(8, 3))
        zigzag = [leg(k + i % 2, i / bays) for i in range(bays + 1)]
        m.tube(zigzag, 0.011, MAST_STEEL, sides=m.q(6, 3))
    with m.at(z=MAST_HEIGHT):
        m.cyl(0.07, 0.03, TRIM, sides=m.q(16, 6))
        m.cyl(0.012, 0.2, MAST_STEEL, sides=m.q(8, 4))
        with m.at(z=0.21):
            m.ball(0.035, "#f0a52e", sides=m.q(16, 6), material="glow")
    with m.at(-0.02, -0.12, MAST_HEIGHT * 0.56, turn=-28, tilt=62):
        dish = [(0.03, -0.02), (0.15, 0.02), (0.24, 0.1), (0.225, 0.1), (0.14, 0.04), (0, 0.015)]
        m.lathe(dish, "#eef1f4", sides=m.q(32, 12))
        m.cyl(0.01, 0.17, MAST_STEEL, sides=m.q(8, 3))
        with m.at(z=0.17):
            m.ball(0.03, SIGN, sides=m.q(16, 6))


def build(m):
    m.flare = 0.035
    w, d, h = 1.46, 1.3, 1.9
    front = -0.45
    with m.at(0, 0.2):
        m.box(w, d, h, WALL)
        m.box(w + 0.06, d + 0.06, 0.12, WALL_DARK)
        with m.at(z=h):
            m.box(w + 0.16, d + 0.16, 0.1, TRIM, bevel=0.015)
        with m.at(z=h + 0.1):
            m.snow(w + 0.06, d + 0.06, 0.12, drip=0.07, seed=3)
        for x in (-0.52, 0.52):
            with m.at(x, -d / 2, 1.5):
                m.window(0.2, 0.3, TRIM, pane=GLASS, bars=(0, 1), border=0.04, sill=TRIM)
        for turn, x, y in ((90, w / 2, 0), (-90, -w / 2, 0), (180, 0, d / 2)):
            with m.at(x, y, turn=turn):
                for shift in (-0.3, 0.3):
                    for z in (0.45, 1.35):
                        with m.at(shift, 0, z):
                            m.window(0.24, 0.34, TRIM, pane=GLASS, bars=(0, 1), border=0.04)
    with m.at(*MAST):
        mast(m)
    with m.at(0, front):
        # Badge with a handset on it.
        with m.at(0, -0.06, 1.72):
            with m.at(tilt=90, z=0):
                m.cyl(0.33, 0.06, "#b9c0c6", sides=m.q(40, 14))
                with m.at(z=0.06):
                    m.cyl(0.27, 0.02, "#565c64", sides=m.q(40, 14))
            n = m.q(12, 5)
            arc = [(0.17 * math.cos(a), 0.17 * math.sin(a)) for a in (math.radians(130 + 100 * k / n) for k in range(n + 1))]
            with m.at(0.07, -0.1, 0.0, lean=-12):
                m.tube([(x, 0, z) for x, z in arc], 0.035, "#ffffff", sides=m.q(12, 5))
                for x, z in (arc[0], arc[-1]):
                    with m.at(x + 0.02, 0.02, z - 0.045):
                        m.box(0.1, 0.05, 0.09, "#ffffff", bevel=0.015)
        # Sign.
        with m.at(0, -0.1, 0.91, lean=1):
            m.box(1.36, 0.13, 0.43, SIGN, bevel=0.015)
            with m.at(y=-0.065, z=0.3):
                m.text("PHONE", 0.15, "#ffffff", depth=0.025, bold=0.035, width=0.8)
            with m.at(y=-0.065, z=0.11):
                m.text("OFFICE", 0.15, "#ffffff", depth=0.025, bold=0.035, width=0.92)
            with m.at(z=0.43):
                m.snow(1.34, 0.17, 0.07, drip=0.03, seed=8)
        # Glass doors.
        with m.at(0, 0, 0.14):
            m.door(0.56, 0.68, "#9aa1a8", "#b3bac0", pane=GLASS, leaves=2, glass=(0.74, 0.8), handle="#c98a5a")
        for i in range(3):
            with m.at(0, -0.12 - i * 0.07):
                m.box(0.84, 0.2, 0.14 - i * 0.045, ("#b0764a", "#9a633c")[i % 2])
        for side in (-1, 1):
            with m.at(side * 0.56, -0.18, 0.14, lean=side * -4):
                handset(m, 0.62, 0.13)
