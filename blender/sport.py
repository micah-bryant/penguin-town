"""Things for sports, for shops and gyms: boards, boots, clothes, balls, an exercise bike, a sled and dummies in sportswear. They stand
on the origin and face -Y unless it says otherwise."""

import itertools
import math
from random import Random

from drawn import arc, cushion
from goods import hoop
from lib import curve, loop
from mathutils import Vector
from rough import mixed
from shapes import corner, ellipse

STEEL, STEEL_DARK, STEEL_LIGHT = "#8f94a8", "#4c4f66", "#c9cddd"
RUBBER = "#26262e"


# --- boards and boots ---


def snowboard(m, long, wide, color, patches=()):
    """Lies along X with its deck toward -Y and both ends bent forward, with two bindings on it. `patches` are painted on it, each an
    outline (x, z) and a color."""
    r, straight = wide / 2, long / 2 - wide / 2
    ends = [(straight + r * math.cos(a), r * math.sin(a)) for a in (math.radians(-90 + 15 * k) for k in range(13))]
    side = [(straight * t, r * (0.88 + 0.12 * t * t)) for t in (0.6, 0.2, -0.2, -0.6)]  # a little narrower in its middle
    outline = [*ends, *side, *((-x, -z) for x, z in ends), *((-x, -z) for x, z in side)]

    def place(x, z, y=0.0):
        return x, y - 0.55 * max(0, abs(x) - straight * 0.92) ** 1.6, z

    edge = mixed(color, "#101020", 0.45)
    m.painted(outline, [(outline, edge), ([(x * 0.972, z * 0.88) for x, z in outline], color), *patches], color, place, step=0.05)
    around = [*outline, outline[0]]
    m.sheet([[place(x, z, y) for x, z in around] for y in (0.02, 0)], edge)
    for s in (-1, 1):
        with m.at(s * long * 0.2, -0.002, 0, tilt=90, turn=0), m.at(turn=s * 9):
            binding(m, wide)


def binding(m, wide):
    """Lies on the origin, facing up: a plate, a high back and two straps with buckles."""
    deep = wide * 0.98
    m.box(0.075, deep * 0.86, 0.012, STEEL, bevel=0.004)
    for s in (-1, 1):
        with m.at(s * 0.036, -0.01, 0.01):
            m.box(0.01, deep * 0.66, 0.02, STEEL_DARK, bevel=0.003)
    with m.at(0, -deep * 0.36, 0.01, tilt=12):
        cushion(m, [(x * 0.034, 0.035 + z * 0.034) for x, z in ellipse(1, 1, 14)], 0.014, STEEL)
    for y, high in ((-deep * 0.08, 0.036), (deep * 0.24, 0.026)):
        strap = curve([(-0.04, y, 0.014), (-0.024, y, high), (0.024, y, high), (0.04, y, 0.014)], 9)
        m.sheet([[(x, py + w, z) for x, py, z in strap] for w in (-0.011, 0.011)], STEEL_DARK)
        with m.at(0.022, y, high - 0.004, lean=14):
            m.box(0.018, 0.016, 0.009, STEEL_LIGHT, bevel=0.002)


def chevrons(count, wide, start, step, thick=0.035):
    """Outlines of arrow heads one after another along a board, pointing to +X."""
    half = wide * 0.27
    for k in range(count):
        x = start + step * k
        yield [(x, -half), (x + thick, -half), (x + thick + half * 0.9, 0), (x + thick, half), (x, half), (x + half * 0.9, 0)]


