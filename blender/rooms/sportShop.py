"""Lavender walls, a wide sandy floor, gear on the back wall and the till on the right."""

import math

import decor as d
import furniture as f
from furniture import D, H, W

WALL, TRIM = "#a5a3de", "#6b6aa8"
GEAR = ("#d9482f", "#f0c42f", "#3f78c4", "#4e9a46", "#e8822e")


def surfboard(m, color, stripe):
    outline = [(0.13 * math.sin(math.pi * t) ** 0.7, t) for t in (k / 9 for k in range(1, 9))]
    points = [(0, 0), *((x, z * 1.15) for x, z in outline), (0, 1.15), *((-x, z * 1.15) for x, z in outline[::-1])]
    m.slab(points, 0.04, color)
    with m.at(0, -0.005, 0.1):
        m.box(0.035, 0.01, 0.95, stripe)


def snowboard(m, color, stripe):
    """Stands upright on the origin, facing -Y."""
    ends = [(0.085 * math.cos(t), math.sin(t) * 0.085) for t in (math.pi * k / 5 for k in range(6))]
    m.slab([*((x, 0.67 + z) for x, z in ends), *((-x, 0.085 - z) for x, z in ends)], 0.03, color)
    for z in (0.2, 0.5):
        with m.at(0, -0.005, z):
            m.box(0.12, 0.01, 0.06, stripe)


def boards_on_a_pole(m):
    """Snowboards that fan out from a pole before the back wall, with the shop's emblem on top and boots at its foot."""
    m.box(0.72, 0.26, 0.1, "#4a4658")
    m.cyl(0.025, 1.6, f.METAL_DARK, sides=8)
    for i, color in enumerate(("#3f78c4", "#e8822e", "#4e9a46", "#d9482f", "#f0c42f")):
        with m.at(0, -0.07 - 0.03 * (i % 2), 0.56 + i * 0.19, lean=86 - i * 5), m.at(z=-0.378):
            snowboard(m, color, "#f4efe6")
    with m.at(0, -0.06, 1.65, tilt=90):
        m.cyl(0.21, 0.03, "#3a2c22", sides=20)
        with m.at(z=0.03):
            f.star(m, 0.18, "#f0a83c")
    for i in range(4):
        with m.at(-0.27 + i * 0.18, -0.03, 0.1, turn=8 * (-1) ** i):
            d.boot(m, ("#a8402e", "#a8402e", "#4e9a46", "#5fb0e0")[i])


def mannequin(m, shirt):
    """Stands on the origin, facing -Y. What it wears is added by whoever uses it."""
    m.cyl(0.1, 0.02, f.METAL, sides=10)
    with m.at(z=0.19):
        m.ball(0.12, "#33333d", scale=(1, 0.9, 1.35), sides=10)
    with m.at(0, -0.035, 0.16):
        m.ball(0.1, "#f7f7f7", scale=(0.9, 0.85, 1.15), sides=8)
    m.lathe([(0.115, 0.08), (0.137, 0.13), (0.128, 0.21), (0.085, 0.28), (0, 0.28)], shirt, sides=10)
    with m.at(0, -0.02, 0.33):
        m.ball(0.08, "#33333d", scale=(1, 1, 0.95), sides=10)
    with m.at(0, -0.1, 0.32):
        m.ball(0.04, "#f0972e", scale=(1, 1.1, 0.5), sides=8)
    for s in (-1, 1):
        with m.at(s * 0.03, -0.082, 0.36):
            m.ball(0.022, "#ffffff", sides=6)


