"""The forest's cave at Christmas, after the lights strung through the original's Forest in 2008: big bulbs along the stones
of its arch, and a gold star on the young pine."""

from holiday.kit import light_string, star
from models.forestCave import MOUTH, OUTER, PINE

PINE_TOP = 1.25  # the top of a pine of size 1, from blender/holiday/pineTree.py


def build(m):
    x, y = MOUTH
    line = [(x + ox * 0.93, y - 0.08, oz * 0.93) for ox, oz in OUTER[1:-1]]
    light_string(m, line, droop=0.03, spacing=m.q(0.13, 0.19), bulb=0.036, wire=0.009)
    x, y, size = PINE
    with m.at(x, y, PINE_TOP * size):
        star(m, 0.1)
