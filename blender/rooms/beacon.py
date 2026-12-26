"""On top of the lighthouse, in the open air: the great light in its house of glass, a telescope and a launch pad for jet packs."""

import itertools
import math

import backdrop
import decor as d
import furniture as f
from lib import curve
from mathutils import Vector, noise
from rough import mixed

MIDDLE = -0.6
"""The deck's middle. The launch pad sticks out to the right of it. All else here is seen from there."""
WIDE, DEEP, CUT = 2.85, 2.35, (1.25, 1.45)
TOWER = 0.58
"""How far behind the deck's middle the light's is."""
RAIL = 0.4
PAD = (3.42, -0.15, 0.08)
"""The middle of the launch pad: LAUNCH_PAD in src/sim/beacon.ts."""
PACKS = 0.62
"""How far back in their station the jet packs hang: PACK_STATION in src/sim/beacon.ts is right before that."""
STAIRS = (-2.7, -2.15, -0.85, 0.2)
"""The opening for the stairs: its left and right, front and back."""
SEA = -5.8

DECK, DECK_EDGE = "#c0b892", "#a79e78"
RINGS = ("#76767a", "#6a696b", "#5f5e60", "#535255")
STEEL, STEEL_LIGHT = "#77777d", "#a3a3aa"
OLIVE, OLIVE_LIGHT, OLIVE_DARK = "#7a6f45", "#a0966a", "#5a5232"
CREAM, GLASS_WARM, GLASS_COLD = "#f4f1b4", "#ffffc4", "#a4d4d2"
MAUVE, MAUVE_LIGHT, MAUVE_DARK = "#7b6a72", "#b3a8ab", "#54474f"
PIPE, PIPE_LIGHT = "#9cc4a2", "#c2e2c0"
SLATE, SLATE_LIGHT = "#4a465b", "#76748f"
STEEL_DARK = "#37343c"
BRONZE, BRONZE_LIGHT, BRONZE_DARK = "#7a5e58", "#a5867c", "#4b3936"


def corners(grow=0.0):
    """The eight corners of the deck, counter-clockwise from the front left."""
    w, dp, (cx, cy) = WIDE + grow, DEEP + grow, CUT
    return [(-w + cx, -dp), (w - cx, -dp), (w, -dp + cy), (w, dp - cy), (w - cx, dp), (-w + cx, dp), (-w, dp - cy), (-w, -dp + cy)]


def octagon(r):
    """Eight corners, with a side toward the front."""
    return [(r * math.cos(a), r * math.sin(a)) for a in (math.radians(22.5 + 45 * k) for k in range(8))]


def rounded(points, r, steps=5):
    """The same outline with its corners cut round, from `r` before each to `r` behind it."""
    result = []
    for i, p in enumerate(points):
        ends = []
        for q in (points[i - 1], points[(i + 1) % len(points)]):
            share = r / math.dist(p, q)
            ends.append((p[0] + (q[0] - p[0]) * share, p[1] + (q[1] - p[1]) * share))
        for t in (k / (steps - 1) for k in range(steps)):
            result.append(tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b for a, c, b in zip(ends[0], p, ends[1], strict=True)))
    return result


# --- the deck ---


def deck(m):
    """Rings of stone that get smaller, a floor with a lighter field on each side of the light, and the red tower below."""
    levels = [(0.0, 0.02), (0.02, 0.03), (0.02, 0.07), (0.0, 0.1)]
    for k in range(len(RINGS)):
        top, out = -k * 0.23, 0.13 - k * 0.075
        levels += [(top - 0.03, out), (top - 0.17, out - 0.005), (top - 0.21, out - 0.05), (top - 0.23, out - 0.09)]

    def stone(face):
        ring, down = divmod(-face.calc_center_median().z, 0.23)
        color = RINGS[max(0, min(3, int(ring)))]
        return mixed(color, "#b8b8c0", 0.25) if ring < 0 else mixed(color, "#26262a", 0.45) if down > 0.17 else color

    m.loft([[(x, y, z) for x, y in rounded(corners(out), 0.42)] for z, out in reversed(levels)], stone, open_ends=(True, True))
    # The tower, with a white ribbon that winds up it, as on the island. Each ring is so high, so far out, and slants so much.
    tower = ((SEA, 0.35, 0), (-4.3, 0.2, 0.16), (-2.9, 0.06, 0.16), (-0.8, -0.2, 0))
    m.loft(
        [[(x, y, z + slant * x) for x, y in rounded(corners(out), 0.42)] for z, out, slant in tower],
        lambda face: "#f0eee8" if abs((at := face.calc_center_median()).z - 0.16 * at.x + 3.6) < 0.3 else "#c0352c",
        open_ends=(True, True),
    )

    left, right, front, back = STAIRS
    points = corners(0.03)
    xs = [points[7][0], left, right, points[0][0], points[1][0], points[2][0]]

    def edge(x):
        """How far the floor goes to the front and the back there."""
        return points[2][1] - CUT[1] * min(1, (points[2][0] - abs(x)) / CUT[0])

    for x1, x2 in itertools.pairwise(xs):
        near, far = [edge(x1), edge(x2)], [-edge(x1), -edge(x2)]
        for low, high in ((near, [front] * 2), ([back] * 2, far)) if x1 == left else ((near, far),):
            m.sheet([[(x1, low[0], 0), (x2, low[1], 0)], [(x1, high[0], 0), (x2, high[1], 0)]], DECK)
    outer, inner = (rounded(corners(grow), 0.42) for grow in (0.03, -0.17))
    m.sheet([[(*p, 0.0015) for p in (*ring, ring[0])] for ring in (outer, inner)], DECK_EDGE)
    # Those behind the light can't be seen.
    light = [(x, y + TOWER) for x, y in octagon(2.02)]
    rim = [(x * 0.85, y * 0.85) for x, y in corners()]
    for (a, b), (c, e) in (
        ((light[4], light[5]), (rim[7], rim[0])),
        ((light[5], light[6]), (rim[0], rim[1])),
        ((light[6], light[7]), (rim[1], rim[2])),
        ((light[7], light[0]), (rim[2], rim[3])),
    ):
        field(m, a, b, c, e)


