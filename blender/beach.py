"""What beach huts are made of and what lies about in them: bamboo poles, thatch, woven mats, surfboards, hammocks, parasols, nets,
shells, coconuts and towels.

What grows or frays by chance comes from `seed`.
"""

import itertools
import math
from random import Random

from goods import hoop
from lib import curve, sag
from mathutils import Vector
from rough import mixed

BAMBOO = ("#c08a34", "#f2d486")
STRAW = ("#a8742a", "#f0cc6c")
MAT = ("#96592a", "#cf934c")
ROPE, ROPE_DARK = "#d8bb80", "#a9854a"


# --- bamboo and rope ---


def pole(m, h, r=0.04, seed=0, colors: tuple[str, str] = BAMBOO, half=False, every=0.27):
    """An upright pole on the origin, with a rim at each joint. `half` leaves out its back, for one against a wall."""
    luck = Random(seed)
    count = max(1, round(h / every))
    joints = [h * (k + luck.uniform(-0.12, 0.12) * (0 < k < count)) / count for k in range(count + 1)]
    tone = luck.uniform(0.4, 0.75)
    rows = []
    for a, b in itertools.pairwise(joints):
        rows += [(a + 0.004, 1.0, tone - 0.4), ((a + b) / 2, 0.92, tone + 0.18)]
        rows += [(b - 0.018, 0.98, tone), (b - 0.007, 1.13, tone + 0.3)]
    sides = 5 if half else 10
    angles = [math.pi * (1 + k / 5) for k in range(sides + bool(half))]
    rings = [[(r * out * math.cos(a), r * out * math.sin(a), z) for a in angles] for z, out, _ in rows]
    tones = {round(z, 4): shade for z, _, shade in rows}

    def shade(p):
        return mixed(*colors, tones[min(tones, key=lambda z: abs(z - p.z))])

    if half:
        m.sheet(rings, shade, blend=True)
    else:
        m.loft(rings, shade, blend=True, open_ends=(True, False))


def bar(m, start, end, r=0.04, seed=0, **kw):
    """A `pole` from one point to another."""
    start, end = Vector(start), Vector(end)
    way = end - start
    with m.at(*start, turn=math.degrees(math.atan2(way.y, way.x)), lean=math.degrees(math.atan2(math.hypot(way.x, way.y), way.z))):
        pole(m, way.length, r, seed, **kw)


def lashing(m, r, high=0.07, cross=True):
    """Rope wound around something `r` thick that stands on the origin, `high` up, with a knot."""
    turns = max(2, round(high / 0.024))
    step = high / turns
    profile = []
    for k in range(turns):
        profile += [(r * 1.02, step * k), (r + step * 0.5, step * (k + 0.5))]
    hoop(m, [*profile, (r * 1.02, high)], lambda face: ROPE if face.normal.z > -0.2 else ROPE_DARK, sides=10)
    if cross:
        with m.at(0, -r - step * 0.4, high / 2, lean=35):
            m.ball(step * 0.9, ROPE, scale=(1.5, 0.8, 1), sides=6)
        for s in (-1, 1):
            m.tube([(0, -r - step * 0.5, high / 2), (s * 0.026, -r - 0.004, -0.035)], 0.005, ROPE, sides=4)


def rope(m, points, droop=0.0, r=0.011, color=ROPE, per_span=8):
    """Hung through some points."""
    m.tube(sag(points, droop, per_span) if droop else curve(points, 4 * len(points)), r, color, sides=6)


# --- straw ---


