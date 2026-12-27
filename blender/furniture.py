"""Pieces for the rooms inside buildings.

A room is an open box: the back wall is at +Y, and the front and the ceiling are left out so the camera can
look in. Rooms are enlarged once they are built (ROOM_SCALE in build_all.py), so next to the sizes in these
scripts a penguin is 0.3 tall. Seats and tables share fixed heights, which the game relies on to put food on
tables. `spot` marks a place where a penguin does something, and the furniture carries its own.
"""

import itertools
import math
from typing import Literal, NamedTuple

from lib import inset

SEAT = 0.14
TABLE = 0.3
WALL_THICK = 0.12
# The usual size of a room.
W, D, H = 6.4, 4.4, 1.9

WOOD = "#8a5a34"
WOOD_DARK = "#5e3a22"
WOOD_LIGHT = "#b98350"
METAL = "#8d939c"
METAL_DARK = "#565c66"
GOLD = "#d9a83a"
PAPER = "#f4efe0"
OUTSIDE = "#cfeafa"


# --- the box itself ---


def flat(m, w, d, color):
    """A rectangle lying on the floor. It has no side walls, which can shimmer through something thin on top."""
    m.sheet([[(-w / 2, y, 0), (w / 2, y, 0)] for y in (-d / 2, d / 2)], color)


def floor(m, colors, tile=0.5, planks=False):
    """Checkered tiles, or boards that run away from the camera."""
    with m.at(z=-0.1):
        m.box(W, D, 0.098, colors[0])
    if planks:
        count = round(W / tile)
        for i in range(count):
            with m.at(-W / 2 + (i + 0.5) * W / count):
                flat(m, W / count - 0.015, D, colors[i * 7 % len(colors)])
        return
    across, along = round(W / tile), round(D / tile)
    for i in range(across):
        for j in range(along):
            if (i + j) % 2:
                with m.at(-W / 2 + (i + 0.5) * W / across, -D / 2 + (j + 0.5) * D / along):
                    flat(m, W / across, D / along, colors[1])


class Window(NamedTuple):
    """An opening in a wall. `along` is its middle: an X on the back wall, a Y on a side wall. `z` is its bottom edge.
    `bars` counts the upright and the level bars."""

    wall: Literal["back", "left", "right"]
    along: float
    z: float
    w: float
    h: float
    arch: float = 0
    """How much of the height its round top takes."""
    bars: tuple[int, int] = (1, 1)
    curtains: str = ""
    view: bool = True
    """Hills in the snow behind it, with a shine on the glass. Without that, the room's script has a view of its own."""


def pierced(m, x1, x2, h, color, holes):
    """A wall along X with its front at Y 0. `holes` are (x1, x2, z1, z2). It is one piece: faces between parts of it, though
    hidden, would show as thin lines."""
    xs = sorted({x1, x2, *(x for hole in holes for x in hole[:2])})
    zs = sorted({0, h, *(z for hole in holes for z in hole[2:])})

    def is_wall(i, k):
        if not (0 <= i < len(xs) - 1 and 0 <= k < len(zs) - 1):
            return False
        x, z = (xs[i] + xs[i + 1]) / 2, (zs[k] + zs[k + 1]) / 2
        return not any(a < x < b and low < z < high for a, b, low, high in holes)

    back = WALL_THICK
    for i, k in itertools.product(range(len(xs) - 1), range(len(zs) - 1)):
        if not is_wall(i, k):
            continue
        (a, b), (low, high) = xs[i : i + 2], zs[k : k + 2]
        faces = [[(a, 0), (b, 0), low, high], [(b, back), (a, back), low, high]]
        faces += [[(a, back), (a, 0), low, high]] * (not is_wall(i - 1, k)) + [[(b, 0), (b, back), low, high]] * (not is_wall(i + 1, k))
        for left, right, down, up in faces:
            m.sheet([[(*left, z), (*right, z)] for z in (down, up)], color)
        for z, y1, y2 in ((high, 0, back),) * (not is_wall(i, k + 1)) + ((low, back, 0),) * (not is_wall(i, k - 1)):
            m.sheet([[(a, y, z), (b, y, z)] for y in (y1, y2)], color)


def snowy_hills(m, w, h):
    """The view from a window, seen from its bottom middle, and the light on its glass."""
    with m.at(0, 0.085):
        for x, tall, shade in ((-0.28, 0.62, "#8fbfe0"), (0.3, 0.75, "#b5d8ee")):
            m.slab([((x - 0.42) * w, 0), ((x + 0.42) * w, 0), (x * w, tall * h)], 0.01, shade, material="glow")
    with m.at(0, 0.08):
        m.box(w + 0.04, 0.02, h * 0.2, "#ffffff", material="glow")
    with m.at(0, 0.062):
        for x, wide in ((-0.3, 0.07), (-0.17, 0.03)):
            run = min(0.35 * w, 0.4 * h)
            left = x * w
            m.slab(
                [(left, h * 0.3), (left + wide, h * 0.3), (left + wide + run, h * 0.8), (left + run, h * 0.8)],
                0.004,
                "#eefaff",
                material="glow",
            )


