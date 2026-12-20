"""Thatched beach hut on bamboo posts, with surfboards leaning beside it."""

import math

from lib import curve

THATCH = ("#cda145", "#c2983d", "#b48a35")
BAMBOO = "#dcbc62"
JOINT = "#b08d3c"
WALL = "#b08a4c"
INSIDE = "#6f5228"
WOOD = "#8b5a2c"


def thatch(m, r, low, top_r, high, color, turn: float = 0):
    """One ragged tier of the roof: a cone whose lower edge is cut in points."""
    n = m.q(72, 20)

    def ring(radius, z, jag):
        points = []
        for k in range(n):
            a = 2 * math.pi * (k + turn) / n
            out = k % 2
            points.append(
                (
                    radius * (1 - 0.03 * out) * math.cos(a),
                    0.86 * radius * (1 - 0.03 * out) * math.sin(a),
                    z + jag * out * (0.7 + 0.3 * math.sin(k * 2.3)),
                )
            )
        return points

    m.loft([ring(r * 0.9, low + 0.1, 0), ring(r, low, 0.07), ring(top_r, high, 0)], color)


def bamboo(m, height):
    m.cyl(0.05, height, BAMBOO, sides=m.q(16, 6))
    for i in range(1, 4):
        with m.at(z=height * i / 4 - 0.012):
            m.cyl(0.058, 0.024, JOINT, sides=m.q(16, 6))


def outline(m, wide, tall, inset=0):
    """A surfboard standing on its tail."""
    half = curve(
        [
            (0.0, 0, inset),
            (wide * 0.3 - inset, 0, tall * 0.08 + inset / 2),
            (wide / 2 - inset, 0, tall * 0.42),
            (wide * 0.33 - inset, 0, tall * 0.8),
            (0.0, 0, tall - inset),
        ],
        m.q(24, 7),
    )
    right = [(x, z) for x, _, z in half]
    return right + [(-x, z) for x, z in reversed(right[1:-1])]


def board(m, color, wide=0.34, tall=1.25):
    m.slab(outline(m, wide, tall), 0.04, color, back_face=True)


def oval(a, b, n):
    return [(a * math.cos(2 * math.pi * k / n), b * math.sin(2 * math.pi * k / n)) for k in range(n)]


def sign(m):
    n = m.q(40, 14)
    m.slab(oval(0.47, 0.27, n), 0.07, "#e3cd92", back_face=True)
    with m.at(y=-0.012):
        m.slab(oval(0.4, 0.2, n), 0.05, "#4f3b17")
        m.text("SURF", 0.2, "#f3d066", depth=0.025, bold=0.03, width=0.56)
    for x in (-0.3, 0.3):  # rope holding it to the bamboo
        for z in (-0.2, 0.2):
            with m.at(x, -0.03, z, lean=45 if x * z > 0 else -45):
                m.box(0.04, 0.03, 0.12, WOOD)


