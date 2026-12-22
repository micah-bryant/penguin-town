"""The phone office at Christmas: strings of big bulbs round the roof trim, under the sign and down the mast, oversized
bulbs looped beside the round phone badge, a Santa hat on the badge, a wreath on the back wall, and red bows on the
giant handsets."""

import math

from holiday.kit import BULBS, WIRE, bow, bulb_at, light_string, santa_hat, wreath
from models.phoneOffice import MAST, MAST_HEIGHT

# From blender/models/phoneOffice.py: the office's size, its roof trim, and where its front things stand.
W, D, H = 1.46, 1.3, 1.9
TRIM = 0.08
FRONT = -0.45
BADGE = 0.33
SPACING = 0.11


def build(m):
    m.flare = 0.035
    with m.at(0, 0.2):
        # At the front, on the trim's face so the bulbs hang above the upper windows, but for the middle, where the
        # badge is.
        x, y, z = W / 2 + TRIM + 0.005, -(D / 2 + TRIM + 0.005), H + 0.04
        gap = BADGE + 0.03
        for side, start in ((-1, 0), (1, 4)):
            light_string(m, [(side * gap, y, z), (side * x, y, z)], droop=0.01, spacing=SPACING, start=start)
        # Round the sides and back, tucked under the trim: the back of the trim is at the edge of the office's ground,
        # and the windows there are lower.
        x, y, z = W / 2 + 0.04, D / 2 + 0.04, H - 0.01
        corners = [(-x, -y, z), (-x, y, z), (x, y, z), (x, -y, z)]
        light_string(m, corners, droop=0.03, spacing=SPACING, start=2)
        # A wreath on the back wall, between the two rows of windows.
        with m.at(0, D / 2 + 0.042, 1.12, turn=180):
            wreath(m, 0.14, thick=0.04, baubles=m.full)

    # From the top of the mast to two corners of the roof, like the ropes of a tent.
    x, y, z = MAST
    for corner, start in (((-0.68, 0.78, H + 0.14), 1), ((-0.68, -0.38, H + 0.14), 5)):
        light_string(m, [(x, y, z + MAST_HEIGHT), corner], droop=0.05, spacing=0.17, start=start)

    with m.at(0, FRONT):
        # Along the bottom of the sign, above the door, between the handsets' top cups.
        light_string(m, [(-0.36, -0.175, 0.915), (0.36, -0.175, 0.915)], droop=0.015, spacing=SPACING, start=3)
        # Oversized bulbs on a wire looped down each side of the badge, pointing outward.
        with m.at(0, -0.12, 1.72):
            for start, end, bulbs in ((150, 230, ((175, BULBS[6]), (212, BULBS[5]))), (30, -50, ((5, BULBS[0]), (-32, BULBS[6])))):
                n = m.q(12, 5)
                arc = [math.radians(start + (end - start) * k / n) for k in range(n + 1)]
                m.tube([(0.37 * math.cos(a), 0, 0.37 * math.sin(a)) for a in arc], m.q(0.008, 0.01), WIRE, sides=m.q(5, 3))
                for angle, color in bulbs:
                    a = math.radians(angle)
                    with m.at(0.425 * math.cos(a), 0, 0.425 * math.sin(a), lean=90 - angle):
                        bulb_at(m, 0.045, color)
        # A Santa hat perched on top of the badge, flopping to the side.
        with m.at(-0.03, -0.1, 1.72 + BADGE - 0.04, lean=-12, tilt=10):
            santa_hat(m, 0.13)
        # A red bow tied round the middle of each giant handset.
        for side in (-1, 1):
            with m.at(side * 0.54, -0.21, 0.46):
                bow(m, 0.17)
