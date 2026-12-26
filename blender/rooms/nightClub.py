"""A light floor sunk between a round stage, arches of glowing columns at both doors, a plaid sofa and a purple carpet."""

import itertools
import math

import decor as d
import furniture as f
from furniture import D, H, W
from lib import curve, loop
from rough import clipped, mixed
from stagecraft import grid, lattice, lit, loudspeaker, neon, oval, shades, spotlight, truss
from upholstery import Plaid, upholstery

DARK, DARKER = "#1b2c34", "#141318"
CYAN, PINK, LIME = "#2ff2f2", "#ff3fd0", "#c8e03a"
GOLD, GOLDS = "#d9b021", ("#c0981f", "#a8821d", "#8a6a1c")
TILES = ("#e432d4", "#f08a1e", "#ffee2e", "#b8f82a", "#dc1410")
MIDDLE = -0.15
"""How far to the side the light floor, the stage and the DJ are, as in the original."""
FLOOR_Y = -0.78
TILED = [(1.7, 0.6), (1.2, 1.11), (-1.2, 1.11), (-1.7, 0.6), (-1.7, -0.6), (-1.2, -1.11), (1.2, -1.11), (1.7, -0.6)]
"""The outline of the light floor, around its middle."""
UP = 0.12
"""How high the carpet and the step at the door are."""
STAGE = 0.2
BACK = 1.22
"""How far the curved wall behind the stage goes to either side."""


# --- the room ---

FLOOR_LAMPS = ((-3.0, 0.75, "#7a48c0", 0.6), (-1.05, 0.9, "#4a78c8", 0.4), (-2.2, -2.2, "#84607f", 0.45))


def floor_color(point):
    """Palest around the light floor."""
    x, y = point.x, point.y
    far = math.hypot(max(0, abs(x - MIDDLE) - 1.65), max(0, abs(y - FLOOR_Y) - 1.1))
    return lit(mixed("#7fa3aa", "#525a66", far / 1.0), x, y, FLOOR_LAMPS)


LAMPS = (
    (-2.82, 0.85, "#9a2cff", 0.18),
    (-2.12, 1.64, "#ffe62e", 0.17),
    (-1.72, 1.9, "#ff3a62", 0.13),
    (-1.05, 1.78, "#3f7cff", 0.12),
    (-0.5, 1.95, "#b8f04a", 0.1),
    (-0.1, 1.96, "#e070c8", 0.09),
    (0.28, 1.95, "#b8f04a", 0.09),
    (0.8, 1.78, "#ff9a2e", 0.12),
    (2.12, 1.66, "#ff7a1e", 0.17),
    (3.0, 1.35, "#9a2cff", 0.18),
)
"""The colored spotlights: where each is, its color and size. All are at LAMPS_Z."""
LAMPS_Z = H + 0.05


def haze(point):
    """What the lamps light up behind them, above the stage and beside it: a soft halo for each on a pale, colored ground."""
    side = (point.x - MIDDLE) / BACK
    color = mixed("#84dcd6", "#5f88c8" if side < 0 else "#7f9a98", abs(side) ** 1.5)
    color = mixed(color, "#235460", (abs(side) - 1) * 2.2)
    for x, y, light, r in LAMPS:
        # The camera looks down on them, so what is behind them is lower.
        far = math.hypot(point.x - x, point.z - LAMPS_Z + 0.8 * max(0, point.y - y)) / r
        color = mixed(mixed(color, light, 0.5 * math.exp(-((far / 2.7) ** 2))), "#ffffff", 0.22 * math.exp(-((far / 1.7) ** 2)))
    return mixed("#2c3078", color, (point.z - 1.18) / 0.2)


def backdrop(m, points, z1, z2):
    """Haze on a wall that runs through some points, from left to right."""
    count = math.ceil((z2 - z1) / 0.05)
    m.sheet([[(x, y, z1 + (z2 - z1) * k / count) for x, y in points] for k in range(count + 1)], haze, blend=True)


def floor_around(m):
    """The floor, in rings from the light floor out to the walls, so that the shade beside that has a smooth edge."""
    walls = [(x - MIDDLE, y - FLOOR_Y) for x, y in ((W / 2, D / 2), (-W / 2, D / 2), (-W / 2, -D / 2), (W / 2, -D / 2))]

    def reach(outline, x, y):
        """How far it is from the middle to an outline in a direction."""
        far = math.inf
        for (x1, y1), (x2, y2) in itertools.pairwise([*outline, outline[0]]):
            across = x * (y2 - y1) - y * (x2 - x1)
            if across > 1e-9:
                far = min(far, (x1 * y2 - y1 * x2) / across)
        return far

    turns = sorted({*(math.tau * k / 120 for k in range(120)), *(math.atan2(y, x) % math.tau for x, y in [*TILED, *walls])})
    ways = [(math.cos(a), math.sin(a)) for a in [*turns, turns[0]]]
    ends = [(x, y, 0.97 * reach(TILED, x, y), reach(walls, x, y)) for x, y in ways]
    rows = [
        [(MIDDLE + x * far, FLOOR_Y + y * far, 0) for x, y, near, end in ends for far in [near + (end - near) * (1 - k / 18) ** 1.6]]
        for k in range(19)
    ]
    m.sheet(rows, floor_color, blend=True)


SHADES = ((0, "#7a3088"), (0.5, "#55309a"), (1.15, "#2a2f7c"), (1.3, "#1f5460"), (H, "#173c46"))
"""From the floor up. A dark beam runs along the walls where the blue ends."""
BEAM = 1.16


def wall_color(lamps):
    def color(point):
        for (low, one), (high, other) in itertools.pairwise(SHADES):
            if point.z <= high:
                return lit(mixed(one, other, (point.z - low) / (high - low)), point.x, point.z, lamps)
        return SHADES[-1][1]

    return color


def painted(m, x1, x2, z1=0.0, z2=H, lamps=(), beam=True, planks=True):
    """The paint on a wall that faces -Y, with the beam, a ledge below and planks above."""
    m.sheet([[(x, -0.008, z) for x, z in row] for row in grid(x1, x2, z1, z2, 0.16)], wall_color(lamps), blend=True)
    if not beam:
        return
    with m.at((x1 + x2) / 2, -0.03, BEAM):
        m.box(x2 - x1, 0.06, 0.13, "#24262b", bevel=0.012)
        with m.at(0, -0.022, 0.13):
            m.box(x2 - x1, 0.05, 0.025, "#4a5058", bevel=0.006)
    if z1 == 0:
        with m.at((x1 + x2) / 2, -0.035):
            m.box(x2 - x1, 0.08, 0.1, "#40323a", bevel=0.02)
    for k in range(1, math.floor((x2 - x1) / 0.22) if planks else 0):
        with m.at(x1 + k * 0.22, -0.011, BEAM + 0.16):
            m.box(0.012, 0.006, H - BEAM - 0.18, "#16343c")


def ladder(m, x, y, h=1.62):
    """An upright pole with short rungs, in a rubber foot."""
    with m.at(x, y):
        m.lathe([(0.06, 0), (0.055, 0.1), (0.035, 0.13), (0, 0.13)], "#26262c", sides=12)
        m.cyl(0.026, h, "#5b6470", sides=10)
        for k in range(8):
            m.tube([(0, 0, 0.3 + 0.16 * k), (-0.06, -0.01, 0.33 + 0.16 * k), (-0.1, -0.01, 0.33 + 0.16 * k)], 0.014, "#474f5a", sides=8)


def column(m, h, r=0.115):
    """Glowing, in rings that sag a little, mint green below and blue above. Its back, which nobody sees, is left out."""
    count = round(h / 0.21)
    heights = [0.0]
    for k in range(count):
        heights += [(k + 0.07) * h / count, (k + 1) * h / count]
    around = oval(r, r, -215, 35, 14)

    def sag(y, z):
        return z + (0.02 * y / r if 0 < z < h else 0)

    def color(face):
        middle = face.calc_center_median()
        z = (middle.z - 0.02 * middle.y / r) / h
        if z * count % 1 < 0.07 and z > 0.04:
            return "#2a93b0"
        across = middle.x / r
        shade = mixed("#a4ffd0", "#3ce4f0", z * 1.6) if z < 0.62 else mixed("#3ce4f0", "#36b6e6", (z - 0.62) * 2)
        return mixed(shade, "#e4fffa", 0.5) if -0.62 < across < -0.3 else mixed(shade, "#1f87b4", 0.5 * max(0, abs(across) - 0.45) / 0.55)

    m.sheet([[(x, y, sag(y, z)) for x, y in around] for z in heights], color, material="glow")


def band(m, r, h):
    """A golden hoop around a column, of staves that shine differently."""

    def color(face):
        x, y, _ = face.calc_center_median()
        if face.normal.z > 0.5:
            return "#8a9a4a"
        across = x / math.hypot(x, y) if y < 0 else 1  # one stave shines, and those at the sides are darker
        return "#eac804" if -0.45 < across < -0.15 else GOLDS[min(2, math.floor(abs(across) * 3))]

    m.lathe([(r * 1.16, 0), (r * 1.32, h * 0.12), (r * 1.34, h * 0.5), (r * 1.3, h * 0.92), (r * 1.2, h), (r * 0.98, h)], color, sides=20)


