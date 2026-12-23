"""On top of the lighthouse, in the open air: the great light in its cage, a telescope and a launch pad for jet packs."""

import math

import decor as d
import furniture as f

DECK, CURB, CURB_LIGHT = "#c9bf9a", "#6f6a45", "#8d875c"
STEEL, SLATE = "#7c7a82", "#4c4a56"
LENS, LENS_DARK = "#fff6c4", "#e3d793"
WIDE, DEEP, CUT = 3.15, 2.15, 1.15
LIGHT_Y = 0.3


def corners(grow=0.0):
    """The eight corners of the deck, counter-clockwise from the front left."""
    w, dp, c = WIDE + grow, DEEP + grow, CUT
    return [(-w + c, -dp), (w - c, -dp), (w, -dp + c), (w, dp - c), (w - c, dp), (-w + c, dp), (-w, dp - c), (-w, -dp + c)]


def octagon(r):
    return [(r * math.cos(a), r * math.sin(a)) for a in (math.radians(22.5 + 45 * k) for k in range(8))]


def railing(m):
    """Red posts with golden balls at the corners, and bars between them, except where the launch pad is."""
    points = corners(-0.06)
    for i, (x1, y1) in enumerate(points):
        with m.at(x1, y1):
            m.cyl(0.035, 0.4, "#c0392f", sides=7)
            with m.at(z=0.43):
                m.ball(0.06, f.GOLD, sides=8)
        if i == 2:
            continue
        x2, y2 = points[(i + 1) % 8]
        for z in (0.12, 0.34):
            m.tube([(x1, y1, z), (x2, y2, z)], 0.016, STEEL, sides=5)
        count = round(math.hypot(x2 - x1, y2 - y1) / 0.24)
        for k in range(1, count):
            with m.at(x1 + (x2 - x1) * k / count, y1 + (y2 - y1) * k / count):
                m.box(0.022, 0.022, 0.34, STEEL)


def light(m):
    """The lens in a room of glass. Its roof is open in the middle, so that the light can be seen from above."""
    base, top, high = octagon(1.36), octagon(1.06), 1.3
    m.loft([[(x * grow, y * grow, z) for x, y in base] for z, grow in ((0, 1.05), (0.12, 1.05), (0.12, 0.96), (0.02, 0.96))], CURB_LIGHT)
    with m.at(z=0.02):
        m.cyl(1.1, 0.02, "#efeadb", sides=20)
    for (x1, y1), (x2, y2) in zip(base, top, strict=True):
        m.tube([(x1, y1, 0.1), (x2, y2, high)], 0.05, CURB, sides=5)
    for k in range(8):
        after = (k + 1) % 8
        a, b = (tuple(base[j][axis] * 0.55 + top[j][axis] * 0.45 for axis in (0, 1)) for j in (k, after))
        m.tube([(*a, 0.64), (*b, 0.64)], 0.04, CURB, sides=5)
        m.sheet([[(*base[k], 0.12), (*base[after], 0.12)], [(*top[k], high), (*top[after], high)]], "#fffbd0", material="glass")
    ring = [math.tau * k / 24 for k in range(25)]

    def roof(levels):
        return [[(r * math.cos(a), r * math.sin(a), z) for a in ring] for r, z in levels]

    m.sheet(roof([(0.86, high), (1.2, high - 0.03), (1.22, high + 0.05), (1.06, high + 0.13)]), "#8a7c86")
    m.sheet(
        roof([(1.06, high + 0.13), (0.98, high + 0.2), (0.9, high + 0.22), (0.82, high + 0.3), (0.76, high + 0.3), (0.76, high)]), SLATE
    )
    # Snow on it in two thick patches, hanging over the edge.
    for start, end in ((95, 235), (262, 415)):
        around = [math.radians(start + (end - start) * k / 13) for k in range(14)]
        rows = []
        for r, z, wave in (
            (1.29, high - 0.1, 0.09),
            (1.31, high + 0.1, 0.03),
            (1.1, high + 0.28, 0.03),
            (0.84, high + 0.4, 0.02),
            (0.76, high + 0.3, 0),
        ):
            row = []
            for k, a in enumerate(around):
                thin = 0.0 if 0 < k < 13 else 1.0
                swell = wave * math.sin(k * 2.1)
                at = r + (1.02 - r) * thin * 0.55
                row.append((at * math.cos(a), at * math.sin(a), z + swell + (high + 0.12 - z) * thin * 0.7))
            rows.append(row)
        m.sheet(rows, lambda face: "#dfe8f6" if face.normal.z < 0.25 else "#ffffff", smooth=True)
    # The lens: a drum with many rings of glass above and below.
    with m.at(z=0.04, scale=1.6):
        m.lathe([(0.42, 0), (0.42, 0.14), (0.34, 0.16), (0.34, 0.24), (0, 0.24)], LENS_DARK, sides=16)
        for k in range(14):
            a = math.tau * k / 14
            with m.at(0.42 * math.cos(a), 0.42 * math.sin(a), 0.04, turn=math.degrees(a) + 90):
                m.box(0.06, 0.012, 0.08, "#a79a5c")
        steps = []
        for k in range(12):
            z = 0.24 + k * 0.068
            r = 0.36 + 0.04 * min(k, 2) - 0.026 * max(0, k - 5)
            steps += [(r, z), (r, z + 0.048), (r - 0.035, z + 0.052), (r - 0.035, z + 0.066)]
        m.lathe(
            [*steps, (0, 1.06)], lambda face: "#fffef2" if abs(face.normal.z) < 0.5 else "#ffee9c", sides=14, material="glow", smooth=False
        )
    for a in (200, 250, 290, 340):
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.tube([(0.66 * x, 0.66 * y, 0.16), (0.84 * x, 0.84 * y, 0.17), (1.0 * x, 1.0 * y, 0.05)], 0.025, "#7fa892", sides=5)
    with m.at(-0.98, -0.3, 0.04, turn=-35):
        m.box(0.26, 0.06, 0.4, "#b9c4a8")
        m.box(0.06, 0.14, 0.24, f.METAL_DARK)


