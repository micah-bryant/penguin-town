"""The rink outdoors: boards, goals and red lines, benches at both sides and a snack stand."""

import math

import decor as d
import furniture as f
from furniture import D

SCALE = 1.7
"""Penguins were drawn a little smaller at the rink."""

RED, NET, LINE, CAP = "#b01818", "#2a2a2a", "#d35a45", "#dcebfa"
RX, RY = 2.15, 1.3
MIDDLE = -0.45


def outline(grow, count=40):
    """The rink's edge, counter-clockwise from the middle of the back: a rectangle with very round corners."""
    points = []
    for k in range(count):
        a = math.pi / 2 + 2 * math.pi * k / count
        x = math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)) * (RX + grow)
        y = math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a)) * (RY + grow)
        points.append((x, y))
    return points


def bleachers(m):
    """Three steps of seats facing -Y."""
    for i in range(3):
        with m.at(0, i * 0.26):
            m.box(1.9, 0.26, 0.14 + i * 0.16, f.WOOD)
            with m.at(z=0.14 + i * 0.16):
                m.box(1.94, 0.27, 0.025, f.WOOD_LIGHT)
        for x in (-0.6, 0.0, 0.6):
            if (i + round(x * 5)) % 2 == 0:
                m.spot("watch", x, i * 0.26, 0.165 + i * 0.16)