def build(m):
    with m.at(0.5, 0.15):
        # Floor, back and sides; the front is open.
        m.box(1.42, 1.22, 0.06, "#a7a5a3", bevel=0.015)
        with m.at(0, 0.44, 0.06):
            m.box(1.2, 0.12, 0.86, WALL)
            with m.at(y=-0.064):
                m.box(1.1, 0.02, 0.84, INSIDE)
        for side in (-1, 1):
            with m.at(side * 0.57, 0.02, 0.06):
                m.box(0.1, 0.9, 0.86, WALL)
                # Round window with crossed bars.
                with m.at(side * 0.05, 0.08, 0.5, turn=side * 90):
                    n = m.q(32, 10)
                    with m.at(y=-0.03):
                        m.slab(oval(0.2, 0.2, n), 0.04, WOOD)
                    with m.at(y=-0.035):
                        m.slab(oval(0.155, 0.155, n), 0.03, "#fdf2a0", material="glow")
                    for lean in (45, -45):
                        with m.at(y=-0.045, lean=lean), m.at(z=-0.16):
                            m.box(0.025, 0.02, 0.32, WOOD)
            with m.at(side * 0.58, -0.5, 0.06):
                bamboo(m, 0.9)
        # A work table with wax and a bottle.
        with m.at(0.05, 0.16, 0.06):
            for x in (-0.28, 0.28):
                with m.at(x):
                    m.box(0.05, 0.2, 0.28, WOOD)
            with m.at(z=0.28):
                m.box(0.72, 0.28, 0.045, "#c48a45", bevel=0.01)
            with m.at(-0.22, 0, 0.325):
                m.cyl(0.035, 0.12, "#8fd3ef", sides=m.q(16, 6))
                with m.at(z=0.12):
                    m.cyl(0.018, 0.04, "#ffffff", sides=m.q(12, 5))
            with m.at(0.1, 0, 0.325):
                m.box(0.14, 0.08, 0.05, "#e98cae", bevel=0.01)
        with m.at(0.28, 0.34, 0.5):  # wetsuit on the wall
            m.box(0.2, 0.05, 0.3, "#5b7f97", top=(1.2, 1), bevel=0.015)
            with m.at(z=0.3):
                m.box(0.1, 0.05, 0.06, "#f2c230")

        # Roof: three ragged tiers and crossed sticks on top.
        with m.at(z=0.84):
            thatch(m, 0.97, 0.0, 0.62, 0.42, THATCH[2])
            thatch(m, 0.74, 0.28, 0.38, 0.68, THATCH[1], turn=0.5)
            thatch(m, 0.5, 0.56, 0.06, 1.0, THATCH[0])
            for lean, tilt in ((28, 8), (-26, -10), (4, 24)):
                with m.at(z=0.9, lean=lean, tilt=tilt):
                    m.cyl(0.022, 0.26, "#e2c98c", sides=m.q(12, 5))
        with m.at(0, -0.72, 1.2, tilt=-8):
            sign(m)
        for x in (-0.22, 0.22):
            with m.at(x, -0.69, 1.1, tilt=-60):
                m.cyl(0.025, 0.3, BAMBOO, sides=m.q(10, 5))

        # Straw mat.
        with m.at(0.02, -0.8, turn=-6):
            strips = m.q(9, 5)
            for i in range(strips):
                with m.at(0.7 * ((i + 0.5) / strips - 0.5)):
                    m.box(0.7 / strips, 0.3, 0.035, ("#e6c06a", "#d0a44c")[i % 2])

    # Boards stuck in the snow on the left.
    with m.at(-0.62, 0.2, 0, tilt=-12, lean=5):
        board(m, "#e0301e", 0.38, 1.42)
        with m.at(y=-0.006):
            flame = [
                (0.0, 0.1),
                (0.11, 0.32),
                (0.07, 0.5),
                (0.13, 0.66),
                (0.05, 0.78),
                (0.06, 1.0),
                (0.0, 1.22),
                (-0.06, 0.96),
                (-0.03, 0.8),
                (-0.12, 0.7),
                (-0.06, 0.52),
                (-0.11, 0.34),
            ]
            m.slab(flame, 0.02, "#f9a01b")
            with m.at(y=-0.005):
                m.slab([(0.0, 0.16), (0.06, 0.34), (0.03, 0.56), (0.0, 0.8), (-0.04, 0.56), (-0.06, 0.34)], 0.02, "#fbe14a")
    with m.at(-1.06, -0.14, 0, tilt=-14, lean=-9):
        board(m, "#ee6f8e", 0.36, 1.2)
        with m.at(y=-0.006):
            m.slab([(-0.012, 0.06), (0.012, 0.06), (0.012, 1.12), (-0.012, 1.12)], 0.02, "#f9b7c6")
        for x, z in ((0.06, 0.86), (-0.07, 0.58), (0.07, 0.36)):
            with m.at(x, -0.012, z):
                petals = 5
                points = []
                for k in range(petals * 2):
                    r = 0.06 if k % 2 == 0 else 0.025
                    a = math.pi * k / petals + math.pi / 2
                    points.append((r * math.cos(a), r * math.sin(a)))
                m.slab(points, 0.015, "#ffffff")
    with m.at(-0.84, 0.16):
        m.bush(0.9, 0.2, 0.22, color="#4f8a5e", light="#eef6f4", seed=1)
    # One more lying flat, freshly waxed.
    with m.at(-0.82, -0.62, 0.1, turn=14):
        with m.at(0.55, 0, 0, turn=0, lean=-90), m.at(turn=90):
            board(m, "#f5e02c", 0.32, 1.1)
            with m.at(0, -0.006):
                m.slab(outline(m, 0.1, 0.9, 0), 0.02, "#c9242b")
        for x in (-0.25, 0.25):
            with m.at(x, 0, -0.1):
                m.box(0.06, 0.26, 0.09, WOOD)
