"""Three-tiered hall with dark tiled roofs, gold fish on the corners and red lanterns by the door."""

import math

TILE = "#414a5e"
TILE_LIGHT = "#56617a"
RIDGE = "#2c313d"
CREAM = "#d9cbb8"
CREAM_LIGHT = "#efe7da"
WOOD = "#8c4f3d"
WOOD_DARK = "#6a382b"
GOLD = "#e9c13c"
STONE = "#757780"
SCREEN = "#fdfcf2"
GROUND = 1.0  # height of the ground floor


def hip_roof(m, w, d, rise, top_w, top_d, rows):
    """A roof sweeping out to corners that turn up, with rows of tiles."""
    n = m.q(10, 3)  # points along each side
    steps = m.q(10, 2)

    def ring(t, grow=0.0, lift=0.0):
        """t runs from the eave (0) to the top (1)."""
        half_w = (w + (top_w - w) * t) / 2 + grow
        half_d = (d + (top_d - d) * t) / 2 + grow
        height = rise * (0.45 * t + 0.55 * t * t) + lift
        curl = 0.16 * (1 - t) ** 3
        points = []
        for (x1, y1), (x2, y2) in (((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)), ((-1, -1), (1, -1))):
            for k in range(n):
                s = k / n
                corner = abs(2 * s - 1) ** 4
                points.append(((x1 + (x2 - x1) * s) * half_w, (y1 + (y2 - y1) * s) * half_d, height + curl * corner))
        return points

    levels = [i / steps for i in range(steps + 1)]
    under = [(x * 0.9, y * 0.9, z - 0.02) for x, y, z in ring(0)]
    m.loft([under, [(x, y, z - 0.05) for x, y, z in ring(0)], *(ring(t) for t in levels)], TILE)
    for i in range(rows):  # overlapping courses
        t = i / rows
        a, b = ring(t, 0.012, 0.015), ring(t + 0.75 / rows, 0.004, 0.02)
        m.sheet([[*a, a[0]], [*b, b[0]]], TILE_LIGHT if i % 2 else "#4b556b")
    for corner in range(4):
        line = [ring(t, 0.01, 0.03)[corner * n] for t in levels]
        m.tube(line, 0.035, RIDGE, sides=m.q(10, 4))
        x, y, z = line[0]
        with m.at(x * 1.0, y * 1.0, z - 0.01):
            m.ball(0.055, GOLD, sides=m.q(20, 5))


def screens(m, w, h, panels):
    """Paper screens with a wooden lattice, facing -Y, centered on their bottom edge."""
    m.box(w, 0.05, h, WOOD_DARK)
    one = w / panels
    for i in range(panels):
        with m.at(-w / 2 + one * (i + 0.5), -0.01, h * 0.1):
            m.box(one * 0.9, 0.05, h * 0.8, SCREEN, material="glow")
            for k in range(1, m.q(5, 2)):
                with m.at(one * 0.9 * (k / m.q(5, 2) - 0.5), -0.006):
                    m.box(0.012, 0.05, h * 0.8, "#4a3a34")
            for k in range(1, m.q(4, 1)):
                with m.at(0, -0.004, h * 0.8 * k / m.q(4, 2)):
                    m.box(one * 0.9, 0.05, 0.012, "#4a3a34")


def fish(m, side):
    """A leaping gold fish, tail in the air. Its head points to the middle of the roof."""
    path = [(-0.1, 0, 0.05), (0.0, 0, 0.05), (0.08, 0, 0.1), (0.1, 0, 0.2), (0.07, 0, 0.28)]
    sizes = (0.045, 0.07, 0.06, 0.04, 0.02)
    n = m.q(16, 5)
    rings = []
    for i, ((x, y, z), r) in enumerate(zip(path, sizes)):
        ahead, behind = path[min(i + 1, 4)], path[max(i - 1, 0)]
        a = math.atan2(ahead[2] - behind[2], ahead[0] - behind[0])
        ring = []
        for k in range(n):
            b = 2 * math.pi * k / n
            ring.append((side * (x - r * math.cos(b) * math.sin(a)), y + r * 0.7 * math.sin(b), z + r * math.cos(b) * math.cos(a)))
        rings.append(ring if side < 0 else ring[::-1])
    m.loft(rings, GOLD, smooth=True)
    tail = [(0.07, 0.26), (0.17, 0.33), (0.09, 0.33), (0.07, 0.4), (0.03, 0.33), (-0.05, 0.34)]
    outline = [(side * x, z) for x, z in tail]
    with m.at(y=-0.012):
        m.slab(outline if side > 0 else outline[::-1], 0.024, GOLD, back_face=True)


def lantern(m):
    m.lathe([(0.07, 0), (0.15, 0.05), (0.17, 0.11), (0.15, 0.17), (0.07, 0.22)], "#b3242b", sides=m.q(28, 8), material="glow")
    for z in (-0.03, 0.21):
        with m.at(z=z):
            m.cyl(0.07, 0.04, "#d9d9d9", sides=m.q(20, 8))
    with m.at(0, -0.02, -0.32):
        m.box(0.1, 0.012, 0.29, "#f5ecc9")


