"""Between the mine and the boiler room: a swimming pool in an ice cave, with windows that look into the sea."""

import math

import decor as d
import furniture as f
from furniture import D, H, W

WALL, ICE, ICE_DARK, ICE_LIGHT = "#e8f2fe", "#4a72c4", "#24408f", "#e4f0ff"
FLOOR, FLOOR_LIGHT = "#7896bd", "#8fabcf"
EDGE, WATER, WATER_LIGHT, LANE = "#e6e8f2", "#6ba6de", "#9cc8ee", "#2f56bc"
BRICK, GREEN, GREEN_DARK = ("#8f5f74", "#a0708a", "#7f5068"), "#7fa88c", "#4f7a62"
STEEL = "#b9bfcc"
POOL_W, POOL_D = 3.9, 1.75


def pool(m):
    """Its water is a little below the edge. Swimmers stand deeper than the floor."""
    m.box(POOL_W + 0.34, POOL_D + 0.3, 0.06, EDGE, bevel=0.01)
    with m.at(z=0.061):
        f.flat(m, POOL_W, POOL_D, "#3f74b4")
        with m.at(0, -0.06, 0.001):
            f.flat(m, POOL_W - 0.08, POOL_D - 0.13, WATER)
        for y in (-0.5, 0.32):
            with m.at(0, y, 0.002):
                f.flat(m, 2.9, 0.1, LANE)
                for s in (-1, 1):
                    with m.at(s * 1.5):
                        f.flat(m, 0.1, 0.36, LANE)
        for x, y, w in ((-1.0, -0.15, 0.5), (0.7, 0.55, 0.42), (1.2, -0.25, 0.36), (-0.2, -0.72, 0.5), (-1.5, 0.5, 0.3)):
            with m.at(x, y, 0.003):
                f.flat(m, w, 0.025, WATER_LIGHT)
        # A line across with floats on it.
        m.tube([(-POOL_W / 2, -0.08, 0.03), (0, -0.08, 0.02), (POOL_W / 2, -0.08, 0.03)], 0.01, "#f4f4f8", sides=4)
        for k in range(9):
            with m.at(-1.7 + k * 0.425, -0.08, 0.025):
                m.ball(0.055, ("#d8dae4", "#c8202a", "#2f56bc")[k % 3], scale=(1.2, 1, 0.7), sides=8)
    for y in (-0.62, -0.36):
        m.tube([(-2.12, y, 0.03), (-2.12, y, 0.3), (-1.95, y, 0.36), (-1.82, y, 0.28), (-1.82, y, 0.06)], 0.026, STEEL, sides=7)
    for k, (x, y, turn) in enumerate(((-1.3, 0.35, 75), (0.3, 0.38, 90), (1.35, 0.3, -80), (-0.55, -0.5, 80), (0.85, -0.52, -90))):
        m.spot("swim", x, y, -0.09, turn=turn + k)


def sea_window(m):
    """Set in a riveted frame, facing -Y and centered on the origin. Water drips from it."""
    with m.at(0, -0.03, -0.42):
        m.box(0.92, 0.08, 0.84, "#c9c6b8", bevel=0.05)
        with m.at(0, -0.012, 0.09):
            m.box(0.74, 0.08, 0.66, "#8f8c7c", bevel=0.05)
    with m.at(0, -0.085, -0.3):
        for z, color in ((0, "#4585c4"), (0.15, "#5292cc"), (0.3, "#60a0d4"), (0.45, "#6fb0dc")):
            m.sheet([[(-0.34, 0, z + up), (0.34, 0, z + up)] for up in (0, 0.15)], color, material="glow")
        with m.at(-0.2, -0.002):
            m.slab([(0, 0.05), (0.08, 0.05), (0.2, 0.56), (0.1, 0.56)], 0.001, "#a9d4f0", material="glow")
    for k in range(7):
        for x, z in ((-0.36 + k * 0.12, 0.37), (-0.36 + k * 0.12, -0.375), (-0.415, -0.33 + k * 0.11), (0.415, -0.33 + k * 0.11)):
            with m.at(x, -0.075, z):
                m.ball(0.013, "#5a584c", scale=(1, 0.5, 1), sides=4)


def fish(m, color, size=0.1):
    m.ball(size, color, scale=(1.3, 0.1, 0.7), sides=9, material="glow")
    m.slab([(size, 0), (size * 1.9, -size * 0.6), (size * 1.9, size * 0.6)], 0.005, color, material="glow")