def field(m, a, b, c, e):
    """Light on the floor, from a line near the lamp to a bowed one near the railing. It is all of one color: so dark, there are only a few
    steps, and going from one to the next would leave pink and yellow stains."""

    def between(p, q, share):
        return [s + (t - s) * share for s, t in zip(p, q, strict=True)]

    rows = []
    for t in (k / 8 for k in range(8, -1, -1)):
        bow = 1 - 0.13 * t
        ends = [(0.12 + 0.76 * s, t * (bow + 0.13 * t * math.sin(math.pi * s))) for s in (k / 12 for k in range(13))]
        rows.append([(*between(between(a, b, s), between(c, e, s), far), 0.003) for s, far in ends])
    m.sheet(rows, "#0d0d16", material="lampshine")


def stairs(m):
    """Down through the deck, away from the viewer, and on below it."""
    left, right, front, back = STAIRS
    middle, w, far = (left + right) / 2, right - left, 1.0

    def wall(p):
        return mixed("#857b58", "#3a3524", -p.z / 0.55 + max(0.0, p.y - back) * 2)

    # Its far left corner is cut off, or it and the steps there would stick out of the rings of stone.
    cut, foot = 0.24, -0.9
    around = [(left, front), (left, back), (left + cut, far), (right, far), (right, front)]
    m.sheet([[(x, y, z) for x, y in around] for z in (foot, -0.5, -0.02)], wall, blend=True)
    end = [[(left + cut * k, y, foot), (right, y, foot)] for k, y in ((0, back), (1, far))]
    m.sheet(end, "#2b271b")  # what one sees behind the last step
    for k in range(9):
        less = max(0.0, front + (k + 1) * 0.18 - back) / (far - back) * cut
        with m.at(middle + less / 2, front + (k + 0.5) * 0.18, -(k + 1) * 0.09 - 0.05):
            m.box(w - less, 0.18, 0.06, mixed("#d3cca0", "#6f6747", k / 7))
            with m.at(0, -0.075, 0.055):
                m.box(w - less, 0.035, 0.012, mixed("#f2ecca", "#857c58", k / 7))
    for x1, y1, x2, y2 in ((left, back, right, back), (left, front, left, back), (right, front, right, back)):
        with m.at((x1 + x2) / 2, (y1 + y2) / 2, -0.06):
            m.box(abs(x2 - x1) + 0.05, abs(y2 - y1) + 0.05, 0.085, DECK_EDGE, bevel=0.012)
    f.railing(
        m, [(left - 0.02, back + 0.03, 0), (right + 0.03, back + 0.03, 0), (right + 0.03, front + 0.03, 0)], RAIL, 0.22, STEEL, STEEL_LIGHT
    )


def railing(m):
    """Red posts with golden knobs at the corners, and bars between them, except where the launch pad is."""
    points = corners(-0.05)
    for i, (x, y) in enumerate(points):
        if i != 2:
            f.railing(m, [(x, y, 0), (*points[(i + 1) % 8], 0)], RAIL, 0.235, STEEL, STEEL_LIGHT)
        with m.at(x, y):
            m.cyl(0.05, 0.03, "#8e231d", sides=14)
            m.cyl(0.038, RAIL + 0.08, "#c83a30", sides=12, smooth=True)
            with m.at(z=RAIL + 0.07):
                m.lathe([(0.038, 0), (0.062, 0.012), (0.062, 0.03), (0.03, 0.045), (0.03, 0.055)], "#c9962c", sides=14)
            with m.at(z=RAIL + 0.185):
                m.ball(0.076, "#f0c24a", sides=16)


def ring_on_rope(m):
    """A life ring that hangs from the railing at the front left, outside."""
    (x1, y1), (x2, y2) = corners()[7], corners()[0]
    turn = math.degrees(math.atan2(y2 - y1, x2 - x1))
    with m.at(x1 + (x2 - x1) * 0.46, y1 + (y2 - y1) * 0.46, 0, turn=turn):
        rope, down = "#d8b45a", -0.3
        with m.at(0, -0.2, down, tilt=-10, turn=34, scale=1.1):
            d.life_ring(m)
        m.tube(curve([(0, -0.2, down + 0.32), (0.01, -0.19, -0.05), (0.01, -0.12, 0.16), (0, 0.04, RAIL + 0.03)], 12), 0.014, rope, sides=6)
        for x in (-0.014, 0.014):  # wound around the rail
            with m.at(x, 0.05, RAIL, lean=90), m.at(z=-0.012):
                m.ring(0.034, 0.012, rope)
        with m.at(0, -0.2, down + 0.32):
            m.ball(0.032, rope, sides=10)


# --- the light ---


FOOT, HEAD, HIGH = 1.66, 1.27, 2.2
"""How far the corners of the glass house are from its middle at its foot and its head, and how high that is."""
LENS = (0.0, -0.2, 0.09)
"""The foot of the lens, seen from the middle of the glass house."""
HATCH, BEAM = 4, 0.92
"""Which side of the glass house opens, the one at the front left, and how high the beams are that its lower half hangs from."""


def corner(k, z, grow=0.0):
    """A corner of the glass house at some height."""
    return (*octagon(FOOT + (HEAD - FOOT) * z / HIGH + grow)[k % 8], z)


def timber(m, a, b, wide, deep, color, light, **kw):
    """A beam with blunt edges, from one point to another that is higher, or as high and farther round. A broad side faces outward."""
    out = math.atan2(a[1] + b[1], a[0] + b[0])
    level = abs(a[2] - b[2]) < 0.01
    x, y = math.cos(out), math.sin(out)
    across = (0, 0, 1) if level else (-y, x, 0)
    w, dp, cut = wide / 2, deep / 2, min(wide, deep) * 0.16
    shape = [(cut - w, -dp), (w - cut, -dp), (w, cut - dp), (w, dp - cut), (w - cut, dp), (cut - w, dp), (-w, dp - cut), (-w, cut - dp)]
    if level:
        shape.reverse()
    rings = [[(p[0] - x * o + across[0] * s, p[1] - y * o + across[1] * s, p[2] + across[2] * s) for s, o in shape] for p in (a, b)]

    def wood(face):
        toward = face.normal.x * x + face.normal.y * y
        return light if 0.35 < toward < 0.93 or face.normal.z > 0.5 else color if toward > 0 else mixed(color, light, 0.5)

    m.loft(rings, wood, **kw)


