"""Wood, stones and leaves with their knots, cracks and uneven edges, for rooms that are not all planks and paint.

What looks accidental here comes from `seed`, so that each piece differs from the next and every build is the same.
"""

import itertools
import math
from random import Random

from mathutils import Vector, noise

BARK_LINE = "#4a2c18"
CUT = "#e0bb86"


def mixed(a, b, share):
    """The color so far on the way from one to another."""
    share = max(0, min(1, share))
    one, other = ([int(color[i : i + 2], 16) for i in (1, 3, 5)] for color in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * share):02x}" for x, y in zip(one, other))


def patchy(x, y, size=1.0, seed=0.0):
    """Soft patches all over a floor: a number from 0 to 1 for each of its points."""
    return 0.5 + 0.5 * noise.noise(Vector((x / size, y / size, seed * 3.7 + 0.5)))


# --- wood ---


def trunk(m, h, r, color, seed=0, facing: float = 270, knots=2, lines=4):
    """An upright log without its bark, a little uneven, with grain and knots on the side that faces that way (270 is -Y)."""
    luck = Random(seed)

    def size(z):
        return r * (1 + 0.045 * math.sin(z * 5.1 + seed) + 0.03 * math.sin(z * 11.7 + seed * 2))

    sides, rows = 18, max(2, round(h / 0.32))
    m.lathe([(size(h * k / rows), h * k / rows) for k in range(rows + 1)], color, sides=sides)

    def on_it(a, z):
        """A point just over its surface, which is flat between its corners and its rings."""
        k = min(rows - 1, int(z / h * rows))
        low, high = (size(h * i / rows) for i in (k, k + 1))
        step = math.tau / sides
        far = (low + (high - low) * (z / h * rows - k)) * math.cos(step / 2) / math.cos((a + step / 2) % step - step / 2) + 0.0012
        return far * math.cos(a), far * math.sin(a), z

    dark = mixed(color, BARK_LINE, 0.5)
    for i in range(lines):
        angle = math.radians(facing + luck.uniform(-20, 20) + 120 * ((i + 0.5) / lines - 0.5))
        length = h * luck.uniform(0.25, 0.6)
        start, wave = luck.uniform(0.02, 0.98) * (h - length), luck.uniform(0, 6)
        line = []
        for k in range(9):
            z = start + length * k / 8
            middle, half = angle + 0.09 * math.sin(k * 0.8 + wave), (0.001 + 0.0045 * math.sin(math.pi * k / 8)) / r
            line.append([on_it(a, z) for a in (middle - half, middle + half)])
        m.sheet(line, dark)
    for i in range(knots):
        z = h * (i + luck.uniform(0.25, 0.75)) / knots
        around, wide = facing + luck.uniform(-50, 50), min(0.035, r * 0.42) * luck.uniform(0.75, 1.1)
        with m.at(z=z, turn=around + 90), m.at(0, -size(z) * 0.985, tilt=90):
            ringed(m, wide, ((1, 0, dark), (0.75, 0.013, mixed(color, CUT, 0.35)), (0.32, 0.018, dark), (0, 0.015, dark)))


def log(m, length, r=0.07, color="#9a6a45", seed=0, facing: float = 225, knots=2, lines=4, ends=True):
    """A log that lies along X, centered on the origin. 225 is the side that faces up and to the front."""
    with m.at(-length / 2, lean=90):
        trunk(m, length, r, color, seed, facing, knots, lines)
    for s in (-1, 1) if ends else ():
        with m.at(s * length / 2, lean=s * 90):
            cut_end(m, r * 0.93)


def cut_end(m, r, color=CUT):
    """The pale end of a log with its rings, facing up."""
    dark = mixed(color, "#8a5a30", 0.55)
    ringed(m, r, ((1, 0.004, color), (0.74, 0.007, dark), (0.62, 0.007, color), (0.32, 0.009, dark), (0.2, 0.009, color), (0, 0.01, color)))


def ringed(m, r, rings):
    """Something round and nearly flat with a pattern of rings, facing up. Each has its share of the size, its height, and the
    color from there inward."""

    def shade(face):
        at = face.calc_center_median()
        return next(color for share, _, color in reversed(rings) if math.hypot(at.x, at.y) < share * r)

    m.lathe([(share * r, z) for share, z, _ in rings], shade, sides=12)