def fitting_rooms(m):
    """Three of them side by side, open toward -Y: the game hangs the curtains, which move, with the sizes of
    FITTING_ROOMS in src/render/roomParts.ts. Two mannequins stand on top, and helmets hang at the side."""
    wide, deep, high = 1.8, 0.33, 1.5
    with m.at(0, deep):
        m.box(wide, 0.02, high, "#4a3a3c")
    for x, w in ((-0.9, 0.04), (-0.3, 0.04), (0.3, 0.04), (0.9, 0.04)):
        with m.at(x, deep / 2):
            m.box(w, deep, high, "#9c8272")
    with m.at(0, deep / 2 - 0.03, high):
        m.box(wide + 0.06, deep + 0.08, 0.04, "#dfe8f2")
    with m.at(-0.08, -0.06, high):
        f.sign(m, "TRY IT ON", 1.7, 0.27, "#e8872e", "#fff2c8", size=0.13)
    with m.at(0.42, 0.13, high + 0.04):
        mannequin(m, "#2f62c0")
        # A player in the shop's blue, with a helmet and a stick.
        for s in (-1, 1):
            with m.at(s * 0.03, -0.13, 0.16):
                m.box(0.04, 0.02, 0.07, "#ffffff")
        with m.at(0, 0, 0.37):
            m.ball(0.085, "#f4f4f8", scale=(1, 1, 0.7), sides=10)
        with m.at(-0.16, -0.02):
            m.box(0.02, 0.02, 0.36, f.WOOD_LIGHT)
            m.box(0.11, 0.025, 0.04, f.WOOD_LIGHT)
    with m.at(0.72, 0.13, high + 0.04):
        mannequin(m, "#d9382c")
        # A cheerleader with a skirt and pompoms.
        m.lathe([(0.17, 0.07), (0.13, 0.14), (0, 0.14)], "#d9382c", sides=10)
        for x, z in ((-0.15, 0.17), (0.16, 0.34)):
            with m.at(x, -0.05, z):
                m.ball(0.06, "#f0972e", sides=8)
    with m.at(0.57, -0.06, high + 0.17, tilt=-15, lean=20):
        m.box(0.15, 0.012, 0.11, "#f5d020")
    with m.at(-0.92, deep / 2, 0.68, turn=-90):
        m.box(0.13, 0.06, 0.3, "#5b78c8")
        for z in (0.05, 0.13, 0.21):
            with m.at(0, -0.035, z):
                m.box(0.17, 0.02, 0.05, "#2c2c34")
        with m.at(0, -0.04, 0.38):
            m.ball(0.08, "#3f5fae", sides=10)
            with m.at(0, -0.055):
                m.box(0.13, 0.05, 0.055, "#f0722e")
            with m.at(z=0.03):
                m.ball(0.09, "#eef1f6", scale=(1, 1, 0.75), sides=10)
    for x in (-0.64, -0.04):
        m.spot("change", x, -0.45)


def test_sled(m):
    """A yellow sled on a stand, with a wheel and a red seat, facing -Y."""
    yellow = "#f8c234"
    m.cyl(0.17, 0.03, f.METAL_DARK, sides=12)
    m.cyl(0.04, 0.1, f.METAL, sides=8)
    with m.at(z=0.08):
        m.box(0.34, 0.6, 0.025, "#b9c2cc")
    with m.at(z=0.105):
        m.box(0.32, 0.64, 0.05, yellow)
        for s in (-1, 1):
            with m.at(s * 0.17 + 0.025, turn=90):
                m.slab(
                    [(-0.38, 0.09), (-0.33, 0.01), (0.3, 0), (0.36, 0.05), (0.37, 0.19), (0.28, 0.22), (-0.3, 0.17)],
                    0.05,
                    yellow,
                    back_face=True,
                )
        with m.at(0, -0.3, 0.07):
            m.ball(0.19, yellow, scale=(1, 0.65, 0.5), sides=14)
        with m.at(0, 0.31, 0.02, tilt=-12):
            m.box(0.3, 0.05, 0.24, yellow)
        with m.at(0, 0.27, 0.05, tilt=-12):
            m.box(0.24, 0.03, 0.18, "#a8302a")
        with m.at(0, 0.12, 0.05):
            m.box(0.26, 0.3, 0.035, "#a8302a")
        m.tube([(0, -0.27, 0.1), (0, -0.085, 0.21)], 0.018, f.METAL_DARK, sides=6)
        with m.at(0, -0.08, 0.2, tilt=-50):
            m.ring(0.085, 0.014, "#3f6f5a")
            m.box(0.16, 0.025, 0.015, "#3f6f5a")
        m.spot("sled", 0, 0.12, 0.085)


def big_tube(m):
    """A ring as round as a sledder's tube is, with a bottom to sit on."""
    around = [math.pi * 2 * k / 9 for k in range(9)]
    profile = [(0.3 + 0.115 * math.cos(a), 0.11 + 0.11 * math.sin(a)) for a in [*around, 0]]
    m.lathe(profile, "#d9382c", sides=22, open_ends=(True, True))
    m.cyl(0.2, 0.08, "#a82a24", sides=16)
    for a in range(0, 360, 60):  # its seams
        with m.at(turn=a), m.at(0.3, 0, 0.212):
            m.box(0.07, 0.01, 0.01, "#a82a24")


