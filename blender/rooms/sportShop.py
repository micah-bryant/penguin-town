"""Violet walls that are dark on the left and light where a lamp shines on the right, a sandy floor in soft light, a tall hut of fitting
rooms, boards and clothes along the back wall, and the till, two bikes and a sled to try around the middle."""

import math

import cafe
import decor as d
import finds
import furniture as f
import gear
import sport
import study
from beach import blossom, disc, flames, stripe, surfboard
from drawn import cushion
from furniture import D, H, W
from lib import curve, loop
from rooms.school import exit_sign
from rough import mixed, patchy
from shapes import bent, corner, ellipse, patch, plaster, swept

NIGHT, VIOLET, PALE = "#2a2a56", "#7c7cba", "#d2d2ff"
"""The walls in the dark corner, between, and in the light."""
TRIM, TRIM_LIGHT, TRIM_DARK = "#56568a", "#74749f", "#3c3c66"
BAND = 1.6
"""How high up the darker part of the walls begins."""
DOOR = (1.7, 0.64, 1.28)
"""Its middle, and how wide and high it is. The game turns its leaf: SPORT_DOOR in src/render/sportShop.ts."""

HUT = (-2.2, 0.925, 68)
"""The middle of the front of the fitting rooms, and how far that is turned. The game moves their curtains: FITTING_ROOMS in
src/render/sportShop.ts."""
WIDE, HIGH, APART = 0.94, 1.5, 0.62
"""How far the hut reaches to either side, how high it is, and how far apart its three rooms are."""
CURTAIN = (0.58, 1.37)
LAMPS = (-0.72, -0.345, 0.03)
"""How far along the hut each of the lamps over it hangs, the last one clear of the hockey player's stick."""
CLOTH = ("#e0705e", "#cf5545", "#e67e68")
YELLOW_LAMP = (2.76, 0.86, 1.52)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def block(m, x, y, z, w, deep, h, color, bevel=0.0, **kw):
    """A box by the middle of its foot."""
    with m.at(x, y, z):
        m.box(w, deep, h, color, bevel=bevel, **kw)


def by_hut(x, y):
    """Where a point beside the front of the hut is in the room."""
    turn = math.radians(HUT[2])
    return HUT[0] + x * math.cos(turn) - y * math.sin(turn), HUT[1] + x * math.sin(turn) + y * math.cos(turn)


# --- walls and floor ---


def in_the_light(y, z):
    """How much of the yellow lamp's light falls on a place on the right wall, in a cone with soft edges."""
    down = YELLOW_LAMP[2] - z
    half = 0.16 + 0.5 * max(0, down)
    return smooth((half - abs(y - YELLOW_LAMP[1])) / 0.32 + 0.5) * smooth(down / 0.1 + 0.3) * (1 - 0.35 * max(0, down) / 1.5)


def back_wall(x, _):
    light = smooth((x + 2.75) / 2.7)
    return mixed(NIGHT, VIOLET, light * 2) if light < 0.5 else mixed(VIOLET, PALE, light * 2 - 1)


def left_wall(along, z):
    near = max(0, 1 - math.hypot(along + 0.35, (z - 0.4) / 0.9) / 1.3)  # where some light from the floor gets to
    return mixed(mixed(NIGHT, "#6262a0", smooth((2.1 - along) / 3.6)), "#8c8cc6", 0.3 * near)


def right_wall(along, z):
    return mixed(mixed("#b9b9ec", "#9a9ad0", smooth((along - 0.6) / 2.6)), "#dcdcff", 0.7 * in_the_light(-along, z))


def shell(m):
    f.walls(m, VIOLET, TRIM, door=DOOR)
    x, wide, high = DOOR
    for place, turn, reach, color, dark, holes in (
        ((0, D / 2), 0, W / 2, back_wall, 0.42, ((x - wide / 2, x + wide / 2, 0, high),)),
        ((-W / 2, 0), 90, D / 2, left_wall, 0.3, ()),
        ((W / 2, 0), -90, D / 2, right_wall, 0.5, ()),
    ):
        with m.at(*place, turn=turn):
            plaster(m, -reach, reach, 0, BAND, color, holes, step=0.12 if turn >= 0 else 0.075)
            plaster(
                m,
                -reach,
                reach,
                BAND,
                H,
                lambda x, z, color=color, dark=dark: mixed(color(x, z), "#2a2a55", dark),
                step=0.15,
            )
            study.moulding(m, 2 * reach, BAND - 0.012, 0.024, TRIM, 0.016)
            for a, b in ((-reach, x - wide / 2 - 0.1), (x + wide / 2 + 0.1, reach)) if holes else ((-reach, reach),):
                with m.at((a + b) / 2):
                    study.moulding(m, b - a, 0, 0.125, TRIM, 0.04)
                    study.moulding(m, b - a, 0.12, 0.024, TRIM_LIGHT, 0.028)
    f.edging(m, TRIM_LIGHT, TRIM, "#9a9ac6")
    ink = "#5c5c8c"
    with m.at(0, D / 2 - 0.0052):
        crack(m, [(2.18, 1.6), (2.2, 1.5), (2.16, 1.44), (2.19, 1.36)], ink)
        crack(m, [(0.98, 0.5), (0.93, 0.62), (0.97, 0.7), (0.92, 0.8)], "#a2a2d4")
        crack(m, [(0.97, 0.7), (1.05, 0.76), (1.07, 0.83)], "#a2a2d4")
        crack(m, [(-1.9, 1.88), (-1.93, 1.78), (-1.88, 1.7), (-1.94, 1.6)], "#1c1c3c")
    with m.at(W / 2 - 0.0052, turn=-90):
        crack(m, [(1.35, 1.88), (1.4, 1.74), (1.34, 1.66), (1.38, 1.5), (1.33, 1.4)], "#8080b8")
        crack(m, [(1.38, 1.5), (1.48, 1.43), (1.5, 1.36)], "#8080b8")
        crack(m, [(0.3, 0.14), (0.36, 0.26), (0.31, 0.34)], "#7f7fb4")
    with m.at(-W / 2 + 0.0052, turn=90):
        crack(m, [(-1.5, 1.88), (-1.46, 1.75), (-1.53, 1.66), (-1.48, 1.5), (-1.52, 1.4), (-1.47, 1.3)], "#48487a")
        crack(m, [(-1.48, 1.5), (-1.38, 1.44)], "#48487a")


def crack(m, points, color):
    finds.ink_line(m, points, color, 0.007)
    finds.ink_line(m, [(x + 0.006, z) for x, z in points[1:]], color, 0.004)


def sand(p):
    """The color of the floor: soft, wavy patches of light one in the other, the lightest where the most room is."""
    x, y = p.x, p.y
    wave = 0.13 * math.sin(2.3 * math.atan2(y + 0.4, x) + 0.6) + 0.22 * (patchy(x, y, 1.1, 3) - 0.5) + 0.05 * math.sin(x * 5 + y * 3)
    far = math.hypot((x - 0.05) / 2.45, (y + 0.42) / 1.62) + wave * 0.6
    under = math.hypot((x - YELLOW_LAMP[0]) / 0.8, (y - YELLOW_LAMP[1] + 0.1) / 0.7)
    color = mixed("#cba868", "#e4c582", smooth((1.75 - far) / 0.6))
    color = mixed(color, "#fade9c", smooth((1.12 - far) / 0.09))
    color = mixed(color, "#fbe6b4", smooth((0.96 - far) / 0.07))
    color = mixed(color, "#ffedc4", 0.8 * smooth((0.7 - far) / 0.4))
    color = mixed(color, "#fff0bc", 0.7 * smooth(1.25 - under))
    return mixed(color, "#c79a5c", 0.16 * max(0, patchy(x, y, 0.35, 8) - 0.55) * 2)