def arch(m, half, top, r=0.115):
    """Two columns with golden hoops, and a bow from the one to the other. It stands before a wall that faces -Y."""
    for s in (-1, 1):
        with m.at(s * half):
            column(m, top, r)
            band(m, r, 0.13)
            with m.at(z=top - 0.09):
                band(m, r, 0.15)
    joints, gap = 6, 0.02
    turns = sorted(
        {
            0.0,
            math.pi,
            *(math.pi * k / joints + s * gap / 2 for k in range(1, joints) for s in (-1, 1)),
            *(math.pi * (k + t) / joints for k in range(joints) for t in (0.33, 0.67)),
        }
    )

    def color(face):
        middle = face.calc_center_median()
        along = math.atan2(middle.z - top, middle.x) / math.pi * joints
        if abs(along - round(along)) < 0.03 and 0.2 < along < joints - 0.2:
            return "#1b7ea8"
        up = math.hypot(middle.x, middle.z - top) - half
        return "#8fe0fa" if 0.35 < up / r < 0.75 and face.normal.y < 0 else mixed("#2ea6dc", "#1c80b4", max(0, -up / r))

    m.tube([(half * math.cos(a), 0, top + half * math.sin(a)) for a in turns], r, color, sides=14, material="glow", open_ends=(True, True))


def door_frame(m, w, h):
    """Thick and brown, around an opening in a wall that faces -Y."""
    for s in (-1, 1):
        with m.at(s * (w / 2 + 0.035), -0.03):
            m.box(0.09, 0.1, h, shades("#8a846c", "#6f6a57"), bevel=0.012)
        with m.at(s * (w / 2 + 0.002), 0.03):
            m.box(0.022, 0.1, h, "#46412f")
    with m.at(0, -0.03, h):
        m.box(w + 0.18, 0.12, 0.09, shades("#8a846c", "#6f6a57"), bevel=0.012)


def rail(m, points):
    """A golden handrail on posts."""
    m.tube([(x, y, z + 0.27) for x, y, z in points], 0.024, GOLD, sides=10)
    for x, y, z in (points[0], points[-1]):  # its round ends
        with m.at(x, y, z + 0.27):
            m.ball(0.026, "#eac93a", sides=8)
    for x, y, z in points:
        with m.at(x, y, z):
            m.cyl(0.018, 0.26, "#b08a24", sides=8)


# --- seats ---


CLOTH = Plaid(ground="#48354f", dark="#32223b", pale="#604a72", cross="#715a84", seam="#0e0813")


SOFA = [
    (-0.25, 0.03),
    (-0.265, 0.1),
    (-0.25, 0.14),
    (-0.21, 0.155),
    (-0.1, 0.152),
    (0.02, 0.142),
    (0.05, 0.17),
    (0.08, 0.27),
    (0.11, 0.4),
    (0.14, 0.48),
    (0.18, 0.505),
    (0.215, 0.49),
    (0.23, 0.45),
]
"""The outline of the sofa from its front edge over the seat and the back, as (y, z)."""


def sofa(m, w, columns, slants):
    upholstery(m, w, SOFA, columns, (0, 4, 5, 12), CLOTH, slants=slants)
    core = [*[(y + 0.006, z - 0.006) for y, z in SOFA], (0.235, 0.0), (-0.23, 0.0)][::-1]
    m.loft([[(s * (w / 2 - 0.004) + s * (slants[s > 0]) * y, y, z) for y, z in core] for s in (-1, 1)], "#1d1225")


def sofa_end(m):
    """A dark board at the end of the sofa, with a thick pale edge that follows its shape. Its room is at +X."""
    line = [(y - 0.03 if y < 0.1 else y + 0.02, z + 0.035) for y, z in SOFA[:12]]
    line[0] = (line[0][0], 0.0)
    m.loft([[(x, y, z) for y, z in [*line, (0.25, 0.0)][::-1]] for x in (-0.025, 0.025)], "#2a2030")
    smooth = curve([(0.0, y, z) for y, z in line], 26)

    def color(face):
        return "#9aa6ae" if face.normal.z > 0.55 else "#4a8a94" if face.normal.z > -0.2 else "#3a4650"

    m.tube(smooth, 0.034, color, sides=8)


def armchair(m, kind):
    """Low and plaid, without arms, on wooden legs. Faces -Y."""
    for x in (-0.13, 0.13):
        for y in (-0.15, 0.1):
            with m.at(x, y):
                m.box(0.045, 0.045, 0.07, "#8a7a58", top=(1.25, 1.25))
    seat = [(-0.18, 0.055), (-0.205, 0.1), (-0.19, 0.14), (-0.16, 0.15), (-0.06, 0.148), (0.05, 0.142)]
    back = [(0.05, 0.142), (0.075, 0.2), (0.1, 0.32), (0.12, 0.41), (0.145, 0.44), (0.18, 0.44)]
    bend = 0.1
    upholstery(m, 0.36, seat, 3, (0, 4, 5), CLOTH)
    upholstery(m, 0.36, back, 3, (0, 5), CLOTH, bend=bend)
    core = [*[(y + 0.006, z - 0.007) for y, z in [*seat, *back[1:]]], (0.205, 0.42), (0.18, 0.2), (0.15, 0.055)][::-1]
    m.loft(
        [[(0.178 * k, y - bend * k * k * max(0, z - f.SEAT), z) for y, z in core] for k in (-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1)],
        "#17101d",
    )
    m.spot(kind, y=-0.04, z=f.SEAT)


def mirror_ball(m, r):
    """Out of order, with a crack."""

    def color(face):
        x, y, z = face.calc_center_median()
        around, up = math.atan2(y, x) / math.tau * 20, math.asin(z / math.hypot(x, y, z)) / math.pi * 10
        k = (math.floor(around) * 7 + math.floor(up) * 3 + math.floor(around * 0.37)) % 5
        return ("#c4c4c8", "#a4a4aa", "#8a8a90", "#74747c", "#96969c")[k]

    m.ball(r, color, scale=(1, 1, 0.92), sides=20)
    crack = [(-60, 32), (-75, 22), (-95, 18), (-115, 22)]
    m.tube(
        [
            (
                1.01 * r * math.cos(math.radians(a)) * math.cos(math.radians(b)),
                1.01 * r * math.sin(math.radians(a)) * math.cos(math.radians(b)),
                0.93 * r * math.sin(math.radians(b)),
            )
            for a, b in crack
        ],
        0.006,
        "#22222a",
        sides=6,
    )


# --- the stage ---


def round_floor(m, rx, ry, back, z, color):
    """The top of a round step, cut off at `back`, painted from the middle to its edge."""
    edge = [(x, min(y, back)) for x, y in oval(rx, ry, 0, 360, 48)]
    m.sheet([[(x * k, y * k, z) for x, y in edge] for k in (1, 0.85, 0.7, 0.5, 0.3, 0.12)], color, blend=True)
    m.loft([[(x * 0.12, y * 0.12, z) for x, y in edge[:-1]], [(0, 0, z)]], color, blend=True, open_ends=(True, False))


