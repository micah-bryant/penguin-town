"""Plants with leaves of their own, for every room: bushes, hedges, clipped balls, trees, palms, ferns, bamboo, flowers, a
cactus and a plant with broad leaves, and the pots and the earth that they grow in.

Where they stand is up to `m.at`. What grows by chance comes from `seed`: plants with different ones differ. Colors are mostly
pairs, a dark and a light one, between which every leaf has its own tone.
"""

import math
from random import Random

from drawn import dot
from lib import SNOW, curve
from mathutils import Matrix, Vector, noise
from rough import mixed, patchy

# Each a dark and a light color.
LEAVES = ("#4a773f", "#a8d882")
PALE_LEAVES, DARK_LEAVES = ("#558544", "#b4e08e"), ("#2c5230", "#6c9a4e")  # for clumps beside each other
FERN = ("#1f6b35", "#2f9a48")
FIR = ("#1c5540", "#3f9a72")
PALM = ("#4a9440", "#a8dc62")
BAMBOO = ("#4f8a35", "#a5cf5c")
STEM = ("#2f6f3a", "#5aa84e")
SOIL = "#4a3226"
BARK = "#96693c"


# --- the parts of a plant ---


def blade(foot, along, normal, long, colors, tone, wide=0.3):
    """A pointed leaf folded along its middle, as two `flakes`. It is widest near its foot and long at its tip."""
    right = along.cross(normal).normalized()
    broad, tip = foot + along * long * 0.42 + normal * long * 0.17, foot + along * long * 1.15
    side = right * long * wide
    dark, light = colors
    return [((foot, broad + side, tip), mixed(dark, light, tone)), ((foot, tip, broad - side), mixed(dark, light, tone - 0.12))]


def feather(points, long, pairs, colors, luck, hang=0.3, wide=0.12):
    """Blades on both sides of a rib through some points, as on a palm leaf or the twig of a fir, up to `long`. They point toward its
    tip, and `hang` down at their ends."""
    points = [Vector(p) for p in curve(points, pairs + 2)]
    flakes = []
    for k in range(1, pairs + 2):
        t, along = k / (pairs + 1), (points[k] - points[k - 1]).normalized()
        side = along.cross(Vector((0, 0, 1))).normalized()
        reach = long * math.sin(math.pi * (0.2 + 0.68 * t)) ** 0.7
        ways = [side, -side] if k <= pairs else [Vector()]  # one more at the tip
        for way in ways:
            out = (way + along * (0.6 if way.length else 1) - Vector((0, 0, hang * luck.uniform(0.7, 1.3)))).normalized()
            up = (side.cross(along) + way * 0.5).normalized()
            up = (up - out * up.dot(out)).normalized()
            flakes += blade(points[k], out, up, reach * luck.uniform(0.85, 1.12), colors, 0.35 + 0.5 * t + luck.uniform(-0.15, 0.15), wide)
    return flakes


def under(flakes, colors):
    """The other side of some `flakes`, in the shade."""
    return [(corners[::-1], mixed(color, colors[0], 0.6)) for corners, color in flakes]


def bough(m, line, color=BARK, seed=0, sides=10):
    """A trunk or a bough with ridges in its bark, along a smooth curve through points (x, y, z, radius)."""
    points = [Vector(p) for p in curve(line, 3 * len(line) - 2)]
    whole = (points[-1].xyz - points[0].xyz).normalized()
    frame, before, rings = whole.to_track_quat("Z", "Y").to_matrix(), whole, []
    for k, point in enumerate(points):
        along = points[min(k + 1, len(points) - 1)].xyz - points[max(k - 1, 0)].xyz
        frame, before = before.rotation_difference(along).to_matrix() @ frame, along
        ring = []
        for i in range(sides):
            a = math.tau * i / sides
            r = point.w * (1 + 0.09 * math.sin(a * 5 + k * 0.4 + seed) + 0.05 * math.sin(a * 2 + k * 0.7))
            ring.append(point.xyz + frame @ Vector((r * math.cos(a), r * math.sin(a), 0)))
        rings.append(ring)
    size, dark, light = 1.6 / max(p.w for p in points), mixed(color, "#3a2212", 0.5), mixed(color, "#f0cc94", 0.22)

    def bark(at):
        long = at.dot(whole)
        streak = noise.noise((at - whole * long) * size + whole * long * size * 0.16 + Vector((seed, 0.3, 0.7)))
        return mixed(dark, light, 0.62 + 0.9 * streak)

    m.loft(rings, bark, smooth=True, blend=True)


