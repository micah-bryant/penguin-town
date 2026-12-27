"""Ice and snow for caves: walls of ice in folds with openings in them, rims of snow with drips, icicles and spires.

What looks accidental here comes from `seed`, so that each piece differs from the next and every build is the same.
"""

import itertools
import math

from lib import curve
from mathutils import Vector, noise
from rough import mixed
from shapes import corner

SNOW, SNOW_SHADE = "#fbfcff", "#b3c8ee"
DEEP, BLUE, PALE = "#1f3488", "#3a62bc", "#86a9e8"


def wave(x, y, z=0.5):
    """Soft noise, from about -1 to 1."""
    return noise.noise(Vector((x, y, z))) * 1.6


def crease(value):
    """0 where noise changes its sign, and more to both sides of it: a hollow with a soft bottom."""
    return math.sqrt(value * value + 0.012) - 0.09


def shades_of_ice(tone):
    """From the darkest hollow, 0, to snow, 1."""
    steps = (DEEP, BLUE, PALE, SNOW)
    at = max(0, min(2.999, tone * 3))
    return mixed(steps[int(at)], steps[int(at) + 1], at % 1)


def toned(m, rows, tones, **kw):
    """A sheet through rows of points, with a tone for each of them that says its color."""
    known = {corner(p): t for row, line in zip(rows, tones) for p, t in zip(row, line)}
    m.sheet(rows, lambda p: shades_of_ice(known[corner(p)]), blend=True, smooth=True, **kw)


