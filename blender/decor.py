"""Small things that make a room look lived in: pictures, boxes, bottles, plants and lamps."""

import math
from random import Random

import furniture as f
import plants
from mathutils import Vector
from rough import mixed

CARTON = ("#c99a62", "#b88a54", "#d6ac78")


# --- on walls, facing -Y and centered on the origin unless it says otherwise ---


def poster(m, w, h, sky, kind="hills", border=f.GOLD, color="#3f78c4"):
    """A framed picture: "hills", "fish", "boat" or the portrait of a "penguin"."""
    f.frame(m, w, h, border, sky)
    size = min(w, h) * 0.5
    with m.at(0, -0.05):
        if kind == "hills":
            for x, y, tall, shade in ((-0.2, 0.003, 0.7, "#7f9cc4"), (0.18, 0.004, 1.0, "#a9c0de")):
                with m.at(x * w, y, -h * 0.4):
                    m.slab([(-w * 0.26, 0), (w * 0.26, 0), (0, h * 0.6 * tall)], 0.012, shade)
            with m.at(w * 0.28, 0, h * 0.22):
                m.ball(size * 0.18, "#ffe27a", scale=(1, 0.2, 1), sides=10)
        elif kind == "fish":
            m.ball(size * 0.5, color, scale=(1.1, 0.12, 0.6), sides=12)
            m.slab([(size * 0.4, 0), (size * 0.8, -size * 0.3), (size * 0.8, size * 0.3)], 0.012, color)
        elif kind == "boat":
            with m.at(0, 0, -h * 0.28):
                m.slab([(-size * 0.5, 0), (size * 0.5, 0), (size * 0.75, size * 0.3), (-size * 0.7, size * 0.3)], 0.012, f.WOOD)
                m.slab([(-size * 0.45, size * 0.36), (size * 0.5, size * 0.36), (0, size * 1.1)], 0.012, f.PAPER)
        else:
            with m.at(0, 0, -h * 0.16):
                m.ball(size * 0.55, color, scale=(1, 0.14, 1.05), sides=14)
                with m.at(0, -size * 0.05, -size * 0.12):
                    m.ball(size * 0.36, "#ffffff", scale=(1, 0.14, 1), sides=12)
                with m.at(0, -size * 0.1, size * 0.16):
                    m.ball(size * 0.18, "#ee8d12", scale=(1.2, 0.3, 0.7), sides=8)


def clock(m, r=0.16, rim=f.WOOD_DARK):
    with m.at(tilt=90):
        m.cyl(r, 0.04, rim, sides=18)
        m.cyl(r * 0.84, 0.046, f.PAPER, sides=18)
    with m.at(0, -0.052):
        m.box(0.016, 0.008, r * 0.62, "#2c2c34")
        with m.at(lean=115):
            m.box(0.016, 0.008, r * 0.45, "#2c2c34")


def wall_lamp(m):
    with m.at(0, -0.06, -0.03):
        m.box(0.05, 0.12, 0.04, f.GOLD)
    with m.at(0, -0.12, 0.06):
        m.ball(0.075, "#ffe9a0", sides=10, material="glow")
        m.lamp(strength=1)
        with m.at(z=-0.09):
            m.lathe([(0.03, 0), (0.08, 0.05), (0, 0.04)], f.GOLD, sides=10)


def wall_shelf(m, w, colors):
    """One board with jars, boxes and balls on it."""
    with m.at(0, -0.08):
        m.box(w, 0.16, 0.03, f.WOOD)
        count = round(w / 0.15)
        for i in range(count):
            with m.at(-w / 2 + (i + 0.5) * w / count, 0, 0.03):
                color = colors[i % len(colors)]
                if i % 3 == 0:
                    jar(m, color)
                elif i % 3 == 1:
                    m.box(0.09, 0.09, 0.1 + 0.04 * (i % 2), color, bevel=0.008)
                else:
                    with m.at(z=0.05):
                        m.ball(0.05, color, sides=8)


def bunting(m, start, end, colors):
    """Little flags on a line that sags from one point to the other."""
    (x1, y1, z1), (x2, y2, z2) = start, end
    length = math.hypot(x2 - x1, y2 - y1)
    count = round(length / 0.2)

    def on_line(t):
        return x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, z1 + (z2 - z1) * t - 0.5 * t * (1 - t)

    m.tube([on_line(i / 8) for i in range(9)], 0.007, f.PAPER, sides=3)
    for i in range(count):
        with m.at(*on_line((i + 0.5) / count), turn=math.degrees(math.atan2(y2 - y1, x2 - x1))):
            m.slab([(-0.07, 0), (0, -0.16), (0.07, 0)], 0.01, colors[i % len(colors)], back_face=True)


