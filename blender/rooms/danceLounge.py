"""Above the dance floor: arcade machines, a game of throwing at targets, and a window in the floor to watch the dancers."""

import math

import decor as d
import furniture as f
from furniture import D, H, W
from rough import mixed

WALL, SIDE, TRIM = "#5d74a6", "#46647f", "#2f4560"
FLOOR, RINGS = "#b5584a", ("#f0b483", "#f88e70", "#f3cfa0")
BLUE, PINK, YELLOW = "#4f8cff", "#f04ae8", "#ffe23f"
WOOD, WOOD_LIGHT = "#8f5238", "#b98350"
GLASS = (0.57, 0.38)
"""The window in the floor: how far it reaches to the sides, and to the front and the back."""
BELOW = 0.17
"""How deep under it the dance floor is."""


def ellipse(rx, ry, z=0.0, count=48, x=0.0, y=0.0):
    return [(x + rx * math.cos(a), y + ry * math.sin(a), z) for a in (math.tau * k / count for k in range(count))]


def ring(m, outlines, color, **kw):
    """Between outlines, from the outer or upper one to the inner or lower one."""
    m.sheet([[*line, line[0]] for line in outlines], color, **kw)


def window_in_floor(m):
    """A steel rim around glass, and a dark wall down to the dance floor, whose lights and dancers the game draws."""
    rx, ry = GLASS
    m.loft(
        [ellipse(rx + a, ry + a, z) for a, z in ((0.09, 0), (0.085, 0.022), (0.07, 0.03), (0.02, 0.03), (0, 0.022), (0, 0))],
        lambda face: "#8d97ab" if face.normal.z > 0.9 else "#69738a",
        open_ends=(True, True),
    )
    ring(m, [ellipse(rx, ry), ellipse(rx, ry, -BELOW)], lambda at: mixed("#1d1d27", "#3d3e4b", 1 + at.z / BELOW), blend=True)
    m.sheet([[(x, y, -BELOW) for x in (-rx - 0.05, rx + 0.05)] for y in (-ry - 0.05, ry + 0.05)], "#1b1b2b")
    with m.at(z=-BELOW):
        m.moving("danceFloor")
    # Light on the glass: pale spots, and a bright line along the front and the back.
    spots = ((-0.12, 0.12, 0.16, 0.09), (0, -0.04, 0.23, 0.14), (-0.19, 0.28, 0.1, 0.045), (0.19, 0.28, 0.15, 0.05))
    for k, (x, y, wide, deep) in enumerate(spots):
        up = 0.012 + k * 0.002
        m.loft([ellipse(wide, deep, up, x=x, y=y), [(x, y, up)]], "#dfe6f4", open_ends=(True, False), material="glass")
    for start, wide in ((200, 0.022), (20, 0.014)):
        arc = [(math.radians(start + 140 * k / 24), wide * math.sin(math.pi * k / 24)) for k in range(25)]
        edges = [
            [((rx - by) * math.cos(a), (ry - by) * math.sin(a), 0.02) for a, by in ((a, 0.035 + w * k) for a, w in arc)] for k in (0, 1)
        ]
        m.sheet(edges, "#ffffff", material="glass")


def stool(m, color):
    """Round, on four wooden legs."""
    for a in (45, 135, 225, 315):
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.tube([(0.13 * x, 0.13 * y, 0), (0.07 * x, 0.07 * y, f.SEAT)], 0.016, "#c9a05e", sides=4)
    with m.at(z=f.SEAT - 0.03):
        m.lathe([(0.11, 0), (0.125, 0.025), (0.09, 0.045), (0, 0.045)], color, sides=12)


