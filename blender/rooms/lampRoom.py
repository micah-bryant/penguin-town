"""The top of the lighthouse: a great lamp in the middle, the sea all around, and a keeper's corner."""

import math

import decor as d
import furniture as f
from furniture import D, W

WHITE, NAVY, TEAL = "#eef2ee", "#23395c", "#3f8f94"
SEA, SKY = "#4f9fc4", "#bfe9f6"
PLANKS = ("#b98a5c", "#c79a6a", "#ad7f52")


def sea_window(m, w, boat=False):
    """A wide pane with the sea in its lower half."""
    m.window(w, 1.0, NAVY, pane=SKY, bars=(0, 0), border=0.06)
    with m.at(0, -0.06, 0.05):
        m.box(w - 0.04, 0.01, 0.36, SEA, material="glow")
    for i, x in enumerate((-0.28, 0.05, 0.3)):
        with m.at(x * w, -0.07, 0.12 + 0.09 * (i % 2)):
            m.box(0.2, 0.01, 0.02, "#d9f2f8")
    if not boat:
        return
    with m.at(w * 0.16, -0.07, 0.41):
        m.slab([(0, 0.04), (0.16, 0.04), (0, 0.28)], 0.01, "#ffffff")
        m.slab([(-0.06, 0), (0.14, 0), (0.18, 0.04), (-0.1, 0.04)], 0.01, "#c8553d")


def lamp(m):
    """A glass light with brass bands, on a foot."""
    m.lathe([(0.5, 0), (0.5, 0.08), (0.28, 0.13), (0.2, 0.3), (0.36, 0.36), (0, 0.36)], NAVY, sides=20)
    with m.at(z=0.36, scale=0.75):
        m.lathe([(0.34, 0), (0.42, 0.22), (0.46, 0.5), (0.42, 0.78), (0.34, 1.0), (0, 1.0)], "#fff0a8", sides=16, material="glow")
        for z, r in ((0.0, 0.34), (0.22, 0.42), (0.5, 0.46), (0.78, 0.42)):
            with m.at(z=z):
                m.lathe([(r - 0.03, -0.03), (r + 0.025, -0.03), (r + 0.025, 0.03), (r - 0.03, 0.03)], f.GOLD, sides=16)
        with m.at(z=1.0):
            m.lathe([(0.44, 0), (0.4, 0.08), (0.1, 0.24), (0, 0.24)], NAVY, sides=16)
            with m.at(z=0.27):
                m.ball(0.07, f.GOLD, sides=10)


def telescope(m, color):
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        m.tube([(0, 0, 0.34), (0.16 * math.cos(a), 0.16 * math.sin(a), 0)], 0.014, f.WOOD, sides=5)
    with m.at(0, 0, 0.38, tilt=-50), m.at(z=-0.22):
        m.cyl(0.04, 0.5, color, top=0.065, sides=10)