def life_ring(m):
    """White with four red bands, and a rope around it."""
    with m.at(0, -0.04, tilt=90):
        m.ring(0.2, 0.06, "#f2f1ec")
        for k in range(4):
            around = [math.radians(k * 90 + t) for t in range(-20, 21, 8)]
            over = [(0.2 + 0.064 * math.cos(b), 0.06 + 0.064 * math.sin(b)) for b in (math.radians(v) for v in range(-30, 211, 30))]
            m.sheet([[(r * math.cos(a), r * math.sin(a), z) for a in around] for r, z in over], "#c8242a")
    line = [(0.285 * math.cos(a), -0.075 - 0.02 * math.cos(4 * a), 0.285 * math.sin(a)) for a in (math.tau * k / 24 for k in range(25))]
    m.tube(line, 0.011, "#d8b45a", sides=6)


# --- standing on the origin ---


def microphone(m):
    """On a stand as high as a penguin's beak."""
    m.cyl(0.07, 0.02, f.METAL_DARK, sides=10)
    m.cyl(0.012, 0.28, f.METAL, sides=5)
    with m.at(z=0.3):
        m.ball(0.04, "#2c2c34", sides=8)


def boot(m, color):
    """Its toe points toward -Y."""
    m.box(0.08, 0.2, 0.02, f.WOOD_DARK)
    with m.at(0, -0.035, 0.045):
        m.ball(0.045, color, scale=(0.85, 1.4, 0.8), sides=8)
    with m.at(0, 0.045, 0.02):
        m.lathe([(0.042, 0), (0.038, 0.11), (0.05, 0.13), (0.05, 0.17), (0, 0.16)], color, sides=8)


def hat(m, color):
    m.lathe([(0.12, 0), (0.12, 0.012), (0.065, 0.02), (0.06, 0.1), (0, 0.11)], color, sides=12)


def jar(m, color):
    m.cyl(0.043, 0.1, color, sides=9)
    with m.at(z=0.1):
        m.cyl(0.036, 0.02, "#e8dcc0", sides=9)


def bottles(m, count, colors, h=0.18, gap=0.09):
    """A row along X."""
    for i in range(count):
        with m.at((i - (count - 1) / 2) * gap, 0.015 * (-1) ** i):
            m.lathe(
                [(h * 0.19, 0), (h * 0.19, h * 0.55), (h * 0.07, h * 0.75), (h * 0.07, h), (0, h)],
                colors[i % len(colors)],
                sides=8,
            )


def boxes(m, colors=CARTON, size=0.28):
    """Three cartons in a careless pile."""
    for x, y, z, turn, scale in ((0, 0, 0, 8, 1), (size * 1.05, 0.03, 0, -14, 0.8), (size * 0.25, 0.01, size * 0.8, -20, 0.75)):
        with m.at(x, y, z, turn=turn):
            side = size * scale
            m.box(side, side * 0.85, side * 0.8, colors[int(z > 0) + (x > size)])
            with m.at(z=side * 0.8):
                m.box(side * 0.16, side * 0.86, 0.006, f.PAPER)


def barrel(m, color=f.WOOD):
    m.lathe([(0.13, 0), (0.16, 0.17), (0.13, 0.34), (0, 0.34)], color, sides=12)
    for z in (0.055, 0.25):
        with m.at(z=z):
            m.lathe([(0.149, 0), (0.152, 0.03)], f.METAL_DARK, sides=12)


def bucket(m, color="#8d99a6", r=0.1):
    m.lathe([(r * 0.8, 0), (r, r * 1.7), (r * 0.86, r * 1.7), (0, r * 1.4)], color, sides=12)
    m.tube([(-r, 0, r * 1.6), (-r * 0.6, 0, r * 2.4), (r * 0.6, 0, r * 2.4), (r, 0, r * 1.6)], 0.008, "#4a525c", sides=4)


def rope(m):
    """A coil lying on the floor."""
    for i, r in enumerate((0.16, 0.147, 0.157)):
        with m.at(0.01 * i, 0, 0.025 + i * 0.045):
            m.ring(r, 0.026, "#c9a868")