def boards(m, x1, x2, y1, y2, colors, seed=0, paint=lambda color, x, y: color):
    """A floor of boards of different widths and lengths that run away from the camera. `paint` can change the color of any
    point, as for the light of a fire."""
    luck = Random(seed)
    # What is seen between them, which goes on a little under whatever stands around.
    m.sheet([[(x1 - 0.05, y, 0), (x2 + 0.05, y, 0)] for y in (y1, y2 + 0.05)], mixed(colors[0], BARK_LINE, 0.6))
    x, last = x1, -1
    while x < x2 - 0.02:
        wide = luck.uniform(0.21, 0.35)
        wide = x2 - x if x + wide > x2 - 0.12 else wide
        cuts = [y1, y1 + (y2 - y1) * luck.uniform(0.15, 0.5), y1 + (y2 - y1) * luck.uniform(0.6, 0.9), y2]
        for low, high in itertools.pairwise(cuts):
            kind = luck.choice([i for i in range(len(colors)) if i != last])
            last, color = kind, colors[kind]
            shade = lambda at, color=color: paint(color, at.x, at.y)  # noqa: E731
            a, b, count = x + 0.005, x + wide - 0.005, max(2, round((high - low) / 0.26))
            rows = [low + 0.004 + (high - low - 0.008) * k / count for k in range(count + 1)]
            m.sheet([[(a, y, 0.004), ((a + b) / 2, y, 0.004), (b, y, 0.004)] for y in rows], shade, blend=True)
            grain = mixed(color, BARK_LINE, 0.3)
            for _ in range(luck.randint(2, 4)):
                at, wave = luck.uniform(a + 0.03, b - 0.03), luck.uniform(0, 6)
                length = min(high - low - 0.04, luck.uniform(0.25, 0.9))
                start = luck.uniform(low + 0.02, high - length - 0.02)
                line = [(at + 0.012 * math.sin(k * 0.9 + wave), start + length * k / 8, 0.0055) for k in range(9)]
                m.sheet([[(px - 0.002, py, pz), (px + 0.002, py, pz)] for px, py, pz in line], grain)
        x += wide


# --- stones ---


def fitted(sites, outline, gap):
    """Divides a convex outline among points in it, each getting what is nearest to it, with gaps between: stones that fit
    together like cracked paving, with their corners worn off."""
    for x, y in sites:
        piece = outline
        for ox, oy in sites:
            far = math.hypot(ox - x, oy - y)
            if far > 0:
                nx, ny = (ox - x) / far, (oy - y) / far
                piece = _clipped(piece, lambda p, nx=nx, ny=ny, far=far, x=x, y=y: (p[0] - x) * nx + (p[1] - y) * ny - (far - gap) / 2)
        if len(piece) > 2:
            pairs = zip(piece, [*piece[1:], piece[0]])
            worn = []
            for a, b in pairs:
                share = min(0.3, 0.022 / max(1e-6, math.dist(a, b)))
                worn += [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (share, 1 - share)]
            yield worn


def _clipped(outline, beyond):
    """What of a convex outline is not beyond a line."""
    result = []
    for a, b in zip(outline, [*outline[1:], *outline[:1]]):
        one, other = beyond(a), beyond(b)
        if one <= 0:
            result.append(a)
        if (one < 0 < other) or (other < 0 < one):
            t = one / (one - other)
            result.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return result


def stone(m, outline, depth, color, rounds=((1, 0), (0.99, 0.4), (0.86, 0.85), (0.5, 1))):
    """A stone in a wall that faces -Y, rounded in front. Its outline is in X and Z. `rounds` are how wide it is how far out."""
    x, z = (sum(p[i] for p in outline) / len(outline) for i in (0, 1))
    rings = [[(x + (px - x) * share, -out * depth, z + (pz - z) * share) for px, pz in outline] for share, out in rounds]
    m.loft(rings, color, smooth=True, open_ends=(True, False))


