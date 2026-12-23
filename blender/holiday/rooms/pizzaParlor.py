"""The pizza parlor at Christmas, after the original's Christmas Parties of 2008 and 2012: garland with red bows
behind the bulbs along the top of the walls, a wreath over the door, garland wound round the steel columns of the
entrance and along the edge of the stage, a decorated tree on the stage by the curtain and a Santa hat on the
kitchen's sign."""

import math

from furniture import D, H, W
from holiday.kit import GREEN, christmas_tree, room_bow, sag, santa_hat, swag, wreath
from rooms.pizzaParlor import DOOR

SILVER = ("#dfe6ee", "#c9d3de")


def build(m):
    side = W / 2 - 0.07
    top = H - 0.08
    # Behind the string of bulbs the parlor already has, hung from the same points.
    swag(m, (-side, D / 2 - 0.06, 1.86), (side, D / 2 - 0.06, 1.86), 4, bows=(1, 2, 3), droop=0.15, baubles=SILVER)
    for s in (-1, 1):
        swag(m, (s * side, D / 2 - 0.12, top), (s * side, -D / 2 + 0.1, top), 3, droop=0.12, baubles=SILVER)

    with m.at(DOOR, D / 2 - 0.03, 1.5):
        wreath(m, 0.17, ribbon=False, baubles=False)
        with m.at(0, -0.08, -0.17):
            room_bow(m, 0.29)

    # Garland wound round the two steel columns of the entrance, below their red rings.
    turns, steps = 2.5, m.q(40, 12)
    for s in (-1, 1):
        x, y = DOOR + s * 0.62, 2.08
        helix = [
            (x + 0.11 * math.cos(s * math.tau * turns * t), y + 0.11 * math.sin(s * math.tau * turns * t), 0.12 + 0.82 * t)
            for t in (k / steps for k in range(steps + 1))
        ]
        m.tube(helix, 0.035, GREEN, sides=m.q(8, 4))

    # Garland along the front edge of the stage, hooked to its rim, with a gap where penguins step up to play.
    center, r = (2.65, 0.95), 0.985
    for run in ((150, 180, 205, 225, 239), (267, 282)):
        hooks = [(center[0] + r * math.cos(math.radians(d)), center[1] + r * math.sin(math.radians(d)), 0.125) for d in run]
        m.tube(sag(hooks, 0.06, per_span=m.q(8, 3)), 0.035, GREEN, sides=m.q(8, 4))

    # The tree on the stage by the curtain, clear of the piano and of the way up to its stool.
    with m.at(2.9, 0.38, 0.135):
        christmas_tree(m, 0.8)

    # A Santa hat on the top left corner of the kitchen's sign.
    with m.at(-2.1 - 0.36, D / 2 - 0.06, 1.4 + 0.1, lean=-25):
        santa_hat(m, 0.1)
