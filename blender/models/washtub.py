"""A staved washtub full of suds on a round tin tray, with a washboard leaning in it and a cake of soap on the tray."""

import math

STAVES = ("#c08b58", "#b07b4a", "#cc9a68")
HOOP = "#5d7f8f"
TIN = "#aab7c2"
TIN_DARK = "#8795a3"
WATER = "#8fd0e4"


def build(m):
    m.lathe(
        [(0.29, 0), (0.33, 0.035), (0.305, 0.035), (0.28, 0.016), (0, 0.016)],
        lambda f: TIN if f.normal.z > 0.5 else TIN_DARK,
        sides=m.q(48, 14),
        smooth=False,
    )
    n = m.q(28, 14)

    def ring(r, z):
        return [(r * math.cos(a), r * math.sin(a), z) for a in (math.tau * k / n for k in range(n))]

    def stave(f):
        c = f.calc_center_median()
        return STAVES[round(math.atan2(c.y, c.x) / math.tau * n - 0.5) % n % 3]

    m.loft([ring(0.205, 0.015), ring(0.25, 0.28), ring(0.222, 0.28), ring(0.21, 0.23)], stave, open_ends=(True, True))
    for z, r in ((0.065, 0.2165), (0.2, 0.2395)):
        m.loft([ring(r, z), ring(r + 0.004, z + 0.028)], HOOP, open_ends=(True, True))
    m.loft([ring(0.214, 0.222), ring(0.214, 0.232)], WATER, open_ends=(True, False))
    for x, y, r in ((-0.11, -0.08, 0.08), (0.02, -0.13, 0.065), (-0.13, 0.06, 0.06), (-0.03, -0.02, 0.05), (0.1, -0.09, 0.05)):
        with m.at(x, y, 0.245):
            m.ball(r, lambda f: "#ffffff" if f.normal.z > 0.2 else "#d9ecf7", scale=(1, 1, 0.75), sides=m.q(20, 5))
    with m.at(0.075, 0.09, 0.16, turn=-14, tilt=-16):
        m.box(0.2, 0.025, 0.32, "#d6ab78", bevel=0.005)
        with m.at(y=-0.014, z=0.09):
            for k in range(5):
                with m.at(z=k * 0.034):
                    m.box(0.15, 0.02, 0.018, TIN)
    with m.at(0.2, -0.17, 0.016, turn=40):
        m.box(0.08, 0.05, 0.03, "#f3a7b5", top=(0.85, 0.8), bevel=0.006)
