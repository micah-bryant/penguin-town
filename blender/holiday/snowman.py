"""The snowman at Christmas: a Santa hat pulled down over its top hat, and green stripes on its red scarf, like the
snowman in the original's Village at the 2008 Christmas Party."""

from holiday.kit import GREEN, santa_hat

# From blender/models/snowman.py: the top hat's brim sits at this height, and its crown stands 0.16 above that.
BRIM = 0.965


def build(m):
    # Wide and only a little floppy, so it covers the top hat's crown.
    with m.at(-0.01, 0.0, BRIM - 0.005):
        santa_hat(m, 0.205, flop=0.28)
    # A green band round the scarf, and two across its hanging end.
    with m.at(z=0.739):
        m.cyl(0.158, 0.022, GREEN, sides=m.q(32, 9))
    with m.at(0.07, -0.2, 0.56, lean=8):
        for z in (0.05, 0.12):
            with m.at(0, -0.016, z):
                m.box(0.079, 0.006, 0.026, GREEN)
