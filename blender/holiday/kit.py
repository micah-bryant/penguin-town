"""Christmas decorations the buildings and rooms share, drawn after the original's Christmas parties of 2008.

Everything faces -Y and stands on its origin unless said otherwise, like the rest of the models. Bulbs and stars use the
"glow" material, so they stay bright in shade, as the lit windows do.
"""

import itertools
import math
from random import Random

from lib import sag
from mathutils import Vector

RED = "#d8262e"
DARK_RED = "#a31a22"
WHITE = "#ffffff"
FUR = "#f4f6fb"
FUR_SHADE = "#d3d9e8"
GREEN = "#2f7d3a"
DARK_GREEN = "#1f5a2a"
FIR = "#4c9a4e"  # the lighter strands of a garland
GOLD = "#f6c431"
WIRE = "#26332a"
GARLAND_PINK = "#e69aa6"
# The big bulbs of the light strings, in the order they hang.
BULBS = ("#ec2f2f", "#f7d22e", "#35b54a", "#2f7fe6", "#f0892a", "#a64fd6", "#ee5fae")
# The baubles on light_wreath and light_tree.
BAUBLES = (RED, GOLD, "#2f7fe6", "#a64fd6")
# The baubles under the rooms' garland swags: icy blue, purple and white.
SWAG_BAUBLES = ("#7fc6e8", "#a64fd6", "#e8eef6")
SNOWFLAKE = "#f2f8ff"  # the paler white of the snowflakes hung in the rooms
# Each layer of the pine tree (height of its rim, reach), from blender/models/pineTree.py.
PINE_TIERS = ((0.17, 0.43), (0.45, 0.34), (0.71, 0.25))


def light_string(m, points, droop=0.05, spacing=0.11, bulb=0.022, wire=0.006, start=0):
    """A string of big colored bulbs hung between `points`, each bulb hanging below the wire. `start` picks the first
    color, so neighboring strings don't match."""
    path = [Vector(p) for p in sag(points, droop, m.q(6, 3))]
    # On the web a thicker three-sided wire, as thin ones vanish at the game's distance and the bulbs look scattered.
    m.tube([tuple(p) for p in path], m.q(wire, wire * 1.4), WIRE, sides=m.q(5, 3))
    length = sum((b - a).length for a, b in itertools.pairwise(path))
    count = max(1, int(length / spacing))
    walked, i = 0.0, 0
    for k in range(count):
        target = (k + 0.5) * length / count
        while i < len(path) - 2 and walked + (path[i + 1] - path[i]).length < target:
            walked += (path[i + 1] - path[i]).length
            i += 1
        a, b = path[i], path[i + 1]
        p = a.lerp(b, (target - walked) / max(1e-6, (b - a).length))
        with m.at(p.x, p.y, p.z - bulb * 1.1):
            bulb_at(m, bulb, BULBS[(k + start) % len(BULBS)])


def bulb_at(m, r, color):
    """One big glowing bulb, centred on the origin. On the web it is a small diamond of 8 triangles, which looks the
    same from the game's distance, because a building can have a hundred of them."""
    if m.full:
        m.ball(r, color, scale=(0.8, 0.8, 1.35), sides=10, material="glow")
    else:
        m.lathe([(0, -r * 1.6), (r * 1.15, 0), (0, r * 1.6)], color, sides=4, material="glow")


def bow(m, size, color=RED, shade=DARK_RED):
    """A ribbon bow facing -Y: two loops, a knot and two tails. `size` is its width."""
    for side in (-1, 1):
        with m.at(side * size * 0.27, 0, 0, lean=side * 18):
            m.ball(size * 0.26, color, scale=(1, 0.45, 0.62), sides=m.q(16, 6))
        with m.at(side * size * 0.13, 0.002, -size * 0.12, lean=side * -20):
            m.slab(
                [(size * 0.06, 0), (-size * 0.06, 0), (-size * 0.08, -size * 0.42), (0, -size * 0.36), (size * 0.08, -size * 0.42)],
                size * 0.03,
                shade,
            )
    m.ball(size * 0.11, shade, scale=(1, 0.7, 1), sides=m.q(12, 5))