def ice_wall(m, length, seed):
    """Lumps of blue ice with snow on top along a wall that faces -Y."""
    count = round(length / 0.42)
    for i in range(count):
        r = 0.2 + 0.1 * math.sin(i * 2.7 + seed)
        with m.at(-length / 2 + (i + 0.5) * length / count, -0.04, 0, turn=i * 50):
            m.lathe(
                [(r * 1.1, 0), (r, r * 1.2), (r * 0.6, r * 2.4), (0, r * 3.2)],
                lambda face: ICE_LIGHT if face.normal.z > 0.35 else ICE if face.normal.x > 0 else ICE_DARK,
                sides=6,
                smooth=False,
            )


def tall_chair(m):
    """For whoever watches the swimmers: white boards, with steps in front."""
    white, shade = "#f4f2e8", "#dcd8c8"
    for x in (-0.2, 0.2):
        for y in (-0.16, 0.18):
            with m.at(x, y):
                m.box(0.06, 0.06, 0.38, shade)
    with m.at(z=0.36):
        m.box(0.5, 0.46, 0.04, white)
    for k in range(5):
        with m.at(-0.18 + k * 0.09, 0.2, 0.4, tilt=-12):
            m.box(0.08, 0.03, 0.4 + 0.07 * math.sin(math.pi * k / 4), white)
    for s in (-1, 1):
        with m.at(s * 0.25, -0.02, 0.54):
            m.box(0.08, 0.42, 0.035, white)
        with m.at(s * 0.25, -0.19, 0.4):
            m.box(0.05, 0.05, 0.15, shade)
        m.tube([(s * 0.14, -0.22, 0.36), (s * 0.16, -0.5, 0)], 0.028, white, sides=4)
    for k in range(3):
        with m.at(0, -0.28 - k * 0.08, 0.26 - k * 0.1):
            m.box(0.32, 0.1, 0.025, white)
    m.spot("sit", 0, 0, 0.4)