DRUM = (0.56, 0.96)
"""The foot and the top of the glass before the lamp."""


def on_side(k, r, z, share):
    """A point so far along a side of the glass house, whose corners are `r` from its middle there."""
    a, b = octagon(r)[k % 8], octagon(r)[(k + 1) % 8]
    return (a[0] + (b[0] - a[0]) * share, a[1] + (b[1] - a[1]) * share, z)


def sill(m, k, start=0.0, end=1.0):
    """What the glass stands on along one side, or a part of that, with a pale ledge inside."""
    section = ((1.59, 0), (1.83, 0), (1.83, 0.15), (1.79, 0.19), (1.59, 0.19))
    rings = [[on_side(k, r, z, share) for r, z in section] for share in (end, start)]
    m.loft(rings, lambda face: OLIVE_LIGHT if face.normal.z > 0.35 else OLIVE)
    inside = ((0.04, 1.54), (0.215, 1.54), (0.215, 1.59), (0.19, 1.6))
    m.sheet([[on_side(k, r, z, share) for share in (end, start)] for z, r in inside], CREAM, material="lamplight")


def pane(m, k, low, high, start=0.0, end=1.0):
    """Glass in one side, warm below and clearer and colder toward the sky."""

    def color(p):
        return mixed(GLASS_WARM, GLASS_COLD, (p.z - 1.25) * 0.5 + abs(p.x) * 0.4 + p.y * 0.5 - 0.15)

    def row(z):
        return [on_side(k, FOOT + (HEAD - FOOT) * z / HIGH, z, start + (end - start) * i / 5) for i in range(6)]

    m.sheet([row(low + (high - low) * j / 6) for j in range(7)], color, blend=True, material="lampglass")


def glass_house(m):
    """Eight sides of glass between beams. The lower half of one is a hatch that swings up, for whoever goes to the switch."""
    m.loft(
        [[(*p, z) for p in octagon(1.6)] for z in (0, 0.045)],
        lambda p: mixed("#fffff6", "#d9d3a2", (math.dist(p[:2], LENS[:2]) - 0.9) / 0.6),
        blend=True,
        material="lamplight",
    )
    with m.at(LENS[0], LENS[1], 0.045):
        m.lathe([(1.02, 0), (1.02, 0.03), (0.98, 0.045), (0, 0.045)], "#fffffa", sides=40, material="lamplight")
        m.lathe([(1.06, 0), (1.06, 0.012), (1.02, 0.012)], "#c9c48e", sides=40, material="lamplight")
    for k in range(8):
        timber(m, corner(k, 0.17), corner(k, HIGH), 0.17, 0.13, OLIVE_DARK, OLIVE_LIGHT)
        timber(m, corner(k, 0.19, -0.085), corner(k, HIGH, -0.085), 0.21, 0.03, CREAM, CREAM, material="lamplight")
        timber(m, corner(k, HIGH - 0.04), corner(k + 1, HIGH - 0.04), 0.09, 0.12, OLIVE_DARK, OLIVE_LIGHT)
        if k > 2:  # not behind the lens
            # Its ends stay inside the posts, or their edges come through as dots.
            start, end = (on_side(k, FOOT + (HEAD - FOOT) * BEAM / HIGH, BEAM, share) for share in (0.025, 0.975))
            timber(m, start, end, 0.17, 0.12, OLIVE_DARK, OLIVE_LIGHT)
        if k == HATCH:
            sill(m, k, 0, 0.1)
            sill(m, k, 0.9, 1)
            pane(m, k, BEAM, HIGH)
            continue
        sill(m, k)
        pane(m, k, 0.2, HIGH)
    top = BEAM - 0.07
    with m.piece("hatch", *on_side(HATCH, FOOT + (HEAD - FOOT) * top / HIGH, top, 0.5)):
        sill(m, HATCH, 0.102, 0.898)
        pane(m, HATCH, 0.2, top, 0.06, 0.94)


GLARE = 0.6
"""How far the glare of the lamp reaches."""


