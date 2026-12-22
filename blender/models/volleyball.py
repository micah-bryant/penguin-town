"""The volleyball net of the school's yard, after the original's: two blue posts, a yellow band along the top, and a
white ball lying in front of it."""

POST = "#4566c4"
BAND = "#8fb0f0"
FOOT = "#e9eef6"
NET = "#7d8798"
TAPE = "#f0b53a"
HALF = 0.85
LOW, HIGH = 0.4, 0.76


def build(m):
    for side in (-1, 1):
        with m.at(side * HALF):
            m.lathe([(0.15, 0), (0.15, 0.03), (0.06, 0.065)], FOOT, sides=m.q(32, 9), smooth=False, open_ends=(True, False))
            m.cyl(0.032, 0.8, POST, sides=m.q(20, 6), smooth=True)
            for z in (0.24, 0.32):
                with m.at(z=z):
                    m.cyl(0.036, 0.04, BAND, sides=m.q(20, 6), smooth=True)
            with m.at(z=0.8):
                m.snow(0.11, 0.11, 0.045, drip=0.015, seed=side + 3, corner=0.5, detail=0.5)
    wide = 2 * HALF
    for z, h, color in ((HIGH - 0.05, 0.05, TAPE), (LOW, 0.02, NET)):
        with m.at(z=z):
            m.box(wide, 0.016, h, color)
    cords = m.q(22, 11)
    for k in range(1, cords):
        with m.at(-HALF + wide * k / cords, 0, LOW):
            m.box(0.01, 0.006, HIGH - LOW - 0.03, NET)
    rows = m.q(4, 2)
    for k in range(1, rows + 1):
        with m.at(z=LOW + 0.02 + (HIGH - LOW - 0.06) * k / (rows + 1)):
            m.box(wide, 0.006, 0.01, NET)
    with m.at(0.36, -0.34, 0.1, tilt=25, turn=20):
        m.ball(0.1, lambda f: ("#f4f4f0", "#e2e4e6")[int((f.calc_center_median().x + 0.1) / 0.05) % 2], sides=m.q(36, 9))
