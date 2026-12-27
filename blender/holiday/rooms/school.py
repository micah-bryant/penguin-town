"""The school at Christmas, dressed in the style of the original's Christmas Party of 2008 (it has no picture of its own): garland
with red bows over both rooms and along the low walls, paper snowflakes on the windows, a decorated tree with presents beside the
desks, a wreath around the clock beside the counter, and a Santa hat on the trophy."""

from furniture import D, H, W
from holiday.kit import GOLD, GREEN, RED, christmas_tree, present, room_bow, santa_hat, snowflake, swag, wreath
from rooms.school import CANTEEN_WINDOW, CLASS_WINDOW, CLOCK, EDGE, LOW, MID

PAPER = "#ffffff"


def build(m):
    # From one end of the wooden beam under the ceiling to the other, before the bricks.
    top = H - 0.07
    swag(m, (-W / 2 + 0.14, D / 2 - 0.17, top), (MID - 0.12, D / 2 - 0.17, top), 4, bows=(1, 3))
    swag(m, (MID + 0.4, D / 2 - 0.17, top), (W / 2 - 0.14, D / 2 - 0.17, top), 3, bows=(0, 3), droop=0.05)

    # Paper snowflakes stuck on the panes, between the bars.
    y, z, _, h = CLASS_WINDOW
    with m.at(-W / 2, y, z, turn=90):
        for x, share, r in ((-0.2, 0.53, 0.085), (0.18, 0.2, 0.1), (0.1, 0.84, 0.075)):
            with m.at(x, 0.012, h * share):
                snowflake(m, r, PAPER)
    x, z, _, h = CANTEEN_WINDOW
    with m.at(x, D / 2, z):
        for a, share, r in ((-0.08, 0.2, 0.065), (0.08, 0.55, 0.07)):
            with m.at(a, 0.012, h * share):
                snowflake(m, r, PAPER)

    with m.at(0.08, 0.35):
        christmas_tree(m, 0.78)
    for x, y, turn, size, color, ribbon in ((-0.02, 0.0, -15, 0.16, RED, GOLD), (0.2, -0.02, 20, 0.12, GREEN, RED)):
        with m.at(x, y, turn=turn):
            present(m, size, size, size * 0.8, color, ribbon)

    # Along the caps of the low walls before the class.
    front = EDGE - 0.02
    for x1, x2, spans in ((-2.42, -1.8, 1), (-1.02, 0.16, 2)):
        swag(m, (x1, front, 0.225), (x2, front, 0.225), spans, droop=0.06)

    with m.at(W / 2 - 0.02, *CLOCK, turn=-90):
        wreath(m, 0.225, ribbon=False, baubles=False)
        with m.at(0, -0.09, -0.225):
            room_bow(m, 0.3)

    # On the rim of the cup before the pillar.
    with m.at(MID, EDGE - 0.07, LOW + 0.285 + 0.44 - 0.012):
        santa_hat(m, 0.158)