def lens(m):
    """A lamp in a drum of glass, between many rings of glass that get smaller toward the top, on a golden foot. Ribs hold all of
    them, which turn around it: a piece of its own."""

    def shine(profile, color, sides=32, material="lamplight"):
        m.lathe(profile, color, sides=sides, blend=True, material=material)

    foot = [
        (0.73, 0),
        (0.73, 0.05),
        (0.66, 0.07),
        (0.62, 0.09),
        (0.62, 0.25),
        (0.67, 0.27),
        (0.69, 0.3),
        (0.69, 0.35),
        (0.65, 0.37),
        (0.63, 0.4),
    ]
    shine(foot, lambda p: mixed("#a89a55", "#efe8b0", p.z / 0.4 + p.x * 0.3))
    for k in range(32):
        a = math.tau * k / 32
        with m.at(0.622 * math.cos(a), 0.622 * math.sin(a), 0.12, turn=math.degrees(a) + 90):
            m.box(0.05, 0.012, 0.1, "#7f7340", material="lamplight")

    def ring(z, r, h):
        side = [(r - 0.05 * (1 - math.sin(math.pi * k / 6) ** 0.6), z + h * k / 6) for k in range(7)]
        shine([(r - 0.1, z), *side, (r - 0.1, z + h)], lambda p: mixed("#fffff2", "#cdc680", abs((p.z - z) / h - 0.62) * 1.7))

    shape = [(0.4, 0.65, 0.08), (0.48, 0.63, 0.08)]
    z = DRUM[1]
    for k in range(10):
        shape.append((z, 0.63 - 0.0042 * k * k - 0.005 * k, 0.082 - k * 0.0035))
        z += shape[-1][2]
    for each in shape:
        ring(*each)
    with m.at(z=z):
        shine(
            [(0.2, 0), (0.2, 0.03), (0.06, 0.07), (0.06, 0.12), (0, 0.14)], lambda p: mixed("#d8d08c", "#a89a55", 0.5 + p.x * 3), sides=20
        )

    low, high = DRUM
    back = [[(0.56 * math.cos(-a), 0.56 * math.sin(-a), z) for a in (math.tau * k / 40 for k in range(41))] for z in (low, high)]
    m.sheet(back, "#e6d293", material="lamplight")
    shine([(0.57, low), (0.57, high)], lambda _: "#fffbd0", material="lampglass")
    for z in (low, high - 0.012):
        with m.at(z=z):
            m.cyl(0.56, 0.012, "#e6dfa6", sides=30, material="lamplight")
    with m.at(z=low):  # the bulb, with its glowing wire
        m.cyl(0.2, 0.05, "#8d8250", sides=20, material="lamplight")
        # The wire is at the front of the bulb, where the rings above don't hide it from the viewer.
        wire = [(-0.05, 0.04), (-0.05, 0.12), (-0.12, 0.2), (-0.06, 0.27), (0, 0.16), (0.06, 0.27), (0.12, 0.2), (0.05, 0.12), (0.05, 0.04)]
        m.tube(curve([(x, -0.12 - z * 0.7, z) for x, z in wire], 30), 0.014, "#3c3212", sides=5, material="lamplight")
        bulb = [(0.17, 0.05), (0.25, 0.09), (0.36, 0.17), (0.36, 0.26), (0.25, 0.35), (0, 0.385)]
        shine(bulb, lambda _: "#fffbdc", sides=20, material="lampglass")
    # Its glare, in front of it all: a piece of its own, which stays between the lamp and the viewer.
    middle = low - 0.06  # seen from above, that is where the front of the drum is
    with m.piece("glare", 0, 0, middle):
        rows = [
            [(r * math.cos(a), -1.02, middle + r * math.sin(a)) for a in (math.tau * k / 40 for k in range(41))]
            for r in (GLARE * k / 12 for k in range(12, -1, -1))
        ]
        m.sheet(
            rows,
            lambda p: mixed("#000000", "#d8d8bc", max(0, 1 - math.hypot(p.x, p.z - middle) / GLARE) ** 1.5),
            blend=True,
            material="lampshine",
        )

    with m.piece("lens"):
        for k in range(12):
            with m.at(turn=360 * k / 12):
                for x in (-0.03, 0.03):
                    m.tube(
                        [(0.65, x, low - 0.03), (0.61, x, low + 0.05), (0.61, x, high - 0.05), (0.65, x, high + 0.04)],
                        0.013,
                        "#a49c5c",
                        sides=6,
                        material="lamplight",
                    )
                for i, (z, r, h) in enumerate(shape):
                    with m.at(r - 0.005, 0, z + h * 0.12):
                        m.box(0.05, 0.075, h * 0.76, ("#d6cf90", "#e4dda2")[i % 2], bevel=0.014, material="lamplight")


MACHINE, MACHINE_LIGHT, MACHINE_DARK = "#a8ae92", "#d3d8ba", "#626750"
LEVER = 0.2
"""How high up in the switch its lever turns. It is down while the light is on."""
SWITCH = (-1.0, -0.54, 0.045)
"""The foot of the switch, seen from the middle of the glass house. It faces the hatch, and a little to the viewer."""


def machines(m):
    """What belongs to the light: pipes, a green box, gray machines, and the switch."""
    for angle, bend, far in ((172, -0.2, 1.06), (238, 0.2, 1.06), (304, -0.12, 0.92), (338, 0.3, 1.06)):
        with m.at(LENS[0], LENS[1], turn=angle):
            way = ((0.65, 0, 0.2), (0.76, 0.05, 0.24), (0.84, 0.4, 0.17), (far - 0.13, 0.8, 0.1), (far, 1, 0.03))
            m.tube(curve([(x, y * bend, z) for x, y, z in way], 16), 0.034, PIPE, sides=10)
            for x, z, lean in ((0.62, 0.2, 90), (far, 0.045, 0)):
                with m.at(x, bend if z < 0.1 else 0, z, lean=lean):
                    m.cyl(0.06, 0.045, PIPE_LIGHT, sides=14)
    with m.at(0.4, -1.12, 0.04, turn=4):
        m.box(0.46, 0.2, 0.13, PIPE, bevel=0.015, top=(0.9, 0.62))
        with m.at(0, 0.01, 0.13):
            m.box(0.34, 0.09, 0.012, PIPE_LIGHT, bevel=0.004)
    with m.at(0.98, 0.05, 0.04, turn=20):  # a machine with a fan, a dial and slots
        m.box(0.32, 0.3, 0.42, MACHINE, bevel=0.02)
        with m.at(0, 0, 0.42):
            m.box(0.36, 0.34, 0.03, MACHINE_LIGHT, bevel=0.01)
        with m.at(-0.03, -0.15, 0.27, tilt=90):
            m.cyl(0.1, 0.012, MACHINE_DARK, sides=20)
            for k in range(4):
                with m.at(turn=k * 45, z=0.012):
                    m.box(0.18, 0.03, 0.006, MACHINE_LIGHT)
        for k in range(3):
            with m.at(0, -0.15, 0.06 + 0.035 * k):
                m.box(0.22, 0.012, 0.014, MACHINE_DARK)
    with m.at(0.98, -0.42, 0.04, turn=35):  # blocks in steps
        for k, w in enumerate((0.38, 0.27, 0.15)):
            with m.at(0, 0.05 * k, 0.065 * k):
                m.box(w, 0.28 - 0.07 * k, 0.066, (MACHINE, MACHINE_LIGHT, MACHINE)[k], bevel=0.01)
                with m.at(0, 0.035 * k - 0.14, 0.02):
                    m.box(w * 0.7, 0.012, 0.022, MACHINE_DARK)
    with m.at(*SWITCH, turn=-25):
        switch(m)
        m.spot("switch", 0, -0.2, turn=180)


