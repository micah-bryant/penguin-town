"""Things for shops: clothes, hats, tills, glass cases and food, and the small shapes they are made of. They stand on the
origin and face -Y."""

import math

import furniture as f
from lib import loop
from rough import mixed


def speck(m, r, color):
    """A small flat stone with eight corners."""
    m.sheet([[(-x * r, y * r, 0), (x * r, y * r, 0)] for x, y in ((0.4, -0.95), (0.95, -0.4), (0.95, 0.4), (0.4, 0.95))], color)


def hoop(m, profile, color, sides=16, smooth=True, squash=1.0, **kw):
    """Spins (radius, height) points around Z like a lathe, but leaves both ends open."""
    turns = [math.tau * i / sides for i in range(sides + 1)]
    m.sheet([[(r * math.cos(a), r * math.sin(a) * squash, z) for a in turns] for r, z in profile], color, smooth=smooth, **kw)


def plate(m, r, color, depth, sides=20, **kw):
    """A round plate facing -Y."""
    with m.at(tilt=90):
        m.cyl(r, depth, color, sides=sides, **kw)


def shine(m, x, low, high, wide=0.05, lean=0.1, color="#ffffff", **kw):
    """A slanted streak of light on what faces -Y."""
    m.sheet([[(x + a, 0, z), (x + a + wide, 0, z)] for a, z in ((0, low), (lean, high))], color, **kw)


def hanger(m):
    """The hook and wire that clothes hang from, over the origin."""
    m.tube([(-0.05, 0, -0.03), (0, 0, 0.0), (0, 0, 0.03), (0.012, -0.005, 0.045)], 0.004, f.METAL_DARK, sides=5)


def plain_shirt(m, color, h=0.24):
    """One among others on a rail. Hangs from the origin and faces -Y."""
    half = [(0.075, -0.24), (0.07, -0.12), (0.105, -0.155), (0.145, -0.115), (0.085, -0.015), (0.03, 0.0)]
    with m.at(y=-0.03, scale=h / 0.24):
        m.slab([(-0.075, -0.24), *half, (0, -0.035), *[(-x, z) for x, z in half[:0:-1]]], 0.05, color, back_face=True)


def shirt(m, color, trim, h=0.24, style="buttons"):
    """Hangs from the origin and faces -Y, with "buttons" or a pattern of "leaves"."""
    with m.at(scale=h / 0.24):
        body = [(0.078, -0.24), (0.084, -0.18), (0.078, -0.09), (0.07, -0.035), (0.034, -0.008), (0, -0.008)]
        m.lathe(body, color, sides=16, squash=0.5)
        for s in (-1, 1):
            arm = [(s * 0.055, 0, -0.035), (s * 0.095, -0.004, -0.075), (s * 0.122, -0.008, -0.125)]
            m.tube(arm, 0.03, color, sides=10)
            m.tube([arm[-1], (s * 0.127, -0.009, -0.137)], 0.0325, trim, sides=10)
            with m.at(0, -0.028, -0.008):
                m.slab([(0, -0.05), (s * 0.05, -0.022), (s * 0.034, 0.006)][::s], 0.02, trim)
        for x, z in (
            ((-0.045, -0.2), (0.012, -0.21), (0.05, -0.165), (-0.02, -0.155), (-0.05, -0.105), (0.04, -0.1)) if style == "leaves" else ()
        ):
            with m.at(x, -0.0415 * math.sqrt(1 - (x / 0.085) ** 2), z, turn=math.degrees(math.asin(x / 0.085)) * 0.5, lean=x * 900):
                for turn in (-50, 0, 50):
                    with m.at(lean=turn), m.at(z=0.012):
                        m.ball(0.013, trim, scale=(0.5, 0.25, 1), sides=6)
        for i in range(4 if style == "buttons" else 0):
            with m.at(0, -0.043, -0.075 - 0.042 * i):
                m.ball(0.007, trim, sides=6)
        hanger(m)