# --- bushes and trees ---


def bush(m, w, d, h, colors=LEAVES, seed=0, leaf=0.036, others=(), lumps=1.0):
    """A dense bush around the origin: a soft lumpy body under small pointed leaves, folded along their middle, that hang over each other
    like shingles, lighter toward its top. Its bottom is flat, a third of its height below the origin. `leaf` is how long its leaves are.
    `others` are bushes that this one grows into, each its middle and its size, all as (x, y, z): no leaves grow inside those. Fewer
    `lumps` make it look clipped."""
    dark, _ = colors
    luck, turn = Random(seed), math.pi * (3 - math.sqrt(5))
    shift = Vector((seed * 5.3, seed * 1.7, 0.5))

    def at(out):
        """Where its surface is in some direction. It has a flat bottom."""
        far = 0.45 + lumps * (0.13 * noise.noise(out * 2.1 + shift) + 0.05 * noise.noise(out * 5 + shift))
        return Vector((w * far * out.x, d * far * out.y, h * far * max(out.z, -0.75)))

    def spherical(up, a):
        flat = math.sqrt(max(0, 1 - up * up))
        return Vector((flat * math.cos(a), flat * math.sin(a), up))

    rows = [[at(spherical(math.sin(math.pi * (k / 8 - 0.5)), math.tau * i / 14)) for i in range(14)] for k in range(1, 8)]
    deep = mixed(dark, "#0c2412", 0.25)
    rings = [[at(Vector((0, 0, -1)))], *rows, [at(Vector((0, 0, 1)))]]
    m.loft(rings, lambda p: mixed(deep, dark, 0.5 + p.z / h), smooth=True, blend=True)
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
        long = leaf * luck.uniform(0.8, 1.3)
        tone = 0.42 + 0.5 * out.z + 0.35 * noise.noise(out * 2.1 + shift) + luck.uniform(-0.13, 0.13)
        leaves += blade(foot - along * long * 0.3, along, normal, long, colors, tone)
    m.flakes(leaves)


def clumps(m, places, colors=LEAVES, seed=0, leaf=0.036):
    """Bushes that have grown into each other, each at a point (x, y, z) and with a size (x, y, z)."""
    for k, (middle, size) in enumerate(places):
        others = [(Vector(p) - Vector(middle), wide) for i, (p, wide) in enumerate(places) if i != k]
        with m.at(*middle):
            bush(m, size[0], size[1], size[2], colors, seed + k, leaf, others)


def hedge(m, points, turns, w, d, h, seed=0, leaf=0.036):
    """A `bush` at each of some points (x, y, z) of a line or curve, about half of their width `w` apart, each turned by so many degrees."""
    for k, ((x, y, z), turn) in enumerate(zip(points, turns)):
        back = Matrix.Rotation(math.radians(-turn), 3, "Z")
        beside = [(back @ Vector((p[0] - x, p[1] - y, p[2] - z)), (w, d, h)) for p in (*points[max(0, k - 1) : k], *points[k + 1 : k + 2])]
        with m.at(x, y, z, turn=turn):
            bush(m, w, d, h, LEAVES, seed + 3 * k, leaf, beside)


