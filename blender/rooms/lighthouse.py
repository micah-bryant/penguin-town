"""Inside the lighthouse: a stage and folding chairs, under a gallery that curves along the round wall and has stairs at both
ends, down to the floor and up to the lamp."""

import itertools
import math
from random import Random

import decor as d
import furniture as f
from drawn import grained, turns
from furniture import SEAT, D, W
from lib import curve, inset
from mathutils import Vector, noise
from rough import mixed
from stagecraft import loudspeaker

from models import guitar

TOP = 2.15
UP = 1.14
"""How high the walls and the gallery are."""
STAGE = 0.3
# The round wall: half of what is straight at the back, and the radius of its corners. Below the gallery it is thicker.
WALL, BELOW = (1.2, 2.0), (1.5, 1.7)
GALLERY = (1.2, 1.63)
"""The middle of the gallery and of its stairs runs along the wall."""
CORNER_Y = 0.2
"""Where the corners begin on the side walls."""
HALF = 0.28
"""Half of how wide the gallery is."""
DOOR = -0.85

RED, DARK_RED = "#6b1311", "#54100e"
RED_BELOW = "#851814"
"""Of the wall below the gallery, where less light comes."""
GRAY = "#8f8786"
TRIM = "#4a4347"
STONE = "#eeede6"
IRON, IRON_LIGHT, IRON_BEAM = "#7b7b7f", "#8b8b90", "#7e7e81"
ROPE, ROPE_DARK = "#d0ac50", "#a5803a"
WOOD = ("#d8c284", "#cbb273", "#e2cf95")
LEAD = "#2a2832"
CARPET, DARK_CARPET = "#747b87", "#5d646e"
CABLE = "#c4161c"
GOLD, GOLD_LIGHT = "#b89438", "#e3c766"


# --- the round wall, and what runs along it ---


def on_line(line, s, out=0.0):
    """A point so far along a line round the room, from the middle of the back, and `out` before it: x, y and its turn."""
    half, r = line
    turned = min(max(abs(s) - half, 0) / r, math.pi / 2)
    side = math.copysign(1, s)
    x = min(abs(s), half) + (r - out) * math.sin(turned)
    y = CORNER_Y + (r - out) * math.cos(turned) - max(0, abs(s) - half - r * math.pi / 2)
    return side * x, y, -side * math.degrees(turned)


def on_wall(m, s, z, out=0.0, line=WALL):
    x, y, turn = on_line(line, s, out)
    return m.at(x, y, z, turn=turn)


def below(s):
    """The place on the lower wall that is right before one of the upper wall."""
    (half, r), (low, small) = WALL, BELOW
    return math.copysign(min(abs(s), half) * low / half + max(0, abs(s) - half) * small / r, s)


ENDS = -1.75
"""Where the gallery ends on the left. From there straight stairs go up to the lamp, through the top of the wall."""
STAIRS, LANDING = 2.0, (2.825, 3.325)
"""Where the stairs to the floor begin, and where they turn."""
KNOTS = ((-2.9, TOP + 0.02), (ENDS, UP), (STAIRS, UP), (2.95, UP / 2), (LANDING[1], UP / 2), (4.275, 0))


def gallery_at(s, out=0.0):
    """A point of the gallery or its stairs, `out` from its middle toward the room."""
    x, y, turn = on_line(GALLERY, max(s, ENDS), out)
    beyond, a = max(0, ENDS - s), math.radians(turn)
    return x - beyond * math.cos(a), y - beyond * math.sin(a), turn


def reach(s):
    """How far the gallery goes toward the room from its middle: in a bow, and wider again at the foot of the stairs."""
    if s < STAIRS:
        return HALF + 0.18 * min(1, (s / 1.7) ** 2)
    return HALF + 0.18 - 0.1 * min(1, (s - STAIRS) / 0.9) + 0.12 * max(0, s - LANDING[1])


def level(s):
    """How high the gallery and its stairs are, so far along."""
    for (a, low), (b, high) in itertools.pairwise(KNOTS):
        if s <= b:
            return low + (high - low) * max(0, s - a) / (b - a)
    return 0


def along_gallery(start, end, out=None, over=0.0):
    """Points along the gallery and its stairs, `out` from its middle toward the room or else along that edge of it, and
    `over` beyond that."""
    steps = [start + k * (end - start) / 44 for k in range(45)]
    path = sorted({*steps, *(s for s, _ in KNOTS if start < s < end)})
    return [(*gallery_at(s, (reach(s) if out is None else out) + over)[:2], level(s)) for s in path]


def sweep(m, path, profile, color, **kw):
    """Draws an outline along a path. The outline's points are (how far to the left, how high), counterclockwise."""
    rings = []
    for i, (x, y, z) in enumerate(path):
        (ax, ay, _), (bx, by, _) = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        length = math.hypot(bx - ax, by - ay)
        rings.append([(x - (by - ay) / length * a, y + (bx - ax) / length * a, z + h) for a, h in profile])
    m.loft(rings, color, **kw)


def bar(a, b, low, high):
    """A profile for sweep(): a rectangle."""
    return [(a, low), (b, low), (b, high), (a, high)]


def upright(m, w, d, h, color):
    """A post or board that stands. It has corners along its height too, or the shade at its ends would darken all of it."""
    corners = ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))
    m.loft([[(x, y, h * share) for x, y in corners] for share in (0, 0.12, 0.35, 0.65, 0.88, 1)], color)


def spaced(path, every):
    """Points at equal distances along a path, its ends included."""
    path = [Vector(p) for p in path]
    lengths = [0.0, *itertools.accumulate((b - a).length for a, b in itertools.pairwise(path))]
    count = max(1, round(lengths[-1] / every))
    i = 0
    for k in range(count + 1):
        far = lengths[-1] * k / count
        while i < len(path) - 2 and lengths[i + 1] < far:
            i += 1
        yield path[i].lerp(path[i + 1], (far - lengths[i]) / (lengths[i + 1] - lengths[i]))


def mottled(color):
    """A color that is lighter here and darker there, for `blend`."""

    def shade(point):
        by = 0.2 * noise.noise(Vector(point) * 1.1)
        return mixed(color, "#ffffff" if by > 0 else "#000000", abs(by) * (0.5 if by > 0 else 1))

    return shade


def paint(m, line, low, high, left, right, ends, shade):
    """Paint on a wall, between two edges that lean: functions of the height. `shade` gives the color of each point."""
    count = max(1, round((high - low) / 0.16))
    heights = {low + (high - low) * k / count for k in range(count + 1)}
    for edge, stop in itertools.product((left, right), ends):  # where an edge comes to an end, exactly
        a, b = edge(low), edge(high)
        if min(a, b) < stop < max(a, b):
            heights.add(low + (high - low) * (stop - a) / (b - a))
    rows = []
    for z in sorted(heights):
        a, b = (min(max(edge(z), ends[0]), ends[1]) for edge in (left, right))
        rows.append([(*on_line(line, a + (b - a) * i / 16, 0.008)[:2], z) for i in range(17)])
    if any(row[0] != row[-1] for row in rows):
        m.sheet(rows, shade, blend=True)


def round_walls(m):
    """Walls like the tower's: red and gray stripes that wind around it."""
    f.walls(m, GRAY, TRIM, side=TRIM, door=(DOOR, 0.57, 0.98), skirting=0.02, h=TOP)
    corner = WALL[0] + WALL[1] * math.pi / 2
    end = corner + CORNER_Y + D / 2
    arc = [on_line(WALL, WALL[0] + (corner - WALL[0]) * k / 24)[:2] for k in range(25)]
    m.loft([[(x, y, z) for x, y in [*arc, (W / 2, D / 2)]] for z in (0, TOP + 0.056)], TRIM)
    m.loft([[(x, y, z) for x, y in [*((-x, y) for x, y in arc[::-1]), (-W / 2, D / 2)]] for z in (0, TOP + 0.056)], TRIM)

    # The thicker wall below the gallery, as long as that, with a way through to the door.
    ledge, last = UP - 0.05, (-1.75, 1.95)
    x1, x2 = DOOR - 0.285, DOOR + 0.285
    for start, stop, color in ((last[0], x1, RED), (x2, last[1], GRAY)):
        front = [on_line(BELOW, start + (stop - start) * k / 20)[:2] for k in range(21)]
        back = [(x, D / 2) if abs(x) < 1.2 else (x, CORNER_Y + math.sqrt(4 - (abs(x) - 1.2) ** 2)) for x, _ in front[::-1]]
        m.loft([[(x, y, z) for x, y in [*front, *back]] for z in (0, ledge)], color)

    def first(z):
        return 1.05 - 1.5 * z

    def second(z):
        return 2.0 + 1.5 * (TOP - z)

    def rounded(point):
        """Gray that is lightest behind the pictures in the middle, so that the wall looks round."""
        x = abs(point.x)
        s = math.copysign(min(x, 1.2) + 2 * math.asin(min(1, max(0, x - 1.2) / 2)), point.x)
        dim = min(1, max(0, s - 1.2, -0.5 - s) / 1.4)
        dim = dim * dim * (3 - 2 * dim)
        return mixed(mixed("#f0e2df", "#968a88", dim), "#786c6a", 0.12 * abs(noise.noise(point * 1.3)))

    ends, low = (-end, end), UP - 0.1
    paint(m, WALL, low, TOP, lambda _: -end, first, ends, mottled(RED))
    paint(m, WALL, low, TOP, first, second, ends, rounded)
    paint(m, WALL, low, TOP, second, lambda _: end, ends, mottled(RED))
    paint(m, WALL, 0, low, lambda _: -end, lambda _: -1.6, ends, mottled(RED))
    paint(m, WALL, 0, low, lambda _: 1.7, second, (1.7, end), rounded)
    paint(m, WALL, 0, low, second, lambda _: end, (1.7, end), mottled(RED))
    paint(m, BELOW, 0, ledge, lambda _: last[0], lambda _: x1, last, mottled(RED_BELOW))
    paint(m, BELOW, 0.98, ledge, lambda _: x1, lambda _: x2, last, mottled(RED_BELOW))
    paint(m, BELOW, 0, ledge, lambda _: x2, lambda z: below(first(z)), (x2, last[1]), mottled(RED_BELOW))
    paint(m, BELOW, 0, ledge, lambda z: below(first(z)), lambda _: last[1], (x2, last[1]), mottled(GRAY))

    luck = Random(4)
    for _ in range(70):  # long strokes of the brush, along the stripes
        s, z, long, wave = luck.uniform(-end, end), luck.uniform(0.3, TOP - 0.1), luck.uniform(0.2, 0.7), luck.uniform(0, 6)
        if z < UP + 0.1 and -1.8 < s < 1.75:
            continue
        line = [(s + long * (k / 8 - 0.5), z + 0.22 * long * (0.5 - k / 8) + 0.025 * math.sin(k * 0.7 + wave)) for k in range(9)]
        paler = luck.random() < 0.5
        color = (
            GRAY if all(first(z) < s < second(z) for s, z in line) else RED if all(not first(z) < s < second(z) for s, z in line) else ""
        )
        if color and max(z for _, z in line) < TOP - 0.06 and max(abs(s) for s, _ in line) < end:
            thick = [0.0045 * math.sin(math.pi * (k + 0.3) / 8.6) for k in range(9)]
            rows = [[(*on_line(WALL, s, 0.0105)[:2], z + side * by) for (s, z), by in zip(line, thick)] for side in (-1, 1)]
            m.sheet(rows, mixed(color, "#d8a49c" if paler else "#1c0808", 0.17))

    skirting = [(-0.055, 0), (0, 0), (0, 0.24), (-0.03, 0.24), (-0.055, 0.215)]
    for line, start, stop in ((WALL, -end, -1.6), (BELOW, last[0], x1 - 0.05), (BELOW, x2 + 0.05, last[1]), (WALL, 1.7, end)):
        path = [(*on_line(line, start + (stop - start) * k / 24)[:2], 0) for k in range(25)]
        sweep(m, path, skirting, STONE)
    rim = [(*on_line(WALL, -end + 2 * end * k / 80)[:2], TOP) for k in range(81)]
    sweep(m, rim, bar(-0.07, 0.035, -0.05, 0.066), "#6c646a")
    for x, y, _ in spaced(rim, 0.3):
        with m.at(x, y, TOP + 0.066):
            m.ball(0.013, "#8d858b", scale=(1, 1, 0.6), sides=6)


