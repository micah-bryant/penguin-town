"""The school at Christmas, dressed in the style of the original's Christmas Party of 2008: a wreath round each of the
tower's clocks, garland along the walls beside the steps, and strings of big bulbs round the eaves of both wings and
under the front and back edges of the tower's roof."""

from holiday.kit import garland, light_string, wreath

# From blender/models/school.py: where the wings stand and how big their roofs are, the clocks, the tower's cornice
# and roof, and the top edge of the walls sweeping down beside the steps.
WING_X, WING_Y, WING_W, WING_D, WING_H = 1.18, 0.15, 1.3, 1.7, 0.92
EAVE = 0.12
CLOCK = (-0.56, 2.12)
ROOF_W, ROOF_Z = 1.42, 2.64
SWEEP = ((-0.78, 0.16), (-0.26, 0.5))
SPACING = 0.13


def build(m):
    with m.at(0, 0.2):
        # A wreath round each clock; the one at the front has a bow. Those on the sides are wider than the clock and
        # sit against the wall, so they don't show past the corner stones from the front.
        y, z = CLOCK
        for turn in (0, 90, 180, 270):
            side = turn in (90, 270)
            with m.at(turn=turn), m.at(0, y - (0.035 if side else 0.115), z):
                wreath(m, 0.32 if side else 0.3, thick=0.04 if side else 0.05, ribbon=turn == 0, baubles=m.full)

        # Round the eaves of both wings: from the portico out along the front, back along the outer side, and in
        # along the back to the tower.
        front = WING_Y - WING_D / 2 - EAVE - 0.01
        back = WING_Y + WING_D / 2 + EAVE + 0.01
        outer, inner_back = WING_X + WING_W / 2 + EAVE + 0.01, WING_X - WING_W / 2 + 0.01
        for side, start in ((-1, 0), (1, 3)):
            points = [(0.68, front), (outer, front), (outer, back), (inner_back, back)]
            light_string(m, [(side * x, y, WING_H) for x, y in points], droop=0.05, spacing=SPACING, start=start)

        # Under the front and back edges of the tower's roof, hanging in front of the cornice.
        x, y = ROOF_W / 2, ROOF_W / 2 + 0.01
        for side, start in ((-1, 1), (1, 5)):
            light_string(m, [(x, side * y, ROOF_Z), (-x, side * y, ROOF_Z)], droop=0.03, spacing=SPACING, start=start)

        # Garland along the top of the walls that sweep down beside the steps.
        for side in (-1, 1):
            garland(m, [(side * 0.46, -0.8 + sy, sz + 0.04) for sy, sz in SWEEP], r=0.035, droop=0.03, baubles=m.full)
