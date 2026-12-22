"""The commentators' stand: a raised box with steps, a desk with two microphones and a scoring board, horn loudspeakers,
and a blue and white awning under the sign, after the original's."""

from lib import SNOW

PANEL, PANEL_DARK, TRIM = "#a08a78", "#86705f", "#f2f2ee"
BLUE, SHADE, SIGN, RED = "#4a63c8", "#75614f", "#f2b04a", "#b03a2c"
WOOD, WOOD_DARK, STEEL, DARK = "#a88f7c", "#6b5646", "#9aa3b5", "#3a3f52"
WIDE, DEEP, FLOOR = 1.7, 1.0, 0.36
FRONT = -DEEP / 2


def horn(m):
    """A loudspeaker with its mouth to -Y."""
    with m.at(tilt=90):
        m.lathe([(0.03, -0.1), (0.045, 0), (0.12, 0.13), (0.105, 0.13)], "#dfe3ea", sides=m.q(24, 8), open_ends=(False, True))
        m.lathe([(0.106, 0.127), (0.03, 0.135), (0, 0.15)], DARK, sides=m.q(24, 8), open_ends=(True, False))


def microphone(m):
    m.cyl(0.035, 0.015, DARK, sides=m.q(16, 6))
    m.tube([(0, 0, 0.01), (0, 0.02, 0.08), (0, 0.06, 0.13)], 0.008, STEEL, sides=m.q(8, 3))
    with m.at(0, 0.07, 0.14):
        m.ball(0.03, DARK, scale=(1, 1.2, 1), sides=m.q(16, 6))


def build(m):
    with m.at(-0.13, 0.05):
        # The base: panels with a stripe, and a floor to stand on.
        m.box(WIDE, DEEP, FLOOR, lambda f: WOOD if f.normal.z > 0.5 else PANEL)
        for k in range(5):
            with m.at(-WIDE / 2 + WIDE * (k + 0.5) / 5, FRONT - 0.008):
                m.box(0.2, 0.02, FLOOR - 0.08, PANEL_DARK)
        with m.at(z=FLOOR - 0.05):
            m.box(WIDE + 0.05, DEEP + 0.05, 0.045, TRIM)  # a little below the floor, so the two don't flicker
        # The desk along the front.
        with m.at(0, FRONT + 0.12, FLOOR):
            m.box(WIDE - 0.1, 0.2, 0.24, PANEL_DARK)
            with m.at(z=0.24):
                m.box(WIDE - 0.02, 0.3, 0.035, TRIM, bevel=0.01)
            with m.at(z=0.275):
                for x in (-0.42, 0.12):
                    with m.at(x, -0.05, turn=8 if x < 0 else -8):
                        microphone(m)
                with m.at(-0.16, 0, 0.0, tilt=16):  # notes
                    m.box(0.17, 0.12, 0.006, "#ffffff")
                with m.at(0.53, 0.02, turn=-12):  # a board with two scores to flip
                    m.box(0.3, 0.05, 0.17, DARK)
                    for x in (-0.07, 0.07):
                        with m.at(x, -0.028, 0.03):
                            m.box(0.105, 0.012, 0.11, TRIM)
                            with m.at(0, -0.007, 0.055):
                                m.text("3" if x < 0 else "2", 0.075, DARK, depth=0.004, bold=0.01)
        # The back wall, two posts in front, and the awning over them.
        with m.at(0, DEEP / 2 - 0.04, FLOOR):
            m.box(WIDE, 0.06, 1.05, lambda f: PANEL if abs(f.normal.y) > 0.5 else SHADE)
        top = FLOOR + 1.05
        for side in (-1, 1):
            with m.at(side * (WIDE / 2 - 0.045), FRONT + 0.06, FLOOR):
                m.box(0.07, 0.07, 0.84, TRIM)
            with m.at(side * (WIDE / 2 - 0.02), FRONT - 0.03, top + 0.02, turn=side * 28):
                horn(m)
                with m.at(0, 0.02, -0.25):
                    m.box(0.035, 0.035, 0.2, STEEL)
        with m.at(0, DEEP / 2, top):
            m.awning(WIDE + 0.1, DEEP + 0.13, 0.2, (BLUE, TRIM), 9, frill=0.075)
        with m.at(0, DEEP / 2 - 0.05, top - 0.005):
            m.snow(WIDE + 0.08, 0.28, 0.07, drip=0.04, seed=4, detail=1.1)
        with m.at(0, FRONT + 0.3, top - 0.12):
            for x in (-0.5, 0.5):
                with m.at(x):
                    m.box(0.05, 0.05, 0.2, WOOD_DARK)
            with m.at(0, -0.04, 0.27):
                m.slab([(-0.68, -0.15), (0.68, -0.15), (0.78, 0.02), (0.68, 0.16), (-0.68, 0.16), (-0.78, 0.02)], 0.06, RED, back_face=True)
                with m.at(y=-0.006):
                    m.slab([(-0.64, -0.115), (0.64, -0.115), (0.71, 0.02), (0.64, 0.125), (-0.64, 0.125), (-0.71, 0.02)], 0.02, SIGN)
                with m.at(0, -0.01, 0.005):
                    m.text("STADIUM", 0.15, RED, depth=0.012, width=1.12)
                with m.at(0, 0.03, 0.155):
                    m.snow(1.3, 0.1, 0.05, drip=0.025, seed=8, detail=0.8)
        # Steps up to a gap at the right-hand side, with a rail.
        with m.at(WIDE / 2, 0.2):
            for k in range(3):
                h = FLOOR * (3 - k) / 4
                with m.at(0.075 + 0.15 * k):
                    m.box(0.15, 0.4, h, lambda f: WOOD if f.normal.z > 0.5 else WOOD_DARK)
            m.tube([(0.43, -0.22, 0), (0.43, -0.22, 0.34), (0.02, -0.22, 0.34 + FLOOR * 0.8)], 0.02, STEEL, sides=m.q(10, 4))
        with m.at(-WIDE / 2 - 0.02, 0.1):  # a drift against the base
            m.lathe([(0.17, 0), (0.12, 0.07), (0, 0.11)], SNOW, sides=m.q(20, 7))