def build(m):
    # Stone terrace.
    m.box(2.94, 2.94, 0.1, STONE, bevel=0.02)
    with m.at(0, -1.3, 0):
        m.box(1.0, 0.3, 0.06, "#8a8c95")
    with m.at(0, 0.2, 0.1):
        w, d = 2.3, 1.8
        front = -d / 2
        # Ground floor: plaster on a stone foot.
        m.box(w, d, GROUND, CREAM)
        for turn, half, away in ((0, w / 2, d / 2), (180, w / 2, d / 2), (90, d / 2, w / 2), (-90, d / 2, w / 2)):
            with m.at(turn=turn):
                count = m.q(7, 4)
                for i in range(count):
                    x = -half + 2 * half * (i + 0.5) / count
                    if turn == 0 and abs(x) < 0.4:
                        continue
                    with m.at(x, -away, 0):
                        m.box(
                            2 * half / count * 0.96,
                            0.12,
                            0.26 + 0.05 * math.sin(i * 2.2 + turn),
                            ("#6b6d76", "#7d7f88", "#5f616a")[i % 3],
                            bevel=0.04,
                            top=(0.85, 0.6),
                        )
                for x in (-half + 0.03, half - 0.03):
                    with m.at(x, -away):
                        m.box(0.08, 0.06, GROUND, WOOD)
                if turn:
                    with m.at(0, -away, 0.36):
                        screens(m, 1.1, 0.36, 3)

        # Door.
        with m.at(0, front):
            with m.at(y=-0.1):
                m.box(0.8, 0.28, 0.07, "#a9b0a4", bevel=0.01)
            m.box(0.8, 0.12, GROUND, WOOD)
            with m.at(y=-0.03, z=0.07):
                m.door(0.6, 0.74, WOOD_DARK, "#b57c68", pane="#3a2a26", leaves=2, glass=(0.6, 0.22), handle=WOOD_DARK)
            for x in (-0.28, 0, 0.28):
                with m.at(x, -0.07, 0.92, tilt=90):
                    m.cyl(0.05, 0.03, GOLD, sides=m.q(20, 8))
        for side in (-1, 1):
            with m.at(side * 0.56, front - 0.19, 0.6):
                lantern(m)
            with m.at(side * 0.86, front - 0.2, 0):
                m.box(0.72, 0.3, 0.06, "#c9ccc4", bevel=0.015)
                with m.at(z=0.04):
                    m.bush(0.68, 0.26, 0.17, color="#4f8a5a", light="#9fd09a", seed=side)

        with m.at(z=GROUND - 0.82):
            upper_floors(m, w, d)


def upper_floors(m, w, d):
    # First roof, a band of screens, then the second roof.
    with m.at(z=GROUND):
        m.box(w + 0.12, d + 0.12, 0.06, WOOD_DARK)
    with m.at(z=0.86):
        hip_roof(m, 2.8, 2.36, 0.22, 2.1, 1.6, 2)
    with m.at(z=1.08):
        m.box(2.1, 1.6, 0.34, CREAM)
        for turn, wide, away in ((0, 2.02, 0.8), (180, 2.02, 0.8), (90, 1.5, 1.05), (-90, 1.5, 1.05)):
            with m.at(turn=turn), m.at(y=-away, z=0.02):
                screens(m, wide, 0.27, 4)
    with m.at(z=1.39):
        hip_roof(m, 2.74, 2.26, 0.52, 1.3, 1.0, m.q(4, 3))
    for side in (-1, 1):
        with m.at(side * 0.98, -0.45, 1.68):
            fish(m, side)

    # Second storey with the front gable.
    with m.at(z=1.86):
        m.box(1.24, 0.94, 0.42, CREAM)
        for turn, wide, away in ((180, 0.9, 0.47), (90, 0.7, 0.62), (-90, 0.7, 0.62)):
            with m.at(turn=turn), m.at(y=-away, z=0.1):
                screens(m, wide, 0.24, 3)
    with m.at(0, -0.62, 1.6):
        m.box(1.12, 0.5, 0.3, CREAM)
        with m.at(y=-0.25, z=0.04):
            screens(m, 1.06, 0.22, 3)
        with m.at(y=-0.25, z=0.3):
            m.slab([(-0.56, 0), (0.56, 0), (0, 0.3)], 0.5, CREAM_LIGHT)
            with m.at(0, -0.01, 0.12, tilt=90):
                m.cyl(0.075, 0.02, WOOD, sides=m.q(24, 8))
                m.cyl(0.05, 0.028, CREAM_LIGHT, sides=m.q(24, 8))
        for side in (-1, 1):
            top, low, tip = (0, 0.68), (side * 0.48, 0.38), (side * 0.78, 0.31)
            outline = [tip, low, top, (0, 0.6), (side * 0.46, 0.31), (side * 0.78, 0.24)]
            with m.at(y=-0.34):
                m.slab(outline[::-1] if side > 0 else outline, 0.66, TILE)
                m.tube([(side * 0.8, -0.005, 0.31), (side * 0.48, -0.005, 0.38), (0, -0.005, 0.69)], 0.036, RIDGE, sides=m.q(10, 5))
                with m.at(side * 0.8, 0, 0.29):
                    m.ball(0.05, GOLD, sides=m.q(20, 6))

    # Third roof and the little tower on top.
    with m.at(z=2.26):
        hip_roof(m, 1.76, 1.46, 0.32, 0.8, 0.62, m.q(3, 2))
    for side in (-1, 1):
        with m.at(side * 0.64, -0.28, 2.42):
            fish(m, side)
    with m.at(z=2.54):
        m.box(0.78, 0.6, 0.26, CREAM)
        for turn, wide, away in ((0, 0.66, 0.3), (180, 0.66, 0.3), (90, 0.48, 0.39), (-90, 0.48, 0.39)):
            with m.at(turn=turn), m.at(y=-away, z=0.03):
                screens(m, wide, 0.2, 2)
    with m.at(z=2.78):
        hip_roof(m, 1.3, 1.1, 0.5, 0.16, 0.1, m.q(4, 2))
        with m.at(z=0.5):
            m.lathe([(0.07, 0), (0.09, 0.06), (0.03, 0.12), (0.03, 0.2), (0, 0.26)], GOLD, sides=m.q(20, 8))
