"""Brick playhouse: a lit marquee under a blue tiled roof, gold-footed columns and a ticket booth."""

import math

BRICK = "#a6452c"
BRICK_DARK = "#843420"
BRICK_LIGHT = "#bf5f42"
TILE = "#3a49b0"
TILE_LIGHT = "#5566cf"
RIDGE = "#c3c8d2"
GOLD = "#eab02a"
PAPER = "#fbf8d0"
INK = "#4a3a1e"
STONE = "#747884"


def mask(m):
    """A carnival mask, facing -Y."""
    half = m.q(20, 8)

    def outline(scale):
        """Two round eyepieces joined over the nose, with the outer corners swept up."""
        upper, lower = [], []
        for k in range(half + 1):
            x = math.cos(math.pi * k / half)  # right to left
            side = abs(x)
            tall = math.sqrt(1 - x * x)
            upper.append((0.44 * x * scale, (0.2 * tall + 0.1 * side - 0.05 * (1 - side) ** 2) * scale))
            lower.append((0.44 * x * scale, (-0.22 * tall * (0.55 + 0.45 * math.sin(math.pi * side) ** 0.5) + 0.1 * side) * scale))
        return upper + lower[-2:0:-1]

    m.slab(outline(1.08), 0.07, "#8c7f5c")
    with m.at(y=-0.02):
        m.slab(outline(1), 0.07, "#efe6c4")
    for side in (-1, 1):
        with m.at(side * 0.19, -0.028, 0.02, lean=side * -16):
            eye = [
                (0.105 * math.cos(2 * math.pi * k / m.q(20, 8)), 0.05 * math.sin(2 * math.pi * k / m.q(20, 8))) for k in range(m.q(20, 8))
            ]
            m.slab(eye, 0.03, "#2c2622")
    for z in (0.05, -0.06):
        m.tube([(0.4, 0.03, 0.04), (0.54, 0.03, 0.04 + z), (0.66, 0.03, z * 2.2)], 0.022, "#3a3438")


def lantern(m):
    m.tube([(0, 0.2, 0.1), (0, 0.1, 0.17), (0, 0.02, 0.15), (0, 0, 0.04)], 0.026, GOLD)
    profile = [(0.06, -0.31), (0.13, -0.25), (0.155, -0.14), (0.13, -0.03), (0.06, 0.03)]
    m.lathe(profile, "#f7a52c", sides=m.q(28, 8), material="glow")
    for z in (-0.35, 0.02):
        with m.at(z=z):
            m.cyl(0.065, 0.045, GOLD, sides=m.q(20, 8))