def machine(m, game, body, trim, screen, name, ink, seat, beside):
    """An arcade machine facing -Y. The player plays it by tapping it. Penguins only do where there is a stool of the color `seat`, with
    a friend to its right or left."""
    m.spot(game, 0, -0.1, 0.8)
    side = [(-0.02, 0), (-0.5, 0), (-0.5, 0.34), (-0.4, 0.42), (-0.3, 0.82), (-0.46, 0.9), (-0.46, 1.06), (-0.02, 1.12)]
    for s in (-1, 1):
        with m.at(s * 0.25, 0), m.at(turn=90):
            m.slab([(y, z) for y, z in side][::-1], 0.04 if s < 0 else -0.04, body, back_face=True)
    with m.at(0, -0.24):
        m.box(0.46, 0.46, 0.34, trim)
    with m.at(0, -0.13, 0.34):
        m.box(0.46, 0.24, 0.74, body)
    m.sheet([[(-0.23, -0.49, 0.34), (0.23, -0.49, 0.34)], [(-0.23, -0.39, 0.42), (0.23, -0.39, 0.42)]], trim)
    m.sheet([[(-0.23, -0.39, 0.42), (0.23, -0.39, 0.42)], [(-0.23, -0.3, 0.82), (0.23, -0.3, 0.82)]], "#22222c")
    m.sheet([[(-0.18, -0.385, 0.46), (0.18, -0.385, 0.46)], [(-0.18, -0.31, 0.79), (0.18, -0.31, 0.79)]], screen, material="glow")
    m.lamp(0, -0.5, 0.62, screen, strength=0.8, reach=0.7)
    for x, z, color in ((-0.08, 0.55, "#ffffff"), (0.06, 0.66, YELLOW), (0.1, 0.56, PINK)):
        with m.at(x, -0.375 + (z - 0.46) * 0.22, z):
            m.box(0.05, 0.01, 0.05, color, material="glow")
    with m.at(0, -0.46, 0.88):
        m.box(0.46, 0.04, 0.19, trim)
        with m.at(0, -0.024, 0.095):
            m.text(name, 0.09, ink, depth=0.008, width=0.36, material="glow")
    with m.at(-0.09, -0.44, 0.38):
        m.cyl(0.012, 0.07, "#22222c", sides=5)
        with m.at(z=0.08):
            m.ball(0.032, "#e0382c", sides=7)
    for x in (0.05, 0.13):
        with m.at(x, -0.44, 0.38):
            m.cyl(0.022, 0.02, YELLOW, sides=7)
    if not seat:
        return
    with m.at(0, -0.68):
        stool(m, seat)
    m.spot("arcade", 0, -0.67, f.SEAT + 0.01, turn=180)
    m.spot("cheerOn", beside * 0.46, -0.68, turn=-beside * 128)


def targets(m):
    """A booth with a street at night. The game draws its targets, which tip, and the numbers: see src/render/roomParts.ts."""
    with m.at(0, -0.02):
        m.box(2.2, 0.04, 1.2, "#17303a")
    for k, (x, w, h) in enumerate(((-0.82, 0.42, 0.75), (-0.4, 0.36, 0.95), (0, 0.44, 0.68), (0.42, 0.36, 0.88), (0.82, 0.42, 0.72))):
        with m.at(x, -0.05):
            m.box(w, 0.03, h, ("#2c3f58", "#24344a")[k % 2])
            for i in range(2):
                for j in range(3):
                    if (i + j + k) % 3:
                        with m.at((i - 0.5) * 0.17, -0.02, h - 0.2 - j * 0.15):
                            m.box(0.07, 0.006, 0.08, "#e8d86a", material="glow")
    for x, z in ((-0.62, 0.86), (0, 0.97), (0.62, 0.86)):  # an arm for each target
        with m.at(x, -0.15, z - 0.02):
            m.box(0.04, 0.2, 0.04, "#8f98b8")
    for s in (-1, 1):
        m.tube([(s * 1.16, -0.14, 0), (s * 1.18, -0.14, 0.6), (s * 1.08, -0.14, 1.15), (s * 0.8, -0.14, 1.28)], 0.065, YELLOW, sides=6)
        m.tube([(s * 1.05, -0.16, 0), (s * 1.07, -0.16, 0.6), (s * 0.97, -0.16, 1.08), (s * 0.75, -0.16, 1.2)], 0.055, "#b8302a", sides=6)
    with m.at(0, -0.14, 1.2):
        m.box(1.7, 0.12, 0.12, "#b8302a")
    with m.at(0, -0.2):
        m.box(2.1, 0.3, 0.3, "#9aa2b4", bevel=0.02)
        with m.at(0, -0.155, 0.05):
            m.box(1.2, 0.02, 0.2, "#fbeefb")
            with m.at(0, -0.015, 0.1):
                m.text("KNOCK THEM DOWN!", 0.1, "#6a2a94", depth=0.008, width=1.05)
        for s, color in ((-1, "#b8202a"), (1, "#2456a8")):
            with m.at(s * 0.82, -0.155, 0.05):
                m.box(0.32, 0.02, 0.2, color)
                with m.at(0, -0.01, 0.025):
                    m.box(0.27, 0.01, 0.15, "#22222c")
    with m.at(0, -0.12, 1.48):  # how long the game lasts
        m.slab([(-0.72, -0.18), (0.72, -0.18), (0.82, 0.24), (-0.82, 0.24)], 0.08, "#1c1c26")
        m.tube(
            [(-0.7, -0.02, -0.18), (0.7, -0.02, -0.18), (0.81, -0.02, 0.24), (-0.81, -0.02, 0.24), (-0.7, -0.02, -0.18)],
            0.035,
            PINK,
            sides=6,
            material="glow",
        )


