"""Lines, spots and cushions that furniture and pictures are made of."""

import math
from random import Random

import furniture as f
from rough import mixed, patchy


def arc(cx, cy, rx, ry, start, end, count, z=0.0):
    """Points on an ellipse from one angle to another."""
    angles = [math.radians(start + (end - start) * k / max(count, 1)) for k in range(count + 1)]
    return [(cx + rx * math.cos(a), cy + ry * math.sin(a), z) for a in angles]


def turns(count):
    """Angles all around."""
    return [math.tau * k / count for k in range(count)]


def dot(m, r, color, material="body", corners=8):
    """A small round spot on something facing -Y."""
    count = corners // 2
    turns = [math.pi * ((k + 0.5) / count - 0.5) for k in range(count)]
    m.sheet([[(-math.cos(t) * r, 0, math.sin(t) * r), (math.cos(t) * r, 0, math.sin(t) * r)] for t in turns], color, material=material)


def oval(m, x, y, rx, ry, middle, edge, z=0.0, **kw):
    """Lies flat, and fades from one color in its middle to another at its edge."""

    def shade(at):
        return mixed(middle, edge, math.hypot((at.x - x) / rx, (at.y - y) / ry) ** 1.5)

    m.sheet([arc(x, y, rx * k, ry * k, 180, 540, 32, z) for k in (1, 0.8, 0.6, 0.4, 0.2, 0.002)], shade, blend=True, **kw)


def cushion(m, outline, depth, color, soft=0.88):
    """An outline in X and Z like that of `slab`, stuffed: thick in its middle and round at its edge."""
    cx, cz = (sum(p[i] for p in outline) / len(outline) for i in (0, 1))
    rings = ((depth, soft), (depth * 0.88, 0.96), (depth * 0.66, 1), (depth * 0.34, 1), (depth * 0.12, 0.96), (0, soft))
    m.loft([[(cx + (x - cx) * k, y, cz + (z - cz) * k) for x, z in outline] for y, k in rings], color)


def grain(m, line, color):
    """A thin line in wood of some color, faint and pointed at both ends, along points that all face -Y or all face up."""
    is_flat = line[0][2] == line[-1][2]
    rows = []
    for side in (-1, 1):
        wide = [side * 0.0016 * min(1, 4 * k / (len(line) - 1), 4 - 4 * k / (len(line) - 1)) for k in range(len(line))]
        rows.append([(x, y + w, z) if is_flat else (x - w, y, z) for (x, y, z), w in zip(line, wide)])
    m.sheet(rows, mixed(color, "#2c1a10", 0.24))


def grained(m, long, wide, color, seed=0, lines=3, knots=0):
    """Wavy lines of grain along X, and knots, on a board that lies around the origin and faces up. Tilt it by 90 for one that faces -Y."""
    luck, dark = Random(seed * 7 + lines), mixed(color, "#2c1a10", 0.3)
    for i in range(lines):
        length = long * luck.uniform(0.3, 0.75)
        start, wave = -long / 2 + luck.uniform(0.03, 0.97) * (long - length), luck.uniform(0, 6)
        y, bend = wide * ((i + luck.uniform(0.25, 0.75)) / lines - 0.5), min(0.006, wide / lines * 0.18)
        grain(m, [(start + length * k / 8, y + bend * math.sin(k * 0.9 + wave), 0.0013) for k in range(9)], color)
    for i in range(knots):
        r = min(0.022, wide * 0.2) * luck.uniform(0.8, 1.1)
        with m.at(long * ((i + luck.uniform(0.2, 0.8)) / knots - 0.5), wide * luck.uniform(-0.2, 0.2), 0.0012):
            m.lathe(
                [(r, 0), (r * 0.55, 0.002), (0, 0.002)],
                lambda face: dark if face.normal.z < 0.99 else mixed(dark, "#1c100a", 0.35),
                sides=10,
                squash=0.7,
            )