def switch(m):
    """A board on a foot, with a lever, which is a piece of its own."""
    m.box(0.34, 0.24, 0.025, MACHINE, bevel=0.008)
    for x, y in itertools.product((-0.13, 0.13), (-0.08, 0.08)):
        with m.at(x, y, 0.025):
            m.cyl(0.016, 0.012, "#55583f", sides=8)
    with m.at(0, 0.05, 0.02):
        m.box(0.09, 0.07, 0.14, "#7a6a3e", bevel=0.01)
    with m.at(0, 0.05, 0.1):
        m.box(0.38, 0.05, 0.5, MACHINE_DARK, bevel=0.012)
        with m.at(0, -0.02):
            with m.at(z=0.02):
                m.box(0.34, 0.03, 0.46, MACHINE_LIGHT, bevel=0.012)
            with m.at(0, -0.016, 0.415):
                m.text("OFF", 0.075, "#3f4431", depth=0.01, bold=0.02)
            with m.at(0, -0.016, 0.035):  # behind the lever, until that goes up
                m.text("ON", 0.055, "#3f4431", depth=0.01, bold=0.015)
            for x in (-0.07, 0.07):  # what the lever goes into above and below, and what it turns in
                for z, h in ((0.24, 0.045), (0.155, 0.04), (0.07, 0.045)):
                    with m.at(x, -0.03, z):
                        m.box(0.045, 0.035, h, MACHINE_DARK, bevel=0.006)
    with m.piece("lever", 0, -0.02, LEVER):
        for x in (-0.07, 0.07):
            m.tube([(x, -0.02, LEVER), (x, -0.045, LEVER - 0.08)], 0.012, "#8d8f7c", sides=6)
        with m.at(-0.1, -0.045, LEVER - 0.083, lean=90):
            m.cyl(0.02, 0.2, "#a8382c", sides=12)


RIM = ((1.34, 0.0), (1.42, -0.02), (1.44, 0.03), (1.44, 0.08), (1.37, 0.11), (1.37, 0.17), (1.3, 0.2))
SLATES = ((1.17, 0.24), (1.06, 0.5), (0.95, 0.8), (0.87, 1.1), (0.74, 1.35), (0.52, 1.54), (0.26, 1.66))
"""The roof's rim, and what goes up from there: how far out, and how high over the glass."""


def roof(m):
    """Rings of slate that overlap a little, on a rim, under thick snow. It stays above the line from the viewer to the lens."""
    m.lathe(RIM, lambda face: MAUVE_LIGHT if face.normal.z > 0.3 else MAUVE_DARK if face.normal.z < -0.3 else MAUVE, sides=48)
    slates = []
    for r, _, z in curve([(r, 0, z) for r, z in SLATES], 18):
        slates += [(r + 0.022, z), (r + 0.022, z + 0.035)]
    lips = {round(z, 3) for _, z in slates[1::2]}

    def slate(p):
        shine = math.exp(-((math.atan2(p.x + 0.25, -p.y) / 0.45) ** 2))
        return mixed(SLATE, SLATE_LIGHT, 0.3 + 0.9 * shine if round(p.z, 3) in lips else 0.0)

    m.lathe([RIM[-1], *slates, (0.12, 1.69)], slate, sides=56, blend=True)
    with m.at(z=1.66):
        m.lathe([(0.14, 0), (0.14, 0.05), (0.05, 0.1), (0.04, 0.3)], MAUVE, sides=20)
        with m.at(z=0.38):
            m.ball(0.12, "#f0c24a", sides=18)
    for seed, patch in enumerate(SNOW):
        snow_on_roof(m, patch, seed * 1.7 + 0.4)


BLANKET = curve(
    [
        (r, 0, z)
        for r, z in (
            (1.45, 0.1),
            (1.45, 0.16),
            (1.37, 0.23),
            (1.25, 0.3),
            (1.14, 0.44),
            (1.07, 0.65),
            (1.0, 0.9),
            (0.92, 1.15),
            (0.8, 1.35),
        )
    ],
    40,
)
"""Where snow lies on the roof, from the outside of the rim on."""


SNOW = (
    ((0, 118, 240), (0.2, 124, 246), (0.4, 130, 240), (0.6, 126, 247), (0.8, 122, 240), (1, 130, 228)),
    (
        (0, 264, 418),
        (0.14, 262, 420),
        (0.27, 286, 424),
        (0.4, 276, 430),
        (0.52, 272, 430),
        (0.64, 296, 430),
        (0.8, 312, 436),
        (1, 330, 425),
    ),
)
"""The patches: at which height, and from which angle to which, where 270 is the front."""


def snow_on_roof(m, patch, seed):
    """A lumpy patch that hangs over the rim in drips. `patch` says from which angle to which it goes at how many heights, 0 to 1."""
    across, up = 92, 28
    rows, shades = [], {}
    low, high = patch[0][0], patch[-1][0]
    lines = [curve([(t, each, 0) for t, *ends in patch for each in ends[side : side + 1]], 60) for side in (0, 1)]

    def edge(line, t):
        return next(b[1] + (a[1] - b[1]) * (b[0] - t) / (b[0] - a[0] or 1) for a, b in itertools.pairwise(line) if t <= b[0] + 1e-6)

    for j in range(up + 1):
        t = j / up
        height = low + (high - low) * t
        first, last = (edge(line, height) for line in lines)
        row = []
        for s in (i / across for i in range(across + 1)):
            a = math.radians(first + (last - first) * s)
            at = height * (len(BLANKET) - 2) * (1 - 0.13 * t * (1 + math.sin(a * 5 + seed)))  # its upper end goes up and down
            (r1, _, z1), (r2, _, z2) = BLANKET[int(at)], BLANKET[int(at) + 1]
            long, share = math.dist((r1, z1), (r2, z2)), at % 1
            inside = min(1.0, 7 * t, 7 * (1 - t), (last - first) / 9 * min(s, 1 - s))
            lumps = noise.noise(Vector((a * 2.6, height * 5, seed)))
            thick = 0.1 * math.sqrt(1 - (1 - inside) ** 2) * (1 + 0.9 * lumps)
            # Its edges lie on the slates, or one would see the sky through the gap.
            thick -= 0.075 * (1 - min(1.0, 7 * (1 - t), (last - first) / 9 * min(s, 1 - s))) ** 2
            # Round drips of different lengths with sharp gaps between them.
            wave = a * 9 + 0.8 * math.sin(a * 2.3 + seed)
            drip = (
                abs(math.sin(wave)) ** 0.55 * min(1, 9 * s, 9 * (1 - s)) * (0.17 + 0.06 * math.sin(math.floor(wave / math.pi) * 2.4 + seed))
            )
            drip *= max(0.0, 1 - 5 * t) if low == 0 else 0
            r = r1 + (r2 - r1) * share + (z2 - z1) / long * thick
            z = z1 + (z2 - z1) * share + (r1 - r2) / long * thick - drip
            row.append((r * math.cos(a), r * math.sin(a), z))
            shades[tuple(round(c, 3) for c in row[-1])] = mixed("#a9b6da", "#fdfeff", (inside - 0.42) / 0.3)
        rows.append(row)
    m.sheet(rows, lambda p: shades.get(tuple(round(c, 3) for c in p), "#fdfeff"), smooth=True, blend=True)


