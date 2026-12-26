"""What a stage or a club is made of: loudspeakers, colored spotlights, scaffolding and neon, and colors in the light of lamps.
Things stand on the origin and face -Y unless said otherwise."""

import math

from rough import mixed


def lit(color, x, y, lamps):
    """The color where some lamps shine, each as (x, y, its color, how far it reaches)."""
    for lamp_x, lamp_y, light, reach in lamps:
        color = mixed(color, light, 0.8 * math.exp(-(((x - lamp_x) ** 2 + (y - lamp_y) ** 2) / reach**2)))
    return color


def shades(top, side):
    """A color for what faces up, and another one for the rest."""
    return lambda face: top if face.normal.z > 0.5 else side


def grid(x1, x2, y1, y2, step):
    """Rows of points over a rectangle, no further apart than `step`."""
    across, along = math.ceil((x2 - x1) / step), math.ceil((y2 - y1) / step)
    return [[(x1 + (x2 - x1) * i / across, y1 + (y2 - y1) * j / along) for i in range(across + 1)] for j in range(along + 1)]


def oval(rx, ry, a1=0.0, a2=360.0, count=24):
    """Points along a part of an oval, from one angle to another."""
    return [(rx * math.cos(a), ry * math.sin(a)) for a in (math.radians(a1 + (a2 - a1) * k / count) for k in range(count + 1))]


def neon(m, lines, color, r=0.012, y=0.0):
    """Glowing tubes before a wall that faces -Y, each along some points (x, z)."""
    for line in lines:
        m.tube([(x, y, z) for x, z in line], r, color, sides=6, material="glow")


def truss(m, start, end, high, color, count):
    """Two pipes, the one above the other, with a zigzag between them."""
    points = [tuple(a + (b - a) * k / count for a, b in zip(start, end, strict=True)) for k in range(count + 1)]
    for up in (0, high):
        m.tube([(x, y, z + up) for x, y, z in (points[0], points[-1])], 0.02, color, sides=8)
    m.tube([(x, y, z + high * (k % 2)) for k, (x, y, z) in enumerate(points)], 0.011, color, sides=6)


def lattice(m, x, y1, y2, light):
    """Scaffolding on a side wall: two posts in rubber feet with crossed bars between them, in the light of a lamp at its foot."""

    def color(point):
        return mixed(light, "#5a58a8", point.z / 1.1)

    for y in (y1, y2):
        with m.at(x, y):
            m.cyl(0.045, 0.13, "#26262c", top=0.04, sides=10)
        m.tube([(x, y, 0.1 + 0.2 * k) for k in range(10)], 0.024, color, sides=8, blend=True)
    for k in range(6):
        for a, b in ((y1, y2), (y2, y1)):
            m.tube([(x, a + (b - a) * t, 0.18 + 0.27 * (k + t)) for t in (0, 0.5, 1)], 0.012, color, sides=6, blend=True)


