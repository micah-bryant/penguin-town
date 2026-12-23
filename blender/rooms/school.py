"""Two rooms side by side, a classroom with a blackboard and a canteen, and a corridor with lockers along the front."""

import math

import decor as d
import furniture as f
from furniture import D, H, W

WALL, TRIM = "#b5654a", "#6b3226"
BONE = "#d8d0bc"
CHAIR = "#6fa9b5"
LOCKER, LOCKER_TOP = "#33504c", "#55857c"


def corridor(m):
    """Flagstones along the front, low walls toward the classroom, lockers seen from behind, and a way out at each end."""
    with m.at(0, -1.5):
        for i in range(6):
            with m.at(-W / 2 + W * (i + 0.5) / 6, 0):
                m.box(W / 6 - 0.02, 1.38, 0.014, ("#b9b6ae", "#c9c6bd")[i % 2])
    for x, w in ((-2.6, 1.3), (-0.65, 1.2)):
        with m.at(x, -0.93):
            m.box(w, 0.13, 0.26, "#8a4632")
            with m.at(z=0.26):
                m.box(w + 0.05, 0.19, 0.04, "#c08a6c")
    for s in (-1, 1):
        with m.at(s * 1.62, -2.06):
            m.box(2.75, 0.24, 0.42, LOCKER)
            with m.at(z=0.42):
                m.box(2.8, 0.28, 0.04, LOCKER_TOP)
        # Up two steps to a door, with a green sign over it.
        with m.at(s * W / 2, -1.42, turn=-s * 90):
            for k in (0, 1):
                with m.at(0, -0.12 - 0.14 * (1 - k)):
                    m.box(0.62, 0.24, 0.07 * (k + 1), "#c9a898")
            with m.at(0, -0.02, 0.14):
                m.box(0.6, 0.05, 0.98, "#e0cf9a")
                with m.at(0, -0.03, 0):
                    m.box(0.46, 0.03, 0.9, f.WOOD_DARK)
                    for z in (0.1, 0.52):
                        with m.at(0, -0.02, z):
                            m.box(0.3, 0.015, 0.3, f.WOOD)
                    with m.at(-0.17, -0.04, 0.45):
                        m.ball(0.025, f.GOLD, sides=8)
            with m.at(0, -0.06, 1.17):
                m.box(0.4, 0.06, 0.16, "#1f3a2a")
                with m.at(0, -0.035, 0.03):
                    m.box(0.35, 0.015, 0.1, "#3fc46a", material="glow")
                    with m.at(0, -0.01, 0.05):
                        arrow = [
                            (-0.09, 0),
                            (-0.03, -0.035),
                            (-0.03, -0.012),
                            (0.09, -0.012),
                            (0.09, 0.012),
                            (-0.03, 0.012),
                            (-0.03, 0.035),
                        ]
                        # Outward on either side.
                        m.slab(arrow if s < 0 else [(-x, z) for x, z in reversed(arrow)], 0.01, "#f4fff6", material="glow")


