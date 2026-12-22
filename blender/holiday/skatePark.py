"""The skate park at Christmas: strings of big bulbs along the front and back edges of the half-pipe, following its
curve, a wreath with a red bow on the outer side of each deck, candy canes standing at the front corners of both
decks, and gold stars on the pines."""

from holiday.kit import candy_cane, light_string, star, wreath
from models.skatePark import BACK, DECK, FRONT, HALF, HIGH, PINES, PIPE

TOP = HIGH + 0.07  # the decks' tops
DECK_OUT = HALF + DECK  # the decks' outer sides
PINE_TOP = 1.25  # the top of a pine of size 1, from blender/holiday/pineTree.py


def build(m):
    # Along the front of each side: across the deck and down the pipe's curve, in front of its black edge, stopping
    # before the flat bottom.
    # The same along the back.
    for y in (FRONT - 0.07, BACK + 0.07):
        for k, side in enumerate((-1, 1)):
            curve = [(x, y, z + 0.08) for x, z in PIPE[1:-1] if x * side > 0 and z > 0.25]
            curve.sort(key=lambda p: -abs(p[0]))
            if not m.full:  # fewer hooks: each span of wire costs as much as four bulbs
                curve = curve[1::2] if len(curve) % 2 == 0 else curve[::2]
            line = [(side * HALF, y, TOP + 0.005), *curve]
            if not (side > 0 and y < 0):  # the stairs come up to the right deck's front edge
                line.insert(0, (side * DECK_OUT, y, TOP + 0.005))
            light_string(m, line, droop=0.02, spacing=m.q(0.17, 0.24), bulb=0.042, wire=0.008, start=3 * k)

    # A wreath on the outer side of each deck.
    for side in (-1, 1):
        with m.at(side * (DECK_OUT + 0.04), 0.95, 0.6, turn=side * 90):
            wreath(m, 0.26, 0.04, baubles=m.full)

    # Candy canes at the front corners of the decks, hooked outward, clear of the stairs' walk.
    for side in (-1, 1):
        with m.at(side * (DECK_OUT - 0.25), FRONT + 0.12, TOP):
            candy_cane(m, 0.75, 0.038, hook_to=side, steps=m.q(40, 12), stripe=m.q(3, 2), sides=m.q(10, 5))

    for x, y, size in PINES:
        with m.at(x, y, PINE_TOP * size):
            star(m, 0.1 * size + 0.03)