def boot(m, color, kind="laced", sole="#3a2620"):
    """Its toe points toward -Y. "laced" for the snow, or "buckled" for skis, or high and plain of "rubber"."""
    dark, light = mixed(color, "#1a1018", 0.42), mixed(color, "#ffffff", 0.22)
    tall = {"laced": 0.15, "buckled": 0.18, "rubber": 0.2}[kind]
    foot = [(0.0, -0.032, 0.042, 0.092), (0.028, -0.034, 0.046, 0.094), (0.05, -0.028, 0.044, 0.084), (0.07, -0.01, 0.04, 0.06)]
    shaft = [(0.092, 0.012, 0.037, 0.043), (0.12, 0.018, 0.037, 0.04), (tall - 0.012, 0.022, 0.041, 0.045), (tall, 0.022, 0.044, 0.048)]

    def ring(y, rx, ry, z):
        """Narrower at the heel than at the toe."""
        return [(x * (1 - 0.12 * v), y + v * ry, z) for x, v in ellipse(rx, 1, 18)]

    m.loft([ring(-0.032, 0.049 * k, 0.1 * k, z) for z, k in ((0, 0.97), (0.006, 1), (0.02, 1), (0.024, 0.95))], sole)
    for k in range(5):  # its tread
        with m.at(0, -0.1 + 0.03 * k):
            m.box(0.1 - 0.012 * abs(k - 1), 0.012, 0.014, mixed(sole, "#000000", 0.35))
    with m.at(z=0.022):
        rings = [ring(y, rx, ry, z) for z, y, rx, ry in (*foot, *shaft)]
        m.loft(rings, lambda p: mixed(dark, light, 0.42 + 2.2 * p.z - 1.4 * p.y), blend=True, smooth=True, open_ends=(True, True))
        inner = [
            ring(0.022, rx, ry, z)
            for z, rx, ry in (
                (tall, 0.044, 0.048),
                (tall + 0.004, 0.038, 0.042),
                (tall - 0.03, 0.034, 0.036),
                (tall - 0.0305, 0.002, 0.002),
            )
        ]
        m.sheet([[*each, each[0]] for each in inner], mixed(color, "#120c14", 0.72))
        if kind == "laced":
            with m.at(0, 0.022, tall):
                hoop(m, [(0.045, -0.01), (0.051, 0.0), (0.045, 0.01), (0.04, 0.004)], light, sides=18)
            tongue = [(-0.085, 0.052), (-0.062, 0.076), (-0.036, 0.1), (-0.03, 0.128), (-0.032, tall + 0.02)]
            m.sheet([[(x, y - 0.002, z) for x in (-0.018, 0.018)] for y, z in tongue], mixed(color, "#e8d8b8", 0.45))
            for k in range(5):
                y, z = -0.078 + 0.0115 * k, 0.062 + 0.0155 * k
                for s in (-1, 1):
                    m.tube(
                        [(s * 0.022, y - 0.004, z), (0, y - 0.01, z + 0.005), (-s * 0.022, y + 0.003, z + 0.013)],
                        0.0036,
                        "#f2ead8",
                        sides=5,
                    )
            for s in (-1, 1):  # a bow
                m.tube(
                    [(0, -0.036, 0.142), (s * 0.02, -0.046, 0.152), (s * 0.032, -0.042, 0.138), (0, -0.038, 0.14)],
                    0.0032,
                    "#f2ead8",
                    sides=5,
                )
        elif kind == "buckled":
            for k, (y, z, w) in enumerate(((-0.072, 0.052, 0.082), (-0.048, 0.08, 0.076), (-0.03, 0.118, 0.074), (-0.026, 0.152, 0.08))):
                strap = [(-w / 2, y + 0.034, z - 0.008), (-w * 0.3, y + 0.006, z), (w * 0.3, y + 0.006, z), (w / 2, y + 0.034, z - 0.008)]
                m.tube(curve(strap, 8), 0.0065, light, sides=6)
                with m.at(w * 0.22 * (-1) ** (k // 2), y - 0.001, z - 0.008):
                    m.box(0.028, 0.012, 0.016, STEEL_LIGHT, bevel=0.003)
            with m.at(0, 0.022, tall - 0.004):
                hoop(m, [(0.045, 0), (0.05, 0.008), (0.044, 0.016), (0.037, 0.008)], dark, sides=18)
        else:
            with m.at(0, 0.022, tall - 0.006):
                hoop(m, [(0.045, 0), (0.05, 0.005), (0.049, 0.02), (0.041, 0.018)], light, sides=18)


# --- clothes ---


def jacket(m, color, style="buttons", trim="", seed=0, long=0.33):
    """Hangs from a hook at the origin and faces -Y, in deep folds, with a collar and cuffs: with "buttons" and a hood behind it, as a
    "hoodie" with a cord and a pocket, with a "zip" and padded, or as a plain "jumper"."""
    luck, dark, light = Random(seed), mixed(color, "#181024", 0.45), mixed(color, "#ffffff", 0.24)
    trim = trim or mixed(color, "#181024", 0.3)
    m.tube([(0, 0.0, -0.045), (0, 0, -0.01), (0.014, 0, 0.004), (0.004, 0, 0.02), (-0.012, 0, 0.01)], 0.005, STEEL_LIGHT, sides=5)
    m.tube([(-0.075, 0, -0.072), (0, 0, -0.045), (0.075, 0, -0.072)], 0.008, "#a8784a", sides=6)
    waves, turned = luck.choice((4, 5, 6)), luck.uniform(0, 6)
    padded = style == "zip"

    def size(down):
        """How wide and deep it is, and how deep its folds are, so far down."""
        rows = (
            (0, 0.036, 0.03, 0),
            (0.05, 0.066, 0.036, 0),
            (0.13, 0.092, 0.042, 0.02),
            (0.32, 0.088, 0.044, 0.06),
            (0.6, 0.09, 0.046, 0.12),
        )
        rows = (*rows, (0.86, 0.098, 0.05, 0.17), (1, 0.102, 0.052, 0.2))
        for a, b in itertools.pairwise(rows):
            if down <= b[0]:
                t = (down - a[0]) / (b[0] - a[0])
                return [x + (y - x) * t for x, y in zip(a[1:], b[1:])]
        return rows[-1][1:]

    def fold(a, down):
        return math.sin(waves * a + turned + 1.6 * math.sin(down * 4 + seed))

    levels = [0, 0.05, 0.13, 0.22, 0.32, 0.42, 0.52, 0.62, 0.72, 0.82, 0.92, 1.0]
    rings, tones = [], {}
    for down in reversed(levels):
        wide, deep, much = size(down)
        ring = []
        for a in (math.tau * k / 28 for k in range(28)):
            out = 1 + much * fold(a, down) + (0.07 * abs(math.sin(down * math.pi * 6)) if padded and down > 0.12 else 0)
            p = (wide * out * math.cos(a), deep * out * math.sin(a), -0.05 - long * down + 0.006 * math.sin(3 * a + seed) * down)
            ring.append(p)
            tones[tuple(Vector(p))] = 0.52 + 0.34 * fold(a, down) * min(1, down * 3) - 0.16 * down
        rings.append(ring)

    def cloth(p):
        tone = tones[tuple(p)]
        return mixed(color, light, (tone - 0.5) * 1.7) if tone > 0.5 else mixed(color, dark, (0.5 - tone) * 1.5)

    m.loft(rings, cloth, blend=True, smooth=True, open_ends=(True, True))
    for s in (-1, 1):  # its sleeves hang, each a little different
        swing = luck.uniform(-0.014, 0.014)
        line = [(s * 0.058, 0, -0.08), (s * 0.098, 0, -0.105), (s * (0.12 + swing), -0.008, -0.185), (s * (0.112 + swing), -0.022, -0.285)]
        path = [Vector(p) for p in curve(line, 11)]
        rings = []
        for k, p in enumerate(path):
            frame = (path[min(k + 1, 10)] - path[max(k - 1, 0)]).to_track_quat("Z", "Y").to_matrix()
            r = (0.036 - 0.0011 * k) * (1 + 0.07 * math.sin(k * 2.2 + seed + s))
            rings.append([p + frame @ Vector((x, y, 0)) for x, y in ellipse(r, r, 12)])
        m.loft(
            rings, lambda p, s=s: mixed(dark, light, 0.5 + 0.14 * math.sin(p.z * 70 + seed + s) - 4.5 * p.y - 0.3), blend=True, smooth=True
        )
        way = (path[-1] - path[-3]).normalized()
        m.tube([path[-1] - way * 0.012, path[-1] + way * 0.016], 0.0285, trim, sides=12)
    front = lambda x, down: (x, -size(down)[1] * (1 + size(down)[2]) - 0.004, -0.05 - long * down)  # noqa: E731
    if style in ("buttons", "hoodie"):
        with m.at(0, 0.03, -0.055, tilt=-16):  # its hood, open toward the front
            m.ball(0.06, color, scale=(1.05, 0.6, 0.85), sides=14)
            with m.at(0, -0.022, -0.004):
                m.ball(0.046, dark, scale=(1, 0.5, 0.82), sides=12)
        m.tube(
            curve([(-0.03, -0.03, -0.09), (-0.05, -0.022, -0.05), (0, -0.004, -0.012), (0.05, -0.022, -0.05), (0.03, -0.03, -0.09)], 13),
            0.011,
            light,
            sides=8,
        )
    if style in ("buttons", "zip"):
        for a, b in itertools.pairwise(levels[1:]):
            m.sheet([[front(x, down) for x in ((-0.014, 0.014) if style == "buttons" else (-0.006, 0.006))] for down in (b, a)], trim)
    if style == "buttons":
        for down in (0.2, 0.38, 0.56, 0.74):
            with m.at(*front(0, down)), m.at(tilt=90):
                m.lathe([(0.0095, 0), (0.0095, 0.004), (0.006, 0.0055), (0, 0.004)], "#f2e6c8", sides=10)
        for s in (-1, 1):
            with m.at(*front(s * 0.052, 0.72), turn=s * 24):
                m.box(0.046, 0.01, 0.034, trim, bevel=0.003)
    elif style == "zip":
        with m.at(*front(0, 0.2)):
            m.box(0.008, 0.008, 0.024, STEEL_LIGHT, bevel=0.002)
        with m.at(z=-0.056):
            hoop(m, [(0.038, -0.006), (0.043, 0.012), (0.04, 0.03), (0.034, 0.028), (0.034, 0.0)], trim, sides=16, squash=0.8)
        with m.at(*front(0.045, 0.26), turn=22):
            m.box(0.024, 0.006, 0.02, "#f2f0ea", bevel=0.002)
    elif style == "hoodie":
        pocket = [front(x, down) for x, down in ((-0.05, 0.86), (0.05, 0.86), (0.036, 0.6), (-0.036, 0.6))]
        m.sheet([[(x, y - 0.006, z) for x, y, z in row] for row in (pocket[:2], pocket[:1:-1])], trim)
        for s in (-1, 1):
            m.tube([(s * 0.014, -0.05, -0.088), (s * 0.018, -0.056, -0.13), (s * 0.016, -0.056, -0.165)], 0.0036, "#f4efe6", sides=5)
    else:
        with m.at(z=-0.056):
            hoop(m, [(0.04, -0.006), (0.046, 0.01), (0.044, 0.03), (0.036, 0.032), (0.034, 0.0)], light, sides=16, squash=0.85)
        for down in (0.36, 0.42):  # knitted bands
            line = [front(x, down) for x in (-0.05, -0.025, 0, 0.025, 0.05)]
            m.sheet([[(x, y - 0.001 + abs(x) * 0.28, z + up) for x, y, z in line] for up in (0, 0.011)], trim)


def heap(m, r, color, seed=0):
    """Something of cloth that has fallen on the floor, in deep folds."""
    dark, light, rings = mixed(color, "#3a1c08", 0.5), mixed(color, "#ffffff", 0.3), []

    def crease(a, k):
        return math.sin(3 * a + seed + k * 0.5) * 0.6 + math.sin(7 * a - seed * 2 + k * 0.9) * 0.4

    for k in range(9):
        t, ring = k / 8, []
        for a in (math.tau * i / 30 for i in range(30)):
            far = r * (1 - t * 0.97) * (1 + 0.2 * math.sin(2 * a + seed) + 0.14 * crease(a, 0) * (1 - t))
            high = r * (0.05 + 0.3 * math.sin(t * math.pi / 2) ** 0.8 * (1 + 0.45 * crease(a, k) * (1 - t * 0.6))) if k else 0.001
            ring.append((far * math.cos(a), far * 0.72 * math.sin(a), high))
        rings.append(ring)
    tones = {corner(p): 0.5 + 0.5 * crease(math.tau * i / 30, k) for k, ring in enumerate(rings) for i, p in enumerate(ring)}

    def cloth(p):
        return mixed(dark, light, 0.15 + 0.75 * tones.get(corner(p), 0.6))

    m.loft(rings, cloth, blend=True, smooth=True)


def clothes_pipe(m, w, garments, hang=0.16):
    """A pipe before a wall that faces -Y, on two brackets, `w` long and `hang` from the wall, with clothes along it: each how far
    along, how far it is turned, its color and style."""
    for s in (-1, 1):
        with m.at(s * w / 2, 0, 0), m.at(tilt=90):
            m.lathe([(0.03, 0), (0.03, 0.01), (0.013, 0.018), (0.013, hang)], STEEL, sides=14)
    m.tube([(-w / 2 - 0.03, -hang, 0), (w / 2 + 0.03, -hang, 0)], 0.013, STEEL_LIGHT, sides=10)
    for s in (-1, 1):
        with m.at(s * (w / 2 + 0.03), -hang):
            m.ball(0.02, STEEL, sides=10)
    for k, (x, turn, color, style) in enumerate(garments):
        with m.at(x, -hang, -0.014, turn=turn):
            jacket(m, color, style, seed=k * 3 + len(color) + round(x * 40))


# --- dummies ---


def penguin_dummy(m, shirt):
    """A penguin of painted plaster on a round stand, 0.5 high, in a shirt. Its flippers and what else it wears are up to whoever uses it."""
    black, sheen = "#2b2b35", "#4c4c5c"
    m.lathe(
        [(0.15, 0), (0.155, 0.008), (0.15, 0.022), (0.11, 0.03), (0, 0.032)],
        lambda face: STEEL_LIGHT if face.normal.z > 0.6 else STEEL,
        sides=26,
    )
    with m.at(z=0.03):
        for s in (-1, 1):
            with m.at(s * 0.055, -0.045, 0.014, turn=s * 14):
                m.ball(0.05, "#e8922a", scale=(0.86, 1.35, 0.36), sides=12)
        coat = [(0.075, 0.012), (0.112, 0.03), (0.132, 0.08), (0.134, 0.13), (0.118, 0.19), (0.09, 0.24), (0.07, 0.262)]
        m.lathe(coat, lambda p: mixed(shirt, "#141024", 0.28 - 1.5 * p.y - 0.6 * p.z), sides=24, blend=True)
        with m.at(0, 0, 0.335):
            m.ball(0.1, lambda face: sheen if face.normal.z > 0.75 else black, scale=(1.02, 0.96, 1), sides=20)
            with m.at(0, -0.078, -0.03):
                m.loft(
                    [[(x, -0.066 * out, z * 0.021) for x, z in ellipse(w, 1, 14)] for out, w in ((0, 0.056), (0.55, 0.046), (0.95, 0.018))],
                    "#f0a030",
                    smooth=True,
                )
                m.sheet(
                    [[(x, -0.066 * (1 - (x / 0.055) ** 2) - 0.0005, z) for x in (-0.05, -0.03, 0, 0.03, 0.05)] for z in (-0.003, 0.002)],
                    "#a85a18",
                )
            for s in (-1, 1):
                with m.at(s * 0.036, -0.082, 0.028):
                    m.ball(0.026, "#fbfbf8", scale=(0.86, 0.5, 1.12), sides=12)
                    with m.at(-s * 0.005, -0.011, -0.002):
                        m.ball(0.011, "#15151c", scale=(0.9, 0.5, 1.15), sides=8)


def flipper(m, points, color, thick=0.036):
    """Of a dummy, flat and pointed at its end, along some points."""
    path = [Vector(p) for p in curve(points, 9)]
    rings = []
    for k, p in enumerate(path):
        frame = (path[min(k + 1, 8)] - path[max(k - 1, 0)]).to_track_quat("Z", "Y").to_matrix()
        r = thick * (0.8 + 0.5 * math.sin(math.pi * (0.1 + 0.8 * k / 8))) * (1 if k < 7 else 0.78 if k == 7 else 0.42)
        rings.append([p + frame @ Vector((x, y, 0)) for x, y in ellipse(r, r * 0.55, 12)])
    m.loft(rings, color, smooth=True)


def pompom(m, r, colors=("#f08a2a", "#ffb04a", "#c8641a"), seed=0):
    """Centered on the origin: a ball of ribbons that stand out all over."""
    luck, blades = Random(seed), []
    m.ball(r * 0.62, colors[2], sides=12)
    turn, count = math.pi * (3 - math.sqrt(5)), 130
    for k in range(count):
        up = 1 - 2 * (k + 0.5) / count
        flat = math.sqrt(1 - up * up)
        out = Vector((flat * math.cos(k * turn), flat * math.sin(k * turn), up))
        side = out.cross(Vector((luck.uniform(-1, 1), luck.uniform(-1, 1), 0.4))).normalized() * r * 0.13
        far, bend = r * luck.uniform(0.86, 1.12), Vector((0, 0, -r * 0.16))
        color = colors[k % 2] if up > -0.2 else colors[2]
        foot, middle, tip = out * r * 0.5, out * r * 0.8 + bend * 0.2, out * far + bend
        for a, b, c in ((foot, middle, tip),):
            blades += [((a - side, a + side, b + side, b - side), color), ((b - side, b + side, c), mixed(color, "#ffffff", 0.18))]
            blades += [((b - side, b + side, a + side, a - side), color), ((c, b + side, b - side), color)]
    m.flakes(blades)


def hockey_player(m):
    """A dummy in blue with a helmet, holding its stick upright."""
    blue, white = "#2c4fc4", "#f4f4f8"
    penguin_dummy(m, blue)
    with m.at(z=0.03):
        for z, r in ((0.045, 0.121), (0.075, 0.1325)):  # bands round its shirt
            hoop(
                m,
                [(r + 0.0005, z), (r + 0.004, z + 0.002), (r + 0.004, z + 0.016), (r + 0.002, z + 0.018)],
                white if z < 0.05 else "#e8b82c",
                sides=24,
            )
        for s in (-1, 1):  # its collar
            m.tube([(0, -0.121, 0.175), (s * 0.045, -0.1, 0.22), (s * 0.07, -0.045, 0.252)], 0.011, white, sides=8)
        with m.at(0, -0.1355, 0.125, tilt=-8):
            m.text("7", 0.062, white, depth=0.006, bold=0.03)
        for line in (
            [(-0.09, 0, 0.21), (-0.15, -0.02, 0.16), (-0.185, -0.07, 0.15)],
            [(0.09, 0, 0.21), (0.15, -0.01, 0.15), (0.15, -0.05, 0.08)],
        ):
            flipper(m, line, blue, 0.04)
            x, y, z = line[-1]
            with m.at(x, y, z):
                m.ball(0.037, "#33333f", scale=(0.9, 1, 1), sides=12)
        with m.at(0, 0.004, 0.352):  # its helmet, with a cage before its face
            m.lathe([(0.107, 0.008), (0.112, 0.03), (0.104, 0.065), (0.076, 0.096), (0.035, 0.112), (0, 0.115)], white, sides=22)
            hoop(m, [(0.108, 0.002), (0.115, 0.007), (0.115, 0.022), (0.111, 0.026)], blue, sides=22)
            for y in (-0.03, 0.02):
                for s in (-1, 1):
                    with m.at(s * 0.045, y, 0.093, lean=s * 30):
                        m.box(0.016, 0.03, 0.008, "#8a90a4", bevel=0.003)
        for s in (-1, 1):
            m.tube([(s * 0.103, -0.02, 0.365), (s * 0.098, -0.05, 0.3), (0, -0.075, 0.262)], 0.006, "#33333f", sides=6)
    with m.at(-0.2, -0.1):  # held with its blade up
        m.tube([(0, 0, 0.0), (0, 0, 0.62)], 0.012, "#b07a48", sides=8)
        m.tube([(0, 0, 0.0), (0, 0, 0.1)], 0.0145, "#f0ece0", sides=8)
        blade = [(-0.012, 0.6), (0.02, 0.59), (0.13, 0.63), (0.135, 0.672), (0.11, 0.672), (-0.01, 0.645)]
        with m.at(y=-0.01):
            m.slab(blade, 0.02, "#c08a54", back_face=True)
            with m.at(y=-0.002):
                m.slab([(0.05, 0.602), (0.12, 0.628), (0.126, 0.67), (0.052, 0.657)], 0.024, "#33333f", back_face=True)


def cheerleader(m):
    """A dummy in a red dress with a pleated skirt, one fluffy ball up and one down."""
    red, white = "#d62f2c", "#f8f4f0"
    penguin_dummy(m, red)
    with m.at(z=0.03):
        count = 36
        pleats = [
            [
                (r * (1 + much * (-1) ** k) * math.cos(a), r * (1 + much * (-1) ** k) * math.sin(a), z)
                for k, a in ((k, math.tau * k / count) for k in range(count + 1))
            ]
            for r, z, much in ((0.188, 0.028, 0.045), (0.184, 0.042, 0.043), (0.158, 0.085, 0.03), (0.13, 0.128, 0.005))
        ]
        m.sheet(pleats[1:], red)
        m.sheet(pleats[:2], white)
        hoop(m, [(0.131, 0.122), (0.138, 0.126), (0.138, 0.14), (0.131, 0.144)], white, sides=24)
        for s in (-1, 1):
            m.tube([(0, -0.128, 0.16), (s * 0.05, -0.103, 0.212), (s * 0.072, -0.045, 0.25)], 0.0095, white, sides=8)
        for line in (
            [(-0.09, 0, 0.2), (-0.15, -0.03, 0.14), (-0.175, -0.07, 0.07)],
            [(0.09, 0, 0.21), (0.16, -0.02, 0.24), (0.195, -0.05, 0.33)],
        ):
            flipper(m, line, "#2b2b35", 0.036)
        with m.at(-0.18, -0.085, 0.045):
            pompom(m, 0.078, seed=2)
        with m.at(0.2, -0.055, 0.375):
            pompom(m, 0.082, seed=5)
        for s in (-1, 1):  # a bow on its head
            with m.at(s * 0.032, -0.02, 0.436, lean=s * 18):
                m.ball(0.032, "#f08a2a", scale=(1.15, 0.5, 0.75), sides=10)
        with m.at(0, -0.024, 0.434):
            m.ball(0.014, "#c8641a", sides=8)


# --- balls and exercise ---


def gym_ball(m, r, color="#a8248a"):
    """Large and soft, with grooves all around, a little flat where it lies."""
    dark, light = mixed(color, "#200828", 0.5), mixed(color, "#ffd0f8", 0.3)
    profile, count = [], 52
    for k in range(count + 1):
        a = math.pi * (k / count - 0.5)
        groove = 0.022 * max(0, math.cos(a * 17)) ** 10 * (abs(a) < 1.25)
        profile.append(
            (max(0.0, r * (1 - groove) * math.cos(a)) if 0 < k < count else 0, max(0.0, r * 0.97 + r * (1 - groove) * math.sin(a)))
        )

    def shade(p):
        turn = math.atan2(p.z - r * 0.97, math.hypot(p.x, p.y))
        return mixed(
            mixed(color, light, 0.8 * max(0, math.sin(turn)) ** 2), dark, 0.75 * max(0, math.cos(turn * 17)) ** 6 * (abs(turn) < 1.25)
        )

    m.lathe(profile, shade, sides=32, blend=True)
    with m.at(0, -r * 0.55, r * 1.78, tilt=33):
        m.cyl(0.012, 0.005, light, sides=10)


def ball_with_lines(m, r, color, lines, seed=0):
    """Centered on the origin, with two bands of `lines` across each other and two curved ones."""
    with m.at(turn=seed * 50, tilt=20 + 30 * seed, lean=15 * seed):
        m.ball(r, color, sides=20)
        for turn, tilt in ((0, 0), (0, 90), (90, 90)):
            with m.at(turn=turn), m.at(tilt=tilt):
                points = [(r * 1.004 * math.cos(a), r * 1.004 * math.sin(a), 0) for a in (math.tau * k / 24 for k in range(25))]
                m.tube(points, r * 0.028, lines, sides=4)


def patched_ball(m, r, dark="#2c2c36"):
    """Centered on the origin: white, with dark spots with five corners."""
    m.ball(r, "#f4f4f2", sides=20)
    golden = (1 + math.sqrt(5)) / 2
    for a, b in itertools.product((-1, 1), (-golden, golden)):
        for way in (Vector((0, a, b)), Vector((a, b, 0)), Vector((b, 0, a))):
            frame = way.to_track_quat("Z", "Y").to_matrix()
            turns = [math.tau * k / 5 for k in range(5)]
            m.flakes([([frame @ Vector((r * 0.36 * math.cos(t), r * 0.36 * math.sin(t), r * 0.945)) for t in turns], dark)])


def ball_cage(m, r=0.2, h=0.36):
    """A round basket of wire on a foot, full of balls."""
    with m.at():
        m.lathe([(r * 0.92, 0), (r * 0.95, 0.012), (r * 0.9, 0.024), (0, 0.026)], STEEL_DARK, sides=22)
        for z, wide in ((0.12, 0.98), (0.24, 1.03), (h, 1.08)):
            points = [(r * wide * math.cos(a), r * wide * math.sin(a), z) for a in (math.tau * k / 28 for k in range(29))]
            m.tube(points, 0.013 if z == h else 0.007, STEEL_LIGHT if z == h else STEEL, sides=7)
        for k in range(14):
            a = math.tau * k / 14
            m.tube(
                [(r * w * math.cos(a), r * w * math.sin(a), z) for w, z in ((0.9, 0.02), (0.98, 0.12), (1.08, h))], 0.006, STEEL, sides=5
            )
        for k, (x, y, z) in enumerate(
            (
                (-0.45, -0.4, 0.13),
                (0.5, -0.3, 0.12),
                (0.0, 0.5, 0.13),
                (-0.5, 0.05, 0.28),
                (0.08, -0.5, 0.27),
                (0.5, 0.2, 0.29),
                (0.0, 0.06, 0.41),
            )
        ):
            with m.at(x * r, y * r, z):
                if k in (3, 5):
                    patched_ball(m, 0.085)
                else:
                    color, lines = (
                        ("#e8762c", "#3a2a24"),
                        ("#f4d03a", "#3f62b8"),
                        ("#5aa845", "#f4f4ee"),
                        ("", ""),
                        ("#e8762c", "#3a2a24"),
                        ("", ""),
                        ("#f4d03a", "#3f62b8"),
                    )[k]
                    ball_with_lines(m, 0.088, color, lines, k)


def dumbbell_rack(m, w, colors):
    """Two slanting shelves between two ends of steel, with a pair of dumbbells for each color, the heavier ones below."""
    deep = 0.24
    for s in (-1, 1):
        with m.at(s * w / 2):
            m.loft(
                [
                    [(x, y, z) for y, z in ((-deep / 2, 0), (deep / 2, 0), (deep / 2, 0.4), (deep / 2 - 0.05, 0.4), (-deep / 2, 0.16))]
                    for x in (-0.014, 0.014)
                ],
                STEEL_DARK,
            )
            with m.at(0, 0, -0.001):
                m.box(0.06, deep + 0.05, 0.02, RUBBER, bevel=0.005)
    for y, z, size in ((-0.03, 0.13, 0.19), (0.055, 0.31, 0.155)):
        with m.at(0, y, z, tilt=16):
            m.box(w, 0.2, 0.012, STEEL)
            for edge in (-0.1, 0.1):
                with m.at(0, edge, 0.004):
                    m.box(w, 0.012, 0.03, STEEL_LIGHT, bevel=0.003)
            each = w / len(colors)
            for k, color in enumerate(colors):
                with m.at(-w / 2 + (k + 0.5) * each, 0, 0.012, turn=90):
                    dumbbell(m, size * (1 - 0.05 * k), color)


def dumbbell(m, size, color):
    """Lies along X: two heads with six sides on a ribbed handle."""
    r = size * 0.24
    with m.at(z=r * 0.87):
        with m.at(-size * 0.3, lean=90):
            m.cyl(r * 0.3, size * 0.6, STEEL_LIGHT, sides=10, smooth=True)
        for s in (-1, 1):
            with m.at(s * size * 0.2, lean=s * 90):
                hexagon = [
                    [(r * k * math.cos(a), r * k * math.sin(a), z) for a in (math.tau * i / 6 for i in range(6))]
                    for k, z in ((0.82, 0), (1, r * 0.2), (1, r * 1.05), (0.8, r * 1.3))
                ]
                m.loft(hexagon, lambda face: mixed(color, "#ffffff", 0.24) if face.normal.z > 0.6 else color)
                with m.at(z=r * 1.3):
                    m.cyl(r * 0.36, 0.002, "#f2f0ea", sides=10)


def exercise_bike(m):
    """Faces -Y, with the spot of its rider. The game draws what is on its screen."""
    white, shade, dark = "#f2f2f8", "#b9b6c8", RUBBER
    for y, w in ((-0.34, 0.34), (0.27, 0.4)):  # its feet, with rubber ends
        m.tube([(-w / 2, y, 0.03), (w / 2, y, 0.03)], 0.026, STEEL, sides=12)
        for s in (-1, 1):
            m.tube([(s * (w / 2 - 0.05), y, 0.031), (s * (w / 2 + 0.012), y, 0.031)], 0.031, dark, sides=12)
    # Its shell: a round nose over the wheel, low in the middle, and up again to the seat.
    side = [
        (-0.33, 0.1),
        (-0.27, 0.045),
        (-0.1, 0.05),
        (0.08, 0.045),
        (0.25, 0.045),
        (0.3, 0.075),
        (0.2, 0.12),
        (0.155, 0.145),
        (0.08, 0.145),
        (0.0, 0.15),
        (-0.06, 0.21),
        (-0.1, 0.33),
        (-0.16, 0.4),
        (-0.26, 0.385),
        (-0.35, 0.27),
    ]
    outline = loop([(y, z) for y, z in side], 54)
    cy, cz = -0.08, 0.16
    rings = [
        [(x, cy + (y - cy) * k, cz + (z - cz) * k) for y, z in outline]
        for x, k in ((-0.085, 0.84), (-0.077, 0.94), (-0.05, 1), (0.05, 1), (0.077, 0.94), (0.085, 0.84))
    ]
    m.loft(
        rings, lambda face: white if face.normal.z > -0.2 and abs(face.normal.x) < 0.97 else "#dcdae6" if face.normal.z > -0.2 else shade
    )
    for s in (-1, 1):
        with m.at(s * 0.085, -0.17, 0.21, lean=s * 90):  # a disc over the wheel, with a stripe round it
            m.lathe([(0.108, 0), (0.108, 0.004), (0.094, 0.007)], "#7a5fc0", sides=26, open_ends=(True, True))
            m.lathe([(0.094, 0.006), (0.03, 0.012), (0, 0.012)], white, sides=26)
        with m.at(s * 0.08, -0.09, 0.1, lean=s * 90):  # the crank with its pedal
            m.cyl(0.024, 0.02, STEEL, sides=12)
        way = s * 0.055
        m.tube([(s * 0.096, -0.09, 0.1), (s * 0.098, -0.09 + way, 0.1 + way * 0.35)], 0.009, STEEL_DARK, sides=7)
        with m.at(s * 0.12, -0.09 + way, 0.09 + way * 0.35):
            m.box(0.05, 0.05, 0.014, dark, bevel=0.005)
    # The saddle on its post.
    m.tube([(0, 0.12, 0.1), (0, 0.13, 0.15)], 0.022, STEEL_DARK, sides=10)
    saddle = [
        (0.05, 0.215),
        (0.105, 0.19),
        (0.115, 0.13),
        (0.075, 0.08),
        (0.03, 0.02),
        (0, -0.01),
        (-0.03, 0.02),
        (-0.075, 0.08),
        (-0.115, 0.13),
        (-0.105, 0.19),
        (-0.05, 0.215),
    ]
    seat = loop(saddle[::-1], 30)
    m.loft(
        [
            [(x * k, 0.12 + (y - 0.12) * k, z) for x, y in seat]
            for k, z in ((0.55, 0.128), (0.95, 0.143), (1, 0.158), (0.9, 0.17), (0.5, 0.173))
        ],
        lambda face: "#3c3c48" if face.normal.z > 0.6 else dark,
    )
    # The bars, and the screen between them.
    m.tube([(0, -0.2, 0.32), (0, -0.27, 0.45)], 0.026, shade, sides=12)
    m.tube(
        curve(
            [
                (-0.15, -0.13, 0.37),
                (-0.155, -0.22, 0.4),
                (-0.09, -0.28, 0.41),
                (0.09, -0.28, 0.41),
                (0.155, -0.22, 0.4),
                (0.15, -0.13, 0.37),
            ],
            17,
        ),
        0.014,
        STEEL,
        sides=8,
    )
    for s in (-1, 1):
        m.tube([(s * 0.1505, -0.2, 0.395), (s * 0.15, -0.125, 0.367)], 0.019, dark, sides=10)
    with m.at(0, -0.285, 0.43, tilt=42), m.at(turn=180):  # toward whoever rides
        cushion(m, [(x * 0.13, 0.065 + z * 0.085) for x, z in ellipse(1, 1, 24)], 0.035, "#34343f")
        with m.at(0, -0.001, 0.066):
            m.box(0.15, 0.006, 0.07, "#141a26", bevel=0.002)
            with m.at(0, -0.0045, 0.035):
                m.moving("waveTeal", 0.12)
        for k, color in enumerate(("#e0433a", "#f0c42f", "#4fc05a")):
            with m.at(-0.04 + 0.04 * k, -0.002, 0.026), m.at(tilt=90):
                m.cyl(0.009, 0.005, color, sides=10)
    m.spot("ride", 0, 0.1, 0.17)


def swim_ring(m, r=0.295, thick=0.135):
    """Large and red, with a floor to sit on, seams between its panels, a valve and a patch."""
    red, dark, pale = "#c4323a", "#701a20", "#e2807e"
    count, panels = 54, 6

    def at(a, b, out=1.0):
        """A point round the ring and round its tube, which is pulled in a little at each seam."""
        pulled = 1 - 0.05 * max(0, math.cos(a * panels)) ** 24
        flat = thick * pulled * out
        return (
            (r + flat * 1.06 * math.cos(b)) * math.cos(a),
            (r + flat * 1.06 * math.cos(b)) * math.sin(a),
            thick * 0.86 + flat * 0.86 * math.sin(b),
        )

    def shade(p):
        up = (p.z / thick - 0.86) / 0.86
        inner = math.hypot(p.x, p.y) < r - thick * 0.45
        return (
            mixed(red, pale, 0.75 * max(0, up) ** 2.4)
            if up > 0 and not inner
            else mixed(red, dark, min(1, 0.55 * max(0, -up) + 0.5 * inner))
        )

    ways = [math.tau * k / count for k in range(count + 1)]
    m.sheet([[at(a, b) for a in ways] for b in (math.tau * k / 20 - math.pi / 2 for k in range(21))], shade, blend=True, smooth=True)
    for k in range(panels):
        a = math.tau * k / panels
        m.tube([at(a, b, 1.012) for b in (math.pi * j / 10 for j in range(-3, 13))], 0.0042, dark, sides=5)
    for b in (math.pi * 0.27, math.pi * 0.73):  # along its top
        m.tube([at(a, b, 1.005) for a in ways], 0.0032, mixed(red, dark, 0.6), sides=4)
    m.cyl(r - thick * 0.55, 0.075, dark, sides=26)
    for k in range(4):
        m.sheet(
            [
                [(0.02 * math.cos(a) * j, 0.02 * math.sin(a) * j, 0.0765) for j in (2, 7)]
                for a in (k * math.pi / 2 + 0.3, k * math.pi / 2 + 0.38)
            ],
            "#9a2c30",
        )
    with m.at(*at(-1.9, 0.75, 1.0), turn=0, tilt=38, lean=-12):
        m.lathe(
            [(0.026, -0.004), (0.026, 0.004), (0.014, 0.008), (0.012, 0.026), (0.016, 0.028), (0.016, 0.036), (0, 0.038)],
            "#f0e6da",
            sides=14,
        )
    with m.at(turn=math.degrees(-1.2)):
        rows = [[at(a, b, 1.03) for a in (-0.14, -0.07, 0, 0.07, 0.14)] for b in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0)]
        m.sheet(rows, "#e2a03c")


# --- the test sled ---


def test_sled(m):
    """A yellow sled to try, on a stand that can be turned and tilted, with a red seat and a steering wheel. Faces -Y."""
    yellow, dark, light, red = "#e09c1c", "#8f5a12", "#f9c95e", "#8c2622"
    # The stand: a foot, a post with a knob, and a plate.
    m.lathe([(0.2, 0), (0.205, 0.01), (0.19, 0.022), (0.06, 0.034), (0.05, 0.05)], STEEL, sides=26)
    for k in range(5):
        a = math.tau * k / 5 + 0.3
        with m.at(0.16 * math.cos(a), 0.16 * math.sin(a), 0.026):
            m.ball(0.012, STEEL_DARK, sides=8)
    m.cyl(0.042, 0.1, STEEL_LIGHT, sides=16)
    for s in (-1, 1):
        with m.at(s * 0.04, 0, 0.062, lean=s * 90):
            m.cyl(0.012, 0.1, STEEL_DARK, sides=8)
            with m.at(z=0.1):
                m.lathe([(0.032, 0), (0.036, 0.008), (0.032, 0.022), (0, 0.024)], STEEL, sides=12)
    with m.at(z=0.082):
        m.box(0.42, 0.66, 0.016, STEEL_LIGHT, bevel=0.005)
        for s in (-1, 1):
            with m.at(s * 0.205, 0, 0.0):
                m.box(0.02, 0.66, 0.036, STEEL, bevel=0.005)
    # The hull, by how far along: half its width, how high its floor is, and how high its sides.
    ribs = (
        (-0.43, 0.05, 0.13, 0.17),
        (-0.4, 0.1, 0.075, 0.2),
        (-0.33, 0.15, 0.03, 0.215),
        (-0.22, 0.18, 0.012, 0.2),
        (-0.08, 0.19, 0.006, 0.165),
    )
    ribs = (
        *ribs,
        (0.06, 0.19, 0.006, 0.15),
        (0.2, 0.188, 0.006, 0.18),
        (0.3, 0.182, 0.01, 0.25),
        (0.37, 0.165, 0.02, 0.29),
        (0.4, 0.14, 0.04, 0.29),
    )
    with m.at(z=0.1):

        def rib(y, half, low, high, inside):
            """A cut across it, from its left rim down and up to the right one."""
            thick = 0.026 if inside else 0
            half, low = half - thick, low + thick * 1.1
            points = [(-half * 1.06, high), (-half, low + (high - low) * 0.5), (-half * 0.9, low + (high - low) * 0.16), (-half * 0.6, low)]
            return [(x, y, z) for x, z in [*points, (0, low), *((-x, z) for x, z in reversed(points))]]

        def smooth(inside):
            rows = [rib(*each, inside) for each in ribs]
            return list(zip(*[curve(line, 28) for line in zip(*rows)]))

        outer, inner = smooth(False), smooth(True)
        m.sheet([row[::-1] for row in outer], lambda p: mixed(dark, yellow, 0.35 + 4.2 * p.z), blend=True, smooth=True)
        m.sheet(inner, lambda p: mixed("#6a4210", yellow, 0.15 + 3.4 * p.z), blend=True, smooth=True)
        for side in (0, -1):
            m.tube([Vector(a[side]).lerp(Vector(b[side]), 0.5) for a, b in zip(outer, inner)], 0.0155, light, sides=8)
        # Its nose is closed, up to before the wheel, and so is its back.
        cover = [row for row in outer if row[0][1] < -0.16]
        rows = []
        for row in cover:
            x, y, z = row[-1]
            up = 0.03 * min(1, max(0, y + 0.43) * 9)
            rows.append([(x * t, y, z + up * (1 - t * t) + 0.004) for t in (-1, -0.66, -0.33, 0, 0.33, 0.66, 1)])
        m.sheet(rows, lambda p: mixed(yellow, light, 3 * (p.z - 0.17)), blend=True, smooth=True)
        for row, way in ((outer[0], 1), (outer[-1], -1), (inner[-1], 1)):  # its tip, and behind its seat, from there and from here
            m.sheet([row[::way], [(x, y, row[0][2] + 0.005) for x, y, _ in row[::way]]], yellow)
        for x in (-0.05, 0.05):  # two stripes over the nose
            line = [(x, row[3][1], row[3][2] - 0.03 * (x / 0.18) ** 2 + 0.0015) for row in rows]
            m.sheet([[(px + w, y, z) for w in (-0.014, 0.014)] for px, y, z in line], red)
        # Its seat, of two cushions with seams.
        with m.at(0, 0.13, 0.03):
            cushion_flat(m, 0.27, 0.27, 0.034, red)
        with m.at(0, 0.305, 0.06, tilt=-14):
            cushion(m, [(x * 0.12, 0.085 + z * 0.09) for x, z in ellipse(1, 1, 26)], 0.045, red)
            for x in (-0.045, 0, 0.045):
                m.tube([(x, -0.003, 0.02), (x, -0.004, 0.15)], 0.003, "#5e1a18", sides=4)
        # The wheel on its column.
        green, column = "#5f8f86", [(0, -0.19, 0.16), (0, -0.09, 0.225)]
        m.tube(column, 0.017, STEEL_DARK, sides=10)
        with m.at(0, -0.09, 0.223, tilt=-50):
            m.ring(0.088, 0.013, green)
            for a in (90, 210, 330):
                x, y = 0.084 * math.cos(math.radians(a)), 0.084 * math.sin(math.radians(a))
                m.tube([(0, 0, 0.012), (x, y, 0.012)], 0.009, green, sides=7)
            m.lathe([(0.028, 0.004), (0.028, 0.018), (0.018, 0.024), (0, 0.025)], "#d8e4dc", sides=14)
        m.spot("sled", 0, 0.12, 0.08)
        for s in (-1, 1):  # what it slides on
            line = [(s * 0.13, -0.42, 0.075), (s * 0.135, -0.36, 0.0), (s * 0.135, -0.2, -0.008), (s * 0.135, 0.36, -0.008)]
            m.tube(curve(line, 16), 0.011, "#dcd8c8", sides=7)


def cushion_flat(m, w, deep, high, color):
    """A seat that lies on the origin, with round edges and two seams along Y."""
    ring = [
        (math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)) * w / 2, math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a)) * deep / 2)
        for a in (math.tau * (k + 0.5) / 28 for k in range(28))
    ]
    m.loft(
        [[(x * k, y * k, high * z) for x, y in ring] for k, z in ((0.96, 0), (1, 0.4), (0.96, 0.8), (0.85, 1))],
        lambda face: mixed(color, "#ffffff", 0.1) if face.normal.z > 0.6 else color,
    )
    for x in (-w / 6, w / 6):
        m.tube([(x, -deep * 0.4, high + 0.0005), (x, deep * 0.4, high + 0.0005)], 0.003, mixed(color, "#100808", 0.45), sides=4)