# --- what stands on the deck ---


SCOPE = (-2.47, 1.34)
CRATE = (-2.06, 0.98, 0.25)


def on_telescope(m):
    """The middle of its eyepiece, with Z toward its glass."""
    return m.at(-2.11, 1.13, 0.52, turn=58.5, tilt=-55, scale=1.12)


def telescope(m):
    """Large and riveted, on the railing at the back left, looking out over the sea. One looks into it from the crate."""
    steel, dark = "#6d6e76", "#55565e"
    with m.at(*SCOPE, turn=58.5):
        m.cyl(0.07, 0.05, dark, sides=16)
        m.cyl(0.036, 0.62, steel, sides=12, smooth=True)
        for z in (0.2, RAIL - 0.05):
            with m.at(z=z):
                m.cyl(0.055, 0.08, dark, sides=14, smooth=True)
        for x in (-0.17, 0.17):  # the fork that holds it
            m.tube([(0, 0, 0.54), (x, 0, 0.62), (x, 0, 0.8)], 0.022, steel, sides=8)
            with m.at(x * 1.04, 0, 0.8, lean=90 if x > 0 else -90):
                m.cyl(0.045, 0.03, dark, sides=14)
    with on_telescope(m):
        # Its tubes from the eyepiece on: from where to where, and how thick at either end.
        for start, end, r1, r2 in (
            (0.02, 0.26, 0.062, 0.08),
            (0.26, 0.5, 0.1, 0.135),
            (0.5, 0.78, 0.165, 0.205),
            (0.78, 0.99, 0.23, 0.24),
        ):
            with m.at(z=start):
                m.lathe([(r1, 0), (r2, end - start)], lambda p: mixed(BRONZE, BRONZE_LIGHT, 0.5 + p.y * 3), sides=32, blend=True)
                band = r1 + 0.018
                m.lathe([(r1 - 0.03, -0.01), (band, 0), (band, 0.045), (r1 - 0.01, 0.055)], BRONZE_DARK, sides=32)
                for k in range(12 if start > 0.1 else 0):
                    a = math.tau * k / 12
                    with m.at(band * math.cos(a), band * math.sin(a), 0.024):
                        m.ball(0.019, BRONZE_LIGHT, sides=8)
        m.lathe(
            [(0, 0.012), (0.045, 0.012), (0.05, 0), (0.078, 0), (0.084, 0.02), (0.07, 0.05)],
            lambda face: "#9cc8e0" if face.normal.z < -0.9 and face.calc_center_median().z > 0.01 else "#3a2d2a",
            sides=24,
        )
        with m.at(z=0.97):
            m.lathe([(0.235, 0), (0.265, 0.01), (0.265, 0.06), (0.23, 0.07), (0.23, 0.03)], BRONZE_DARK, sides=32)
            m.lathe([(0.23, 0.035), (0.12, 0.06), (0, 0.068)], "#8cc4e6", sides=28)


PLATE = (0.51, 0.4)
"""How far the plate of the launch pad goes from its middle: PLATE in src/sim/beacon.ts."""
PISTONS = ((-0.36, -0.2), (-0.36, 0.2))
"""Where they stand under it: PISTONS in src/render/beacon.ts."""
PIT = 0.22
"""How deep the hole under the plate of the launch pad is."""