def oval(rx, rz, count=24, x=0.0, z=0.0):
    return [(x + rx * math.cos(a), z + rz * math.sin(a)) for a in turns(count)]


def front_door(m):
    """An arch in the lower wall. The door in it is in src/render/roomParts.ts, as it opens."""

    def arch(half, top, foot=0.0):
        round_part = [(half * math.cos(a), top - half + half * math.sin(a)) for a in (math.pi * k / 16 for k in range(17))]
        return [(-half, foot), (half, foot), *round_part]

    wall_y = D / 2 - 0.3
    with m.at(DOOR, wall_y):
        opening = arch(0.285, 0.98)[2:]
        for part, corner in ((opening[:9], 0.285), (opening[8:], -0.285)):
            m.slab([(corner, 0.981), *part[::-1]], 0.3, DARK_RED)
        m.tube([(0.3, -0.01, 0), *((x * 1.05, -0.01, z * 1.015) for x, z in opening), (-0.3, -0.01, 0)], 0.04, "#8e9aa0", sides=8)
        with m.at(0, 0.02):
            m.box(0.56, 0.36, 0.02, STONE)


def gallery(m):
    """Plates of iron on beams, with railings of stout bars, and steps between them where it goes up or down."""
    stop, rise = 4.15, UP / 12
    tread, edge, dark = "#7a7a7e", "#929297", "#3d3d41"

    def plate(a, b, low, high, color):
        """A piece of the floor from one place to another, between two heights. It has corners beside the beams too, since those
        inside them get no shade of their own."""
        rings = []
        for s in (a + (b - a) * k / 3 for k in range(4)):
            across = ((reach(s), low), (-HALF, low), (-HALF, high), (0.05 - HALF, high), (reach(s) - 0.05, high), (reach(s), high))
            rings.append([(*gallery_at(s, out)[:2], z) for out, z in across])
        m.loft(rings, color)

    count = 10
    for k in range(count):
        a, b = (ENDS + (STAIRS - ENDS) * i / count for i in (k, k + 1))
        plate(a, b, UP - 0.04, UP - 0.012, dark)
        plate(a, b - 0.008, UP - 0.03, UP, (IRON, "#747478")[k % 2])
    plate(*LANDING, UP / 2 - 0.03, UP / 2, IRON)
    steps = [(STAIRS + 0.165 * k, UP - rise * (k + 1)) for k in range(5)]
    steps += [(LANDING[1] + 0.165 * k, UP / 2 - rise * (k + 1)) for k in range(5)]
    for s, z in steps:
        plate(s - 0.01, s + 0.165, z - 0.035, z, tread)
        plate(s + 0.145, s + 0.172, z - 0.036, z + 0.004, edge)
    for s, z in (*steps, (LANDING[0], UP / 2), (stop, 0)):
        plate(s - 0.012, s, z, z + 0.066, dark)
    for s, z in ((STAIRS, UP), (LANDING[1], UP / 2)):
        plate(s - 0.02, s + 0.007, z - 0.036, z + 0.004, edge)
    for k in range(9):  # up to the lamp
        s, z = ENDS - 0.125 * k, UP + (TOP - UP) / 9 * (k + 1)
        plate(s - 0.125, s + 0.01, z - 0.035, z, tread)
        plate(s - 0.012, s + 0.014, z - 0.036, z + 0.004, edge)

    for out, over in ((None, 0.01), (-HALF, -0.01)):  # toward the room, and toward the wall
        line = along_gallery(-2.9, 4.2, out)
        sweep(m, along_gallery(-2.897, 4.197, out), bar(-0.022, 0.022, -0.15, 0.025), dark)
        sweep(m, line, bar(-0.036, 0.036, -0.055, 0.03), IRON_BEAM)
        sweep(m, line, bar(-0.03, 0.03, -0.14, -0.065), IRON)
        rail = [(x, y, z + 0.03) for x, y, z in along_gallery(-2.9, 4.2, out, over)]
        m.tube([(x, y, z + 0.27) for x, y, z in rail], 0.03, IRON_LIGHT, sides=10)
        for point in spaced(rail, 0.27):
            with m.at(*point):
                m.cyl(0.014, 0.27, "#a0a09d", top=0.025, sides=8, smooth=True)
    for x, y, z in spaced(along_gallery(-2.9, 4.1, None, 0.037), 0.16):  # rivets
        with m.at(x, y, z - 0.015):
            m.ball(0.0085, IRON_LIGHT, sides=6)
    for s in (1.24, 2.9):  # posts below it
        x, y, turn = gallery_at(s, reach(s) - 0.06)
        with m.at(x, y, turn=turn):
            upright(m, 0.07, 0.07, level(s) - 0.14, IRON_BEAM)
            with m.at(0, -0.036):
                upright(m, 0.02, 0.004, level(s) - 0.14, "#5c5c61")


# --- pictures ---


def wavy(w, h, across=4, up=3, much=0.016):
    """A rectangle with waves along its sides, for a carved frame."""
    corners = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    points = []
    for i, waves in enumerate((across, up, across, up)):
        (ax, az), (bx, bz) = corners[i], corners[(i + 1) % 4]
        nx, nz = ((0, -1), (1, 0), (0, 1), (-1, 0))[i]
        for k in range(waves * 6):
            t = k / (waves * 6)
            out = much * math.cos(math.tau * t * waves)
            points.append((ax + (bx - ax) * t + nx * out, az + (bz - az) * t + nz * out))
    return points


def framed(m, outline, color, light, back, thick=0.07):
    """A carved frame on a wall facing -Y, around a picture that begins at y = -0.03. Returns how large that is."""
    rings = [(0, 0), (0, -0.03), (0.018, -0.052), (thick * 0.55, -0.045), (thick * 0.75, -0.058), (thick, -0.02)]
    shapes = [(inset(outline, by) if by else outline, y) for by, y in rings]
    m.loft([[(x, y, z) for x, z in shape] for shape, y in shapes], lambda face: light if face.normal.z > 0.3 else color)
    with m.at(0, -0.028):
        m.slab(shapes[-1][0], 0.01, back)
    inner = shapes[-1][0]
    return min(x for x, z in inner if x > 0 and abs(z) < 0.1), min(z for x, z in inner if z > 0 and abs(x) < 0.1)


def patch(m, points, color, layer=1.0):
    """A flat piece of a picture."""
    with m.at(0, -0.028 - 0.003 * layer):
        m.slab(points, 0.003, color)


def plate(m, text, z, w):
    """A picture's name below it."""
    with m.at(0, -0.055, z - 0.028):
        m.box(w, 0.02, 0.056, GOLD_LIGHT, bevel=0.006)
    with m.at(0, -0.067, z):
        m.text(text, 0.034, "#3a2a12", depth=0.004, bold=0.01, width=w - 0.04)


def portrait(m, size, body):
    """A penguin down to its chest."""
    patch(m, oval(size * 0.36, size * 0.42, z=-size * 0.1), body, 1)
    patch(m, oval(size * 0.22, size * 0.27, z=-size * 0.2), "#f4f4f0", 2)
    patch(m, oval(size * 0.24, size * 0.18, z=size * 0.07), "#f4f4f0", 3)
    for s in (-1, 1):
        patch(m, oval(size * 0.045, size * 0.06, 12, s * size * 0.09, size * 0.14), "#1c1a20", 4)
    patch(m, oval(size * 0.11, size * 0.05, 14, 0, size * 0.02), "#f0a02e", 5)


def tower(m, x, z, h):
    """The lighthouse itself, with its lamp on."""
    stripes = 5
    for k in range(stripes):
        a, b = (h * 0.2 * (1 - 0.4 * i / stripes) for i in (k, k + 1))
        low, high = (z + h * 0.72 * i / stripes for i in (k, k + 1))
        patch(m, [(x - a, low), (x + a, low), (x + b, high), (x - b, high)], ("#c22a26", "#f2efe8")[k % 2], 4)
    top = z + h * 0.72
    patch(m, [(x - h * 0.17, top), (x + h * 0.17, top), (x + h * 0.17, top + h * 0.04), (x - h * 0.17, top + h * 0.04)], "#4a4a50", 5)
    patch(m, [(x + dx * h, top + dz * h) for dx, dz in ((-0.09, 0.04), (0.09, 0.04), (0.09, 0.16), (-0.09, 0.16))], "#ffe27a", 5)
    patch(m, [(x + dx * h, top + dz * h) for dx, dz in ((-0.13, 0.16), (0.13, 0.16), (0, 0.28))], "#a82420", 6)


def ship(m, size):
    """A ship under sail, on two waves."""
    patch(
        m, [(-0.4 * size, -0.12 * size), (-0.28 * size, -0.3 * size), (0.26 * size, -0.3 * size), (0.42 * size, -0.08 * size)], "#3a2418", 3
    )
    for x, tall in ((-0.2, 0.42), (0.02, 0.52), (0.22, 0.4)):
        patch(m, [(size * a, size * b) for a, b in ((x - 0.1, -0.08), (x + 0.12, -0.08), (x + 0.07, tall), (x - 0.05, tall))], "#f2ecd8", 3)
        patch(m, [(size * a, size * b) for a, b in ((x - 0.11, 0.12), (x + 0.12, 0.12), (x + 0.12, 0.15), (x - 0.11, 0.15))], "#5a3a20", 4)


