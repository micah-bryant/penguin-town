"""Larger things and gear with many details, which more than one room may use. All stand on the origin and face -Y unless it says
otherwise."""

import math

import furniture as f
import rough as r
from rough import mixed

DARK = "#6b4630"


def door_leaf(m, w, h, color, light, is_round=False):
    """A door from the origin to its right: a window with snow behind it, a panel, and a knob. The window is a half circle, or a
    round one."""
    dark = mixed(color, "#1c2a18", 0.45)
    turns = [math.tau * k / 20 for k in range(20)] if is_round else [math.pi * k / 12 for k in range(13)]

    def pane(size, y, shade, material="body", most=1.0):
        with m.at(0, y):
            m.slab([(size * w * math.cos(a), size * w * math.sin(a)) for a in turns if math.sin(a) < most], 0.02, shade, material=material)

    with m.at(w / 2):
        m.box(w, 0.045, h, color, bevel=0.006)
        with m.at(0, -0.026, h * 0.71):
            pane(0.3, 0, dark)
            pane(0.245, -0.004, "#cfeafa", "glow")
            if is_round:
                pane(0.24, -0.007, "#8fb8a4", "glow", most=0.01)
            else:
                with m.at(0, -0.007):
                    m.slab([(-0.2 * w, 0), (0.2 * w, 0), (0.06 * w, 0.13 * w), (-0.07 * w, 0.07 * w)], 0.01, "#8fb8a4", material="glow")
                with m.at(z=-0.01):
                    m.box(w * 0.64, 0.03, 0.022, dark)
        with m.at(0, -0.024, h * 0.1):
            m.box(w * 0.62, 0.02, h * 0.34, dark)
            with m.at(0, -0.006, 0.014):
                m.box(w * 0.62 - 0.028, 0.02, h * 0.34 - 0.028, light, bevel=0.008)
        with m.at(w * 0.37, -0.026, h * 0.46):
            m.box(0.055, 0.012, 0.13, f.GOLD)
            with m.at(0, -0.03, 0.075):
                m.ball(0.026, "#f0c04a", sides=10)


def armchair(m, color, kind, is_grand=False):
    """Soft and round, with a high back and rolled arms. Faces -Y. The grand one has a roll over its back, and a skirt."""
    dark, light = mixed(color, "#120c20", 0.38), mixed(color, "#ffffff", 0.1)
    with m.at(z=0.03):
        m.box(0.44, 0.38, 0.1, dark, bevel=0.02)
    with m.at(y=-0.035, z=f.SEAT - 0.065):
        m.box(0.33, 0.36, 0.075, light, bevel=0.034)
    # The back is round at the top, and its middle bulges.
    high = 0.06 if is_grand else 0.0
    outline = [(0.21 * math.cos(a), 0.31 + high + 0.12 * math.sin(a)) for a in (math.pi * k / 12 for k in range(13))]
    outline = [(-0.195, 0.02), (0.195, 0.02), *outline]
    with m.at(y=0.17, z=f.SEAT - 0.06, tilt=-10):
        m.loft(
            [
                [(x * share, -y, 0.2 + (z - 0.2) * share) for x, z in outline]
                for share, y in ((0.93, -0.03), (1, 0.0), (1, 0.06), (0.93, 0.095), (0.84, 0.1), (0.8, 0.092), (0.74, 0.112), (0.45, 0.13))
            ],
            lambda at: mixed(color, light if at.y < -0.105 else dark, 0.7 if at.y < -0.105 or -0.098 < at.y < -0.09 else 0),
            smooth=True,
            blend=True,
        )
        for x, z in ((-0.07, 0.21), (0.07, 0.21)) if is_grand else ((0, 0.24),):
            with m.at(x, -0.124, z):
                m.ball(0.015, dark, scale=(1, 0.6, 1), sides=8)
        if is_grand:  # a roll along its top, and a padded flap below that
            roll = [(0.185 * math.cos(a), -0.055, 0.365 + 0.11 * math.sin(a)) for a in (math.pi * (k / 14 - 0.03) for k in range(16))]
            m.tube(roll, 0.052, light, sides=14)
            for x, y, z in (roll[0], roll[-1]):
                with m.at(x, y, z):
                    m.ball(0.052, light, sides=14)
            turns = [math.tau * k / 28 for k in range(28)]
            flap = [
                (math.copysign(abs(math.cos(a)) ** 0.45, math.cos(a)), math.copysign(abs(math.sin(a)) ** 0.45, math.sin(a))) for a in turns
            ]
            with m.at(0, -0.1, 0.335):
                r.stone(
                    m,
                    [(0.165 * x, 0.075 * z) for x, z in flap],
                    0.045,
                    light,
                    rounds=((1, 0), (1, 0.4), (0.96, 0.75), (0.85, 0.95), (0.5, 1)),
                )
    for s in (-1, 1):
        with m.at(s * 0.205, -0.02):
            m.box(0.085, 0.36, 0.2, dark, bevel=0.015)
        rings = []
        for y, share in ((-0.222, 0.72), (-0.212, 0.95), (-0.19, 1), (0.13, 1.04), (0.17, 0.8)):
            turns = (math.tau * k / 18 for k in range(18))
            rings.append([(s * 0.212 + 0.066 * share * math.cos(a), y, 0.22 + 0.066 * share * math.sin(a)) for a in turns])
        m.loft(rings[::-1], color, smooth=True)
        with m.at(s * 0.212, -0.221, 0.22, tilt=90):
            m.lathe([(0.043, 0), (0.036, 0.006), (0, 0.007)], dark, sides=14)
    if is_grand:
        for k in range(9):
            with m.at(-0.2 + k * 0.05, -0.215, 0.012):
                m.lathe([(0.03, 0), (0.023, 0.07), (0, 0.07)], (dark, color)[k % 2], sides=8, squash=0.6)
    m.spot(kind, y=-0.04, z=f.SEAT)


