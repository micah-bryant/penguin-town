"""Plants with leaves of their own, for every room: a bush, a hedge, a tall bush cut to a point, a fern, a plant with broad leaves,
earth and a painted pot.

Where they stand is up to `m.at`. What grows by chance comes from `seed`: plants with different ones differ.
"""

import math
from random import Random

from drawn import dot
from mathutils import Matrix, Vector, noise
from rough import mixed, patchy

# Each a dark and a light color.
LEAVES = ("#4a773f", "#a8d882")
PALE_LEAVES, DARK_LEAVES = ("#558544", "#b4e08e"), ("#2c5230", "#6c9a4e")  # for clumps beside each other
FERN = ("#1f6b35", "#2f9a48")


def bush(m, w, d, h, colors=LEAVES, seed=0, leaf=0.036, count=0, others=()):
    """A dense bush around the origin: a soft lumpy body under small pointed leaves, folded along their middle, that hang over each other
    like shingles, lighter toward its top. Its bottom is flat, a third of its height below the origin. `leaf` is how long its leaves are.
    Without a `count` of them, there are as many as cover it. `others` are bushes that this one grows into, each its middle and its size,
    all as (x, y, z): no leaves grow inside those."""
    dark, light = colors
    luck, turn = Random(seed), math.pi * (3 - math.sqrt(5))
    shift = Vector((seed * 5.3, seed * 1.7, 0.5))

    def at(out):
        """Where its surface is in some direction. It has a flat bottom."""
        far = 0.45 + 0.13 * noise.noise(out * 2.1 + shift) + 0.05 * noise.noise(out * 5 + shift)
        return Vector((w * far * out.x, d * far * out.y, h * far * max(out.z, -0.75)))

    def spherical(up, a):
        flat = math.sqrt(max(0, 1 - up * up))
        return Vector((flat * math.cos(a), flat * math.sin(a), up))

    rows = [[at(spherical(math.sin(math.pi * (k / 8 - 0.5)), math.tau * i / 14)) for i in range(14)] for k in range(1, 8)]
    under = mixed(dark, "#0c2412", 0.25)
    rings = [[at(Vector((0, 0, -1)))], *rows, [at(Vector((0, 0, 1)))]]
    m.loft(rings, lambda p: mixed(under, dark, 0.5 + p.z / h), smooth=True, blend=True)
    if not count:
        count = round(2.671 * (w * d + 0.8 * h * (w + d)) / (leaf * leaf))
    leaves = []
    for k in range(count):
        out = spherical(1 - 1.62 * (k + 0.5) / count, k * turn + seed)
        foot, step = at(out), 0.05
        if any(sum(((p - q) / wide) ** 2 for p, q, wide in zip(foot, middle, size)) < 0.42**2 for middle, size in others):
            continue
        east = Vector((-out.y, out.x, 0)).normalized() if abs(out.z) < 0.999 else Vector((1, 0, 0))
        south = east.cross(out)  # downhill
        normal = (at((out + east * step).normalized()) - foot).cross(at((out - south * step).normalized()) - foot).normalized()
        a = luck.uniform(-1.1, 1.1)
        down = south * math.cos(a) + east * math.sin(a)
        along = (down - normal * down.dot(normal)).normalized() * 0.85 + normal * luck.uniform(0.35, 0.7)
        long, right = leaf * luck.uniform(0.8, 1.3), along.cross(normal).normalized()
        foot = foot - along * long * 0.3
        # Widest near its foot, long at its tip.
        broad, tip = foot + along * long * 0.42 + normal * long * 0.17, foot + along * long * 1.15
        side = right * long * 0.3
        tone = 0.42 + 0.5 * out.z + 0.35 * noise.noise(out * 2.1 + shift) + luck.uniform(-0.13, 0.13)
        leaves += [((foot, broad + side, tip), mixed(dark, light, tone)), ((foot, tip, broad - side), mixed(dark, light, tone - 0.12))]
    m.flakes(leaves)


def hedge(m, points, w, d, h, colors=LEAVES, seed=0, leaf=0.036, count=0, turns=None):
    """A `bush` at each of some points (x, y, z) of a line or curve, about half of their width `w` apart. They are turned along it, or by
    so many degrees each."""
    if not turns:
        ends = [points[0], *points, points[-1]]
        turns = [math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) for a, b in zip(ends, ends[2:])]
    for k, ((x, y, z), turn) in enumerate(zip(points, turns)):
        back = Matrix.Rotation(math.radians(-turn), 3, "Z")
        beside = [(back @ Vector((p[0] - x, p[1] - y, p[2] - z)), (w, d, h)) for p in (*points[max(0, k - 1) : k], *points[k + 1 : k + 2])]
        with m.at(x, y, z, turn=turn):
            bush(m, w, d, h, colors, seed + 3 * k, leaf, count, beside)


