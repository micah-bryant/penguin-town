"""A beach hut: walls of teal planks, bamboo and mats under straw, and sand that drifts up against them. Boards for sale on the left,
a hatch toward the sea, and a juice bar in the corner on a round deck. On the sand there are hammocks, boards for a surfing lesson, a
limbo bar and a sandcastle."""

import itertools
import math
from random import Random

import backdrop
import beach as b
import decor as d
import furniture as f
import plants
import shapes
from drawn import grain, tabletop
from furniture import SEAT, TABLE, D, H, W
from lib import loop
from mathutils import Matrix, Vector, noise
from rough import mixed, patchy

TEAL, TEAL_DARK, TEAL_LIGHT = "#3f9d90", "#2f7f76", "#58b5a4"
SAND, SAND_DARK, SUNLIT = "#f8e8c0", "#dfc48c", "#fffbe6"
DECK = ("#a5643a", "#91532f", "#b57445")
RED = "#c8362c"
LAMPS = ("#f048a8", "#38d8c0", "#c6e83a", "#a24ce0")

BACK = D / 2
DOOR, WINDOW = (-1.1, -0.3, 0, 1.2), (0.02, 1.36, 0.5, 1.42)
"""Openings in the back wall: from one X to another, and from one height to another."""
SKY = "#bfe6f8"
"""The color of all that is behind a room, SKY in src/render/scene.ts."""
SURF_COLORS = {
    "ocean": ("#1f8fd0", "#ffffff", "#0f5f9c"),
    "lime": ("#8ccb3a", "#fff6c8", "#4f9a2c"),
    "coral": ("#f0607a", "#ffffff", "#c83a5a"),
    "sun": ("#f8d22e", "#d9382c", "#f0962a"),
}


# --- outside ---


def seaside(m):
    """What is seen through the door and the hatch: snow down to the shore, the sea with floes and rocks, and the sky."""
    far = BACK + 2.2
    around = [math.radians(200 - 220 * k / 40) for k in range(41)]
    # Straight for most of its width, so that the horizon is level, and no higher than needed, or it would show in the ridge pole.
    square = lambda t: math.copysign(abs(t) ** 0.72, t)  # noqa: E731
    line = [(0.15 + 3.0 * square(math.cos(a)), BACK + 0.25 + 1.95 * max(-0.1, square(math.sin(a)))) for a in around]
    heights = ((-0.4, "#d9f2fb"), (0.05, "#e4f6fc"), (0.35, "#cdecfa"), (0.75, SKY), (1.6, SKY))
    m.sheet([[(x, y, z) for x, y in line] for z, _ in heights], lambda p: backdrop_color(heights, p.z), blend=True, material="glow")

    def sea(p):
        t = (p.y - BACK) / 2.2 + 0.05 * noise.noise(Vector((p.x * 1.5, p.y * 3, 2)))
        return backdrop_color(((0.1, "#7fe0ea"), (0.25, "#33bfe0"), (0.5, "#1499d2"), (0.8, "#0f84c4"), (1, "#4fb6e2")), t)

    rows = []
    for j in range(25):
        y = BACK + 0.1 + 2.1 * j / 24
        swell = [0.012 * math.sin(y * 21 + 1.6 * math.sin(x * 1.3)) for x in (-3 + 0.2 * i for i in range(32))]
        rows.append([(-3 + 0.2 * i, y, -0.3 + 0.27 * j / 24 + up) for i, up in enumerate(swell)])
    m.sheet(rows, sea, blend=True, material="glow", smooth=True)
    # The shore: deep snow before the door, that ends in a soft edge over the water, and wet sand below the hatch.
    edge = [(-3.0 + 0.2 * k, BACK + 0.95 - 0.55 / (1 + math.exp(-5 * (0.2 * k - 3.0 - 0.1))) + 0.05 * math.sin(k * 1.3)) for k in range(31)]
    shore = [[(x, BACK, -0.002) for x, _ in edge]]
    for share, z in ((0.5, -0.002), (0.85, -0.012), (1, -0.05), (1.03, -0.12), (1.0, -0.35)):
        shore.append([(x, BACK + (y - BACK) * share, z) for x, y in edge])
    m.sheet(shore, lambda p: mixed("#c4dcee", "#ffffff", 1 + p.z * 6), blend=True, material="glow", smooth=True)
    for x, y, r, seed in ((0.0, 1.45, 0.17, 1), (1.62, 1.5, 0.24, 2), (0.98, 1.95, 0.13, 3), (-1.05, 1.55, 0.2, 5)):
        with m.at(x, BACK + y, -0.24 + 0.12 * y):
            floe(m, r, seed)
    for x, y, r in ((-0.55, 2.02, 0.34), (0.35, 2.08, 0.26), (1.0, 2.0, 0.36)):  # mountains far off
        with m.at(x, BACK + y, 0):
            for k, (dx, size) in enumerate(((0, 1), (0.55, 0.65), (-0.6, 0.55))):
                points = [
                    (-r * size, 0),
                    (r * size, 0),
                    (r * size * 0.35, r * size * 0.55),
                    (r * size * 0.04, r * size * 0.95),
                    (-r * size * 0.4, r * size * 0.5),
                ]
                with m.at(dx * r, 0.01 * k):
                    m.slab(points, 0.01, ("#9cc9e6", "#b4d8ee", "#aad2ea")[k], material="glow")
                    with m.at(y=-0.004):
                        m.slab(
                            [points[2], points[3], points[4], (-r * size * 0.12, r * size * 0.62), (r * size * 0.1, r * size * 0.52)],
                            0.004,
                            "#f4fbff",
                            material="glow",
                        )
    for x, z, wide in ((0.55, 0.62, 0.42), (-0.75, 0.55, 0.36)):
        with m.at(x, far - 0.16, z):
            backdrop.cloud(m, wide, ((-0.3, 0, 0.14), (-0.08, 0.05, 0.2), (0.16, 0.03, 0.17), (0.34, -0.01, 0.11)))
    for k in range(2):  # waves that roll in: src/render/surfShop.ts
        with m.piece(f"wave{k + 1}", 0, BACK + 0.62, -0.22), m.at(0, BACK + 0.62, -0.22):
            wave(m, k)


def backdrop_color(stops, t):
    """The color of so high up, or so far out, between the nearest of some `stops`."""
    for (a, one), (b_, other) in itertools.pairwise(stops):
        if t <= b_:
            return mixed(one, other, (t - a) / (b_ - a))
    return stops[-1][1]


def floe(m, r, seed):
    """Ice that floats, with snow on it."""
    luck = Random(seed)
    outline = [
        (r * luck.uniform(0.8, 1.1) * math.cos(a), r * 0.6 * luck.uniform(0.8, 1.1) * math.sin(a))
        for a in (math.tau * k / 9 for k in range(9))
    ]
    rings = [[(x * s, y * s, z * r) for x, y in outline] for s, z in ((1, -0.3), (1.02, 0.12), (0.92, 0.3), (0.5, 0.5))]
    m.loft([*rings, [(r * 0.1, 0, r * 0.62)]], lambda face: "#ffffff" if face.normal.z > 0.5 else "#8fcdec", material="glow")


def wave(m, k):
    """A breaker along X that rolls toward the viewer, with foam on its crest."""
    rows = []
    for y, z in ((0.16, 0.0), (0.06, 0.085), (0.0, 0.115), (-0.045, 0.098), (-0.055, 0.07), (-0.03, 0.045), (-0.045, 0.012), (-0.08, 0.0)):
        row = []
        for i in range(33):
            x = 4.2 * i / 32 - 2
            ends = min(1, min(i, 32 - i) / 7)  # it runs out to either side
            swell = (0.55 + 0.45 * math.sin(x * 1.7 + k * 2.2)) * ends * (2 - ends)
            row.append((x, y * (0.6 + 0.4 * swell) + 0.03 * math.sin(x * 2.3 + k), z * swell))
        rows.append(row)
    tones = ("#1b8fc8", "#2ba5d6", "#ffffff", "#ffffff", "#e4f8fb", "#57cde2", "#8fe4ec", "#e8fafc")
    for (one, other), color in zip(itertools.pairwise(rows), tones):
        m.sheet([other, one], color, material="glow", smooth=True)