# --- on the wall ---


def basketball_hoop(m, w=0.86, h=0.52, out=0.25, up=0.05):
    """On a wall that faces -Y: a white board around the origin, and a rim whose middle is `out` before the wall and `up` over the
    origin, with a net."""
    grey = "#8c8ca0"

    def board(k, grow=0.0):
        r, top = 0.13, 0.17
        ring = arc(w / 2 - r, r - h / 2, r, r, -90, 0, 6) + arc(w / 2 - top, h / 2 - top, top, top, 0, 90, 8)
        half = [(x, z) for x, z, _ in ring]
        points = [*half, *((-x, z) for x, z in reversed(half))]
        return [(x * k + math.copysign(grow, x), z * k + math.copysign(grow, z)) for x, z in points]

    for s in (-1, 1):  # what holds it
        with m.at(s * 0.2, -0.02, -0.1):
            m.box(0.05, 0.04, 0.24, STEEL_DARK)
    m.loft(
        [[(x, y, z) for x, z in board(k)] for y, k in ((-0.03, 0.99), (-0.036, 1), (-0.052, 1), (-0.058, 0.985))],
        lambda face: "#f6f4ee" if face.normal.y < -0.5 else grey,
    )
    edge = board(0.955)
    m.tube([(x, -0.0585, z) for x, z in [*edge, edge[0]]], 0.006, "#c9c6d2", sides=5)
    red = "#c8322c"
    for x, z, bw, bh in ((0, 0.015, 0.33, 0.028), (0, 0.18, 0.33, 0.028), (-0.151, 0.03, 0.028, 0.16), (0.151, 0.03, 0.028, 0.16)):
        with m.at(x, -0.0585, z - 0.03):
            m.box(bw, 0.004, bh, red)
    for x, z in ((-0.36, -0.2), (0.36, -0.2), (-0.36, 0.15), (0.36, 0.15)):
        with m.at(x, -0.058, z, tilt=90):
            m.cyl(0.012, 0.006, grey, sides=8)
    # The rim on its bracket.
    rust, r = "#d9622c", 0.14
    with m.at(0, -0.075, up - 0.055):
        m.box(0.13, 0.035, 0.085, "#9c3f24", bevel=0.008)
        for x, z in ((-0.045, 0.02), (0.045, 0.02), (-0.045, 0.064), (0.045, 0.064)):
            with m.at(x, -0.017, z, tilt=90):
                m.cyl(0.008, 0.006, STEEL_LIGHT, sides=6)
    with m.at(0, -out, up - 0.012):
        # Eight sides, none of which faces straight down: the model leaves those out.
        hoop(
            m, [(r + 0.012 * math.cos(a), 0.012 + 0.012 * math.sin(a)) for a in (math.pi * (k / 4 - 0.5) for k in range(9))], rust, sides=32
        )
        levels = [(0.138, 0.004), (0.126, -0.055), (0.108, -0.115), (0.094, -0.175), (0.092, -0.225)]
        count = 12
        for way, k in itertools.product((-1, 1), range(count)):
            line = [
                (wide * math.cos(a), wide * math.sin(a), z)
                for a, (wide, z) in ((math.tau * (k + way * j * 0.5) / count, level) for j, level in enumerate(levels))
            ]
            m.tube(line, 0.0062, "#2f2f58", sides=4)


