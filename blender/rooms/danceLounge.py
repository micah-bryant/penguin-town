"""Above the Night Club: arcade machines, a game of throwing at targets that rise over a city at night, and a window in the floor,
through which one sees the dancers below."""

import itertools
import math
from random import Random

import decor as d
import furniture as f
from drawn import grain, grained
from furniture import D, H, W
from goods import hoop, plate
from lib import curve
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from rough import mixed, mug
from shapes import bent, ellipse, patch, plaster, swept
from stagecraft import loudspeaker, shades

SIDE_HIGH, SIDE_LOW, TRIM, TRIM_DARK = "#2c4f6b", "#7f97b0", "#5f7f9e", "#2a4058"
BLUE, PINK, YELLOW = "#3f62ff", "#e838e0", "#ffd92e"
WOOD, WOOD_LIGHT, WOOD_DARK = "#9c5f45", "#b87a5e", "#6e3f2d"
RAIL, RAIL_LIGHT = "#7f7f9e", "#a6a6c2"

WINDOW = (0.0, -0.95)
"""The middle of the window in the floor."""
GLASS = (0.76, 0.72)
"""How far it reaches to the sides, and to the front and the back."""
BELOW = 0.5
"""How deep under it the dance floor is."""
RINGS = ((1.24, 1.06), (1.75, 1.42), (2.3, 1.85))
"""How far the pale ring around the window reaches, the bright one around that, and the second pale one."""
STAIR = {"x": 2.68, "top": 0.3, "front": -1.4, "run": 0.17, "rise": 0.075}
"""The stairs down along the right wall: where their left side is, where the first step down begins, how far to the front the opening
goes, and how deep and high each step is."""
PIT = ((-1.0, 0.98), (1.0, 0.98), (0.66, 1.72), (-0.66, 1.72))
"""The outline of what is sunk before the targets."""
INNER = ((1.16, 0), (1.17, 0.3), (1.155, 0.52), (1.11, 0.72), (1.01, 0.99), (0.95, 1.16), (0.9, 1.25), (0.82, 1.31), (0.7, 1.33))
"""The right half of the inside of the frame around the city, as (x, z), from its foot to its top."""
SLOPE = 21.5
"""How far the counter's front leans back, in degrees, as in src/render/roomParts.ts."""


def ring(m, outlines, color, **kw):
    """Between outlines, from the outer or upper one to the inner or lower one."""
    m.sheet([[*line, line[0]] for line in outlines], color, **kw)


def oval(rx, ry, z=0.0, count=64):
    return [(x, y, z) for x, y in ellipse(rx, ry, count)]


# --- the floor ---


def floor(m):
    """Planks bent into rings around the window, with ragged ends here and there where one color meets the next."""
    luck = Random(8)
    hole = (GLASS[0] + 0.04, GLASS[1] + 0.04)
    sizes = [hole, (0.98, 0.89), (1.11, 0.975), RINGS[0], (1.41, 1.18), (1.58, 1.3), RINGS[1], (1.93, 1.565), (2.115, 1.71), RINGS[2]]
    while len(sizes) < 22:
        sizes.append((sizes[-1][0] + 0.17, sizes[-1][1] + 0.165))
    # Where the edge of a ring is ragged: which one, around which angle, and how far.
    ragged = ((9, 38, 5), (9, 143, 6), (9, 212, 5), (6, 27, 4), (6, 152, 4), (6, 325, 5), (3, 8, 3.5), (3, 171, 3.5), (3, 236, 4))
    turns = {3.0 * k for k in range(120)}
    for _, at, wide in ragged:
        turns |= {(at - wide + wide * k / 5) % 360 for k in range(11)}
    turns = sorted(turns)

    def far(k, turn):
        """How far out the edge of the k-th ring is."""
        rx, ry = sizes[k]
        a = math.radians(turn)
        r = rx * ry / math.hypot(ry * math.cos(a), rx * math.sin(a))
        for which, at, wide in ragged:
            off = (turn - at + 180) % 360 - 180
            if which == k and abs(off) < wide:
                r += (0.035, -0.045, 0.02, -0.03, 0.05, -0.02)[round((off + wide) / wide * 5) % 6]
        return r

    joints = [sorted(luck.uniform(0, 360) for _ in range(max(3, round(sizes[k][0] * 3.6)))) for k in range(len(sizes))]
    tones = [[luck.uniform(-1, 1) for _ in range(len(ends) + 1)] for ends in joints]
    corners = [(-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, D / 2), (-W / 2, D / 2)]
    x, y = WINDOW
    stairs = [(STAIR["x"], STAIR["front"]), (W / 2, STAIR["front"]), (W / 2, STAIR["top"]), (STAIR["x"], STAIR["top"])]
    points, edges = [], []

    def line(more, is_closed=True):
        start = len(points)
        points.extend(Vector(p) for p in more)
        edges.extend((start + i, start + (i + 1) % len(more)) for i in range(len(more) - (not is_closed)))

    def on(turn, r):
        return x + r * math.cos(math.radians(turn)), y + r * math.sin(math.radians(turn))

    seam = 0.0045
    line([on(turn, far(0, turn)) for turn in turns])
    for k in range(1, len(sizes)):
        for off in (-seam, seam):
            line([on(turn, far(k, turn) + off) for turn in turns])
        for joint in joints[k]:
            for side in (-1, 1):
                line([on(joint + side * math.degrees(seam * 0.8 / far(k, joint)), far(k - i, joint)) for i in (1, 0)], is_closed=False)
    for outline in (corners, stairs, PIT):
        line(outline)
    flat, _, faces, *_ = delaunay_2d_cdt(points, edges, [], 0, 1e-5)

    def color(px, py):
        turn, r = math.degrees(math.atan2(py - y, px - x)) % 360, math.hypot(px - x, py - y)
        nearest = max(0, min(len(turns) - 1, round(turn / 360 * len(turns))))
        while nearest > 0 and turns[nearest] > turn:
            nearest -= 1
        while nearest < len(turns) - 1 and turns[nearest + 1] <= turn:
            nearest += 1
        before, after = turns[nearest], turns[(nearest + 1) % len(turns)] + (360 if nearest == len(turns) - 1 else 0)
        share = (turn - before) / (after - before)
        reach = [far(k, before) * (1 - share) + far(k, after % 360) * share for k in range(len(sizes))]
        k = next((k for k, edge in enumerate(reach) if r < edge), len(sizes) - 1)
        if k == 0:
            return None
        tone = tones[k][sum(joint < turn for joint in joints[k]) % len(joints[k])]
        if k <= 3:
            plank = mixed("#fbdcb8", "#f2cc9e", 0.35 + 0.35 * tone)
        elif k <= 6:
            plank = mixed("#f69071", "#ea7f62", 0.35 + 0.35 * tone)
        elif k <= 9:
            plank = mixed("#f0b986", "#e5a870", 0.35 + 0.35 * tone)
        else:
            gone = min(1, max(0, (reach[k - 1] + reach[k]) / 2 - 2.0) / 1.75)
            plank = mixed(mixed("#cc6a56", "#4f2422", gone**1.15), "#d8806a" if tone > 0 else "#8a4338", 0.16 * abs(tone))
        is_seam = r > reach[k] - 2.2 * seam or r < reach[k - 1] + (2.2 * seam if k > 1 else 0)
        is_joint = any(abs((joint - turn + 180) % 360 - 180) < math.degrees(seam * 0.8 / r) for joint in joints[k])
        return mixed(plank, "#5a241c", 0.42 if k > 9 else 0.3) if is_seam or is_joint else plank

    def is_open(px, py):
        (x1, y1), (x2, y2) = PIT[1], PIT[2]
        in_pit = y1 < py < y2 and abs(px) < x1 + (x2 - x1) * (py - y1) / (y2 - y1)
        on_stairs = px > STAIR["x"] and STAIR["front"] < py < STAIR["top"]
        return in_pit or on_stairs or abs(px) > W / 2 or abs(py) > D / 2

    pieces = []
    for face in faces:
        px, py = (sum(flat[i][axis] for i in face) / 3 for axis in (0, 1))
        shade = None if is_open(px, py) else color(px, py)
        if shade:
            pieces.append(([(*flat[i], 0.0) for i in face], shade))
    m.flakes(pieces)
    m.loft([[(px, py, z) for px, py in corners] for z in (-0.1, -0.004)], "#6b2f28", open_ends=(True, True))

    # A small lamp every so often along the edges of the rings, and close around the window.
    around = [(size, count, 0.02) for size, count in zip((*RINGS, (0.97, 0.92)), (26, 34, 42, 18), strict=True)]
    for (rx, ry), count, up in around:
        for k in range(count):
            a = math.tau * (k + 0.5) / count
            px, py = x + rx * math.cos(a), y + ry * math.sin(a)
            if py < -D / 2 + 0.05 or py > 0.8 or px > STAIR["x"] - 0.12:
                continue
            with m.at(px, py):
                m.lathe([(0.036, 0), (0.034, 0.008), (0.024, 0.012)], "#d9b48c", sides=10, open_ends=(True, True))
                m.lathe([(0.025, 0.008), (0.019, up), (0, up + 0.007)], "#fff6dc", sides=10, material="glow", open_ends=(True, False))


def window_in_floor(m):
    """A thick steel ring around a bulging glass, and a shaft down to the Night Club, whose lights and dancers the game draws."""
    rx, ry = GLASS
    profile = ((0.115, 0), (0.115, 0.03), (0.098, 0.05), (0.03, 0.056), (0.008, 0.046), (0, 0.03), (0, -0.02))
    tones = ("#5f6880", "#a9b1c4", "#878fa6", "#9aa2b6", "#5b6379", "#3c4152")
    for (a, low), (b, high), color in zip(profile, profile[1:], tones):
        ring(m, [oval(rx + a, ry + a, low), oval(rx + b, ry + b, high)], color)
    for k in range(16):
        a = math.tau * (k + 0.5) / 16
        with m.at((rx + 0.066) * math.cos(a), (ry + 0.066) * math.sin(a), 0.052):
            m.lathe([(0.013, 0), (0.011, 0.007), (0, 0.009)], "#c4cad8", sides=6)
    lip = -0.24
    ring(
        m,
        [oval(rx, ry, z) for z in (-0.02, -0.1, -0.17, lip)],
        lambda p: mixed("#1a1b26", "#5a5d70", 1 + p.z / 0.26),
        blend=True,
    )
    for z in (-0.09, -0.17):
        m.tube([(x * 0.995, y * 0.995, z) for x, y, _ in [*oval(rx, ry), oval(rx, ry)[0]]], 0.009, "#3a3d4c", sides=5)
    # The room below goes on to all sides.
    left, front, back = -1.16, -0.86, 1.28
    inside = [(left, front), (-left, front), (-left, back), (left, back)]
    m.pierced(
        [[(left - 2 * left * i / 6, front + (back - front) * k / 6, lip) for i in range(7)] for k in range(7)],
        [ellipse(rx, ry, 64)],
        "#22242f",
    )
    m.sheet([[(x, y, -BELOW - 0.012) for x in (left, -left)] for y in (front, back)], "#15151f")
    for (x1, y1), (x2, y2) in itertools.pairwise([*inside, inside[0]]):
        m.sheet([[(x1, y1, z), (x2, y2, z)] for z in (lip, -BELOW - 0.012)], "#12121a")  # seen from within
        m.sheet([[(x1, y1, z), (x2, y2, z)] for z in (-BELOW - 0.02, -0.17)], TRIM_DARK)
    with m.at(0, 0.24, -BELOW):
        m.moving("danceFloor")

    # Light on the glass: pale spots, and bright lines along the front and the back.
    def bulge(px, py):
        return 0.03 + 0.075 * max(0, 1 - (px / rx) ** 2 - (py / ry) ** 2)

    spots = ((-0.02, -0.02, 0.36, 0.3), (-0.1, 0.27, 0.2, 0.17), (-0.33, 0.47, 0.15, 0.09), (0.27, 0.46, 0.23, 0.12))
    for n, (sx, sy, wide, deep) in enumerate(spots):
        rows = [
            [(sx + wide * k * math.cos(a), sy + deep * k * math.sin(a)) for a in (math.tau * i / 28 for i in range(29))]
            for k in (1, 0.6, 0.25, 0.0005)
        ]
        m.sheet([[(px, py, bulge(px, py) + n * 0.002) for px, py in row] for row in rows], "#dfe6f6", material="glass")
    for start, wide, by in ((205, 0.034, 0.05), (25, 0.026, 0.035)):
        arc = [(math.radians(start + 130 * k / 28), wide * math.sin(math.pi * k / 28)) for k in range(29)]
        rows = [[((rx - by - w * k) * math.cos(a), (ry - by - w * k) * math.sin(a)) for a, w in arc] for k in (0, 1)]
        m.sheet([[(px, py, bulge(px, py) + 0.012) for px, py in row] for row in rows], "#ffffff", material="glass")
        m.sheet([[(px * 0.995, py * 0.995, bulge(px, py) + 0.015) for px, py in row] for row in rows], "#ffffff", material="glass")


# --- the walls ---

