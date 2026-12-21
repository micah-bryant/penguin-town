"""The pet park at Christmas, after the original's Forest at its 2008 Christmas Party (strings of big bulbs along the
wooden fences, wreaths with red bows) and in 2012 (big glowing bulbs on posts, presents): bulbs along both fences,
wreaths on the gate's brick posts, a bulb on top of each post of the boardwalk, a string round the hollow trunk, bulbs over the old tree,
presents by the fence, and gold stars on the pines."""

import math

from holiday.kit import BULBS, GOLD, RED, bulb_at, light_string, present, star, wreath
from lib import curve

from models.petPark import WIDE

# Where the base script puts its pieces, from blender/models/petPark.py.
GATE = (-0.2, 1.74)
TRUNK = (1.14, 0.86)
OLD_TREE = (1.62, 1.6)
PINES = ((-1.72, 1.3, 0.55), (-1.7, -1.6, 0.5), (0.62, 1.42, 0.5))
PINE_TOP = 1.25  # the top of a pine of size 1, from blender/holiday/pineTree.py


def boardwalk_posts():
    """The tops of the boardwalk's posts, worked out as blender/models/petPark.py places them."""
    line = curve([(-0.24, 0.68, 0.36), (0.22, 0.7, 0.36), (0.6, 0.42, 0.33), (0.9, 0.12, 0.26), (1.16, -0.2, 0.2)], 12)
    sides = []
    for k, (x, y, z) in enumerate(line):
        (x1, y1, _), (x2, y2, _) = line[max(k - 1, 0)], line[min(k + 1, len(line) - 1)]
        length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        across = (-(y2 - y1) / length * WIDE, (x2 - x1) / length * WIDE)
        sides.append(((x - across[0], y - across[1], z), (x + across[0], y + across[1], z)))
    # Post 11 on the near side carries a pet statue, so it is left out.
    return [(sides[k][0][0], sides[k][0][1], sides[k][0][2] + 0.2) for k in (0, 5)] + [
        (sides[k][1][0], sides[k][1][1], sides[k][1][2] + 0.2) for k in (0, 3)
    ]


def build(m):
    gx, gy = GATE
    # Bulbs along the top rail of the fence on both sides of the gate.
    for k, side in enumerate((-1, 1)):
        x = gx + side * 1.2
        rail = 0.08 + gy
        top = [(x + dx, rail - 0.03, 0.285) for dx in (-0.49, 0, 0.49)]
        light_string(m, top, 0.035, m.q(0.11, 0.16), start=4 * k)
    # A wreath on the front of each brick post, under its pet.
    for side in (-1, 1):
        with m.at(gx + side * 0.56, gy - 0.12 - 0.022, 0.15):
            wreath(m, 0.075, 0.02, baubles=False)
    # Presents along the fence to the left of the gate, behind the trough.
    with m.at(-1.0, 1.55, turn=15):
        present(m, 0.16, 0.14, 0.13, RED, GOLD)
    with m.at(-1.15, 1.62, turn=-20):
        present(m, 0.11, 0.11, 0.17, "#3a7fd6", "#f4f4f8")
    # A big glowing bulb on top of the boardwalk's posts, as the posts by the paths had in 2012.
    for k, (x, y, z) in enumerate(boardwalk_posts()):
        with m.at(x, y, z):
            m.cyl(0.035, 0.035, "#9aa0ac", sides=m.q(10, 5))
            with m.at(z=0.085):
                bulb_at(m, 0.05, BULBS[(2 * k) % len(BULBS)])
    # A string of bulbs round the hollow trunk, under its ragged rim.
    tx, ty = TRUNK
    # Six spans, hooked far enough out that their middles clear the bark.
    spans = m.q(12, 6)
    reach = m.q(0.41, 0.45)
    around = [math.tau * k / spans - math.pi / 2 for k in range(spans + 1)]
    rim = [(tx + reach * math.cos(a), ty + reach * math.sin(a), 1.0) for a in around]
    light_string(m, rim, 0.04, m.q(0.11, 0.19), start=2)
    for x, y, size in PINES:
        with m.at(x, y, PINE_TOP * size):
            star(m, 0.1 * size + 0.03)
    # Bulbs dotted over the old tree's canopy, as the Forest's trees had them.
    canopy = [((-0.2, -0.02, 1.4), 0.3), ((0.12, -0.04, 1.5), 0.26), ((-0.02, 0.1, 1.62), 0.26)]
    squash = (1, 0.9, 0.75)
    k = 0
    for (cx, cy, cz), r in canopy:
        for i in range(5):
            around, up = math.tau * (i + 0.3 * k) / 5, math.radians(15)
            d = (math.cos(around) * math.cos(up), math.sin(around) * math.cos(up), math.sin(up))
            p = tuple(c + r * s * e for c, s, e in zip((cx, cy, cz), squash, d))
            inside = any(sum(((a - b) / (r2 * s)) ** 2 for a, b, s in zip(p, c2, squash)) < 1 for c2, r2 in canopy if c2 != (cx, cy, cz))
            if not inside:
                with m.at(OLD_TREE[0] + p[0], OLD_TREE[1] + p[1], p[2]):
                    bulb_at(m, 0.03, BULBS[k % len(BULBS)])
                k += 1
