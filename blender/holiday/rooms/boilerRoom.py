"""The boiler room at Christmas, after the original's Christmas Party of 2008: a big decorated tree with presents
against the back wall between the door and the cabinets, boxes tied up with ribbon like presents, a fir collar with baubles round the
boiler's chimney and bulbs hung along the pipe on the back wall."""

import math

from furniture import D
from holiday.kit import GOLD, GREEN, RED, WHITE, bow, christmas_tree, light_string, present

# What gets a ribbon, as (x, y, z, turn, how wide, deep and high, how far its lid reaches over its sides, ribbon), from
# blender/rooms/boilerRoom.py.
BOXES = (
    (-2.28, 1.25, 0.535, -5, 0.56, 0.5, 0.468, 0.036, "#2f56c8"),
    (-1.64, 1.08, 0, -16, 0.36, 0.34, 0.387, 0, RED),
    (1.0, D / 2 - 0.306, 0.992, -9, 0.35, 0.32, 0.307, 0, "#d94fb0"),
)


def ribbon(m, w, deep, h, lid, color):
    """Tied round a box that stands on the origin, over its lid, with a bow on top."""
    wide = 0.07
    for turn, long in ((0, w), (90, deep)):
        with m.at(turn=turn):
            m.box(long + 0.05, wide, h - 0.07 if lid else h + 0.004, color)
            if lid:
                with m.at(z=h - 0.055):
                    m.box(long + 2 * lid + 0.012, wide, 0.062, color, bevel=0.004)
    with m.at(0, 0, h + 0.045, tilt=-60):
        bow(m, 0.26, color, color)


def build(m):
    # The tree, clear of the way in from the door and of the newspapers' cabinet.
    with m.at(-0.1, 1.72):
        christmas_tree(m, 1.25)
    for x, y, turn, w, h, color, tie in ((0.32, 1.32, 20, 0.2, 0.15, RED, GOLD), (-0.38, 1.25, -10, 0.16, 0.13, "#a64fd6", WHITE)):
        with m.at(x, y, turn=turn):
            present(m, w, w, h, color, tie)

    for x, y, z, turn, w, deep, h, lid, color in BOXES:
        with m.at(x, y, z, turn=turn):
            ribbon(m, w, deep, h, lid, color)

    # A collar of fir with baubles round the boiler's chimney, above the brass valve, leaning with it.
    with m.at(-2.42 - 0.171, -0.45, 1.82, lean=-20):
        for k in range(26):
            a = math.tau * k / 26
            with m.at(0.2 * math.cos(a), 0.2 * math.sin(a), 0.03 * (k % 2), turn=math.degrees(a), lean=30 + 40 * (k % 3)):
                m.lathe([(0, -0.05), (0.055, -0.045), (0.035, 0.02), (0, 0.1)], GREEN if k % 2 else "#3f8f4c", sides=7)
        for k in range(8):
            a = math.tau * (k + 0.5) / 8
            with m.at(0.265 * math.cos(a), 0.265 * math.sin(a), 0.03):
                m.ball(0.036, (GOLD, "#2f7fe6", WHITE)[k % 3], sides=10)
        with m.at(0.02, -0.29, 0.02, turn=-10):
            bow(m, 0.2)

    # Bulbs hung from the pipe that runs along the back wall to the switch.
    pipe = D / 2 - 0.05
    light_string(
        m, [(-1.72, pipe - 0.03, 1.54), (-1.06, pipe - 0.03, 1.55), (-0.45, pipe - 0.03, 1.56)], droop=0.06, spacing=0.12, bulb=0.026
    )
