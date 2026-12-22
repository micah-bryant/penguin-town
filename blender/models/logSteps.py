"""Wide, low steps of split logs leading down to the shore, with a rail along each side. Penguins walk over them."""

from lib import SNOW

TREAD = "#c0905a"
TREAD_LIGHT = "#d3a56c"
EDGE = "#8e6540"
POST = "#7a5539"
RAIL = "#a87848"

WIDTH = 1.16
STEPS = ((0.525, 0.045), (0.175, 0.036), (-0.175, 0.027), (-0.525, 0.018))
"""The middle and the top of each tread, the highest at the back."""
RAIL_X = 0.63


def build(m):
    for k, (y, top) in enumerate(STEPS):
        with m.at(0.01 * (-1) ** k, y):
            m.box(WIDTH, 0.33, top, lambda f, light=k % 2 == 0: EDGE if f.normal.z < 0.5 else TREAD_LIGHT if light else TREAD)
            for seam in (-0.055, 0.055):  # the gaps between the split logs of a tread
                with m.at(0, seam, top):
                    m.box(WIDTH - 0.04, 0.012, 0.001, EDGE)
    for side in (-1, 1):
        x = side * RAIL_X
        for y in (-0.62, 0.0, 0.62):
            with m.at(x, y):
                m.cyl(0.042, 0.4, POST, top=0.036, sides=m.q(14, 6))
                with m.at(z=0.4):
                    m.lathe([(0.05, 0), (0.042, 0.03), (0, 0.045)], SNOW, sides=m.q(14, 6))
        for z, r in ((0.32, 0.03), (0.17, 0.022)):
            m.tube([(x, -0.69, z - 0.012), (x, 0.0, z), (x, 0.69, z + 0.012)], r, RAIL, sides=m.q(10, 5))
