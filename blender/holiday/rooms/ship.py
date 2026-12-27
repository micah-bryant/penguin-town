"""The Pirate Ship at Christmas: fir with bulbs along its rail, strings of lights from the mast to both ends and along the yard, a wreath
on the mast, a tree by the chest, stockings on the wall before the high deck, and candy canes where one comes aboard."""

import itertools

import ship as s
from holiday.kit import BULBS, GOLD, RED, bow, bulb_at, candy_cane, fir_rope, light_string, looped_present, small_wreath, stocking
from holiday.rooms.rooftop import tree
from mathutils import Vector
from rooms.ship import BANK, FLAG, FLAG_TOP, GANGWAY, HIGH, MAST, NEST, SIGN, YARD_Y, on_yard

FIR = ("#2f7a4a", "#4f9a5c", "#256040")


def along_rail(m, x1, x2, side, spans, start=0):
    """Fir hung in bows outside the rail, with a bulb at each hook and in the middle of each bow."""
    hooks = [Vector(s.hull(x, s.sheer(x, side) + 0.055, side, 0.13)) for x in s.steps(x1, x2, (x2 - x1) / spans)]
    if side > 0:  # behind, it is seen on the inner side
        hooks = [Vector((p.x, s.half(p.x) - 0.11, p.z)) for p in hooks]
    fir_rope(m, [tuple(p) for p in hooks], 0.032, 0.05, "#1f4a30", FIR, wall=(0, -side if side < 0 else 1, 0), gap=0.009)
    middles = [(a + b) / 2 - Vector((0, 0.03, 0.05)) for a, b in itertools.pairwise(hooks)]
    for k, p in enumerate(sorted([*(h - Vector((0, 0.03, 0)) for h in hooks), *middles], key=lambda p: p.x)):
        with m.at(*p):
            bulb_at(m, 0.026, BULBS[(k + start) % len(BULBS)])


def build(m):
    for x1, x2, spans in ((-3.2, -2.42, 2), (-1.62, 0.3, 5), (1.2, 3.0, 5)):
        along_rail(m, x1, x2, -1, spans)
    along_rail(m, -1.2, 1.2, 1, 6, start=3)

    top = (MAST[0], MAST[1] + 0.24, NEST + 0.72)
    x, z = on_yard(0.985)
    tip = (x, YARD_Y, z + 0.06)
    light_string(m, [top, tip], droop=0.12, spacing=0.17, bulb=0.026)
    light_string(m, [tip, (4.09, 0.1, 0.91)], droop=0.2, spacing=0.17, bulb=0.026, start=4)
    light_string(m, [top, (*FLAG, FLAG_TOP - 0.05)], droop=0.32, spacing=0.17, bulb=0.026, start=2)
    for k in range(15):
        x, z = on_yard(0.03 + 0.94 * k / 14)
        with m.at(x, YARD_Y - 0.055, z + 0.045):
            bulb_at(m, 0.026, BULBS[k % len(BULBS)])

    with m.at(MAST[0], MAST[1] - 0.12, 0.86):
        small_wreath(m, 0.15)
    x, y, z = SIGN
    with m.at(x - 0.03, y - 0.04, z + 0.57, turn=48):
        bow(m, 0.2)

    with m.at(2.16, 0.86, HIGH):
        tree(m, 0.6)
    for x, y, w, h, color, ribbon in ((1.98, 0.26, 0.13, 0.1, RED, GOLD), (2.12, 0.14, 0.1, 0.13, "#2f8a45", RED)):
        with m.at(x, y, HIGH, turn=x * 90):
            looped_present(m, w, h, color, ribbon)
    for y in (-0.14, 0.02, 0.18):
        with m.at(1.44, y, HIGH - 0.02, turn=-90, scale=0.8):
            stocking(m, RED if y != 0.02 else "#2f8a45")
    for side in (-1, 1):
        with m.at(GANGWAY + side * 0.5, -2.36, BANK - 0.03, turn=0 if side > 0 else 180):  # over the knob of the post there
            candy_cane(m, 0.62, 0.026)