def wreath(m, r, thick=None, ribbon=True, baubles=True, twisted=False, bow_at=-90):
    """A round wreath of fir standing up and facing -Y, centered on the origin, with red baubles and a bow, which is below unless
    `bow_at` has another angle. A `twisted` one has strands around it like those of `garland`, for where it is seen from near."""
    thick = thick or r * 0.28
    if twisted:
        around = [math.tau * k / 96 for k in range(97)]
        middle = [(r * math.cos(a), -thick, r * math.sin(a)) for a in around[::2]]
        m.tube(middle, thick * 0.92, GREEN, sides=10)
        for start in (0, math.pi):
            strand = [(r + thick * 0.62 * math.cos(16 * a + start), thick * 0.62 * math.sin(16 * a + start), a) for a in around]
            m.tube([(far * math.cos(a), -thick - out, far * math.sin(a)) for far, out, a in strand], thick * 0.55, FIR, sides=6)
    else:
        with m.at(tilt=90), m.at(z=-thick):
            m.ring(r, thick, GREEN)
    if m.full:
        for k in range(18):
            a = 2 * math.pi * k / 18
            with m.at(r * math.cos(a), -thick * 0.6, r * math.sin(a)):
                m.ball(thick * 0.55, DARK_GREEN, scale=(1, 0.6, 1), sides=6)
    if baubles:
        for k in range(m.q(9, 6)):
            a = 2 * math.pi * (k + 0.3) / m.q(9, 6)
            with m.at(r * math.cos(a), -thick * 1.05, r * math.sin(a)):
                m.ball(thick * 0.3, BAUBLES[k % 3], sides=m.q(10, 5))
    if ribbon:
        angle = math.radians(bow_at)
        far = r + thick * 0.6 if twisted else r
        with m.at(far * math.cos(angle), -thick * (2.7 if twisted else 1.2), far * math.sin(angle), lean=(bow_at + 90) * 0.12):
            bow(m, r * (0.7 if twisted else 0.9))


def candy_cane(m, h, r=None, hook_to=-1, steps=None, stripe=3, sides=None):
    """A red and white candy cane standing on its origin, hooked toward `hook_to` along X. It is made of `steps` pieces
    of tube, `stripe` to each band of color, `sides` round; lighter canes pass fewer."""
    r = r or h * 0.06
    hook = h * 0.18
    straight = h - hook
    arc = math.pi * hook
    # Points evenly spaced along the stem and around the hook, so the stripes come out even.
    n = steps or m.q(48, 24)
    points = []
    for k in range(n + 1):
        along = (straight + arc) * k / n
        if along <= straight:
            points.append((0, 0, along))
        else:
            a = (along - straight) / hook
            points.append((hook_to * (hook - hook * math.cos(a)), 0, straight + hook * math.sin(a)))
    for k, i in enumerate(range(0, n, stripe)):
        m.tube(points[i : i + stripe + 1], r, RED if k % 2 == 0 else WHITE, sides=sides or m.q(10, 6))


def garland(m, points, r=0.035, color=GREEN, droop=0.06, baubles=True):
    """A sagging rope of fir between `points`, dotted with baubles."""
    path = sag(points, droop)
    m.tube(path, r, color, sides=m.q(8, 5))
    if m.is_room and color == GREEN:  # seen from near, it has lighter strands twisted around it
        fine = [Vector(a).lerp(b, k / 3) for a, b in itertools.pairwise(path) for k in range(3)]
        for start in (0, math.pi):
            turns = [start + k * 1.1 for k in range(len(fine))]
            m.tube([(p.x, p.y + r * 0.75 * math.cos(a), p.z + r * 0.75 * math.sin(a)) for p, a in zip(fine, turns)], r * 0.6, FIR, sides=5)
    if baubles:
        for k, p in enumerate(path[1:-1:2]):
            with m.at(p[0], p[1], p[2] - r * 1.4):
                m.ball(r * 0.75, BAUBLES[k % 3], sides=m.q(8, 5))