def desk(m, s):
    """Mixing desks in a bow along the wall, on one side of the screen, full of buttons and sliders."""
    turns = sorted(90 - s * (24 + 46 * k / 8) for k in range(9))

    def line(rx, ry, z):
        return [(rx * math.cos(math.radians(a)), ry * math.sin(math.radians(a)), z) for a in turns][::-1]

    front, back = line(0.84, 0.34, 0.6), line(1.17, 0.59, 0.79)
    m.sheet([line(0.86, 0.36, STAGE), line(0.86, 0.36, 0.34)], "#25223e")
    m.sheet([line(0.85, 0.35, 0.34), line(0.85, 0.35, 0.54)], lambda face: "#5c5a8c" if face.calc_center_median().z > 0 else "#000000")
    m.sheet([line(0.85, 0.35, 0.54), front], "#23282c")
    m.sheet([front, back], "#59646a")
    m.sheet([back, line(1.18, 0.6, 0.86)], "#33444a")
    m.tube(front, 0.018, "#8a979c", sides=8)
    m.tube(line(0.85, 0.35, 0.35), 0.01, "#8f8cc0", sides=6)
    for k in (0, 3, 6):  # seams and bolts
        x, y, _ = line(0.845, 0.345, 0)[k + (2 if s > 0 else 0)]
        with m.at(x, y, 0.36):
            m.box(0.012, 0.012, 0.17, "#23203a")

    for end in (0, -1):  # its closed ends
        near, far = (line(rx, ry, 0)[end] for rx, ry in ((0.86, 0.36), (1.17, 0.59)))
        side = math.degrees(math.atan2(far[1] - near[1], far[0] - near[0]))
        deep = math.dist(near, far)
        with m.at(near[0], near[1], turn=side):
            m.loft(
                [[(x, y, z) for x, z in ((0, STAGE), (deep, STAGE), (deep, 0.8), (0, 0.61))][::-1] for y in (-0.015, 0.015)],
                shades("#8a979c", "#5c5a8c"),
            )
            inset = [(0.03, STAGE + 0.03), (deep - 0.03, STAGE + 0.03), (deep - 0.03, 0.75), (0.03, 0.585)]
            m.loft([[(x, y, z) for x, z in inset][::-1] for y in (-0.018, 0.018)], "#474472")
            for x in (0.055, deep - 0.055):
                with m.at(x, 0, STAGE + 0.055):
                    m.box(0.02, 0.044, 0.02, "#8f8cc0", bevel=0.006)

    def on(share, up):
        """A place on the slanting top, from left to right and from the front to the back, facing up."""
        t = share * 8
        k = min(7, int(t))
        a, b = (tuple(p + (q - p) * (t - k) for p, q in zip(edge[k], edge[k + 1], strict=True)) for edge in (front, back))
        x, y, z = (p + (q - p) * up for p, q in zip(a, b, strict=True))
        return m.at(x, y, z, turn=math.degrees(math.atan2(-x * 0.55, y)), tilt=33)

    def plate(share, w, h, up=0.42, color="#7d8a90"):
        with on(share, up):
            m.box(w, h, 0.012, color, bevel=0.004)

    def button(share, up, color, r=0.02):
        with on(share, up):
            m.cyl(r, 0.028, color, top=r * 0.8, sides=10)

    if s < 0:
        plate(0.2, 0.2, 0.2)
        for share, up in ((0.13, 0.55), (0.21, 0.62), (0.17, 0.4), (0.12, 0.22), (0.25, 0.3)):
            with on(share, up), m.at(z=0.012):
                m.lathe([(0.022, 0), (0.022, 0.015), (0.012, 0.026), (0, 0.027)], "#e8402e", sides=10)
        for share, color in ((0.43, "#ff8a2a"), (0.55, "#ffcf2e")):
            with on(share, 0.42):
                m.box(0.05, 0.21, 0.02, color, bevel=0.005, material="glow")
        plate(0.77, 0.2, 0.19, color="#93a0a6")
        for i in range(4):
            for j in range(3):
                with on(0.68 + 0.06 * i, 0.27 + 0.16 * j), m.at(z=0.01):
                    m.box(0.032, 0.034, 0.012, "#cfd8dc", bevel=0.004)
        for share in (0.1, 0.2):
            button(share, 0.86, "#2a3034", 0.02)
        with on(0.36, 0.87):
            m.box(0.1, 0.04, 0.02, "#e8503a", bevel=0.005)
        plate(0.72, 0.24, 0.05, 0.88, "#40585c")
    else:
        plate(0.2, 0.17, 0.18, color="#22333a")
        for k in range(3):
            with on(0.13 + 0.07 * k, 0.42), m.at(z=0.012):
                m.box(0.003, 0.16, 0.002, "#4a7a84")
        plate(0.52, 0.24, 0.19)
        for k, up in enumerate((0.5, 0.36, 0.44)):  # levers
            with on(0.42 + 0.1 * k, 0.42), m.at(z=0.012):
                m.box(0.018, 0.15, 0.004, "#1c2226")
            with on(0.42 + 0.1 * k, up), m.at(z=0.014):
                m.box(0.05, 0.03, 0.035, "#23282c", top=(0.7, 0.7), bevel=0.004)
        for up, color in ((0.6, "#e8402e"), (0.28, "#3aa8e8")):
            with on(0.82, up):
                m.lathe([(0.026, 0), (0.026, 0.012), (0.014, 0.026), (0, 0.027)], color, sides=10)
        with on(0.3, 0.87):
            m.box(0.14, 0.05, 0.012, "#ff9a3a", bevel=0.004, material="glow")
        button(0.62, 0.86, "#e8402e", 0.016)
        button(0.72, 0.86, "#ffcf2e", 0.016)
    # Between the column and the loudspeaker: a sloping panel on the left, a tape deck on the right.
    with m.at(s * 0.98, 0.26, 0.78, turn=-s * 30, tilt=-12):
        m.box(0.3, 0.09, 0.36, "#5f4f3c" if s < 0 else "#314a4a", bevel=0.014)
        with m.at(0, -0.048, 0.035):
            if s < 0:
                m.box(0.25, 0.01, 0.29, "#e36b22", bevel=0.004, material="glow")
                with m.at(0.05, -0.004, 0.06):
                    m.box(0.13, 0.006, 0.2, "#f08a3c", bevel=0.003, material="glow")
            else:
                with m.at(0, 0, 0.2, tilt=90):
                    reel = [(0.095, 0), (0.095, 0.016), (0.085, 0.018), (0.08, 0.01), (0.034, 0.01), (0.03, 0.022), (0, 0.022)]
                    m.lathe(reel, lambda face: "#9fb6ba" if face.calc_center_median().to_2d().length > 0.078 else "#3d5a5c", sides=24)
                    for a in range(5):
                        with m.at(0.058 * math.cos(a * 1.2566), 0.058 * math.sin(a * 1.2566), 0.01):
                            m.cyl(0.015, 0.002, "#16282a", sides=10)
                for i, color in enumerate(("#e8402e", "#ffcf2e", "#e8402e", "#ffcf2e")):
                    with m.at(-0.09 + 0.06 * i, 0, 0.03):
                        m.box(0.04, 0.02, 0.035, color, bevel=0.004)


def screen(m):
    """On a cabinet with glowing tubes and golden feet."""
    for s in (-1, 1):
        with m.at(s * 0.36, -0.06):
            m.cyl(0.09, 0.07, "#a89a2e", top=0.1, sides=14)
    with m.at(z=0.06):
        m.box(0.96, 0.28, 0.42, shades("#2a4a50", "#3a8e90"), bevel=0.015)
        with m.at(0, -0.142, 0.05):
            m.box(0.86, 0.01, 0.28, "#48a6a4", bevel=0.004)
        for z in (0.03, 0.38):
            with m.at(z=z):
                m.box(1.0, 0.31, 0.035, "#1f3238", bevel=0.01)
            neon(m, [[(-0.47, z + 0.018), (0.47, z + 0.018)]], CYAN, r=0.022, y=-0.165)
        for s in (-1, 1):  # a black frame at each end, with a note in neon on it
            for line in (
                [(0.52, 0.03), (0.52, 0.4)],
                [(0.64, 0.03), (0.64, 0.4)],
                [(0.52, 0.05), (0.64, 0.38)],
                [(0.52, 0.38), (0.64, 0.05)],
            ):
                m.tube([(s * x, -0.1, z) for x, z in line], 0.011, "#20262b", sides=6)
            with m.at(s * 0.33 - 0.06, -0.16, 0.12 + 0.04 * (s < 0), tilt=90, lean=-s * 8):
                d.music_note(m, PINK, 0.2)
    with m.at(0, 0.02, 0.52):
        m.box(1.14, 0.2, 0.78, shades("#5f8c88", "#4b4d50"), bevel=0.025)
        corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        outer, inner = ([(x * w, z * h + 0.39) for x, z in corners] for w, h in ((0.5, 0.33), (0.455, 0.29)))
        m.sheet(
            [[(x, y, z) for x, z in [*points, points[0]]] for points, y in ((outer, -0.103), (inner, -0.09))],
            lambda face: "#26272c" if face.normal.z < 0.3 else "#6a6c70",
        )
        with m.at(0, -0.102, 0.39):
            m.sheet([[(x, 0, z) for x in (-0.46, 0.46)] for z in (-0.29, 0.29)], "#4f4b78", material="glow")
            shine = [
                (0.455, -0.285),
                *[(0.455 - 0.63 * math.cos(math.radians(a)), -0.285 + 0.5 * math.sin(math.radians(a))) for a in range(90, -1, -9)],
            ]
            with m.at(0, -0.003):
                m.slab(shine, 0.002, "#6d5f98", material="glow")


COLUMNS, BEAM_Z = ((1.14, 0.18), (1.37, 0.12)), 1.4
"""Where the columns beside the stage stand, on either side of its middle, and where the beam on top of them is."""


