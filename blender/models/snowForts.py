"""Two forts built of snow, with flags and a pile of snowballs between them, below a tower with a clock."""

import math

from lib import SNOW

from models import pineTree

SHADE, HOLLOW = "#c9d8ee", "#8fa4c8"
BRICK, PLASTER, ROOF = "#a8523f", "#e8d5b4", "#8f3a3a"
STEEL = "#7d828e"

# Where the pieces stand, as (x, y, size): each is written below at size 1.
TOWER, TOWER_TURN = (1.12, 2.08, 1.4), -6
BLUE_FORT = (0.6, 0.42, 1.38)
RED_FORT = (-0.6, -1.42, 1.5)
SNOW_PETS = (1.72, -2.15, 1.5)
PINES = ((-1.8, 2.2, 1.2), (-0.75, 2.5, 0.8), (2.1, 2.55, 0.75))


def snowy(face):
    return SNOW if face.normal.z > 0.3 else "#e6eefa" if face.normal.y < -0.3 else SHADE


def wall(m, length, tops, holes=(), size=(0.07, 0.17)):
    """Runs along X from the origin, as blocks of different heights, with windows to look through."""
    step = length / len(tops)
    for k, h in enumerate(tops):
        with m.at((k + 0.5) * step):
            m.box(step, 0.18 + 0.02 * (k % 2), h, snowy, top=(1, 0.82))
    for x in holes:
        half, h = size
        with m.at(x, -0.1, 0.17, tilt=-3):
            arch = [(half * math.cos(a), h - half + half * math.sin(a)) for a in (math.pi * k / 5 for k in range(6))]
            m.slab([(-half, 0), (half, 0), *arch], 0.03, HOLLOW)


def turret(m, h):
    r = 0.2
    m.lathe(
        [(r * 0.85, 0), (r * 0.8, h * 0.6), (r, h * 0.68), (r * 1.05, h), (r * 0.7, h), (r * 0.65, h * 0.8), (0, h * 0.8)],
        snowy,
        sides=12,
        smooth=False,
    )
    for k in range(4):
        a = math.tau * k / 4 + 0.4
        with m.at(r * 0.88 * math.cos(a), r * 0.88 * math.sin(a), h - 0.01, turn=math.degrees(a) + 90):
            m.box(r * 0.7, r * 0.34, 0.1, snowy, top=(0.85, 0.8))


def flag(m, color, dark):
    m.cyl(0.022, 0.72, STEEL, sides=6)
    with m.at(z=0.73):
        m.ball(0.035, "#a9aeb8", sides=7)
    for k, (x1, x2, z1, z2, shade) in enumerate(((0, 0.17, 0.69, 0.67, color), (0.17, 0.34, 0.67, 0.61, dark))):
        low1, low2 = 0.44 + k * 0.03, 0.47 + k * 0.07
        m.loft([[(x1, y, low1), (x2, y, low2), (x2, y, z2), (x1, y, z1)] for y in (0.012 + 0.02 * k, -0.012 + 0.02 * k)], shade)


def red_fort(m):
    """Open toward the front, on a step of snow."""
    with m.at(0.02, -0.28):
        m.box(0.92, 0.72, 0.05, snowy, bevel=0.02)
        with m.at(0.02, 0.04, 0.05):
            m.box(0.78, 0.58, 0.04, snowy)
    with m.at(-0.48, -0.62, turn=90):
        wall(m, 0.76, (0.4, 0.33, 0.5, 0.42, 0.58))
    with m.at(-0.56, 0.12):
        wall(m, 1.02, (0.6, 0.54, 0.8, 0.56, 0.8, 0.56), holes=(0.48, 0.66), size=(0.035, 0.16))
    with m.at(0.5, 0.06, turn=-10):  # a broken pillar where the walls meet
        m.box(0.17, 0.24, 0.72, snowy, top=(0.75, 0.6))
    with m.at(0.52, 0.06, turn=-24):
        wall(m, 0.58, (0.5, 0.36, 0.48, 0.34), holes=(0.3,), size=(0.08, 0.17))
    with m.at(1.08, -0.18):
        turret(m, 0.46)
    with m.at(-0.5, 0.12, 0.45, turn=180):
        flag(m, "#e8503a", "#c23a2a")
    with m.at(0.12, -0.42, 0.09):  # a block to duck behind
        m.box(0.2, 0.16, 0.26, snowy, top=(0.85, 0.8), bevel=0.045)