def fir_rope(m, points, r, droop, dark, colors, wall=(0, 1, 0), gap=0.0075):
    """A rope of fir with pointed needles all around it, one every `gap`, sagging between `points` before a wall that lies toward
    `wall`."""
    path, luck, wall = [Vector(p) for p in sag(points, droop, m.q(8, 5))], Random(3), Vector(wall)
    m.tube(path, r * 0.62, dark, sides=m.q(8, 5))
    needles = []
    for a, b in itertools.pairwise(path):
        along = (b - a).normalized()
        frame = along.to_track_quat("Z", "Y")
        for k in range(count := max(4, round((b - a).length / gap))):
            turn = k * 2.4
            out = frame @ Vector((math.cos(turn), math.sin(turn), 0))
            if out.dot(wall) > 0.5:
                continue
            foot, side = a.lerp(b, k / count) + out * r * 0.45, out.cross(along) * r * 0.16
            tip = foot + (out + along * 0.7) * r * luck.uniform(0.75, 1.1)
            if side.cross(tip - foot).dot(Vector((0, 0, 1)) - wall) < 0:  # each is seen from one side only: from above and in front
                side = -side
            needles.append(((foot - side, foot + side, tip), colors[k % len(colors)]))
    m.flakes(needles)


def present(m, w, d, h, color, ribbon=GOLD):
    """A wrapped box with ribbons crossing on top and a bow, standing on its origin."""
    m.box(w, d, h, color)
    m.box(w + 0.004, d * 0.18, h + 0.004, ribbon)
    m.box(w * 0.18, d + 0.004, h + 0.004, ribbon)
    with m.at(0, 0, h + min(w, d) * 0.1, tilt=-60):
        bow(m, min(w, d) * 0.55, ribbon, ribbon)


def star(m, r, depth=None, color=GOLD):
    """A five-pointed star standing up and facing -Y, centered on the origin."""
    depth = depth or r * 0.25
    points = []
    for k in range(10):
        a = math.pi / 2 + math.pi * k / 5
        radius = r if k % 2 == 0 else r * 0.45
        points.append((radius * math.cos(a), radius * math.sin(a)))
    with m.at(0, depth / 2):
        m.slab(points, -depth, color, back_face=True, material="glow")


def christmas_tree(m, h, lights=True):
    """A fir in three tiers with pink garland, baubles, lights and a gold star, standing on its origin."""
    r = h * 0.36
    m.cyl(r * 0.16, h * 0.12, "#6b4626", sides=m.q(10, 6))
    tiers = ((0.1, 1.0, 0.45), (0.38, 0.78, 0.72), (0.62, 0.55, 1.0))
    for k, (low, width, high) in enumerate(tiers):
        tall, top = h * (high - low) * 0.92 + h * 0.1, r * (0.01 if high == 1 else 0.04)  # its tip ends under the star
        with m.at(z=h * low):
            m.cyl(r * width, tall, GREEN, top=top, sides=m.q(14, 8))
        ball_r = r * width + (top - r * width) * 0.15 * h / tall + h * 0.02  # so that the baubles touch the fir
        ring_z = h * (low + 0.08)
        ring_r = r * width * 0.86
        points = [
            (ring_r * math.cos(a), ring_r * math.sin(a), ring_z + 0.02 * math.sin(3 * a)) for a in (2 * math.pi * i / 12 for i in range(13))
        ]
        m.tube(points, h * 0.018, GARLAND_PINK, sides=m.q(8, 4))
        for i in range(m.q(8, 5)):
            a = 2 * math.pi * (i + k * 0.4) / m.q(8, 5)
            with m.at(ball_r * math.cos(a), ball_r * math.sin(a), ring_z + h * 0.07):
                m.ball(h * 0.035, (RED, "#2f7fe6", GOLD, "#a64fd6")[(i + k) % 4], sides=m.q(10, 5))
        if lights:
            for i in range(m.q(10, 6)):
                a = 2 * math.pi * (i + 0.5 + k * 0.3) / m.q(10, 6)
                lr = r * width * 0.62
                with m.at(lr * math.cos(a), lr * math.sin(a), h * (low + 0.2)):
                    bulb_at(m, h * 0.02, BULBS[(i + k) % len(BULBS)])
    with m.at(z=h * 1.122):
        star(m, h * 0.11)


