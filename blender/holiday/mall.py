"""The mall at Christmas, dressed in the style of the original's Christmas Party of 2008: a wreath round the
emblem over the arch, strings of big bulbs up that gable, round the green eaves and round the edge of the upper roof, and garland
swagged across the brick wings."""

from holiday.kit import garland, light_string, wreath
from models.mall import EMBLEM

# From blender/models/mall.py: the hall's depth, its green cap and the upper hall's roof band, and the gable over
# the arch.
DEPTH = 2.3
FRONT = -DEPTH / 2
CAP_W, CAP_D, CAP_Z = 3.22, DEPTH + 0.12, 1.2
UPPER_Y, UPPER_W, UPPER_D, UPPER_Z = 0.2, 2.44, 1.64, 1.9
GABLE_Y = FRONT - 0.1 - 0.05
GABLE_FOOT, GABLE_TOP = (1.16, 0.84), 1.84
SPACING = 0.13


def build(m):
    with m.at(0, 0.12):
        # Up the outer edges of the gable over the arch, stopping short of the wreath.
        foot_x, foot_z = GABLE_FOOT
        for side, start in ((-1, 0), (1, 4)):
            t = 0.62
            top = (side * foot_x * (1 - t), GABLE_Y - 0.03, foot_z + (GABLE_TOP - foot_z) * t + 0.03)
            light_string(m, [(side * foot_x, GABLE_Y - 0.03, foot_z + 0.03), top], droop=0.02, spacing=SPACING, start=start)
        # The wreath, round the emblem at the top of the gable.
        r, z = EMBLEM
        with m.at(0, GABLE_Y - 0.06, z):
            wreath(m, r + 0.035, thick=0.05, baubles=m.full)

        # Under the green eaves along both sides and the back.
        x, y, z = CAP_W / 2 + 0.01, CAP_D / 2 + 0.01, CAP_Z - 0.005
        light_string(m, [(-x, -y, z), (-x, y, z), (x, y, z), (x, -y, z)], droop=0.05, spacing=SPACING, start=2)
        # Round the edge of the upper roof along both sides and the back; its front is behind the sign.
        x, z = UPPER_W / 2 + 0.01, UPPER_Z - 0.005
        front, back = UPPER_Y - UPPER_D / 2 - 0.01, UPPER_Y + UPPER_D / 2 + 0.01
        corners = [(-x, front, z), (-x, back, z), (x, back, z), (x, front, z)]
        light_string(m, corners, droop=0.05, spacing=SPACING, start=5)

        # Garland swagged across the top of each brick wing.
        for side in (-1, 1):
            y = FRONT - 0.04 - 0.08
            garland(m, [(side * 0.9, y, 1.08), (side * 1.46, y, 1.08)], r=0.035, droop=0.09, baubles=m.full)