def shield(m, r=0.27):
    """Round and dark, on a wall that faces -Y, with golden rays around a carved picture: a board jumping over a mountain."""
    dark, gold = "#38241c", "#f0b030"
    with m.at(tilt=90):
        m.lathe(
            [(r, 0), (r, 0.026), (r * 0.97, 0.036), (r * 0.9, 0.036), (r * 0.88, 0.024), (0, 0.024)],
            lambda face: "#a8583a" if math.hypot(*face.calc_center_median()[:2]) > r * 0.89 else dark,
            sides=32,
        )
    luck, count = Random(4), 22
    rays = []
    for k in range(count):
        a, half = math.tau * k / count, math.tau / count * 0.46
        far = r * (0.83 if k % 2 else 0.72) * luck.uniform(0.97, 1.03)
        rays.append(
            [
                (r * 0.5 * math.cos(a - half), r * 0.5 * math.sin(a - half)),
                (far * math.cos(a + 0.05), far * math.sin(a + 0.05)),
                (r * 0.5 * math.cos(a + half), r * 0.5 * math.sin(a + half)),
            ]
        )
    for ray in rays:
        with m.at(y=-0.034):
            m.slab(ray, 0.012, gold)
    with m.at(0, -0.03, 0, lean=-7):
        half = r * 0.47
        square = [(-half, -half), (half, -half), (half, half), (-half, half)]
        cushion(m, square, 0.022, "#7a4428", soft=0.93)
        with m.at(y=-0.0235):
            inner = [(x * 0.84, z * 0.84) for x, z in square]
            m.slab(inner, 0.004, "#f0b888")
            mountain = [
                (-0.84, -0.84),
                (0.84, -0.84),
                (0.84, -0.4),
                (0.42, 0.02),
                (0.22, -0.16),
                (-0.12, 0.36),
                (-0.5, -0.14),
                (-0.84, -0.44),
            ]
            with m.at(y=-0.003):
                m.slab([(x * half, z * half) for x, z in mountain], 0.004, "#3f6fb4")
            with m.at(y=-0.006):
                for snow in (
                    [(-0.12, 0.36), (-0.32, 0.1), (-0.2, 0.14), (-0.1, 0.02), (0.0, 0.12), (0.06, 0.08)],
                    [(0.42, 0.02), (0.3, -0.09), (0.42, -0.07), (0.54, -0.11)],
                ):
                    m.slab([(x * half, z * half) for x, z in snow], 0.004, "#fbfbff")
                with m.at(0.44 * half, 0, 0.5 * half):
                    m.slab(ellipse(0.17 * half, 0.17 * half, 14), 0.004, "#f8dc5a")
            with m.at(-0.02 * half, -0.012, -0.42 * half, lean=-16):
                ends = [
                    (0.5 * half + 0.13 * half * math.cos(a), 0.13 * half * math.sin(a))
                    for a in (math.radians(-90 + 30 * k) for k in range(7))
                ]
                m.slab([*ends, *((-x, -z) for x, z in ends)], 0.01, "#c8322c")
                for x in (-0.24, 0.24):
                    with m.at(x * half, -0.004, -0.08 * half):
                        m.box(0.1 * half, 0.008, 0.16 * half, "#f4f0e8")


def board_holder(m, xs, heights):
    """Wooden pegs on a wall that faces -Y, in columns at `xs`, and a black strap from peg to peg at the upper one of two heights,
    around the surfboards between them."""
    wood, light = "#a9713e", "#d9a468"
    for x, z in itertools.product(xs, heights):
        with m.at(x, 0, z), m.at(tilt=90):
            m.lathe(
                [
                    (0.036, 0),
                    (0.036, 0.012),
                    (0.017, 0.02),
                    (0.017, 0.15),
                    (0.03, 0.156),
                    (0.034, 0.172),
                    (0.03, 0.19),
                    (0.016, 0.2),
                    (0, 0.202),
                ],
                lambda face: light if face.normal.z > 0.3 else wood,
                sides=16,
            )
    for a, b in itertools.pairwise(xs):
        z = heights[-1]
        line = curve(
            [(a, -0.135, z), (a + 0.05, -0.16, z - 0.012), ((a + b) / 2, -0.182, z - 0.035), (b - 0.05, -0.16, z - 0.012), (b, -0.135, z)],
            15,
        )
        m.tube(line, 0.008, RUBBER, sides=6)