NEON = {
    -1: ((0.44, 1.27, "face"), (1.2, 1.56, "star"), (1.06, 1.02, "star"), (-0.52, 1.18, "sun"), (-1.12, 1.5, "star"), (-1.62, 1.0, "sun")),
    1: ((0.3, 1.27, "face"), (1.28, 1.56, "sun"), (1.02, 1.06, "star"), (-0.46, 1.5, "star"), (-0.62, 0.98, "sun"), (-1.36, 1.3, "star")),
}
"""What shines on the left and on the right wall: how far back and how high up."""
HALO = {"face": ("#6f8cff", 0.62), "star": ("#e8dc7a", 0.24), "sun": ("#e08ae8", 0.27)}
DADO = 1.16
"""How high up the side walls change their color."""
LAMPS = ((1.4, 1.72, 0.175), (1.96, 1.86, 0.165))
"""The spotlights on the right: how far to the side, how high and how large. Those on the left are the same."""


def glowing(color, x, z, lights, much=0.42):
    """The color of a wall where something shines on it, each as (x, z, color, how far it reaches)."""
    for lx, lz, light, reach in lights:
        color = mixed(color, light, much * math.exp(-(((x - lx) ** 2 + (z - lz) ** 2) / reach**2)))
    return color


def walls(m):
    steps = ((1.21, 0.4, 0.6), (1.19, 0.6, 0.78), (1.14, 0.78, 0.98), (1.065, 0.98, 1.14), (1.01, 1.14, 1.25), (0.95, 1.25, 1.36))
    holes = [(-half, half, low, high) for half, low, high in steps]  # their edges are behind the frame
    f.walls(m, "#5a6a98", TRIM_DARK, side="#4c6a84", skirting=0.13, openings=holes)
    lamps = [(s * x, z, "#fff3a8", 0.36) for x, z, _ in LAMPS for s in (-1, 1)]

    def back(x, z):
        """Lightest beside the targets, and nearly black in the corners."""
        bright = max(0, min(1, (3.15 - abs(x)) / 1.55)) ** 0.9
        color = mixed(mixed("#1c2a5a", "#7886b8", bright), "#3a4674", 0.55 * max(0, 1 - z / 0.55))
        return glowing(mixed(color, "#53618f", 0.6 if z > 1.5 else 0), x, z, lamps, 0.5)

    with m.at(0, D / 2):
        plaster(m, -W / 2, W / 2, 0.12, 1.5, back, holes)
        plaster(m, -W / 2, W / 2, 1.5, H, back)
    for s in (-1, 1):
        lights = [(-s * y, z, *HALO[kind]) for y, z, kind in NEON[s]]

        def side(x, z, s=s, lights=lights):
            deep = max(0, min(1, (-s * x + 0.4) / 2.6))  # how far toward the back
            low = mixed(mixed(SIDE_LOW, "#55708a", deep), "#4c667f", 0.5 * max(0, 1 - z / 0.5))
            return glowing(low if z < DADO else mixed(SIDE_HIGH, "#1d3a55", deep), x, z, lights)

        with m.at(s * W / 2, turn=-s * 90):
            plaster(m, -D / 2, D / 2, 0.12, DADO - 0.001, side)
            plaster(m, -D / 2, D / 2, DADO + 0.001, H, side)
            with m.at(0, -0.008, DADO - 0.009):
                m.box(D, 0.016, 0.018, "#3d5a74", bevel=0.005)
        for z, out in ((0.115, 0.05), (0.0, 0.045)):
            with m.at(s * (W / 2 - out / 2), (D / 2 + STAIR["top"]) / 2 if s > 0 else 0, z):
                m.box(out, D / 2 - STAIR["top"] if s > 0 else D, 0.025 if z else 0.04, "#6d8098", bevel=0.008)
    f.edging(m, TRIM, TRIM_DARK, "#86a4c0")
    with m.at(0, -D / 2 - 0.035, -0.32):  # a second beam under the front, which hides the foot of the stairs
        m.box(W + 0.14, 0.06, 0.24, "#1b2b3d", bevel=0.012)


def tube_of_light(m, lines, color, r=0.021, y=-0.06):
    """Neon before a wall that faces -Y, along lines of points (x, z), with a pale heart, which is turned up to whoever looks down."""
    heart = mixed(color, "#ffffff", 0.78)
    for line in lines:
        m.tube([(x, y, z) for x, z in line], r, color, sides=8, material="glow")
        m.tube([(x, y - r * 0.68, z + r * 0.4) for x, z in line], r * 0.45, heart, sides=4, material="glow")
        for x, z in (line[0], line[-1]):
            with m.at(x, y, z):
                m.ball(r * 1.02, color, sides=6, material="glow")


def shimmer(m, lines, color, much=0.5, reach=0.11, step=0.036):
    """The light that neon along lines of points (x, z) throws on the wall right behind it."""

    def nearest(p, a, b):
        return a + (b - a) * max(0, min(1, (p - a).dot(b - a) / max(1e-9, (b - a).length_squared)))

    parts = [(Vector(a), Vector(b)) for line in lines for a, b in itertools.pairwise(line)]

    def light(p):
        at = Vector((p.x, p.z))
        far = min((at - nearest(at, a, b)).length for a, b in parts)
        return mixed("#000000", color, much * max(0, 1 - far / reach) ** 1.4)

    xs, zs = zip(*(p for line in lines for p in line))
    (left, right), (low, high) = [(min(along) - reach, max(along) + reach) for along in (xs, zs)]
    across, up = [math.ceil((b - a) / step) for a, b in ((left, right), (low, high))]
    rows = [[(left + (right - left) * i / across, -0.019, low + (high - low) * k / up) for i in range(across + 1)] for k in range(up + 1)]
    m.sheet(rows, light, blend=True, material="lampshine")


def grid_of_wire(m, w, h, across, up):
    """The dark frame that neon is held by."""
    for k in range(across + 1):
        with m.at(-w / 2 + w * k / across, -0.028, -h / 2 - 0.03 * (k % 2)):
            m.box(0.018, 0.014, h + 0.06, "#10151e")
    for k in range(up + 1):
        with m.at(0.02 * (k % 2), -0.022, -h / 2 + h * k / up - 0.009):
            m.box(w + 0.05, 0.014, 0.018, "#10151e")
    for x in (-1, 1):
        for z in (-1, 1):
            with m.at(x * w / 2, 0, z * h / 2):
                plate(m, 0.014, "#39424e", 0.05, sides=6)


def smooth(points, count):
    return [(x, z) for x, z, _ in curve([(x, z, 0) for x, z in points], count)]


def neon_face(m, is_winking):
    """A shaggy pet with a big smile, or one that winks. Both are our own."""
    grid_of_wire(m, 0.62, 0.86, 2, 4)
    s = -1 if is_winking else 1
    chin = smooth([(-0.33, -0.08), (-0.3, -0.27), (-0.14, -0.42), (0.06, -0.44), (0.25, -0.33), (0.35, -0.1), (0.36, 0.12)], 24)
    cheek = [
        [(-0.33, -0.08), (-0.42, -0.06), (-0.36, 0.04)],
        [(-0.36, 0.04), (-0.46, 0.1), (-0.37, 0.18)],
        [(-0.37, 0.18), (-0.43, 0.29), (-0.3, 0.29)],
    ]
    roots = ((-0.3, 0.29), (-0.17, 0.35), (-0.02, 0.38), (0.13, 0.36), (0.26, 0.28), (0.36, 0.12))
    tips = ((-0.36, 0.5), (-0.13, 0.63), (0.14, 0.62), (0.34, 0.52), (0.48, 0.3))
    tufts = []  # each is a lock that bends to one side and ends in a point
    for (x1, z1), (x2, z2), (x, z) in zip(roots, roots[1:], tips):
        tufts += [
            [(x1, z1), (x1 * 0.6 + x * 0.4 - 0.035, z1 * 0.4 + z * 0.6), (x, z)],
            [(x, z), (x2 * 0.55 + x * 0.45 - 0.03, z2 * 0.5 + z * 0.5), (x2, z2)],
        ]
    outline = [chin, *(smooth(line, 7) for line in cheek), *(smooth(line, 7) for line in tufts)]
    eyes = []
    for k in (-1, 1):
        if is_winking and k > 0:
            eyes.append(smooth([(0.04, 0.1), (0.11, 0.17), (0.2, 0.1)], 9))
        else:
            eyes.append([(k * 0.115 + 0.105 * math.cos(a), 0.12 + 0.15 * math.sin(a)) for a in (math.tau * i / 16 for i in range(17))])
            eyes.append([(k * 0.1 + 0.03, 0.08), (k * 0.1 + 0.03, 0.16)])
    if is_winking:
        mouth = [
            smooth([(-0.14, -0.14), (-0.02, -0.2), (0.13, -0.12)], 9),
            smooth([(0.0, -0.2), (0.02, -0.31), (0.1, -0.3), (0.1, -0.15)], 9),
        ]
    else:
        mouth = [
            smooth([(-0.24, -0.1), (-0.1, -0.16), (0.08, -0.16), (0.25, -0.07)], 12),
            smooth([(-0.19, -0.13), (-0.13, -0.29), (0.02, -0.34), (0.15, -0.27), (0.2, -0.11)], 14),
            smooth([(-0.07, -0.33), (-0.03, -0.25), (0.02, -0.28), (0.06, -0.25), (0.09, -0.32)], 9),
        ]
    outer, inner = ([[(s * x, z) for x, z in line] for line in lines] for lines in (outline, [*eyes, *mouth]))
    tube_of_light(m, outer, BLUE, 0.025)
    tube_of_light(m, inner, "#5f8cff", 0.019)
    shimmer(m, [*outer, *inner], "#5f86ff", 0.36)
    m.lamp(0, -0.12, 0, BLUE, strength=0.5, reach=0.9)


def neon_star(m, r=0.17):
    """With rounded points."""
    grid_of_wire(m, r * 1.5, r * 1.8, 2, 2)
    points = [
        (
            (r if k % 2 == 0 else r * 0.47) * math.sin(math.pi * k / 5 + 0.1),
            (r if k % 2 == 0 else r * 0.47) * math.cos(math.pi * k / 5 + 0.1),
        )
        for k in range(11)
    ]
    middle = [(p + q) / 2 for p, q in zip(points[0], points[1])]
    line = [
        (x, z)
        for x, _, z in bent(
            [(middle[0], 0, middle[1]), *((x, 0, z) for x, z in points[1:10]), (points[0][0], 0, points[0][1]), (middle[0], 0, middle[1])],
            r * 0.2,
            3,
        )
    ]
    tube_of_light(m, [line], YELLOW, 0.022)
    shimmer(m, [line], "#d8b830")


def neon_sun(m, r=0.17):
    """A coil with eight rays."""
    grid_of_wire(m, r * 1.5, r * 1.8, 2, 2)
    coil = [((0.012 + r * 0.4 * k / 26) * math.cos(k * 0.42), (0.012 + r * 0.46 * k / 26) * math.sin(k * 0.42)) for k in range(27)]
    rays = [[(k * r * math.cos(a), k * 1.1 * r * math.sin(a)) for k in (0.66, 1.05)] for a in (math.tau * (i + 0.3) / 8 for i in range(8))]
    tube_of_light(m, [coil, *rays], PINK, 0.02)
    shimmer(m, [coil, *rays], PINK)


def neon(m):
    """All of it, with dark cords that hang from one to the next and down to the skirting."""
    for s in (-1, 1):
        for y, z, kind in NEON[s]:
            with m.at(s * (W / 2 - 0.004), y, z, turn=-s * 90):
                if kind == "face":
                    neon_face(m, s > 0)
                else:
                    (neon_star if kind == "star" else neon_sun)(m)
        x = s * (W / 2 - 0.016)
        for (y1, z1), (y2, z2) in {
            -1: (
                ((1.18, 1.4), (1.07, 1.18)),
                ((1.05, 0.86), (1.0, 0.1)),
                ((0.46, 0.82), (0.4, 0.1)),
                ((-0.5, 1.01), (-0.44, 0.1)),
                ((-1.12, 1.33), (-1.55, 1.17)),
                ((-1.62, 0.83), (-1.55, 0.1)),
            ),
            1: (
                ((1.27, 1.4), (1.05, 1.22)),
                ((1.0, 0.9), (1.02, 0.1)),
                ((0.32, 0.82), (0.44, 0.1)),
                ((-0.46, 1.34), (-0.6, 1.14)),
                ((-0.62, 0.82), (0.36, 0.13)),
                ((-1.34, 1.13), (-0.76, 0.86)),
            ),
        }[s]:
            sag = 0.05 if abs(y1 - y2) < 0.3 else 0.16
            line = [
                (x, y1, z1),
                (x, y1 + (y2 - y1) * 0.25 + 0.02, z1 + (z2 - z1) * 0.35 - sag * 0.6),
                (x, y1 + (y2 - y1) * 0.7 - 0.03, z1 + (z2 - z1) * 0.72 - sag),
                (x, y2, z2),
            ]
            m.tube(curve(line, 14), 0.01, "#10151e", sides=5)


# --- what hangs from the ceiling ---