def pictures(m):
    """On the wall above the gallery and its stairs, from the left to the right."""
    with on_wall(m, -1.78, TOP - 0.36), m.at(scale=0.92):
        arrow(m)
    with on_wall(m, -1.0, TOP - 0.38):
        scallops = [(x * by, z * by) for k, (x, z) in enumerate(oval(0.25, 0.31, 96)) for by in [1 + 0.033 * math.cos(math.tau * k / 6)]]
        framed(m, scallops, "#7a4a30", "#a4694a", "#2f6a4a", 0.08)
        for by, color in ((1, "#ebe4cc"), (0.84, "#c9a040"), (0.78, "#2f6a4a")):
            patch(m, oval(0.178 * by, 0.238 * by, 40), color, 3.6 - 3.4 * by)
        with m.at(0, -0.002):
            portrait(m, 0.37, "#6a3f9a")
        patch(m, [(-0.12, 0.09), (0.12, 0.09), (0.075, 0.2), (-0.075, 0.2)], "#e8b52e", 6)  # a yellow rain hat
        patch(m, [(-0.16, 0.075), (0.16, 0.075), (0.13, 0.1), (-0.13, 0.1)], "#c9941e", 7)
    with on_wall(m, -0.24, TOP - 0.37):
        x, z = framed(m, wavy(0.82, 0.48, 4, 2, 0.007), "#6e5228", "#a07c3e", "#e2cf9a", 0.05)
        for i in range(7):
            for k in range(4):
                if (i + k) % 2:
                    a, b = -x + i * 2 * x / 7, -z + k * z / 2
                    patch(m, [(a, b), (a + 2 * x / 7, b), (a + 2 * x / 7, b + z / 2), (a, b + z / 2)], "#cdb578", 1)
        patch(m, [(-x, -z * 0.5), (-x * 0.6, -z * 0.8), (-x * 0.1, -z * 0.55), (x * 0.3, -z), (-x, -z)], "#9ab8a4", 2)
        way = curve([(-0.27, 0, 0.02), (-0.14, 0, 0.1), (0.0, 0, 0.0), (0.12, 0, -0.06), (0.22, 0, 0.04)], 19)
        for (ax, _, az), (bx, _, bz) in itertools.pairwise(way[1:]):
            patch(m, oval(0.013, 0.013, 8, (ax + bx) / 2, (az + bz) / 2), "#b8402c", 3)
        for s in (-1, 1):
            patch(
                m,
                [(0.24 + a, 0.07 + b * s) for a, b in ((-0.05, -0.035), (-0.035, -0.05), (0.05, 0.035), (0.035, 0.05))][::s],
                "#c8321e",
                4 + s,
            )
        with m.at(-0.27, 0, -0.07):
            patch(
                m, [(p * math.sin(-k * math.pi / 8), p * math.cos(k * math.pi / 8)) for k, p in enumerate((0.075, 0.025) * 8)], "#4a3a22", 3
            )
    with on_wall(m, 0.82, TOP - 0.39):
        x, z = framed(m, wavy(1.08, 0.58, 5, 3, 0.014), GOLD, GOLD_LIGHT, "#ebe6d2")
        x, z = x - 0.045, z - 0.04
        patch(m, [(-x, -z), (x, -z), (x, z), (-x, z)], "#2f86bd", 0.5)
        patch(m, [(-x, z * 0.35), (x, z * 0.35), (x, z), (-x, z)], "#8fd0ee", 1)
        patch(m, [(-x, -z * 0.1), (-x * 0.1, z * 0.1), (x, 0.0), (x, z * 0.35), (-x, z * 0.35)], "#1f6aa8", 2)
        patch(m, [(-x * 0.5, -z), (x, -z), (x, z * 0.1), (x * 0.3, 0.02), (-x * 0.05, -z * 0.5)], "#f4f7fb", 3)
        patch(m, [(-x * 0.2, -z), (x, -z), (x, -z * 0.55), (x * 0.4, -z * 0.7)], "#c9d8ea", 4)
        for a, b, r in ((-0.05, -0.1, 0.05), (0.05, -0.12, 0.04), (-0.15, -0.13, 0.04)):
            patch(m, oval(r, r * 0.6, 9, a, b), "#5c6470", 5)
        with m.at(0, -0.006):
            tower(m, x * 0.58, -0.05, 0.2)
        plate(m, "OUR SHORE", -0.26, 0.34)
    with on_wall(m, 1.74, TOP - 0.38):
        x, z = framed(m, wavy(0.5, 0.58, 2, 3, 0.016), "#a48a46", "#d8c27a", "#7fb8b4")
        patch(m, [(-x, -z), (x, -z), (x, -z * 0.35), (-x, -z * 0.45)], "#3f7f9a", 0.5)
        portrait(m, 0.42, "#2f55a8")
        patch(m, [(-0.1, 0.0), (0.1, 0.0), (0.07, -0.12), (0, -0.16), (-0.07, -0.12)], "#e4e2de", 4)  # a white beard
        patch(m, [(-0.1, 0.1), (0.1, 0.1), (0.13, 0.17), (-0.13, 0.17)], "#23304a", 6)  # and a cap
        patch(m, [(-0.12, 0.085), (0.12, 0.085), (0.09, 0.108), (-0.09, 0.108)], "#e3c766", 7)
        plate(m, "THE KEEPER", -0.28, 0.3)
    with on_wall(m, 2.55, TOP - 0.55):
        porthole(m, 0.3)
    with on_wall(m, 3.15, 1.4):
        framed(m, oval(0.2, 0.2, 8), "#b9a878", "#e4d9b0", "#4f9fd0", 0.055)
        patch(m, [(-0.13, -0.05), (-0.07, -0.13), (0.07, -0.13), (0.13, -0.05)], "#1f5a8a", 1)
        ship(m, 0.22)
    with on_wall(m, 3.62, 1.28):
        framed(m, wavy(0.36, 0.24, 2, 1, 0.005), "#8a6a34", "#c9a65a", "#3f8fc4", 0.045)
        patch(m, oval(0.08, 0.04, 16, 0.01), "#e8b52e", 2)
        patch(m, [(-0.05, 0), (-0.12, -0.045), (-0.1, 0), (-0.12, 0.045)], "#c9941e", 1)
        patch(m, oval(0.009, 0.009, 8, 0.055, 0.008), "#1c1a20", 3)
        plate(m, "BUBBLES", -0.15, 0.2)
    with on_wall(m, 4.75, 1.2):
        x, z = framed(m, wavy(0.8, 0.86, 3, 3, 0.022), GOLD, GOLD_LIGHT, "#2f7ec0", 0.08)
        for a, b, r in ((-0.22, 0.2, 0.07), (-0.14, 0.23, 0.09), (0.2, 0.05, 0.06)):
            patch(m, oval(r, r * 0.55, 14, a, b), "#eef6fc", 1)
        patch(m, [(-x, -z), (x, -z), (x, -z * 0.45), (x * 0.2, -z * 0.3), (-x, -z * 0.6)], "#f4f7fb", 2)
        tower(m, 0.02, -0.25, 0.56)
    with on_wall(m, 5.75, 1.45):
        framed(m, oval(0.3, 0.36, 40), "#7a4a30", "#a4694a", "#d8a63a", 0.08)
        portrait(m, 0.46, "#c8443a")


def porthole(m, r):
    """A thick ring around a pane that lies deep in it."""
    deep = r * 0.55
    profile = [(1, 0), (1, 0.75), (0.95, 0.95), (0.86, 1), (0.74, 0.97), (0.67, 0.85), (0.65, 0.1), (0, 0.1)]
    with m.at(tilt=90):
        m.lathe([(r * a, deep * b) for a, b in profile], lambda face: "#d6d6ce" if face.normal.z > 0.2 else "#a9aaa4", sides=36)
        with m.at(z=deep * 0.1 + 0.001):
            m.cyl(r * 0.65, 0.004, "#8fa9b5", sides=32, material="glow")
    outer = [(math.radians(a), 0.55) for a in range(95, -36, -10)]
    inner = [(math.radians(a), 0.55 - 0.42 * math.sin(math.radians((a + 35) * 1.38))) for a in range(-25, 90, 10)]
    with m.at(0, -deep * 0.1 - 0.008):
        glare = [(r * by * math.cos(a), r * by * math.sin(a)) for a, by in (*outer, *inner)]
        m.slab(glare[::-1], 0.002, "#d3e6ed", material="glow")


def arrow(m):
    """Hangs from a nail, and points to the stairs up to the lamp."""
    outline = [(-0.4, -0.01), (-0.18, -0.2), (-0.18, -0.12), (0.34, -0.15), (0.32, 0.12), (-0.18, 0.11), (-0.18, 0.2)]
    m.tube([(-0.12, -0.03, 0.1), (0.05, -0.025, 0.28), (0.24, -0.03, 0.1)], 0.008, "#5e4a30", sides=5)
    with m.at(0.05, -0.02, 0.28):
        m.ball(0.018, "#8e9196", sides=8)
    with m.at(lean=4):
        with m.at(0, -0.045):
            m.slab(outline, 0.045, "#6e4630", back_face=True)
        with m.at(0, -0.055):
            m.slab(inset(outline, 0.028), 0.012, "#c49a72")
        with m.at(0.05, -0.062, -0.015):
            m.text("TO THE LAMP", 0.08, "#2a1a12", depth=0.006, bold=0.015, width=0.46)


# --- the band's things ---


def speaker_pole(m, high, size, more=(), **kw):
    """A loudspeaker on a steel post, with a loose red cable around that. `more` are smaller ones beside it: (x, z, size)."""
    m.box(0.24, 0.24, 0.022, "#7d7e84", bevel=0.008)
    for x, y in itertools.product((-0.09, 0.09), (-0.09, 0.09)):
        with m.at(x, y, 0.022):
            m.ball(0.01, "#3b3b40", scale=(1, 1, 0.5), sides=6)
    with m.at(z=0.02):
        m.box(0.13, 0.13, 0.025, "#8b8b90", top=(0.7, 0.7))
        upright(m, 0.07, 0.07, high, "#8b8b90")
        with m.at(0, -0.0355):
            upright(m, 0.02, 0.004, high, "#4a4b51")
    coil = []
    for k in range(41):
        t = k / 40
        a, r = 5 - 2.5 * math.tau * t, 0.068 + 0.02 * math.sin(t * 19)
        coil.append((r * math.cos(a), r * math.sin(a), 0.07 + (high - 0.09) * (t + 0.05 * math.sin(t * 14))))
    foot = curve([(0.17, -0.19, -0.004), (0.14, -0.15, 0.022), (0.08, -0.1, 0.034), coil[0]], 9)
    m.tube([*foot, *coil[1:]], 0.011, CABLE, sides=6)
    with m.at(0, -0.02, high):
        loudspeaker(m, size, **kw)
    for x, z, each in more:
        with m.at(x, 0.01, high + z, turn=x * 60):
            loudspeaker(m, each)


def cable(m, points):
    d.speaker_cable(m, [(x, y) for x, y, _ in curve([(*p, 0) for p in points], len(points) * 7)], CABLE)


def tape(m, x, y, turn):
    with m.at(x, y, 0.001, turn=turn):
        m.sheet(
            [[(-0.07, -0.03, 0), (0, -0.034, 0.02), (0.07, -0.03, 0)], [(-0.07, 0.03, 0), (0, 0.034, 0.02), (0.07, 0.03, 0)]], "#8b8d92"
        )


