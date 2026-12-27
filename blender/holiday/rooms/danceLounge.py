"""The dance lounge at Christmas, after the original's lounge at the Christmas Party of 2008, which became Santa's
workshop: garland along the walls, a wreath on the right wall, Santa's big red sack of toys by the stairs, bulbs along
the fence of the target game and the railing of the stairs, piles of presents in the front corners and a Santa hat on one of the
arcade machines."""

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
    with m.at(0.2, -0.27, 0, turn=30, lean=-12):
        present(m, 0.17, 0.14, 0.16, "#35b54a", GOLD)


def build(m):
    top = H - 0.05
    back = D / 2 - 0.08
    side = W / 2 - 0.09
    for s in (-1, 1):
        swag(m, (s * side, back - 0.06, top), (s * side, -D / 2 + 0.1, top), 4, droop=0.06, is_fir=True)
        # On the back wall, between the target game and each loudspeaker, over the spotlights.
        swag(m, (s * 0.95, back, 1.76), (s * 2.35, back, 1.76), 2, bows=(1,), droop=0.08, is_fir=True)

    # A wreath low on the right wall, before the neon star.
    with m.at(W / 2 - 0.03, -1.78, 0.78, turn=-90):
        wreath(m, 0.2, ribbon=False, baubles=False, twisted=True)
        with m.at(0, -0.13, -0.22):
            room_bow(m, 0.3)

    # Santa's big red sack of toys at the back on the right, between the last machine and the stairs.
    with m.at(2.96, 0.95, turn=-30, scale=0.72):
        sack(m)

    # Bulbs along the top of the fence the players throw from, and of the railing at the stairs.
    light_string(m, [(-1.04, 0.85, 0.24), (0, 0.85, 0.24), (1.04, 0.85, 0.24)], droop=0.04, spacing=0.14, bulb=0.026)
    light_string(m, [(2.6, 0.11, 0.3), (2.6, -0.62, 0.3), (2.6, -1.38, 0.3)], droop=0.04, spacing=0.14, bulb=0.026)

    # A Santa hat on the arcade machine at the right wall, tipped toward the room.
    with m.at(2.93, 1.6, turn=-48), m.at(0.16, -0.38, 1.25, tilt=-8):
        santa_hat(m, 0.13)

    for pile in PILES:
        for x, y, turn, w, h, color, ribbon in pile:
            with m.at(x, y, turn=turn):
                present(m, w, w, h, color, ribbon)
