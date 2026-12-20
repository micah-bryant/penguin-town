"""Down in the mine: an ice cave with a wooden deck, a red shed with stairs, and a cart on rails."""

import math

import decor as d
import furniture as f
from furniture import D, H, W
from models.pet import fluffball

ROCK, ROCK_DARK, ROCK_LIGHT = "#4a5878", "#333e5a", "#6a7a9e"
ICE, SNOW, STONE = "#3c6cc0", "#f2f7ff", "#5d606a"
PLANK = ("#a98450", "#b8925a", "#98743f")
OLD = ("#8f7a5c", "#8a5f3c", "#a0805a", "#7d5a4c", "#8a7a5a")
LOG, LOG_END, AMBER = "#7a4a34", "#dcc4a0", "#f0a83c"
SHED, SHED_DARK, SHED_ROOF = "#9a4650", "#5a2630", "#8a4a62"
DECK = 0.16


def boulder(m, r, seed=0, gem=None):
    m.lathe(
        [(r, 0), (r * 1.05, r * 0.4), (r * 0.7, r * 0.95), (0, r * 1.15)],
        lambda face: ROCK_LIGHT if face.normal.z > 0.55 else ROCK,
        sides=6 + seed % 2,
        smooth=False,
    )
    if gem:
        for k in range(3):
            a = -1.9 + k * 0.5 + seed
            with m.at(r * 0.85 * math.cos(a), r * 0.85 * math.sin(a), r * (0.45 + 0.16 * k), lean=30 * math.cos(a), tilt=-30 * math.sin(a)):
                m.lathe([(0.02, -0.02), (0.05, 0.05), (0, 0.15)], gem, sides=5, smooth=False, material="glow")


def log_post(m, h, r=0.11):
    m.cyl(r, h, LOG, sides=9)
    with m.at(z=h):
        m.cyl(r * 1.08, 0.03, LOG_END, sides=9)


def snow_edge(m, length, seed=0):
    """Thick snow along the top of a wall, with drips and icicles below it. Along X, centered on the origin."""
    count = round(length / 0.32)
    points = [
        (-length / 2 + length * k / count, -0.06 + 0.04 * math.sin(k * 1.9 + seed), 0.03 * math.sin(k * 2.6 + seed))
        for k in range(count + 1)
    ]
    m.tube(points, 0.11, SNOW, sides=6)
    for k in range(count * 2):
        x = -length / 2 + length * (k + 0.5) / count / 2
        with m.at(x, -0.1, -0.04), m.at(tilt=180):
            m.lathe(
                [(0.035 + 0.02 * (k % 2), 0), (0, 0.12 + 0.11 * abs(math.sin(k * 1.7 + seed)))],
                (SNOW, "#cfe4fa")[k % 2],
                sides=5,
                smooth=False,
            )


def cart(m):
    """A riveted tub on four wheels. Runs along X."""
    with m.at(z=0.2):
        m.box(0.5, 0.36, 0.36, "#7c8494", top=(1.45, 1.35))
        with m.at(z=0.36):
            m.box(0.8, 0.56, 0.05, "#9aa2b2")
            with m.at(z=0.046):
                m.box(0.66, 0.42, 0.008, "#2a3040")
    for s in (-1, 1):
        with m.at(0, s * 0.25, 0.2):
            m.slab([(-0.16, 0), (0.16, 0), (0.03, 0.26), (-0.03, 0.26)], 0.03, "#9aa2b2", back_face=True)
        for x in (-0.22, 0.22):
            with m.at(x, s * 0.25 + 0.02, 0.15, tilt=90):
                m.cyl(0.11, 0.04, "#5a6070", sides=12)
                with m.at(z=-0.005):
                    m.cyl(0.04, 0.055, "#c4cad6", sides=8)


def shed(m):
    """Around the way in, with stairs going up inside."""
    for s in (-1, 1):
        with m.at(s * 0.64, 1.86):
            m.box(0.16, 0.68, 1.2, SHED)
        with m.at(s * 0.42, 1.8, 1.36, lean=s * 27):
            m.box(1.12, 0.9, 0.07, SHED_ROOF)
            for k in range(3):
                with m.at((k - 1) * 0.36, 0, 0.07):
                    m.box(0.03, 0.9, 0.015, "#a86478")
    with m.at(0, 1.8, 1.6):
        m.box(0.2, 0.92, 0.08, SHED)
    with m.at(0, 2.1, 1.2):
        m.slab([(-0.6, 0), (0.6, 0), (0, 0.32)], 0.04, SHED_DARK)
    for k in range(5):
        with m.at(-0.33, 2.28 + k * 0.13, DECK + 0.1 + k * 0.17):
            m.box(0.36, 0.17, 0.04, PLANK[k % 3])
    m.tube([(-0.14, 2.22, DECK), (-0.14, 2.22, 0.55), (-0.14, 2.8, 1.25)], 0.025, "#c98a4a", sides=5)
    with m.at(0.43, 1.86, DECK, lean=10):
        d.pickaxe(m)
    with m.at(0.3, 1.66, DECK, lean=-14):  # a shovel
        m.cyl(0.018, 0.46, f.WOOD_LIGHT, sides=5)
        with m.at(0, 0, 0.0):
            m.box(0.15, 0.03, 0.17, "#b9c0cc", bevel=0.01)


