"""Pine tree in jagged layers, each one carrying a heap of snow."""

import math

from lib import SNOW

GREEN = "#3c6b3d"
GREEN_LIGHT = "#5a9150"
SHADE = "#c9d5ee"


def build(m):
    m.cyl(0.07, 0.24, "#6b4a32", sides=m.q(16, 5))
    points = m.q(13, 8)
    tiers = ((0.17, 0.43, 0.42), (0.45, 0.34, 0.38), (0.71, 0.25, 0.34))
    for i, (z, r, h) in enumerate(tiers):
        turn = i * 0.5
        jagged = []
        for k in range(points * 2):
            a = math.pi * k / points + turn
            tip = k % 2 == 0
            reach = r * (1 + 0.07 * math.sin(k * 1.7 + i)) if tip else r * 0.74
            jagged.append((reach * math.cos(a), reach * math.sin(a), z - 0.05 if tip else z + 0.05))
        middle = [(x * 0.3, y * 0.3, z + h * 0.75) for x, y, _ in jagged]
        m.loft([[(0, 0, z + 0.06)], jagged, middle, [(0, 0, z + h)]], lambda f: GREEN_LIGHT if f.normal.z > 0.45 else GREEN)
        # Snow lies on the layer, its edge in soft waves.
        n = m.q(40, 9)
        rows = []
        for reach, height in ((0.8, 0.2), (0.74, 0.4), (0.46, 0.76), (0.22, 1.02)) if m.full else ((0.8, 0.26), (0.46, 0.8)):
            ring = []
            for k in range(n):
                a = 2 * math.pi * k / n + turn
                wave = 1 + (0.11 * math.sin(a * 5 + i) if height < 0.45 else 0)
                ring.append((r * reach * wave * math.cos(a), r * reach * wave * math.sin(a), z + h * height + 0.02 * (wave - 1) * 5))
            rows.append(ring)
        m.loft([*rows, [(0, 0, z + h * 1.12)]], lambda f: SNOW if f.normal.z > 0.3 else SHADE, smooth=True)
    with m.at(z=1.0):
        m.lathe([(0.095, 0), (0.075, 0.09), (0.035, 0.17), (0, 0.2)], SNOW, sides=m.q(24, 7))
