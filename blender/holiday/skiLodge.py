"""The ski lodge at Christmas, as the lodge in the original's Ski Village was at the Christmas Party of 2008: strings
of big bulbs along both gables, both long eaves and round the porch roof, a wreath round each gable's round window,
and candy-cane stripes on the front porch posts."""

import math

from holiday.kit import RED, WHITE, bow, light_string, wreath

# From blender/models/skiLodge.py: the cabin's size, its gable, and the porch floor's height.
W, D, H = 1.9, 1.9, 1.05
GABLE = 1.05
FLOOR = 0.26
FRONT = -D / 2
ROOF_DEPTH = D + 0.4
SPACING = 0.145


def build(m):
    angle = math.atan2(GABLE, W / 2)
    slope = math.hypot(W / 2 + 0.22, GABLE * (W / 2 + 0.22) / (W / 2))
    ridge = FLOOR + H + GABLE + 0.02
    with m.at(0, 0.3):
        # Down both gables, from the peak to the eaves: at the front under the carved beams, at the back under the
        # roof's edge.
        for y, peak, start in ((FRONT - 0.25, ridge + 0.02, 0), (ROOF_DEPTH / 2 + 0.02, ridge - 0.01, 4)):
            for side in (-1, 1):
                reach = slope - 0.08
                points = [(side * reach * t * math.cos(angle), y, peak - reach * t * math.sin(angle)) for t in (0, 1)]
                light_string(m, points, droop=0.03, spacing=SPACING, start=start + side)

        # Along both long eaves, from behind the porch roof to the back.
        eave_x = (slope + 0.01) * math.cos(angle)
        eave_z = ridge - (slope + 0.01) * math.sin(angle) - 0.01
        for side, start in ((-1, 2), (1, 5)):
            points = [(side * eave_x, y, eave_z) for y in (FRONT - 0.02, ROOF_DEPTH / 2)]
            light_string(m, points, droop=0.05, spacing=SPACING, start=start)

        # Round the porch roof: along its front edge and back along its two short sides.
        tilt = math.radians(24)
        edge_y = FRONT - 0.02 - 0.53 * math.cos(tilt)
        edge_z = FLOOR + 1.06 - 0.53 * math.sin(tilt)
        side_x = 1.12
        back = (side_x, FRONT - 0.04, FLOOR + 1.05)
        points = [(-back[0], back[1], back[2]), (-side_x, edge_y, edge_z), (side_x, edge_y, edge_z), back]
        light_string(m, points, droop=0.04, spacing=SPACING, start=5)

        # A wreath round the round window in each gable; the front one has a bow on top, clear of the porch roof.
        with m.at(0, FRONT - 0.07, FLOOR + H + 0.4):
            wreath(m, 0.3, thick=0.055, ribbon=False, baubles=m.full)
            with m.at(0, -0.07, 0.33, tilt=-15):
                bow(m, 0.22)
        with m.at(0, -FRONT + 0.07, FLOOR + H + 0.4, turn=180):
            wreath(m, 0.3, thick=0.055, ribbon=False, baubles=m.full)

        # Both front porch posts wrapped in candy-cane stripes, below their rope bindings.
        for side in (-1, 1):
            with m.at(side * 1.02, FRONT - 0.46, FLOOR):
                striped_post(m)


def striped_post(m, h=0.6, r=0.08, turns=3):
    """A white sleeve round a porch post with a red stripe winding up it, like a candy cane."""
    taper = 0.0075 * h / 0.78  # the post narrows a little toward its top
    m.cyl(r, h, WHITE, top=r - taper, sides=m.q(24, 7))
    n = turns * m.q(16, 6)
    points = []
    for k in range(n + 1):
        t = k / n
        a = 2 * math.pi * turns * t
        out = r - taper * t + 0.002
        points.append((out * math.cos(a), out * math.sin(a), 0.01 + (h - 0.02) * t))
    m.tube(points, 0.02, RED, sides=m.q(8, 3))