def drums(m, head="#3a2168", letters="#ffffff", brass="#d9cc84"):
    """The bass drum in front, two on top of it, one at each side, and two cymbals on stands."""

    def drum(r, h, shell="#c0222c"):
        m.cyl(r, h, shell, sides=20, smooth=True)
        for z in (-0.004, h - 0.012):
            with m.at(z=z):
                m.lathe([(r + 0.007, 0), (r + 0.007, 0.016), (r - 0.006, 0.02)], "#c9ccd2", sides=20, open_ends=(True, True))
        with m.at(z=h):
            m.cyl(r * 0.94, 0.004, "#f2efe8", sides=20)
        for k in range(6):
            a = math.tau * k / 6
            with m.at(r * math.cos(a), r * math.sin(a), h * 0.2):
                m.cyl(0.008, h * 0.6, "#dfe1e6", sides=5)

    def stand(h, spread=0.09):
        m.cyl(0.011, h, f.METAL, sides=7)
        for k in range(3):
            a = math.tau * k / 3 + 0.5
            m.tube([(spread * math.cos(a), spread * math.sin(a), 0.006), (0, 0, spread * 1.1)], 0.009, "#3a3a42", sides=5)

    with m.at(0, 0.02, 0.18, tilt=90):
        m.cyl(0.18, 0.2, "#c0222c", sides=28, smooth=True)
        for z in (0, 0.185):
            with m.at(z=z):
                m.lathe([(0.19, 0), (0.19, 0.025), (0.17, 0.028)], "#d9dbe0", sides=28, open_ends=(True, True))
        with m.at(z=0.2):
            m.cyl(0.17, 0.008, head, sides=28)
    with m.at(0, -0.19, 0.185, lean=6):
        m.text("BOOM!", 0.075, letters, depth=0.005, bold=0.02, width=0.27)
        with m.at(0, 0, -0.065):
            m.box(0.24, 0.005, 0.01, letters)
    for x in (-0.15, 0.15):
        m.tube([(x, -0.15, 0.1), (x * 1.35, -0.22, 0.005)], 0.009, "#3a3a42", sides=5)
    for x in (-0.13, 0.13):
        with m.at(x, 0.05, 0.36, tilt=25, lean=x * 60):
            drum(0.085, 0.09)
        m.tube([(x * 0.5, -0.05, 0.33), (x, 0.03, 0.38)], 0.01, f.METAL, sides=6)
    for x, shell in ((-0.28, "#c0222c"), (0.28, "#c9ccd2")):
        with m.at(x, 0.05):
            stand(0.2, 0.1)
            with m.at(z=0.2):
                drum(0.1, 0.09, shell)
    for x in (-0.43, 0.43):
        with m.at(x, 0.1, turn=40 * x):
            stand(0.52, 0.11)
            with m.at(z=0.52, lean=x * 22):
                m.lathe([(0.15, 0), (0.05, 0.016), (0.035, 0.034), (0, 0.036)], brass, sides=24)
            with m.at(z=0.55):
                m.ball(0.016, "#3a3a42", sides=8)


def microphone(m):
    """As high as a penguin's beak, with the cable around its stand."""
    m.lathe([(0.08, 0), (0.08, 0.012), (0.03, 0.028), (0, 0.03)], LEAD, sides=20)
    m.cyl(0.011, 0.25, "#6b6c72", sides=8)
    floor = -STAGE + 0.012
    way = [  # from the sand up onto the stage
        (1.0, -0.55, floor),
        (0.76, -0.1, floor),
        (0.72, 0.24, floor),
        (0.68, 0.31, -0.02),
        (0.6, 0.31, 0.006),
        (0.4, 0.2, 0.004),
        (0.3, 0.0, 0.004),
        (0.16, -0.14, 0.004),
        (0.06, -0.05, 0.02),
    ]
    coil = [(0.022 * math.cos(k * 0.8), 0.022 * math.sin(k * 0.8), 0.03 + 0.2 * k / 24) for k in range(25)]
    m.tube(
        [
            *((x, y, max(z, floor)) for x, y, z in curve(way, 30)),
            *coil,
        ],
        0.008,
        CABLE,
        sides=5,
    )
    with m.at(z=0.25, tilt=25):
        m.lathe([(0.012, 0), (0.024, 0.06), (0.03, 0.075), (0, 0.08)], LEAD, sides=12)
        with m.at(z=0.095):
            m.ball(0.036, "#c3c4ca", sides=14)
            m.lathe([(0.037, -0.006), (0.037, 0.006)], "#55565c", sides=14)


def grand_piano(m, colors=("#8d5a4a", "#5f362c", "#a87463", "#7a4a3a", "#bd826a"), kind="play", sits=0.56):
    """Keys toward -Y, with the spot of the player in front of them, `sits` from its middle. The colors are those of its wood, what is dark and
    light of it, the stick under its lid and the bench."""
    wood, dark, light, stick, bench = colors
    side = curve([(0.38, 0.06, 0), (0.34, 0.2, 0), (0.2, 0.3, 0), (0.1, 0.43, 0), (-0.06, 0.54, 0), (-0.24, 0.54, 0), (-0.38, 0.42, 0)], 22)
    body = [(-0.38, -0.2), (0.38, -0.2), *((x, y) for x, y, _ in side)]
    for x, y in ((-0.31, -0.15), (0.31, -0.15), (-0.17, 0.4)):
        with m.at(x, y):
            turned = [(0.034, 0), (0.05, 0.012), (0.05, 0.035), (0.028, 0.055), (0.034, 0.09), (0.06, 0.12), (0.06, 0.15), (0.04, 0.17)]
            m.lathe([*turned, (0.055, 0.19), (0.055, 0.21), (0, 0.21)], dark, sides=14)
    m.loft([[(x * k, y * k, z) for x, y in body] for k, z in ((0.95, 0.19), (1, 0.21), (1, 0.32), (0.985, 0.335))], wood)
    inner = inset(body, 0.03)
    m.loft([[(x, y, z) for x, y in inner] for z in (0.33, 0.337)], dark)
    m.loft([[(x, y, z) for x, y in inset(body, 0.055)] for z in (0.335, 0.341)], "#aaa39f")
    rim = [(x, y) for x, y, _ in side[::-1]]
    for k in range(11):  # its strings, from the front to the curved end
        x = -0.31 + k * 0.062
        end = max(ay + (by - ay) * (x - ax) / (bx - ax) for (ax, ay), (bx, by) in itertools.pairwise(rim) if ax <= x <= bx and bx > ax)
        bright = k in (3, 7)
        half = 0.006 if bright else 0.003
        m.sheet([[(x + s * half, y, 0.3425) for s in (-1, 1)] for y in (-0.13, end - 0.06)], "#efeae4" if bright else "#4a4442")
    with m.at(0, -0.26, 0.2):
        m.box(0.76, 0.15, 0.05, wood, bevel=0.012)
        for s in (-1, 1):
            with m.at(s * 0.355, 0, 0.04):
                m.box(0.05, 0.14, 0.055, wood, bevel=0.012)
        with m.at(0, 0, 0.05):
            count = 15
            for i in range(count):
                with m.at(-0.301 + i * 0.602 / (count - 1), -0.004):
                    m.box(0.04, 0.115, 0.014, "#f4f1e6", bevel=0.003)
            for i in range(count - 1):
                if i % 7 not in (2, 6):
                    with m.at(-0.2795 + i * 0.043, 0.018, 0.012):
                        m.box(0.022, 0.07, 0.014, "#1c1a20", bevel=0.003)
    with m.at(0, -0.17, 0.3):
        m.box(0.68, 0.03, 0.06, light, bevel=0.008)
    # The lid, propped open toward the audience.
    with m.at(-0.38, 0, 0.345, lean=-50), m.at(0.38):
        lid = [(-0.38, -0.12), (0.38, -0.12), *body[2:]]
        m.loft([[(x, y, z) for x, y in lid] for z in (0, 0.026)], wood)
        m.loft([[(x, y, z) for x, y in inset(lid, 0.05)] for z in (-0.004, 0.02)], light)
        gleam = curve([(-0.3, 0.36, 0), (-0.12, 0.38, 0), (0.06, 0.26, 0), (0.2, 0.08, 0), (0.3, -0.05, 0)], 14)
        thick = [0.045 * math.sin(math.pi * k / 13) for k in range(14)]
        m.sheet([[(x - side * by, y - side * by, 0.0275) for (x, y, _), by in zip(gleam, thick)] for side in (1, 0)], light)
    m.tube([(0.24, 0.02, 0.33), (0.06, 0.02, 0.83)], 0.017, stick, sides=8)
    with m.at(0, -0.1, 0.345, tilt=-18):
        m.box(0.3, 0.014, 0.03, dark, bevel=0.004)
        for s in (-1, 1):  # an open book of music
            with m.at(s * 0.062, -0.012, 0.012, turn=s * 10):
                m.box(0.122, 0.008, 0.16, "#f6f3e8")
                for k in range(4):
                    with m.at(0, -0.005, 0.035 + k * 0.032):
                        m.box(0.09, 0.002, 0.007, "#5a5560")
    with m.at(0, -sits):
        for x, y in itertools.product((-0.14, 0.14), (-0.07, 0.07)):
            with m.at(x, y):
                m.cyl(0.013, SEAT - 0.03, dark, top=0.02, sides=8)
        with m.at(z=SEAT - 0.045):
            m.box(0.34, 0.2, 0.03, dark, bevel=0.006)
            with m.at(z=0.015):
                m.box(0.35, 0.21, 0.03, bench, bevel=0.012)
        m.spot(kind, z=SEAT, turn=180)


def folding_chair(m):
    """Of bent tubes that open like an A below the seat, with a round back. Faces -Y."""
    frame, high = "#69635b", 0.165
    foot, hinge, bend = (-0.08, 0.012), (0.045, high), (0.115, 0.32)
    side = [(0.1, *bend), (0.092, 0.137, 0.375), (0.055, 0.15, 0.42)]
    bow = curve([*((-x, y, z) for x, y, z in side), (0, 0.153, 0.434), *side[::-1]], 19)
    m.tube([(-0.1, *foot), (-0.1, *hinge), *bow, (0.1, *hinge), (0.1, *foot)], 0.0145, frame, sides=8)
    for s in (-1, 1):
        m.tube([(s * 0.118, *hinge), (s * 0.118, 0.16, 0.012)], 0.0135, frame, sides=8)
        with m.at(s * 0.086, *hinge, lean=s * 90):
            m.cyl(0.012, 0.048, "#3a3633", sides=8)
    m.tube([(-0.118, 0.127, 0.07), (0.118, 0.127, 0.07)], 0.009, frame, sides=6)
    m.tube([(-0.1, -0.048, 0.06), (0.1, -0.048, 0.06)], 0.009, frame, sides=6)
    corner = [(0.085 + 0.03 * math.sin(a), -0.09 - 0.03 * math.cos(a)) for a in (math.pi / 2 * k / 4 for k in range(5))]
    seat = [*corner, (0.086, 0.085), (0.07, 0.1), (-0.07, 0.1), (-0.086, 0.085), *((-x, y) for x, y in corner[::-1])]
    layers = [(0.93, high - 0.032), (1, high - 0.024), (1, high - 0.006), (0.93, high), (0.6, high - 0.004)]
    m.loft([[(x * by, y * by, z) for x, y in seat] for by, z in layers], lambda face: "#b5ada0" if face.normal.z > 0.6 else "#79726a")
    # The panel fills the upper part of the bow.
    panel = [(x * 0.95, y, z) for x, y, z in bow if z > 0.335]
    low = [(x, y - 0.02, 0.33 + 0.02 * (1 - (x / 0.1) ** 2)) for x, y, z in panel]
    m.sheet([[(x, y - 0.006, z) for x, y, z in row] for row in (low, panel)], "#989084")
    m.sheet([[(x, y + 0.006, z) for x, y, z in row] for row in (panel, low)], "#847c72")
    m.spot("watch", y=-0.05, z=high)


