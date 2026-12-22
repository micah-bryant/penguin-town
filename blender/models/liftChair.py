"""A chair of Sled Mountain's lift, for a penguin going up. Its seat is at the origin."""

from models.sledMountain import chair

DROP = 0.74
"""How far under the cable penguins ride: chairlift() in src/sim/plans/snow.ts."""


def build(m):
    with m.at(z=DROP):
        chair(m, DROP)