def fern(m, size=0.3, leaf="#3f8a4a", pot=None):
    """Long leaves that hang over, `size` long, in a pot if it has a color."""
    if pot:
        plants.pot(m, size * 0.4, pot)
    colors = (mixed(leaf, "#0c3a20", 0.45), mixed(leaf, "#8fd070", 0.12))
    with m.at(z=size * 0.5 if pot else 0), m.bent_by_walls():
        plants.fern(m, size * 1.08, tuple(range(11, 371, 40)), colors)
        plants.fern(m, size * 0.72, tuple(range(30, 390, 72)), colors, seed=1)


def flowers(m, colors, pot="#b8603f", h=0.22):
    """Five in a pot."""
    plants.pot(m, 0.066, pot)
    with m.at(z=0.08):
        for i in range(5):
            plants.flower(m, h - 0.04 + 0.03 * (i % 2), 0.045, colors[i % len(colors)], i * 72 + 20, 24 if i else 5, seed=i)


def papers(m, seed=0, is_written=False):
    """Three loose sheets lying about."""
    for i in range(3):
        a = i * 2.2 + seed
        with m.at(0.09 * math.cos(a), 0.07 * math.sin(a), 0.002 * i, turn=a * 50):
            m.box(0.12, 0.16, 0.004, (f.PAPER, "#dfe9f4", "#f4e6b0")[(i + seed) % 3])
            if is_written:
                written(m, 0.12, 0.16, 0.0046, seed + i)


def waste_basket(m, r, color, seed=0):
    """Full of paper that somebody has crumpled, with one ball beside it. `r` is its radius at the top."""
    luck = Random(seed)
    side = [(0, 0), (0.74, 0), (0.76, 0.1), (0.94, 1.75), (1, 1.78), (1, 1.9), (0.9, 1.9), (0.86, 1.5), (0, 1.5)]
    m.lathe(
        [(r * x, r * z) for x, z in side], lambda face: "#2a333a" if abs(face.calc_center_median().z - r * 1.5) < 0.001 else color, sides=18
    )
    balls = [(0.45 * math.cos(a), 0.45 * math.sin(a), 1.72) for a in (0.4, 2.5, 4.6)] + [(0.05, 0.0, 2.05), (-1.3, -0.75, 0.3)]
    for k, (x, y, z) in enumerate(balls):
        size = r * luck.uniform(0.36, 0.44)
        rings = [[(0, 0, -size)]]
        for up in (-0.9, -0.3, 0.3, 0.9):
            turns = [math.tau * (i + luck.uniform(-0.2, 0.2)) / 7 for i in range(7)]
            fars = [size * luck.uniform(0.78, 1.12) for _ in range(7)]
            rings.append([(q * math.cos(up) * math.cos(a), q * math.cos(up) * math.sin(a), q * math.sin(up)) for q, a in zip(fars, turns)])
        with m.at(r * x, r * y, r * z):
            m.loft([*rings, [(0, 0, size)]], ("#eceae2", "#dfe3e6", "#e6dfc9")[k % 3])


def written(m, w, d, z, seed=0, ink="#8a949e"):
    """A few lines of writing on a sheet that lies on the origin."""
    for k in range(4):
        long = w * (0.72 if k < 3 else 0.4) * (1 - 0.18 * ((k * 3 + seed) % 3) / 2)
        y = d * (0.27 - 0.17 * k)
        m.sheet([[(x, y + add, z) for x in (-w * 0.36, long - w * 0.36)] for add in (-0.004, 0.004)], ink)


def book_pile(m, colors, count=4):
    for i in range(count):
        with m.at(0, 0, i * 0.035, turn=(i * 37) % 40 - 20):
            m.box(0.18 - 0.012 * i, 0.13, 0.033, colors[i % len(colors)])


def cushion(m, color, r=0.17):
    with m.at(z=r * 0.4):
        m.ball(r, color, scale=(1, 1, 0.42), sides=12)


def lantern(m):
    m.cyl(0.07, 0.03, f.METAL_DARK, sides=8)
    with m.at(z=0.03):
        m.cyl(0.055, 0.12, "#ffdf7a", sides=8, material="glow")
        m.lamp(z=0.06, strength=1, reach=0.8)
    with m.at(z=0.15):
        m.lathe([(0.08, 0), (0.03, 0.05), (0, 0.05)], f.METAL_DARK, sides=8)


def trophy(m, size=0.3):
    m.box(size * 0.5, size * 0.5, size * 0.22, f.WOOD_DARK)
    with m.at(z=size * 0.22):
        m.lathe(
            [(size * 0.2, 0), (size * 0.07, size * 0.2), (size * 0.36, size * 0.5), (size * 0.38, size * 0.8), (0, size * 0.55)],
            f.GOLD,
            sides=12,
        )


