"""Brick schoolhouse: a clock tower with a teal roof over grand steps, and a wing on each side."""

import math

from lib import GLASS, curve

BRICK = "#a8693c"
BRICK_DARK = "#86502c"
STONE = "#cfcabd"
STONE_DARK = "#aaa598"
TEAL = "#4a9c8d"
TEAL_DARK = "#357a70"
RAIL, RAIL_DARK = "#c3c8d2", "#8a909c"


def column(m, height):
    m.box(0.2, 0.2, 0.06, STONE_DARK)
    with m.at(z=0.06):
        m.cyl(0.075, height - 0.12, STONE, top=0.065, sides=m.q(24, 8))
    with m.at(z=height - 0.06):
        m.box(0.2, 0.2, 0.06, STONE)


def hipped(m, w, d, h, over=0.12):
    """Ribbed metal roof sloping up from all four sides."""
    top = ((w - d * 0.75) / w, 0.25)
    m.box(w + over * 2, d + over * 2, 0.06, STONE)
    with m.at(z=0.06):
        m.box(w + over * 2, d + over * 2, h, lambda f: TEAL if abs(f.normal.y) > abs(f.normal.x) else TEAL_DARK, top=top)
        count = m.q(9, 5)
        for i in range(count):
            x, y = (w + over * 2) * ((i + 0.5) / count - 0.5), d / 2 + over
            for side in (-1, 1):
                m.tube([(x, side * y, 0.005), (x * top[0], side * y * top[1], h)], 0.018, TEAL_DARK, sides=m.q(6, 3))


def arcade(m):
    """Stone arches along the front of a wing."""
    n = m.q(12, 5)
    with m.at(0, -1.06):
        for x in (-0.54, -0.02, 0.5):
            with m.at(x):
                column(m, 0.5)
        for x in (-0.28, 0.24):
            arc = [math.pi * k / n for k in range(n + 1)]
            outline = [(0.26 * math.cos(a), 0.26 * math.sin(a)) for a in arc] + [
                (0.17 * math.cos(a), 0.17 * math.sin(a)) for a in reversed(arc)
            ]
            with m.at(x, -0.07, 0.48):
                m.slab(outline, 0.16, STONE, back_face=True)
        with m.at(-0.02, 0.04, 0.74):
            m.box(1.26, 0.34, 0.07, STONE_DARK)