def wooden_steps(m, w, count=3, run=0.13):
    """Up onto the stage, climbing toward +Y: a solid box of light wood, with one large board at each side."""
    rise = (STAGE - 0.004) / count
    long = run * count
    outline = [(0, 0), (long, 0), (long, rise * count - 0.02)]
    for i in reversed(range(count)):
        outline.append((run * i, rise * (i + 1) - 0.02))
        if i:
            outline.append((run * i, rise * i - 0.02))
    for i in range(count):
        with m.at(0, run * (i + 0.5)):
            m.box(w - 0.04, run, rise * (i + 1) - 0.02, "#b59b5c")
            with m.at(0, -0.003, rise * (i + 1) - 0.022):
                m.box(w + 0.004, run + 0.006, 0.022, WOOD[(i * 2 + 1) % 3], bevel=0.005)
                with m.at(z=0.022):
                    grained(m, w, run, "#8a6a34", i, 4, 1)
            with m.at(0, -run / 2 - 0.0005, rise * (i + 0.45), tilt=90):
                grained(m, w - 0.05, rise * 0.8, "#6e5526", i + 7, 2)
    for side in (-1, 1):
        with m.at(side * w / 2, turn=side * 90):
            m.slab([(y * side, z) for y, z in outline][::side], 0.024, WOOD[1])
            for k in range(6):  # curved lines, like the rings of a tree
                r, rings = 0.14 + k * 0.15, []
                for by in (-0.01, 0.01):
                    row = []
                    for a in (math.pi / 2 * t / 10 for t in range(11)):
                        y = max(0.01, long * (1 - (r + by) * math.cos(a)))
                        top = rise * (math.floor(y / run) + 1) - 0.03
                        row.append((side * y, -0.0015, min(top, max(0.01, STAGE * (r + by) * math.sin(a)))))
                    rings.append(row)
                m.sheet(rings if side > 0 else [row[::-1] for row in rings], "#a08244")


EDGE = curve(
    [
        (-2.3, 1.84, 0),
        (-1.85, 1.68, 0),
        (-1.38, 1.14, 0),
        (-1.08, 0.58, 0),
        (-1.05, 0, 0),
        (-1.32, -0.68, 0),
        (-1.95, -1.24, 0),
        (-3.2, -1.62, 0),
    ],
    130,
)
"""The edge of the stage, from the wall behind it to the wall at its side."""


def stage(m):
    """A platform with a pleated blue skirt, and a gray carpet with frayed edges that is worn in the middle."""
    behind = [(-3.19, -1.62), (-3.19, 0.2), (-3.05, 0.96), (-2.75, 1.46)]
    m.loft([[(x, y, z) for x, y in [*((x, y) for x, y, _ in EDGE[::-1]), *behind[::-1]]] for z in (0, STAGE - 0.04)], "#123263")

    def outward(points):
        """Each point with the way to its left, which is out of the stage."""
        for i, (x, y, *_) in enumerate(points):
            (ax, ay, *_), (bx, by, *_) = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
            length = math.hypot(bx - ax, by - ay)
            yield x, y, -(by - ay) / length, (bx - ax) / length

    def moved(points, by):
        """Points moved outward, each by a distance of its own."""
        return [(x + nx * by(k), y + ny * by(k)) for k, (x, y, nx, ny) in enumerate(outward(points))]

    waves = [math.sin(k * 1.15 + 0.6 * math.sin(k * 0.31)) for k in range(len(EDGE))]
    rows, folds = [], {}
    for z, much in ((0, 0.026), (0.12, 0.018), (STAGE - 0.03, 0.006)):
        row = moved(EDGE, lambda k, much=much: much * (1.2 + waves[k]))
        folds.update({(round(x, 4), round(y, 4)): wave for (x, y), wave in zip(row, waves)})
        rows.append([(x, y, z) for x, y in row[::-1]])

    def blue(point):
        fold = folds[round(point.x, 4), round(point.y, 4)]
        return mixed("#19386c", "#3268ae", (fold + 1) / 2)

    m.sheet(rows, blue, blend=True)

    def chance(k):
        """A number from 0 to 1 that is always the same for the same k."""
        return abs(math.sin(k * 12.9898) * 43758.5453) % 1

    fine = [tuple(p) for p in spaced(EDGE, 0.013)]
    frayed = moved(fine, lambda k: 0.026 + 0.02 * chance(k))
    m.loft([[(x, y, z) for x, y in [*frayed[::-1], *behind[::-1]]] for z in (STAGE - 0.035, STAGE)], DARK_CARPET)
    # Where many feet have been it is lighter, with a ragged border.
    front = moved(fine, lambda k: -0.1 - 0.05 * chance(k + 7) - 0.04 * math.sin(k * 0.07))
    front = [(x, y) for k, (x, y) in enumerate(front) if k % 2 and x > -2.7 and y < 1.02]
    inside = [front[-1], (-2.78, -1.0), (-2.6, -0.55), (-2.72, -0.2), (-2.2, 0.22), (-1.95, 0.3), (-1.78, 0.72), front[0]]
    border = [tuple(p) for p in spaced(curve([(x, y, 0) for x, y in inside], 40), 0.035)]
    border = moved(border, lambda k: 0.1 * (chance(k + 3) - 0.5) * (1 + (k % 5 == 0)))
    m.loft([[(x, y, z) for x, y in [*front, *border[1:-1]][::-1]] for z in (STAGE, STAGE + 0.002)], CARPET)
    for k in range(16):  # small holes
        x, y, r = -2.3 + 1.05 * chance(k * 3 + 1), -0.95 + 1.45 * chance(k * 5 + 2), 0.012 + 0.018 * chance(k + 40)
        if x < -1.4 - 0.6 * max(0, -y - 0.3):
            with m.at(x, y, STAGE + 0.002):
                m.loft([[(px, py, z) for px, py in oval(r * 1.25, r, 14)] for z in (0, 0.0015)], DARK_CARPET)

    strands = []
    for k, (x, y, nx, ny) in enumerate(outward(fine)):  # its fringe
        for i in range(3):
            aside = 1.4 * (chance(k * 3 + i) - 0.5)
            strands.append((x + nx * 0.02, y + ny * 0.02, STAGE + 0.001, math.atan2(ny, nx) + aside, 0.03 + 0.05 * chance(k + i * 50)))
    for k in range(800):  # and its pile
        (x, y, *_), far = fine[int(chance(k) * len(fine))], math.sqrt(chance(k + 0.3))
        strands.append((-2.7 + (x + 2.7) * far * 0.98, 0.1 + (y - 0.1) * far * 0.98, STAGE + 0.002, k, 0.02 + 0.02 * chance(k + 0.6)))
    fringe = 3 * len(fine)
    tufts(m, strands[:fringe], ("#565d67", "#68707b", "#7d8591"))
    tufts(m, strands[fringe:], ("#666d78", "#6b727d"), 0.004)


def tufts(m, strands, colors, wide=0.006):
    """Pointed strands of a carpet or of moss, each from (x, y, z), leaning that way (an angle), and so long."""
    faces = []
    for k, (x, y, z, way, long) in enumerate(strands):
        c, s = math.cos(way), math.sin(way)
        tip = (x + c * long, y + s * long, z + long * (0.15 + 0.3 * (k % 3)))
        faces.append((((x + s * wide, y - c * wide, z), tip, (x - s * wide, y + c * wide, z)), colors[k * 7 % len(colors)]))
    m.flakes(faces)


# --- from the sea ---


def plank(m, long, wide, thick, color, seed):
    """A sawn board along X with uneven edges and ends, and grain on top."""
    last = 8
    near = [(-long / 2 + long * k / last, -wide * (0.5 + 0.05 * math.sin(seed * 7 + k * 1.7))) for k in range(last + 1)]
    far = [(x, wide * (0.5 + 0.05 * math.sin(seed * 5 + k * 1.3))) for k, (x, _) in enumerate(near)]
    cut = 1 + 0.03 * math.sin(seed * 3.1)
    outline = [(x * cut, y) for x, y in (*near, *far[::-1])]
    layers = ((0.94, 0), (1, 0.008), (1, thick - 0.008), (0.94, thick))
    m.loft([[(x, y * by, z) for x, y in outline] for by, z in layers], color)
    with m.at(z=thick):
        grained(m, long * 0.94, wide * 0.85, mixed(color, "#3a2010", 0.35), round(seed * 100), 5, 1)


def crate(m, w, deep, h):
    """Of boards of different widths between rails, with a brace across its front and a thick lid that juts out."""
    m.box(w - 0.04, deep - 0.04, h - 0.03, "#5a4522")
    shades = ("#bdb26c", "#cfbf7c", "#dfcf8a", "#b3a862")
    for side, wide, away in ((0, w, deep), (90, deep, w), (-90, deep, w)):
        with m.at(turn=side), m.at(0, -away / 2):
            count = max(3, round(wide / 0.12))
            widths = [1 + 0.28 * math.sin(k * 2.4 + side + w * 9) for k in range(count)]
            x = -wide / 2
            for k, each in enumerate(widths):
                broad = wide * each / sum(widths)
                with m.at(x + broad / 2, 0.014, 0.02):
                    upright(m, broad - 0.007, 0.02, h - 0.05, shades[(k * 3 + (side > 0)) % 4])
                    with m.at(0, -0.0102, h / 2 - 0.02, tilt=90), m.at(turn=90):
                        grained(m, h * 0.8, broad * 0.8, "#6e5c26", k * 7 + side, 4, k % 2)
                x += broad
            m.box(wide + 0.02, 0.03, 0.07, shades[1], bevel=0.008)
            for s in (-1, 1):
                with m.at(s * (wide / 2 - 0.03), -0.016, 0.035):
                    m.ball(0.008, "#3b3630", sides=6)
            if side >= 0:  # the brace, from corner to corner
                tall = h - 0.13
                with m.at(0, -0.006, h / 2 + 0.02, lean=-math.degrees(math.atan2(tall, wide - 0.05))), m.at(z=-0.035):
                    m.box(math.hypot(tall, wide - 0.05), 0.024, 0.07, shades[2], bevel=0.006)
                    with m.at(0, -0.0125, 0.035, tilt=90):
                        grained(m, wide * 0.95, 0.05, "#7a6830", side, 3)
    # The lid: thin planks inside a frame of thick ones.
    for k in range(4):
        with m.at(0, (k - 1.5) * deep / 4, h - 0.025):
            plank(m, w, deep / 4 - 0.004, 0.03, ("#c99e67", "#b98d56")[k % 2], k + w)
    for s in (-1, 1):
        with m.at(0, s * (deep / 2 + 0.01), h - 0.03):
            plank(m, w + 0.11, 0.085, 0.052, ("#c2945a", "#cfa871")[s > 0], s + w * 3)
        with m.at(s * (w / 2 + 0.01), 0, h - 0.03, turn=90):
            plank(m, deep - 0.055, 0.085, 0.05, ("#d2b492", "#c2945a")[s > 0], s * 2 + w)