def telescope(m):
    """Large and riveted, on a post, looking up and out over the railing (+Y)."""
    m.cyl(0.035, 0.5, f.METAL_DARK, sides=7)
    with m.at(0, 0, 0.55, tilt=-62), m.at(z=-0.4):
        m.lathe(
            [(0.05, 0), (0.05, 0.22), (0.085, 0.24), (0.085, 0.46), (0.13, 0.5), (0.13, 0.86), (0.1, 0.88), (0, 0.84)], "#6a4d48", sides=12
        )
        for z, r in ((0.24, 0.1), (0.5, 0.145), (0.82, 0.145)):
            with m.at(z=z):
                m.lathe([(r - 0.03, 0), (r, 0), (r, 0.04), (r - 0.03, 0.04)], "#4e3835", sides=12)


def launch_pad(m):
    """A steel plate beyond the railing, with a striped edge and red lamps."""
    m.box(1.15, 1.2, 0.08, STEEL, bevel=0.02)
    m.loft(
        [[(-0.5, y * 0.4, -0.6), (0.1, y * 0.4, -0.6), (0.1, -y * 0.4, -0.6), (-0.5, -y * 0.4, -0.6)] for y in (-0.6,)]
        + [[(-0.57, -0.58, z), (x, -0.58, z), (x, 0.58, z), (-0.57, 0.58, z)] for x, z in ((0.3, -0.3), (0.57, -0.12), (0.57, 0.0))],
        "#6a5560",
    )
    with m.at(z=0.082):
        f.flat(m, 0.95, 0.95, "#f2cf2e")
        for side in range(4):
            with m.at(turn=side * 90):
                for k in range(5):
                    with m.at(-0.38 + k * 0.19, -0.41, 0.002):
                        m.sheet([[(-0.05, -0.06, 0), (0.03, -0.06, 0)], [(-0.01, 0.06, 0), (0.07, 0.06, 0)]], "#3a3a40")
        with m.at(z=0.004):
            f.flat(m, 0.68, 0.68, "#a7abb3")
            for k in range(16):  # a pattern against slipping
                with m.at(-0.24 + (k % 4) * 0.16, -0.24 + (k // 4) * 0.16, 0.002, turn=45 * (-1) ** (k + k // 4)):
                    f.flat(m, 0.07, 0.02, "#6f747e")
    for y in (-0.54, 0.54):
        for k in range(5):
            with m.at(-0.42 + k * 0.21, y, 0.09):
                m.ball(0.035, "#d9382c", sides=7, material="glow")


def build(m):
    # Thick rings around the deck, and the red tower below them.
    for low, high, wide, narrow, color in (
        (-0.16, 0, 0.1, 0.12, "#77757a"),
        (-0.3, -0.16, 0.03, 0.06, "#5c5a60"),
        (-0.44, -0.3, -0.05, -0.02, "#77757a"),
        (-1.3, -0.44, -0.4, -0.16, "#c0392f"),
    ):
        m.loft([[(x, y, z) for x, y in corners(grow)] for z, grow in ((low, wide), (high - 0.001, narrow))], color)
    m.loft([[(x, y, z) for x, y in corners()] for z in (-0.02, 0)], DECK)
    for x1, y1 in corners(-0.1):  # seams between the plates
        a = math.atan2((y1 - LIGHT_Y) / 1.0, x1)
        m.tube([(1.1 * math.cos(a), LIGHT_Y + 1.1 * math.sin(a), 0), (x1, y1, 0)], 0.008, "#a89f7c", sides=3)
    railing(m)
    with m.at(0, LIGHT_Y):
        light(m)

    # The stairs on the left.
    with m.at(-2.5, 0.1):
        f.hatch(m, 0.55, 1.1, ("#b8ad85", "#9c926e", "#7b7256", "#575140", "#38342a"))
        for x in (-0.33, 0.33):
            f.rail(m, [(x, -0.55, 0), (x, 0, 0), (x, 0.58, 0)], STEEL, h=0.36, r=0.018)
        f.rail(m, [(-0.33, 0.58, 0), (0.33, 0.58, 0)], STEEL, h=0.36, r=0.018)
    m.aisle((-2.5, 0.5, -0.6), (-2.5, -0.4), (-1.8, -0.95), (0.0, -1.22), (0.66, -1.08), (1.6, -0.85), (1.75, 0.4), (1.45, 1.35))
    m.way_to("lighthouse", -2.5, 0.2, 0.3)

    # What stands on the deck.
    with m.at(-1.95, 1.62, turn=35):
        telescope(m)
    m.spot("lookout", -1.6, 1.22, turn=215)
    for x, y, turn in ((-2.2, 1.05, 48), (1.2, 1.8, -6)):
        with m.at(x, y, turn=turn):
            m.box(0.6, 0.24, 0.24, "#c99a62")
            for side in (-0.28, 0.28):
                with m.at(side):
                    m.box(0.09, 0.28, 0.27, "#a5743f")
            for z in (0.05, 0.15):
                with m.at(0, -0.125, z):
                    m.box(0.5, 0.01, 0.05, "#a5743f")
    m.spot("sit", 1.2, 1.75, 0.25)
    with m.at(2.85, -0.12):
        launch_pad(m)
    with m.at(2.6, 1.0, turn=-52):
        m.box(0.62, 0.36, 0.04, SLATE)
        with m.at(0, 0.15):
            m.box(0.62, 0.06, 0.62, STEEL, bevel=0.02)
        for s in (-1, 1):
            with m.at(s * 0.3):
                m.box(0.04, 0.34, 0.3, STEEL)
            with m.at(s * 0.11, -0.02, 0.06):
                m.lathe([(0.06, 0), (0.09, 0.05), (0.09, 0.3), (0, 0.3)], "#8fa9bd", sides=10)
                with m.at(z=0.3):
                    m.lathe([(0.09, 0), (0.08, 0.07), (0, 0.13)], f.GOLD, sides=10)
        m.tube([(-0.2, -0.1, 0.12), (-0.24, -0.16, 0.25), (-0.18, -0.1, 0.36)], 0.02, f.WOOD, sides=5)
    m.spot("browse", 2.2, 0.95, turn=90)
    m.spot("browse", 1.95, -0.35, turn=90)
    m.spot("browse", 0.3, -1.58, turn=170)
    with m.at(-2.62, -1.62, 0.22, turn=-45):
        d.life_ring(m)
    for x in (-0.55, 0.75):  # looking out over the railing
        m.spot("lookout", x, -1.85)
    for x, y in ((-1.35, -1.55), (1.1, -1.6)):
        with m.at(x, y):
            d.chat(m)

    # Clouds behind the tower.
    for x, y, z, size in ((-2.5, 3.0, 0.5, 0.5), (2.1, 3.0, 0.8, 0.42), (3.6, 2.7, 0.0, 0.5)):
        for dx, dz, r in ((-0.8, 0, 0.6), (0, 0.15, 1.0), (0.85, -0.05, 0.7)):
            with m.at(x + dx * size, y, z + dz * size):
                m.ball(size * r, "#ffffff", scale=(1.15, 0.7, 0.65), sides=10)
