"""The penguin at Christmas: everyone wears the original's Santa Hat, and the parts for Santa himself, who also has
its Santa Suit, Santa Beard and Santa's Present Bag, are limbs that the game draws only for him.

The suit's parts are named "santa", "santaLeftFlipper" and "santaRightFlipper": they move with the body and the
flippers of the same names in blender/models/penguin.py.
"""

import math
from collections.abc import Callable

from holiday.kit import FUR, FUR_SHADE, GOLD, RED, gift
from lib import curve
from models.penguin import BODY_SHAPE, HEIGHT, SQUASH, flipper_line, flipper_ring, outline, radius_at

COAT = "#c41f26"
BELT = "#151515"
# The original's bag is a darker red than the suit, so it stands out against the coat.
SACK = "#82161b"
ROPE = "#d9a12a"
# The coat's neckline: just below the hat, and dipping at the front to pass under the eyes, hidden by the beard.
NECK_FRONT, NECK_BACK = 0.66, 0.77
# The bottom of the coat, and the top of the fur round it, high enough up the body that it faces outward, not down at
# the snow.
HEM, HEM_TOP = 0.066, 0.245
# Half the width of the fur down the front of the coat, in radians around the body: broad enough to show on both sides
# of the beard.
STRIP = 0.5
BELT_AT = 0.33


def build(m):
    with m.at(scale=HEIGHT):
        # The hat sits low on the head, its fur band just above the eyes, tipped back a little.
        with m.at(0, 0.02, 0.845, tilt=-8):
            hat(m, radius_at(BODY_SHAPE, 0.845) * 1.1)
        with m.limb("santa", 0, 0, 0):
            suit(m)
            beard(m)
            sack(m)
        for side in (-1, 1):
            name = "santaRightFlipper" if side < 0 else "santaLeftFlipper"
            with m.limb(name, side * 0.15, 0, 0.74):
                sleeve(m, side)


def hat(m, r):
    """The Santa hat on the origin for a head of radius r: a red crown flopping over toward +X to a bobble, and a white
    fur band. Unlike the kit's santa_hat, the crown stays wider than the head all the way up, narrowing no faster than
    the head does, and its few flat sides on the web are pushed out to lie outside the round head."""
    sides = m.q(28, 9)  # as many as the fur band has, at the same angles, so no corner sticks out over the band
    reach = 1 / math.cos(math.pi / sides)  # each flat side touches the circle instead of cutting inside it
    # Along the spine, in hat radii: where each ring is, its radius, and how far it leans over from level (degrees).
    # The rings lean little until the top of the head and turn no faster than the spine bends after it, so they
    # don't fold over each other on the inside of the bend.
    spine = curve(
        [
            (0, 0.05, 0.9, 0),
            (0.02, 0.5, 0.9, 0),
            (0.16, 0.88, 0.74, 4),
            (0.55, 1.1, 0.48, 32),
            (1.02, 1.03, 0.28, 88),
            (1.38, 0.62, 0.13, 145),
        ],
        m.q(14, 8),
    )
    rings = []
    for x, z, radius, lean in spine:
        nx, nz = math.cos(math.radians(lean)), -math.sin(math.radians(lean))
        rings.append(
            [
                (
                    r * (x + radius * reach * math.cos(a) * nx),
                    r * radius * reach * math.sin(a) * 0.95,
                    r * (z + radius * reach * math.cos(a) * nz),
                )
                for a in (2 * math.pi * i / sides for i in range(sides))
            ]
        )
    x, z, _, _ = spine[-1]
    rings.append([(r * (x + 0.03), 0, r * (z - 0.1))])
    m.loft(rings, RED, smooth=True, open_ends=(True, False))  # its open bottom rests on the fur band, which hides it
    with m.at(z=r * -0.12):
        m.ring(r * 0.94, r * 0.17, FUR)
    with m.at(*rings[-1][0]):
        m.ball(r * 0.24, FUR, sides=m.q(14, 6))