def neon_face(m):
    """A pet in blue neon on a wall, facing -Y."""
    n = 16
    ring = [(0.26 * math.cos(math.tau * k / n), 0, 0.3 * math.sin(math.tau * k / n)) for k in range(n + 1)]
    m.tube(ring, 0.022, BLUE, sides=5, material="glow")
    for lean in (-50, -25, 0, 25, 50):
        a = math.radians(90 - lean)
        m.tube(
            [(0.24 * math.cos(a), 0, 0.28 * math.sin(a)), (0.36 * math.cos(a), 0, 0.44 * math.sin(a))], 0.02, BLUE, sides=5, material="glow"
        )
    for s in (-1, 1):
        eye = [(s * 0.09 + 0.07 * math.cos(math.tau * k / 8), 0, 0.06 + 0.1 * math.sin(math.tau * k / 8)) for k in range(9)]
        m.tube(eye, 0.016, "#a9ccff", sides=4, material="glow")
    m.tube([(-0.13, 0, -0.1), (-0.06, 0, -0.16), (0.06, 0, -0.16), (0.13, 0, -0.1)], 0.018, "#a9ccff", sides=4, material="glow")
    m.lamp(0, -0.1, 0, BLUE, reach=0.9)


def neon_star(m, r=0.13):
    points = [
        ((r if k % 2 else r * 0.5) * math.sin(math.pi * k / 5), 0, (r if k % 2 else r * 0.5) * math.cos(math.pi * k / 5)) for k in range(11)
    ]
    m.tube(points, 0.018, YELLOW, sides=4, material="glow")


def neon_sun(m, r=0.1):
    m.tube(
        [(r * math.cos(math.tau * k / 10), 0, r * math.sin(math.tau * k / 10)) for k in range(11)], 0.018, PINK, sides=4, material="glow"
    )
    for k in range(8):
        a = math.tau * k / 8
        m.tube(
            [(1.3 * r * math.cos(a), 0, 1.3 * r * math.sin(a)), (1.9 * r * math.cos(a), 0, 1.9 * r * math.sin(a))],
            0.016,
            PINK,
            sides=4,
            material="glow",
        )


def spotlight(m, turn):
    with m.at(turn=turn, tilt=-55):
        m.cyl(0.13, 0.2, "#4a5068", top=0.08, sides=10)
        with m.at(z=-0.012):
            m.cyl(0.11, 0.012, "#fffbb0", sides=10, material="glow")
        m.lamp(z=-0.06, color="#ffeeb0", strength=0.8, reach=1.7)


def drinks(m):
    """A machine full of drinks, facing -Y."""
    with m.at(0, -0.24):
        m.box(0.55, 0.46, 0.95, "#8d8aa4", bevel=0.02)
        with m.at(0, -0.235, 0.7):
            m.box(0.4, 0.02, 0.17, "#8a1c2a")
            with m.at(0, -0.014, 0.085):
                m.text("DRINKS", 0.07, "#ffffff", depth=0.006, width=0.32)
        for k, color in enumerate(("#7a2aa8", "#3fae4a", "#f5e04a", "#e8862a", "#7a4a2a")):
            with m.at(-0.04, -0.235, 0.61 - k * 0.075):
                m.box(0.3, 0.02, 0.055, color)
            with m.at(0.17, -0.235, 0.61 - k * 0.075):
                m.box(0.06, 0.025, 0.04, "#f4f4f8")
        with m.at(0, -0.235, 0.08):
            m.box(0.36, 0.015, 0.16, "#22222c")
        with m.at(0.1, 0, 0.95):
            m.cyl(0.04, 0.11, "#b8202a", sides=9)