def build(m):
    f.floor(m, ("#7a563a", "#6a4930"), tile=0.4, planks=True)
    m.aisle((0.35, 3, -0.4), (0.35, 2.9, -0.4), (0.35, 1.95), (-2.3, 1.3), (2.3, 1.15), (0, 1.15))
    m.spot("start", 0, 1.0, 0.016)

    # Snowy banks behind, with trees.
    for i in range(9):
        with m.at(-3.1 + i * 0.78, D / 2 + 0.25, -0.1):
            m.ball(0.55, "#f2f8ff", scale=(1.2, 0.9, 0.75 + 0.2 * (i % 3)), sides=12)
        if i % 2 == 0:
            with m.at(-2.95 + i * 0.75, D / 2 + 0.7):
                f.tree(m, 1.2 + 0.2 * (i % 4))

    # Ice, lines and boards.
    with m.at(0, MIDDLE):
        m.loft([[(x, y, z) for x, y in outline(0)] for z in (0, 0.012)], "#f1f9ff")
        for x in (-1.45, -0.62, 0.62, 1.45):
            with m.at(x, 0, 0.012):
                m.box(0.045, 2.5 if abs(x) < 1 else 2.35, 0.003, LINE)
        for x, y in ((0, 0), (-1.0, 0.65), (1.0, 0.65), (-1.0, -0.65), (1.0, -0.65)):
            with m.at(x, y, 0.0125):
                r = 0.42 if x == 0 else 0.32
                for radius, height, color in ((r, 0.004, LINE), (r - 0.04, 0.006, "#f1f9ff"), (0.05, 0.008, LINE)):
                    m.cyl(radius, height, color, sides=28)
        inside, outside = outline(0), outline(0.07)
        count = len(inside)
        for k in range(count):
            j = (k + 1) % count
            (ax, ay), (bx, by), (cx, cy), (dx, dy) = inside[k], inside[j], outside[j], outside[k]
            if abs(ax + bx) < 0.75 and ay + by > 0:
                continue  # the gate
            wall, low = ((dx, dy), (cx, cy), (bx, by), (ax, ay)), 0.24
            m.loft([[(x, y, z) for x, y in wall] for z in (0, low)], ("#a9bcd8", "#9db2d0")[k % 2])
            m.loft([[(x, y, z) for x, y in wall] for z in (low, low + 0.04)], CAP)
        for s in (-1, 1):
            with m.at(s * 1.68, 0, turn=-s * 90, scale=1.35):
                m.tube([(-0.28, 0, 0), (-0.28, 0, 0.32), (0.28, 0, 0.32), (0.28, 0, 0)], 0.034, RED, sides=6)
                m.tube([(-0.28, 0, 0.0), (-0.2, 0.22, 0.02), (0.2, 0.22, 0.02), (0.28, 0, 0.0)], 0.024, RED, sides=5)
                for k in range(9):  # the net: from the bar down to the back, and around the sides
                    x = -0.28 + k * 0.07
                    m.tube([(x, 0, 0.32), (max(-0.2, min(0.2, x)), 0.22, 0.02)], 0.007, NET, sides=3)
                for t in (0.25, 0.5, 0.75):
                    y, z, half = 0.22 * t, 0.32 - 0.3 * t, 0.28 - 0.08 * t
                    m.tube([(-0.28, 0, z), (-half, y, z), (half, y, z), (0.28, 0, z)], 0.007, NET, sides=3)
        for x, y in ((-1.2, 0.35), (-0.45, 0.75), (0.5, 0.45), (1.25, 0.1), (0.8, -0.75), (-0.2, -0.45), (-1.1, -0.75), (0.15, 0.1)):
            m.spot("skate", x, y, 0.016, turn=x * 90)

    for s in (-1, 1):
        with m.at(s * 2.5, MIDDLE + 0.15, turn=-s * 90):
            bleachers(m)

    # The snack stand.
    for s in (-1, 1):
        with m.at(s * 0.45, MIDDLE + RY + 0.03):
            m.box(0.07, 0.07, 0.36, "#ffffff")
    with m.at(1.5, 2.05):
        m.box(1.5, 0.4, 0.36, "#8a5fa8")
        with m.at(z=0.36):
            m.box(1.6, 0.5, 0.04, f.WOOD_LIGHT)
        with m.at(0, 0.42, 0):
            m.box(1.5, 0.05, 1.25, f.WOOD)
        for s in (-1, 1):
            with m.at(s * 0.7, 0.05):
                m.box(0.07, 0.3, 1.17, f.WOOD)
        with m.at(0, 0.0, 1.27):
            m.awning(1.6, 0.42, 0.2, ("#c39ad0", "#f0e79a"), 8)
        with m.at(0, 0.1, 1.45):
            f.sign(m, "SNACKS", 1.2, 0.28, "#f7f3e4", "#6a3f8a")
        with m.at(-0.4, 0, 0.4):
            m.box(0.22, 0.2, 0.2, f.GOLD)
        for i in range(3):
            with m.at(0.1 + i * 0.16, 0, 0.4):
                f.cup(m, "#d9423a", r=0.045)
    d.staff(m, 1.5, 2.32)
    m.spot("order", 1.25, 1.62, turn=180)
    m.spot("order", 1.75, 1.62, turn=180)
    with m.at(-1.55, 2.05, 0.75):
        for s in (-1, 1):
            with m.at(s * 0.5, 0, -0.75):
                m.cyl(0.04, 0.75, f.WOOD, sides=6)
        f.sign(m, "SKATING", 1.3, 0.36, "#e8a83a", "#5a3010", border=f.WOOD)

    # Behind: a score board, flags and lamps on posts.
    with m.at(0.1, 2.55):
        for s in (-1, 1):
            with m.at(s * 0.5):
                m.box(0.07, 0.07, 1.35, f.WOOD_DARK)
        with m.at(0, -0.05, 1.3):
            f.sign(m, "3 : 2", 1.25, 0.5, "#22262e", "#ff5a3c", border=f.METAL, size=0.28, glow=True)
    d.bunting(m, (-3.3, 2.05, 1.35), (-0.55, 2.4, 1.6), (RED, "#f4f9ff", "#3f78c4"))
    for x, y in ((-3.3, 2.05), (3.3, 2.0), (-3.3, -1.95), (3.3, -1.95)):
        with m.at(x * 0.95, y):
            f.lamp_ball(m, 1.15, post=f.METAL_DARK, r=0.11)
    # A cart that sells fish rolls below an umbrella, and barrels by the stand.
    with m.at(-2.75, 1.75):
        m.box(0.5, 0.34, 0.32, "#f4f4f4")
        with m.at(0, -0.175, 0.08):
            m.ball(0.1, "#e8a32e", scale=(1.3, 0.1, 0.6), sides=10)
            with m.at(0, 0, 0):
                m.box(0.5, 0.01, 0.03, RED)
        for x in (-0.17, 0.17):
            with m.at(x, -0.19, 0.06, tilt=90), m.at(z=-0.02):
                m.cyl(0.07, 0.03, f.METAL_DARK, sides=10)
        d.umbrella(m, (RED, "#f4f4f4"), h=1.1, r=0.42)
    with m.at(2.6, 2.0):
        d.barrel(m)
    with m.at(0.62, 2.05, turn=12):
        d.boxes(m, size=0.22)
    with m.at(1.75, 2.0, 0.4):
        d.bottles(m, 4, ("#e0564a", "#f5d83a", "#5aa845"), h=0.18)
    # Sticks against the boards, spare skates, pucks, cups left on the benches.
    with m.at(-0.95, MIDDLE + RY + 0.22):
        for s in (-1, 1):
            with m.at(s * 0.4):
                m.box(0.04, 0.04, 0.42, f.WOOD_DARK)
        with m.at(z=0.38):
            m.box(0.84, 0.05, 0.04, f.WOOD_DARK)
        for i in range(4):
            with m.at(-0.3 + i * 0.18, -0.12, tilt=-16):
                m.box(0.03, 0.025, 0.66, f.WOOD_LIGHT)
                with m.at(0.07):
                    m.box(0.17, 0.035, 0.07, "#22262e")
    for x, y in ((0.35, -0.75), (-0.9, 0.1), (1.0, -1.2)):
        with m.at(x, MIDDLE + y * 0.6, 0.014):
            m.cyl(0.05, 0.025, "#22262e", sides=12)
    for s, x, i in ((-1, 0.2, 1), (1, -0.3, 1), (1, 0.75, 2), (-1, -0.75, 0)):
        with m.at(s * 2.5, MIDDLE + 0.15, turn=-s * 90), m.at(x, i * 0.26, 0.165 + i * 0.16):
            f.cup(m, "#f4f4f4", r=0.045)
    for x in (-1.9, -1.7):
        with m.at(x, 1.25, turn=20):
            m.box(0.08, 0.18, 0.1, "#f4f4f4")
            m.box(0.02, 0.22, 0.02, f.METAL)
    # Snow drifts and little trees at the front corners, and colored panels on the boards.
    for x, y, h in ((-3.05, -1.85, 0.55), (-2.7, -2.1, 0.42), (3.05, -1.85, 0.55), (2.7, -2.1, 0.42)):
        with m.at(x, y):
            m.ball(0.3, "#f2f8ff", scale=(1.3, 0.8, 0.35), sides=10)
            f.tree(m, h)
    for i, color in enumerate(("#3f78c4", "#f5d83a", "#3f9a5a", "#8a5ac0")):
        with m.at(-0.84 + i * 0.56, MIDDLE - RY - 0.082, 0.06):
            m.box(0.46, 0.02, 0.13, color)
    for x in (-1.0, -0.35):
        with m.at(x - 0.45, 1.85 if x < -0.5 else 1.35):
            d.chat(m)
