"""The dance lounge at Christmas, after the original's lounge at the Christmas Party of 2008, which became Santa's
workshop: garland along the walls, a wreath on the right wall, Santa's big red sack of toys by the stairs, bulbs along
the fence of the target game, piles of presents in the front corners and a Santa hat on one of the arcade machines."""

from furniture import D, H, W
from holiday.kit import DARK_RED, GOLD, RED, WHITE, light_string, present, room_bow, santa_hat, swag, wreath

PILES = (
    # (x, y, turn, width, height, color, ribbon) of each present, in the corner it stands in.
    (
        (-2.95, -1.98, 10, 0.24, 0.2, RED, GOLD),
        (-2.68, -2.02, -15, 0.18, 0.15, "#35b54a", RED),
        (-2.96, -1.73, 30, 0.16, 0.12, "#2f7fe6", WHITE),
    ),
    ((2.94, -1.97, -12, 0.22, 0.18, "#a64fd6", GOLD), (2.68, -2.04, 20, 0.16, 0.13, GOLD, RED)),
)


def sack(m):
    """A full sack standing on the origin, tied at the neck with gold rope, with a present leaning on it."""
    m.lathe(
        [(0, 0), (0.22, 0.01), (0.29, 0.12), (0.3, 0.3), (0.24, 0.46), (0.11, 0.55), (0.07, 0.58), (0.12, 0.66), (0.1, 0.7), (0, 0.69)],
        lambda f: DARK_RED if f.normal.z < -0.3 else RED,
        sides=m.q(20, 8),
    )
    with m.at(z=0.555):
        m.ring(0.075, 0.018, GOLD)
    with m.at(0.05, -0.3, 0, turn=15, lean=-12):
        present(m, 0.17, 0.14, 0.16, "#35b54a", GOLD)


def build(m):
    top = H - 0.1
    back = D / 2 - 0.08
    side = W / 2 - 0.09
    for s in (-1, 1):
        swag(m, (s * side, back - 0.06, top), (s * side, -D / 2 + 0.1, top), 4, droop=0.1)
        # On the back wall, low between the target game and each loudspeaker, below the spotlights.
        swag(m, (s * 0.95, back, 1.6), (s * 2.05, back, 1.6), 2, bows=(1,), droop=0.08)

    # A wreath low on the right wall, below the neon sun and above the table's chairs.
    with m.at(W / 2 - 0.03, -1.25, 0.8, turn=-90):
        wreath(m, 0.2, ribbon=False, baubles=False)
        with m.at(0, -0.08, -0.2):
            room_bow(m, 0.3)

    # Santa's big red sack of toys at the back on the right, between the last machine and the stairs.
    with m.at(2.94, 1.0, turn=-30, scale=0.8):
        sack(m)

    # Bulbs hung along the top of the fence the players throw from.
    rail = 1.22 - 0.12 - 0.03
    light_string(m, [(-0.95, rail, 0.25), (0, rail, 0.25), (0.95, rail, 0.25)], droop=0.04, spacing=0.14, bulb=0.026)

    # A Santa hat on the top of the arcade machine at the back on the left, tipped toward the room.
    with m.at(-1.72, 2.0, turn=18), m.at(0, -0.16, 1.09, tilt=-8):
        santa_hat(m, 0.13)

    for pile in PILES:
        for x, y, turn, w, h, color, ribbon in pile:
            with m.at(x, y, turn=turn):
                present(m, w, w, h, color, ribbon)