def floor(m):
    block(m, 0, 0, -0.1, W, D, 0.098, "#e3c382")
    across, along = 66, 46
    m.sheet(
        [[(-W / 2 + W * i / across, -D / 2 + D * k / along, 0.0) for i in range(across + 1)] for k in range(along + 1)], sand, blend=True
    )
    # Scuffs of many shoes, near where most stop.
    for x, y, turn, long in (
        (-0.55, 0.75, 20, 0.16),
        (0.5, 0.4, -35, 0.13),
        (1.35, 0.55, 70, 0.17),
        (-1.25, -0.85, 5, 0.15),
        (0.75, -1.35, -20, 0.14),
        (1.75, -1.35, 40, 0.12),
    ):
        with m.at(x, y, 0.002, turn=turn):
            for k in (-1, 0, 1):
                line = [(long * (t / 6 - 0.5) + 0.02 * k, 0.018 * k + 0.012 * math.sin(t * 0.6)) for t in range(7)]
                m.sheet([[(a, b + s * 0.003 * math.sin(math.pi * t / 6), 0) for t, (a, b) in enumerate(line)] for s in (-1, 1)], "#dcb97a")


def doorway(m):
    """The frame, with a leaf of wood and frosted glass in it that the game swings out, and the lit sign over it."""
    x, wide, high = DOOR
    with m.at(x, D / 2):
        for s in (-1, 1):
            block(m, s * (wide / 2 + 0.055), -0.035, 0, 0.11, 0.09, high, TRIM, 0.012)
            block(m, s * (wide / 2 + 0.03), -0.083, 0.0, 0.022, 0.01, high, TRIM_LIGHT, 0.003)
            block(m, s * (wide / 2 + 0.008), 0.05, 0, 0.018, 0.13, high, TRIM_DARK)
        block(m, 0, -0.045, high, wide + 0.26, 0.12, 0.1, TRIM, 0.014)
        block(m, 0, -0.055, high + 0.09, wide + 0.32, 0.15, 0.035, TRIM_LIGHT, 0.012)
        block(m, 0, 0.0, -0.002, wide, 0.14, 0.016, "#77779c", 0.004)
        with m.piece("door", -wide / 2 + 0.03, 0.05, 0):
            leaf(m, wide, high)
        with m.at(0.02, -0.03, high + 0.15):
            exit_sign(m, 1)
        # Its cable, along the frame down to a socket.
        side = wide / 2 + 0.2
        cable(
            m,
            [
                (0.24, -0.03, high + 0.27),
                (0.36, -0.035, high + 0.3),
                (side + 0.02, -0.025, high + 0.18),
                (side - 0.02, -0.018, high * 0.8),
                (side + 0.025, -0.018, high * 0.55),
                (side - 0.01, -0.018, high * 0.33),
                (side + 0.03, -0.02, 0.33),
                (side + 0.1, -0.03, 0.27),
                (side + 0.17, -0.035, 0.3),
            ],
        )
        for z in (high * 0.8, high * 0.55, high * 0.33):
            with m.at(side + 0.0, -0.014, z):
                m.box(0.055, 0.03, 0.028, "#8f94a8", bevel=0.006)
        with m.at(side + 0.17, 0, 0.33):
            socket(m)
    # A mat to wipe feet on.
    with m.at(x - 0.02, D / 2 - 0.3):
        study.rounded(m, 0.72, 0.36, 0.012, 0.03, "#45456c")
        for k in range(15):
            with m.at(-0.308 + 0.044 * k, 0, 0.012):
                m.box(0.026, 0.3, 0.007, ("#6e6ea0", "#7c7cb0")[k % 2], bevel=0.003)


def leaf(m, wide, high):
    """Of wood in broad strokes, with a tall frosted pane, a sign on a cord, a plate to push and hinges. The middle of its foot is on the
    origin."""
    wood, light, dark = "#a9724f", "#c69570", "#6e432c"
    w, h, y = wide - 0.03, high - 0.02, 0.05
    left, right, low, top = -w / 2 + 0.105, w / 2 - 0.105, 0.24, h - 0.12
    stiles = ((-w / 2, left, 0, h), (right, w / 2, 0, h), (left, right, 0, low), (left, right, top, h))
    for k, (x1, x2, z1, z2) in enumerate(stiles):
        with m.at((x1 + x2) / 2, y, 0.012 + z1):
            m.box(x2 - x1, 0.045, z2 - z1, wood, bevel=0.005)
            for j in range(3):  # its grain
                along = (z2 - z1) * (0.2 + 0.25 * j)
                points = (
                    [((x2 - x1) * (t / 5 - 0.5) * 0.8, along + 0.02 * math.sin(t + j + k)) for t in range(6)]
                    if k > 1
                    else [
                        ((x2 - x1) * (0.2 * j - 0.2) + 0.006 * math.sin(t + j), (z2 - z1) * (0.08 + 0.14 * t + 0.03 * j)) for t in range(6)
                    ]
                )
                with m.at(y=-0.0232):
                    finds.ink_line(m, points, (light, mixed(wood, dark, 0.4))[j % 2], 0.007)
    with m.at(0, y, 0.012):
        for x1, x2, z1, z2 in (
            (left, left + 0.02, low, top),
            (right - 0.02, right, low, top),
            (left, right, low, low + 0.02),
            (left, right, top - 0.02, top),
        ):
            block(m, (x1 + x2) / 2, 0, z1, x2 - x1, 0.056, z2 - z1, dark, 0.004)
        glass = lambda p: mixed(mixed("#7fb0c4", "#a8d2e0", smooth(p.z / high)), "#d8f0f6", smooth(1 - abs(p.x * 1.6 + p.z - 0.8) / 0.16))  # noqa: E731
        xs = [left + 0.02 + (right - left - 0.04) * k / 12 for k in range(13)]
        rows = [low + 0.02 + (top - low - 0.04) * k / 24 for k in range(25)]
        m.sheet([[(x, -0.006, z) for x in xs] for z in rows], glass, blend=True, material="glow")
        m.sheet([[(x, 0.006, z) for x in reversed(xs)] for z in (rows[0], rows[-1])], "#9ac6d6", material="glow")
        with m.at(-0.02, -0.012, 0.86, tilt=90):  # a sucker with a cord
            m.lathe([(0.03, 0), (0.028, 0.008), (0.012, 0.012), (0.012, 0.03), (0, 0.032)], "#5c5c60", sides=14)
        with m.at(0.015, -0.034, 0.7, lean=-14):
            m.tube([(-0.1, 0.004, 0.05), (-0.055, 0.004, 0.162), (0.09, 0.004, 0.05)], 0.004, "#33333a", sides=5)
            cushion(m, [(-0.135, -0.05), (0.135, -0.05), (0.135, 0.05), (-0.135, 0.05)], 0.012, "#4a3a18", soft=0.97)
            with m.at(y=-0.0125):
                patch(m, [(-0.125, -0.041), (0.125, -0.041), (0.125, 0.041), (-0.125, 0.041)], "#f4d23c", thick=0.002)
                with m.at(y=-0.002):
                    m.text("OPEN", 0.052, "#3a2c18", depth=0.003, bold=0.02)
        block(m, right - 0.01, -0.028, 0.42, 0.115, 0.01, 0.15, "#e8973c", 0.004)
        block(m, right - 0.01, -0.034, 0.432, 0.09, 0.004, 0.126, "#f7e3bc", 0.002)
        with m.at(right - 0.012, -0.0365, 0.488):  # a flipper that pushes
            patch(
                m,
                loop([(-0.018, -0.045), (0.012, -0.045), (0.026, 0.0), (0.018, 0.045), (-0.012, 0.035), (-0.03, 0.0)], 18),
                "#3a2c18",
                thick=0.002,
            )
        for z in (0.12, high - 0.24):
            block(m, -w / 2 + 0.03, -0.026, z, 0.06, 0.012, 0.1, "#8f94a8", 0.004)
            with m.at(-w / 2 + 0.004, -0.03, z - 0.005):
                m.cyl(0.011, 0.11, "#c9cddd", sides=8)