def bottled_ship(m):
    """A ship in a bottle that lies along X, its cork to the left."""
    with m.at(0.33, 0, 0.17, lean=-90):
        m.lathe(
            [
                (0, 0),
                (0.12, 0.004),
                (0.165, 0.05),
                (0.17, 0.12),
                (0.165, 0.36),
                (0.11, 0.46),
                (0.055, 0.51),
                (0.05, 0.6),
                (0.062, 0.605),
                (0.062, 0.63),
                (0.045, 0.63),
            ],
            "#a9d3df",
            sides=28,
            material="glass",
        )
        for start, wide in ((340, 9), (356, 4)):  # light on it, seen from the front
            edges = [math.radians(start + wide * k / 3) for k in range(4)]
            line = [(0.12, 0.15), (0.17, 0.2), (0.17, 0.34), (0.15, 0.4)] if wide > 5 else [(0.14, 0.171), (0.3, 0.171)]
            rows = [(r, z) if wide > 5 else (z, r) for r, z in line]
            m.sheet([[(r * 1.012 * math.cos(a), r * 1.012 * math.sin(a), z) for a in edges] for r, z in rows], "#f4fbfd", material="glow")
        with m.at(z=0.6):
            m.lathe([(0.044, 0), (0.05, 0.03), (0.055, 0.09), (0, 0.095)], "#b98a52", sides=14)
    with m.at(0.12, 0, 0.035):
        m.ball(0.12, "#2f7ec0", scale=(1.35, 0.9, 0.3), sides=18)  # its sea
        with m.at(z=0.025):
            m.loft(
                [
                    [
                        (x * k + dx, y * k, z)
                        for x, y in ((-0.1, 0), (-0.06, -0.035), (0.07, -0.035), (0.1, 0), (0.07, 0.035), (-0.06, 0.035))
                    ]
                    for k, z, dx in ((0.75, 0, 0), (1.05, 0.05, 0), (1.05, 0.06, 0))
                ],
                "#8a3a22",
            )
            for x, tall in ((-0.05, 0.13), (0.02, 0.17), (0.075, 0.12)):
                with m.at(x, 0, 0.05):
                    m.cyl(0.005, tall, "#4a2c18", sides=6)
                    m.sheet(
                        [
                            [(-0.012, -0.045, 0.03), (-0.012, 0.045, 0.03)],
                            [(-0.035, -0.045, tall * 0.55), (-0.035, 0.045, tall * 0.55)],
                            [(-0.008, -0.03, tall * 0.92), (-0.008, 0.03, tall * 0.92)],
                        ][::-1],
                        "#fff6dc",
                    )


def buoy(m, number, size=1.0, facing=0.0):
    """Of green iron: a drum with a wide belt, a bell above it with rivets, a small block on a stem, and its number."""
    green, dark, light = "#0f9427", "#0a4a1c", "#3abf55"
    with m.at(scale=size), m.at(turn=facing):
        m.lathe([(0.13, 0), (0.155, 0.02), (0.165, 0.18), (0.17, 0.2)], green, sides=30)
        with m.at(z=0.02):
            m.lathe([(0.156, 0), (0.163, 0.006), (0.163, 0.014), (0.157, 0.02)], dark, sides=30, open_ends=(True, True))
        m.lathe([(0.17, 0.176), (0.208, 0.176), (0.208, 0.194), (0.17, 0.194)], dark, sides=30)
        belt = [(0.17, 0.19), (0.21, 0.192), (0.217, 0.215), (0.215, 0.245), (0.2, 0.262), (0.17, 0.266)]
        m.lathe(belt, lambda face: light if face.normal.z > 0.6 else green, sides=30)
        bell = [(0.186, 0.262), (0.183, 0.3), (0.17, 0.36), (0.148, 0.415), (0.115, 0.465), (0.07, 0.507), (0.03, 0.528), (0, 0.53)]
        m.lathe(bell, green, sides=30)
        above = [(0.187, 0.29), (0.178, 0.335), (0.162, 0.383), (0.137, 0.432), (0.1, 0.48)]
        for around, places in ((40, above), (-30, [(0.159, 0.055), (0.163, 0.095), (0.166, 0.135)])):  # rivets
            for r, z in places:
                with m.at(turn=around), m.at(0, -r, z):
                    m.ball(0.009, dark, sides=6)
        with m.at(z=0.52):
            m.cyl(0.022, 0.09, green, sides=10, smooth=True)
            with m.at(z=0.08):
                m.box(0.105, 0.09, 0.085, light, bevel=0.006, top=(0.5, 0.5))
                with m.at(z=0.095):
                    m.ball(0.02, light, sides=10)
        shine = [(0.1885, 0.27), (0.1845, 0.3), (0.172, 0.36), (0.15, 0.415), (0.117, 0.465)]
        angles = [math.radians(t) for t in range(204, 238, 6)]
        m.sheet([[(r * math.cos(a), r * math.sin(a), z) for a in angles] for r, z in shine], light)
        with m.at(0.02, -0.177, 0.355, tilt=-17):
            m.text(number, 0.115, "#ffffff", depth=0.012, bold=0.03)


def ships_wheel(m):
    """Stands on its handles and leans back; its middle is the origin."""
    brown, light = "#8f4a26", "#ad6638"
    with m.at(tilt=90):
        for r, thick, high, color in ((0.27, 0.036, 0.034, brown), (0.27, 0.02, 0.041, light), (0.05, 0.025, 0.04, brown)):
            profile = [(r - thick, -high), (r + thick, -high), (r + thick, high), (r - thick, high), (r - thick, -high)]
            m.lathe(profile, color, sides=36, smooth=False, open_ends=(True, True))
        m.lathe([(0, -0.045), (0.04, -0.045), (0.04, 0.045), (0.022, 0.062), (0, 0.062)], light, sides=18)
        for k in range(8):
            with m.at(turn=k * 45 + 10), m.at(lean=90):
                m.lathe([(0.012, 0.04), (0.013, 0.09), (0.02, 0.13), (0.021, 0.16), (0.012, 0.19), (0.014, 0.25)], brown, sides=10)
                m.lathe([(0.02, 0.3), (0.03, 0.308), (0.03, 0.322), (0.02, 0.33)], light, sides=12)
                handle = [(0.017, 0.32), (0.019, 0.345), (0.031, 0.385), (0.029, 0.42), (0.018, 0.44), (0, 0.444)]
                m.lathe(handle, brown, sides=10)


def net(m, at, across, up, color, shade, r=0.012, knots=False):
    """Ropes that bend from one crossing to the next, in diamonds inside a thicker rope. `at` tells where something is, so far
    across and up, both from 0 to 1."""
    fine = 5 if knots else 4
    for way in (1, -1):
        for start in range(-up, across):
            points = []
            for t in (j / fine for j in range(fine * up + 1)):
                if 0 <= start + t <= across:
                    aside = 0.09 * (-1) ** start * math.sin(math.tau * t)
                    a, b = (min(max(share, 0), 1) for share in ((start + t + aside) / across, (t - aside) / up))
                    points.append(at(a if way > 0 else 1 - a, b))
            if len(points) > 1:
                m.tube(points, r, color if way > 0 else shade, sides=5 if knots else 4)
    if knots:
        for i, k in itertools.product(range(1, 2 * across), range(1, 2 * up)):
            if (i + k) % 2 == 0:
                with m.at(*at(i / 2 / across, k / 2 / up)):
                    m.ball(r * 1.6, color, scale=(1, 1, 0.8), sides=6)
    for side in (0, 1):
        m.tube([at(k / 16, side) for k in range(17)], r * 1.35, color, sides=6)
        m.tube([at(side, k / 8) for k in range(9)], r * 1.35, color, sides=6)


def draped_net(m):
    """A fine net thrown over something, with folds that fan out on the floor."""
    wide, deep = 0.4, 0.31

    def fold(angle):
        return math.sin(angle * 7 + 0.7) + 0.6 * math.sin(angle * 4 + 2)

    def place(angle, out):
        """A point of it, from its middle: which way, and how far out from there, 0 to 1."""
        x, y = out * math.cos(angle), out * math.sin(angle)
        bump = 1 + 0.45 * noise.noise(Vector((2.2 * x, 2.2 * y, 1.7)))
        heap = (0.5 + 0.5 * math.cos(math.pi * min(1, out / 0.9))) ** 0.7
        lift = 0.36 * heap * bump + 0.075 * (1 + fold(angle)) * out * (1 - out)
        by = 1 + 0.09 * fold(angle) * out
        return wide * x * by, deep * y * by, 0.008 + lift

    def cloth(point):
        """Darker in its folds."""
        x, y = point.x / wide, point.y / deep
        return mixed("#a19d9a", "#ece8e3", 0.6 + 0.28 * fold(math.atan2(y, x)) * min(1, math.hypot(x, y) * 1.6))

    m.sheet([[place(math.tau * k / 64, 1 - j / 13 * 0.97) for k in range(65)] for j in range(14)], cloth, blend=True)

    def onto(x, y):
        """Lifts a point of the ground plan onto it, if it is that large there."""
        angle, far = math.atan2(y / deep, x / wide), math.hypot(x / wide, y / deep)
        low, high = 0.0, 1.0
        for _ in range(14):
            middle = (low + high) / 2
            low, high = (middle, high) if middle * (1 + 0.09 * fold(angle) * middle) < far else (low, middle)
        return (x, y, place(angle, low)[2] + 0.005 + 0.012 * low) if low < 0.996 else None

    for k in range(-8, 9):
        for along in (0, 1):
            line = []
            for t in range(-16, 17):
                p, q = k * 0.05 + 0.012 * math.sin(t * 0.5 + k), t * 0.029
                line.append(onto(*((p, q) if along else (q, p))))
            line = [point for point in line if point]
            if len(line) > 2:
                m.tube(line, 0.005, "#2f2e32", sides=4)


