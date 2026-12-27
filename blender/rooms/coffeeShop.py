"""Two levels: a deck of dark planks with the coffee bar, a sitting corner under a painted window and the way out to the snow, and below it
a smoothie stand, red seats on a green rug and the stairs up to the Book Room."""

import itertools
import math
from random import Random

import beach as b
import cafe as c
import decor as d
import furniture as f
import plants
import study as st
from drawn import beam, grain, turns
from furniture import SEAT, D, H, W
from lib import curve
from mathutils import Vector
from rough import mixed, patchy, stone
from shapes import bent, ellipse, lying, patch, plaster, swept
from stagecraft import grid, lit

ORANGE, ORANGE_DARK, GLOW = "#cf8f6e", "#bd6f4b", "#efc4a2"
ROSE, ROSE_DARK, ROSE_LIGHT = "#a87469", "#8d5b53", "#c18d7e"
BEAM, BEAM_LIGHT = "#7c3e3f", "#9a5450"
SKIRTING = "#c07256"
FRAME = "#7f573d"
SAND, SAND_DARK, SAND_LIGHT = "#e5c59f", "#d3a67c", "#f3dcb8"
PLANKS = ("#94654a", "#835539", "#a37355", "#79492f")
MOSS, MOSS_DARK, MOSS_LIGHT = "#8d9a46", "#74813a", "#9cab58"
STRAW = ("#9a7a34", "#d8bc6c")

BACK = D / 2
DECK, STEP = 0.15, 0.17
"""How high the deck is, and how deep the step before it."""
DOOR = -0.15
"""The middle of the door. CAFE_DOOR in src/render/roomParts.ts, which draws its leaf, is there too."""
DOORWAY, WINDOW = (DOOR - 0.31, DOOR + 0.31, 0, DECK + 1.16), (-2.36, -0.86, 0.68, 1.6)
"""Openings in the back wall: from one X to another, and from one height to another."""
WELL, WELL_FRONT = 1.98, 0.55
"""Where the walls around the stairs stand: the one on the left, and the one in front."""
STAIRS = (2.27, 2.95, 1.13)
"""The opening to them: from one X to another, and how high."""
CORNER = 1.42, 1.64
"""Where the slanted wall between the back wall and the stairs begins, as an X, and ends, as a Y."""
STORE = (-1.52, -1.04, 0, 1.12)
"""The opening in the right wall."""
BEHIND = 0.17
"""How high those who work behind the counters stand, so that they reach what is on them."""
BARISTA, MIXER = (1.395, 1.3), (-2.98, -1.15)
BLENDER = 0.2, 0.31
"""How far to the left of the mixer the blender stands and how far ahead: see BLENDER in src/render/held.ts."""


def edge(x):
    """Where the deck ends toward the front."""
    return 0.15 + 0.13 * ((x + 0.1) / 3) ** 2


# --- the room itself ---


def back_paint(x, z):
    """Orange plaster, worn in patches, and lighter where the lamps shine on it."""
    color = mixed(ORANGE, ORANGE_DARK, 0.95 * patchy(x, z, 0.55, 2) - 0.1 + 0.25 * max(0, z - 1.4))
    return lit(color, x, z, ((0.72, 1.0, GLOW, 0.45), (-2.6, 1.2, GLOW, 0.3), (-0.6, 1.2, GLOW, 0.24)))


def well_paint(x, z):
    """The wall before the stairs, around its bulb."""
    color = mixed(ORANGE, ORANGE_DARK, 0.9 * patchy(x, z, 0.5, 5) - 0.1)
    return lit(color, x, z, ((2.6, 1.6, "#f8d8b4", 0.5),))


def side_paint(x, z):
    color = mixed(ROSE, ROSE_DARK, 1.1 * patchy(x, z, 0.7, 7) - 0.2)
    return lit(color, abs(x), z, ((0.35, 1.25, ROSE_LIGHT, 0.6), (1.6, 1.3, ROSE_LIGHT, 0.4)))


def loose_bricks(m, places, color="#d58e80"):
    """Single bricks that show through the plaster of a wall that faces -Y."""
    for i, (x, z) in enumerate(places):
        with m.at(x, -0.0075, z, lean=2.2 * math.sin(i * 3.1)):  # its dark edge is well before the plaster
            wide, high = 0.085 + 0.012 * math.sin(i * 5), 0.04
            outline = [
                (-wide, -high + 0.008),
                (wide - 0.01, -high),
                (wide, high - 0.01),
                (wide - 0.02, high),
                (-wide + 0.006, high - 0.004),
            ]
            m.slab([(px * 1.1, pz * 1.2) for px, pz in outline], 0.003, mixed(ROSE_DARK, "#40201c", 0.35))
            stone(m, outline, 0.026, mixed(color, ("#ffffff", "#7a3a30")[i % 2], 0.12), ((1, 0), (1, 0.6), (0.92, 1)))


def walls(m):
    f.walls(m, ORANGE, BEAM, side=ROSE, skirting=0.004, openings=(DOORWAY, WINDOW), right_gap=STORE)
    with m.at(0, BACK):
        m.wall_at = m.here().y - 0.004 * 1.55
        plaster(m, -W / 2, CORNER[0], 0, H, back_paint, (DOORWAY, WINDOW), 0.17)
        loose_bricks(m, ((-2.75, 1.55), (-2.62, 0.86), (-0.62, 1.52), (0.42, 1.55), (0.36, 0.62)), "#e0a087")
        for x1, x2 in ((-W / 2, DOORWAY[0] - 0.1), (DOORWAY[1] + 0.1, CORNER[0])):
            with m.at((x1 + x2) / 2):
                st.moulding(m, x2 - x1, DECK, 0.09, SKIRTING, 0.035)
    for s in (-1, 1):
        with m.at(s * W / 2, 0, turn=-90 * s):
            ends = (-BACK, BACK) if s < 0 else (-WELL_FRONT, BACK)
            hole = (-STORE[1], -STORE[0], STORE[2], STORE[3])
            plaster(m, *ends, 0, H, side_paint, (hole,) if s > 0 else (), 0.17)
            parts = [ends] if s < 0 else [(ends[0], hole[0] - 0.05), (hole[1] + 0.05, ends[1])]
            for x1, x2 in parts:
                with m.at((x1 + x2) / 2):
                    st.moulding(m, x2 - x1, 0, 0.13, SKIRTING, 0.03)
                    st.moulding(m, x2 - x1, 0.12, 0.02, mixed(SKIRTING, "#ffffff", 0.2), 0.036)
    with m.at(-W / 2, 0, turn=90):
        loose_bricks(m, ((-1.95, 1.62), (-1.8, 1.05), (0.1, 1.72), (0.38, 0.92), (0.52, 1.5), (1.32, 1.76), (1.95, 0.75), (-0.1, 0.72)))
    with m.at(W / 2, 0, turn=-90):
        loose_bricks(m, ((-0.42, 1.0), (-0.25, 0.8), (-0.05, 1.5), (0.8, 1.32), (1.75, 1.5), (1.9, 0.8), (0.62, 0.62)))
    f.edging(m, BEAM_LIGHT, BEAM, "#a8605a")
    # A band of dark red under the ceiling, and short beams that carried it.
    with m.at((CORNER[0] - W / 2) / 2, BACK):
        st.moulding(m, CORNER[0] + W / 2, 1.7, 0.2, BEAM, 0.05)
        st.moulding(m, CORNER[0] + W / 2, 1.69, 0.03, BEAM_LIGHT, 0.06)
    for k, x in enumerate((-2.0, -1.2, 0.72)):
        with m.at(x, BACK - 0.23, H - 0.08):
            beam(m, 0.1, 0.64, 0.12, "#6e4030", k, 0.014, 3, 1, sides=("top", "left", "right"))
            with m.at(0, -0.325, 0.06, tilt=90):
                m.box(0.076, 0.09, 0.01, "#9a6a4a", bevel=0.004)


