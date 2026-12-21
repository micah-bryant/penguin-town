"""Down in the mine at Christmas, after the original's party of 2008, when the mine was made of sweets: the posts of
the cart rides striped like candy canes, gumdrops heaped in the cart, peppermints on its wheels, big bulbs along the
shed's roof and under the snow at the top of the walls, and a wreath on the shed."""

import math

from holiday.kit import RED, WHITE, light_string, wreath

from furniture import D, H, W

GUMDROPS = ("#e8323a", "#3fbf4a", "#f5c92e", "#2f8fe6", "#f0892a", "#b04fd6")


def candy_sleeve(m, r, h, turns):
    """A thin red and white sleeve around a post of radius r, from the ground to h, striped like a candy cane."""
    rings = m.q(64, 14)
    sleeve = r + 0.008

    def stripe(face):
        c = face.calc_center_median()
        around = math.atan2(c.y, c.x) / (2 * math.pi)
        return RED if math.floor(2 * (around + turns * c.z / h)) % 2 else WHITE

    m.lathe([(sleeve, h * k / rings) for k in range(rings + 1)], stripe, sides=m.q(24, 6), smooth=False)


def gumdrop(m, r, color):
    """A sugared dome standing on its origin."""
    m.lathe([(r, 0), (r * 0.95, r * 0.5), (r * 0.6, r * 1.0), (0, r * 1.1)], color, sides=m.q(14, 6), material="glow")


def peppermint(m, r):
    """A round white sweet with a red pinwheel, facing -Y and centered on the origin."""
    with m.at(tilt=90), m.at(z=-0.01):
        m.cyl(r, 0.02, WHITE, sides=m.q(16, 8))
    for k in range(3):
        with m.at(0, -0.012, 0, lean=60 * k), m.at(z=-r * 0.92):
            m.box(r * 0.3, 0.006, r * 1.84, RED)


def build(m):
    # The posts that hold up the sign of the cart rides (rooms/mineShack.py: log posts of radius 0.07 at x 1.28 and
    # 3.0, y 1.5), wound with red so they read as candy canes.
    for x in (1.28, 3.0):
        with m.at(x, 1.5, turn=x * 70):
            candy_sleeve(m, 0.07, H - 0.32, 5)

    # Gumdrops heaped in the cart, and peppermints over its wheels.
    with m.at(2.12, 1.25, turn=68), m.at(-0.35):
        with m.at(z=0.2 + 0.36 + 0.054):
            for k, (x, y, r) in enumerate(
                ((-0.2, -0.1, 0.09), (0.0, -0.12, 0.1), (0.2, -0.08, 0.09), (-0.16, 0.1, 0.1), (0.06, 0.1, 0.09), (0.22, 0.12, 0.08))
            ):
                with m.at(x, y):
                    gumdrop(m, r, GUMDROPS[k])
            with m.at(-0.04, 0, 0.07):
                gumdrop(m, 0.1, GUMDROPS[3])
        for s in (-1, 1):
            for x in (-0.22, 0.22):
                with m.at(x, s * 0.28, 0.15, turn=90 + 90 * s):
                    peppermint(m, 0.1)

    # Bulbs along the eaves and the front edges of the shed's roof (rooms/mineShack.py: two slabs at 27 degrees).
    eave_x, eave_z, ridge_z = 0.42 + 0.56 * math.cos(math.radians(27)), 1.36 - 0.56 * math.sin(math.radians(27)), 1.64
    front = 1.8 - 0.46
    light_string(m, [(-eave_x, front, eave_z), (0, front, ridge_z), (eave_x, front, eave_z)], droop=0.03, spacing=0.12, bulb=0.026)
    for s in (-1, 1):
        light_string(m, [(s * eave_x, front, eave_z), (s * eave_x, front + 0.9, eave_z)], droop=0.04, spacing=0.12, bulb=0.026, start=2)
    # A wreath hung by a ribbon from the front of the shed's ridge, above the way in.
    with m.at(0, front - 0.05, 1.42):
        wreath(m, 0.12, baubles=False)
        with m.at(0, 0.02, 0.12):
            m.box(0.03, 0.012, 0.2, RED)

    # Bulbs hanging under the snow along the top of the back wall, as on the original's walls.
    back = [(-W / 2 + 0.15 + k * (W - 0.3) / 4, D / 2 - 0.14, H - 0.1) for k in range(5)]
    light_string(m, back, droop=0.06, spacing=0.2, bulb=0.03, start=4)