def suit(m):
    """The Santa suit: a red coat over the body up to the neck, with fluffy fur round the collar and the hem and a broad
    band of it down the middle of the front between them, and a black belt with a gold buckle. The coat and the fur
    are open tubes and sheets whose edges tuck into what is under them, as closing them would only add faces hidden
    inside the body."""
    body = outline(m)
    sides = m.q(48, 14)  # fewer than the body on the web, where `grow` keeps the flat sides outside it
    angles = [2 * math.pi * (i + 0.5) / sides for i in range(sides)]
    grow = m.q(0.014, 0.04)  # outside the belly patch, which lies just outside the body

    def coat(z):
        return radius_at(body, z) + grow

    def inside(z):
        """The (negative) outset that puts a point just under the coat's flat sides at height z, so the edges of the front
        fur tuck under it."""
        return coat(z) * math.cos(math.pi / sides) - coat(z) - 0.008

    def ring(height: float | Callable[[float], float], around, outset: float | Callable[[float], float] = 0.0):
        """Points on the coat at the angles `around`, `outset` out from it. The height and the outset are numbers, or
        functions of the angle."""
        points = []
        for a in around:
            z = height(a) if callable(height) else height
            reach = coat(z) + (outset(a) if callable(outset) else outset)
            points.append((reach * math.cos(a), reach * SQUASH * math.sin(a), z))
        return points

    def tube(rows, color):
        """An open tube round the body through rings at `angles`, smooth all round."""
        m.loft(rows, color, smooth=True, open_ends=(True, True))

    def neck(a):  # low at the front (sin a = -1), high at the sides and back
        return NECK_BACK - (NECK_BACK - NECK_FRONT) * max(0, -math.sin(a)) ** 2

    def lumps(a):  # a few soft lumps along a band of fur, so it reads as fluffy
        return 1 + 0.16 * math.cos(5 * a + 0.6)

    # The coat: rings at the heights of the body's own outline, so it never cuts inside, up to the neckline, where it
    # turns in under the collar.
    # It starts under the fur round the hem, which hides everything below.
    start = HEM_TOP - 0.045
    heights = [start, *(z for _, z in body if start + 0.02 < z < NECK_FRONT - 0.03)]
    tube([*(ring(z, angles) for z in heights), ring(neck, angles), ring(lambda a: neck(a) + 0.012, angles, -grow - 0.015)], COAT)

    # The fur round the collar: on top of the coat's edge, rolling over into the body.
    fur = 0.035

    def thin(a):  # thinner on the shoulders, or it comes through the sleeves
        return 1 - 0.5 * math.cos(a) ** 8

    collar = [(-0.045, -0.004), (-0.03, 0.75), (-0.01, 1), (0.008, 0.7), (0.016, -grow * 0.6)]
    tube(
        [
            ring(lambda a, dz=dz: neck(a) + dz, angles, lambda a, share=share: fur * share * lumps(a) * (thin(a) if share > 0 else 1))
            for dz, share in collar
        ],
        FUR,
    )

    # The fur round the hem: thick and rounded, from inside the body, so that nothing is open when Santa lies down, to well
    # up the coat's side.
    hem = [
        (HEM + 0.045, -0.06 / 0.065),
        (HEM, 0.004),
        (HEM + 0.03, 0.75),
        (HEM + 0.07, 1),
        (HEM_TOP - 0.05, 1),
        (HEM_TOP - 0.018, 0.7),
        (HEM_TOP, -0.004),
    ]
    tube([ring(z, angles, lambda a, share=share: 0.065 * share * (lumps(a) if share > 0 else 1)) for z, share in hem], FUR)

    # The fur down the front, from inside the hem to inside the collar: thickest in the middle and rounded at its edges.
    front = -math.pi / 2
    count = m.q(13, 7)
    across = [front + STRIP * (2 * k / (count - 1) - 1) for k in range(count)]

    def strip(a):
        off = (a - front + math.pi) % (2 * math.pi) - math.pi
        return 0.032 * (0.45 + 0.55 * math.cos(math.pi / 2 * off / STRIP)) if abs(off) <= STRIP + 1e-6 else 0

    steps, bottom = m.q(14, 6), HEM_TOP - 0.03
    rows = []
    for k in range(steps):
        z = bottom + (NECK_FRONT - bottom) * k / (steps - 1)
        rows.append([*ring(z, across[:1], inside(z)), *ring(z, across, strip), *ring(z, across[-1:], inside(z))])
    m.sheet(rows, FUR, smooth=True)

    # The belt, bulging over the fur, and its buckle at the front.
    belt = sorted({round(a % (2 * math.pi), 6) for a in (*angles, *across)})
    m.loft([ring(z, belt, lambda a: 0.008 + strip(a) * 1.05) for z in (BELT_AT - 0.04, BELT_AT + 0.04)], BELT, open_ends=(True, True))
    with m.at(0, -(coat(BELT_AT) + 0.032 * 1.05) * SQUASH - 0.006, BELT_AT - 0.055):
        m.box(0.14, 0.025, 0.11, GOLD)
        with m.at(y=-0.006, z=0.025):
            m.box(0.08, 0.025, 0.06, BELT)