def tall_bush(m, w=0.34, h=0.62, colors=LEAVES, seed=0, leaf=0.036, twig=True):
    """Four bushes on top of each other, from one `w` wide around the origin to a point about `h` over it, for on top of another bush. A
    `twig` with leaves sticks out to its left."""
    wide, high = w / 0.34, h / 0.62
    levels = []
    for k, (z, size) in enumerate(((0, 0.34), (0.18, 0.27), (0.34, 0.21), (0.48, 0.15))):
        middle = Vector((wide * 0.025 * math.sin(k * 1.9), wide * 0.02 * math.cos(k * 2.3), high * z))
        levels.append((middle, (wide * size * 1.08, wide * size * 1.08, high * (0.29 - 0.03 * k))))
    for k, (middle, size) in enumerate(levels):
        others = [(other - middle, wide) for other, wide in (*levels[max(0, k - 1) : k], *levels[k + 1 : k + 2])]
        with m.at(*middle):
            bush(m, size[0], size[1], size[2], colors, seed + k, leaf, others=others)
    if twig:
        m.tube([(wide * -0.1, wide * -0.05, high * 0.02), (wide * -0.2, wide * -0.09, high * 0.12)], wide * 0.012, "#b0885e", sides=6)
        with m.at(wide * -0.22, wide * -0.095, high * 0.14):
            bush(m, wide * 0.14, wide * 0.13, high * 0.13, colors, seed + 10, leaf)


def fern(m, size, angles=tuple(range(0, 360, 36)), colors=FERN, seed=0):
    """Long leaves that arch over from the origin, each toward one of the `angles`, with a dark rib down their middle."""
    dark, light = colors
    luck = Random(seed)
    for angle in angles:
        long, high = size * luck.uniform(0.9, 1.2), size * luck.uniform(0.75, 1.15)
        rows = []
        for k in range(7):
            t = k / 6
            wide = size * 0.13 * math.sin(math.pi * min(1, 0.1 + 0.9 * t)) ** 0.8 * (1 if k < 6 else 0.1)
            out, up = long * (0.12 + 0.88 * t) * (0.45 + 0.55 * t), high * (1.9 * t - 1.45 * t * t)
            rows.append([(out, y, up + z) for y, z in ((-wide, 0.3 * wide), (-wide * 0.22, 0), (wide * 0.22, 0), (wide, 0.3 * wide))])
        with m.at(turn=angle + luck.uniform(-7, 7)):
            for i, color in ((0, light), (1, dark), (2, light)):
                m.sheet([[row[i], row[i + 1]] for row in rows], color)
                m.sheet([[row[i + 1], row[i]] for row in rows], mixed(color, dark, 0.6))  # seen from below


