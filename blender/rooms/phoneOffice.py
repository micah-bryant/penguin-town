"""A reception desk before a wide window, a giant handset on either side, a green stair from the entrance, and desks in two bays."""

import math
from random import Random

import decor as d
import furniture as f
import gear as g
import plants
import rough as r
from drawn import arc, cushion, dot, grain, oval, tabletop, turns, wood_panels
from furniture import D, H, W
from rough import mixed
from telephones import alarm_clock, clock_face, monitor, receiver

TEAL, TEAL_LIGHT, BLUE, BLUE_LIGHT, TRIM = "#86cccd", "#aaf8f6", "#5a90b6", "#74abcb", "#64798a"
PALE, STEEL, SLATE, SHADED = "#d8e6e6", "#a9babf", "#46545f", "#7b969d"
DRAWER = "#e0eded"
FLOOR, FLOOR_DARK, RING = "#5a7079", "#4b626b", "#5eaaaa"
GREEN, GREEN_DARK = "#51a36a", "#368450"
BROWN = "#80664a"
DESK_TOP, WOOD = "#876354", "#d6a062"
CHAIR, ARMCHAIR, TEAL_CHAIR = "#eaad66", "#f0ae6b", "#8ed3d4"
RED, PHONE_RED, PHONE_DARK = "#c8383a", "#cf6866", "#964a4a"

LANDING = 0.36
"""How high the entrance is."""
DOOR = (0.69, 1.41)
"""From where to where along the left wall. The doors are in src/render/roomParts.ts, as they open."""
TOP = 0.36
"""How high the reception desk is, whose chairs stand on a step that makes up for it."""
BOOTH = 1.92
"""How far to the right the phone box is."""
CHAIRS = ((-0.34, -0.95, -90, 0), (0.04, -1.4, 0, 1), (0.8, -0.95, 90, 2), (1.58, -1.4, 0, 3), (2.3, -0.95, 90, 4))
"""Where somebody sits at a desk, which way they face, and a seed for what is on it."""
TURNED = (-16, 12, -9, 18, -13)
"""How far each of those chairs is turned under whoever sits there."""
SLANT = 0.62
"""How far to the right the shine on the floor goes for each step to the front."""


def carpet(m, w, d, track=None):
    """With a darker edge, lying on the floor. Where penguins walk, along "x" or "y", it is a little paler."""
    m.box(w, d, 0.01, GREEN_DARK)
    a, b = (w - 0.05) / 2, (d - 0.05) / 2

    def worn(at):
        aside = abs(at.y) / b if track == "x" else abs(at.x) / a if track else 0.7
        return mixed("#62b27a", "#4c9e65", aside * 1.25 + 0.5 * (r.patchy(at.x, at.y, 0.25, w) - 0.5))

    m.sheet([[(-a + 2 * a * i / 12, -b + 2 * b * k / 12, 0.014) for i in range(13)] for k in range(13)], worn, blend=True)


def handset(m):
    """A giant telephone receiver as high as the wall, standing on end, both ends facing -Y: a broad grip that swells into them."""
    outline = [
        (math.copysign(abs(math.cos(a)) ** 0.55, math.cos(a)), math.copysign(abs(math.sin(a)) ** 0.55, math.sin(a))) for a in turns(24)
    ]
    rings = []
    for k in range(17):
        t = k / 8 - 1
        wide, deep = 0.235 + 0.075 * abs(t) ** 2.2, 0.115 + 0.03 * t * t
        back = 0.03 + 0.25 * (1 - abs(t) ** 2.6)
        rings.append([(x * wide, back + y * deep, 0.95 + 0.72 * t) for x, y in outline])
    m.loft(rings, lambda face: PALE if face.normal.y < -0.35 and abs(face.normal.x) < 0.45 else SHADED, smooth=True)
    # The light on its front, which the ends would keep from it.
    front = [ring[15:22] for ring in rings[4:13]]
    m.sheet(
        [[(x * 0.93, y - 0.004, z) for x, y, z in row] for row in front],
        lambda at: mixed("#cfdada", "#8f9ea4", (abs(at.z - 0.95) / 0.42) ** 2),
        blend=True,
        material="glow",
    )
    for z, big, circles in ((0.43, 0.39, ((0, 1), (0.42, 6), (0.8, 12))), (1.47, 0.36, ((0, 1), (0.6, 7)))):

        def shade(face, big=big):
            at = face.calc_center_median()
            far = math.hypot(at.x, at.y) / big
            if far > 0.8:
                return SHADED if at.z < -0.115 else SLATE if at.z < -0.075 else PALE
            return SLATE if far > 0.71 else DRAWER

        sides = [
            (0.6, -0.24),
            (0.88, -0.16),
            (0.94, -0.115),
            (0.9, -0.11),
            (0.9, -0.08),
            (0.96, -0.075),
            (1, -0.03),
            (1, 0.09),
            (0.985, 0.13),
        ]
        sides += [(0.94, 0.16), (0.88, 0.172), (0.81, 0.168)]
        with m.at(0, -0.02, z, tilt=82):
            m.lathe([*((big * k, high) for k, high in sides), (big * 0.73, 0.125), (big * 0.7, 0.128), (0, 0.135)], shade, sides=32)
        with m.at(0, -0.02, z, tilt=-8), m.at(y=-0.142):
            for far, count in circles:
                for a in turns(count):
                    with m.at(far * big * 0.68 * math.cos(a), 0, far * big * 0.68 * math.sin(a)):
                        dot(m, 0.034, "#2c3a42", corners=16)


def workplace(m, who, has_screen=True, seed=0):
    """What is on the desk before whoever sits at the origin, facing -Y: a screen, a keyboard, a telephone, a stack of notes, and
    something else for each `seed`. The telephone and the notes are where src/ has them."""
    top, luck = f.TABLE, Random(seed + 3)
    m.spot(who, z=f.SEAT)
    # The telephone's receiver is in src/render/roomParts.ts, as it is picked up.
    with m.at(0.21, -0.33, top, turn=188 if seed == 2 else 180):
        g.telephone(m, has_receiver=False, label={0: "#f4ecc4", 4: "#dfe9f4"}.get(seed, ""), worn=seed == 1)
    with m.at(-0.03, -0.3 - luck.uniform(0, 0.02), top, turn=180 + luck.uniform(-7, 7), scale=0.85):
        g.keyboard(m, "#434857", "#7a8092")
    if has_screen:
        with m.at(-0.04 + luck.uniform(-0.03, 0.03), -0.52, top, turn=180 - luck.uniform(8, 24)):
            monitor(m, seed=seed, cable=0.11, sticker="#f4e06a" if seed == 1 else "")
            if seed % 2:  # with a note stuck to it
                with m.at(0.13, -0.034, 0.06, lean=6):
                    m.box(0.05, 0.002, 0.05, "#f4e06a")
    with m.at(-0.21, -0.36, top):
        m.box(0.15, 0.18, 0.02, ("#69432f", "#46545f", "#8a5a3c")[seed % 3], bevel=0.004)
        for k in range(4):
            with m.at(0.002 * (-1) ** k, 0, 0.02 + 0.005 * k, turn=luck.uniform(-5, 5) if k < 3 else 0):
                m.box(0.12, 0.15, 0.005, (f.PAPER, "#e9edf0")[k % 2 and k < 3])
        d.written(m, 0.12, 0.15, 0.0405, seed)


def pencils(m):
    m.lathe([(0.036, 0), (0.04, 0.05), (0.034, 0.05), (0, 0.04)], "#3f8fd0", sides=14)
    for k in range(3):
        with m.at(0, 0, 0.02, turn=k * 120 + 20, tilt=13):
            m.cyl(0.006, 0.11, ("#e8b830", RED, "#51a36a")[k], sides=6)
            with m.at(z=0.11):
                m.cyl(0.006, 0.014, "#f0d8b0", top=0.001, sides=6)


def stapler(m):
    m.box(0.035, 0.13, 0.012, SLATE, bevel=0.004)
    with m.at(0, 0.055, 0.014, tilt=9), m.at(0, -0.06):
        m.box(0.032, 0.13, 0.022, RED, bevel=0.008)


def folder(m):
    """Open, with a sheet in it."""
    for s, lean in ((-1, 7), (1, -4)):
        with m.at(lean=lean * s):
            m.sheet([[(min(0, s * 0.13), y, 0.009), (max(0, s * 0.13), y, 0.009)] for y in (-0.09, 0.09)], ("#d9a95a", "#e6bb70")[s > 0])
    with m.at(0.064, 0, 0.017, turn=-3, lean=-4):
        m.box(0.11, 0.15, 0.003, "#ffffff")
        d.written(m, 0.11, 0.15, 0.0036, 1)


def hanging_sheet(m, seed=0, color="#f4f3ee"):
    """A sheet that hangs over the edge of a table, whose edge toward -Y the origin is on."""
    bend = [(0.1, 0.004), (0.02, 0.005), (0.0, 0.003), (-0.012, -0.012), (-0.015, -0.05), (-0.01, -0.075)]
    rows = [[(x, y, z) for x in (-0.06, 0.06)] for y, z in bend[::-1]]
    with m.at(turn=6 * (-1) ** seed):
        m.sheet(rows, color)
        for k in range(3):
            m.sheet([[(x, 0.03 + 0.022 * k + add, 0.0062) for x in (-0.042, 0.04 - 0.02 * (k == 0))] for add in (0, 0.006)], "#8a949e")


def pad(m, w, h, r, thick, color, place):
    """Something stuffed with round corners, `w` by `h`, with a seam around it. `place` puts a point (x, y, height) of it somewhere."""
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    outline = [
        (sx * (w / 2 - r) + r * math.cos(math.radians(a)), sy * (h / 2 - r) + r * math.sin(math.radians(a)))
        for q, (sx, sy) in enumerate(corners)
        for a in (225 + 90 * q + t for t in (-45, -15, 15, 45))
    ]
    edge, seam = mixed(color, "#3a2010", 0.12), mixed(color, "#3a2010", 0.3)

    def ring(k, high):
        return [place(x * k, y * k, high * thick) for x, y in outline]

    m.loft([ring(k, high) for k, high in ((0.9, 0), (0.98, 0.12), (1, 0.35), (1, 0.65), (0.96, 0.9))], edge, open_ends=(False, True))
    m.loft([ring(k, high) for k, high in ((0.96, 0.9), (0.88, 1))], edge, open_ends=(True, True))
    m.sheet([[*ring(k, 1), ring(k, 1)[0]] for k in (0.88, 0.6, 0.3, 0.001)], color)
    around = [[*ring(k, 1.02), ring(k, 1.02)[0]] for k in (0.9, 0.875)]
    m.sheet(around, seam)


def swivel_chair(m):
    """On five wheels, with a seat that is a little hollow and a back that bends around the sitter. Faces -Y, where `workplace` has it."""
    for k in range(5):
        with m.at(turn=k * 72 + 18):
            with m.at(0.065, 0, 0.025):
                m.box(0.13, 0.024, 0.018, f.METAL_DARK, bevel=0.004)
            with m.at(0.125, 0, 0.016):
                m.ball(0.018, "#2c3038", sides=6)
    m.cyl(0.02, f.SEAT - 0.04, "#7a828c", sides=8)

    def seat(x, y, high):
        hollow = 0.01 * max(0, 1 - (x / 0.11) ** 2) * max(0, 1 - (y / 0.1) ** 2)
        return x, y, high - (hollow if high > 0.03 else 0) - 0.022 * max(0, (-y - 0.07) / 0.055) ** 2

    with m.at(z=f.SEAT - 0.045):
        pad(m, 0.27, 0.25, 0.045, 0.045, CHAIR, seat)
    m.tube([(0, 0.05, f.SEAT - 0.05), (0, 0.15, f.SEAT - 0.03), (0, 0.17, f.SEAT + 0.14)], 0.014, f.METAL_DARK, sides=6)
    with m.at(0, 0.135, f.SEAT + 0.08 + 0.105, tilt=-9):
        pad(m, 0.28, 0.21, 0.065, 0.042, CHAIR, lambda x, y, high: (x, 0.042 - high - 0.028 * (x / 0.14) ** 2, y))