# --- the hut ---


def dune(x, y):
    """How high the sand lies: drifted up against the walls, and in ripples between the ways."""
    beside = min(W / 2 - abs(x), BACK - y + (2 if DOOR[0] - 0.1 < x < DOOR[1] + 0.1 else 0))
    if math.hypot((x - DECK_AT[0]) / DECK_SIZE[0], (y - DECK_AT[1]) / DECK_SIZE[1]) < 1:
        return 0
    drift = 0.085 * math.exp(-((max(0, beside) / 0.13) ** 1.4)) * (0.7 + 0.6 * patchy(x, y, 0.5, 4))
    ripples = 0.006 * math.sin(26 * (y + 0.12 * math.sin(2.1 * x) + 0.1 * noise.noise(Vector((x * 1.4, y * 1.4, 1)))))
    return drift + ripples * max(0, noise.noise(Vector((x * 0.8, y * 0.8, 7))) + 0.35)


def sunlight(x, y):
    """How much of the sun falls on a place through the hatch, 0 to 1, with the shade of its middle post."""
    far = (BACK - y) / 1.0
    left, right = WINDOW[0] - 0.42 * far + 0.06, WINDOW[1] - 0.42 * far - 0.06
    if not 0.3 < far < 1.6:
        return 0
    edges = min((x - left) / 0.09, (right - x) / 0.09, (far - 0.36) / 0.12, (1.45 - far) / 0.14)
    return max(0, min(1, edges)) * min(1, 0.35 + abs(x - (left + right) / 2) / 0.1)


def footprints():
    """Where feet have pressed the sand down, along some of the ways."""
    trails = ([(-0.7, 1.9), (-0.72, 1.3), (-0.45, 0.8), (0.3, 0.75), (1.1, 0.5)], [(-0.7, 1.4), (-1.4, 0.7), (-1.5, -0.4), (-1.35, -1.1)])
    trails += ([(-1.3, -1.2), (-0.2, -1.12), (0.9, -1.05), (1.15, -0.3)],)
    for trail in trails:
        side = 1
        for (ax, ay), (bx, by) in itertools.pairwise(trail):
            long = math.hypot(bx - ax, by - ay)
            for k in range(round(long / 0.12)):
                t, side = k / round(long / 0.12), -side
                yield ax + (bx - ax) * t - (by - ay) / long * 0.045 * side, ay + (by - ay) * t + (bx - ax) / long * 0.045 * side


def sand(m):
    step, prints = 0.071, list(footprints())
    nx, ny = round(W / step), round((D + 0.06) / step)
    tones, rows = {}, []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x, y = -W / 2 + W * i / nx, -D / 2 - 0.06 + (D + 0.06) * j / ny
            z = dune(x, y)
            near = min(math.hypot(x - px, y - py) for px, py in prints)
            pressed = max(0, 1 - near / 0.045)
            z += 0.004 * max(0, 1 - abs(near - 0.06) / 0.025)
            slope = (dune(x, y - 0.03) - dune(x, y + 0.03)) / 0.06
            tone = (
                0.62
                + 0.42 * (patchy(x, y, 0.9, 2) - 0.5)
                - 1.1 * slope * (z < 0.02)
                - 0.62 * pressed
                - 0.55 * max(0, math.hypot(x / 3.6, (y + 0.1) / 2.7) - 0.45)
            )
            p = (x, y, z)
            tones[shapes.corner(p)] = mixed(mixed(SAND_DARK, SAND, tone + 0.2), SUNLIT, 0.85 * sunlight(x, y))
            row.append(p)
        rows.append(row)
    m.sheet(rows, lambda p: tones[shapes.corner(p)], blend=True, smooth=True)
    # Cut open in front: layers of damp sand.
    front = rows[0]
    for k, color in enumerate((SAND_DARK, "#c9a468", "#b88f56")):
        low, high = -0.035 * (k + 1), -0.035 * k
        wavy = lambda x, z, k=k: z + (0.008 * math.sin(x * 5 + k * 2) if z < 0 else 0)  # noqa: E731
        top = [(x, y - 0.006 * k, wavy(x, high, k - 1) if k else z) for x, y, z in front]
        m.sheet([[(x, y - 0.006 * (k + 1), wavy(x, low)) for x, y, _ in front], top], color, smooth=True)


def worn(p, tone):
    """The color of a plank there: bleached, most near the sand."""
    return mixed(tone, "#d8cfa0", max(0, 0.75 - p.z * 2.4) * patchy(p.x * 3, p.z, 0.3, 3) + 0.1 * patchy(p.x * 6, p.z, 0.5, 1))


def hut(m):
    f.walls(m, TEAL, "#8a5f2a", side="#7a5426", skirting=0.004, openings=(DOOR, WINDOW))
    luck, x = Random(5), -W / 2
    while x < W / 2 - 0.01:  # planks, some of them shorter where the openings are
        wide = min(luck.uniform(0.17, 0.25), W / 2 - x)
        a, end = x + 0.005, x + wide - 0.005
        tone = luck.choice((TEAL, TEAL_LIGHT, TEAL, TEAL_DARK, mixed(TEAL, TEAL_LIGHT, 0.5)))
        pieces = [(0, H)]
        for x1, x2, z1, z2 in (DOOR, WINDOW):
            if a < x2 and end > x1:
                pieces = [(0, z1), (z2, H)] if z1 else [(z2, H)]
        for low, high in pieces:
            count = max(2, round((high - low) / 0.16))
            rows = [
                [(px, BACK - y, low + (high - low) * k / count) for px, y in ((a, 0.0), (a, 0.016), (end, 0.016), (end, 0.0))]
                for k in range(count + 1)
            ]
            m.sheet(rows, lambda p, tone=tone: worn(p, tone), blend=True)
            for _ in range(2):
                px, wave_ = luck.uniform(a + 0.03, end - 0.03), luck.uniform(0, 6)
                long = (high - low) * luck.uniform(0.3, 0.8)
                start = low + (high - low - long) * luck.random()
                grain(m, [(px + 0.006 * math.sin(k + wave_), BACK - 0.0175, start + long * k / 5) for k in range(6)], tone)
        x += wide
    # Posts, beams and frames of bamboo, tied together.
    for k, x in enumerate((-W / 2 + 0.09, -1.21, -0.14, 1.5)):
        with m.at(x, BACK - 0.06):
            b.pole(m, H, 0.062, k, half=True)
            for z in (0.42, 1.28) if x > -3 else (1.3,):
                with m.at(z=z):
                    b.lashing(m, 0.062)
    b.bar(m, (-W / 2, BACK - 0.05, 1.5), (W / 2, BACK - 0.05, 1.5), 0.045, 11)
    b.bar(m, (DOOR[0] - 0.12, BACK - 0.09, DOOR[3] + 0.02), (DOOR[1] + 0.18, BACK - 0.09, DOOR[3] + 0.02), 0.045, 12)
    b.bar(m, (-0.2, BACK - 0.085, WINDOW[2] - 0.03), (1.58, BACK - 0.085, WINDOW[2] - 0.03), 0.04, 13)
    for x in (0.0, 0.69):
        with m.at(x, BACK + 0.05, WINDOW[2]):
            b.pole(m, WINDOW[3] - WINDOW[2], 0.022, 20)
    with m.at(0.69, BACK - 0.02, WINDOW[2] - 0.005):  # the sill
        m.box(1.34, 0.26, 0.035, "#c98d4e", bevel=0.01)
        with m.at(0, -0.132, 0.0365, tilt=0):
            grain(m, [(-0.6 + 0.15 * k, 0.06 + 0.006 * math.sin(k), 0) for k in range(9)], "#c98d4e")
    for s in (-1, 1):  # the sides: canes below, mats above
        with m.at(s * W / 2, 0, turn=-90 * s):
            for k in range(42):
                with m.at(-D / 2 + 0.05 + k * 0.1048, -0.01):
                    b.pole(m, 0.79, 0.053, k + 60 * s, half=True, every=0.38)
            with m.at(0, -0.012, 0.76):
                b.woven(m, D, H - 0.8, 0.15, seed=s + 2)
            b.bar(m, (-D / 2, -0.06, 0.78), (D / 2, -0.06, 0.78), 0.04, 30 + s)
            b.bar(m, (-D / 2, -0.05, 1.82), (D / 2, -0.05, 1.82), 0.04, 32 + s)
            for x in (-0.72, 0.72):
                with m.at(x * (1 if s < 0 else -1), -0.05, 0.76):
                    b.pole(m, 1.1, 0.045, 40 + round(x), half=True)
                    with m.at(z=-0.015):
                        b.lashing(m, 0.05)
        # Before the front edge, and on top, where the hut is cut open.
        with m.at(s * (W / 2 + 0.06), -D / 2 - 0.03, -0.1):
            b.pole(m, H + 0.2, 0.088, 50 + s)
            for z in (0.2, 0.85, 1.9):
                with m.at(z=z):
                    b.lashing(m, 0.09, 0.09)
        b.bar(m, (s * (W / 2 + 0.06), -D / 2 - 0.12, H + 0.04), (s * (W / 2 + 0.06), BACK + 0.1, H + 0.04), 0.095, 52 + s, every=0.42)
    b.bar(m, (-W / 2 - 0.14, -D / 2 - 0.09, -0.07), (W / 2 + 0.14, -D / 2 - 0.09, -0.07), 0.062, 54, every=0.42)
    with m.at(0, BACK + 0.14, H + 0.12):
        b.thatch(m, W + 0.2, 0.42, 0.3, tiers=2, seed=2, every=0.075, fringe=0.13)
    b.bar(m, (-W / 2 - 0.16, BACK + 0.15, H + 0.155), (W / 2 + 0.16, BACK + 0.15, H + 0.155), 0.07, 55, every=0.42)


