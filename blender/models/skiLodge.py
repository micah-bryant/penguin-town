"""Log cabin with a steep snowy roof, a porch on carved posts and a stone chimney."""

import math

from lib import SNOW

LOG = "#c08a4b"
LOG_DARK = "#96652f"
POST = "#7d4f28"
END = "#d9ae72"
SHINGLE = "#7a4a33"
GREEN = "#5d7f33"
ROPE = "#d8b04a"
STONE = "#8d8f98"


def log_wall(m, w, h, rows):
    """Stacked logs along X, facing -Y."""
    r = h / rows / 2
    for i in range(rows):
        m.tube([(-w / 2, 0, r * (2 * i + 1)), (w / 2, 0, r * (2 * i + 1))], r * 1.06, LOG if i % 2 else "#b47e42", sides=m.q(12, 6))


def post(m, h, r=0.075):
    """Carved porch post with a rope binding and a log end sticking out on top."""
    m.cyl(r, h, POST, top=r * 0.9, sides=m.q(24, 7))
    for z in (0.0, 0.035, 0.07) if m.full else (0.035,):
        with m.at(z=h - 0.15 + z):
            m.cyl(r * 1.12, 0.03 if m.full else 0.09, ROPE, sides=m.q(24, 7))
    with m.at(0, 0.1, h + 0.03, tilt=90):
        m.cyl(0.085, 0.32, POST, sides=m.q(24, 8))
        with m.at(z=0.32):
            m.cyl(0.07, 0.012, END, sides=m.q(24, 8))
            if m.full:
                with m.at(z=0.01):
                    m.cyl(0.04, 0.01, POST, sides=24)