def tall_bush(m, seed=0, leaf=0.036):
    """Four bushes on top of each other, from one 0.34 wide around the origin to a point about 0.62 over it, for on top of another bush.
    A twig with leaves sticks out to its left."""
    levels = []
    for k, (z, size) in enumerate(((0, 0.34), (0.18, 0.27), (0.34, 0.21), (0.48, 0.15))):
        middle = (0.025 * math.sin(k * 1.9), 0.02 * math.cos(k * 2.3), z)
        levels.append((middle, (size * 1.08, size * 1.08, 0.29 - 0.03 * k)))
    clumps(m, levels, LEAVES, seed, leaf)
    m.tube([(-0.1, -0.05, 0.02), (-0.2, -0.09, 0.12)], 0.012, "#b0885e", sides=6)
    with m.at(-0.22, -0.095, 0.14):
        bush(m, 0.14, 0.13, 0.13, LEAVES, seed + 10, leaf)


def cypress_radius(w, t):
    """How thick a `cypress` of some width is, `t` of the way up."""
    return w * 0.5 * min(1, 0.55 + 3 * t) * (1 - t**1.5) ** 0.8


def cypress(m, w, h, colors, seed=0):
    """A slender tree on the origin, `h` high: tufts of leaves that point up, over each other like the tiles of a roof."""
    luck, turn, leaf = Random(seed), math.pi * (3 - math.sqrt(5)), 0.05

    def at(t, a):
        r = cypress_radius(w, t) * (1 + 0.16 * math.sin(5 * t * h / w + 2 * a + seed))
        return Vector((r * math.cos(a), r * math.sin(a), h * t))

    rings = [[at(t, math.tau * i / 12) * 0.92 for i in range(12)] for t in (0.01, 0.1, 0.25, 0.4, 0.55, 0.7, 0.85, 0.94)]
    m.loft([*rings, [(0, 0, h * 0.97)]], mixed(colors[0], "#0c2412", 0.3), smooth=True)
    count, flakes = round(2.2 * w * h / leaf**2), []
    for k in range(count):
        t, a = 0.97 * (1 - math.sqrt(1 - (k + 0.5) / count)), k * turn + seed
        out, foot, long = Vector((math.cos(a), math.sin(a), 0)), at(t, a), leaf * luck.uniform(0.8, 1.25) * (1.15 - 0.4 * t)
        lump = 0.35 * math.sin(5 * t * h / w + 2 * a + seed)  # lighter where it swells
        for side in (-0.55, 0, 0.55):
            along = (Vector((0, 0, 1)) + out * luck.uniform(0.25, 0.6) + Vector((-out.y, out.x, 0)) * side).normalized()
            normal = (out - along * out.dot(along)).normalized()
            tone = 0.35 + 0.3 * t + lump + luck.uniform(-0.12, 0.12) - 0.15 * abs(side)
            flakes += blade(foot - out * long * 0.35, along, normal, long, colors, tone, 0.36)
    m.flakes(flakes)


def clipped_balls(h):
    """The balls of a `topiary` of some height, each as (z, size), from the lowest to the highest."""
    count = max(2, round(h / 0.27))
    sizes = [0.27 * (1 - 0.5 * k / (count - 1)) for k in range(count)]
    gap = (h - sum(sizes)) / count
    return [(sum(sizes[:k]) + size / 2 + gap * (k + 1), size) for k, size in enumerate(sizes)]


def topiary(m, h, colors, seed=0):
    """Balls clipped out of a little tree, one above the other on its trunk, `h` high from the origin."""
    m.tube([(0, 0, 0), (0.008, 0, h * 0.4), (0, 0, h * 0.9)], 0.014, "#7a5a3c", sides=6)
    for k, (z, size) in enumerate(clipped_balls(h)):
        with m.at(z=z):
            bush(m, size * 1.06, size * 1.06, size * 1.08, colors, seed + k, 0.03, lumps=0.25)


