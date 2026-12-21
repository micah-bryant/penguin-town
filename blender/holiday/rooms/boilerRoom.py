"""The boiler room at Christmas, after the original's Christmas Party of 2008: a big decorated tree with presents
against the back wall between the door and the cabinet, the crates tied up with ribbon like presents, a fir collar with baubles round the boiler's chimney and
bulbs hung along the pipe on the back wall."""

import math

from furniture import D
from holiday.kit import DARK_GREEN, GOLD, GREEN, RED, WHITE, bow, christmas_tree, light_string, present

# The crates that get a ribbon, as (x, y, z, turn, size, ribbon), from blender/rooms/boilerRoom.py.
CRATES = (
    (-1.82, 0.62, 0, 14, 0.5, RED),
    (-2.45, 0.95, 0.5, -3, 0.52, "#2f56c8"),
    (1.1, D / 2 - 0.22, 0.91, -8, 0.36, "#d94fb0"),
)


def ribbon(m, size, color):
    """Tied round a crate of blender/rooms/boilerRoom.py standing on the origin, with a bow on top."""
    top = size * 0.9
    m.box(size * 1.08, size * 0.14, top + 0.006, color)
    m.box(size * 0.14, size * 0.98, top + 0.006, color)
    with m.at(0, 0, top + size * 0.08, tilt=-60):
        bow(m, size * 0.55, color, color)


def build(m):
    # The tree, clear of the way in from the door and of the newspapers' cabinet.
    with m.at(-0.1, 1.72):
        christmas_tree(m, 1.25)
    for x, y, turn, w, h, color, tie in ((0.32, 1.32, 20, 0.2, 0.15, RED, GOLD), (-0.38, 1.25, -10, 0.16, 0.13, "#a64fd6", WHITE)):
        with m.at(x, y, turn=turn):
            present(m, w, w, h, color, tie)

    for x, y, z, turn, size, color in CRATES:
        with m.at(x, y, z, turn=turn):
            ribbon(m, size, color)

    # A collar of fir with baubles round the boiler's chimney, above the gauge and the brass pipe, leaning with it.
    with m.at(-2.4 - 0.1, -0.45 + 0.035, 1.55, lean=-20):
        m.ring(0.2, 0.055, GREEN)
        for k in range(m.q(8, 5)):
            a = math.tau * (k + 0.5) / m.q(8, 5)
            with m.at(0.24 * math.cos(a), 0.24 * math.sin(a), 0.03):
                m.ball(0.035, (GOLD, "#2f7fe6", WHITE)[k % 3], sides=m.q(10, 4))
        with m.at(0.02, -0.27, 0.06, turn=-10):
            bow(m, 0.16)
        if m.full:
            for k in range(14):
                a = math.tau * k / 14
                with m.at(0.2 * math.cos(a), 0.2 * math.sin(a), 0.09):
                    m.ball(0.04, DARK_GREEN, scale=(1, 1, 0.6), sides=6)

    # Bulbs hung from the pipe that runs along the back wall to the switch.
    pipe = D / 2 - 0.05
    light_string(
        m, [(-1.72, pipe - 0.03, 1.47), (-1.06, pipe - 0.03, 1.47), (-0.43, pipe - 0.03, 1.47)], droop=0.06, spacing=0.12, bulb=0.026
    )