def thatch(m, w, run, drop, tiers=3, top=1.0, seed=0, colors: tuple[str, str] = STRAW, fringe=0.1, every=0.055):
    """A roof of straw that slopes down toward -Y from the origin, `w` wide at its lower edge and `top` times that above: tiers of bundles
    that hang over each other, frayed at their ends."""
    luck = Random(seed)
    long = math.hypot(run, drop)
    down, up = Vector((0, -run, -drop)) / long, Vector((0, -drop, run)) / long

    def at(u, s, over, below=0.0):
        """A point `u` across, -0.5 to 0.5, `s` of the way down, so far over the roof, and hanging lower than that."""
        return Vector((u * w * (top + (1 - top) * min(1, s)), 0, 0)) + down * long * s + up * over - Vector((0, 0, below))

    m.sheet([[at(-0.5 + k / 12, s, 0) for k in range(13)] for s in (1, 0.5, 0)], mixed(*colors, 0))
    flakes = []
    for tier in reversed(range(tiers)):
        end = (tier + 1) / tiers
        for layer in (0, 1):
            count = round(w * (top + (1 - top) * end) / every)
            for k in range(count):
                u = (k + 0.5 * layer + luck.uniform(0.1, 0.9)) / (count + 0.5) - 0.5
                half = every * luck.uniform(0.55, 0.8) / w
                low = end + (fringe * luck.uniform(-0.25, 0.75) - 0.05 * layer) / long
                start = max(0, end - 1.25 / tiers)
                tone, lean = luck.uniform(0.15, 0.75) + 0.12 * layer, luck.uniform(-0.25, 0.25) * every / w
                rows = []
                for share, over, wide in ((0, 0.006, 0.8), (0.55, 0.03, 1), (1, 0.034 + 0.014 * layer, 1.05)):
                    s = start + (low - start) * share
                    hang = max(0, s - 1) * long * 0.7
                    x = u + lean * share
                    rows.append([at(x - half * wide, s, over, hang), at(x, s, over + 0.013, hang), at(x + half * wide, s, over, hang)])
                for i, (high, lower) in enumerate(itertools.pairwise(rows)):
                    for side in (0, 1):
                        shade = mixed(*colors, tone + 0.22 * i - 0.2 * side)
                        flakes.append(((lower[side], lower[side + 1], high[side + 1], high[side]), shade))
                last = rows[-1]
                for i in range(3):  # frayed
                    a, b = (last[0].lerp(last[2], (i + j) / 3) for j in (0, 1))
                    tip = a.lerp(b, luck.uniform(0.2, 0.8)) + down * fringe * luck.uniform(0.2, 0.55) - Vector((0, 0, 0.02))
                    flakes.append(((tip, b, a), mixed(*colors, tone + luck.uniform(-0.1, 0.4))))
    m.flakes(flakes)


def woven(m, w, h, cell=0.08, colors: tuple[str, str] = MAT, seed=0):
    """A mat of palm leaves on a wall that faces -Y, standing on the origin: strips that go over and under each other."""
    luck = Random(seed)
    across, up = round(w / cell), round(h / cell)
    a, b = w / across, h / up
    m.sheet([[(x, -0.002, z) for x in (-w / 2, w / 2)] for z in (0, h)], mixed(colors[0], "#3c2210", 0.4))
    flakes = []
    for i, j in itertools.product(range(across), range(up)):
        x, z, tone = -w / 2 + a * i, b * j, luck.uniform(0.3, 0.75)
        if (i + j) % 2:  # level
            rows = [[(x + a * u, y, z + b * v) for u in (0, 0.5, 1)] for v, y in ((0.03, -0.006), (0.97, -0.006))]
            rows = [[(px, py - (0.007 if k == 1 else 0), pz) for k, (px, py, pz) in enumerate(row)] for row in rows]
            for k in (0, 1):
                corners = (rows[0][k], rows[0][k + 1], rows[1][k + 1], rows[1][k])
                flakes.append((corners, mixed(*colors, tone + 0.12 * (1 - 2 * k))))
        else:
            rows = [[(x + a * u, y, z + b * v) for u in (0.03, 0.97)] for v, y in ((0, -0.006), (0.5, -0.013), (1, -0.006))]
            for k in (0, 1):
                corners = (*rows[k], *rows[k + 1][::-1])
                flakes.append((corners, mixed(*colors, tone - 0.22 + 0.16 * k)))
    m.flakes(flakes)


# --- on the water ---