def little_tree(m, h, colors, tips, seed=0):
    """Boughs that part low over the origin, under an uneven crown with other colors at its top (`tips`); `h` high."""
    bough(m, [(0, 0, 0, 0.024), (0.008, 0, h * 0.18, 0.02), (0, 0, h * 0.45, 0.016)], "#7a5a48", seed, 8)
    for x, y in ((-0.075, -0.02), (0.08, 0.0), (0.01, 0.07)):
        bough(m, [(0.005, 0, h * 0.13, 0.013), (x * 0.6, y * 0.6, h * 0.25, 0.012), (x, y, h * 0.42, 0.009)], "#7a5a48", seed, 6)
    low = [((-0.06, -0.03, h * 0.42), (0.23, 0.2, h * 0.3)), ((0.075, 0.0, h * 0.5), (0.24, 0.21, h * 0.32))]
    low += [((-0.07, 0.03, h * 0.62), (0.22, 0.2, h * 0.28))]
    high = [((0.05, -0.02, h * 0.71), (0.23, 0.21, h * 0.27)), ((-0.035, 0.0, h * 0.87), (0.19, 0.18, h * 0.25))]
    clumps(m, low, colors, seed, 0.05)
    clumps(m, high, tips, seed + 5, 0.05)


OLD_PINE = (
    ((0.0, 0.0, 0.47), (0.2, 0.15, 0.055)),
    ((-0.1, -0.02, 0.37), (0.24, 0.17, 0.05)),
    ((0.13, 0.02, 0.335), (0.2, 0.16, 0.045)),
    ((-0.12, 0.02, 0.245), (0.2, 0.15, 0.045)),
    ((0.17, -0.03, 0.235), (0.18, 0.14, 0.04)),
    ((-0.08, -0.05, 0.155), (0.13, 0.1, 0.035)),
)
"""The flat tiers of needles of an `old_pine`, each its middle and its size."""


def old_pine(m, seed=0):
    """A gnarled little pine in a square pot, 0.52 high, its needles in flat tiers that are light on top."""
    luck, glaze = Random(seed), "#5a3a2c"
    for w, d, z, h, color in (
        (0.2, 0.15, 0, 0.02, "#2e1c16"),
        (0.25, 0.19, 0.012, 0.075, glaze),
        (0.275, 0.215, 0.075, 0.02, mixed(glaze, "#c08a60", 0.35)),
    ):
        with m.at(z=z):
            m.box(w, d, h, color, bevel=0.006)
    with m.at(z=0.0955):
        soil(m, 0.24, 0.18, seed)
    trunk = [
        (-0.05, 0, 0.08, 0.04),
        (0.01, 0, 0.14, 0.03),
        (0.055, 0, 0.2, 0.026),
        (0.03, 0, 0.27, 0.021),
        (-0.025, 0, 0.32, 0.017),
        (-0.015, 0, 0.4, 0.012),
    ]
    bough(m, [*trunk, (0.0, 0, 0.46, 0.006)], "#8a6040", seed)
    for a in (170, 250, 320, 20):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        bough(
            m,
            [(-0.045, 0, 0.115, 0.019), (-0.045 + 0.045 * c, 0.04 * s, 0.1, 0.013), (-0.045 + 0.08 * c, 0.065 * s, 0.09, 0.004)],
            "#8a6040",
            seed,
            7,
        )
    starts = ((-0.02, 0.32), (0.03, 0.27), (0.045, 0.19), (0.05, 0.185), (0.0, 0.13))
    for ((x, y, z), _), (from_x, from_z) in zip(OLD_PINE[1:], starts):
        bough(
            m,
            [(from_x, 0, from_z, 0.014), ((from_x + x) * 0.55, y * 0.6, (from_z + z) / 2 + 0.012, 0.01), (x, y, z, 0.005)],
            "#8a6040",
            seed,
            7,
        )
    for (x, y, z), size in OLD_PINE:
        with m.at(x, y, z):
            needles(m, *size, luck)