def window(m):
    """A cup and a saucer painted thickly on the glass, before a pale sky over hedges."""
    x1, x2, low, high = WINDOW
    w, h = x2 - x1, high - low
    with m.at((x1 + x2) / 2, BACK, low):
        rows = [[(x, 0.1, z) for x in (-w / 2 - 0.04, w / 2 + 0.04)] for z in (-0.04, h * 0.3, h * 0.7, h + 0.04)]
        m.sheet(rows, lambda p: mixed("#c3d3e2", "#8fa6be", p.z / h), blend=True, material="glow")
        for color, y, size, up in (("#a3b4c6", 0.092, 0.17, 0.0), ("#8497ac", 0.084, 0.13, -0.02)):  # hedges
            for k in range(8):
                r = size * (0.75 + 0.35 * math.sin(k * 2.3 + size * 40))
                with m.at((k + 0.5) * w / 8 - w / 2, y, up):
                    m.slab(
                        [(r * 0.9 * math.cos(a), r * math.sin(a)) for a in (math.pi * i / 8 for i in range(9))],
                        0.004,
                        color,
                        material="glow",
                    )
        for x, wide in ((-0.42, 0.1), (-0.26, 0.035)):
            with m.at(y=0.078):
                m.slab([(x, 0.02), (x + wide, 0.02), (x + wide + 0.32, h), (x + 0.32, h)], 0.002, "#d5e1ec", material="glow")
        # The frame, sunk in two steps.
        for grow, wide, y, deep, color in ((0.0, 0.08, 0.02, 0.08, "#6e5a50"), (0.07, 0.09, -0.03, 0.06, "#94796a")):
            for s in (-1, 1):
                with m.at(s * (w / 2 + grow - wide / 2 + 0.02), y, -grow):
                    m.box(wide, deep, h + 2 * grow, color, bevel=0.008)
                with m.at(0, y, (h + grow - wide + 0.02) if s > 0 else -grow - 0.02):
                    m.box(w + 2 * grow + 0.04, deep, wide, color, bevel=0.008)
        with m.at(0, -0.045, -0.11):  # not so deep that it goes through the sofa
            beam(m, w + 0.32, 0.11, 0.05, "#94796a", 2, 0.012, 3)
        with m.at(0.02, -0.005, 0.1, scale=1.22):  # flat enough that nothing of it is behind the sky
            cup, light, dark = "#6f7288", "#9a9db2", "#565970"

            def shade(p):
                return mixed(dark, light, 0.35 + 1.5 * p.z - 0.55 * p.x)

            m.lathe(
                [(0.19, 0), (0.4, 0.025), (0.43, 0.05), (0.39, 0.055), (0.18, 0.035), (0, 0.035)], shade, sides=26, squash=0.15, blend=True
            )
            with m.at(z=0.04):
                m.lathe(
                    [(0.14, 0), (0.16, 0.02), (0.25, 0.1), (0.3, 0.22), (0.31, 0.34), (0.295, 0.345), (0.28, 0.3), (0, 0.3)],
                    shade,
                    sides=28,
                    squash=0.2,
                    blend=True,
                )
                with m.at(z=0.302):
                    m.lathe([(0.28, 0), (0, 0.004)], "#4a3a3c", sides=28, squash=0.19)
                m.tube(curve([(0.28, 0, 0.29), (0.4, 0, 0.3), (0.43, 0, 0.2), (0.36, 0, 0.12), (0.25, 0, 0.09)], 13), 0.026, cup, sides=10)
            for x, s in ((-0.52, 1), (0.6, -1)):  # small strokes, as if it wobbled
                for k in range(3):
                    z = 0.12 + 0.045 * k + (0.2 if x > 0 else 0)
                    m.tube([(x, 0, z), (x + 0.03, 0, z + 0.022 * s), (x + 0.065, 0, z + 0.024 * s)], 0.006, dark, sides=5)