def launch_pad(m):
    """An arm of steel that sticks out of the deck, with a hole for two pistons and cables, and on that a plate with stripes around
    it, a piece of its own that tips up. Its red lamps, which blink, what lifts it and the jet packs are in src/render/beacon.ts."""
    x0, y0, top = PAD
    floor = top - PIT
    arm = curve([(2.96, -0.86, 0), (3.1, -0.62, 0), (3.4, -0.45, 0), (3.78, -0.36, 0), (3.98, -0.22, 0)], 14)
    side = [(2.8, floor), (2.8, -0.95), (2.92, -0.9), *((x, z) for x, z, _ in arm), (4.0, floor)]
    rings = [
        [(2.8 + (x - 2.8) * grow, y, floor + (z - floor) * grow) for x, z in side]
        for y, grow in ((0.9, 0.97), (0.87, 1), (-0.75, 1), (-0.78, 0.97))
    ]
    m.loft(rings, lambda face: STEEL_DARK if face.normal.z > 0.8 else mixed(MAUVE, MAUVE_DARK, -face.calc_center_median().z * 1.1))
    w, deep = PLATE[0] + 0.008, PLATE[1] + 0.008

    def shade(face):
        at = face.calc_center_median()
        is_inside = abs(at.x - x0) < w + 0.001 and abs(at.y - y0) < deep + 0.001
        return MAUVE_LIGHT if face.normal.z > 0.8 else STEEL_DARK if is_inside else MAUVE

    for x1, x2, y1, y2 in (
        (2.8, x0 - w, -0.78, 0.9),
        (x0 + w, 4.0, -0.78, 0.9),
        (x0 - w, x0 + w, -0.78, y0 - deep),
        (x0 - w, x0 + w, y0 + deep, 0.9),
    ):
        block = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
        m.loft([[(x, y, z) for x, y in block] for z in (floor, top)], shade)
    rim = [(2.8, -0.78), (4.0, -0.78), (4.0, 0.9), (2.8, 0.9)]
    for a, b in itertools.pairwise(rim):
        m.tube([(*a, top - 0.019), (*b, top - 0.019)], 0.016, MAUVE_LIGHT, sides=8)
    with m.at(x0, y0, floor):
        for x, y in PISTONS:  # the lower halves of the pistons
            with m.at(x, y):
                m.cyl(0.075, 0.02, "#3c383f", sides=16)
                m.lathe([(0.05, 0.02), (0.05, 0.13), (0.056, 0.135), (0.056, 0.16), (0.03, 0.165)], "#8d8f98", sides=16)
        with m.at(0.1, 0.1):
            m.box(0.22, 0.18, 0.09, "#4d4a55", bevel=0.012)
        m.tube(curve([(0.1, 0.12, 0.06), (-0.1, 0.2, 0.03), (-0.26, 0.08, 0.03), (-0.36, 0.17, 0.07)], 14), 0.012, "#2b2a30", sides=6)
        m.tube(curve([(0.1, 0.06, 0.06), (-0.05, -0.12, 0.03), (-0.2, -0.05, 0.03), (-0.36, -0.17, 0.07)], 14), 0.012, "#8a4a34", sides=6)
    # A ramp up to it.
    m.sheet([[(2.52, y0 - 0.32, 0.006), (2.8, y0 - 0.32, top + 0.002)], [(2.52, y0 + 0.32, 0.006), (2.8, y0 + 0.32, top + 0.002)]], MAUVE)
    for x in (2.58, 2.64, 2.7, 2.76):
        with m.at(x, y0, (x - 2.52) * top / 0.28 + 0.003):
            m.box(0.016, 0.6, 0.006, MAUVE_LIGHT)
    for y in (y0 - 0.32, y0 + 0.32):
        m.tube([(2.52, y, 0.012), (2.8, y, top + 0.012)], 0.013, "#e8c33a", sides=8)

    for x, y in lamps():
        with m.at(x, y, top):
            m.lathe([(0.042, 0), (0.042, 0.02), (0.03, 0.03), (0, 0.03)], "#a39a9e", sides=14)


def plate(m):
    """Stripes around a rough middle. It turns at its right edge."""
    x0, y0, top = PAD
    (w, deep), wide = PLATE, 0.13
    with m.piece("plate", x0 + w, y0, top), m.at(x0, y0, top):
        with m.at(z=-0.035):
            m.box(2 * w, 2 * deep, 0.035, "#3b3640")
        for turn, half, far, count in ((0, w, deep, 9), (90, deep, w, 7), (180, w, deep, 9), (270, deep, w, 7)):
            with m.at(turn=turn):  # stripes that slant from the outer edge to the inner one
                for k in range(-1, count):
                    rows = []
                    for slant, x, y in ((0, half, far), (0.75, half - wide, far - wide)):
                        shares = [min(1, max(0, (each + slant) / count)) for each in (k, k + 1)]
                        rows.append([(x * (2 * share - 1), -y, 0.0012) for share in shares])
                    if any(a != b for a, b in rows):
                        m.sheet(rows, "#f5d32c" if k % 2 else "#3b3236")
        w, deep = w - wide, deep - wide
        m.sheet([[(-w, y, 0.0018), (w, y, 0.0018)] for y in (-deep, deep)], "#6c6e7c")
        for s in (-1, 1):
            for x, y, long, broad in ((0, s * deep, 2 * w + 0.02, 0.02), (s * w, 0, 0.02, 2 * deep + 0.02)):
                with m.at(x, y):
                    m.box(long, broad, 0.012, "#4b4a55")
        for row, k in itertools.product(range(6), range(7)):  # a pattern against slipping
            x, y = -w + 0.05 + k * 0.1 + row % 2 * 0.045, -deep + 0.045 + row * (2 * deep - 0.09) / 5
            with m.at(x, y, 0.003, turn=38 if (k + row) % 2 else -38):
                m.sheet([[(-0.024, 0, 0), (0, -0.009, 0)], [(0, 0.009, 0), (0.024, 0, 0)]], "#a6a9b8")


def lamps():
    """Where the pad's lamps are: LAMPS in src/render/beacon.ts. There are none where one walks."""
    before = [(PAD[0] + x, PAD[1] - 0.5) for x in (-0.45, -0.27, -0.09, 0.09, 0.27, 0.45)]
    return [*before, *((PAD[0] + x, PAD[1] + 0.5) for x in (-0.45, -0.3, 0.3, 0.45))]


def station(m):
    """Where the jet packs hang, behind the pad: a back wall between two curved sides."""
    with m.at(PAD[0], 0, PAD[2]):
        with m.at(0, 0.84):
            m.box(0.6, 0.07, 0.52, MAUVE, bevel=0.02)
        with m.at(0, 0.795, 0.03):
            m.box(0.5, 0.02, 0.45, "#4f474f")
        for z in (0.14, 0.26, 0.38):
            with m.at(0, 0.782, z):
                m.box(0.48, 0.012, 0.018, "#655c66")
        side = [(0.46, 0), (0.88, 0), (0.88, 0.52), (0.76, 0.52), (0.66, 0.48), (0.57, 0.39), (0.5, 0.24)]
        for x in (-0.33, 0.27):
            m.loft(
                [[(x + wide, y, z) for y, z in side] for wide in (0, 0.06)],
                lambda face: MAUVE_LIGHT if face.normal.y < -0.3 or face.normal.z > 0.5 else MAUVE,
            )
        for x in (-0.09, 0.09):  # an arm for each, and a hose
            m.tube([(x, 0.8, 0.2), (x, 0.74, 0.2)], 0.018, "#c9c9d2", sides=8)
            m.tube(
                curve([(x * 2.3, 0.78, 0.38), (x * 2.6, 0.7, 0.32), (x * 2.5, 0.68, 0.16), (x * 2.2, 0.77, 0.06)], 12),
                0.018,
                "#8a5a34",
                sides=8,
            )