def masonry(m, outline, rows, colors, seed=0, depth=0.05, gap=0.025):
    """Fills an outline in X and Z on a wall that faces -Y with rough stones, `rows` high."""
    luck = Random(seed)
    xs, zs = ([p[i] for p in outline] for i in (0, 1))
    high = (max(zs) - min(zs)) / rows
    sites = []
    for j in range(rows):
        across = max(1, round((max(xs) - min(xs)) / high / 1.15) + (j % 2 if rows > 2 else 0))
        for i in range(across):
            x = min(xs) + (max(xs) - min(xs)) * (i + 0.5 + luck.uniform(-0.22, 0.22)) / across
            sites.append((x, min(zs) + high * (j + 0.5 + luck.uniform(-0.2, 0.2))))
    for piece in fitted(sites, outline, gap):
        stone(m, piece, depth * luck.uniform(0.75, 1.3), luck.choice(colors))


def paving(m, w, d, count, colors, seed=0, gap=0.026):
    """A group of flat stones in a floor, nearly level with it."""
    luck = Random(seed)
    outline = [
        (w / 2 * math.cos(a) * luck.uniform(0.75, 1.1), d / 2 * math.sin(a) * luck.uniform(0.75, 1.1))
        for a in (math.tau * k / 9 for k in range(9))
    ]
    sites = []
    while len(sites) < count:
        x, y = luck.uniform(-0.42, 0.42) * w, luck.uniform(-0.42, 0.42) * d
        if all(math.hypot((x - ox) / w, (y - oy) / d) > 0.75 / math.sqrt(count) - 0.09 for ox, oy in sites):
            sites.append((x, y))
        else:
            count -= 0.01  # rather one less than none at all
    with m.at(tilt=-90):
        for piece in fitted(sites, outline, gap):
            stone(m, piece, 0.006, luck.choice(colors), rounds=((1, 0), (0.94, 1)))


# --- leaves and what grows ---


def leafy(m, w, d, h, dark, light, seed=0, puffs=22, size=0.3):
    """A clump of leaves around the origin: small puffs around a dark core, lighter toward the top. `size` is how large the
    puffs are beside its height."""
    luck = Random(seed)
    m.ball(0.5, mixed(dark, "#0c2412", 0.35), scale=(w * 0.78, d * 0.78, h * 0.78), sides=10)
    turn = math.pi * (3 - math.sqrt(5))
    for k in range(puffs):
        up = 1 - 1.7 * (k + 0.5) / puffs  # hardly any underneath
        flat = math.sqrt(max(0, 1 - up * up))
        r = h * size * luck.uniform(0.75, 1.15)
        out = flat * math.cos(k * turn + seed), flat * math.sin(k * turn + seed), up
        with m.at(0.4 * w * out[0], 0.4 * d * out[1], 0.4 * h * up):
            level = 0.3 + 0.4 * up + luck.uniform(-0.12, 0.12)
            m.puff(r, lambda at, r=r, level=level: mixed(dark, light, level + 0.45 * at.z / r), out=out, blend=True)


def pine_cone(m, size):
    """Standing on the origin, `size` high, with its scales in rings."""
    rings = []
    count, around = 7, 14
    for i in range(count):
        for out, z in ((1, 0.05), (0.62, 0.11)):
            t = (i + 0.5) / count
            r = size * 0.36 * math.sin(math.pi * min(1, 0.22 + 0.76 * t)) ** 0.8 * out
            rings.append(
                [
                    (r * wave * math.cos(a), r * wave * math.sin(a), size * (0.02 + 0.94 * i / count + z))
                    for a, wave in ((math.tau * k / around, 1 + 0.16 * (-1) ** (k + i)) for k in range(around))
                ]
            )
    m.loft([*rings, [(0, 0, size)]], lambda face: "#8a5a36" if face.normal.z > 0.1 else "#4e2e1a")