def loudspeaker(m, h, cones=((0.63, 0.2), (0.21, 0.12))):
    """A black cabinet facing -Y, with a large cone over a small one or others: how high up and how large each is, for its height. Its
    sides bulge."""
    w = h * 0.56
    front, back = -w * 0.42, w * 0.42

    def half(z):
        """How far its sides are from the middle, at a share of its height."""
        return w / 2 * (1 - 0.14 * abs((z - 0.55) / 0.55) ** 2)

    levels = [k / 10 for k in range(10)]
    outline = [(half(z), back * half(z) * 2 / w, z * h) for z in [*levels, 0.95]]
    outline += [(half(1) * k, back * k * 0.86, z * h) for k, z in ((0.985, 0.98), (0.93, 1.0))]  # its rounded top edge
    m.loft(
        [
            [(x * wide, front * min(1, 0.3 + deep / back * 0.8) if y < 0 else deep, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for wide, deep, z in outline
        ],
        lambda face: "#656a74" if face.normal.z > 0.9 else "#747983" if face.normal.z > 0.2 else "#33363f",
    )
    with m.at(0, front * 0.02, h - 0.002):
        m.box(w * 0.68, w * 0.6, 0.006, "#4a4e56", bevel=0.003)
    with m.at(0, front * 0.97, h * 0.972):
        m.box(half(0.95) * 1.9, 0.02, 0.018, "#858a93", bevel=0.007)
    for s in (-1, 1):  # the frame follows the sides
        strip = [
            [(s * half(z) * a, y, z * h) for a, y in ((0.82, front), (0.82, front - 0.02), (0.97, front - 0.02), (0.99, front))][::s]
            for z in (0.02, *levels[1:], 0.96)
        ]
        m.loft(strip, lambda face: "#6a6e74" if face.normal.y < -0.7 else "#474a50")
        with m.at(0, front - 0.006, h * (0.02 if s < 0 else 0.9)):
            m.box(half(0.05 if s < 0 else 0.95) * 1.97, 0.034, h * (0.045 if s < 0 else 0.075), "#62656b", bevel=0.008)
    with m.at(0, front - 0.004, h * 0.05):
        m.box(w * 0.78, 0.01, h * 0.88, "#1f2126")
    for z, r in cones:
        r *= h
        with m.at(0, front - 0.009, h * z, tilt=90):

            def cone(face, r=r):
                x, y, _ = face.calc_center_median()
                far = math.hypot(x, y) / r
                if far > 0.8:
                    return "#7d828a" if far > 0.93 else "#aab0b8"
                if far > 0.7:
                    return "#2c2e34"
                if far > 0.36:  # the light falls into it from above
                    return mixed("#b9bec5", "#5c6068", 0.5 + 0.5 * y / math.hypot(x, y))
                return "#565a62" if far > 0.2 else "#33363d"

            dish = [(1, 0), (1, 0.1), (0.86, 0.13), (0.8, 0.1), (0.7, 0.07), (0.38, 0.01), (0.34, 0.07), (0.18, 0.11), (0, 0.11)]
            m.lathe([(a * r, b * r) for a, b in dish], cone, sides=20)
    for x in (-0.33, 0.33):
        for z in (0.09, 0.88):
            with m.at(x * w, front - 0.01, z * h, tilt=90):
                m.cyl(h * 0.012, 0.006, "#a8adb6", sides=6)


def spotlight(m, color, r):
    """A lamp with four flaps, shining at the viewer, on a yoke."""
    housing, pale = mixed(color, "#14142a", 0.6), mixed(color, "#ffffff", 0.3)
    m.tube(
        [(-r * 1.25, 0.02, 0), (-r * 1.25, 0.04, r * 0.9), (0, 0.05, r * 1.3), (r * 1.25, 0.04, r * 0.9), (r * 1.25, 0.02, 0)],
        r * 0.08,
        "#3a4250",
        sides=6,
    )
    m.tube([(0, 0.05, r * 1.3), (0, 0.32, r * 1.3)], r * 0.1, "#3a4250", sides=6)
    with m.at(tilt=56):
        with m.at(z=-r * 0.75):
            m.lathe(
                [
                    (r * 0.55, 0),
                    (r * 0.95, r * 0.35),
                    (r * 1.08, r * 0.75),
                    (r * 1.08, r * 0.85),
                    (r * 0.86, r * 0.87),
                    (r * 0.84, r * 0.76),
                ],
                housing,
                sides=16,
            )

        def glass(face):
            x, y, _ = face.calc_center_median()
            return pale if math.hypot(x, y) < r * 0.28 else color if math.hypot(x, y) < r * 0.7 else mixed(color, "#14142a", 0.3)

        m.lathe(
            [(r * 0.86, 0), (r * 0.7, r * 0.05), (r * 0.45, r * 0.12), (r * 0.2, r * 0.16), (0, r * 0.17)], glass, sides=16, material="glow"
        )
        for k in range(4):
            with m.at(turn=45 + k * 90), m.at(0, -r * 1.0, r * 0.08, tilt=30):
                flap = [(-r * 0.85, -r * 0.85), (r * 0.85, -r * 0.85), (r * 0.6, 0), (-r * 0.6, 0)]
                m.loft([[(x, y, z) for x, y in flap] for z in (0, 0.014)], shades(mixed(color, "#14142a", 0.35), housing))