def stage(m):
    """Round, up two steps, with a curved wall, a screen and mixing desks behind it."""
    for rx, ry, z in ((1.32, 0.92, 0.1), (1.14, 0.78, STAGE)):
        edge = [(x, min(y, 0.64)) for x, y in oval(rx, ry, 0, 352.5, 47)]
        m.loft(
            [[(x * k, y * k, h) for x, y in edge] for k, h in ((1, 0), (1, z - 0.02), (0.985, z))],
            lambda face: "#a5a79a" if face.normal.z > 0.3 else "#5f6058",
        )

        def paint(point, rx=rx, ry=ry):
            far = math.hypot(point.x / rx, (point.y + 0.3) / ry)
            return mixed(mixed("#c4c6ba", "#9a9a8e", far), "#5f7672", (point.y - 0.05) * 1.6)

        round_floor(m, rx * 0.985, ry * 0.985, 0.62, z + 0.002, paint)
    wall = oval(BACK, 0.62, 169, 11, 32)
    m.sheet([[(x, y, 1.18 * k / 8) for x, y in wall] for k in range(9)], wall_color(()), blend=True)
    for s in (-1, 1):
        for x, y in COLUMNS:
            with m.at(s * x, y):
                column(m, BEAM_Z, 0.107)
        beam = curve([(s * x, y, 0.0) for x, y in ((0.55, 0.5), (0.9, 0.36), *COLUMNS, (1.7, 0.4))], 20)[::s]
        for wide, z1, z2, color in ((0.115, BEAM_Z, BEAM_Z + 0.075, "#7d8b8e"), (0.13, BEAM_Z + 0.075, BEAM_Z + 0.095, "#a3b0b2")):
            edge = [(x, y) for x, y, _ in beam]
            m.loft([[(x, y - wide, z) for x, y in edge] + [(x, y + wide, z) for x, y in edge[::-1]] for z in (z1, z2)], color)
        desk(m, s)
        for x in (0.62, 0.84):  # what the loudspeakers hang from
            m.tube([(s * x, 0.42, 1.2), (s * x, 0.44, H + 0.17)], 0.016, "#3d4a50", sides=8)
        for k in range(4):
            m.tube([(s * 0.62, 0.43, 1.6 + 0.13 * k), (s * 0.84, 0.43, 1.6 + 0.13 * k)], 0.012, "#3d4a50", sides=6)
        with m.at(s * 0.74, 0.27, 1.12, turn=-s * 16, tilt=6):
            loudspeaker(m, 0.6)
        rail(m, [(s * 0.98, -0.36, STAGE), (s * 1.06, -0.52, 0.1), (s * 1.12, -0.66, 0.0)])
    with m.at(0, 0.44, STAGE):
        screen(m)


def console(m):
    """The DJ's desk: two turntables on wings, buttons in between, glowing tubes around it and its lit sign."""
    body = oval(0.6, 0.3, 180, 360, 24)
    m.loft(
        [[(x * w, y * w, z) for x, y in [*body, (0.5, 0.1), (-0.5, 0.1)]] for w, z in ((0.9, 0), (0.98, 0.1), (1, 0.31))],
        lambda face: "#221a34" if face.calc_center_median().z < 0.1 else "#2e2446",
    )
    half = [(0.0, 0.08), (0.18, 0.11), (0.34, 0.2), (0.52, 0.22), (0.68, 0.12), (0.72, -0.04), (0.62, -0.19), (0.42, -0.28), (0.2, -0.33)]
    outline = loop([*[(-x, y) for x, y in half[:0:-1]], *half, (0.0, -0.345)], 56)[::-1]

    def ring(k, z):
        return [(x * k, y * k, z + 0.085 * min(1.1, abs(x * k) / 0.65) ** 2) for x, y in outline]

    m.loft(
        [ring(0.95, 0.27), ring(1.0, 0.29), ring(1.0, 0.315), ring(0.97, 0.32), ring(0.97, 0.345), ring(0.93, 0.355)],
        lambda face: "#6a5a4c" if face.calc_center_median().z < 0.33 + 0.085 * (face.calc_center_median().x / 0.65) ** 2 else "#40362f",
        open_ends=(True, True),
    )
    m.sheet([[*ring(k, 0.355), ring(k, 0.355)[0]] for k in (0.93, 0.6, 0.3, 0.02)], "#566f78")
    for s in (-1, 1):
        for z in (0.13, 0.225):
            m.tube([(s * x, y, z) for x, y in oval(0.67, 0.37, 16, -50, 12)], 0.024, CYAN, sides=8, material="glow")
        with m.at(s * 0.47, -0.02, 0.425, lean=-s * 9, tilt=4):

            def record(face):
                x, y, _ = face.calc_center_median()
                if face.normal.z < 0.5:
                    return "#17989c"
                far = math.hypot(x, y)
                if far > 0.172:
                    return CYAN
                if far < 0.032:
                    return PINK if far > 0.012 else "#ffffff"
                shine = (math.degrees(math.atan2(y, x)) + 65) % 180 < 40
                return "#4c4d58" if shine else "#24242c" if far > 0.115 else "#17171d"

            m.lathe(
                [
                    (0.2, -0.05),
                    (0.208, 0.03),
                    (0.2, 0.042),
                    (0.172, 0.044),
                    (0.17, 0.038),
                    (0.115, 0.038),
                    (0.032, 0.038),
                    (0.032, 0.041),
                    (0.012, 0.041),
                    (0.01, 0.055),
                    (0, 0.056),
                ],
                record,
                sides=36,
                material="glow",
            )
            with m.at(s * 0.215, 0.1):
                m.lathe([(0.045, -0.05), (0.045, 0.05), (0, 0.05)], "#245a68", sides=14)
                with m.at(z=0.05):
                    m.ball(0.032, "#5f94a4", sides=10)
            m.tube(
                [(s * 0.215, 0.1, 0.075), (s * 0.12, 0.075, 0.085), (s * 0.04, 0.03, 0.07), (s * 0.0, -0.01, 0.055)],
                0.014,
                "#a4c8d6",
                sides=8,
            )
    with m.at(0, -0.14, 0.352, tilt=12):
        m.loft(
            [
                [(x * w, y * h, z) for x, y in ((-1.0, -1), (1.0, -1), (0.82, 1), (-0.82, 1))]
                for w, h, z in ((0.25, 0.125, 0), (0.255, 0.13, 0.03), (0.235, 0.112, 0.05))
            ],
            shades("#8c44b4", "#5a2480"),
        )
        for i in range(7):
            for j in range(4):
                spread = 0.062 - 0.0035 * j
                with m.at((i - 3) * spread, -0.075 + 0.05 * j, 0.05):
                    m.box(
                        spread - 0.01,
                        0.038,
                        0.01,
                        (PINK, CYAN, "#d8f03a", "#ff70e0", "#7a5af0")[(i * 2 + j * 3) % 5],
                        bevel=0.003,
                        material="glow",
                    )
    for k in range(3):  # red cables
        m.tube(
            [
                (0.7 + 0.035 * k + 0.05 * math.cos(a), 0.16, 0.13 + 0.06 * math.sin(a) + 0.02 * k)
                for a in (math.tau * t / 12 for t in range(13))
            ],
            0.011,
            "#c8404a",
            sides=6,
        )
    with m.at(0, -0.36, 0.0, tilt=-9):
        outer, inner = [(-0.43, 0), (0.43, 0), (0.5, 0.3), (-0.5, 0.3)], [(-0.385, 0.04), (0.385, 0.04), (0.44, 0.262), (-0.44, 0.262)]
        m.slab(outer, 0.07, "#8a1f74")
        m.loft(
            [[(x, y, z) for x, z in points] for points, y in ((outer, 0.0), (inner, -0.02))],
            lambda face: "#ff62d8" if face.normal.z > 0.1 else "#d02aa4",
            open_ends=(True, True),
            material="glow",
        )
        with m.at(0, -0.006):
            m.slab(inner, 0.006, "#5fd4d0", material="glow")
            with m.at(0, -0.002):
                m.slab([(0.1, 0.04), (0.385, 0.04), (0.44, 0.262), (0.24, 0.262)], 0.002, "#a4f4ee", material="glow")
        plaque = [
            (-0.37, 0.05),
            (0.37, 0.05),
            (0.4, 0.08),
            (0.4, 0.18),
            (0.36, 0.21),
            (0.22, 0.22),
            (0.17, 0.26),
            (0.1, 0.27),
            (0.075, 0.34),
            (-0.075, 0.34),
            (-0.1, 0.27),
            (-0.17, 0.26),
            (-0.22, 0.22),
            (-0.36, 0.21),
            (-0.4, 0.18),
            (-0.4, 0.08),
        ]
        for grow, y, color in ((0.018, -0.03, "#8a68c8"), (0.0, -0.045, "#1a1430")):
            with m.at(0, y):
                m.slab([(x * (1 + grow * 2.5), 0.17 + (z - 0.17) * (1 + grow * 6)) for x, z in plaque], 0.03, color, back_face=True)
        with m.at(0, -0.047, 0.125):
            m.text(
                "ICE BEATS",
                0.108,
                lambda point: mixed("#4ff0ff", "#e6b4ff", (point.z + 0.05) / 0.1),
                depth=0.01,
                bold=0.03,
                width=0.68,
                material="glow",
                blend=True,
            )
        for i, high in enumerate((1, 1, 2, 3, 2, 1, 1)):
            for k in range(high):
                with m.at(-0.12 + 0.04 * i, -0.048, 0.2 + 0.034 * k):
                    m.box(0.032, 0.008, 0.025, ("#dffcff", "#a890ff", "#7a5af0")[k], bevel=0.003, material="glow")


# --- small things ---