def build(m):
    f.floor(m, ("#7896c0",), tile=W)
    f.walls(m, STONE, ICE, door=(0.0, 1.05, 1.15), side=ICE, skirting=0.02, step=DECK, hall=SHED_DARK)
    m.aisle((0, 1.15, DECK), (-0.2, 0.35), (-0.9, -0.45), (-1.1, -1.35), (0.6, -1.3), (1.2, -0.35))
    for x, y, rx, ry in ((-0.6, -0.4, 1.7, 1.0), (0.2, -0.9, 1.1, 0.6)):  # lighter ground
        with m.at(x, y, 0.002):
            m.sheet(
                [[(s * rx * math.cos(a), ry * math.sin(a), 0) for s in (-1, 1)] for a in (math.pi * (k / 10 - 0.5) for k in range(1, 10))],
                "#87a6cc",
            )
    with m.at(0, D / 2, H):
        snow_edge(m, W)
    for s in (-1, 1):
        with m.at(s * W / 2, 0, H, turn=-s * 90):
            snow_edge(m, D, 2 + s)
    for x, w, color in ((-2.75, 0.9, ICE), (-1.0, 0.5, "#6c6f79"), (1.15, 0.6, "#4c4f59"), (1.9, 0.5, "#6c6f79"), (2.85, 0.7, "#4c4f59")):
        with m.at(x, D / 2 - 0.015):  # folds in the rock
            m.slab([(-w / 2, 0), (w / 2, 0), (w * 0.36, H), (-w * 0.42, H)], 0.015, color)

    # The deck at the back, with two wide steps and logs at its corners.
    with m.at(-0.78, 1.52):
        f.platform(m, 3.3, 1.36, DECK, PLANK[0], LOG, planks=PLANK)
    for k in range(2):
        with m.at(-0.45, 0.76 - k * 0.15):
            m.box(1.55, 0.15, DECK * (2 - k) / 3, (PLANK[1], PLANK[0])[k])
    for x in (-2.4, -1.28, 0.38, 0.88):
        with m.at(x, 0.84):
            log_post(m, 0.3)
    shed(m)

    # On the deck: a desk with a telephone under a board, and a lantern on a barrel.
    with m.at(-1.75, 1.45, DECK):
        f.table(m, 0.9, 0.4, f.WOOD, leg=f.WOOD_DARK)
        with m.at(-0.2, 0, f.TABLE):
            f.telephone(m)
        with m.at(0.2, 0, f.TABLE, turn=10):
            m.box(0.18, 0.14, 0.01, f.PAPER)
    m.spot("call", -1.75, 1.08, DECK, turn=180)
    with m.at(-1.75, D / 2, 1.2):
        f.frame(m, 1.15, 0.66, f.WOOD_DARK, "#a8987a")
        for x, z, color, lean in (
            (-0.32, -0.06, "#3f8fd0", 12),
            (-0.02, 0.1, "#7a7fa8", -4),
            (0.3, 0.02, "#4fc8d8", 6),
            (0.34, 0.22, "#c8443a", 0),
        ):
            with m.at(x, -0.05, z - 0.08, lean=lean):
                m.box(0.18 if z < 0.2 else 0.1, 0.008, 0.17 if z < 0.2 else 0.09, "#f4f4f0")
                with m.at(0, -0.006, 0.02):
                    m.box(0.13 if z < 0.2 else 0.07, 0.006, 0.12 if z < 0.2 else 0.05, color)
    with m.at(-0.98, 1.82, DECK):
        d.barrel(m)
        with m.at(z=0.34), m.at(scale=1.25):
            d.lantern(m)
    with m.at(-2.2, 1.12, DECK):  # a gray pet in its bed
        m.ring(0.17, 0.06, "#6a6c74")
        with m.at(z=0.03), m.at(scale=1.05):
            fluffball(m, "#4a4c56")
    with m.at(-2.65, 0.75, turn=12):  # first aid
        m.box(0.34, 0.2, 0.24, "#c8323a", bevel=0.02)
        for w, h in ((0.16, 0.05), (0.05, 0.16)):
            with m.at(0, -0.102, 0.12 - h / 2):
                m.box(w, 0.01, h, "#d8d8dc")
        m.tube([(-0.07, 0, 0.24), (-0.05, 0, 0.3), (0.05, 0, 0.3), (0.07, 0, 0.24)], 0.014, "#6a6c74", sides=5)
    with m.at(-1.8, 1.95, H - 0.14):
        f.sign(m, "DIG TEAM", 1.0, 0.32, "#8d99a6", "#f4f9ff", border="#3a3a40")
        for s in (-1, 1):
            for k in range(3):
                with m.at(s * 0.56, -0.04, -0.1 + k * 0.1, lean=30):
                    m.box(0.1, 0.02, 0.04, "#f2cf2e")
    with m.at(-1.05, 2.0, H - 0.12):  # a helmet with a lamp on it
        m.ball(0.17, "#d9402a", scale=(0.95, 0.5, 1.1), sides=10)
        with m.at(0, -0.08, 0.02):
            m.ball(0.06, "#ffe27a", scale=(1, 0.5, 1), sides=8, material="glow")

    # The ice cave on the left, the way to the pool.
    with m.at(-W / 2 + 0.02, -0.5, turn=90):
        arch = [(0.52 * math.cos(a), 0.92 + 0.46 * math.sin(a)) for a in (math.pi * k / 8 for k in range(9))]
        m.slab([(-0.52, 0), (0.52, 0), *arch], 0.02, "#16286a")
        with m.at(0, -0.012):
            m.slab([(-0.3, 0), (0.44, 0), (0.36, 0.8), (0.06, 1.2), (-0.16, 0.8)], 0.01, "#0f1c4c")
        for x, w, color in ((-0.4, 0.14, "#5f88d8"), (0.42, 0.12, "#4a74c8")):  # folds of ice
            with m.at(x, -0.03):
                m.slab([(-w / 2, 0), (w / 2, 0), (w * 0.3, 1.05), (-w * 0.2, 1.1)], 0.03, color)
        edge = [
            (-0.62, 0.0, 0),
            (-0.58, -0.04, 0.5),
            *((x * 1.13, -0.03 - 0.02 * (k % 2), z + 0.03) for k, (x, z) in enumerate(arch[::-1])),
        ]
        m.tube([*edge, (0.57, -0.04, 0.5), (0.63, 0, 0)], 0.08, SNOW, sides=6)
        with m.at(0, -0.07, 1.34):
            d.icicles(m, 0.9)
        m.spot("door", 0, -0.1, 0.62)
    with m.at(-2.55, 1.35, H - 0.62):  # a blue lantern on a chain
        for k in range(5):
            with m.at(0, 0, 0.24 + k * 0.08, turn=90 * (k % 2)):
                m.box(0.05, 0.02, 0.07, "#4a4f6a")
        with m.at(scale=1.3):
            d.lantern(m)

    # Planks across the floor.
    for i, (x, y, turn) in enumerate(((-0.75, 0.1, 14), (-0.35, -0.25, 18), (0.3, -0.35, 8), (0.5, -0.85, 22), (0.95, -1.1, 30))):
        with m.at(x, y, 0.001 * i, turn=turn):
            m.box(0.92, 0.17, 0.025, OLD[i])
    with m.at(-0.15, -0.72, turn=20):
        m.box(0.3, 0.17, 0.025, OLD[2])

    # The tunnel, and the cart on rails that run into it.
    with m.at(2.5, D / 2 - 0.02):
        m.slab([(-0.5, 0), (0.5, 0), (0.5, 0.8), (0.28, 1.1), (-0.28, 1.1), (-0.5, 0.8)], 0.02, "#14161f")
        for s in (-1, 1):
            with m.at(s * 0.55, -0.06):
                m.box(0.12, 0.14, 1.1, f.WOOD)
        for x, lean in ((-0.75, 24), (0.62, -30), (0.5, 40)):
            with m.at(x, -0.08, 0.1, lean=lean):
                m.box(0.08, 0.06, 1.2, f.WOOD_LIGHT)
    with m.at(2.12, 1.25, turn=68):
        for s in (-1, 1):
            with m.at(0.15, s * 0.2, 0.04):
                m.box(2.0, 0.05, 0.045, "#9aa2b2")
        for i in range(7):
            with m.at(-0.75 + i * 0.3, 0):
                m.box(0.13, 0.66, 0.035, OLD[i % 5])
        with m.at(-0.35):
            cart(m)
    for x in (1.28, 3.0):
        with m.at(x, 1.5):
            log_post(m, H - 0.3, 0.07)
    with m.at(2.1, 1.42, H - 0.28, lean=3):
        f.sign(m, "CART RIDES", 1.5, 0.34, "#8a5f3c", "#fff2d0", border=f.WOOD_DARK)
    with m.at(2.75, 1.55, H - 0.04), m.at(scale=2.4):
        d.lantern(m)
    with m.at(1.75, 1.45, H - 0.06, turn=-14), m.at(scale=0.45):
        cart(m)
        with m.at(0, 0, 0.55), m.at(scale=1.4):
            m.ball(0.16, "#f0922e", scale=(1, 1, 1.2), sides=8)
            with m.at(0, -0.14, 0.02):
                m.ball(0.05, "#ffd24a", scale=(1.4, 1, 0.6), sides=6)
    with m.at(W / 2 - 0.5, 0.52, 0.82, turn=-48):  # what they dig for
        f.frame(m, 0.8, 0.72, f.WOOD_LIGHT, "#4a4838")
        for x, z, w, h, color in (
            (0, -0.04, 0.4, 0.12, ROCK_LIGHT),
            (0.02, 0.12, 0.34, 0.12, AMBER),
            (-0.2, 0.02, 0.14, 0.08, AMBER),
            (0.2, 0.0, 0.12, 0.08, AMBER),
        ):
            with m.at(x, -0.05, z):
                m.box(w, 0.03, h, color, bevel=0.01)
        with m.at(0, -0.05, -0.2):
            m.slab([(-0.22, -0.025), (0.1, -0.025), (0.1, -0.07), (0.24, 0), (0.1, 0.07), (0.1, 0.025), (-0.22, 0.025)], 0.01, "#ffffff")
    with m.at(W / 2 - 0.42, 0.56):
        m.cyl(0.04, 0.5, f.WOOD_LIGHT, sides=6)

    # A second deck at the front right, with long steps along its side.
    with m.at(2.35, -1.5):
        f.platform(m, 1.5, 1.2, 0.2, "#c9a04a", LOG, planks=("#d0a850", "#c09640", "#b88a48"))
        for k in range(2):
            with m.at(-0.84 - k * 0.17):
                m.box(0.17, 1.3 + k * 0.06, 0.2 * (2 - k) / 3, (PLANK[1], PLANK[0])[k])
        for x, y in ((-0.72, 0.6), (-0.72, -0.6), (0.2, -0.62), (0.7, 0.62)):
            with m.at(x, y):
                log_post(m, 0.34)
        with m.at(0.66, -0.5):  # the end of a thick beam
            m.box(0.3, 0.26, 0.72, "#5a4238")
            with m.at(z=0.72):
                m.box(0.4, 0.34, 0.1, "#c0b49c")
    for x in (1.95, 2.5):
        m.spot("sit", x, -1.02, 0.2, turn=180)

    # Boulders, most of them at the front left, with amber to dig out of some.
    for i, (x, y, r, turn) in enumerate(
        ((-2.35, -1.62, 0.5, 90), (2.55, -0.3, 0.36, -90), (-1.62, -1.85, 0.3, 90), (0.35, -1.9, 0.24, 90), (-2.85, -1.2, 0.44, 0))
    ):
        with m.at(x, y):
            boulder(m, r, i, AMBER if turn else None)
        if turn:
            a = math.radians(turn)
            m.spot("mine", x + math.sin(a) * (r + 0.3), y + 0.05, turn=-turn)
    for x, y, r in (
        (-2.85, -1.85, 0.5),
        (-2.95, 0.3, 0.2),
        (-2.35, 0.5, 0.14),
        (1.2, 1.95, 0.26),
        (1.05, 1.5, 0.18),
        (2.95, 0.05, 0.28),
        (2.95, 1.9, 0.24),
    ):
        with m.at(x, y):
            boulder(m, r, round(x * 10))
    for x, y, r in ((-1.25, -1.3, 0.1), (-1.5, -1.1, 0.07), (-2.2, 0.55, 0.08), (0.5, 0.35, 0.05), (1.1, 0.2, 0.06), (-0.3, -1.9, 0.07)):
        with m.at(x, y):
            boulder(m, r, 1)
    with m.at(-2.05, -0.95, lean=-25):
        d.pickaxe(m)
    for x, y in ((0.75, 0.3), (-0.4, -1.5)):
        with m.at(x, y):
            d.chat(m)