def broad_leaves(m, size, angles, seed=0):
    """Broad leaves on stalks that arch over from the origin, each toward its angle, split along their edges as they grow: one half in the
    light and one in the shade of a pale rib, with veins. The later ones are younger, and stand up more."""
    dark, light = "#4a5d3c", "#8b9c6e"
    luck, rows, half = Random(seed), 18, 4
    for k, angle in enumerate(angles):
        young = k / max(1, len(angles) - 1)
        reach, rise = size * (1.18 - 0.62 * young) * luck.uniform(0.92, 1.08), size * (0.95 + 0.42 * young) * luck.uniform(0.92, 1.08)
        wide, tone, wave = size * (0.25 - 0.05 * young) * luck.uniform(0.92, 1.08), luck.uniform(-0.14, 0.14), luck.uniform(0, 6)
        splits = {(luck.randint(6, 8), s) for s in (-1, 1)} | {(luck.randint(11, 13), luck.choice((-1, 1)))}
        fall = 1.02 + 0.6 * (1 - young)

        def spine(t, reach=reach, rise=rise, fall=fall):
            return reach * t**0.85, rise * (1.75 * t - fall * t * t)

        def place(i, j, s, lift=0.0, wide=wide, wave=wave, splits=splits, spine=spine):
            """So many rows along the blade, and so many of `half` out from its rib on one side."""
            t = i / rows
            out, up = spine(0.2 + 0.8 * t)
            over = j / half
            shape = math.sin(math.pi * min(1, 0.05 + 0.95 * t) ** 0.8) ** 0.75
            shape *= 0.55 if (i, s) in splits and j == half else 0.8 if (i, s) in splits and j == half - 1 else 1
            across = wide * shape * over
            drop = 0.5 * across * over - 0.15 * wide * shape * math.sin(math.pi * over * 0.7)
            return out - 0.12 * across * over, s * across, up - drop + 0.012 * size * over * math.sin(i * 1.3 + wave) + lift

        with m.at(turn=angle):
            m.tube([(x, 0, z) for x, z in map(spine, (0, 0.07, 0.14, 0.21))], 0.016 * size, mixed(dark, light, 0.45), sides=6)
            for s in (-1, 1):
                share = 0.74 + tone if s == (1 if k % 2 else -1) else 0.36 + tone

                def shade(at, share=share, wide=wide):
                    return mixed(dark, light, share + 0.3 * (abs(at.y) / wide - 0.4) + 0.12 * math.sin(at.x * 18 / size))

                js = range(half + 1) if s > 0 else range(half, -1, -1)
                blade = [[place(i, j, s) for i in range(rows + 1)] for j in js]
                m.sheet(blade, shade, blend=True)
                m.sheet([[(x, y, z - 0.003) for x, y, z in row] for row in reversed(blade)], mixed(dark, "#1c2414", 0.3))
                for i in range(2, rows - 3, 3):  # veins, forward from the rib
                    line = [place(i + (j > 1), j, s, 0.0016) for j in range(half)]
                    a, b = ([(x + add, y, z) for x, y, z in line] for add in (-0.0022, 0.0022))
                    m.sheet(
                        [[p, q] for p, q in zip(a, b)] if s > 0 else [[p, q] for p, q in zip(a[::-1], b[::-1])],
                        mixed(dark, light, share + 0.32),
                    )
            m.tube([place(i, 0, 1, 0.002) for i in range(rows)], 0.0075 * size, mixed(light, "#dce4bc", 0.35), sides=5)


def soil(m, w, d, seed=0):
    """Earth with crumbs and a few pebbles on it."""
    luck = Random(seed)
    m.sheet(
        [[(-w / 2 + w * i / 8, -d / 2 + d * j / 8, 0.012 * patchy(i, j, 1.7, seed)) for i in range(9)] for j in range(9)],
        lambda at: mixed("#2c1e18", "#54392c", at.z / 0.012),
        blend=True,
    )
    for k in range(26):
        with m.at(luck.uniform(-0.45, 0.45) * w, luck.uniform(-0.45, 0.45) * d, 0.012):
            m.ball(luck.uniform(0.005, 0.011), ("#4a3226", "#6b4c3a", "#9a8a76")[k % 7 // 3], scale=(1, 1, 0.7), sides=6)


def pot(m, size, color="#3a78bd", rim="#5a97d4", bands="#9cc8ea"):
    """A round pot with two bands and dots painted on it, a little over `size` in radius and 1.36 of that high."""
    outline = [
        (0.62, 0),
        (0.7, 0.05),
        (0.95, 0.4),
        (1.03, 0.75),
        (0.98, 1.1),
        (0.92, 1.18),
        (1.06, 1.24),
        (1.06, 1.36),
        (0.92, 1.36),
        (0, 1.25),
    ]
    m.lathe([(size * a, size * b) for a, b in outline], lambda face: rim if face.calc_center_median().z > size * 1.18 else color, sides=24)
    for z, wide in ((0.52, 0.985), (0.82, 1.035)):
        with m.at(z=size * z):
            m.lathe(
                [
                    (size * (wide - 0.05), 0),
                    (size * (wide + 0.015), 0),
                    (size * (wide + 0.015), size * 0.1),
                    (size * (wide - 0.05), size * 0.1),
                ],
                bands,
                sides=24,
            )
    for k in range(12):  # dots between them
        a = math.tau * k / 12
        with m.at(size * 1.04 * math.cos(a), size * 1.04 * math.sin(a), size * 0.72, turn=math.degrees(a) + 90):
            dot(m, size * 0.07, bands)


def potted_bush(m, size, h, colors=LEAVES, seed=0, leaf=0.036, count=0):
    """A round bush in a `pot` of some size, about `h` higher than that."""
    pot(m, size)
    with m.at(z=size * 1.3 + h * 0.42):
        bush(m, size * 2.7, size * 2.7, h + size, colors, seed, leaf, count)