def build(m):
    f.floor(m, PLANKS, tile=0.32, planks=True)
    f.walls(m, WHITE, NAVY, door=(-2.55, 0.6, 1.2), side=WHITE, hall=NAVY)
    m.aisle((-2.45, 1.0), (-1.7, 0.45), (-1.35, -0.6), (-0.3, -1.35), (1.3, -1.1), (1.7, 0.5), (0.3, 1.45))
    m.spot("door", -2.55, 2.0, 0.6)

    # Windows on three sides, with a blue band below them.
    for x, w in ((-1.2, 1.1), (0.3, 1.5), (2.0, 1.5)):
        with m.at(x, D / 2, 0.62):
            sea_window(m, w, boat=x == 2.0)
    for s in (-1, 1):
        for y in (-1.15, 0.65):
            with m.at(s * W / 2, y, 0.62, turn=-s * 90):
                sea_window(m, 1.4, boat=s * y > 0.6)
        with m.at(s * (W / 2 - 0.02), 0, 0.4):
            m.box(0.03, D, 0.1, TEAL)
    with m.at(0.6, D / 2 - 0.02, 0.4):
        m.box(5.2, 0.03, 0.1, TEAL)

    # The lamp on a round carpet, with a rail around it.
    f.rug(m, 1.15, 0.9, NAVY, TEAL)
    with m.at(z=0.01):
        lamp(m)
    ring = [(0.85 * math.cos(a), 0.66 * math.sin(a), 0) for a in (math.radians(30 * k) for k in range(13))]
    f.rail(m, ring, f.GOLD, h=0.24)

    # Telescopes at the windows.
    for x, y, turn, color in ((-1.2, 1.75, 0, f.GOLD), (2.0, 1.75, 0, TEAL), (2.75, 0.65, -90, "#c8553d")):
        with m.at(x, y, turn=turn):
            telescope(m, color)
            m.spot("lookout", 0, -0.32, turn=180)

    # The keeper's desk with a chart, a lantern and the logbook.
    with m.at(-2.5, -1.2, turn=90):
        f.table(m, 1.3, 0.5, f.WOOD, leg=f.WOOD_DARK)
        with m.at(-0.2, 0, f.TABLE):
            m.box(0.6, 0.38, 0.01, "#e6f0d8")
            for k, (x, y) in enumerate(((-0.2, -0.08), (-0.05, 0.06), (0.12, -0.02), (0.22, 0.11))):
                with m.at(x, y, 0.012):
                    m.cyl(0.02, 0.006, "#c8553d" if k == 3 else NAVY, sides=8)
        with m.at(0.42, 0.08, f.TABLE):
            d.lantern(m)
        with m.at(0.3, -0.12, f.TABLE, turn=12):
            m.box(0.2, 0.15, 0.03, NAVY)
        for x in (-0.28, 0.25):
            with m.at(x, -0.42, turn=180):
                f.chair(m, TEAL, "study")

    # A warm corner with a stove, an armchair and a hot drink.
    with m.at(2.55, -1.6, turn=-40):
        m.lathe([(0.26, 0), (0.28, 0.06), (0.28, 0.5), (0.2, 0.58), (0, 0.6)], "#3a4450", sides=14)
        with m.at(0, -0.27, 0.18):
            m.box(0.24, 0.04, 0.2, "#ffab4a", material="glow")
        with m.at(0, 0.06, 0.55):
            m.cyl(0.06, 1.3, "#3a4450", sides=8)
    for x, y, turn, kind, color, dark in ((1.5, -1.75, 165, "drink", "#c8553d", "#933a28"), (0.55, -1.85, 195, "read", TEAL, "#2b6468")):
        with m.at(x, y, turn=turn):
            f.sofa(m, 1, color, kind, dark=dark, wood=f.WOOD)
    with m.at(1.02, -1.8):
        f.round_table(m, 0.17, f.WOOD_LIGHT, leg=f.WOOD_DARK)
        with m.at(z=f.TABLE):
            f.cup(m, TEAL)

    # What a keeper needs: oil cans, rope, flags, a barometer, books and plants.
    for x, y, color in ((-2.9, 0.9, "#c8553d"), (-2.65, 0.75, f.GOLD), (-2.92, 0.62, TEAL)):
        with m.at(x, y):
            m.lathe([(0.1, 0), (0.1, 0.16), (0.03, 0.24), (0.03, 0.29), (0, 0.29)], color, sides=10)
            m.tube([(0.08, 0, 0.1), (0.2, 0, 0.22), (0.23, 0, 0.3)], 0.014, color, sides=6)
            m.tube([(-0.09, 0, 0.05), (-0.18, 0, 0.12), (-0.15, 0, 0.22), (-0.04, 0, 0.23)], 0.014, color, sides=6)
    with m.at(-1.6, -1.8):
        d.rope(m)
    with m.at(-1.2, -1.9, turn=20):
        d.book_pile(m, (NAVY, TEAL, "#c8553d"), 4)
    with m.at(-0.75, -1.85):
        d.barrel(m, f.WOOD)
    with m.at(-1.98, D / 2, 1.35):
        d.clock(m, 0.14, f.GOLD)
    d.bunting(m, (-3.1, 2.05, 1.8), (3.1, 2.05, 1.8), ("#c8553d", "#f5d35a", TEAL, "#ffffff", NAVY))
    for x, y in ((2.95, 1.9), (-1.95, 1.95)):
        with m.at(x, y):
            d.fern(m, 0.32, pot=TEAL)
    with m.at(1.1, 1.5):
        d.chat(m)