def santa_hat(m, r, flop=1.0):
    """A Santa hat for a head of radius r, sitting on the origin: a red cone flopping over toward +X, a white fur band
    and a bobble at the tip."""
    height = r * 1.9
    rings = []
    n = m.q(12, 6)
    for k in range(n + 1):
        t = k / n
        bend = flop * height * 0.7 * t**2
        z = height * (t - 0.75 * flop * t**3)
        radius = r * (1 - t) * (1 - 0.1 * t) + r * 0.08 * t
        rings.append(
            [
                (bend + radius * math.cos(a), radius * math.sin(a) * 0.95, z)
                for a in (2 * math.pi * i / m.q(24, 10) for i in range(m.q(24, 10)))
            ]
        )
    rings[-1] = [(sum(p[0] for p in rings[-1]) / len(rings[-1]), 0, rings[-1][0][2])]
    m.loft(rings, RED, smooth=True)
    with m.at(z=-r * 0.12):
        m.ring(r * 0.98, r * 0.17, FUR)
    tip = rings[-1][0]
    with m.at(*tip):
        m.ball(r * 0.24, FUR, sides=m.q(14, 6))


def corner_lights(m, corners, start, spacing, bulb, droop=0.03):
    """One string of bulbs through the given corners, hung in spans of about 0.45; on the web one span to each edge, as
    each span of the wire costs as much as four bulbs."""
    points = [corners[0]]
    for a, b in itertools.pairwise(corners):
        a, b = Vector(a), Vector(b)
        spans = max(1, round((b - a).length / m.q(0.45, 10)))
        points += [tuple(a.lerp(b, s / spans)) for s in range(1, spans + 1)]
    light_string(m, points, droop=droop, spacing=spacing, bulb=bulb, start=start)


def small_wreath(m, r):
    """A wreath for a bare wall, facing -Y: the kit's in full; on the web its fir ring with four bulbs for baubles and
    a plain bow, at under half the cost."""
    if m.full:
        wreath(m, r)
        return
    wreath(m, r, baubles=False, ribbon=False)
    for k in range(4):
        a = 2 * math.pi * (k + 0.5) / 4
        with m.at(r * math.cos(a), -r * 0.3, r * math.sin(a)):
            bulb_at(m, r * 0.12, BULBS[k * 2])
    with m.at(0, -r * 0.34, -r):
        for side in (-1, 1):
            with m.at(side * r * 0.24):
                m.ball(r * 0.24, RED, scale=(1, 0.5, 0.65), sides=3)
        m.ball(r * 0.1, DARK_RED, sides=3)


