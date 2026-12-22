"""The pizza parlor at Christmas, after the Plaza's pizza parlor at the original's Christmas Party of 2008: a wreath
round the pizza sign with a bow on top, a lit garland along the top of the name board, big bulbs all round under the
cornice, a wreath on the back wall, and a snowman in a chef's hat beside the door."""

from holiday.kit import BULBS, RED, WHITE, bow, bulb_at, corner_lights, garland, sag, small_wreath, wreath

SNOW = "#f6faff"
COAL = "#2b2b30"
CARROT = "#f08a2a"


def build(m):
    m.flare = 0.06
    m.stretch = 1.08
    w, d, h = 1.5, 1.3, 1.85
    with m.at(-0.5, 0.12):
        front = -d / 2
        # All round under the cornice; the front behind the pizza is hidden from the street but seen from above.
        x, y, z = w / 2 + 0.075, d / 2 + 0.075, h + 0.01
        corner_lights(m, [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z), (-x, -y, z)], 0, spacing=0.14, bulb=0.028)
        # A wreath over the pizza's crust, the pizza filling it, with the bow on top. No wider than the crust and a
        # little: the flare widens it to the edge of the parlor's ground.
        with m.at(-0.5, front - 0.13, 1.68, lean=6):
            with m.at(y=-0.045):
                wreath(m, 0.31, thick=0.047, ribbon=False)
            with m.at(0, -0.1, 0.36):
                bow(m, 0.22)
        # A garland lying along the top edge of the name board, clear of the letters, with bulbs hanging from it.
        top, y = 0.83 + 0.46 + 0.035, front - 0.075
        points = [(-0.82, y, top), (-0.27, y, top), (0.27, y, top), (0.82, y, top)]
        garland(m, points, r=0.03, droop=0.025, baubles=False)
        for k, p in enumerate(sag(points, 0.025)[1:-1:2]):
            with m.at(p[0], p[1] - 0.01, p[2] - 0.065):
                bulb_at(m, 0.022, BULBS[k % len(BULBS)])
        # On the back wall, between the upstairs and downstairs windows.
        with m.at(0, d / 2 + 0.035, 1.05, turn=180):
            small_wreath(m, 0.11)
        # The snowman stands at the front-left corner, clear of the step.
        with m.at(-0.8, front - 0.17, turn=-15):
            snowman(m)


def snowman(m):
    """A small snowman in a chef's hat and a red neckerchief, facing -Y."""
    with m.at(z=0.09):
        m.ball(0.1, SNOW, sides=m.q(20, 7))
    with m.at(z=0.25):
        m.ball(0.07, SNOW, sides=m.q(18, 7))
    with m.at(z=0.17):
        m.cyl(0.068, 0.028, RED, top=0.055, sides=m.q(16, 6))
    with m.at(0, 0, 0.3):
        m.cyl(0.052, 0.05, WHITE, sides=m.q(16, 6))
        with m.at(z=0.08):
            m.ball(0.07, WHITE, scale=(1, 1, 0.7), sides=m.q(16, 6))
    with m.at(0, -0.065, 0.25, tilt=90):
        m.cyl(0.014, 0.06, CARROT, top=0.0, sides=m.q(8, 4))
    for x in (-0.025, 0.025):
        with m.at(x, -0.06, 0.275):
            m.ball(0.009, COAL, sides=m.q(8, 4))
    for z in (0.12, 0.065)[: m.q(2, 1)]:  # buttons
        with m.at(0, -0.095, z):
            m.ball(0.01, COAL, sides=m.q(8, 4))
