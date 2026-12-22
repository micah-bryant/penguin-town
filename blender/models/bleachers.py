"""A block of the stadium's wooden stands: three benches one behind the other, each a plank seat over an open row of legs, with an
aisle of steps up the left and a handrail round the back and sides. The low side faces -Y."""

from lib import SNOW

SEAT = ("#b99a78", "#ad8d6c", "#b99a78")
WOOD, WOOD_DARK, WOOD_LIGHT, RAIL = "#8a6a50", "#66493a", "#c9ae8c", "#8f7a4c"
WIDE, ROW, RISE = 2.4, 0.3, 0.16
AISLE = 0.36


def build(m):
    with m.at(0, 0.04):
        front = -0.5
        for k in range(3):
            top = RISE * (k + 1)
            y = front + ROW * (k + 0.5)
            with m.at(0, y + 0.01):
                m.box(WIDE - 0.04, ROW, top - 0.07, lambda f: WOOD if f.normal.z > 0.5 else WOOD_DARK)
                # The seat, leaving room behind it for the feet of those above.
                with m.at(AISLE / 2, -0.05, top - 0.03):
                    m.box(WIDE - AISLE - 0.04, 0.17, 0.03, SEAT[k], bevel=0.008)
                for x in (-0.75, -0.18, 0.4, 0.98):
                    with m.at(x + 0.09, -0.05, top - 0.075):
                        m.box(0.05, 0.13, 0.05, WOOD_LIGHT)
                for step in range(2):
                    with m.at(-WIDE / 2 + AISLE / 2 + 0.02, -0.07 + 0.15 * step, top - 0.08 if k or step else 0):
                        m.box(AISLE - 0.05, 0.145, 0.08 * step + 0.02 if k or step else top - 0.06, WOOD_LIGHT)
        back = front + 3 * ROW
        with m.at(0, back + 0.05):
            m.box(WIDE, 0.08, 0.5, WOOD_DARK)
        for x in (-1.17, -0.4, 0.4, 1.17):
            with m.at(x, back + 0.05, 0.45):
                m.box(0.05, 0.05, 0.4, RAIL)
        for z in (0.66, 0.84):
            with m.at(0, back + 0.05, z):
                m.box(WIDE, 0.04, 0.04, RAIL)
        for side in (-1, 1):  # sloping rails down both sides
            x = side * (WIDE / 2 - 0.03)
            m.tube([(x, back + 0.05, 0.84), (x, front + 0.06, 0.46), (x, front + 0.03, 0)], 0.024, RAIL, sides=m.q(12, 5))
            with m.at(x, front + 0.48, 0.25):
                m.box(0.04, 0.04, 0.4, RAIL)
        with m.at(0.3, back + 0.05, 0.88):
            m.snow(1.5, 0.07, 0.035, drip=0.02, seed=5, detail=0.7)
        with m.at(1.05, front - 0.02):
            m.lathe([(0.12, 0), (0.09, 0.05), (0, 0.075)], SNOW, sides=m.q(20, 7), squash=0.6)
