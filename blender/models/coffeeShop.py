"""Brick corner cafe with a striped awning, a tall sign and a table outside."""

import math

BRICK = "#7a4038"
BRICK_DARK = "#5f302b"
QUOIN = "#b0685a"
TRIM = "#cdb39b"
CUP = "#ace4e1"
SIGN = "#a8705f"
RED = "#9c3530"
GREY = "#474a52"
GOLD = "#e0b02c"
TEAL = "#3f8f7f"
STONE = "#a9574f"


def brick_wall(m, w, d, h):
    m.box(w, d, h, BRICK)
    quoins = m.q(9, 5)
    for x in (-1, 1):
        for i in range(quoins):
            with m.at(x * (w / 2 - 0.02), -d / 2 + 0.02, h * (i + 0.15) / quoins):
                m.box(0.1 if i % 2 else 0.07, 0.07, h / quoins * 0.7, QUOIN, bevel=m.q(0.008, 0))


def table(m):
    m.cyl(0.07, 0.015, "#54433d", sides=m.q(20, 8))
    m.cyl(0.018, 0.14, "#54433d", sides=m.q(12, 5))
    with m.at(z=0.14):
        m.cyl(0.135, 0.02, "#ffffff", sides=m.q(32, 10))
    with m.at(0.03, -0.02, 0.16):
        m.cyl(0.02, 0.035, TEAL, top=0.028, sides=m.q(16, 6))
    for side in (-1, 1):
        with m.at(side * 0.2, 0.0, 0, turn=side * 12):
            with m.at(z=0.07):
                m.box(0.1, 0.11, 0.03, TEAL, bevel=m.q(0.01, 0))
            with m.at(side * 0.05, 0, 0.08, lean=side * 12):
                m.box(0.025, 0.11, 0.15, TEAL, bevel=m.q(0.01, 0))
            m.cyl(0.03, 0.07, "#54433d", sides=m.q(12, 5))


def build(m):
    with m.at(0.03, 0, scale=0.94):  # keeps the snow and signs inside the footprint
        shop(m)