def build(m):
    w, d, h = 3.3, 2.2, 2.15
    with m.at(0, 0.27):
        front = -d / 2
        m.box(w, d, h, BRICK)
        m.box(w + 0.08, d + 0.08, 0.12, STONE)
        # Scattered bricks and corner piers.
        for i in range(m.q(34, 12)):
            side = (0, 90, 180, -90)[i % 4]
            half, away = (w / 2, d / 2) if side in (0, 180) else (d / 2, w / 2)
            with m.at(turn=side), m.at(half * 0.85 * math.sin(i * 2.3), -away, 0.25 + (i * 0.618 % 1) * 1.7):
                m.box(0.17, 0.015, 0.06, BRICK_DARK if i % 3 else BRICK_LIGHT)
        for x in (-1, 1):
            for y in (-1, 1):
                with m.at(x * (w / 2 - 0.06), y * (d / 2 - 0.06)):
                    m.box(0.22, 0.22, h, BRICK_DARK)
        with m.at(z=h):
            m.box(w + 0.16, d + 0.16, 0.1, "#c9593b", bevel=0.02)

        # Raised front wall with the name.
        with m.at(0, front + 0.18, h + 0.1):
            m.box(2.5, 0.36, 0.56, "#8f4630")
            with m.at(z=0.56):
                m.box(2.6, 0.44, 0.06, "#6f3423")
            with m.at(0.32, -0.19, 0.28):
                m.text("THEATER", 0.3, GOLD, depth=0.05, bold=0.035, width=1.72)
            with m.at(z=0.62):
                m.snow(2.72, 0.58, 0.16, drip=0.12, seed=2, detail=1.3)
        with m.at(0, 0.28, h + 0.1):
            m.snow(w + 0.04, d - 0.5, 0.16, drip=0.06, seed=8, detail=1.2)
        with m.at(-1.1, front - 0.1, h + 0.36, lean=-12):
            mask(m)

        # Marquee: three lit boards under a tiled roof.
        with m.at(0, front, 1.12):
            wide, side_w, reach = 1.7, 0.5, 0.42
            boards = [(-wide / 2 - side_w * 0.75, 0), (-wide / 2, -reach), (wide / 2, -reach), (wide / 2 + side_w * 0.75, 0)]

            def level(z, grow):
                return [(x * grow, y * grow if y else 0.02, z) for x, y in boards]

            m.loft([level(0, 1.02), level(0.06, 1.04)], "#5d616d")
            m.loft([level(0.06, 1.0), level(0.46, 1.06)], PAPER, material="glow")
            for (x1, y1), (x2, y2), lines in zip(boards, boards[1:], (("LIVE",), ("NOW ON STAGE", "THE SNOW SHOW"), ("TODAY",))):
                turn = math.degrees(math.atan2(y2 - y1, x2 - x1))
                with m.at((x1 + x2) / 2 * 1.03, (y1 + y2) / 2 * 1.03, 0.26, turn=turn):
                    for i, line in enumerate(lines):
                        with m.at(0, -0.016, (0.09 if i == 0 else -0.09) if len(lines) > 1 else 0):
                            m.text(line, 0.11 if len(lines) > 1 else 0.09, INK, depth=0.012, bold=0.02)
            for corner in level(0.06, 1.01):
                m.tube([corner, (corner[0] * 1.06, corner[1] * 1.06 if corner[1] > 0.1 or corner[1] < 0 else 0.02, 0.46)], 0.022, "#7a5a30")
            # Tiled roof curving out to upturned corners.
            eave, middle, top = level(0.45, 1.22), level(0.6, 1.0), level(0.9, 0.78)
            eave = [(x, y, z + (0.07 if abs(x) < 1.1 else 0.0)) for x, y, z in eave]
            m.loft([eave, middle, top], TILE)
            for a, b in zip(range(3), range(1, 4)):
                count = (4, 9, 4)[a] if m.full else (2, 7, 2)[a]
                for i in range(count):
                    t = (i + 0.5) / count
                    line = [tuple(p + (q - p) * t for p, q in zip(row[a], row[b])) for row in (eave, middle, top)]
                    m.tube([(x, y - 0.012, z + 0.02) for x, y, z in line], 0.035, TILE_LIGHT, sides=m.q(10, 3))
            for i in (1, 2):
                x, y, z = eave[i]
                tip = (x * 1.07, y * 1.07, z + 0.06)
                m.tube([tip, *((p[0], p[1] - 0.015, p[2] + 0.035) for p in (eave[i], middle[i], top[i]))], 0.04, RIDGE, sides=m.q(10, 5))
            with m.at(0, -0.17, 0.9):
                m.box(wide * 0.82, 0.4, 0.06, RIDGE, bevel=0.015)
                with m.at(z=0.06):
                    m.snow(wide * 0.8, 0.36, 0.07, drip=0.05, seed=5)

        # Columns with gold feet and tops, and lanterns.
        for side in (-1, 1):
            with m.at(side * 1.5, front - 0.16):
                m.cyl(0.12, 2.0, BRICK_LIGHT, sides=m.q(32, 8))
                m.lathe([(0.2, 0), (0.2, 0.08), (0.15, 0.12), (0.18, 0.18), (0.14, 0.24)], GOLD, sides=m.q(32, 8))
                with m.at(z=1.84):
                    m.lathe([(0.13, 0), (0.18, 0.06), (0.15, 0.12), (0.2, 0.2), (0.2, 0.26)], GOLD, sides=m.q(32, 8))
                with m.at(0, -0.26, 1.36):
                    lantern(m)

        # Doors with fan windows, either side of the ticket booth.
        for side in (-1, 1):
            with m.at(side * 0.9, front):
                with m.at(y=-0.12):
                    m.box(0.62, 0.34, 0.1, STONE, bevel=0.015)
                with m.at(z=0.1):
                    m.door(0.44, 0.68, "#b8472a", "#dba046", pane="#fff07a", glass=(0.66, 0.58), handle=INK)
                    n = m.q(16, 6)
                    fan = [(0.22 * math.cos(math.pi * k / n), 0.16 * math.sin(math.pi * k / n)) for k in range(n + 1)]
                    with m.at(0, -0.03, 0.74):
                        m.slab(fan, 0.06, "#fff07a", material="glow")
                    for a in (45, 90, 135):
                        t = math.radians(a)
                        m.tube(
                            [(0, -0.035, 0.74), (0.22 * math.cos(t), -0.035, 0.74 + 0.16 * math.sin(t))], 0.01, "#b8472a", sides=m.q(8, 4)
                        )
        with m.at(0, front - 0.12):
            m.box(0.66, 0.36, 0.98, "#b8472a")
            with m.at(y=-0.01):
                m.box(0.7, 0.4, 0.08, GOLD)
            with m.at(0, -0.18, 0.36):
                m.window(0.44, 0.36, "#8f3520", pane="#8d95a3", bars=(0, 0), border=0.03, depth=0.03)
                with m.at(0, -0.05, 0.0):
                    n = m.q(16, 6)
                    m.slab([(0.11 * math.cos(math.pi * k / n), 0.11 * math.sin(math.pi * k / n)) for k in range(n + 1)], 0.02, "#2d2f36")
            with m.at(0, -0.21, 0.3):
                m.box(0.58, 0.14, 0.04, "#5d616d")
            with m.at(0, -0.17, 0.82):
                m.box(0.68, 0.06, 0.2, "#6f3423")
                with m.at(y=-0.012, z=0.025):
                    m.box(0.62, 0.06, 0.15, PAPER, material="glow")
                with m.at(y=-0.043, z=0.1):
                    m.text("TICKETS", 0.09, INK, depth=0.01, width=0.52)

        for turn, x, y, shifts in ((90, w / 2, 0, (-0.5, 0.5)), (-90, -w / 2, 0, (-0.5, 0.5)), (180, 0, d / 2, (-0.9, 0, 0.9))):
            for shift in shifts:
                with m.at(x, y, 0.6, turn=turn), m.at(shift):
                    m.window(0.44, 0.8, "#d9a860", pane="#fff07a", bars=(1, 2), arch=0.2, sill="#d9a860")