def cable(m, points, color="#4c4c6c", r=0.011, count=48):
    m.tube(curve(points, count), r, color, sides=7)


def socket(m):
    """On a wall that faces -Y, with a plug in one of its two sides."""
    with m.at(z=-0.055), m.at(y=-0.009):
        m.box(0.13, 0.018, 0.11, "#d9d9e6", bevel=0.006)
    for s in (-1, 1):
        with m.at(s * 0.03, -0.018, 0):
            block(m, 0, 0, -0.032, 0.042, 0.004, 0.064, "#b9b9cc", 0.002)
            for x in (-0.009, 0.009):
                block(m, x, -0.002, 0.004, 0.005, 0.004, 0.016, "#3c3c50")
    with m.at(-0.03, -0.035, -0.006):
        m.box(0.034, 0.03, 0.036, "#55556e", bevel=0.007)


# --- the fitting rooms ---


def hut(m):
    brown, dark, light = "#94725f", "#5c4236", "#b8937e"
    near, far = by_hut(-WIDE, 0), by_hut(WIDE, 0)
    side = [(-W / 2, 0.26), (-3.05, 0.06), (-2.8, -0.015), near]
    side = [(x, y) for x, y, _ in curve([(*p, 0) for p in side], 15)]
    # Its round side toward the viewer, of one bent sheet of wood, lighter where the light from the floor falls on it.
    levels = [HIGH * k / 14 for k in range(15)]

    def wood(p):
        across, up = (p.x + W / 2) / 0.65, p.z / HIGH
        glow = max(0, 1 - math.hypot((across - 0.55) / 0.75, (up - 0.45) / 0.6))
        return mixed(mixed(dark, brown, 0.35 + 0.65 * smooth(across * 1.3)), light, 0.75 * glow)

    m.sheet([[(x, y, z) for x, y in side] for z in levels], wood, blend=True, smooth=True)
    for k in range(5):  # its grain
        i, z = 2 + k * 2, 0.16 + 0.24 * k
        line = [(*side[i + (t // 4)], z + 0.06 * t) for t in range(5)]
        m.tube([(x, y - 0.0005, h) for x, y, h in line], 0.0025, mixed(brown, dark, 0.6), sides=3)
    swept(m, side, [(0, 0), (0.028, 0), (0.028, 0.07), (0.012, 0.085), (0, 0.085)], dark)
    with m.at(z=HIGH - 0.05):
        swept(m, side, [(-0.03, 0), (0.026, 0), (0.034, 0.015), (0.034, 0.05), (0.022, 0.062), (-0.03, 0.062)], light)
    with m.at(*HUT[:2], turn=HUT[2]):
        deep = 0.46
        for k, x in enumerate((-WIDE, -APART / 2, APART / 2, WIDE)):  # posts, with a wall behind each
            block(m, x, 0.0, 0, 0.055, 0.06, HIGH, (light, brown, brown, light)[k], 0.008)
            block(m, x, deep / 2, 0, 0.025, deep, HIGH - 0.08, brown)
        block(m, 0, deep, 0, 2 * WIDE, 0.02, HIGH - 0.08, "#c9a68c")
        m.sheet([[(x, y, 0.003) for x in (-WIDE, WIDE)] for y in (0, deep)], "#a8805a")
        for k in (-1, 0, 1):  # in each a warm light, a hook with something on it, and a stool
            with m.at(k * APART, deep - 0.012):
                m.sheet(
                    [[(x, 0, z) for x in (-0.26, 0, 0.26)] for z in (0.02, 0.5, 1.0, HIGH - 0.1)],
                    lambda p: mixed("#a07a60", "#f8dcae", p.z / HIGH),
                    blend=True,
                )
                if k == 1:  # whose curtain is always a little open
                    with m.at(-0.08, -0.02, 1.1):
                        sport.jacket(m, "#3f78c4", "hoodie", seed=6)
            with m.at(k * APART - 0.12, 0.3):
                f.stool(m, "#8a5a3c")
            with m.at(k * APART):
                m.tube([(-0.285, 0.0, CURTAIN[1] + 0.012), (0.285, 0.0, CURTAIN[1] + 0.012)], 0.011, "#c9a23a", sides=8)
                with m.piece(f"curtain{k + 1}", CURTAIN[0] / 2, -0.012, 0), m.at(CURTAIN[0] / 2, -0.012):
                    curtain(m, *CURTAIN, CLOTH[k + 1], k)
        # Across the front, over the curtains, with a board on top that things stand on.
        block(m, 0, -0.01, HIGH - 0.13, 2 * WIDE, 0.05, 0.13, brown, 0.008)
        with m.at(-0.01, -0.075, HIGH - 0.005, lean=-1.2):
            name_board(m)
        block(m, 0.56, 0.21, HIGH - 0.035, 0.82, 0.36, 0.115, light, 0.012)
        for x in (-0.48, -0.08, 0.2):  # bars between the panes on top
            block(m, x, 0.24, HIGH - 0.052, 0.03, 0.5, 0.04, brown, 0.006)
    # Milky panes on top, bright where the lamps shine down on them.
    corners = [near, far, by_hut(WIDE, 0.4), (-2.36, D / 2), (-W / 2, D / 2), *side[:-1]]
    spots = [by_hut(x, 0.2) for x in LAMPS]

    def milky(p):
        lit = max(smooth(1.1 - math.hypot(p.x - x, p.y - y) / 0.3) for x, y in spots)
        return mixed(mixed("#7f8cb0", "#b9c6dc", smooth((1.6 - p.y) / 1.6)), "#fffbea", lit)

    grid = [[(-3.2 + 0.09 * i, -0.08 + 0.09 * k, HIGH - 0.045) for i in range(17)] for k in range(27)]
    m.pierced(grid, (), milky, outline=corners, blend=True, material="glow")
    with m.at(z=HIGH - 0.05):
        swept(m, [far, by_hut(WIDE, 0.4), (-2.36, D / 2)], [(-0.02, 0), (0.02, 0), (0.02, 0.06), (-0.02, 0.06)], light)
    m.sheet([[(*far, z), (*by_hut(WIDE, 0.42), z)] for z in (0, HIGH)], dark)
    for x, y in spots:
        with m.at(x, y):
            m.lamp(z=HIGH + 0.18, color="#ffe2a8", strength=0.9, reach=0.75)
    head_on_a_stand(m, side)


def curtain(m, wide, high, color, seed):
    """From the origin to its left, `wide` and `high`, in deep folds that wander, with a hem and rings over it."""
    dark, light = mixed(color, "#43100e", 0.74), mixed(color, "#ffe4d0", 0.26)
    across, up, folds = 42, 24, 3.5 + 0.5 * (seed % 2)

    def wave(u, v):
        """How far out the cloth is, -1 to 1, from its left to its right and from its foot up."""
        wander = 1.15 * math.sin(v * 5.2 + seed * 2.1 + u) + 0.35 * math.sin(v * 11 + seed + u * 2)
        return 0.84 * math.sin(math.tau * folds * u + wander + seed) + 0.16 * math.sin(math.tau * folds * 2.3 * u + wander * 1.4 + seed * 3)

    tones, rows = {}, []
    for j in range(up + 1):
        v, row = j / up, []
        for i in range(across + 1):
            u = i / across
            out, much = wave(u, v), 0.038 * (1.05 - 0.55 * v) * min(1, 0.3 + 6 * u, 0.3 + 6 * (1 - u))
            p = (
                -wide * (1 - u) + 0.008 * math.sin(v * 6 + u * 9 + seed),
                -much * out,
                0.018 + (high - 0.018) * v + (0.012 * math.sin(u * 23 + seed) if j == 0 else 0),
            )
            row.append(p)
            tones[corner(p)] = 0.5 + 0.44 * out - 0.18 * (v < 0.03) + 0.1 * v
        rows.append(row)

    def cloth(p):
        tone = tones[tuple(p)]
        return mixed(color, light, (tone - 0.5) * 1.8) if tone > 0.5 else mixed(color, dark, (0.5 - tone) * 2.1)

    m.sheet(rows, cloth, blend=True, smooth=True)
    m.sheet([[(x, y - 0.0015, z + up) for x, y, z in rows[1]] for up in (-0.012, -0.003)], dark, smooth=True)
    for k in range(8):
        with m.at(-wide * (k + 0.5) / 8, 0, high + 0.008, lean=90):
            m.lathe([(0.018, -0.003), (0.021, 0), (0.018, 0.003), (0.015, 0), (0.018, -0.003)], "#e0bf5a", sides=12, open_ends=(True, True))


def name_board(m):
    """An orange board with wavy edges on a darker one, with letters that dance."""
    w, h = 1.72, 0.27

    def board(k, thick):
        top = [(w / 2 * (1 - 2 * t / 20) * k, h / 2 * k + 0.012 * math.sin(t * 0.9)) for t in range(21)]
        foot = [(-w / 2 * (1 - 2 * t / 20) * k, -h / 2 * k + 0.01 * math.sin(t * 0.8 + 1)) for t in range(21)]
        cushion(m, [*foot, *top], thick, "#c67a34" if k == 1 else "#ee7c30", soft=0.99)

    board(1, 0.03)
    with m.at(y=-0.024):
        board(0.9, 0.014)
    for x in (-w / 2 + 0.05, w / 2 - 0.05):
        for z in (-0.08, 0.08):
            with m.at(x, 0, z, tilt=90):
                m.cyl(0.012, 0.006, "#8a5a2a", sides=8)
    text, x = "TRY IT ON", -0.62
    for k, letter in enumerate(text):
        wide = {" ": 0.1, "I": 0.09}.get(letter, 0.165)
        x += wide / 2
        if letter != " ":
            with m.at(x, -0.038, 0.008 * (-1) ** k, lean=(-5, 4, -3, 6, -4)[k % 5]):
                m.text(letter, 0.158, "#7a3414", depth=0.006, bold=0.05)
                with m.at(y=-0.005):
                    m.text(letter, 0.158, "#ffe58a", depth=0.008, bold=0.012)
        x += wide / 2


def head_on_a_stand(m, side):
    """On the hut's round side: a head in a helmet and goggles over a padded vest, on a pipe out of the wall."""
    x, y = side[9]
    with m.at(x, y, 0.66, turn=-8, scale=1.36):
        blue, pale, dark = "#8d9cc8", "#c3cdea", "#5a688f"
        m.tube(bent([(0, 0.02, -0.12), (0, -0.09, -0.12), (0, -0.09, 0.3)], 0.05, 5), 0.016, "#8f94a8", sides=10)
        with m.at(y=0.0, z=-0.12, tilt=90):
            m.lathe([(0.045, 0), (0.045, 0.012), (0.02, 0.02)], "#8f94a8", sides=16)
        with m.at(0, -0.09):
            m.lathe(
                [(0.05, 0), (0.085, 0.02), (0.092, 0.1), (0.1, 0.19), (0.09, 0.24), (0.045, 0.268), (0, 0.27)],
                lambda p: mixed(blue, dark, 0.4 + 5 * p.y),
                sides=22,
                squash=0.62,
                blend=True,
            )
            for s in (-1, 1):
                for row in range(3):  # its pads, two and two
                    with m.at(s * 0.043, -0.054 + 0.004 * row * (row - 1), 0.03 + row * 0.069, turn=s * 17):
                        cushion(
                            m,
                            [
                                (px * 0.038, 0.03 + pz * 0.028)
                                for px, pz in (
                                    (
                                        math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)),
                                        math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a)),
                                    )
                                    for a in (math.tau * (k + 0.5) / 20 for k in range(20))
                                )
                            ],
                            0.022,
                            pale if row != 1 else mixed(pale, blue, 0.4),
                        )
                with m.at(s * 0.098, 0, 0.215, lean=s * 22):
                    m.ball(0.04, pale, scale=(1, 0.9, 0.5), sides=12)
            m.cyl(0.02, 0.32, "#8f94a8", sides=10)
            with m.at(0, 0, 0.375, tilt=-14):
                m.ball(0.08, "#4664b0", scale=(1, 0.98, 1.02), sides=18)
                m.lathe(
                    [(0.086, 0.026), (0.094, 0.034), (0.088, 0.06), (0.064, 0.088), (0.03, 0.1), (0, 0.102)],
                    lambda p: mixed("#f8f9ff", "#b4bcd8", 0.45 - 5 * p.z * 0.8 + 3 * p.y),
                    sides=22,
                    blend=True,
                )
                turns = [math.radians(-155 + 10 * k) for k in range(14)]
                for z1, z2, r, color in ((-0.034, 0.03, 0.089, "#3a2c30"), (-0.025, 0.021, 0.0955, "#f07a24")):
                    ring = [
                        [(r * k * math.cos(a), r * k * math.sin(a), z) for a in turns]
                        for z, k in ((z1, 0.93), ((z1 + z2) / 2, 1.02), (z2, 0.97))
                    ]
                    m.sheet(ring, color)
                m.sheet(
                    [
                        [
                            (0.099 * math.cos(math.radians(a)), 0.099 * math.sin(math.radians(a)), z)
                            for a in range(-125 + shift, -105 + shift, 5)
                        ]
                        for z, shift in ((-0.014, 0), (0.013, 8))
                    ],
                    "#ffc890",
                )
    with m.at(-2.68, 0.008, 0.36, turn=12):
        socket(m)


