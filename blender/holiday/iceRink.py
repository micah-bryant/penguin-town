"""The ice rink at Christmas, after the Ice Rink at the original's Christmas parties of 2008 and 2012: a green garland
with big bulbs hung along the top of the boards, stopping at the gates so penguins can walk through, two lamp posts
wound with garland and tied with big red bows, a decorated tree and a snowman round the boards, and gold stars on the
pines. The ice itself stays clear."""

import math

from holiday.kit import GREEN, RED, bulbs_along, light_bow, light_tree, star
from lib import SNOW
from models.iceRink import GATE as POSTS
from models.iceRink import HALF_D, PINES, RAIL, outline

GATE = POSTS + 0.05  # half the width the garland leaves open over each gate, past the gate's posts


def halves(grow, z, count):
    """The rink's edge as two runs, right and left, broken at the gates in the middle of the front and the back."""
    ring = outline(grow, z, count)
    per = count // 4
    corners = [ring[i * per : (i + 1) * per] for i in range(4)]
    edge = HALF_D + grow
    right = [(GATE, -edge, z), *corners[3], *corners[0], (GATE, edge, z)]
    left = [(-GATE, edge, z), *corners[1], *corners[2], (-GATE, -edge, z)]
    return right, left


def lamp_post(m, facing):
    """A lamp post wound with garland, with a big red bow turned toward `facing` (degrees)."""
    m.cyl(0.03, 1.05, "#58606e", sides=m.q(12, 5))
    with m.at(z=1.05):
        m.cyl(0.045, 0.03, "#58606e", sides=m.q(12, 5))
        with m.at(z=0.03):
            m.cyl(0.055, 0.09, "#fff3b0", top=0.045, sides=m.q(12, 5), material="glow")
        with m.at(z=0.12):
            m.cyl(0.085, 0.05, "#58606e", top=0.01, sides=m.q(12, 5))
    turns, steps = 3.5, m.q(60, 21)
    coil = [
        (0.042 * math.cos(2 * math.pi * turns * t), 0.042 * math.sin(2 * math.pi * turns * t), 0.12 + 0.82 * t)
        for t in (i / steps for i in range(steps + 1))
    ]
    m.tube(coil, 0.02, GREEN, sides=m.q(8, 3))
    with m.at(turn=facing), m.at(0, -0.06, 0.9):
        light_bow(m, 0.3)


def snowman(m):
    """A small snowman facing -Y, standing on its origin, in a red scarf and a black hat."""
    sides = m.q(20, 7)
    for z, r in ((0.1, 0.1), (0.25, 0.075), (0.37, 0.055)):
        with m.at(z=z):
            m.ball(r, SNOW, sides=sides)
    with m.at(z=0.3):
        m.cyl(0.062, 0.03, RED, sides=sides)
    with m.at(z=0.415):
        m.cyl(0.07, 0.012, "#22252b", sides=m.q(16, 6))
        m.cyl(0.042, 0.07, "#22252b", sides=m.q(16, 6))
    with m.at(0, -0.05, 0.37, tilt=90):
        m.cyl(0.012, 0.05, "#f08a24", top=0, sides=m.q(8, 4))
    if m.full:
        for x in (-0.02, 0.02):
            with m.at(x, -0.048, 0.39):
                m.ball(0.007, "#22252b", sides=6)


def build(m):
    count = m.q(96, 28)
    # Along the rail on top of the boards (models/iceRink.py: the rail runs from -0.02 to 0.08 out, its top at RAIL),
    # with bulbs standing on it. It keeps to the rail's inner half, so it stays out of the way of penguins walking past
    # the front of the rink.
    for k, (run, lights) in enumerate(zip(halves(0.0, RAIL + 0.04, count), halves(0.0, RAIL + 0.15, count))):
        m.tube(run, 0.04, GREEN, sides=m.q(8, 4))
        bulbs_along(m, lights, droop=0, spacing=m.q(0.18, 0.26), size=1.5, start=3 * k, wire=False)

    # Lamp posts in front of the boards and at the back, their bows turned away from the rink.
    for x, y, facing in ((-1.75, -2.28, -20), (2.6, 2.14, 135)):
        with m.at(x, y, scale=1.35):
            lamp_post(m, facing)
    # The tree in the back left corner, the snowman in front of the boards.
    with m.at(-2.5, 2.02):
        light_tree(m, 1.15, garland=m.full)
    with m.at(1.75, -2.28, turn=20, scale=1.3):
        snowman(m)
    for x, y in PINES:
        with m.at(x, y, 1.3):
            star(m, 0.13)