def lobster_trap(m):
    """A basket of slats, wider at the top, with a pale net between them."""
    m.lathe([(0.1, 0.01), (0.142, 0.3), (0.13, 0.305), (0.09, 0.16), (0, 0.15)], "#cfccc5", sides=20)
    for a in (math.tau * k / 14 for k in range(14)):
        for lean in (-0.5, 0.5):
            steps = [(t, 0.104 + 0.042 * t, a + lean * t) for t in (0, 0.33, 0.67, 1)]
            m.tube([(r * math.cos(b), r * math.sin(b), 0.015 + 0.285 * t) for t, r, b in steps], 0.0035, "#26242a", sides=4)
    for a in (math.tau * k / 9 for k in range(9)):
        m.tube([(0.112 * math.cos(a), 0.112 * math.sin(a), 0), (0.158 * math.cos(a), 0.158 * math.sin(a), 0.32)], 0.011, "#947f6a", sides=6)
    for r, z in ((0.115, 0.01), (0.158, 0.31)):
        with m.at(z=z - 0.012):
            m.ring(r, 0.015, "#a8937c")


def ship_lantern(m):
    """Hangs on a bracket on a wall facing -Y; the origin is on that wall."""
    green, dark = "#2a8060", "#1a4f3c"
    with m.at(0, -0.012, -0.3):
        m.box(0.09, 0.024, 0.34, green, bevel=0.006)
    m.tube([(0, 0, 0), (0, -0.09, 0.012), (0, -0.15, -0.01)], 0.014, green, sides=8)
    with m.at(0, -0.15, -0.01, scale=0.85):
        m.tube([(0, 0, 0), (0, 0, -0.07)], 0.009, dark, sides=6)
        with m.at(z=-0.2):
            m.lathe([(0.115, 0), (0.12, 0.012), (0.1, 0.05), (0.075, 0.1), (0.03, 0.13), (0, 0.135)], green, sides=20)
        with m.at(z=-0.235):
            m.lathe([(0.135, 0), (0.14, 0.012), (0.135, 0.036), (0.1, 0.04)], green, sides=20)
        with m.at(z=-0.5):
            m.lathe([(0.092, 0), (0.092, 0.265)], "#e6ecea", sides=18, material="glass", open_ends=(True, True))
            flame = [(0, 0), (0.024, 0.01), (0.034, 0.04), (0.026, 0.08), (0.012, 0.115), (0, 0.13)]
            m.lathe(flame, "#ffe27a", sides=12, material="glow")
            m.lamp(0, 0, 0.06, strength=1.1, reach=0.9)
            for k in range(6):
                with m.at(turn=k * 60 + 30), m.at(0, -0.1):
                    m.box(0.022, 0.014, 0.27, green, bevel=0.003)
        with m.at(z=-0.545):
            m.lathe([(0.11, 0), (0.14, 0.012), (0.14, 0.034), (0.105, 0.05), (0, 0.05)], green, sides=20)
        for z in (-0.217, -0.522):
            for a in (math.tau * k / 12 for k in range(12)):
                with m.at(0.14 * math.cos(a), 0.14 * math.sin(a), z):
                    m.ball(0.0075, dark, sides=6)


def anchor(m):
    """Leans on a wall behind the origin."""
    with m.at(z=0.05, tilt=-10, lean=-50):
        m.tube([(0, 0, 0.02), (0, 0, 0.5)], 0.022, "#7c838f", sides=8)
        m.tube(curve([(-0.19, 0, 0.19), (-0.12, 0, 0.06), (0, 0, 0.01), (0.12, 0, 0.06), (0.19, 0, 0.19)], 13), 0.026, "#7c838f", sides=8)
        for s in (-1, 1):
            with m.at(s * 0.19, 0, 0.17):
                m.loft([[(-0.05, -0.012, 0), (0.05, -0.012, 0), (0.05, 0.012, 0), (-0.05, 0.012, 0)], [(s * 0.012, 0, 0.09)]], "#8f96a2")
        m.tube([(-0.11, 0, 0.41), (0.11, 0, 0.41)], 0.018, "#8f96a2", sides=8)
        with m.at(0, 0.012, 0.545, tilt=90):
            m.ring(0.04, 0.011, "#8f96a2")


def instrument_trunk(m):
    """A blue trunk full of instruments that anybody may borrow."""
    blue, dark = "#0a4180", "#082c58"
    w, deep, h = 0.52, 0.34, 0.26
    for y in (-deep / 2 + 0.015, deep / 2 - 0.015):
        with m.at(0, y):
            m.box(w, 0.03, h, blue)
    for x in (-w / 2 + 0.015, w / 2 - 0.015):
        with m.at(x):
            m.box(0.03, deep, h, blue)
    m.box(w - 0.02, deep - 0.02, 0.1, dark)
    for z in (0.0, h - 0.02):  # rails, with a cap on each corner
        for y in (-deep / 2, deep / 2):
            with m.at(0, y, z):
                m.box(w, 0.02, 0.024, "#8b98a8", bevel=0.004)
        for x in (-w / 2, w / 2):
            with m.at(x, 0, z):
                m.box(0.02, deep, 0.024, "#8b98a8", bevel=0.004)
        for x, y in itertools.product((-w / 2, w / 2), (-deep / 2, deep / 2)):
            with m.at(x, y, z - 0.008 * (z > 0)):
                m.box(0.062, 0.062, 0.05, "#c9ced4", bevel=0.012)
    for x, y in itertools.product((-w / 2, w / 2), (-deep / 2, deep / 2)):
        with m.at(x, y):
            m.box(0.022, 0.022, h, "#8b98a8", bevel=0.004)
    for text, z in (("PLAY A TUNE", 0.165), ("ON ME!", 0.085)):
        with m.at(0, -deep / 2 - 0.002, z, lean=3):
            m.text(text, 0.045, "#f2f6fb", depth=0.004, bold=0.015)
    with m.at(0.13, 0.02, 0.12, tilt=12, lean=-12):  # a horn
        m.lathe(
            [
                (0.045, 0),
                (0.045, 0.14),
                (0.07, 0.2),
                (0.12, 0.27),
                (0.17, 0.31),
                (0.175, 0.32),
                (0.16, 0.318),
                (0.1, 0.27),
                (0.04, 0.2),
                (0, 0.19),
            ],
            "#f0cb1c",
            sides=26,
        )
        m.tube(curve([(-0.04, 0, 0.12), (-0.13, 0, 0.1), (-0.15, 0, 0.2), (-0.08, 0, 0.24)], 12), 0.017, "#c9a012", sides=8)
    with m.at(-0.09, 0.08, 0.31, lean=-86, scale=0.75):
        guitar.build(m)
    with m.at(-0.03, -0.07, 0.06, tilt=-12, lean=-10):  # and a guitar of wood
        m.slab(
            [(x * (1 - 0.12 * math.cos(2 * k * math.tau / 24)), z) for k, (x, z) in enumerate(oval(0.09, 0.14, 24, 0, 0.16))],
            0.05,
            "#d9a866",
            back_face=True,
        )
        with m.at(0, -0.003, 0.19, tilt=90):
            m.cyl(0.026, 0.003, "#4a2c18", sides=14)
        with m.at(0, -0.006, 0.2):
            m.box(0.026, 0.016, 0.3, "#6e4a28")
            with m.at(z=0.29):
                m.box(0.042, 0.018, 0.07, "#4a2c18", bevel=0.005)


def rope(m, points, r=0.017, frayed=(True, True)):
    """Three strands twisted around each other along points on the floor, frayed at both ends unless told otherwise. Where it crosses
    itself, a point has a height too."""
    path = list(spaced(curve([(x, y, *(z or [r])) for x, y, *z in points], len(points) * 12), 0.013))
    ways = [(path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]).normalized() for k in range(len(path))]
    up = Vector((0, 0, 1))
    for strand, color in enumerate(("#b7a470", "#a08b57", "#c9b682")):
        line = []
        for k, (point, way) in enumerate(zip(path, ways)):
            a = k * 0.42 + strand * math.tau / 3
            line.append(tuple(point + (way.cross(up).normalized() * math.cos(a) + up * math.sin(a)) * r * 0.55))
        m.tube(line, r * 0.62, color, sides=4)
    for end, way in itertools.compress(((path[0], -ways[0]), (path[-1], ways[-1])), frayed):
        for side in (-0.8, -0.3, 0.3, 0.8):
            m.tube([tuple(end), tuple(end + (way + way.cross(up) * side) * 0.045 - up * r * 0.6)], r * 0.3, "#c9b682", sides=5)


def moss(m, w, d):
    """A lumpy mat of moss, or one that has been there for long."""

    def edge(a):
        """A point of a rectangle with very round corners."""
        c, s = math.cos(a), math.sin(a)
        return w / 2 * math.copysign(abs(c) ** 0.45, c), d / 2 * math.copysign(abs(s) ** 0.45, s)

    around = [edge(math.tau * k / 60) for k in range(60)]
    rings = []
    for by, high in ((1, 0), (1, 0.007), (0.94, 0.017), (0.75, 0.02), (0.45, 0.021), (0.15, 0.021)):
        rough = [by * (1 + 0.03 * math.sin(k * 1.7) + 0.035 * math.sin(k * 5.1)) for k in range(60)]
        ring = [(x * each, y * each) for (x, y), each in zip(around, rough)]
        rings.append([(x, y, high * (0.9 + 0.65 * noise.noise(Vector((x * 9, y * 9, 0.4))))) for x, y in ring])

    def green(point):
        far = max(abs(point.x) / w, abs(point.y) / d) * 2 + 0.25 * noise.noise(Vector((point.x * 12, point.y * 12, 2)))
        return "#8f9a5c" if far > 0.8 else "#a9b472" if far > 0.5 else "#bcc586"

    m.loft(rings, green, blend=True, smooth=True)
    luck, blades = Random(3), []
    for _ in range(1000):
        a, b = luck.uniform(-1, 1), luck.uniform(-1, 1)
        far = (abs(a) ** 4.4 + abs(b) ** 4.4) ** (1 / 4.4)
        if far < 1:
            z = 0.004 + 0.018 * min(1, 5 * (1 - far))
            blades.append((a * w / 2, b * d / 2, z, luck.uniform(0, math.tau), luck.uniform(0.02, 0.045)))
    tufts(m, blades, ("#8f9a5c", "#bcc586", "#7c884a", "#a9b472", "#ccd498"))
    for x, y, z, *_ in blades[::28]:
        with m.at(x * 0.95, y * 0.95, z):
            m.ball(0.006, "#3a4220", sides=5)


def telescope(m):
    """On three legs, looking toward -Y."""
    for k in range(3):
        a = math.tau * k / 3 + 0.5
        m.tube([(0.02 * math.cos(a), 0.02 * math.sin(a), 0.27), (0.11 * math.cos(a), 0.11 * math.sin(a), 0)], 0.012, f.WOOD, sides=6)
    narrow = [(0, 0), (0.024, 0), (0.024, 0.09), (0.032, 0.095), (0.032, 0.2)]
    with m.at(z=0.29, tilt=96), m.at(z=-0.16):
        m.lathe([*narrow, (0.042, 0.205), (0.046, 0.33), (0.05, 0.335), (0.05, 0.355), (0, 0.35)], f.GOLD, sides=16)


