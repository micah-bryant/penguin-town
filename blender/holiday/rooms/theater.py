"""The theater at Christmas, dressed in the style of the original's Christmas Party of 2008 (it has no picture of its own): a garland with
bulbs and bows along the arch and along both balconies, bulbs along the front of the stage, wreaths on the blocks over the columns, Santa
hats on the masks, a tree and presents on the stage. The play is given before a town in the snow at night, a piece of its own that the game
shows instead of the other sets: see src/render/theater.ts."""

import itertools
import math
from random import Random

from drawn import dot
from furniture import D, W
from holiday.kit import (
    GOLD,
    GREEN,
    RED,
    WHITE,
    bauble_tree,
    fir_rope,
    hang_bulbs,
    light_string,
    light_wreath,
    present,
    room_bow,
    santa_hat,
    small_tree,
)
from lib import curve, loop
from mathutils import Vector
from rooms.theater import (
    BALCONY,
    DOOR,
    FACE,
    MASKS,
    STAGE,
    back_at,
    backdrop,
    balcony_edge,
    cloth_floor,
    edge,
    flat,
    hill,
    larger,
    opening,
    painted_fir,
)
from shapes import ellipse

FIR, NEEDLES = "#1d5a34", ("#2c7a44", "#3f9455", "#23683a")
PANE, FRAME, SNOW = "#ffd766", "#4a2c20", "#ffffff"


def house(m, w, h, roof, color, trim, seed=0):
    """The front of a house sawn out of a board, its gable toward the viewer, with lit windows, a door with a wreath and snow on its roof."""
    flat(m, [(-w / 2, 0), (w / 2, 0), (w / 2, h), (0, h + roof), (-w / 2, h)], color, deep=0.04)
    slope = math.hypot(w / 2, roof)
    for s in (-1, 1):
        x, z = s * (w / 2 + 0.035), h - 0.035 * roof / (w / 2)
        edge_ = [(x, z), (x, z + 0.05 * slope / w), (0, h + roof + 0.075), (0, h + roof + 0.005)]
        with m.at(y=-0.03):
            m.slab(edge_ if s > 0 else edge_[::-1], 0.07, SNOW)
    with m.at(w * 0.27, 0.035, h + roof * 0.35):
        m.box(0.07, 0.06, roof * 0.65 + 0.06, trim)
        with m.at(z=roof * 0.65 + 0.055):
            m.ball(0.045, SNOW, scale=(1.1, 1, 0.5), sides=10)
    rows = max(1, round((h - 0.22) / 0.17))
    for j in range(rows + 1):
        for x in (-w * 0.25, w * 0.25) if j else (w * 0.22,):
            z = 0.07 + 0.19 * j
            if z + 0.12 > h + 0.02:
                continue
            with m.at(x, -0.008, z):
                m.box(0.115, 0.016, 0.135, FRAME)
                with m.at(0, -0.009, 0.014):
                    m.box(0.088, 0.008, 0.107, PANE if (j + seed) % 3 else "#ffb84a", material="glow")
                for bw, bh in ((0.088, 0.009), (0.009, 0.107)):
                    with m.at(0, -0.014, 0.0675 - bh / 2):
                        m.box(bw, 0.004, bh, FRAME)
                with m.at(0, -0.014, -0.012):
                    m.box(0.135, 0.03, 0.02, SNOW)
    with m.at(0, -0.008, h + roof * 0.3):
        dot(m, 0.035, FRAME, corners=16)
        with m.at(y=-0.004):
            dot(m, 0.026, PANE, "glow", 16)
    with m.at(-w * 0.2, -0.01):
        m.box(0.13, 0.02, 0.21, FRAME)
        with m.at(0, -0.011):
            m.box(0.1, 0.012, 0.19, trim)
        with m.at(0, -0.022, 0.13):
            dot(m, 0.036, FIR, corners=12)
            with m.at(y=-0.002):
                dot(m, 0.018, trim, corners=8)