def small_tree(m, h, width=0.34, web_garland=True):
    """A light Christmas tree standing on its origin, `width` times as wide as tall: three tiers with pink garland
    (left off on the web with `web_garland=False`), bulbs and a gold star."""
    r = h * width
    m.cyl(r * 0.18, h * 0.12, "#6b4626", sides=m.q(10, 5))
    for k, (low, share, high) in enumerate(((0.1, 1.0, 0.5), (0.36, 0.76, 0.76), (0.6, 0.52, 1.0))):
        with m.at(z=h * low):
            m.cyl(r * share, h * (high - low) + h * 0.06, GREEN, top=r * 0.03, sides=m.q(16, 7))
        # Garland and bulbs a quarter of the way up each tier, where the cone is three quarters as wide.
        z, reach = h * (low + (high - low) * 0.25), r * share * 0.78
        n = m.q(14, 6)
        if m.full or web_garland:
            m.tube(
                [(reach * math.cos(a), reach * math.sin(a), z) for a in (2 * math.pi * i / n for i in range(n + 1))],
                h * 0.016,
                GARLAND_PINK,
                sides=m.q(6, 3),
            )
        for i in range(m.q(7, 5)):
            a = 2 * math.pi * (i + 0.5 * k) / m.q(7, 5)
            with m.at(reach * 0.98 * math.cos(a), reach * 0.98 * math.sin(a), z + h * 0.07):
                bulb_at(m, h * 0.025, BULBS[(i + 2 * k) % len(BULBS)])
    with m.at(z=h * 1.04):
        star(m, h * 0.1)


# --- Lighter pieces for the outdoor decorations, so that a whole roof line of bulbs fits in the web version's budget ---


def hanging_bulb(m, color, size=1.0):
    """One big glowing bulb hanging below the origin."""
    r = 0.022 * size
    with m.at(z=-r * 1.35):
        bulb_at(m, r, color)


def bulbs_along(m, points, droop=0.04, spacing=None, size=1.0, start=0, wire=True, wire_color=WIRE, web_wire=0.0085):
    """Bulbs hung evenly along a wire through `points`, dipping by `droop` between each pair. As with light_string,
    the web's wire is thicker (`web_wire`) and three-sided, so the bulbs read as a string from afar; `wire=False` hangs
    them from something already there, such as a cable."""
    spacing = spacing or m.q(0.11, 0.17)
    path = [Vector(p) for p in sag(points, droop, per_span=m.q(6, 2))] if droop else [Vector(p) for p in points]
    if wire:
        m.tube([tuple(p) for p in path], m.q(0.006, web_wire), wire_color, sides=m.q(5, 3))
    steps = list(itertools.pairwise(path))
    length = sum((b - a).length for a, b in steps)
    count = max(1, round(length / spacing))
    walked, i = 0.0, 0
    for k in range(count):
        target = (k + 0.5) * length / count
        while i < len(steps) - 1 and walked + (steps[i][1] - steps[i][0]).length < target:
            walked += (steps[i][1] - steps[i][0]).length
            i += 1
        a, b = steps[i]
        p = a.lerp(b, (target - walked) / max(1e-6, (b - a).length))
        with m.at(*p):
            hanging_bulb(m, BULBS[(k + start) % len(BULBS)], size)


def gable_edge(m, w, rise, over, y, z, start=0, share=0.97):
    """Bulbs under the front or back edge of a roof made with Model.gable, its ridge at height `z + rise`, running
    `share` of the way down each slope."""
    angle = math.atan2(rise, w / 2)
    slope = math.hypot(w / 2, rise) + over
    reach = slope * math.cos(angle) * share
    low = rise - slope * math.sin(angle) * share
    points = [(-reach, y, z + low - 0.012), (0, y, z + rise - 0.012), (reach, y, z + low - 0.012)]
    bulbs_along(m, points, droop=0.03, start=start)


def bauble(m, r, color, sides=10, smooth=True, **kw):
    """A round ornament centered on the origin: a ball `sides` round in the full version, and on the web a diamond of 8
    triangles, smooth or, with `smooth=False`, faceted."""
    if m.full:
        m.ball(r, color, sides=sides, **kw)
    else:
        m.lathe([(0, -r), (r, 0), (0, r)], color, sides=4, smooth=smooth, **kw)