def barn_lamp(m, r):
    """A spotlight with four flaps on a brass joint, shining toward -Y. Hangs from the origin."""
    m.lathe([(0.016, -0.2), (0.016, 0.0)], "#6d7488", sides=10, open_ends=(True, True))
    with m.at(z=-0.3):
        m.lathe([(0.03, 0), (0.036, 0.012), (0.024, 0.03), (0.024, 0.09), (0.032, 0.1), (0.03, 0.12), (0, 0.12)], "#c2a068", sides=12)
        m.tube(
            [
                (-r * 0.92, 0.02, -r * 0.95),
                (-r * 0.92, 0.02, -r * 0.35),
                (-r * 0.55, 0.01, 0.0),
                (r * 0.55, 0.01, 0.0),
                (r * 0.92, 0.02, -r * 0.35),
                (r * 0.92, 0.02, -r * 0.95),
            ],
            0.016,
            "#59627a",
            sides=8,
        )
        with m.at(0, 0, -r):
            for s in (-1, 1):
                with m.at(s * r * 0.86, 0.02, 0, lean=s * 90):
                    m.lathe([(0.036, 0), (0.034, 0.02), (0.014, 0.03), (0, 0.03)], "#3b4254", sides=12)
            with m.at(tilt=66):
                housing = lambda face: "#8792a8" if face.normal.y > 0.35 else "#5b657c" if face.normal.y > -0.4 else "#3d4558"  # noqa: E731
                m.lathe(
                    [
                        (0, -r * 1.1),
                        (r * 0.5, -r * 1.05),
                        (r * 0.78, -r * 0.7),
                        (r * 0.8, -r * 0.42),
                        (r * 0.86, -r * 0.4),
                        (r * 0.86, r * 0.42),
                        (r * 0.95, r * 0.5),
                    ],
                    housing,
                    sides=20,
                    open_ends=(False, True),
                )
                square = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                m.loft(
                    [[(a * r * k, b * r * k, z) for a, b in square] for k, z in ((0.98, r * 0.46), (1.02, r * 0.5), (1.02, r * 0.58))],
                    "#6d7890",
                    open_ends=(False, True),
                )
                hoop(m, [(r * 1.0, r * 0.581), (r * 0.78, r * 0.582), (r * 0.76, r * 0.5)], "#4a5368", sides=28)
                m.lathe(
                    [(r * 0.78, r * 0.5), (r * 0.66, r * 0.55), (r * 0.4, r * 0.6), (0, r * 0.62)],
                    lambda face: "#fffde0" if face.calc_center_median().to_2d().length < r * 0.5 else "#f4ef86",
                    sides=24,
                    material="glow",
                    open_ends=(True, False),
                )
                for k in range(4):
                    with m.at(turn=90 * k), m.at(0, -r * 1.02, r * 0.58, tilt=28 if k % 2 else 22):
                        flap = [(-r * 0.98, 0), (r * 0.98, 0), (r * 1.22, r * 0.86), (-r * 1.22, r * 0.86)]
                        m.loft(
                            [[(a, y, z) for a, z in flap] for y in (0.012, 0)], lambda face: "#aeb8ae" if face.normal.y > 0.5 else "#5f6b80"
                        )
                        for a in (-0.6, 0.6):
                            with m.at(a * r, 0.004, 0, lean=90):
                                m.lathe([(0.011, -0.03), (0.011, 0.03)], "#3b4254", sides=6)
                # The glow in the air before it.
                ring(
                    m,
                    [[(r * k * x, r * k * y, r * 1.45) for x, y in ellipse(1, 1, 28)] for k in (2.3, 1.9, 1.5, 1.1, 0.7, 0.02)],
                    lambda p: mixed("#000000", "#cdea62", min(0.2, 0.42 * max(0, 1 - p.to_2d().length / (2.3 * r)) ** 1.2)),
                    blend=True,
                    material="lampshine",
                )
    m.lamp(0, -r * 0.9, -0.3 - r * 1.5, "#ffeeb0", strength=0.55, reach=2.2)


def ceiling(m):
    """A pipe over the back wall with the spotlights, and the loudspeakers on brackets in both corners."""
    pipe, y = 2.13, 1.86
    m.tube([(-2.35, y, pipe), (2.35, y, pipe)], 0.028, "#59627a", sides=10)
    for s in (-1, 1):
        with m.at(s * 2.35, y, pipe):
            m.ball(0.036, "#7b859c", sides=12)
        for x in (1.0, 2.2):
            m.tube(bent([(s * x, y, pipe), (s * x, 2.26, pipe), (s * x, 2.26, H + 0.05)], 0.08, 3), 0.018, "#4a5368", sides=8)
        for (x, z, r), turn in zip(LAMPS, (22, 8), strict=True):
            with m.at(s * x, y - 0.03, pipe - 0.01 + (z - 1.76) * 0.35, turn=-s * -turn):
                barn_lamp(m, r)
        with m.at(s * 2.6, 1.78, 1.3, turn=-s * 33):
            loudspeaker(m, 0.6)
        with m.at(s * (W / 2 - 0.002), 1.62, 1.58, turn=-s * 90):  # a plate with four bolts, a joint and an arm
            with m.at(0, -0.012, -0.13):
                m.box(0.2, 0.024, 0.26, "#cfd6e0", bevel=0.007)
            for bx in (-0.075, 0.075):
                for bz in (-0.1, 0.1):
                    with m.at(bx, -0.024, bz):
                        plate(m, 0.012, "#6a7488", 0.006, sides=6)
            with m.at(0, -0.024, 0):
                plate(m, 0.06, "#aeb7c6", 0.02, sides=16)
                with m.at(0, -0.03, 0):
                    m.ball(0.04, "#8a94a8", sides=12)
        m.tube([(s * 3.14, 1.62, 1.58), (s * 2.78, 1.76, 1.58)], 0.024, "#b9c2d0", sides=10)
        for k, x in enumerate((2.56, 2.66)):
            wave = 0.03 if k else -0.02
            m.tube(
                curve(
                    [
                        (s * x, 1.9, 1.32),
                        (s * (x + wave), 1.98, 1.1),
                        (s * (x - wave), 2.1, 0.8),
                        (s * (x + 0.02), 2.14, 0.4),
                        (s * x, 2.15, 0.03),
                    ],
                    18,
                ),
                0.013,
                ("#c8202a", "#8e1620")[k],
                sides=6,
            )


# --- the targets ---


def around_frame(offset, y, z_low=0.0):
    """The line of the frame from its left foot over the top to its right one, so far outside of its inside."""
    half = curve([(x, 0, z) for x, z in INNER], 30)
    line = [(-x, z) for x, _, z in half] + [(x, z) for x, _, z in reversed(half)]
    points = []
    for i, (x, z) in enumerate(line):
        (ax, az), (bx, bz) = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        long = math.hypot(bx - ax, bz - az)
        points.append((x - (bz - az) / long * offset, y, max(z_low, z + (bx - ax) / long * offset) if 0 < i < len(line) - 1 else 0.0))
    return points


def frame(m):
    """It swells outward: dark red inside, then orange, with a thick yellow edge and small bulbs on its shoulders."""
    for (a, y1), (b, y2), color in (
        ((0, 0.22), (0.025, -0.02), "#5e070c"),
        ((0.025, -0.02), (0.05, -0.1), "#7d0f10"),
        ((0.05, -0.1), (0.1, -0.165), "#a83c08"),
        ((0.1, -0.165), (0.155, -0.19), "#c04c10"),
        ((0.21, -0.17), (0.225, 0.0), "#8c6a14"),
    ):
        m.sheet([around_frame(a, y1), around_frame(b, y2)], color)
    # What one sees from above between its upper edge and the city.
    m.sheet(
        [[(x, -0.012, z or low) for x, low in ((-0.9, 1.27), (-0.7, 1.335), (0.7, 1.335), (0.9, 1.27))] for z in (None, 1.45)], "#6a0b0e"
    )
    m.tube(around_frame(0.185, -0.185), 0.042, "#ffe03c", sides=10)
    m.tube(around_frame(0.17, -0.226), 0.009, "#fff6a8", sides=5)
    m.tube(around_frame(0.205, -0.218), 0.007, "#d9a41c", sides=5)
    for s in (-1, 1):
        with m.at(s * 1.3, -0.1):
            m.box(0.25, 0.24, 0.07, shades("#7d79b4", "#565290"), bevel=0.012)
        for k in range(4):
            x, y, z = around_frame(0.21, -0.19)[23 + 3 * k]
            with m.at(-s * x, y, z + 0.008):
                m.ball(0.034, "#fff9e8", sides=10, material="glow")
                with m.at(z=-0.03):
                    m.cyl(0.022, 0.018, "#8c6a14", sides=6)


SLATE = ("#3c5058", "#2c3a4c", "#38344e")
LIT, PALE = "#b9b84e", "#7e8440"


def lit_windows(m, places, w, h, is_arched=False, seed=0):
    """In a wall facing -Y, each with a frame, a bar and a sill. Some are brighter than others."""
    for k, (x, z) in enumerate(places):
        color = mixed(LIT, PALE, ((k * 7 + seed) * 0.37) % 1)
        top = (
            [(w / 2 * math.cos(a), h - w / 2 + w / 2 * math.sin(a)) for a in (math.pi * i / 8 for i in range(9))]
            if is_arched
            else [(w / 2, h), (-w / 2, h)]
        )
        outline = [(-w / 2, 0), (w / 2, 0), *top]
        with m.at(x, 0, z):
            patch(m, [(px * 1.28, pz * 1.1 - 0.05 * h) for px, pz in outline], "#1b2430", 0.0, 0.008)
            patch(m, outline, color, -0.008, 0.002, material="glow")
            with m.at(0, -0.011):
                m.box(0.007, 0.006, h, "#1b2430")
            with m.at(0, -0.011, h * 0.48):
                m.box(w, 0.006, 0.007, "#1b2430")
            with m.at(0, -0.014, -0.014):
                m.box(w * 1.4, 0.028, 0.013, "#4a5a66")


def block(m, x, w, near, far, top, wall, roof, foot=-0.42):
    """A house whose flat roof has an edge all around, from so near behind the wall to so far."""
    with m.at(x, (near + far) / 2, foot):
        m.box(w, far - near, top - foot - 0.03, wall)
        with m.at(z=top - foot - 0.08):
            m.box(w + 0.03, far - near + 0.03, 0.022, mixed(roof, "#101820", 0.35))
        with m.at(z=top - foot - 0.03):
            m.box(w - 0.04, far - near - 0.04, 0.006, mixed(roof, "#182028", 0.22))
        for s in (-1, 1):
            with m.at(s * (w / 2 - 0.004), 0, top - foot - 0.045):
                m.box(0.034, far - near + 0.05, 0.05, roof, bevel=0.005)
            with m.at(0, s * ((far - near) / 2 - 0.004), top - foot - 0.045):
                m.box(w + 0.05, 0.034, 0.05, mixed(roof, "#9ab8b8", 0.14), bevel=0.005)