def bike(m):
    """An exercise bike facing -Y, with the spot of its rider."""
    white, dark = "#e9e9ef", "#2c2c34"
    for y in (-0.26, 0.24):
        with m.at(0, y):
            m.box(0.3, 0.06, 0.03, dark)
    with m.at(0, -0.02, 0.03):
        m.box(0.1, 0.5, 0.05, white)
    with m.at(0.05, -0.16, 0.17, lean=-90), m.at(z=-0.05):
        m.cyl(0.13, 0.1, white, sides=18)
        for z in (-0.006, 0.1):
            with m.at(z=z):
                m.cyl(0.06, 0.006, "#d9482f", sides=10)
    with m.at(0, 0.12, 0.05):
        m.cyl(0.03, 0.1, white, sides=8)
        with m.at(z=0.08):
            m.box(0.15, 0.17, 0.04, dark, bevel=0.015)
    m.tube([(0, -0.18, 0.1), (0, -0.28, 0.38)], 0.025, white, sides=6)
    with m.at(0, -0.28, 0.38, tilt=-35):
        m.box(0.16, 0.03, 0.12, dark)
    m.tube([(-0.16, -0.16, 0.36), (-0.1, -0.27, 0.36), (0.1, -0.27, 0.36), (0.16, -0.16, 0.36)], 0.015, dark, sides=5)
    m.spot("ride", 0, 0.1, 0.17)