def light_bow(m, size, color=RED, shade=DARK_RED):
    """A ribbon bow facing -Y, centered on its knot: two loops and two tails, lighter than bow()."""
    for side in (-1, 1):
        with m.at(side * size * 0.27, 0, 0, lean=side * 70):
            m.lathe([(0, -size * 0.28), (size * 0.17, 0), (0, size * 0.28)], color, sides=m.q(10, 4), squash=0.45)
        with m.at(side * size * 0.1, 0, -size * 0.05, lean=side * -20), m.at(z=-size * 0.38):
            m.box(size * 0.12, size * 0.04, size * 0.38, shade)
    bauble(m, size * 0.1, shade)


def light_wreath(m, r, thick=None, bow=1.0):
    """A wreath standing up and facing -Y, centered on the origin, with baubles and a bow at the bottom, `bow` times
    the wreath's radius across."""
    thick = thick or r * 0.3
    n, around = m.q(28, 8), m.q(10, 3)
    angles = [2 * math.pi * (k + 0.5) / around for k in range(around)]
    profile = [(r + thick * math.cos(a), thick * math.sin(a)) for a in angles]
    rings = []
    for k in range(n + 1):
        b = 2 * math.pi * k / n
        rings.append([(q * math.cos(b), y, q * math.sin(b)) for q, y in profile])
    m.sheet([[*ring, ring[0]] for ring in rings], GREEN, smooth=True)
    for k in range(m.q(9, 3)):
        a = 2 * math.pi * (k + 0.4) / m.q(9, 3)
        with m.at(r * math.cos(a), -thick * 0.9, r * math.sin(a)):
            bauble(m, thick * 0.38, BAUBLES[k % 3])  # the first three colours, as on the other wreaths
    with m.at(0, -thick * 1.1, -r):
        light_bow(m, r * bow)


def light_tree(m, h, garland=False):
    """A fir in three tiers with baubles, bulbs and a gold star, standing on its origin; christmas_tree() costs too
    many triangles to stand beside a building."""
    r = h * 0.36
    m.cyl(r * 0.16, h * 0.12, "#6b4626", sides=m.q(10, 5))
    for k, (low, width, high) in enumerate(((0.1, 1.0, 0.45), (0.38, 0.78, 0.72), (0.62, 0.55, 1.0))):
        tall = h * (high - low) * 0.92 + h * 0.1
        base = r * width

        def reach(up, base=base, tall=tall):
            return base + (r * 0.04 - base) * up / tall

        with m.at(z=h * low):
            m.cyl(base, tall, GREEN if k % 2 == 0 else "#378a42", top=r * 0.04, sides=m.q(14, 7))
            if garland:
                ring = [
                    (reach(0.2 * tall) * math.cos(a), reach(0.2 * tall) * math.sin(a), 0.2 * tall + 0.015 * math.sin(3 * a))
                    for a in (2 * math.pi * i / m.q(12, 6) for i in range(m.q(12, 6) + 1))
                ]
                m.tube(ring, h * 0.018, GARLAND_PINK, sides=m.q(8, 3))
            for i in range(m.q(8, 3)):
                a = 2 * math.pi * (i + k * 0.4) / m.q(8, 3)
                up = tall * 0.14
                with m.at(reach(up) * math.cos(a), reach(up) * math.sin(a), up - h * 0.03):
                    bauble(m, h * 0.035, BAUBLES[(i + k) % 4])
            for i in range(m.q(10, 3)):
                a = 2 * math.pi * (i + 0.5 + k * 0.3) / m.q(10, 3)
                up = tall * 0.42
                with m.at(reach(up) * math.cos(a), reach(up) * math.sin(a), up + h * 0.04):
                    hanging_bulb(m, BULBS[(i + 2 * k) % len(BULBS)], h * 0.9)
    with m.at(z=h * 1.06):
        star(m, h * 0.11)


def light_present(m, size, color, ribbon=GOLD):
    """A wrapped box `size` wide with crossed ribbons and a light bow on top, standing on its origin."""
    m.box(size, size, size * 0.8, color)
    m.box(size + 0.006, size * 0.2, size * 0.8 + 0.004, ribbon)
    m.box(size * 0.2, size + 0.006, size * 0.8 + 0.004, ribbon)
    with m.at(0, 0, size * 0.8 + size * 0.12, tilt=-70):
        light_bow(m, size * 0.6, ribbon, ribbon)


