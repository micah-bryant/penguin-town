"""The way into the school's yard, after the original's: two brick pillars, each with a brass fish in a graduation cap on
top, and between them black ironwork that carries a round gold sign with a book on it. Penguins walk through: 0.78 is
clear between the arch's feet."""

import math

from lib import curve

BRICK, BRICK_DARK, STONE = "#b07c50", "#946440", "#dcd8cc"
BRASS, BRASS_DARK = "#a08a3c", "#7d6a2c"
IRON = "#33343c"
GOLD, GOLD_DARK = "#cdb857", "#8f7d34"
PILLAR = 0.64
FOOT = 0.7
"""How high up the pillars the arch starts."""


def arc(reach, rise, count):
    """Points along the arch from its left foot to its right."""
    return [(-reach * math.cos(a), 0, FOOT + rise * math.sin(a)) for a in (math.pi * k / count for k in range(count + 1))]


def fish(m):
    """A stout brass fish facing the front with its tail up behind, in a flat graduation cap."""
    with m.at(0, 0.01, 0.1):
        m.ball(0.12, lambda f: BRASS if f.normal.z > -0.2 else BRASS_DARK, scale=(1, 1.15, 0.8), sides=m.q(28, 8))
    with m.at(0, 0.1, 0.13, tilt=-35):  # the tail, curving up to its two fins
        m.cyl(0.055, 0.14, BRASS_DARK, top=0.03, sides=m.q(14, 5))
        for side in (-1, 1):
            with m.at(side * 0.015, 0, 0.13, lean=side * 42):
                m.box(0.055, 0.03, 0.11, BRASS, top=(1.3, 0.5))
    for side in (-1, 1):
        with m.at(side * 0.055, -0.1, 0.12):
            m.ball(0.028, "#d8cb8a", scale=(1, 0.7, 1), sides=m.q(12, 5))
        with m.at(side * 0.11, 0, 0.06, lean=side * 65):
            m.box(0.05, 0.08, 0.07, BRASS_DARK, top=(0.5, 0.6))
    with m.at(0, -0.02, 0.185, tilt=-8):  # the cap
        m.cyl(0.075, 0.035, BRASS_DARK, sides=m.q(16, 6))
        with m.at(z=0.035, turn=45):
            m.box(0.22, 0.22, 0.016, BRASS)
        m.tube([(0, 0, 0.055), (0.09, -0.08, 0.052), (0.1, -0.1, -0.02)], 0.008, GOLD, sides=3)


def build(m):
    for side in (-1, 1):
        with m.at(side * PILLAR):
            m.box(0.32, 0.32, 0.62, lambda f: BRICK if abs(f.normal.y) > 0.5 else BRICK_DARK, top=(0.86, 0.86))
            with m.at(z=0.62):
                m.box(0.4, 0.4, 0.09, STONE, bevel=0.014)
            with m.at(z=0.71, turn=side * -8):
                fish(m)
    # The ironwork: an arch, with a scroll curling in on each side of the sign.
    m.tube(arc(0.47, 0.5, m.q(28, 10)), 0.024, IRON, sides=m.q(10, 4))
    for side in (-1, 1):
        scroll = [(side * x, 0, z) for x, z in ((0.45, 0.78), (0.3, 0.92), (0.2, 1.06), (0.27, 1.14), (0.34, 1.07), (0.28, 1.02))]
        m.tube(curve(scroll, m.q(24, 9)), 0.016, IRON, sides=m.q(8, 3))
        m.tube([(side * 0.44, 0, FOOT + 0.02), (side * 0.53, 0, FOOT - 0.04)], 0.02, IRON, sides=m.q(8, 4))
    with m.at(z=1.25):
        with m.at(y=0.035, tilt=90):
            m.cyl(0.18, 0.07, GOLD_DARK, sides=m.q(40, 14))
        for turn in (0, 180):
            with m.at(turn=turn):
                with m.at(y=-0.034, tilt=90):
                    m.cyl(0.155, 0.01, GOLD, sides=m.q(40, 14))
                book(m)


def book(m):
    """An open book in relief on the sign."""
    for side in (-1, 1):
        page = [(side * 0.006, -0.06), (side * 0.095, -0.04), (side * 0.095, 0.06), (side * 0.006, 0.04)]
        with m.at(y=-0.05):
            m.slab(page if side > 0 else page[::-1], 0.012, GOLD_DARK)