def desk(m, w, depth=0.4, h=f.TABLE, seed=0, rings=2, ends=("#c8924f", "#b98246")):
    """A wooden top on light wood, with drawers at both ends for whoever sits at its back. Its `ends` have a frame around a panel."""
    with m.at(z=h - 0.04):
        m.box(w, depth, 0.04, DESK_TOP, bevel=0.012)
    with m.at(z=h + 0.0008, turn=180):
        tabletop(m, w - 0.022, depth - 0.022, DESK_TOP, seed, rings=rings)
    for s in (-1, 1):
        with m.at(s * (w / 2 - 0.1)):
            m.box(0.17, depth - 0.05, h - 0.04, WOOD)
            for k in range(2):
                with m.at(0, depth / 2 - 0.02, 0.03 + k * 0.115):
                    m.box(0.145, 0.016, 0.1, "#e6b678", bevel=0.005)
                    with m.at(0, 0.012, 0.05):
                        m.box(0.05, 0.014, 0.014, BROWN)
            with m.at(s * 0.085, turn=s * 90):
                desk_end(m, depth - 0.044, h - 0.04, ends[0], ends[1], seed + s)


def desk_end(m, w, h, frame, panel, seed):
    """What closes a desk toward -Y: a frame around a sunk panel with some grain, on a dark foot."""
    m.sheet([[(x, -0.002, z) for x in (-w / 2, w / 2)] for z in (0, h)], panel)
    for k in range(3):
        x = (k - 1) * w * 0.22 + 0.012 * math.sin(seed * 2.3 + k)
        grain(m, [(x + 0.006 * math.sin(z * 14 + k + seed), -0.0035, z) for z in (0.05 + (h - 0.07) * i / 6 for i in range(7))], panel)
    for x in (-w / 2 + 0.015, w / 2 - 0.015):
        with m.at(x, -0.005):
            m.box(0.03, 0.012, h, frame, bevel=0.004)
    with m.at(0, -0.0045, h - 0.032):
        m.box(w - 0.05, 0.011, 0.03, frame, bevel=0.004)
    with m.at(0, -0.006):
        m.box(w + 0.002, 0.016, 0.03, "#69432f", bevel=0.005)


def receiver_end(m, size):
    """The round back of a giant receiver's cup, facing up: a dome in a dark groove, in a pale rim."""
    side = [(0.9, -0.5), (0.98, -0.42), (1, -0.25), (1, 0), (0.98, 0.07), (0.93, 0.1), (0.87, 0.08), (0.84, 0.03)]
    m.lathe(
        [(size * x, size * z) for x, z in side] + [(0, size * 0.03)],
        lambda face: SLATE if face.calc_center_median().z < -size * 0.3 else PALE,
        sides=40,
    )
    m.lathe([(size * 0.85, size * 0.031), (0, size * 0.034)], SLATE, sides=40)
    dome = [(size * 0.7 * math.cos(a), size * (0.03 + 0.36 * math.sin(a))) for a in (math.pi / 2 * k / 9 for k in range(9))]

    def shade(at):  # paler toward the lamps of the room
        return mixed("#7f979e", "#d9e4e4", 0.42 + 0.5 * at.y / size + 0.45 * (at.z / size - 0.15))

    m.lathe([*dome, (0, size * 0.39)], shade, sides=40, blend=True)
    with m.at(-size * 0.2, size * 0.32, size * 0.335, tilt=-27, lean=-16):  # where it shines
        m.sheet([[(size * 0.1 * k * math.cos(a), size * 0.045 * k * math.sin(a), 0.004) for a in turns(14)] for k in (1, 0.01)], "#f4fafa")


def wall_frames(m, x1, x2, count, z1, z2, color):
    """Raised frames in a row on a wall that faces -Y."""
    step = (x2 - x1) / count
    for i in range(count):
        with m.at(x1 + step * (i + 0.5), -0.008):
            w = step - 0.12
            m.sheet(  # a little paler inside
                [[(-w / 2 + w * i / 8, 0.0065, z1 + (z2 - z1) * k / 6) for i in range(9)] for k in range(7)],
                lambda at: mixed(BLUE, "#74aacb", 0.15 + 0.6 * r.patchy(at.x, at.z, 0.45, count)),
                blend=True,
            )
            for s in (-1, 1):
                with m.at(s * w / 2, 0, z1):
                    m.box(0.03, 0.024, z2 - z1, color)
                with m.at(0, 0, z1 if s < 0 else z2 - 0.03):
                    m.box(w, 0.024, 0.03, color)


def worn_step(m, w, deep):
    """The green on a step, paler down its middle, 0.0228 over the origin."""
    rows = [-0.48 * deep + 0.96 * deep * k / 12 for k in range(13)]
    m.sheet(
        [[(x * w * 0.46, y, 0.0228) for x in (-1, 0, 1)] for y in rows],
        lambda at: mixed("#64b47c", GREEN, abs(at.y) / deep * 3),
        blend=True,
    )


def entrance(m):
    """Green steps down from the left wall, with rails of wood, and a carpet at their foot."""
    y1, y2 = DOOR
    middle, deep = sum(DOOR) / 2, y2 - y1 + 0.1
    with m.at(-W / 2 - 0.6, middle, LANDING - 0.1):  # the snow outside
        m.box(1.0, 1.9, 0.098, "#f6faff")
    with m.at(-W / 2 - 1.15, middle, 0):
        m.box(0.05, 2.6, 1.8, f.OUTSIDE, material="glow")
    with m.at(-2.82, middle):
        m.box(0.76, deep, LANDING - 0.02, TRIM)
        with m.at(z=LANDING - 0.02):
            m.box(0.76, deep, 0.02, GREEN)
            with m.at(z=-0.002):
                worn_step(m, 0.75, deep)
    with m.at(-2.436, middle):  # the front of the landing
        m.box(0.012, deep, LANDING - 0.02, GREEN_DARK)
    for k in range(3):
        with m.at(-2.36 + k * 0.17, middle):
            high = LANDING * (3 - k) / 4
            m.box(0.17, deep, high - 0.02, GREEN_DARK)
            with m.at(z=high - 0.02):
                m.box(0.19, deep + 0.01, 0.022, GREEN, bevel=0.008)
                worn_step(m, 0.17, deep)
    with m.at(-1.53, middle, 0.004):
        carpet(m, 0.66, deep + 0.12, "x")
    for y in (middle - deep / 2, middle + deep / 2):

        def foot(x):
            return LANDING if x < -2.44 else LANDING * (-1.9 - x) / 0.54

        for x in (-3.1, -2.46, -1.92):
            with m.at(x, y):
                m.box(0.06, 0.06, 0.28 + foot(x), BROWN, bevel=0.01)
                m.box(0.1, 0.1, 0.07, STEEL, bevel=0.012)
        for k in range(10):
            x = -3.0 + k * 0.105
            with m.at(x, y, foot(x)):
                m.box(0.026, 0.026, 0.27, "#97704f")
        m.tube([(-3.18, y, LANDING + 0.28), (-2.46, y, LANDING + 0.28), (-1.9, y, 0.29), (-1.84, y, 0.28)], 0.036, "#b98a63", sides=10)
        m.tube([(-3.16, y, LANDING + 0.05), (-2.46, y, LANDING + 0.05), (-1.94, y, 0.05)], 0.016, BROWN, sides=5)
    with m.at(-W / 2 - 0.06, middle, LANDING):  # their sill
        m.box(0.14, y2 - y1, 0.012, STEEL)
    # A steel frame around the doors.
    with m.at(-W / 2 + 0.01, 0):
        for y in (y1 - 0.04, y2 + 0.04):
            with m.at(0, y, LANDING):
                m.box(0.1, 0.09, 1.16, STEEL, bevel=0.015)
            with m.at(0.052, y, LANDING + 0.1):
                m.box(0.012, 0.03, 0.96, SLATE)
        with m.at(0, middle, LANDING + 1.12):
            m.box(0.12, y2 - y1 + 0.2, 0.12, STEEL, bevel=0.015)
            with m.at(0.064, 0, 0.04):
                m.box(0.012, 0.3, 0.05, "#eafcff", material="glow")