def glaze(m, window, wall, frame):
    """Fills an opening, seen from its bottom middle: hills in the snow, glass with a shine, bars, a frame and a sill."""
    w, h, arch = window.w, window.h, window.arch
    with m.at(0, 0.105, -0.03):
        m.box(w + 0.06, 0.02, h + 0.06, "#a5dcf5", material="glow")
    if window.view:
        snowy_hills(m, w, h)
    round_top = [(w / 2 * math.cos(t), h - arch + arch * math.sin(t)) for t in (math.pi * k / 10 for k in range(11))]
    if arch:
        for half, corner in ((round_top[:6], w / 2), (round_top[5:], -w / 2)):
            m.slab([(corner, h + 0.001), *half[::-1]], WALL_THICK, wall)
        m.tube([(x, 0, z) for x, z in round_top], 0.05, frame, sides=5)
    sides = h - arch
    for s in (-1, 1):
        with m.at(s * (w / 2 - 0.02), 0.045):
            m.box(0.04, 0.05, sides, PAPER)
        with m.at(s * (w / 2 + 0.035), -0.015):
            m.box(0.07, 0.04, sides, frame)
    for k in range(1, window.bars[0] + 1):
        with m.at(-w / 2 + k * w / (window.bars[0] + 1), 0.045):
            m.box(0.035, 0.04, h - arch * 0.1, PAPER)
    for k in range(0 if arch else -1, window.bars[1] + 1):
        z = h - 0.04 if k < 0 else 0 if k == 0 else k * h / (window.bars[1] + 1) - 0.017
        with m.at(0, 0.045, z):
            m.box(w, 0.045, 0.035, PAPER)
    if not arch:
        with m.at(0, -0.015, h):
            m.box(w + 0.14, 0.04, 0.07, frame)
    with m.at(0, -0.035, -0.04):
        m.box(w + 0.22, 0.2, 0.055, frame, bevel=0.01)
    if window.curtains:
        m.tube([(-w / 2 - 0.2, -0.09, h + 0.1), (w / 2 + 0.2, -0.09, h + 0.1)], 0.018, GOLD, sides=6)
        for s in (-1, 1):
            with m.at(s * (w / 2 + 0.03), -0.09, 0.025):
                curtain(m, 0.24, h + 0.055, (window.curtains,), folds=4)


def walls(
    m,
    color,
    trim,
    door=None,
    side=None,
    skirting=0.12,
    h=H,
    step: float = 0,
    hall=None,
    windows: tuple[Window, ...] = (),
    gap=None,
    openings=(),
    from_left=False,
    right_gap=None,
    beyond=0.4,
):
    """Back and side walls. `door` is (x, width, height) of an opening in the back wall, with snow behind it.
    Penguins come in there, at the height of `step`. `hall` is the color of what is behind it instead of snow.
    `gap` is an opening in the left wall, from one Y to another and from one height to another, and `openings` are more of them in the
    back wall. `right_gap` is one in the right wall. Outside the door, penguins come from the right, or `from_left`,
    and turn so far `beyond` it.
    Without a door, the room's script marks where penguins come in."""
    side = side or color
    back = D / 2 + WALL_THICK / 2
    with m.at(W / 2, D / 2):
        x, y, _ = m.here()
        m.inside = x, y
    holes = {"back": [*openings], "left": [gap] if gap else [], "right": []}
    if right_gap:
        holes["right"].append((-right_gap[1], -right_gap[0], *right_gap[2:]))
    spans = [(-W / 2, W / 2)]
    if door:
        x, width, height = door
        holes["back"].append((x - width / 2, x + width / 2, 0, height))
        spans = [(-W / 2, x - width / 2 - 0.06), (x + width / 2 + 0.06, W / 2)]
        m.aisle((x - width if from_left else x + width, D / 2 + beyond + 0.1, step), (x, D / 2 + beyond, step), (x, D / 2 - 0.45, step))
        for s in (-1, 1):
            with m.at(x + s * (width / 2 + 0.03), D / 2 - 0.02):
                m.box(0.07, 0.06, height, trim)
        with m.at(x, D / 2 - 0.02, height):
            m.box(width + 0.13, 0.06, 0.07, trim)
        with m.at(x, D / 2 + 1.0, -0.1):
            m.box(width + 1.6, 0.05, height + 0.1, hall or OUTSIDE, material="body" if hall else "glow")
        with m.at(x, D / 2 + 0.5, -0.1):
            m.box(width + 1.6, 1, 0.098, hall or "#f6faff")
    for window in windows:
        # A side wall is drawn as if it were the back wall, and then turned. On the right that reverses it.
        along = -window.along if window.wall == "right" else window.along
        holes[window.wall].append((along - window.w / 2, along + window.w / 2, window.z, window.z + window.h))
    for name, place, turn, x1, x2, paint in (
        ("back", (0, D / 2), 0, -W / 2, W / 2, color),
        ("left", (-W / 2, 0), 90, -D / 2, D / 2 + WALL_THICK, side),
        ("right", (W / 2, 0), -90, -D / 2 - WALL_THICK, D / 2, side),
    ):
        with m.at(*place, turn=turn):
            pierced(m, x1, x2, h, paint, holes[name])
            for window in windows:
                if window.wall == name:
                    with m.at(-window.along if name == "right" else window.along, 0, window.z):
                        glaze(m, window, paint, trim)
    for x1, x2 in spans:
        with m.at((x1 + x2) / 2, D / 2 - 0.015):
            m.box(x2 - x1, 0.03, skirting, trim)
    for s in (-1, 1):
        with m.at(s * (W / 2 - 0.015)):
            m.box(0.03, D, skirting, trim)
        with m.at(s * (W / 2 + WALL_THICK / 2), -0.02, h):
            m.box(WALL_THICK + 0.04, D, 0.05, trim)
    with m.at(0, back, h):
        m.box(W + 2 * WALL_THICK, WALL_THICK + 0.04, 0.05, trim)


