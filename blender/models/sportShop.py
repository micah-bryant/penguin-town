"""Winter sports shop: yellow walls, a big blue sign, boards on a post and a heap of tubes."""

from lib import GLASS

WALL = "#dfbf7f"
WALL_DARK = "#c4a05f"
TRIM = "#9a5a3c"
BAND = "#eba12f"
BLUE = "#3c46b0"


def build(m):
    m.flare = 0.035
    w, d, h = 1.5, 1.35, 1.85
    front = -0.49
    with m.at(0.02, 0.17):
        m.box(w, d, h, WALL)
        m.box(w + 0.06, d + 0.06, 0.1, WALL_DARK)
        with m.at(z=h - 0.16):
            m.box(w + 0.12, d + 0.12, 0.22, BAND, bevel=0.015)
        with m.at(z=h + 0.06):
            m.snow(w + 0.02, d + 0.02, 0.13, drip=0.08, seed=4)
        for x in (-0.42, 0.42):
            with m.at(x, -d / 2, 1.37):
                m.window(0.28, 0.26, TRIM, pane=GLASS, bars=(1, 1), border=0.045, sill=TRIM)
        for turn, x, y in ((90, w / 2, 0), (-90, -w / 2, 0), (180, 0, d / 2)):
            for shift in (-0.32, 0.32):
                with m.at(x, y, turn=turn):
                    for z in (0.4, 1.2):
                        with m.at(shift, 0, z):
                            m.window(0.26, 0.34, TRIM, pane=GLASS, bars=(1, 1), border=0.04)

    with m.at(0.02, front):
        # Glass front with grey posts and a swinging door.
        with m.at(0, -0.01, 0.1):
            m.window(1.2, 0.62, "#8b929e", pane=GLASS, bars=(3, 0), border=0.05)
        with m.at(-0.16, -0.05, 0.1):
            m.door(0.3, 0.58, "#6f7683", "#8b929e", pane=GLASS, glass=(0.75, 0.8))
        with m.at(y=-0.1):
            m.box(1.1, 0.24, 0.08, "#b98350", bevel=0.01)
        # Sign.
        with m.at(0, -0.1, 0.78, lean=-1):
            m.box(1.46, 0.14, 0.44, BLUE, bevel=0.015)
            with m.at(y=-0.07, z=0.27):
                m.text("SKI & SLED", 0.18, "#f4f7ff", depth=0.025, bold=0.035, width=1.26)
            with m.at(y=-0.07, z=0.1):
                m.text("SHOP", 0.12, "#8fb2ff", depth=0.025, bold=0.03, width=0.6)
            with m.at(z=0.44):
                m.snow(1.44, 0.18, 0.07, drip=0.03, seed=2)

    # Boards for sale on a post, under an arrow.
    with m.at(-0.79, -0.72, lean=-2):
        m.cyl(0.025, 1.1, "#8b929e", sides=m.q(12, 5))
        for z, color, turn in ((0.2, "#d957c0", 8), (0.4, "#ee8a2c", -8), (0.6, "#43b05c", 6)):
            with m.at(0.02, -0.04, z, turn=turn):
                m.box(0.32, 0.03, 0.11, color, bevel=0.013)
        with m.at(0, -0.03, 0.76):
            m.slab(
                [(0, 0), (0.13, 0.12), (0.07, 0.12), (0.07, 0.4), (-0.07, 0.4), (-0.07, 0.12), (-0.13, 0.12)],
                0.04,
                "#f0b52e",
                back_face=True,
            )
    # Tubes piled by the door.
    for x, y, z, color in ((0.66, -0.74, 0, "#3f67c8"), (0.64, -0.74, 0.13, "#e0559d"), (0.67, -0.75, 0.26, "#58b648")):
        with m.at(x, y, z):
            m.ring(0.15, 0.068, color)
    with m.at(0.2, -0.74, 0.2, tilt=72):
        m.ring(0.14, 0.06, "#e2502f")