SHAPES = {
    "long": ((0, 0.3), (0.08, 0.62), (0.3, 0.92), (0.55, 1), (0.8, 0.86), (0.94, 0.52), (0.985, 0.28), (1, 0)),
    "short": ((0, 0.22), (0.06, 0.52), (0.25, 0.88), (0.48, 1), (0.72, 0.82), (0.88, 0.45), (0.96, 0.18), (1, 0)),
    "gun": ((0, 0), (0.05, 0.24), (0.25, 0.75), (0.5, 1), (0.74, 0.8), (0.9, 0.4), (0.97, 0.15), (1, 0)),
}
"""How wide surfboards are, from tail to nose."""


def board_edge(kind, long, wide, by=0.0, steps=26):
    """The outline of a surfboard that stands on its tail, `by` further in, counter-clockwise from the front."""
    right = [(max(0.0, x * wide / 2 - by), z * long) for z, x, _ in curve([(*p, 0) for p in SHAPES[kind]], steps)]
    right = [(x, min(max(z, by), long - by)) for x, z in right]
    return [p for p in right if p[0] > 0.001] + [(0, right[-1][1])] + [(-x, z) for x, z in reversed(right[:-1]) if x > 0.001]


def surfboard(m, long, wide, color, patches=(), kind="short", thick=0.04, rail="", rocker=0.03, back=False):
    """Stands on its tail and faces -Y, thick in its middle and bent forward at its nose. `patches` are painted on it, each an outline
    (x, z) and a color, and a stripe along its edge if `rail` has a color. `back` for one that is seen from there."""
    outline = board_edge(kind, long, wide)
    halves = [(z, x) for x, z in outline if x >= 0]

    def half(z):
        for (low, a), (high, b) in itertools.pairwise(halves):
            if low <= z <= high:
                return a + (b - a) * (z - low) / (high - low or 1)
        return halves[-1][1] if z > halves[-1][0] else halves[0][1]

    def place(x, z, way=-1.0):
        u, t = min(1, abs(x) / max(half(z), 0.004)), z / long
        ends = min(1, 6 * t + 0.35, 5 * (1 - t) + 0.25)
        return x, way * thick * ends * (1 - u**3) ** 0.6 - rocker * max(0, t - 0.55) ** 2 * 5, z

    if rail:
        patches = [(outline, rail), (board_edge(kind, long, wide, wide * 0.09), color), *patches]
    m.painted(outline, patches, color, place, step=0.07)
    if back:
        m.painted(outline, (), color, lambda x, z: place(-x, z, 0.5), step=0.12)


def stripe(x1, x2, low, high, lean=0.0):
    """An outline for a surfboard: from one side to the other, `lean` higher on the right."""
    return [(x1, low), (x2, low + lean), (x2, high + lean), (x1, high)]


def blossom(x, z, r, petals=5):
    """An outline of a flower."""
    points = []
    for k in range(petals * 6):
        a = math.tau * k / (petals * 6)
        far = r * (0.42 + 0.58 * abs(math.cos(a * petals / 2)) ** 0.7)
        points.append((x + far * math.cos(a), z + far * math.sin(a)))
    return points


def disc(x, z, r, count=14):
    return [(x + r * math.cos(a), z + r * math.sin(a)) for a in (math.tau * k / count for k in range(count))]


def flames(wide, low, high, tongues=5, seed=0):
    """An outline of a fire that climbs up a surfboard."""
    luck, points = Random(seed), [(wide / 2, low)]
    for k in range(tongues):
        right, left = wide * (0.5 - k / tongues), wide * (0.5 - (k + 1) / tongues)
        middle, rise = (right + left) / 2, 1 - 0.6 * abs(k - (tongues - 1) / 2) / tongues * 2
        tip = low + (high - low) * rise * luck.uniform(0.8, 1)
        root = low + (high - low) * 0.22
        points += [(right, root), (middle + wide * 0.09, root + (tip - root) * 0.45), (middle + wide * 0.03 * (-1) ** k, tip)]
        points += [(middle - wide * 0.06, root + (tip - root) * 0.4)]
    return [*points, (-wide / 2, low + (high - low) * 0.22), (-wide / 2, low)]