def city(m):
    """Roofs in several rows, seen a little from above, before a wall with towers far away. The game's targets rise between them."""
    deep, wide, low, high, back = 1.42, 1.34, -0.45, 1.36, 0.92

    def sky(p):
        glow = math.exp(-((p.x / 0.95) ** 2) - ((p.z - 0.42) / 0.42) ** 2)
        return mixed("#0e2c30", "#3a8484", glow)

    def ceiling(y):
        """It falls toward the back, so that the box stays behind the wall as seen from above. The build leaves out flatter ones."""
        return high - (high - back) * (y - 0.12) / (deep - 0.12)

    grid = [[(-wide + 2 * wide * i / 20, deep, low + (back - low) * k / 14) for i in range(21)] for k in range(15)]
    m.sheet(grid, sky, material="glow", blend=True)
    for s in (-1, 1):
        ys = [0.12 + (deep - 0.12) * k / 5 for k in range(6)]
        rows = [[(s * wide, y, z or ceiling(y)) for y in ys][::-s] for z in (low, 0.4, None)]
        m.sheet(rows, lambda p: mixed("#071c20", "#123c40", (p.y - D / 2) / 1.4), material="glow", blend=True)
    m.sheet([[(-wide, 0.12, low), (wide, 0.12, low)], [(-wide, deep, low), (wide, deep, low)]], "#0c1418")
    m.sheet([[(-wide, deep, back), (wide, deep, back)], [(-wide, 0.12, high), (wide, 0.12, high)]], "#0d282c", material="glow")
    # What the box looks like from outside.
    a, b = wide + 0.05, deep + 0.05
    for s in (-1, 1):
        m.sheet(
            [[(s * a, y, z) for y, z in row][::s] for row in (((0.12, low - 0.03), (b, low - 0.03)), ((0.12, 1.5), (b, back + 0.02)))],
            TRIM_DARK,
        )
    m.sheet([[(a, b, z), (-a, b, z)] for z in (low - 0.03, back + 0.02)], TRIM_DARK)
    m.sheet([[(-a, 0.12, 1.5), (a, 0.12, 1.5)], [(-a, b, back + 0.02), (a, b, back + 0.02)]], TRIM)

    # Towers far away, flat against the sky and one before the other.
    towers = (
        (-1.0, 0.36, 0.56, 0),
        (-0.62, 0.2, 0.62, 1),
        (-0.68, 0.32, 0.45, 2),
        (-0.36, 0.26, 0.4, 0),
        (-0.08, 0.24, 0.68, 1),
        (0.16, 0.3, 0.32, 2),
        (0.36, 0.16, 0.44, 0),
        (0.5, 0.07, 0.7, 1),
        (0.62, 0.3, 0.5, 2),
        (0.66, 0.18, 0.62, 1),
        (0.98, 0.38, 0.72, 0),
        (-0.42, 0.1, 0.52, 1),
    )
    for k, (x, w, top, tone) in enumerate(towers):
        with m.at(x, deep - 0.05 - 0.018 * (k % 5), low):
            color = ("#2c2444", "#3a2c54", "#221e38")[tone]
            m.box(w, 0.03, top - low, color)
            if k % 3 == 1:
                with m.at(z=top - low):
                    m.box(w * 0.55, 0.03, 0.05, color)
            for i in range(max(1, round(w / 0.075)) if w > 0.12 else 0):
                for j in range(5):
                    if (i * 5 + j * 3 + k) % 4 > 0:
                        with m.at((i + 0.5) * w / round(w / 0.075) - w / 2, -0.017, top - low - 0.06 - 0.07 * j):
                            m.box(0.022, 0.004, 0.032, mixed("#a9a24a", "#55512e", ((i * 3 + j * 7 + k) % 5) / 5), material="glow")
    # A long low house at each side behind, two in the middle, one at each side before those, and a long one in front.
    for s in (-1, 1):
        block(m, s * 0.95, 0.62, 0.98, 1.16, 0.44, "#2a3644", "#4a5c66")
    block(m, -0.31, 0.56, 0.6, 0.88, 0.44, "#2c2c46", "#5a5870")
    block(m, 0.3, 0.6, 0.6, 0.88, 0.44, "#22333e", "#4c6c78")
    with m.at(0, 0.6):
        lit_windows(m, [(x, 0.18) for x in (-0.47, -0.31, -0.15, 0.12, 0.3, 0.48)], 0.09, 0.13, seed=3)
    block(m, -0.86, 0.56, 0.38, 0.6, 0.62, SLATE[0], "#52707a")
    block(m, 0.86, 0.56, 0.38, 0.6, 0.62, SLATE[2], "#5c5c7c")
    with m.at(0, 0.38):
        lit_windows(m, [(x, z) for z in (0.36, 0.08) for x in (-0.99, -0.76)], 0.11, 0.16, seed=1)
        lit_windows(m, [(x, z) for z in (0.36, 0.08) for x in (0.75, 0.97)], 0.1, 0.17, is_arched=True, seed=2)
    block(m, 0, 1.08, 0.17, 0.42, 0.43, "#24343c", "#5c7c7e")
    with m.at(0, 0.17):
        lit_windows(m, [(-0.42 + 0.21 * k, 0.17) for k in range(5)], 0.11, 0.16, is_arched=True, seed=5)

    # What stands on the roofs: a water tank, boards, chimneys, aerials, vents and a dish.
    with m.at(-1.02, 0.46, 0.6):
        for a in range(4):
            x, y = 0.045 * math.cos(math.tau * (a + 0.5) / 4), 0.045 * math.sin(math.tau * (a + 0.5) / 4)
            m.tube([(x * 1.2, y * 1.2, 0), (x, y, 0.06)], 0.006, "#1e2830", sides=4)
        with m.at(z=0.055):
            m.lathe(
                [
                    (0.066, 0),
                    (0.07, 0.005),
                    (0.07, 0.03),
                    (0.073, 0.032),
                    (0.07, 0.036),
                    (0.07, 0.07),
                    (0.073, 0.072),
                    (0.07, 0.076),
                    (0.07, 0.11),
                    (0.08, 0.112),
                    (0, 0.16),
                ],
                lambda face: "#2c3f5c" if face.normal.z > 0.3 else "#4a5e78",
                sides=14,
            )
    with m.at(0.99, 0.47, 0.6, turn=-6):  # a poster: a penguin's snowball on its way
        for x in (-0.1, 0.1):
            with m.at(x, 0.01):
                m.box(0.014, 0.014, 0.08, "#1c2230")
        with m.at(0, 0, 0.06):
            m.box(0.32, 0.018, 0.18, "#20262f")
            patch(m, [(-0.148, 0.012), (0.148, 0.012), (0.148, 0.168), (-0.148, 0.168)], "#3c7f92", -0.009, 0.002, material="glow")
            patch(
                m,
                [(-0.148, 0.012), (0.148, 0.012), (0.148, 0.05), (0.02, 0.066), (-0.148, 0.04)],
                "#a8c4cc",
                -0.011,
                0.001,
                material="glow",
            )
            patch(
                m,
                [(0.07 + 0.034 * math.cos(math.tau * k / 10), 0.105 + 0.034 * math.sin(math.tau * k / 10)) for k in range(10)],
                "#e4ecec",
                -0.011,
                0.001,
                material="glow",
            )
            for k in range(3):
                patch(
                    m,
                    [
                        (-0.1 + 0.02 * k, 0.085 + 0.022 * k),
                        (0.02 + 0.006 * k, 0.09 + 0.014 * k),
                        (0.02 + 0.006 * k, 0.096 + 0.014 * k),
                        (-0.1 + 0.02 * k, 0.091 + 0.022 * k),
                    ],
                    "#d8a63c",
                    -0.011,
                    0.001,
                    material="glow",
                )
    with m.at(0.42, 0.8, 0.42):  # a shed with a slanting roof
        m.loft([[(x, y, z) for x, y in ((-0.05, -0.05), (0.05, -0.05), (0.05, 0.05), (-0.05, 0.05))] for z in (0, 0.07)], "#22344a")
        with m.at(0, 0, 0.075, tilt=14):
            m.box(0.13, 0.14, 0.012, "#34506e")
    for x, y, z, w, dd, h, color in (
        (-0.14, 0.72, 0.415, 0.12, 0.08, 0.03, "#3f4252"),
        (0.27, 0.3, 0.405, 0.18, 0.09, 0.03, "#4a666a"),
        (-0.84, 0.5, 0.595, 0.1, 0.07, 0.03, "#34484e"),
        (0.8, 0.54, 0.595, 0.07, 0.07, 0.05, "#40405c"),
    ):
        with m.at(x, y, z):
            m.box(w, dd, h, color, bevel=0.004)
            with m.at(z=h):
                m.box(w * 1.1, dd * 1.1, 0.007, mixed(color, "#c0d0d0", 0.2))
    with m.at(-0.29, 0.31, 0.405):  # a vent with a fan
        m.box(0.1, 0.07, 0.1, "#6c7c7c", bevel=0.005)
        with m.at(0, -0.036, 0.05):
            plate(m, 0.036, "#1a2226", 0.003, sides=14)
            for k in range(3):
                with m.at(0, -0.004, -0.018 + 0.018 * k):
                    m.box(0.06, 0.003, 0.004, "#8a9a9a")
    with m.at(0.1, 0.33, 0.405):  # a dish
        m.tube([(0, 0, 0), (0, 0, 0.05), (0.015, -0.01, 0.075)], 0.007, "#1e2830", sides=5)
        with m.at(0.02, -0.02, 0.095, tilt=55, turn=25):
            m.lathe([(0, 0), (0.03, 0.006), (0.052, 0.022), (0.056, 0.022), (0.03, 0.012), (0, 0.007)], "#8ea4a6", sides=14)
            m.tube([(0, 0, 0.008), (0, 0, 0.045)], 0.004, "#d2dada", sides=4)
    with m.at(0.2, 0.72, 0.415):  # a chimney with a cap
        m.lathe([(0.022, 0), (0.022, 0.05), (0.032, 0.052), (0.032, 0.062), (0, 0.075)], "#3c545e", sides=10)
    with m.at(-0.09, 0.28, 0.405):
        m.lathe([(0.014, 0), (0.014, 0.035), (0.006, 0.04), (0.005, 0.12), (0, 0.12)], "#20303a", sides=8)
    for x, y, z, tall in ((-0.54, 0.78, 0.415, 0.2), (1.1, 0.56, 0.6, 0.2), (-0.9, 0.56, 0.6, 0.18)):  # aerials
        with m.at(x, y, z):
            m.tube([(0, 0, 0), (0, 0, tall)], 0.0045, "#6a7c88", sides=4)
            for k in range(3):
                with m.at(0, 0, tall - 0.02 - 0.032 * k):
                    m.box(0.075 - 0.014 * k, 0.005, 0.005, "#6a7c88")
    # A street lamp glows down between the houses.
    for x, y in ((-0.6, 0.27), (0.6, 0.27)):
        m.tube([(x, y, -0.42), (x, y, 0.12), (x, y - 0.03, 0.15)], 0.007, "#141c22", sides=5)
        with m.at(x, y - 0.035, 0.14):
            m.ball(0.018, "#ffe9a0", sides=8, material="glow")


def words(m, plates, high, ink):
    """Each word on a paper of its own, a little crooked, facing -Y: (word, x, z, how wide, how far it leans)."""
    for k, (word, x, z, w, lean) in enumerate(plates):
        with m.at(x, -0.002 * k, z, lean=lean):
            h = high * 1.62
            for grow, color, y in ((0.008, "#f2c230", 0.0), (0, "#fff48c", -0.002)):
                a, b = w / 2 + grow, h / 2 + grow
                patch(m, [(-a, -b * 0.92), (a, -b * 1.05), (a * 0.98, b), (-a * 1.02, b * 0.94)], color, y, 0.004)
            with m.at(0, -0.006):
                m.text(word, high, ink, depth=0.008, bold=0.03, width=w * 0.86)


def counter(m):
    """Before the city: of steel with a white front that leans back, and a dark display for each side, on which the game writes."""
    profile = [(0.12, 0.476), (-0.2, 0.476), (-0.245, 0.468), (-0.27, 0.44), (-0.395, 0.125), (-0.4, 0.1), (0.12, 0.1)]
    ends = ((-1.165, 0.9), (-1.15, 0.965), (-1.12, 0.99), (-1.08, 1), (1.08, 1), (1.12, 0.99), (1.15, 0.965), (1.165, 0.9))
    rows = [[(x, y * k if y < 0 else y, 0.1 + (z - 0.1) * (1 - (1 - k) * 0.35)) for y, z in profile] for x, k in ends]
    m.loft(rows, lambda face: "#b4b2ba" if face.normal.z > 0.6 else "#93909a" if face.normal.z > 0.1 else "#77747e")
    with m.at(0, -0.17, 0.05):
        m.box(2.36, 0.52, 0.055, shades("#8f8bc8", "#625ea4"), bevel=0.012)
    for s, color in ((-1, "#b8261e"), (1, "#1f6cf0")):  # red's half and blue's
        with m.at(s * 0.59, -0.17):
            m.box(1.18, 0.55, 0.05, color)
    middle = (-0.3325, 0.2825)
    with m.at(0, middle[0], middle[1], tilt=-SLOPE):
        for y, by, color in ((-0.006, 0.0, "#cfc4d4"), (-0.01, 0.012, "#fdf2fd")):
            patch(
                m,
                [(-0.72 + by, -0.158 + by), (0.72 - by, -0.158 + by), (0.655 - by, 0.158 - by), (-0.655 + by, 0.158 - by)],
                color,
                y + 0.006,
                0.006,
            )
        with m.at(0, -0.013):
            words(
                m, (("KNOCK", -0.37, 0.008, 0.42, -3), ("THEM", 0.025, -0.006, 0.34, 2), ("DOWN!", 0.4, 0.014, 0.4, -2)), 0.092, "#5a2490"
            )
        for s, color, light in ((-1, "#a81420", "#e04a4a"), (1, "#1e58a8", "#5a9ae8")):
            with m.at(s * 0.93, 0.0, -0.125):
                m.box(0.36, 0.03, 0.25, shades(light, color), bevel=0.008)
                with m.at(0, -0.013, 0.025):
                    m.box(0.305, 0.008, 0.2, "#1c1c22")
        for x in (-0.74, 0.735):
            for z in (-0.13, 0.13):
                with m.at(x, -0.0, z):
                    plate(m, 0.01, "#c8c6d0", 0.008, sides=6)