def cabinet(m):
    """An iron locker with a vent on the wall behind the stage."""
    m.box(0.42, 0.07, 0.56, "#5b5b60", bevel=0.02)
    with m.at(0, -0.035, 0.035):
        m.box(0.35, 0.025, 0.49, "#717176", bevel=0.014)
    for k in range(4):
        with m.at(-0.02, -0.05, 0.33 + k * 0.038):
            m.box(0.18, 0.012, 0.014, "#2f2f34")
    with m.at(0.14, -0.05, 0.2):
        m.box(0.022, 0.03, 0.08, "#a8a9ae", bevel=0.006)


def build(m):
    with m.at(z=-0.1):
        m.box(W, D, 0.098, "#cdbf8c")

    def sand(point):
        """Darker toward the walls."""
        far = math.hypot((point.x - 0.4) / 3.4, (point.y + 0.4) / 2.6) + 0.1 * noise.noise(Vector((point.x, point.y, 0)))
        return mixed("#ddd4a4", "#c6bb84", (far - 0.6) / 0.5)

    m.sheet([[(-W / 2 + W * i / 24, -D / 2 + D * k / 18, 0) for i in range(25)] for k in range(19)], sand, blend=True)
    for z, x, y, rx, ry, inner, color in ((0.0015, 0.6, -0.5, 2.52, 1.6, 5, "#e3daac"), (0.003, 0.9, -0.65, 1.9, 1.2, 0, "#ebe5c2")):
        # Light on it, a paler patch on another.
        around = [(1 + 0.06 * math.sin(3 * a + z * 900) + 0.03 * math.sin(5 * a), a) for a in (math.tau * k / 48 for k in range(49))]
        m.sheet(
            [
                [(x + rx * by * k * math.cos(a), y + ry * by * k * math.sin(a), z) for by, a in around]
                for k in [i / 9 + 0.001 for i in range(9, inner - 1, -1)]
            ],
            color,
        )
    round_walls(m)
    front_door(m)
    gallery(m)
    pictures(m)
    m.aisle(
        (DOOR + 0.02, 1.5),
        (-0.35, 0.75),
        (0.01, 0.25),  # far enough from the seats for a tuba
        (0.05, -0.45),
        (0.05, -1.1),
        (0.05, -1.62),
        (1.02, -1.62),
        (2.0, -1.45),
        (2.7, -0.75),
        *((*gallery_at(s)[:2], level(s)) for s in (4.25, 3.3, 2.95, 2.5, 2.0)),
        *((*gallery_at(s, -0.12)[:2], UP) for s in (1.5, 0.7, 0)),
    )
    m.way_to("beacon", *gallery_at(-2.35)[:2], level(-2.35) + 0.25)
    for s, out, turn in ((-0.42, -0.08, -55), (0.95, 0.17, -35)):  # both look down on the band, one with a telescope
        x, y, turned = gallery_at(s, out)
        m.spot("lookout", x, y, UP, turn=turned + turn)
    x, y, _ = gallery_at(-0.68, 0.09)
    with m.at(x, y, UP, turn=-55):
        telescope(m)

    stage(m)
    for x, y, turn, count, run in ((-0.83, 0.99, 114, 3, 0.13), (-1.877, -1.725, 27, 4, 0.11)):
        with m.at(x, y, turn=turn):
            wooden_steps(m, 0.52, count, run)
    m.stairs("back", (-0.62, 1.08), (-1.0, 0.91, 0.19), (-1.21, 0.82, STAGE))
    front = (-0.1, -2.09), (-1.72, -2.03), (-1.97, -1.55, 0.19), (-2.07, -1.35, STAGE)
    m.stairs("front", *front)
    m.stairs("left", *front, (-2.85, -1.1, STAGE))  # around the tuba, to the guitar at the wall
    with m.at(-2.4, 0.47, STAGE, turn=15):
        drums(m)
    with m.at(-2.47, 0.78, STAGE):  # the drummer stands higher, to reach them
        m.lathe([(0.2, 0), (0.21, 0.015), (0.21, 0.1), (0.2, 0.12), (0, 0.12)], "#3b3947", sides=24)
        m.spot("drum", z=0.12, turn=15)
    m.spot("sing", -1.8, -0.3, STAGE, turn=50)
    m.spot("guitar", -1.42, 0.1, STAGE, turn=60)
    m.spot("guitar", -2.85, -0.28, STAGE, turn=25)
    m.spot("tuba", -2.25, -0.62, STAGE, turn=30)
    m.spot("maracas", -2.15, 0.02, STAGE, turn=40)
    with m.at(-1.64, -0.4, STAGE):
        microphone(m)
    with m.at(-2.86, 0.86, STAGE, turn=38):
        speaker_pole(m, 0.5, 0.44, ((-0.24, 0.06, 0.27), (0.24, 0.12, 0.27)), cones=((0.74, 0.17), (0.41, 0.11), (0.17, 0.11)))
    with m.at(-2.2, 1.32, STAGE, turn=18):
        speaker_pole(m, 0.5, 0.34)
    with m.at(0.06, 1.2, turn=8):
        speaker_pole(m, 0.76, 0.38)
    with m.at(-2.93, -1.92, turn=35):
        m.box(0.46, 0.4, 0.2, "#4a4856", bevel=0.02)
        for x, y in itertools.product((-0.215, 0.215), (-0.185, 0.185)):
            with m.at(x, y, 0.15):
                m.box(0.05, 0.05, 0.055, "#8d8a99", bevel=0.01)
        with m.at(0, -0.205, 0.1):
            m.box(0.15, 0.014, 0.045, "#2a2832", bevel=0.005)
        with m.at(z=0.2):
            loudspeaker(m, 0.42)
    cable(m, [(-2.85, -2.02), (-2.5, -2.05), (-2.27, -1.92), (-2.35, -1.72), (-2.6, -1.35)])
    cable(m, [(0.25, 1.036), (0.34, 0.95), (0.5, 0.9), (0.85, 0.93), (1.15, 1.0), (1.32, 1.25)])
    with m.at(z=STAGE):
        cable(m, [(-1.98, 1.19), (-2.03, 1.04), (-2.18, 0.97), (-2.35, 0.86)])
    tape(m, 0.42, 0.9, 80)
    tape(m, -2.33, -1.95, 40)
    with m.at(-0.88, -1.02, turn=-8, scale=1.05):
        grand_piano(m)

    for x, y, turn in (
        (0.62, 0.22, -78),
        (0.66, -0.42, -72),
        (0.55, -1.12, -84),
        (1.46, 0.16, -74),
        (1.54, -0.45, -80),
        (1.46, -1.05, -70),
    ):
        with m.at(x, y, turn=turn):  # for the audience
            folding_chair(m)
    m.side_way("seats", (1.08, -1.1), (1.08, -0.5), (1.08, 0.1))
    m.side_way("first", (0.2, 0.25))  # to the seat in front, from the aisle
    for x, y in ((-0.5, -0.12), (-0.6, 0.45)):  # those who dance to it
        m.spot("dance", x, y, turn=-80)
    with m.at(2.14, -1.88):
        d.chat(m)

    # What the sea has brought, against the wall and under the stairs.
    with m.at(0.69, 1.36, turn=28):
        crate(m, 0.68, 0.5, 0.5)
        with m.at(-0.02, 0, 0.517):
            bottled_ship(m)
    with m.at(0.04, 1.6):
        buoy(m, "8", 1.05, -24)
    with m.at(1.94, 0.7, turn=30):
        crate(m, 0.44, 0.38, 0.32)
        with m.at(z=0.337, turn=-30):
            buoy(m, "7", 0.95, -22)
    with m.at(1.3, 1.16, turn=-10):
        draped_net(m)
    with m.at(1.8, 1.19, 0.43, turn=-22, tilt=-12):
        ships_wheel(m)
    with m.at(1.6, 0.88):
        d.bucket(m, r=0.075)
    with m.at(2.0, 0.1, turn=-26):
        instrument_trunk(m)
    rope(
        m,
        [(0.98, 0.72), (1.1, 0.68), (1.24, 0.72), (1.3, 0.81), (1.21, 0.86), (1.18, 0.76, 0.05), (1.28, 0.66), (1.42, 0.68), (1.52, 0.76)],
    )
    rope(
        m,
        [
            (0.32, 1.02),
            (0.44, 0.99),
            (0.56, 0.91),
            (0.65, 0.93),
            (0.61, 0.98, 0.05),
            (0.56, 0.91, 0.05),
            (0.7, 0.86),
            (0.82, 0.88),
            (0.88, 0.96),
        ],
    )
    with on_wall(m, -0.3, 0, 0.17, BELOW):
        lobster_trap(m)
    with on_wall(m, -0.42, 0.93, 0, BELOW):
        ship_lantern(m)
    net(m, lambda a, b: (*on_line(BELOW, 1.2 + a * 0.72, 0.03)[:2], 0.08 + b * 0.98), 5, 6, ROPE, ROPE_DARK, 0.015, knots=True)

    def under_stairs(a, b):
        s = 1.95 + a * 1.95
        return (*gallery_at(s, reach(s) - 0.05)[:2], 0.02 + b * (level(s) - 0.16))

    net(m, under_stairs, 9, 4, ROPE, ROPE_DARK, 0.015, knots=True)
    with on_wall(m, -2.8, STAGE + 0.12):
        cabinet(m)
    with on_wall(m, -1.63, 0.62, 0.03, BELOW):
        d.life_ring(m)
    with on_wall(m, -1.42, 0, 0.2, BELOW):
        anchor(m)

    def gray_net(a, b):
        s = -3.93 - a * 1.27  # beside the loudspeaker
        top = 1.35 - 0.16 * abs(math.sin(a * 2 * math.pi))
        return (*on_line(WALL, s, 0.045 + 0.02 * math.sin(a * 9))[:2], 0.3 + b * (top - 0.3))

    net(m, gray_net, 8, 8, "#8f8a86", "#767170", 0.009)
    with on_wall(m, -5.75, 1.25, 0.03):  # a pair of oars
        for lean in (-52, 52):
            with m.at(0, -0.012 if lean > 0 else -0.045, lean=lean), m.at(z=-0.55):
                m.cyl(0.018, 0.95, WOOD[0], sides=8, smooth=True)
                with m.at(z=0.72):
                    m.loft(
                        [
                            [(x * k, y, z) for x, y in ((-0.075, -0.01), (0.075, -0.01), (0.075, 0.01), (-0.075, 0.01))]
                            for k, z in ((0.25, 0), (1, 0.12), (1, 0.34), (0.8, 0.4))
                        ],
                        "#c8bfa6",
                    )
                    with m.at(z=0.2):
                        m.box(0.152, 0.024, 0.07, "#2f5f9a")
    with m.at(-0.5, 1.38, turn=-5):
        moss(m, 0.7, 0.34)
