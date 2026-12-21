"""The pet shop at Christmas, after the Plaza's pet shop at the original's Christmas Party of 2008: its round sign
wears a Santa hat, big bulbs run all round the roof and round the lower wing's roof, and small wreaths hang on the
side and back walls."""

from holiday.kit import corner_lights, santa_hat, small_wreath, wreath


def build(m):
    with m.at(-0.03, 0, scale=0.95):  # the base model's own placing
        shop(m)


def shop(m):
    m.flare = 0.055
    m.stretch = 1.1
    w, d, h = 1.16, 1.3, 1.72
    with m.at(0.32, 0.2):
        # All round under the roof's trim.
        x, y, z = w / 2 + 0.055, d / 2 + 0.055, h + 0.01
        corner_lights(m, [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z), (-x, -y, z)], 0, spacing=0.12, bulb=0.028)
        # On the right side, on the bare wall between the two rows of windows.
        with m.at(w / 2, 0, 1.03, turn=90), m.at(y=-0.025):
            wreath(m, 0.085)
        # And on the back wall, between its two rows of windows.
        with m.at(0, d / 2 + 0.025, 1.0, turn=180):
            small_wreath(m, 0.085)
    # Round the lower wing's roof (0.66 by 1.18 around x -0.54, top at 0.97), outside its overhanging snow, from the
    # main block's wall at the front round to it at the back.
    with m.at(-0.54, 0.2):
        x, y0, y1, z = 0.4, -0.64, 0.64, 0.94
        corner_lights(m, [(0.27, y0, z), (-x, y0, z), (-x, y1, z), (0.27, y1, z)], 3, droop=0.02, spacing=0.12, bulb=0.028)

    # The round sign's hat, pulled down over its top and tipped to one side.
    with m.at(-0.6, -0.535, 1.53, lean=-18):
        santa_hat(m, 0.16)