def strip(m, length, profile, color, **kw):
    """A moulding along X, centered on the origin: an outline in Y and Z, counter-clockwise from its right end, all the way along."""
    m.loft([[(x, y, z) for y, z in profile] for x in (-length / 2, length / 2)], color, **kw)


def edging(m, light, dark, band, h=H):
    """Finishes a room where it is cut open: a rounded sill along the front of the floor, a post before the end of either side wall, and
    rounded caps on the walls. Each has a light tone on top or in front and a dark one, and the posts have bands."""

    def shade(face):
        return light if face.normal.z > 0.3 or (face.normal.y < -0.6 and face.calc_center_median().z > 0.1) else dark

    def rounded(w, h, y=0.0, z=0.0):
        turns = [math.tau * (k + 0.5) / 20 for k in range(20)]
        ring = [(math.copysign(abs(math.cos(a)) ** 0.45, math.cos(a)), math.copysign(abs(math.sin(a)) ** 0.45, math.sin(a))) for a in turns]
        return [(y + w / 2 * u, z + h / 2 * v) for u, v in ring]

    out = W / 2 + WALL_THICK / 2
    with m.at(0, -D / 2):
        strip(m, W + 2 * WALL_THICK, rounded(0.11, 0.15, -0.045, -0.025), lambda face: light if face.normal.z > 0.2 else dark)
    cap = rounded(0.2, 0.095, 0, h + 0.035)
    with m.at(0, D / 2 + WALL_THICK / 2):
        strip(m, W + 2 * WALL_THICK + 0.06, cap, lambda face: light if face.normal.z > 0.2 else dark)
    for s in (-1, 1):
        with m.at(s * out, 0.02, turn=90):
            strip(m, D + 0.1, cap, lambda face: light if face.normal.z > 0.2 else dark)
        with m.at(s * out, -D / 2 - 0.035):
            for w, low, high, color in (
                (0.14, -0.1, h + 0.06, shade),
                (0.165, -0.1, 0.05, band),
                (0.155, 0.52, 0.58, band),
                (0.155, 1.5, 1.56, band),
            ):
                m.loft([[(x, y, z) for x, y in rounded(w, w)] for z in (low, high)], color)
            with m.at(z=h + 0.05):
                m.loft(
                    [[(x * k, y * k, z) for x, y in rounded(0.17, 0.17)] for k, z in ((0.94, 0), (1, 0.012), (1, 0.04), (0.8, 0.06))], light
                )


def hatch(m, w, length, colors):
    """Stairs down through the floor. They look deeper toward +Y, where penguins sink out of sight."""
    with m.at(z=0.001):
        flat(m, w + 0.1, length + 0.1, WOOD_DARK)
    for i, color in enumerate(colors):
        with m.at(0, -length / 2 + (i + 0.5) * length / len(colors), 0.004):
            flat(m, w, length / len(colors) - 0.015, color)


def bricks(m, w, h, color, count, seed=0.0):
    """A few loose bricks on a wall facing -Y, with the origin at its bottom middle."""
    for i in range(count):
        x = (math.sin(i * 12.99 + seed) * 43.7) % 1
        z = (math.sin(i * 78.23 + seed) * 31.3) % 1
        with m.at((x - 0.5) * (w - 0.2), -0.01, z * (h - 0.1)):
            m.box(0.16, 0.02, 0.07, color)