def on_the_hut(m):
    """The two dummies on its roof, with a card between them, and its lamps, each on an arm from the left wall."""
    with m.at(*HUT[:2], turn=HUT[2]):
        with m.at(0.43, 0.22, HIGH + 0.08, turn=-46, scale=1.18):
            sport.hockey_player(m)
            with m.at(0.14, -0.175, 0.2, turn=6, lean=17):
                card(m)
        with m.at(0.83, 0.17, HIGH + 0.08, turn=-52, scale=1.12):
            sport.cheerleader(m)
    for along in LAMPS:
        x, y = by_hut(along, 0.2)
        lamp_arm(m, -W / 2 - 0.06, x, y)
        with m.at(x, y, H + 0.09):
            with m.at(z=-0.028):
                m.cyl(0.032, 0.056, "#4c4c6c", sides=12)
            bell_lamp(m, 0.25, "#e2623a", "#f7a27c", 0.155)


def card(m):
    """Yellow, held up on the origin, with a cheer on it."""
    w, h = 0.25, 0.17
    m.slab([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], 0.012, "#ffd21c", back_face=True)
    with m.at(0, -0.002, -0.036):
        m.text("GO!", 0.09, "#a8481c", depth=0.003, bold=0.03)


def lamp_arm(m, wall, x, y):
    """Out from the top of a side wall to where a lamp hangs."""
    m.tube(bent([(wall, y, H + 0.04), (wall, y, H + 0.09), (x, y, H + 0.09)], 0.05, 4), 0.02, TRIM_DARK, sides=10)


