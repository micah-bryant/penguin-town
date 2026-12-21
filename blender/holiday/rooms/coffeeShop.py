"""The coffee shop at Christmas, after the original's Christmas Party of 2008: green garland with baubles and big red
bows along the top of the walls, a light string over the door, a wreath by the stairs and two decorated trees, one on
the deck left of the window and one in the corner between the deck and the juice bar."""

from furniture import D, H, W
from holiday.kit import christmas_tree, light_string, room_bow, swag, wreath
from rooms.coffeeShop import DOOR


def build(m):
    top = H - 0.1
    back = D / 2 - 0.08
    side = W / 2 - 0.09
    # Along the back wall, then down both side walls.
    swag(m, (-side, back, top), (side, back, top), 7, bows=(2, 5))
    for s in (-1, 1):
        swag(m, (s * side, back - 0.06, top), (s * side, -D / 2 + 0.1, top), 3)

    # Bulbs over the doorway to the snow, above its frame and below the exit sign.
    light_string(m, [(DOOR - 0.36, D / 2, 1.31), (DOOR + 0.36, D / 2, 1.31)], droop=0.04, spacing=0.12, bulb=0.028)

    # A wreath on the right wall beside the stairs, between the poster and the sign.
    with m.at(W / 2 - 0.03, 0.3, 1.3, turn=-90):
        wreath(m, 0.22, ribbon=False, baubles=False)
        with m.at(0, -0.08, -0.22):
            room_bow(m, 0.3)

    # Two trees by the back of the room, as in the original: one on the floor left of the deck, beside the potted
    # topiary and below the window, and one in the corner between the deck and the juice bar.
    with m.at(-2.88, 1.88):
        christmas_tree(m, 0.85, lights=m.full)
    with m.at(-2.86, -0.02):
        christmas_tree(m, 0.95, lights=m.full)