def blue_fort(m):
    with m.at(-0.85, 0.22):
        turret(m, 0.42)
    with m.at(-0.7, 0.18, turn=-10):
        wall(m, 0.66, (0.62, 0.48, 0.6, 0.46))
    with m.at(-0.06, 0.06, turn=-22):
        wall(m, 0.86, (0.52, 0.38, 0.5, 0.36, 0.48), holes=(0.26, 0.6), size=(0.09, 0.19))
    with m.at(0.74, -0.24, turn=52):
        wall(m, 0.42, (0.38, 0.28, 0.34))
    with m.at(0.5, 0.2, turn=-30, lean=14):  # a loose piece behind the wall
        m.box(0.2, 0.1, 0.66, snowy, top=(0.6, 0.8))
    with m.at(-0.6, 0.18, 0.5, turn=180):
        flag(m, "#3f3f8f", "#2c2c6c")


def gear(m, r, color):
    m.cyl(r, 0.06, color, sides=12)
    for k in range(8):
        with m.at(turn=k * 45), m.at(r):
            m.box(r * 0.34, r * 0.36, 0.06, color)
    with m.at(z=0.06):
        m.cyl(r * 0.35, 0.012, "#2c2e34", sides=8)


def clock_tower(m):
    """Bricks at its foot, a screen for the time, and gears and a target at the sides."""
    for s in (-1, 1):
        with m.at(s * 0.26):
            m.box(0.26, 0.62, 0.3, BRICK)
    with m.at(0, 0.12):
        m.box(0.3, 0.36, 0.3, "#5e4a3a")
    with m.at(z=0.3):
        m.box(0.74, 0.58, 1.0, PLASTER, top=(0.94, 0.94))
        with m.at(0, -0.285, 0.36, tilt=-1):
            m.box(0.6, 0.04, 0.42, "#2c3f50")
            with m.at(0, -0.02, 0.03):
                m.box(0.54, 0.02, 0.36, "#3f8fa8", material="glow")
                m.spot("clock", 0, -0.01, 0.18)  # the middle of the screen; the game shows the time there
        with m.at(0, -0.29, 0.18):
            m.box(0.4, 0.04, 0.12, "#3f8fa8")
            with m.at(0, -0.022, 0.06):
                m.text("BRR!", 0.09, "#ffffff", depth=0.01)
    with m.at(0, -0.52, 1.2):
        m.box(0.7, 0.06, 0.2, "#c98a44")
        with m.at(0, -0.035, 0.1):
            m.text("SNOW O'CLOCK", 0.085, "#3a2a5a", depth=0.01, width=0.58)
    for x, z, r, color in ((-0.42, 0.86, 0.2, "#565963"), (0.42, 0.98, 0.19, "#565963"), (0.43, 0.52, 0.13, "#d9cfb4")):
        with m.at(x, -0.18, z, tilt=90):
            gear(m, r, color)
    m.tube([(0.36, -0.2, 0.72), (0.55, -0.3, 0.72)], 0.02, STEEL)
    with m.at(0.55, -0.3, 0.8, tilt=90):
        for k, (r, color) in enumerate(((0.12, "#d9323a"), (0.085, "#ffffff"), (0.05, "#d9323a"))):
            m.cyl(r, 0.03 + k * 0.008, color, sides=12)
    for x, z in ((-0.33, 0.06), (-0.2, 0.17), (0.2, 0.05), (0.32, 0.18), (0.18, 0.23)):  # lighter bricks
        with m.at(x, -0.315, z):
            m.box(0.11, 0.02, 0.05, "#d08a68")
    with m.at(-0.06, -0.28):
        m.loft(
            [[(0.56 * math.cos(a), 0.3 * math.sin(a), z) for a in (math.tau * k / 12 for k in range(12))] for z in (0, 0.035)], "#b5705a"
        )
    tiers = [(0.58, 1.3), (0.4, 1.48), (0.16, 1.7)]
    m.loft(
        [[(s * x, t * x * 0.85, z) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, z in tiers],
        ROOF,
    )
    for z, w in ((1.31, 1.17), (1.38, 1.02), (1.45, 0.88), (1.53, 0.7), (1.61, 0.52)):
        with m.at(0, 0, z):
            m.box(w, w * 0.85, 0.018, "#6f2c30")
    with m.at(z=1.68):
        m.snow(0.36, 0.3, 0.08, drip=0.05, seed=4, corner=0.5, detail=0.6)


def snow_pets(m):
    """A snowman made of three pets, the lower two not pleased about it."""
    for z, r, turn in ((0.15, 0.18, -12), (0.38, 0.165, 14), (0.62, 0.16, 0)):
        with m.at(z=z, turn=turn):
            m.ball(r, SNOW, scale=(1.06, 1, 0.88), sides=9)
            for s in (-1, 1):
                with m.at(s * 0.052, -r * 0.88, 0.02):
                    m.ball(0.05, "#ffffff", scale=(0.95, 0.5, 1.25), sides=7)
                    with m.at(0, -0.022, -0.008):
                        m.ball(0.02, "#26282e", sides=5)
                if z < 0.5:  # a frown
                    with m.at(s * 0.05, -r * 0.9, 0.092, lean=s * -24):
                        m.box(0.1, 0.03, 0.02, "#9fb2cc")
    for lean in (-78, -48, -20, 8, 36, 64, 88):
        with m.at(z=0.64, lean=lean), m.at(z=0.1):
            m.cyl(0.042, 0.11, SNOW, top=0.02, sides=6)
    with m.at(-0.02, -0.15, 0.62, turn=-35, tilt=78):
        m.cyl(0.03, 0.2, "#ee8d12", top=0.005, sides=6)
    with m.at(z=0.47):
        m.lathe([(0.13, 0), (0.16, 0.025), (0.13, 0.06), (0, 0.06)], "#6a3f78", sides=9)
    with m.at(0.12, -0.12, 0.26, lean=8):
        m.box(0.08, 0.03, 0.22, "#573262")
    for s in (-1, 1):
        m.tube([(s * 0.14, 0, 0.38), (s * 0.28, -0.02, 0.44), (s * 0.34, -0.02, 0.55)], 0.014, "#6b4a32", sides=4)


def rock(m, r):
    m.lathe(
        [(r, 0), (r * 1.05, r * 0.5), (r * 0.6, r * 0.9), (0, r)],
        lambda f: "#6b6e78" if f.normal.z > 0.5 else "#41434c",
        sides=6,
        smooth=False,
    )


def sign(m, way):
    """Points left or right."""
    m.cyl(0.02, 0.2, "#7a4f2a", sides=5)
    with m.at(z=0.14):
        m.box(0.26, 0.04, 0.17, "#1f95dc")
        with m.at(0, -0.026, 0.085):
            arrow = [(0.09, 0), (0.0, 0.065), (0.0, 0.025), (-0.09, 0.025), (-0.09, -0.025), (0.0, -0.025), (0.0, -0.065)]
            m.slab([(x * way, z) for x, z in arrow][::way], 0.01, "#ffffff")


def build(m):
    for piece, (x, y, size), turn in (
        (clock_tower, TOWER, TOWER_TURN),
        (blue_fort, BLUE_FORT, 0),
        (red_fort, RED_FORT, 0),
        (snow_pets, SNOW_PETS, 0),
    ):
        with m.at(x, y, turn=turn, scale=size):
            piece(m)
    for x, y, z in ((0, 0, 0), (0.18, 0.03, 0), (0.09, -0.15, 0), (-0.09, -0.15, 0), (0.09, -0.04, 0.14), (-0.33, -0.12, 0)):
        with m.at(-0.7 + x, -2.6 + y, 0.08 + z):
            m.ball(0.09, SNOW, sides=6)
    for x, y, size in PINES:
        with m.at(x, y, scale=size):
            pineTree.build(m)
    for x, y, r in ((-1.35, 1.65, 0.21), (-1.13, 1.78, 0.15), (2.25, 0.85, 0.18)):
        with m.at(x, y):
            rock(m, r)
    for x, y, way in ((-1.9, 1.35, -1), (2.15, 1.35, 1)):
        with m.at(x, y, scale=1.5):
            sign(m, way)
    with m.at(-0.75, 1.75):
        m.bush(0.6, 0.3, 0.27, "#5d9478", "#eef6f4", seed=2)
    with m.at(-2.0, -2.25, turn=24, scale=1.5):  # a log with snow on it
        m.tube([(0, -0.28, 0.12), (0, 0.28, 0.12)], 0.12, "#a8683a", sides=8)
        with m.at(0, -0.281, 0.12), m.at(tilt=90):
            m.cyl(0.095, 0.006, "#d9ae72", sides=8)
        with m.at(0, 0.02, 0.2):
            m.snow(0.2, 0.4, 0.07, drip=0.04, seed=1, corner=0.5, detail=0.5)