def needles(m, w, d, h, luck, colors=("#2c5a34", "#9ccc6c")):
    """A flat tier of a pine: tufts of pointed needles all over a soft dark body, which stand up on its top and out at its edge."""
    dark, light = colors
    m.ball(
        0.5,
        lambda at: mixed("#1f3f28", mixed(dark, light, 0.5), 0.35 + 1.3 * at.z / h),
        scale=(w * 0.86, d * 0.86, h),
        sides=14,
        blend=True,
    )
    tufts, flakes, turn = round(w * d * 1900), [], math.pi * (3 - math.sqrt(5))
    for k in range(tufts):
        far = math.sqrt((k + 0.5) / tufts)
        a = k * turn
        foot = Vector((w * 0.45 * far * math.cos(a), d * 0.45 * far * math.sin(a), h * 0.42 * math.sqrt(1 - far * far * 0.95)))
        out = Vector((math.cos(a) * far, math.sin(a) * far, 1.1 - far)).normalized()
        frame, long, tone = out.to_track_quat("Z", "Y"), 0.027 * luck.uniform(0.8, 1.2), luck.uniform(-0.12, 0.12) + 0.85 - 0.5 * far
        for i in range(5):
            b = math.tau * i / 5 + k
            way = frame @ Vector((math.cos(b) * 0.75, math.sin(b) * 0.75, 0.75)).normalized()
            side = frame @ Vector((-math.sin(b), math.cos(b), 0)) * 0.0075
            if side.cross(way).dot((0, -1, 1)) < 0:  # each is seen from one side only: from above and in front
                side = -side
            flakes.append(((foot - side, foot + side, foot + way * long), mixed(dark, light, tone + 0.12 * (i % 2))))
    m.flakes(flakes)


def fir_tiers(h):
    """The tiers of boughs of a `fir`, from the lowest: how high the tips are, and how far out."""
    return [(h * (0.13 + 0.125 * k), h * (0.41 - 0.054 * k)) for k in range(7)]


def fir(m, h, seed=0):
    """With drooping boughs in tiers, and snow on them."""
    luck, twigs = Random(seed), []
    bough(m, [(0, 0, 0, 0.05 * h), (0, 0, h * 0.5, 0.03 * h), (0, 0, h * 0.95, 0.006 * h)], "#7a5236", seed, 8)
    for k, (z, out) in enumerate(fir_tiers(h)):
        m.loft(  # what is seen between them
            [
                [(out * r * math.cos(a), out * r * math.sin(a), z + up * h) for a in (math.tau * i / 10 for i in range(10))]
                for r, up in ((0.72, 0.03), (0.12, 0.17))
            ],
            mixed(FIR[0], "#0c2412", 0.25),
            smooth=True,
        )
        count = 11 - k
        for i in range(count):
            a, far = math.tau * (i + 0.5 * (k % 2) + luck.uniform(-0.12, 0.12)) / count, out * luck.uniform(0.92, 1.08)
            c, s = math.cos(a), math.sin(a)
            line = [(far * t * c, far * t * s, z + h * up) for t, up in ((0.1, 0.15), (0.55, 0.075), (1, 0))]
            twigs += feather(line, 0.12 * h * (1 - 0.07 * k), 5, FIR, luck, hang=0.35, wide=0.24)
            if (i * 2 + k) % 5 or k > 4:  # snow that lies on it
                rows = []
                for t, up, wide in ((0.42, 0.13, 0.022), (0.62, 0.103, 0.05), (0.84, 0.066, 0.045), (1.0, 0.03, 0.01)):
                    side = ((-wide, -0.018), (0, 0), (wide, -0.018))
                    rows.append([(far * t * c + s * w * h, far * t * s - c * w * h, z + h * (up + low)) for w, low in side])
                m.sheet(rows, SNOW, smooth=True)
    m.flakes(twigs)
    with m.at(z=h * 0.9):
        m.lathe([(0.035 * h, 0), (0.02 * h, 0.05 * h), (0, 0.1 * h)], SNOW, sides=8)


