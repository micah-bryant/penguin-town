"""The Dock's speedboat at Christmas: bulbs along the top of its windscreen and a wreath on its bow."""

import math

from holiday.dock import BULB
from holiday.kit import bulbs_along, light_wreath
from models.speedboat import GUNWALE, WINDSCREEN, WINDSCREEN_HEIGHT, WINDSCREEN_TILT, WINDSCREEN_WIDTH


def build(m):
    with m.at(turn=180):  # as the boat itself
        lean = math.radians(WINDSCREEN_TILT)
        y, top = WINDSCREEN - WINDSCREEN_HEIGHT * math.sin(lean), GUNWALE + 0.02 + WINDSCREEN_HEIGHT * math.cos(lean)
        half = WINDSCREEN_WIDTH / 2
        bulbs_along(m, [(-half, y, top), (half, y, top)], droop=0.0, wire=False, size=BULB, spacing=m.q(0.12, 0.14))
        with m.at(0, 0.65, GUNWALE + 0.12):
            light_wreath(m, 0.085)