def bell_lamp(m, drop, color, light, r):
    """Hangs from the origin on a cord that has a kink: a wide shade with a rim, open below, and a bulb."""
    m.tube(curve([(0, 0, 0), (0.006, 0, -drop * 0.3), (-0.007, 0, -drop * 0.6), (0, 0, -drop)], 12), 0.0085, "#8a8a9c", sides=6)
    with m.at(z=-drop):
        m.lathe([(0.024, -0.05), (0.026, -0.01), (0.012, 0.004), (0, 0.004)], mixed(color, "#ffffff", 0.2), sides=14)
        with m.at(z=-0.05 - r * 0.52):
            side = [(r, 0), (r * 1.03, 0.006), (r, 0.014), (r * 0.86, r * 0.22), (r * 0.5, r * 0.42), (r * 0.2, r * 0.53)]
            m.lathe(side, lambda p: mixed(color, light, 0.3 + 6 * (p.z - 0.03) - 3 * p.y), sides=28, blend=True, open_ends=(True, True))
            m.sheet(
                [
                    [(k * math.cos(a), -k * math.sin(a), z) for a in (math.tau * i / 28 for i in range(29))]
                    for k, z in ((r * 0.98, 0.002), (r * 0.5, r * 0.36), (0.01, r * 0.44))
                ],
                "#fff0b8",
                material="glow",
            )
            with m.at(z=r * 0.12):
                m.ball(r * 0.3, "#fffbe0", sides=14, material="glow")


# --- along the back wall ---


def clothes(m):
    with m.at(-1.62, D / 2):
        with m.at(z=1.12):
            sport.clothes_pipe(m, 0.62, ((-0.2, 24, "#4a68b4", "zip"), (-0.02, 20, "#7d9ad0", "buttons"), (0.17, 14, "#a4523a", "jumper")))
        with m.at(z=0.62):
            sport.clothes_pipe(
                m, 0.62, ((-0.21, 20, "#e8862c", "hoodie"), (-0.03, 16, "#e6bc2c", "buttons"), (0.17, 12, "#d8469c", "buttons")), hang=0.19
            )
    with m.at(-1.6, 1.98, turn=-20):  # what has fallen down
        sport.heap(m, 0.17, "#efb63e", 3)
        with m.at(0.13, 0.05, 0.004, turn=50):
            sport.heap(m, 0.1, "#c8763c", 8)
    m.spot("browse", -1.55, 1.42, turn=180)


def snowboards(m):
    """On a pole with a fork for each, over a box of boots."""
    steel = "#5c5c74"
    m.tube([(0, 0.03, 0), (0, 0.03, 1.42)], 0.028, steel, sides=12)
    yellow, blue = "#f0dc3a", "#3a4cc0"
    boards = (
        ("#2f3f9e", [(c, "#58b4f0") for c in sport.chevrons(4, 0.19, -0.27, 0.13)], 9),
        (
            "#f0a238",
            [(c, "#c8482c") for c in ([(x, -0.05), (x + 0.03, -0.05), (x + 0.03, 0.05), (x, 0.05)] for x in (-0.29, -0.23, -0.17))]
            + [(disc(0.12, 0, 0.045), "#d8542f"), (disc(0.25, 0, 0.03), "#d8542f")],
            13,
        ),
        ("#3c8a48", [([(x, -0.05), (x + 0.09, 0.0), (x, 0.05)], yellow) for x in (-0.28, -0.1, 0.08, 0.24)], 17),
        (
            "#ea8862",
            [(ellipse(0.05, 0.032, 14, -0.24, 0), "#b8302c"), (ellipse(0.05, 0.032, 14, -0.04, 0), "#b8302c")]
            + [(c, "#b8302c") for c in sport.chevrons(2, 0.19, 0.1, 0.11)],
            16,
        ),
        (yellow, [(c, blue) for c in sport.chevrons(4, 0.19, -0.29, 0.13, 0.045)], 21),
    )
    for k, (color, patches, slant) in enumerate(boards):
        z = 0.58 + 0.187 * k
        with m.at(0, 0.03, z):
            m.tube([(0, 0, 0), (0, -0.07, 0.02)], 0.018, steel, sides=8)
            with m.at(z=-0.02):
                m.cyl(0.04, 0.04, "#8f94a8", sides=12)
        with m.at(0.015 * (-1) ** k, -0.09 - 0.012 * (k % 2), z + 0.01, tilt=-24, lean=-slant):
            sport.snowboard(m, 0.75, 0.19, color, patches)
    with m.at(0, 0.165, 1.625):
        sport.shield(m, 0.29)