def build(m):
    w, d, h = 1.9, 1.9, 1.05
    gable = 1.05
    floor = 0.26
    with m.at(0, 0.3):
        front = -d / 2
        with m.at(0, -0.25, 0):
            m.box(w + 0.5, d + 0.5, floor - 0.04, "#6d4526")
        with m.at(0, -0.25, floor - 0.05):
            boards = m.q(16, 1)
            for i in range(boards):
                with m.at((w + 0.6) * ((i + 0.5) / boards - 0.5)):
                    m.box((w + 0.6) / boards - 0.01, d + 0.6, 0.05, "#a5713f" if i % 2 else "#966437")
        with m.at(z=floor):
            m.box(w - 0.06, d - 0.06, h, LOG_DARK)
            rows = m.q(8, 5)
            for turn, x, y, long in ((0, 0, front, w), (180, 0, -front, w), (90, w / 2, 0, d), (-90, -w / 2, 0, d)):
                with m.at(x, y, turn=turn):
                    log_wall(m, long + 0.14, h, rows)

            # Gable ends in vertical boards.
            for y, turn in ((front + 0.04, 0), (-front - 0.04, 180)):
                with m.at(0, y, h, turn=turn):
                    m.slab([(-w / 2, 0), (w / 2, 0), (0, gable)], 0.06, LOG)
                    for i in range(m.q(9, 5)):
                        x = -w / 2 + w * (i + 1) / (m.q(9, 5) + 1)
                        with m.at(x, -0.01):
                            m.box(0.014, 0.03, gable * (1 - abs(x) / (w / 2)), LOG_DARK)
                    with m.at(0, -0.03, 0.4, tilt=90):
                        m.cyl(0.25, 0.05, "#8a7a4a", sides=m.q(40, 12))
                        m.cyl(0.2, 0.06, "#bfe3e6", sides=m.q(40, 12), material="glow")
                    # A pine tree cut out of the glass.
                    with m.at(0, -0.096, 0.25):
                        m.slab(
                            [
                                (-0.02, 0),
                                (0.02, 0),
                                (0.02, 0.05),
                                (0.12, 0.05),
                                (0.05, 0.14),
                                (0.09, 0.14),
                                (0, 0.31),
                                (-0.09, 0.14),
                                (-0.05, 0.14),
                                (-0.12, 0.05),
                                (-0.02, 0.05),
                            ],
                            0.012,
                            "#5d7f86",
                        )

            # Roof: two slopes of wood with deep snow on top.
            slope = math.hypot(w / 2 + 0.22, gable * (w / 2 + 0.22) / (w / 2))
            angle = math.degrees(math.atan2(gable, w / 2))
            for side in (-1, 1):
                with m.at(0, 0, h + gable + 0.02, lean=side * angle), m.at(side * slope / 2, 0, 0):
                    m.box(slope + 0.02, d + 0.4, 0.09, SHINGLE)
                    with m.at(side * -0.03, 0.02, 0.08):
                        m.snow(slope - 0.1, d + 0.34, 0.2, drip=0.03, seed=side + 3, detail=1.2)
            with m.at(0, 0.02, h + gable + 0.1):
                m.ball(0.2, SNOW, scale=(1.15, (d + 0.32) / 0.4, 0.8), sides=m.q(32, 10))
            # Carved beams along the front edge.
            for side in (-1, 1):
                with m.at(0, front - 0.21, h + gable + 0.05, lean=side * angle), m.at(side * slope / 2):
                    m.box(slope, 0.06, 0.12, POST)
            with m.at(0, front - 0.17, h + gable + 0.0, tilt=90):
                m.cyl(0.13, 0.1, POST, sides=m.q(28, 10))
                with m.at(z=0.1):
                    m.cyl(0.1, 0.012, END, sides=m.q(28, 10))

            # Door and front windows.
            with m.at(0, front - 0.05):
                m.door(0.36, 0.72, POST, GREEN, pane="#bfe3e6", glass=(0.62, 0.22), handle=ROPE)
                with m.at(y=-0.05, z=0.1):
                    m.box(0.2, 0.03, 0.26, "#4c6a29")
                for x in (-0.6, 0.6):
                    with m.at(x, 0, 0.34):
                        m.window(0.36, 0.36, POST, sill=POST)
            for turn, x, y in ((90, w / 2 + 0.05, 0), (-90, -w / 2 - 0.05, 0), (180, 0, d / 2 + 0.05)):
                for shift in (-0.45, 0.45):
                    with m.at(x, y, 0.34, turn=turn), m.at(shift):
                        m.window(0.36, 0.36, POST, sill=POST)

        # Porch roof with snow piled at both ends.
        with m.at(0, front - 0.02, floor + 1.06, tilt=24), m.at(y=-0.24):
            m.box(w + 0.3, 0.56, 0.06, SHINGLE)
            for i in range(m.q(9, 5)):
                with m.at((w + 0.2) * ((i + 0.5) / m.q(9, 5) - 0.5), -0.01, 0.055):
                    m.box((w + 0.2) / m.q(9, 5) - 0.02, 0.54, 0.02, "#8d573c")
        for side in (-1, 1):
            with m.at(side * 0.95, front - 0.28, floor + 0.98):
                m.snow(0.6, 0.62, 0.12, drip=0.08, seed=side * 2 + 9)
            with m.at(side * 1.02, front - 0.46, floor):
                post(m, 0.78)
        m.tube([(-1.15, front - 0.46, floor + 0.84), (1.15, front - 0.46, floor + 0.84)], 0.05, POST)

        # Steps with log rails.
        for i in range(3):
            with m.at(0, front - 0.6 + i * 0.04 - (2 - i) * 0.0, 0), m.at(y=-0.13 * (2 - i) * 0.5):
                m.box(0.62, 0.14, floor * (i + 1) / 3 - 0.01, "#b07a45" if i % 2 else "#9c6938")
        for side in (-1, 1):
            m.tube([(side * 0.36, front - 0.72, 0.16), (side * 0.36, front - 0.46, floor + 0.26)], 0.035, LOG)
            for y, z, low in ((-0.7, 0.18, 0), (-0.48, floor + 0.24, floor)):
                m.tube([(side * 0.36, front + y, low), (side * 0.36, front + y, z)], 0.03, POST)
            m.tube([(side * 0.4, front - 0.5, floor + 0.26), (side * 1.0, front - 0.5, floor + 0.26)], 0.025, LOG)

        # Chimney.
        with m.at(0.55, 0.45, floor + h + 0.2):
            m.box(0.34, 0.34, 1.0, STONE)
            for i in range(m.q(12, 5)):
                side, level = i % 4, i * 0.083 if m.full else i * 0.2
                with m.at(turn=side * 90), m.at(0.05 * (-1) ** i, -0.17, level):
                    m.box(0.16, 0.03, 0.09, "#a6a8b0" if i % 2 else "#757781", bevel=0.01)
            with m.at(z=1.0):
                m.box(0.42, 0.42, 0.07, "#6c6e77", bevel=0.01)
            with m.at(z=1.07):
                m.snow(0.4, 0.4, 0.08, drip=0.05, seed=6, detail=0.6)