def flame(m, h, lean: float = 0.0, seed=0.0):
    """A fire's tongues, curling up from the origin and facing -Y: orange with yellow and nearly white in them."""
    for color, share, ahead in (("#ff8420", 1, 0), ("#ffb52e", 0.72, 0.03), ("#fff0a8", 0.42, 0.055)):
        for x, tall, wide, bend in ((0, 1, 0.24, 0.1), (-0.17, 0.62, 0.15, -0.09), (0.18, 0.7, 0.16, 0.12)):
            top = h * tall * share
            rings = []
            for k in range(9):
                t = k / 8
                r = h * wide * share * (math.sin(math.pi * min(1, 0.18 + 0.82 * t)) ** 0.9) * (1 - 0.45 * t)
                middle = h * x * share + h * (bend + lean) * math.sin(t * 4.4 + seed) * t
                rings.append(
                    [
                        (middle + r * math.cos(a), -ahead * h * 2 + 0.45 * r * math.sin(a), top * t)
                        for a in (math.tau * i / 10 for i in range(10))
                    ]
                )
            x_top = sum(p[0] for p in rings[-1]) / 10
            m.loft([*rings[:-1], [(x_top, -ahead * h * 2, top)]], color, smooth=True, material="glow")


# --- soft and small ---


def pillow(m, w, color, h=0.12):
    """A square cushion lying on the origin, with a button in the middle and its corners drawn out."""
    outline = []
    for k in range(24):
        a = math.tau * k / 24
        c, s = math.cos(a), math.sin(a)
        r = 0.5 * w / max(abs(c), abs(s)) * (1 - 0.13 * abs(math.sin(2 * a)) ** 0.7 + 0.16 * abs(math.sin(2 * a)) ** 9)
        outline.append((r * c, r * s))
    rings = [
        [(x * share, y * share, h * z) for x, y in outline]
        for share, z in ((0.55, 0), (0.88, 0.2), (1, 0.46), (0.9, 0.72), (0.62, 0.94), (0.2, 1))
    ]
    m.loft([*rings, [(0, 0, h * 0.86)]], color, smooth=True)
    with m.at(z=h * 0.9):
        m.ball(w * 0.05, mixed(color, "#101010", 0.45), scale=(1, 1, 0.6), sides=6)


def mug(m, color="#ece8de", r=0.04, drink="#5a3420"):
    """With a handle to its right, and something hot in it."""
    m.lathe([(r * 0.85, 0), (r, r * 0.25), (r, r * 1.8), (r * 0.84, r * 1.8), (r * 0.84, r * 1.5), (0, r * 1.5)], color, sides=14)
    with m.at(z=r * 1.51):
        m.cyl(r * 0.83, 0.001, drink, sides=14)
    m.tube(
        [(r * (0.9 + 0.75 * math.sin(a)), 0, r * (0.95 - 0.58 * math.cos(a))) for a in (math.pi * k / 6 for k in range(7))],
        r * 0.17,
        color,
        sides=6,
    )


def lamp_shade(m, r, h, top=0.55, chain=True):
    """A lit shade standing on the origin, with ribs and rims, darker toward the bottom."""
    m.lathe(
        [(r, 0), (r * (1 + top) / 2 * 0.98, h / 2), (r * top, h), (0, h * 0.8)],
        lambda at: mixed("#f3dc94", "#fff6cf", at.z / h * 1.3),
        sides=22,
        material="glow",
        blend=True,
    )
    for k in range(11):
        a = math.tau * k / 11
        spots = [
            (share * 1.012 * math.cos(a), share * 1.012 * math.sin(a), z)
            for share, z in ((r, 0), (r * (1 + top) / 2 * 0.98, h / 2), (r * top, h))
        ]
        m.tube(spots, 0.0035, "#d9bf6e", sides=3, material="glow")
    for size, z in ((r, 0), (r * top, h)):
        with m.at(z=z - 0.008):
            m.lathe(
                [(size * 1.0, 0), (size * 1.045, 0.004), (size * 1.045, 0.016), (size * 0.98, 0.02)],
                "#d3b25c",
                sides=22,
                material="glow",
                open_ends=(True, True),
            )
    if chain:
        m.tube([(r * 0.55, -r * 0.6, 0), (r * 0.55, -r * 0.6, -h * 0.42)], 0.003, "#c99a3a", sides=3)
        with m.at(r * 0.55, -r * 0.6, -h * 0.46):
            m.ball(0.012, "#d9a83a", sides=6)