def files(m):
    """A chest of drawers with books on it."""
    m.box(0.5, 0.3, 0.5, "#4a5560", bevel=0.012)
    for z in (0.05, 0.27):
        with m.at(0, -0.152, z):
            m.box(0.43, 0.018, 0.19, "#66727e", bevel=0.007)
            with m.at(0, -0.014, 0.12):
                m.box(0.12, 0.006, 0.045, "#3a4450")
                with m.at(0, -0.003, 0.006):
                    m.box(0.1, 0.006, 0.033, "#efe9d8")
            m.tube([(-0.06, -0.01, 0.07), (-0.05, -0.034, 0.065), (0.05, -0.034, 0.065), (0.06, -0.01, 0.07)], 0.008, f.GOLD, sides=6)
    with m.at(0, 0.02, 0.5):
        for i, (color, wide, high, lean) in enumerate(
            (
                ("#2f7d5b", 0.05, 0.19, 0),
                ("#b8453c", 0.035, 0.16, 0),
                ("#2f6a4a", 0.05, 0.2, 0),
                ("#d9a83a", 0.03, 0.15, 0),
                ("#3f5a7a", 0.045, 0.18, -14),
            )
        ):
            with m.at(-0.16 + i * 0.052, lean=lean):
                m.box(wide * 0.92, 0.13, high, color)
                with m.at(0, -0.066, high * 0.62):
                    m.box(wide * 0.7, 0.004, 0.02, "#e8d8a0")
        with m.at(0.15, 0, 0):
            m.box(0.13, 0.17, 0.035, "#7a4a32")
            with m.at(0.01, 0, 0.035, turn=14):
                m.box(0.12, 0.16, 0.03, "#2f7d5b")


def floor_lamp(m, h=0.85):
    m.lathe([(0.1, 0), (0.1, 0.012), (0.06, 0.025), (0.02, 0.045), (0.014, 0.08)], "#a87a2e", sides=16)
    m.cyl(0.013, h - 0.1, "#c99a3a", sides=8)
    for z in (0.3, h - 0.2):
        with m.at(z=z):
            m.ball(0.022, "#d9ad4e", scale=(1, 1, 0.7), sides=8)
    with m.at(z=h - 0.12):
        r.lamp_shade(m, 0.195, 0.24)


def oil_lamp(m):
    """Burning in a glass chimney."""
    brass = "#b8762e"
    m.lathe(
        [(0.07, 0), (0.068, 0.012), (0.03, 0.03), (0.026, 0.045), (0.06, 0.075), (0.062, 0.105), (0.035, 0.135), (0.04, 0.15), (0, 0.15)],
        brass,
        sides=16,
    )
    m.tube([(0.055, 0, 0.12), (0.085, 0, 0.11), (0.09, 0, 0.07), (0.06, 0, 0.05)], 0.007, brass, sides=6)
    with m.at(z=0.15):
        m.lathe([(0.032, 0), (0.05, 0.045), (0.045, 0.08), (0.026, 0.12), (0.028, 0.17)], "#ffe7b0", sides=14, material="glass")
        m.lathe([(0.014, 0.0), (0.019, 0.03), (0.009, 0.065), (0, 0.085)], "#ffb52e", sides=8, material="glow")
    for z in (0.15, 0.318):
        with m.at(z=z):
            m.tube(
                [(0.03 * math.cos(a), 0.03 * math.sin(a), 0) for a in (math.tau * k / 14 for k in range(15))],
                0.004,
                "#ffe7b0",
                sides=4,
                material="glow",
            )


