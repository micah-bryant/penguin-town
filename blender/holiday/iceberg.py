"""The iceberg at Christmas, after the original's Iceberg at its Christmas parties: a decorated tree with a gold star
standing on the floe (2012), presents stuck in the ice (2012), and a big red bow on the submarine's hose (2008)."""

import math

from holiday.kit import BULBS, GOLD, bow, bulb_at, christmas_tree, present
from models.iceberg import SUBMARINE, TOP, WATERLINE


def build(m):
    with m.at(0.75, 0.55, TOP):
        # The kit's tree, with its lights drawn here as the light bulbs the web version can afford, where it puts them.
        h = 1.95
        christmas_tree(m, h, lights=False)
        for k, (low, width) in enumerate(((0.1, 1.0), (0.38, 0.78), (0.62, 0.55))):
            count = m.q(10, 7)
            for i in range(count):
                a = math.tau * (i + 0.5 + k * 0.3) / count
                reach = h * 0.36 * width * 0.62
                with m.at(reach * math.cos(a), reach * math.sin(a), h * (low + 0.2)):
                    bulb_at(m, h * 0.022, BULBS[(i + k) % len(BULBS)])
    # Presents half sunk in the ice.
    with m.at(-1.6, 0.0, TOP - 0.07, turn=20, tilt=10, lean=-8):
        present(m, 0.42, 0.39, 0.37, "#a64fd6", "#f4f4f8")
    with m.at(0.1, -1.55, TOP - 0.06, turn=-15, tilt=-8, lean=6):
        present(m, 0.39, 0.39, 0.33, "#f0892a", GOLD)
    # A bow tied on the submarine's right hose, at the top of its arch.
    x, y, size = SUBMARINE
    with m.at(x, y, WATERLINE, scale=size), m.at(0.3, -0.09, 0.47):
        bow(m, 0.42, "#ff2b2b", "#d0101a")