# --- what is around ---


SKY = "#004b90"
"""The sky high up: `sky` of the room in src/sim/rooms.ts."""
TALL = (
    (-0.4, 0.09, 0.06),
    (-0.29, 0.11, 0.1),
    (-0.13, 0.19, 0.14),
    (0.06, 0.25, 0.16),
    (0.22, 0.16, 0.14),
    (0.35, 0.04, 0.12),
    (0.46, -0.05, 0.07),
)
TALL += ((-0.1, 0.1, 0.09), (0.1, 0.08, 0.12), (0.28, 0.0, 0.1))
LONG = (
    (-0.45, 0.0, 0.12),
    (-0.3, 0.08, 0.16),
    (-0.1, 0.1, 0.17),
    (0.1, 0.14, 0.17),
    (0.25, 0.08, 0.13),
    (0.42, 0.02, 0.08),
    (-0.15, 0, 0.14),
)
LONG += ((0.1, 0.02, 0.13), (0.28, 0.0, 0.09))
HEAP = ((-0.4, 0.0, 0.2), (-0.2, 0.14, 0.24), (0.05, 0.06, 0.2), (0.25, 0.02, 0.18), (0.42, -0.06, 0.13), (0, -0.08, 0.2))
CLOUDS = (
    (-5.9, 7.1, -1.2, 2.9, LONG),
    (5.4, 7.5, -2.2, 3.5, TALL),
    (-7.1, 6.2, -4.2, 3.5, HEAP),
    (6.2, 7.0, -4.7, 3.9, HEAP),
    (8.0, 4.8, -3.2, 2.8, LONG),
    (-8.5, 3.4, -1.0, 2.6, TALL),
    (1.8, 9.2, 2.6, 3.2, LONG),
    (-8.9, -1.6, -3.6, 3.0, LONG),
    (9.1, -1.0, -1.6, 2.6, TALL),
)
"""Where each is, how wide, and its shape."""


def around(m):
    backdrop.sky(m, 10, SEA, ((SEA, "#1f9bf8"), (-4.4, "#0083e8"), (-2.8, "#006bc6"), (-0.6, SKY), (9, SKY)))
    backdrop.sea(m, 10, SEA, ((6.4, "#0290be"), (7.7, "#0499c9"), (8.7, "#0fa6d8"), (9.3, "#22b4e6"), (9.72, "#43c6f4"), (10, "#6fd8fb")))
    for x, y, long in ((5.2, 1.2, 1.6), (-5.8, 0.4, 1.3), (4.2, -2.6, 1.5), (-4.6, -3.4, 1.7), (-6.6, 3.0, 1.0), (6.8, 3.8, 1.1)):
        wave = [(k / 10, 0.05 * math.sin(math.pi * k / 10)) for k in range(11)]
        rows = [[(x + long * (t - 0.5), y - 0.5 * t * t + side * thick, SEA + 0.02) for t, thick in wave] for side in (-1, 1)]
        m.sheet(rows, "#5fcdf0", material="glow")
    with m.at(MIDDLE, 0, SEA):  # foam, and the rock that the tower stands on
        for r, h, color in ((4.1, 0.03, "#d8f4fc"), (3.75, 0.04, "#7fd6f2")):
            foam = [(a, r * (1 + 0.04 * math.sin(7 * a) + 0.03 * math.sin(12 * a + 1))) for a in (math.tau * k / 90 for k in range(90))]
            m.loft([[(far * math.cos(a), 0.88 * far * math.sin(a), z) for a, far in foam] for z in (0, h)], color, material="glow")
        for k in range(14):
            a = math.tau * k / 14
            with m.at(3.3 * math.cos(a), 2.9 * math.sin(a), turn=k * 47):
                m.box(0.9 + 0.3 * math.sin(k * 2.3), 0.8, 0.6 + 0.25 * math.sin(k * 1.9), "#7d7a86", bevel=0.16, top=(0.7, 0.7))
    for x, y, z, width, puffs in CLOUDS:
        with m.at(x, y, z, turn=math.degrees(math.atan2(y, x)) - 90):
            backdrop.cloud(m, width, puffs)


# --- all of it ---


def places(m):
    """Where penguins walk, and what they do there."""
    middle = (STAIRS[0] + STAIRS[1]) / 2
    x, y, top = PAD
    m.aisle((middle + 0.07, 0.75, -0.8), (middle, -0.85), (-2.2, -1.02), (-1.3, -1.5), (0, -1.74), (1.4, -1.6), (2.1, -0.9), (2.15, y))
    m.way_to("lighthouse", middle, -0.3, -0.1)
    m.side_way("telescope", (-1.9, -1.05), (-1.9, 0.5))
    m.spot("stargaze", -2.0, 1.06, CRATE[2], turn=-121.5)
    m.side_way("switch", (-1.55, -0.97), (-1.084, -0.14))
    m.side_way("pad", (2.5, y), (2.8, y, top), (x, y, top))
    m.spot("fly", x, PACKS - 0.135, top)
    for x, y, turn in ((-0.4, -2.08, 0), (0.4, -2.08, 0), (-1.98, -1.55, -49), (1.98, -1.55, 49)):
        m.spot("lookout", x, y, turn=turn)
    for x, y, turn in ((-0.45, -1.32, 180), (0.4, -1.32, 180), (1.45, -0.9, -135)):  # before the light
        m.spot("browse", x, y, turn=turn)
    for x in (-1.2, 1.2):
        with m.at(x, -1.98):
            d.chat(m)


def build(m):
    m.is_outdoors = True
    around(m)
    with m.at(MIDDLE):
        deck(m)
        stairs(m)
        railing(m)
        ring_on_rope(m)
        with m.at(0, TOWER):
            glass_house(m)
            with m.at(*LENS):
                lens(m)
            machines(m)
            with m.at(z=HIGH):
                roof(m)
        telescope(m)
        with m.at(CRATE[0], CRATE[1], turn=20):
            f.braced_crate(m, 0.54, 0.3, CRATE[2])
        launch_pad(m)
        plate(m)
        station(m)
        places(m)
