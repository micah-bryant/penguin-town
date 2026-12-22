"""A table outside the Pizza Parlor, like the Coffee Shop's, with red chairs and a pizza on it."""

import math

from models.cafeTable import TABLE, set_for_two

RED, RED_DARK = "#c23a2e", "#962820"
CRUST, CHEESE, SALAMI, OLIVE = "#d9a04a", "#f2c653", "#a8321f", "#4d5a2c"


def build(m):
    set_for_two(m, RED, RED_DARK)
    with m.at(0, -0.02, TABLE):
        m.cyl(0.04, 0.03, "#a9adb5", sides=m.q(20, 7))
        with m.at(z=0.03):
            m.cyl(0.135, 0.008, "#c9ccd2", sides=m.q(32, 12))
            m.lathe([(0.118, 0.008), (0.122, 0.022), (0.1, 0.026)], CRUST, sides=m.q(32, 12), smooth=False, open_ends=(True, True))
            with m.at(z=0.018):
                m.cyl(0.108, 0.004, CHEESE, sides=m.q(32, 12))
            for k in range(6):
                a, out = k * 2.4, 0.03 + 0.012 * k
                with m.at(out * math.cos(a), out * math.sin(a), 0.022):
                    m.cyl(0.02 if k % 3 else 0.013, 0.006, SALAMI if k % 3 else OLIVE, sides=m.q(14, 5))
