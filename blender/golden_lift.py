"""The golden lift of the Hotel, which stops at each of its floors."""

import math

import furniture as f
from rough import mixed
from shapes import patch

PALE_GOLD, PALE_LIGHT, PALE_DARK = "#dcba42", "#f3df84", "#a5842c"
HALF, HIGH = 0.4, 1.16
"""Half of how wide it opens, and how high."""


def jambs(m, half, high, color):
    """Lines the sides of an opening in a wall that faces -Y with something else than its paint."""
    for s in (-1, 1):
        x = s * (half - 0.003)
        m.sheet([[(x, y, z) for y in (-0.01, f.WALL_THICK)][::-s] for z in (0, high)], color)


def lift_leaf(m, s):
    """Half of the door of the lift, right (1) or left (-1) of the middle: half of a tulip between curls."""
    wide = HALF + 0.005
    with m.at(s * wide / 2, 0.03):
        m.box(wide, 0.03, HIGH - 0.01, PALE_DARK)
        with m.at(0, -0.016, 0.04):
            m.box(wide - 0.05, 0.01, HIGH - 0.09, "#bf9d38", bevel=0.004)
    with m.at(0, 0.004):
        petals = [
            (0, 0.5),
            (0.06, 0.51),
            (0.115, 0.56),
            (0.14, 0.64),
            (0.14, 0.7),
            (0.22, 0.75),
            (0.155, 0.78),
            (0.19, 0.87),
            (0.105, 0.82),
            (0.085, 0.93),
            (0.035, 0.84),
            (0, 0.86),
        ]
        for k, color in ((1, PALE_LIGHT), (0.74, PALE_GOLD)):
            shape = [(s * x * k * 1.3, 0.48 + 0.12 * (1 - k) + (z - 0.5) * k * 1.3) for x, z in petals]
            patch(m, shape[::s], color, y=-0.012 * (1 - k) * 3, thick=0.012)
        m.tube([(s * 0.012, -0.006, 0.52), (s * 0.012, -0.006, 0.1)], 0.013, PALE_LIGHT, sides=6)
        for z, size in ((0.34, 0.1), (0.13, 0.075)):
            curl = [(0.012, 0, z - 0.03)] + [
                (
                    0.02 + size * (1 + (1 - t) * 0.95 * math.cos(5.6 * t + 3.4)),
                    0,
                    z + size * (1 - t) * 1.05 * math.sin(5.6 * t + 3.4) + size * 0.6 * t,
                )
                for t in (k / 13 for k in range(14))
            ]
            m.tube([(s * px, -0.006, pz) for px, _, pz in curl], 0.0125, PALE_LIGHT, sides=6)


