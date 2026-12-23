"""The way into the Pet Park, after the original's: two brick posts, each with a pet on top, and golden rails
that carry a board over the way. Penguins walk through: 0.88 is clear between the posts' caps."""

import math

from models.pet import fluffball

BRICK, BRICK_DARK, CAP = "#8a5a50", "#6f463e", "#8e9099"
GOLD, GOLD_DARK = "#e3b53c", "#b98a22"
BOARD, HOLE, LEAF, LEAF_DARK = "#6a5420", "#4a3a18", "#4fa83e", "#3a8230"
POST = 0.63
"""How far out the posts stand."""
CAP_TOP = 0.5
PET = 1.45
"""How much larger the pets are than real ones."""
REACH, SPRING, RISE = 0.6, 1.36, 0.26
"""The top edge of the board: half its width, the height of its ends, and how much higher its middle is."""


def arch(x, down=0.0):
    """The height of the board's top edge at x, or so far under it."""
    return SPRING + RISE * math.sqrt(max(0, 1 - (x / REACH) ** 2)) - down


def board(m, grow, depth, color):
    xs = [REACH * 0.97 * (1 - 2 * k / m.q(20, 8)) for k in range(m.q(20, 8) + 1)]
    top = [(x * (1 + grow), arch(x) + grow) for x in xs]
    low = [(x * (0.86 + grow), arch(x, 0.29) - grow) for x in reversed(xs)]
    m.slab([*top, *low], depth, color, back_face=True)


def build(m):
    for side, color in ((-1, "#f07a6a"), (1, "#5fd06a")):
        with m.at(side * POST):
            m.box(0.3, 0.3, 0.42, lambda f: BRICK if abs(f.normal.y) > 0.5 else BRICK_DARK, top=(0.94, 0.94))
            with m.at(z=0.41):
                m.box(0.38, 0.38, CAP_TOP - 0.41, CAP, bevel=0.012)
            with m.at(0, -0.03, CAP_TOP, scale=PET):
                fluffball(m, color, behind=False)
            with m.at(side * 0.03):
                m.snow(0.4, 0.42, 0.09, drip=0.01, seed=side + 3, corner=0.5, detail=0.8)
        # Two rails up behind the pet and in to the board, held together by a bar.
        for out in (-0.055, 0.055):
            rail = [(POST + out, 0.13, CAP_TOP - 0.02), (POST + 0.02 + out, 0.13, 1.0), (POST - 0.07 + out, 0.13, 1.4)]
            m.tube([(side * x, y, z) for x, y, z in rail], 0.026, GOLD, sides=m.q(12, 4))
        m.tube([(side * (POST - 0.05), 0.13, 1.02), (side * (POST + 0.08), 0.13, 1.02)], 0.02, GOLD_DARK, sides=m.q(10, 3))
        with m.at(side * 0.55, 0.1, 1.38, tilt=90):
            m.cyl(0.125, 0.09, GOLD, sides=m.q(32, 10))
            with m.at(z=0.001):
                m.cyl(0.07, 0.095, HOLE, sides=m.q(24, 8))
        # Three green leaves on the board's end.
        for lean, long in ((-58, 0.15), (0, 0.24), (58, 0.15)):
            with m.at(side * 0.56, 0.06, 1.48, lean=side * 12 + lean):
                m.cyl(0.06, long, lambda f: LEAF if f.normal.y < 0 else LEAF_DARK, top=0.008, sides=m.q(12, 4))
    with m.at(y=0.06):
        board(m, 0.025, 0.08, GOLD)
    with m.at(y=0.045):
        board(m, -0.012, 0.11, BOARD)
    for k, letter in enumerate("PARK"):
        x = (k - 1.5) * 0.2
        with m.at(x, 0.043, arch(x, 0.145), lean=x * 48):
            m.text(letter, 0.17, "#f7dd74", depth=0.02, bold=0.035)