def box_of_boots(m):
    wood, light, dark = "#7a5644", "#a07a62", "#4c342a"
    w, deep, h = 0.68, 0.27, 0.17
    m.box(w - 0.02, deep - 0.02, h - 0.02, dark)
    for k in range(2):
        for s in (-1, 1):
            block(m, 0, s * deep / 2, 0.006 + k * 0.083, w, 0.02, 0.076, (wood, mixed(wood, light, 0.3))[k], 0.005)
        for s in (-1, 1):
            block(m, s * w / 2, 0, 0.006 + k * 0.083, 0.02, deep, 0.076, (mixed(wood, light, 0.25), wood)[k], 0.005)
    for s in (-1, 1):
        block(m, s * (w / 2 - 0.02), -deep / 2 - 0.006, 0, 0.05, 0.03, h + 0.005, light, 0.005)
        for z in (0.045, 0.13):
            with m.at(s * (w / 2 - 0.02), -deep / 2 - 0.02, z, tilt=90):
                m.cyl(0.006, 0.004, dark, sides=6)
    with m.at(z=h - 0.03):
        block(m, 0, 0, 0, w - 0.02, deep - 0.02, 0.02, dark)
    red, blue = "#b0402c", "#4aa4dc"
    for x, y, z, turn, tilt, lean, color, kind in (
        (-0.235, -0.03, h - 0.01, -34, 0, 0, red, "laced"),
        (0.02, -0.045, h - 0.01, 16, 0, 0, red, "laced"),
        (0.115, 0.06, h - 0.01, 38, 0, 0, "#3f8a44", "rubber"),
        (0.255, -0.015, h - 0.01, 24, 0, 0, blue, "buckled"),
        (0.455, -0.07, 0.0, 38, 0, 0, blue, "buckled"),
    ):
        with m.at(x, y, z, turn=turn, tilt=tilt, lean=lean, scale=1.25):
            sport.boot(m, color, kind)


def surfboards(m):
    pink, white = "#ee7f96", "#fff6ee"
    long, wide, size = 1.2, 0.33, 1.2 / 1.36  # the patches are made for one of 1.36
    flowers = ((0.05, 1.12, 0.052), (-0.06, 0.84, 0.058), (0.07, 0.56, 0.062), (-0.045, 0.27, 0.055), (0.05, 0.1, 0.042))
    stock = (
        (
            pink,
            "#f9c4cc",
            [(stripe(-0.16, -0.075, 0, 1.3), "#f6a4b2"), (stripe(-0.02, 0.045, 0, 1.3), "#d95c78"), (stripe(0.1, 0.16, 0, 1.3), "#f6a4b2")]
            + [(blossom(x, z, r), white) for x, z, r in flowers]
            + [(disc(x, z, r * 0.24, 10), "#e2506e") for x, z, r in flowers],
        ),
        ("#fff01c", "#fffbe8", [(stripe(-0.013, 0.013, 0.1, 1.24), "#d8362c")]),
        (
            "#d8281e",
            "#f28a22",
            [
                (flames(0.36, -0.01, 1.1, 5, 1), "#f6a024"),
                (flames(0.29, -0.01, 0.7, 5, 4), "#fce04a"),
                (loop([(0.0, 1.24), (-0.045, 1.12), (-0.03, 1.0), (0, 0.93), (0.03, 1.0), (0.045, 1.12)], 20), "#8c1410"),
            ],
        ),
    )
    for k, (color, rail, patches) in enumerate(stock):
        with m.at(-0.36 + 0.36 * k, D / 2 - 0.095, 0.012, tilt=-1):
            patches = [([(x, z * size) for x, z in outline], tone) for outline, tone in patches]
            surfboard(m, long, wide, color, patches, "gun" if k == 2 else "short", rail=rail, thick=0.035)
    with m.at(0, D / 2):
        sport.board_holder(m, (-0.545, -0.18, 0.18, 0.545), (0.22, 0.7))
    m.spot("browse", 0.74, 1.46, turn=165)


def surf_poster(m):
    """A fish on a yellow board, on a wave that curls over it."""
    w, h = 0.56, 0.68
    half, tall = w / 2, h / 2
    with m.at(y=-0.004):
        patch(
            m,
            [(-half - 0.02, -tall - 0.02), (half + 0.02, -tall - 0.02), (half + 0.02, tall + 0.02), (-half - 0.02, tall + 0.02)],
            "#f4f0e4",
            thick=0.006,
        )
    sheet = [(-half, -tall), (half, -tall), (half, tall), (-half, tall)]
    curl = loop(
        [
            (-0.28, 0.1),
            (-0.24, 0.22),
            (-0.13, 0.29),
            (0.0, 0.27),
            (0.07, 0.19),
            (0.05, 0.12),
            (0.0, 0.16),
            (-0.06, 0.19),
            (-0.13, 0.15),
            (-0.15, 0.05),
            (-0.09, -0.06),
            (0.05, -0.12),
            (0.28, -0.1),
            (0.28, -0.34),
            (-0.28, -0.34),
        ],
        80,
    )
    foam = loop(
        [
            (-0.28, 0.1),
            (-0.24, 0.22),
            (-0.13, 0.29),
            (0.0, 0.27),
            (0.07, 0.19),
            (0.05, 0.12),
            (0.01, 0.2),
            (-0.05, 0.235),
            (-0.13, 0.235),
            (-0.2, 0.18),
            (-0.24, 0.1),
        ],
        60,
    )
    inside = [(max(-half, min(half, x)), max(-tall, z)) for x, z in curl]
    board = [
        (x * math.cos(0.2) - z * math.sin(0.2) + 0.06, x * math.sin(0.2) + z * math.cos(0.2) - 0.05) for x, z in ellipse(0.185, 0.026, 28)
    ]
    body = ellipse(0.075, 0.048, 24, 0.075, 0.035)
    patches = [
        (ellipse(0.055, 0.055, 24, 0.19, 0.24), "#ffe36a"),
        (inside, "#1f86b4"),
        ([(max(-half, x), z) for x, z in foam], "#eefaff"),
        (
            loop(
                [(-0.24, -0.02), (-0.18, 0.02), (-0.08, -0.12), (0.1, -0.19), (0.27, -0.17), (0.27, -0.21), (0.08, -0.24), (-0.12, -0.18)],
                40,
            ),
            "#5cc0dc",
        ),
        (board, "#f8d92c"),
        ([(0.01, 0.035), (-0.055, 0.085), (-0.045, 0.035), (-0.055, -0.01)], "#e0662a"),
        ([(0.04, 0.075), (0.115, 0.07), (0.085, 0.115)], "#e0662a"),
        (body, "#f4883a"),
        (ellipse(0.014, 0.016, 12, 0.115, 0.045), "#ffffff"),
        (ellipse(0.007, 0.008, 8, 0.118, 0.045), "#1c1c28"),
        *(
            (disc(x, z, r, 10), "#eefaff")
            for x, z, r in ((0.1, 0.2, 0.012), (0.12, 0.15, 0.009), (-0.1, -0.03, 0.012), (-0.16, -0.07, 0.01), (0.21, 0.0, 0.01))
        ),
    ]
    m.painted(
        sheet, patches, "#58c4e4", lambda x, z: (x, -0.0135 - 0.012 * max(0, x / half - 0.75) * max(0, -z / tall - 0.6) * 9, z), step=0.06
    )
    text = "RIDE IT!"
    for k, letter in enumerate(text):
        with m.at(-0.225 + 0.063 * k, -0.017, -0.262 + 0.01 * math.sin(k * 1.4), lean=(-7, 4, -4, 6)[k % 4]):
            if letter != " ":
                m.text(letter, 0.072, "#ffd63a", depth=0.004, bold=0.04)
    for x in (-half + 0.02, half - 0.02):
        with m.at(x, -0.014, tall - 0.02):
            m.ball(0.013, "#f0c43a", sides=10)


# --- the till ---


TILL = (2.42, 0.6, -66)