def clock_tower(m):
    """Taller than the houses, with a lit clock and a pointed roof in the snow."""
    flat(m, [(-0.13, 0), (0.13, 0), (0.13, 0.66), (-0.13, 0.66)], "#8d6a5c", deep=0.05)
    flat(m, [(-0.19, 0.65), (0.19, 0.65), (0, 1.0)], "#dfe9f7", [([(-0.15, 0.68), (0.07, 0.67), (0, 0.97)], SNOW)], y=-0.012, deep=0.07)
    with m.at(0, -0.012, 0.52):
        dot(m, 0.085, FRAME, corners=24)
        with m.at(y=-0.004):
            dot(m, 0.07, "#fff0b0", "glow", 24)
        for lean, long in ((35, 0.04), (-60, 0.056)):
            with m.at(0, -0.008, lean=lean):
                m.box(0.01, 0.004, long, FRAME)
    for z in (0.12, 0.3):
        with m.at(0, -0.008, z):
            m.box(0.07, 0.012, 0.11, PANE, material="glow")


def street_lamp(m):
    """Of black iron, with snow on its lantern and a bow."""
    m.cyl(0.035, 0.03, "#23252c", sides=10)
    m.cyl(0.011, 0.32, "#23252c", sides=8)
    with m.at(z=0.32):
        m.lathe([(0.02, 0), (0.042, 0.075), (0, 0.075)], "#ffe99a", sides=6, material="glow")
        with m.at(z=0.075):
            m.lathe([(0.052, 0), (0.045, 0.02), (0, 0.045)], SNOW, sides=8)
    with m.at(0, -0.014, 0.27):
        room_bow(m, 0.09)


def town(m):
    with m.piece("town", 0, D / 2, STAGE):
        backdrop(m, ("#5a66a8", "#0f1740"), 4)
        for k in range(36):
            x, z = 2.6 * math.sin(k * 2.4) * math.sqrt((k + 1) / 37), 0.75 + 0.8 * ((k * 0.618) % 1)
            if z < back_at(x) - 0.04:
                with m.at(x, 2.13, z):
                    dot(m, 0.006 + 0.007 * ((k * 0.37) % 1), "#fdf6c8", "glow", 6)
        with larger(m):
            hill(m, -2.5, 0.3, 0.42, "#6d80bb", "#8ea2d4", 11, 2.1, 0.008)
            hill(m, -0.4, 2.5, 0.36, "#7a8dc6", "#9db0dd", 12, 2.08, 0.008)
            far = (
                (-1.2, 0.4, 0.3, 0.2, "#7a5f7e"),
                (0.95, 0.42, 0.36, 0.2, "#66608f"),
                (2.15, 0.4, 0.3, 0.2, "#7a5f7e"),
            )
            for k, (x, w, h, roof, color) in enumerate(far):
                with m.at(x, 1.98, STAGE):
                    house(m, w, h, roof, color, "#54466c", k)
            with m.at(0.28, 1.96, STAGE):
                clock_tower(m)
            near = (
                (-1.72, 0.56, 0.36, 0.24, "#b0503c", "#2f6b4a"),
                (-0.72, 0.6, 0.4, 0.26, "#d2a04e", "#8c3228"),
                (1.5, 0.62, 0.42, 0.26, "#4f86a8", "#a8402e"),
            )
            for k, (x, w, h, roof, color, trim) in enumerate(near):
                with m.at(x, 1.74, STAGE):
                    house(m, w, h, roof, color, trim, k)
            for x, y, h in ((-2.2, 1.6, 0.6), (-1.24, 1.8, 0.44), (1.02, 1.8, 0.44), (2.08, 1.62, 0.62)):
                with m.at(x, y, STAGE):
                    painted_fir(m, h, "#2a7a5c", "#eef5ff")
            with m.at(0.4, 1.62, STAGE):
                bauble_tree(m, 0.62)
            for x, y in ((-1.24, 1.42), (-0.18, 1.5), (0.94, 1.46), (1.96, 1.38)):
                with m.at(x, y, STAGE):
                    street_lamp(m)
    lights = [
        (loop([(x - 0.3, y), (x, y - 0.09), (x + 0.3, y), (x, y + 0.09)], 8), "#fbe9bd")
        for x, y in ((-2.03, 1.5), (-0.7, 1.48), (1.88, 1.5), (0.5, 1.36))
    ]
    # A street of round stones in the snow, as wide as the stage.
    street = [
        *[(x, y) for x, y, _ in curve([(-3.2, 0.62, 0), (-1.6, 0.56, 0), (0, 0.66, 0), (1.6, 0.56, 0), (3.2, 0.64, 0)], 10)],
        *[(x, y) for x, y, _ in curve([(3.2, 1.2, 0), (1.5, 1.12, 0), (0, 1.22, 0), (-1.5, 1.14, 0), (-3.2, 1.22, 0)], 10)],
    ]
    luck, stones = Random(5), []
    for j in range(4):
        for k in range(12):
            x, y = -2.3 + 0.4 * (k + 0.5 * (j % 2)) + luck.uniform(-0.05, 0.05), 0.72 + 0.125 * j + luck.uniform(-0.015, 0.015)
            r = luck.uniform(0.11, 0.15)
            stones.append(
                ([(x + px, y + py) for px, py in ellipse(r, r * 0.45, 6)], luck.choice(("#8f8aa3", "#7f7a96", "#a09bb2", "#dfe7f6")))
            )
    cloth_floor(m, "townCloth", "#dfe9fa", [(street, "#6a6480"), *stones, *lights])


