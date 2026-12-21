"""A small round penguin.

The body uses the "tint" material, so the game can color each one. Flippers and feet are limbs, so it can move them.
"""

import itertools
import math

from lib import curve

BODY = "#2f49ae"
BELLY = "#ffffff"
ORANGE = "#ee8d12"
HEIGHT = 0.46

# (radius, height): wide and low, running into a pointed head without a neck.
BODY_SHAPE = [
    (0.14, 0.07),
    (0.3, 0.12),
    (0.375, 0.26),
    (0.365, 0.42),
    (0.3, 0.6),
    (0.225, 0.76),
    (0.15, 0.89),
    (0.075, 0.965),
    (0.03, 0.99),
]
SQUASH = 0.9


def radius_at(shape, z):
    for (r1, z1), (r2, z2) in itertools.pairwise(shape):
        if z <= z2:
            return r1 + (r2 - r1) * (z - z1) / (z2 - z1)
    return shape[-1][0]


def outline(m):
    """The body's outline at this quality, as (radius, height) from the bottom up."""
    return [(r, z) for r, z, _ in curve([(r, z, 0) for r, z in BODY_SHAPE], m.q(32, 9))]


def build(m):
    with m.at(scale=HEIGHT):
        sides = m.q(48, 14)
        m.lathe([(0, 0.065), *outline(m), (0, 0.997)], BODY, sides=sides, squash=SQUASH, material="tint")
        belly(m)

        for side in (-1, 1):
            name = "right" if side < 0 else "left"
            with m.limb(f"{name}Flipper", side * 0.15, 0, 0.74):
                flipper(m, side)
            with m.limb(f"{name}Foot", side * 0.15, 0.02, 0.06), m.at(side * 0.17, -0.13, 0.072, turn=side * 14):
                m.ball(0.17, ORANGE, scale=(0.85, 1.25, 0.42), sides=m.q(28, 8))

        # Wide, low eyes that meet in the middle, resting on a big beak.
        front = -radius_at(BODY_SHAPE, 0.74) * SQUASH
        for side in (-1, 1):
            with m.at(side * 0.041, front + 0.02, 0.765, tilt=-30):
                m.ball(0.046, "#ffffff", scale=(1, 0.6, 0.78), sides=m.q(24, 8))
            with m.at(side * 0.03, front - 0.012, 0.758):
                m.ball(0.017, "#101010", scale=(1.1, 0.6, 1.1), sides=m.q(16, 5))
        with m.at(0, front - 0.03, 0.655, tilt=12):
            m.ball(0.113, ORANGE, scale=(1.0, 1.0, 0.72), sides=m.q(32, 8))


def belly(m):
    """A white patch lying on the body, narrow under the beak and widest low down."""
    rows = curve([(0.2, 0.08, 0), (0.63, 0.14, 0), (0.72, 0.27, 0), (0.61, 0.42, 0), (0.46, 0.56, 0), (0.4, 0.68, 0)], m.q(30, 7))
    columns = m.q(24, 6)
    shape = outline(m)

    def ring(half_angle, z, lift):
        r = radius_at(shape, z) + lift
        angles = [-math.pi / 2 + half_angle * (2 * k / columns - 1) for k in range(columns + 1)]
        return [(r * math.cos(a), r * SQUASH * math.sin(a), z) for a in angles]

    m.sheet([ring(half, z, m.q(0.006, 0.024)) for half, z, _ in rows], BELLY, smooth=True)


def flipper(m, side):
    """Grows out of the shoulder and hangs out to the side, flat and pointed."""
    m.loft([flipper_ring(m, side, *line) for line in flipper_line(m)], BODY, smooth=True, material="tint")


def flipper_line(m):
    """Points along the middle of the left flipper at this quality, from the shoulder to the tip, as (x, y, z, half
    width, half thickness): it is wide from front to back and thin across."""
    path = curve([(0.12, 0, 0.77), (0.3, -0.01, 0.66), (0.43, -0.03, 0.5), (0.51, -0.05, 0.33)], m.q(16, 5))
    widths = curve([(0.08, 0.07, 0), (0.135, 0.06, 0), (0.12, 0.045, 0), (0.012, 0.01, 0)], len(path))
    return [(x, y, z, wide, thick) for (x, y, z), (wide, thick, _) in zip(path, widths)]


def flipper_ring(m, side, x, y, z, wide, thick):
    """The flipper's outline around a point of flipper_line, on the left (side 1) or the right (side -1), in the order
    Model.loft takes."""
    count = m.q(20, 6)
    ring = []
    for k in range(count):
        a = 2 * math.pi * k / count
        ring.append((side * (x + thick * math.cos(a) * 0.8), y + wide * math.sin(a), z + thick * math.cos(a) * 0.6))
    return ring if side < 0 else ring[::-1]