def build(m):
    f.floor(m, ("#e2c48a",), tile=W)
    f.walls(m, WALL, TRIM, door=(1.7, 0.6, 1.2))
    # Round the rug, between those who shoot hoops at the back and whoever stands in the middle.
    m.aisle((1.6, 0.95), (1.3, 0.2), (0, -0.1), (-1.4, 0.2), (-1.6, -0.7), (-1.4, -1.4), (0, -1.4), (1.2, -1.1), (1.3, 0.2))
    m.side_way("bikes", (1.6, -1.2), (2.42, -1.2))
    m.side_way("sled", (-2.2, -0.25))
    with m.at(-0.1, -0.25):
        f.rug(m, 2.0, 1.35, "#efd9a6", "#e8cd92")

    with m.at(-2.5, 1.15, turn=65):
        fitting_rooms(m)
    # Back wall: coats on two rails, snowboards, surfboards and a hoop.
    with m.at(-1.7, D / 2):
        f.clothes_rail(m, 0.66, ("#3f5fae", "#3f78c4", "#a8402e"), h=1.0)
        with m.at(0, -0.06):
            f.clothes_rail(m, 0.5, ("#e0b52f", "#d650a8"), h=0.52)
    with m.at(-0.95, 2.03):
        boards_on_a_pole(m)
    for i, (color, stripe) in enumerate((("#f08aa8", "#ffffff"), ("#f5d83a", "#e8822e"), ("#d9382c", "#f5c32f"))):
        with m.at(-0.35 + i * 0.36, D / 2 - 0.09, 0.05, tilt=-3):
            surfboard(m, color, stripe)
    with m.at(0.0, D / 2, 1.45):
        with m.at(0, -0.03):
            m.box(0.66, 0.06, 0.42, "#f7f7f7", bevel=0.02)
        with m.at(0, -0.065, 0.1):
            m.box(0.28, 0.01, 0.19, "#d9382c")
            with m.at(0, -0.004, 0.025):
                m.box(0.23, 0.01, 0.14, "#f7f7f7")
        with m.at(0, -0.085, 0.03):
            m.box(0.1, 0.06, 0.03, "#a8402e")
        # Where HOOP is in src/sim/hoops.ts, as are those who shoot at it.
        with m.at(0, -0.25, 0.04):
            m.ring(0.14, 0.012, "#e8622e")
            for k in range(8):
                a = math.pi * k / 4
                m.tube(
                    [(0.14 * math.cos(a), 0.14 * math.sin(a), 0), (0.08 * math.cos(a + 0.4), 0.08 * math.sin(a + 0.4), -0.16)],
                    0.005,
                    "#ffffff",
                    sides=3,
                )
    for x in (-0.27, 0.27):
        m.spot("hoops", x, 0.62, turn=180)
    m.spot("browse", -1.55, 1.5, turn=180)
    m.spot("browse", -0.95, 1.45, turn=180)
    m.spot("browse", 1.0, 1.5, turn=180)
    with m.at(2.6, D / 2, 1.1):
        f.frame(m, 0.5, 0.65, "#2f78a8", "#5fc0e0", "#f5d83a")

    # Right: till, exercise bikes and a ball.
    with m.at(2.45, 0.55, turn=-90):
        f.counter(m, 1.1, 0.36, "#c9a27a", "#9a6a48", "#ad7c58")
        with m.at(0.25, 0, 0.36):
            f.register(m, "#d8d8e2")
    d.staff(m, 2.85, 0.55, turn=-90)
    m.spot("order", 2.0, 0.72, turn=90)
    m.spot("order", 2.0, 0.3, turn=90)
    for y in (-0.8, -1.6):
        with m.at(2.4, y, turn=-90, scale=0.8):
            bike(m)
    with m.at(2.85, -0.25, 0.13):
        m.ball(0.14, "#c93a78", sides=14)

    # Left front: a sled to try, a tube to sit in, and lamps in a row over the fitting rooms.
    with m.at(-2.65, -0.6, turn=60):
        test_sled(m)
    with m.at(-2.35, -1.65):
        big_tube(m)
    m.spot("sit", -2.35, -1.65, 0.08, turn=35)
    for x, y, color in ((-2.91, 0.46, "#e0643a"), (-2.76, 0.78, "#e0643a"), (-2.61, 1.1, "#e0643a"), (2.45, 0.45, "#f2d65a")):
        with m.at(x, y, H):
            f.hanging_lamp(m, 0.18, color, size=0.1 if x < 0 else 0.12)
    # A loudspeaker above the sled.
    with m.at(-W / 2 + 0.12, -0.1, 1.42, turn=70):
        m.box(0.24, 0.24, 0.03, f.METAL)
        with m.at(z=0.03):
            f.speaker(m, 0.36)
    # Back: skis by the door and flags above them.
    for i in range(3):
        with m.at(0.82 + i * 0.2, 2.0):
            d.skis(m, GEAR[(i * 2 + 1) % 5])
    d.bunting(m, (0.4, 2.1, 1.88), (3.1, 2.1, 1.88), GEAR)
    # Right: cups on a shelf and a portrait of the champion.
    with m.at(W / 2, 0.55, 1.2, turn=-90):
        d.wall_shelf(m, 0.9, ("#c9a27a",))
        for x, size in ((-0.28, 0.24), (0, 0.32), (0.28, 0.2)):
            with m.at(x, -0.08, 0.03):
                d.trophy(m, size)
    with m.at(W / 2, -1.2, 1.15, turn=-90):
        d.poster(m, 0.6, 0.75, "#f4e6b0", "penguin", color="#d9482f")
    with m.at(1.7, D / 2, 1.5):
        f.sign(m, "EXIT", 0.44, 0.15, "#1f9a3a", "#eaffea", glow=True)
    # On the floor: weights, a basket of balls, parcels, a kit bag and a mat.
    for i in range(4):
        with m.at(0.35 + i * 0.24, -1.95):
            with m.at(-0.08, 0, 0.06, lean=90):
                m.cyl(0.015, 0.16, f.METAL, sides=5)
            for x in (-0.09, 0.06):
                with m.at(x, 0, 0.06, lean=90):
                    m.cyl(0.06, 0.04, GEAR[i], sides=10)
    with m.at(1.7, -1.9):
        m.lathe([(0.17, 0), (0.22, 0.24), (0.2, 0.24), (0, 0.1)], "#b98350", sides=14)
        for i, color in enumerate(("#f0722e", "#f4f4f4", "#5aa845", "#f5d83a")):
            with m.at(0.09 * math.cos(i * 1.6), 0.09 * math.sin(i * 1.6), 0.24 + 0.02 * i):
                m.ball(0.085, color, sides=10)
    with m.at(-2.93, -1.15):
        d.boxes(m, size=0.24)
    with m.at(0.62, 2.0):
        d.backpack(m, "#3f78c4", "#f0c42f")
    with m.at(1.7, 1.8, 0.004):
        m.box(0.62, 0.32, 0.012, "#6b6aa8")
    with m.at(2.45, 0.25, 0.36):
        d.papers(m)
    for x, y in ((-0.75, -1.85), (0.05, -0.75)):
        with m.at(x, y):
            d.chat(m)