def chat(m):
    """Two penguins having a chat."""
    for s in (-1, 1):
        m.spot("chat", s * 0.22, 0, turn=s * 90 + 180 + s * 25)


def staff(m, x, y, z=0.0, turn=0, what="staff"):
    """Someone who works here, on a low box so that they can look over the counter."""
    with m.at(x, y, z, turn=turn):
        m.box(0.42, 0.3, 0.1, f.WOOD)
        m.spot(what, z=0.1)


# --- bigger things ---


def balloon(m, color, h=1.0):
    m.tube([(0, 0, 0), (0.03, 0, h * 0.5), (0, 0, h)], 0.005, f.PAPER, sides=3)
    with m.at(z=h + 0.13):
        m.ball(0.13, color, scale=(1, 1, 1.2), sides=10)


def umbrella(m, colors, h=0.95, r=0.5):
    m.cyl(0.02, h, f.WOOD_LIGHT, sides=6)
    with m.at(z=h - 0.2):
        for k in range(8):
            a, b = math.radians(k * 45), math.radians(k * 45 + 45)
            rim = [(r * math.cos(t), r * math.sin(t), 0) for t in (a, b)]
            m.loft([[*rim, (0, 0, 0.2)], [(0, 0, 0.25)]], colors[k % len(colors)])


def skis(m, color):
    """A pair leaning on a wall behind the origin."""
    for x in (-0.05, 0.05):
        with m.at(x, tilt=-6):
            m.slab([(-0.03, 0), (0.03, 0), (0.03, 1.15), (0, 1.25), (-0.03, 1.15)], 0.02, color)


def pickaxe(m):
    """Standing on its handle, its head along X."""
    m.cyl(0.018, 0.6, f.WOOD, sides=6)
    with m.at(z=0.54):
        m.loft(
            [
                [(x, -w, z), (x, w, z), (x, 0, z + 0.05)]
                for x, w, z in ((-0.24, 0.004, -0.09), (-0.1, 0.02, 0), (0.1, 0.02, 0), (0.24, 0.004, -0.09))
            ],
            f.METAL,
        )


def backpack(m, color, pocket):
    m.box(0.2, 0.14, 0.25, color, bevel=0.04)
    with m.at(0, -0.08, 0.03):
        m.box(0.14, 0.05, 0.11, pocket, bevel=0.02)


def suitcase(m, color, w=0.34, h=0.24):
    m.box(w, 0.13, h, color, bevel=0.015)
    for x in (-w * 0.3, w * 0.3):
        with m.at(x):
            m.box(0.03, 0.138, h + 0.004, "#5f3a20")
    with m.at(z=h):
        m.box(0.1, 0.03, 0.03, "#5f3a20")