def fence(m):
    """What is sunk before the counter, with a thick pale railing around it on a dark frame."""
    outer = ((-1.17, 0.85), (1.17, 0.85), (0.8, 1.755), (-0.8, 1.755))
    down = -0.3
    ring(m, [[(*p, 0.0) for p in outer], [(*p, 0.022) for p in outer]], "#3a3c50")
    ring(m, [[(*p, 0.022) for p in outer], [(*p, 0.022) for p in PIT]], "#575a72")
    inset = [(x * 1.02, y + (-0.022 if y < 1.2 else 0.02)) for x, y in PIT]
    ring(m, [[(x * 1.02, y - 0.014, 0.0232) for x, y in inset], [(*p, 0.0232) for p in inset]], "#8486a2")
    ring(m, [[(*p, 0.022) for p in PIT], [(*p, down) for p in PIT]], lambda p: mixed("#23242f", "#565870", 1 + p.z / 0.3), blend=True)
    m.sheet([[(PIT[i][0], PIT[i][1], down) for i in pair] for pair in ((0, 1), (3, 2))], "#4a4d61")
    for k in range(1, 7):  # ribs across its floor
        t = k / 7
        wide, y = 1.0 - 0.34 * t, 0.98 + 0.74 * t
        with m.at(0, y, down):
            m.box(2 * wide - 0.03, 0.016, 0.012, "#6a6d84")
    luck = Random(3)
    for _ in range(11):  # snowballs that fell short
        y = luck.uniform(1.2, 1.68)
        with m.at(luck.uniform(-0.75, 0.75), y, down + 0.02):
            m.ball(luck.uniform(0.022, 0.034), "#eef4fc", scale=(1, 1, 0.75), sides=8)
    line = [(-0.72, 1.765), (-1.085, 0.915), (1.085, 0.915), (0.72, 1.765)]
    top = 0.255
    swept(
        m,
        line,
        [(-0.05, top - 0.028), (-0.05, top + 0.02), (-0.036, top + 0.034), (0.036, top + 0.034), (0.05, top + 0.02), (0.05, top - 0.028)],
        lambda face: "#e9e2ea" if face.normal.z > 0.6 else "#c3bac8" if face.normal.z > -0.3 else "#77728a",
    )
    posts = [(-1.085 + 2.17 * k / 7, 0.915) for k in range(8)]
    posts += [(s * (1.085 - 0.365 * t), 0.915 + 0.85 * t) for s in (-1, 1) for t in (0.34, 0.68)]
    for x, y in posts:
        with m.at(x, y, 0.02):
            m.lathe([(0.034, 0), (0.034, 0.01), (0.022, 0.016)], "#8a8ca2", sides=10, open_ends=(True, True))
            m.cyl(0.021, top - 0.04, "#dcdfe8", sides=10, smooth=True)


def countdown(m):
    """The big sign over the frame, with a glowing pink edge. It hangs from the pipe, and the game writes the time on it."""
    corners = [(-0.7, -0.27), (0.7, -0.27), (0.83, 0.29), (-0.83, 0.29)]
    m.slab([(x * 1.02, z * 1.04) for x, z in corners], 0.07, "#2a1a34", back_face=True)
    patch(m, corners, "#202024", 0.0, 0.004)
    for k in range(9):
        z = -0.22 + 0.055 * k
        half = 0.7 + 0.13 * (z + 0.27) / 0.56 - 0.04
        with m.at(0, -0.005, z):
            m.box(2 * half, 0.003, 0.012, "#2c2c32")
    closed = [
        ((corners[0][0] + corners[1][0]) / 2, 0, corners[0][1]),
        *((x, 0, z) for x, z in corners[1:]),
        (corners[0][0], 0, corners[0][1]),
        ((corners[0][0] + corners[1][0]) / 2, 0, corners[0][1]),
    ]
    line = bent(closed, 0.075, 5)
    for r, y, color in ((0.044, 0.0, "#a51cc4"), (0.034, -0.02, "#ee3cf2"), (0.013, -0.048, "#ffc4ff")):
        m.tube([(x, y - 0.004, z) for x, _, z in line], r, color, sides=8, material="glow")
    for s in (-1, 1):
        m.tube([(s * 0.62, 0.03, 0.29), (s * 0.62, 0.03, 0.4), (s * 0.62, 0.03, 0.52)], 0.016, "#b8a4c4", sides=8)
        with m.at(s * 0.62, 0.03, 0.31):
            m.cyl(0.03, 0.03, "#7a6a88", sides=10)


def targets(m):
    with m.at(0, D / 2):
        city(m)
        frame(m)
        counter(m)
    fence(m)
    with m.at(0, D / 2 - 0.27, 1.735):
        countdown(m)


# --- the machines ---


def stool(m, color, x=0.0, y=0.0):
    """Round and padded, on four wooden legs with rungs between them."""
    with m.at(x, y):
        for a in (45, 135, 225, 315):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            m.tube([(0.135 * c, 0.135 * s, 0), (0.075 * c, 0.075 * s, f.SEAT - 0.03)], 0.0155, "#d2aa6a", sides=6)
        for k, high in enumerate((0.05, 0.07, 0.05, 0.07)):
            a, b = math.radians(45 + 90 * k), math.radians(135 + 90 * k)
            r = 0.135 - 0.06 * high / 0.11
            m.tube([(r * math.cos(a), r * math.sin(a), high), (r * math.cos(b), r * math.sin(b), high)], 0.009, "#b88a4c", sides=5)
        with m.at(z=f.SEAT - 0.034):
            m.cyl(0.1, 0.014, "#a87c44", sides=16)
        with m.at(z=f.SEAT - 0.024):
            dark, light = mixed(color, "#101010", 0.35), mixed(color, "#ffffff", 0.22)
            tones = lambda face: light if face.normal.z > 0.93 else color if face.normal.z > 0.2 else dark  # noqa: E731
            m.lathe([(0.115, 0), (0.132, 0.008), (0.135, 0.018), (0.122, 0.034), (0.08, 0.043), (0, 0.045)], tones, sides=20)
            hoop(m, [(0.1335, 0.006), (0.1385, 0.011), (0.1335, 0.016)], dark, sides=20)


def sides(m, half, outline, color, edge, thick=0.045, patches=(), inside=""):
    """The two boards at a machine's sides: an outline as (y, z), from its lower front corner over its top, with what is painted on them."""
    for s in (-1, 1):
        x = s * half
        shape = [(s * y, z) for y, z in outline][::s]
        paint = [([(s * y, z) for y, z in shape_][::s], shade) for shape_, shade in patches]
        m.painted(shape, paint, color, lambda u, v, x=x, s=s: (x, s * u, v), step=0.12)
        m.sheet([[(x - s * t * thick, y, z) for y, z in [*outline, outline[0]]][::-s] for t in (1, 0)], edge)
        m.painted([(-u, v) for u, v in shape][::-1], (), inside or color, lambda u, v, x=x, s=s: (x - s * thick, -s * u, v), step=0.2)


def across(m, half, a, b, color, **kw):
    """A flat board between a machine's sides, from its lower edge (y, z) to its upper one."""
    m.sheet([[(-half, *a), (half, *a)], [(-half, *b), (half, *b)]], color, **kw)


def leaning(a, b):
    """At the middle between two points (y, z) of a machine's front, and how far that leans back."""
    return {"y": (a[0] + b[0]) / 2, "z": (a[1] + b[1]) / 2, "tilt": -math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))}


def stick(m, x, y, color, base="#d4d8e0"):
    """A joystick on a board that faces up."""
    with m.at(x, y):
        m.lathe([(0.042, 0), (0.04, 0.008), (0.026, 0.014), (0.02, 0.02), (0, 0.021)], base, sides=14)
        m.cyl(0.0085, 0.075, "#a8aeba", sides=8)
        with m.at(z=0.088):
            m.ball(0.031, color, sides=12)


def button(m, x, y, color, r=0.018):
    with m.at(x, y):
        m.lathe(
            [(r * 1.35, 0), (r * 1.3, 0.006), (r, 0.007), (r * 0.95, 0.016), (r * 0.6, 0.02), (0, 0.021)],
            lambda face: color if face.calc_center_median().z > 0.007 else "#30343e",
            sides=12,
        )


def coin_door(m, w, h, color, slots=2):
    """In a front that faces -Y: a panel with an edge, coin slots that glow a little, and where coins come back."""
    dark, light = mixed(color, "#0c0c14", 0.4), mixed(color, "#ffffff", 0.14)
    with m.at(0, -0.006, 0):
        m.box(w, 0.012, h, dark, bevel=0.005)
        with m.at(0, -0.004, 0.012):
            m.box(w - 0.024, 0.012, h - 0.024, light, bevel=0.005)
    for k in range(slots):
        with m.at((k - (slots - 1) / 2) * 0.075, -0.018, h * 0.6):
            m.box(0.036, 0.008, 0.05, "#1c1e26", bevel=0.003)
            with m.at(0, -0.005, 0.014):
                m.box(0.006, 0.003, 0.024, "#ffb25a", material="glow")
    with m.at(0, -0.018, h * 0.2):
        m.box(0.07, 0.008, 0.034, "#1c1e26", bevel=0.003)


def speaker_holes(m, w, count, color="#10131a"):
    """A row of holes on what faces -Y."""
    for k in range(count):
        for j in range(2):
            with m.at((k - (count - 1) / 2) * w / count + (0.006 if j else 0), 0, 0.013 * j):
                plate(m, 0.0048, color, 0.002, sides=6)


def lit_screen(m, w, h, frame_color, light, name="", dark="#11151c"):
    """Set into a thick frame, facing -Y with its middle on the origin. The game draws what moves on it."""
    for z in (-1, 1):
        with m.at(0, -0.006, z * (h / 2 + 0.016) - 0.016):
            m.box(w + 0.064, 0.03, 0.032, frame_color, bevel=0.007)
    for x in (-1, 1):
        with m.at(x * (w / 2 + 0.016), -0.006, -h / 2):
            m.box(0.032, 0.03, h, frame_color, bevel=0.007)
    patch(
        m,
        [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)],
        light if name else dark,
        0.004,
        0.002,
        material="glow" if name else "body",
    )
    if name:
        with m.at(0, -0.003):
            m.moving(name, w)
        m.lamp(0, -0.12, 0, light, strength=0.6, reach=0.6)


def side_button(m, half, y, z, color, rim):
    for s in (-1, 1):
        with m.at(s * half, y, z, lean=s * 90):
            m.lathe(
                [(0.042, 0), (0.04, 0.012), (0.03, 0.014), (0.028, 0.024), (0, 0.028)],
                lambda face: color if face.calc_center_median().to_2d().length < 0.029 else rim,
                sides=16,
            )


HALF = 0.29
"""How far the sides of a machine are from its middle."""


def red_machine(m):
    """Tall and curved like a high-backed chair. It is out of order: its screen is dark, and its plug lies on the floor."""
    red, dark, light = "#93262f", "#5c181e", "#b03640"
    front = curve(
        [
            (-0.55, 0, 0.36),
            (-0.53, 0, 0.46),
            (-0.4, 0, 0.6),
            (-0.325, 0, 0.78),
            (-0.35, 0, 0.96),
            (-0.43, 0, 1.12),
            (-0.455, 0, 1.24),
            (-0.4, 0, 1.31),
        ],
        26,
    )
    top = curve([(-0.4, 0, 1.31), (-0.2, 0, 1.3), (-0.02, 0, 1.22)], 7)[1:]
    outline = [(-0.02, 0.0), *[(y, z) for y, _, z in reversed(top)], *[(y, z) for y, _, z in reversed(front)], (-0.55, 0.0)]
    outline = outline[::-1]
    shine = [(y, z) for y, _, z in front] + [(y + 0.05, z) for y, _, z in reversed(front)]
    sides(m, HALF, outline, dark, light, 0.05, [(shine[::-1], red)], inside=red)
    inner = HALF - 0.05
    across(m, inner, (-0.5, 0.05), (-0.5, 0.35), "#3e3e4a")
    with m.at(0, -0.5, 0.075):
        coin_door(m, 0.26, 0.22, "#4a4a56")
    for s in (-1, 1):
        with m.at(s * (HALF - 0.025), -0.29):
            m.box(0.056, 0.56, 0.05, "#55565e", bevel=0.008)
    with m.at(0, -0.3):
        m.box(2 * inner, 0.42, 0.05, "#2a2a32")
    across(m, inner, (-0.53, 0.35), (-0.53, 0.4), red)
    across(m, inner, (-0.53, 0.4), (-0.31, 0.5), light)
    with m.at(0, **leaning((-0.53, 0.4), (-0.31, 0.5))), m.at(tilt=90):
        stick(m, -0.09, 0.0, "#eef0f4")
        for x, y in ((0.04, 0.03), (0.12, 0.03), (0.08, -0.035)):
            button(m, x, y, "#a4a2b4")
    a, b = (-0.3, 0.52), (-0.2, 0.93)
    across(m, inner, (-0.31, 0.5), a, dark)
    across(m, inner, a, b, "#24242c")
    with m.at(0, **leaning(a, b)):
        lit_screen(m, 0.37, 0.33, "#8d919c", "")
        glint = [(0.03, -0.165), (0.12, -0.165), (0.14, -0.05), (0.1, 0.06), (0.02, 0.11), (-0.08, 0.13), (0.0, 0.0)]
        patch(m, glint, "#2c313a", 0.0015, 0.001)
    across(m, inner, b, (-0.4, 0.98), "#1e1e26")
    across(m, inner, (-0.4, 0.98), (-0.44, 1.2), "#43434f")
    with m.at(0, **leaning((-0.4, 0.98), (-0.44, 1.2))):
        with m.at(0, -0.002):
            m.text("SNOW INVADERS", 0.062, "#a7a5b2", depth=0.006, width=0.4)
        patch(m, [(-0.21, -0.075), (0.21, -0.075), (0.21, -0.07), (-0.21, -0.07)], "#6a6a78", 0.0, 0.002)
        patch(m, [(-0.21, 0.07), (0.21, 0.07), (0.21, 0.075), (-0.21, 0.075)], "#6a6a78", 0.0, 0.002)
    across(m, inner, (-0.44, 1.2), (-0.04, 1.17), red)
    for k in range(3):
        with m.at(0, -0.14 - 0.05 * k, 1.178 + 0.003 * k):
            m.box(0.2, 0.014, 0.006, "#3a1014")
    side_button(m, HALF, -0.44, 0.3, "#8b8a98", "#5b5a66")
    m.sheet([[(HALF, -0.02, z), (-HALF, -0.02, z)] for z in (0, 1.2)], dark)
    # Its cord, and the plug with two pins.
    m.tube(
        curve(
            [(0.25, -0.1, 0.04), (0.36, -0.16, 0.014), (0.47, -0.26, 0.013), (0.4, -0.36, 0.013), (0.5, -0.45, 0.013), (0.45, -0.55, 0.02)],
            26,
        ),
        0.012,
        "#c01c26",
        sides=6,
    )
    with m.at(0.445, -0.56, 0.024, turn=-24, tilt=90):
        m.lathe(
            [(0.013, 0), (0.017, 0.012), (0.026, 0.03), (0.028, 0.055), (0, 0.056)],
            lambda face: "#8d92b0" if face.normal.y > -0.2 else "#5f6484",
            sides=12,
        )
        for x in (-0.012, 0.012):
            with m.at(x, 0, 0.055):
                m.box(0.006, 0.012, 0.03, "#dfe3ea")


