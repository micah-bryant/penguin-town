"""Red and white spiral tower on rocks, with a railed gallery that penguins stand on, and a gray pointed roof."""

import math

from lib import SNOW

RED = "#c8322b"
WHITE = "#f4f2ee"
GRAY = "#8c8984"
DARK = "#55535c"
BEAM = "#fff6b0"
BRASS = "#d9a63c"
TOWER = 2.35
GALLERY = 0.86
"""How far out the gallery's floor reaches, which is FLOOR over the top of the tower."""
FLOOR = 0.2
RAIL = 0.82
"""How far out the railing is."""


def radius(z):
    return 0.62 - 0.2 * (z / TOWER) ** 0.8


def spiral(m):
    """One red and one white ribbon winding up the tower."""
    sides = m.q(48, 14)
    pitch = TOWER / 2.5
    for color, start in ((WHITE, 0), (RED, pitch / 2)):
        for turn in range(-1, 3):
            rows = []
            for k in range(sides + 1):
                a = 2 * math.pi * k / sides
                low = min(TOWER, max(0, start + pitch * (turn + k / sides)))
                high = min(TOWER, max(0, low if low >= TOWER else start + pitch * (turn + k / sides) + pitch / 2))
                rows.append((a, low, high))
            if all(high - low < 1e-6 for _, low, high in rows):
                continue
            strip = [[(radius(z) * math.cos(a), radius(z) * math.sin(a), z) for a, *ends in rows for z in (ends[i],)] for i in (0, 1)]
            m.sheet(strip, color, smooth=True)


def bell(m):
    """Brass, under a little arch that stands on the gallery's edge."""
    for x in (-0.09, 0.09):
        with m.at(x):
            m.cyl(0.014, 0.3, DARK, sides=4)
    m.tube([(-0.09, 0, 0.3), (0, 0, 0.36), (0.09, 0, 0.3)], 0.014, DARK, sides=4)
    with m.at(z=0.17):
        m.lathe([(0.075, 0), (0.055, 0.05), (0.045, 0.11), (0, 0.14)], BRASS, sides=m.q(20, 8))
        with m.at(z=-0.01):
            m.ball(0.02, DARK, sides=m.q(10, 5))


def flags(m):
    """Signal flags on a line from the roof's top down to a pole out from the gallery."""
    high, low = (0.05, 0, TOWER + 1.18), (1.1, 0, TOWER + 0.3)
    m.tube([(0.82, 0, TOWER + 0.12), low], 0.016, "#8a6a48", sides=4)
    m.tube([high, low], 0.008, DARK, sides=3)
    for k, color in enumerate(("#f2c23a", "#2f7fc4", "#f4f2ee", "#3fae7a")):
        t = 0.24 + 0.18 * k
        x, z = high[0] + (low[0] - high[0]) * t, high[2] + (low[2] - high[2]) * t
        with m.at(x, 0.004, z - 0.15):
            m.slab([(-0.05, 0.02), (0.05, 0.02), (0.05, 0.1), (-0.05, 0.2)], 0.008, color, back_face=True)


def telescope(m):
    """Looks out to sea over the gallery's rail, toward -Y and up."""
    m.cyl(0.018, 0.28, DARK, sides=5)
    with m.at(0, 0, 0.3, tilt=68):
        for z, r, length in ((-0.2, 0.03, 0.14), (-0.06, 0.05, 0.13), (0.07, 0.075, 0.15)):
            with m.at(z=z):
                m.cyl(r, length, "#6b4a44", top=r * 1.12, sides=m.q(16, 7))
        with m.at(z=0.215):
            m.cyl(0.07, 0.012, "#8fd0f0", sides=m.q(16, 7))


def launch_pad(m):
    """Sticks out from the gallery toward -Y, with a striped edge and two jet packs at its back."""
    m.box(0.34, 0.36, 0.05, "#6f666e")
    for x in (-0.05, 0.05):
        with m.at(x, 0.12, 0.05):
            m.cyl(0.036, 0.12, "#8b949e", sides=6)
            with m.at(z=0.12):
                m.cyl(0.036, 0.05, "#e8c348", top=0.01, sides=6)
    with m.at(0, -0.06, 0.051):
        m.sheet([[(x, y, 0) for x in (-0.12, 0.12)] for y in (-0.09, 0.09)], "#f0d020")
        m.sheet([[(x, y, 0.002) for x in (-0.08, 0.08)] for y in (-0.055, 0.055)], "#4a4a50")