def small_fir(m, h, seed=0):
    """One of a forest far off, in few triangles: jagged tiers of boughs, each with snow on it, and a white tip."""
    luck, tiers = Random(seed), 4
    for k in range(tiers):
        out, low = h * (0.3 - 0.06 * k) * luck.uniform(0.92, 1.08), h * (0.06 + 0.2 * k)
        shift, tone = luck.uniform(0, 6), luck.uniform(0, 0.5)
        ways = [shift + math.tau * i / 14 for i in range(14)]

        def star(far, up, dent, drop, out=out, low=low, ways=ways):
            """A ring whose points reach out and hang down."""
            return [
                (
                    out * far * (1 - dent * (i % 2)) * math.cos(a),
                    out * far * (1 - dent * (i % 2)) * math.sin(a),
                    low + h * (up + drop * (i % 2)),
                )
                for i, a in enumerate(ways)
            ]

        top = [(0, 0, low + h * 0.34)]
        m.loft([star(1.06, 0, 0.32, 0.035), top], mixed("#26503c", "#4f8a5c", tone), open_ends=(True, False))
        m.loft([star(0.7, 0.1, 0.2, 0.03), top], SNOW, smooth=True, open_ends=(True, False))
    m.lathe([(0.055 * h, 0.86 * h), (0.035 * h, 0.94 * h), (0, 1.04 * h)], SNOW, sides=7, open_ends=(True, False))


def palm(m, h, seed=0):
    """A bent trunk in rings, `h` high, with long feathered leaves that hang over, and coconuts under them."""
    luck, rings = Random(seed), []
    count = round(h / 0.065)
    for k, (x, y, z) in enumerate(curve([(0.12 * math.sin(t * 1.8), 0, h * t) for t in (0, 0.35, 0.7, 1)], count + 1)):
        size = 0.062 - 0.02 * k / count
        for r, up in ((size * 1.12, 0), (size * 0.88, 0.012)):
            rings.append([(x + r * math.cos(a), y + r * math.sin(a), z + up) for a in (math.tau * i / 10 for i in range(10))])
    m.loft(rings, lambda face: "#b98a55" if face.normal.z < 0.2 else "#7a5230")
    with m.at(0.12 * math.sin(1.8), 0, h), m.bent_by_walls():
        for a in (0.4, 2.5, 4.3):
            with m.at(0.055 * math.cos(a), 0.055 * math.sin(a), -0.03):
                m.ball(0.04, "#7a4e2c", sides=8)
        flakes = []
        for k in range(13):
            is_low = k < 8
            a = math.tau * k / 8 if is_low else math.tau * (k + 0.3) / 5
            long, rise = luck.uniform(0.52, 0.62) if is_low else luck.uniform(0.38, 0.46), 0.1 if is_low else 0.24
            fall = luck.uniform(0.2, 0.3) if is_low else 0.02
            c, s = math.cos(a + luck.uniform(-0.15, 0.15)), math.sin(a + luck.uniform(-0.15, 0.15))
            line = [(long * t * c, long * t * s, z) for t, z in ((0.03, 0.01), (0.35, rise), (0.7, rise * 0.75 - fall * 0.3), (1, -fall))]
            m.tube(curve(line, 6), 0.006, mixed(PALM[0], "#c8b060", 0.4), sides=3)
            flakes += feather(line, 0.2, 11, PALM, luck, hang=0.55, wide=0.15)
        m.flakes(flakes + under(flakes, PALM))


# --- slender ones ---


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