class IceWall:
    """A wall of ice that stands along a line on the floor, given by points (x, y) from left to right as seen from inside."""

    STEP = 0.075

    def __init__(self, points, h, seed=0.0, folds=lambda _: 0.2, cove=lambda _: 0.24):
        """`folds` and `cove` say for a point of the line how deep its folds are there and how far it leans in at the top."""
        line = [Vector((*p, 0)) for p in points]
        far = [0.0, *itertools.accumulate((b - a).length for a, b in itertools.pairwise(line))]
        count = round(far[-1] / self.STEP)
        self.h, self.seed = h, seed
        self.long, self.line = far[-1], []
        for k in range(count + 1):
            s = far[-1] * k / count
            i = min(len(line) - 2, max(0, sum(f <= s for f in far) - 1))
            self.line.append(line[i].lerp(line[i + 1], (s - far[i]) / (far[i + 1] - far[i])))
        self.folds, self.cove = ([much(p) for p in self.line] for much in (folds, cove))

    def near(self, x, y):
        """How far along the wall the point is that is nearest to this one."""
        k = min(range(len(self.line)), key=lambda k: (self.line[k] - Vector((x, y, 0))).length)
        return self.long * k / (len(self.line) - 1)

    def fold(self, s, z):
        """How far out the ice is there, from 0 in a crease to 1 on a round fold."""
        bend = 0.55 * wave(s * 0.7, z * 0.8, self.seed + 5)
        big = min(1, 1.9 * crease(wave(s * 1.25 + bend, z * 0.28, self.seed)))
        small = min(1, 1.8 * crease(wave(s * 2.6 + bend, z * 0.4, self.seed + 9)))
        return 0.74 * big**0.75 + 0.26 * small**0.8

    def out(self, s, z):
        up = max(0, min(1, (z - self.h * 0.68) / (self.h * 0.32)))
        foot = math.exp(-z / 0.16)
        k = max(0, min(len(self.line) - 1, round(s / self.long * (len(self.line) - 1))))
        return 0.09 + self.folds[k] * self.fold(s, z) * (1 - 0.4 * up) + self.cove[k] * up * up * (3 - 2 * up) + 0.07 * foot

    def at(self, s, z, out=None):
        """A point of its surface, or so far out from the line that it stands on."""
        at = max(0, min(1, s / self.long)) * (len(self.line) - 1)
        i = min(len(self.line) - 2, int(at))
        a, b = self.line[i], self.line[i + 1]
        way = self.line[min(i + 2, len(self.line) - 1)] - self.line[max(i - 1, 0)]
        inward = Vector((way.y, -way.x, 0)).normalized()
        p = a.lerp(b, at - i) + inward * (self.out(s, z) if out is None else out)
        return p.x, p.y, z

    def tone(self, s, z):
        """How light it is there: dark in creases, with pale streaks on the folds, and lighter toward its foot."""
        fold = self.fold(s, z)
        streak = max(0, wave(s * 4.2 + 0.8 * wave(s, z), z * 0.5, self.seed + 13) - 0.35)
        return 0.12 + 0.46 * fold + 0.5 * streak * fold + 0.05 * z / self.h + 0.3 * math.exp(-z / 0.14)

    def run(self, m, s, z, long, wide, seed=0.0):
        """Snow that has run down over the ice from there, thinner and thinner, and ends in a drop."""
        rows, tones, count = [], [], max(6, round(long / 0.05))
        for k in range(count + 1):
            t = k / count
            at = s + 0.07 * wave(t * long * 2.2, seed, 3.3)
            size = wide * (
                1.5 * (1 - t) ** 3 + max(0.55, 0.62 + 0.25 * wave(t * long * 4, seed)) + 0.45 * math.exp(-(((t - 0.93) / 0.05) ** 2))
            )
            size *= 1 if k < count else 0.1
            line = []
            for a in (math.pi * j / 6 for j in range(7)):  # it lies on the ice, whatever its shape
                beside = at - size * math.cos(a)
                line.append(self.at(beside, z - long * t, self.out(beside, z - long * t) - 0.006 + 0.6 * size * math.sin(a)))
            rows.append(line)
            tones.append([0.6 + 0.42 * math.sin(math.pi * j / 6) - 0.18 * t - 0.16 * (j < 2) for j in range(7)])
        toned(m, rows[::-1], tones[::-1])

    def skin(self, m, gaps=()):
        """The ice itself, with openings: each from so far along to so far along, and how high it is there, as a function that
        takes 0 to 1 across it. Gives back the line around each, over its top from left to right."""
        rows = round(self.h / 0.09)
        stops = [0.0, *(s for a, b, _ in gaps for s in (a, b)), self.long]
        edges = []
        for i, (a, b) in enumerate(itertools.pairwise(stops)):
            if b - a < 0.001:
                continue
            across = [a + (b - a) * k / max(1, round((b - a) / self.STEP)) for k in range(max(1, round((b - a) / self.STEP)) + 1)]
            top = gaps[i // 2][2] if i % 2 else lambda _: 0.0
            low = [top((s - a) / (b - a)) for s in across]
            places = [[(s, z + (self.h - z) * k / rows) for s, z in zip(across, low)] for k in range(rows + 1)]
            toned(m, [[self.at(*p) for p in row] for row in places], [[self.tone(*p) for p in row] for row in places])
            if i % 2:
                side = [low[0] * k / 24 for k in range(24)], [low[-1] * k / 24 for k in range(24)][::-1]
                around = [*((a, z) for z in side[0]), *zip(across, low), *((b, z) for z in side[1])]
                edges.append(around)
                # The thickness of the ice, seen inside the opening.
                front = [self.at(*p) for p in around]
                back = [self.at(s, z, -0.02) for s, z in around]
                toned(m, [back, front], [[0.05] * len(around), [0.3] * len(around)])
        return edges

    def crest(self, m, back=lambda _: 0.14, low=0.0, ways=(), dip=lambda *_: 0.0, snowy=2.0):
        """Snow along its top, and its plain outer side down to `low`, but for the ways through it: from so far along to so far.
        `back` is how far out it goes there, where it slopes down if that is far, and `dip` how much lower it is at a point. Snow
        lies on it as far across as `snowy`, 1 being its outer edge, and beyond that is bare ice."""
        count = len(self.line)
        every = [self.long * k / (count - 1) for k in range(count)]

        def hill(s, share):
            lumps = 0.06 * wave(s * 1.5, share * 1.5, self.seed + 21) + 0.035 * wave(s * 4, share * 2.5, self.seed + 23)
            p = self.at(s, 0, self.out(s, self.h) * (1 - share) - back(s) * share)
            slope = 0.55 * (back(s) - 0.14) * share**1.4
            return self.h + (0.14 + lumps) * math.sin(math.pi * 0.86 * share) * (1 - dip(*p[:2])) - 0.03 * dip(*p[:2]) - slope

        shares = (0, 0.08, 0.18, 0.3, 0.42, 0.55, 0.68, 0.8, 0.9, 1)
        places = [[self.at(s, hill(s, t), self.out(s, self.h) * (1 - t) - back(s) * t) for s in every] for t in shares]
        blue = [[max(0, 0.1 - abs(wave(s * 1.4, t * 1.3, self.seed + 25))) for s in every] for t in shares]
        tones = [[0.94 - 1.1 * b + 0.06 * wave(s * 2, t * 2, self.seed) for s, b in zip(every, line)] for t, line in zip(shares, blue)]
        for t, line in zip(shares, tones):
            for k, s in enumerate(every):
                bare = max(0, min(1, (t - snowy - 0.2 * wave(s * 1.1, 0.5, self.seed + 27)) / 0.16))
                line[k] += (0.36 + 0.14 * wave(s * 1.3, t * 1.5, self.seed + 29) - line[k]) * bare
        toned(m, places, tones)
        for i, turned in ((0, 1), (-1, -1)):  # closed at both ends
            over = [line[i] for line in places][::-turned]
            shades = [0.8 - 0.5 * k / len(over) for k in range(len(over))][::-turned]
            toned(m, [[(x, y, self.h - 0.02) for x, y, _ in over], over], [[0.35] * len(over), shades])
        feet = [self.h - 0.6 if any(a < s < b for a, b in ways) else low for s in reversed(every)]
        behind = [[self.at(s, z + (hill(s, 1) - z) * t, -back(s)) for s, z in zip(reversed(every), feet)] for t in (0, 0.5, 1)]
        toned(m, behind, [[0.12] * count, [0.25] * count, [0.5] * count])

    def end(self, m, is_first, back=0.14, low=0.0):
        """Where it is cut open, at its start or its end: the face toward the viewer."""
        s = 0 if is_first else self.long
        heights = [low, *(self.h * k / 24 for k in range(25))]
        shares = [k / 5 for k in range(6)]
        rows, tones = [], []
        for z in heights:
            outer, inner = Vector(self.at(s, z, -back)), Vector(self.at(s, max(z, 0)))
            inner.z = z
            row = [outer.lerp(inner, t) for t in shares]
            rows.append([tuple(p) for p in (row if is_first else row[::-1])])
            shade = [0.3 + 0.12 * wave(t * 2.2, z * 1.7, self.seed + 31) for t in shares]
            tones.append(shade if is_first else shade[::-1])
        toned(m, rows, tones)


def rim(m, points, size, seed=0.0, flat=0.8, tone=0.0, closed=False, tip=0.55, sides=12, hollows=0.0):
    """A soft edge of snow along a line: lumpy, white where light falls on it and blue below. `tip` is how thick its ends are.
    `hollows` makes it more uneven, and blue in its hollows."""
    line = [Vector(p) for p in points]
    long = sum((b - a).length for a, b in itertools.pairwise(line))
    count = max(3, round(long / 0.055))
    far = [0.0, *itertools.accumulate((b - a).length for a, b in itertools.pairwise(line))]
    path = []
    for k in range(count + 1):
        s = long * k / count
        i = min(len(line) - 2, max(0, sum(f <= s for f in far) - 1))
        path.append(line[i].lerp(line[i + 1], (s - far[i]) / max(1e-6, far[i + 1] - far[i])))
    rings, tones = [], {}
    along = path[1] - path[0]
    frame = along.to_track_quat("Z", "Y").to_matrix()
    for k, p in enumerate(path):
        before, along = along, path[min(k + 1, count)] - path[max(k - 1, 0)]
        frame = before.rotation_difference(along).to_matrix() @ frame
        end = 1 if closed else max(tip, math.sqrt(min(1, 0.05 + 0.18 * min(k, count - k))))
        r = size * end * max(0.75, 1 + 0.34 * wave(k * 0.17, 0.5, seed) + 0.13 * wave(k * 0.42, 3.5, seed))
        ring = []
        for j in range(sides):
            a = math.tau * j / sides
            way = frame @ Vector((math.cos(a), math.sin(a), 0))
            hollow = hollows * max(0, wave(k * 0.15, math.sin(a) * 0.8, seed + 11 + math.cos(a) * 0.8) - 0.1)
            q = p + way * r * (1 + 0.12 * wave(k * 0.2, math.sin(a), seed + 7 + math.cos(a)) - 0.5 * hollow)
            q.z = p.z + (q.z - p.z) * flat
            ring.append(tuple(q))
            light = way.dot(Vector((0, -0.5, 0.86)))
            tones[corner(q)] = 0.9 + 0.5 * light + tone - hollow
        rings.append(ring)
    if closed:
        rings[-1] = rings[0]
    m.loft(rings, lambda p: shades_of_ice(max(0.3, min(1, tones[corner(p)]))), blend=True, smooth=True, open_ends=(True, True))


DRIP = ((0, 1.7), (0.06, 1.15), (0.2, 0.72), (0.42, 0.5), (0.64, 0.4), (0.8, 0.36), (0.89, 0.44), (0.96, 0.32), (1, 0))
"""An icicle from its root to its tip: how far down, and how wide. It gets thinner, and ends in a drop."""


def drip(m, long, wide, seed=0.0, colors=(SNOW, "#c4d9f7", "#8fb4ec")):
    """An icicle that has run down and frozen: a little crooked, with a drop at its end. It hangs from the origin."""
    white, middle, blue = colors
    tones, rings = {}, []
    for t, r in DRIP:
        x, y = (0.16 * long * t * wave(t * 1.4, seed * 3.1, k) for k in (1, 5))
        ring = []
        for a in (math.tau * k / 8 for k in range(8)) if r else (0,):
            p = (x + wide * r * math.cos(a), y + wide * r * math.sin(a), -long * t)
            ring.append(p)
            tones[corner(p)] = 0.75 * t + 0.28 * math.cos(a + 0.6) if r else 0.35
        rings.append(ring)
    middle_of = lambda t: mixed(white, middle, t * 2.4) if t < 0.42 else mixed(middle, blue, (t - 0.42) * 2.4)  # noqa: E731
    m.loft(rings[::-1], lambda p: middle_of(tones[corner(p)]), blend=True, smooth=True, open_ends=(False, True))


def drips(m, points, spacing=0.13, long=(0.07, 0.3), wide=0.022, seed=0.0):
    """Icicles below a line, unevenly, where it is nearly level: long and short ones in groups."""
    line = [Vector(p) for p in points]
    after, k = spacing * 0.5, 0
    for a, b in itertools.pairwise(line):
        way = b - a
        while after < way.length:
            if abs(way.z) < 0.75 * way.length:
                size = max(0, min(1, 0.45 + 0.75 * wave(k * 0.83, 1.5, seed)))
                with m.at(*a.lerp(b, after / way.length)):
                    drip(m, long[0] + (long[1] - long[0]) * size**1.4, wide * (0.75 + 0.6 * size), seed + k)
            k += 1
            after += spacing * (1 + 0.55 * wave(k * 1.7, 0.5, seed + 4))
        after -= way.length


def spire(m, r, h, seed=0.0, lean=0.0):
    """Ice that has grown up from the floor: folds that wind around it, blue in their hollows, and snow on its top."""
    rings, tones, around = [], {}, 18
    for i in range(15):
        t = i / 14
        size = r * (1 - t) ** 0.72 * (1 + 0.13 * math.sin(t * 13 + seed * 2)) + r * 0.3 * math.exp(-t * 14) + 0.012
        ring = []
        for k in range(around):
            a = math.tau * k / around
            lobe = math.sin(a * 4 + t * 2.6 + seed) * (1 - 0.6 * t) * (1 - 0.7 * math.exp(-t * 9))
            far = size * (1 + 0.15 * lobe + 0.12 * wave(math.cos(a) * 1.3, math.sin(a) * 1.3, t * 3 + seed))
            p = (far * math.cos(a) + lean * h * t * t, far * math.sin(a), h * t * (1 + 0.02 * lobe))
            ring.append(p)
            tones[corner(p)] = (
                0.42 + 0.24 * lobe + 3.5 * max(0, t - 0.55 - 0.13 * lobe) + 0.6 * math.exp(-t * 11) + 0.9 * max(0, lobe - 0.6)
            )
        rings.append(ring)
    tip = (lean * h, 0, h * 1.015)
    tones[corner(tip)] = 1
    m.loft([*rings, [tip]], lambda p: shades_of_ice(tones[corner(p)]), blend=True, smooth=True, open_ends=(True, False))


def arch(half, high, count=16, power=2.6):
    """The points (x, z) of an opening with a round top, from its left foot over the top to its right one."""
    top = [math.pi - math.pi * k / count for k in range(count + 1)]
    size = 2 / power
    rounded = [(half * math.copysign(abs(math.cos(a)) ** size, math.cos(a)), high * (0.45 + 0.55 * abs(math.sin(a)) ** size)) for a in top]
    return [(-half, 0), (-half, high * 0.22), *rounded, (half, high * 0.22), (half, 0)]


def tunnel(m, points, half, high):
    """A round way through ice along points (x, y), from its mouth inward, getting darker, with a floor. Outside there is snow on it."""
    path = [Vector((x, y, 0)) for x, y, _ in curve([(*p, 0) for p in points], 13)]
    rows, tones, shell, ground = [], [], [], []
    for k, p in enumerate(path):
        way = (path[min(k + 1, 12)] - path[max(k - 1, 0)]).normalized()
        side = Vector((way.y, -way.x, 0))
        size = 1 + 0.05 * math.sin(k * 2.2)
        shape = arch(half * size, high * size)
        rows.append([tuple(p + side * x + Vector((0, 0, z))) for x, z in shape])
        ground.append([tuple(p + side * s * half * 1.25 + Vector((0, 0, -0.002))) for s in (-1, 0, 1)])
        shell.append([tuple(p + side * x * 1.2 + Vector((0, 0, z * 1.1))) for x, z in shape])
        shade = 0.4 * (1 - min(1, k / 7))
        tones.append([shade + 0.06 * math.sin(k * 2.2) + 0.05 * wave(k * 0.4, x * 2, z * 2) for x, z in shape])
    toned(m, rows[::-1], tones[::-1])
    shell[0] = [tuple(Vector(a).lerp(Vector(b), 0.5)) for a, b in zip(*shell[:2])]  # begins inside the wall, or it would show in the room
    toned(m, shell, [[0.2 + 0.7 * z / high for _, _, z in row] for row in shell])  # from outside, with snow on it
    toned(m, [[(x, y, 0) for x, y, _ in rows[-1]], rows[-1]], [[0.0] * len(rows[-1])] * 2)  # its end
    toned(m, ground, [[0.4 + 0.35 * max(0, 1 - k / 6) - 0.3 * k / 12] * 3 for k in range(13)])