# --- the wall of boards ---


def stock():
    """The boards for sale: how long and wide each is, its shape, its colors, and what is painted on it."""
    teal, white = "#2fb3b8", "#fff8ea"
    yield (
        1.12,
        0.29,
        "gun",
        "#f3cf9a",
        "",
        [
            (b.stripe(-0.012, 0.012, 0, 1.2), "#8a4a26"),
            (b.stripe(-0.3, 0.3, 0.78, 0.82, 0.12), teal),
            (b.stripe(-0.3, 0.3, 0.7, 0.755, 0.12), "#e0564a"),
        ],
    )
    yield 1.3, 0.33, "gun", RED, "#f0a02c", [(b.flames(0.36, 0.02, 0.98, 5, 1), "#f7a21e"), (b.flames(0.3, 0.02, 0.62, 5, 4), "#fce14a")]
    yield (
        1.16,
        0.33,
        "short",
        "#f08aa0",
        "#fbc8d0",
        [(b.blossom(x, z, r), white) for x, z, r in ((0.05, 0.86, 0.07), (-0.07, 0.6, 0.06), (0.07, 0.36, 0.075), (-0.06, 0.14, 0.05))]
        + [(b.disc(x, z, 0.016), "#f6c23a") for x, z in ((0.05, 0.86), (-0.07, 0.6), (0.07, 0.36), (-0.06, 0.14))],
    )
    yield 1.36, 0.36, "long", "#f8d830", "", [(b.stripe(-0.05, 0.05, 0.04, 1.3), RED), (b.stripe(-0.014, 0.014, 0.0, 1.4), white)]
    yield (
        1.2,
        0.34,
        "short",
        "#7448b8",
        "#9f74da",
        [
            (b.disc(x, z, r, 18), c)
            for x, z, r, c in (
                (-0.06, 0.82, 0.1, "#e07ac8"),
                (0.09, 0.56, 0.12, "#f29a6a"),
                (-0.08, 0.3, 0.13, "#e07ac8"),
                (0.08, 0.98, 0.05, "#f29a6a"),
                (0.06, 0.16, 0.06, "#f8d870"),
            )
        ],
    )
    yield (
        1.32,
        0.35,
        "long",
        "#eef7f0",
        "",
        [(b.waves(0.4, 0.66, 0.16, 2), "#7fdcd0"), (b.waves(0.4, 0.44, 0.16, 2), "#2fb0b4"), (b.waves(0.4, 0.2, 0.16, 2), "#1c7a94")],
    )


def boards_for_sale(m):
    for i, (long, wide, kind, color, rail, patches) in enumerate(stock()):
        with m.at(
            -2.86 + i * 0.3 + 0.012 * i,
            BACK - 0.24 - 0.05 * (i % 2),
            0.1,
            tilt=-6 + i % 2 * 1.5,
            lean=(-1.5, 2, -1, 1.5, -2, 1)[i],
            turn=(8, 3, 0, 0, -3, -6)[i],
        ):
            b.surfboard(m, long, wide, color, patches, kind, rail=rail)
    # What they stand in and lean on.
    for z, y, r in ((0.1, 0.42, 0.034), (0.11, 0.2, 0.034), (0.86, 0.14, 0.034)):
        b.bar(m, (-3.1, BACK - y, z), (-1.26, BACK - y, z), r, round(z * 90))
    for x in (-3.02, -2.18, -1.34):
        with m.at(x, BACK - 0.31, 0.04):
            m.box(0.06, 0.34, 0.07, "#7a4a28", bevel=0.012)
    m.spot("browse", -2.62, BACK - 0.62, turn=180)
    m.spot("browse", -2.02, BACK - 0.62, turn=180)


# --- the bar ---


BAR = (2.32, 1.12, -40)
"""The middle of the counter, and how far it is turned."""
DECK_AT, DECK_SIZE, DECK_HIGH = (W / 2, 0.88), (2.02, 1.76), 0.045
DECK_ENDS = 131, 270


def on_deck(angle, share=1.0):
    a = math.radians(angle)
    return DECK_AT[0] + DECK_SIZE[0] * share * math.cos(a), DECK_AT[1] + DECK_SIZE[1] * share * math.sin(a)


