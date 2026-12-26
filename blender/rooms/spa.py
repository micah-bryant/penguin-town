"""On the hotel's upper floor: a gym on the left, and a salon with soft chairs on the right."""

import math

import decor as d
import furniture as f
from furniture import D, H, W

WALL, SIDE, TRIM = "#5f8f9c", "#b9853f", "#8a4e30"
GREEN, GREEN_DARK, GREEN_LIGHT = "#8fae4a", "#5f7a2a", "#a9c468"
BLUE, LILAC, TILE, TILE_LIGHT = "#6fb4d2", "#c9c4dc", "#7fb0d8", "#d6e8fa"
PLANKS = ("#c29a5c", "#b5854c", "#cfa96a")
PURPLE, PURPLE_DARK, SOFT, SOFT_DARK = "#54509c", "#3a3770", "#3f7fb5", "#2a5a88"
RAISED = 0.16
MINT, STEEL, BLACK = "#8fe0c8", "#8f98a4", "#3c4046"


def patch(m, x1, x2, y1, y2, color, z=0.003):
    with m.at((x1 + x2) / 2, (y1 + y2) / 2, z):
        f.flat(m, x2 - x1, y2 - y1, color)


def mat(m, z=0.0, what="exercise", turn=180):
    """To do exercises on."""
    with m.at(z=z):
        m.box(0.62, 0.36, 0.04, MINT)
        with m.at(z=0.04):
            m.box(0.54, 0.3, 0.012, PURPLE)
    m.spot(what, z=z + 0.052, turn=turn)


def treadmill(m):
    """The belt comes toward -Y, and the controls are at the far end."""
    m.box(0.42, 0.95, 0.09, MINT, bevel=0.01)
    with m.at(0, -0.03, 0.09):
        m.box(0.3, 0.85, 0.008, BLACK)
        for k in range(5):
            with m.at(0, -0.34 + k * 0.17, 0.009):
                f.flat(m, 0.3, 0.012, "#5a6068")
    for s in (-1, 1):
        m.tube([(s * 0.18, 0.42, 0.05), (s * 0.18, 0.42, 0.5), (s * 0.18, 0.12, 0.42)], 0.025, STEEL, sides=6)
    with m.at(0, 0.42, 0.44, tilt=-25):
        m.box(0.48, 0.08, 0.24, MINT, bevel=0.03)
        with m.at(0, -0.045, 0.1):
            m.box(0.16, 0.01, 0.08, "#2f5f58", material="glow")
        for k in range(6):
            with m.at(-0.16 + k * 0.064, -0.045, 0.05):
                m.ball(0.014, ("#3f5fa8", "#c8322b", "#3fae4a")[k % 3], sides=5)
    m.spot("sprint", 0, 0.0, 0.1, turn=180)


def dumbbell(m, size):
    """Lies along X."""
    with m.at(-size / 2, 0, size * 0.22, lean=90):
        m.cyl(size * 0.06, size, STEEL, sides=6)
        for z in (0.0, 0.8):
            with m.at(z=size * z):
                m.cyl(size * 0.22, size * 0.2, "#8a2430", sides=10)


def bottle(m, color, h=0.16):
    m.cyl(0.04, h * 0.75, color, sides=8)
    with m.at(z=h * 0.75):
        m.cyl(0.022, h * 0.25, "#3a3f58", sides=6)


def foam(m, size=0.3):
    """Soap bubbles in a puddle."""
    m.sheet(
        [
            [(-size, 0, 0.005), (0, -size * 0.45, 0.005), (size, 0, 0.005)],
            [(-size * 0.7, size * 0.3, 0.005), (0, size * 0.5, 0.005), (size * 0.8, size * 0.3, 0.005)],
        ],
        "#8fd8f4",
    )
    for k in range(7):
        a = k * 2.4
        with m.at(size * 0.4 * math.cos(a) * (k % 3) / 2, size * 0.25 * math.sin(a), 0.03 + 0.035 * (k % 3)):
            m.ball(size * (0.16 + 0.05 * (k % 2)), "#ffffff", sides=7)