def plant(m, size):
    """Round, smooth and blue-green like a glass pineapple, with a crown of leaves that curl over."""

    def color(at):
        around = abs(math.atan2(at.x, -at.y)) / 1.2
        return mixed("#0a6f96", "#25dccf", min(1, around) ** 1.6 * 0.75 + 0.45 * max(0, at.z / size - 0.55))

    outline = ((0.42, 0), (0.6, 0.1), (0.69, 0.27), (0.72, 0.48), (0.68, 0.7), (0.58, 0.88), (0.42, 1.0), (0, 1.05))
    m.lathe([(size * r, size * z) for r, z in outline], color, sides=28, blend=True)
    for count, long, up, start in ((10, 0.78, 0.3, 0), (8, 0.58, 0.55, 20), (6, 0.32, 0.74, 5)):
        for k in range(count):
            far, high = long * (1 + 0.07 * math.sin(k * 2.7)), up * (1 + 0.1 * math.sin(k * 4.1 + 1))
            rows = []
            for t, wide in ((0, 0.05), (0.2, 0.09), (0.42, 0.125), (0.64, 0.135), (0.82, 0.105), (0.95, 0.055), (1.02, 0.008)):
                out, rise = far * math.sin(1.75 * t) / 0.99, high * math.sin(2.55 * t) ** 0.9 if t < 1 else high * 0.5
                rows.append([(size * (0.04 + out), size * y * wide, size * (rise + 0.03 * abs(y))) for y in (1, 0.45, 0, -0.45, -1)])
            with m.at(z=size * 0.97, turn=start + (k + 0.12 * math.sin(k * 3.3)) * 360 / count):

                def shade(at, far=far):
                    """Darker at its foot and along its middle."""
                    return mixed("#0b8494", "#52fbe9", 1.15 * at.x / size / far - 0.05 - (0.22 if abs(at.y) < 0.01 * size else 0))

                m.sheet(rows, shade, smooth=True, blend=True)
                m.sheet([row[::-1] for row in rows], "#0e7480", smooth=True)


def joystick(m):
    """In neon, on a black rack before a wall that faces -Y."""
    for a, b in (
        ((-0.2, 0.05), (0.2, 0.05)),
        ((-0.2, -0.14), (0.2, -0.14)),
        ((-0.13, 0.05), (-0.13, -0.14)),
        ((0.13, 0.05), (0.13, -0.14)),
    ):
        m.tube([(a[0], 0.03, a[1]), (b[0], 0.03, b[1])], 0.012, "#14181c", sides=6)
    left, front, right, back = (-0.2, 0.0), (-0.09, -0.09), (0.21, -0.03), (0.09, 0.06)
    neon(
        m,
        (
            [left, front, right, back, left, (-0.19, -0.08), (-0.09, -0.18), (0.2, -0.11), right],
            [front, (-0.09, -0.18)],
            [(0.02 + x, -0.01 + z) for x, z in oval(0.07, 0.035, count=14)],
            [(-0.12 + x, 0.005 + z) for x, z in oval(0.03, 0.018, count=10)],
            [(0.0, 0.0), (-0.025, 0.16), (0.025, 0.175), (0.045, 0.0)],
            [(0.0 + x, 0.17 + z) for x, z in oval(0.028, 0.018, count=10)],
        ),
        "#ff5ae8",
    )


def neon_dancer(m):
    """A penguin that dances, in neon on a round dark sign that faces -Y."""
    with m.at(tilt=90):
        m.lathe(
            [(0.26, 0), (0.27, 0.03), (0.26, 0.06), (0.235, 0.065), (0.23, 0.045), (0, 0.045)],
            lambda face: "#1c222c" if face.calc_center_median().to_2d().length > 0.2 else "#33506e",
            sides=32,
        )
        with m.at(z=0.046):
            m.cyl(0.17, 0.002, "#3d6080", sides=28)
    body = [(0.085 * math.cos(a) + 0.02 * math.sin(a), 0.135 * math.sin(a)) for a in (math.tau * k / 24 for k in range(25))]
    wings = [
        curve([(s * 0.08, 0.05), (s * 0.13, up * 0.7 + 0.04), (s * 0.17, up), (s * 0.12, up * 0.55 - 0.02), (s * 0.085, -0.01)], 9)
        for s, up in ((-1, -0.03), (1, 0.15))
    ]
    feet = [[(x + a, z + b) for a, b in oval(0.035, 0.018, count=10)] for x, z in ((-0.06, -0.15), (0.07, -0.14))]
    neon(m, (body, *wings, *feet), "#4fffb4", r=0.01, y=-0.07)
    for x, z, ink in ((-0.015, 0.075, "#ffffff"), (0.05, 0.075, "#ffffff"), (0.018, 0.035, "#ffb52e")):
        with m.at(x, -0.07, z):
            m.box(0.028, 0.014, 0.022, ink, bevel=0.005, material="glow")


def poster(m):
    with m.at(0, -0.012):
        m.slab([(-0.25, -0.42), (0.25, -0.42), (0.25, 0.42), (-0.25, 0.42)], 0.012, "#101014")
        for shape, y, color in (
            ([(-0.25, 0.42), (-0.25, 0.22), (0.02, 0.33), (0.25, 0.35), (0.25, 0.42)], -0.001, "#ffffff"),
            ([(-0.25, 0.42), (-0.25, 0.245), (0.02, 0.35), (0.25, 0.37), (0.25, 0.42)], -0.002, "#6a2c8a"),
            ([(-0.25, -0.28), (0.25, -0.4), (0.25, -0.11), (-0.02, -0.15), (-0.25, -0.12)], -0.001, "#ffffff"),
            ([(-0.25, -0.28), (0.25, -0.4), (0.25, -0.13), (-0.02, -0.17), (-0.25, -0.14)], -0.002, "#8a2c80"),
            ([(-0.25, -0.42), (0.25, -0.42), (0.25, -0.31), (-0.25, -0.22)], -0.003, "#eceaf0"),
        ):
            with m.at(0, y):
                m.slab(shape, 0.001, color)
        for text, z, size, ink, lean in (
            ("DANCE", 0.19, 0.15, "#ffffff", -4),
            ("BATTLE", 0.0, 0.14, "#ffffff", -2),
            ("JOIN IN!", -0.325, 0.075, "#101014", 9),
        ):
            with m.at(0, -0.006, z, lean=lean):
                m.text(text, size, ink, depth=0.008, bold=0.03, width=0.42)
        for x, z, size in ((-0.16, 0.35, 0.07), (0.17, -0.2, 0.075)):
            for y, grow, color in ((-0.004, 1.3, "#101014"), (-0.008, 1.0, LIME)):
                with m.at(x, y, z, tilt=90):
                    f.star(m, size * grow, color, h=0.004)


def sign_up(m):
    """A dark table with a list to sign and pencils."""
    for x in (-0.16, 0.16):
        for y in (-0.09, 0.09):
            with m.at(x, y):
                m.box(0.045, 0.045, f.TABLE - 0.04, "#2a2422", bevel=0.006)
    with m.at(z=f.TABLE - 0.045):
        m.box(0.42, 0.28, 0.045, shades("#4a413c", "#2f2826"), bevel=0.01)
    with m.at(0.03, 0, f.TABLE, turn=18):
        m.box(0.16, 0.21, 0.01, "#a8683a", bevel=0.004)
        with m.at(0, -0.005, 0.01):
            m.box(0.13, 0.17, 0.003, "#ffffff")
            for k in range(5):
                with m.at(-0.008 * (k % 2), 0.045 - 0.027 * k, 0.003):
                    m.box(0.09, 0.005, 0.001, "#5a5a68")
        with m.at(0, 0.09, 0.01):
            m.box(0.07, 0.03, 0.014, "#c8ccd4", bevel=0.005)
            m.tube([(-0.02, 0.01, 0.012), (0, 0.035, 0.016), (0.02, 0.01, 0.012)], 0.006, "#c8ccd4", sides=6)
    for x, y, turn in ((-0.14, 0.03, 65), (0.17, 0.03, 75)):
        with m.at(x, y, f.TABLE + 0.009, turn=turn), m.at(-0.055, lean=90):
            m.cyl(0.009, 0.09, "#f0b82e", sides=6)
            with m.at(z=0.09):
                m.cyl(0.009, 0.022, "#e8c8a0", top=0.001, sides=6)
            with m.at(z=-0.016):
                m.cyl(0.009, 0.016, "#f08a9a", sides=6)


HEADS = ((0.0, 0.0), (0.56, 0.1))
BARS = (
    [(0.1, 0.03), (0.17, 0.03), (0.17, 0.72), (0.1, 0.7)],
    [(0.66, 0.13), (0.73, 0.13), (0.73, 0.84), (0.66, 0.82)],
    [(0.1, 0.52), (0.73, 0.64), (0.73, 0.84), (0.1, 0.72)],
)