def desk_lamp(m, color="#2f7d5b"):
    """Its shade looks toward -Y."""
    m.lathe([(0.065, 0), (0.06, 0.014), (0, 0.02)], color, sides=14)
    m.tube([(0, 0, 0.015), (0, 0.05, 0.12), (0, 0.02, 0.22), (0, -0.05, 0.25)], 0.01, "#565c66", sides=6)
    with m.at(0, -0.07, 0.215, tilt=-28):
        m.lathe([(0.075, 0), (0.055, 0.045), (0.02, 0.07), (0, 0.075)], color, sides=14)
        with m.at(z=0.004):
            m.cyl(0.066, 0.006, "#fff0b8", sides=12, material="glow")


def keyboard(m):
    m.box(0.27, 0.11, 0.014, "#8d9aa4")
    for j in range(4):
        for i in range(9 if j else 5):
            with m.at((i - 4) * 0.028 if j else (i - 2) * 0.05, -0.036 + j * 0.024, 0.014):
                m.box(0.022 if j else 0.042, 0.018, 0.006, "#cdd6dc", top=(0.8, 0.8))


def telephone(m):
    """Large and red, with its receiver across the back and a pale pad of keys."""
    red = "#cf5a5e"
    m.loft(
        [
            [(x * w, y, z) for x, y in ((-1, -0.09 * s), (1, -0.09 * s), (1, 0.09), (-1, 0.09))]
            for w, s, z in ((0.1, 1, 0), (0.1, 1, 0.025), (0.08, 0.2, 0.085))
        ],
        red,
    )
    with m.at(0, -0.056, 0.055, tilt=38):
        m.box(0.12, 0.085, 0.006, "#f0dcd0")
        for i in range(12):
            with m.at((i % 3 - 1) * 0.034, (i // 3 - 1.5) * 0.02, 0.006):
                m.box(0.024, 0.013, 0.005, "#b0474c")
    with m.at(0, 0.05, 0.1):
        m.tube([(0.13 * k / 4, 0, 0.022 - 0.022 * (k / 4) ** 2) for k in range(-4, 5)], 0.019, "#dd6f72", sides=8)
        for s in (-1, 1):
            with m.at(s * 0.12, 0, -0.024):
                m.lathe([(0.032, 0), (0.034, 0.012), (0.02, 0.034), (0, 0.036)], "#dd6f72", sides=10)
    m.tube([(-0.13, 0.05, 0.08), (-0.17, 0.0, 0.01), (-0.12, -0.05, 0.006), (-0.09, -0.03, 0.012)], 0.006, "#8f3a3e", sides=5)


def shovel(m):
    """For snow, leaning on a wall behind the origin."""
    green, dark = "#36a080", "#257058"
    with m.at(tilt=-8):
        blade = [
            (-0.12, 0.02),
            (-0.09, 0),
            (0.09, 0),
            (0.12, 0.02),
            (0.125, 0.2),
            (0.06, 0.28),
            (0.02, 0.33),
            (-0.02, 0.33),
            (-0.06, 0.28),
            (-0.125, 0.2),
        ]
        m.slab(blade, 0.02, green)
        for x in (-0.115, 0.115):
            m.tube([(x * 0.85, -0.012, 0.005), (x, -0.02, 0.1), (x * 1.04, -0.012, 0.2), (x * 0.5, -0.004, 0.29)], 0.012, dark, sides=6)
        m.tube([(0, -0.01, 0.06), (0, -0.012, 0.3)], 0.012, dark, sides=6)
        with m.at(0, 0.005, 0.3):
            m.cyl(0.018, 0.66, green, sides=10)
        m.tube([(-0.08, 0.005, 0.97), (0.08, 0.005, 0.97)], 0.022, dark, sides=10)


def binoculars(m):
    """Hanging from their strap on a post behind the origin, their wide ends out."""
    dark, light = "#2c3440", "#4a5564"
    barrel = [
        (0.044, 0),
        (0.05, 0.004),
        (0.05, 0.022),
        (0.042, 0.03),
        (0.038, 0.075),
        (0.026, 0.09),
        (0.026, 0.125),
        (0.032, 0.13),
        (0.032, 0.15),
        (0, 0.15),
    ]
    with m.at(0, -0.04, 0.02, tilt=-58):
        for x in (-0.052, 0.052):
            with m.at(x):
                m.lathe(barrel, dark, sides=14, open_ends=(True, False))
                with m.at(z=0.012), m.at(tilt=180):
                    m.cyl(0.044, 0.003, "#8fb8d8", sides=14)
        with m.at(z=0.055):
            m.box(0.07, 0.026, 0.05, light, bevel=0.006)
    m.tube([(-0.08, 0.02, 0.08), (-0.065, 0.03, 0.24), (0, 0.05, 0.36), (0.065, 0.03, 0.24), (0.08, 0.02, 0.08)], 0.007, "#8a4a32", sides=5)
    with m.at(0, 0.06, 0.36, tilt=90):
        m.cyl(0.014, 0.05, f.METAL_DARK, sides=8)


def tackle_box(m):
    for wide, deep, z, high, shade in (
        (0.27, 0.16, 0, 0.055, "#b9b2b0"),
        (0.28, 0.17, 0.055, 0.03, "#8f2c30"),
        (0.27, 0.16, 0.085, 0.05, "#c03a40"),
    ):
        with m.at(z=z):
            m.box(wide, deep, high, shade, bevel=0.008, top=(0.9, 0.7) if z > 0.08 else (1, 1))
    m.tube([(-0.05, 0, 0.13), (-0.045, 0, 0.17), (0.045, 0, 0.17), (0.05, 0, 0.13)], 0.01, "#d8d2cc", sides=8)
    for x in (-0.08, 0.08):
        with m.at(x, -0.088, 0.05):
            m.box(0.03, 0.012, 0.04, f.METAL)


def fishing_rod(m):
    """Leaning on a wall behind the origin, its line wound up."""
    m.tube([(0, 0, 0), (-0.02, 0.04, 0.45), (-0.05, 0.1, 1.25)], 0.009, DARK, sides=6)
    m.tube([(0, 0, 0.02), (-0.008, 0.015, 0.2)], 0.015, "#c9a873", sides=8)
    with m.at(-0.012, -0.015, 0.27), m.at(lean=90):
        m.lathe([(0.036, -0.018), (0.038, 0), (0.036, 0.018), (0, 0.019)], "#5f78a0", sides=12)
        with m.at(z=0.02):
            m.cyl(0.012, 0.014, f.GOLD, sides=8)
    m.tube(
        [(-0.012, -0.035, 0.29), (-0.045, 0.03, 0.8), (-0.054, 0.08, 1.2), (-0.075, 0.06, 1.05), (-0.08, 0.045, 0.86)],
        0.0025,
        "#e8e4d8",
        sides=3,
    )
    with m.at(-0.08, 0.045, 0.83):
        m.ball(0.022, lambda face: "#d8403a" if face.normal.z > 0 else "#ffffff", sides=8)


def rucksack(m, color="#6a4a9a", pocket="#a9a4b8"):
    dark = mixed(color, "#101018", 0.4)
    m.box(0.2, 0.13, 0.27, color, bevel=0.045)
    with m.at(0, -0.078, 0.02):
        m.box(0.15, 0.05, 0.12, pocket, bevel=0.02)
        with m.at(0, -0.027, 0.085):
            m.box(0.12, 0.004, 0.007, dark)
    with m.at(0, -0.055, 0.19):
        m.ball(0.09, mixed(color, "#ffffff", 0.12), scale=(1.05, 0.5, 0.7), sides=12)
    for s in (-1, 1):
        m.tube([(s * 0.075, -0.07, 0.24), (s * 0.1, -0.085, 0.14), (s * 0.085, -0.07, 0.03)], 0.01, dark, sides=5)
    m.tube([(-0.035, 0, 0.26), (-0.03, 0, 0.31), (0.03, 0, 0.31), (0.035, 0, 0.26)], 0.009, dark, sides=6)


def water_bottle(m, color="#5f8fb8", lid="#3a5a86"):
    side = [(0.043, 0), (0.048, 0.01), (0.048, 0.06), (0.044, 0.068), (0.048, 0.076), (0.047, 0.13), (0.03, 0.155), (0.03, 0.165)]
    m.lathe(side, color, sides=14)
    with m.at(z=0.16):
        m.lathe([(0.036, 0), (0.036, 0.035), (0, 0.037)], lid, sides=12)


def radio(m):
    """To talk over from far away, with an aerial."""
    m.box(0.085, 0.05, 0.17, "#2c3440", bevel=0.01)
    with m.at(0, -0.026):
        for z in (0.03, 0.045, 0.06):
            with m.at(z=z):
                m.box(0.055, 0.004, 0.006, "#66727e")
        with m.at(z=0.1):
            m.box(0.05, 0.004, 0.035, "#9ed0a0", material="glow")
    with m.at(-0.025, 0, 0.165):
        m.cyl(0.008, 0.13, "#1c222c", sides=6)
    with m.at(0.02, 0, 0.165):
        m.cyl(0.012, 0.02, "#66727e", sides=8)
