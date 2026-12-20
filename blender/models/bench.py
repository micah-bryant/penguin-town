"""Park bench: warm slats in a slate-purple frame."""

WOOD = "#cf9a5e"
WOOD_DARK = "#b9854b"
FRAME = "#5f5a70"


def build(m):
    with m.at(0, 0.05):
        for side in (-1, 1):
            with m.at(side * 0.4, 0):
                with m.at(y=-0.17):
                    m.box(0.05, 0.05, 0.34, FRAME, bevel=m.q(0.008, 0))
                with m.at(y=0.16):
                    m.box(0.048, 0.048, 0.22, FRAME, bevel=m.q(0.008, 0))
                with m.at(y=0.16, z=0.2, tilt=-10):
                    m.box(0.055, 0.05, 0.4, FRAME, bevel=m.q(0.008, 0))
                    with m.at(z=0.43):
                        m.ball(0.045, FRAME, sides=m.q(20, 6))
                with m.at(y=-0.02, z=0.33):
                    m.box(0.07, 0.4, 0.035, FRAME, bevel=m.q(0.008, 0))
                with m.at(y=0.0, z=0.17):
                    m.box(0.044, 0.31, 0.04, FRAME)
        slats = m.q(7, 5)
        for i in range(slats):
            x = 0.76 * ((i + 0.5) / slats - 0.5)
            color = WOOD if i % 2 else WOOD_DARK
            with m.at(x, -0.02, 0.2):
                m.box(0.76 / slats - 0.012, 0.36, 0.03, color, bevel=m.q(0.006, 0))
            with m.at(x, 0.17, 0.24, tilt=-10):
                m.box(0.76 / slats - 0.012, 0.03, 0.36, color, bevel=m.q(0.006, 0))
        with m.at(0, 0.23, 0.57, tilt=-10):
            m.box(0.82, 0.05, 0.05, FRAME, bevel=m.q(0.01, 0))
        with m.at(0, 0.235, 0.62):
            m.snow(0.72, 0.09, 0.04, drip=0.02, seed=4, detail=0.6)