def build(m):
    with m.at(0.02, 0.12):
        # Rocks and snow around the foot.
        for i in range(m.q(11, 8)):
            a = 2 * math.pi * i / m.q(11, 8) + 0.3
            if abs(math.atan2(math.cos(a), -math.sin(a))) < 0.5:
                continue  # keeps the door clear
            size = 0.15 + 0.05 * math.sin(i * 2.7)
            with m.at(0.7 * math.cos(a), 0.7 * math.sin(a), 0, turn=i * 47):
                m.box(size * 1.7, size * 1.4, size * 1.3, "#6b6d76", bevel=0.05, top=(0.7, 0.75))
                with m.at(z=size * 1.28):
                    m.snow(size * 1.3, size * 1.1, 0.05, drip=0.04, seed=i, detail=0.5)
        m.cyl(0.67, 0.08, GRAY, sides=m.q(48, 14))
        spiral(m)

        # Door, steps and round windows.
        with m.at(0, -0.6, 0.08):
            n = m.q(16, 5)
            frame = [(0.2 * math.cos(math.pi * k / n), 0.32 + 0.2 * math.sin(math.pi * k / n)) for k in range(n + 1)]
            with m.at(y=-0.06):
                m.slab([(-0.2, 0), (0.2, 0), *frame], 0.2, "#7d7a76")
            leaf = [(x * 0.76, z * 0.94) for x, z in [(-0.2, 0), (0.2, 0), *frame]]
            with m.at(y=-0.075):
                m.slab(leaf, 0.1, "#3a3530")
            # The door stands open to the left, so that penguins can go in and up.
            with m.at(-0.2, -0.17, turn=-112), m.at(0.152):
                m.slab(leaf, 0.035, "#b98a4e", back_face=True)
                with m.at(0, 0, 0.32, tilt=90):
                    m.cyl(0.055, 0.03, "#cfe8ee", sides=m.q(20, 8), material="glow")
                with m.at(0.1, -0.025, 0.2):
                    m.ball(0.02, "#dcdcdc", sides=m.q(12, 5))
        for i, y in enumerate((-0.86, -0.76)):
            with m.at(0, y):
                m.box(0.5, 0.12, 0.04 * (i + 1), "#8a6a48")
        for angle, z in ((-18, 0.98), (20, 1.62), (120, 0.75), (165, 1.45), (-100, 1.2), (-140, 1.9)):
            with m.at(turn=angle), m.at(0, -radius(z) + 0.02, z, tilt=90):
                m.cyl(0.095, 0.05, "#7d7a76", sides=m.q(28, 8))
                m.cyl(0.065, 0.058, "#bfe6f2", sides=m.q(28, 8), material="glow")

        with m.at(turn=-45), m.at(0, -0.7, TOWER + FLOOR):
            bell(m)
        with m.at(turn=62):
            flags(m)
        with m.at(turn=-78), m.at(0, -0.87, TOWER + FLOOR - 0.04):
            with m.at(0, 0.05, -0.02):
                m.box(0.07, 0.16, 0.05, DARK)  # the bracket it stands on
            telescope(m)
        with m.at(turn=52), m.at(0, -1.0, TOWER + 0.14):
            launch_pad(m)

        # Gallery with a railing.
        sides = 8
        with m.at(z=TOWER):
            m.lathe([(0.42, -0.24), (0.76, 0.04), (GALLERY, 0.08), (GALLERY, FLOOR)], GRAY, sides=m.q(40, 14), smooth=False)
            for i in range(sides):
                a, b = (2 * math.pi * (i + k + 0.5) / sides for k in (0, 1))
                corner = (RAIL * math.cos(a), RAIL * math.sin(a))
                following = (RAIL * math.cos(b), RAIL * math.sin(b))
                with m.at(*corner, 0.2):
                    m.cyl(0.016, 0.15, RED, sides=m.q(10, 4))
                    with m.at(z=0.165):
                        m.ball(0.028, "#e8c348", sides=m.q(16, 5))
                for z in (0.265, 0.33):
                    m.tube([(*corner, z), (*following, z)], 0.01, "#a3a6ad", sides=m.q(8, 4))

            # Lamp room: glass around the light, wooden uprights, and the door out to the gallery.
            with m.at(0, -0.33, FLOOR):
                m.box(0.23, 0.12, 0.35, "#8f8458")
                with m.at(0, -0.055, 0.0):
                    m.box(0.18, 0.02, 0.32, "#3a3530")  # it stands open
            with m.at(z=0.2):
                m.lathe([(0.36, 0), (0.3, 0.42)], BEAM, sides=8, smooth=False, material="glow")
                m.lathe([(0.39, 0), (0.385, 0.06)], "#8f8458", sides=8, smooth=False)
                for i in range(8):
                    a = 2 * math.pi * (i + 0.5) / 8
                    m.tube(
                        [(0.365 * math.cos(a), 0.365 * math.sin(a), 0), (0.305 * math.cos(a), 0.305 * math.sin(a), 0.42)],
                        0.02,
                        "#8f8458",
                        sides=m.q(8, 4),
                    )

            # Roof.
            with m.at(z=0.6):
                m.lathe([(0.4, 0), (0.43, 0.04), (0.39, 0.08), (0.2, 0.34), (0.05, 0.56), (0, 0.57)], DARK, sides=m.q(40, 12), smooth=False)
                with m.at(z=0.6):
                    m.ball(0.05, "#c9c9cf", sides=m.q(20, 6))
                n = m.q(40, 12)
                angles = [2 * math.pi * (k + 0.5) / n for k in range(n)]
                rows = [(0.45, 0.0, -0.03), (0.465, 0.06, 0.0), (0.4, 0.13, 0.03), (0.27, 0.25, 0.09)]
                wave = [math.sin(3 * a) + 0.5 * math.sin(5 * a + 1) for a in angles]
                rings = [
                    [((r - u * w) * math.cos(a), (r - u * w) * math.sin(a), z + u * w) for a, w in zip(angles, wave)] for r, z, u in rows
                ]
                m.loft(rings, SNOW, smooth=True)