def waves(wide, z, high, count=3):
    """An outline of a row of waves across a surfboard, all the way down to its tail."""
    points = []
    for k in range(count * 8 + 1):
        t = k / 8 % 1
        points.append((wide * (0.5 - k / (count * 8)), z + high * (0.5 + 0.5 * math.cos(math.tau * t)) ** 1.6))
    return [(-wide / 2, -0.01), (wide / 2, -0.01), *points]


# --- hammocks, parasols and nets ---


HANGS = 0.5
"""How high up the ends of a `hammock` are."""


def hammock(m, colors, edge, low=0.13, reach=0.66):
    """Of striped cloth along X, on ropes that spread from a ring at either end. It sags as if somebody lay in it."""
    count, across = 18, 8

    def at(u, v):
        """So far along the cloth, -1 to 1, and across it."""
        x = u * reach * 0.7
        deep = low + (HANGS - 0.07 - low) * abs(u) ** 2.1
        wide = 0.215 - 0.075 * abs(u) ** 2
        return x, v * wide, deep + (0.1 - 0.02 * abs(u)) * abs(v) ** 2.4

    us, vs = [2 * k / count - 1 for k in range(count + 1)], [2 * k / across - 1 for k in range(across + 1)]

    def shade(face, darker=0.0):
        color = colors[int((face.calc_center_median().x / (reach * 0.7) + 1) / 2 * 13.999) % len(colors)]
        return mixed(color, "#201018", darker)

    rows = [[at(u, v) for u in us] for v in vs]
    m.sheet(rows, shade)
    m.sheet([[(x, y, z - 0.008) for x, y, z in row] for row in reversed(rows)], lambda face: shade(face, 0.25))
    luck = Random(3)
    for v in (-1, 1):
        m.tube([at(u, v) for u in us], 0.012, edge, sides=6)
        for k in range(1, 2 * count):  # its fringe
            x, y, z = at(k / count - 1, v)
            m.tube(
                [(x, y + v * 0.008, z), (x + luck.uniform(-0.008, 0.008), y + v * 0.02, z - luck.uniform(0.045, 0.065))],
                0.004,
                edge,
                sides=3,
            )
    for s in (-1, 1):
        m.tube([at(s, v) for v in vs], 0.014, "#8a5a30", sides=6)
        ring = (s * (reach - 0.05), 0, HANGS - 0.012)
        for v in vs[::1]:
            m.tube([at(s, v), ring], 0.005, ROPE, sides=4)
        m.tube([ring, (s * reach, 0, HANGS)], 0.013, ROPE, sides=6)


def parasol(m, colors, r=0.45, h=0.95, ribs=8):
    """Open, on its pole on the origin, with its cloth sagging between the ribs."""
    m.cyl(0.016, h, "#e9e2d0", sides=8, smooth=True)
    crown = h - 0.03

    def at(a, t):
        between = abs(math.sin(a * ribs / 2))
        far = r * math.sin(t * 1.2) / math.sin(1.2) * (1 - 0.05 * between * t)
        return far * math.cos(a), far * math.sin(a), crown - r * 0.62 * (1 - math.cos(t * 1.2)) - 0.012 * between * t

    each = 4
    ts = (1, 0.8, 0.6, 0.4, 0.2, 0.03)
    for k in range(ribs):
        angles = [math.tau * (k + i / each) / ribs for i in range(each + 1)]
        color = colors[k % len(colors)]
        rows = [[at(a, t) for a in angles] for t in ts]
        x, y, z = zip(*rows[0])
        rows.insert(
            0, [(px * 0.995, py * 0.995, pz - 0.035 + 0.012 * abs(2 * i / each - 1)) for i, (px, py, pz) in enumerate(zip(x, y, z))]
        )
        m.sheet(rows, color)
        m.sheet([[(px, py, pz - 0.006) for px, py, pz in row] for row in reversed(rows)], mixed(color, "#301018", 0.35))
        a = angles[0]
        m.tube([Vector(at(a, t)) - Vector((0, 0, 0.012)) for t in ts], 0.005, "#d8d0bc", sides=4)
        x, y, z = at(a, 0.55)
        m.tube([(0, 0, crown - r * 0.5), (x, y, z - 0.012)], 0.004, "#d8d0bc", sides=4)
    with m.at(z=crown - 0.005):
        m.lathe([(0.03, 0), (0.022, 0.014), (0.012, 0.02), (0.016, 0.04), (0, 0.055)], "#e9e2d0", sides=10)