def doorway(m):
    """The frame, the lit sign over it, and what is outside. The game draws the leaf."""
    x1, x2, _, high = DOORWAY
    w = x2 - x1
    with m.at(DOOR, BACK):
        for s in (-1, 1):
            with m.at(s * (w / 2 + 0.045), -0.025, DECK):
                beam(m, 0.11, 0.1, high - DECK, FRAME, s + 2, 0.014, 3, sides=("front",))
            with m.at(s * (w / 2 - 0.012), 0.07, DECK):
                m.box(0.03, 0.12, high - DECK, mixed(FRAME, "#1c0c08", 0.35))
        with m.at(0, -0.03, high - 0.01):
            beam(m, w + 0.24, 0.12, 0.13, FRAME, 7, 0.016, 3)
        with m.at(0, -0.02, DECK - 0.01):
            m.box(w, 0.2, 0.022, "#8a7a70", bevel=0.005)
        with m.at(0, -0.03, high + 0.22):  # the sign
            m.box(0.46, 0.06, 0.17, "#26322a", bevel=0.012)
            for s in (-1, 1):
                with m.at(s * 0.2, -0.01, 0.02):
                    m.box(0.035, 0.07, 0.13, "#3c4a40", bevel=0.008)
            with m.at(0, -0.032, 0.025):
                m.box(0.34, 0.008, 0.12, "#2fae3c", material="glow")
            with m.at(0, -0.038, 0.085):
                m.slab([(-0.12, 0), (-0.055, -0.042), (-0.055, 0.042)], 0.003, "#f0fff0", material="glow")
                m.slab([(-0.056, -0.014), (0.02, -0.014), (0.02, 0.014), (-0.056, 0.014)], 0.003, "#f0fff0", material="glow")
                for px, pz, wide, tall in ((0.05, 0, 0.012, 0.08), (0.12, 0, 0.012, 0.08), (0.085, 0.036, 0.08, 0.012)):
                    m.slab(
                        [(px + sx * wide / 2, pz + sz * tall / 2) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                        0.003,
                        "#f0fff0",
                        material="glow",
                    )
            m.lamp(0, -0.12, 0.05, "#a8f0a0", 0.35, 0.5)
        # Snow, firs far off and the sky, in the color of SKY in src/render/scene.ts, so that it doesn't show over the wall from above.
        with m.at(0, 1.05, DECK - 0.1):
            m.box(w + 2.1, 0.04, high - 0.05, "#bfe6f8", material="glow")
        with m.at(0, 0.55, DECK - 0.1):
            m.box(w + 2.1, 1.0, 0.098, "#f6faff")
        for x, far, tall in ((-0.45, 0.95, 0.5), (-0.1, 0.99, 0.36), (0.32, 0.93, 0.6)):
            for k in range(3):
                with m.at(x, far - 0.014 * k, DECK + tall * 0.24 * k):
                    half = tall * (0.32 - 0.08 * k)
                    m.slab([(-half, 0), (half, 0), (0, tall * 0.5)], 0.01, ("#7fb0b8", "#8fbcc4", "#a4ccd2")[k], material="glow")
        m.aisle((-0.62, 0.5, DECK), (0, 0.4, DECK), (0, -0.45, DECK))
        with m.at(0, -0.24, DECK + 0.001):
            m.box(0.66, 0.34, 0.012, "#4c4866", bevel=0.004)
            for k in range(11):
                with m.at(-0.29 + k * 0.058, 0, 0.012):
                    m.box(0.03, 0.29, 0.004, "#6a668a")


def stairwell(m):
    """A narrow room of its own, with the stairs up to the Book Room."""
    left, right, high = STAIRS
    with m.at(0, WELL_FRONT):
        f.pierced(m, WELL, W / 2, H, ORANGE, ((left, right, 0, high),))
        plaster(m, WELL, W / 2, 0, H, well_paint, ((left, right, 0, high),), 0.17)
        with m.at((WELL + left) / 2 - 0.03):
            st.moulding(m, left - WELL - 0.06, 0, 0.13, SKIRTING, 0.03)
    with m.at(WELL, 0, turn=-90):
        f.pierced(m, -BACK, -WELL_FRONT, H, ORANGE, ())
        plaster(m, -CORNER[1], -WELL_FRONT, 0, H, lambda x, z: back_paint(0.5 - x, z), step=0.17)
    slope = [(CORNER[0], BACK), (WELL, CORNER[1]), (WELL, BACK)]
    m.loft([[(x, y, z) for x, y in slope] for z in (0, H)], BEAM)
    half = math.dist(slope[0], slope[1]) / 2
    with m.at((CORNER[0] + WELL) / 2, (BACK + CORNER[1]) / 2, turn=-45):
        plaster(m, -half, half, 0, H, lambda x, z: back_paint(1.2 + x, z), step=0.17)
        st.moulding(m, 2 * half, 1.7, 0.2, BEAM, 0.05)
        st.moulding(m, 2 * half, 1.69, 0.03, BEAM_LIGHT, 0.06)
    cap = [(WELL + 0.06, BACK), (WELL + 0.06, WELL_FRONT + 0.06), (W / 2 + 0.06, WELL_FRONT + 0.06)]
    ring = [[math.copysign(abs(part) ** 0.5, part) for part in (math.cos(a), math.sin(a))] for a in turns(16)]
    swept(m, cap, [(0.095 * x, H + 0.035 + 0.045 * z) for x, z in ring], lambda face: BEAM_LIGHT if face.normal.z > 0.2 else BEAM)
    inner = (WELL + 0.12, WELL_FRONT + 0.12)
    # Dark red walls inside, with orange below along the stairs.
    count, run, rise = 11, (BACK - inner[1]) / 11, 0.118
    with m.at(W / 2, 0, turn=-90):
        x1, x2, y = -BACK, -inner[1], -0.01
        m.sheet([[(x1, y, 0), (x2, y, 0)], [(x1, y, H), (x2, y, H)]], "#74322f")
        top = [(x1, count * rise + 0.55), (x2, 0.55)]
        patch(m, [(x1, 0), (x2, 0), top[1], top[0]], "#b4502c", y, 0.008)
        m.tube([(x1, y - 0.012, top[0][1]), (x2, y - 0.012, top[1][1])], 0.018, "#7a3024", sides=8)
        rail = [(x1, -0.1, count * rise + 0.33), (x2 - 0.02, -0.1, 0.35), (x2 + 0.03, -0.1, 0.3), (x2 + 0.02, -0.1, 0.26)]
        m.tube(bent(rail, 0.05, 4), 0.022, "#8f8496", sides=10)
        for k in range(3):
            t = 0.12 + 0.36 * k
            x, z = x2 + (x1 - x2) * t, 0.33 + count * rise * t
            m.tube([(x, y, z - 0.05), (x, -0.07, z - 0.05), (x, -0.1, z - 0.015)], 0.01, "#6a6074", sides=6)
            with m.at(x, y - 0.006, z - 0.05, tilt=90):
                m.cyl(0.028, 0.008, "#6a6074", sides=12)
    with m.at(0, BACK - 0.01):
        m.sheet([[(inner[0], 0, z), (W / 2, 0, z)] for z in (0, H)], "#5f2829")
    with m.at(inner[0] + 0.004, 0, turn=90):
        m.sheet([[(inner[1], 0, z), (BACK, 0, z)] for z in (0, H)], "#74322f")
    wide = W / 2 - inner[0]
    for k in range(count):
        with m.at(inner[0] + wide / 2, inner[1] + run * (k + 0.5) - 0.05 * (k == 0)):
            m.box(wide, run + 0.1 * (k == 0), rise * (k + 1) - 0.022, "#94552c")
            with m.at(0, -0.014, rise * (k + 1) - 0.024):
                beam(m, wide, run + 0.03 + 0.07 * (k == 0), 0.024, ("#bd7c3c", "#ad6e32")[k % 2], k, 0.006, 3)
    m.lamp(2.6, 1.1, 1.5, "#ffc890", 1.2, 1.7)
    # The frame, with the newspaper's sign in its upper part.
    middle, w = (left + right) / 2, right - left
    with m.at(middle, WELL_FRONT):
        for s in (-1, 1):
            with m.at(s * (w / 2 + 0.035), -0.015):
                beam(m, 0.095, 0.2, 1.6, FRAME, s + 4, 0.014, 3, 1, sides=("front", "left" if s > 0 else "right"))
        for z, tall in ((high - 0.01, 0.075), (1.56, 0.08)):
            with m.at(0, -0.02, z):
                beam(m, w + 0.17 + 0.05 * (z > 1.5), 0.2, tall, FRAME, round(z * 5), 0.014, 3)
        with m.at(0, -0.05, high + 0.06):
            m.box(w - 0.01, 0.05, 0.38, "#4c4e5e")
            with m.at(0, -0.026, 0.012):
                m.sheet(
                    [[(x, 0, z) for x in (-w / 2 + 0.02, w / 2 - 0.02)] for z in (0, 0.18, 0.35)],
                    lambda p: mixed("#7f8a9e", "#b3bccb", p.z * 2.4),
                    blend=True,
                )
            for text, size, z, long in (("THE DAILY", 0.085, 0.29, 0.44), ("FLIPPER", 0.17, 0.13, 0.57)):
                with m.at(0, -0.028, z):
                    m.text(text, size, "#1e2028", depth=0.012, bold=0.025, width=long)
        m.way_to("bookRoom", 0, -0.02, 1.0)  # high up, so that on a phone the sacks have room for their button
        with m.at(0.02, 0, 1.76):
            brass_bulb(m)


def brass_bulb(m):
    """A bare bulb on a bent pipe, on a wall facing -Y."""
    gold = "#b8862a"
    with m.at(0, -0.01):
        m.box(0.13, 0.025, 0.13, mixed(gold, "#3a2408", 0.35), bevel=0.008)
    with m.at(0, -0.02, 0.065, tilt=90):
        m.lathe([(0.045, 0), (0.045, 0.015), (0.028, 0.025), (0.028, 0.04)], gold, sides=14)
    m.tube(bent([(0, -0.03, 0.065), (0, -0.13, 0.065), (0, -0.13, 0.0)], 0.05, 5), 0.024, gold, sides=10)
    with m.at(0, -0.13, 0.03):
        c.bulb(m, 0.085)


def yellow_lamp(m, r):
    """A wide brass shade on a pipe that comes out of a wall facing -Y, and bends down over a large bulb."""
    gold, dark = "#a87a22", "#5e400e"
    with m.at(0, -0.005, 0.0, tilt=90):
        m.lathe([(0.075, 0), (0.075, 0.02), (0.04, 0.035)], gold, sides=16)
    m.tube(bent([(0, -0.02, 0), (0, -0.3, 0), (0, -0.3, -0.12)], 0.09, 6), 0.032, gold, sides=12)
    with m.at(0, -0.3, -0.3):
        shape = [(r, 0), (r * 1.02, 0.012), (r * 0.98, 0.026), (r * 0.55, 0.09), (r * 0.28, 0.12), (0.05, 0.13), (0.05, 0.2), (0, 0.2)]
        m.lathe(shape, lambda p: mixed(dark, "#d0a040", 0.25 + p.z * 4.5 - 0.5 * p.x), sides=24, blend=True)
        with m.at(z=0.07):
            c.bulb(m, 0.09)


def floor(m):
    """Pale, with darker patches where many feet have been, and lighter under the lamps."""

    def shade(p):
        worn = 0.85 * patchy(p.x, p.y, 0.8, 3) - 0.25 + 0.35 * max(0, math.hypot(p.x / 3.4, (p.y + 0.9) / 1.6) - 0.6)
        color = mixed(SAND, SAND_DARK, worn)
        return lit(color, p.x, p.y, ((2.55, 0.1, SAND_LIGHT, 0.6), (-1.35, -1.0, SAND_LIGHT, 0.8), (-2.3, -0.1, SAND_LIGHT, 0.4)))

    m.sheet([[(x, y, 0) for x, y in row] for row in grid(-W / 2, W / 2, -BACK, WELL_FRONT + 0.14, 0.18)], shade, blend=True)
    luck = Random(4)
    for _ in range(46):  # scratches
        x, y, a = luck.uniform(-3, 3), luck.uniform(-2.1, 0.1), luck.uniform(0, 3)
        line = [(x + t * 0.03 * math.cos(a), y + t * 0.03 * math.sin(a), 0.0014) for t in range(-2, 3)]
        grain(m, line, SAND_DARK)


def deck(m):
    """Wide planks that run toward the viewer, over an edge that bulges, with a step along its middle."""
    luck, nails = Random(11), []

    def plank(x1, x2, y1, y2, top, thick, tone, out=0.0):
        """One of them, or with `out` one whose front end stands out over the edge of the deck."""
        along = [x1 + (x2 - x1) * k / 3 for k in range(4)]
        front = [(x, edge(x) + y1 - out) for x in along] if out else [(x1, y1), (x2, y1)]
        outline = [*front, (x2, y2), (x1, y2)]

        def light(p):
            return lit(tone, p.x, p.y, ((-1.5, 1.4, "#c08e68", 0.7), (0.8, 1.2, "#c08e68", 0.6)))

        m.loft([[(x, y, z) for x, y in outline] for z in (top - thick, top)], light, blend=True, open_ends=(True, False))
        long = y2 - front[0][1]
        for _ in range(3 if long > 0.4 else 1):
            x, wave = luck.uniform(x1 + 0.03, x2 - 0.03), luck.uniform(0, 6)
            part = min(long - 0.05, luck.uniform(0.3, 0.8)) if long > 0.4 else long * 0.7
            start = luck.uniform(front[0][1] + 0.03, y2 - part - 0.01)
            line = [(x + 0.01 * math.sin(k * 0.9 + wave), start + part * k / 8, top + 0.0013) for k in range(9)]
            m.sheet(
                [
                    [(px - s, py, pz), (px + s, py, pz)]
                    for (px, py, pz), s in zip(line, (0.0004, 0.002, 0.0026, 0.002, 0.0026, 0.002, 0.0026, 0.002, 0.0004))
                ],
                mixed(tone, "#2c1410", 0.36),
            )
        for y in (y2 - 0.03, front[0][1] + 0.03):
            for x in (x1 + 0.03, x2 - 0.03):
                nails.append(([(x + 0.0075 * math.cos(a), y + 0.0075 * math.sin(a), top + 0.0014) for a in turns(6)], "#3a2018"))

    xs = [-W / 2 + W * k / 40 for k in range(41)]
    ends = (-W / 2, WELL - 0.002)
    front = [*((x, edge(x)) for x in xs if x < ends[1]), (ends[1], edge(ends[1])), (ends[1], WELL_FRONT)]
    m.sheet([[(x, y, z) for x, y in front] for z in (0, DECK - 0.03)], "#5f2c2c")
    # Dark under all of the planks, or the pale floor would shine through between them.
    m.sheet([[(x, y, DECK - 0.02) for x in ends] for y in (0.45, BACK)], "#3c1f16")
    m.sheet([[(x, y, DECK - 0.02) for x, y in front[:-1]], [(x, 0.45, DECK - 0.02) for x, _ in front[:-1]]], "#3c1f16")
    count = 19
    wide, last = (ends[1] - ends[0]) / count, 0
    for k in range(count):
        x1, x2 = ends[0] + wide * k + 0.004, ends[0] + wide * (k + 1) - 0.004
        cuts = [0, *sorted((luck.uniform(0.62, 1.0), luck.uniform(1.25, 1.75))), BACK]
        for i, (y1, y2) in enumerate(itertools.pairwise(cuts)):
            last = luck.choice([tone for tone in range(4) if tone != last])
            plank(x1, x2, y1 + 0.004 * (i > 0), y2 - 0.004, DECK, 0.035, PLANKS[last], 0.03 if i == 0 else 0)
    left, right = -1.3, 1.62
    steps = [x for x in xs if left < x < right]
    riser = [(left + 0.02, edge(left)), *((x, edge(x) - STEP) for x in (left + 0.02, *steps, right - 0.02)), (right - 0.02, edge(right))]
    m.sheet([[(x, y, z) for x, y in riser] for z in (0, DECK / 2 - 0.02)], "#5f2c2c")
    m.sheet([[(x, edge(x) - out, DECK / 2 - 0.02) for x, _ in riser[1:-1]] for out in (STEP, 0)], "#3c1f16")
    for k in range(13):
        x1, x2 = (left + (right - left) * (k + i) / 13 + (0.003, -0.003)[i] for i in (0, 1))
        plank(x1, x2, -STEP, edge(x1) + 0.02, DECK / 2, 0.03, PLANKS[(k * 3 + k // 4) % 4], 0.02)
    m.flakes(nails)
    c.brass_rail(m, [(x, edge(x) + 0.05, DECK) for x in (-3.08, -2.5, -1.95, -1.42)], 5)
    c.brass_rail(m, [(x, edge(x) + 0.05, DECK) for x in (1.66, 1.92)], 1)


def bow(count, *points):
    """So many points along a curve through `points`."""
    return [(x, y) for x, y, _ in curve([(*p, 0) for p in points], count)]


def rugs(m):
    """A large one with leaves of a darker green, and a round one before the sofas."""

    def rug(outline, leaves, z=0.014):
        m.painted(outline, leaves, MOSS, lambda x, y: (x, y, z), step=0.12)
        m.sheet([[(x, y, h) for x, y in [*outline, outline[0]]] for h in (0, z)], mixed(MOSS_DARK, "#20280c", 0.25))
        luck, tufts = Random(len(leaves)), []
        xs, ys = ([p[i] for p in outline] for i in (0, 1))
        middle = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        for _ in range(round(30 * (max(xs) - min(xs)) * (max(ys) - min(ys)))):
            x, y = luck.uniform(min(xs), max(xs)), luck.uniform(min(ys), max(ys))
            if len(outline) > 60 and math.hypot((x - middle[0]) / (max(xs) - middle[0]), (y - middle[1]) / (max(ys) - middle[1])) > 0.96:
                continue
            a, r = luck.uniform(0, 6), luck.uniform(0.006, 0.013)
            corners = [
                (x + r * k * math.cos(a + t), y + r * k * math.sin(a + t), z + 0.0014)
                for t, k in ((0, 1), (1.7, 0.4), (3.1, 1), (4.8, 0.4))
            ]
            tufts.append((corners, luck.choice((MOSS_LIGHT, "#a7b566", "#7c8a3c"))))
        m.flakes(tufts)

    x1, x2, y1, y2 = -0.72, 2.22, -2.13, -0.24
    corners = [(x1 - 0.06, y1), (x2 + 0.05, y1), (x2, y2), (x1, y2), (x1 - 0.06, y1)]
    outline = [tuple(Vector(p).lerp(Vector(q), k / 10)) for p, q in itertools.pairwise(corners) for k in range(10)]
    top, foot = y2 - 0.01, y1 + 0.01
    leaves = [
        (bow(22, (0.12, top), (0.4, -0.5), (0.3, -0.72), (0.02, -0.72), (-0.24, -0.5), (-0.3, top)), MOSS_DARK),
        (
            [
                *bow(26, (-0.74, -1.12), (-0.4, -1.28), (0.1, -1.24), (0.32, -1.42), (0.16, -1.66), (-0.3, -1.7), (-0.77, -1.88)),
                (-0.75, -1.5),
            ],
            MOSS_DARK,
        ),
        (
            [
                *bow(26, (0.98, top), (0.86, -0.6), (1.0, -0.95), (1.06, -1.3), (0.8, -1.52), (0.52, -1.7), (0.56, foot)),
                (1.4, foot),
                (2.24, foot),
                (2.2, -1.2),
                (2.18, top),
                (1.6, top),
            ],
            MOSS_DARK,
        ),
        (
            bow(
                24, (1.52, top), (1.36, -0.7), (1.5, -1.2), (1.4, -1.6), (1.6, -1.95), (1.9, -1.9), (1.98, -1.3), (1.86, -0.7), (1.92, top)
            ),
            MOSS,
        ),
    ]
    rug(outline, leaves)
    with m.at(-1.5, 0.83, DECK):
        rx, ry = 0.66, 0.47
        right, low = ellipse(rx * 0.985, ry * 0.985, 14, start=-52, end=66), ellipse(rx * 0.985, ry * 0.985, 18, start=182, end=290)
        rug(
            ellipse(rx, ry, 72),
            [
                ([*right, *bow(12, (0.22, 0.36), (0.2, 0.1), (0.34, -0.1), (0.36, -0.3))[1:-1]], MOSS_LIGHT),
                ([*low, *bow(12, (0.2, -0.38), (0.06, -0.14), (-0.3, -0.08), (-0.6, 0.02))[1:-1]], MOSS_DARK),
            ],
            0.012,
        )


# --- the coffee bar ---


def splashback(m, x1, x2, z1, z2):
    """Orange-red tiles on a wall that faces -Y, with a dark edge above."""
    across, up = round((x2 - x1) / 0.088), round((z2 - z1) / 0.075)
    wide, tall = (x2 - x1) / across, (z2 - z1) / up
    with m.at((x1 + x2) / 2, -0.007, z1):
        m.box(x2 - x1, 0.014, z2 - z1, "#5a2a22")
        with m.at(z=z2 - z1):
            m.box(x2 - x1, 0.036, 0.018, "#4a2620", bevel=0.004)
    for i, k in itertools.product(range(across), range(up)):
        with m.at(x1 + wide * (i + 0.5), -0.016, z1 + tall * k + 0.004):
            m.box(
                wide - 0.009,
                0.012,
                tall - 0.009,
                mixed("#cc6446", ("#8a3424", "#f0a080")[(i * 5 + k * 3) % 2], 0.06 * ((i * 7 + k * 11) % 5)),
            )


def menu(m):
    """In a green frame with a ledge, on which a large cup stands among beans, under an arch."""
    green, light, dark = "#66784a", "#8a9c64", "#3f4c30"
    with m.at(0, -0.02, 0.8):
        m.box(0.6, 0.05, 0.62, green, bevel=0.012)
        with m.at(0, -0.02, 0.05):
            m.box(0.5, 0.02, 0.55, dark)
            m.sheet(
                [[(x, -0.012, z) for x in (-0.235, 0.235)] for z in (0.01, 0.27, 0.54)],
                lambda p: mixed("#4a4244", "#6a6064", p.z * 1.7),
                blend=True,
            )
            with m.at(y=-0.014):
                for s in (-1, 1):  # two golden beans on a branch
                    for k in range(3):
                        with m.at(s * (0.06 + 0.045 * k), 0, 0.47 + 0.012 * k, lean=s * (62 - 8 * k)):
                            m.slab([(0.034 * math.cos(a) * 0.5, 0.034 * math.sin(a)) for a in turns(10)], 0.004, "#e2bb3c")
                m.slab([(-0.21, 0.412), (0.21, 0.412), (0.21, 0.42), (-0.21, 0.42)], 0.003, "#e2bb3c")
                luck = Random(8)
                for k in range(8):
                    left, long = (-0.2 if k % 2 == 0 else 0.03), luck.uniform(0.1, 0.17)
                    z = 0.36 - 0.082 * (k // 2) + luck.uniform(-0.008, 0.008)
                    line = [(left + long * t / 7, 0, z + 0.008 * math.sin(t * 1.7 + k)) for t in range(8)]
                    m.sheet([[(x, y, pz + s) for x, y, pz in line] for s in (-0.0045, 0.0045)], "#e8dcd4")
        with m.at(0, -0.035, 0.6):
            beam(m, 0.7, 0.13, 0.065, light, 2, 0.014, 2)
    with m.at(0, 0, 1.465):
        half = [math.pi * k / 18 for k in range(19)]
        m.slab([(0.245 * math.cos(a), 0.29 * math.sin(a)) for a in half], 0.004, "#a8543a")
        for r, out, color in ((0.028, 0.03, green), (0.012, 0.058, light)):
            m.tube([(0.262 * math.cos(a), -out, 0.31 * math.sin(a)) for a in half], r, color, sides=8)
        with m.at(-0.01, -0.07, 0.0):
            m.lathe(
                [(0.09, 0), (0.105, 0.03), (0.115, 0.15), (0.105, 0.155), (0.1, 0.13), (0, 0.13)],
                lambda p: mixed("#7f948c", "#cfdcd4", 0.4 + p.z * 2.5 - p.x * 2),
                sides=24,
                squash=0.6,
                blend=True,
            )
            m.tube(curve([(-0.1, 0, 0.13), (-0.16, 0, 0.12), (-0.155, 0, 0.05), (-0.1, 0, 0.03)], 9), 0.014, "#a8b8b0", sides=8)
        for x, z, turn in ((-0.17, 0.03, 20), (0.1, 0.028, -20), (0.17, 0.035, 35), (0.135, 0.09, 80)):
            with m.at(x, -0.085, z, tilt=60, lean=turn):
                c.coffee_bean(m, 0.042)


def pendant(m, drop, r, color, dots=False, shines=True):
    """A lamp that hangs down from the origin: a wide shade, or one like a bell with `dots` of light."""
    light, dark = mixed(color, "#ffffff", 0.35), mixed(color, "#101c20", 0.4)
    m.lathe([(0.045, -0.025), (0.045, 0), (0, 0)], dark, sides=14)
    m.tube([(0, 0, 0), (0, 0, -drop)], 0.008, mixed(color, "#ffffff", 0.2), sides=6)
    shape = [(1, 0), (1.03, 0.09), (0.98, 0.16), (0.62, 0.42), (0.3, 0.66), (0.24, 0.72), (0.22, 1.0), (0, 1.02)]
    if dots:
        shape = [(1, 0), (1.03, 0.14), (0.95, 0.24), (0.9, 0.75), (0.7, 1.15), (0.4, 1.35), (0.26, 1.4), (0.24, 1.8), (0, 1.82)]
    with m.at(z=-drop - r * 0.7):
        m.lathe(
            [(r * x, r * z) for x, z in shape], lambda p: mixed(dark, light, 0.3 + p.z / r * 0.4 - p.x / r * 0.25), sides=16, blend=True
        )
        with m.at(z=0.004):
            m.ball(r * (0.62 if dots else 0.5), "#fff2b4", scale=(1, 1, 0.7 if dots else 1), sides=14, material="glow")
        for a in turns(9) if dots else ():
            with m.at(r * 0.93 * math.cos(a), r * 0.93 * math.sin(a), r * 0.6, turn=math.degrees(a) + 90), m.at(y=-0.003):
                m.ball(r * 0.13, "#fff2b4", scale=(0.8, 0.3, 1.3), sides=6, material="glow")
        if shines:
            m.lamp(z=-0.03, color="#ffdcae", strength=0.8, reach=1.3)


def coffee_bar(m):
    x, y = BARISTA
    with m.at(z=DECK):
        line = [(x - 0.395, BACK - 0.03), (x - 0.395, 0.6), (x + 0.1, 0.6)]
        c.counter_along(m, [p[:2] for p in bent([(*p, 0) for p in line], 0.3, 6)], 0.32, "#a07684", "#7d8a92")
        with m.at(x + 0.02, 1.25, 0.002):
            st.rounded(m, 0.34, 1.0, 0.012, 0.05, "#33343a")
        with m.at(x, y, turn=-90):
            m.box(0.4, 0.26, BEHIND, "#5e3a28", bevel=0.01)
            m.spot("barista", z=BEHIND)
        with m.at(x - 0.05, 2.0, turn=20):
            c.coffee_sack(m, 0.17, 1)
        with m.at(x + 0.17, 1.78):  # tins, one on the other
            for z, tone in ((0, "#6d6c50"), (0.1, "#8c8a64")):
                with m.at(z=z):
                    m.lathe([(0.075, 0), (0.08, 0.01), (0.075, 0.075), (0.082, 0.08), (0.082, 0.095), (0, 0.097)], tone, sides=18)
        m.spot("order", 0.64, 0.62, turn=90)
        m.spot("order", 0.64, 1.06, turn=90)
        m.spot("wait", 0.53, 1.52, turn=90)
    top = DECK + 0.36
    with m.at(x - 0.395, 0, top):
        with m.at(0.03, 0.9, turn=-80):
            c.cash_register(m, "#3fa594")
        with m.at(0.33, 0.62, turn=-18):
            c.notepad(m)
        with m.at(0.1, 1.17):  # clean cups, of which the barista takes one
            for px, z in ((0, 0), (0, 0.055)):
                with m.at(px, 0, z):
                    m.lathe([(0.024, 0), (0.0275, 0.05), (0.023, 0.05), (0.02, 0.012), (0, 0.012)], "#6fc0ae", sides=14)
        for px, py in ((-0.06, 1.63), (0.05, 1.73), (-0.05, 1.83)):
            with m.at(px, py):
                c.cup_and_saucer(m)
        with m.at(0.07, 1.6):
            c.french_press(m)
        with m.at(0.0, 2.02, turn=12):  # napkins
            m.box(0.12, 0.12, 0.15, "#77706e", bevel=0.01, top=(0.92, 0.92))
            with m.at(0, -0.058, 0.035):
                m.box(0.07, 0.008, 0.085, "#f1e6dc", bevel=0.003)
    with m.at(x + 0.405, 1.17, DECK, turn=-90):
        c.drawer_counter(m, 1.1, 0.33, "#a4664c", "#86503a", 4)
    with m.at(x + 0.405, 0, top):
        with m.at(0, y, turn=-90):
            c.espresso_machine(m)
            with m.at(-0.12, -0.12, 0.2):
                m.moving("steam", 0.36)
        with m.at(-0.01, 1.64, turn=-60):
            c.mixer(m)
        for k, syrup in enumerate(("#d09a5a", "#d2525a", "#d8b83e")):
            with m.at(0.03 - 0.02 * k, 1.0 - 0.145 * k, turn=-62):
                c.pump_bottle(m, syrup, 0.31)
    with m.at(1.8, 0.47, DECK, turn=-30):
        c.coffee_sack(m, 0.16, 4)
    with m.at(WELL, 0, turn=-90):
        splashback(m, -CORNER[1], -WELL_FRONT - 0.03, DECK + 0.02, DECK + 0.66)
    with m.at(0, BACK):
        splashback(m, 0.72, CORNER[0], DECK + 0.02, DECK + 0.66)
        with m.at(1.12, -0.03, DECK + 0.52):  # hooks with a glove
            m.box(0.42, 0.02, 0.07, "#a87a42", bevel=0.005)
            for k in range(4):
                with m.at(-0.15 + 0.1 * k, -0.012, 0.035, tilt=90):
                    m.lathe([(0.01, 0), (0.01, 0.02), (0.018, 0.028), (0, 0.034)], "#4c3426", sides=10)
            with m.at(0.05, -0.035, -0.1):
                m.ball(0.055, "#6fa0b4", scale=(0.62, 0.3, 1.25), sides=12)
                with m.at(0.03, 0, -0.01, lean=30):
                    m.ball(0.028, "#5f90a4", scale=(0.7, 0.4, 1.2), sides=10)
        with m.at(0.36, -0.004, 0.9):  # a socket
            m.box(0.09, 0.014, 0.13, "#3a302c", bevel=0.004)
            for z in (0.035, 0.085):
                with m.at(0, -0.008, z, tilt=90):
                    m.cyl(0.022, 0.004, "#e6cfae", sides=12)
    with m.at((CORNER[0] + WELL) / 2, (BACK + CORNER[1]) / 2, turn=-45):
        menu(m)
    for px, py, drop in ((0.62, 1.96, 0.56), (0.8, 1.86, 0.68), (0.72, 1.68, 0.82)):
        with m.at(px, py, H - 0.1):
            pendant(m, drop, 0.09, "#6f949c", dots=True, shines=drop < 0.7)


# --- sitting ---


def sitting_corner(m):
    """The sofas on the deck, around a low table."""
    with m.at(-1.62, 1.9, DECK):
        c.tufted_sofa(m, ("drink", "drink", "drink"))
    with m.at(-2.74, 1.16, DECK, turn=90):
        c.tufted_sofa(m, ("", ""))
        for s in (-1, 1):
            m.spot("news", s * 0.21, -0.04, SEAT, turn=-s * 60)  # turned to each other
    with m.at(-2.68, 0.51, DECK, turn=8):  # clear of the brass rail before it
        c.tufted_stool(m)
    with m.at(-1.5, 0.83, DECK, turn=-7):
        wood = "#a9683c"
        outline = [(-0.32, -0.02), (-0.1, -0.19), (0.27, -0.16), (0.34, 0.06), (0.1, 0.19), (-0.24, 0.17)]
        lying(m, outline, 0.205, mixed(wood, "#2c140a", 0.35), 0.03)
        lying(m, [(px * 0.97, py * 0.96) for px, py in outline], 0.212, wood, 0.01)
        with m.at(0.01, 0, 0.2125):
            for k in range(6):
                grain(m, [(-0.2 + 0.05 * t + 0.02 * (k % 2), -0.12 + 0.045 * k + 0.004 * math.sin(t + k), 0) for t in range(8)], wood)
        for px, py in ((-0.25, 0.0), (-0.07, -0.14), (0.25, -0.11), (0.06, 0.14)):
            m.tube([(px, py, 0.18), (px * 1.1, py * 1.15, 0)], 0.018, "#7a4526", sides=8)
        with m.at(-0.2, 0.07, 0.213):
            c.bowl(m, 0.085, "#3f9a9a", "#2c7478")
            for px, py, color in ((0.0, 0.0, "#9ad02e"), (-0.035, 0.03, "#7fb82a")):
                with m.at(px, py, 0.03, lean=px * 300):
                    c.apple(m, 0.043, color)
        with m.at(0.05, 0.0, 0.213, turn=-8):
            c.newspaper(m)
        with m.at(-0.1, -0.1, 0.213):
            c.cup_and_saucer(m)
        with m.at(0.2, 0.06, 0.213):
            c.cup_and_saucer(m)
            with m.at(-0.01, 0.0, 0.05, lean=-20):  # with a paper parasol
                m.cyl(0.002, 0.08, "#e8d8b0", sides=5)
                with m.at(z=0.062):
                    m.lathe([(0.045, 0), (0, 0.022)], "#e2584a", sides=10)
    with m.at(-2.86, 1.86, DECK):
        plants.pot(m, 0.115, "#5f7a62")
        with m.at(z=0.14):
            plants.little_tree(m, 1.0, ("#35626a", "#7fb0a4"), ("#57907a", "#b2dca6"), seed=2)
    for px in (-2.0, -1.2):
        with m.at(px, 1.9, H - 0.08):
            pendant(m, 0.09, 0.17, "#547078")


def lounge(m):
    """An armchair and a sofa on the green rug, with half an orange as their table."""
    with m.at(-0.14, -1.0, turn=66):
        c.tufted_sofa(m, ("read",))
    with m.at(1.88, -1.0, turn=-90):
        c.tufted_sofa(m, ("drink", "drink", "drink"))
    with m.at(0.68, -1.0):
        c.orange_table(m, 0.27)
        with m.at(z=f.TABLE - 0.002):
            with m.at(-0.06, 0.07):
                c.bowl(m, 0.115, "#5a3a78", "#432a5c")
                with m.at(0.035, 0.01, 0.02, lean=24):
                    d.pineapple(m, 0.2)
                with m.at(-0.045, -0.035, 0.04):
                    c.orange(m, 0.036)
                with m.at(-0.05, 0.05, 0.04):
                    c.apple(m, 0.036, "#d8352c")
                with m.at(0.02, -0.07, 0.045, turn=40):
                    c.strawberry(m, 0.03)
            for px, py, turn in ((0.1, -0.08, 30), (0.14, -0.02, 130), (0.07, -0.13, 250)):
                with m.at(px, py, turn=turn):
                    c.strawberry(m, 0.033)


def game_table(m, pieces, game):
    """A small table with a checkered board, and a stool on each side. The player opens the game by tapping it."""
    m.lathe([(0.12, 0), (0.115, 0.018), (0.035, 0.035), (0.03, f.TABLE - 0.06), (0.08, f.TABLE - 0.04)], "#5e3a26", sides=18)
    with m.at(z=f.TABLE - 0.04):
        m.lathe([(0.19, 0), (0.205, 0.01), (0.205, 0.03), (0.195, 0.04), (0, 0.04)], "#a9683c", sides=28)
    m.spot(game, 0, 0, f.TABLE)
    with m.at(z=f.TABLE):
        m.box(0.28, 0.28, 0.012, "#6a3c28", bevel=0.003)
        with m.at(z=0.012):
            m.box(0.25, 0.25, 0.004, "#e9f4f8")
        for i, (row, column) in enumerate(itertools.product(range(4), range(4))):
            x, y = -0.09 + column * 0.06, -0.09 + row * 0.06
            if (column + row) % 2 == 0:
                with m.at(x, y, 0.016):
                    m.box(0.06, 0.06, 0.001, "#5f9abb")
            if row != 1 and (column * 3 + row) % 4 != 1:
                with m.at(x, y, 0.017):
                    pieces(m, "#ff8552" if column < 2 else "#5a3fa8", i)
    for s in (-1, 1):
        with m.at(s * 0.36, 0):
            c.orange_stool(m, "game", -s * 90)


def chess_piece(m, color, i):
    h = 0.045 + 0.02 * (i % 3)
    m.lathe([(0.022, 0), (0.021, 0.006), (0.01, 0.018), (0.008, h - 0.008), (0.014, h), (0.006, h + 0.004), (0, h + 0.005)], color, sides=6)
    with m.at(z=h + 0.012):
        c.berry(m, 0.011, color)


def checkers_piece(m, color, i):
    for k in range(2 if i % 5 == 0 else 1):
        with m.at(z=0.012 * k):
            m.lathe([(0.024, 0), (0.023, 0.011), (0.016, 0.011), (0.015, 0.009), (0, 0.009)], color)


# --- the smoothie stand ---


def stand(m):
    x, y = MIXER
    line = [(-3.17, -1.73, 0), (x + 0.43, -1.73, 0), (x + 0.43, -0.36, 0)]
    c.counter_along(m, [p[:2] for p in bent(line, 0.24, 6)], 0.4, "#aca441", "#667880")
    with m.at(x, y, turn=90):
        m.box(0.38, 0.26, BEHIND, "#5e3a28", bevel=0.01)
        m.spot("mixer", z=BEHIND)
    with m.at(x + 0.43, 0, 0.36), m.at(0, -0.6, turn=82):
        c.cash_register(m, "#6d667a")
    jug = x + BLENDER[1], y + BLENDER[0]
    with m.at(*jug, 0.36, turn=90):
        c.blender_jug(m, 0.105, 0.27)
    # A thick grey pipe from its foot to the wall, and up there in a coil, and a thin hose.
    grey = "#8a8680"
    pipe = bent([(jug[0] - 0.1, jug[1] + 0.06, 0.41), (-2.98, -0.72, 0.41), (-3.12, -0.5, 0.41), (-3.12, -0.42, 0.86)], 0.08, 5)
    m.tube(pipe, 0.034, grey, sides=8)
    for start, end in ((0, 1), (-2, -1)):
        near, far = (Vector(pipe[t]) for t in (start, end))
        m.tube([near.lerp(far, 0.4), near.lerp(far, 0.4) + (far - near).normalized() * 0.03], 0.043, "#a8a49c", sides=12)
    coil = [(-3.06 + 0.075 * math.cos(k * 0.62), -0.42 + 0.1 * math.sin(k * 0.62), 0.86 + 0.0085 * k) for k in range(0, 38, 2)]
    m.tube(coil, 0.017, "#7a746c", sides=6)
    m.tube([coil[-1], (-3.12, -0.42, 1.24), (-3.12, -0.42, 1.44)], 0.028, grey, sides=10)
    with m.at(-3.06, -0.42, 0.66, turn=90):  # a valve
        m.tube([(0, 0.05, 0), (0, -0.05, 0)], 0.012, "#6a5a50", sides=8)
        with m.at(y=-0.05):
            m.tube([(0.055 * math.cos(a), 0, 0.055 * math.sin(a)) for a in (*turns(16), 0)], 0.01, "#a83a34", sides=5)
            for a in (0, 60, 120):
                with m.at(lean=a), m.at(z=-0.05):
                    m.cyl(0.006, 0.1, "#a83a34", sides=6)
    hose = curve([(jug[0] - 0.08, jug[1] - 0.09, 0.385), (-2.79, -1.06, 0.385), (-2.83, -1.05, 0.28), (-2.84, -0.86, 0.02)], 14)
    m.tube(hose, 0.012, "#b8642c", sides=5)
    # Fruit at the corner.
    with m.at(z=0.36):
        with m.at(-2.94, -1.73):  # a coconut as a pot
            m.lathe(
                [(0.055, 0), (0.085, 0.03), (0.092, 0.07), (0.078, 0.115), (0.066, 0.115), (0.06, 0.09), (0, 0.09)], "#5f3a28", sides=16
            )
            for px in (-0.02, 0.02):
                with m.at(px, -0.088, 0.06):
                    m.ball(0.013, "#2e1a12", scale=(0.8, 0.4, 1), sides=8)
            with m.at(z=0.1):
                plants.fern(m, 0.13, tuple(range(0, 360, 45)), ("#5c7a34", "#a4b85a"), 3)
        with m.at(-2.68, -1.72):
            c.bowl(m, 0.13, "#5aa83a", "#3f7a2c")
            with m.at(-0.045, 0.02, 0.05, turn=200):
                c.grapes(m, 0.15, seed=2)
            with m.at(0.05, 0.045, 0.05):
                c.orange(m, 0.042)
            for px, py in ((0.05, -0.045), (0.0, -0.07)):
                with m.at(px, py, 0.055):
                    c.raspberry(m, 0.032)
        with m.at(-2.49, -1.76):
            c.orange(m, 0.043)
    for sy in (-1.15, -1.62):
        with m.at(-2.1, sy):
            c.orange_stool(m, "smoothie", -90)


def fruit_box(m, w, deep, h):
    """Of thin planks, with a little gap between them."""
    for s in (-1, 1):
        for k in range(2):
            tone = ("#9a6a42", "#8a5c38")[(k + s) % 2]
            with m.at(0, s * deep / 2, h * k / 2 + 0.004):
                beam(m, w, 0.014, h / 2 - 0.008, tone, k + s, 0, 2, sides=("front",))
            with m.at(s * w / 2, 0, h * k / 2 + 0.004):
                m.box(0.014, deep, h / 2 - 0.008, tone)
        for t in (-1, 1):
            with m.at(s * (w / 2 - 0.012), t * (deep / 2 + 0.006)):
                m.box(0.026, 0.016, h + 0.006, "#6e4628")
    with m.at(z=0.01):
        m.box(w - 0.02, deep - 0.02, h * 0.45, "#5a3822")


def fruit_on_the_floor(m):
    """Boxes full of it before the stand, and a barrel in which some has been squashed."""
    with m.at(-2.93, -2.06):
        c.bowl(m, 0.155, "#c9a62c", "#8a6e1c")
        with m.at(-0.06, 0.02, 0.06, turn=160):
            c.grapes(m, 0.17, "#3f3a72", 4)
        with m.at(0.02, -0.03, 0.07, turn=20):
            c.grapes(m, 0.16, seed=5)
        with m.at(-0.03, 0.09, 0.07):
            c.apple(m, 0.042, "#e07a34")
        with m.at(0.15, -0.02, 0.02, lean=16):
            d.pineapple(m, 0.24)
    with m.at(-2.42, -2.06):
        fruit_box(m, 0.4, 0.2, 0.12)
        with m.at(z=0.06):
            with m.at(-0.12, 0.0, 0.0, turn=60):
                c.grapes(m, 0.16, seed=6)
            for k, (px, py, r, color) in enumerate(
                ((-0.02, 0.05, 0.045, "#7fc02e"), (0.14, 0.05, 0.045, "#7fc02e"), (0.07, 0.06, 0.042, "#d8352c"))
            ):
                with m.at(px, py, 0.02 + 0.02 * (k == 2)):
                    c.apple(m, r, color)
            for px, py, lean in ((0.03, -0.03, 8), (0.125, -0.02, -6)):
                with m.at(px, py, 0.0, lean=lean):
                    d.pineapple(m, 0.23)
            for px, turn in ((-0.165, 20), (-0.05, 150)):
                with m.at(px, -0.07, 0.05, turn=turn):
                    c.strawberry(m, 0.032)
    # The barrel lies behind the stand, on two trestles so high that it can be seen over the till, with its mouth toward the viewer.
    with m.at(-2.87, 0.0, turn=62), m.at(z=0.17):
        for py in (-0.12, 0.16):
            with m.at(0, py):
                m.box(0.36, 0.06, 0.07, "#5a3626", bevel=0.01)
                for px in (-0.14, 0.14):
                    with m.at(px, 0, -0.17):
                        m.box(0.05, 0.05, 0.17, "#4c2c20")
        with m.at(0, 0.24, 0.23, tilt=90):
            c.barrel(m, 0.19, 0.44)
        with m.at(0, -0.27, 0.07, tilt=20):  # what has run out of it, on a board
            for px in (-0.1, 0.1):
                m.tube([(px, -0.12, 0), (px, -0.17, -0.17)], 0.014, "#4c2c20", sides=4)
            beam(m, 0.3, 0.4, 0.02, "#d08a54", 3, 0.005, 4)
            for k, (px, py, r, color) in enumerate(
                (
                    (-0.06, 0.1, 0.06, "#d2362c"),
                    (0.05, 0.02, 0.065, "#ee8a28"),
                    (-0.07, -0.07, 0.045, "#7a4aa8"),
                    (0.07, -0.13, 0.04, "#5fae34"),
                    (0.02, 0.16, 0.05, "#f0a82c"),
                )
            ):
                with m.at(px, py, 0.021, turn=k * 50):
                    c.splash(m, r, color, k)
        with m.at(0, 0.02, 0.4), m.at(z=-0.005):  # half a melon with fruit on top of it
            c.bowl(m, 0.13, "#3f6e4c", "#d2453c", zigzag=0.07)
            with m.at(0.02, 0.02, 0.07, turn=150):
                c.bananas(m, 0.2, 3)
            for px, py in ((-0.05, -0.04), (0.0, -0.07)):
                with m.at(px, py, 0.05):
                    c.raspberry(m, 0.028)
    with m.at(-2.16, 0.0, turn=-8):
        fruit_box(m, 0.28, 0.17, 0.13)
        with m.at(-0.02, -0.02, 0.09, turn=195):
            c.bananas(m, 0.25, 4)
        with m.at(0.06, 0.04, 0.07):
            c.orange(m, 0.045)
        with m.at(-0.06, 0.05, 0.07):
            c.apple(m, 0.04, "#3f4a5c")
    for px, py, r, make in (
        (-1.95, -0.06, 0.032, c.raspberry),
        (-1.9, 0.02, 0.036, c.apple),
        (-2.12, -0.2, 0.028, c.raspberry),
        (-1.84, -0.06, 0.027, c.raspberry),
    ):
        with m.at(px, py):
            make(m, r, *(("#e8703a",) if make is c.apple else ()))
    for px, py, r, color in ((-2.55, -0.17, 0.05, "#9a62d0"), (-2.68, -0.27, 0.035, "#d2362c"), (-1.95, -0.75, 0.03, "#ee8a28")):
        with m.at(px, py, 0.001):
            c.splash(m, r, color, round(px * 9), 0.004)


def stand_sign(m):
    """Cloth in a frame of bamboo, held by two poles, with a fringe of straw below. It turns a little to the viewer."""
    w, h = 1.16, 0.44
    with m.at(-W / 2 + 0.27, -1.16, 1.32, turn=74):
        with m.at(0, 0.0, -h / 2):
            m.box(w, 0.02, h, "#5d3a2a")
            for k in range(7):
                grain(m, [(-w / 2 + 0.05 + 0.12 * t, -0.0112, 0.04 + 0.06 * k + 0.006 * math.sin(t + k)) for t in range(10)], "#6e4632")
        for text, size, z, color in (("SMOOTHIE", 0.1, 0.07, "#f6d94a"), ("SPLASH", 0.14, -0.09, "#fbe96a")):
            with m.at(-0.02, -0.014, z, lean=-3):
                m.text(text, size, color, depth=0.018, bold=0.035, width=0.8)
        for k, s in enumerate((-1, 1)):
            b.bar(m, (-w / 2 - 0.1, -0.03, s * h / 2), (w / 2 + 0.1, -0.03, s * h / 2 + 0.01), 0.032, 3 + k, every=0.2)
            with m.at(s * w / 2, -0.035, -h / 2 - 0.12):
                b.pole(m, h + 0.26, 0.034, 6 + k, every=0.2)
                for z in (0.09, h + 0.09):
                    with m.at(z=z):
                        b.lashing(m, 0.037, 0.06)
        with m.at(0, 0.04, -h / 2 - 0.02):
            b.thatch(m, w + 0.12, 0.08, 0.2, tiers=2, seed=3, colors=STRAW, every=0.06, fringe=0.09)
        for s in (-1, 1):
            m.tube([(s * 0.45, 0.0, h / 2), (s * 0.45, 0.12 + 0.16 * (s > 0), h / 2 + 0.05)], 0.012, b.ROPE, sides=6)


# --- by the walls ---


def left_wall(m):
    """Pictures in heavy frames: a steaming cup, a branch and grapes, each in one color."""

    def cup(m, w, h):
        dark = "#9a4a1c"
        with m.at(z=-h * 0.16):
            m.slab([(-w * 0.3, h * 0.2), (-w * 0.2, -h * 0.12), (w * 0.2, -h * 0.12), (w * 0.3, h * 0.2)], 0.006, dark)
            m.tube(
                curve([(w * 0.27, 0, h * 0.14), (w * 0.42, 0, h * 0.12), (w * 0.36, 0, -h * 0.02), (w * 0.22, 0, -h * 0.04)], 9),
                0.012,
                dark,
                sides=6,
            )
            m.slab(ellipse(w * 0.38, h * 0.035, 20, 0, -h * 0.17), 0.008, dark)
            for k in (-1, 0, 1):
                line = [(k * w * 0.14 + w * 0.05 * math.sin(t * 1.1), 0, h * (0.26 + 0.045 * t)) for t in range(7)]
                m.tube(line, 0.011, "#b8602a", sides=6)

    def branch(m, w, h):
        m.tube([(0.02 * math.sin(t), 0, h * (t / 8 - 0.5) * 0.86) for t in range(9)], 0.008, "#28482c", sides=6)
        for k in range(8):
            with m.at(0.012 * math.sin(k), 0, h * (k / 8.6 - 0.46), lean=(-1) ** k * 58):
                m.slab([(0, 0), (w * 0.13, w * 0.2), (0, w * 0.48), (-w * 0.13, w * 0.2)], 0.005, ("#2f5a34", "#3a6a3c")[k % 2])

    def bunch(m, w, h):
        for row, i in ((up, across) for up in range(5) for across in range(5 - up)):
            with m.at(w * 0.14 * (i - (4 - row) / 2), 0, h * (0.2 - 0.13 * row)):
                m.ball(w * 0.085, ("#5a2f66", "#6e3c7c")[(row + i) % 2], scale=(1, 0.3, 1), sides=10)
        with m.at(0, 0, h * 0.27, lean=40):
            m.slab([(0, 0), (w * 0.1, w * 0.12), (0, w * 0.28), (-w * 0.1, w * 0.12)], 0.006, "#4a2456")

    pictures = (
        (0.98, 1.3, 0.42, 0.6, "#8a5636", ("#d8803a", "#b8602a"), cup),
        (1.62, 1.22, 0.24, 0.56, "#6b4030", ("#6a9a5c", "#4c7a48"), branch),
    )
    for y, z, w, h, wood, sky, draw in (*pictures, (1.36, 0.72, 0.36, 0.3, "#7a4a32", ("#9a5fa4", "#7a4486"), bunch)):
        with m.at(-W / 2, y, z, turn=90, lean=1.5 * math.sin(y * 7)):
            st.picture(m, w, h, "plain", wood, sky, draw)
            m.tube([(-w * 0.28, -0.01, h / 2 + 0.05), (0, -0.01, h / 2 + 0.13), (w * 0.28, -0.01, h / 2 + 0.05)], 0.005, "#4a3028", sides=5)
            with m.at(0, -0.012, h / 2 + 0.13):
                m.ball(0.014, "#4a3028", sides=8)
    with m.at(-W / 2, -0.32, 1.72, turn=90):
        yellow_lamp(m, 0.2)


def arrow(m):
    """Yellow and deep, with three beans, on the wall over the sacks."""
    front, side = "#ffa41a", "#b06a08"

    def tone(face):
        return mixed(front, "#ffd060", 0.3) if face.normal.z > 0.5 else front if face.normal.y < -0.5 else side

    with m.at(0, -0.17):
        m.slab([(-0.13, 0.2), (0.13, 0.2), (0.13, 0.74), (-0.13, 0.74)], 0.17, tone)
        m.slab([(-0.24, 0.24), (0, 0), (0.24, 0.24), (0.13, 0.26), (-0.13, 0.26)], 0.17, tone)
        for k in range(3):
            with m.at(0, 0.004, 0.16 + 0.2 * k, tilt=90), m.at(turn=62 - 16 * k):
                c.coffee_bean(m, 0.075, "#7a4830")


def sacks(m):
    """On a cart, and beside it. Tapping them opens the game, as in the original."""
    with m.at(2.84, -0.55, turn=-3):
        c.hand_cart(m)
        with m.at(-0.02, -0.13, 0.3, turn=-38, tilt=-6):
            c.coffee_sack(m, 0.24, 1)
        with m.at(0.03, 0.17, 0.3, turn=25):
            c.coffee_sack(m, 0.2, 2, is_open=True)
    m.spot("coffeeCatch", 2.83, -0.52, 0.5)
    with m.at(3.0, 0.02, turn=-35):
        c.coffee_sack(m, 0.2, 6)


def right_wall(m):
    with m.at(W / 2, 0, turn=-90):
        with m.at(0.28, 0, 0.66):
            arrow(m)
        with m.at(-0.02, 0, 1.7):
            yellow_lamp(m, 0.2)
        # The door to the store, which stands ajar, and shelves in there.
        x1, x2, high = -STORE[1], -STORE[0], STORE[3]
        with m.at((x1 + x2) / 2):
            w = x2 - x1
            for s in (-1, 1):
                with m.at(s * (w / 2 + 0.03), -0.02):
                    beam(m, 0.08, 0.09, high, "#6d5550", s + 6, 0.01, 2, sides=("front",))
            with m.at(0, -0.02, high - 0.005):
                beam(m, w + 0.16, 0.1, 0.085, "#6d5550", 9, 0.012, 2)
            with m.at(0, 0.3):
                m.box(w + 0.14, 0.02, high + 0.05, ROSE)
            with m.at(0, 0.2, high + 0.05):
                m.box(w + 0.14, 0.22, 0.03, ROSE)
            for s in (-1, 1):
                with m.at(s * (w / 2 + 0.06), 0.2):
                    m.box(0.02, 0.2, high + 0.05, ROSE)
            m.sheet([[(x, y, 0) for x in (-w / 2 - 0.05, w / 2 + 0.05)] for y in (-0.02, 0.3)], "#8a6a54")
            for z in (0.4, 0.75):
                with m.at(0, 0.23, z):
                    m.box(w + 0.1, 0.12, 0.02, "#7a5238")
                    for k in range(4):
                        tin = ("#a8743c", "#8c4438", "#4f8f84")[(k + round(z * 9)) % 3]
                        with m.at(-0.16 + k * 0.1, 0, 0.02):
                            m.lathe([(0.035, 0), (0.035, 0.09), (0.028, 0.1), (0, 0.1)], tin, sides=8)
            with m.at(w / 2, -0.04, 0.012, turn=36), m.at(-w / 2):
                metal, dark = "#83757a", "#5a4e54"
                m.box(w - 0.02, 0.04, high - 0.03, metal, bevel=0.008)
                for y in (-0.022, 0.022):
                    with m.at(0, y, 0.6):
                        m.box(w * 0.5, 0.006, 0.36, dark, bevel=0.002)
                        with m.at(0, math.copysign(0.004, y), 0.02):
                            m.box(w * 0.42, 0.004, 0.32, "#a8c4d4")
                with m.at(0, -0.022, 0.1):
                    m.box(w * 0.74, 0.008, 0.2, mixed(metal, "#ffffff", 0.18), bevel=0.003)
                m.tube(
                    bent(
                        [(-w * 0.38, -0.02, 0.46), (-w * 0.38, -0.07, 0.46), (-w * 0.38, -0.07, 0.68), (-w * 0.38, -0.02, 0.68)], 0.025, 4
                    ),
                    0.014,
                    "#c4bcb4",
                    sides=8,
                )


def ways(m):
    m.aisle((DOOR, 0.6, DECK), (DOOR, 0.24, DECK), (DOOR, 0.06, DECK / 2), (DOOR, -0.22), (-1.0, -0.5), (-1.2, -0.95), (-1.2, -1.42))
    # Before the sofas and between the tables. A waiter who stands before a guest leaves room to pass.
    m.side_way("sofa", (-0.6, 1.5, DECK), (-1.2, 1.53, DECK), (-1.62, 1.53, DECK), (-2.04, 1.53, DECK))
    m.side_way("news", (-0.6, 0.48, DECK), (-1.2, 0.41, DECK), (-2.12, 0.46, DECK), (-2.26, 0.85, DECK))
    m.side_way("lounge", (0.6, -0.22), (1.46, -0.2), (1.51, -0.58), (1.51, -1.0), (1.51, -1.42))
    m.side_way("armchair", (0.2, -0.24), (0.26, -0.95))
    m.side_way("cart", (1.3, -0.19), (2.1, -0.06), (2.36, -0.2), (2.36, -1.42), (2.82, -1.44))
    m.side_way("chess", (-1.0, -0.72), (-0.86, -1.0), (-0.84, -1.42))
    m.side_way("stools", (-1.45, -1.12), (-1.7, -1.36))


def build(m):
    walls(m)
    window(m)
    doorway(m)
    stairwell(m)
    floor(m)
    deck(m)
    rugs(m)
    ways(m)
    coffee_bar(m)
    sitting_corner(m)
    lounge(m)
    for x, y, pieces, game in ((-1.2, -1.86, chess_piece, "chess"), (2.66, -1.88, checkers_piece, "checkers")):
        with m.at(x, y):
            game_table(m, pieces, game)
    stand(m)
    fruit_on_the_floor(m)
    stand_sign(m)
    left_wall(m)
    sacks(m)
    right_wall(m)
    with m.at(-1.66, -0.5):
        d.chat(m)