def hooded_machine(m):
    """Blue, with a hood that stands out over the screen, and orange below, as if that were climbing up its sides."""
    blue, dark, light, orange, orange_dark = "#1f5a92", "#184468", "#2f86d2", "#c98320", "#a0621a"
    outline = [(-0.02, 0), (-0.02, 1.22), (-0.29, 1.1), (-0.32, 0.92), (-0.34, 0.56), (-0.55, 0.42), (-0.56, 0.32), (-0.56, 0)][::-1]
    steps = [
        (-0.56, 0.24),
        (-0.52, 0.24),
        (-0.52, 0.29),
        (-0.46, 0.29),
        (-0.46, 0.35),
        (-0.4, 0.35),
        (-0.4, 0.27),
        (-0.34, 0.27),
        (-0.34, 0.33),
        (-0.27, 0.33),
    ]
    steps += [(-0.27, 0.22), (-0.2, 0.22), (-0.2, 0.28), (-0.13, 0.28), (-0.13, 0.17), (-0.06, 0.17), (-0.06, 0.21), (-0.02, 0.21)]
    paint = [([(-0.02, 0), *steps[::-1], (-0.56, 0)][::-1], orange_dark)]
    paint += [([(a, 0.06), (a + 0.09, 0.06), (a + 0.09, 0.17), (a, 0.17)], "#8a5214") for a in (-0.42, -0.2)]
    paint += [
        ([(y, z), (y + 0.1, z), (y + 0.1, z + 0.05), (y, z + 0.05)], "#23689f")
        for y, z in ((-0.44, 0.38), (-0.2, 0.5), (-0.3, 0.66), (-0.14, 0.76))
    ]
    for y, z, r in ((-0.27, 0.72, 0.034), (-0.29, 0.56, 0.03), (-0.13, 0.62, 0.026)):  # painted nuts
        paint.append(([(y + r * math.cos(math.tau * k / 6), z + r * 1.2 * math.sin(math.tau * k / 6)) for k in range(6)], "#aab4c0"))
        paint.append(([(y + r * 0.4 * math.cos(math.tau * k / 6), z + r * 0.48 * math.sin(math.tau * k / 6)) for k in range(6)], dark))
    sides(m, HALF, outline, blue, light, 0.045, paint, inside="#2878bc")
    inner = HALF - 0.045
    across(m, inner, (-0.53, 0.0), (-0.53, 0.32), orange)
    for a, b, c in ((-0.245, 0.27, 0.32), (0.13, 0.25, 0.32), (-0.05, 0.29, 0.32)):  # the edge of its paint
        patch(m, [(a, b), (a + 0.115, b), (a + 0.115, c), (a, c)], blue, -0.53, 0.004)
    with m.at(0, -0.53, 0.03):
        coin_door(m, 0.3, 0.21, "#d8962e")
    across(m, inner, (-0.545, 0.32), (-0.55, 0.39), light)
    across(m, inner, (-0.55, 0.39), (-0.34, 0.5), "#3a92de")
    with m.at(0, **leaning((-0.55, 0.39), (-0.34, 0.5))), m.at(tilt=90):
        stick(m, -0.09, 0.0, "#e8241c")
        for x, y in ((0.05, 0.02), (0.13, 0.02), (0.09, -0.045)):
            button(m, x, y, "#d8dce6")
    a, b = (-0.33, 0.52), (-0.24, 0.9)
    across(m, inner, (-0.34, 0.5), a, dark)
    across(m, inner, a, b, dark)
    with m.at(0, **leaning(a, b)):
        lit_screen(m, 0.38, 0.31, "#b8c4d0", "#f0dca8", "gearsGame")
    # The hood: two thick boards at its sides, a dark top that slants, and the name in front, with a light under it.
    hood = [(-0.05, 1.27), (-0.03, 1.18), (-0.3, 0.97), (-0.5, 0.96), (-0.555, 1.12)]
    for s in (-1, 1):
        x = s * (HALF + 0.035)
        with m.at(x):
            rows = [[(k, y, z) for y, z in hood[::-1]] for k in (-0.03, 0.03)]
            m.loft(rows, lambda face: light if face.normal.z > 0.3 or face.normal.y < -0.6 else blue)
        side_button(m, HALF + 0.064, -0.36, 1.06, "#a81c1c", "#c8ccd6")
        with m.at(s * (HALF + 0.0655), -0.2, 1.11, turn=s * 90), m.at(lean=-9 * s):
            m.text("NUTS", 0.052, "#ffb43a", depth=0.004, width=0.2)
            with m.at(0, 0, -0.065):
                m.text("& GEARS", 0.045, "#ffd45a", depth=0.004, width=0.24)
    across(m, HALF + 0.01, (-0.53, 1.1), (-0.06, 1.245), lambda face: dark)
    for k in range(4):
        with m.at(0, -0.17 - 0.06 * k, 1.21 - 0.0185 * k, tilt=17.1):
            m.box(0.3, 0.02, 0.006, "#0f3050")
    across(m, HALF + 0.01, (-0.475, 0.97), (-0.535, 1.1), "#a8d2f2", material="glow")
    m.sheet([[(-HALF, -0.3, 0.98), (HALF, -0.3, 0.98)], [(-HALF, -0.475, 0.97), (HALF, -0.475, 0.97)]], "#123450")
    with m.at(0, **leaning((-0.475, 0.97), (-0.535, 1.1))), m.at(0, -0.002):
        m.text("NUTS & GEARS", 0.07, "#c4761a", depth=0.008, bold=0.04, width=0.5)
    m.lamp(0, -0.44, 0.92, "#bfe4ff", strength=0.5, reach=0.5)
    m.sheet([[(HALF, -0.02, z), (-HALF, -0.02, z)] for z in (0, 1.22)], dark)


def flame_machine(m):
    """Dark blue with thick black edges, flames on its sides, and arrows for buttons."""
    blue, dark, light = "#3f4690", "#2a2f66", "#6a78e0"
    curl = [
        (y, z)
        for y, _, z in curve([(-0.38, 0, 0.9), (-0.31, 0, 0.8), (-0.3, 0, 0.68), (-0.35, 0, 0.56), (-0.46, 0, 0.47), (-0.56, 0, 0.42)], 12)
    ]
    outline = [(-0.02, 0), (-0.02, 1.2), (-0.44, 1.3), (-0.5, 1.02), *curl, (-0.56, 0)][::-1]

    def flame(y, z, w, h, lean):
        half = [(0.5, 0.0), (0.46, 0.2), (0.24, 0.45), (0.3, 0.7), (0.02, 1.0), (-0.12, 0.62), (-0.34, 0.42), (-0.46, 0.18), (-0.3, 0.0)]
        return [(y + w * a + lean * b, z + h * b) for a, b in half]

    paint = []
    for y, z, w, h, lean in ((-0.44, 0.04, 0.2, 0.36, 0.03), (-0.27, 0.04, 0.2, 0.56, 0.02), (-0.12, 0.04, 0.18, 0.42, 0.02)):
        paint += [(flame(y, z, w, h, lean), "#ee7a1c"), (flame(y + 0.005, z, w * 0.62, h * 0.66, lean), "#ffc434")]
    for y, z, w, h in ((-0.24, 0.72, 0.1, 0.24), (-0.12, 0.62, 0.08, 0.2)):
        paint.append((flame(y, z, w, h, 0.0), "#f4a028"))
    sides(m, HALF, outline, blue, "#34343c", 0.05, paint, inside="#a5a2c0")
    inner = HALF - 0.05
    for s in (-1, 1):  # a black edge that stands out
        m.tube(
            [(s * (HALF - 0.024), y, z) for y, z in [(-0.56, 0.0), *curl[::-1], (-0.5, 1.02), (-0.44, 1.3), (-0.02, 1.2)]],
            0.03,
            lambda face: "#6b6b74" if face.normal.z > 0.5 or face.normal.y < -0.7 else "#3a3a42",
            sides=6,
        )
    across(m, inner, (-0.5, 0.0), (-0.5, 0.36), "#5058b0")
    with m.at(0, -0.5, 0.03):
        coin_door(m, 0.27, 0.24, "#64708c", 1)
    for x in (-0.045, 0.045):
        with m.at(x, -0.5, 0.315):
            plate(m, 0.016, "#f0ecf8", 0.01, sides=12)
    with m.at(0, -0.45, 0.375):
        m.box(2 * inner, 0.24, 0.045, shades("#6db8f8", "#3f86cc"), bevel=0.01)
        for k in range(4):  # arrows
            with m.at(0, -0.02, 0.045, turn=90 * k), m.at(0, -0.058):
                points = [(-0.034, 0.02), (0, -0.034), (0.034, 0.02)]
                m.loft([[(x, y, z) for x, y in points] for z in (0, 0.018)], shades("#ff9a2a", "#7a3c08"))
                m.loft([[(x * 1.25, y * 1.25, z) for x, y in points] for z in (0, 0.006)], "#1e2430")
        for x in (-0.16, 0.16):
            button(m, x, -0.03, "#f0f4ff", 0.015)
    a, b = (-0.33, 0.43), (-0.25, 0.94)
    across(m, inner, a, b, dark)
    with m.at(0, y=-0.285, z=0.7, tilt=leaning(a, b)["tilt"]):
        lit_screen(m, 0.36, 0.33, "#262a40", "#bfe4f8", "iceGame")
        with m.at(0, -0.002, -0.212):
            speaker_holes(m, 0.24, 12)
    across(m, inner, b, (-0.44, 1.0), "#1c2048")
    across(m, inner, (-0.44, 1.0), (-0.42, 1.24), light, material="glow")
    with m.at(0, **leaning((-0.44, 1.0), (-0.42, 1.24))):
        for k, letter in enumerate("COLD FEET"):
            if letter != " ":
                with m.at(-0.178 + 0.0445 * k, -0.003, 0.008 * (-1) ** k, lean=(-1) ** k * 5):
                    m.text(letter, 0.1, "#f2fbff", depth=0.01, bold=0.05, width=0.034)
        for k in range(5):  # ice hangs from the letters' row
            x = -0.16 + 0.08 * k
            patch(
                m,
                [(x - 0.012, -0.068), (x + 0.0, -0.068 - 0.018 - 0.008 * (k % 2)), (x + 0.012, -0.068)],
                "#bfeaff",
                -0.001,
                0.003,
                material="glow",
            )
    across(m, inner, (-0.42, 1.24), (-0.02, 1.16), "#353b80")
    side_button(m, HALF, -0.2, 1.08, "#9a5a1c", "#c8b8a0")
    m.sheet([[(HALF, -0.02, z), (-HALF, -0.02, z)] for z in (0, 1.2)], dark)