def counter(m):
    """Two boxes of plywood, the farther one higher, with thick worn tops. It faces -Y, and the higher end is on the left."""
    front, dark, light, top = "#bf9080", "#744a3e", "#d8b0a0", "#d2b698"
    for x1, x2, h, deep in ((-0.66, -0.13, 0.42, 0.42), (-0.13, 0.66, 0.33, 0.47)):
        w, x = x2 - x1, (x1 + x2) / 2
        block(m, x, 0.01, 0, w - 0.03, deep - 0.05, 0.05, dark)
        with m.at(x, 0, 0.045):
            m.box(w, deep, h - 0.08, front)
            rows = [[(-w / 2 + 0.012 + (w - 0.024) * i / 8, -deep / 2 - 0.004, (h - 0.08) * k / 5) for i in range(9)] for k in range(6)]
            m.sheet(
                rows, lambda p, w=w: mixed(mixed(front, dark, 0.45 - 1.5 * p.z), light, 0.5 * max(0, math.sin(p.x * 5 + 2))), blend=True
            )
            for s in (-1, 1):
                block(m, s * (w / 2 - 0.012), -deep / 2 - 0.008, 0, 0.024, 0.018, h - 0.08, light, 0.004)
        cap = [
            (-deep / 2 - 0.035, 0.004),
            (-deep / 2 - 0.04, 0.02),
            (-deep / 2 - 0.03, 0.036),
            (deep / 2 + 0.02, 0.036),
            (deep / 2 + 0.02, 0),
        ]
        with m.at(x, 0, h - 0.036):
            f.strip(m, w + 0.05, [(-deep / 2 - 0.03, 0), *cap][::-1], lambda face: top if face.normal.z > 0.6 else "#b8743c")
        with m.at(x, -0.008, h + 0.0012):
            study.grained(m, w, deep, top, seed=round(h * 100), lines=6, knots=1)
    # At its near end, seen from the front: scratches, and a sticker.
    with m.at(0.6605, 0, 0, turn=90):
        for a, b in (((-0.02, 0.12), (0.03, 0.21)), ((0.02, 0.1), (0.05, 0.16)), ((-0.16, 0.2), (-0.13, 0.24))):
            finds.ink_line(m, [a, b], dark, 0.007)
        with m.at(0.13, -0.002, 0.2, lean=10):
            f_star(m, 0.045)
    with m.at(0.27, -0.243, 0.14, lean=-4):
        patch(m, [(-0.17, -0.06), (0.17, -0.06), (0.17, 0.06), (-0.17, 0.06)], "#f4d23c", y=0.0, thick=0.006)
        patch(m, [(-0.155, -0.047), (0.155, -0.047), (0.155, 0.047), (-0.155, 0.047)], "#4a4a86", y=-0.006, thick=0.002)
        with m.at(y=-0.009):
            m.text("NEW GEAR", 0.039, "#ffe58a", depth=0.004, bold=0.02)


def f_star(m, r):
    m.slab(
        [(r * k * math.sin(a), r * k * math.cos(a)) for a, k in ((-math.pi * i / 5, 1 if i % 2 == 0 else 0.45) for i in range(10))],
        0.003,
        "#f0c42f",
    )


def till(m):
    with m.at(*TILL[:2], turn=TILL[2]):
        counter(m)
        with m.at(-0.42, 0.02, 0.42, turn=8, scale=1.25):
            cafe.cash_register(m, "#b4b6c6", 0.24)
        cable(
            m,
            [
                (-0.56, -0.1, 0.45),
                (-0.68, -0.16, 0.43),
                (-0.71, -0.2, 0.3),
                (-0.7, -0.24, 0.17),
                (-0.66, -0.27, 0.09),
                (-0.7, -0.24, 0.013),
                (-0.82, -0.12, 0.013),
                (-0.92, 0.1, 0.013),
            ],
            "#8a8a9c",
            0.012,
        )
        with m.at(0.06, -0.08, 0.331, turn=14, scale=1.15):
            study.sheets(m, 3, seed=6)
        with m.at(0.1, 0.06, 0.336, turn=70):
            finds.pencil(m)
        with m.at(0.44, 0.06, 0.33, turn=20):
            gear.telephone(m, colors=("#a8485c", "#6a2434", "#cc7084"))
        with m.at(0.32, -0.15, 0.331, turn=-16):
            catalogue(m)
        m.spot("order", -0.36, -0.46, turn=180)
        m.spot("order", 0.16, -0.48, turn=180)
        with m.at(-0.12, 0.43):
            d.staff(m, 0, 0)


def catalogue(m):
    """Lying on the origin: violet, with a skier's tracks down a hill on its cover."""
    m.box(0.13, 0.17, 0.004, "#5a3a94")
    block(m, 0.003, 0, 0.004, 0.124, 0.162, 0.016, "#f4f0e4")
    block(m, 0, 0, 0.02, 0.13, 0.17, 0.004, "#8a63c8", 0.001)
    with m.at(0, 0, 0.0245), m.at(tilt=-90):
        hill = [(-0.055, 0.07), (-0.055, 0.0), (0.0, 0.02), (0.055, -0.02), (0.055, 0.07)][::-1]
        m.slab(hill, 0.0006, "#f4f0ff")
        for s in (-0.007, 0.007):
            with m.at(y=-0.0006):
                finds.ink_line(m, [(-0.03 + s, 0.012), (0.005 + s, 0.03), (-0.012 + s, 0.05), (0.02 + s, 0.068)], "#5a3a94", 0.004)
        with m.at(0, 0, -0.045), m.at(lean=180):
            m.text("GEAR", 0.026, "#ffe58a", depth=0.001, bold=0.02)


def right_lamp(m):
    """A yellow lamp on an arm from the right wall, and its light in the air."""
    x, y, z = YELLOW_LAMP
    top = H + 0.09
    lamp_arm(m, W / 2 + 0.06, x, y)
    with m.at(x, y, top):
        with m.at(z=-0.028):
            m.cyl(0.032, 0.056, "#4c4c6c", sides=12)
        bell_lamp(m, top - z - 0.13, "#eccb40", "#fff2a0", 0.205)
    m.lamp(x, y, z - 0.03, "#fff0b0", strength=0.5, reach=1.5)
    # Only what is before the lamp, seen from the front, so that it isn't added twice.
    turns = [math.radians(180 + 7.5 * k) for k in range(25)]
    rows = []
    for t in (1, 0.8, 0.6, 0.4, 0.2, 0):
        r = 0.18 + 0.5 * t
        rows.append([(x + r * math.cos(a), y + r * math.sin(a), z - 0.03 - 1.25 * t) for a in turns])

    def haze(p):
        t = min(1, max(0, (z - 0.03 - p.z) / 1.25))
        side = abs(p.x - x) / (0.18 + 0.5 * t)
        return mixed("#000000", "#fff0b8", 0.3 * (1 - t) ** 1.1 * max(0, 1 - side**2) ** 0.7)

    with m.piece("haze", x, y, z):  # which the game leaves out of the shadows
        m.sheet(rows, haze, blend=True, smooth=True, material="lampshine")


# --- around the floor ---


