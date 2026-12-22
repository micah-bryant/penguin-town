"""The way into the ski village, after the original's: two log posts and a beam lashed with rope, a little maroon roof over
them, and a carved reindeer's head on its ridge. Penguins walk through between the posts."""

from lib import curve

WOOD, WOOD_DARK, WOOD_LIGHT, ROPE = "#94603a", "#74482b", "#b98350", "#d8c06a"
ROOF, ROOF_DARK = "#8e2f3c", "#6f2430"
DEER, DEER_LIGHT, ANTLER, DARK = "#a9713f", "#c99660", "#8a5a34", "#2c2523"
POST = 0.6
"""How far out the posts stand. They are 0.16 thick, so 1.04 is clear between them."""


def reindeer(m):
    """A smiling head facing -Y, with antlers."""
    with m.at(z=0.16):
        m.ball(0.15, lambda f: DEER_LIGHT if f.normal.z > 0.5 else DEER, scale=(1, 0.8, 1.05), sides=m.q(28, 8))
        with m.at(0, -0.11, -0.05):
            m.ball(0.09, DEER_LIGHT, scale=(1.15, 0.8, 0.8), sides=m.q(24, 7))
            with m.at(0, -0.07, 0.025):
                m.ball(0.032, DARK, scale=(1.2, 0.7, 0.8), sides=m.q(16, 5))
        for side in (-1, 1):
            with m.at(side * 0.055, -0.115, 0.045):
                m.ball(0.022, DARK, scale=(0.8, 0.5, 1.2), sides=m.q(12, 5))
            with m.at(side * 0.15, 0.01, 0.05, lean=side * 75):
                m.cyl(0.04, 0.11, DEER, top=0.012, sides=m.q(12, 4))
            beam = [(side * x, 0, z) for x, z in ((0.05, 0.12), (0.12, 0.2), (0.17, 0.3), (0.15, 0.4))]
            m.tube(curve(beam, m.q(14, 5)), 0.022, ANTLER, sides=m.q(10, 4))
            for x, z, out, up in ((0.13, 0.22, 0.12, 0.07), (0.17, 0.3, 0.1, 0.1), (0.08, 0.16, -0.05, 0.12)):
                m.tube([(side * x, 0, z), (side * (x + out), 0, z + up)], 0.016, ANTLER, sides=m.q(8, 3))


def build(m):
    for side in (-1, 1):
        with m.at(side * POST):
            m.cyl(0.08, 1.06, lambda f: WOOD_LIGHT if f.normal.z > 0.5 else WOOD, sides=m.q(28, 8))
            with m.at(z=0.93):
                m.cyl(0.098, 0.07, ROPE, sides=m.q(28, 8))
        m.tube([(side * 0.57, 0, 0.8), (side * 0.36, 0, 1.0)], 0.035, WOOD_DARK, sides=m.q(12, 5))
        # A slope of the roof, and the rafter in the open gable under it.
        with m.at(side * 0.44, 0, 1.22, lean=side * 24):
            m.box(1.0, 0.42, 0.05, lambda f: ROOF if f.normal.z > 0.3 else ROOF_DARK)
            for k in range(4):
                with m.at(-0.36 + 0.24 * k, 0, 0.05):
                    m.box(0.03, 0.43, 0.012, ROOF_DARK)
        m.tube([(side * 0.05, 0, 1.38), (side * 0.7, 0, 1.08)], 0.035, WOOD_DARK, sides=m.q(12, 5))
    m.tube([(-0.82, 0, 1.03), (0.82, 0, 1.03)], 0.065, lambda f: WOOD_LIGHT if abs(f.normal.x) > 0.8 else WOOD, sides=m.q(24, 7))
    with m.at(z=1.0):
        m.box(0.07, 0.07, 0.4, WOOD_DARK)
    with m.at(z=1.41):
        reindeer(m)