def folded(m, color, count, w):
    """A pile of folded clothes."""
    for i in range(count):
        with m.at(0.006 * (-1) ** i, 0.004 * (i % 3), i * 0.034, turn=4 * math.sin(i * 2.1)):
            fold = ((-0.055, 0), (0.06, 0), (0.06, 0.03), (-0.055, 0.03), (-0.068, 0.022), (-0.068, 0.008))
            m.loft([[(x, y, z) for y, z in fold] for x in (-w / 2, w / 2)], mixed(color, "#ffffff" if i % 2 else "#000000", 0.12))


def coat(m, color, seed=0):
    """Hangs from the origin and faces -Y, soft, with sleeves, a collar and folds at its hem."""
    rings = []
    for z, wide, deep, fold in (
        (-0.27, 0.1, 0.05, 0.13),
        (-0.2, 0.094, 0.046, 0.08),
        (-0.11, 0.082, 0.04, 0.03),
        (-0.05, 0.088, 0.037, 0),
        (-0.016, 0.066, 0.031, 0),
        (0, 0.03, 0.02, 0),
    ):
        around = [math.tau * k / 14 for k in range(14)]
        swell = [1 + fold * math.sin(5 * a + seed * 1.7) for a in around]
        rings.append([(wide * k * math.cos(a), deep * k * math.sin(a), z) for a, k in zip(around, swell)])
    m.loft(rings, color, smooth=True)
    for s in (-1, 1):
        m.tube([(s * 0.062, 0, -0.034), (s * 0.106, -0.006, -0.085), (s * 0.118, -0.016 - 0.008 * (seed % 3), -0.18)], 0.029, color)
        m.tube([(s * 0.118, -0.016 - 0.008 * (seed % 3), -0.176), (s * 0.119, -0.018, -0.195)], 0.032, mixed(color, "#000000", 0.25))
    hoop(m, [(0.042, -0.02), (0.045, 0.006), (0.032, 0.008)], mixed(color, "#ffffff", 0.16), sides=14, squash=0.62)


