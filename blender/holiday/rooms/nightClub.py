"""The night club at Christmas, after the original's dance club at the Christmas Party of 2008, which was a winter
wonderland: snow on the loudspeakers, in drifts at their feet and along the tops of the walls with icicles below,
snowflakes and gold stars hanging over the stage, a decorated tree on one side of the DJ and blue presents on the other,
and a snowman on the carpet."""

import math

from furniture import WALL_THICK, D, H, W
from holiday.kit import GOLD, WHITE, bauble, christmas_tree, present, snowflake, star
from lib import SNOW, SNOW_SHADE
from rooms.nightClub import MIDDLE, STAGE, UP

SCARF = "#2f7fe6"
# The loudspeakers, as (x, y, turn, height of the top it stands on, height), from blender/rooms/nightClub.py.
SPEAKERS = [
    (MIDDLE + s * x, y, -s * turn, z, h)
    for s in (-1, 1)
    for x, y, turn, z, h in ((1.51, 1.2, 12, 0, 0.8), (0.74, 1.82, 16, 1.12, 0.6), (1.62, 2.03, 15, 1.3, 0.48))
]


def hang(m, x, y, z, length):
    """The thread something hangs from, up to the ceiling."""
    m.tube([(x, y, z), (x, y, z + length)], 0.004, "#c8d0e0", sides=3)


def snowy_top(m, length, count, seed):
    """Snow along the trim on top of a wall, which runs along X here with the room toward -Y, and icicles hanging down
    its face."""
    with m.at(z=0.05):
        m.snow(length, WALL_THICK + 0.04, 0.05, drip=0.03, seed=seed, detail=1.5)
    for k in range(count):
        x = -length / 2 + length * (k + 0.5) / count
        drop = 0.07 + 0.09 * abs(math.sin(k * 1.7 + seed))
        with m.at(x, -WALL_THICK / 2 - 0.035, 0.01, tilt=180):
            m.cyl(0.018 + 0.008 * (k % 2), drop, (SNOW, SNOW_SHADE)[k % 2], top=0, sides=m.q(6, 3))


def snowman(m, h):
    """Three balls of snow with a carrot nose, coal eyes, a black hat and a blue scarf, facing -Y."""
    for z, r in ((0.2, 0.24), (0.55, 0.17), (0.82, 0.12)):
        with m.at(z=z * h):
            m.ball(r * h, SNOW, sides=m.q(16, 7))
    with m.at(0, -0.11 * h, 0.82 * h, tilt=90):
        m.cyl(0.025 * h, 0.14 * h, "#ee8d12", top=0.002, sides=m.q(8, 4))
    for x in (-0.04, 0.04):
        with m.at(x * h, -0.105 * h, 0.87 * h):
            bauble(m, 0.015 * h, "#22222a", sides=14)
    with m.at(z=0.66 * h):
        m.cyl(0.115 * h, 0.08 * h, SCARF, top=0.1 * h, sides=m.q(16, 7))
    with m.at(0.06 * h, -0.14 * h, 0.5 * h, lean=-8):
        m.box(0.07 * h, 0.03 * h, 0.2 * h, SCARF)
    with m.at(z=0.92 * h):
        m.cyl(0.14 * h, 0.02 * h, "#2c2c34", sides=m.q(14, 6))
        m.cyl(0.09 * h, 0.16 * h, "#2c2c34", sides=m.q(14, 6))


def build(m):
    with m.at(0, D / 2 + WALL_THICK / 2, H + 0.2):
        snowy_top(m, W + 2 * WALL_THICK, m.q(40, 22), 0)
    for s in (-1, 1):
        with m.at(s * (W / 2 + WALL_THICK / 2), -0.02, H, turn=s * 90 - 180):
            snowy_top(m, D, m.q(26, 13), s)
    for x, y, turn, z, h in SPEAKERS:
        if x > MIDDLE and h == 0.8:  # a pet bounces on this one
            continue
        with m.at(x, y, z + h, turn=turn):
            m.snow(h * 0.5, h * 0.45, 0.05, drip=0.04, seed=x + z, detail=0.5)

    # Snowflakes and stars hanging high over the stage and the dance floor's back, none in front of a door.
    for x, y, z, size in (
        (-1.5, 1.0, 1.55, 0.16),
        (-0.95, 1.3, 1.64, 0.15),
        (0.62, 1.35, 1.64, 0.17),
        (1.25, 1.0, 1.52, 0.15),
    ):
        with m.at(x, y, z, turn=20 * math.sin(x * 3)):
            snowflake(m, size)
        hang(m, x, y, z + size, H - z - size)
    for x, y, z in ((-1.2, 1.15, 1.74), (1.0, 1.15, 1.74)):
        with m.at(x, y, z):
            star(m, 0.1, color=GOLD)
        hang(m, x, y, z + 0.1, H - z - 0.1)

    for s in (-1, 1):  # drifts of snow at the feet of the loudspeakers
        with m.at(MIDDLE + s * 1.52, 1.02, turn=-s * 12):
            m.snow(0.46, 0.18, 0.09, drip=0.0, seed=s, corner=0.5)

    with m.at(3.0, 0.12, UP, turn=-25):
        snowman(m, 0.5)
    with m.at(MIDDLE + 0.76, 1.42, STAGE):
        christmas_tree(m, 0.72, lights=m.full)
    for x, y, turn, w, h in ((-0.86, 1.42, 15, 0.2, 0.16), (-0.66, 1.3, -20, 0.15, 0.12)):
        with m.at(MIDDLE + x, y, STAGE, turn=turn):
            present(m, w, w, h, "#2f7fe6", WHITE)
