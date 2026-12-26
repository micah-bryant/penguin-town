"""A chair of Sled Mountain's lift. Its seat is at the origin."""

from models.sledMountain import chair

DROP, OUT = 0.84, 0.165
"""How far under the cable penguins ride, and how far out from it: the same in src/sim/lift.ts."""


def build(m):
    with m.at(z=DROP):
        chair(m, DROP, OUT)
