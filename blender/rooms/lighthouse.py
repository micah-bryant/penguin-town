"""Inside the lighthouse: a small stage, folding chairs, and stairs to a balcony with a telescope."""

import math

import decor as d
import furniture as f
from furniture import D, H, W

from models import guitar

WALL, WALL_DARK = "#8f8a94", "#4a4650"
RED = "#7a2430"
IRON = "#5c5a66"
SAND = "#dccf9a"
UP = 1.12
STAGE = 0.3


def grand_piano(m):
    """Keys toward -Y, with the spot of the player in front of them."""
    wood = "#8a5346"
    body = [(-0.36, -0.2), (0.36, -0.2), (0.36, 0.1), (0.2, 0.32), (-0.05, 0.42), (-0.26, 0.4), (-0.36, 0.25)]
    for x, y in ((-0.28, -0.12), (0.28, -0.12), (-0.15, 0.3)):
        with m.at(x, y):
            m.cyl(0.025, 0.2, "#5f362c", sides=6)
    m.loft([[(x, y, z) for x, y in body] for z in (0.2, 0.32)], wood)
    m.loft([[(x * 0.88, y * 0.88 + 0.01, z) for x, y in body] for z in (0.32, 0.324)], "#3a2420")
    with m.at(0, -0.26, 0.2):
        m.box(0.72, 0.14, 0.05, wood)
        with m.at(0, 0, 0.05):
            m.box(0.64, 0.11, 0.012, "#f7f4ea")
            for i in range(9):
                if i % 7 not in (2, 6):
                    with m.at(-0.28 + i * 0.07, 0.02, 0.012):
                        m.box(0.028, 0.06, 0.01, "#1c1a20")
    # The lid, propped open toward the audience.
    with m.at(-0.36, 0, 0.33, lean=-52), m.at(0.36):
        m.loft([[(x, y, z) for x, y in body[2:] + body[:2]] for z in (0, 0.025)], "#9c6352")
    m.tube([(0.2, 0.05, 0.32), (0.02, 0.05, 0.75)], 0.012, f.GOLD, sides=4)
    with m.at(0, -0.02, 0.34, tilt=-15):
        m.box(0.2, 0.01, 0.13, f.PAPER)
    with m.at(0, -0.56):
        f.stool(m, "#a3604f", "play", turn=180, leg="#5f362c")


def buoy(m):
    m.lathe([(0.1, 0), (0.17, 0.06), (0.17, 0.2), (0.05, 0.42), (0, 0.42)], "#1e8a45", sides=14)
    with m.at(z=0.12):
        m.ring(0.18, 0.04, "#146432")
    with m.at(z=0.42):
        m.cyl(0.075, 0.05, "#146432", sides=10)


def drums(m):
    with m.at(0, 0, 0.16, tilt=90):
        m.cyl(0.17, 0.2, "#c8323a", sides=16)
        with m.at(z=0.2):
            m.cyl(0.15, 0.01, "#3a1f55", sides=16)
    for x, z, r in ((-0.26, 0.22, 0.1), (0.26, 0.22, 0.1), (-0.13, 0.36, 0.08), (0.13, 0.36, 0.08)):
        with m.at(x, 0.05, 0):
            m.cyl(0.012, z, f.METAL, sides=5)
            with m.at(z=z):
                m.cyl(r, 0.09, "#c8323a", sides=12)
                with m.at(z=0.09):
                    m.cyl(r * 0.92, 0.006, "#f4efe6", sides=12)
    for x in (-0.42, 0.42):
        with m.at(x, 0.1, 0):
            m.cyl(0.01, 0.5, f.METAL, sides=5)
            with m.at(z=0.5):
                m.cyl(0.13, 0.012, f.GOLD, sides=14)