def deck(m):
    """Of wedges around a middle in teal, with ropes along its edge toward the front."""
    start, end = DECK_ENDS
    count, inner, nails = 27, 0.56, []
    rim = [on_deck(start + (end - start) * k / 54) for k in range(55)]
    m.sheet([[(x, y, -0.01) for x, y in rim], [(x, y, DECK_HIGH - 0.004) for x, y in rim]], "#6e3f22")
    m.sheet(
        [
            [(*on_deck(start + (end - start) * k / 54, 1), DECK_HIGH - 0.006) for k in range(55)],
            [(*on_deck(start + (end - start) * k / 54, 0.02), DECK_HIGH - 0.006) for k in range(55)],
        ],
        "#4a2a18",
    )
    for k in range(count):
        a, z = start + (end - start) * k / count, start + (end - start) * (k + 1) / count
        tone, gap = DECK[(k * 4 + k // 3) % 3], 0.16
        ring = [on_deck(a + gap, 1.012), on_deck((a + z) / 2, 1.012), on_deck(z - gap, 1.012)]
        ring += [on_deck(z - gap, 0.8), on_deck(z - gap * 1.6, inner), on_deck(a + gap * 1.6, inner), on_deck(a + gap, 0.8)]
        lit = lambda p, tone=tone: mixed(tone, "#ffd79a", 0.5 * sunlight(p.x, p.y))  # noqa: E731
        m.loft([[(x, y, h) for x, y in ring] for h in (0.0, DECK_HIGH)], lit, blend=True, open_ends=(True, False))
        for i in range(2):
            at, bend = a + (z - a) * (0.3 + 0.4 * i), 0.3 * math.sin(k * 2.3 + i)
            line = [
                (*on_deck(at + bend * math.sin(j * 0.8 + k), inner + 0.03 + (0.94 - inner) * j / 5), DECK_HIGH + 0.0012) for j in range(6)
            ]
            m.sheet([[(x + s * 0.0022, y + s * 0.0022, h) for x, y, h in line] for s in (-1, 1)], mixed(tone, "#2c1a10", 0.3))
        for share in (0.94, 0.62):
            for t in (0.22, 0.78):
                x, y = on_deck(a + (z - a) * t, share)
                nails.append(([(x + px, y + py, DECK_HIGH + 0.0012) for px, py in b.disc(0, 0, 0.009, 6)], "#5a3018"))
    m.flakes(nails)
    middle = [on_deck(start + (end - start) * k / 40, inner + 0.004) for k in range(41)]
    m.painted([*middle, DECK_AT], (), "#46a39c", lambda x, y: (x, y, DECK_HIGH + 0.001), step=0.1)
    posts = [on_deck(a, 0.965) for a in (203, 222, 241, 260)]
    for k, (x, y) in enumerate(posts):
        with m.at(x, y, 0):
            b.pole(m, 0.26, 0.026, 70 + k, every=0.12)
            with m.at(z=0.19):
                b.lashing(m, 0.027, 0.035, cross=False)
    b.rope(m, [(x, y, 0.21) for x, y in posts] + [(W / 2 - 0.02, posts[-1][1] - 0.01, 0.23)], 0.05, 0.012)


def juice_bar(m):
    x, y, turn = BAR
    with m.at(x, y, DECK_HIGH, turn=turn):
        for k in range(17):
            with m.at(-0.72 + k * 0.09, -0.15):
                b.pole(m, 0.33, 0.046, 80 + k, half=True, every=0.17)
        with m.at(0, 0.01):
            m.box(1.5, 0.3, 0.33, "#8a5a30")
            with m.at(z=0.33):
                m.box(1.7, 0.42, 0.045, "#dcb978", bevel=0.014)
                with m.at(z=0.0462):
                    tabletop(m, 1.66, 0.38, "#e8cb8e", 3)
        with m.at(0, 0, 0.376):
            on_the_bar(m)
        for s in (-1, 1):
            with m.at(s * 0.76, -0.1, 0.376):
                b.pole(m, 0.98, 0.034, 90 + s)
            with m.at(s * 0.76, -0.1, 0.38):
                b.lashing(m, 0.035, 0.05)
            with m.at(s * 0.76, -0.1, 1.26):
                b.lashing(m, 0.036, 0.07)
        b.bar(m, (-0.98, -0.1, 1.33), (0.95, -0.1, 1.33), 0.036, 93)
        with m.bent_by_walls(), m.at(-0.02, 0.9, 1.9):
            b.thatch(m, 1.95, 1.12, 0.6, tiers=4, top=0.42, seed=8, fringe=0.12, every=0.066)
        with m.at(0, -0.3, 1.42, tilt=-14):
            shop_sign(m)
        back_shelf(m)
        m.spot("order", -0.3, -0.42, turn=180)
        m.spot("order", 0.27, -0.42, turn=180)


def shop_sign(m):
    """An oval of wood in a ring of bamboo, held by ropes, with a small one below it."""
    outer, inner = shapes.ellipse(0.4, 0.2, 40), shapes.ellipse(0.345, 0.15, 40)
    m.tube([(px, 0, pz) for px, pz in [*outer, outer[0]]], 0.036, "#e6cf98", sides=10)
    with m.at(y=-0.012):
        m.slab(inner, 0.03, "#5a3f16")
        m.text("SURF", 0.17, "#f7d35e", depth=0.024, bold=0.03, width=0.46)
    for a in (35, 145, 215, 325):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        with m.at(0.4 * c, 0, 0.2 * s, lean=-math.degrees(math.atan2(0.2 * c, -0.4 * s))), m.at(z=-0.035):
            b.lashing(m, 0.036, 0.07, cross=False)
    with m.at(0, -0.012, -0.262, lean=-3):
        m.slab(shapes.ellipse(0.23, 0.068, 28), 0.03, "#e8862c", back_face=True)
        with m.at(y=-0.001):
            m.text("JUICE", 0.075, "#5a2c10", depth=0.012, bold=0.02, width=0.27)


def on_the_bar(m):
    """Fruit, coconuts to drink from, a mug, and the machine that the game has juice go round in: src/render/moving.ts."""
    with m.at(0.52, 0.02):
        juicer(m)
    with m.at(-0.6, -0.02):
        m.lathe([(0.05, 0), (0.06, 0.008), (0.075, 0.02), (0.125, 0.06), (0.118, 0.062), (0.06, 0.022), (0, 0.02)], "#8a5430", sides=16)
        with m.at(z=0.02):
            fruit_bowl(m)
    # Nothing stands before the face of whoever sells it, as seen from the front.
    for px, py, colors, straw in ((-0.13, -0.1, ("#f0722e", "#fff2c8"), "#8a4fd0"), (-0.36, -0.1, ("#e84a8a", "#fff2c8"), "#38b8c8")):
        with m.at(px, py, turn=px * 200):
            b.coconut_drink(m, colors, straw)
    with m.at(0.31, 0.08):
        for k in range(3):  # napkins in their holder
            with m.at(0, (k - 1) * 0.012, 0.004):
                m.box(0.06, 0.008, 0.075, "#f6f2ea")
        for s in (-1, 1):
            with m.at(0, s * 0.024):
                m.box(0.066, 0.008, 0.06, "#34363c", bevel=0.003)
    with m.at(-0.08, 0.1):
        tumbler(m, "#4a5c9c")


def tumbler(m, color, r=0.028, h=0.075):
    m.lathe([(r * 0.8, 0), (r, h), (r * 0.86, h), (r * 0.7, h * 0.25), (0, h * 0.25)], color, sides=12)


def fruit_bowl(m):
    """Oranges, a pineapple, bananas and a melon."""
    for px, py, z, r, color in (
        (-0.05, -0.05, 0.05, 0.04, "#f28a22"),
        (0.035, -0.06, 0.05, 0.038, "#f6a02c"),
        (0.07, 0.02, 0.05, 0.036, "#d9382c"),
        (-0.07, 0.03, 0.052, 0.037, "#9ccb3a"),
        (0.0, -0.02, 0.095, 0.036, "#ef7d1e"),
    ):
        with m.at(px, py, z):
            m.ball(r, color, sides=12)
            with m.at(z=r * 0.93):
                m.cyl(0.005, 0.006, "#5a7a2a", sides=5)
    with m.at(0.015, 0.06, 0.02, lean=6):
        d.pineapple(m, 0.17)
    for k in range(3):
        line = [
            (0.08 + 0.012 * k + 0.05 * math.sin(t), -0.03 + 0.024 * k, 0.075 + 0.075 * (1 - math.cos(t)))
            for t in (-0.9, -0.45, 0, 0.45, 0.9, 1.3)
        ]
        m.tube(line, 0.0135, ("#f6d02e", "#eec022", "#fadd52")[k], sides=7)


def juicer(m):
    """Two tanks of juice on a machine with taps."""
    m.box(0.3, 0.17, 0.09, "#e8e4da", bevel=0.012)
    with m.at(0, -0.088, 0.05):
        m.box(0.24, 0.012, 0.035, TEAL, bevel=0.004)
    with m.at(0, -0.09, 0):
        m.box(0.26, 0.06, 0.012, "#6a7078", bevel=0.004)
    for s, color in ((-1, "#f7941e"), (1, "#e8405a")):
        with m.at(s * 0.073, 0.005, 0.09):
            m.lathe([(0.048, 0), (0.048, 0.118), (0, 0.118)], color, sides=16)
            m.lathe([(0.066, 0), (0.066, 0.15), (0.06, 0.155)], "#d8f0f4", sides=16, material="glass", open_ends=(True, True))
            m.moving("juicer")
            with m.at(z=0.15):
                m.lathe([(0.07, 0), (0.07, 0.012), (0.045, 0.03), (0.015, 0.034), (0.015, 0.05), (0, 0.052)], color, sides=16)
            with m.at(0, -0.092, -0.035):
                m.tube([(0, 0.01, 0), (0, -0.012, 0), (0, -0.014, -0.02)], 0.006, "#8a9098", sides=6)
                with m.at(0, -0.008, 0.004):
                    m.ball(0.011, color, sides=8)


def back_shelf(m):
    """Behind whoever sells juice: a chest with two boards over it, full of cups, bottles, shells and coconuts."""
    with m.at(-0.08, 0.9):
        m.box(0.92, 0.17, 0.3, "#8a5630", bevel=0.01)
        for k in range(4):
            with m.at(-0.345 + k * 0.23, -0.088, 0.03):
                m.box(0.21, 0.012, 0.23, ("#a0683a", "#94602f")[k % 2], bevel=0.005)
                with m.at(0, -0.012, 0.16):
                    m.ball(0.011, "#e0b84a", sides=8)
        with m.at(z=0.3):
            m.box(0.98, 0.21, 0.025, "#c98d4e", bevel=0.007)
        for z in (0.56, 0.8):
            with m.at(0, 0.02, z):
                m.box(0.96, 0.15, 0.022, "#c98d4e", bevel=0.006)
        for s in (-1, 1):
            with m.at(s * 0.46, 0.0, 0.32):
                b.pole(m, 0.75, 0.022, 95 + s)
        with m.at(z=0.325):
            for k, r in ((-0.38, 0.05), (-0.29, 0.046), (-0.335, 0.045)):
                with m.at(k, -0.01 if r != 0.045 else 0.0, 0.0 if r != 0.045 else 0.072):
                    b.coconut(m, r, round(-k * 100))
            for i, color in enumerate(("#4a5c9c", "#e0564a", "#f0b42e")):
                for j in range(3 - i % 2):
                    with m.at(-0.12 + i * 0.085, -0.02, j * 0.026):
                        tumbler(m, color, 0.032, 0.07)
            for k in range(3):
                with m.at(0.18 + k * 0.08, 0.0):
                    b.coconut_drink(m, (LAMPS[k], "#fff2c8"), LAMPS[k - 1], 0.034)
        with m.at(0, 0.02, 0.582):
            for i in range(5):
                with m.at(-0.38 + i * 0.075, 0.01 * (-1) ** i):
                    bottle(m, ("#2fb3a0", "#e8622e", "#8a4fd0", "#e8c22e", "#d83a6a")[i], 0.15 + 0.02 * (i % 3))
            for i in range(4):
                with m.at(0.05 + i * 0.085, 0):
                    m.lathe(
                        [(0.03, 0), (0.008, 0.008), (0.007, 0.05), (0.03, 0.075), (0.034, 0.12), (0.028, 0.12), (0.022, 0.075), (0, 0.06)],
                        ("#8fdcd8", "#f0a8c4")[i % 2],
                        sides=12,
                    )
        with m.at(0, 0.02, 0.822):
            with m.at(-0.3, 0):
                b.coconut(m, 0.055, 20)
            with m.at(0.03, 0, 0.0):
                m.lathe([(0.04, 0), (0.05, 0.03), (0.05, 0.11), (0.035, 0.13), (0.035, 0.145), (0, 0.145)], "#e8d8b0", sides=14)


def bottle(m, color, h):
    m.lathe(
        [(h * 0.2, 0), (h * 0.21, h * 0.5), (h * 0.08, h * 0.72), (h * 0.07, h * 0.94), (h * 0.09, h * 0.95), (h * 0.09, h), (0, h)],
        color,
        sides=10,
    )
    with m.at(z=h * 0.16):
        m.cyl(h * 0.215, h * 0.24, "#fff2d8", sides=10)


def bamboo_chair(m, kind):
    """Red boards between bamboo posts. Faces -Y."""
    for px, py, h in ((-0.115, 0.1, 0.36), (0.115, 0.1, 0.36), (-0.115, -0.1, SEAT + 0.01), (0.115, -0.1, SEAT + 0.01)):
        with m.at(px, py):
            b.pole(m, h, 0.019, round(px * 90 + py * 50), every=0.11)
    with m.at(z=SEAT - 0.03):
        m.box(0.22, 0.23, 0.03, RED, bevel=0.01)
    for z in (0.2, 0.275):
        with m.at(0, 0.1, z):
            m.box(0.225, 0.018, 0.052, mixed(RED, "#7a1c18", 0.15 if z < 0.25 else 0), bevel=0.007)
    m.spot(kind, y=-0.04, z=SEAT)


TABLE_AT = (2.42, -0.14)


def drinks_table(m):
    """A square table on a stout foot, with coconuts on it."""
    with m.at(*TABLE_AT, DECK_HIGH):
        with m.at(turn=12):
            m.lathe([(0.14, 0), (0.13, 0.025), (0.055, 0.05), (0.045, 0.16), (0.06, TABLE - 0.04)], "#6e4426", sides=16)
            with m.at(z=TABLE - 0.04):
                m.box(0.44, 0.44, 0.038, "#d8b978", bevel=0.01)
                with m.at(z=0.0392):
                    tabletop(m, 0.41, 0.41, "#ead7a0", 6, planks=4, rings=1)
        with m.at(0.02, 0.03, TABLE):
            b.coconut_drink(m, ("#f0722e", "#fff2c8"), "#8a4fd0", 0.052)
        for _ in f.around(m, 0.4, (-68, 100)):
            bamboo_chair(m, "drink")


# --- on the sand ---


def board_on_sand(m, color, patches, rail="", kind="long"):
    """Lies with its nose toward +X, pressed a little into the sand."""
    with m.at(-0.36, 0, 0.002, turn=90), m.at(tilt=-90, turn=180):
        b.surfboard(m, 0.76, 0.225, color, patches, kind, thick=0.038, rail=rail, rocker=0.05)


def lesson(m):
    """Three on their boards, before somebody who shows them how. The game moves them: src/sim/surfing.ts."""
    for x, y, key in ((-0.68, 0.28, "ocean"), (-0.8, -0.26, "coral"), (-0.68, -0.8, "lime")):
        color, light, dark = SURF_COLORS[key]
        patches = [
            (b.stripe(-0.2, 0.2, 0.5, 0.545, 0.05), light),
            (b.stripe(-0.2, 0.2, 0.57, 0.59, 0.05), dark),
            (b.stripe(-0.008, 0.008, 0, 0.8), light),
        ]
        with m.at(x, y):
            board_on_sand(m, color, patches)
            m.spot("surf", z=0.04, turn=90)
    color, light, dark = SURF_COLORS["sun"]
    with m.at(0.36, -0.26, turn=180):
        board_on_sand(m, color, [(b.stripe(-0.03, 0.03, 0.02, 0.74), light), (b.stripe(-0.008, 0.008, 0, 0.8), "#fff6d8")], dark)
        m.spot("coach", z=0.04, turn=90)


def limbo(m):
    """Two posts with pegs. The bar on them is drawn by the game: src/render/roomParts.ts. They wait on the left in the beginning, and
    the game moves them: src/sim/limbo.ts."""
    with m.at(-0.25, -1.75):
        for s in (-1, 1):
            with m.at(0, s * 0.22):
                m.lathe([(0.105, -0.01), (0.09, 0.03), (0.045, 0.055), (0, 0.06)], SAND_DARK, sides=14)
                b.pole(m, 0.47, 0.022, 110 + s, every=0.12)
                with m.at(z=0.4):
                    b.lashing(m, 0.023, 0.05, cross=False)
                for z in (0.205, 0.24, 0.275, 0.315):
                    m.tube([(0, -s * 0.012, z + 0.004), (0, -s * 0.048, z + 0.008)], 0.007, "#7a4a28", sides=6)
        for x in (-0.5, -0.8, -1.1):
            m.spot("limbo", x, 0.36, turn=60)


HAMMOCKS = ((-2.33, 0.17, 80), (-2.33, -1.34, 100))
"""Where each hangs, and how far it is turned."""
MIDDLE_POST = (-2.46, -0.585)


def hammocks(m):
    """Between three posts, of which they share one. The game has them sway: src/render/surfShop.ts."""
    cloths = (("#e0483c", "#f6e6c0", "#f0a02c", "#f6e6c0"), "#f6e6c0"), (("#2486a8", "#f6e6c0", "#52c0b0", "#f6e6c0"), "#f6e6c0")
    for k, ((x, y, turn), (colors, edge)) in enumerate(zip(HAMMOCKS, cloths)):
        with m.at(x, y, turn=turn), m.piece(f"hammock{k + 1}", 0, 0, b.HANGS):
            b.hammock(m, colors, edge)
        with m.at(x, y, turn=turn):
            m.spot("hammock", -0.16, 0, 0.17, turn=-90)
            with m.at(0.7 if k == 0 else -0.7, 0, lean=8 if k == 0 else -8):
                b.pole(m, 0.66, 0.045, 120 + k)
                with m.at(z=b.HANGS - 0.035):
                    b.lashing(m, 0.047, 0.06)
            with m.at(0.7 if k == 0 else -0.7):
                m.lathe([(0.14, -0.01), (0.11, 0.035), (0.05, 0.06), (0, 0.065)], SAND_DARK, sides=14)
    x, y = MIDDLE_POST
    with m.at(x, y):
        b.pole(m, 0.74, 0.058, 123)
        m.lathe([(0.17, -0.01), (0.13, 0.035), (0.06, 0.065), (0, 0.07)], SAND_DARK, sides=16)
        with m.at(z=b.HANGS - 0.045):
            b.lashing(m, 0.06, 0.08)


def wax_stand(m):
    """A board across two trestles in the sun, for somebody behind it who waxes it."""
    with m.at(0.72, 1.4):
        for x in (-0.2, 0.2):
            with m.at(x):
                for s in (-1, 1):
                    m.tube([(0, s * 0.1, 0), (0, -s * 0.045, 0.165)], 0.012, "#8a5a30", sides=6)
                m.tube([(0, -0.09, 0.128), (0, 0.09, 0.128)], 0.014, "#a87038", sides=8)
        with m.at(z=0.14):
            board_on_sand(
                m,
                "#fff4dc",
                [
                    (b.waves(0.3, 0.22, 0.08, 2), "#f0785a"),
                    (b.stripe(-0.2, 0.2, 0.5, 0.53), "#2fb3b8"),
                    (b.stripe(-0.2, 0.2, 0.55, 0.565), "#f0785a"),
                ],
                "#f0785a",
            )
        m.spot("wax", 0, 0.29)


def sandcastle(m):
    """With towers, walls between them, a gate, flags and shells, and a moat around it."""
    damp, light = "#cfa866", "#e8c98c"

    def tone(face):
        return light if face.normal.z > 0.5 else mixed(damp, light, 0.25 + 0.3 * face.normal.x)

    def tower(x, y, r, h, flag=""):
        with m.at(x, y):
            m.lathe(
                [(r * 1.15, 0), (r, h * 0.12), (r * 0.94, h), (r * 1.12, h + 0.01), (r * 1.12, h + 0.028), (0, h + 0.028)], tone, sides=14
            )
            for k in range(6):
                a = math.tau * k / 6
                with m.at(r * 0.92 * math.cos(a), r * 0.92 * math.sin(a), h + 0.026, turn=math.degrees(a)):
                    m.box(r * 0.36, r * 0.5, 0.024, tone)
            for a in (250, 300):
                with m.at(r * 0.95 * math.cos(math.radians(a)), r * 0.95 * math.sin(math.radians(a)), h * 0.62):
                    m.box(0.014, 0.012, 0.03, "#8a6636")
            if flag:
                m.tube([(0, 0, h), (0.004, 0, h + 0.15)], 0.0035, "#8a5a30", sides=5)
                m.sheet([[(0.004, 0, h + 0.09), (0.075, 0.012, h + 0.118)], [(0.004, 0, h + 0.15), (0.075, 0.012, h + 0.122)]], flag)
                m.sheet(
                    [[(0.075, 0.013, h + 0.118), (0.004, 0.001, h + 0.09)], [(0.075, 0.013, h + 0.122), (0.004, 0.001, h + 0.15)]], flag
                )

    with m.at(1.68, -1.66):
        m.spot("dig", -0.42, turn=-40)
        m.spot("build", 0.4, turn=-90)
        ring = [(0.265 * math.cos(a), 0.25 * math.sin(a)) for a in (math.tau * k / 28 for k in range(28))]
        rows = [
            [(x * s, y * s, z) for x, y in [*ring, ring[0]]]
            for s, z in ((1.12, 0.0), (1.04, 0.022), (0.95, 0.004), (0.86, 0.012), (0.8, 0.055), (0.02, 0.07))
        ]
        m.sheet(rows, lambda p: mixed("#a8824a", light, 0.35 + p.z * 11), blend=True, smooth=True)
        with m.at(z=0.05):
            for (x1, y1), (x2, y2) in itertools.pairwise(((-0.13, -0.11), (0.13, -0.11), (0.13, 0.11), (-0.13, 0.11), (-0.13, -0.11))):
                with m.at((x1 + x2) / 2, (y1 + y2) / 2, turn=math.degrees(math.atan2(y2 - y1, x2 - x1))):
                    m.box(math.hypot(x2 - x1, y2 - y1), 0.05, 0.1, tone, bevel=0.006)
                    for k in range(3):
                        with m.at((k - 1) * 0.055, 0, 0.098):
                            m.box(0.028, 0.05, 0.022, tone)
            for x, y, h in ((-0.13, -0.11, 0.15), (0.13, -0.11, 0.15), (0.13, 0.11, 0.18), (-0.13, 0.11, 0.18)):
                tower(x, y, 0.05, h, "#e0483c" if x * y > 0 else "")
            tower(0, 0.02, 0.066, 0.25, "#2f9fd0")
            with m.at(0, -0.137):
                m.slab(
                    [(-0.028, 0), (0.028, 0), (0.028, 0.045), (0.018, 0.064), (0, 0.072), (-0.018, 0.064), (-0.028, 0.045)], 0.01, "#7a5830"
                )
        for a, r in ((200, 0.024), (255, 0.02), (330, 0.026), (80, 0.022)):
            with m.at(0.225 * math.cos(math.radians(a)), 0.21 * math.sin(math.radians(a)), 0.045, turn=a + 90, tilt=25):
                b.scallop(m, r)
    with m.at(1.9, -2.03, 0.0, lean=8):
        bucket(m, "#e0483c", "#f8d22e")
    with m.at(1.42, -2.06, 0.02, turn=30):  # a rake
        m.tube([(0, 0, 0), (0.2, 0, 0.012)], 0.008, "#f8d22e", sides=6)
        m.box(0.02, 0.09, 0.014, "#2f9fd0", bevel=0.004)


def bucket(m, color, trim):
    m.lathe(
        [(0.05, 0), (0.07, 0.11), (0.077, 0.112), (0.077, 0.122), (0.064, 0.122), (0.06, 0.09), (0, 0.095)],
        lambda face: SAND_DARK if face.normal.z > 0.9 and face.calc_center_median().z < 0.11 else color,
        sides=16,
    )
    m.lathe([(0.063, 0.052), (0.0665, 0.053), (0.0675, 0.072), (0.064, 0.073)], trim, sides=16, open_ends=(True, True))
    m.tube(
        [(0.074 * math.cos(a), -0.05 * math.sin(a), 0.115 - 0.055 * math.sin(a) * 0.6) for a in (math.pi * k / 8 for k in range(9))],
        0.005,
        trim,
        sides=5,
    )


def beach_corner(m):
    """Two towels before a parasol that lies on its rim, and a ball."""
    with m.at(2.88, -1.72, 0.3, turn=38, tilt=66), m.at(z=-0.62):
        b.parasol(m, ("#e23a2c", "#f8c62e"), 0.42, 0.8)
    purple, green = "#7d4aa6", "#1f9a58"
    blobs = [
        (b.disc(x, y, r), c)
        for x, y, r, c in (
            (-0.05, 0.12, 0.07, "#c46a98"),
            (0.06, -0.1, 0.085, "#d07a86"),
            (-0.09, -0.2, 0.035, "#b684d6"),
            (0.1, 0.22, 0.045, "#b684d6"),
            (-0.08, -0.02, 0.03, "#b684d6"),
            (0.02, 0.27, 0.03, "#b684d6"),
        )
    ]
    river = [(0.05 * math.sin(k * 0.9) - 0.03, -0.32 + 0.04 * k) for k in range(17)]
    stream = [(x + 0.055 + 0.02 * math.sin(i), y) for i, (x, y) in enumerate(river)] + [(x - 0.055, y) for x, y in reversed(river)]
    for x, y, turn, color, patches in ((2.42, -1.3, 20, purple, blobs), (2.86, -1.12, 14, green, [(stream, "#5fdcc0")])):
        with m.at(x, y, 0.004, turn=turn):
            b.towel(m, 0.34, 0.62, color, patches, seed=round(x * 10))
    with m.at(2.4, -1.82):
        shapes.beach_ball(m, 0.1, ("#e23a2c", "#fff6e4", "#2f9fd0", "#fff6e4", "#f8c62e", "#fff6e4"))


def scattered(m):
    for x, y, r, color, turn in (
        (-1.62, -1.98, 0.095, "#f0862e", 20),
        (0.72, 0.62, 0.075, "#e8604a", 50),
        (-2.92, 1.2, 0.09, "#f0a63a", 5),
        (1.0, -2.05, 0.06, "#e8604a", 80),
    ):
        with m.at(x, y, 0.003, turn=turn):
            b.starfish(m, r, color, round(x * 10))
    for x, y, r, turn in (
        (-0.05, -0.62, 0.045, 30),
        (1.12, -0.7, 0.04, -40),
        (-1.75, 0.95, 0.045, 60),
        (0.55, -2.04, 0.05, 10),
        (-1.95, -0.45, 0.04, 100),
        (-0.2, 1.75, 0.038, -20),
    ):
        with m.at(x, y, 0.0, turn=turn):
            b.scallop(m, r, (("#f6e3cf", "#e8a894"), ("#f4eaf4", "#c49ad0"))[round(abs(x) * 10) % 2])


# --- on the walls, and green ---


def left_wall(m):
    """A net with floats and starfish, and a carved mask."""
    with m.at(-W / 2 + 0.05, 0, turn=90):
        with m.at(-0.02, -0.03, 1.74):
            b.net(m, 1.32, 0.78, seed=2)
        for x, z, r, color, turn in ((-0.3, 1.32, 0.09, "#f0862e", 10), (0.28, 1.12, 0.075, "#e8604a", 50)):
            with m.at(x, -0.075, z, tilt=90), m.at(turn=turn):
                b.starfish(m, r, color, round(z * 10))
        with m.at(0.1, -0.09, 1.42):
            m.ball(0.075, "#3fb0a8", sides=14)
            for k in range(3):
                with m.at(turn=k * 60):
                    m.tube(
                        [(0.077 * math.cos(a), 0, 0.077 * math.sin(a)) for a in (math.tau * i / 14 for i in range(15))],
                        0.0045,
                        b.ROPE_DARK,
                        sides=4,
                    )
        with m.at(-1.42, -0.03, 1.3):
            mask(m)
        with m.at(1.45, -0.03, 1.3):
            d.life_ring(m)


def mask(m):
    """A carved face with leaves for hair."""
    wood, dark = "#a8602c", "#6e3a1a"
    outline = loop([(0, -0.3), (0.12, -0.22), (0.165, 0), (0.14, 0.2), (0, 0.26), (-0.14, 0.2), (-0.165, 0), (-0.12, -0.22)], 24)
    rings = [[(x * k, -y, z * k) for x, z in outline] for k, y in ((1, 0), (0.98, 0.045), (0.8, 0.08), (0.3, 0.095))]
    m.loft(rings, lambda face: wood if face.normal.z > -0.35 else dark, open_ends=(True, False))
    for s in (-1, 1):
        with m.at(s * 0.065, -0.085, 0.06):
            m.ball(0.043, "#f6ecd0", scale=(1, 0.45, 0.8), sides=12)
            with m.at(0, -0.017, 0):
                m.ball(0.018, "#20160e", scale=(1, 0.5, 1), sides=8)
            with m.at(0, -0.01, 0.05, lean=s * 14):
                m.box(0.1, 0.035, 0.025, "#2f9f8c", bevel=0.007)
        with m.at(s * 0.1, -0.072, -0.03, lean=s * 20):
            m.box(0.055, 0.02, 0.014, "#f8d22e", bevel=0.004)
            with m.at(z=-0.028):
                m.box(0.045, 0.02, 0.014, "#e0483c", bevel=0.004)
    with m.at(0, -0.075, -0.05):
        m.box(0.05, 0.06, 0.13, "#c8762f", bevel=0.014, top=(0.6, 0.6))
    with m.at(0, -0.075, -0.17):
        m.box(0.16, 0.03, 0.07, "#4a2412", bevel=0.012)
        for k in range(5):
            with m.at(-0.056 + k * 0.028, -0.014, 0.022 if k % 2 else 0.006):
                m.box(0.02, 0.014, 0.042, "#f6ecd0", bevel=0.003)
    for k in range(7):
        a = (k - 3) * 17
        with m.at(0.13 * math.sin(math.radians(a)), -0.02, 0.2 - 0.03 * abs(k - 3) / 3, lean=a):
            m.slab(
                [(-0.02, 0), (0.02, 0), (0.034, 0.1), (0, 0.22 - 0.015 * abs(k - 3)), (-0.034, 0.1)],
                0.02,
                ("#2f9f5a", "#f0b42e", "#e0483c")[k % 3],
            )


def right_wall(m):
    """A ship's wheel, and a picture of a wave."""
    with m.at(W / 2 - 0.05, 0, turn=-90):
        with m.at(0.1, -0.05, 1.3):
            wheel(m, 0.27)
        with m.at(1.42, -0.04, 1.3):
            wave_picture(m)


def wheel(m, r):
    wood, light = "#8a4e28", "#b87440"
    with m.at(tilt=90), m.at(z=-0.02):
        m.ring(r, 0.02, light)
        m.ring(r * 0.86, 0.012, wood)
    for k in range(8):
        a = math.tau * k / 8
        c, s = math.cos(a), math.sin(a)
        m.tube([(0.03 * c, 0, 0.03 * s), (r * 1.0 * c, 0, r * 1.0 * s)], 0.013, wood, sides=7)
        m.tube(
            [
                (r * 1.04 * c, 0, r * 1.04 * s),
                (r * 1.14 * c, 0, r * 1.14 * s),
                (r * 1.24 * c, 0, r * 1.24 * s),
                (r * 1.3 * c, 0, r * 1.3 * s),
            ],
            0.016,
            light,
            sides=7,
        )
    with m.at(0, 0.02, tilt=90):
        m.lathe([(0.07, 0), (0.07, 0.035), (0.045, 0.05), (0.03, 0.05), (0.025, 0.065), (0, 0.068)], "#e0b84a", sides=16)


def wave_picture(m):
    """A curling wave under a sun, on boards."""
    w, h = 0.62, 0.72
    outline = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    curl = loop(
        [
            (-0.31, -0.1),
            (-0.12, 0.02),
            (0.03, 0.17),
            (0.2, 0.2),
            (0.28, 0.1),
            (0.24, 0.0),
            (0.18, 0.04),
            (0.19, 0.1),
            (0.1, 0.09),
            (0.05, -0.04),
            (0.12, -0.17),
            (0.31, -0.22),
            (0.3, -0.35),
            (-0.3, -0.35),
        ],
        60,
    )
    foam = loop([(0.03, 0.17), (0.2, 0.2), (0.28, 0.1), (0.24, 0.0), (0.18, 0.04), (0.215, 0.09), (0.16, 0.15)], 26)
    patches = [
        (b.disc(-0.14, 0.19, 0.1, 24), "#f8d22e"),
        (curl, "#1c86bc"),
        ([(x * 0.7 - 0.03, y * 0.75 - 0.07) for x, y in curl], "#3fb8d0"),
        (foam, "#fdfdf6"),
    ]
    with m.at(0, -0.02):
        m.painted(outline, patches, "#f7a860", lambda x, z: (x, 0, z), step=0.2)
    corners = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    for k, ((x1, z1), (x2, z2)) in enumerate(itertools.pairwise([*corners, corners[0]])):
        ax, az = (x2 - x1) * 0.07, (z2 - z1) * 0.07
        b.bar(m, (x1 - ax, -0.03, z1 - az), (x2 + ax, -0.03, z2 + az), 0.022, 130 + k, every=0.2)


PALM = (-3.0, -0.62)


def green(m):
    with m.at(-2.95, -1.95, 0.0), m.bent_by_walls():
        plants.fern(m, 0.46, (-75, -40, -5, 30, 65, 100, 150, 200, 250), seed=3)
        for x, y, long, color in ((0.2, -0.05, 0.37, "#f0486a"), (0.02, 0.22, 0.38, "#f8a02c"), (0.3, 0.16, 0.24, "#f0486a")):
            with m.at(x, y):
                plants.flower(m, long, 0.075, color, turn=x * 400, lean=25, seed=round(x * 50))
    with m.at(*PALM, 0.02, scale=0.8):
        plants.palm(m, 1.6, seed=4)
        m.lathe([(0.2, -0.01), (0.15, 0.04), (0.06, 0.075), (0, 0.08)], SAND_DARK, sides=16)
    with m.at(1.55, BACK - 0.16, 0.05):
        plants.fern(m, 0.24, tuple(range(180, 361, 26)), seed=2)
    with m.at(-1.2, BACK - 0.16, 0.05), m.bent_by_walls():
        plants.fern(m, 0.27, tuple(range(288, 371, 20)), seed=5)  # beside the last board
    with m.at(-3.02, 1.6, 0.06), m.bent_by_walls():
        plants.fern(m, 0.3, tuple(range(-100, 100, 25)), seed=7)
    with m.at(3.0, -2.0, 0.03), m.bent_by_walls():
        plants.fern(m, 0.3, tuple(range(80, 280, 25)), seed=9)


def lights(m):
    f.string_lights(m, [(-3.1, 1.78, 1.72), (-1.15, 1.78, 1.78), (0.45, 1.78, 1.78), (1.55, 1.7, 1.74)], LAMPS)
    # Lanterns by the door, on the hammocks' middle post and on a corner of the bar, and a lamp under its roof.
    x, y, turn = BAR
    corner = Vector((x, y)) + Matrix.Rotation(math.radians(turn), 2) @ Vector((-0.76, -0.1))
    for (x, y), z, r, turn in (((-0.14, BACK - 0.06), 1.06, 0.09, 0), (MIDDLE_POST, 0.68, 0.06, 90), (corner, 1.02, 0.036, 0)):
        with m.at(x, y, z, turn=turn):
            m.tube([(0, -r * 0.8, 0), (0, -r - 0.07, 0.05), (0, -r - 0.09, -0.03)], 0.008, "#4a3a2a", sides=6)
            with m.at(0, -r - 0.09, -0.23):
                d.lantern(m)
    with m.at(*BAR[:2], DECK_HIGH, turn=BAR[2]):
        m.lamp(0, 0.35, 1.0, strength=1.1, reach=1.3)
    # A mobile of driftwood and shells before the hatch, which turns: src/render/surfShop.ts.
    x, y, z = MOBILE
    with m.at(x, y, z), m.piece("mobile"):
        m.tube([(0, 0, 0), (0, 0, -0.3)], 0.004, b.ROPE, sides=4)
        with m.at(z=-0.3):  # below the bulbs on the wire
            for turn in (0, 60, 120):
                with m.at(turn=turn):
                    m.tube([(-0.13, 0, 0), (0, 0, 0.012), (0.13, 0, 0)], 0.008, "#b89468", sides=6)
            for k in range(6):
                a, long = math.tau * k / 6, 0.16 + 0.06 * (k * 2 % 3)
                with m.at(0.13 * math.cos(a), 0.13 * math.sin(a)):
                    m.tube([(0, 0, 0), (0, 0, -long - 0.09)], 0.0025, "#f4ecd8", sides=3)
                    for i, color in enumerate(("#ffb49a", "#fff6e4", "#ff8a7a")):
                        with m.at(z=-long * (0.35 + 0.5 * i) - 0.01, turn=k * 50, tilt=90):
                            b.scallop(m, 0.036, (color, mixed(color, "#a05a50", 0.4)), ribs=4, back=True)


MOBILE = (0.3, 1.86, 1.72)


def build(m):
    hut(m)
    seaside(m)
    sand(m)
    deck(m)
    # In from the shore, and in a ring around the surfing lesson.
    ring = (-0.6, 0.85)
    m.aisle((-1.95, BACK + 0.5), (DOOR[0] / 2 + DOOR[1] / 2, BACK + 0.42), (-0.7, BACK - 0.45), ring, (-1.5, 0.75), (-1.5, -0.26))
    m.aisle(*((x, -1.08) for x in (-1.45, -1.05, -0.75, 0.1)), (0.95, -0.95), (1.0, 0.1), (0.72, 0.72), ring)
    m.side_way("wax", (0.0, 1.72))
    m.side_way("boards", (-1.5, 1.3), (-2.35, 1.2))
    m.side_way("bar", (1.12, 0.42), *((x, y, DECK_HIGH) for x, y in ((1.4, 0.46), (1.76, 0.26), (2.35, 0.3), (2.66, 0.26))))
    m.side_way("castle", (1.25, -1.15), (2.1, -1.24))
    boards_for_sale(m)
    juice_bar(m)
    x, y, turn = BAR
    a = math.radians(turn)
    d.staff(m, x - 0.5 * math.sin(a), y + 0.5 * math.cos(a), DECK_HIGH, turn=turn)
    drinks_table(m)
    lesson(m)
    limbo(m)
    hammocks(m)
    wax_stand(m)
    sandcastle(m)
    beach_corner(m)
    scattered(m)
    left_wall(m)
    right_wall(m)
    green(m)
    lights(m)
    with m.at(0.02, 1.22):
        d.chat(m)