def pale_machine(m):
    """Pale and heavy, on a dark stepped foot, with a round bulging screen under a long box with its name."""
    pale, mid, dark = "#b4c0d2", "#8d9bb2", "#5e6c84"
    for w, depth, z, h, color in (
        (0.68, 0.6, 0, 0.07, "#3a4450"),
        (0.64, 0.56, 0.07, 0.05, "#55626e"),
        (0.66, 0.58, 0.12, 0.025, "#dfe5ee"),
    ):
        with m.at(0, -0.03 - depth / 2, z):
            m.box(w, depth, h, shades(mixed(color, "#ffffff", 0.2), color), bevel=0.008)
    outline = [
        (-0.04, 0.14),
        (-0.04, 1.02),
        (-0.26, 1.08),
        (-0.33, 1.0),
        (-0.415, 0.57),
        (-0.62, 0.465),
        (-0.62, 0.35),
        (-0.5, 0.2),
        (-0.48, 0.14),
    ][::-1]
    side = [([(-0.62, 0.35), (-0.5, 0.2), (-0.48, 0.14), (-0.04, 0.14), (-0.04, 0.3), (-0.4, 0.4)], mid)]
    side += [([(y, 0.8), (y + 0.012, 0.8), (y + 0.012, 0.96), (y, 0.96)], "#2c343e") for y in (-0.1, -0.135, -0.17)]
    sides(m, HALF, outline, "#9fadc2", "#dbe3ee", 0.03, side, inside=pale)
    inner = HALF - 0.03
    across(m, inner, (-0.48, 0.14), (-0.5, 0.2), mid)
    across(m, inner, (-0.5, 0.2), (-0.62, 0.35), mid)
    across(m, inner, (-0.62, 0.35), (-0.62, 0.45), "#a6b3c6")
    with m.at(0, -0.62, 0.4):  # coins
        for x in (-0.03, 0.04):
            with m.at(x):
                plate(m, 0.018, "#e6ebf2", 0.006, sides=12)
                with m.at(0, -0.006):
                    plate(m, 0.011, "#1e242c", 0.002, sides=10)
        with m.at(0.125, -0.003, -0.035):
            m.box(0.028, 0.01, 0.07, "#1a1e26", bevel=0.005)
    across(m, inner, (-0.62, 0.45), (-0.38, 0.55), "#dce5f4")
    with m.at(0, **leaning((-0.62, 0.45), (-0.38, 0.55))), m.at(tilt=90):
        stick(m, -0.09, 0.0, "#f39a2a", "#8d99ae")
        with m.at(0.1, 0.0):
            m.lathe([(0.04, 0), (0.038, 0.01), (0.02, 0.014), (0.02, 0.05), (0.014, 0.056), (0, 0.056)], "#8d99ae", sides=12)
        for y in (-0.055,):
            button(m, 0.02, y, "#e0483a", 0.013)
    a, b = (-0.38, 0.55), (-0.27, 0.97)
    across(m, inner, a, b, "#7f8da4")
    with m.at(0, **leaning(a, b)):  # the round screen, whose glass bulges
        with m.at(tilt=90):
            m.lathe(
                [(0.232, 0), (0.232, 0.03), (0.218, 0.04), (0.198, 0.03), (0.194, 0.014)],
                lambda face: "#eef2f8" if face.normal.z > 0.3 else "#a4b0c2",
                sides=36,
                open_ends=(True, True),
                squash=0.93,
            )
            m.lathe(
                [(0.197, 0.012), (0.16, 0.018), (0.09, 0.022), (0, 0.023)],
                lambda face: "#17324a" if face.calc_center_median().to_2d().length < 0.15 else "#102436",
                sides=36,
                material="glow",
                open_ends=(True, False),
                squash=0.93,
            )
        with m.at(0, -0.027):
            m.moving("rocketGame", 0.34)
        m.lamp(0, -0.14, 0, "#9fd8c8", strength=0.5, reach=0.6)
        m.tube(
            [(0.165 * math.cos(a_), -0.036, 0.152 * math.sin(a_)) for a_ in (math.radians(110 + 6 * k) for k in range(9))],
            0.006,
            "#dcefff",
            sides=5,
            material="glow",
        )
    with m.at(0, -0.36, 1.0, tilt=-6):  # the box with its name
        m.box(0.7, 0.34, 0.2, lambda face: "#c4d8f4" if face.normal.z > 0.5 else "#8fb0d8", bevel=0.012)
        with m.at(0, -0.171, 0.1):
            patch(m, [(-0.325, -0.078), (0.325, -0.078), (0.325, 0.078), (-0.325, 0.078)], "#eaf2ff", 0.0, 0.003, material="glow")
            patch(m, [(-0.27, -0.06), (0.05, -0.06), (0.16, 0.065), (-0.29, 0.065)], "#9cc8f0", -0.003, 0.001, material="glow")
            with m.at(0, -0.004):
                m.text("STAR RUN", 0.086, "#1c2230", depth=0.008, bold=0.03, width=0.5)
    side_button(m, HALF, -0.28, 0.78, "#8a5a28", "#dfe5ee")
    m.sheet([[(HALF, -0.04, z), (-HALF, -0.04, z)] for z in (0.14, 1.03)], dark)
    across(m, inner, (-0.26, 1.08), (-0.04, 1.02), pale)


def machines(m):
    """Two at each side of the targets. The player plays one by tapping it. Penguins only do where there is a stool, with a friend
    beside them."""
    for x, y, turn, build_it, game, seat, friend in (
        (-1.95, 2.1, 24, red_machine, "snowInvaders", None, None),  # without a stool in the original too
        (-2.93, 1.6, 48, hooded_machine, "nutsAndGears", ("#8f9422", -0.79), (-0.4, 0.17)),
        (1.95, 2.1, -24, flame_machine, "coldFeet", ("#5f9f90", -0.8), (-0.45, 0.02)),
        (2.93, 1.6, -48, pale_machine, "starRun", ("#8d5f9a", -0.84), (0.45, 0.02)),
    ):
        with m.at(x, y, turn=turn):
            with m.at(scale=1.1 if game in ("snowInvaders", "coldFeet") else 1.05):
                build_it(m)
            m.spot(game, 0, -0.3, 0.75)
            if seat and friend:
                (color, ahead), (beside, behind) = seat, friend
                stool(m, color, 0, ahead)
                m.spot("arcade", 0, ahead + 0.01, f.SEAT + 0.012, turn=180)
                m.spot("cheerOn", beside, ahead - behind, turn=-math.copysign(128, beside))


# --- drinks ---


def can(m, color="#b3182a", h=0.115):
    r = h * 0.36
    m.lathe(
        [
            (r * 0.8, 0),
            (r, h * 0.08),
            (r, h * 0.3),
            (r, h * 0.62),
            (r, h * 0.88),
            (r * 0.82, h * 0.97),
            (r * 0.84, h),
            (r * 0.74, h),
            (r * 0.7, h * 0.96),
            (0, h * 0.96),
        ],
        lambda face: (
            "#c9ced6"
            if face.calc_center_median().z > h * 0.89 or face.calc_center_median().z < h * 0.05
            else "#f1e9ec"
            if 0.3 * h < face.calc_center_median().z < 0.62 * h
            and math.sin(math.atan2(face.calc_center_median().y, face.calc_center_median().x) * 2) > 0
            else color
        ),
        sides=16,
    )
    with m.at(0.2 * r, 0, h * 0.962):
        m.cyl(r * 0.3, 0.001, "#3a1016", sides=6)


def water_bottle(m, h=0.17):
    """Clear, with a blue label and a white cap."""
    r = h * 0.21

    def shade(face):
        z = face.calc_center_median().z / h
        return "#3f9fd0" if 0.3 < z < 0.58 else "#f6f8fb" if z > 0.86 else "#c4e2f2" if face.normal.z < 0.3 else "#e4f4fc"

    m.lathe(
        [
            (r * 0.85, 0),
            (r, h * 0.05),
            (r, h * 0.3),
            (r * 1.02, h * 0.3),
            (r * 1.02, h * 0.58),
            (r, h * 0.58),
            (r * 0.98, h * 0.66),
            (r * 0.4, h * 0.84),
            (r * 0.4, h * 0.87),
            (r * 0.52, h * 0.87),
            (r * 0.52, h),
            (0, h),
        ],
        shade,
        sides=16,
    )


def napkins(m):
    """A steel holder, open at both sides."""
    m.box(
        0.1,
        0.075,
        0.13,
        lambda face: "#dfe2e6" if face.normal.z > 0.5 else "#a5a9b2" if abs(face.normal.y) > 0.5 else "#c2c6cd",
        bevel=0.007,
    )
    for s in (-1, 1):
        with m.at(0, s * 0.0385, 0.016):
            m.box(0.068, 0.003, 0.098, "#6f747e")
            for k in range(4):
                with m.at(-0.021 + 0.014 * k, s * 0.002, 0.003):
                    m.box(0.011, 0.004, 0.09 - 0.004 * (k % 2), "#fbfaf6")