def loudspeaker(m):
    """High on the left wall, on an arm over the hut's corner, with its cable down to the floor."""
    grey, dark, light = "#6a6c80", "#3e4054", "#9a9cb2"
    with m.at(-W / 2, 0.08, 1.75, turn=90):
        block(m, 0.0, -0.014, -0.08, 0.13, 0.028, 0.16, grey, 0.008)
        m.tube(bent([(0, -0.02, 0), (0, -0.12, 0.03), (0, -0.17, -0.03)], 0.04, 4), 0.02, dark, sides=10)
        with m.at(0, -0.2, -0.24, turn=-40, tilt=8, scale=0.9):
            w, deep, h = 0.27, 0.22, 0.4
            m.box(w, deep, h, lambda face: light if face.normal.z > 0.6 else grey if face.normal.y < -0.6 else dark, bevel=0.018)
            block(m, 0, -deep / 2 - 0.002, 0.02, w - 0.05, 0.01, h - 0.04, "#55576c", 0.004)
            for z, r in ((0.14, 0.092), (0.3, 0.055)):
                with m.at(0, -deep / 2 - 0.006, z, tilt=90):
                    m.lathe(
                        [(r, 0), (r * 1.02, 0.008), (r * 0.9, 0.013), (r * 0.8, 0.004), (r * 0.42, -0.006), (r * 0.36, 0.006), (0, 0.012)],
                        lambda face, r=r: (
                            "#c3c5d6"
                            if math.hypot(*face.calc_center_median()[:2]) > r * 0.84
                            else "#2a2b38"
                            if math.hypot(*face.calc_center_median()[:2]) > r * 0.38
                            else "#8d8fa4"
                        ),
                        sides=24,
                    )
            for x, z in ((-0.105, 0.03), (0.105, 0.03), (-0.105, 0.37), (0.105, 0.37)):
                with m.at(x, -deep / 2 - 0.006, z, tilt=90):
                    m.cyl(0.008, 0.005, light, sides=6)
        cable(
            m,
            [
                (-0.04, -0.05, -0.06),
                (-0.14, -0.02, -0.22),
                (-0.1, -0.016, -0.55),
                (-0.19, -0.016, -0.9),
                (-0.13, -0.018, -1.22),
                (-0.2, -0.035, -1.37),
            ],
            "#26263a",
        )
        with m.at(-0.17, 0, -1.37):
            socket(m)


def cups(m):
    """Won by the shop's team, on a shelf on the right wall."""
    with m.at(W / 2, -0.62, 1.02, turn=-90):
        study.ledge(m, 0.94, 0.2, 0.035, 0.05, "#a87a4c")
        for x in (-0.34, 0.34):
            m.tube(bent([(x, -0.012, -0.15), (x, -0.03, -0.03), (x, -0.16, -0.012)], 0.05, 4), 0.011, "#6a4428", sides=7)
        for x, size, kind in ((-0.3, 0.24, 1), (0.0, 0.32, 0), (0.29, 0.22, 2)):
            with m.at(x, -0.1, 0.035):
                cup(m, size, ("#e8b43a", "#c9cddd", "#cf8450")[kind])


def cup(m, h, metal):
    """With two handles, on a block of dark wood with a plate."""
    light, dark = mixed(metal, "#ffffff", 0.45), mixed(metal, "#3a2410", 0.4)
    m.box(h * 0.42, h * 0.38, h * 0.2, "#4a2c20", bevel=0.008)
    block(m, 0, -h * 0.192, h * 0.05, h * 0.26, 0.004, h * 0.1, light, 0.001)
    with m.at(z=h * 0.2):
        side = [
            (0.15, 0),
            (0.14, 0.04),
            (0.05, 0.08),
            (0.04, 0.2),
            (0.075, 0.23),
            (0.045, 0.26),
            (0.16, 0.34),
            (0.225, 0.5),
            (0.235, 0.7),
            (0.25, 0.78),
            (0.235, 0.8),
            (0.2, 0.74),
            (0, 0.5),
        ]
        m.lathe(
            [(r * h, z * h) for r, z in side],
            lambda p: mixed(
                mixed(metal, dark, 0.6 * max(0, p.y / h * 4)), light, max(0, math.sin(math.atan2(p.y, p.x) * 3 + 0.6)) ** 6 * 0.9
            ),
            sides=24,
            blend=True,
        )
        for s in (-1, 1):
            m.tube(
                curve([(s * h * a, 0, h * z) for a, z in ((0.21, 0.7), (0.34, 0.72), (0.36, 0.56), (0.24, 0.42), (0.17, 0.4))], 13),
                h * 0.026,
                metal,
                sides=8,
            )
        with m.at(0, -h * 0.234, h * 0.62):
            f_star(m, h * 0.09)


def on_the_floor(m):
    for k, y in enumerate((-0.8, -1.64)):
        with m.at(2.3, y, turn=-90 + (3, -3)[k], scale=0.94):
            sport.exercise_bike(m)
    with m.at(2.93, -0.24):
        sport.gym_ball(m, 0.175)
    with m.at(3.02, -1.12, turn=-90):
        sport.dumbbell_rack(m, 0.78, ("#c8402e", "#e8b82c", "#3f78c4", "#4e9a46"))
    with m.at(2.96, -1.88):
        sport.ball_cage(m, 0.17, 0.32)
    with m.at(-2.62, -0.62, turn=58):
        sport.test_sled(m)
    with m.at(-2.3, -1.6, turn=20):
        sport.swim_ring(m)
    m.spot("swimRing", -2.3, -1.6, 0.08, turn=35)
    with m.at(-2.98, -1.12, turn=9):
        finds.carton(m, 0.29, 0.26, 0.24, "#e0c48c", 1)
        with m.at(-0.01, 0.02, 0.24, turn=-14):
            finds.carton(m, 0.23, 0.2, 0.15, "#cda870", 2, is_open=True)
            with m.at(0.02, 0, 0.09):
                sport.ball_with_lines(m, 0.07, "#cfe04a", "#f8f8f0", 1)
    for x, y in ((-0.75, -1.85), (0.05, -0.75)):
        with m.at(x, y):
            d.chat(m)


def ways(m):
    # Round the light on the floor, between those who shoot hoops at the back and whoever stands in the middle.
    m.aisle((1.6, 0.95), (1.3, 0.2), (0, -0.1), (-1.4, 0.2), (-1.6, -0.7), (-1.4, -1.4), (0, -1.4), (1.2, -1.1), (1.3, 0.2))
    m.side_way("bikes", (1.6, -1.24), (2.34, -1.24))
    m.side_way("sled", (-2.2, -0.25))
    m.side_way("swimRing", (-1.72, -1.5))


def build(m):
    shell(m)
    ways(m)
    floor(m)
    doorway(m)
    hut(m)
    on_the_hut(m)
    with m.at(*HUT[:2], turn=HUT[2]):
        for x in (-0.64, -0.04):
            m.spot("change", x, -0.45)
    clothes(m)
    with m.at(-0.96, 2.02):
        snowboards(m)
    with m.at(-1.0, 1.95):
        box_of_boots(m)
    m.spot("browse", -0.95, 1.4, turn=180)
    surfboards(m)
    with m.at(0, D / 2, 1.52):
        # Its hoop is where HOOP is in src/sim/hoops.ts, as are those who shoot at it.
        sport.basketball_hoop(m, up=-0.02)
    for x in (-0.27, 0.27):
        m.spot("hoops", x, 0.62, turn=180)
    with m.at(2.68, D / 2, 1.1, lean=2):
        surf_poster(m)
    till(m)
    right_lamp(m)
    loudspeaker(m)
    cups(m)
    on_the_floor(m)