def salon_chair(m, what):
    m.cyl(0.14, 0.02, STEEL, sides=14)
    m.cyl(0.03, f.SEAT - 0.04, STEEL, sides=7)
    with m.at(z=f.SEAT - 0.05):
        m.box(0.34, 0.32, 0.08, PURPLE, bevel=0.045)
    with m.at(0, 0.15, f.SEAT - 0.02, tilt=-8):
        m.slab([(-0.18, 0), (0.18, 0), (0.17, 0.3), (0.1, 0.42), (-0.1, 0.42), (-0.17, 0.3)], 0.07, PURPLE, back_face=True)
        with m.at(0, -0.006, 0.18):
            for k in range(4):
                with m.at(0, 0, k * 0.045):
                    m.box(0.12, 0.008, 0.018, PURPLE_DARK)
    for s in (-1, 1):
        with m.at(s * 0.18, 0, f.SEAT):
            m.box(0.06, 0.28, 0.11, PURPLE_DARK, bevel=0.02)
    m.spot(what, 0, -0.03, f.SEAT + 0.02)


def recliner(m):
    """On a round green rug, with a place for the feet. A penguin dozes in it."""
    m.lathe([(0.5, 0), (0.52, 0.02), (0.48, 0.035), (0, 0.035)], GREEN_DARK, sides=24)
    with m.at(z=0.035):
        with m.at(0, 0.05, 0.02):
            m.box(0.4, 0.38, 0.11, SOFT, bevel=0.03)
        with m.at(0, -0.3, 0.03):
            m.box(0.34, 0.24, 0.09, SOFT, bevel=0.03)
        with m.at(0, 0.2, 0.1, tilt=-28):
            m.box(0.38, 0.1, 0.44, SOFT, bevel=0.045)
            with m.at(0, -0.055, 0.18):
                for k in range(4):
                    with m.at(0, 0, k * 0.05):
                        m.box(0.14, 0.008, 0.02, "#8fc0e8")
        for s in (-1, 1):
            with m.at(s * 0.23, 0.04, 0.06):
                m.box(0.07, 0.36, 0.14, SOFT_DARK, bevel=0.02)
        m.spot("sleep", 0, 0.02, 0.13)


def towels(m, count=4):
    for k in range(count):
        with m.at(0, 0, k * 0.055, turn=(k * 31) % 10 - 5):
            m.box(0.3, 0.2, 0.05, ("#f4efe0", "#e8e0cc")[k % 2], bevel=0.02)


def stage(m):
    """Two steps of boards along the mirror, curving forward to the lift."""

    def outline(grow):
        bend = [(-2.1 + grow * 0.4, 1.36 - grow), (-2.32 + grow * 0.7, 1.2 - grow * 0.8), (-2.42 + grow, 0.9), (-2.46 + grow, 0.46 - grow)]
        return [(-0.66, D / 2), (-W / 2, D / 2), (-W / 2, 0.46 - grow), *bend[::-1], (-0.66, 1.36 - grow)]

    for grow, h, color in ((0.15, RAISED / 2, PLANKS[1]), (0, RAISED, PLANKS[0])):
        m.loft(
            [[(x, y, z) for x, y in outline(grow)] for z in (0, h)], lambda face, color=color: color if face.normal.z > 0.5 else "#7a5430"
        )
    for k in range(9):  # seams between the boards
        with m.at(-0.82 - k * 0.17, 1.78, RAISED + 0.003):
            f.flat(m, 0.012, 0.82, "#8a6232")
    for k in range(5):
        with m.at(-2.8, 1.28 - k * 0.18, RAISED + 0.003):
            f.flat(m, 0.76, 0.012, "#8a6232")