def beard(m):
    """A big white beard in one broad fluffy cloud under the beak, about as wide as it is tall, with scallops along
    its bottom edge well above the belt: the tufts overlap, sunk into the fur on the coat so it doesn't stand out from
    the side."""
    tufts = (
        (0, 0.565, 0.13, (1.25, 0.42, 0.85)),
        (-0.115, 0.6, 0.075, (1, 0.45, 1.05)),
        (0.115, 0.6, 0.075, (1, 0.45, 1.05)),
        *((x, 0.49, 0.05, (1, 0.45, 0.85)) for x in (-0.12, -0.04, 0.04, 0.12)),
    )
    for x, z, r, scale in tufts:
        # Sunk into the fur's surface, where it curves back toward the sides.
        surface = -SQUASH * math.sqrt(radius_at(BODY_SHAPE, z) ** 2 - x**2) - 0.06
        with m.at(x, surface - r * scale[1] * 0.25, z):
            m.ball(r, FUR, scale=scale, sides=m.q(16, 6))
    # A moustache that comes out from under the beak on both sides.
    for side in (-1, 1):
        with m.at(side * 0.1, -radius_at(BODY_SHAPE, 0.6) * SQUASH - 0.095, 0.635, lean=side * -20):
            m.ball(0.06, FUR_SHADE, scale=(1.3, 0.6, 0.6), sides=m.q(14, 5))


def sack(m):
    """Santa's Present Bag: a dark red sack slung over the left shoulder, standing well off the back and tipped back so
    its gold tie and the presents peeping out of it show from behind."""
    back = radius_at(BODY_SHAPE, 0.6) * SQUASH
    with m.at(0.14, back + 0.09, 0.42, lean=-24, tilt=-30), m.at(scale=0.68):
        m.lathe([(0, 0), (0.14, 0.02), (0.22, 0.14), (0.23, 0.3), (0.17, 0.44), (0.12, 0.5), (0, 0.5)], SACK, sides=m.q(28, 7))
        with m.at(z=0.46):
            m.ring(0.12, 0.032, ROPE)
            gift(m, 0.15, 0.12, 0.13, "#2f9a48", GOLD)
            with m.at(0.07, 0.05, 0.02, turn=30):
                gift(m, 0.12, 0.11, 0.11, "#f0892a", RED)


def sleeve(m, side):
    """A red sleeve over the flipper, following its shape just outside it, a fluffy fur cuff around it two thirds of
    the way down, and a round red mitten over the end."""
    line = flipper_line(m)
    last = len(line) - 1

    def along(t):
        """The point of flipper_line at `t` along it (0 at the shoulder, 1 at the tip), with its half width and half
        thickness there."""
        i = min(int(t * last), last - 1)
        return [a + (b - a) * (t * last - i) for a, b in zip(line[i], line[i + 1])]

    def ring(t, grow, least=(0, 0)):
        """The flipper's outline at `t` along it, grown by `grow` and no thinner than `least` (half width, half
        thickness)."""
        x, y, z, wide, thick = along(t)
        return flipper_ring(m, side, x, y, z, max(wide, least[0]) + grow, max(thick, least[1]) + grow)

    cuff, span, grow = 0.62, 0.07, m.q(0.012, 0.016)
    # The sleeve's ends are hidden in the body and in the cuff, and the mitten's start in the cuff.
    m.loft(
        [*(ring(k / last, grow) for k in range(last + 1) if k / last < cuff), ring(cuff, grow)], COAT, smooth=True, open_ends=(True, True)
    )
    fluff = [(-1, 0.35), (-0.5, 0.85), (0, 1), (0.5, 0.85), (1, 0.35)] if m.full else [(-1, 0.45), (0, 1), (1, 0.45)]
    m.loft([ring(cuff + span * s, grow + 0.034 * f) for s, f in fluff], FUR, smooth=True)
    # The mitten: as wide as the cuff's edge, and blunt, rounding off just past the tip of the flipper.
    hand = [(0.66, 0, 1), (0.8, 0.008, 1), (0.93, 0.008, 0.95), (1, 0, 0.75)]
    rings = [ring(t, grow + extra, (0.085 * keep, 0.045 * keep)) for t, extra, keep in hand]
    (x, y, z), (bx, by, bz) = along(1)[:3], along(0.9)[:3]
    tip, before = (side * x, y, z), (side * bx, by, bz)
    m.loft([*rings, [tuple(a + (a - b) * 0.2 for a, b in zip(tip, before))]], RED, smooth=True, open_ends=(True, False))