def shop(m):
    m.flare = 0.03
    m.stretch = 1.08
    # The building leans on two blocks: a lower left wing and a taller right one.
    with m.at(0, 0.3, 0):
        with m.at(-0.47, 0.02):
            brick_wall(m, 0.82, 1.1, 1.32)
            with m.at(z=1.32):
                with m.at(-0.02):
                    m.box(0.85, 1.18, 0.07, TRIM, bevel=m.q(0.015, 0))
            with m.at(z=1.39):
                m.snow(0.92, 1.18, 0.1, drip=0.07, seed=1)
        with m.at(0.36, 0):
            brick_wall(m, 1.0, 1.14, 1.66)
            with m.at(z=1.66):
                m.box(1.1, 1.24, 0.1, TRIM, bevel=m.q(0.02, 0))
            with m.at(z=1.76):
                m.snow(1.1, 1.24, 0.12, drip=0.07, seed=4)
        with m.at(0, 0.0, 0):
            m.box(1.78, 1.18, 0.08, BRICK_DARK)

        # Upstairs windows.
        for x in (0.14, 0.56):
            with m.at(x, -0.57, 1.06):
                m.window(0.27, 0.44, TRIM, bars=(2, 2), arch=0.13, sill=TRIM)
            with m.at(x, -0.64, 1.51):
                m.snow(0.34, 0.12, 0.05, drip=0.05, seed=x * 9)
        # A rolled paper notice on the left wing.
        with m.at(-0.36, -0.57, 1.04):
            m.box(0.44, 0.04, 0.2, "#c3c8cf", bevel=m.q(0.015, 0))
            with m.at(y=-0.025, z=0.1):
                m.text("NEWS", 0.1, "#3d424b", depth=0.01, width=0.32)
            for z in (0.0, 0.2):
                with m.at(-0.23, -0.01, z, lean=90):
                    m.cyl(0.035, 0.46, "#aab0b9", sides=m.q(16, 6))
            for x in (-0.15, 0.15):
                with m.at(x, 0, 0.23):
                    m.box(0.03, 0.06, 0.06, GOLD)
        # Other sides.
        for turn, x, y, wide in ((90, 0.86, 0, 1), (-90, -0.88, 0.12, 1), (180, 0.36, 0.57, 0), (180, -0.47, 0.59, 0)):
            for shift in ((-0.26, 0.26) if wide else (0,)):
                with m.at(x, y, 1.0 if x > 0 else 0.75, turn=turn):
                    with m.at(shift):
                        m.window(0.25, 0.36, TRIM, bars=(1, 1), arch=0.1, sill=TRIM)

        # Door on its round steps, under the rounded end of the awning.
        with m.at(-0.42, -0.56, 0):
            for i, r in enumerate((0.34, 0.29, 0.24)):
                with m.at(z=i * 0.045):
                    m.cyl(r, 0.045, STONE if i % 2 == 0 else "#8f463f", sides=m.q(40, 12))
            with m.at(z=0.135):
                m.box(0.36, 0.06, 0.52, TRIM)
                with m.at(y=-0.02):
                    m.box(0.29, 0.05, 0.48, "#66617f", bevel=m.q(0.01, 0))
                for z, h in ((0.08, 0.13), (0.25, 0.18)):
                    with m.at(0, 0.005, z):
                        m.window(0.18, h, "#4d4963", bars=(1, 0), border=0.012)
                with m.at(0.115, -0.06, 0.2):
                    m.ball(0.02, GOLD, sides=m.q(16, 6))
        # Shop window with a cup in it, and a planter below.
        with m.at(0.4, -0.57, 0.3):
            m.window(0.72, 0.36, TRIM, pane="#fbeb86", bars=(0, 0), border=0.04)
            with m.at(-0.02, -0.065, 0.06):
                n = m.q(16, 6)
                bowl = [(0.15 * math.cos(a), 0.14 + 0.14 * math.sin(a)) for a in (math.pi * (1 + k / n) for k in range(n + 1))]
                m.slab(bowl, 0.012, CUP)
                with m.at(0.13, 0, 0.085):
                    m.tube([(0, 0, 0.045), (0.07, 0, 0.04), (0.07, 0, -0.02), (-0.02, 0, -0.04)], 0.014, CUP)
                with m.at(z=-0.025):
                    m.box(0.34, 0.012, 0.025, "#6fb5b5")
        with m.at(0.4, -0.64, 0):
            m.box(0.8, 0.15, 0.17, "#9b5a3c", bevel=m.q(0.012, 0))
            with m.at(z=0.15):
                m.bush(0.76, 0.15, 0.1, seed=2)

        # Awning: straight over the window, a rounded cup with a handle over the door.
        with m.at(0.44, -0.57, 0.93):
            m.awning(0.86, 0.26, 0.17, (GREY, RED), 6)
        with m.at(-0.42, -0.56, 0.68):
            sides = m.q(40, 12)

            def stripe(face):
                angle = math.atan2(face.calc_center_median().y, face.calc_center_median().x)
                return RED if int((angle + math.pi) / (2 * math.pi) * 12) % 2 else GREY

            m.lathe([(0.36, 0), (0.37, 0.12), (0.33, 0.24), (0.24, 0.3)], stripe, sides=sides, smooth=False)
            with m.at(0.2, -0.3, 0.13, turn=-38):  # the cup's handle, clear of the wall
                m.tube([(0, 0, 0.11), (0.1, 0, 0.12), (0.16, 0, 0.03), (0.11, 0, -0.07), (0, 0, -0.08)], 0.03, RED)
            with m.at(z=0.27):
                m.snow(0.58, 0.58, 0.1, drip=0.07, seed=6)
        with m.at(0.44, -0.66, 0.9):
            m.snow(0.84, 0.24, 0.09, drip=0.07, seed=8)

    # The tall sign stands off the left corner.
    with m.at(-0.8, -0.36, 0.42, lean=-1):
        m.box(0.28, 0.09, 1.16, SIGN, bevel=m.q(0.015, 0))
        with m.at(y=0.0, z=-0.025):
            m.box(0.33, 0.07, 1.21, "#6e4338", bevel=m.q(0.015, 0))
        with m.at(0, -0.045, 0.56):
            m.text("COFFEE", 0.145, "#ffe14a", vertical=True, depth=0.03)
        with m.at(z=1.19):
            m.snow(0.36, 0.16, 0.1, drip=0.07, seed=3)
    with m.at(-0.78, -0.3, 0.36):
        m.tube([(0, 0, 0), (0.06, 0.03, -0.05), (0.1, 0.1, -0.03)], 0.022, GOLD)
    with m.at(-0.82, -0.36, 1.66):
        m.ball(0.06, GOLD, scale=(1, 1, 0.8), sides=m.q(20, 7))
        m.tube([(0, 0, 0.0), (0.01, 0, 0.1), (0.07, 0.02, 0.14), (0.13, 0.05, 0.1), (0.14, 0.1, 0.0)], 0.02, GOLD)

    with m.at(0.42, -0.69, scale=1.25):
        table(m)