def file_drawer(m, w, out, number):
    """Steel, facing -Y, pulled out so far. Each has a paper label behind its handle, and is worn."""
    if out:
        with m.at(0, -0.004, 0.006):
            m.box(w - 0.02, 0.008, 0.208, "#2f3a42")
    with m.at(y=-out):
        m.box(w, 0.05, 0.22, lambda at: mixed("#c9d7d8", DRAWER, at.z / 0.07), bevel=0.012, blend=True)
        rub = [
            [(x * k, -0.0254, 0.11 + z * k) for x, _, z in ring]
            for ring in ([(0.13 * math.cos(a), 0, 0.07 * math.sin(a)) for a in turns(20)],)
            for k in (1, 0.5)
        ]
        m.sheet(
            [[*row, row[0]] for row in rub],
            lambda at: mixed("#ebf4f4", DRAWER, math.hypot(at.x / 0.13, (at.z - 0.11) / 0.07) * 1.6 - 0.6),
            blend=True,
        )
        with m.at(0, -0.026, 0.075):
            m.box(0.17, 0.01, 0.07, "#c6d9da", bevel=0.004)
            with m.at((number * 7 % 5 - 2) * 0.002, -0.0055, 0.047, lean=(number * 3 % 5 - 2) * 0.8):
                m.box(0.05, 0.0015, 0.018, "#f4ecc4")
                if number % 4 == 1:
                    with m.at(-0.019, -0.001):
                        m.box(0.012, 0.0015, 0.018, ("#cf6866", "#5f9fc0", "#58a070")[number // 4])
            with m.at(0, -0.014, 0.02):
                m.box(0.12, 0.022, 0.02, SLATE, bevel=0.004)
        with m.at(w / 2 - 0.04, -0.027, 0.11):
            dot(m, 0.014, SLATE)
        if number == 9:  # a note
            with m.at(-w * 0.3, -0.0265, 0.03, lean=-7):
                m.box(0.05, 0.002, 0.05, "#f0d95e")
        if number == 7:  # a magnet
            with m.at(-w * 0.32, -0.026, 0.15, tilt=90):
                m.cyl(0.013, 0.006, "#cf6866", sides=14)
        if out > 0.05:  # and what is in it
            for x in (-w / 2 + 0.02, w / 2 - 0.02):
                with m.at(x, out / 2 + 0.01, 0.02):
                    m.box(0.012, out, 0.15, STEEL)
            with m.at(0, out / 2 + 0.01, 0.02):
                m.box(w - 0.04, out, 0.01, "#5d6b75")
            for k, color in enumerate(("#d9a95a", "#7fb0a8", "#cf6866", "#d9a95a")):
                with m.at((k * 2 % 3 - 1) * 0.004, 0.035 + 0.017 * k, 0.03, tilt=-6):
                    m.box(w - 0.06, 0.004, 0.13, color)
                    with m.at((k % 3 - 1) * 0.07, 0, 0.13):
                        m.box(0.05, 0.004, 0.02, color)


def wall_unit(m):
    """Drawers in a curve below the window, with a hedge on them."""
    front = arc(0, 0.98, 1.36, 1.08, 146, 34, 12)
    top = 0.6
    m.sheet([[(x, y, z) for x, y, _ in front] for z in (0, top)], "#b4cacc")
    m.sheet([[(x, y, top) for x, y, _ in front], [(x, D / 2, top) for x, _, _ in front]], PALE)
    for x, y, _ in (front[0], front[-1]):
        with m.at(x, (y + D / 2) / 2):
            m.box(0.05, D / 2 - y, top + 0.02, STEEL)
    for i in range(0, 12, 2):
        for row in range(2):
            a, b = front[i], front[i + 2]
            out = {(10, 0): 0.09, (2, 1): 0.012}.get((i, row), 0)
            with m.at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.07 + row * 0.26, turn=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))):
                file_drawer(m, math.dist(a, b) - 0.05, out, i // 2 + 6 * row)
    for i in (0, 4, 8, 12):
        with m.at(front[i][0], front[i][1] - 0.02):
            m.box(0.055, 0.055, top + 0.03, "#cba074", bevel=0.01)
    line = arc(0, 1.05, 1.3, 0.96, 157, 23, 10, top + 0.09)
    line = [(x, y, z + 0.03 * abs(k - 5) / 5 + 0.012 * (-1) ** k) for k, (x, y, z) in enumerate(line)]  # higher at both ends
    plants.hedge(m, line, [(5 - k) * 11 for k in range(11)], 0.48, 0.38, 0.29, seed=1, leaf=0.045)
    for s in (-1, 1):  # twigs at both ends
        for k in range(2):
            x, tall = s * (1.12 + 0.12 * k), 0.4 - 0.12 * k
            m.tube([(x, 1.78, top), (x + s * 0.1, 1.8, top + tall)], 0.022, "#b0885e", sides=8)
            with m.at(x + s * 0.13, 1.79, top + tall, lean=s * 50):
                m.ball(0.06, "#679349", scale=(0.5, 0.3, 1.1), sides=10)


def reception(m):
    centre = (0, 1.55)
    foot = [(1.475, 0.875, 0), (1.475, 0.875, 0.048), (1.463, 0.863, 0.06), (1.425, 0.825, 0.06)]  # with a ledge up to the panels
    m.sheet([arc(*centre, rx, ry, 193, 347, 48, z) for rx, ry, z in foot], "#7a5a42")
    m.sheet([arc(*centre, 1.43, 0.83, 193, 347, 32, 0.06), arc(*centre, 1.43, 0.83, 193, 347, 32, TOP - 0.05)], "#447f80")
    for z, color in ((0.17, "#62b0af"), (TOP - 0.085, "#2f686a")):  # stripes around it
        m.sheet([arc(*centre, 1.437, 0.837, 193, 347, 32, high) for high in (z, z + 0.03)], color)
    for k in range(1, 8):  # seams of its panels
        ((x, y, _),) = arc(*centre, 1.436, 0.836, 193 + k * 19.25, 0, 0)
        with m.at(x, y, 0.06, turn=(k - 4) * 14):
            m.box(0.012, 0.012, TOP - 0.11, "#2f686a")
    inner = arc(*centre, 1.17, 0.55, 192, 348, 32)
    rims = [(1.47, 0.87, TOP - 0.055), (1.5, 0.9, TOP - 0.045), (1.51, 0.91, TOP - 0.03), (1.51, 0.91, TOP - 0.014), (1.49, 0.89, TOP)]
    m.loft(
        [[(x, y, z) for x, y, _ in arc(*centre, rx, ry, 192, 348, 32) + inner[::-1]] for rx, ry, z in rims],
        STEEL,
    )
    for x in (-1.31, 1.31):  # round at both ends
        with m.at(x, 1.4):
            m.cyl(0.165, 0.06, "#7a5a42", sides=24)
            m.cyl(0.145, TOP - 0.05, "#447f80", sides=24)
            with m.at(z=TOP):
                m.lathe(
                    [(0.14, -0.055), (0.165, -0.045), (0.176, -0.03), (0.176, -0.014), (0.16, 0)], STEEL, sides=28, open_ends=(True, True)
                )
                m.cyl(0.16, 0.001, "#cfdddd", sides=28)
    # Its top, brightest under the lamp.
    m.sheet(
        [[(x, y, TOP + 0.002) for x, y, _ in arc(*centre, 1.49 - 0.32 * k, 0.89 - 0.34 * k, 192, 348, 48)] for k in (0, 0.33, 0.67, 1)],
        lambda at: mixed("#f6fffd", "#cfdddd", (abs(at.x) / 1.15) ** 1.6),
        blend=True,
    )
    m.sheet([[(x, y, z) for x, y, _ in inner[::-1]] for z in (0, TOP - 0.055)], SLATE)
    with m.at(z=0.002):
        m.loft([[(x, y, z) for x, y, _ in arc(0, 1.5, 1.12, 0.5, 0, 351, 39)] for z in (0, TOP - f.TABLE)], "#74868f")
        oval(m, 0, 1.4, 0.95, 0.38, "#9fb3ba", "#74868f", TOP - f.TABLE + 0.003)
    for x, who in ((-0.46, "typist"), (0.46, "operator")):
        with m.at(x, 1.36, TOP - f.TABLE):
            swivel_chair(m)
            workplace(m, who, has_screen=False)
    for x, y, turn, cable in ((-1.02, 1.04, 128, 0.165), (-0.02, 0.86, 160, 0.17)):
        with m.at(x, y, TOP, turn=turn):
            monitor(m, 0.38, 0.26, cable=cable)
    with m.at(1.1, 1.2, TOP, turn=-30):
        d.papers(m, 2)


def phone_box(m):
    """Open to -Y, with glass at its sides and a red light on its roof."""
    m.box(0.74, 0.6, 0.05, SLATE, bevel=0.012)
    with m.at(z=0.051):
        for k in range(6):  # ribs in its floor
            with m.at(0, -0.22 + k * 0.08):
                f.flat(m, 0.54, 0.03, "#8d9aa1")
    for sx in (-1, 1):
        for sy in (-1, 1):
            with m.at(sx * 0.32, sy * 0.25):
                m.box(0.055, 0.055, 1.3, PALE, bevel=0.01)
        with m.at(sx * 0.32, 0):
            for z, tall in ((0.05, 0.04), (0.42, 0.03), (1.24, 0.04)):
                with m.at(z=z):
                    m.box(0.035, 0.46, tall, STEEL)
            with m.at(z=0.08):
                m.box(0.02, 0.46, 0.34, "#5d6b75")
            with m.at(z=0.45):
                m.box(0.012, 0.46, 0.8, "#9fd8e0", material="glass")
    with m.at(0, 0.24, 0.05):
        m.box(0.6, 0.02, 1.25, "#3b464f")
        for x in (-0.24, 0.24):
            with m.at(x, -0.012, 0.03):
                m.box(0.02, 0.01, 1.2, "#56626b")
    with m.at(0, 0.13, 0.32):
        m.box(0.44, 0.2, 0.82, "#8b979d", bevel=0.02)
        with m.at(0, 0.0, 0.04):
            m.box(0.38, 0.215, 0.74, "#79858b", bevel=0.008)
        with m.at(0, -0.112):
            with m.at(0.09, 0, 0.55):
                m.box(0.17, 0.014, 0.17, "#4b565e", bevel=0.004)
                with m.at(0, -0.006, 0.02):
                    m.box(0.13, 0.008, 0.13, "#cfe0e4", material="glow")
            with m.at(0.09, 0, 0.25):
                m.box(0.19, 0.012, 0.25, "#4b565e", bevel=0.004)
                for k in range(12):
                    with m.at((k % 3 - 1) * 0.056, -0.01, 0.018 + (k // 3) * 0.057):
                        m.box(0.045, 0.014, 0.044, "#f4ecc4", bevel=0.004)
            with m.at(0.05, 0, 0.08):
                m.box(0.3, 0.012, 0.1, "#9ba8ae", bevel=0.004)
                with m.at(0.02, -0.01, 0.045):
                    m.box(0.2, 0.006, 0.014, "#2c333a")
            with m.at(-0.13, -0.004, 0.68):
                m.ball(0.036, "#ff5a4a", sides=10, material="glow")
            grip = [(-0.12, -0.03, 0.22), (-0.14, -0.075, 0.26), (-0.145, -0.08, 0.41), (-0.14, -0.075, 0.55), (-0.12, -0.03, 0.59)]
            m.tube(grip, 0.028, "#23292f", sides=8)
            for z in (0.215, 0.595):
                with m.at(-0.12, -0.035, z):
                    m.ball(0.042, "#23292f", scale=(1, 0.9, 0.8), sides=10)
            coil = []  # six turns, hanging from the receiver to the foot of the telephone
            for k in range(61):
                t, a = k / 60, math.tau * k / 10
                x, z = -0.12 + 0.2 * t * t, 0.19 - 0.42 * math.sin(math.pi * min(1, 0.75 * t)) * 0.62 + 0.06 * t
                coil.append((x + 0.022 * math.cos(a), -0.055 + 0.022 * math.sin(a), z))
            m.tube(coil, 0.008, "#23292f", sides=5)
    with m.at(0, -0.01, 1.3):
        m.box(0.76, 0.66, 0.03, "#56626b", bevel=0.008)
        with m.at(z=0.03):
            m.box(0.8, 0.72, 0.17, "#7d8b94", bevel=0.02)
        for x in (-0.335, 0.335):
            with m.at(x, -0.362, 0.055):
                m.box(0.06, 0.012, 0.12, "#8d9aa1", bevel=0.004)
        with m.at(0, -0.36, 0.115):
            f.sign(m, "PHONE", 0.54, 0.19, "#f4ecba", "#2c333a", border="#8a6a4a")
        with m.at(z=0.2):
            m.lathe([(0.23, 0), (0.23, 0.02), (0.19, 0.03), (0.18, 0.05), (0, 0.05)], SLATE, sides=24)
            with m.at(z=0.05):
                red_lamp(m)


def red_lamp(m):
    """Brightest toward its top left, with two ribs around it. It shines while the telephone rings: see src/render/roomParts.ts."""

    def lit(at):
        return mixed("#c02622", "#f05c52", at.z / 0.17 * 0.75 - at.x / 0.165 * 0.35 - at.y / 0.165 * 0.1)

    side = [(0.165, 0), (0.164, 0.03), (0.162, 0.06), (0.16, 0.1), (0.153, 0.13), (0.14, 0.15), (0.12, 0.162), (0.07, 0.17), (0, 0.172)]
    m.lathe(side, lit, sides=36, material="glow", blend=True)
    for z, wide in ((0.028, 0.1665), (0.09, 0.163)):
        with m.at(z=z):
            m.lathe(
                [(wide - 0.006, 0), (wide, 0.002), (wide, 0.008), (wide - 0.006, 0.01)],
                "#b3211e",
                sides=36,
                material="glow",
                open_ends=(True, True),
            )
    rows = [(0.035, 0.6), (0.05, 1), (0.095, 1), (0.122, 0.7)]
    a = math.radians(238)
    shine = [
        [((0.169 - 0.05 * z) * math.cos(a + u), (0.169 - 0.05 * z) * math.sin(a + u), z) for u in (-0.065 * k, 0.065 * k)] for z, k in rows
    ]
    m.sheet(shine, "#ffc4be", material="glow")


def coffee_picture(m):
    """A steaming cup in a warm glow below coffee beans, on something facing -Y."""
    m.box(0.48, 0.012, 0.58, "#5b3522", bevel=0.004)
    luck = Random(3)
    with m.at(0, -0.007, 0.02):

        def warmth(at):
            return mixed("#f0a45a", "#5a3018", (math.hypot(at.x / 0.27, (at.z - 0.2) / 0.36)) ** 1.5)

        m.sheet([[(-0.22 + 0.055 * i, 0, 0.045 * k) for i in range(9)] for k in range(13)], warmth, blend=True, material="glow")
    with m.at(0, -0.009, 0.02):
        for k in range(70):  # they lie over each other, fewer the lower down
            x, z = luck.uniform(-0.19, 0.19), 0.51 - 0.24 * luck.random() ** 1.3
            with m.at(x, -0.0002 * k, z, lean=luck.uniform(0, 180)):
                color = mixed(("#7a4526", "#935832")[k % 2], "#3c2012", (0.51 - z) * 1.2)
                m.sheet([[(sx * 0.021 * math.cos(t), 0, 0.03 * math.sin(t)) for sx in (-1, 1)] for t in (-1.2, -0.6, 0, 0.6, 1.2)], color)
                m.sheet([[(x1, -0.0001, z1), (x1 + 0.005, -0.0001, z1)] for x1, z1 in ((0, -0.024), (-0.004, 0), (0, 0.024))], "#2c160c")
    with m.at(-0.008, -0.026, 0.125, scale=0.9):
        for rx, rz, z, y, color in (
            (0.2, 0.034, -0.006, 0, "#c9b8a4"),
            (0.2, 0.03, 0.004, -0.001, "#ffffff"),
            (0.12, 0.016, 0.006, -0.002, "#cdbba4"),
        ):
            saucer(m, rx, rz, z, y, color)
        bowl = [(0.15 * math.cos(t), 0.17 + 0.15 * math.sin(t)) for t in (math.pi * (1 + k / 20) for k in range(21))]
        with m.at(0, -0.004):
            m.sheet(
                [[(-x, 0, z), (0.2 * x, 0, z), (0.6 * x, 0, z), (x, 0, z)] for x, z in bowl[10:]],
                lambda at: mixed("#ffffff", "#d3c0a8", (at.x + 0.02) / 0.13),
                blend=True,
                material="glow",
            )
        m.tube(
            [(0.13, 0, 0.145), (0.17, 0, 0.155), (0.2, 0, 0.13), (0.19, 0, 0.085), (0.15, 0, 0.06), (0.115, 0, 0.065)],
            0.013,
            "#eee2d2",
            sides=6,
            material="glow",
        )
        saucer(m, 0.15, 0.03, 0.17, -0.005, "#efe6da")
        saucer(m, 0.137, 0.023, 0.168, -0.006, "#7a4423")
        for x, bend in ((-0.05, 1), (0.05, -1)):  # steam
            way = [
                (x + bend * 0.028 * math.sin(k * 0.62), 0.2 + 0.018 * k, 0.014 * math.sin(math.pi * (k + 0.6) / 12.6)) for k in range(13)
            ]
            m.sheet([[(a - w, -0.008, z), (a + w, -0.008, z)] for a, z, w in way], "#fff0da", material="glow")


def saucer(m, rx, rz, z, y, color):
    """A level round thing in a picture, seen from a little above."""
    ts = [math.pi * ((k + 0.5) / 12 - 0.5) for k in range(12)]
    m.sheet(
        [[(-rx * math.cos(t), y, z + rz * math.sin(t)), (rx * math.cos(t), y, z + rz * math.sin(t))] for t in ts], color, material="glow"
    )


def coffee_machine(m):
    """Faces -Y, with a cup of coffee on its front and on the side toward the player."""
    m.box(0.76, 0.46, 0.07, SLATE, bevel=0.012)
    with m.at(z=0.06):
        m.box(0.72, 0.42, 1.06, "#a26a46", bevel=0.02)
    for z, w, tall in ((1.12, 0.78, 0.05), (1.17, 0.7, 0.03)):
        with m.at(z=z):
            m.box(w, w - 0.3, tall, SLATE, bevel=0.012)
    with m.at(-0.362, 0.0, 0.5, turn=-90, scale=0.8):
        coffee_picture(m)
    with m.at(-0.362, 0.0, 0.14, turn=-90):
        for k in range(4):  # slits
            with m.at(z=k * 0.05):
                m.box(0.24, 0.012, 0.018, "#3a2418")
    with m.at(0, -0.215):
        with m.at(-0.1, 0, 0.48):
            coffee_picture(m)
        with m.at(0.25, 0, 0.48):
            m.box(0.14, 0.02, 0.58, "#e8c070", bevel=0.006)
            for k in range(6):
                with m.at(0, -0.014, 0.1 + k * 0.072):
                    m.box(0.1, 0.014, 0.048, "#fbe9b4", bevel=0.004)
                    with m.at(-0.02, -0.01, 0.016):
                        m.box(0.045, 0.004, 0.014, "#8a5a34")
            with m.at(0, -0.014, 0.03):
                m.box(0.08, 0.012, 0.045, "#6fd0e8", material="glow")
        with m.at(-0.07, 0, 0.1):  # where the coffee comes out
            m.box(0.46, 0.03, 0.33, f.METAL, bevel=0.01)
            with m.at(0, -0.012, 0.03):
                m.box(0.39, 0.012, 0.27, "#20262c")
            with m.at(0, -0.04, 0.24):
                m.box(0.12, 0.07, 0.05, SLATE, bevel=0.01)
                with m.at(0, 0, -0.03):
                    m.cyl(0.015, 0.03, f.METAL, sides=6)
            with m.at(0, -0.055):
                m.box(0.46, 0.11, 0.035, f.METAL, bevel=0.01)
                for k in range(5):
                    with m.at(-0.16 + k * 0.08, 0, 0.036):
                        f.flat(m, 0.02, 0.08, "#2f353c")


def cooler(m):
    """With water in its bottle."""
    m.box(0.27, 0.27, 0.05, "#a9b7bd", bevel=0.01)
    m.box(0.25, 0.25, 0.41, "#e6eef1", bevel=0.02)
    with m.at(0, -0.126, 0.17):
        m.box(0.18, 0.012, 0.18, "#3c4a56", bevel=0.004)
        for x, color in ((-0.045, "#3f8fd0"), (0.045, RED)):
            with m.at(x, -0.02, 0.09):
                m.box(0.03, 0.04, 0.035, color, bevel=0.006)
                with m.at(0, -0.01, -0.025):
                    m.cyl(0.008, 0.03, "#dfe8ec", sides=6)
        with m.at(0, -0.03):
            m.box(0.17, 0.05, 0.015, "#a9b7bd")
    with m.at(z=0.41):
        shape = [
            (0.07, 0),
            (0.09, 0.02),
            (0.13, 0.045),
            (0.148, 0.075),
            (0.15, 0.1),
            (0.15, 0.2),
            (0.142, 0.21),
            (0.15, 0.22),
            (0.15, 0.32),
            (0.14, 0.35),
            (0.11, 0.37),
            (0.05, 0.38),
            (0, 0.38),
        ]
        m.lathe(shape, lambda at: mixed("#3fb2e4", "#6fd2f4", at.z / 0.27) if at.z < 0.275 else "#bcedfb", sides=28, blend=True)
        with m.at(z=0.272):
            m.lathe([(0.1505, 0), (0.1512, 0.004), (0.1505, 0.008)], "#e8fbff", sides=28, open_ends=(True, True))
        shine = [(0.09, 0.2), (0.13, 0.9), (0.19, 1), (0.25, 0.85), (0.3, 0.3)]  # on its left
        a = math.radians(228)
        m.sheet(
            [[(0.1525 * math.cos(a + s * 0.09 * k), 0.1525 * math.sin(a + s * 0.09 * k), z) for s in (-1, 1)] for z, k in shine], "#eafaff"
        )
        with m.at(0.03, -0.1385, 0.16, turn=11, scale=0.75):  # the fish is in src/render/roomParts.ts, as it swims
            for x, z in ((0.08, 0.05), (0.06, 0.1), (0.09, 0.13)):
                with m.at(x, 0.01, z):
                    dot(m, 0.011, "#e2f8ff")


def paper_stack(m):
    """Bundles of thin sheets that lie on each other untidily and lean toward the desk, with a paper plane on top."""
    luck, tones = Random(6), ("#eceae2", "#dfe3e6", "#e6dfc9")
    z, bundle = 0.0, 0
    while z < 0.49:
        with m.at(0.02 * math.sin(bundle * 2.1) + 0.03 * z / 0.5, 0.02 * math.cos(bundle * 3.3), z, turn=(bundle * 37) % 30 - 15):
            high = 0.0
            if bundle in (5, 13):  # a folder between them
                m.box(0.29, 0.35, 0.007, ("#d9a95a", "#7fb0a8")[bundle > 5])
                high = 0.0075
            for k in range(luck.randint(3, 5)):
                thick, tone = luck.uniform(0.0042, 0.0062), tones[(k + bundle) % 3]
                with m.at(luck.uniform(-0.012, 0.012), luck.uniform(-0.012, 0.012), high, turn=luck.uniform(-4, 4)):
                    m.box(0.26, 0.33, thick, tone)
                high += thick + 0.0006
            if bundle == 9:  # a rubber band
                with m.at(0, 0.04, -0.001):
                    m.box(0.286, 0.012, high + 0.002, "#c8574f")
            if bundle % 2 == 0:  # a corner that doesn't lie flat
                with m.at(z=high - 0.004, turn=180 * (bundle % 4 == 0)):
                    curled_sheet(m, 0.27, 0.34, (0.034, -0.03, 0.026)[bundle % 3], tones[bundle % 3])
        if bundle in (3, 8, 12):  # one hangs over the side
            with m.at(0.02 * bundle / 8, -0.172, z + 0.004, turn=(bundle - 8) * 4):
                hanging_sheet(m, bundle, tones[bundle % 3])
        z, bundle = z + high, bundle + 1
    with m.at(0.05, -0.17, 0.3, turn=12):  # a yellow note sticks out
        m.box(0.08, 0.09, 0.003, "#f0d95e")
    with m.at(0.045, -0.02, z, turn=-25):  # the top one is written on, and sticks out
        m.box(0.26, 0.33, 0.005, "#eceae2")
        d.written(m, 0.26, 0.33, 0.0056, 1)
        with m.at(-0.1, 0.17, 0.005, turn=8):  # and has a clip
            m.tube(
                [(0.0, -0.05, 0.002), (0.0, 0.004, 0.002), (0.014, 0.004, 0.002), (0.014, -0.04, 0.002), (0.005, -0.04, 0.002)],
                0.0017,
                "#8a949e",
                sides=4,
            )
    with m.at(0.05, 0.05, z + 0.055, turn=35, tilt=-14):
        paper_plane(m)


def curled_sheet(m, w, d, up, color):
    """A sheet, one corner of which bends so far up or down."""

    def at(i, k):
        x, y = i / 4 - 0.5, k / 5 - 0.5
        return x * w, y * d, 0.0015 + up * max(0, (x - y - 0.45) / 0.55) ** 2

    m.sheet([[at(i, k) for i in range(5)] for k in range(6)], color)
    m.sheet([[at(i, k) for i in range(4, -1, -1)] for k in range(6)], mixed(color, "#7b8790", 0.18))


def paper_plane(m):
    """Folded from a sheet, with its nose toward -Y: two wings with a crease along each, and a body below them."""
    nose, keel = (0, -0.27, 0.03), (0, 0.19, -0.012)
    for s in (-1, 1):
        root, crease, tail, tip = (s * 0.012, 0.19, 0.032), (s * 0.1, 0.19, 0.056), (s * 0.2, 0.19, 0.066), (s * 0.17, 0.1, 0.056)
        light, dim = ("#fbfbf8", "#e3e8ec") if s < 0 else ("#e6ecf1", "#cdd6de")
        for corners, color in (
            ((nose, root, crease), light),
            ((nose, crease, tail, tip), dim),
            ((nose, keel, root), "#c3ced7"),
        ):
            long = [*corners, corners[-1]][:4]
            for a, b, c, e in (long, [long[0], *long[:0:-1]]):  # from both sides
                m.sheet([[a, b], [e, c]], color)


def map_screen(m):
    """Hanging from a pole and an arm, facing -Y, with the island on it."""
    m.tube([(0, 0.24, 0.42), (0, 0.03, 0.42), (0, 0.03, 0.2)], 0.035, STEEL, sides=8)
    with m.at(0, 0.03, 0.27):
        m.cyl(0.07, 0.04, SLATE, sides=10)
    with m.at(z=-0.25):
        m.box(0.78, 0.13, 0.55, "#4a5062", bevel=0.025)
        with m.at(0, 0.09, 0.08):
            m.box(0.6, 0.08, 0.38, "#363b49", bevel=0.03)
        with m.at(0, -0.066, 0.05):
            m.box(0.68, 0.012, 0.44, "#2c303c", bevel=0.004)
            with m.at(0, -0.004, 0.015):
                m.box(0.64, 0.012, 0.41, "#57a8de", material="glow")
        for z in (0.2, 0.3):
            with m.at(0.392, 0, z):
                m.ball(0.022, STEEL, sides=8)
    with m.at(0, -0.079, 0.01):
        coast = []  # with bays and headlands
        for a in turns(48):
            far = 1 + 0.13 * math.sin(3 * a + 0.6) + 0.1 * math.sin(5 * a + 2) + 0.05 * math.sin(11 * a)
            coast.append((0.23 * far * math.cos(a), 0.115 * far * math.sin(a)))
        for grow, y, color in ((1.07, 0.002, "#8fa3ad"), (1, -0.001, "#e9eff0")):
            with m.at(y=y):
                m.slab([(x * grow, z * grow) for x, z in coast], 0.006, color, material="glow")
        for x, z, tall in ((-0.06, 0.03, 0.05), (-0.01, 0.045, 0.065), (0.1, 0.0, 0.05), (-0.15, -0.03, 0.035)):  # its mountains
            with m.at(x, -0.003, z - tall / 2):
                m.slab([(-tall * 0.7, 0), (tall * 0.7, 0), (0, tall)], 0.002, "#b4c4cb", material="glow")
                with m.at(0, -0.001):
                    m.slab([(0, 0), (tall * 0.7, 0), (0, tall)], 0.0035, "#93a7b0", material="glow")
        red = [(-0.31, 0.04), (-0.2, 0.0), (-0.12, 0.01), (-0.07, 0.1), (-0.05, 0.18)]
        green = [(0.02, -0.18), (0.06, -0.09), (0.16, -0.02), (0.31, 0.08)]
        for way, color in ((red, "#e03a30"), (green, "#3fae5a")):
            m.tube([(x, -0.005, z) for x, z in way], 0.01, color, sides=4, material="glow")
            for x, z in way[1:-1]:
                with m.at(x, -0.017, z):
                    dot(m, 0.02, color, "glow", corners=16)


def rays(m, w, h, color, count=9):
    """Pale beams from the middle of a picture facing -Y to its edges."""
    for k in range(count):
        a, b = (math.tau * (k + add) / count + 0.2 for add in (0, 0.5))
        ends = []
        for t in (a, b):
            far = min(w / 2 / max(1e-6, abs(math.cos(t))), h / 2 / max(1e-6, abs(math.sin(t))))
            ends.append((far * math.cos(t), far * math.sin(t)))
        m.slab([(0, 0), *ends], 0.002, color)


def portrait(m):
    """Somebody green who holds up a red receiver, on a wall facing -Y."""
    f.frame(m, 0.72, 0.5, "#5b4030", "#a9d77c")
    with m.at(0, -0.048):
        rays(m, 0.65, 0.44, "#c9eaa2")
    body, belly = "#36a862", "#ffffff"
    with m.at(-0.07, -0.052, -0.215):
        shoulders = [
            (0.2 * math.copysign(abs(math.cos(t)) ** 0.8, math.cos(t)), 0.17 * math.sin(t)) for t in (math.pi * k / 16 for k in range(17))
        ]
        m.slab(shoulders, 0.006, body)
        with m.at(0.04, -0.002):
            m.slab([(0.11 * math.cos(t), 0.12 * math.sin(t)) for t in (math.pi * k / 12 for k in range(13))], 0.004, belly)
        arm = [(0.1, 0.02), (0.2, 0.1), (0.29, 0.2), (0.32, 0.27), (0.29, 0.3), (0.24, 0.28), (0.16, 0.19), (0.08, 0.12)]
        with m.at(0, -0.004):
            m.slab(arm, 0.006, "#2c9454")
    with m.at(-0.07, -0.058, 0.05):
        m.ball(0.135, body, scale=(1, 0.14, 1), sides=20)
        with m.at(0.03, -0.014, -0.015):
            m.ball(0.1, belly, scale=(1, 0.1, 0.92), sides=18)
        for x in (0.005, 0.075):
            with m.at(x, -0.028, 0.035):
                dot(m, 0.027, "#ffffff", corners=16)
                with m.at(0.007, -0.002):
                    dot(m, 0.014, "#20262c", corners=12)
        with m.at(0.07, -0.028, -0.03):
            m.ball(0.062, "#f0921e", scale=(1.25, 0.25, 0.62), sides=14)
            with m.at(0.01, -0.012, -0.006):
                m.tube([(-0.06, 0, 0.004), (0, -0.004, -0.008), (0.06, 0, 0.006)], 0.004, "#c46a10", sides=5)
    with m.at(0.29, -0.075, 0.075, lean=162):
        receiver(m, 0.2, PHONE_RED, 0.5, PHONE_DARK)


def call_poster(m):
    """A large telephone on a wall facing -Y, with what it says below."""
    f.frame(m, 0.8, 0.86, "#5b4030", "#f3dfa8")
    with m.at(0, -0.048, 0.08):
        rays(m, 0.72, 0.6, "#f9efcb", 11)
    with m.at(0, -0.054, 0.02):
        m.slab([(-0.23, -0.17), (0.23, -0.17), (0.21, -0.09), (0.11, 0.09), (-0.11, 0.09), (-0.21, -0.09)], 0.012, PHONE_RED)
        with m.at(0, -0.002):
            m.slab([(-0.25, -0.205), (0.25, -0.205), (0.23, -0.165), (-0.23, -0.165)], 0.014, PHONE_DARK)
        with m.at(0, -0.006, -0.055), m.at(tilt=90):
            m.lathe([(0.095, 0), (0.095, 0.01), (0.085, 0.014), (0, 0.014)], "#fbf3e6", sides=28)
        for k in range(10):
            a = math.radians(-60 + k * 30)
            with m.at(0.064 * math.cos(a), -0.022, -0.055 + 0.064 * math.sin(a)):
                dot(m, 0.0125, "#6b3b38", corners=12)
        with m.at(0, -0.022, -0.055):
            dot(m, 0.03, PHONE_RED, corners=16)
        with m.at(0, -0.018, 0.13, lean=90):  # its cups down
            receiver(m, 0.36, PHONE_RED, 0.4, PHONE_DARK)
        for s in (-1, 1):  # it rings
            for k in (0, 1):
                bow = arc(s * 0.2, 0.17, 0.09 + 0.045 * k, 0.09 + 0.045 * k, 90 - s * 90 - 34, 90 - s * 90 + 34, 6)
                m.tube([(x, 0, z) for x, z, _ in bow], 0.008, "#7fb8c4", sides=5)
    with m.at(0, -0.05, -0.32):
        m.text("PLEASE HOLD", 0.075, "#6b4a3a", depth=0.006, bold=0.02, width=0.62)


def ceiling_lamp(m):
    """The round lamp over the reception, as if seen from the front: a thick rim, lights around, and a large one sunk in the middle."""

    def ring(size, y):
        return [(1.26 * size * math.cos(a), y, 0.26 * (size + (size - 1) * 0.3) * math.sin(a)) for a in turns(56)]

    m.loft([ring(k, y) for k, y in ((0.985, 0.08), (1, 0.06), (1, 0.01), (0.99, -0.01), (0.97, -0.02))], STEEL, open_ends=(False, True))
    m.loft(
        [ring(k, y) for k, y in ((0.97, -0.01), (0.965, -0.03), (0.6, -0.03), (0.585, -0.024), (0.57, 0.006))],
        PALE,
        open_ends=(True, True),
    )
    for k in range(14):
        a = math.tau * (k + 0.5) / 14
        x, z = 1.03 * math.cos(a), 0.185 * math.sin(a)
        for grow, y, color, material in ((1.2, -0.032, STEEL, "body"), (1, -0.036, "#ffffff", "glow")):
            with m.at(x, y, z):
                ts = [math.pi * ((i + 0.5) / 9 - 0.5) for i in range(9)]
                m.sheet(
                    [[(sx * 0.115 * grow * math.cos(t), 0, 0.03 * grow * math.sin(t)) for sx in (-1, 1)] for t in ts],
                    color,
                    material=material,
                )

    def shine(at):
        return mixed("#ffffff", "#bfe9f4", math.hypot(at.x / 0.75, at.z / 0.13) ** 2)

    m.sheet([[(x, -0.002, z) for x, _, z in ring(k, 0)] + [(1.26 * k, -0.002, 0)] for k in (0.64, 0.62)], "#9fd3e0", material="glow")
    ts = [math.pi * ((i + 0.5) / 20 - 0.5) for i in range(20)]
    wide, high = 1.26 * 0.58, 0.26 * (0.58 - 0.42 * 0.3)
    m.sheet(
        [[(q * wide * math.cos(t), -0.004, high * math.sin(t)) for q in (-1, -0.5, 0, 0.5, 1)] for t in ts],
        shine,
        blend=True,
        material="glow",
    )


def cornice(m):
    """Steel and wood that swells out over the window from post to post, which the lamp hangs on."""
    bow = [(-1.34 + 2.68 * k / 24, 0.15 * math.sin(math.pi * k / 24) ** 0.7) for k in range(25)]
    for z1, z2, out, color in ((1.74, 1.79, 0.02, "#a9825a"), (1.79, 1.9, 0, STEEL), (1.9, 1.94, 0.03, "#64798a")):
        m.loft(
            [[*((x, D / 2 - 0.03 - y - out, z) for x, y in bow), (1.34, D / 2 + 0.02, z), (-1.34, D / 2 + 0.02, z)] for z in (z1, z2)],
            color,
        )


def sign(m):
    """Our receiver on a round plate."""

    def shade(face):
        return PALE if math.hypot(*face.calc_center_median()[:2]) > 0.295 else "#5b656e"

    with m.at(tilt=90):
        m.lathe([(0.36, 0), (0.36, 0.03), (0.352, 0.045), (0.335, 0.055), (0.31, 0.055), (0.29, 0.035), (0, 0.035)], shade, sides=48)
    for a in turns(8):
        with m.at(0.323 * math.cos(a + 0.39), -0.057, 0.323 * math.sin(a + 0.39)):
            dot(m, 0.011, SLATE)
    with m.at(-0.045, -0.062, 0.005, lean=-34):
        receiver(m, 0.34, "#f2f8ef", 0.6, "#c3cfc8")


BACK = 0.229
"""How far behind the middle of a seat the roll of the sofa is."""


def settee(m, kinds, color, dark, bent=0.0):
    """With stuffed cushions, a quilted back with a roll along its top, rolled arms and wooden feet, facing -Y. Each seat has the spot of
    whoever sits there. The first of them is turned toward the others by so many degrees."""
    with m.at(0.42 - 0.21 * len(kinds), BACK):  # it bends at the roll, which goes on without a gap
        with m.at(turn=bent):
            settee_part(m, -0.42, kinds[:1], color, dark, -1, bent)
        with m.at(0, 0, 0.388):
            m.ball(0.0494, color, sides=16)
        settee_part(m, 0, kinds[1:], color, dark, 1, bent)


def seat_cushion(m, corners, color):
    """A stuffed cushion over four corners, counter-clockwise, 0.08 high and round at its edges."""
    r, middle = 0.036, len(corners)

    def inner(i):
        """A corner so far inside that a circle around it touches both sides, a little within them."""
        (x, y), sides = corners[i], []
        for a, b in ((corners[i - 1], corners[i]), (corners[i], corners[(i + 1) % middle])):
            long = math.dist(a, b)
            sides.append(((b[0] - a[0]) / long, (b[1] - a[1]) / long))
        (ux, uy), (vx, vy) = sides
        far = (r + 0.0065) / (ux * vy - uy * vx)
        return x + (vx - ux) * far, y + (vy - uy) * far, math.degrees(math.atan2(-ux, uy)), math.degrees(math.atan2(-vx, vy))

    rings = []
    for size, z in ((0.3, 0), (0.75, 0.008), (1, 0.026), (1, 0.05), (0.72, 0.07), (0.25, 0.08)):
        ring = []
        for i in range(middle):
            x, y, a, b = inner(i)
            b += 360 * (b < a)
            ring += [
                (x + r * size * math.cos(math.radians(a + (b - a) * k / 3)), y + r * size * math.sin(math.radians(a + (b - a) * k / 3)), z)
                for k in range(4)
            ]
        rings.append(ring)
    m.loft(rings, color)


def settee_part(m, x1, kinds, color, dark, arm, bent):
    """Some seats of it from `x1` to the right, with an arm at its left (-1) or right (1), from the roll of its back on."""
    with m.at(y=-BACK):
        w = 0.42 * len(kinds)
        light, back = mixed(color, "#ffffff", 0.1), mixed(color, dark, 0.22)
        end = x1 if arm < 0 else x1 + w
        for x in (x1 + 0.04, x1 + w - 0.04):
            for y in (-0.18, 0.12):
                with m.at(x, y):
                    m.cyl(0.026, 0.045, "#5b4030", top=0.034, sides=10)
        with m.at(x1 + w / 2, -0.03, 0.04):
            m.box(w + 0.03, 0.38, 0.075, dark, bevel=0.015)

        def square(wide, high, r=0.05):
            """The outline of a stuffed square, by its bottom middle."""
            corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
            return [
                (sx * (wide / 2 - r) + r * math.cos(math.radians(a)), high / 2 + sz * (high / 2 - r) + r * math.sin(math.radians(a)))
                for q, (sx, sz) in enumerate(corners)
                for a in (225 + 90 * q + t for t in (-36, -12, 12, 36))
            ]

        with m.at(0, 0.155, 0.05, tilt=-9):
            with m.at(x1 + w / 2, -0.01):
                m.box(w, 0.06, 0.34, dark)  # the deep seams between the pads
            for k in range(len(kinds)):
                for row in range(2):
                    with m.at(x1 + 0.42 * (k + 0.5), 0.058, 0.008 + 0.168 * row, turn=180):
                        cushion(m, square(0.405, 0.162), 0.05, mixed(back, light, 0.12 * ((k + row) % 2)), 0.9)
            ends = [x1 + w * t for t in (0, 0.02, 0.98, 1)]
            m.tube([(x, 0.02, 0.345) for x in ends], 0.05, color, sides=16)
        for k, kind in enumerate(kinds):
            at_bend = bent and k == 0  # there, its side goes along the middle between both parts
            inner, outer = (0.0, arm * 0.42) if at_bend else (x1 + 0.42 * k, x1 + 0.42 * (k + 1))
            cut = [arm * (math.tan(math.radians(bent / 2)) * (BACK - y) + 0.001) if at_bend else inner for y in (-0.235, 0.115)]
            corners = [(cut[0], -0.235), (outer, -0.235), (outer, 0.115), (cut[1], 0.115)]
            with m.at(z=f.SEAT - 0.065):
                seat_cushion(m, corners[:: 1 if outer > inner else -1], color)
            with m.at(x1 + 0.42 * (k + 0.5)):
                with m.at(arm * 0.025 if at_bend else 0, 0.025, f.SEAT - 0.01, tilt=-11, turn=(-1) ** k * 1.5):
                    cushion(m, square(0.35 if at_bend else 0.4, 0.25, 0.065), 0.12, light if k else color, 0.86)
                    for x in (-0.075, 0.075):
                        with m.at(x, -0.003, 0.14):
                            m.ball(0.014, dark, scale=(1, 0.5, 1), sides=8)
                m.spot(kind, 0, -0.07, f.SEAT)
        with m.at(end + arm * 0.035, -0.05, 0.05):
            m.box(0.08, 0.37, 0.17, dark, bevel=0.015)
        rings = [
            [(end + arm * 0.04 + 0.062 * k * math.cos(a), y, 0.235 + 0.062 * k * math.sin(a)) for a in turns(18)]
            for y, k in ((-0.255, 0.72), (-0.244, 0.95), (-0.22, 1), (0.12, 1.03), (0.16, 0.8))
        ]
        m.loft(rings[::-1], color, smooth=True)
        with m.at(end + arm * 0.04, -0.254, 0.235, tilt=90):
            m.lathe([(0.04, 0), (0.033, 0.006), (0, 0.007)], dark, sides=14)


def wall_clock(m, rim):
    """On a wall facing -Y, over a small plate. Its hands are in src/render/roomParts.ts, as they show the time."""
    with m.at(tilt=90):
        m.lathe(
            [(0.135, 0), (0.135, 0.02), (0.125, 0.032), (0.108, 0.03), (0.1, 0.02), (0, 0.02)],
            lambda face: rim if math.hypot(*face.calc_center_median()[:2]) > 0.1 else "#fbfdfb",
            sides=32,
        )
    with m.at(0, -0.0215):
        clock_face(m, 0.09)
    with m.at(0, 0, -0.215):
        m.box(0.15, 0.014, 0.05, "#b08d4e", bevel=0.004)
        with m.at(0, -0.008, 0.02):
            m.box(0.1, 0.004, 0.01, "#5b4030")


def notice_board(m):
    """Cork in a wide frame, with notes and a chart pinned to it."""
    with m.at(z=-0.43):
        m.box(1.2, 0.04, 0.86, "#8a5e3a", bevel=0.012)
        with m.at(0, -0.02, 0.035):
            m.box(1.13, 0.03, 0.79, "#b9824e", bevel=0.01)
        with m.at(0, -0.026, 0.065):
            m.box(1.07, 0.024, 0.73, "#d3aa6c")
    with m.at(0, -0.042):
        notes = (
            (-0.4, 0.17, 0.17, 0.24, -6),
            (-0.36, -0.18, 0.2, 0.24, 5),
            (-0.29, -0.22, 0.17, 0.22, -9),
            (-0.13, 0.22, 0.17, 0.15, 12),
            (-0.1, 0.02, 0.19, 0.15, -10),
            (0.12, 0.24, 0.14, 0.17, 7),
        )
        for i, (x, z, w, h, lean) in enumerate(notes):
            with m.at(x, -0.003 * i, z - h / 2, lean=lean):
                m.box(w, 0.006, h, ("#ffffff", f.PAPER, "#eef3f6")[i % 3])
                for k in range(4):
                    with m.at(-0.01 * (k % 2), -0.005, h * (0.16 + k * 0.17)):
                        m.box(w * (0.72 - 0.12 * (k % 2)), 0.003, 0.012, "#8b95a0")
                with m.at(0, -0.012, h - 0.02):
                    m.ball(0.016, (RED, "#3f8fd0", "#e8b830")[i % 3], sides=8)
        with m.at(0.25, -0.02, -0.3, lean=-5):
            m.box(0.5, 0.008, 0.42, "#ffffff")
            with m.at(0, -0.006):
                for k in range(1, 6):
                    with m.at(0, 0, 0.04 + k * 0.055):
                        m.box(0.42, 0.003, 0.006, "#c9d6dc")
                    with m.at(-0.21 + k * 0.07, 0, 0.05):
                        m.box(0.006, 0.003, 0.32, "#c9d6dc")
                climb = [(-0.19, 0.08), (-0.12, 0.15), (-0.07, 0.11), (0.0, 0.2), (0.04, 0.17), (0.11, 0.28), (0.14, 0.25), (0.2, 0.36)]
                m.tube([(x, -0.008, z) for x, z in climb], 0.016, "#e8342e", sides=6)
                with m.at(0.2, -0.014, 0.37, lean=35):
                    m.slab([(-0.045, -0.02), (0.045, -0.02), (0, 0.05)], 0.012, "#e8342e")
            for x in (-0.22, 0.22):
                with m.at(x, -0.014, 0.39):
                    m.ball(0.02, RED, sides=8)


def guest_chair(m):
    """Of dark wood with teal cushions, facing -Y."""
    for x in (-0.12, 0.12):
        with m.at(x, -0.11):
            m.box(0.032, 0.032, f.SEAT - 0.02, "#7a5a42", bevel=0.005)
        m.tube([(x, 0.16, 0), (x, 0.155, f.SEAT), (x, 0.222, f.SEAT + 0.3)], 0.018, "#7a5a42", sides=6)
        with m.at(x, 0, 0.05):
            m.box(0.022, 0.22, 0.02, "#7a5a42")
    with m.at(z=f.SEAT - 0.045):
        m.box(0.29, 0.28, 0.05, TEAL_CHAIR, bevel=0.018)
    with m.at(0, 0.105, f.SEAT + 0.07, tilt=-12):
        cushion(m, [(-0.14, 0), (0.14, 0), (0.15, 0.18), (0.1, 0.22), (-0.1, 0.22), (-0.15, 0.18)], 0.05, TEAL_CHAIR)
    m.spot("sit", y=-0.03, z=f.SEAT)


def planter(m, length):
    """A box of earth along X with bushes and ferns, behind a low rail at its front."""
    m.box(length, 0.17, 0.15, "#816246", bevel=0.012)
    with m.at(z=0.15):
        m.box(length - 0.05, 0.12, 0.012, "#4a3226")
    for k, (w, h, tones) in enumerate(((0.3, 0.24, plants.PALE_LEAVES), (0.26, 0.3, plants.DARK_LEAVES), (0.3, 0.22, plants.PALE_LEAVES))):
        with m.at((k - 1) * length * 0.33, 0.0, 0.2 + h * 0.3):
            plants.bush(m, w * 1.15, 0.24, h * 1.05, tones, seed=k + 20)
    for x, size in ((-length * 0.17, 0.24), (length * 0.18, 0.22)):
        with m.at(x, -0.02, 0.17):
            plants.fern(m, size * 1.1, seed=round(x * 50))
    for x in (-length / 2, 0, length / 2):
        with m.at(x, -0.11):
            m.box(0.04, 0.04, 0.34, BROWN, bevel=0.008)
    for z in (0.2, 0.32):
        with m.at(0, -0.11, z):
            m.box(length + 0.06, 0.028, 0.032, "#b98a63", bevel=0.008)


def ways(m):
    middle = sum(DOOR) / 2
    m.aisle(
        (-W / 2 - 1.0, middle, LANDING),
        (-W / 2 - 0.2, middle, LANDING),
        (-2.5, middle, LANDING),
        (-1.86, middle, 0),
        (-1.25, 0.68),
        (-0.98, 0.3),
        (-0.62, 0.02),  # from here on in a ring between the reception and the desks
        (-0.62, -0.36),
        (-0.34, -0.36),
        (0.38, -0.36),
        (0.8, -0.36),
        (1.3, -0.36),
        (1.3, 0.02),
        (0.46, 0.02),
        (-0.25, 0.02),
        (-0.62, 0.02),
    )
    m.side_way("left", (0.38, -0.36), (0.38, -1.44))
    m.side_way("right", (1.3, -0.36), (1.94, -0.36), (1.94, -1.44))
    m.side_way("far", (1.3, -0.36), (1.94, -0.36), (2.3, -0.36))
    m.side_way(
        "lounge", (-0.98, 0.3), (-1.25, -0.08), (-1.65, -0.28), (-1.55, -0.95), (-1.85, -1.07), (-2.1, -1.14), (-2.3, -1.2), (-2.72, -1.2)
    )
    m.side_way("chair", (1.3, 0.02), (1.4, -0.21), (1.88, -0.24))
    m.side_way("box", (1.3, 0.02), (1.25, 0.6), (1.4, 1.02), (1.7, 1.04), (BOOTH, 1.12))


def build(m):
    f.floor(m, (FLOOR,), tile=W)
    f.walls(
        m,
        TEAL,
        TRIM,
        side=BLUE,
        windows=(f.Window("back", 0, 0.66, 2.56, 1.08, bars=(0, 0), view=False),),
        gap=(*DOOR, LANDING, LANDING + 1.12),
    )
    ways(m)

    # The floor: dark around the reception, in a ring that ends in dashes, and pale between the desks.
    m.sheet(  # a little worn
        [[(-W / 2 + W * i / 40, -D / 2 + D * k / 28, 0.001) for i in range(41)] for k in range(29)],
        lambda at: mixed("#455a62", "#586e77", 1.6 * r.patchy(at.x, at.y, 0.7) - 0.3),
        blend=True,
    )
    # Where it shines, in bands from the back left to the front right.
    for x, wide in ((-4.35, 0.34), (-3.85, 0.13), (-2.75, 0.4), (-2.2, 0.15), (0.35, 0.26), (3.3, 0.3)):

        def shiny(at):
            return mixed(mixed("#455a62", "#586e77", 1.6 * r.patchy(at.x, at.y, 0.7) - 0.3), "#ffffff", 0.085)

        rows = [
            [(max(-W / 2, min(W / 2, x + u * wide - SLANT * y)), y, 0.0025) for u in (0, 0.5, 1)]
            for y in (-D / 2 + D * k / 28 for k in range(29))
        ]
        m.sheet([row for row in rows if row[0][0] < row[2][0]], shiny, blend=True)
    with m.at(z=0.003):
        m.sheet([arc(0, 1.3, 1.98, 1.36, 180, 360, 48), arc(0, 1.3, 0.4, 0.2, 180, 360, 48)], FLOOR_DARK)
        oval(m, 0, 0.62, 1.1, 0.42, "#67828c", FLOOR_DARK, 0.002)  # under the lamp
        with m.at(z=0.004):
            for start, end, count in ((212, 296, 40), *((299.5 + 6.6 * k, 303.2 + 6.6 * k, 2) for k in range(6))):
                m.sheet([arc(0, 1.3, 1.9, 1.28, start, end, count), arc(0, 1.3, 1.78, 1.17, start, end, count)], RING)

        def worn(at):
            return mixed("#98abb6", "#acbec8", 1.6 * r.patchy(at.x, at.y, 0.5, 3) - 0.3)

        def back_of(x):
            """How far back the pale floor goes there: along the ring, and to the chairs of the guests."""
            if x < -0.5:
                return -0.2 - 0.8 * (-0.5 - x) / 0.52
            if x > 1.86:
                return -0.2 - 0.8 * max(0, x - 2.5) / 0.7
            return min(0.33, max(-0.2 + 0.14 * (x + 0.5), 1.3 - 1.43 * math.sqrt(1 - (x / 2.05) ** 2) if x > 0 else -1))

        xs = [-1.02 + 4.22 * i / 64 for i in range(65)]
        m.sheet([[(x, -2.2 + (back_of(x) + 2.2) * k / 18, 0) for x in xs] for k in range(19)], worn, blend=True)
        for x, wide in ((-0.95, 0.42), (-0.3, 0.17), (1.0, 0.48), (1.62, 0.2)):  # where it shines
            columns = []
            for u in (0, 0.34, 0.67, 1):
                ys = [-2.19 + 0.02 * k for k in range(130)]
                inside = [
                    y for y in ys if -1.02 < x + u * wide - SLANT * (y + 0.9) < W / 2 and y < back_of(x + u * wide - SLANT * (y + 0.9))
                ]
                low, high = min(inside), max(inside)
                columns.append([(x + u * wide - SLANT * (y + 0.9), y) for y in (low + (high - low) * k / 22 for k in range(23))])
            m.sheet(
                [[(*column[k], 0.0025) for column in columns] for k in range(23)], lambda at: mixed(worn(at), "#e2f0f8", 0.36), blend=True
            )
        for x, y, turn, seed in CHAIRS:  # and what the wheels of the chairs have left
            luck = Random(seed + 5)
            with m.at(x, y, 0.005, turn=turn):
                for k in range(4):
                    a, far = luck.uniform(20, 80) + 30 * k, luck.uniform(0.2, 0.42)
                    way = [arc(0, 0.06, far + side * 0.006, far + side * 0.006, a, a + luck.uniform(28, 55), 7)[::-1] for side in (1, -1)]
                    m.sheet(way[::-1], "#99aab4")
        for line in ([x for x in xs if x < 1.54], [x for x in xs if x > 2.18]):  # its bright edge
            m.tube([(x, back_of(x), 0) for x in line], 0.009, "#c4d2da", sides=4)
        band = [(-1.7, 0.36), (-1.86, 0.16), (-2.06, -0.06), (-2.3, -0.3)]  # from the stair to the lounge
        with m.at(z=0.004):
            m.sheet([[(x + 0.04, y - 0.045, 0) for x, y in band[::-1]], [(x - 0.04, y + 0.045, 0) for x, y in band[::-1]]], RING)

    # Wooden panels at the foot of the walls, pale ones above them, and steel posts beside the window.
    with m.at(y=D / 2):
        wood_panels(m, -W / 2, -1.4)
        wood_panels(m, 1.4, W / 2)
        for x1, x2 in ((-3.1, -2.3), (-2.2, -1.5), (1.5, 2.2), (2.3, 3.1)):
            with m.at((x1 + x2) / 2, -0.012, 0.58):
                m.box(x2 - x1, 0.024, 1.2, TEAL_LIGHT, bevel=0.01)
                with m.at(0, -0.012, 0.06):
                    m.box(x2 - x1 - 0.12, 0.012, 1.08, "#a4f4f3", bevel=0.005)
    with m.at(-W / 2, turn=90):
        wood_panels(m, -D / 2, DOOR[0] - 0.1)
        wood_panels(m, DOOR[1] + 0.1, D / 2)
        wall_frames(m, -D / 2, DOOR[0] - 0.1, 2, 0.6, 1.62, BLUE_LIGHT)
    with m.at(W / 2, turn=-90):
        wood_panels(m, -D / 2, D / 2)
        wall_frames(m, -D / 2, D / 2, 3, 0.6, 1.62, BLUE_LIGHT)
    for s in (-1, 1):
        with m.at(s * 1.38, D / 2 - 0.06):
            m.box(0.16, 0.14, H, SLATE)
        with m.at(s * 1.38, D / 2 - 0.2, 1.62, tilt=28):  # a spotlight on each of them
            m.box(0.13, 0.16, 0.2, "#5d6b75", bevel=0.015)
            with m.at(0, -0.085, 0.04):
                m.box(0.09, 0.012, 0.12, "#cfe6ea", bevel=0.004)
            with m.at(0, -0.02, -0.03):
                m.box(0.05, 0.06, 0.04, "#f0c93a")
        with m.at(s * (W / 2 - 0.05), -D / 2 + 0.03):  # where the panels end
            m.box(0.09, 0.09, 0.5, "#8a6f50", bevel=0.01)
        with m.at(s * (W / 2 - 0.02), 0, 1.72):  # wood under the ceiling
            m.box(0.05, D, 0.05, "#8a6a4a", bevel=0.01)
            with m.at(-s * 0.01, 0, 0.05):
                m.box(0.09, D, 0.07, "#a98458", bevel=0.015)

    f.edging(m, "#d3dfdf", "#728c94", SLATE)
    for s in (-1, 1):  # the ends of two more receivers before it, as in the original
        with m.at(s * 3.07, -2.47, -0.03, turn=-s * 18, tilt=34):
            receiver_end(m, 0.28)
    for s in (-1, 1):
        with m.at(s * 2.82, 1.86, turn=-s * 30):
            handset(m)
    with m.at(0, D / 2 - 0.03, 1.14):
        sign(m)
    with m.at(0, D / 2, 0.66):  # the sky, frost at the top of the window, and its shine
        sky = [[(-1.28 + 0.32 * i, 0.0935, 0.18 * k) for i in range(9)] for k in range(7)]
        m.sheet(sky, lambda at: mixed("#c8eefa", "#78d0f0", at.z / 1.0), blend=True, material="glow")
        luck = Random(8)
        edge = [(-1.27 + 2.54 * k / 60, 0.9 + luck.uniform(-0.03, 0.03) - (0.05 if k % 7 == 3 else 0)) for k in range(61)]
        m.sheet([[(x, 0.06, z) for x, z in edge], [(x, 0.06, 1.1) for x, _ in edge]], "#c4ecfa", material="glow")
        for x, wide, tall in ((-0.52, 1.3, 0.62), (0.78, 1.4, 0.76)):  # mountains, each with a cap of snow and a side in the shade
            peak, left, right = (x, 0.1 + tall), (x - wide / 2, 0.1), (x + wide / 2, 0.1)
            m.sheet(
                [[(left[0], 0.0925, left[1]), (x + 0.08 * wide, 0.0925, 0.1)], [(peak[0], 0.0925, peak[1])] * 2], "#a9cfe9", material="glow"
            )
            m.sheet(
                [[(x + 0.08 * wide, 0.0925, 0.1), (right[0], 0.0925, right[1])], [(peak[0], 0.0925, peak[1])] * 2],
                "#86b3d8",
                material="glow",
            )
            low = 0.1 + tall * 0.68
            cap = [(-0.16, 0), (-0.1, 0.035), (-0.05, -0.03), (0.0, 0.03), (0.05, -0.025), (0.1, 0.03), (0.16, 0)]
            points = [(x + u * wide, low + v) for u, v in cap]
            m.sheet(
                [[(px, 0.0915, pz) for px, pz in points], [(peak[0] + 0.001 * k, 0.0915, peak[1]) for k in range(7)]],
                "#f2fafe",
                material="glow",
            )
        for y, base, high, color, shaded in (
            (0.09, 0.2, 0.045, "#d3e8f4", "#b7d6ea"),
            (0.0885, 0.115, 0.04, "#e9f5fb", "#c3deee"),
        ):  # rolling snow
            tops = [(-1.28 + 0.08 * k, base + high * math.sin(k * 0.42 + base * 30) + 0.4 * high * math.sin(k * 0.93)) for k in range(33)]
            rows = [[(x, y, z * t) for x, z in tops] for t in (0, 0.5, 1)]
            m.sheet(rows, lambda at, color=color, shaded=shaded, base=base: mixed(shaded, color, at.z / base), blend=True, material="glow")
        for x, wide in ((-1.13, 0.09), (-1.0, 0.035)):  # light on the glass, over the sky
            rows = [(0.27 + 0.6 * k / 12, wide * math.sin(math.pi * max(0.002, min(0.998, k / 12))) ** 0.7) for k in range(13)]
            m.sheet(
                [[(x + (z - 0.27) * 0.6 - w / 2, 0.061, z), (x + (z - 0.27) * 0.6 + w / 2, 0.061, z)] for z, w in rows],
                lambda at: mixed(mixed("#c8eefa", "#78d0f0", at.z), "#eefaff", 0.4),
                blend=True,
                material="glow",
            )
    cornice(m)
    with m.at(0, D / 2 - 0.24, H - 0.02, tilt=-20):
        ceiling_lamp(m)
    m.lamp(0, 0.9, 1.7, "#fff8ee", strength=0.7, reach=2)
    wall_unit(m)
    reception(m)
    entrance(m)
    m.spot("messenger", 0.46, 0.4, turn=180)
    m.spot("order", -0.2, 0.4, turn=180)
    m.spot("order", -0.72, 0.48, turn=190)

    with m.at(BOOTH, 1.72):
        with m.at(0, -0.12, 0.007):
            f.flat(m, 0.95, 0.95, "#a9835a")
        phone_box(m)
    # A red light on the wall over it, which shines on that.
    cut, angles = H - 0.1, turns(36)

    def glow(a, k):
        """So far out toward an edge that is an ellipse, but level at its top."""
        x, z = 0.54 * math.cos(a), 0.34 * math.sin(a)
        far = min(1, (cut - 1.66) / z) if z > 0 else 1
        return BOOTH + x * far * k, D / 2 - 0.034, 1.66 + z * far * k

    def reddened(at):
        far = math.hypot((at.x - BOOTH) / 0.54, (at.z - 1.66) / 0.34)
        return mixed("#a4f4f3", "#f5988e", (1 - far * far) * 1.25 * min(1, (cut - at.z) / 0.06))

    m.sheet([[glow(a, k) for a in (*angles, angles[0])] for k in (1, 0.85, 0.7, 0.5, 0.3, 0.02)], reddened, blend=True)
    m.lamp(BOOTH, 1.75, 1.75, "#ff6050", strength=1.8, reach=0.95)
    with m.at(BOOTH, D / 2 - 0.05, 1.6):  # in a frame
        m.box(0.6, 0.03, 0.24, "#ff6a5c", material="glow")
        for z in (-0.02, 0.24):
            with m.at(0, -0.006, z):
                m.box(0.64, 0.044, 0.02, "#c9423a", bevel=0.005)
        for x in (-0.31, 0.31):
            with m.at(x, -0.006):
                m.box(0.02, 0.044, 0.24, "#c9423a")
        for k in range(4):
            with m.at(0, -0.02, 0.035 + k * 0.052):
                m.box(0.52, 0.01, 0.022, "#ffd9d2", material="glow")
    m.spot("call", BOOTH, 1.2, turn=180)
    m.way_to("commandRoom", BOOTH, 1.4, 1.0)

    # A map on a screen, and a picture of somebody on the telephone.
    with m.at(-1.8, D / 2 - 0.26, 1.5, turn=16):
        map_screen(m)
    with m.at(-1.93, D / 2 - 0.02, 0.81, scale=0.89):
        portrait(m)

    # The boss's desk on the right, chairs for whoever wants to see it, and the board.
    with m.at(1.84, 0.36, 0.008):
        carpet(m, 0.66, 1.24, "y")
    with m.at(2.35, 0.4, turn=-90):
        desk(m, 1.15, 0.44, ends=("#2f7a7c", "#3f9294"))
        with m.at(0, -0.2):  # its teal front, in panels
            m.box(1.1, 0.03, f.TABLE - 0.04, "#2f7a7c")
            for k in (-1, 0, 1):
                with m.at(k * 0.355, -0.018, 0.05):
                    m.box(0.31, 0.012, 0.17, "#3f9294", bevel=0.005)
            with m.at(0, -0.02):
                m.box(1.12, 0.03, 0.035, BROWN)
    with m.at(2.81, 0.4, turn=-90):
        with m.at(y=0.0, z=-0.016, scale=1.13):
            g.armchair(m, ARMCHAIR, None, taller=0.1)
        workplace(m, "boss")
        with m.at(0.4, -0.44, f.TABLE, turn=60):
            r.mug(m, "#ffffff", 0.076)
            with m.at(turn=-60 + 78), m.at(0, -0.0765, 0.068):  # with a star on it
                star = [
                    (
                        (0.036 if k % 2 == 0 else 0.0155) * math.sin(math.pi * k / 5),
                        (0.036 if k % 2 == 0 else 0.0155) * math.cos(math.pi * k / 5),
                    )
                    for k in range(10)
                ]
                m.slab(star[::-1], 0.004, RED)
    for y, turn in ((0.64, 90), (0.1, 68)):
        with m.at(1.75, y, turn=turn):
            guest_chair(m)
    with m.at(W / 2 - 0.028, 0.55, 1.2, turn=-90):
        notice_board(m)
    for k, rim in enumerate(("#d8b04a", "#5fa6cf", "#cf6866")):  # what time it is elsewhere
        with m.at(W / 2, -1.02 - 0.36 * k, 1.24, turn=-90):
            wall_clock(m, rim)
    with m.at(2.88, 1.16):  # a tall one, cut to a point
        plants.potted_bush(m, 0.17, 0.26, seed=17, leaf=0.045)
        with m.at(z=0.6):
            plants.tall_bush(m, seed=40, leaf=0.045)

    # Two bays of desks, open to the reception.
    for x, y, turn, k in CHAIRS:
        with m.at(x, y, turn=turn):
            with m.at(turn=TURNED[k]):
                swivel_chair(m)
            workplace(m, "desk", seed=k)
    for k, (x, y, w, turn) in enumerate(((-0.77, -1.1, 1.0, 90), (1.22, -1.1, 1.0, -90), (2.72, -1.1, 1.0, -90), (1.025, -1.81, 3.99, 0))):
        with m.at(x, y, turn=turn):
            desk(m, w, seed=k + 1, rings=5 if w > 2 else 2)
    for x, y, z, seed in (
        (-0.72, -1.42, f.TABLE, 1),
        (2.1, -1.84, f.TABLE, 5),
        (0.5, -1.72, 0.012, 2),
        (0.98, -1.8, f.TABLE, 4),
        (1.12, -1.86, f.TABLE + 0.01, 7),
        (2.66, -1.52, f.TABLE, 6),
    ):
        with m.at(x, y, z + 0.002):
            d.papers(m, seed, is_written=True)
    # Something else on each desk.
    for x, y, turn, what in (
        (1.24, -1.42, 20, folder),
        (1.37, -0.68, 0, pencils),
        (-0.4, -1.84, -25, folder),
        (-0.62, -1.82, 60, stapler),
        (-0.88, -1.2, 0, pencils),
        (1.85, -1.92, 80, stapler),
        (2.6, -1.3, 15, stapler),
        (1.38, -1.93, 0, pencils),
    ):
        with m.at(x, y, f.TABLE + 0.002, turn=turn):
            what(m)
    for x, y, turn, seed in ((-0.57, -1.36, 90, 0), (1.02, -1.5, -90, 1), (0.46, -1.61, 180, 1)):
        with m.at(x, y, f.TABLE + 0.001, turn=turn):
            hanging_sheet(m, seed)
    # Mugs, most of them crowded together.
    for k, (x, y) in enumerate(
        ((0.9, -1.77), (1.0, -1.745), (0.945, -1.86), (1.055, -1.84), (1.12, -1.755), (2.45, -1.83), (-0.89, -0.66), (2.86, -1.42))
    ):
        with m.at(x, y, f.TABLE + 0.016, turn=(k * 67) % 120 - 60):
            r.mug(m, "#ffffff", 0.047)
    with m.at(2.8, -1.62, f.TABLE, turn=-14):
        alarm_clock(m)
    with m.at(2.6, -1.68, f.TABLE):
        for k in range(5):
            with m.at(z=k * 0.016, turn=(k * 41) % 24 - 12):
                m.box(0.15, 0.19, 0.015, ("#ffffff", f.PAPER)[k % 2])
    with m.at(3.03, -0.75, turn=-90):
        planter(m, 0.86)
    with m.at(3.06, -1.38):
        d.waste_basket(m, 0.09, "#46606b", seed=4)
    with m.at(-1.14, -1.72):
        paper_stack(m)
    for x, y, turn in ((-0.96, -2.0, 20), (-1.38, -2.05, 70), (0.32, -1.55, 40)):
        with m.at(x, y, 0.014, turn=turn):
            m.box(0.14, 0.18, 0.004, "#e4e2d8")
    with m.at(0.76, -1.82, f.TABLE):  # a jar and pencils
        m.lathe([(0.06, 0), (0.075, 0.03), (0.075, 0.08), (0.055, 0.1), (0.06, 0.115), (0, 0.11)], "#bfe6ee", sides=14)
    # A pane of glass and plants before them.
    with m.at(1.02, -2.03):
        m.box(4.0, 0.02, 0.4, "#7fd3e0", material="glass")
        for x, wide in ((-1.42, 0.12), (-1.25, 0.05), (1.18, 0.12), (1.35, 0.05)):  # light on it
            m.sheet(
                [[(x + side * wide / 2 + z * 0.55, -0.0115, z) for side in (-1, 1)] for z in (0.012, 0.396)], "#e6fbff", material="glass"
            )
        m.box(4.0, 0.024, 0.006, "#d9f2f5")
        with m.at(z=0.4):
            m.box(4.0, 0.035, 0.028, "#f2fbfc", bevel=0.008)
        for x in (-1.98, 0.62, 1.98):
            with m.at(x):
                m.box(0.05, 0.05, 0.45, "#a9764c", bevel=0.008)
                with m.at(0.012 if x < 0 else -0.012, 0, 0.3):  # a clip
                    m.box(0.085, 0.036, 0.034, STEEL, bevel=0.005)
        with m.at(0, -0.09):
            m.box(4.1, 0.16, 0.07, "#4a3226", bevel=0.01)
    beds = ((-0.78, 0.44, 0.2, 1), (-0.3, 0.56, 0.3, 0), (0.22, 0.42, 0.2, 1), (0.62, 0.5, 0.27, 0), (1.12, 0.6, 0.2, 1))
    beds += ((1.58, 0.44, 0.29, 0), (2.02, 0.5, 0.2, 1), (2.48, 0.6, 0.31, 0), (2.92, 0.36, 0.2, 1))
    for k, (x, w, h, is_dark) in enumerate(beds):
        with m.at(x, -2.112, 0.05 + h * 0.3):
            plants.bush(m, w * 1.12, 0.19, h * 1.15, plants.DARK_LEAVES if is_dark else plants.PALE_LEAVES, seed=k)
    for x, size in ((-0.56, 0.24), (0.4, 0.21), (0.88, 0.25), (1.82, 0.24), (2.24, 0.2), (2.78, 0.23)):
        with m.at(x, -2.11, 0.13):
            plants.fern(m, size * 1.15, (185, 212, 238, 262, 285, 310, 334, 356), seed=round(x * 10))

    # The lounge on the left: a coffee machine, a sofa, and water with a fish in it.
    with m.at(-2.97, -0.12, turn=90):
        coffee_machine(m)
        m.lamp(0, -0.62, 0.7, "#ffc27a", strength=1.4, reach=1.35)
    m.spot("vend", -2.42, -0.12, turn=-90)
    with m.at(-2.72, 0.5):
        plants.potted_bush(m, 0.2, 0.22, seed=20, leaf=0.045)
    with m.at(-2.13, 1.7):
        plants.potted_bush(m, 0.14, 0.2, seed=14, leaf=0.045)
    with m.at(-2.35, -0.78, 0.008):
        carpet(m, 1.4, 1.0)
    with m.at(-2.3, -0.74):
        f.table(m, 0.8, 0.42, DESK_TOP, leg="#69432f", h=0.2)
        with m.at(z=0.2008):
            tabletop(m, 0.784, 0.404, DESK_TOP, seed=9, rings=1)
        for x, y in ((-0.26, -0.08), (0.24, 0.1)):
            with m.at(x, y, 0.2):
                m.cyl(0.07, 0.008, "#ffffff", sides=10)
                r.mug(m, "#ffffff", 0.045)
        with m.at(z=0.07):
            m.box(0.7, 0.32, 0.02, BROWN)
            with m.at(-0.15, 0, 0.02):
                d.book_pile(m, ("#3f8fd0", "#e8b830", RED), 2)
        with m.at(0, 0.02, 0.2, turn=24):  # the telephone book
            m.box(0.26, 0.2, 0.012, "#e8c83a", bevel=0.004)
            with m.at(z=0.012):
                m.box(0.24, 0.185, 0.045, "#f8f4e4")
            with m.at(z=0.057):
                m.box(0.26, 0.2, 0.014, "#3f444c", bevel=0.004)
            with m.at(-0.03, 0, 0.076, tilt=-90):
                receiver(m, 0.12, "#e6eadc", 0.3)
    with m.at(-2.3, -1.66, turn=180):
        settee(m, ("drink", "read", "drink"), "#c87353", "#8f4a30", bent=20)
    with m.at(-1.16, -0.95):
        cooler(m)
    with m.at(-1.72, 0.34):
        d.chat(m)
    with m.at(-W / 2 + 0.028, -1.2, 1.15, turn=90):
        call_poster(m)