def beam(m, w, d, h, color, seed=0, bevel=0.01, lines=3, knots=0, sides=("top", "front")):
    """A block of wood with its grain along its longest side, on those of its sides that are seen: "top", "front", "left" or "right"."""
    m.box(w, d, h, color, bevel=bevel)
    long = max(w, d, h)
    faces = {
        "top": (w, d, 0, 0, h, 0, 0),
        "front": (w, h, 0, -d / 2, h / 2, 0, 90),
        "left": (d, h, -w / 2, 0, h / 2, -90, 90),
        "right": (d, h, w / 2, 0, h / 2, 90, 90),
    }
    for k, (side, (across, up, x, y, z, turn, tilt)) in enumerate(faces.items()):
        if side in sides:
            with m.at(x, y, z, turn=turn, tilt=tilt), m.at(turn=0 if across == long else 90):
                grained(m, max(across, up) - 2 * bevel, min(across, up) - 2 * bevel, color, seed * 4 + k, lines, knots)


def wood_panels(m, x1, x2, h=0.46, planks=("#80664a", "#8a6f50", "#775e43")):
    """Upright planks with seams along the foot of a wall that faces -Y, between a skirting and a rail."""
    count = max(1, round((x2 - x1) / 0.16))
    step = (x2 - x1) / count
    m.sheet([[(x, -0.034, z) for x in (x1, x2)] for z in (0, h)], "#5a4430")  # before the wall's own skirting
    for i in range(count):
        with m.at(x1 + step * (i + 0.5), -0.036, 0.06):
            color = planks[i * 2 % 3]
            m.box(step - 0.014, 0.022, h - 0.06, color)
            for x, wave in ((Random(i).uniform(-0.05, -0.01), i * 2.1), (Random(i + 50).uniform(0.015, 0.05), i * 1.3))[: 1 + i % 2]:
                line = [(x + 0.007 * math.sin(z * 9 + wave), -0.0115, z) for z in ((h - 0.06) * k / 6 for k in range(7))]
                grain(m, line, color)
    with m.at((x1 + x2) / 2):
        with m.at(y=-0.036):
            m.box(x2 - x1, 0.05, 0.08, "#8a6f50", bevel=0.008)
        rail = [
            (0, -0.035),
            (-0.05, -0.035),
            (-0.06, -0.026),
            (-0.06, -0.006),
            (-0.076, 0.002),
            (-0.084, 0.013),
            (-0.082, 0.027),
            (-0.07, 0.036),
            (0, 0.036),
        ]
        with m.at(z=h):
            f.strip(m, x2 - x1, rail[::-1], lambda face: "#b39169" if face.calc_center_median().z > 0 else "#8f7051")


def tabletop(m, w, depth, color, seed=0, planks=3, rings=2):
    """Wood in long planks of a few tones, with streaks, grain, a worn edge toward -Y and the marks of mugs. Lies on the origin."""
    luck, high = Random(seed), depth / planks
    light, dark = mixed(color, "#ffe8d0", 0.13), mixed(color, "#3a2418", 0.16)

    def shade(at, tone):
        streak = patchy(at.x * 0.6 + seed * 3, at.y * 7, 0.35, seed)
        worn = max(0, 1 - (at.y + depth / 2) / 0.07) * 0.45
        return mixed(mixed(tone, dark, 0.7 * max(0, streak - 0.45)), light, worn + 0.5 * max(0, 0.5 - streak))

    across = max(4, round(w / 0.11))
    for k in range(planks):
        y1, tone = -depth / 2 + high * k, (color, mixed(color, dark, 0.55), mixed(color, light, 0.55))[(k * 2 + seed) % 3]
        rows = [y1 + 0.002 + (high - 0.004) * i / 3 for i in range(4)]
        m.sheet(
            [[(-w / 2 + w * i / across, y, 0) for i in range(across + 1)] for y in rows], lambda at, tone=tone: shade(at, tone), blend=True
        )
        for n in range(max(1, round(w * 1.1))):  # its grain runs in from the ends of the boards
            long, y, wave = w * luck.uniform(0.45, 0.95), y1 + high * luck.uniform(0.15, 0.85), luck.uniform(0, 6)
            x, count = (-w / 2, w / 2 - long)[(n + k) % 2], max(6, round(long / 0.12))
            grain(m, [(x + long * i / count, y + 0.005 * math.sin(long * i / count * 9 + wave), 0.0008) for i in range(count + 1)], color)
    for _ in range(rings):
        x, y, r = luck.uniform(-0.38, 0.38) * w, luck.uniform(-0.1, 0.25) * depth, luck.uniform(0.034, 0.042)
        m.sheet([arc(x, y, r * k, r * k, 0, 300, 18, 0.0012) for k in (1, 0.86)], mixed(color, "#f0d8c0", 0.32))
