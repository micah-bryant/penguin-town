"""Dark round-cornered club: a glowing jukebox and mirror ball over the sign, a red canopy and big speakers."""

import math

WALL = "#4a4f5c"
WALL_LIGHT = "#666c7b"
WALL_DARK = "#33363f"
RED = "#a63a22"
RED_DARK = "#8c2716"
GOLD = "#e9b52b"
TEAL = "#35c3cf"
TEAL_LIGHT = "#9af0ee"
STAR = "#fff04a"


def star(m, r, color):
    points = []
    for k in range(10):
        a = math.pi / 2 + math.pi * k / 5
        reach = r if k % 2 == 0 else r * 0.45
        points.append((reach * math.cos(a), reach * math.sin(a)))
    m.slab(points, 0.02, color, material="glow")


def arch(half, rise, n, base=0):
    """Points over an arch from right to left."""
    return [(half * math.cos(math.pi * k / n), base + rise * math.sin(math.pi * k / n)) for k in range(n + 1)]


def jukebox(m):
    n = m.q(28, 9)
    m.slab([(-0.42, 0), (0.42, 0), *arch(0.42, 0.42, n, 0.62)], 0.4, "#2a7f9c")
    with m.at(y=-0.02):
        m.slab([(-0.24, 0.1), (0.24, 0.1), *arch(0.24, 0.24, n, 0.66)], 0.1, "#c9871c")
    for r, color in ((0.37, TEAL), (0.28, TEAL_LIGHT)):
        tube = [(r, -0.03, 0.02), (r, -0.03, 0.3), *((x, -0.03, z) for x, z in arch(r, r, n, 0.62)), (-r, -0.03, 0.3), (-r, -0.03, 0.02)]
        m.tube(tube, 0.05, color, material="glow")
    # Gold bands clamp the tubes, and a grille fills the top of the arch.
    for side in (-1, 1):
        with m.at(side * 0.33, -0.04, 0.52):
            m.box(0.25, 0.16, 0.08, GOLD, bevel=m.q(0.015, 0))
        with m.at(side * 0.19, -0.04, 0.9, lean=side * 30):
            with m.at(z=-0.1):
                m.box(0.08, 0.16, 0.22, GOLD, bevel=m.q(0.015, 0))
    with m.at(y=-0.06, z=0.74):
        m.slab([(-0.19, 0), (0.19, 0), *arch(0.19, 0.17, n)], 0.06, GOLD)
        with m.at(y=-0.012, z=0.03):
            m.slab([(-0.12, 0), (0.12, 0), *arch(0.12, 0.1, n)], 0.06, "#5b3a12")
    # Mirror ball.
    with m.at(0, -0.17, 0.5, scale=1.3):
        facets = m.q(20, 10)
        shades = ("#f3f5f8", "#c4cad3", "#e0e4ea", "#a9b0bb")

        def shade(face):
            c = face.calc_center_median()
            return shades[(int((math.atan2(c.y, c.x) + math.pi) * 3.2) + int((c.z + 1) * 17)) % 4]

        profile = [(0.215 * math.sin(math.pi * i / (facets // 2)), -0.215 * math.cos(math.pi * i / (facets // 2))) for i in range(1, facets // 2)]
        m.lathe([(0, -0.215), *profile, (0, 0.215)], shade, sides=facets, smooth=False)


def speaker(m):
    m.box(0.3, 0.24, 0.52, "#3a3d46", bevel=m.q(0.015, 0))
    with m.at(y=-0.122, z=0.02):
        m.box(0.26, 0.01, 0.48, "#5a5e69")
    for z, r in ((0.17, 0.11), (0.39, 0.07)):
        with m.at(0, -0.125, z, tilt=90):
            m.lathe([(r, 0), (r * 0.95, 0.03), (r * 0.75, 0.03), (r * 0.3, 0.012), (0, 0.025)], "#c9ccd4", sides=m.q(32, 8), smooth=False)


def build(m):
    m.flare = 0.02
    w, d = 2.5, 1.9
    with m.at(0, 0.36):
        front = -d / 2
        m.box(w, d, 1.1, WALL)
        m.box(w + 0.1, d + 0.1, 0.16, WALL_DARK, bevel=m.q(0.02, 0))
        for x in (-1.12, -0.62, 0.62, 1.12):
            with m.at(x, front - 0.02):
                m.box(0.16, 0.08, 1.1, WALL_LIGHT, bevel=m.q(0.015, 0))
        with m.at(z=1.1):
            m.box(w + 0.14, d + 0.14, 0.13, WALL_LIGHT, bevel=m.q(0.03, 0))
            with m.at(z=0.13):
                m.box(w + 0.02, d + 0.02, 0.05, WALL_DARK)
        # Upper storey, set back behind the jukebox.
        with m.at(0, 0.25, 1.28):
            m.box(w - 0.2, d - 0.5, 0.7, WALL)
            with m.at(z=0.7):
                m.box(w - 0.1, d - 0.4, 0.08, WALL_LIGHT, bevel=m.q(0.015, 0))
            with m.at(z=0.78):
                m.snow(w - 0.1, d - 0.4, 0.1, drip=0.08, seed=4)
        with m.at(0, front + 0.14, 1.28):
            with m.at(scale=1.2):
                jukebox(m)

        # Spotlights on drums, and colored stage lights above.
        for side in (-1, 1):
            with m.at(side * 0.78, front + 0.22, 1.28):
                m.cyl(0.2, 0.2, "#23252c", top=0.22, sides=m.q(36, 10))
                with m.at(z=0.2):
                    m.cyl(0.2, 0.03, "#fbf3b5", sides=m.q(36, 10), material="glow")
            for x, color in ((1.02, "#ff7ad9"), (0.76, "#8dff9a")):
                with m.at(side * x, front + 0.48, 1.78, tilt=62):
                    m.cyl(0.07, 0.16, "#2a2c33", top=0.1, sides=m.q(24, 8))
                    with m.at(z=0.155):
                        m.cyl(0.085, 0.015, color if side < 0 else ("#ff6b5e" if x > 1 else "#7fe8d8"), sides=m.q(24, 8), material="glow")

        # The sign stands on the ledge.
        with m.at(0, front - 0.14, 1.31):
            m.text("NIGHT CLUB", 0.3, GOLD, depth=0.07, bold=0.035, width=2.3)

        # Canopy over the door.
        n = m.q(28, 8)
        with m.at(0, front - 0.5, 0.64):
            m.slab(arch(0.47, 0.4, n), 0.52, RED)
            for k in range(m.q(5, 3)):
                with m.at(y=0.02 + k * 0.48 / m.q(5, 3)):
                    m.tube([(x, 0, z) for x, z in arch(0.475, 0.405, n)], 0.014, RED_DARK, sides=m.q(8, 4))
            with m.at(y=-0.012):
                m.slab([(-0.47, -0.07), (0.47, -0.07), (0.47, 0.0), (-0.47, 0.0)], 0.03, RED_DARK)
            for x, z, r in ((-0.22, 0.12, 0.07), (0, 0.18, 0.1), (0.22, 0.12, 0.07)):
                with m.at(x, -0.02, z):
                    star(m, r, STAR)
            for side in (-1, 1):
                with m.at(side * 0.45, 0.02, -0.64):
                    m.cyl(0.018, 0.64, "#b9bec8", sides=m.q(16, 5))
        with m.at(0, front):
            with m.at(y=-0.02):
                m.box(0.7, 0.06, 0.66, WALL_DARK)
            with m.at(y=-0.04):
                m.door(0.44, 0.56, "#9aa0ab", "#6b707c", pane="#f7f3a8", leaves=2, glass=(0.7, 0.5))
            with m.at(y=-0.42):
                m.box(0.56, 0.84, 0.025, RED)
                for side in (-1, 1):
                    with m.at(side * 0.265):
                        m.box(0.03, 0.845, 0.03, RED_DARK)
            # Neon columns and speakers.
            for side in (-1, 1):
                for x in (0.48, 0.58):
                    m.tube([(side * x, -0.06, 0.16), (side * x, -0.06, 1.0)], 0.048, TEAL_LIGHT if x < 0.5 else TEAL, material="glow")
                with m.at(side * 0.53, -0.06):
                    m.cyl(0.14, 0.17, WALL_LIGHT, sides=m.q(28, 8))
                with m.at(side * 0.93, -0.14, 0.5, turn=side * 12):
                    speaker(m)
                with m.at(side * 0.93, -0.1, 0.42):
                    m.box(0.22, 0.2, 0.08, WALL_DARK)
            # Rope beside the carpet.
            for x in (0.52, 0.88):
                with m.at(x, -0.62):
                    m.cyl(0.05, 0.02, GOLD, sides=m.q(20, 8))
                    m.cyl(0.013, 0.25, GOLD, sides=m.q(12, 5))
                    with m.at(z=0.26):
                        m.ball(0.026, GOLD, sides=m.q(16, 5))
            m.tube([(0.52, -0.62, 0.22), (0.62, -0.62, 0.16), (0.78, -0.62, 0.16), (0.88, -0.62, 0.22)], 0.016, RED)

        # Star posters on the other sides.
        for turn, x, y in ((90, w / 2, 0), (-90, -w / 2, 0), (180, 0, d / 2)):
            with m.at(x, y, 0.3, turn=turn):
                with m.at(y=-0.02):
                    m.box(0.9, 0.06, 0.6, WALL_LIGHT)
                    with m.at(y=-0.012, z=0.04):
                        m.box(0.82, 0.06, 0.52, "#5a2f6e")
                for px, r in ((-0.24, 0.1), (0, 0.15), (0.24, 0.1)):
                    with m.at(px, -0.08, 0.3):
                        star(m, r, STAR)