def platform(m, w, d, h, color, edge, planks):
    """A raised floor."""
    m.box(w, d, h - 0.02, edge)
    with m.at(z=h - 0.02):
        m.box(w + 0.05, d + 0.05, 0.02, color)
    count = round(w / 0.28)
    for i in range(count):
        with m.at(-w / 2 + (i + 0.5) * w / count, 0, h):
            m.box(w / count - 0.015, d + 0.05, 0.006, planks[i * 7 % len(planks)])


def rug(m, rx, ry, color, ring=None, sides=28):
    """An oval rug."""
    edge = [(math.cos(2 * math.pi * k / sides), math.sin(2 * math.pi * k / sides)) for k in range(sides)]
    for scale, z, shade in ((1, 0.012, ring or color), (0.86, 0.018, color)):
        m.loft([[(x * rx * scale, y * ry * scale, h) for x, y in edge] for h in (0, z)], shade)


# --- seats, each with the spot of the penguin sitting on it ---


def stool(m, color, kind=None, turn=0, leg=METAL):
    m.cyl(0.07, 0.015, leg, sides=14)
    m.cyl(0.03, SEAT, leg, sides=8)
    with m.at(z=SEAT - 0.05):
        m.lathe([(0.11, 0), (0.125, 0.02), (0.12, 0.045), (0.09, 0.055), (0, 0.055)], color, sides=18)
    if kind:
        m.spot(kind, z=SEAT, turn=turn)


def chair(m, color, kind=None, frame=METAL_DARK):
    """Faces -Y."""
    for x in (-0.08, 0.08):
        for y in (-0.08, 0.08):
            with m.at(x, y):
                m.box(0.025, 0.025, SEAT - 0.02, frame)
    with m.at(z=SEAT - 0.04):
        m.box(0.23, 0.23, 0.04, color, bevel=0.015)
    with m.at(y=0.11, z=SEAT, tilt=-8):
        m.tube([(-0.1, 0, 0), (-0.1, 0, 0.24), (0, 0, 0.3), (0.1, 0, 0.24), (0.1, 0, 0)], 0.014, frame, sides=6)
        with m.at(z=0.105):
            m.box(0.19, 0.02, 0.12, color, bevel=0.01)
    if kind:
        m.spot(kind, y=-0.05, z=SEAT)


def sofa(m, seats, color, kind, dark, wood=METAL_DARK):
    """Faces -Y. One seat makes an armchair. Without a kind, the room's script marks who sits there and how."""
    w = seats * 0.42
    with m.at(z=0.04):
        m.box(w, 0.36, SEAT - 0.07, dark)
    for i in range(seats):
        with m.at(-w / 2 + 0.42 * (i + 0.5)):
            with m.at(y=-0.02, z=SEAT - 0.05):
                m.box(0.405, 0.34, 0.07, color, bevel=0.04)
            with m.at(y=0.15, z=SEAT - 0.02, tilt=-12):
                m.box(0.405, 0.11, 0.34, color, bevel=0.04)
                for x in (-0.07, 0.07):
                    with m.at(x, -0.058, 0.2):
                        m.ball(0.012, wood, sides=6)
            if kind:
                m.spot(kind, y=-0.04, z=SEAT)
    for s in (-1, 1):
        with m.at(s * (w / 2 + 0.02), -0.02):
            m.box(0.05, 0.36, 0.22, dark)
            with m.at(z=0.22):
                m.box(0.08, 0.38, 0.035, wood, bevel=0.012)


def booth(m, color, dark, kind, w=0.5):
    """A padded diner bench, facing -Y."""
    m.box(w, 0.3, SEAT - 0.04, dark)
    with m.at(z=SEAT - 0.05):
        m.box(w, 0.3, 0.055, color, bevel=0.02)
    count = 3
    for i in range(count):
        with m.at(-w / 2 + (i + 0.5) * w / count, 0.13, SEAT - 0.02, tilt=-6):
            m.box(w / count - 0.006, 0.1, 0.34, color, bevel=0.04)
    with m.at(y=0.2):
        m.box(w + 0.04, 0.05, 0.5, WOOD)
    m.spot(kind, y=-0.03, z=SEAT)


def around(m, radius, angles):
    """For use as `for _ in around(...)`: what is made in the loop stands at each angle around a round table, facing it.
    Angles are in degrees from the table's front."""
    for angle in angles:
        a = math.radians(angle)
        with m.at(radius * math.sin(a), -radius * math.cos(a), turn=angle + 180):
            yield


# --- tables and storage ---


def round_table(m, r, color, leg=METAL_DARK, rim=None):
    m.cyl(0.6 * r, 0.02, leg, sides=18)
    m.cyl(0.045, TABLE - 0.03, leg, sides=10)
    with m.at(z=TABLE - 0.04):
        m.lathe(
            [(r * 0.93, 0), (r, 0.01), (r, 0.04), (0, 0.04)], lambda f: color if f.normal.z > 0.5 else rim or leg, sides=28, smooth=False
        )