def bamboo(m, h, seed=0):
    """Five canes that lean away from each other over the origin, about `h` high, with their joints, and leaves at the upper ones."""
    luck = Random(seed)
    for k in range(5):
        high, r = h * luck.uniform(0.8, 1.1), 0.014 * luck.uniform(0.85, 1.15)
        joints, tone = 6, luck.uniform(0.35, 0.8)
        with m.at(0.035 * math.cos(k * 1.26), 0.03 * math.sin(k * 1.26), turn=k * 72 + 90, tilt=luck.uniform(2, 7)):
            line = [
                (r * size, high * (j + up) / joints)
                for j in range(joints)
                for size, up in ((1.0, 0.02), (0.86, 0.5), (1.0, 0.94), (1.3, 0.98))
            ]
            shade = lambda at, step=high / joints, tone=tone: mixed(*BAMBOO, tone + 0.35 * (1 if at.z % step > step * 0.9 else 0))  # noqa: E731
            m.lathe([*line, (0, high)], shade, sides=6, blend=True)
            flakes = []
            for j in range(3, joints + 1):
                for side in (0, 1):
                    a = j * 2.4 + side * math.pi + luck.uniform(-0.5, 0.5)
                    out, foot = Vector((math.cos(a), math.sin(a), 0)), Vector((0, 0, high * j / joints))
                    end = foot + out * 0.07 + Vector((0, 0, 0.05))
                    m.tube([foot, end], 0.003, BAMBOO[0], sides=3)
                    for way in (-0.8, -0.25, 0.3, 0.85):
                        along = out + Vector((-out.y, out.x, 0)) * way + Vector((0, 0, luck.uniform(-0.75, 0.1)))
                        along.normalize()
                        up = (Vector((0, 0, 1)) + out * 0.3 - along * (along.z + 0.3 * out.dot(along))).normalized()
                        flakes += blade(end, along, up, luck.uniform(0.085, 0.13), BAMBOO, luck.uniform(0.3, 1), 0.11)
            m.flakes(flakes + under(flakes, BAMBOO))


def flower(m, long, size, color, turn=0.0, lean=0.0, seed=0):
    """One flower on a stem that bends from the origin toward some side, with five round petals about `size` long."""
    luck, a = Random(seed), math.radians(lean)
    end = (0, -long * math.sin(a) * 0.9, long * math.cos(a))
    with m.at(turn=turn):
        m.tube(curve([(0, 0, 0), (0, -long * math.sin(a) * 0.25, long * 0.5), end], 5), size * 0.08, STEM[0], sides=5)
        flakes = []
        for k in range(2):
            b = k * 2.6 + luck.uniform(0.3, 1.2)
            along = Vector((math.cos(b), math.sin(b), luck.uniform(0.6, 1.1))).normalized()
            up = (Vector((0, 0, 1)) - along * along.z).normalized()
            foot = Vector((0, -long * math.sin(a) * 0.2, long * luck.uniform(0.25, 0.5)))
            flakes += blade(foot, along, up, size * luck.uniform(1.5, 2.1), STEM, luck.uniform(0.4, 0.9), 0.26)
        m.flakes(flakes + under(flakes, STEM))
        with m.at(*end, tilt=lean + 8, turn=luck.uniform(-20, 20)):
            petals, dark = [], mixed(color, "#3a1030", 0.3)
            for k in range(5):
                c, s = math.cos(math.tau * k / 5), math.sin(math.tau * k / 5)
                far, rise = size * luck.uniform(0.92, 1.08), size * luck.uniform(0.1, 0.3)

                def on_it(x, y, z, c=c, s=s, far=far, rise=rise):
                    return far * (x * c - y * s), far * (x * s + y * c), rise * z

                foot, middle, tip = on_it(0.12, 0, 0), on_it(0.55, 0, 0.35), on_it(1, 0, 0.9)
                for w in (-1, 1):
                    broad, end_side = on_it(0.5, w * 0.42, 0.8), on_it(0.88, w * 0.4, 1.1)
                    shade = mixed(color, "#ffffff", 0.12) if w > 0 else color
                    petals.append(((foot, broad, middle)[:: w * -1], mixed(shade, dark, 0.55)))
                    petals.append(((middle, broad, end_side, tip)[:: w * -1], shade))
            m.flakes(petals)
            m.ball(size * 0.24, mixed(color, "#fff6d8", 0.82), scale=(1, 1, 0.6), sides=6)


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
                surface = [[place(i, j, s) for i in range(rows + 1)] for j in js]
                m.sheet(surface, shade, blend=True)
                m.sheet([[(x, y, z - 0.003) for x, y, z in row] for row in reversed(surface)], mixed(dark, "#1c2414", 0.3))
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


