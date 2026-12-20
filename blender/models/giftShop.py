"""Dark purple shop with a lilac sign, a teal awning and a present hanging over the corner."""

WALL = "#50485c"
WALL_LIGHT = "#6d6480"
SIGN = "#86659a"
PINK = "#f5a3c4"
TEAL = "#3fb3a4"
FRAME = "#b9b4c6"
STONE = "#9b8891"
BRICK = "#a85f48"


def gift(m):
    """The present on its pink panel, facing -Y."""
    m.box(0.36, 0.07, 0.52, "#b5479a", bevel=0.012)
    with m.at(y=-0.04, z=0.1):
        m.box(0.23, 0.06, 0.22, "#f7b9d3", bevel=0.008)
        with m.at(y=-0.006):
            m.box(0.045, 0.06, 0.225, "#a3376f")
            with m.at(z=0.09):
                m.box(0.235, 0.06, 0.04, "#a3376f")
        for side in (-1, 1):  # a ribbon bow
            with m.at(y=-0.01, z=0.23):
                m.tube([(0, 0, 0), (side * 0.07, 0, 0.07), (side * 0.12, 0, 0.05), (side * 0.1, 0, 0.0), (0, 0, 0)], 0.018, "#a3376f")
        with m.at(0, -0.02, 0.235):
            m.ball(0.03, "#c14a88", sides=m.q(16, 6))


def arrow(m):
    """Curves down from the gift panel and points at the door."""
    purple = "#8a5398"
    with m.at(y=-0.03):
        m.slab(
            [(-0.1, 0.0), (-0.1, -0.55), (-0.05, -0.66), (0.04, -0.71), (0.04, -0.6), (0.0, -0.55), (0.0, 0.0)],
            0.06,
            purple,
            back_face=True,
        )
        m.slab([(0.04, -0.78), (0.17, -0.65), (0.04, -0.52)], 0.06, purple, back_face=True)


def build(m):
    with m.at(0, 0, scale=0.96):  # keeps the snow and signs inside the footprint
        shop(m)


def shop(m):
    m.flare = 0.035
    m.stretch = 1.08
    w, d, h = 1.5, 1.3, 1.62
    with m.at(0.05, 0.2):
        m.box(w, d, h, WALL)
        m.box(w + 0.05, d + 0.06, 0.09, STONE)
        for i in range(m.q(4, 0)):  # painted boards
            with m.at(0, 0, 1.1 + i * 0.13):
                m.box(w + 0.008, d + 0.008, 0.008, "#494259")
        with m.at(z=h):
            m.box(w + 0.1, d + 0.1, 0.07, WALL_LIGHT, bevel=0.015)
        with m.at(z=h + 0.07):
            m.snow(w + 0.08, d + 0.08, 0.11, drip=0.06, seed=5)

        front = -d / 2
        for x in (-0.3, 0.32):
            with m.at(x, front, 1.1):
                m.window(0.24, 0.25, FRAME, sill=FRAME)
            with m.at(x, front - 0.06, 1.37):
                m.snow(0.32, 0.12, 0.05, drip=0.05, seed=x * 5, detail=0.6)
        for turn, x, y in ((90, w / 2, 0), (-90, -w / 2, 0), (180, 0, d / 2)):
            for shift in (-0.3, 0.3):
                for z in (0.35, 1.1):
                    with m.at(x, y, z, turn=turn), m.at(shift):
                        m.window(0.24, 0.26, FRAME, sill=FRAME)

        # Sign band and awning.
        with m.at(0, front - 0.04, 0.8):
            m.box(w + 0.06, 0.1, 0.25, "#6f4f8c", bevel=0.012)
            with m.at(y=-0.012, z=0.025):
                m.box(w, 0.1, 0.2, SIGN)
            with m.at(y=-0.06, z=0.125):
                m.text("GIFT SHOP", 0.14, PINK, depth=0.025, bold=0.03, width=1.3)
        with m.at(0, front - 0.02, 0.8):
            m.awning(w + 0.04, 0.26, 0.13, (TEAL,), 1, frill=0)

        # Door on the left, display window on the right.
        with m.at(-0.45, front):
            with m.at(y=-0.07):
                m.box(0.5, 0.24, 0.07, STONE, bevel=0.01)
            with m.at(z=0.07):
                m.door(0.32, 0.53, FRAME, "#7d7a8c", glass=(0.62, 0.66))
        with m.at(0.25, front, 0.13):
            m.window(0.78, 0.48, FRAME, pane="#e6ecb0", bars=(0, 0), border=0.04)
            for x, shirt in ((-0.18, "#5f7a52"), (0.16, "#b5648f")):  # dressed dummies
                with m.at(x, -0.07):
                    m.lathe([(0.1, 0), (0.11, 0.12), (0.05, 0.27), (0, 0.28)], shirt, sides=m.q(24, 8), squash=0.3)
                    with m.at(z=0.32):
                        m.ball(0.065, "#8d7a58", scale=(1, 0.4, 1), sides=m.q(20, 6))

        # Three lamps arching over the edge of the roof.
        for x in (-0.45, 0.02, 0.49):
            with m.at(x, front, h):
                m.tube([(0, 0.03, 0.03), (0, 0.02, 0.26), (0, -0.06, 0.33), (0, -0.14, 0.3), (0, -0.17, 0.1)], 0.014, "#c9d4d4")
                with m.at(0, -0.16, 0.0):
                    m.lathe([(0.14, 0), (0.05, 0.08), (0.025, 0.12), (0, 0.12)], "#62bfa6", sides=m.q(24, 8))
                    m.ball(0.05, "#fff3a0", sides=m.q(16, 6), material="glow")

        # Flags on the right corner.
        for z, color in ((1.2, "#f1cc58"), (0.9, "#e0622c")):
            with m.at(w / 2 - 0.02, front, z, turn=-35):
                m.tube([(0, 0, 0), (0.24, 0, 0.15)], 0.014, "#5a5560")
                with m.at(0.22, 0, 0.13):
                    m.slab([(-0.16, -0.34), (-0.07, -0.29), (0.0, -0.36), (0.0, 0), (-0.17, -0.1)], 0.012, color, back_face=True)

    with m.at(-0.78, -0.5, 1.0, turn=-8):
        gift(m)
    with m.at(-0.8, -0.5, 1.01):
        arrow(m)
    for z in (1.1, 1.35):
        with m.at(-0.64, -0.46, z):
            m.box(0.12, 0.04, 0.03, "#e0b02c")

    # Clothes on a rack outside.
    with m.at(0.45, -0.74):
        for x in (-0.22, 0.22):
            m.tube([(x, -0.05, 0.01), (x, 0.05, 0.01)], 0.014, "#3c3a44")
            m.tube([(x, 0, 0), (x, 0, 0.34)], 0.011, "#3c3a44")
        m.tube([(-0.22, 0, 0.34), (0.22, 0, 0.34)], 0.011, "#3c3a44")
        for x, color in ((-0.13, "#5b6fa8"), (0, "#7fb58f"), (0.13, "#e68aa8")):
            with m.at(x, 0, 0.1, turn=50):
                shirt = [
                    (-0.055, 0),
                    (0.055, 0),
                    (0.055, 0.12),
                    (0.09, 0.1),
                    (0.11, 0.15),
                    (0.05, 0.22),
                    (-0.05, 0.22),
                    (-0.11, 0.15),
                    (-0.09, 0.1),
                    (-0.055, 0.12),
                ]
                m.slab(shirt, 0.03, color, back_face=True)