def four_table(m, leg=WOOD_DARK):
    """A round table with a standing board for four in a row."""
    round_table(m, 0.2, "#8a9a4a", leg=leg)
    with m.at(z=TABLE):
        m.box(0.22, 0.04, 0.2, "#c9a24a")
        for k in range(12):
            with m.at(-0.075 + (k % 4) * 0.05, -0.021, 0.05 + (k // 4) * 0.055, tilt=90):
                m.cyl(0.018, 0.004, ("#d9382c", "#2c2c34", "#fff4d8")[k * 5 % 3], sides=7)


def table(m, w, d, color, leg=WOOD_DARK, h=TABLE):
    for x in (-1, 1):
        for y in (-1, 1):
            with m.at(x * (w / 2 - 0.04), y * (d / 2 - 0.04)):
                m.box(0.04, 0.04, h - 0.03, leg)
    with m.at(z=h - 0.035):
        m.box(w, d, 0.035, color, bevel=0.008)


def counter(m, w, d, top, front, panel=None, h=0.36):
    m.box(w, d, h - 0.04, front)
    if panel:
        count = max(2, round(w / 0.22))
        for i in range(count):
            with m.at(-w / 2 + (i + 0.5) * w / count, -d / 2 - 0.006, 0.05):
                m.box(w / count - 0.03, 0.014, h - 0.13, panel)
    with m.at(z=h - 0.04):
        m.box(w + 0.07, d + 0.07, 0.04, top, bevel=0.01)


def shelf(m, w, h, rows, wood, goods, depth=0.2, per_row=5, seed=0):
    """A rack against a wall, facing -Y, filled with little things in the given colors."""
    for s in (-1, 1):
        with m.at(s * (w / 2 - 0.02), -depth / 2):
            m.box(0.04, depth, h, wood)
    with m.at(0, -0.01):
        m.box(w, 0.02, h, wood)
    for j in range(rows + 1):
        z = 0.06 + (h - 0.08) * j / rows
        with m.at(0, -depth / 2, z - 0.02):
            m.box(w - 0.08, depth, 0.025, wood)
        if j == rows:
            break
        for i in range(per_row):
            k = i * 3 + j * 5 + seed
            size = min((h / rows) * 0.62, w / per_row * 0.8)
            with m.at(-w / 2 + 0.05 + (i + 0.5) * (w - 0.1) / per_row, -depth / 2, z):
                color = goods[k % len(goods)]
                if k % 3 == 0:
                    m.box(size * 0.85, depth * 0.6, size, color, bevel=0.006)
                elif k % 3 == 1:
                    m.lathe(
                        [(size * 0.4, 0), (size * 0.48, size * 0.5), (size * 0.2, size * 0.8), (size * 0.22, size), (0, size)],
                        color,
                        sides=9,
                    )
                else:
                    with m.at(z=size * 0.45):
                        m.ball(size * 0.45, color, sides=9)


def books(m, w, color_list, h=0.14):
    """A row of books standing on the origin, backs to -Y."""
    count = round(w / 0.035)
    for i in range(count):
        k = i * 5
        with m.at(-w / 2 + (i + 0.5) * w / count):
            m.box(w / count - 0.004, 0.1, h * (0.78 + 0.22 * ((k * 37 % 10) / 10)), color_list[k % len(color_list)])


# --- odds and ends ---


def register(m, color="#5a5d7a"):
    """A cash register facing +Y, toward whoever stands behind the counter."""
    m.box(0.2, 0.2, 0.05, METAL_DARK)
    with m.at(z=0.05):
        m.box(0.18, 0.16, 0.08, color, top=(0.95, 0.7))
        with m.at(y=-0.045):
            m.box(0.16, 0.05, 0.17, color, bevel=0.008)


def frame(m, w, h, wood, picture, mark=None):
    """A picture on a wall facing -Y, centered on the origin."""
    with m.at(0, -0.02, -h / 2):
        m.box(w, 0.04, h, wood)
        with m.at(0, -0.015, 0.03):
            m.box(w - 0.07, 0.02, h - 0.06, picture)
    if mark:
        with m.at(0, -0.05):
            m.ball(min(w, h) * 0.22, mark, scale=(1, 0.15, 1.1), sides=12)


def hanging_lamp(m, drop, color, size=0.12):
    """Hangs down from the origin."""
    with m.at(z=-drop):
        m.cyl(0.008, drop, METAL_DARK, sides=5)
        with m.at(z=-size * 0.7):
            m.lathe([(size, 0), (size * 0.75, size * 0.35), (size * 0.25, size * 0.6), (0.01, size * 0.9)], color, sides=16)
        with m.at(z=-size * 0.75):
            m.ball(size * 0.42, "#fff3b0", sides=10, material="glow")
        m.lamp(z=-size * 0.75, strength=1, reach=1.4)


def lamp_ball(m, h, post=GOLD, r=0.1):
    m.cyl(0.04, h, post, top=0.03, sides=10)
    with m.at(z=h + r * 0.85):
        m.ball(r, "#ffe98c", sides=14, material="glow")
        m.lamp(strength=1, reach=0.95)


def _sagging(points):
    """The wire between each two of these points."""
    for (x1, y1, z1), (x2, y2, z2) in itertools.pairwise(points):
        yield [(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, z1 + (z2 - z1) * t - 0.16 * 4 * t * (1 - t)) for t in (i / 6 for i in range(7))]


def bulbs_between(points, colors):
    """Where the bulbs of `string_lights` are, each with its color."""
    wires = enumerate(_sagging(points))
    return [(*p, colors[(i + k * 6) % len(colors)]) for k, wire in wires for i, p in enumerate(wire[1:])]


def string_lights(m, points, colors, size=1.0):
    """Bulbs on a wire through the given points, sagging between them."""
    for wire in _sagging(points):
        m.tube(wire, 0.008 * size, "#2c2c34", sides=4)
    for x, y, z, color in bulbs_between(points, colors):
        with m.at(x, y, z - 0.055 * size):
            m.ball(0.042 * size, color, scale=(1, 1, 1.25), sides=8, material="glow")


def crate(m, size, color=WOOD_LIGHT):
    m.box(size, size * 0.8, size * 0.6, color)
    for z in (0.05, 0.36):
        with m.at(0, 0, size * z):
            m.box(size * 1.04, size * 0.84, size * 0.13, WOOD)


def braced_crate(m, w, deep, h):
    """Of planks between two thick ends, with crossed laths before and behind. Its lid can be stood on."""
    m.box(w - 0.04, deep - 0.05, h - 0.02, "#9c7040")
    for side in (-1, 1):
        for k, color in enumerate(("#c49a5e", "#b98d52", "#cda468")):
            with m.at(0, side * (deep / 2 - 0.01), 0.02 + k * (h - 0.03) / 3):
                m.box(w - 0.1, 0.03, (h - 0.03) / 3 - 0.01, color, bevel=0.006)
        for lean in (-52, 52):
            with m.at(lean / 52 * w / 5, side * (deep / 2 + 0.008), h / 2, lean=lean), m.at(z=-h * 0.5):
                m.box(0.045, 0.02, h, "#d9b378", bevel=0.005)
        with m.at(side * (w / 2 - 0.03)):
            m.box(0.07, deep + 0.05, h + 0.008, "#d6a66c", bevel=0.014)
            with m.at(side * 0.03, 0, 0.05):
                m.box(0.02, deep - 0.07, h - 0.1, "#a97e4c")
            for y in (-0.43 * deep, 0.43 * deep):
                for z in (0.03, h - 0.03):
                    with m.at(side * 0.037, y, z):
                        m.ball(0.01, "#6e5a44", sides=6)
    for k, color in enumerate(("#d3ab6e", "#c79d60", "#d9b378")):
        with m.at(0, (k - 1) * deep / 3, h - 0.035):
            m.box(w - 0.1, deep / 3 - 0.012, 0.03, color, bevel=0.006)


def sack(m, size=0.2, color="#b3885a", mark="#6b452a"):
    m.lathe(
        [
            (size * 0.7, 0),
            (size * 0.85, size * 0.3),
            (size * 0.7, size * 0.9),
            (size * 0.25, size * 1.15),
            (size * 0.4, size * 1.35),
            (0, size * 1.3),
        ],
        color,
        sides=12,
    )
    with m.at(0, -size * 0.8, size * 0.5):
        m.ball(size * 0.22, mark, scale=(0.7, 0.2, 1), sides=8)


def steps(m, w, count, rise, run, color, edge=None):
    """Stairs climbing toward +Y from the origin."""
    for i in range(count):
        with m.at(0, run * (i + 0.5), 0):
            m.box(w, run, rise * (i + 1) - 0.015, edge or color)
            with m.at(0, -0.01, rise * (i + 1) - 0.015):
                m.box(w + 0.02, run + 0.02, 0.015, color)


def rail(m, points, color, h=0.26, r=0.014):
    """A handrail above a line of points."""
    m.tube([(x, y, z + h) for x, y, z in points], r, color, sides=6)
    for x, y, z in points:
        with m.at(x, y, z):
            m.cyl(r * 1.3, h, color, sides=6)


def railing(m, points, h, apart, color, light):
    """A round rail along a line of points on the floor, on thin posts so far apart."""
    m.tube([(x, y, z + h) for x, y, z in points], 0.028, color, sides=10)
    m.tube([(x, y, z + h + 0.021) for x, y, z in points], 0.014, light, sides=6)
    for i, (a, b) in enumerate(itertools.pairwise(points)):
        count = max(1, round(math.dist(a, b) / apart))
        for k in range(1 if i else 0, count + 1):
            with m.at(*(p + (q - p) * k / count for p, q in zip(a, b, strict=True))):
                m.cyl(0.03, 0.02, color, sides=10)
                m.lathe([(0.019, z * h) for z in (0, 0.15, 0.85, 1)], light, sides=8)


def sign(m, text, w, h, board, ink, border=None, size=None, glow=False):
    """A board on a wall facing -Y, centered on the origin."""
    with m.at(0, -0.025, -h / 2):
        m.box(w, 0.05, h, border or board, bevel=0.01)
        with m.at(0, -0.01, 0.03):
            m.box(w - 0.06, 0.05, h - 0.06, board)
    with m.at(0, -0.062):
        m.text(
            text,
            size or h * 0.42,
            ink,
            depth=0.012,
            bold=0.015,
            width=min(w - 0.16, len(text) * (size or h * 0.42) * 0.82),
            material="glow" if glow else "body",
        )


def cup(m, color="#f4efe6", r=0.035):
    m.lathe([(r * 0.7, 0), (r, r * 1.5), (r * 0.85, r * 1.5), (0, r * 1.2)], color, sides=12)


def pizza(m, r=0.15):
    m.cyl(r, 0.018, "#d9a04a", sides=18)
    with m.at(z=0.018):
        m.cyl(r * 0.86, 0.006, "#f2c14e", sides=18)
        for i in range(6):
            with m.at(r * 0.55 * math.cos(i * 1.05), r * 0.55 * math.sin(i * 1.05), 0.006):
                m.cyl(0.02, 0.004, "#c8402e", sides=7)


def fruit(m, w, colors=("#d94b3a", "#f08a28", "#7d45b5", "#e9c22f", "#6fae45"), seed=0):
    """A heap of fruit."""
    for i in range(9):
        a, away = i * 2.4 + seed, w * 0.42 * math.sqrt((i % 6) / 6)
        with m.at(away * math.cos(a), away * math.sin(a), 0.04 + (0.06 if i > 5 else 0)):
            m.ball(0.05, colors[i % len(colors)], sides=8)


def board(m, w, h, color, ink, rows=4, trim=WOOD):
    """A writing board on a wall facing -Y, with a few scribbled lines. Centered on the origin."""
    frame(m, w, h, trim, color)
    for i in range(rows):
        width = (w - 0.2) * (0.55 + 0.4 * abs(math.sin(i * 2.1 + w)))
        with m.at((width - w + 0.2) / 2, -0.047, h / 2 - 0.1 - i * (h - 0.16) / rows):
            m.box(width, 0.006, 0.02, ink)


def screen(m, w=0.26, h=0.18, light="#8fd0f0"):
    """A computer screen on a table, facing -Y."""
    body = "#3c4250"
    m.box(0.12, 0.09, 0.015, body)
    m.box(0.03, 0.03, 0.08, body)
    with m.at(z=0.06):
        m.box(w, 0.04, h, body, bevel=0.01)
        with m.at(0, -0.018, 0.02):
            m.box(w - 0.04, 0.01, h - 0.04, light, material="glow")


def telephone(m):
    color = "#c22f2f"
    m.box(0.13, 0.11, 0.05, color, top=(0.8, 0.6))
    with m.at(0, 0, 0.075):
        m.box(0.19, 0.04, 0.03, color, bevel=0.01)


def garment(m, color, h=0.3):
    """A shirt hanging down from the origin, facing -Y."""
    with m.at(z=-h):
        m.box(0.13, 0.05, h, color, top=(0.8, 0.8))
    for s in (-1, 1):
        with m.at(s * 0.11, 0, -h * 0.5, lean=-s * 32):
            m.box(0.056, 0.045, h * 0.45, color)


def clothes_rack(m, colors, r=0.32):
    """A round rail full of clothes."""
    m.cyl(0.2, 0.02, METAL_DARK, sides=12)
    m.cyl(0.018, 0.62, METAL_DARK, sides=6)
    with m.at(z=0.58):
        m.ring(r, 0.014, METAL)
    for i in range(8):
        with m.at(turn=i * 45), m.at(r, 0, 0.58, turn=90):
            garment(m, colors[i % len(colors)])


def clothes_rail(m, w, colors, h=0.75):
    """Clothes hanging from a straight rail on a wall facing -Y."""
    with m.at(0, -0.12, h), m.at(-w / 2, lean=90):
        m.cyl(0.014, w, METAL, sides=6)
    count = round(w / 0.21)
    for i in range(count):
        with m.at(-w / 2 + (i + 0.5) * w / count, -0.12, h):
            garment(m, colors[i % len(colors)], h=0.34)


def speaker(m, h=0.7, moves=False):
    """The game draws its cones if it `moves`."""
    body = "#3a3a46"
    w = h * 0.5
    m.box(w, w * 0.9, h, body, bevel=0.015)
    for z, r in ((0.3, 0.2), (0.74, 0.13)):
        with m.at(0, -w * 0.45, h * z, tilt=90):
            if moves:
                m.moving("loudspeaker", h * r)
                continue
            m.cyl(h * r, 0.015, "#8a8f9c", sides=14)
            with m.at(z=0.015):
                m.cyl(h * r * 0.45, 0.012, body, sides=10)


def fireplace(m, stone="#7d828c", mantel=WOOD, w=1.0, h=0.85):
    """Faces -Y."""
    m.box(w, 0.34, h, stone)
    for i in range(9):
        with m.at(-w / 2 + (i % 3 + 0.5) * w / 3, -0.172, 0.08 + (i // 3) * h / 3.2):
            m.box(w / 3.5, 0.02, h / 4.4, ("#8e939d", "#6d727c", "#9a9fa8")[i * 2 % 3], bevel=0.01)
    with m.at(0, -0.185):
        m.box(w * 0.5, 0.03, h * 0.52, "#26222a")
    for x, size in ((-0.08, 0.2), (0.07, 0.26), (0.0, 0.16)):
        with m.at(x, -0.21, 0.05):
            m.lathe(
                [(size * 0.3, 0), (size * 0.36, size * 0.35), (0, size)],
                "#ff9a2e" if x else "#ffd84d",
                sides=7,
                material="glow",
                squash=0.4,
            )
    m.lamp(0, -0.28, 0.2, "#ff9a3e", strength=0.9, reach=1.5)
    with m.at(0, -0.22, 0.02), m.at(-0.2, lean=90):
        m.cyl(0.03, 0.4, WOOD_DARK, sides=7)
    with m.at(0, -0.03, h):
        m.box(w + 0.16, 0.44, 0.06, mantel, bevel=0.01)


def column(m, r, h, color, base):
    m.cyl(r * 1.35, 0.1, base, sides=14)
    m.cyl(r, h - 0.05, color, sides=14)
    with m.at(z=h - 0.12):
        m.lathe([(r, 0), (r * 1.45, 0.08), (r * 1.45, 0.12), (0, 0.12)], base, sides=14)


def star(m, r, color, h=0.02):
    """A five-pointed star lying flat."""
    points = [
        ((r if k % 2 == 0 else r * 0.42) * math.sin(math.pi * k / 5), (r if k % 2 == 0 else r * 0.42) * math.cos(math.pi * k / 5))
        for k in range(10)
    ]
    points = points[::-1]
    for k in range(0, 10, 2):  # kites, because a star isn't convex
        a, b, c = points[(k - 1) % 10], points[k], points[(k + 1) % 10]
        m.loft([[(x, y, z) for x, y in ((0, 0), a, b, c)] for z in (0, h)], color)


def curtain(m, w, h, colors, folds=8):
    """Hanging cloth facing -Y, standing on the origin."""
    for i in range(folds):
        with m.at(-w / 2 + (i + 0.5) * w / folds):
            m.cyl(w / folds * 0.58, h, colors[i % len(colors)], sides=8)


def brickwork(m, x1, x2, z1, z2, colors, mortar, light, seed=0, hole=None, tint=None):
    """Bricks all over a wall that faces -Y, some of them in the `light` color and farther out. `hole` is (x1, x2, z2), from the floor
    up. `tint` changes a color by where it is: a function of that, x and z."""
    for a, b, low in ((x1, hole[0], z1), (hole[0], hole[1], hole[2]), (hole[1], x2, z1)) if hole else ((x1, x2, z1),):
        m.sheet([[(a, 0, z), (b, 0, z)] for z in (low, z2)], mortar)
    long, count = 0.2, round((z2 - z1) / 0.083)
    tall = (z2 - z1) / count
    for row in range(count):
        low, high = z1 + row * tall + 0.004, z1 + (row + 1) * tall - 0.004
        x, k = x1 - long * (0.5 if row % 2 else 0) - 0.03 * (row % 3), 0
        while x < x2:
            luck = (math.sin(row * 78.23 + k * 12.99 + seed) * 43.7) % 1
            pieces = [(max(x1, x), min(x2, x + long))]
            if hole and low < hole[2]:
                a, b = pieces[0]
                pieces = [(a, min(b, hole[0])), (max(a, hole[1]), b)]
            for a, b in pieces:
                if b - a < 0.03:
                    continue
                color = light if luck > 0.93 else colors[int(luck * 40) % len(colors)]
                out = 0.026 if luck > 0.93 else 0.011
                corners = [(a + 0.004, low), (b - 0.004, low), (b - 0.004, high), (a + 0.004, high)]
                m.loft(
                    [
                        [(px, -y, pz) for px, pz in shape]
                        for shape, y in ((corners, 0), (corners, out - 0.005), (inset(corners, 0.006), out))
                    ],
                    tint(color, (a + b) / 2, (low + high) / 2) if tint else color,
                    open_ends=(True, False),
                )
            x += long
            k += 1