def table(m, seats):
    """Square and turned a little, with things to drink."""
    m.cyl(0.18, 0.02, "#6a5a5a", sides=14)
    m.cyl(0.04, f.TABLE - 0.03, "#6a5a5a", sides=8)
    with m.at(0, 0, f.TABLE - 0.035, turn=30):
        m.box(0.5, 0.5, 0.035, WOOD_LIGHT, bevel=0.01)
        with m.at(-0.12, 0.12, 0.035):
            m.box(0.07, 0.1, 0.12, "#d4d6dc")
        with m.at(0.12, 0.08, 0.035):
            m.cyl(0.025, 0.13, "#9fd4f0", top=0.018, sides=8)
        with m.at(-0.1, -0.14, 0.035):
            m.cyl(0.028, 0.08, "#b8202a", sides=8)
    for _ in f.around(m, 0.44, seats):
        f.chair(m, WOOD, "drink", frame="#6f3b26")


def build(m):
    opening = [(x, y - 0.85) for x, y, _ in ellipse(GLASS[0] + 0.03, GLASS[1] + 0.03)]
    edge = [(-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, D / 2), (-W / 2, D / 2)]
    m.loft([[(x, y, z) for x, y in edge] for z in (-0.1, -0.002)], FLOOR, open_ends=(True, True))
    m.pierced([[(-W / 2 + W * i / 40, -D / 2 + D * k / 28, -0.002) for i in range(41)] for k in range(29)], [opening], FLOOR)
    f.walls(m, WALL, TRIM, side=SIDE)
    m.aisle((2.86, 0.3, -0.6), (2.86, -0.85), (2.35, -0.95), (1.15, -0.2), (0.0, 0.05), (-1.15, -0.1), (-2.0, 0.1))
    # Past those who chat, and in between the chairs of the two tables.
    m.side_way("arcade", (2.2, -0.1), (2.2, 0.55))
    m.side_way("cheer", (1.18, 1.08))
    m.side_way("chat", (-0.85, -1.5))
    m.side_way("lefta", (-1.8, -0.5), (-1.8, -1.02), (-1.5, -1.6), (-1.95, -1.9))
    m.side_way("leftb", (-2.65, -0.7))
    m.side_way("rightb", (2.85, -1.4), (2.6, -1.8))
    m.side_way("rightc", (1.2, -1.2), (1.2, -1.95), (1.62, -2.05))

    with m.at(0, -0.85):
        sizes = ((2.15, 1.3), (1.65, 1.0), (1.15, 0.7), (GLASS[0] + 0.03, GLASS[1] + 0.03))
        for (rx, ry), inner, color, z in zip(sizes, sizes[1:], RINGS, (0.006, 0.01, 0.014)):
            # Close together at the edge, so that the shade by the lights stays there.
            shares = (1, 0.98, 0.9, 0.6, 0.4, 0.2, 0.1, 0)
            steps = [ellipse(inner[0] + (rx - inner[0]) * k, inner[1] + (ry - inner[1]) * k, z) for k in shares]
            ring(m, [ellipse(rx, ry), *steps], color)
            for k in range(0, 26):
                a = math.tau * (k + 0.5) / 26
                with m.at(rx * math.cos(a), ry * math.sin(a), z):
                    m.ball(0.028, "#fff3d0", scale=(1, 1, 0.5), sides=6, material="glow")
        window_in_floor(m)
    for a in (math.radians(20), math.radians(80), math.radians(140)):
        x, y = 0.78 * math.cos(a), 0.56 * math.sin(a)
        m.spot("lookDown", x, y - 0.85, 0.014, turn=math.degrees(math.atan2(-x, y)))

    with m.at(0, D / 2):
        targets(m)
    with m.at(0, 1.22):  # the fence
        with m.at(0, 0.1):
            m.box(1.9, 0.5, 0.012, "#55546a")
        f.rail(
            m,
            [(-0.85, 0.3, 0), (-0.95, -0.12, 0), (-0.3, -0.12, 0), (0.3, -0.12, 0), (0.95, -0.12, 0), (0.85, 0.3, 0)],
            "#d9dce6",
            h=0.24,
            r=0.028,
        )
    # Red's target is the one in the middle, and blue's the one on the right.
    for x, target in ((-0.42, 0), (0.42, 0.62)):
        m.spot("throw", x, 0.5, turn=180 - math.degrees(math.atan2(target - x, 1.45)))

    for x, y, turn, look, beside in (
        (
            -1.72,
            2.0,
            18,
            ("snowInvaders", "#8a1f28", "#b03038", "#4a4a52", "SNOW INVADERS", YELLOW, ""),
            0,
        ),  # without a stool in the original too
        (-2.6, 1.55, 42, ("nutsAndGears", "#2a6fa8", "#c07a1e", "#e8d8a8", "NUTS & GEARS", "#ffc23f", "#9aa02a"), -1),
        (1.72, 2.0, -18, ("coldFeet", "#4a4a9c", "#3f78c4", "#bfe0f4", "COLD FEET", "#e8f4ff", "#5fa08f"), -1),
        (2.6, 1.55, -42, ("starRun", "#8fa0b4", "#5f7f9c", "#7fa890", "STAR RUN", "#ffffff", "#8a6a9c"), 1),
    ):
        with m.at(x, y, turn=turn):
            machine(m, *look, beside)
    with m.at(-W / 2 + 0.02, 0.12, turn=90):
        drinks(m)
    m.spot("can", -2.5, 0.12, turn=-90)
    with m.at(-2.95, -0.42):
        d.bucket(m, "#4f7f94", 0.13)
        for x, color in ((-0.04, "#b8202a"), (0.05, "#9fd4f0")):
            with m.at(x, 0, 0.18, lean=x * 400):
                m.cyl(0.03, 0.1, color, sides=7)
    with m.at(-2.35, -1.3):
        table(m, (70, 160, 250, 340))
    with m.at(2.05, -1.5):
        table(m, (20, 110, 290))

    # The stairs down, on the right.
    with m.at(2.86, -0.15):
        f.hatch(m, 0.5, 1.1, ("#d9c48a", "#c0aa70", "#9a8656", "#6b5c3c", "#3c3424"))
        f.rail(m, [(-0.31, -0.55, 0), (-0.31, 0, 0), (-0.31, 0.6, 0), (0.28, 0.6, 0)], "#8f98b8", h=0.34, r=0.025)
        m.way_to("nightClub", 0, 0, 0.35)

    # Neon on the walls, loudspeakers, spotlights and their cables.
    for s in (-1, 1):
        with m.at(s * (W / 2 - 0.05), 0.5, 1.0, turn=-s * 90):
            for k in range(5):  # the grid behind it
                with m.at(-0.5 + k * 0.25, 0.03, -0.62):
                    m.box(0.015, 0.01, 1.3, "#1c2c44")
                with m.at(0, 0.03, -0.5 + k * 0.26):
                    m.box(1.1, 0.01, 0.015, "#1c2c44")
            with m.at(scale=1.7):
                neon_face(m)
        for y, z, shape, size in (
            (1.45, 1.5, neon_star, 0.2),
            (1.5, 0.95, neon_star, 0.16),
            (-0.45, 1.5, neon_sun, 0.15),
            (-0.5, 0.95, neon_star, 0.2),
            (-1.05, 1.35, neon_sun, 0.15),
            (-1.65, 1.5, neon_star, 0.2),
        ):
            with m.at(s * (W / 2 - 0.04), y, z, turn=-s * 90):
                shape(m, size)
            m.tube([(s * (W / 2 - 0.02), y, z + size), (s * (W / 2 - 0.02), y + 0.05, H)], 0.01, "#1c2c44", sides=3)
        with m.at(s * 2.3, D / 2 - 0.2, 1.32, turn=-s * 12):
            f.speaker(m, 0.55, moves=True)
        m.tube([(s * 2.35, 2.15, 1.35), (s * 2.3, 2.16, 1.0), (s * 2.4, 2.16, 0.0)], 0.014, "#8a1f28", sides=4)
        for x, turn in ((1.35, -25), (1.85, -5)):
            with m.at(s * x, D / 2 - 0.32, H - 0.02 + (x - 1.35) * 0.2):
                spotlight(m, s * turn)
                m.cyl(0.012, 0.2, "#4a5068", sides=4)
        with m.at(s * 1.6, D / 2 - 0.2, H + 0.02), m.at(-0.5, lean=90):
            m.cyl(0.02, 1.0, "#4a5068", sides=6)
    d.speaker_cable(m, [(-1.35, 1.75), (-1.2, 1.5), (-1.28, 1.35)], "#8a1f28")
    with m.at(-0.85, -1.85):
        d.chat(m)
    with m.at(1.68, 0.42):
        d.chat(m)