def pineapple(m, size=0.2):
    """With its scales in spirals, and a tuft of stiff leaves."""
    with m.at(z=size * 0.5):
        m.ball(size * 0.33, "#a8671e", scale=(1, 1, 1.4), sides=9)
        turn, count, scales = math.pi * (3 - math.sqrt(5)), 84, []
        for k in range(count):
            up = 0.94 - 1.7 * (k + 0.5) / count
            flat = math.sqrt(1 - up * up)
            out = Vector((flat * math.cos(k * turn), flat * math.sin(k * turn), up))
            east = Vector((-out.y, out.x, 0)).normalized()
            south, foot = east.cross(out), Vector((out.x, out.y, out.z * 1.4)) * size * 0.33
            ring = [foot + (east * x + south * y) * size * 0.075 for x, y in ((0, 1.15), (1, 0), (0, -1.15), (-1, 0))]
            tip = foot + out * size * 0.045
            for i in range(4):
                shade = mixed("#d98f22", "#f4c84e", (0.1, 0.55, 0.95, 0.65)[i] + 0.12 * (k % 3 - 1))
                scales.append(((ring[i], ring[(i + 1) % 4], tip), shade))
        m.flakes(scales)
    with m.at(z=size * 0.9):
        for long, leaves, start in ((0.42, 8, 0), (0.34, 6, 20), (0.22, 4, 5)):
            with m.at(z=size * (0.42 - long) * 0.6):
                plants.fern(m, size * long, tuple(range(start, start + 360, 360 // leaves)), ("#2f7038", "#6fb04e"), seed=leaves)


def lamp_table(m, wood=f.WOOD):
    f.round_table(m, 0.15, wood)
    with m.at(z=f.TABLE):
        m.cyl(0.02, 0.1, f.GOLD, sides=6)
        with m.at(z=0.1):
            m.lathe([(0.13, 0), (0.08, 0.14), (0, 0.14)], "#fbe9b0", sides=12, material="glow")
            m.lamp(z=0.07, color="#ffe2b8", strength=0.5)


def music_note(m, color, size=0.3):
    """Lies flat on the floor, or on a wall with `tilt`."""
    for x in (0, 0.55):
        with m.at(x * size, 0):
            m.cyl(size * 0.17, 0.01, color, sides=10, material="glow")
            with m.at(size * 0.14, size * 0.42):
                m.box(size * 0.07, size * 0.84, 0.01, color, material="glow")
    with m.at(size * 0.41, size * 0.8):
        m.box(size * 0.6, size * 0.14, 0.01, color, material="glow")


def speaker_cable(m, points, color="#22222a"):
    m.tube([(x, y, 0.012) for x, y in points], 0.012, color, sides=4)


def snow_edge(m, length, seed=0):
    """Thick snow along the top of a wall, with drips and icicles below it. Along X, centered on the origin."""
    count = round(length / 0.32)
    points = [
        (-length / 2 + length * k / count, -0.06 + 0.04 * math.sin(k * 1.9 + seed), 0.03 * math.sin(k * 2.6 + seed))
        for k in range(count + 1)
    ]
    m.tube(points, 0.11, "#f2f7ff", sides=6)
    for k in range(count * 2):
        x = -length / 2 + length * (k + 0.5) / count / 2
        with m.at(x, -0.1, -0.04), m.at(tilt=180):
            m.lathe(
                [(0.035 + 0.02 * (k % 2), 0), (0, 0.12 + 0.11 * abs(math.sin(k * 1.7 + seed)))],
                ("#f2f7ff", "#cfe4fa")[k % 2],
                sides=5,
                smooth=False,
            )


def golden_lift(m):
    """Stands against a wall and faces -Y: golden doors with a flower on them, and a dial above. Penguins appear at it."""
    with m.at(0, -0.06):
        m.box(0.9, 0.12, 1.3, "#8a6a22")
        for s in (-1, 1):
            with m.at(s * 0.185, -0.065, 0.02):
                m.box(0.35, 0.02, 1.12, "#d9b148")
                with m.at(0, -0.015, 0.3):  # half of a flower, with curls at its stem
                    m.slab(
                        [(-s * 0.17, 0.18), (s * 0.06, 0.22), (s * 0.13, 0.5), (s * 0.02, 0.4), (-s * 0.04, 0.54), (-s * 0.17, 0.42)][::s],
                        0.015,
                        "#a8832e",
                    )
                    m.tube(
                        [(-s * 0.16, 0, -0.2), (-s * 0.1, 0, 0.05), (s * 0.05, 0, 0.1), (s * 0.08, 0, -0.02), (0, 0, -0.04)],
                        0.016,
                        "#a8832e",
                        sides=4,
                    )
    for s in (-1, 1):
        with m.at(s * 0.47, -0.13):
            m.box(0.16, 0.26, 1.3, f.GOLD)
    with m.at(0, -0.13, 1.18):
        m.box(1.12, 0.28, 0.16, f.GOLD, bevel=0.02)
        with m.at(0, -0.1, 0.16):  # the dial that shows the floor, with leaves around it
            for k in range(7):
                with m.at(lean=-78 + k * 26), m.at(z=0.28):
                    m.cyl(0.07, 0.16, "#c9a23a", top=0.01, sides=5)
            m.slab([(0.34 * math.cos(a), 0.32 * math.sin(a)) for a in (math.pi * k / 10 for k in range(11))], 0.1, "#e8c65c")
            for k in range(1, 6):
                a = math.pi * k / 6
                with m.at(0.25 * math.cos(a), -0.01, 0.23 * math.sin(a)):
                    m.ball(0.032, "#fff6c8", sides=6, material="glow")
            m.tube([(0, -0.015, 0.02), (0.05, -0.015, 0.2)], 0.018, "#5e4714", sides=4)
    with m.at(0.47, -0.27, 0.5):
        m.box(0.08, 0.02, 0.16, "#5e4714")
    with m.at(0, -0.42, 0.004):
        m.box(0.72, 0.34, 0.015, "#7a9a35")
    m.way_to("hotel", 0, -0.2, 0.95)
