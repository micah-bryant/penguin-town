"""Down in the mine: blue rock, a wooden hut with stairs, a cart on rails and gems to dig for."""

import math

import decor as d
import furniture as f
from furniture import D, H, W

ROCK, ROCK_DARK, ROCK_LIGHT = "#4a5878", "#333e5a", "#66769a"
PLANK = ("#8a5f3c", "#9c6e48", "#7a5233")
GEMS = ("#f0a83c", "#5fe0f0", "#f07ad0", "#8af07a")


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


def build(m):
    f.floor(m, ("#7088b4",), tile=W)
    f.walls(m, ROCK_DARK, ROCK, door=(0.0, 0.7, 1.05), skirting=0.02)
    m.aisle((0, 1.0), (0, 0.25), (-1.4, -0.3), (-1.2, -1.3), (0.9, -1.2), (1.5, -0.3))
    with m.at(0.0, -1.8):  # where somebody is digging
        f.rug(m, 0.62, 0.3, "#6b554c")

    # Rough rock along the walls and icicles above.
    for i in range(11):
        x = -3.0 + i * 0.6
        if abs(x) > 0.9 and abs(x - 2.4) > 0.7:
            with m.at(x, D / 2 - 0.1, turn=i * 40):
                boulder(m, 0.4 + (0.16 * (i % 3) if x < 0 else 0), i)
        with m.at(x, D / 2 - 0.1, H), m.at(tilt=180):
            m.lathe([(0.07, 0), (0, 0.25 + 0.15 * (i % 3))], "#d4ecfa", sides=5, smooth=False)
    for s in (-1, 1):
        for i in range(0 if s < 0 else 1, 4):
            with m.at(s * (W / 2 - 0.08), 1.5 - i * 0.95, turn=i * 55):
                boulder(m, 0.38 + 0.14 * (i % 2), i)

    # The hut over the entrance.
    for s in (-1, 1):
        with m.at(s * 0.55, 1.85):
            m.box(0.12, 0.7, 1.15, "#8a3f48")
        with m.at(s * 0.36, 1.82, 1.3, lean=s * 26):
            m.box(0.98, 0.85, 0.06, "#a04a54")
    with m.at(0, 1.82, 1.5):
        m.box(0.16, 0.87, 0.07, "#8a3f48")
    with m.at(0, 1.5):
        f.platform(m, 1.7, 0.7, 0.02, PLANK[1], PLANK[0], planks=PLANK)
    for i in range(6):
        with m.at(-0.15 + 0.1 * math.sin(i * 2), 0.9 - i * 0.2, 0.02 + 0.002 * i, turn=8 * math.sin(i * 3)):
            m.box(1.0, 0.16, 0.02, PLANK[i % 3])
    for i in range(8):  # a boardwalk to the cart
        with m.at(0.62 + i * 0.19, 0.42 + 0.02 * (i % 2), 0.002 * i, turn=4 * math.sin(i * 3)):
            m.box(0.16, 0.66, 0.02, PLANK[(i + 1) % 3])
    loose = ((-1.35, -0.75, 25), (-1.15, -1.0, 40), (0.55, -0.75, -20), (0.95, -0.95, -50), (1.25, -1.3, 10), (-1.75, 0.35, -30))
    for i, (x, y, turn) in enumerate(loose):
        with m.at(x, y, turn=turn):
            m.box(0.72, 0.15, 0.02, PLANK[i % 3])

    # Left: a desk with a telephone, a board and a lantern on a barrel.
    with m.at(-1.95, 1.35):
        f.table(m, 0.9, 0.4, f.WOOD, leg=f.WOOD_DARK)
        with m.at(-0.2, 0, f.TABLE):
            f.telephone(m)
        with m.at(0.2, 0, f.TABLE, turn=10):
            m.box(0.18, 0.14, 0.01, f.PAPER)
        with m.at(0, 0.3, 1.15):
            f.board(m, 1.1, 0.62, "#8a7660", f.PAPER, rows=3, trim=f.WOOD_DARK)
    m.spot("call", -1.95, 0.98, turn=180)
    with m.at(-1.1, 1.6):
        d.barrel(m)
        with m.at(z=0.34):
            d.lantern(m)
    with m.at(-1.4, 1.05, turn=15):  # hard hats
        f.crate(m, 0.3)
        for x, y in ((-0.07, 0.06), (0.08, 0.0), (-0.04, -0.08)):
            with m.at(x, y, 0.27):
                m.ball(0.085, "#e8761a", scale=(1, 1, 0.75), sides=8)
                m.cyl(0.105, 0.012, "#c75f10", sides=8)

    # The tunnel the rails come out of.
    with m.at(2.45, D / 2 - 0.02):
        m.slab([(-0.42, 0), (0.42, 0), (0.42, 0.7), (0.25, 0.95), (-0.25, 0.95), (-0.42, 0.7)], 0.02, "#14182a")
        for s in (-1, 1):
            with m.at(s * 0.46, -0.06):
                m.box(0.1, 0.12, 0.95, f.WOOD)
        with m.at(0, -0.06, 0.95):
            m.box(1.15, 0.14, 0.12, f.WOOD)

    # Right: the cart on its rails, under a sign.
    with m.at(2.28, 1.36, turn=76):
        for s in (-1, 1):
            with m.at(0, s * 0.2, 0.03):
                m.box(1.6, 0.04, 0.04, f.METAL)
        for i in range(5):
            with m.at(-0.6 + i * 0.3, 0):
                m.box(0.1, 0.62, 0.03, f.WOOD_DARK)
        with m.at(-0.15, 0, 0.14):
            m.box(0.62, 0.44, 0.34, "#6c7484", top=(1.25, 1.2))
            with m.at(z=0.34):
                m.box(0.8, 0.55, 0.04, "#8a94a6")
                with m.at(z=0.036):
                    m.box(0.68, 0.43, 0.008, "#2a3040")
            for i in range(4):
                with m.at(-0.22 + i * 0.15, 0.05 * (-1) ** i, 0.375):
                    m.ball(0.08, GEMS[i], sides=6, material="glow")
        for x in (-0.38, 0.08):
            for s in (-1, 1):
                with m.at(x, s * 0.22, 0.1, tilt=90):
                    m.cyl(0.09, 0.04, f.METAL_DARK, sides=10)
    with m.at(2.05, 1.22, H + 0.1):
        f.sign(m, "CART RIDES", 1.4, 0.32, "#8a5f3c", "#fff2d0", border=f.WOOD_DARK)

    # Rocks with gems to dig out.
    for i, (x, y, r, turn) in enumerate(
        ((-2.55, 0.1, 0.42, 90), (-2.45, -1.35, 0.48, 90), (2.45, -0.45, 0.46, -90), (2.35, -1.6, 0.5, -90), (0.1, -1.8, 0.3, 0))
    ):
        with m.at(x, y):
            boulder(m, r, i, GEMS[i % 4])
        a = math.radians(turn)
        if turn:
            m.spot("mine", x + math.sin(a) * (r + 0.3), y + 0.05, turn=-turn)
    m.spot("mine", -0.5, -1.75, turn=75)
    with m.at(-0.85, 0.55):
        f.crate(m, 0.36)
    m.spot("sit", -0.85, 0.53, 0.22)

    # Timber holding up the roof, with lanterns on it and a sign.
    for x in (-3.05, 3.05):
        with m.at(x, 1.35):
            m.box(0.16, 0.16, H, f.WOOD)
    with m.at(0, 1.35, H - 0.02):
        m.box(6.4, 0.18, 0.16, f.WOOD)
    for x in (-2.3, -1.15, 1.3, 2.75):
        with m.at(x, 1.35, H - 0.42):
            m.cyl(0.006, 0.4, f.METAL_DARK, sides=4)
            d.lantern(m)
    with m.at(-1.95, 1.22, H + 0.1):
        f.sign(m, "DIG TEAM", 1.15, 0.32, "#8d99a6", "#f4f9ff", border="#e8b424")
    # Tools left standing around, and what they dug up on a board.
    for x, y, lean in ((-0.72, 1.45, -12), (0.74, 1.4, 14), (-2.2, -0.55, -25), (2.05, 0.35, 18)):
        with m.at(x, y, lean=lean):
            d.pickaxe(m)
    with m.at(W / 2 - 0.45, 0.55, 1.05, turn=-70):
        f.frame(m, 0.85, 0.6, f.WOOD_DARK, "#4a5238")
        for i in range(6):
            with m.at(-0.25 + 0.25 * (i % 3), -0.07, 0.12 - 0.25 * (i // 3)):
                m.ball(0.07, GEMS[i % 4], scale=(1.2, 0.6, 0.8), sides=6, material="glow")
    with m.at(-2.42, 0.98, turn=15):
        m.box(0.3, 0.2, 0.22, "#c8323a", bevel=0.02)
        for w, h in ((0.14, 0.04), (0.04, 0.14)):
            with m.at(0, -0.102, 0.11 - h / 2):
                m.box(w, 0.01, h, "#ffffff")
    with m.at(1.45, 1.75):
        d.barrel(m)
    with m.at(1.45, 1.25):
        d.rope(m)
    with m.at(1.1, 1.1):
        d.bucket(m)
    with m.at(-1.75, -1.98):
        d.barrel(m, "#7a4a2c")
    with m.at(1.5, -1.95, turn=20):
        f.crate(m, 0.42)
        with m.at(z=0.25):
            f.fruit(m, 0.36, GEMS)
    # Crystals growing in the corners, and gravel.
    for x, y, color in ((-2.9, 1.75, GEMS[1]), (2.95, 1.0, GEMS[2]), (-2.95, -1.95, GEMS[3]), (2.95, -0.95, GEMS[1])):
        for i in range(5):
            a = i * 1.4
            with m.at(x + 0.13 * math.cos(a), y + 0.13 * math.sin(a), lean=14 * math.cos(a), tilt=-14 * math.sin(a)):
                m.lathe([(0.04, 0), (0.06, 0.2 + 0.07 * (i % 3)), (0, 0.34 + 0.1 * (i % 3))], color, sides=5, smooth=False, material="glow")
    for i in range(14):
        with m.at(-2.2 + (i * 0.83) % 4.6, -2.05 + (i * 0.47) % 0.5 if i % 2 else 0.55 + (i * 0.31) % 0.4, turn=i * 50):
            boulder(m, 0.05 + 0.02 * (i % 3), i)
    for x, y in ((0.75, 0.35), (-0.6, -0.75)):
        with m.at(x, y):
            d.chat(m)
