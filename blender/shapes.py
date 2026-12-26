"""Shapes, colors and pieces that several rooms can use: outlines, painted pieces, steps with banisters, wool and leaves."""

import itertools
import math

from drawn import arc
from goods import hoop
from mathutils import Vector, noise
from rough import mixed

COPPER, COPPER_DARK = "#cf7238", "#b45f2c"


def ellipse(rx, ry, count=24, x=0.0, y=0.0, start=0.0, end=360.0):
    """So many points (x, y) along an ellipse, or along a part of one from one angle to another."""
    points = arc(x, y, rx, ry, start, end, count if end - start == 360 else count - 1)
    return [(x, y) for x, y, _ in points[:count]]


def bent(points, r, steps=5):
    """The same line with its corners rounded."""
    points = [Vector(p) for p in points]
    result = [points[0]]
    for i, (a, b, c) in enumerate(zip(points, points[1:], points[2:])):
        before, after = a - b, c - b
        reach = min(r, before.length * (0.5 if i else 0.95), after.length * (0.5 if c is not points[-1] else 0.95))
        start, end = b + before.normalized() * reach, b + after.normalized() * reach
        result += [start.lerp(b, t).lerp(b.lerp(end, t), t) for t in (k / steps for k in range(steps + 1))]
    return [*result, points[-1]]


def lying(m, points, z, color, thick=0.0, **kw):
    """A flat piece on the floor, its top at `z`. Its outline is given counterclockwise."""
    m.loft([[(x, y, h) for x, y in points] for h in (z - thick - 0.001, z)], color, open_ends=(True, False), **kw)


def patch(m, points, color, y=0.0, thick=0.006, **kw):
    """A flat piece on something that faces -Y. Its outline is given counterclockwise, as (x, z)."""
    with m.at(y=y - thick):
        m.slab(points, thick, color, **kw)


def fuzzy(points, much=0.006):
    """An outline with small teeth, as wool has."""
    result = []
    for i, ((ax, ay), (bx, by)) in enumerate(zip(points, [*points[1:], points[0]])):
        long = math.hypot(bx - ax, by - ay) or 1
        out = much if i % 2 else -much
        result.append((ax + (by - ay) / long * out, ay - (bx - ax) / long * out))
    return result


def banister(m, points, h=0.27):
    """A round handrail over a line of points, on thin posts, with a knob at its end."""
    m.tube(bent([(x, y, z + h) for x, y, z in points], 0.06, 4), 0.026, COPPER, sides=10)
    for (ax, ay, az), (bx, by, bz) in itertools.pairwise(points):
        count = max(1, round(math.hypot(bx - ax, by - ay) / 0.16))
        for k in range(count):
            t = k / count
            with m.at(ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t):
                m.cyl(0.013, h, COPPER_DARK, sides=8, smooth=True)
    with m.at(*points[-1]):
        m.cyl(0.022, h, COPPER, sides=10, smooth=True)
        with m.at(z=h):
            m.ball(0.036, COPPER, sides=10)


def broad_step(m, x1, x2, y1, y2, z, rise):
    """One step up toward +Y, with a rounded edge that stands out a little."""
    with m.at((x1 + x2) / 2, (y1 + y2) / 2):
        m.box(x2 - x1, y2 - y1, z - 0.02, "#b39985")
        with m.at(0, -0.012, z - 0.026):
            m.box(x2 - x1 + 0.03, y2 - y1 + 0.024, 0.026, "#f2d8c4", bevel=0.009)
        with m.at(0, -(y2 - y1) / 2 - 0.004, z - rise * 0.62):
            m.box(x2 - x1 - 0.02, 0.008, rise * 0.16, "#8d7565")


def corner(p):
    """A point as a mesh keeps it, to find it again when that is colored with `blend`."""
    return tuple(Vector(p))


def woolly(m, profile, colors, tuft=0.009, around=96, seed=0.0, is_open=False):
    """Spins (radius, height, how light) points like a lathe, with a surface like thick wool, from the first color to the
    second. `is_open` leaves out the face across its top."""
    tones, rings = {}, []
    for j, (r, z, light) in enumerate(profile):
        ring = []
        for k in range(around):
            a = math.tau * k / around
            out = noise.cell(Vector((k + 0.5, j + 0.5, seed + 0.5))) - 0.5 + 0.4 * noise.noise(Vector((k * 0.3 + seed, j * 1.3, seed)))
            far = r + (tuft * out if r > tuft * 3 else 0)
            p = (far * math.cos(a), far * math.sin(a), z + (tuft * 0.4 * out if z > 0.01 else 0))
            ring.append(p)
            tones[corner(p)] = light + 0.4 * out
        rings.append(ring)
    m.loft(rings, lambda p: mixed(colors[0], colors[1], tones[corner(p)]), blend=True, smooth=True, open_ends=(True, is_open))


def round_bed(m, r, colors, inside, h=0.19, seed=0.0):
    """A pet's round bed with a thick woolly rim."""
    rim = ((0.93, 0, 0.1), (0.98, 0.14, 0.2), (1.0, 0.3, 0.3), (1.0, 0.46, 0.4), (1.0, 0.62, 0.5), (0.99, 0.78, 0.7), (0.96, 0.92, 0.9))
    rim += ((0.915, 1.0, 1), (0.87, 1.03, 1), (0.82, 0.98, 0.9), (0.785, 0.86, 0.6))
    woolly(m, [(r * a, h * z, light) for a, z, light in rim], colors, seed=seed, is_open=True)
    hoop(m, [(r * a, h * z) for a, z in ((0.79, 0.9), (0.755, 0.6), (0.72, 0.36), (0.5, 0.3), (0, 0.29))], inside, sides=32)


