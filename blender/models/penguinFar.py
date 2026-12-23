"""The penguin as seen from far away, where it is only a few dots high: the same shape, joints and colors in a quarter of the
faces."""

import math

from models.penguin import BELLY, BODY, BODY_SHAPE, HEIGHT, ORANGE, SQUASH, flipper_line, radius_at

OUTLINE = ((0, 0.065), (0.31, 0.13), (0.375, 0.3), (0.3, 0.6), (0.17, 0.86), (0, 0.997))
SIDES = 10  # so that one corner is in the very front, under the middle of the belly


def build(m):
    m.seen_from_below = True  # when it lies on its back
    with m.at(scale=HEIGHT):
        m.lathe(OUTLINE, BODY, sides=SIDES, squash=SQUASH, material="tint")

        def patch(height, half, lift=0.03):
            """Three points across the front, at a height and as far to both sides, in radians."""
            r = radius_at(BODY_SHAPE, height) + lift
            return [(r * math.sin(a), -r * SQUASH * math.cos(a), height) for a in (-half, 0, half)]

        m.sheet([patch(0.13, 0.55), patch(0.26, 0.72), patch(0.68, 0.45)], BELLY, smooth=True)
        front = -radius_at(BODY_SHAPE, 0.74) * SQUASH
        with m.at(0, front + 0.02, 0.8, tilt=-24):
            m.box(0.16, 0.06, 0.03, "#ffffff")
            for side in (-1, 1):
                m.sheet([[(side * 0.034 + x, -0.032, z) for x in (-0.016, 0.016)] for z in (0, 0.03)], "#101010")
        with m.at(0, front - 0.03, 0.64):
            m.ball(0.12, ORANGE, scale=(1, 0.95, 0.95), sides=5)
        for side in (-1, 1):
            name = "right" if side < 0 else "left"
            with m.limb(f"{name}Flipper", side * 0.15, 0, 0.74):
                line = flipper_line(m)
                rings = []
                for x, y, z, wide, thick in (line[1], line[len(line) // 2]):
                    ring = [(x + thick, y, z + thick * 0.6), (x, y + wide, z), (x - thick, y, z - thick * 0.6), (x, y - wide, z)]
                    rings.append([(side * px, py, pz) for px, py, pz in (ring if side < 0 else ring[::-1])])
                x, y, z, *_ = line[-1]
                m.loft([*rings, [(side * x, y, z)]], BODY, smooth=True, open_ends=(True, True), material="tint")
            with m.limb(f"{name}Foot", side * 0.15, 0.02, 0.06), m.at(side * 0.17, -0.13, 0.072, turn=side * 14):
                m.ball(0.17, ORANGE, scale=(0.85, 1.25, 0.42), sides=5)