def golden_lift(m, mat, outside, buttons=(HALF + 0.265, 0, 0.6), mat_size=(1.0, 0.46)):
    """Pale gold, with a dial between leaves above it, in an opening of a wall that faces -Y. Its two leaves are pieces, which the game
    slides aside: see src/render/goldenLift.ts. `mat` is the color of the mat before it, and `outside` of what is seen of it over the wall."""
    half, high = HALF, HIGH
    # Inside: panels of wood, a mirror and a lamp.
    for rows, color in (
        ([[(-half - 0.02, 0.62, z), (half + 0.02, 0.62, z)] for z in (0, high + 0.05)], "#8a5a34"),
        ([[(-half - 0.02, 0.08, z), (-half - 0.02, 0.62, z)] for z in (0, high + 0.05)], "#74482a"),
        ([[(half + 0.02, 0.62, z), (half + 0.02, 0.08, z)] for z in (0, high + 0.05)], "#74482a"),
        ([[(-half - 0.02, y, 0.002), (half + 0.02, y, 0.002)] for y in (0, 0.62)], "#8d3f3a"),
        ([[(-half - 0.02, y, high + 0.05), (half + 0.02, y, high + 0.05)] for y in (0.62, 0.08)], "#5a3a24"),
    ):
        m.sheet(rows, color)
        m.sheet(rows[::-1], outside)
    with m.at(0, 0.61, 0.45):
        m.box(0.5, 0.016, 0.55, "#f2d468", bevel=0.005)
        with m.at(0, -0.01, 0.03):
            m.box(0.44, 0.008, 0.49, "#a9cdd4", material="glow")
            for x, w in ((-0.1, 0.07), (0.02, 0.03)):
                patch(
                    m,
                    [(x, 0.06), (x + w, 0.06), (x + w + 0.13, 0.43), (x + 0.13, 0.43)],
                    "#d4eaee",
                    y=-0.004,
                    thick=0.002,
                    material="glow",
                )
    jambs(m, half, high, PALE_DARK)
    m.lamp(0, 0.35, 0.95, color="#ffe2a0", strength=0.9, reach=0.7)
    for s in (-1, 1):
        with m.piece(f"lift{'Left' if s < 0 else 'Right'}"):
            lift_leaf(m, s)
        with m.at(s * (half + 0.07), -0.045):
            m.box(0.2, 0.1, high + 0.02, PALE_GOLD, bevel=0.012)
            with m.at(0, -0.052, 0.09):
                m.box(0.085, 0.014, high - 0.14, PALE_LIGHT, bevel=0.006)
        with m.at(s * (half + 0.085), -0.055):
            m.box(0.21, 0.13, 0.075, PALE_DARK, bevel=0.012)
    with m.at(0, 0.0):  # its sill
        m.box(2 * half, 0.07, 0.012, PALE_DARK)
    with m.at(0, -0.06, high - 0.02):
        m.box(2 * half + 0.42, 0.14, 0.13, PALE_GOLD, bevel=0.018)
        with m.at(0, -0.01, 0.125):
            m.box(2 * half + 0.5, 0.18, 0.035, PALE_LIGHT, bevel=0.01)
        with m.at(0, -0.085, 0.155):
            for k in range(7):  # leaves behind the dial
                long = 0.43 - 0.03 * abs(k - 3)
                side = [(0.03, 0.1), (0.066, long * 0.55), (0.076, long * 0.7), (0.062, long * 0.84), (0.03, long * 0.94), (0, long)]
                shape = [*side, *((-x, z) for x, z in side[-2::-1])]
                with m.at(0, 0.075, lean=-78 + k * 26):
                    patch(m, shape, (PALE_GOLD, PALE_LIGHT)[k % 2], y=0.014 * (k % 2), thick=0.03)
                    inner = [(x * 0.6, 0.16 + (z - 0.1) * 0.72) for x, z in shape]
                    patch(m, inner, (PALE_LIGHT, PALE_GOLD)[k % 2], y=0.014 * (k % 2) - 0.03, thick=0.007)
            m.slab([(0.25 * math.cos(a), 0.23 * math.sin(a)) for a in (math.pi * k / 16 for k in range(17))], 0.06, PALE_GOLD)
            m.tube([(0.25 * math.cos(a), 0, 0.23 * math.sin(a)) for a in (math.pi * k / 16 for k in range(17))], 0.018, PALE_LIGHT, sides=8)
            for k in range(5):
                a = math.pi * (k + 0.5) / 5
                with m.at(0.18 * math.cos(a), -0.004, 0.165 * math.sin(a)):
                    m.ball(0.024, PALE_DARK, sides=10)
                    with m.at(0, -0.012):
                        m.ball(0.017, "#fff6c8", sides=8, material="glow")
            m.tube([(0, -0.02, 0.03), (-0.075, -0.02, 0.125)], 0.01, "#5e4a1c", sides=5)
            with m.at(0, -0.02, 0.03):
                m.ball(0.03, PALE_LIGHT, sides=10)
    with m.at(*buttons):  # up and down
        m.box(0.12, 0.035, 0.26, "#c9c8b4", bevel=0.008)
        for z, s in ((0.17, 1), (0.08, -1)):
            patch(m, [(-0.03, z - s * 0.02), (0.03, z - s * 0.02), (0, z + s * 0.03)][::s], "#4a4a40", y=-0.018)
    wide, deep = mat_size
    with m.at(0, -0.17 - deep / 2):
        m.box(wide, deep, 0.014, mat, bevel=0.006)
        with m.at(z=0.0135):
            f.flat(m, wide - 0.14, deep - 0.12, mixed(mat, "#a8b0cc", 0.16))