def before_balcony(far):
    """The corners of a balcony's edge moved out by `far`, each with the way it faces there."""
    corners = [Vector(p) for p in balcony_edge()]
    out = [Vector((b.y - a.y, a.x - b.x)).normalized() for a, b in itertools.pairwise(corners)]
    moved = []
    for p, a, b in zip(corners, (out[0], *out), (*out, out[-1]), strict=True):
        way = (a + b) / (1 + a.dot(b))
        moved.append((p + way * far, math.degrees(math.atan2(way.x, -way.y))))
    return moved


def build(m):
    town(m)
    with m.at(0, FACE):
        # Along the arch, outside its row of studs, with bulbs that hang from it, and a bow at either foot and shoulder.
        line = [(x, -0.1, z) for x, z in opening(20, 0.27)[1:-1]]
        for part in (line[:9], line[-9:]):
            fir_rope(m, part, 0.045, 0.012, FIR, NEEDLES, gap=0.019)
            hang_bulbs(m, [(x, y - 0.035, z) for x, y, z in part], 0.012, 0.15, 0.03)
        for x, y, z in (line[0], line[-1], line[4], line[-5]):
            with m.at(x, y - 0.06, z):
                room_bow(m, 0.2)
    for x, z, lean in MASKS:
        with m.at(x, FACE - 0.18, z, lean=lean), m.at(0, 0, 0.155, scale=1.1), m.at(turn=180 if x > 0 else 0):
            santa_hat(m, 0.2)
    for s in (-1, 1):
        y, z = BALCONY
        with m.at(s * W / 2, y, z, turn=-s * 90):
            rail = [(*p, 0.2) for p, _ in before_balcony(0.045)]
            fir_rope(m, rail, 0.034, 0.05, FIR, NEEDLES, gap=0.019)
            hang_bulbs(m, [(*p, 0.17) for p, _ in before_balcony(0.065)[1:-1]], 0.05, 0.13, 0.026, 2)
            p, turn = before_balcony(0.08)[4 if s > 0 else 1]  # the corner away from the columns
            with m.at(*p, 0.19, turn=turn):
                room_bow(m, 0.16)
        with m.at(s * 2.79, 0.105, 1.6):
            light_wreath(m, 0.09)
    # Bulbs along the front of the stage, under its edge.
    front = [(x, edge(x) - 0.03, STAGE - 0.06) for x in (-1.68 + 3.36 * k / 8 for k in range(9))]
    light_string(m, front, droop=0.035, spacing=0.16, bulb=0.026)
    y, wide, high = DOOR
    with m.at(-W / 2, y, turn=90):
        light_string(m, [(-wide / 2 - 0.09, -0.09, 0.45), (-wide / 2 - 0.09, -0.09, high + 0.05)], droop=0, spacing=0.12, bulb=0.026)
        light_string(m, [(wide / 2 + 0.09, -0.09, 0.45), (wide / 2 + 0.09, -0.09, high + 0.05)], droop=0, spacing=0.12, bulb=0.026)
    with m.at(-1.3, 0.56, STAGE):
        small_tree(m, 0.5)
        for x, y, turn, size, color, ribbon in (
            (0.2, -0.05, 14, 0.13, RED, GOLD),
            (-0.2, 0.0, -12, 0.12, "#2f7fe6", WHITE),
            (0.32, 0.03, -20, 0.1, GREEN, RED),
        ):
            with m.at(x, y, turn=turn):
                present(m, size, size, size * 0.8, color, ribbon)