def cactus(m, seed=0):
    """A ribbed one with two arms, spines along its ribs and a flower on top, in a little pot, 0.22 high."""
    luck, ribs, spines = Random(seed), 9, []

    def grown(x, foot, h, r):
        """One part of it, upright and round at its top."""
        rings = []
        for t, wide in ((0, 0.75), (0.2, 0.96), (0.55, 1), (0.82, 0.86), (0.95, 0.5)):
            around = [(math.tau * k / (2 * ribs), r * wide * (1 if k % 2 else 0.78)) for k in range(2 * ribs)]
            rings.append([(x + far * math.cos(a), far * math.sin(a), foot + h * t) for a, far in around])
        m.loft(
            [*rings, [(x, 0, foot + h)]], lambda at: mixed("#2f6b3c", "#8cc070", (math.hypot(at.x - x, at.y) / r - 0.74) * 3), blend=True
        )
        for k in range(ribs):
            a = math.tau * (2 * k + 1) / (2 * ribs)
            out, beside = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            for i in range(max(2, round(h / 0.02))):
                at = Vector((x, 0, foot + h * (0.12 + 0.75 * (i + 0.5 * (k % 2)) / max(2, round(h / 0.02))))) + out * r * 0.93
                for way in (-0.8, 0.8):
                    tip = at + (out + beside * way + Vector((0, 0, luck.uniform(-0.3, 0.6)))) * 0.009
                    up = Vector((0, 0, 0.0012))
                    spines.append(((at - up, tip, at + up) if way < 0 else (at + up, tip, at - up), "#f2ecc8"))

    pot(m, 0.052, "#b05a42")
    with m.at(z=0.066):
        grown(0, 0, 0.13, 0.036)
        for s, z, h in ((1, 0.045, 0.055), (-1, 0.06, 0.045)):
            m.tube([(s * 0.028, 0, z), (s * 0.052, 0, z - 0.002), (s * 0.058, 0, z + 0.014)], 0.011, "#4c8a4c", sides=8)
            grown(s * 0.058, z + 0.006, h, 0.016)
        m.flakes(spines)
        for k in range(7):  # the flower
            with m.at(z=0.128, turn=k * 360 / 7):
                m.flakes([(((0, 0, 0), (0.006, -0.012, 0.011), (0, -0.022, 0.017), (-0.006, -0.012, 0.011)), "#e87aa8")])
        with m.at(z=0.134):
            m.ball(0.006, "#fbe08a", sides=6)


def pot(m, size, color, rim="", bands=""):
    """A round pot full of earth, a little over `size` in radius and 1.36 of that high. Its `rim` is a little lighter if it has no color
    of its own. Two bands and dots are painted on it if `bands` is a color."""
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

    def shade(face):
        at = face.calc_center_median()
        return color if at.z < size * 1.18 else SOIL if math.hypot(at.x, at.y) < size * 0.8 else rim or mixed(color, "#ffffff", 0.16)

    m.lathe([(size * a, size * b) for a, b in outline], shade, sides=24)
    if not bands:
        return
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


def potted_bush(m, size, h, seed=0, leaf=0.036):
    """A round bush in a painted `pot` of some size, about `h` higher than that."""
    pot(m, size, "#3a78bd", "#5a97d4", "#9cc8ea")
    with m.at(z=size * 1.3 + h * 0.42):
        bush(m, size * 2.7, size * 2.7, h + size, LEAVES, seed, leaf)