def net(m, w, h, droop=0.12, cell=0.12, color="#f0e4c4", seed=0):
    """A fishing net hung by its upper corners and middle on a wall that faces -Y, from the origin down, with corks along its edge."""
    across, down, luck = 2 * round(w / cell / 2), round(h / cell), Random(seed)

    def at(i, j):
        u, v = i / across * 2 - 1, j / down
        top = -droop * (1 - (2 * abs(u) - 1) ** 2) * (1 - 0.3 * v)
        return Vector((u * w / 2 * (1 - 0.18 * v), -0.012 - 0.035 * v - 0.02 * math.sin(u * 6 + v * 2), top - h * v * (1 - 0.35 * u * u)))

    for way, i in itertools.product((-1, 1), range(-down, across + down + 1)):  # its cords, slanting down to either side
        line = [(i + way * j / 2, j / 2) for j in range(2 * down + 1) if 0 <= i + way * j / 2 <= across]
        if len(line) > 1:
            m.tube([at(*p) for p in line], 0.0055, color, sides=3)
    top = [at(i / 2, 0) for i in range(2 * across + 1)]
    m.tube(top, 0.009, ROPE_DARK, sides=5)
    for i in range(1, across, 2):
        with m.at(*at(i, 0), lean=90 + luck.uniform(-15, 15)):
            m.ball(0.026, ("#c8763a", "#d98c4a", "#e0564a")[i // 2 % 3], scale=(1, 1, 1.45), sides=8)


# --- small things ---


def coconut_drink(m, colors=("#f0722e", "#fff2c8"), straw="#8a4fd0", r=0.05):
    """A green coconut cut open, with a straw that curls and a paper parasol."""
    m.lathe(
        [(r * 0.5, 0), (r * 0.9, r * 0.35), (r, r * 0.8), (r * 0.94, r * 1.3), (r * 0.74, r * 1.62), (r * 0.62, r * 1.56), (0, r * 1.4)],
        lambda face: "#f6f2dc" if face.normal.z > 0.55 else "#6fb52e" if face.normal.z > -0.2 else "#4f8f24",
        sides=14,
    )
    line = [(0.012, 0, r * 1.4), (0.02, 0, r * 2.3)]
    line += [(0.034 + 0.013 * math.cos(k * 1.05), 0.013 * math.sin(k * 1.05), r * 2.4 + 0.0045 * k) for k in range(8)]
    m.tube([*line, (0.075, 0, r * 3.4)], 0.0045, straw, sides=5)
    with m.at(-0.022, 0, r * 1.4, lean=-24):
        m.cyl(0.0022, r * 1.5, "#e8d8b0", sides=5)
        with m.at(z=r * 1.05):
            m.loft(
                [[(r * 0.95 * math.cos(a), r * 0.95 * math.sin(a), 0) for a in (math.tau * k / 10 for k in range(10))], [(0, 0, r * 0.45)]],
                lambda face: colors[int((math.atan2(face.normal.y, face.normal.x) / math.tau + 1) * 10) % 2],
            )


def coconut(m, r=0.045, seed=0):
    """A brown one with its three dark eyes, and hair."""
    luck = Random(seed)
    with m.at(z=r * 0.95, turn=luck.uniform(0, 360), tilt=luck.uniform(20, 60)):
        m.ball(r, "#7a4a26", scale=(1, 1, 1.08), sides=12)
        flakes = []
        for _ in range(12):
            up, a = luck.uniform(-0.9, 0.8), luck.uniform(0, math.tau)
            flat = math.sqrt(1 - up * up)
            out = Vector((flat * math.cos(a), flat * math.sin(a), up * 1.08))
            side = Vector((-out.y, out.x, 0)).normalized() * r * 0.08
            tip = (out + Vector((0, 0, 0.35))).normalized() * r * 1.1
            flakes.append(((out * r * 1.01 - side, out * r * 1.01 + side, tip), luck.choice(("#a87444", "#5a3418", "#c08c54"))))
        m.flakes(flakes)
        for k in range(3):
            with m.at(r * 0.28 * math.cos(k * 2.1), r * 0.28 * math.sin(k * 2.1), r * 1.02):
                m.cyl(r * 0.13, 0.002, "#2e1a0c", sides=8)


def scallop(m, r, colors=("#f6e3cf", "#e8a894"), ribs=9, back=False):
    """A fluted shell that lies on the origin, open toward -Y. `back` for one that is seen from below too."""
    rows = []
    for t in (1, 0.75, 0.45, 0.12):
        row = []
        for k in range(2 * ribs + 1):
            a = math.radians(-70 + 140 * k / (2 * ribs))
            far = r * t * (1 + 0.05 * (-1) ** k * t)
            row.append(
                (
                    far * math.sin(a),
                    -far * math.cos(a) + r * 0.5,
                    r * (0.62 * math.sin(math.pi * t * 0.5 + 1.55 * t) * 0.6 + 0.05) + 0.045 * r * (-1) ** k,
                )
            )
        rows.append(row)
    rows.insert(0, [(x, y, 0) for x, y, _ in rows[0]])
    shade = lambda p: mixed(colors[1], colors[0], 0.5 + 0.5 * math.sin(math.hypot(p.x, p.y - r * 0.5) / r * 13))  # noqa: E731
    m.sheet(rows, shade, blend=True)
    if back:
        m.sheet(rows[::-1], shade, blend=True)
    with m.at(0, r * 0.48, r * 0.09):
        m.box(r * 0.62, r * 0.2, r * 0.18, colors[1], bevel=r * 0.05)


def starfish(m, r, color="#f0862e", seed=0):
    """Lies on the origin, thick in its middle, with bumps along its arms."""
    luck = Random(seed)
    light, dark = mixed(color, "#ffe6b0", 0.45), mixed(color, "#702010", 0.25)
    bend = [luck.uniform(-0.16, 0.16) for _ in range(5)]
    outline = []
    for k in range(30):
        a = math.tau * k / 30
        arm = 0.5 + 0.5 * math.cos(5 * a)
        far = r * (0.3 + 0.7 * arm**1.7)
        turn = a + bend[round(k / 6) % 5] * arm
        outline.append((far * math.cos(turn), far * math.sin(turn)))
    rings = [[(x * k, y * k, z * r) for x, y in outline] for k, z in ((1, 0), (0.93, 0.13), (0.6, 0.22), (0.25, 0.27))]
    m.loft([*rings, [(0, 0, r * 0.28)]], lambda p: mixed(dark, color, p.z / r * 6), blend=True, open_ends=(True, False))
    for k in range(5):
        for i in range(1, 4):
            t = i / 4.4
            a = math.tau * k / 5 + bend[k] * t
            with m.at(r * t * math.cos(a), r * t * math.sin(a), r * (0.28 - 0.16 * t * t)):
                m.ball(r * 0.065 * (1.2 - 0.5 * t), light, sides=5)


def towel(m, w, long, color, patches, seed=0, wave=0.012):
    """Lies on the origin along Y with soft folds. `patches` are painted on it."""
    n = 10
    side = [(-w / 2 + w * k / n, -long / 2) for k in range(n)] + [(w / 2, -long / 2 + long * k / n) for k in range(n)]
    outline = side + [(-x, -y) for x, y in side]

    def place(x, y):
        fold = 0.5 + 0.5 * math.sin(y * 9 + 2.1 * math.sin(x * 5 + seed) + seed)
        return x + 0.02 * math.sin(y * 7 + seed), y, 0.004 + wave * fold

    m.painted(outline, patches, color, place, step=0.06)
    skirt = [(*place(x, y)[:2], z) for z in (0, 1) for x, y in outline]
    half = len(outline)
    low, high = skirt[:half], [place(x, y) for x, y in outline]
    m.sheet([[*low, low[0]], [*high, high[0]]], mixed(color, "#ffffff", 0.25))