def drinks(m):
    """The large machine, facing -Y: its name, five colored buttons with a small white one beside each, and where the cans come out."""
    grey, light, dark = "#66687c", "#b9b9cc", "#474a5c"
    w, deep, h = 0.6, 0.5, 1.1
    with m.at(0, 0.06, 0.03):
        m.box(w, deep - 0.12, h - 0.03, lambda face: light if face.normal.z > 0.5 else grey, bevel=0.012)
    tray = (-0.205, 0.1, 0.205, 0.29)

    def around(x1, z1, x2, z2, out):
        return [(x1, z1, out), (x2, z1, out), (x2, z2, out), (x1, z2, out)]

    with m.at(0, -deep / 2 + 0.13, tilt=90):  # its door, which is open where the cans come out
        a = w / 2 + 0.006
        rings = [around(-a, 0.03, a, h, 0), around(-a, 0.03, a, h, 0.114), around(0.016 - a, 0.046, a - 0.016, h - 0.016, 0.13)]
        tones = lambda face: "#a3a3b8" if face.normal.z > 0.5 else "#cfcfe0" if face.normal.y > 0.5 else "#777990"  # noqa: E731
        ring(m, [*rings, around(*tray, 0.13)], tones)
        ring(m, [around(*tray, 0.144), around(*tray, 0.01)], lambda face: "#4a4b60" if face.normal.y > 0.5 else "#2b2c3c")
        m.sheet([[(x, z, 0.012) for x in (tray[0], tray[2])] for z in (tray[1], tray[3])], "#14151f")
        frame = (-0.24, 0.07, 0.24, 0.32)
        ring(m, [around(*frame, 0.13), around(*frame, 0.144), around(*tray, 0.144)], "#4c4c66")
    m.box(w - 0.04, deep - 0.04, 0.03, "#2c2e3a")
    front = -deep / 2
    with m.at(0, front, 0.86):
        patch(m, [(-0.24, -0.085), (0.24, -0.085), (0.24, 0.125), (-0.24, 0.125)], "#e6e6f0", 0.0, 0.01)
        patch(m, [(-0.222, -0.068), (0.222, -0.068), (0.222, 0.108), (-0.222, 0.108)], "#2a3c54", -0.01, 0.002)
        patch(m, [(-0.222, -0.068), (0.222, -0.068), (0.222, -0.01), (0.1, 0.03), (-0.05, 0.02), (-0.222, 0.05)], "#8c1220", -0.012, 0.001)
        with m.at(0, -0.015, 0.018):
            m.text("DRINKS", 0.09, "#fff6f0", depth=0.01, bold=0.04, width=0.38)
        for x, z in ((-0.19, 0.085), (0.17, -0.045), (0.19, 0.08), (-0.18, -0.05)):
            with m.at(x, -0.014, z):
                plate(m, 0.009, "#d84a4a", 0.002, sides=6)
    for k, color in enumerate(("#6d1a9c", "#2f9c3a", "#f7ee7a", "#d8720e", "#7a4210")):
        z = 0.715 - k * 0.078
        with m.at(-0.055, front - 0.008, z - 0.033):
            m.box(
                0.35, 0.034, 0.066, lambda face, color=color: mixed(color, "#ffffff", 0.38) if face.normal.z > 0.4 else color, bevel=0.011
            )
        with m.at(0.18, front - 0.008, z - 0.03):
            m.box(0.105, 0.04, 0.06, lambda face: "#ffffff" if face.normal.z > 0.3 else "#dcdcee", bevel=0.014)
        with m.at(0.18, front - 0.029, z - 0.004):
            m.box(0.05, 0.003, 0.007, "#8a8ca6")
    with m.at(0, front - 0.004, 0.07):  # the edge around that, and a bottle that lies in it
        for z in (0.03, 0.22):
            with m.at(0, -0.024, z - 0.008):
                m.box(0.43, 0.034, 0.016, "#7c7e98", bevel=0.005)
        for x in (-0.21, 0.21):
            with m.at(x, -0.024, 0.025):
                m.box(0.016, 0.034, 0.2, "#6a6c86", bevel=0.005)
        with m.at(-0.12, 0.05, 0.073, turn=14), m.at(lean=89):
            water_bottle(m, 0.2)
    for z in (0.4, 0.75):  # hinges and a lock
        with m.at(-w / 2 - 0.004, front + 0.13, z):
            m.cyl(0.012, 0.09, "#8a8ca2", sides=8)
    with m.at(0.262, front - 0.004, 0.5):
        plate(m, 0.02, "#dcdce8", 0.012, sides=14)
        with m.at(0, -0.012):
            plate(m, 0.008, "#30323e", 0.002, sides=8)
    with m.at(0.225, front - 0.012, 0.29):  # where coins go in
        m.box(0.07, 0.012, 0.05, "#dcdce8", bevel=0.004)
        with m.at(0, -0.008, 0.012):
            m.box(0.006, 0.004, 0.026, "#1c1c24")
    for k in range(7):  # slits at its side
        for s in (-1, 1):
            with m.at(s * (w / 2 + 0.0015), 0.11, 0.2 + 0.035 * k):
                m.box(0.005, 0.2, 0.012, dark)
    with m.at(-0.17, -0.07, h):
        can(m)
    with m.at(0.13, 0.06, h):
        m.box(0.2, 0.14, 0.012, "#c98a4a")
        for k in range(5):
            with m.at(-0.066 + 0.066 * (k % 3), -0.03 + 0.06 * (k // 3), 0.012):
                can(m, ("#2f7fc0", "#b3182a", "#3f9f4a")[k % 3], 0.1)
    m.tube(curve([(-0.2, 0.25, 0.12), (-0.36, 0.3, 0.02), (-0.42, 0.24, 0.012)], 9), 0.011, "#20222c", sides=5)


def bin(m):
    """Full of cans and bottles, with two arrows that go round on its front."""
    r = 0.122
    teal, dark = "#3f7488", "#284c5c"
    m.lathe(
        [(r * 0.78, 0), (r * 0.98, 0.2), (r * 1.1, 0.205), (r * 1.1, 0.225), (r * 0.94, 0.228), (r * 0.9, 0.17), (0, 0.16)],
        lambda face: "#6fa4b8" if face.normal.z > 0.5 else teal if face.normal.y < 0.3 else dark,
        sides=24,
    )
    for turn in (0, 180):  # arrows
        with m.at(0, -r * 0.93, 0.105, tilt=-7), m.at(lean=turn):
            m.tube(
                [(0.034 * math.cos(a), 0, 0.034 * math.sin(a)) for a in (math.radians(20 + 14 * k) for k in range(10))],
                0.0065,
                "#d2e6ee",
                sides=5,
            )
            patch(m, [(0.046, 0.016), (0.018, 0.016), (0.034, -0.01)][::-1], "#d2e6ee", 0.004, 0.012)
    for x, y, z, lean, tilt, kind in (
        (-0.045, 0.02, 0.17, -38, 10, 0),
        (0.045, 0.03, 0.17, 48, -10, 1),
        (0.02, -0.05, 0.165, 70, 0, 2),
        (-0.04, -0.045, 0.165, 24, 16, 1),
    ):
        with m.at(x, y, z, lean=lean, tilt=tilt):
            if kind == 0:
                water_bottle(m, 0.17)
            else:
                can(m, "#b3182a" if kind == 1 else "#2f7fc0", 0.105)


def wooden_chair(m):
    """Heavy, of square bars, with two slats between the posts of its back. Faces -Y."""
    top, side = WOOD_LIGHT, WOOD
    tone = shades(top, side)
    for x in (-0.1, 0.1):
        with m.at(x, -0.095):
            m.box(0.04, 0.04, f.SEAT - 0.02, tone, bevel=0.005)
        with m.at(x, 0.112, 0, tilt=0):
            m.loft(
                [
                    [(a * 0.021, b * 0.021 + back, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    for z, back in ((0, 0.01), (f.SEAT, 0), (0.41, 0.045), (0.418, 0.045))
                ],
                tone,
            )
    with m.at(0, 0, f.SEAT - 0.035):
        m.box(
            0.255, 0.245, 0.035, lambda face: "#c08468" if face.normal.z > 0.5 else WOOD_DARK if face.normal.z < -0.5 else side, bevel=0.007
        )
    for k in range(3):
        grain(m, [(-0.1 + 0.08 * k + 0.008 * math.sin(i + k), -0.1 + 0.022 * i, f.SEAT + 0.0008) for i in range(9)], "#9a5a44")
    for z, h in ((0.215, 0.05), (0.305, 0.085)):
        with m.at(0, 0.112 + 0.045 * (z - f.SEAT) / 0.27, z, tilt=-9.5):
            m.box(0.165, 0.022, h, tone, bevel=0.005)
    for s in (-1, 1):
        with m.at(s * 0.1, 0.01, 0.055):
            m.box(0.018, 0.19, 0.02, WOOD_DARK)
    m.spot("drink", y=-0.05, z=f.SEAT)


def table(m, turn, things):
    """Square, on a round foot. The four chairs are at its sides."""
    foot = lambda face: "#8f8890" if face.normal.z > 0.6 else "#5c565e"  # noqa: E731
    m.lathe(
        [
            (0.235, 0),
            (0.235, 0.012),
            (0.2, 0.026),
            (0.07, 0.04),
            (0.04, 0.06),
            (0.036, f.TABLE - 0.08),
            (0.11, f.TABLE - 0.045),
            (0, f.TABLE - 0.045),
        ],
        foot,
        sides=28,
    )
    with m.at(turn=turn):
        with m.at(z=f.TABLE - 0.045):
            m.box(
                0.58,
                0.58,
                0.045,
                lambda face: "#c4925a" if face.normal.z > 0.6 else "#a06a4a" if face.normal.z > -0.3 else "#5e3a26",
                bevel=0.009,
            )
            for k, (x, wide) in enumerate(((-0.2, 0.14), (-0.02, 0.2), (0.2, 0.17))):  # a soft shine, as on lacquer
                m.sheet(
                    [
                        [(x - wide / 2, -0.276, 0.0455), (x + wide / 2, -0.276, 0.0455)],
                        [(x - wide / 2, 0.276, 0.0455), (x + wide / 2, 0.276, 0.0455)],
                    ],
                    ("#cc9c62", "#bd8a52", "#d0a068")[k],
                )
            with m.at(z=0.0462):
                grained(m, 0.54, 0.54, "#b8854e", 4, 9, 1)
        with m.at(z=f.TABLE):
            for make, x, y, way in things:
                with m.at(x, y, 0.001, turn=way):
                    m.cyl(0.05, 0.0006, "#9a6c40", sides=16)
                    make(m)
    with m.at(turn=turn - 45):
        for _ in f.around(m, 0.485, (45, 135, 225, 315)):
            wooden_chair(m)


# --- the stairs ---


def stairs(m):
    """Down to the Night Club along the right wall, toward the front, under thick railings."""
    left, top, front, run, rise = (STAIR[name] for name in ("x", "top", "front", "run", "rise"))
    right, count, end, low = W / 2, 10, front - 0.17, -0.9
    middle, wide = (left + right) / 2, right - left
    for k in range(count + 1):
        y1, z = top - run * k, -rise * (k + 1)
        y2 = y1 - run if k < count else end
        with m.at(middle, (y1 + y2) / 2 - 0.012, z - 0.03):
            m.box(wide, y1 - y2 + 0.024, 0.03, lambda face: "#ead9a4" if face.normal.z > 0.5 else "#d3bd84", bevel=0.006)
            for i in range(3):
                x = -wide * 0.36 + wide * 0.34 * i
                grain(m, [(x + 0.012 * j, 0.03 * math.sin(j * 0.6 + k + i) + 0.02 * (i - 1), 0.0308) for j in range(9)], "#a08a58")
        m.sheet([[(left, y1, h), (right, y1, h)] for h in (z - 0.06, z + rise - (0.028 if k else 0))], lambda face: "#8d7a5a")
    # The walls of the well, and what they look like from outside.
    blue = lambda p: mixed("#22364a", "#6d8aa4", 1 + p.z / 0.8)  # noqa: E731
    ys = [top - (top - end) * k / 10 for k in range(11)]
    foot = lambda y: max(low, -0.15 - rise / run * (top - y))  # noqa: E731 - it slants as the stairs do
    m.sheet([[(right, y, 0.13 + (foot(y) - 0.13) * k / 3) for y in ys] for k in (3, 2, 1, 0)], blue, blend=True)
    m.sheet([[(left, y, z) for y, z in ((y, z or foot(y)) for y in ys[::-1])] for z in (None, -0.02)], "#3a2f38")
    m.sheet([[(right, end, z), (left, end, z)] for z in (low, -0.02)], "#1a1620")
    m.sheet([[(x, y, -0.02) for x in (left, right)] for y in (front, end)], "#3a2420")
    m.sheet([[(right, front, z), (left, front, z)] for z in (-0.02, 0.0)], "#8c4336")
    out, (y1, y2) = right + f.WALL_THICK, (top + 0.03, end - 0.03)
    for x, ends, high in ((out, (y2, front, y1), 0), (left - 0.03, (y1, front, y2), -0.02)):
        m.sheet([[(x, y, foot(y) - 0.04) for y in ends], [(x, y, high) for y in ends]], TRIM_DARK)
    m.sheet([[(left - 0.03, y2, z), (out, y2, z)] for z in (low - 0.05, -0.02)], TRIM_DARK)
    m.sheet([[(out, y1, z), (left - 0.03, y1, z)] for z in (foot(y1) - 0.04, 0)], TRIM_DARK)
    m.sheet([[(left - 0.03, y, foot(y) - 0.04), (out, y, foot(y) - 0.04)] for y in (y1, front, y2)], TRIM_DARK)
    # The skirting goes down with the steps.
    slant = [(top + 0.02, 0.14), (top + 0.02, 0.0), (end, -rise * (count + 0.6)), (end, -rise * (count + 0.6) + 0.13)]
    with m.at(right - 0.012, turn=-90):
        patch(m, [(-y, z) for y, z in slant], "#55708c", 0.0, 0.012)
    # A heavy beam along the edge of the floor, and a thick rail over it on posts, with a ball at its end. It begins a little after the
    # first step, so that there is room to walk around its end.
    x, begins = left - 0.025, top - 0.18
    line = [(x, begins + 0.05), (x, front - 0.025), (right - 0.01, front - 0.025)]
    tone = lambda face: RAIL_LIGHT if face.normal.z > 0.6 else RAIL if face.normal.z > -0.3 else "#55556e"  # noqa: E731
    swept(m, line, [(-0.035, 0), (-0.035, 0.045), (-0.026, 0.055), (0.026, 0.055), (0.035, 0.045), (0.035, 0)], tone)
    h = 0.32
    swept(
        m,
        line,
        [(-0.034, h - 0.03), (-0.034, h + 0.022), (-0.022, h + 0.034), (0.022, h + 0.034), (0.034, h + 0.022), (0.034, h - 0.03)],
        tone,
    )
    posts = [(x, begins - (begins - front - 0.03) * k / 4) for k in range(5)] + [(x + 0.27, front - 0.025)]
    for px, py in posts:
        with m.at(px, py, 0.05):
            m.cyl(0.019, h - 0.07, "#c4c8d8", sides=10, smooth=True)
            m.lathe([(0.03, 0), (0.028, 0.012), (0.019, 0.018)], "#8a8ea6", sides=10, open_ends=(True, True))
    with m.at(x, begins, h + 0.068):
        m.ball(0.046, lambda face: "#c9c9de" if face.normal.z > 0.5 else "#8f8fae", sides=16)
    # The bright handrail on the wall, which goes down with the steps and curls at its top.
    slope = rise / run
    rail = [(right - 0.075, top + 0.06 - 0.17 * k, 0.4 - slope * 0.17 * k) for k in range(11)]
    curl = [
        (right - 0.075, top + 0.06 + 0.05 * math.sin(a), 0.4 - 0.05 + 0.05 * math.cos(a))
        for a in (math.radians(20 * k) for k in range(1, 13))
    ]
    m.tube([*curl[::-1], *rail], 0.019, lambda face: "#eef3f9" if face.normal.z > 0.2 else "#a9b6c8", sides=10)
    for k in (1, 5, 9):
        _, y, z = rail[k]
        m.tube([(right - 0.075, y, z - 0.01), (right - 0.06, y, z - 0.05), (right - 0.01, y, z - 0.055)], 0.011, "#b4bfce", sides=6)
        with m.at(right - 0.004, y, z - 0.055, lean=-90):
            m.lathe([(0.034, 0), (0.032, 0.008), (0, 0.012)], "#d2dae4", sides=12)
    m.way_to("nightClub", middle, -0.38, -0.07)


def build(m):
    floor(m)
    walls(m)
    with m.at(*WINDOW):
        window_in_floor(m)
        with m.at(z=0.105):  # on top of the glass
            m.table(GLASS[0] + 0.12)
        for turn in (40, 78, 148):
            a = math.radians(turn)
            x, y = 0.99 * math.cos(a), 0.95 * math.sin(a)
            m.spot("lookDown", x, y, turn=math.degrees(math.atan2(-x, y)))
    targets(m)
    for x, aim in ((-0.42, 0), (0.42, 0.1)):
        m.spot("throw", x, 0.62, turn=180 - math.degrees(math.atan2(aim - x, 2.3)))
    machines(m)
    neon(m)
    ceiling(m)
    stairs(m)

    with m.at(-2.8, 0.22, turn=60):
        drinks(m)
        m.spot("can", 0, -0.46, turn=180)
    with m.at(-3.045, -0.25):
        bin(m)
    with m.at(-1.95, -1.3):
        table(m, 50, ((napkins, -0.02, 0.16, 28), (can, -0.17, -0.08, 0), (water_bottle, 0.12, -0.1, 0)))
    with m.at(1.74, -1.3):
        table(m, 40, ((can, 0.06, 0.18, 0), (napkins, 0.12, -0.03, 62), (lambda m: mug(m, "#e9eaee", 0.038), -0.12, -0.08, 150)))

    # Up the stairs, and past the window to the drinks machine.
    x = (STAIR["x"] + W / 2) / 2
    m.aisle((x, -1.42, -0.8), (x, 0.36), (2.86, 0.42), (2.34, 0.38), (1.2, 0.27), (0.0, 0.27), (-1.2, 0.27), (-2.0, 0.3))
    m.side_way("ice", (1.34, 0.5), (1.32, 1.1))
    m.side_way("star", (2.18, 0.46), (2.1, 0.74))
    m.side_way("gears", (-2.05, 0.68), (-2.2, 0.86))
    m.side_way("chat", (-1.25, -0.4), (-1.27, -1.3), (-0.86, -1.72))
    m.side_way("lefta", (-2.05, -0.3), (-2.5, -0.5), (-2.68, -0.85), (-2.56, -1.3))
    m.side_way("righta", (1.12, -0.35), (1.06, -1.3))
    m.side_way("rightb", (2.42, 0.1), (2.45, -0.5), (2.45, -1.3))
    with m.at(-0.86, -2.0):
        d.chat(m)
    with m.at(-1.55, 0.8):
        d.chat(m)