def woven_note(m, x, y, z, turn, size, color, edges):
    """In the carpet, with a thin dark outline, as far as the carpet goes: up to `edges`, each as (a, b, c) for a * x + b * y >= c."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))

    def grown(bar, by):
        middle = [sum(at) / 4 for at in zip(*bar, strict=True)]
        return [tuple(p + math.copysign(by, p - q) for p, q in zip(point, middle, strict=True)) for point in bar]

    for grow, up, shade in ((0.009 / size, 0.0, "#4a123e"), (0.0, 0.0012, color)):
        shapes = [grown(bar, grow) for bar in BARS]
        shapes += [[(hx + a, hy + b) for a, b in oval(0.18 + grow, 0.13 + grow, 0, 345, 23)] for hx, hy in HEADS]
        for k, shape in enumerate(shapes):
            points = [(x + (a * c - b * s) * size, y + (a * s + b * c) * size) for a, b in shape]
            for a, b, least in edges:
                points = clipped(points, lambda p, a=a, b=b, least=least: least - a * p[0] - b * p[1])
            if len(points) > 2:
                m.loft([[(a, b, h) for a, b in points] for h in (z + up - 0.004, z + up + 0.0001 * k)], shade)


def cocktail_table(m):
    """Round and shiny, on a foot with four curved legs, with cans and a sheet of music on it."""
    r = 0.25
    for a in (45, 135, 225, 315):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.tube(
            [(0.02 * c, 0.02 * s, 0.1), (0.07 * c, 0.07 * s, 0.075), (0.12 * c, 0.12 * s, 0.03), (0.17 * c, 0.17 * s, 0.018)],
            0.02,
            "#3a3438",
            sides=8,
        )
    m.lathe([(0.035, 0.04), (0.028, 0.12), (0.03, f.TABLE - 0.07), (0.1, f.TABLE - 0.04)], "#4a4448", sides=12)
    with m.at(z=f.TABLE - 0.035):
        m.lathe(
            [(r * 0.96, 0), (r, 0.012), (r, 0.028), (r * 0.97, 0.035), (0, 0.035)],
            lambda face: "#c4bccc" if face.normal.z > 0.6 else "#4c464e",
            sides=32,
        )
    with m.at(z=f.TABLE + 0.001):
        for x, w, color in ((-0.1, 0.05, "#e2deea"), (0.02, 0.022, "#dcd8e4"), (0.12, 0.045, "#d8c49a")):
            ends = [math.sqrt((r * 0.95) ** 2 - (x + k * w) ** 2) for k in (-1, 1)]
            with m.at(turn=-38):
                m.sheet([[(x - w, -ends[0], 0), (x + w, -ends[1], 0)], [(x - w, ends[0], 0), (x + w, ends[1], 0)]], color)
        for turn, y in ((-14, -0.03), (10, -0.07)):
            with m.at(0.03, y, 0.001 - y * 0.02, turn=turn):
                m.box(0.15, 0.11, 0.003, "#f4d4e4" if y < -0.05 else "#e8a8c4")
                for k in range(4):
                    with m.at(0.01 * (k % 2), 0.035 - 0.022 * k, 0.003):
                        m.box(0.1, 0.004, 0.001, "#5a3a50")
        for x, y in ((-0.1, 0.07), (0.11, 0.1)):
            with m.at(x, y):
                can = [
                    (0.034, 0),
                    (0.038, 0.008),
                    (0.038, 0.028),
                    (0.0385, 0.029),
                    (0.0385, 0.062),
                    (0.038, 0.063),
                    (0.038, 0.085),
                    (0.032, 0.094),
                    (0.028, 0.09),
                    (0.012, 0.09),
                    (0.01, 0.085),
                    (0, 0.085),
                ]
                m.lathe(
                    can,
                    lambda face: (
                        "#f0502e"
                        if 0.029 < face.calc_center_median().z < 0.062 and face.calc_center_median().to_2d().length > 0.03
                        else "#3a3034"
                    ),
                    sides=16,
                )


def steps(m, edge, count=2, tread=0.17):
    """Steps up to the carpet, whose left edge runs through the points of `edge` from the back to the front."""
    for k in range(count):
        out = tread * (count - 1 - k)
        z = UP * (k + 1) / count
        front = edge[-1][1] + out / 50  # so that no two are in one plane
        line = [(x - out, y) for x, y in edge[:-1]] + [(edge[-1][0] - out, front)]
        points = [*line, (W / 2, front), (W / 2, edge[0][1] - 0.6), (edge[0][0] + 0.4, edge[0][1])]
        m.loft([[(x, y, h) for x, y in points] for h in (0, z - 0.012)], "#3f3a3c")
        m.loft(
            [[(x + (0.012 if h > z - 0.01 and i < len(line) else 0), y, h) for i, (x, y) in enumerate(points)] for h in (z - 0.012, z)],
            shades("#5f5858", "#7d7474"),
        )
        for wide, start, color in ((0.028, 0.014, "#8f8585"), (0.01, 0.1, "#4c4646")):
            m.sheet([[(x + start, y, z + 0.0015), (x + start + wide, y, z + 0.0015)] for x, y in line[::-1]], color)


def light_floor(m):
    """The dance floor: tiles in a thick dark frame. The game lights them up in time: see src/render/roomParts.ts."""
    corners = TILED
    m.loft(
        [[(x * k, y * k, z) for x, y in corners] for k, z in ((1.0, 0), (1.0, 0.045), (0.985, 0.058))],
        shades("#3c3633", "#1f1b1a"),
        open_ends=(False, True),
    )
    inside = [(x * 0.93, y * 0.92) for x, y in corners]
    m.sheet([[(*[p * k for p in point], z) for point in [*corners, corners[0]]] for k, z in ((0.985, 0.058), (0.95, 0.07))], "#4a433f")
    m.sheet(
        [[(*[p * 0.95 for p in point], 0.07) for point in [*corners, corners[0]]], [(*point, 0.066) for point in [*inside, inside[0]]]],
        "#3c3633",
    )
    m.loft([[(x * 0.96, y * 0.96, z) for x, y in corners] for z in (0.02, 0.05)], "#2c2624")
    for i in range(6):
        for j in range(4):
            color = TILES[(i * 2 + j * 3) % 5]
            with m.at(-1.325 + i * 0.53, -0.77 + j * 0.513, 0.05):
                if i in (0, 5) and j in (0, 3):  # cut off
                    x, y = (0.24 if i == 0 else -0.24), (0.2325 if j == 0 else -0.2325)
                    cut = [(x, y), (-x, y), (x, -y)] if x * y > 0 else [(x, y), (x, -y), (-x, y)]
                    m.loft([[(*p, z) for p in cut] for z in (0, 0.012)], "#2c2624")
                else:
                    m.box(0.48, 0.465, 0.012, color, material="glow")
                # Shaded at the left and at the back, as it lies deeper than the bars.
                left, back = (0.0 if i == 0 and j in (0, 3) else -0.24), (0.0 if j == 3 and i in (0, 5) else 0.2325)
                if left:
                    m.sheet([[(left, y, 0.0162), (left + 0.022, y, 0.0162)] for y in (-0.2325, 0.2325)], "#200808", material="glass")
                if back:
                    m.sheet([[(x, y, 0.0162) for x in (-0.24, 0.24)] for y in (back - 0.022, back)], "#200808", material="glass")
    seams = [((0.53 * k, -1.03), (0.53 * k, 1.03)) for k in (2, 1, 0, -1, -2)]
    seams += [((-1.58, y), (1.58, y)) for y in (-0.5135, 0.0, 0.5135)]
    for n, ((x1, y1), (x2, y2)) in enumerate(seams):
        long = math.hypot(x2 - x1, y2 - y1)
        with m.at((x1 + x2) / 2, (y1 + y2) / 2 - 0.0005, 0.05, turn=0 if y1 == y2 else 90):
            m.box(
                long,
                0.05,
                0.018 if n < 5 else 0.0184,
                lambda face: "#7a736e" if math.floor(face.calc_center_median().x * 5) % 3 == 0 else "#625b57",
                bevel=0.006,
            )


def build(m):
    f.floor(m, ("#4d5a6a",), tile=W)
    floor_around(m)
    f.walls(m, DARK, DARKER)
    with m.at(0, D / 2):
        painted(m, -1.95, -1.05, planks=False)
        painted(m, 0.75, 1.65, planks=False)
    # Over the beam they are lit up by the lamps, and the back wall is higher for that.
    wall = [(MIDDLE + x, 1.55 + y) for x, y in oval(BACK, 0.62, 150, 30, 40)]
    for points, z1, z2 in (
        (wall, 1.18, H),
        ([(-1.95 + 0.075 * k, D / 2 - 0.0095) for k in range(13)], BEAM + 0.15, H),
        ([(0.75 + 0.075 * k, D / 2 - 0.0095) for k in range(13)], BEAM + 0.15, H),
        ([(-W / 2 + W * k / 90, D / 2 - 0.04) for k in range(91)], H, H + 0.2),
    ):
        backdrop(m, points, z1, z2)
    m.sheet([[(x, y, H) for x, y in wall], [(x, D / 2 - 0.04, H) for x, _ in wall]], haze, blend=True)
    with m.at(0, D / 2 + 0.05, H + 0.01):
        m.box(W + 0.24, 0.17, 0.19, DARK)
        with m.at(0, -0.01, 0.19):
            m.box(W + 0.26, 0.2, 0.04, DARKER, bevel=0.01)
    with m.at(-W / 2, turn=90):
        painted(m, -D / 2, 0.75, lamps=((-1.75, 0.35, "#e02c4a", 0.55), (-0.6, 1.7, "#4a5ae0", 0.6), (0.5, 1.6, "#9a40ff", 0.5)))
    with m.at(W / 2, turn=-90):
        painted(m, -1.45, D / 2, lamps=((-0.9, 0.95, "#e0a02e", 0.55), (0.35, 0.8, "#8a3af0", 0.5), (1.7, 0.5, "#c04a8a", 0.5)))
    # Two steps down in front.
    for k in range(2):
        with m.at(-0.05, -D / 2 - 0.06 - 0.12 * k, -0.1):
            m.box(3.7, 0.12, 0.07 - 0.035 * k, shades("#6a6262", "#4a4444"), bevel=0.01)

    # The door, up two round steps, in a wall across the left corner. It opens for whoever comes by: see src/render/roomParts.ts.
    with m.at(-2.575, 1.475, turn=49.4):
        f.pierced(m, -0.957, 0.957, H, DARK, [(-0.3, 0.3, 0, 1.12 + UP)])
        lamps = ((-0.63, 1.78, "#b060ff", 0.55), (0.42, 1.77, "#f0e060", 0.5))
        for x1, x2, z1 in ((-0.957, -0.3, 0), (0.3, 0.957, 0), (-0.3, 0.3, 1.12 + UP)):
            painted(m, x1, x2, z1, lamps=lamps, beam=z1 == 0)
        for r, z in ((0.54, UP / 2), (0.39, UP)):
            m.loft(
                [[(x * k, y * k, h) for x, y in oval(r, r, 180, 360, 28)] for k, h in ((1, 0), (1, z - 0.014), (0.97, z))],
                lambda face: "#9a94ac" if face.normal.z > 0.9 else "#b4aec4" if face.normal.z > 0.2 else "#5f5a6e",
            )
        with m.at(0, 0.06):
            m.box(0.6, 0.14, UP, "#7e788d")
        with m.at(z=UP):
            door_frame(m, 0.6, 1.12)
        for s in (-1, 1):
            with m.at(s * 0.55, -0.3, turn=-s * 18):
                m.box(0.09, 0.42, 0.09, shades("#565058", "#2e2a30"), bevel=0.01, top=(0.8, 1))
            rail(m, [(s * 0.5, -0.12, 0.08), (s * 0.55, -0.29, 0.08), (s * 0.6, -0.46, 0.02)])
        with m.at(0, -0.1):
            arch(m, 0.5, top=1.2)
        with m.at(0, -0.02):  # what fills the arch
            m.slab([(x, 1.27 + z) for x, z in oval(0.48, 0.42, 0, 180, 20)], 0.01, "#27606c")
            with m.at(0, -0.004):
                m.slab([(x, 1.27 + z) for x, z in oval(0.4, 0.33, 0, 180, 20)], 0.004, "#2f7480")
        with m.at(0, -0.12, 1.34, tilt=4):
            m.box(0.46, 0.09, 0.23, "#12381a", bevel=0.02)
            with m.at(0, -0.048, 0.02):
                m.box(0.42, 0.012, 0.19, "#38f04e", bevel=0.006, material="glow")
                with m.at(0, -0.013, 0.095):
                    m.slab(
                        [(-0.14, 0), (-0.06, -0.055), (-0.06, -0.018), (0.07, -0.018), (0.07, 0.018), (-0.06, 0.018), (-0.06, 0.055)],
                        0.006,
                        "#eafff0",
                        material="glow",
                    )
                    neon(m, [[(0.06, 0.06), (0.13, 0.06), (0.13, -0.06), (0.06, -0.06)]], "#eafff0", r=0.01)
    m.sheet([[(-W / 2, 0.75, H), (-1.95, D / 2, H)], [(-W / 2, D / 2, H), (-W / 2, D / 2, H + 0.0001)]], "#24505a")

    # The evening outside: snow, a bank of it at the back, and firs.
    def evening(point):
        return mixed("#6f8fc4", "#34487e", (point.z - 0.2) / 1.3)

    m.sheet(
        [[(-W / 2, 0.8, UP - 0.01), (-1.95, D / 2, UP - 0.01)], [(-W / 2, D / 2, UP - 0.01), (-W / 2, D / 2, UP - 0.009)]],
        "#b9cbe6",
        material="glow",
    )
    m.sheet([[(x, D / 2 - 0.04, 0.2 * k) for x in (-W / 2, -2.05)] for k in range(10)], evening, material="glow", blend=True)
    m.sheet([[(-W / 2 + 0.04, y, 0.2 * k) for y in (0.95, D / 2)] for k in range(10)], evening, material="glow", blend=True)
    for x, size, color in ((-2.86, 0.62, "#2a3a68"), (-2.62, 0.8, "#22305a"), (-2.38, 0.55, "#2a3a68")):
        for k in range(3):
            wide, low = size * (0.3 - 0.07 * k), UP + 0.1 + size * 0.27 * k
            with m.at(x, D / 2 - 0.06 - 0.004 * k):
                m.slab([(-wide, low), (wide, low), (0, low + size * 0.42)], 0.004, color, material="glow")
    bank = [(-W / 2 + 0.12 * k, UP + 0.13 + 0.06 * math.sin(k * 1.1)) for k in range(10)]
    m.sheet(
        [[(x, 1.99, UP - 0.01) for x, _ in bank], [(x, 2.03, z - 0.04) for x, z in bank], [(x, 2.09, z) for x, z in bank]],
        lambda point: mixed("#a4b8da", "#d6e2f4", (point.z - UP) / 0.17),
        material="glow",
        blend=True,
    )
    m.aisle(
        (-3.35, 1.95, UP),
        (-2.8, 1.67, UP),
        (-2.35, 1.28, UP),
        (-2.12, 1.05),
        (-2.27, 0.45),
        (-2.2, -0.6),
        (-2.05, -1.7),
        (-1.6, -2.03),
        (-0.6, -2.03),
    )
    m.aisle((0.1, -2.03), (1.35, -2.03), (1.72, -1.2), (1.74, -0.6), (1.7, 0.25))
    # Between the rows of those who dance, and up the steps to the carpet, which begin right where the first point is.
    m.side_way("floora", (-1.9, -0.55), (-1.78, -0.53, 0.06), (-1.2, -0.45, 0.06), (-0.5, -0.45, 0.06))
    m.side_way("floorb", (1.6, -0.57), (1.48, -0.55, 0.06), (0.9, -0.45, 0.06), (0.2, -0.45, 0.06))
    m.side_way("carpet", (2.08, 0.25), (2.32, 0.25, UP), (2.45, 0.25, UP))
    m.side_way("table", (2.16, -0.6), (2.43, -0.59, UP))
    # In between the two chairs in front.
    m.side_way("tablefront", (1.86, -1.48), (2.04, -1.74, UP), (2.5, -1.84, UP), (2.67, -1.74, UP), (2.66, -1.52, UP))
    m.side_way("chat", (-1.62, 0.38))

    with m.at(MIDDLE, FLOOR_Y):
        light_floor(m)
        for i in range(12):  # all facing the player, and nobody right behind another
            m.spot("dance", -1.15 + (i % 4) * 0.7 + (i // 4 % 2) * 0.2, -0.72 + (i // 4) * 0.7, 0.06)
    with m.at(MIDDLE, 1.55):
        stage(m)
        m.spot("staff", 0, -0.32, STAGE)
    with m.at(MIDDLE, 0.82, scale=1.12):
        console(m)
    for s in (-1, 1):
        with m.at(MIDDLE + s * 1.51, 1.2, turn=-s * 12):
            loudspeaker(m, 0.8)
        with m.at(MIDDLE + s * 1.62, 2.03, 1.3, turn=-s * 15):
            loudspeaker(m, 0.48)
    m.way_to("boilerRoom", MIDDLE + 1.51, 1.15, 0.5)  # this one hides a ladder, and is far enough from both doors to tap
    with m.at(MIDDLE + 1.51, 1.2, turn=-12):  # sockets with cables
        for y, z, color in ((0.02, 0.42, "#b03040"), (-0.02, 0.28, "#8a939c")):
            with m.at(0.215, y, z, lean=90):
                m.lathe([(0.04, 0), (0.045, 0.02), (0.025, 0.03), (0, 0.028)], "#26282e", sides=12)
            m.tube(
                curve(
                    [(0.235, y, z), (0.34, y + 0.02, z - 0.02), (0.36, y + 0.08, z - 0.16), (0.32, y + 0.12, 0.02), (0.2, y + 0.3, 0.012)],
                    12,
                ),
                0.013,
                color,
                sides=6,
            )

    # The carpet, up two steps, and the stairs to the lounge under an arch in a wall across the right corner.
    edge = [(2.12, 1.94), (2.38, -0.6), (1.8, -D / 2)]
    steps(m, edge)

    def carpet(point):
        x, y = point.x - 2.7, (point.y + 0.35) * 0.62
        return lit(mixed("#c4418c", "#641b52", math.hypot(x, y) / 1.15), x, y, ((0.5, 0.75, "#6a2ab8", 0.3), (0.3, 1.3, "#5a1a4c", 0.4)))

    rows = []
    for k in range(31):
        y = -D / 2 + (D - 0.3) * k / 30
        (x1, y1), (x2, y2) = edge[1:] if y < edge[1][1] else edge[:2]
        left = x1 + (x2 - x1) * (y - y1) / (y2 - y1) + 0.13
        rows.append([(left + (W / 2 - left) * i / 8, y, UP + 0.004) for i in range(9)])
    m.sheet(rows, carpet, blend=True)
    for k, (x, y, turn, size, color, part) in enumerate(
        (
            (2.68, 0.2, -14, 0.8, "#7c2a68", 0),
            (2.42, 0.88, 10, 0.82, "#bd4386", 0),
            (2.36, -0.42, 22, 0.88, "#c8508f", 0),
            (2.72, -2.0, 24, 0.78, "#7c2a68", 1),
            (1.98, -2.12, 6, 0.8, "#a83878", 1),
        )
    ):
        # It ends at the steps, the wall and the front.
        (x1, y1), (x2, y2) = edge[part : part + 2]
        a, b = y1 - y2, x2 - x1
        steps_end = a * x1 + b * y1 + 0.135 * math.hypot(a, b)
        woven_note(m, x, y, UP + 0.006 + 0.002 * k, turn, size, color, ((a, b, steps_end), (-1, 0, 0.004 - W / 2), (0, 1, 0.004 - D / 2)))
    with m.at(2.4, 1.825, turn=-25):
        f.pierced(m, -0.885, 0.885, H, DARK, [(-0.01, 0.61, 0, 1.1 + UP)])
        lamps = ((-0.18, 1.76, "#ff9a50", 0.5), (0.76, 1.78, "#b060ff", 0.45))
        for x1, x2, z1 in ((-0.885, -0.01, 0), (0.61, 0.885, 0), (-0.01, 0.61, 1.1 + UP)):
            painted(m, x1, x2, z1, lamps=lamps, beam=z1 == 0)
        with m.at(0.3, 0, UP):
            door_frame(m, 0.62, 1.1)
            for i in range(7):  # going up, and narrower along the handrail
                left, right = -0.34, 0.31 - 0.07 * max(0, i - 1)
                with m.at((left + right) / 2, 0.055 + 0.05 * i):
                    m.box(right - left, 0.05, 0.1 * (i + 1) - 0.016, "#2c3230")
                    with m.at(0.004, -0.006, 0.1 * (i + 1) - 0.016):
                        m.box(right - left + 0.008, 0.062, 0.016, shades("#8f9c90", "#5a665c"), bevel=0.005)
            m.sheet([[(x, 0.4, z) for x in (-0.36, 0.36)] for z in (0, 1.15)], "#163a58")
            m.sheet([[(-0.36, 0.392, 0.52), (0.36, 0.392, 0.2)], [(-0.36, 0.392, 1.0), (0.36, 0.392, 0.62)]], "#46586e")
            slant = [(0.27, 0.03, 0.36), (-0.06, 0.36, 0.94)]
            m.tube(slant, 0.022, "#8a9ab4", sides=10)
            with m.at(*slant[0]):
                m.ball(0.036, "#6a7a94", sides=10)
            star = [
                (0.13 + r * math.sin(math.pi * k / 5), 0.8 + r * math.cos(math.pi * k / 5))
                for k, r in ((k, 0.075 if k % 2 == 0 else 0.036) for k in range(11))
            ]
            neon(m, [star], "#ffee2e", r=0.011, y=0.38)
            arrow = [(0.0, -0.09), (0.0, 0.02), (-0.045, 0.02), (0.02, 0.1), (0.085, 0.02), (0.04, 0.02), (0.04, -0.09), (0.0, -0.09)]
            neon(m, [[(x + 0.19, z + 0.59) for x, z in arrow]], "#a8f0ff", r=0.011, y=0.38)
            m.way_to("danceLounge", 0, -0.05, 0.6)
            with m.at(0, -0.1):
                arch(m, 0.47, top=1.18)
            with m.at(0, -0.02):
                m.slab([(x, 1.26 + z) for x, z in oval(0.45, 0.4, 0, 180, 20)], 0.01, "#27606c")
                with m.at(0, -0.004):
                    m.slab([(x, 1.26 + z) for x, z in oval(0.37, 0.31, 0, 180, 20)], 0.004, "#2f7480")
            with m.at(0, -0.08, 1.335, scale=0.8):
                joystick(m)
            m.tube([(0.16, -0.06, 1.24), (0.21, -0.09, 1.18), (0.29, -0.09, 1.16), (0.36, -0.07, 1.22)], 0.01, "#14181c", sides=6)
        with m.at(-0.55, -0.01, 0.78):
            poster(m)
        for z in (1.46, 1.62):
            m.tube([(-0.5, -0.03, z), (-0.16, -0.03, z)], 0.02, "#1c2026", sides=8)
        with m.at(-0.58, -0.06, 1.45, scale=1.15):
            neon_dancer(m)
        with m.at(-0.57, -0.41):
            sign_up(m)
    m.sheet([[(1.6, D / 2, H), (W / 2, 1.45, H)], [(W / 2, D / 2, H), (W / 2, D / 2, H + 0.0001)]], "#24505a")
    rail(m, [(2.18, 1.66, UP), (2.02, 1.52, 0.06), (1.86, 1.38, 0)])
    with m.at(2.66, -1.02, UP):
        cocktail_table(m)
        for _ in f.around(m, 0.5, (166, 34, 328)):
            armchair(m, "drink")
    with m.at(2.7, 0.75, UP):
        d.chat(m)

    # The sofa along the left wall, in two parts that are cut where they meet, with the mirror ball on it.
    slant = math.tan(math.radians(19))
    with m.at(-2.91, -0.495, turn=90):
        sofa(m, 1.67, 5, (slant, 0))
        with m.at(0.86):
            sofa_end(m)
        for i in range(4):
            m.spot("sit", -0.605 + 0.4 * i, -0.09, f.SEAT)
    with m.at(-2.91 + 0.222, -1.33 - 0.284, turn=128):
        sofa(m, 0.72, 2, (0, slant))
        with m.at(-0.02, -0.03, f.SEAT + 0.2, tilt=38, turn=60):
            mirror_ball(m, 0.2)
    with m.at(-1.62, 0.74):
        d.chat(m)

    # Low walls with plants at the front corners.
    for s, x in ((-1, -2.3), (1, 1.85)):
        low = curve([(s * W / 2, -1.81), (s * 3.0, -1.97), (s * (abs(x) + 0.45), -2.04), (x + s * 0.05, -2.0)], 18)
        ring = [*low, *[(a, b - 0.09) for a, b in low[::-1]]][::s]
        m.loft([[(a, b, z) for a, b in ring] for z in (0, 0.28)], shades("#4a3a3e", "#231c1f"))
        m.tube([(a, b - 0.045, 0.285) for a, b in low], 0.05, "#4c3b40", sides=10)
        with m.at(x, -1.99):
            m.lathe(
                [(0.135, 0), (0.135, 0.27), (0.155, 0.28), (0.155, 0.31), (0.13, 0.32), (0, 0.31)], shades("#4c3b40", "#231c1f"), sides=24
            )
            with m.at(z=0.31):
                plant(m, 0.19)

    # Colored spotlights and the pipes they hang from.
    truss(m, (-W / 2, 1.98, H + 0.02), (W / 2, 1.98, H + 0.02), 0.15, "#46545c", 26)
    for x, y, color, r in LAMPS:
        with m.at(x, y, LAMPS_Z, turn=x * 6):
            spotlight(m, color, r)
    # Pipes and scaffolding on the side walls.
    for s in (-1, 1):
        x = s * (W / 2 - 0.09)
        truss(m, (x, -D / 2, 1.5), (x, 0.72, 1.5), 0.2, "#4a5a78", 14)
    for s, y, color in ((-1, -1.73, "#ff3a3a"), (-1, -0.95, "#8a4af0"), (1, -0.42, "#f0a02e"), (1, -1.31, "#e0409a")):
        lattice(m, s * (W / 2 - 0.045), y, y + 0.36, color)
    ladder(m, -1.86, 2.08)
    m.tube(
        curve([(0.55, 0.8, 0.014), (0.75, 0.62, 0.014), (0.95, 0.72, 0.014), (1.1, 0.68, 0.014), (1.2, 1.0, 0.014)], 24),
        0.014,
        "#c03040",
        sides=6,
    )
