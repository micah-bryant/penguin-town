"""The pet park at Christmas, after the original's Forest at its 2008 Christmas Party (strings of big bulbs along the
wooden fences, wreaths with red bows) and in 2012 (big glowing bulbs on posts, presents): bulbs along both fences,
wreaths on the gate's brick posts, a bulb on top of each post of the boardwalk, a string round the hollow trunk, bulbs over the old tree,
presents by the fence, and gold stars on the pines."""

import math

from holiday.kit import BULBS, GOLD, RED, bulb_at, light_string, present, star, wreath
from models.petPark import CANOPY, CLUMP, GATE, OLD_TREE, PINES, RAIL, TRUNK, boardwalk_sides

PINE_TOP = 1.25  # the top of a pine of size 1, from blender/holiday/pineTree.py


def boardwalk_posts():
    """The tops of the boardwalk's posts, but for post 11 on the pool's side, which carries a pet statue."""
    sides = boardwalk_sides()
    return [(x, y, z + RAIL) for x, y, z in (sides[0][0], sides[5][0], sides[0][1], sides[3][1])]


def build(m):
    gx, gy = GATE
    # Bulbs along the top rail of the fence on both sides of the gate.
    for k, side in enumerate((-1, 1)):
        x = gx + side * 1.8
        rail = 0.12 + gy
        top = [(x + dx, rail - 0.045, 0.43) for dx in (-0.73, 0, 0.73)]
        light_string(m, top, 0.052, m.q(0.165, 0.24), bulb=0.033, wire=0.009, start=4 * k)
    # A wreath on the front of each brick post, under its pet.
    for side in (-1, 1):
        with m.at(gx + side * 0.84, gy - 0.18 - 0.03, 0.22):
            wreath(m, 0.115, 0.03, baubles=False)
    # Presents along the fence to the left of the gate, behind the trough.
    with m.at(-1.5, 2.36, turn=15):
        present(m, 0.24, 0.21, 0.2, RED, GOLD)
    with m.at(-1.75, 2.46, turn=-20):
        present(m, 0.17, 0.17, 0.26, "#3a7fd6", "#f4f4f8")
    # A big glowing bulb on top of the boardwalk's posts, as the posts by the paths had in 2012.
    for k, (x, y, z) in enumerate(boardwalk_posts()):
        with m.at(x, y, z):
            m.cyl(0.052, 0.052, "#9aa0ac", sides=m.q(10, 5))
            with m.at(z=0.127):
                bulb_at(m, 0.075, BULBS[(2 * k) % len(BULBS)])
    # A string of bulbs round the hollow trunk, under its ragged rim.
    tx, ty = TRUNK
    # Six spans, hooked far enough out that their middles clear the bark.
    spans = m.q(12, 6)
    reach = m.q(0.62, 0.68)
    around = [math.tau * k / spans - math.pi / 2 for k in range(spans + 1)]
    rim = [(tx + reach * math.cos(a), ty + reach * math.sin(a), 1.5) for a in around]
    light_string(m, rim, 0.06, m.q(0.165, 0.285), bulb=0.033, wire=0.009, start=2)
    for x, y, size in PINES:
        with m.at(x, y, PINE_TOP * size):
            star(m, 0.1 * size + 0.03)
    # Bulbs dotted over the old tree's canopy, as the Forest's trees had them.
    k = 0
    for (cx, cy, cz), r in CANOPY:
        for i in range(5):
            around, up = math.tau * (i + 0.3 * k) / 5, math.radians(15)
            d = (math.cos(around) * math.cos(up), math.sin(around) * math.cos(up), math.sin(up))
            p = tuple(c + r * s * e for c, s, e in zip((cx, cy, cz), CLUMP, d))
            inside = any(sum(((a - b) / (r2 * s)) ** 2 for a, b, s in zip(p, c2, CLUMP)) < 1 for c2, r2 in CANOPY if c2 != (cx, cy, cz))
            if not inside:
                with m.at(OLD_TREE[0] + p[0], OLD_TREE[1] + p[1], p[2]):
                    bulb_at(m, 0.045, BULBS[k % len(BULBS)])
                k += 1
