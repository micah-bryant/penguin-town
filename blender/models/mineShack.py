"""Crooked red barn over the mine, with a hoist, a lookout on the roof and cart rails."""

from lib import GLASS

WALL = "#934257"
WALL_DARK = "#742c3f"
ROOF = "#b04c66"
ROOF_LIGHT = "#c56a80"
TRIM = "#a5684f"


def pane(m, w, h, bars=(1, 1)):
    m.window(w, h, TRIM, pane=GLASS, bars=bars, border=0.045)


def planks(m, w, d, rise, count):
    """Boards lying down both slopes."""
    for i in range(count):
        with m.at(y=d * ((i + 0.5) / count - 0.5)):
            m.gable(w, d / count - 0.012, rise, ROOF if i % 2 else ROOF_LIGHT)


def build(m):
    m.flare = 0.03
    front = -0.75
    with m.at(-0.1, 0.1):
        # Main barn.
        with m.at(y=front):
            m.slab([(-0.62, 0), (0.62, 0), (0.62, 1.15), (0, 1.95), (-0.62, 1.15)], 1.65, WALL, back_face=True)
            for x in (-0.5, -0.36, 0.36, 0.5):
                with m.at(x, -0.008):
                    m.box(0.02, 0.02, 1.2, WALL_DARK)
        with m.at(0, 0.07, 1.15):
            planks(m, 1.24, 1.85, 0.8, m.q(9, 5))
        # Lean-tos on both sides.
        for side, wide, low, high in ((-1, 0.4, 0.72, 1.05), (1, 0.6, 0.62, 1.0)):
            x1, x2 = side * 0.6, side * (0.6 + wide)
            shape = [(x1, 0), (x2, 0), (x2, low), (x1, high)]
            with m.at(y=front + 0.05):
                m.slab(shape if side > 0 else shape[::-1], 1.5, WALL_DARK if side > 0 else WALL, back_face=True)
            rise = high - low
            with m.at(side * 0.58, 0.04, high + 0.03):
                count = m.q(8, 4)
                for i in range(count):
                    cut = [
                        (0, 0),
                        (side * (wide + 0.12), -rise * (wide + 0.12) / wide),
                        (side * (wide + 0.12), -rise * (wide + 0.12) / wide + 0.05),
                        (0, 0.05),
                    ]
                    with m.at(y=1.65 * (i / count - 0.5)):
                        m.slab(cut if side > 0 else cut[::-1], 1.65 / count - 0.012, ROOF if i % 2 else ROOF_LIGHT, back_face=True)

        with m.at(y=front):
            # Way into the mine, under an awning and the sign.
            with m.at(y=-0.012):
                m.slab([(-0.27, 0), (0.27, 0), (0.27, 0.72), (-0.27, 0.72)], 0.03, "#2c0f16")
            for x in (-0.3, 0.3):
                with m.at(x, -0.02):
                    m.box(0.07, 0.07, 0.76, TRIM)
            with m.at(0, 0, 0.94):
                m.awning(0.72, 0.2, 0.16, ("#d98f63", "#bd7049"), m.q(8, 6), frill=0.03)
            with m.at(y=-0.06, z=0.96):
                m.box(0.62, 0.06, 0.24, "#dc9a68", bevel=0.012)
                with m.at(y=-0.03, z=0.12):
                    m.text("MINE", 0.14, "#3a1a14", depth=0.015, bold=0.03)
            with m.at(0, 0, 1.3):
                pane(m, 0.24, 0.3)
            for x, z in ((-0.81, 0.3), (0.9, 0.2)):
                with m.at(x, 0.05, z):
                    pane(m, 0.2, 0.3)
        for turn, x in ((90, 1.2), (-90, -1.0)):
            for y in (-0.35, 0.35):
                with m.at(x, y + 0.05, 0.2, turn=turn):
                    pane(m, 0.24, 0.28)
        with m.at(0, 0.9, 0.5, turn=180):
            pane(m, 0.4, 0.4, bars=(1, 1))

        # Lookout on the ridge.
        with m.at(0.18, 0.28, 1.6, lean=2):
            m.box(0.42, 0.42, 0.72, WALL)
            for turn in (0, 90, 180, 270):
                with m.at(turn=turn), m.at(0, -0.21, 0.44):
                    m.window(0.2, 0.16, TRIM, pane=GLASS, bars=(0, 0), border=0.03)
            with m.at(z=0.72):
                with m.at(y=-0.21):
                    m.slab([(-0.21, 0), (0.21, 0), (0, 0.22)], 0.42, WALL, back_face=True)
                planks(m, 0.42, 0.6, 0.22, m.q(4, 2))

        # Hoist above the door.
        with m.at(0, front - 0.2, 1.78):
            m.box(0.09, 0.6, 0.09, TRIM)
            with m.at(0, -0.2, -0.1):
                with m.at(-0.04, 0, 0, lean=90):
                    m.cyl(0.085, 0.08, "#4b4a55", sides=m.q(20, 8))
                m.tube([(0, 0, -0.05), (0, 0, -0.14)], 0.014, "#3a3942")
                m.tube([(0, 0, -0.14), (0.05, 0, -0.19), (0.03, 0, -0.25), (-0.03, 0, -0.24)], 0.018, "#6a6975")

        # Rails with a cart full of ore.
        with m.at(0, front - 0.35):
            for i in range(4):
                with m.at(y=0.2 - i * 0.16):
                    m.box(0.42, 0.06, 0.025, "#7a4f38")
            for x in (-0.13, 0.13):
                with m.at(x, -0.04, 0.02):
                    m.box(0.025, 0.62, 0.03, "#9aa0ab")
            with m.at(0, -0.1, 0.1):
                m.box(0.28, 0.32, 0.18, "#6c6f7c", top=(1.25, 1.15))
                for x, y, r in ((-0.06, -0.07, 0.09), (0.07, 0.0, 0.1), (-0.04, 0.09, 0.09)):
                    with m.at(x, y, 0.19):
                        m.ball(r, "#3f3d47" if x < 0 else "#e0b43a", sides=m.q(10, 5))
                for x in (-0.14, 0.14):
                    for y in (-0.1, 0.1):
                        with m.at(x - 0.015, y, -0.03, lean=90):
                            m.cyl(0.05, 0.03, "#33323b", sides=m.q(16, 6))
        with m.at(0.78, front - 0.2):  # lantern
            m.cyl(0.07, 0.04, "#4a3b35", sides=m.q(16, 6))
            with m.at(z=0.04):
                m.cyl(0.06, 0.12, "#ffe36a", sides=m.q(16, 6), material="glow")
            with m.at(z=0.16):
                m.cyl(0.08, 0.06, "#4a3b35", top=0.02, sides=m.q(16, 6))
