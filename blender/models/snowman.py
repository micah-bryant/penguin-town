"""Three snowballs with a scarf, a carrot nose and stick arms."""

import math

SNOW = "#f6faff"
COAL = "#26282e"


def build(m):
    sides = m.q(40, 7)
    for z, r in ((0.25, 0.28), (0.58, 0.2), (0.86, 0.145)):
        with m.at(z=z):
            m.ball(r, SNOW, scale=(1, 1, 0.92), sides=sides)
    # Scarf with a hanging end.
    with m.at(z=0.715):
        m.lathe([(0.13, 0), (0.155, 0.015), (0.155, 0.055), (0.125, 0.075)], "#c8322b", sides=m.q(32, 9))
    with m.at(0.07, -0.2, 0.56, lean=8):
        m.box(0.075, 0.03, 0.19, "#b02a24", bevel=m.q(0.008, 0))
    for side in (-1, 1):
        with m.at(side * 0.05, -0.132, 0.9):
            m.ball(0.02, COAL, sides=m.q(16, 5))
        m.tube([(side * 0.17, 0, 0.62), (side * 0.32, -0.02, 0.74), (side * 0.42, -0.02, 0.78)], 0.016, "#6b4a32", sides=m.q(10, 4))
        m.tube([(side * 0.33, -0.02, 0.745), (side * 0.36, -0.02, 0.84)], 0.011, "#6b4a32", sides=m.q(10, 4))
    with m.at(0, -0.13, 0.855, tilt=90):
        m.cyl(0.026, 0.15, "#ee8d12", top=0.004, sides=m.q(16, 5))
    for z in (0.52, 0.62):
        with m.at(0, -0.2 * math.cos((z - 0.58) * 4) - 0.002, z):
            m.ball(0.022, COAL, sides=m.q(16, 5))
    with m.at(z=0.965):
        m.cyl(0.15, 0.02, COAL, sides=m.q(32, 9))
        with m.at(z=0.02):
            m.cyl(0.095, 0.14, COAL, top=0.105, sides=m.q(32, 9))
            m.cyl(0.1, 0.035, "#c8322b", sides=m.q(32, 9))