def build(m):
    f.floor(m, (FLOOR,), tile=W)
    with m.at(0.2, 0.55, 0.002):
        f.rug(m, 2.4, 0.5, FLOOR_LIGHT)
    f.walls(m, WALL, "#a9bfe0", door=(2.55, 0.7, 1.1), side=ICE, hall=ICE_DARK, skirting=0.06)
    m.aisle((2.35, 0.75), (0.4, 0.68), (-1.5, 0.68), (-2.5, 0.55), (-2.55, -0.9))
    with m.at(0.05, -0.78):
        pool(m)

    # Windows into the sea, with drops below them.
    for k, x in enumerate((-1.25, -0.1, 1.05)):
        with m.at(x, D / 2, 1.12), m.at(scale=1.18):
            sea_window(m)
            with m.at((-0.1, 0.14, -0.06)[k], -0.095, (0.1, -0.08, 0.06)[k]):
                fish(m, ("#f0922e", "#f2d83f", "#e85a8a")[k])
        with m.at(x + 0.15, D / 2 - 0.1, 0.62), m.at(tilt=180):
            m.lathe([(0.06, 0), (0.03, 0.14), (0, 0.3)], ICE_LIGHT, sides=5)
        m.spot("browse", x, 1.4, turn=180)
    with m.at(-2.0, D / 2, 1.2):
        d.life_ring(m)
        m.tube(
            [(-0.05, -0.11, 0.14), (-0.08, -0.12, -0.1), (0.04, -0.12, -0.16), (0.06, -0.11, 0.1), (0, -0.11, 0.18)],
            0.016,
            "#d8b84f",
            sides=5,
        )
    with m.at(-2.05, 1.65, turn=12):
        tall_chair(m)
    for x, color, lean in ((-0.72, "#8a4a1c", 5), (-0.5, "#7f8024", -4), (0.5, "#8a4a1c", 3)):  # boards to learn to swim with
        with m.at(x, D / 2 - 0.14, 0.02, tilt=-10, lean=lean):
            top = [(0.12 * math.cos(a), 0.3 + 0.12 * math.sin(a)) for a in (math.pi * k / 8 for k in range(9))]
            m.slab([(-0.12, 0), (0.12, 0), *top], 0.04, color, back_face=True)

    # A ladder up to a hole in the snow.
    with m.at(1.85, D / 2 - 0.22, tilt=-5):
        for s in (-1, 1):
            m.tube([(s * 0.15, 0, 0), (s * 0.15, 0, H + 0.12)], 0.025, STEEL, sides=6)
        for k in range(8):
            m.tube([(-0.15, 0, 0.16 + k * 0.23), (0.15, 0, 0.16 + k * 0.23)], 0.018, STEEL, sides=5)
    with m.at(1.85, D / 2 - 0.05, H - 0.04):
        m.lathe([(0.3, 0.16), (0.3, 0), (0.22, 0), (0.22, 0.16), (0.3, 0.16)][::-1], "#8f8c8c", sides=14)
        with m.at(z=0.02):
            m.cyl(0.22, 0.004, ICE_DARK, sides=14)

    # The tunnel to the mine, on the right.
    arch = [(0.46 * math.cos(a), 0.7 + 0.5 * math.sin(a)) for a in (math.pi * k / 8 for k in range(9))]
    with m.at(2.55, D / 2 - 0.04):
        m.tube([(0.48, 0, 0), *((x, 0, z) for x, z in arch), (-0.48, 0, 0)], 0.1, ICE_LIGHT, sides=6)
        m.spot("door", 0, 0, 0.5)

    # On the left, bricks around the green door to the boiler room.
    with m.at(-W / 2, 0.35, turn=90):
        for j in range(8):
            for i in range(4):
                x = -0.66 + i * 0.42 + (j % 2) * 0.12
                with m.at(x, -0.02, j * 0.19):
                    m.box(0.4, 0.05, 0.175, BRICK[(i + j * 2) % 3])
        with m.at(0, -0.05):
            m.box(0.78, 0.06, 1.22, GREEN)
            with m.at(0, -0.02):
                m.box(0.56, 0.05, 1.1, GREEN_DARK)
                for k in range(5):
                    with m.at(-0.22 + k * 0.11, -0.03):
                        m.box(0.1, 0.02, 1.08, ("#6f9a7c", "#628c70")[k % 2])
                for z in (0.14, 0.9):
                    with m.at(0, -0.045, z):
                        m.box(0.54, 0.02, 0.08, GREEN)
                with m.at(0.18, -0.06, 0.52):
                    m.box(0.1, 0.04, 0.035, STEEL)
        with m.at(0, -0.24, 0.003):
            f.flat(m, 0.6, 0.3, "#f2e4a0")
        m.spot("door", 0, -0.1, 0.55)

    # Ice all around, and icicles above.
    for s, y, length, seed in ((-1, 1.72, 0.7, 1), (-1, -1.35, 1.5, 3), (1, 0.9, 2.2, 2), (1, -1.35, 1.5, 5)):
        with m.at(s * W / 2, y, turn=-s * 90):
            ice_wall(m, length, seed)
    with m.at(-0.1, D / 2 - 0.02, H):
        d.icicles(m, 6.3)
    for s in (-1, 1):
        with m.at(s * (W / 2 - 0.03), 0, H, turn=-s * 90):
            d.icicles(m, 4.2, seed=s + 2)
        with m.at(s * 3.0, 1.95):  # a column in the corner
            m.lathe([(0.3, 0), (0.14, 0.35), (0.1, 0.94), (0.2, 1.7)], ICE, sides=7, smooth=False)
        for x, y, r, h in ((2.98, -1.95, 0.34, 0.95), (2.6, -2.05, 0.24, 0.55), (3.02, -1.5, 0.22, 0.62), (2.3, -2.1, 0.14, 0.26)):
            with m.at(s * x, y, lean=-s * 6):  # jagged ice in front, with snow on the points
                m.lathe(
                    [(r, 0), (r * 0.8, h * 0.35), (r * 0.34, h * 0.75), (0, h)],
                    lambda face, h=h: ICE_LIGHT if face.calc_center_median().z > h * 0.6 else (ICE, "#6a94e0")[face.normal.x > 0],
                    sides=6,
                    smooth=False,
                )
    for x, y, r in ((-2.75, -2.12, 0.16), (2.78, -2.12, 0.17), (2.85, 0.2, 0.16)):
        with m.at(x, y):
            m.ball(r, "#f4f9ff", scale=(1.2, 0.9, 0.7), sides=9)
    for x, y, colors in ((2.7, -0.35, ("#d9323a", "#f4f4f4")), (2.35, 0.35, ("#3f9a5a", "#e8f4e8"))):  # towels and flip-flops
        with m.at(x, y, 0.004, turn=12):
            for k in range(4):
                with m.at(0, -0.21 + k * 0.14):
                    f.flat(m, 0.36, 0.14, colors[k % 2])
    with m.at(-2.65, -1.35, 0.03), m.at(scale=1.1):
        m.ring(0.2, 0.06, "#f0922e")
    with m.at(1.35, 1.0):
        d.chat(m)