def build(m):
    f.floor(m, (SAND,), tile=W)
    f.walls(m, WALL, WALL_DARK, door=(-0.7, 0.55, 0.95), side=RED, h=H + 0.25)
    m.aisle(
        (-0.7, 0.85),
        (-0.2, 0.2),
        (-0.25, -0.35),
        (0.07, -0.75),
        (0.3, -1.55),
        (1.95, -1.55),
        (2.35, -0.95),
        (2.35, -0.62, 0.1),
        (2.35, 0.75, UP),
        (2.35, 1.75, UP),
        (-1.6, 1.75, UP),
    )

    # The front door, standing open against the wall.
    with m.at(-1.28, D / 2 - 0.1):
        arch = [(0.26 * math.cos(a), 0.68 + 0.26 * math.sin(a)) for a in (math.pi * k / 8 for k in range(9))]
        m.slab([(-0.26, 0), (0.26, 0), *arch], 0.06, "#c79a5b")
        with m.at(0, -0.005, 0.62, tilt=90):
            m.ring(0.1, 0.02, f.GOLD)
            m.cyl(0.1, 0.01, "#9fdcf4", sides=14, material="glow")

    # Stairs on the right, up to a balcony along the back wall.
    with m.at(2.35, -0.65):
        f.steps(m, 0.72, 10, UP / 10, 0.15, IRON, edge="#44424e")
    for x in (1.96, 2.74):
        points = [(x, -0.6 + k * 0.39, k * UP / 4) for k in range(5)]
        f.rail(m, points, "#2f2d38", h=0.3, r=0.018)
    with m.at(0.1, 1.75, UP - 0.06):
        m.box(6.0, 0.85, 0.06, IRON)
    with m.at(2.35, 1.08, UP - 0.064):
        m.box(0.8, 0.56, 0.06, IRON)
    f.rail(m, [(2.8, 1.36, UP), (3.08, 1.36, UP)], "#2f2d38", h=0.3, r=0.018)
    f.rail(m, [(-2.9 + k * 0.6, 1.36, UP) for k in range(9)], "#2f2d38", h=0.3, r=0.018)
    with m.at(-1.9, 1.75, UP):
        for k in range(3):
            a = 2 * math.pi * k / 3
            m.tube([(0, 0, 0.36), (0.14 * math.cos(a), 0.14 * math.sin(a), 0)], 0.014, f.WOOD, sides=5)
        with m.at(0, 0, 0.4, tilt=70), m.at(z=-0.2):
            m.cyl(0.045, 0.5, f.GOLD, top=0.065, sides=10)
    m.spot("lookout", -1.55, 1.75, UP, turn=-90)
    # A hatch with a ladder, up to the lamp room.
    with m.at(2.85, 1.9, UP):
        for s in (-1, 1):
            with m.at(s * 0.16):
                m.cyl(0.025, 1.0, f.GOLD, sides=6)
        for i in range(5):
            with m.at(-0.16, 0, 0.14 + i * 0.18, lean=90):
                m.cyl(0.018, 0.32, f.GOLD, sides=5)
    m.way_to("beacon", 2.85, 1.9, UP + 0.6)
    m.spot("lookout", 0.5, 1.75, UP, turn=180)
    for x in (-2.5, 0.5, 1.6):
        with m.at(x, D / 2, UP + 0.45, tilt=90):
            m.ring(0.2, 0.035, f.GOLD)
            m.cyl(0.19, 0.02, "#9fdcf4", sides=16, material="glow")

    # The stage, front left.
    front = [(-W / 2 + 2.05 * math.cos(a), -0.1 + 1.25 * math.sin(a)) for a in (math.radians(-90 + 15 * k) for k in range(13))]
    m.loft([[(x, y, z) for x, y in front] for z in (0, STAGE - 0.03)], "#1f4a86")
    m.loft([[(x + 0.02, y * 1.01, z) for x, y in front] for z in (STAGE - 0.03, STAGE)], "#6e727c")
    for x, y, turn in ((-1.55, 1.08, 149), (-2.45, -1.64, 0)):
        with m.at(x, y, turn=turn):
            f.steps(m, 0.55, 3, (STAGE - 0.004) / 3, 0.13, "#d9b98a", edge="#b08a58")
    m.side_way("seatsa", (0.55, -0.75))
    m.side_way("seatsb", (0.3, 0.15))
    m.side_way("seatsc", (1.8, -1.2), (1.8, -0.55), (1.45, -0.53))
    m.stairs("back", (-1.28, 1.28), (-1.42, 1.18, STAGE / 2), (-1.72, 0.96, STAGE))
    m.stairs("front", (-0.1, -2.05), (-2.45, -2.0), (-2.45, -1.72, STAGE / 2), (-2.45, -1.3, STAGE))
    with m.at(-2.35, 0.3, STAGE, turn=30):
        drums(m)
    with m.at(-2.5, 0.58, STAGE):  # the drummer stands higher, to reach them
        m.cyl(0.21, 0.12, "#8a3a50", sides=14)
        m.spot("drum", z=0.12, turn=30)
    # Loudspeakers on tall poles at the back of the stage and by the crates, with red cables winding up them, and one below.
    with m.at(-2.95, -0.75, STAGE, turn=60):
        f.speaker(m, 0.6)
    for x, y, z, turn, high in ((-3.0, 0.92, STAGE, 40, 0.55), (0.02, 1.32, 0, 10, 0.47)):
        with m.at(x, y, z, turn=turn):
            m.box(0.24, 0.24, 0.03, f.METAL_DARK)
            m.cyl(0.03, high, f.METAL_DARK, sides=6)
            coil = [(0.05 * math.cos(k * 1.6), 0.05 * math.sin(k * 1.6), high * k / 12) for k in range(13)]
            m.tube(coil, 0.012, "#c8323a", sides=3)
            with m.at(z=high):
                f.speaker(m, 0.42)
    with m.at(-1.75, -0.45, STAGE):
        d.microphone(m)
    m.spot("sing", -1.9, -0.37, STAGE, turn=50)
    with m.at(-0.9, -1.15, turn=12):
        grand_piano(m)

    # Folding chairs for the audience.
    for x, y in ((0.75, 0.1), (0.95, -0.5), (0.8, -1.1), (1.45, -0.2), (1.5, -0.85)):
        with m.at(x, y, turn=-80):
            f.chair(m, "#6c6a78", "watch", frame="#44424e")

    for x, y in ((-0.55, -0.3), (-0.75, 0.3)):  # those who dance to it
        m.spot("dance", x, y, turn=-80)

    # Crates, barrels, a ship's wheel and bottles under the balcony.
    for x, size in ((0.45, 0.5), (1.1, 0.42)):
        with m.at(x, 1.85):
            f.crate(m, size)
    with m.at(0.62, 1.85, 0.42, lean=-90):  # a bottle on its side with a little boat in it
        m.lathe([(0.1, 0), (0.12, 0.04), (0.12, 0.22), (0.04, 0.3), (0.04, 0.38), (0, 0.38)], "#a9dce8", sides=12)
        with m.at(z=0.38):
            m.cyl(0.035, 0.06, f.WOOD_LIGHT, sides=8)
    # A trunk with a horn in it.
    with m.at(1.6, 0.75, turn=-15):
        m.box(0.46, 0.32, 0.24, "#1f3f78")
        with m.at(0.06, 0, 0.2, lean=15):
            m.lathe([(0.03, 0), (0.05, 0.12), (0.15, 0.24), (0.11, 0.24), (0, 0.14)], "#f2cf2e", sides=14)
        m.tube([(-0.14, 0, 0.2), (-0.2, 0, 0.5)], 0.02, "#c8323a", sides=5)
    for x, color, mark in ((-0.5, "#7fc4ea", "#f4f8ff"), (2.45, "#4f9fd0", "#f2c42e")):
        with m.at(x, D / 2, UP + 0.55):
            f.frame(m, 0.55, 0.42, f.GOLD, color, mark)
    with m.at(1.68, 1.2, 0.42, tilt=78):
        m.ring(0.26, 0.035, f.WOOD)
        for k in range(4):
            with m.at(0, 0, 0.035, turn=k * 45):
                m.box(0.78, 0.04, 0.04, f.WOOD)
    for x, z in ((-0.12, 0), (1.1, 0.25)):
        with m.at(x, 1.85, z):
            buoy(m)
    with m.at(W / 2, -1.3, 1.1, turn=-90):
        f.frame(m, 0.9, 0.6, f.GOLD, "#7fc4ea", "#f4f8ff")
    with m.at(-W / 2, -0.9, 1.3, turn=90):
        f.frame(m, 0.7, 0.55, f.GOLD, "#d8c48a", "#8a6a3a")

    # The rest of the band brings its own instruments. One guitar waits on a stand.
    m.spot("guitar", -1.55, 0.4, STAGE, turn=60)
    m.spot("guitar", -2.75, -0.35, STAGE, turn=25)
    m.spot("tuba", -2.3, -0.88, STAGE, turn=30)
    m.spot("maracas", -1.72, 0.76, STAGE, turn=40)
    with m.at(-2.95, 0.25, STAGE + 0.12, turn=60), m.at(lean=-70, scale=0.65):
        guitar.build(m)
    with m.at(-2.3, 0.3, STAGE):
        f.rug(m, 0.5, 0.42, "#8a3a50", "#c9a24a")
    with m.at(-1.5, -0.75, STAGE, turn=40):
        f.speaker(m, 0.28)
    with m.at(0, 0, STAGE):
        d.speaker_cable(m, [(-1.6, -0.72), (-2.0, -0.6), (-2.1, -0.1), (-2.9, -0.65)], "#c8323a")
        d.speaker_cable(m, [(-2.9, 0.8), (-2.05, 0.75), (-1.8, 0.1), (-1.75, -0.4)])
    f.string_lights(m, [(-2.95, 1.3, 1.08), (-1.4, 1.3, 1.1), (0.3, 1.3, 1.1), (1.9, 1.3, 1.08)], ("#ffd84a", "#f07a4a", "#5fe0d0"))

    # From the sea: a net with floats, a life ring, an anchor, ropes, barrels and lanterns.
    for i in range(7):
        for s in (-1, 1):
            x = 1.35 + i * 0.09
            m.tube([(x - s * 0.27, D / 2 - 0.05, 0.3), (x + s * 0.27, D / 2 - 0.05, 0.95)], 0.008, "#c9a868", sides=3)
    for x, z, color in ((1.3, 0.85, "#d9382c"), (1.75, 0.6, "#f5c32f"), (1.95, 0.9, "#f4f4f4")):
        with m.at(x, D / 2 - 0.1, z):
            m.ball(0.06, color, sides=8)
    with m.at(-2.15, D / 2, 0.42):
        d.life_ring(m)
    with m.at(3.0, -1.75, turn=-60, tilt=-12):
        m.cyl(0.03, 0.75, f.METAL_DARK, sides=7)
        m.tube([(-0.28, 0, 0.26), (-0.18, 0, 0.06), (0, 0, 0), (0.18, 0, 0.06), (0.28, 0, 0.26)], 0.035, f.METAL_DARK, sides=7)
        with m.at(-0.16, 0, 0.6, lean=90):
            m.cyl(0.022, 0.32, f.METAL_DARK, sides=6)
        with m.at(0, 0, 0.8, tilt=90):
            m.ring(0.06, 0.018, f.METAL_DARK)
    for x, y in ((0.35, 1.35), (2.75, -2.0)):
        with m.at(x, y):
            d.rope(m)
    for x, y, color in ((-1.75, 1.95, f.WOOD), (1.5, 1.3, "#7a4a2c")):
        with m.at(x, y):
            d.barrel(m, color)
    for x in (-0.25, 0.95):
        with m.at(x, 1.42, UP - 0.36):
            m.cyl(0.006, 0.32, f.METAL_DARK, sides=4)
            d.lantern(m)
    with m.at(1.6, 0.58, 0.14, turn=-15):
        f.sign(m, "MUSIC", 0.4, 0.16, "#1f3f78", "#f4e6b0", size=0.08)
    # Pictures of ships and captains, a map and a mat.
    for s, y, z, kind, color, sky in (
        (-1, 0.35, 1.55, "penguin", "#22262e", "#e6d3a0"),
        (-1, 1.35, 1.6, "boat", "", "#9fdcf0"),
        (1, -0.35, 1.5, "fish", "#d9a83a", "#cfe4ee"),
        (1, 0.7, 1.65, "penguin", "#b8323a", "#d8e4c8"),
    ):
        with m.at(s * W / 2, y, z, turn=-s * 90):
            d.poster(m, 0.6, 0.55, sky, kind, color=color)
    with m.at(-1.2, D / 2, UP + 0.55):
        f.frame(m, 0.6, 0.42, f.WOOD_DARK, "#e6d3a0")
        for x, z in ((-0.17, -0.08), (-0.08, 0.02), (0.04, -0.03), (0.15, 0.08)):
            with m.at(x, -0.05, z):
                m.ball(0.02, "#b8323a", scale=(1, 0.3, 1), sides=6)
    with m.at(-0.7, 1.6, 0.004):
        m.box(0.6, 0.36, 0.014, "#7f9a5a")
    # A small table with drinks for the audience.
    with m.at(1.62, 0.3):
        f.round_table(m, 0.2, f.WOOD_LIGHT, leg=f.WOOD_DARK)
        for x in (-0.07, 0.08):
            with m.at(x, 0.02, f.TABLE):
                f.cup(m)
    with m.at(0.27, -0.35):
        d.chat(m)
