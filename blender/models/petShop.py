"""Cheerful yellow shop with striped awnings and a round paw sign on the corner."""

WALL = "#e0d387"
WALL_DARK = "#c2b465"
WOOD = "#d9a55c"
WOOD_DARK = "#a8733a"
ORANGE = "#ef7a24"
AMBER = "#d88a12"
GLASS = "#a9b4ba"
GREEN = "#3f9a3f"
TRIM = "#b5a084"
YELLOW = "#f0e11a"


def paw(m):
    """The round sign: a paw print on a blue disc, facing -Y."""
    with m.at(tilt=90):
        m.lathe([(0.25, 0), (0.25, 0.05), (0.22, 0.07), (0, 0.07)], "#f2cf2e", sides=m.q(48, 14))
        with m.at(z=0.065):
            m.lathe([(0.205, 0), (0.2, 0.02), (0, 0.02)], "#2fa3dd", sides=m.q(48, 14))
    with m.at(y=-0.09):
        with m.at(z=-0.045):
            m.ball(0.085, "#ffffff", scale=(1.1, 0.25, 0.85), sides=m.q(24, 8))
        for x, z in ((-0.115, 0.025), (-0.045, 0.085), (0.045, 0.085), (0.115, 0.025)):
            with m.at(x, 0, z):
                m.ball(0.036, "#ffffff", scale=(0.9, 0.4, 1.15), sides=m.q(16, 6))


def build(m):
    with m.at(-0.03, 0, scale=0.95):  # keeps the snow and signs inside the footprint
        shop(m)


def shop(m):
    m.flare = 0.055
    m.stretch = 1.1
    w, d, h = 1.16, 1.3, 1.72
    with m.at(0.32, 0.2):
        front = -d / 2
        m.box(w, d, h, WALL)
        m.box(w + 0.06, d + 0.06, 0.07, "#b3a888")
        with m.at(z=h):
            m.box(w + 0.1, d + 0.1, 0.16, TRIM, bevel=m.q(0.015, 0))
        with m.at(z=h + 0.16):
            m.snow(w + 0.04, d + 0.04, 0.1, drip=0.06, seed=7)
        for x in (-1, 1):
            with m.at(x * (w / 2 - 0.03), front + 0.01):
                m.box(0.07, 0.1, h, WALL_DARK)

        # Sign.
        with m.at(0, front - 0.04, 1.12):
            m.slab([(-0.56, 0), (0.56, 0), (0.56, 0.4), (0, 0.45), (-0.56, 0.4)], 0.08, AMBER)
            with m.at(y=-0.015):
                m.slab([(-0.5, 0.05), (0.5, 0.05), (0.5, 0.35), (0, 0.395), (-0.5, 0.35)], 0.04, YELLOW)
            with m.at(y=-0.015, z=0.205):
                m.text("PET SHOP", 0.2, "#c9740a", depth=0.025, bold=0.03, width=0.92)

        # Window over wooden boards.
        with m.at(0, front, 0):
            with m.at(y=-0.02, z=0.05):
                m.box(w - 0.14, 0.07, 0.3, WOOD_DARK)
                boards = m.q(6, 4)
                for i in range(boards):
                    with m.at((w - 0.2) * ((i + 0.5) / boards - 0.5), -0.012, 0.025):
                        m.box((w - 0.2) / boards - 0.02, 0.07, 0.25, WOOD)
            with m.at(z=0.39):
                for x in (-0.22, 0.2):
                    with m.at(x, -0.056, 0.02):
                        m.slab([(-0.05, 0), (0.03, 0), (0.13, 0.36), (0.05, 0.36)], 0.01, "#d5dde0")
                m.window(w - 0.24, 0.4, WOOD, pane=GLASS, bars=(0, 0), border=0.045, sill=WOOD)
                with m.at(y=-0.075, z=0.05, lean=-6):
                    m.box(0.42, 0.02, 0.14, "#e0ae4a", bevel=m.q(0.008, 0))
                    with m.at(y=-0.01, z=0.07):
                        m.text("PETS", 0.085, "#5c3a17", depth=0.01)
        with m.at(0, front - 0.02, 1.08):
            m.awning(w - 0.08, 0.25, 0.17, (GREEN, ORANGE), 5, frill=0.07)
        with m.at(0, front - 0.1, 1.07):
            m.snow(w - 0.1, 0.2, 0.09, drip=0.07, seed=3)

        for turn, x, y, shifts in ((90, w / 2, 0, (-0.3, 0.3)), (180, 0, d / 2, (-0.26, 0.26))):
            for shift in shifts:
                for z in (0.5, 1.25):
                    with m.at(x, y, z, turn=turn):
                        with m.at(shift):
                            m.window(0.2, 0.3, TRIM, bars=(0, 1), sill=TRIM)

    # A lower room on the left holds the door.
    with m.at(-0.54, 0.2):
        m.box(0.6, 1.1, 0.92, WALL)
        for i in range(m.q(9, 4)):
            with m.at(z=0.06 + i * 0.86 / m.q(9, 4)):
                m.box(0.612, 1.112, 0.015, WALL_DARK)
        with m.at(z=0.92):
            m.box(0.66, 1.18, 0.05, TRIM)
        with m.at(z=0.97):
            m.snow(0.76, 1.24, 0.12, drip=0.12, seed=9)
        with m.at(-0.02, -0.55):
            with m.at(y=-0.09):
                m.box(0.46, 0.22, 0.06, "#a59a78", bevel=m.q(0.01, 0))
            with m.at(z=0.06):
                m.door(0.3, 0.52, WOOD_DARK, WOOD, pane=GLASS, glass=(0.6, 0.42))
            with m.at(y=-0.02, z=0.84):
                m.awning(0.56, 0.24, 0.17, (GREEN, ORANGE), 4, frill=0.05)
        with m.at(-0.3, 0.05, 0.4, turn=-90):
            m.window(0.3, 0.3, TRIM, sill=TRIM)

    with m.at(-0.56, -0.5, 1.36):
        paw(m)
        for z in (-0.16, 0.16):
            with m.at(0.2, 0.03, z):
                m.box(0.36, 0.03, 0.03, "#8f7a55")