# --- For the rooms ---


def room_bow(m, size, color=RED, shade=DARK_RED):
    """The kit's bow, facing -Y. On the web it is a flat bow of five pieces, about 40 triangles instead of 128, as a
    room has many of them and they are seen from afar."""
    if m.full:
        bow(m, size, color, shade)
        return
    s, depth = size, size * 0.06
    for side in (-1, 1):
        loop = [(0, 0), (side * 0.55 * s, -0.2 * s), (side * 0.55 * s, 0.22 * s)]
        tail = [(side * 0.02 * s, 0), (side * 0.08 * s, -0.42 * s), (side * 0.22 * s, -0.47 * s)]
        m.slab(loop if side > 0 else loop[::-1], depth, color)
        m.slab(tail if side > 0 else tail[::-1], depth, shade)
    with m.at(y=-0.006):
        m.slab([(-0.08 * s, -0.08 * s), (0.08 * s, -0.08 * s), (0.08 * s, 0.08 * s), (-0.08 * s, 0.08 * s)], depth, shade)


def swag(m, start, end, spans, bows=(), droop=0.13, baubles=SWAG_BAUBLES, is_twisted=False, is_fir=False):
    """Garland hung along a wall from `start` to `end`, with a bauble below each hook and a big red bow at the hooks
    listed, facing the middle of the room. `is_twisted` winds lighter strands around it, `is_fir` gives it needles."""
    hooks = [tuple(a + (b - a) * k / spans for a, b in zip(start, end, strict=True)) for k in range(spans + 1)]
    along = Vector(end) - Vector(start)
    inward = Vector((along.y, -along.x, 0)).normalized()
    if inward.dot(Vector(start) + Vector(end)) > 0:
        inward.negate()
    if is_fir:
        fir_rope(m, hooks, 0.09, droop, DARK_GREEN, (GREEN, FIR, "#3b8a42", "#6fb768"), -inward, 0.003)
    elif is_twisted:
        garland(m, hooks, r=0.065, droop=droop, baubles=False)
    else:
        m.tube(sag(hooks, droop, per_span=m.q(8, 3)), 0.09, GREEN, sides=m.q(8, 4))
    turn = math.degrees(math.atan2(inward.x, -inward.y))
    for k, (x, y, z) in enumerate(hooks):
        if k in bows:
            with m.at(x + inward.x * 0.1, y + inward.y * 0.1, z - 0.04, turn=turn):
                room_bow(m, 0.55)
        else:
            with m.at(x, y, z - 0.14):
                bauble(m, 0.075, baubles[k % len(baubles)], sides=14)


def lit_garland(m, points, droop=0.08, r=0.03, start=0, every=2, color=GREEN):
    """A rope of fir (or tinsel, in another color) between `points` with a big colored bulb under every few of its
    bends, as along the walls of the original's rooms at Christmas."""
    garland(m, points, r=r, color=color, droop=droop, baubles=False)
    for k, p in enumerate(sag(points, droop)[1:-1:every]):
        with m.at(p[0], p[1], p[2] - r * 1.5):
            bulb_at(m, r * 0.6, BULBS[(k + start) % len(BULBS)])


def hang_bulbs(m, points, droop=0.05, spacing=0.18, r=0.028, start=0):
    """Big bulbs hanging from something that runs through `points`, dipping by `droop` in the middle of each span:
    a garland or an edge that carries them, so they need no wire of their own."""
    k = start
    for a, b in itertools.pairwise(points):
        count = max(1, round(math.dist(a, b) / spacing))
        for i in range(count):
            t = (i + 0.5) / count
            x, y, z = (a[j] + (b[j] - a[j]) * t for j in range(3))
            with m.at(x, y, z - droop * 4 * t * (1 - t) - r * 1.1):
                bulb_at(m, r, BULBS[k % len(BULBS)])
            k += 1


