"""The gift shop at Christmas, after the Town's gift shop at the original's Christmas Party of 2008: a wreath between
the upstairs windows front and back, big bulbs all round below the lamps, and a little decorated tree and a pile of
presents by the hanging gift's arrow."""

from holiday.kit import RED, corner_lights, gift, small_tree, small_wreath, wreath


def build(m):
    with m.at(0, 0, scale=0.96):  # the base model's own placing
        shop(m)


def shop(m):
    m.flare = 0.035
    m.stretch = 1.08
    w, d, h = 1.5, 1.3, 1.62
    with m.at(0.05, 0.2):
        front = -d / 2
        # All round the walls just under the roof's trim, below the lamps over the front.
        x, y, z = w / 2 + 0.03, d / 2 + 0.03, h - 0.05
        corner_lights(m, [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z), (-x, -y, z)], 0, droop=0.025, spacing=0.12, bulb=0.028)
        # Between the two upstairs windows.
        with m.at(0.01, front - 0.035, 1.25):
            wreath(m, 0.095)
        # And between the two upstairs windows at the back.
        with m.at(0, d / 2 + 0.035, 1.25, turn=180):
            small_wreath(m, 0.095)

    # A little tree at the left corner, out in front of the hanging gift's arrow and inside the ground the shop takes, with
    # presents piled under it on the side toward the door.
    with m.at(-0.885, -0.76):
        small_tree(m, 0.45)
    with m.at(-0.69, -0.7, turn=10):
        gift(m, 0.16, 0.14, 0.12, RED, knot=False)
        with m.at(0.01, -0.01, 0.12, turn=-25):
            gift(m, 0.1, 0.09, 0.08, "#2f7fe6", "#ffffff", knot=False)
    with m.at(-0.75, -0.86, turn=25):
        gift(m, 0.09, 0.09, 0.1, "#35b54a", RED, knot=False)