def rounder(m, colors, r=0.3, h=0.56, hang=None):
    """A round rail on a foot, full of coats, or of what `hang` makes of a number and a color."""
    m.lathe([(r * 0.62, 0), (r * 0.6, 0.02), (0.03, 0.045), (0.022, h), (0, h)], "#6e6664", sides=16)
    with m.at(z=h - 0.014):
        m.ring(r, 0.013, "#8d8583")
    for k in range(3):
        a = math.tau * k / 3 + 0.5
        m.tube([(0, 0, h), (r * math.cos(a), r * math.sin(a), h)], 0.01, "#6e6664", sides=6)
    with m.at(z=h + 0.03):
        m.ball(0.045, "#a59c98", sides=12)
    count = round(r * 40)
    for i in range(count):
        with m.at(turn=i * 360 / count), m.at(r, 0, h - 0.025, turn=78):
            color = colors[i * len(colors) // count]
            if hang:
                hang(i, color)
                continue
            coat(m, mixed(color, "#ffffff" if i % 3 == 0 else "#000000", 0.08 * (i % 3)), i)
            m.tube([(0, -0.012, 0), (0, -0.014, 0.03), (0, 0.014, 0.03)], 0.007, "#d8cfcb", sides=4)


def wooden_head(m):
    """Of a dummy, with a broad beak, its middle at the origin."""
    m.ball(0.066, "#b7a797", scale=(1.05, 1, 1), sides=14)
    with m.at(0, -0.07, -0.012):
        m.ball(0.034, "#a5917d", scale=(1.0, 1.35, 0.5), sides=10)
    for s in (-1, 1):
        with m.at(s * 0.02, -0.057, 0.022):
            m.ball(0.0135, "#efe6da", scale=(1, 0.6, 1.25), sides=8)
            with m.at(0, -0.008, 0):
                m.ball(0.006, "#5b4d42", sides=6)


DUMMY = 0.325
"""How high the middle of a dummy's head is."""


def dummy(m, coat, trim):
    """A tailor's dummy in the shape of a penguin, in a jacket, on two wooden feet."""
    for s in (-1, 1):
        with m.at(s * 0.052, -0.035, 0.015, turn=s * 14):
            m.ball(0.048, "#a08f80", scale=(0.85, 1.25, 0.36), sides=10)
    with m.at(z=0.02):
        m.lathe([(0.07, 0), (0.105, 0.05), (0.108, 0.1), (0.085, 0.19), (0.045, 0.25), (0, 0.255)], "#a9988a", sides=16)
        hoop(m, [(0.11, 0.055), (0.114, 0.1), (0.091, 0.19), (0.05, 0.248)], coat, sides=16)
        with m.at(0, -0.118, 0.058, tilt=-13):
            m.slab([(-0.028, 0), (0.028, 0), (0.05, 0.185), (-0.05, 0.185)], 0.03, trim)
        for s in (-1, 1):
            m.tube([(s * 0.075, 0, 0.19), (s * 0.128, -0.015, 0.13), (s * 0.145, -0.05, 0.075)], 0.026, coat, sides=8)
            m.tube(
                [(s * 0.03, -0.055, 0.242), (s * 0.056, -0.094, 0.17), (s * 0.034, -0.12, 0.06)],
                0.009,
                mixed(coat, "#000000", 0.25),
                sides=6,
            )
    with m.at(z=DUMMY):
        wooden_head(m)


def headstand(m, h):
    """A wooden head on a foot, for a hat: gives back how high its top is."""
    m.lathe([(0.075, 0), (0.075, 0.025), (0.018, 0.035), (0.018, h), (0, h)], "#8d7f74", sides=14)
    with m.at(z=h + 0.045):
        wooden_head(m)
    return h + 0.07


def hat(m, kind):
    """One of eight, standing on its brim."""
    if kind == 0:  # a top hat
        m.lathe([(0.105, 0), (0.108, 0.012), (0.062, 0.018), (0.072, 0.12), (0, 0.122)], "#6a3fb0", sides=16, smooth=False)
        hoop(m, [(0.066, 0.018), (0.069, 0.045)], "#f5c93a", sides=16)
    elif kind == 1:  # with horns
        m.lathe([(0.082, 0), (0.085, 0.025), (0.07, 0.07), (0.03, 0.1), (0, 0.105)], "#c23b4d", sides=14)
        hoop(m, [(0.088, 0), (0.09, 0.026), (0.08, 0.03)], "#f0b93a", sides=14)
        for s in (-1, 1):
            m.tube([(s * 0.075, 0, 0.03), (s * 0.12, 0, 0.045), (s * 0.13, 0, 0.1)], 0.02, "#ffe9a0", sides=7)
    elif kind == 2:  # a jester's
        for x, color in ((-1, "#4fae3a"), (0, "#e9c22f"), (1, "#8e2f9e")):
            m.tube([(x * 0.03, 0, 0.0), (x * 0.07, 0, 0.09), (x * 0.13, -0.01, 0.07 if x else 0.13)], 0.035, color, sides=8)
            with m.at(x * 0.14, -0.01, 0.055 if x else 0.14):
                m.ball(0.02, "#ffe05a", sides=8)
    elif kind == 3:  # striped, of a pharaoh
        for i in range(5):
            r = 0.09 - 0.012 * i
            hoop(m, [(r, i * 0.02), (r - 0.012, i * 0.02 + 0.02)], ("#2f5fd0", "#f0b93a")[i % 2], sides=14)
        m.lathe([(0.044, 0.095), (0.02, 0.105), (0, 0.107)], "#2f5fd0", sides=14)
        for s in (-1, 1):
            with m.at(s * 0.075, -0.01, -0.09):
                m.box(0.035, 0.05, 0.1, "#2f5fd0", bevel=0.01, top=(0.8, 1))
    elif kind == 4:  # a wizard's
        m.lathe([(0.115, 0), (0.115, 0.01), (0.062, 0.018), (0.03, 0.12), (0, 0.19)], "#2c3f9e", sides=16)
        with m.at(0, -0.055, 0.06, tilt=70):
            f.star(m, 0.022, "#ffe05a", h=0.004)
    elif kind == 5:  # a cowboy's
        m.lathe([(0.12, 0.02), (0.1, 0.004), (0.062, 0.012), (0.055, 0.08), (0.03, 0.09), (0, 0.075)], "#a8683a", sides=16, squash=0.85)
        hoop(m, [(0.064, 0.014), (0.063, 0.03)], "#5e3a22", sides=16, squash=0.85)
    elif kind == 6:  # a bobble hat
        m.lathe([(0.075, 0), (0.08, 0.03), (0.07, 0.07), (0.035, 0.1), (0, 0.108)], "#ef6fb2", sides=14)
        hoop(m, [(0.084, 0), (0.085, 0.03), (0.075, 0.032)], "#ffffff", sides=14)
        with m.at(z=0.125):
            m.ball(0.03, "#ffffff", sides=8)
    else:  # a crown
        hoop(m, [(0.066, 0), (0.07, 0.045), (0.06, 0.045), (0.056, 0)], "#f5c93a", sides=16)
        for i in range(6):
            a = math.tau * i / 6
            with m.at(0.065 * math.cos(a), 0.065 * math.sin(a), 0.04):
                m.cyl(0.018, 0.045, "#f5c93a", top=0.002, sides=6)
                with m.at(z=0.05):
                    m.ball(0.011, "#e0407a", sides=6)


def fish_costume(m):
    """A blue suit with scales, a tail and two eyes on its hood. Like the others it is about 0.28 high and hangs from the origin."""
    blue, dark, light = "#1668cf", "#0c2f96", "#58aef2"
    m.lathe([(0.05, -0.265), (0.095, -0.225), (0.108, -0.16), (0.085, -0.08), (0.05, -0.045), (0, -0.045)], blue, sides=18, squash=0.6)
    with m.at(z=-0.035):
        m.ball(0.058, blue, scale=(1, 0.75, 0.9), sides=14)
        with m.at(0, -0.032, -0.012):
            m.ball(0.04, dark, scale=(1, 0.4, 0.95), sides=12)
    for s in (-1, 1):
        with m.at(s * 0.048, -0.02, -0.002):
            m.ball(0.018, "#ffffff", sides=10)
            with m.at(s * 0.003, -0.013):
                m.ball(0.009, "#151b30", sides=8)
        with m.at(s * 0.085, 0, -0.12):  # fins at its sides, and its tail
            m.slab([(0, 0.045), (s * 0.055, -0.03), (s * 0.045, -0.085), (s * 0.02, -0.06), (0, -0.05)][::-s], 0.02, dark, back_face=True)
        fan = [
            (0, 0.03),
            (s * 0.03, 0.03),
            (s * 0.115, -0.012),
            (s * 0.105, -0.034),
            (s * 0.075, -0.026),
            (s * 0.055, -0.04),
            (s * 0.02, -0.028),
            (0, -0.03),
        ]
        with m.at(0, -0.012, -0.25):
            m.slab(fan[::-s], 0.025, dark, back_face=True)
            with m.at(y=-0.004):
                m.slab([(x * 0.82, z * 0.7) for x, z in fan][::-s], 0.01, blue)
    for row, xs in enumerate(((-0.055, -0.018, 0.018, 0.055), (-0.036, 0, 0.036), (-0.055, -0.018, 0.018, 0.055))):
        for x in xs:
            y = -0.066 * math.sqrt(1 - (x / 0.112) ** 2) - 0.001
            m.tube(
                [
                    (x + 0.017 * math.cos(a), y, -0.13 - 0.032 * row + 0.017 * math.sin(a))
                    for a in (math.pi * (1 + k / 4) for k in range(5))
                ],
                0.0032,
                light,
                sides=4,
            )
    hanger(m)


def space_costume(m):
    """A white and orange suit with a ring for the helmet, and lamps on its chest."""
    white, orange, grey = "#eef2f5", "#ff7f1e", "#8d99a6"
    m.lathe([(0.075, -0.205), (0.1, -0.18), (0.102, -0.12), (0.08, -0.05), (0.05, -0.025), (0, -0.025)], white, sides=18, squash=0.6)
    hoop(m, [(0.082, -0.207), (0.103, -0.186), (0.1045, -0.166)], orange, sides=18, squash=0.6)
    with m.at(z=-0.028):
        m.ring(0.045, 0.012, grey)
    for s in (-1, 1):
        m.tube([(s * 0.07, 0, -0.05), (s * 0.115, -0.01, -0.095), (s * 0.128, -0.015, -0.15)], 0.031, white, sides=10)
        m.tube([(s * 0.11, -0.009, -0.09), (s * 0.119, -0.011, -0.112)], 0.034, orange, sides=10)
        m.tube([(s * 0.128, -0.015, -0.15), (s * 0.13, -0.016, -0.168)], 0.034, grey, sides=10)
        m.tube([(s * 0.045, 0, -0.19), (s * 0.05, 0, -0.262)], 0.036, white, sides=10)
        m.tube([(s * 0.05, 0, -0.262), (s * 0.05, 0, -0.28)], 0.039, orange, sides=10)
        m.tube([(s * 0.05, -0.035, -0.045), (s * 0.052, -0.063, -0.11), (s * 0.045, -0.062, -0.18)], 0.008, orange, sides=6)
    with m.at(0, -0.066, -0.145):
        m.box(0.076, 0.02, 0.052, grey, bevel=0.005)
        with m.at(-0.013, -0.012, 0.012):
            m.box(0.036, 0.006, 0.028, "#1f5a6c")
            with m.at(0, -0.004, 0.012):
                m.box(0.026, 0.003, 0.005, "#6ff08a", material="glow")
        for z, color in ((0.014, "#2f6fe0"), (0.036, "#e8352c")):
            with m.at(0.022, -0.012, z):
                m.ball(0.0075, color, sides=8, material="glow")
    hanger(m)


def pink_costume(m):
    """A dress with a wide collar, a bow and frills."""
    pink, dark, pale = "#ff6cc6", "#c92a94", "#ffb4e8"
    m.lathe([(0.128, -0.26), (0.118, -0.215), (0.08, -0.12), (0.07, -0.045), (0.04, -0.02), (0, -0.02)], pink, sides=20, squash=0.6)
    for z, r in ((-0.262, 0.128), (-0.222, 0.121)):  # frills
        for k in range(14):
            a = math.tau * k / 14
            with m.at(r * math.cos(a), r * 0.6 * math.sin(a), z):
                m.ball(0.022, dark if z < -0.25 else pale, scale=(1, 1, 0.75), sides=6)
    hoop(m, [(0.1, -0.07), (0.075, -0.035), (0.045, -0.014)], dark, sides=20, squash=0.64)
    hoop(m, [(0.093, -0.143), (0.086, -0.12)], "#ffffff", sides=20, squash=0.62)
    for s in (-1, 1):
        with m.at(s * 0.085, 0, -0.06):
            m.ball(0.04, pale, scale=(0.9, 0.9, 0.85), sides=10)
        with m.at(s * 0.027, -0.066, -0.07, lean=s * 12):
            m.ball(0.026, "#a81878", scale=(1.15, 0.5, 0.8), sides=10)
        m.tube([(0, -0.066, -0.075), (s * 0.022, -0.074, -0.115)], 0.009, "#a81878", sides=6)
    with m.at(0, -0.074, -0.07):
        m.ball(0.013, "#d93ba6", sides=8)
    hanger(m)


def till(m, color="#80868c"):
    """A till that faces -Y with its keys. Whoever stands behind it sees the screen."""
    m.box(0.2, 0.17, 0.025, "#3c4146", bevel=0.006)
    m.loft(
        [[(x, y, z) for y, z in ((-0.075, 0.025), (0.075, 0.025), (0.075, 0.13), (0.0, 0.13), (-0.075, 0.055))] for x in (-0.085, 0.085)],
        color,
    )
    with m.at(0, -0.04, 0.094, tilt=45):
        for i in range(6):
            with m.at(-0.05 + 0.05 * (i % 3), -0.016 + 0.03 * (i // 3)):
                m.box(0.034, 0.018, 0.008, "#d5dade")
    with m.at(0.04, 0.04, 0.13):
        m.box(0.07, 0.045, 0.03, "#eef0ee", bevel=0.006)


def desk(m, w, dark, light, foot):
    """A small counter with panels, a plinth and a till on it."""
    deep, h = 0.22, 0.25
    m.box(w - 0.05, deep - 0.04, 0.05, foot)
    with m.at(z=0.045):
        m.box(w, deep, h - 0.045, dark, bevel=0.012)
    with m.at(0, -deep / 2 - 0.004, 0.08):
        m.box(w - 0.08, 0.012, h - 0.125, mixed(dark, light, 0.35))
    with m.at(z=h - 0.012):
        m.box(w + 0.03, deep + 0.03, 0.022, light, bevel=0.008)
    with m.at(z=h + 0.01):
        till(m)


def glass_case(m, w, h, frame, dark, back, shelves):
    """A cabinet with a glass front. What is in it goes on the shelves, whose heights it gives back."""
    deep, foot = 0.24, 0.2
    with m.at(0, deep):
        m.box(w, 0.02, h, back)
        with m.at(0, -0.011, foot):  # lit from behind
            m.sheet([[(x, 0, z) for x in (-w / 2, w / 2)] for z in (0, h - foot)], back, material="glow")
    m.lamp(0, 0.06, h - 0.1, "#fff0d0", 0.8, 0.8)
    with m.at(0, deep / 2 - 0.01):
        m.box(w, deep + 0.02, foot, dark)
    for s in (-1, 1):
        with m.at(s * (w / 2 - 0.0175), deep / 2 - 0.01):
            m.box(0.035, deep + 0.03, h, frame, bevel=0.006)
    for z, high in ((foot - 0.015, 0.03), (h - 0.06, 0.06)):
        with m.at(0, deep / 2 - 0.012, z):
            m.box(w, deep + 0.034, high, frame, bevel=0.006)
    levels = [foot + 0.02 + (h - foot - 0.06) * i / shelves for i in range(shelves)]
    for z in levels[1:]:
        with m.at(0, deep / 2 + 0.01, z - 0.02):
            m.box(w - 0.06, deep - 0.02, 0.018, frame)
    with m.at(0, -0.012):
        for x, wide in ((-0.12, 0.07), (0.0, 0.025)):
            with m.at(y=-0.003):
                shine(m, x, foot + 0.05, h - 0.1, wide, 0.16, material="glass")
    return levels


def burger(m, size=1.0):
    with m.at(scale=size):
        hoop(m, [(0.036, 0), (0.042, 0.012), (0.042, 0.02)], "#c08a45", sides=12)
        with m.at(z=0.018):
            hoop(m, [(0.052, 0.004), (0.054, 0.008), (0.04, 0.012)], "#57a83c", sides=9, smooth=False)
            hoop(m, [(0.04, 0.008), (0.042, 0.02), (0.036, 0.024)], "#7c4426", sides=12)
            m.lathe([(0.043, 0.02), (0.042, 0.03), (0.034, 0.047), (0.015, 0.055), (0, 0.056)], "#d9a558", sides=12)
        with m.at(0.03, -0.03, 0.02, turn=45):
            m.box(0.03, 0.03, 0.006, "#f5c62e")


def saucer(m):
    r = 0.068
    m.lathe([(r * 0.6, 0), (r, 0.01), (r * 0.95, 0.012), (r * 0.6, 0.006), (0, 0.006)], "#f7f7f4", sides=16)


def salad(m):
    m.lathe([(0.035, 0), (0.068, 0.04), (0.062, 0.04), (0, 0.025)], "#eef0ee", sides=16)
    for i in range(11):
        a = i * 2.4
        r = 0.05 * math.sqrt((i + 0.5) / 11)
        with m.at(r * math.cos(a), r * math.sin(a), 0.042 + 0.012 * (i % 2)):
            m.ball(0.021, ("#6dbb45", "#4f9e38", "#86cc52", "#dd4b33")[i % 4], scale=(1, 1, 0.65), sides=8)


def soup(m):
    hoop(m, [(0.035, 0), (0.066, 0.045), (0.07, 0.045), (0.066, 0.052), (0.058, 0.045), (0.056, 0.036)], "#eef0f2", sides=18)
    with m.at(z=0.036):
        m.cyl(0.057, 0.002, "#c5512c", sides=16)
    for x, y in ((0.02, 0.01), (-0.02, 0.015), (0, -0.025)):
        with m.at(x, y, 0.038):
            m.ball(0.011, "#8e3a22", scale=(1, 1, 0.6), sides=6)


def candy(m, r, color, kind="stripes"):
    """A sweet as large as a cushion, flat like a picture, which shines by itself: with "stripes" round its middle or a "hole" in it."""
    dark, pale = mixed(color, "#0a2f5a", 0.4), mixed(color, "#ffffff", 0.55)
    rings = ((1.0, dark), (0.94, color), (0.7, mixed(color, "#000000", 0.14)), (0.48, color), (0.24, pale))
    if kind == "hole":
        rings = ((1.0, dark), (0.95, color), (0.52, dark), (0.47, "#2fe6f4"))
    for k, (share, shade) in enumerate(rings):
        plate(m, r * share, shade, 0.004 + 0.002 * k, sides=30, material="glow")
    with m.at(0, -0.016, 0):  # where it gleams
        curve = [(0.75 * r * math.cos(a), 0, 0.75 * r * math.sin(a)) for a in (math.radians(t) for t in range(5, 56, 10))]
        m.sheet([[(x * k, y, z * k) for x, y, z in curve[::-1]] for k in (0.9, 1.08)], pale, material="glow")
        with m.at(-0.3 * r, 0, 0.72 * r):
            plate(m, r * 0.1, pale, 0.002, sides=12, material="glow")


def broad_leaf(m, size, color, light):
    """Weed with three round lobes, flat like a picture, standing on the origin and facing -Y."""
    half = [(-0.09, 0), (0.09, 0), (0.1, 0.2), (0.3, 0.27), (0.42, 0.42), (0.36, 0.54), (0.2, 0.5), (0.13, 0.55), (0.16, 0.85), (0.02, 1.0)]
    half += [(-0.12, 0.88), (-0.1, 0.62), (-0.24, 0.66), (-0.38, 0.58), (-0.36, 0.43), (-0.2, 0.36), (-0.11, 0.24)]
    edge = loop(half, 60)
    for grow, right, up, y, shade in (
        (1.0, 0, 0, 0.0, mixed(color, "#0a3a2a", 0.45)),
        (0.92, 0, 0.035, -0.006, color),
        (0.6, -0.04, 0.3, -0.012, light),
    ):
        with m.at(right * size, y, up * size):
            m.slab([(x * size * grow, z * size * grow) for x, z in edge], 0.006, shade, material="glow")


def golden_fish(m, size):
    """Faces -Y and swims to the right."""
    with m.at(scale=size):
        m.ball(0.075, "#f0b92c", scale=(1.5, 0.28, 0.62), sides=14 if size > 0.6 else 6)
        with m.at(-0.02, 0.008, -0.012):
            m.ball(0.06, "#ffd95e", scale=(1.3, 0.4, 0.4), sides=8)
        for points in (
            [(-0.165, 0.055), (-0.14, 0.0), (-0.165, -0.055), (-0.095, 0.0)],
            [(-0.03, 0.04), (0.04, 0.035), (-0.025, 0.085)],
            [(-0.01, -0.035), (0.03, -0.035), (-0.02, -0.08)][::-1],
        ):
            m.slab(points, 0.012, "#e0a51e", back_face=True)
        with m.at(0.07, -0.018, 0.014):
            m.ball(0.012, "#3a2a10", sides=8)
