"""Snow-block dome with an arched way in, a wooden door and a tin chimney."""

import itertools
import math

WHITE = "#f7fbff"
BLUE = "#cfe2f8"
DEEP = "#8fc0ee"
WOOD = "#b4502e"
RADIUS = 0.82
SQUASH = 1.08  # height compared with the radius


def spot(r, around, up):
    """A point on a dome; angles in radians."""
    return (r * math.cos(up) * math.cos(around), r * math.cos(up) * math.sin(around), r * SQUASH * math.sin(up))


def block(m, a1, a2, u1, u2, seed):
    """One snow block, slightly rounded, sitting on the dome between two angles each way."""
    gap = 0.018
    steps = m.q(4, 1)
    outer = RADIUS * (1.035 + 0.012 * math.sin(seed * 5.1))

    def ring(r, pad):
        g = gap + pad
        low, high = u1 + g, u2 - g
        wide = g / max(0.25, math.cos((u1 + u2) / 2))
        left, right = a1 + wide, a2 - wide
        across = [left + (right - left) * k / steps for k in range(steps + 1)]
        return [spot(r, a, low) for a in across] + [spot(r, a, high) for a in reversed(across)]

    rows = [ring(RADIUS * 0.97, 0), ring(outer - 0.02, 0)]
    rows.append(ring(outer, m.q(0.025, 0.035)))
    # Open at the back, which is inside the dome: nobody can see it, and an island can hold a hundred igloos.
    m.loft(rows, lambda f: WHITE if f.normal.z > 0.45 else (BLUE if (seed % 3) else "#e3eefb"), open_ends=(True, False))


def build(m):
    with m.at(0, 0.14):
        # The gaps between the blocks show the darker dome inside.
        m.lathe(
            [
                (RADIUS * 0.985 * math.cos(a), RADIUS * 0.985 * SQUASH * math.sin(a))
                for a in (i * math.pi / 2 / m.q(12, 5) for i in range(m.q(12, 5)))
            ]
            + [(0, RADIUS * 0.985 * SQUASH)],
            DEEP,
            sides=m.q(48, 16),
        )
        rows = [0, 0.3, 0.6, 0.88, 1.13, 1.36]
        seed = 0
        for row, (u1, u2) in enumerate(itertools.pairwise(rows)):
            count = [13, 12, 10, 7, 5][row]
            for i in range(count):
                seed += 1
                a1 = 2 * math.pi * (i + 0.5 * (row % 2)) / count - math.pi / 2 - math.pi / count
                middle = a1 + math.pi / count
                if row < 1 and math.cos(middle + math.pi / 2) > 0.93:
                    continue  # the way in
                block(m, a1, a1 + 2 * math.pi / count, u1, u2, seed)
        with m.at(z=RADIUS * SQUASH * 0.965):
            m.lathe([(0.25, -0.02), (0.2, 0.035), (0, 0.055)], WHITE, sides=m.q(24, 8))

        # Chimney.
        with m.at(0.3, 0.1, 0.74, lean=10):
            m.cyl(0.055, 0.34, "#8a99a6", sides=m.q(20, 8))
            with m.at(z=0.36):
                m.lathe([(0.11, 0), (0.02, 0.08), (0, 0.08)], "#5f7480", sides=m.q(24, 8))

        # A window with orange curtains on each side.
        for turn in (90, -90):
            with m.at(turn=turn), m.at(0, -RADIUS * 0.86, 0.33, tilt=-20):
                m.window(0.26, 0.24, BLUE, pane="#fff2b8", bars=(0, 0), border=0.04, depth=0.1)
                for side in (-1, 1):
                    with m.at(side * 0.095, -0.115):
                        m.box(0.07, 0.02, 0.24, "#f7931e", top=(1.15, 1))
                for z, wide in ((-0.07, 0.38), (0.27, 0.36)):
                    with m.at(0, -0.06, z):
                        m.box(wide, 0.14, 0.07, WHITE, bevel=0.02)

    # The arched way in, built from two rows of blocks.
    inner, outer = 0.26, 0.38
    tall = 1.85  # height of the opening compared with its radius; a penguin has to fit through
    stones = 7
    for row, y in enumerate((-0.88, -0.71)):
        for i in range(stones):
            a1 = math.pi * i / stones + 0.02
            a2 = math.pi * (i + 1) / stones - 0.02
            steps = m.q(4, 1)
            arc = [a1 + (a2 - a1) * k / steps for k in range(steps + 1)]
            grow = 1 if row == 0 else 1.04
            outline = [(outer * grow * math.cos(a), outer * grow * tall * 0.86 * math.sin(a)) for a in arc]
            outline += [(inner * math.cos(a), inner * tall * math.sin(a)) for a in reversed(arc)]
            with m.at(y=y):
                m.slab(outline, 0.16 if row == 0 else 0.3, (WHITE, BLUE, "#e3eefb")[(i + row) % 3])
    n = m.q(20, 7)
    with m.at(y=-0.8):
        arch = [(inner * math.cos(math.pi * k / n), inner * tall * math.sin(math.pi * k / n)) for k in range(n + 1)]
        m.slab(arch, 0.06, WOOD)
        for x in (-0.135, -0.045, 0.045, 0.135):
            with m.at(x, -0.004):
                m.box(0.012, 0.03, inner * tall * math.sqrt(1 - (x / inner) ** 2) - 0.02, "#7c2f1a")
        with m.at(-0.02, -0.02, 0.2, lean=58), m.at(z=-0.02, x=0.02):
            m.box(0.3, 0.03, 0.035, "#7a5238")
        with m.at(0.17, -0.03, 0.2):
            m.ball(0.022, "#9fb3c4", sides=m.q(16, 6))
