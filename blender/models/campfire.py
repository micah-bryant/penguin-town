"""Crossed logs burning in a ring of stones, with two log seats."""

import math


def flame(m, r, h, color, lean, turn):
    with m.at(0, 0, 0.06, turn=turn, lean=lean):
        m.lathe([(r * 0.6, 0), (r, h * 0.22), (r * 0.62, h * 0.6), (0, h)], color, sides=m.q(16, 5), material="glow", smooth=m.full)


def build(m):
    m.cyl(0.27, 0.015, "#5c5350", sides=m.q(32, 10))
    stones = m.q(11, 7)
    for i in range(stones):
        a = 2 * math.pi * i / stones
        with m.at(0.27 * math.cos(a), 0.27 * math.sin(a), 0, turn=math.degrees(a)):
            m.box(
                0.1,
                0.14 + 0.02 * math.sin(i * 3),
                0.085 + 0.015 * math.sin(i * 5),
                ("#7d7f88", "#92949c", "#6b6d76")[i % 3],
                bevel=0.02,
                top=(0.7, 0.75),
            )
    for i in range(5):
        a = 2 * math.pi * i / 5
        m.tube(
            [(0.2 * math.cos(a), 0.2 * math.sin(a), 0.03), (-0.02 * math.cos(a), -0.02 * math.sin(a), 0.17)],
            0.032,
            "#7a4a2c" if i % 2 else "#653b22",
            sides=m.q(12, 5),
        )
    flame(m, 0.11, 0.42, "#ffc83d", 0, 0)
    for i, height in enumerate((0.34, 0.27, 0.31, 0.25)):
        with m.at(0.075 * math.cos(1.57 * i + 0.8), 0.075 * math.sin(1.57 * i + 0.8)):
            flame(m, 0.065, height, "#f2661c" if i % 2 else "#f5841f", 8, 90 * i + 45)
    for turn in (35, 145):
        with m.at(turn=turn), m.at(0, 0.42, 0.065):
            m.tube([(-0.17, 0, 0), (0.17, 0, 0)], 0.065, "#80532f", sides=m.q(20, 7))
            for side in (-1, 1):
                with m.at(side * 0.168, 0, 0, lean=side * 90):
                    m.cyl(0.052, 0.008, "#d9ae72", sides=m.q(20, 7))