def build(m):
    with m.at(0, 0.2):
        # Wings.
        for side in (-1, 1):
            with m.at(side * 1.18, 0.15):
                m.box(1.3, 1.7, 0.92, BRICK)
                m.box(1.36, 1.76, 0.14, STONE_DARK)
                with m.at(z=0.92):
                    hipped(m, 1.3, 1.7, 0.42)
                for x in (-0.32, 0.32):
                    with m.at(x, -0.85, 0.28):
                        m.window(0.3, 0.46, STONE, pane=GLASS, bars=(1, 1), arch=0.14, border=0.06, sill=STONE)
                    with m.at(x, 0.85, 0.28, turn=180):
                        m.window(0.3, 0.46, STONE, pane=GLASS, bars=(1, 1), border=0.05)
                for y in (-0.45, 0.1, 0.6):
                    with m.at(side * 0.65, y, 0.28, turn=90 * side):
                        m.window(0.26, 0.46, STONE, pane=GLASS, bars=(1, 1), border=0.05)
                if side < 0:
                    arcade(m)
                    continue
                with m.at(side * 0.02, -0.96):
                    m.box(1.06, 0.16, 0.12, "#9a5a48")
                    with m.at(z=0.1):
                        m.bush(1.0, 0.16, 0.14, seed=side)

        # Clock tower.
        with m.at(0, 0.0):
            m.box(1.12, 1.12, 2.5, BRICK)
            for x in (-0.54, 0.54):
                for y in (-0.54, 0.54):
                    for i in range(m.q(10, 6)):
                        step = 2.4 / m.q(10, 6)
                        with m.at(x, y, 0.1 + i * step):
                            m.box(0.2, 0.2, step * 0.55, STONE_DARK if i % 2 else BRICK_DARK)
            with m.at(z=2.48):
                m.box(1.36, 1.36, 0.16, STONE, bevel=0.02)
            with m.at(z=2.64):
                m.box(1.42, 1.42, 0.62, lambda f: TEAL if abs(f.normal.y) > abs(f.normal.x) else TEAL_DARK, top=(0.16, 0.16))
            with m.at(z=3.26):
                m.box(0.28, 0.28, 0.06, STONE)
                with m.at(z=0.06):
                    m.cyl(0.02, 0.26, "#d8b23c", sides=m.q(10, 5))
            for turn in (0, 90, 180, 270):
                with m.at(turn=turn), m.at(0, -0.56, 2.12):
                    with m.at(tilt=90):
                        m.cyl(0.27, 0.06, TEAL, sides=m.q(40, 14))
                        with m.at(z=0.06):
                            m.cyl(0.22, 0.015, "#f5f7f2", sides=m.q(40, 14), material="glow")
                    for lean, size in ((62, 0.17), (-32, 0.12)):
                        with m.at(0, -0.085, 0, lean=lean):
                            m.box(0.025, 0.012, size, "#2f3138")

        # Portico with the name on it, and steps down to the street.
        with m.at(0, -0.78, 0.42):
            m.box(1.16, 0.56, 0.02, STONE_DARK)
            for x in (-0.46, 0.46):
                with m.at(x, -0.16):
                    column(m, 0.72)
            with m.at(0, 0.23, 0.02):
                m.door(0.52, 0.6, STONE, "#5d6068", pane=GLASS, leaves=2, glass=(0.6, 0.6), handle="#e0b63c")
            with m.at(z=0.72):
                m.box(1.26, 0.6, 0.18, STONE, bevel=0.01)
                with m.at(y=-0.3, z=0.09):
                    m.text("SCHOOL", 0.12, "#5b4a2a", depth=0.015, bold=0.03, width=0.8)
            with m.at(0, -0.3, 0.9):
                m.slab([(-0.68, 0), (0.68, 0), (0, 0.36)], 0.6, STONE, back_face=True)
                with m.at(y=-0.012):
                    m.slab([(-0.5, 0.04), (0.5, 0.04), (0, 0.3)], 0.02, "#8f8a7c")
                with m.at(0, -0.04, 0.09):  # a graduation cap
                    m.slab([(-0.07, 0), (0.07, 0), (0.07, 0.07), (-0.07, 0.07)], 0.03, "#b8922f")
                    with m.at(y=-0.01, z=0.06):
                        m.slab([(0, -0.02), (0.14, 0.04), (0, 0.1), (-0.14, 0.04)], 0.03, "#e0b63c")
        with m.at(0, -0.8):
            m.box(1.2, 0.6, 0.42, STONE_DARK)
            for i in range(5):
                with m.at(0, -0.34 - i * 0.08):
                    m.box(0.78, 0.1, 0.42 - (i + 0.6) * 0.076, STONE if i % 2 == 0 else "#bdb8aa")
            # A handrail down the middle, on three posts.
            steps = [(y, 0.42 - (i + 0.6) * 0.076) for y, i in ((-0.36, 0), (-0.53, 2), (-0.7, 4))]
            for y, z in steps:
                with m.at(0, y, z - 0.02):
                    m.cyl(0.026, 0.05, RAIL_DARK, sides=m.q(16, 6))
                m.tube([(0, y, z), (0, y, z + 0.23)], 0.014, RAIL, sides=m.q(10, 5))
            (y1, z1), _, (y2, z2) = steps
            m.tube(
                [(0, y1 + 0.09, z1 + 0.21), (0, y1, z1 + 0.24), (0, y2, z2 + 0.24), (0, y2 - 0.03, z2 + 0.2)], 0.017, RAIL, sides=m.q(10, 5)
            )
            # Side walls sweeping down along the steps.
            sweep = curve([(-0.78, 0, 0.16), (-0.66, 0, 0.17), (-0.5, 0, 0.3), (-0.36, 0, 0.46), (-0.26, 0, 0.5)], m.q(20, 7))
            for side in (-1, 1):
                with m.at(side * 0.46 + 0.07, 0, turn=90):
                    m.slab([(-0.26, 0), *((y, z) for y, _, z in reversed(sweep)), (-0.78, 0)][::-1], 0.14, STONE, back_face=True)
        # Flag.
        with m.at(-0.78, -1.06):
            m.cyl(0.02, 1.75, "#c9ced4", sides=m.q(10, 5))
            with m.at(z=1.76):
                m.ball(0.04, "#e0b63c", sides=m.q(12, 5))
            with m.at(0, 0, 1.36):
                m.slab(
                    [(-0.02, 0), (-0.02, 0.3), (-0.2, 0.34), (-0.42, 0.28), (-0.42, 0.0), (-0.2, 0.05)][::-1],
                    0.015,
                    "#cc3333",
                    back_face=True,
                )
