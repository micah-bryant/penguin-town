"""A small round penguin.

The body uses the "tint" material, so the game can color each one. Flippers and feet are limbs, so it can move them.
"""

import itertools
import math

import bmesh
from lib import curve

BODY = "#2f49ae"
BELLY = "#ffffff"
ORANGE = "#e6860a"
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
    return [(r, z) for r, z, _ in curve([(r, z, 0) for r, z in BODY_SHAPE], m.q(32, 11))]


def underside(m):
    """The outline closed below by a shallow cone, which shows when a penguin lies down or bows, and without which the sun
    shines through its shadow."""
    sides = [(r, z) for r, z in outline(m) if z > 0.1]
    r, z = sides[0]
    return [(0, z - r * 0.36), *sides]


def build(m):
    m.seen_from_below = True  # when it lies on its back
    with m.at(scale=HEIGHT):
        sides = m.q(48, 18)
        m.lathe([*underside(m), (0, 0.997)], BODY, sides=sides, squash=SQUASH, material="tint")
        belly(m)

        for side in (-1, 1):
            name = "right" if side < 0 else "left"
            with m.limb(f"{name}Flipper", side * 0.15, 0, 0.74):
                flipper(m, side)
            with m.limb(f"{name}Foot", side * 0.15, 0.02, 0.06), m.at(side * 0.17, -0.13, 0.072, turn=side * 14):
                m.ball(0.17, ORANGE, scale=(0.85, 1.25, 0.42), sides=m.q(28, 8))

        front = -radius_at(BODY_SHAPE, 0.74) * SQUASH
        eyes(m, front)
        beak(m, front)
        drop_hidden(m)


# Half the width, depth and height of an eyeball, and how far each is from the middle.
EYEBALL = (0.05, 0.04, 0.064)
EYE_AT = 0.037


def drop_hidden(m):
    """Takes out the faces inside the body, such as the back of the beak, which nobody can see: those with every corner well
    under its feathers. The limbs aren't among them, as they move."""
    shape, flat = underside(m), math.cos(math.pi / m.q(48, 18))  # how far the body's flat sides reach in

    def is_inside(point):
        x, y, z = point / HEIGHT
        return math.hypot(x, y / SQUASH) < radius_at(shape, z) * flat - 0.008

    hidden = [f for f in m.bm.faces if all(is_inside(v.co) for v in f.verts)]
    bmesh.ops.delete(m.bm, geom=hidden, context="FACES")


def eyes(m, front):
    """Two round white eyes that meet in the middle and rest on the beak, with small pupils, and over each a lid in the body's
    color that lies close on it. Its edge is a low, even arch, which looks calm."""

    def on_eye(side, around, up, over=0.0):
        """A point on the eye on that side (-1 is the penguin's right): degrees round it from the right by the front, degrees
        up, and how far over the white."""
        a, b = math.radians(around), math.radians(up)
        wide, deep, high = (each + over for each in EYEBALL)
        return (side * EYE_AT - wide * math.cos(a) * math.cos(b), -deep * math.sin(a) * math.cos(b), high * math.sin(b))

    def edge(around):
        """How far up the edge of the lid is there: higher in front than at the corners."""
        return 14 + 34 * max(0.0, math.sin(math.radians(around)))

    with m.at(0, front + 0.03, 0.772, tilt=-24):
        for side in (-1, 1):
            steps = m.q(24, 8)
            across = [-10 + 200 * k / steps for k in range(steps + 1)]
            white = [[on_eye(side, a, -42 + (edge(a) + 48) * t) for a in across] for t in (0, 0.5, 1)]
            m.sheet(white, "#ffffff", smooth=True)
            wider = [-40 + 260 * k / steps for k in range(steps + 1)]
            lid = [[on_eye(side, a, edge(a) + (90 - edge(a)) * t, 0.009) for a in wider] for t in (0, 0.5, 0.97)]
            m.sheet(lid, BODY, smooth=True, material="tint")
            with m.at(side * 0.034, -0.0385, -0.004):
                m.ball(0.016, "#101010", scale=(1.1, 0.5, 1), sides=m.q(16, 6))


def beak(m, front):
    """A short, deep bill. From above in front it is a shield, broad on top and narrow below; from the side it stands out from
    the face, clear of the belly."""
    rings = []
    # How far out from the face, how high, and half the width and thickness there.
    for out, z, wide, thick in (
        (-0.05, 0.674, 0.1, 0.078),
        (0.035, 0.67, 0.107, 0.08),
        (0.082, 0.659, 0.095, 0.07),
        (0.117, 0.647, 0.07, 0.052),
        (0.136, 0.637, 0.037, 0.028),
    ):
        count = m.q(28, 10)
        ring = []
        for k in range(count):
            a = math.tau * k / count
            # Its upper half is squarer than its lower one, which makes the shield.
            across = math.copysign(abs(math.cos(a)) ** (0.7 if math.sin(a) > 0 else 1.15), math.cos(a))
            ring.append((wide * across, front - out, z + thick * math.sin(a)))
        rings.append(ring)
    m.loft(rings, ORANGE, smooth=True, open_ends=(True, False))


def belly(m):
    """A white patch lying on the body, narrow under the beak and widest low down. Its rim lies closer to the body than its
    middle, so that it doesn't stand off it from the side, except low down, where the body bends under."""
    rows = curve([(0.2, 0.08, 0), (0.63, 0.14, 0), (0.72, 0.27, 0), (0.61, 0.42, 0), (0.46, 0.56, 0), (0.4, 0.68, 0)], m.q(30, 7))
    columns = m.q(24, 6)
    shape = underside(m)

    def ring(half_angle, z):
        points = []
        for k in range(columns + 1):
            a = -math.pi / 2 + half_angle * (2 * k / columns - 1)
            r = radius_at(shape, z) + (m.q(0.003, 0.014) if k in (0, columns) and z > 0.2 else m.q(0.006, 0.024 if z > 0.2 else 0.03))
            points.append((r * math.cos(a), r * SQUASH * math.sin(a), z))
        return points

    m.sheet([ring(half, z) for half, z, _ in rows], BELLY, smooth=True)


def flipper(m, side):
    """Grows out of the shoulder and hangs out to the side, flat and pointed. Its open root stays inside the body in every
    pose, close to the joint."""
    m.loft([flipper_ring(m, side, *line) for line in flipper_line(m)], BODY, smooth=True, material="tint", open_ends=(True, False))


def flipper_line(m):
    """Points along the middle of the left flipper at this quality, from the shoulder to the tip, as (x, y, z, half
    width, half thickness): it is wide from front to back and thin across."""
    path = curve([(0.13, 0, 0.785), (0.205, 0, 0.725), (0.335, -0.01, 0.6), (0.44, -0.03, 0.45), (0.515, -0.05, 0.29)], m.q(16, 6))
    widths = curve([(0.035, 0.035, 0), (0.1, 0.075, 0), (0.12, 0.075, 0), (0.1, 0.052, 0), (0.012, 0.01, 0)], len(path))
    return [(x, y, z, wide, thick) for (x, y, z), (wide, thick, _) in zip(path, widths)]


def flipper_ring(m, side, x, y, z, wide, thick):
    """The flipper's outline around a point of flipper_line, on the left (side 1) or the right (side -1), in the order
    Model.loft takes."""
    count = m.q(20, 8)
    ring = []
    for k in range(count):
        a = 2 * math.pi * k / count
        ring.append((side * (x + thick * math.cos(a) * 0.8), y + wide * math.sin(a), z + thick * math.cos(a) * 0.6))
    return ring if side < 0 else ring[::-1]
