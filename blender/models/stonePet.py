"""One of the two pets carved in stone at the dojo's steps, after the original's: a big round head with thick locks, asleep,
on a square pedestal that widens to its foot."""

from models.pet import likeness, looking_up, on

STONE, STONE_LIGHT, STONE_DARK, CARVED = "#8f9096", "#a9aab0", "#707178", "#45464d"


def shade(f):
    return STONE_LIGHT if f.normal.z > 0.5 else STONE if f.normal.z > -0.25 else STONE_DARK


def build(m):
    m.box(
        0.92,
        0.72,
        0.4,
        lambda f: STONE_LIGHT if f.normal.z > 0.5 else STONE if f.normal.y < -0.5 else STONE_DARK,
        bevel=0.03,
        top=(0.86, 0.86),
    )
    with m.at(0, 0.02, 0.38, scale=2.65):
        likeness(m, STONE, white=None)
        with looking_up(m):
            for side in (-1, 1):  # closed eyes: lines that droop toward the outside
                m.tube([on(side * (0.017 + 0.011 * k), 0.118 - 0.0026 * k, 0.002) for k in range(5)], 0.0045, CARVED, sides=m.q(8, 3))
            m.tube([on(0.02 * t, 0.072 - 0.003 * (1 - t * t), 0.002) for t in (-1, 0, 1)], 0.0036, CARVED, sides=m.q(8, 3))
