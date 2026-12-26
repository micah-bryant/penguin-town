"""The pool under the snow at Christmas. The original's ice cave had no decorations of its own, so it is dressed like
the mine next door: big bulbs hanging under the snow at the tops of the walls, a garland swagged over the boiler
room's door, a wreath over the tunnel to the mine, a bow on the life ring, and a decorated tree with presents in the
corner by the towel."""

import math

from furniture import D, W
from holiday.kit import GOLD, GREEN, RED, bauble_tree, bow, hang_bulbs, light_string, looped_present, sag, wreath
from rooms.undergroundPool import by_door

H = 2.2
"""How high the walls are, as in rooms/undergroundPool.py."""
SNOW, SNOW_SHADE = "#f4f9ff", "#cfe0f4"


def snow_heap(m, w, seed):
    """A soft heap of snow w wide against a wall that faces -Y, standing on its origin."""
    for k, (x, r, tall) in enumerate(((-0.25, 0.55, 0.8), (0.18, 0.42, 1.1), (0.4, 0.3, 0.6))):
        with m.at(x * w, 0.02 * math.sin(k + seed), 0):
            m.ball(w * r * 0.55, lambda face: SNOW_SHADE if face.normal.z < 0.3 else SNOW, scale=(1.2, 0.8, tall * 0.7), sides=m.q(16, 7))


def crystals(m):
    """A few long ice crystals growing out of a wall that faces -Y, centered on the origin."""
    for lean, tilt, length in ((-30, 40, 0.32), (10, 55, 0.4), (40, 35, 0.28), (-5, 20, 0.22)):
        with m.at(0, 0, 0, lean=lean, tilt=tilt):
            m.lathe([(0, 0), (0.04, 0.04), (0.032, length * 0.8), (0, length)], "#bfe6fa", sides=6, smooth=False)


def build(m):
    # Bulbs under the snow at the tops of the walls (rooms/undergroundPool.py hangs icicles there too). The back
    # string stops short of the ladder and the ice in the corners.
    under = H - 0.08
    light_string(m, [(-2.5, D / 2 - 0.5, under), (1.5, D / 2 - 0.5, under)], droop=0.0, spacing=0.2, bulb=0.03)
    for k, line in enumerate(
        (((-W / 2 + 0.34, -2.1), by_door(-0.85, 0.26), by_door(0.75, 0.26)), ((W / 2 - 0.36, -2.1), (W / 2 - 0.36, 1.2)))
    ):
        light_string(m, [(*p, under) for p in line], droop=0.0, spacing=0.2, bulb=0.03, start=1 + 2 * k)

    # A garland with bulbs swagged over the green door to the boiler room, on the left wall above its bricks.
    door = [(*by_door(along, 0.17), 1.6) for along in (-0.56, 0, 0.56)]
    m.tube(sag(door, 0.12, m.q(8, 3)), 0.045, GREEN, sides=m.q(8, 4))
    hang_bulbs(m, [(x + 0.02, y, z - 0.04) for x, y, z in door], droop=0.12, spacing=0.15, r=0.026, start=1)

    # A wreath on the ice over the tunnel to the mine, in the corner on the right.
    with m.at(2.58, 1.64, 1.6, turn=-34):
        wreath(m, 0.14, baubles=False)

    # A bow on top of the life ring on the back wall.
    with m.at(-2.17, D / 2 - 0.2, 1.46):
        bow(m, 0.16)

    # The tree by the right wall, between the towel and the ice and clear of where swimmers jump in, with presents.
    with m.at(2.78, -0.9):
        bauble_tree(m, 0.75)
    for x, y, w, h, color, ribbon in ((2.92, -0.62, 0.12, 0.09, RED, GOLD), (2.62, -1.24, 0.12, 0.13, "#2f8a45", RED)):
        with m.at(x, y, turn=x * 50):
            looped_present(m, w, h, color, ribbon)

    # Heaps of snow along the foot of the back wall, under the windows, as in the original's cave.
    for x, w, seed in ((-1.3, 0.55, 0), (0.05, 0.42, 1), (1.2, 0.5, 2)):
        with m.at(x, D / 2 - 0.12):
            snow_heap(m, w, seed)

    # Clusters of ice crystals on the walls.
    with m.at(-W / 2 + 0.1, -1.1, 0.95, turn=90):
        crystals(m)
    with m.at(W / 2 - 0.13, 0.1, 0.95, turn=-90):
        crystals(m)