def build(m):
    f.floor(m, ("#a8693c", "#94592f", "#b5744a"), tile=0.32, planks=True)
    windows = [f.Window("left", y, 0.5, 0.75, 1.0, arch=0.3) for y in (0.9, -0.3)]
    f.walls(m, WALL, TRIM, door=(0.35, 0.6, 1.2), windows=tuple(windows))
    m.aisle((0.35, 0.9), (0.35, -0.2), (0.35, -1.45), (-1.7, -1.45), (-1.7, -0.75), (-1.7, 0.12))
    m.side_way("counter", (1.2, 1.0), (1.12, 1.35))
    m.side_way("tables", (1.2, -0.35), (2.0, -1.02))
    m.side_way("window", (1.2, 1.0), (1.4, 1.0), (2.3, 1.0), (2.2, 0.15))
    for name, x, y in (("deska", -2.35, 0.15), ("deskb", -1.05, 0.15), ("deskc", -2.35, -0.74), ("deskd", -1.05, -0.74)):
        m.side_way(name, (x, y), (x, y + 0.24))  # in between two pupils
    corridor(m)

    # The two back walls have their own colors.
    for x1, x2, color in ((-W / 2, 0.0, "#8fa39a"), (0.7, W / 2, "#737791")):
        with m.at((x1 + x2) / 2, D / 2 - 0.004):
            m.box(x2 - x1, 0.008, H, color)

    # Classroom on the left: board, teacher's desk, and desks in two columns.
    with m.at(-1.55, D / 2, 1.1):
        f.board(m, 1.7, 0.8, "#2f4a3f", "#e8f0e8", rows=5)
        with m.at(0.55, -0.045, -0.12, tilt=90):
            m.ring(0.14, 0.008, "#e8f0e8")
    with m.at(-0.45, 1.6):
        f.table(m, 0.62, 0.34, f.WOOD, leg=f.WOOD_DARK)
        with m.at(-0.15, 0, f.TABLE):
            f.books(m, 0.18, ("#d94b3a", "#3f78c4", "#e9c22f"), h=0.12)
        with m.at(0.18, 0, f.TABLE):
            m.ball(0.06, "#d9382c", sides=9)
    m.spot("teach", -1.45, 1.86)
    for i, x in enumerate((-2.35, -1.05)):
        for j, y in enumerate((0.75, -0.2)):
            with m.at(x, y):
                f.table(m, 0.95, 0.34, "#d8bf95", leg=f.METAL_DARK)
                for s in (-1, 1):
                    with m.at(s * 0.23, 0.02, f.TABLE, turn=s * 8):
                        m.box(0.16, 0.12, 0.012, (f.PAPER, "#8fb8e0", "#f0d070")[(i + j) % 3])
                    with m.at(s * 0.24, -0.3, turn=180):
                        f.chair(m, "#2b6a66", "study")
    with m.at(-2.75, D / 2):
        f.shelf(m, 0.7, 1.2, 3, f.WOOD_DARK, ("#d94b3a", "#3f78c4", "#5aa845", "#e9c22f"), per_row=4)
    # A fish skeleton hangs over the class.
    with m.at(-1.6, 1.5, H - 0.18):
        m.tube([(-0.45, 0, 0), (0.5, 0, 0)], 0.036, BONE, sides=6)
        for k in range(7):
            x, size = -0.28 + k * 0.1, 0.19 - k * 0.018
            m.tube([(x + 0.05, 0, size), (x, 0, size * 0.5), (x, 0, -size * 0.5), (x + 0.05, 0, -size)], 0.024, BONE, sides=5)
        with m.at(0.5, 0.015):
            m.slab([(0, -0.03), (0.2, -0.17), (0.12, 0), (0.2, 0.17), (0, 0.03)], 0.03, BONE)
        with m.at(-0.42, 0.04):  # a wedge of a head with its mouth open
            m.slab([(-0.36, 0.0), (-0.2, -0.02), (-0.34, -0.1), (-0.05, -0.17), (0.03, 0), (-0.02, 0.17), (-0.2, 0.13)], 0.08, BONE)
            with m.at(-0.12, -0.01, 0.06, tilt=90):
                m.cyl(0.035, 0.012, "#4a4038", sides=10)
        for x in (-0.5, 0.4):
            with m.at(x):
                m.cyl(0.006, 0.4, f.METAL_DARK, sides=4)

    # A half wall with a trophy splits the rooms.
    with m.at(0.95, 1.7):
        m.box(0.14, 1.0, 1.1, "#8a4632")
        with m.at(z=1.1):
            m.box(0.2, 1.06, 0.05, TRIM)
            with m.at(0, -0.3, 0.05):
                m.lathe([(0.08, 0), (0.03, 0.06), (0.03, 0.12), (0.13, 0.24), (0.14, 0.34), (0.1, 0.34), (0, 0.22)], f.GOLD, sides=14)

    # Canteen on the right: green tiles, round tables and a hot counter.
    with m.at(2.1, 0.685):
        m.box(2.16, 2.99, 0.012, "#cfe3cf")
        for i in range(4):
            for j in range(6):
                if (i + j) % 2:
                    with m.at(-0.81 + i * 0.54, -1.245 + j * 0.498, 0.012):
                        m.box(0.54, 0.498, 0.004, "#a8c8a8")
    for x, y in ((1.55, 0.35), (2.35, -0.5)):
        with m.at(x, y):
            f.round_table(m, 0.3, "#f2f6f4", leg=f.METAL)
            for _ in f.around(m, 0.44, (20, 140, 260)):
                f.chair(m, CHAIR, "eat")
    with m.at(2.6, 1.45, turn=-60):
        f.counter(m, 1.2, 0.36, f.METAL, "#b08a50", "#c9a468")
        for i, color in enumerate(("#e8a32e", "#d9622e", "#8ab84a")):
            with m.at(-0.36 + i * 0.36, 0, 0.36):
                m.box(0.28, 0.22, 0.03, color)
    d.staff(m, 2.9, 1.72, turn=-60)
    m.spot("order", 2.1, 1.3, turn=120)
    with m.at(1.75, D / 2, 1.25):
        f.sign(m, "WELL DONE", 0.95, 0.36, "#3f9a4a", "#f4f6c8")
    with m.at(2.75, D / 2, 1.3):
        m.ball(0.25, "#cfe8f0", scale=(1, 0.15, 1), sides=16)
        # A burger: bun, salad, meat, bun.
        for z, w, h, color in ((-0.12, 0.28, 0.05, "#d98a3a"), (-0.065, 0.3, 0.04, "#6b3c22"), (-0.02, 0.33, 0.03, "#6fae45")):
            with m.at(0, -0.06, z):
                m.box(w, 0.05, h, color, bevel=0.012)
        with m.at(0, -0.04, 0.015):
            m.lathe([(0.15, 0), (0.12, 0.08), (0, 0.11)], "#e09a42", sides=14, squash=0.3)

    # A small stage with a microphone, for who has something to say.
    with m.at(1.5, 1.78):
        m.cyl(0.42, 0.08, "#8a5a3a", sides=20)
        with m.at(z=0.08):
            m.cyl(0.39, 0.01, "#a86f48", sides=20)
        with m.at(0, -0.24, 0.09):
            d.microphone(m)
        m.spot("announce", 0, 0.02, 0.09)

    # The bench below the windows: flasks, a globe, plants and books.
    with m.at(-3.07, 0.5):
        m.box(0.24, 2.1, 0.4, "#7a5238")
        with m.at(z=0.4):
            m.box(0.28, 2.14, 0.03, "#a9b4b0")
    for i, color in enumerate(("#f0722e", "#8a5ac0", "#5aa845", "#3fb8c8")):
        with m.at(-3.07, 0.95 - i * 0.17, 0.43):
            m.lathe([(0.065, 0), (0.06, 0.05), (0.02, 0.1), (0.02, 0.16), (0, 0.16)], color, sides=9)
    with m.at(-3.05, 0.05, 0.43):
        m.cyl(0.06, 0.02, f.WOOD, sides=10)
        with m.at(z=0.14):
            m.ball(
                0.12, lambda face: "#5aa845" if math.sin(face.normal.x * 5) * math.cos(face.normal.z * 4) > 0.25 else "#3f9fd8", sides=12
            )
    with m.at(-3.07, -0.1, 0.43):
        d.fern(m, 0.26, pot="#b8603f")
    with m.at(-3.07, -0.38, 0.43, turn=90):
        f.books(m, 0.26, ("#d94b3a", "#3f78c4", "#5aa845", "#e9c22f"))
    # On the walls: a clock, a map and flags for the team.
    with m.at(0.35, D / 2, 1.5):
        d.clock(m)
    with m.at(-0.32, D / 2, 1.25):
        d.poster(m, 0.5, 0.42, "#bfe0ee", "hills", border=f.WOOD_DARK)
    d.bunting(m, (1.05, 2.1, 1.82), (3.15, 2.1, 1.82), ("#3f9a4a", "#f4f6c8", "#e9c22f"))
    with m.at(W / 2, -0.1, 1.2, turn=-90):
        d.poster(m, 0.5, 0.6, "#f4e6b0", "penguin", color="#3f9a4a")
    with m.at(-W / 2, -0.88, 1.25, turn=90):
        d.poster(m, 0.4, 0.48, "#e8e0c8", "fish", color="#4f8a9a")
    with m.at(0.95, 1.2, 0.85, tilt=90):
        m.cyl(0.1, 0.02, "#3f9a4a", sides=12)
        with m.at(z=0.02):
            f.star(m, 0.07, f.GOLD)
    # Schoolbags, books, glasses and trays.
    for x, y, turn, color, pocket in (
        (-2.95, -0.72, 20, "#d94b3a", "#f0c42f"),
        (-0.42, 0.42, -15, "#3f78c4", "#f4f4f4"),
        (0.0, 1.45, 35, "#8a5ac0", "#f07ab8"),
        (0.72, 1.75, 0, "#3f9a4a", "#e9c22f"),
    ):
        with m.at(x, y, turn=turn, scale=0.65):
            d.backpack(m, color, pocket)
    for x, y in ((-1.05, -0.2),):
        with m.at(x, y + 0.08, f.TABLE):
            d.book_pile(m, ("#e9c22f", "#5aa845", "#d94b3a"), 3)
    for x, y in ((1.55, 0.35), (2.35, -0.5)):
        for a in (0.5, 2.6, 4.7):
            with m.at(x + 0.17 * math.sin(a), y - 0.17 * math.cos(a), f.TABLE):
                m.lathe([(0.025, 0), (0.035, 0.1), (0, 0.11)], ("#3f78c4", "#e0564a", "#f0c42f")[int(a) % 3], sides=8)
    with m.at(0.02, 1.9):
        d.bucket(m, "#4f8a84", 0.11)
        with m.at(z=0.16):
            m.ball(0.08, f.PAPER, sides=6)
    for x, y in ((-2.9, -1.3), (0.1, 0.9)):
        with m.at(x, y):
            d.papers(m, seed=2)
    with m.at(2.95, 0.55):
        d.fern(m, 0.4, pot="#b8603f")
    with m.at(1.7, -1.5):
        d.chat(m)
