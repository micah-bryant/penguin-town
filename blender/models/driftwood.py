"""A bleached log washed up on the shore, with a few loose planks. The planks are flat enough to walk over."""

import math

PALE = "#cfc5b4"
PALE_LIGHT = "#e4dccd"
GREY = "#a89d8d"
PLANK = "#c9b594"
PLANK_LIGHT = "#d9c8aa"


def bleached(face):
    return PALE_LIGHT if face.normal.z > 0.55 else PALE if face.normal.z > -0.2 else GREY


def limb(m, points, sides):
    """A crooked limb through points of (x, y, z, radius), lying mostly along X."""
    rings = []
    for x, y, z, r in points:
        angles = [math.tau * k / sides for k in range(sides)]
        rings.append([(x, y + r * math.cos(a), z + r * (1 + 0.12 * math.sin(2 * a + x * 4)) * math.sin(a)) for a in angles])
    m.loft(rings, bleached)


def build(m):
    sides = m.q(14, 7)
    with m.at(0, 0.12, turn=8):
        limb(
            m,
            [
                (-0.64, 0, 0.12, 0.1),
                (-0.52, 0.01, 0.13, 0.115),
                (-0.15, 0.05, 0.12, 0.1),
                (0.25, 0, 0.1, 0.082),
                (0.5, 0.05, 0.12, 0.06),
                (0.72, 0.03, 0.17, 0.028),
            ],
            sides,
        )
        limb(m, [(0.08, 0.0, 0.14, 0.05), (0.24, -0.06, 0.26, 0.034), (0.4, -0.05, 0.33, 0.014)], m.q(10, 5))
        limb(m, [(-0.36, 0.05, 0.17, 0.04), (-0.24, 0.13, 0.27, 0.02)], m.q(10, 5))
    for x, y, turn, length, color in ((-0.32, -0.16, -12, 0.6, PLANK), (0.36, -0.14, 19, 0.5, PLANK_LIGHT), (0.02, -0.36, 5, 0.44, PLANK)):
        with m.at(x, y, turn=turn):
            m.box(length, 0.1, 0.018, lambda f, top=color: top if f.normal.z > 0.5 else GREY)
            for end in (-1, 1):  # nail holes
                with m.at(end * (length / 2 - 0.05), 0, 0.018):
                    m.box(0.014, 0.014, 0.001, GREY)