def flower(m, r):
    """With five petals, facing -Y."""
    for k in range(5):
        with m.at(lean=72 * k + 10), m.at(z=r * 0.62):
            m.ball(r * 0.46, ("#ffd63a", "#f6bd24")[k % 2], scale=(0.9, 0.35, 1.05), sides=10)
    with m.at(0, -r * 0.14):
        m.ball(r * 0.34, "#e07f1c", scale=(1, 0.6, 1), sides=10)


def icicle(m, long, wide, color="#a6e2fa"):
    """Hangs down from the origin."""
    with m.at(tilt=180):
        m.lathe([(wide, -0.02), (wide * 0.8, long * 0.2), (wide * 0.62, long * 0.45), (wide * 0.3, long * 0.78), (0, long)], color, sides=8)


def ice_around(m, points):
    """Rough ice around an opening in a wall that faces -Y, given by the points (x, z) of its edge from the left foot over the
    top to the right foot. It is lightest at the top, where snow lies on it."""
    tones, rows = {}, []
    middle_x, middle_z = (sum(p[i] for p in points) / len(points) for i in (0, 1))
    steps = ((-0.02, 0.12), (-0.12, 0.03), (0.0, -0.07), (0.35, -0.13), (0.7, -0.09), (1.0, 0.0))
    line = [p.lerp(q, k / 4) for p, q in itertools.pairwise([Vector((x, 0, z)) for x, z in points]) for k in range(4)]
    for out, y in steps:
        row = []
        for k, p in enumerate(line):
            away = Vector((p.x - middle_x, 0, (p.z - middle_z) * 0.8)).normalized()
            rough = noise.noise(Vector((k * 0.33, out * 3, 0)))
            sharp = 0.35 * abs(math.sin(k * 0.9 + 4 * out))
            q = p + away * 0.13 * (out * (1 + 0.5 * rough) + 0.25 * rough) + Vector((0, y * (1 + 0.9 * rough + sharp) if y < 0 else y, 0))
            row.append(tuple(q))
            tones[corner(q)] = 0.55 + 0.9 * rough + 0.7 * max(0, away.z) * out
        rows.append(row)
    m.sheet(
        rows,
        lambda p: (
            mixed("#2f86c8", "#6cc4ee", tones[corner(p)] * 1.6)
            if tones[corner(p)] < 0.62
            else mixed("#6cc4ee", "#e2f6ff", (tones[corner(p)] - 0.62) * 2.4)
        ),
        blend=True,
    )


def lumps(m, points, size, seed=0):
    """Snow in soft heaps along a line."""
    for k, (x, y, z) in enumerate(points):
        with m.at(x, y, z):
            big = size * (0.85 + 0.35 * abs(math.sin(k * 2.3 + seed)))
            m.ball(big, lambda face: "#ffffff" if face.normal.z > 0.1 else "#cfe6f8", scale=(1.25, 0.95, 0.68), sides=14)


def hazard(m, w, deep, count=8):
    """Slanting stripes in yellow and black, lying on the origin."""
    m.box(w, deep, 0.012, "#2c2c30")
    for k in range(count):
        a, half = -w / 2 + w * k / count, w / count / 2
        x = [max(-w / 2, min(w / 2, v)) for v in (a, a + half, a + half + deep * 0.7, a + deep * 0.7)]
        lying(m, list(zip(x, (-deep / 2, -deep / 2, deep / 2, deep / 2))), 0.0135, "#ffd22e")


def beach_ball(m, r, colors):
    """Lies on the origin."""

    def color(face):
        x, y, z = face.calc_center_median()
        return "#ffffff" if abs(z) > r * 0.93 else colors[math.floor((math.atan2(y, x) / math.tau + 1) * 6) % len(colors)]

    with m.at(z=r, tilt=28, lean=20):
        m.ball(r, color, sides=24)


def swept(m, line, profile, color, **kw):
    """A moulding along a line on the floor, with mitred corners: its outline is given as (how far to the right of the line, height)."""
    points = [Vector((*p[:2], 0)) for p in line]
    ways = [(b - a).normalized() for a, b in itertools.pairwise(points)]
    rings = []
    for p, before, after in zip(points, [ways[0], *ways], [*ways, ways[-1]]):
        way = (before + after).normalized()
        right = Vector((way.y, -way.x, 0)) / way.dot(after)
        rings.append([(p.x + right.x * out, p.y + right.y * out, z) for out, z in profile])
    turns = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(profile, [*profile[1:], profile[0]]))
    m.loft(rings if turns < 0 else [ring[::-1] for ring in rings], color, **kw)


def plaster(m, x1, x2, z1, z2, color, holes=(), step=0.12, y=-0.004):
    """What a wall that faces -Y is painted with: `color` is a function of X and Z and blends from place to place. `holes` are
    (x1, x2, z1, z2)."""

    def ticks(low, high, edges):
        cuts = {low, high, *(edge for edge in edges if low < edge < high)}
        count = max(1, round((high - low) / step))
        even = [low + (high - low) * k / count for k in range(count)]
        return sorted(cuts | {tick for tick in even if all(abs(tick - cut) > step / 3 for cut in cuts)})

    xs, zs = ticks(x1, x2, [x for hole in holes for x in hole[:2]]), ticks(z1, z2, [z for hole in holes for z in hole[2:]])
    for low, high in itertools.pairwise(zs):
        run = [xs[0]]
        for a, b in itertools.pairwise(xs):
            is_open = any(left < (a + b) / 2 < right and under < (low + high) / 2 < over for left, right, under, over in holes)
            if not is_open:
                run.append(b)
            if (is_open or b == xs[-1]) and len(run) > 1:
                m.sheet([[(x, y, z) for x in run] for z in (low, high)], lambda p: color(p.x, p.z), blend=True)
            if is_open:
                run = [b]