def bulb_garland(m, points, r=0.04, droop=0.08, spacing=0.2, start=0):
    """A rope of fir sagging between `points`, with big bulbs hanging under it."""
    m.tube(sag(points, droop, m.q(8, 3)), r, GREEN, sides=m.q(8, 4))
    hang_bulbs(m, [(x, y, z - r * 0.8) for x, y, z in points], droop, spacing, r * 0.75, start)


def bauble_tree(m, h):
    """A small fir in three tiers with baubles, some of them lit, and a gold star, standing on the origin."""
    r = h * 0.36
    m.cyl(r * 0.15, h * 0.14, "#6b4626", sides=m.q(10, 5))
    for k, (low, width, high) in enumerate(((0.1, 1.0, 0.5), (0.36, 0.78, 0.76), (0.6, 0.55, 1.0))):
        with m.at(z=h * low):
            m.cyl(r * width, h * (high - low + 0.06), GREEN, top=r * 0.03, sides=m.q(14, 7))
        count = m.q(8, 4)
        for i in range(count):
            a = 2 * math.pi * (i + 0.5 * k) / count
            reach = r * width * 0.86
            with m.at(reach * math.cos(a), reach * math.sin(a), h * (low + 0.07)):
                bauble(m, h * 0.04, BAUBLES[(i + k) % 4], smooth=False, material="glow" if i % 2 else "body")
    with m.at(z=h * 1.06):
        star(m, h * 0.1)


def looped_present(m, w, h, color, ribbon=GOLD):
    """A wrapped box w wide and deep with crossed ribbons and two loops on top, standing on its origin."""
    m.box(w, w, h, color)
    m.box(w + 0.004, w * 0.2, h + 0.004, ribbon)
    m.box(w * 0.2, w + 0.004, h + 0.004, ribbon)
    for s in (-1, 1):
        with m.at(s * w * 0.14, 0, h + w * 0.06, lean=s * 30):
            m.ball(w * 0.15, ribbon, scale=(1, 0.5, 0.7), sides=m.q(10, 4))


def gift(m, w, d, h, color, ribbon=GOLD, knot=True):
    """A wrapped present standing on its origin: present() in the detailed version, and in the game a lighter one
    without the bow, with a knot of ribbon unless `knot=False`."""
    if m.full:
        present(m, w, d, h, color, ribbon)
        return
    m.box(w, d, h, color)
    m.box(w + 0.004, d * 0.18, h + 0.004, ribbon)
    m.box(w * 0.18, d + 0.004, h + 0.004, ribbon)
    if knot:
        with m.at(z=h + min(w, d) * 0.08):
            m.ball(min(w, d) * 0.16, ribbon, scale=(1.4, 1, 0.8), sides=5)


def stocking(m, color=RED, cuff=FUR):
    """A Christmas stocking hanging from its top, at the origin, with the toe pointing toward +X."""
    with m.at(z=-0.05):
        m.cyl(0.05, 0.05, cuff, sides=m.q(12, 6))
    with m.at(z=-0.2):
        m.cyl(0.042, 0.15, color, sides=m.q(12, 6))
    with m.at(0.03, 0, -0.205):
        m.ball(0.045, color, scale=(1.6, 0.95, 0.9), sides=m.q(12, 6))


def snowflake(m, r, color=SNOWFLAKE):
    """Six arms facing -Y, centered on the origin, with a twig across each arm near its tip."""
    for k in range(3):
        with m.at(lean=60 * k), m.at(z=-r):
            m.box(r * 0.14, r * 0.1, 2 * r, color)
    if m.full:
        for k in range(6):
            with m.at(lean=60 * k), m.at(z=r * 0.62, lean=90), m.at(z=-r * 0.22):
                m.box(r * 0.1, r * 0.08, r * 0.44, color)
