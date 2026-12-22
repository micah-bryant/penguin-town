"""A big iron cover set in the pavement: waves round its rim and a plump fish leaping in the middle. Its rim is 0.03 high,
so that it shows over the pavement. `peek` in src/render/held.ts lifts it on a penguin's head."""

import math

IRON, IRON_DARK, IRON_LIGHT = "#4a4b45", "#2c2d2a", "#7a7b6e"
FISH = "#8d907f"
TOP = 0.03


def build(m):
    sides = m.q(64, 24)

    def iron(face):
        """A pale rim, with a dark edge down to the plate and a dark groove round it."""
        out = math.hypot(*face.calc_center_median().xy)
        return IRON_LIGHT if out > 0.355 else IRON_DARK if out > 0.32 or 0.25 < out < 0.27 else IRON

    m.lathe(
        [(0.41, 0), (0.4, TOP), (0.355, TOP), (0.33, 0.018), (0.27, 0.018), (0.25, 0.018), (0, 0.018)],
        iron,
        sides=sides,
        smooth=False,
        open_ends=(True, False),
    )
    for k in range(9):  # the waves
        with m.at(z=0.025, turn=k * 40), m.at(y=0.3, tilt=-90):
            m.slab([(-0.08, -0.02), (0.07, -0.02), (0.028, 0.0), (0.048, 0.03), (-0.017, 0.025)], 0.007, IRON_LIGHT)
    n = m.q(24, 8)
    top = [(0.17 * math.cos(math.pi * k / n), 0.092 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    belly = [(x, -z * 0.95) for x, z in reversed(top[1:-1])]
    with m.at(0.02, 0, 0.026, turn=24), m.at(tilt=-90):
        m.slab([*top, *belly], 0.008, FISH)
        with m.at(y=0.0005):
            m.slab([(-0.14, 0), (-0.235, 0.08), (-0.205, 0), (-0.235, -0.08)], 0.008, FISH)
        with m.at(y=0.001):
            m.slab([(0.045, 0.074), (-0.03, 0.14), (-0.075, 0.066)], 0.008, FISH)
        with m.at(0.096, -0.002, 0.025):
            m.slab([(-0.016, -0.016), (0.016, -0.016), (0.016, 0.016), (-0.016, 0.016)], 0.004, IRON_DARK)
        for x in (0.03, -0.045):  # scales
            with m.at(x, -0.002):
                m.slab([(-0.012, -0.05), (0.012, 0), (-0.012, 0.05), (0.0, 0)], 0.004, IRON_DARK)
