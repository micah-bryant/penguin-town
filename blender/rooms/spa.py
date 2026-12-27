"""On the hotel's upper floor: on the left a gym with a stage before a mirror, on the right a hairdresser's with a shower, and chairs to
doze in."""

import itertools
import math
from random import Random

import bath as b
import decor as d
import furniture as f
import gym
from drawn import arc, beam, dot, grained
from furniture import SEAT, D, W
from golden_lift import HALF, HIGH, PALE_DARK, PALE_GOLD, PALE_LIGHT, golden_lift
from lib import curve
from rough import clipped, mixed, patchy
from shapes import bent, ellipse, lying, patch, plaster, swept
from stagecraft import grid, lit, loudspeaker, spotlight
from study import moulding, padded, picture, rounded

BACK = D / 2
TEAL, TEAL_DARK, TEAL_LIGHT = "#678f91", "#557a7f", "#90c2bc"
OLIVE, OLIVE_DARK = "#9aa24e", "#7f8a40"
BAND, BAND_DARK, BAND_LIGHT = "#a5693f", "#7c4a2c", "#c58a58"
CREAM, CREAM_DARK, TURQUOISE = "#fbeb8e", "#d9c56e", "#2fa7b4"
GREEN, GREEN_DARK, GREEN_LIGHT = "#97ab54", "#74863c", "#b3c86c"
PLANKS = ("#c4a868", "#d6b67c", "#b48f5e", "#c9a45c", "#b59a5c")
SHELF, SHELF_DARK = "#d3a660", "#8a6638"
MINT_TOP, MINT_EDGE, DRAWER = "#a8e2b4", "#7fbd98", "#5f938a"
VIOLET, VIOLET_DARK, VIOLET_LIGHT = "#6f70b4", "#3d3f7c", "#9091cc"
BLUE, BLUE_DARK, BLUE_LIGHT = "#4484b0", "#2f5f82", "#569ccd"
STEEL, IRON = "#9aa3ac", "#6d747c"

STAGE, TILED = 0.16, 0.1
"""How high the stage and the floor with the tiles are."""
PATH = -0.6, 0.56
"""The boards down the middle, from side to side."""
WINDOW = {"x": -0.05, "half": 0.3, "foot": 0.5, "side": 0.84, "top": 0.27}
"""The window over the bench: its middle, half of its width, its foot, and how high its sides and its round top are."""
LIFT = {"x": -3.1, "y": 1.02, "turn": 77}
"""The middle of the lift's door, and which way it faces: see LIFT in src/render/spa.ts."""
CHAIRS = 1.26, 1.98
RECLINERS = (1.42, -0.95), (2.32, -0.95)
MATS = (-1.8, 0.8, -3), (-0.98, 0.78, 2), (-1.36, 0.2, -1)
TREADMILLS = -2.13, -1.1


# --- walls ---


def waves(m, x1, x2, z1, z2, seed=0):
    """Broad pale waves that rise over a wall that faces -Y."""
    luck, patches = Random(seed), []
    x = x1 + 0.22
    while x < x2 - 0.25:
        wide, sway, start = luck.uniform(0.09, 0.17), luck.uniform(0.05, 0.09), luck.uniform(0, 6)
        zs = [z1 + (z2 - z1) * k / 14 for k in range(15)]
        left = [(x + sway * math.sin(z * 3.6 + start), z) for z in zs]
        right = [(px + wide * (0.75 + 0.35 * math.sin(z * 2.9 + start * 2)), z) for px, z in left]
        if right[-1][0] < x2 - 0.02 and min(px for px, _ in left) > x1 + 0.02:
            patches.append(([*right, *left[::-1]], TEAL_LIGHT if len(patches) % 3 else mixed(TEAL_LIGHT, TEAL, 0.35)))
        x += luck.uniform(0.36, 0.5)
    m.painted([(x1, z1), (x2, z1), (x2, z2), (x1, z2)], patches, TEAL, lambda px, pz: (px, -0.004, pz), step=0.2)


def walls(m):
    gap = (LIFT["y"] - 0.46, LIFT["y"] + 0.72, 0, 1.4)
    x, half = WINDOW["x"], WINDOW["half"] + 0.02  # behind its frame
    opening = (x - half, x + half, WINDOW["foot"] - 0.03, WINDOW["foot"] + WINDOW["side"] + WINDOW["top"])
    f.walls(m, TEAL_DARK, BAND, skirting=0.004, openings=(opening,), gap=gap)

    def olive(x, z):
        return mixed(OLIVE, OLIVE_DARK, 1.2 * patchy(x, z, 0.7, 2) - 0.1 + 0.3 * max(0, 0.5 - z))

    with m.at(-W / 2, 0, turn=90):
        plaster(m, -BACK, BACK, 0, 1.8, olive, holes=(gap,), step=0.2)
    with m.at(0, BACK):
        m.wall_at = m.here().y - 0.004 * 1.55
        plaster(m, -W / 2, PATH[0], 0, 1.8, lambda x, z: mixed(TEAL_DARK, TEAL, 0.7 + z * 0.3 + 0.3 * patchy(x, z, 0.5, 1)), step=0.2)
        for k in range(1, 5):  # seams between the panels of the wall
            patch(
                m, [(-3.1, 0.36 * k), (PATH[0], 0.36 * k), (PATH[0], 0.36 * k + 0.006), (-3.1, 0.36 * k + 0.006)], TEAL_DARK, -0.004, 0.002
            )
        waves(m, 0.5, W / 2, 0, 1.8, 3)
    with m.at(W / 2, 0, turn=-90):
        corner = 0.42 - BACK
        m.sheet([[(x, -0.004, z) for x in (-BACK, corner)] for z in (0, 1.8)], TEAL)  # in one piece, or it gets nearly black
        waves(m, corner, BACK, 0, 1.8, 8)
    # A band of wood below the ceiling, and a skirting.
    for x, y, turn, long in ((0, BACK, 0, W), (-W / 2, 0, 90, D), (W / 2, 0, -90, D)):
        with m.at(x, y, turn=turn):
            moulding(m, long, 1.6, 0.17, lambda face: BAND_LIGHT if face.normal.z > 0.4 else BAND, 0.05)
            moulding(m, long, 1.585, 0.025, BAND_DARK, 0.06)
            if turn >= 0 and turn != 90:
                moulding(m, long, 0, 0.1, BAND_DARK, 0.03)
    with m.at(W / 2, (0.1 - BACK) / 2, turn=-90):
        moulding(m, BACK + 0.1, 0, 0.1, BAND_DARK, 0.03)
    with m.at(-W / 2, (gap[0] - BACK) / 2, turn=90):
        moulding(m, gap[0] + BACK, 0, 0.1, BAND_DARK, 0.03)
    ceiling(m)