def build(m):
    f.floor(m, (LILAC,), tile=W)
    f.walls(m, WALL, TRIM, side=SIDE, windows=(f.Window("back", -0.05, 0.62, 0.6, 1.02, arch=0.3, bars=(1, 0)),))
    with m.at(0, D / 2 - 0.02, H - 0.2):
        m.box(W, 0.04, 0.14, "#b5693c")
    patch(m, -W / 2, -0.6, -0.3, D / 2, BLUE)
    patch(m, 0.5, W / 2, 0.1, D / 2, TILE)
    for i in range(6):
        for j in range(5):
            if (i + j) % 2:
                x, y = 0.5 + (i + 0.5) * 0.45, 0.1 + (j + 0.5) * 0.42
                patch(m, x - 0.225, x + 0.225, y - 0.21, y + 0.21, TILE_LIGHT, 0.006)
    for k in range(16):  # the boardwalk down the middle
        patch(m, -0.6, 0.5, -D / 2 + k * D / 16 + 0.006, -D / 2 + (k + 1) * D / 16 - 0.006, PLANKS[k * 5 % 3], 0.007)
    m.aisle(
        (-2.85, 0.95, RAISED),
        (-2.5, 0.8, RAISED),
        (-2.1, -0.1),  # between the class and the rail
        (-0.05, -0.1),
        (-0.05, -1.25),
        (-0.05, -2.03),
        (-1.65, -2.03),
        (-2.45, -2.03),
    )
    # In front of the salon's chairs, to the bench around those who chat, and past the feet of the soft chairs.
    m.side_way("salon", (-0.05, -0.1), (0.65, 0.05), (1.35, 0.2), (1.6, 0.72), (2.2, 0.72))
    m.side_way("bench", (-0.05, -0.1), (0.65, 0.05), (0.6, 0.7), (0, 1.2))
    m.side_way("rest", (-0.05, -1.25), (0.75, -1.35), (1.3, -1.66), (2.4, -1.66))
    m.side_way("treadmill", (-2.45, -2.03), (-2.1, -1.93))  # onto its belt from behind
    with m.at(-W / 2 + 0.2, 1.0, RAISED, turn=62):
        d.golden_lift(m)

    # A stage for the one who leads the exercises, in front of a mirror.
    stage(m)
    with m.at(-1.75, 1.8):
        mat(m, 0.15, what="lead", turn=0)
    with m.at(-1.75, D / 2, 0.62):
        with m.at(0, -0.02):
            m.box(2.1, 0.03, 0.8, "#c4e4f4", material="glow")
        for x, wide in ((-0.6, 0.12), (-0.35, 0.05), (0.5, 0.16)):
            with m.at(x, -0.038):
                m.slab([(0, 0.05), (wide, 0.05), (wide + 0.3, 0.75), (0.3, 0.75)], 0.004, "#f2fbff", material="glow")
        m.tube([(-1.0, -0.12, -0.05), (1.0, -0.12, -0.05)], 0.022, f.GOLD, sides=6)
    with m.at(-1.75, D / 2 - 0.12, 1.62), m.at(-1.1, lean=90):
        m.cyl(0.03, 2.2, STEEL, sides=6)
    for x, color in ((-0.42, "#ff6a3a"), (0, "#ffe23f"), (0.42, "#3fe0c0")):
        with m.at(-1.75 + x, D / 2 - 0.24, 1.62, tilt=-40):
            m.cyl(0.12, 0.16, "#3a3f4a", top=0.07, sides=9)
            with m.at(z=-0.012):
                m.cyl(0.095, 0.012, color, sides=9, material="glow")
                m.lamp(z=-0.05, color=color, strength=0.8, reach=1.6)
    for s in (-1, 1):
        with m.at(-1.75 + s * 0.92, D / 2 - 0.2, 1.22, turn=-s * 10):
            f.speaker(m, 0.5, moves=True)
    with m.at(-0.95, 1.9, 0.16):
        for z, color in ((0, STEEL), (0.1, "#2f333c")):
            with m.at(z=z):
                m.box(0.34, 0.22, 0.09, color)
                for k in range(3):
                    with m.at(-0.1 + k * 0.08, -0.115, 0.04):
                        m.ball(0.014, ("#3fe0c0", "#e0382c", "#ffe23f")[k], sides=5, material="glow")
    for x, color in ((-2.55, "#e8ecf4"), (-2.38, "#3fa8c8")):
        with m.at(x, 1.65, 0.16):
            bottle(m, color)

    # Mats, weights and treadmills.
    for x, y, turn in ((-1.75, 0.82, -4), (-0.98, 0.72, 3), (-1.5, 0.28, -2)):
        with m.at(x, y, turn=turn):
            mat(m)
    for x, y, turn in ((-0.72, 0.36, 12), (-2.75, 0.0, 70)):
        with m.at(x, y, turn=turn):
            dumbbell(m, 0.26)
    f.rail(m, [(-3.1, -0.34, 0), (-2.2, -0.34, 0), (-1.4, -0.34, 0), (-0.68, -0.34, 0), (-0.68, -0.62, 0)], STEEL, h=0.3, r=0.022)
    with m.at(-1.65, -1.03, 0.004):
        m.loft(
            [[(1.05 * math.cos(a), 0.62 * math.sin(a), z) for a in (math.tau * k / 24 for k in range(24))] for z in (0, 0.012)], "#8fce5a"
        )
    for x in (-2.1, -1.2):
        with m.at(x, -1.03, 0.012):
            treadmill(m)
    with m.at(-1.66, -1.41):
        bottle(m, "#e8ecf4")
    with m.at(-2.85, -1.0):  # the punch bag hangs from a chain
        for k in range(9):
            with m.at(0, 0, 0.84 + k * 0.085, turn=90 * (k % 2)):
                m.box(0.06, 0.02, 0.08, "#5a606a")
        m.tube([(-0.35, 0, 1.2), (-0.35, 0, 1.6), (0.04, 0, 1.6)], 0.03, "#5a606a", sides=6)
        with m.at(z=0.2):
            m.lathe([(0.1, 0), (0.17, 0.05), (0.18, 0.55), (0.1, 0.66), (0, 0.66)], "#2f6a94", sides=14)
    m.spot("train", -2.75, -1.42, turn=188)
    with m.at(-3.03, -1.97, 0.02, lean=-5):  # a bar with weights leans in the corner
        m.cyl(0.02, 0.9, STEEL, sides=6)
        for z, r in ((0.06, 0.1), (0.13, 0.14), (0.7, 0.14), (0.77, 0.1)):
            with m.at(z=z):
                m.cyl(r, 0.065, BLACK, sides=14)
    m.spot("press", -0.75, -1.55)
    for x, y, turn in ((0.32, -1.75, 40), (0.34, -2.0, 25)):
        with m.at(x, y, turn=turn):
            dumbbell(m, 0.28)

    # The bench under the window, between two green walls.
    for x in (-0.58, 0.48):
        with m.at(x, 1.85):
            m.box(0.11, 0.7, H + 0.08, "#a5c850")
            with m.at(z=H + 0.08):
                m.box(0.15, 0.74, 0.05, "#8a4e30")
    for x, z, w, h in ((-0.44, 0, 0.18, H), (0.34, 0, 0.18, H), (-0.05, 0, 0.62, 0.66), (-0.05, 1.66, 0.62, H - 1.66)):  # around the window
        with m.at(x, D / 2 - 0.02, z):
            m.box(w, 0.03, h, "#b5d860")
    with m.at(-0.05, 1.92):
        m.box(0.94, 0.4, 0.1, GREEN_DARK)
        with m.at(z=0.09):
            m.box(0.94, 0.42, 0.06, "#7a9a35", bevel=0.02)
        for x in (-0.28, 0, 0.28):
            with m.at(x, -0.06, 0.15):
                m.ball(0.02, GREEN_DARK, sides=5)
        for x in (-0.22, 0.22):
            m.spot("sit", x, -0.06, 0.15)
    for y1, y2, h in ((-0.1, -0.62, 0.36), (-1.55, -2.1, 0.36)):
        with m.at(0.56, (y1 + y2) / 2):
            m.box(0.12, y1 - y2, h, GREEN)
            with m.at(z=h):
                m.box(0.16, y1 - y2 + 0.04, 0.04, GREEN_LIGHT)

    # The salon: round mirrors over a counter full of bottles.
    with m.at(1.75, D / 2 - 0.18):
        m.box(2.0, 0.34, 0.36, "#4f9484")
        with m.at(z=0.36):
            m.box(2.06, 0.4, 0.04, "#a9e4cc", bevel=0.01)
            with m.at(-0.82, -0.02, 0.04):  # a brush and a hair dryer
                m.cyl(0.09, 0.03, "#6a3fa8", sides=10)
                with m.at(z=0.03):
                    m.cyl(0.07, 0.05, "#f4ecd0", sides=10)
                m.tube([(0.16, 0, 0.0), (0.18, 0, 0.16), (0.3, -0.05, 0.22)], 0.032, "#e8d9a0", sides=6)
                with m.at(0.3, -0.05, 0.22, tilt=90):
                    m.cyl(0.05, 0.1, "#4f8fc4", sides=8)
                m.tube([(0.16, -0.02, 0.02), (0.22, -0.2, -0.05), (0.16, -0.22, -0.3), (0.26, -0.2, -0.38)], 0.018, "#2f333c", sides=5)
            with m.at(0.28, 0.02, 0.04):  # combs in a pink pot
                m.cyl(0.075, 0.12, "#e07ab0", sides=10)
                for lean in (-16, 2, 18):
                    with m.at(z=0.1, lean=lean):
                        m.box(0.03, 0.015, 0.16, "#3a3f58")
            for x, color, h in ((-0.1, "#e07ab0", 0.14), (0.02, "#8a4ad0", 0.18), (0.72, "#e8f4f8", 0.2), (0.86, "#d978c8", 0.14)):
                with m.at(x, 0, 0.04):
                    m.cyl(0.045, h, color, sides=9)
                    with m.at(z=h):
                        m.cyl(0.02, 0.04, f.METAL_DARK, sides=5)
    for x in (1.45, 2.2):
        with m.at(x, D / 2 - 0.01, 0.86), m.at(tilt=90):
            m.cyl(0.29, 0.03, "#3a3f58", sides=24)
            with m.at(z=0.03):
                m.cyl(0.26, 0.008, "#e2f6ff", sides=24, material="glow")
        m.tube([(x, D / 2, 1.36), (x, D / 2 - 0.14, 1.42), (x, D / 2 - 0.22, 1.36)], 0.02, STEEL, sides=5)
        with m.at(x, D / 2 - 0.22, 1.2):
            m.cyl(0.1, 0.16, "#dfe4ee", top=0.04, sides=10)
            with m.at(z=-0.01):
                m.ball(0.07, "#fff0a8", sides=8, material="glow")
                m.lamp(z=-0.03, strength=0.8, reach=1.3)
        with m.at(x, 1.22):
            salon_chair(m, "salon" if x < 2 else "sit")
    with m.at(1.08, 1.2):
        f.stool(m, "#b5914a", leg="#7a5430")
    d.staff(m, 1.85, 1.2, turn=-90, what="shampoo")  # beside the first chair, on a box to reach over its arm
    with m.at(0.82, D / 2 - 0.11):
        m.tube([(-0.2, -0.04, 0), (-0.2, -0.04, 1.4)], 0.025, f.GOLD, sides=6)
        for z, colors in ((0.78, ("#4fae6a", "#f4efe0", "#3f9fc4")), (1.14, ("#8a6f94", "#4fae6a", "#3f7fc4"))):
            with m.at(0.02, 0, z):
                m.box(0.5, 0.2, 0.03, "#8a4e30")
                with m.at(z=0.03):
                    d.bottles(m, 5, colors, h=0.18, gap=0.095)
    # The shower in the corner, with glass that curves around it.
    arc = [(2.62 + 0.52 * (1 - math.cos(a)), 2.15 - 1.15 * math.sin(a)) for a in (math.pi / 2 * k / 5 for k in range(6))]
    for x, y in (arc[0], arc[3], arc[5]):
        m.tube([(x, y, 0), (x, y, 1.6)], 0.018, "#4fc4dc", sides=5, material="glow")
    for z in (0.02, 1.6):
        m.tube([(x, y, z) for x, y in arc], 0.02, "#4fc4dc", sides=5, material="glow")
    m.sheet([[(x, y, z) for x, y in arc] for z in (0.02, 1.6)], "#35cdf0", material="glass")
    low = [(x - 0.06, y - 0.04, 0.34 + 0.07 * math.sin(k * 1.6)) for k, (x, y) in enumerate(arc)]
    m.sheet([[(x, y, 0.02) for x, y, _ in low], low], "#35cdf0", material="glass")
    m.tube(low, 0.016, "#4fc4dc", sides=4, material="glow")
    with m.at(W / 2 - 0.05, 1.75, 1.45, turn=-90, tilt=-35):
        m.cyl(0.02, 0.2, STEEL, sides=5)
        m.cyl(0.11, 0.03, STEEL, sides=12)
    with m.at(2.85, 1.65):
        foam(m, 0.22)

    # Chairs to doze in, and a long shelf of towels and soap.
    for x, turn in ((1.35, 14), (2.35, -10)):
        with m.at(x, -0.95, turn=turn):
            recliner(m)
    for x, y, size in ((1.0, 0.45, 0.26), (1.85, -0.35, 0.22), (0.95, -0.35, 0.2)):
        with m.at(x, y, 0.007):
            foam(m, size)
    for x, y, color in ((1.25, 0.75, "#f0922e"), (1.45, 0.62, "#f0922e"), (2.05, 0.7, "#4fc43a"), (2.3, 0.55, "#4fc43a")):  # feathers
        with m.at(x, y, 0.008, turn=x * 200):
            f.flat(m, 0.1, 0.035, color)
    with m.at(W / 2 - 0.16, -0.95):
        m.box(0.3, 2.1, 0.34, "#8a5a2c")
        with m.at(z=0.34):
            m.box(0.34, 2.14, 0.04, "#b5854c")
            for y, count in ((0.8, 5), (0.0, 3), (-0.85, 4)):
                with m.at(0, y, 0.04, turn=90):
                    towels(m, count)
            for k, color in enumerate(("#6a3fa8", "#4fae6a", "#4fae6a", "#e07ab0", "#3fa8c8")):
                with m.at(-0.05 + 0.1 * (k % 2), 0.58 - k * 0.1 - (0.55 if k > 2 else 0), 0.04):
                    bottle(m, color, 0.18)
    with m.at(W / 2 - 0.02, -0.95, 1.2, turn=-90):
        f.sign(m, "RELAX", 0.9, 0.34, "#d6f0ee", "#3f7f88", border=GREEN, size=0.15)
    with m.at(W / 2, 0.45, 1.25, turn=-90):
        d.poster(m, 0.55, 0.6, "#cfeaf4", "fish", color="#e0762b")
    with m.at(-W / 2, -0.5, 1.2, turn=90):
        d.poster(m, 0.6, 0.65, "#f4e6b0", "penguin", color="#3f9a5a")
    with m.at(-W / 2, -1.55, 1.2, turn=90):
        d.clock(m, 0.2, rim=f.GOLD)
    with m.at(1.85, -2.0):  # a dark counter in front, full of bottles
        m.box(1.5, 0.32, 0.3, "#5a4030")
        with m.at(z=0.3):
            m.box(1.54, 0.36, 0.035, "#6b4c38")
            with m.at(z=0.035):
                for x, color, r, h in (
                    (-0.62, "#3a2f78", 0.07, 0.13),
                    (-0.08, "#4a3a8a", 0.065, 0.12),
                    (0.1, "#5a3a7a", 0.06, 0.2),
                    (0.26, "#3a2a5a", 0.07, 0.25),
                ):
                    with m.at(x, 0.02):
                        m.cyl(r, h, color, sides=10)
                        with m.at(z=h):
                            m.cyl(r * 0.5, 0.05, "#2a2438" if h > 0.15 else "#a5603a", sides=8)
                with m.at(-0.36, 0.0):  # a round brush
                    m.cyl(0.11, 0.04, "#4a5a94", sides=12)
                    with m.at(z=0.04):
                        m.cyl(0.095, 0.05, "#a5a294", sides=12)
                    m.tube([(0.08, -0.06, 0.02), (0.2, -0.14, 0.02)], 0.025, "#4a5a94", sides=5)
                with m.at(0.55):
                    towels(m, 4)
    with m.at(0.0, 0.3):
        d.chat(m)