def ceiling(m):
    """What is left of it around the open room: a rounded cream edge, broader in the corners, below panels in turquoise."""
    r, inset_by = 0.85, 0.085
    right, back = W / 2 - inset_by, BACK - inset_by
    inner, outer = [(-right, -BACK - 0.02)], [(-W / 2, -BACK - 0.02)]
    for k in range(9):
        y = -BACK + (back - r + BACK) * (k + 1) / 9
        inner.append((-right, y))
        outer.append((-W / 2, y))
    corners = []
    for k in range(1, 13):
        a = math.pi - math.pi / 2 * k / 12
        cx, cy = r - right, back - r
        way = (math.cos(a), math.sin(a))
        far = min((W / 2 + cx) / max(1e-6, -way[0]), (BACK - cy) / max(1e-6, way[1]))
        corners.append(((cx + r * way[0], cy + r * way[1]), (cx + far * way[0], cy + far * way[1])))
    inner += [p for p, _ in corners]
    outer += [p for _, p in corners]
    for k in range(1, 12):
        x = (r - right) * (1 - 2 * k / 12)
        inner.append((x, back))
        outer.append((x, BACK))
    for line in (inner, outer):
        line += [(-x, y) for x, y in line[-12::-1]]
    rows = []
    for share, z in ((0, 1.77), (0.3, 1.785), (0.75, 1.83), (1, 1.89), (1, 1.915), (0.86, 1.935), (0.62, 1.94)):
        rows.append([(ox + (ix - ox) * share, oy + (iy - oy) * share, z) for (ix, iy), (ox, oy) in zip(inner, outer)])

    def cream(face):
        return CREAM if face.normal.z > 0.2 else mixed(CREAM_DARK, CREAM, 0.5 + 0.8 * (face.calc_center_median().z - 1.8) / 0.1)

    m.sheet(rows, cream)
    beyond = [(x * (1 + 0.17 / (W / 2)), min(y, y * 1.077)) for x, y in outer]
    for k, (one, other) in enumerate(itertools.pairwise(range(len(inner)))):
        low = [
            (outer[i][0] + (inner[i][0] - outer[i][0]) * 0.62, outer[i][1] + (inner[i][1] - outer[i][1]) * 0.62, 1.945)
            for i in (one, other)
        ]
        high = [(*beyond[i], 1.985) for i in (one, other)]
        m.sheet([low, high], mixed(TURQUOISE, ("#1f8c9c", "#5cc4c0")[k // 2 % 2], 0.45))
    m.tube([(x, y, 1.985) for x, y in beyond], 0.022, BAND_LIGHT, sides=8)


# --- the floor ---


def nails(m, points, z, color="#4a3420"):
    m.flakes([([(x + px, y + py, z) for px, py in ellipse(0.0085, 0.0085, 6)], color) for x, y in points])


def path(m):
    """Boards across the way, no two in a row of the same tone, some in two pieces, with nails at their ends."""
    luck, count, last = Random(4), 17, -1
    deep = (BACK + BACK) / count
    m.sheet([[(x, y, 0.001) for x in PATH] for y in (-BACK, BACK)], "#4c3520")
    for k in range(count):
        y = -BACK + (k + 0.5) * deep
        cut = luck.uniform(-0.35, 0.35) if k % 3 != 1 else None
        for x1, x2 in ((PATH[0], cut), (cut, PATH[1])) if cut else (PATH,):
            kind = luck.choice([i for i in range(len(PLANKS)) if i != last])
            last, color = kind, PLANKS[kind]
            wide = x2 - x1 - 0.008
            with m.at((x1 + x2) / 2, y, -0.02):
                m.box(
                    wide,
                    deep - 0.012,
                    0.03,
                    lambda face, color=color: color if face.normal.z > 0.9 else mixed(color, "#ffe8b0", 0.35),
                    bevel=0.006,
                )
                with m.at(z=0.0302):
                    grained(m, wide - 0.03, deep - 0.03, color, k * 3 + (x1 == cut), 5, int(k % 5 == 0))
                    ends = [s * (wide / 2 - 0.035) for s, at in ((-1, x1), (1, x2)) if at == cut]
                    nails(m, [(x, s * deep * 0.27) for x in ends for s in (-1, 1)], 0.0012)


def low_wall(m, points, h=0.3, wide=0.15, foot=True):
    """A thick green wall along a line on the floor, round on top and at its ends, on a wooden foot."""
    line = bent([(x, y, 0) for x, y in points], 0.09, 5)
    half, soft = wide / 2, 0.035
    ways = [(q - p).normalized() for p, q in itertools.pairwise(line)]

    def around(by, z):
        """Its outline, that much smaller, at some height."""
        left, right, ends = [], [], []
        for p, before, after in zip(line, [ways[0], *ways], [*ways, ways[-1]]):
            way = (before + after).normalized()
            left.append((p.x - way.y * (half - by), p.y + way.x * (half - by), z))
            right.append((p.x + way.y * (half - by), p.y - way.x * (half - by), z))
        for p, way in ((line[0], -ways[0]), (line[-1], ways[-1])):
            start = math.atan2(way.y, way.x)
            ends.append(
                [
                    (p.x + (half - by) * math.cos(start + a), p.y + (half - by) * math.sin(start + a), z)
                    for a in (math.pi * (k / 6 - 0.5) for k in range(1, 6))
                ]
            )
        return [*right, *ends[1], *left[::-1], *ends[0]]

    rings = [(0, 0.05), (0, h - soft), (soft * 0.3, h - soft * 0.3), (soft, h)]
    m.loft(
        [around(by, z) for by, z in rings],
        lambda p: GREEN_LIGHT if p.z > h - soft * 0.5 else mixed(GREEN_DARK, GREEN, 0.35 + 0.65 * p.z / h),
        blend=True,
    )
    if foot:
        m.loft([around(-0.006, z) for z in (0, 0.05)], BAND_DARK)


def tiles(m):
    """Large blue tiles that lie askew, with grout between them, on a floor two wooden steps higher than the one before it."""
    x1, y1, x2, y2 = PATH[1] + 0.03, 0.12, W / 2, BACK
    with m.at((x1 + x2) / 2, (y1 + y2) / 2):
        m.box(x2 - x1, y2 - y1, TILED - 0.004, "#58859f")
    half = 0.31
    sides = [lambda p: x1 + 0.03 - p[0], lambda p: p[0] - x2, lambda p: y1 + 0.004 - p[1], lambda p: p[1] - y2]
    for i, j in itertools.product(range(-1, 11), range(-1, 9)):
        if (i + j) % 2:
            continue
        x, y = x1 + 0.1 + i * half, y1 + 0.18 + j * half
        for size, z, light in ((half - 0.012, TILED + 0.001, 0.35), (half - 0.035, TILED + 0.0022, 0)):
            tile = [(x - size, y), (x, y - size), (x + size, y), (x, y + size)]
            for side in sides:
                tile = clipped(tile, side)
            if len(tile) > 2:
                color = "#cfe6f4" if j % 2 else "#86b8d8"
                color = mixed(color, "#a4cbe2", 0.25 * abs(math.sin(i * 2.3 + j)))
                lying(m, tile, z, mixed(color, "#f4fcff", light) if light else color, 0.002)
    for z, y in ((0.0, 0.045), (0.05, 0.095)):  # the steps along its front
        with m.at((x1 + 2.24) / 2, y, z):
            beam(m, 2.24 - x1, 0.05 if z else 0.15, 0.052, ("#c79f5e", "#b88c50")[z > 0], 3 + round(z * 40), 0.01, 3)
    with m.at(x1 - 0.005, 0.85):  # and its edge along the way
        m.box(0.04, 1.5, TILED + 0.004, "#c79f5e", bevel=0.008)


def floors(m):
    f.floor(m, ("#5a7f92",), tile=W)
    left, right = -W / 2, W / 2
    m.sheet(
        [[(x, y, 0.001) for x, y in row] for row in grid(left, PATH[0], -0.42, 1.5, 0.16)],
        lambda p: mixed("#74b8d2", "#5a9cba", 0.9 * patchy(p.x, p.y * 1.6, 0.6, 5) + 0.5 * max(0, p.y - 0.9)),
        blend=True,
    )

    def pale(p):
        edge = min(p.x - left, PATH[0] - p.x, p.y + BACK, -0.42 - p.y)
        return mixed("#d6e4ea", "#bfbedb", 1.15 - edge / 0.4 + 0.5 * (patchy(p.x, p.y, 0.5, 2) - 0.5))

    m.sheet([[(x, y, 0.001) for x, y in row] for row in grid(left, PATH[0], -BACK, -0.42, 0.16)], pale, blend=True)

    def grey(p):
        edge = min(p.x - PATH[1], right - p.x, p.y + BACK, 0.02 - p.y)
        return mixed("#b4c4c2", "#9a96bb", 1.2 - edge / 0.42 + 0.7 * (patchy(p.x, p.y, 0.45, 7) - 0.5))

    m.sheet([[(x, y, 0.001) for x, y in row] for row in grid(PATH[1], right, -BACK, 0.02, 0.15)], grey, blend=True)
    lying(m, [(left, -0.428), (PATH[0], -0.428), (PATH[0], -0.412), (left, -0.412)], 0.0025, "#3f6478")
    with m.at(PATH[0] - 0.012, (-0.42 - BACK) / 2):
        m.box(0.03, BACK - 0.42, 0.014, "#8b929c", bevel=0.004)
    path(m)
    tiles(m)
    with m.at(0, -BACK - 0.03, -0.1):
        beam(m, W + 0.24, 0.08, 0.112, "#8f6a40", 7, 0.02, 4, 5)


# --- the gym ---


def stage(m):
    """Of boards in two steps, curving forward to the lift. Each board goes on down over both."""
    top = [(PATH[0] - 0.03, 1.32), (-1.4, 1.32), (-2.02, 1.31), (-2.3, 1.17), (-2.42, 0.9), (-2.52, 0.62), (-2.74, 0.37), (-3.2, 0.24)]
    far = [(PATH[0] - 0.03, BACK), (-1.4, BACK), (-2.02, BACK), (-2.62, BACK), (-3.2, 2.05), (-3.2, 1.45), (-3.2, 0.85), (-3.2, 0.25)]
    per = 10
    edge = [(x, y) for x, y, _ in curve([(*p, 0) for p in top], per * (len(top) - 1) + 1)]
    back = [tuple(p + (q - p) * k / per for p, q in zip(one, other)) for one, other in itertools.pairwise(far) for k in range(per)] + [
        far[-1]
    ]
    low, foot = [], []
    for k, (x, y) in enumerate(edge):
        (ax, ay), (bx, by) = edge[max(0, k - 1)], edge[min(len(edge) - 1, k + 1)]
        long = math.hypot(bx - ax, by - ay)
        for line, out in ((low, 0.15), (foot, 0.12)):
            line.append((x - (by - ay) / long * out, y + (bx - ax) / long * out))
    for line in (low, foot):  # its ends are straight
        line[0], line[-1] = (edge[0][0], line[0][1]), (-3.2, line[-1][1])
    inside = [tuple(p + (q - p) * 0.08 for p, q in zip(one, other)) for one, other in zip(edge, back)]
    for line, z1, z2 in ((foot, 0, 0.066), (inside, 0.05, STAGE - 0.012)):  # what is seen between the boards
        m.loft([[(x, y, z) for x, y in [*line, *back[::-1]][::-1]] for z in (z1, z2)], "#4a3520")
    lengths = [0.0, *itertools.accumulate(math.dist(p, q) for p, q in itertools.pairwise(edge))]
    count, luck, last, lines, points = round(lengths[-1] / 0.145), Random(9), -1, [], []

    def at(line, far_along):
        i = max(k for k in range(len(lengths) - 1) if lengths[k] <= far_along + 1e-9)
        t = (far_along - lengths[i]) / (lengths[i + 1] - lengths[i])
        return tuple(p + (q - p) * t for p, q in zip(line[i], line[i + 1]))

    for k in range(count):
        kind = luck.choice([i for i in range(len(PLANKS)) if i != last])
        last, color = kind, PLANKS[kind]
        shares = [(lengths[-1] - 0.0002) * (k + s) / count for s in (0.97, 0.5, 0.03)]
        lows, tops, backs = ([at(line, s) for s in shares] for line in (low, edge, back))

        def between(one, other, t):
            return [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(one, other)]

        inner_low, inner_top = between(lows, tops, 0.08), between(tops, backs, 0.02)
        rows = [
            (lows, 0),
            (lows, 0.069),
            (inner_low, 0.08),
            (tops, 0.08),
            (tops, 0.149),
            (inner_top, STAGE),
            (between(tops, backs, 0.5), STAGE),
            (backs, STAGE),
        ]
        dark = mixed(color, "#3a2812", 0.42)
        m.sheet(
            [[(x, y, z) for x, y in row] for row, z in rows],
            lambda face, color=color, dark=dark: (
                color if face.normal.z > 0.95 else mixed(color, "#fff0c0", 0.4) if face.normal.z > 0.3 else dark
            ),
        )
        for _ in range(3):
            side, start, long = luck.uniform(0.12, 0.88), luck.uniform(0.05, 0.4), luck.uniform(0.3, 0.55)
            line = []
            for i in range(7):
                t = start + long * i / 6
                here = between(tops, backs, t)
                s = (side + 0.05 * math.sin(i * 1.1 + k)) * 2
                a, c = (here[0], here[1]) if s < 1 else (here[1], here[2])
                line.append((a[0] + (c[0] - a[0]) * (s % 1), a[1] + (c[1] - a[1]) * (s % 1)))
            lines.append((line, mixed(color, "#2c1a10", 0.26)))
        ends = [between(tops, backs, 0.1), between(lows, tops, 0.55)][: 1 + k % 2]
        if k % 3 == 1:
            points += [
                (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z) for (p, _, q), z in zip(ends, (STAGE, 0.08)) for t in (0.25, 0.75)
            ]
    ribbons = []
    for line, color in lines:
        for i, (p, q) in enumerate(itertools.pairwise(line)):
            long = math.dist(p, q) or 1
            nx, ny = (q[1] - p[1]) / long, -(q[0] - p[0]) / long
            w1, w2 = (0.0024 * min(1, j, 6 - j) for j in (i, i + 1))
            corners = [
                (p[0] + nx * w1, p[1] + ny * w1),
                (q[0] + nx * w2, q[1] + ny * w2),
                (q[0] - nx * w2, q[1] - ny * w2),
                (p[0] - nx * w1, p[1] - ny * w1),
            ]
            corners = [c for c, w in zip(corners, (1, 1, 1, w1)) if w]
            ribbons.append(([(x, y, STAGE + 0.0012) for x, y in corners], color))
    m.flakes(ribbons)
    for x, y, z in points:
        nails(m, [(x, y)], z + 0.0014)


def mirror(m):
    """The wide mirror behind the stage, with the colors of the lamps before it and streaks of light, over a golden rail."""
    x1, x2, z1, z2 = -2.72, -0.72, 0.52, 1.5
    glows = [(-2.05, 1.38, "#ffa878", 0.3), (-1.7, 1.36, "#fff6a0", 0.32), (-1.35, 1.38, "#8ff0dc", 0.3)]

    def glass(p):
        return lit(mixed("#c2ecf4", "#9cc4ea", (p.z - z1) / 0.8), p.x, p.z, glows)

    with m.at((x1 + x2) / 2, BACK - 0.025, z1 - 0.045):
        m.box(x2 - x1 + 0.09, 0.05, z2 - z1 + 0.09, "#3f5a62", bevel=0.014)
    with m.at(0, BACK - 0.053):
        m.sheet([[(x, 0, z) for x, z in row] for row in grid(x1, x2, z1, z2, 0.09)], glass, blend=True, material="glow")
        for x, wide, low, high in (
            (-2.62, 0.2, 0.0, 1),
            (-2.3, 0.07, 0.0, 1),
            (-1.96, 0.26, 0, 1),
            (-1.36, 0.035, 0.0, 0.42),
            (-1.3, 0.24, 0, 0.94),
            (-0.94, 0.06, 0, 0.6),
        ):
            a, c = z1 + (z2 - z1) * low, z1 + (z2 - z1) * high
            lean = -(c - a) * 0.55
            rows = [[(x + lean * t + dx, -0.0015, a + (c - a) * t) for dx in (0, wide * (1 - 0.35 * t))] for t in (0, 0.25, 0.5, 0.75, 1)]
            rows = [[(min(x2, max(x1, px)), py, pz) for px, py, pz in row] for row in rows]
            m.sheet(rows, lambda p: mixed(glass(p), "#ffffff", 0.75 - 0.5 * (p.z - z1)), blend=True, material="glow")
    rail = [(-2.78, BACK - 0.02, 0.43), (-2.78, BACK - 0.1, 0.43), (-0.7, BACK - 0.1, 0.43), (-0.7, BACK - 0.02, 0.43)]
    m.tube(bent(rail, 0.05, 4), 0.023, "#d9b84a", sides=12)
    m.tube([(-2.7, BACK - 0.112, 0.443), (-0.78, BACK - 0.112, 0.443)], 0.007, "#f6e49a", sides=5)
    for x in (-2.3, -1.75, -1.2):
        with m.at(x, BACK - 0.02, 0.35):
            m.box(0.15, 0.04, 0.05, "#d9b03a", bevel=0.007)
            with m.at(0, -0.05, 0.03):
                m.box(0.03, 0.08, 0.04, "#b8902c", bevel=0.005)


def sound_and_light(m):
    """Two loudspeakers and three colored lamps hanging from a pole, and the stereo."""
    y, z = BACK - 0.16, 1.55
    m.tube([(-2.95, y, z), (PATH[0], y, z)], 0.027, "#c2c8d2", sides=12)
    with m.at(-2.95, y, z), m.at(-0.03, lean=90):
        m.lathe([(0.05, 0), (0.055, 0.02), (0.05, 0.05), (0.036, 0.06)], "#c9a23a", sides=14)
    for s in (-1, 1):
        with m.at(-1.69 + s * 0.795, y - 0.083, 0.842, turn=-s * 13):
            loudspeaker(m, 0.7)
            with m.at(0, 0, 0.69):
                m.box(0.1, 0.09, 0.06, IRON, bevel=0.01)
    for x, color, turn in ((-0.36, "#ff7a42", -10), (0, "#ffee3a", 0), (0.36, "#3ff0cc", 10)):
        with m.at(-1.69 + x, y - 0.17, z - 0.17 - 0.03 * (x == 0), turn=turn):
            spotlight(m, color, 0.118)
            m.lamp(0, -0.1, -0.12, color=color, strength=0.7, reach=1.1)
    with m.at(-0.92, 1.86, STAGE, turn=-9):
        for z, wide, body, light in ((0, 0.4, "#aab0ba", "#d4d9e0"), (0.135, 0.36, "#34383e", "#5a6068")):
            with m.at(0, 0, z):
                m.box(wide, 0.27, 0.115, lambda face, body=body, light=light: light if face.normal.z > 0.3 else body, bevel=0.012)
                with m.at(0, -0.136, 0.058):
                    knobs = (
                        ((-0.14, "#3fd46a"), (-0.05, "#e84a3a"), (0.04, "#b45ae0")) if z == 0 else ((-0.13, "#3fd4e0"), (-0.07, "#f04a8a"))
                    )
                    for x, color in knobs:
                        with m.at(x, 0, -0.012), m.at(tilt=90):
                            m.lathe([(0.022, 0), (0.022, 0.005), (0.016, 0.012), (0, 0.013)], color, sides=12)
                    if z:
                        patch(m, [(0.0, -0.022), (0.13, -0.022), (0.13, 0.012), (0.0, 0.012)], "#1c2a24", 0.001, 0.003)
                        with m.at(0.065, -0.006, -0.02):
                            m.moving("barsTeal", 0.12)
                    else:
                        for k in range(4):
                            patch(
                                m,
                                [
                                    (0.1, -0.03 + k * 0.017),
                                    (0.17, -0.03 + k * 0.017),
                                    (0.17, -0.022 + k * 0.017),
                                    (0.1, -0.022 + k * 0.017),
                                ],
                                "#5c626c",
                                0.001,
                                0.002,
                            )
        with m.at(0, 0, 0.115):
            m.box(0.3, 0.2, 0.02, "#23262a")


def on_the_stage(m):
    with m.at(-1.62, 1.7, STAGE):
        m.spot("lead", z=gym.exercise_mat(m, 0.72, 0.42))
    with m.at(-2.5, 1.86, STAGE, turn=20):
        b.sport_bottle(m, "#eef1f8", "#33427c", "#c4cce4", 0.21)
    with m.at(-2.32, 1.72, STAGE, turn=-30):
        b.soft_drink(m, "#f0ae5e", "#5c4a94", 0.18)
    with m.at(-2.13, 1.86, STAGE, turn=72):
        gym.dumbbell(m, 0.26, gym.IRON, gym.IRON_LIGHT)
    with m.at(-0.71, 1.62, STAGE):
        b.sport_bottle(m, "#3fb4bc", "#2f74b4", h=0.19)


def rail(m):
    """Between the blue floor and the pale one, bent down at its end."""
    line = [(-3.18, -0.36, 0.34), (-0.68, -0.36, 0.34), (-0.68, -0.6, 0.33), (-0.68, -0.62, 0.02)]
    m.tube(bent(line, 0.12, 6), 0.026, "#a9b0b8", sides=12)
    for x in (-3.0, -1.62):
        with m.at(x, -0.36):
            m.cyl(0.018, 0.33, IRON, sides=10, smooth=True)
            m.cyl(0.036, 0.014, "#c9a23a", sides=12)
    with m.at(-0.68, -0.62):
        m.lathe([(0.06, 0), (0.062, 0.012), (0.04, 0.026), (0.034, 0.06), (0, 0.06)], "#e0b83a", sides=16)


def weights_and_treadmills(m):
    for x, y, turn in MATS:
        with m.at(x, y, turn=turn):
            m.spot("exercise", z=gym.exercise_mat(m), turn=180 - turn)
    with m.at(-1.388, 0.98, turn=0):
        b.sport_bottle(m, "#3fb4bc", "#2f74b4", h=0.19)
    for x, y, turn in ((-0.78, 0.28, 14), (-1.86, 0.36, -62)):
        with m.at(x, y, turn=turn):
            gym.dumbbell(m, 0.27)
    rail(m)
    with m.at(-1.7, -1.03):
        for w, deep, z, color in ((2.12, 1.4, 0.006, "#6f9a4a"), (2.08, 1.36, 0.0095, "#86b45e"), (1.92, 1.2, 0.0115, "#98cc6a")):
            rounded(m, w, deep, z, 0.24, color)
    for x in TREADMILLS:
        with m.at(x, -0.98, 0.0115):
            gym.treadmill(m)
            m.spot("sprint", z=gym.BELT_TOP - 0.0115, turn=180)
    with m.at(-1.66, -1.5, 0.0115):
        b.sport_bottle(m, "#eef1f8", "#33427c", "#c4cce4", 0.22)
    with m.at(-2.93, -0.98):  # the bag hangs from an arm on the wall
        gym.punch_bag(m, 1.36)
        m.tube([(-0.27, 0, 1.38), (0.02, 0, 1.38)], 0.026, "#5a6068", sides=10)
        m.tube([(-0.26, 0, 1.14), (-0.06, 0, 1.36)], 0.016, "#5a6068", sides=8)
        with m.at(-0.255, 0, 1.08):
            m.box(0.03, 0.16, 0.38, "#4a4f56", bevel=0.01)
    m.spot("train", -2.87, -1.3, turn=190)
    with m.at(-3.13, -0.62, 0.17), m.at(turn=0, lean=78):
        gym.weight(m, 0.165, 0.07, gym.IRON, gym.IRON_LIGHT)
    with m.at(-2.85, -1.93, turn=-14):
        gym.barbell(m, 0.56, 0.185)
    with m.at(0.2, -1.98, turn=-27):
        gym.barbell(m, 0.5, 0.125)
    for x, y, turn in ((0.33, -1.5, 32), (0.4, -1.7, 24)):
        with m.at(x, y, turn=turn):
            gym.dumbbell(m, 0.25)
    m.spot("press", -0.66, -1.62)


def exercises(m, w, h):
    """A poster with three penguins who stretch, bend and jump."""
    for k, (color, lean, up, arms) in enumerate((("#3f7fb8", 0, 0, 62), ("#c8503c", 24, 0, 100), ("#4f9a58", 0, 0.05, 140))):
        with m.at((k - 1) * w * 0.31, 0, -h * 0.16 + up, lean=lean):
            patch(m, ellipse(0.055, 0.085, 18), color, 0, 0.003)
            patch(m, ellipse(0.036, 0.055, 16, y=-0.02), "#f8f8f4", -0.003, 0.002)
            for s in (-1, 1):
                a = math.radians(arms)
                tip = (s * (0.045 + 0.075 * math.sin(a)), 0.02 - 0.075 * math.cos(a))
                patch(m, [(s * 0.04, 0.045), (s * 0.045, 0.005), tip][::-s], color, -0.0005, 0.0035)
                with m.at(s * 0.018, -0.004, 0.045):
                    dot(m, 0.007, "#1c2430")
                patch(m, ellipse(0.022, 0.01, 10, x=s * 0.026, y=-0.088), "#f0a030", -0.0005, 0.003)
            patch(m, ellipse(0.018, 0.009, 10, y=0.026), "#f0a030", -0.003, 0.003)
        patch(
            m,
            [((k - 1) * w * 0.31 + x, z - h * 0.4) for x, z in ((-0.055, 0), (0.055, 0), (0.055, 0.012), (-0.055, 0.012))],
            "#8a9a9a",
            0,
            0.002,
        )


def left_wall(m):
    with m.at(-W / 2, -1.5, 1.12, turn=90):
        picture(m, 0.62, 0.46, "blocks", "#a5693f", ("#e8f2ea", "#cfe4dc"), exercises)
    with m.at(-W / 2, -0.32, 1.22, turn=90):
        d.clock(m, 0.17, rim=PALE_GOLD)
    with m.at(-W / 2, -2.02, 1.02, turn=90):  # a rope to skip with
        m.box(0.09, 0.02, 0.09, BAND_DARK, bevel=0.006)
        for k, long in enumerate((0.42, 0.36, 0.4)):
            half = 0.03 + 0.018 * k
            line = [
                (half * math.sin(a) * (1 + 0.3 * math.sin(a / 2)), -0.03 - 0.006 * k, 0.05 - long * math.sin(a / 2) ** 2)
                for a in (math.tau * i / 16 for i in range(17))
            ]
            m.tube(line, 0.0075, ("#e8574a", "#d8463a")[k % 2], sides=6)
        for s in (-1, 1):
            m.tube(
                [(0, -0.036, -0.36), (s * 0.03, -0.045, -0.375 - 0.03 * s), (s * 0.063, -0.05, -0.375 - 0.03 * s)],
                0.0075,
                "#d8463a",
                sides=6,
            )
            with m.at(s * 0.05, -0.05, -0.5 - 0.03 * s, lean=s * 6):
                m.lathe([(0.012, 0), (0.017, 0.02), (0.014, 0.11), (0.008, 0.13), (0, 0.13)], "#3f7fb8", sides=10)
        m.tube([(0, -0.01, 0.06), (0, -0.06, 0.05), (0, -0.065, 0.075)], 0.009, STEEL, sides=6)


# --- the way in, the bench and the lift ---


def lift(m):
    """The Hotel's own, turned a little toward the room, in a broad golden front that closes the corner behind it."""
    with m.at(LIFT["x"], LIFT["y"], STAGE, turn=LIFT["turn"]):
        golden_lift(m, "#76962e", TEAL_DARK, (HALF + 0.45, -0.02, 0.56), (0.8, 0.36))
        wide = 0.46
        for z, h, out, color in ((0, HIGH + 0.12, 0, PALE_GOLD), (0, 0.075, 0.02, PALE_DARK), (HIGH + 0.1, 0.05, 0.03, PALE_LIGHT)):
            with m.at(HALF + 0.17 + wide / 2, 0.04 - out / 2, z):
                m.box(wide, 0.1 + out, h, color, bevel=0.012)
        with m.at(HALF + 0.17 + wide, 0.18):
            m.box(0.05, 0.38, HIGH + 0.15, PALE_GOLD)
        x1, x2 = -HALF - 0.21, HALF + 0.17 + wide
        a = math.radians(LIFT["turn"])
        # A lid over it, as far as the wall behind it.
        lid = clipped(
            [(x1, 0), (x2, 0), (x2, 0.61), (x1, 0.61)],
            lambda p: -W / 2 - 0.04 - LIFT["x"] - p[0] * math.cos(a) + p[1] * math.sin(a),
        )
        m.loft([[(x, y, z) for x, y in lid] for z in (HIGH + 0.05, HIGH + 0.11)], PALE_DARK)
        m.way_to("hotel", 0, -0.12, 0.62)
        m.aisle((0, 0.44, 0), (0, -0.4, 0))


def niche(m):
    """The bench under the window, between two tall green posts that go on as low walls along the way."""
    x, half = WINDOW["x"], WINDOW["half"]
    left, right, y = -0.5, 0.4, BACK - 0.012
    high = 1.77
    top = [
        (x + half * math.cos(a), WINDOW["foot"] + WINDOW["side"] + WINDOW["top"] * math.sin(a))
        for a in (math.pi * k / 16 for k in range(17))
    ]
    with m.at(0, y):
        # The boards of its back, around the window.
        rows = [[(px, 0, pz) for px, pz in top[::-1]], [(px, 0, high) for px, _ in top[::-1]]]
        m.sheet(rows, GREEN)
        for x1, x2, z1, z2 in ((left, x - half, 0, high), (x + half, right, 0, high), (x - half, x + half, 0, WINDOW["foot"])):
            m.sheet([[(px, 0, pz) for px in (x1, x2)] for pz in (z1, z2)], GREEN)
        for px in (left + 0.08, x - half - 0.03, x + half + 0.03, right - 0.08):
            patch(m, [(px - 0.004, 0.2), (px + 0.004, 0.2), (px + 0.004, high), (px - 0.004, high)], GREEN_DARK, 0, 0.003)
    for px in (-0.55, 0.45):
        rings = []
        for by, grow in ((0.05, 0.0), (0, 0.012), (0, 0.088), (0.05, 0.1)):
            side = [
                (BACK, 0.05),
                (1.36 + by * 0.5, 0.05),
                (1.36 + by * 0.5, 0.36),
                (1.4 + by * 0.4, 0.41 - by * 0.3),
                (1.72, 0.42 - by * 0.3),
                (1.8 + by * 0.4, 0.5),
                (1.82 + by * 0.4, 2.02),
                (BACK + 0.1, 2.02),
            ]
            rings.append([(px - 0.05 + grow, sy, sz) for sy, sz in side[::-1]])
        m.loft(rings, lambda face: GREEN_LIGHT if face.normal.z > 0.4 or face.normal.y < -0.5 else mixed(GREEN, GREEN_DARK, 0.35))
        with m.at(px, 1.78 + 0.13, 2.02):
            m.box(0.15, 0.4, 0.06, lambda face: BAND_LIGHT if face.normal.z > 0.4 else BAND, bevel=0.012)
        with m.at(px, 1.78):
            m.box(0.115, 0.84, 0.06, BAND_DARK, bevel=0.008)
    window(m)
    bench(m, (left + right) / 2, right - left)


def window(m):
    """Arched, in dark wood, with crossed laths in its round top, and a view of hills in the snow."""
    x, half, foot, side, rise = (WINDOW[name] for name in ("x", "half", "foot", "side", "top"))
    wood, light = "#7a5a38", "#a88358"
    with m.at(x, BACK, foot):
        with m.at(0, 0.1):
            m.sheet(
                [[(px, 0, pz) for px in (-half - 0.05, half + 0.05)] for pz in (-0.05, 0.4, side + rise + 0.05)],
                lambda p: mixed("#dff4fc", "#7cc8e8", p.z / 0.8),
                blend=True,
                material="glow",
            )
            for k, (cx, broad, tall, color) in enumerate(
                ((0.14, 0.34, 0.56, "#b4d8ee"), (-0.16, 0.3, 0.42, "#d2e9f6"), (0.2, 0.3, 0.26, "#ffffff"))
            ):
                hill = [(cx + broad * t, tall * math.cos(t * math.pi / 2)) for t in (k / 6 for k in range(-6, 7))]
                hill = [(max(-half - 0.05, min(half + 0.05, px)), pz) for px, pz in hill]
                out = -0.004 * (k + 1)
                m.sheet([[(px, out, -0.02) for px, _ in hill], [(px, out, pz) for px, pz in hill]], color, material="glow")
        with m.at(0, 0.05):  # light on the glass
            for px, wide in ((-0.2, 0.09), (-0.06, 0.03)):
                m.sheet([[(px + 0.24 * t + dx, 0, 0.1 + 0.68 * t) for dx in (0, wide)] for t in (0, 1)], "#f2fcff", material="glow")
        inside = [
            (half, 0),
            *((half * math.cos(a), side + rise * math.sin(a)) for a in (math.pi * k / 16 for k in range(17))),
            (-half, 0),
        ]
        m.sheet([[(px, py, pz) for px, pz in inside] for py in (-0.012, 0.1)], wood)
        wide = [
            (
                px + math.copysign(0.062, px) * min(1, abs(px) / half + 0.1) * (abs(px) > 0.001),
                pz + (0.062 * max(0, pz - side) / rise),
            )
            for px, pz in inside
        ]
        for a, c, front, color in ((0.0, 1.0, -0.055, wood), (0.15, 0.7, -0.066, light)):
            rows = [
                [(p[0] + (q[0] - p[0]) * t, py, p[1] + (q[1] - p[1]) * t) for p, q in zip(inside, wide)]
                for t, py in ((a, -0.012), (a, front), (c, front), (c, -0.012))
            ]
            m.sheet([row[::-1] for row in rows], color)
        with m.at(0, 0.01, side - 0.022):
            m.box(2 * half, 0.05, 0.045, light, bevel=0.007)
        for s in (-1, 1):  # the laths in its top
            with m.at(0, 0.012, side + 0.01, lean=s * 38):
                m.box(0.036, 0.04, rise * 1.05, light, bevel=0.006)
        with m.at(0, 0.045, -0.02):
            m.box(2 * half, 0.13, 0.03, light)
        with m.at(0, -0.05, -0.06):
            beam(m, 2 * half + 0.2, 0.13, 0.055, wood, 2, 0.01, 3)


def bench(m, x, w):
    """Green and tufted, on wooden feet."""
    y = 1.94
    for s in (-1, 1):
        with m.at(x + s * (w / 2 - 0.12), y - 0.14):
            m.box(0.09, 0.09, 0.06, "#8a5a34", bevel=0.01)
    with m.at(x, y, 0.045):
        m.box(w - 0.02, 0.44, 0.085, "#55702a", bevel=0.012)
        with m.at(z=0.08):
            padded(
                m, w - 0.012, 0.47, 0.075, "#72942f", 3, buttons=((-0.27, -0.02), (0, -0.02), (0.27, -0.02)), piping="#8fb042", coarse=1.3
            )
    for px in (-0.22, 0.22):
        m.spot("sit", x + px, y - 0.1, 0.185)


# --- the salon ---


def shelves(m):
    """Two wavy boards on a golden post, and all that stands on them."""
    post = 0.74
    m.tube([(post, BACK - 0.13, 0.4), (post, BACK - 0.13, 1.42)], 0.027, "#d4ae40", sides=12)
    for z in (TILED + 0.375, 0.79, 1.16):
        with m.at(post, BACK - 0.13, z):
            m.lathe([(0.052, 0), (0.055, 0.01), (0.032, 0.03)], "#ecd070", sides=14)
    outline = [(0.52, 0), (0.52, -0.31), (0.78, -0.31), (0.86, -0.27), (0.9, -0.22), (0.96, -0.2), (1.12, -0.2), (1.14, -0.18), (1.14, 0)]
    for z in (0.82, 1.18):
        with m.at(0, BACK):
            m.loft([[(x, y, h) for x, y in outline] for h in (z - 0.04, z)], lambda face: "#b98c58" if face.normal.z > 0.5 else "#8a6238")
    with m.at(0, BACK - 0.1, 0.82):
        for x, y, thing in (
            (0.6, -0.09, lambda: b.bottle(m, "#3fa0c0", 0.24, "#2f6a94", "#a8e4f0")),
            (0.84, 0.02, lambda: b.jar(m, "#c4e8e8", "#9ac4c4", 0.08, 0.13)),
            (0.97, 0.01, lambda: b.jar(m, "#f2eae4", "#c4763e", 0.13, 0.11)),
            (1.08, 0.0, lambda: b.pump(m, "#4fb873", 0.2)),
        ):
            with m.at(x, y):
                thing()
    with m.at(0, BACK - 0.1, 1.18):
        for x, y, thing in (
            (0.585, -0.08, lambda: b.bottle(m, "#aab2b8", 0.25, "#a04a80", r=0.055)),
            (0.7, -0.03, lambda: b.bottle(m, "#b8c0c6", 0.26, "#a04a80", r=0.055)),
            (0.83, -0.01, lambda: b.bottle(m, "#46b070", 0.15, "#6ac890", r=0.04)),
            (0.92, 0.02, lambda: b.bottle(m, "#46b070", 0.17, "#6ac890", r=0.04)),
            (1.0, 0.0, lambda: b.bottle(m, "#3f96c4", 0.25, "#2c6a9a", "#a8e4f0", r=0.045)),
            (1.09, 0.02, lambda: b.bottle(m, "#4a78c4", 0.22, "#2c4a8a", "#9cc4f0", r=0.038)),
        ):
            with m.at(x, y):
                thing()


def salon_counter(m):
    """Pale green, with drawers, around the corner beside the way in."""
    z, h = TILED, 0.33
    outline = [(0.53, 1.5), (1.02, 1.5), (1.02, 1.83), (2.3, 1.83), (2.3, BACK), (0.53, BACK)]
    m.loft(
        [[(x, y, at) for x, y in outline] for at in (z + 0.03, z + h)],
        lambda face: DRAWER if face.normal.y < -0.5 else mixed(DRAWER, "#27484a", 0.25),
    )
    for x1, x2, y, count in ((0.56, 0.99, 1.5, 1), (1.06, 2.28, 1.83, 4)):
        step = (x2 - x1) / count
        for k in range(count):
            for low, high in ((0.035, 0.195), (0.205, 0.315)):
                with m.at(x1 + step * (k + 0.5), y - 0.006, z + low):
                    m.box(step - 0.025, 0.018, high - low, mixed(DRAWER, "#a8dccc", 0.18 + 0.1 * (k % 2)), bevel=0.006)
                    with m.at(0, -0.014, (high - low) * 0.55):
                        m.tube([(-0.035, 0, 0), (-0.03, -0.012, 0), (0.03, -0.012, 0), (0.035, 0, 0)], 0.006, "#e8d9a0", sides=6)
    m.loft([[(x, y, at) for x, y in outline] for at in (z, z + 0.03)], "#2f5454")
    over = [(0.53, 1.46), (1.06, 1.46), (1.06, 1.79), (2.35, 1.79), (2.35, BACK), (0.53, BACK)]
    inner = [(0.53, 1.475), (1.045, 1.475), (1.045, 1.805), (2.335, 1.805), (2.335, BACK), (0.53, BACK)]
    m.loft(
        [[(x, y, at) for x, y in ring] for ring, at in ((over, z + h), (over, z + h + 0.04), (inner, z + h + 0.05))],
        lambda face: MINT_TOP if face.normal.z > 0.9 else mixed(MINT_TOP, "#ffffff", 0.3) if face.normal.z > 0.2 else MINT_EDGE,
    )
    for x in MIRRORS:  # the light of the lamps over it
        m.sheet(
            [arc(x - 0.02, 1.98, 0.3 * k, 0.12 * k, 180, 540, 28, z + h + 0.0512) for k in (1, 0.8, 0.6, 0.4, 0.2, 0.001)],
            lambda p, x=x: mixed("#e8fbb0", MINT_TOP, math.hypot((p.x - x + 0.02) / 0.3, (p.y - 1.98) / 0.12) ** 1.6),
            blend=True,
        )
    with m.at(0, 0, z + h + 0.05):
        with m.at(0.72, 1.62, turn=-172):
            b.round_brush(m, 0.27, "#7a4ab0", "#f2ead0")
        hair_shower(m)
        with m.at(1.72, 1.99):
            pot_of_combs(m)
        with m.at(1.86, 1.93, turn=25):
            b.pump(m, "#7a48c0", 0.17, 0.038)
        with m.at(2.2, 2.0):
            b.glass_jar(m, 0.24)
        with m.at(1.13, 2.08):
            b.squeezed(m, "#d8c4ee", 0.15)


def hair_shower(m):
    """A hand shower for washing hair, whose hose hangs down over the edge."""
    cream, dark = "#eadba4", "#26384a"
    m.tube([(0.98, 1.72, 0.03), (0.93, 1.86, 0.06), (0.9, 1.96, 0.085)], 0.032, cream, sides=12)
    with m.at(0.885, 2.0, 0.09, turn=12, tilt=70):
        m.lathe([(0.04, -0.06), (0.062, -0.045), (0.075, 0), (0.072, 0.03), (0, 0.03)], cream, sides=18)
        with m.at(z=0.031):
            m.lathe([(0.058, 0), (0.05, 0.008), (0, 0.01)], "#5a92cc", sides=18)
    hose = [
        (0.985, 1.71, 0.03),
        (1.05, 1.6, 0.035),
        (1.055, 1.48, -0.02),
        (1.035, 1.443, -0.2),
        (1.02, 1.435, -0.32),
        (1.0, 1.4, -0.372),
        (0.99, 1.32, -0.372),
    ]
    m.tube(curve(hose, 26), 0.014, dark, sides=8)


def pot_of_combs(m):
    m.lathe(
        [(0.058, 0), (0.064, 0.02), (0.07, 0.12), (0.062, 0.12), (0.058, 0.1), (0, 0.1)],
        lambda p: mixed("#b85a94", "#ec9cc8", p.z / 0.12),
        sides=18,
        blend=True,
    )
    for x, lean, color in ((0.03, 15, "#eef0ee"), (-0.01, -2, "#2f343c")):
        with m.at(x, 0.01, 0.06, lean=lean):
            m.box(0.016, 0.012, 0.19, color, bevel=0.003)
            for k in range(7):
                with m.at(0.02, 0, 0.09 + k * 0.014):
                    m.box(0.03, 0.007, 0.0065, color)
    for s in (-1, 1):  # scissors, with their handles up
        with m.at(-0.035, -0.005, 0.07, lean=-14 + s * 9):
            m.box(0.012, 0.006, 0.1, "#c4ccd4")
            ring = [(0.02 * math.cos(a) + s * 0.012, 0, 0.128 + 0.03 * math.sin(a)) for a in (math.tau * k / 12 for k in range(13))]
            m.tube(ring, 0.0075, "#33383f", sides=6)


MIRRORS = 1.44, 2.07


def mirrors(m):
    """Round, each below a lamp that shines on it."""
    for x in MIRRORS:
        with m.at(x, BACK, 0.98):
            with m.at(tilt=90):
                m.lathe([(0.29, 0), (0.3, 0.02), (0.295, 0.036), (0.272, 0.038)], "#33485a", sides=32)
            r = 0.274
            cone = [(-0.05, r * 0.98), (0.05, r * 0.98), (0.2, -0.16), (0.12, -0.21), (0, -0.23), (-0.12, -0.21), (-0.2, -0.16)][::-1]
            streaks = [
                ([(-0.2, -0.12), (-0.16, -0.15), (0.03, 0.2), (0.0, 0.21)], "#f2fdff"),
                ([(0.12, -0.17), (0.15, -0.14), (0.24, 0.02), (0.22, 0.05)], "#e2f8fc"),
            ]
            foot = [(r * 0.99 * math.cos(a), r * 0.99 * math.sin(a)) for a in (math.radians(200 + 140 * k / 10) for k in range(11))]
            foot += [(px * 0.99, pz * 0.72 - 0.03) for px, pz in foot[::-1]]
            m.painted(
                ellipse(r, r, 36),
                [(foot, "#b4b2dc"), (cone, "#f0f8dc"), *streaks],
                "#bfeaf4",
                lambda px, pz: (px, -0.0395, pz),
                step=0.1,
                material="glow",
            )
        with m.at(x, BACK, 1.44):
            with m.at(tilt=90):
                m.lathe([(0.06, 0), (0.062, 0.012), (0.04, 0.03), (0, 0.034)], "#e2e6ec", sides=18)
            m.tube(curve([(0, -0.02, 0), (0, -0.1, 0.035), (0, -0.17, 0.02), (0, -0.185, -0.03)], 10), 0.017, "#c9d0d8", sides=10)
            with m.at(0, -0.185, -0.2):
                m.lathe(
                    [(0.088, 0), (0.09, 0.012), (0.082, 0.05), (0.066, 0.1), (0.04, 0.14), (0.03, 0.175), (0, 0.18)],
                    lambda p: mixed("#9aa2ac", "#f6f8fa", 0.5 - p.x / 0.12),
                    sides=20,
                    blend=True,
                )
                with m.at(z=0.012):
                    m.ball(0.066, "#fff4b8", scale=(1, 1, 0.6), sides=14, material="glow")
                m.lamp(z=-0.02, color="#ffe9b0", strength=0.6, reach=1.25)


def salon_chair(m, kind):
    """Round and violet, its back going over into its arms, on a metal foot."""
    m.lathe(
        [(0.16, 0), (0.165, 0.012), (0.12, 0.035), (0.045, 0.045), (0.038, 0.075), (0, 0.075)],
        lambda p: mixed("#7c848c", "#dfe4ea", 0.4 + p.z * 8 - p.x),
        sides=26,
        blend=True,
    )
    m.lathe([(0.12, 0.05), (0.185, 0.07), (0.2, 0.1), (0.195, SEAT - 0.02), (0, SEAT - 0.02)], VIOLET_DARK, sides=26)
    m.lathe(
        [(0.15, SEAT - 0.04), (0.178, SEAT - 0.025), (0.178, SEAT - 0.004), (0.14, SEAT + 0.012), (0, SEAT + 0.018)],
        lambda p: mixed(VIOLET, VIOLET_LIGHT, 0.6 - math.hypot(p.x, p.y) * 3),
        sides=26,
        blend=True,
    )
    turns = [k * 7.5 - 120 for k in range(33)]
    rows = []

    def high(a):
        t = max(0, min(1, (82 - abs(a)) / 40))
        return 0.235 + 0.215 * t * t * (3 - 2 * t) - 0.1 * max(0, (abs(a) - 105) / 15) ** 2

    for r, share, off in (
        (0.15, 0, 0.12),
        (0.158, 0.5, 0),
        (0.166, 0.9, 0),
        (0.18, 0.985, 0),
        (0.2, 1, 0),
        (0.22, 0.98, 0),
        (0.23, 0.9, 0),
        (0.222, 0.45, 0),
        (0.19, 0, 0.08),
    ):
        row = []
        for a in turns:
            z = off + (high(a) - off) * share
            lean = 0.12 * max(0, z - 0.2) * max(0, math.cos(math.radians(a)))
            row.append(((r + lean) * math.sin(math.radians(a)), (r + lean) * math.cos(math.radians(a)), z))
        rows.append(row)

    def shade(p):
        r = math.hypot(p.x, p.y)
        inner = r < 0.176 + 0.12 * max(0, p.z - 0.2)
        return mixed(VIOLET_DARK, VIOLET, 0.25 + 1.2 * max(0, p.z - 0.32)) if inner else mixed(VIOLET, VIOLET_LIGHT, p.z * 2 - 0.1)

    m.sheet(rows, shade, smooth=True, blend=True)
    for s in (-1, 1):  # round ends of its arms
        a = math.radians(120)
        with m.at(s * 0.19 * math.sin(a), 0.19 * math.cos(a), 0.125):
            m.ball(0.037, VIOLET, scale=(1, 1, 1.15), sides=14)
            m.lathe([(0.034, -0.05), (0.036, 0)], VIOLET, sides=14)
    with m.at(0, 0, 0.34):
        ripples(m, 0.171, VIOLET_LIGHT)
    m.spot(kind, 0, -0.03, SEAT + 0.018)


def ripples(m, r, color, size=1.0):
    """Our sign for the hairdresser, three waves above each other, on the inside of something round that is `r` away, or flat if that is 0."""
    for k in range(3):
        line = []
        for i in range(25):
            x, z = size * 0.065 * (i / 12 - 1), size * (0.034 * (k - 1) + 0.01 * math.sin(i * 0.525))
            line.append((x, math.sqrt(r * r - x * x) + 0.12 * max(0, 0.14 + z) - 0.004 if r else 0, z))
        m.tube(line, 0.0058 * size, color, sides=6)


def round_stool(m, h=0.13, r=0.12):
    m.lathe(
        [(r * 0.93, h - 0.045), (r, h - 0.036), (r, h - 0.01), (r * 0.93, h), (0, h)],
        lambda face: "#c8a45e" if face.normal.z > 0.6 else "#8f6c38",
        sides=24,
    )
    m.sheet([arc(0, 0, r * k, r * k, 180, 540, 22, h + 0.001) for k in (0.68, 0.62)], "#a5823f")
    for k in range(4):
        a = math.radians(45 + 90 * k)
        m.tube(
            [(r * 0.72 * math.cos(a), r * 0.72 * math.sin(a), h - 0.03), (r * 0.9 * math.cos(a), r * 0.9 * math.sin(a), 0)],
            0.022,
            "#7a5a2e",
            sides=8,
        )


def salon(m):
    salon_counter(m)
    shelves(m)
    mirrors(m)
    with m.at(z=TILED):
        for k, x in enumerate(CHAIRS):
            with m.at(x, 1.3):
                salon_chair(m, "salon" if k == 0 else "sit")
        with m.at(0.76, 1.24):
            round_stool(m)
        with m.at(CHAIRS[0] + 0.4, 1.28):  # whoever washes hair stands on the other one, to reach over the arm
            round_stool(m, 0.1)
            m.spot("shampoo", z=0.1, turn=-90)
        luck = Random(6)
        for x, y, count, color in (
            (1.0, 0.92, 4, "#f58f1e"),
            (1.32, 0.9, 5, "#f5a02e"),
            (1.75, 0.98, 4, "#4fc43a"),
            (2.2, 0.72, 3, "#46b432"),
        ):
            for _ in range(count):  # feathers
                long, turn = luck.uniform(0.05, 0.1), luck.uniform(0, 360)
                with m.at(x + luck.uniform(-0.17, 0.17), y + luck.uniform(-0.08, 0.08), turn=turn):
                    shape = [
                        (-long, 0),
                        (-long * 0.3, -long * 0.3),
                        (long * 0.5, -long * 0.34),
                        (long, -0.1 * long),
                        (long * 0.6, long * 0.25),
                        (-long * 0.2, long * 0.2),
                    ]
                    lying(m, shape, 0.007 + luck.uniform(0, 0.002), mixed(color, "#ffffff", luck.uniform(0, 0.2)))
                    m.tube([(-long * 1.2, 0, 0.01), (long * 0.8, 0, 0.011)], 0.0018, mixed(color, "#5a3a10", 0.3), sides=4)
        with m.at(1.1, 0.42, 0.003):
            b.foam(m, 0.33, 1)
            with m.at(0, 0.03, 0.1):
                m.moving("suds", 0.4)
    m.lamp(1.7, 1.2, 1.2, color="#ffeec8", strength=0.25, reach=1.6)


SHOWER = [(2.38, 2.2), (2.38, 1.9), (2.41, 1.65), (2.49, 1.42), (2.62, 1.22), (2.8, 1.07), (3.0, 0.99), (3.2, 0.96)]
"""The line of its rim, which is low where one steps in."""


def shower(m):
    """In the corner, behind curved glass on a round wooden rim: tall panes at its sides and a low one with a wave between them."""
    line = [(x, y) for x, y, _ in curve([(*p, 0) for p in SHOWER], 43)]
    glass, edge = "#3fcdee", "#2b9cc0"
    with m.at(z=TILED):
        floor = [*line, (3.2, 2.2)]
        lying(m, floor, 0.02, "#5fc4e4")
        cx, cy = 2.86, 1.68
        rings = [[(cx + (x - cx) * k, cy + (y - cy) * k, 0.021) for x, y in floor] for k in (0.95, 0.8, 0.6, 0.4, 0.2, 0.001)]
        rings = [[*ring, ring[0]] for ring in rings]
        m.sheet(
            rings,
            lambda p: mixed("#d2f6fe", "#6fd0ec", math.hypot(p.x - cx, p.y - cy) / 0.55 + 0.4 * (patchy(p.x, p.y, 0.16, 4) - 0.5)),
            blend=True,
        )
        with m.at(cx - 0.02, cy - 0.12, 0.0215):
            m.lathe([(0.045, 0), (0.042, 0.004), (0, 0.004)], "#aab4bc", sides=16)
            for k in range(6):
                with m.at(turn=60 * k), m.at(0.025, 0, 0.0045):
                    f.flat(m, 0.02, 0.006, "#4a5a64")
        for start, end, h in ((0, 14, 0.09), (14, 24, 0.026), (24, 42, 0.09)):  # low where one steps in
            side = [(0.05, 0), (0.05, h * 0.8), (0.035, h), (-0.035, h), (-0.05, h * 0.8), (-0.05, 0)]
            swept(m, line[start : end + 1], side, lambda face: "#e2b066" if face.normal.z > 0.3 else "#9a713c", smooth=False)
        for k in range(3, 40, 6):  # seams in the wood
            (ax, ay), (bx, by) = line[k], line[k + 1]
            way = math.degrees(math.atan2(by - ay, bx - ax))
            with m.at(ax, ay, 0.0265 if 14 < k < 24 else 0.0905, turn=way):
                f.flat(m, 0.006, 0.086, "#8a6232")
        tall, low = 1.5, 0.3

        def height(k):
            return 0.09 + low + 0.07 * math.sin((k - 23) * 0.5)

        for start, end, top in ((0, 14, lambda k: tall), (24, 33, height), (33, 42, lambda k: tall)):
            pane = range(start, end + 1)
            for back in (0, 1):  # as thick as real glass: one sees its two sides
                by = 0.014 * back
                points = [(line[k][0] + by, line[k][1] + by, k) for k in pane]
                m.sheet([[(x, y, 0.09) for x, y, _ in points], [(x, y, top(k)) for x, y, k in points]], glass, material="glass")
            m.tube([(line[k][0], line[k][1], top(k)) for k in pane], 0.013, edge, sides=8, material="glow")
            m.tube([(line[k][0], line[k][1], 0.097) for k in pane], 0.011, edge, sides=8, material="glow")
            for k in (start, end):
                x, y = line[k]
                m.tube([(x, y, 0.09), (x, y, top(k))], 0.014, edge, sides=8, material="glow")
            if top(0) == tall and top(5) == tall:
                k = (start + end) // 2 - 1  # light on it
                for a, wide in ((k, 2), (k + 3, 1)):
                    if a + wide + 1 <= end:
                        rows = [[(line[i][0] - 0.006, line[i][1] - 0.006, z) for i in (a, a + wide)] for z in (0.5, 0.9, 1.3)]
                        m.sheet(rows, "#e4fbff", material="glass")
        # The pipe, the head and what one turns, on the back wall.
        x = 2.88
        for z in (0.55, 1.05):
            with m.at(x, BACK, z), m.at(tilt=90):
                m.lathe([(0.03, 0), (0.03, 0.02), (0.015, 0.05), (0, 0.05)], STEEL, sides=12)
        m.tube(
            bent([(x, BACK - 0.05, 0.5), (x, BACK - 0.05, 1.32), (x, BACK - 0.4, 1.36), (x, BACK - 0.42, 1.27)], 0.09, 5),
            0.017,
            "#cfd6de",
            sides=10,
        )
        with m.at(x, BACK - 0.42, 1.2):
            m.lathe([(0.1, 0), (0.105, 0.015), (0.06, 0.05), (0.02, 0.08), (0, 0.08)], "#dfe5ec", sides=22)
            m.lathe([(0.09, -0.003), (0.09, 0.002)], "#7a8a98", sides=22)
        with m.at(x, BACK - 0.05, 0.5):
            m.box(0.19, 0.06, 0.05, "#dfe5ec", bevel=0.012)
            for s, color in ((-1, "#d8463a"), (1, "#3f84d0")):
                with m.at(s * 0.115, 0, 0.025), m.at(lean=90 * s):
                    m.lathe([(0.026, 0), (0.03, 0.008), (0.03, 0.03), (0.018, 0.035), (0, 0.035)], color, sides=12)
        with m.at(3.1, 2.08, 0.0):  # a rack in its corner
            for z in (0.5, 0.72):
                with m.at(z=z):
                    lying(m, [(0.09, 0.11), (-0.17, 0.11), (0.09, -0.15)], 0.012, "#e2b066", 0.02)
            for px, py, pz, color in ((0.0, 0.05, 0.512, "#e86a9a"), (0.05, -0.02, 0.512, "#46b070"), (0.01, 0.04, 0.732, "#f0b03c")):
                with m.at(px, py, pz):
                    b.bottle(m, color, 0.15, "#f2f5f8")
        m.spot("shower", 2.87, 1.74, 0.022, turn=-14)


# --- the chairs to doze in, and what stands around them ---


def recliner(m):
    """Of thick padded slats, on a sledge of wood, with a rest for the feet and a handle on its back, on a woolly rug."""
    b.shaggy_rug(m, 0.5, seed=3)
    wood = "#8a6238"

    def cushion(w, d, h, seed):
        padded(m, w, d, h, "#4b98d2", seed, piping="#7db9e2", soft=0.32, coarse=1.4)

    with m.at(z=0.02):
        for s in (-1, 1):
            with m.at(s * 0.16, -0.02, 0):
                beam(m, 0.05, 0.4, 0.06, wood, s, 0.008, 2)
            with m.at(-0.04 + s * 0.14, -0.37):
                m.box(0.045, 0.045, 0.1, "#5f4224", bevel=0.006)
        with m.at(0, -0.02, 0.05):
            cushion(0.46, 0.44, 0.095, 1)
        with m.at(-0.04, -0.367, 0.07):
            cushion(0.38, 0.215, 0.08, 2)
        with m.at(0, 0.17, 0.1, tilt=-27):
            for k, (w, h) in enumerate(((0.43, 0.15), (0.46, 0.15), (0.41, 0.13))):
                with m.at(0, 0.05, (0.075, 0.225, 0.365)[k], tilt=90):
                    cushion(w, h, 0.1, 3 + k)
            with m.at(0, -0.06, 0.225):
                ripples(m, 0, "#b4dcf4", 1.35)
            handle = [(-0.075, 0.0, 0.4), (-0.07, 0.0, 0.5), (0.07, 0.0, 0.5), (0.075, 0.0, 0.4)]
            m.tube(bent(handle, 0.045, 5), 0.024, BLUE, sides=10)
        for s in (-1, 1):  # thick arms, each on a broad side
            with m.at(s * 0.262, 0.0, 0.06):
                m.box(0.045, 0.24, 0.14, BLUE_DARK, bevel=0.012)
                with m.at(0, -0.03, 0.135, tilt=6, lean=s * 5):
                    m.box(0.11, 0.35, 0.07, lambda face: BLUE_LIGHT if face.normal.z > 0.5 else BLUE, bevel=0.028)
    m.spot("sleep", 0, 0, 0.165)


def cubby(m):
    """An open shelf between the tiles and the lower floor, below the shower."""
    x1, x2, y, h = 2.24, W / 2, 0.1, 0.4
    dark = "#7a5a32"
    with m.at((x1 + x2) / 2, y):
        beam(m, x2 - x1, 0.05, h, dark, 4, 0.006, 4)
        with m.at(0, 0, h - 0.004):
            beam(m, x2 - x1 + 0.02, 0.085, 0.03, SHELF, 5, 0.009, 3)
        with m.at(0, -0.12):
            m.box(x2 - x1, 0.2, 0.17, "#5c4022")
            with m.at(z=0.165):
                beam(m, x2 - x1, 0.24, 0.035, SHELF, 6, 0.009, 4)
    with m.at(x1, y - 0.1):
        beam(m, 0.045, 0.27, h + 0.025, SHELF_DARK, 8, 0.009, 3, sides=("front", "left"))
    with m.at(0, y - 0.13, 0.2):
        for x, dy, thing in (
            (2.36, 0.0, lambda: b.pump(m, "#a04ab4", 0.24, 0.045)),
            (2.47, -0.03, lambda: b.jar(m, "#56b45a", "#7fd45a", 0.13, 0.105)),
            (2.59, -0.05, lambda: b.jar(m, "#56b45a", "#7fd45a", 0.13, 0.105)),
            (2.71, 0.0, lambda: b.pump(m, "#3fae78", 0.24, 0.047)),
            (2.81, -0.04, lambda: b.pump(m, "#3fae78", 0.19, 0.04)),
        ):
            with m.at(x, dy):
                thing()


def long_shelf(m):
    """Along the right wall, in two levels, with towels, brushes, mirrors and jars."""
    y1, y2 = -2.12, 0.05
    middle, long = (y1 + y2) / 2, y2 - y1
    with m.at(W / 2, middle, turn=-90):
        with m.at(0, -0.17):
            m.box(long, 0.34, 0.3, "#8a6638")
            count = 8
            for k in range(count):
                with m.at((k + 0.5) * long / count - long / 2, -0.175, 0.03):
                    beam(m, long / count - 0.014, 0.014, 0.25, ("#a87c46", "#b68a50", "#9c7240")[k % 3], k, 0.005, 3, sides=("front",))
            with m.at(0, -0.01, 0.295):
                beam(m, long + 0.02, 0.38, 0.04, SHELF, 9, 0.011, 7)
        with m.at(0, -0.075, 0.33):
            m.box(long, 0.15, 0.1, "#9c7240")
            with m.at(0, -0.01, 0.095):
                beam(m, long + 0.01, 0.18, 0.035, "#c4965a", 10, 0.01, 4)
    with m.at(W / 2, 0, turn=-90):  # X runs from the back to the front along it
        for x, y, z, turn, thing in (
            (0.2, -0.25, 0.335, 10, lambda: b.towels(m, 4, 0.3, 0.22, seed=1)),
            (0.44, -0.29, 0.335, 0, lambda: b.squeezed(m, "#b4a8e0", 0.19)),
            (0.62, -0.28, 0.335, 60, lambda: b.hand_mirror(m, 0.24, "#7a4ab4")),
            (0.93, -0.25, 0.335, -8, lambda: b.towels(m, 3, 0.3, 0.22, seed=2)),
            (1.22, -0.27, 0.335, 160, lambda: b.round_brush(m, 0.24, "#5a6cb4", "#eae2ca")),
            (1.48, -0.26, 0.335, 0, lambda: b.jar(m, "#4a4a9a", "#b06a3c", 0.13, 0.11)),
            (1.6, -0.3, 0.335, 20, lambda: b.pump(m, "#e07ab0", 0.2, 0.04)),
            (1.9, -0.25, 0.335, 6, lambda: b.towels(m, 4, 0.31, 0.22, seed=3)),
            (0.48, -0.08, 0.46, 0, lambda: b.bottle(m, "#5fb4d0", 0.2, "#c8d0d8", "#e4f6fa")),
            (0.58, -0.09, 0.46, 0, lambda: b.bottle(m, "#d8463a", 0.16, "#f2f2f0")),
            (1.2, -0.08, 0.46, 0, lambda: b.glass_jar(m, 0.2)),
            (1.42, -0.08, 0.46, 0, lambda: b.bottle(m, "#3f96c4", 0.22, "#2c6a9a", "#a8e4f0")),
            (1.62, -0.09, 0.46, 0, lambda: b.bottle(m, "#46b070", 0.17, "#f2ead0")),
        ):
            with m.at(x, y, z, turn=turn):
                thing()


def front_counter(m):
    """Dark and low, so that the chairs behind it stay in view, with large jars."""
    x, y, w, h = 1.88, -2.06, 1.5, 0.15
    with m.at(x, y):
        m.box(w - 0.05, 0.24, h, "#4a3828", bevel=0.006)
        for k in range(5):
            with m.at((k - 2) * (w - 0.08) / 5, -0.122, 0.02):
                beam(m, (w - 0.08) / 5 - 0.012, 0.014, h - 0.03, ("#5a4532", "#65503a")[k % 2], k, 0.005, 2, sides=("front",))
        with m.at(z=h - 0.004):
            beam(m, w, 0.29, 0.032, "#604a34", 2, 0.01, 6)
    with m.at(x, y, h + 0.028):
        for px, py, turn, thing in (
            (-0.63, 0.02, 12, lambda: b.jar(m, "#33307e", "#b06a3c", 0.2, 0.17)),
            (-0.36, 0.03, -38, lambda: b.round_brush(m, 0.36, "#4a5c98", "#aaa694")),
            (-0.06, -0.01, -10, lambda: b.jar(m, "#33307e", "#b06a3c", 0.16, 0.145)),
            (0.12, 0.0, 0, lambda: b.pump(m, "#5a3a80", 0.23, 0.052, "#7a828a")),
            (0.27, 0.02, 0, lambda: b.pump(m, "#3a2c60", 0.29, 0.062, "#7a828a")),
            (0.55, 0.0, 4, lambda: b.towels(m, 2, 0.34, 0.24, ("#d8d2c2", "#c8c2b2"), 5)),
        ):
            with m.at(px, py, turn=turn):
                thing()


def quiet_corner(m):
    for k, (x, y) in enumerate(RECLINERS):
        with m.at(x, y, turn=(-34, -30)[k]):
            recliner(m)
    for x, y, size, seed in ((0.86, -0.32, 0.22, 2), (1.95, -0.32, 0.28, 5)):
        with m.at(x, y):
            b.foam(m, size, seed)
            with m.at(0, 0.02, 0.08):
                m.moving("suds", 0.36)
    with m.at(1.86, -1.52):
        b.puddle(m, 0.17, 8)
        with m.at(0.01, 0.01, 0.008, turn=18):
            b.soap(m)
    with m.at(2.62, -1.62):
        b.puddle(m, 0.12, 11)
    cubby(m)
    long_shelf(m)
    front_counter(m)
    with m.at(W / 2, 0, turn=-90):
        with m.at(0.85, -0.01, 1.25):
            relax_sign(m)
        with m.at(1.72, 0, 1.0):  # a rail with towels
            m.tube(bent([(-0.32, -0.0, 0), (-0.32, -0.08, 0), (0.32, -0.08, 0), (0.32, 0.0, 0)], 0.03, 4), 0.014, "#d4ae40", sides=10)
            for x, w, color, band in ((-0.14, 0.24, "#f6f1e2", "#6fc4c0"), (0.15, 0.22, "#8fd0cc", "#f6f1e2")):
                with m.at(x, -0.08, 0.014):
                    b.hanging_towel(m, w, 0.36, color, band)
    with m.at(W / 2, 0.62, 1.32, turn=-90):  # robes for after the shower
        with m.at(0, -0.015, -0.03):
            m.box(0.62, 0.03, 0.07, BAND, bevel=0.008)
        for x, trim in ((-0.16, "#58b4b0"), (0.16, "#8a78c4")):
            with m.at(x):
                b.robe(m, "#f6f4ee", trim, 0.55)


def relax_sign(m):
    """An oval board in a green frame, with drops in its corners."""
    board = ellipse(0.4, 0.17, 36)
    for grow, out, color in ((1.12, 0.03, GREEN_DARK), (1.08, 0.045, GREEN_LIGHT), (1.0, 0.05, "#e2f4f0")):
        with m.at(0, -out):
            m.slab([(x * (1 + (grow - 1) * 0.5), z * grow) for x, z in board], out, color)
    with m.at(0, -0.051, 0.012):
        m.text("RELAX", 0.12, "#3f8088", depth=0.014, bold=0.02, width=0.5)
    ripple = [(0.05 * (k / 4 - 1) * 3.4, -0.054, -0.09 + 0.008 * math.sin(k * 1.5)) for k in range(9)]
    m.tube(ripple, 0.006, "#6fc4c0", sides=6)


# --- the ways ---


def ways(m):
    m.aisle(  # after the lift: down over the steps, between the class and the rail, down the middle, and behind the treadmills
        (-2.58, 0.78, STAGE),
        (-2.42, 0.66, 0.08),
        (-2.24, 0.5, 0),
        (-2.2, -0.14),
        (-1.36, -0.19),
        (-0.68, -0.19),
        (-0.05, -0.14),
        (-0.05, -1.12),
        (-0.3, -1.62),
        (-0.62, -1.98),
        (TREADMILLS[1], -1.98),
        (-1.6, -1.98),
        (TREADMILLS[0], -1.98),
    )
    # Up the step to the tiles, before the salon's chairs and into the shower.
    m.side_way(
        "salon",
        (-0.05, -0.14),
        (0.12, 0.34),
        (0.5, 0.56),
        (0.66, 0.62, TILED),
        (CHAIRS[0], 0.8, TILED),
        (CHAIRS[1], 0.8, TILED),
        (2.33, 1.02, TILED),
        (2.51, 1.38, TILED + 0.026),
    )
    m.side_way("bench", (-0.05, -0.14), (-0.05, 0.6), (-0.05, 1.4))
    m.side_way("rest", (-0.05, -1.12), (0.62, -1.08), (0.97, -1.61), (1.92, -1.66))
    for name, x in zip(("leftBelt", "rightBelt"), TREADMILLS):  # onto them from behind
        m.side_way(name, (x, -1.98), (x, -1.78))
    m.side_way("bag", (TREADMILLS[0], -1.98), (-2.5, -1.7))


def build(m):
    walls(m)
    floors(m)
    lift(m)
    stage(m)
    mirror(m)
    sound_and_light(m)
    on_the_stage(m)
    weights_and_treadmills(m)
    left_wall(m)
    niche(m)
    low_wall(m, [(0.78, 0.03), (0.63, 0.03), (0.63, -0.62)])
    low_wall(m, [(0.63, -1.6), (0.63, -2.1)])
    salon(m)
    shower(m)
    quiet_corner(m)
    with m.at(1.75, 0.42, TILED):
        d.chat(m)
    ways(m)
