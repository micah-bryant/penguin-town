"""A sheltered bay: logs around a fire, a hut for the lifeguard, a round deck with a table, with the Surf Shop at
its right, and the sea to surf in, with rocks and pines at the back and the side.

It stands on the island's own shore (coastRadius in src/sim/coast.ts): the snow is at 0 and ends about y = -1 in the
middle and y = -1.5 under the deck, and the sea is at SEA. Penguins come in at the back down a low wooden staircase
with handrails and lamps."""

import itertools
import math

from lib import SEA_LEVEL, curve, loop
from models.campfire import flame

from models import boulder, pineTree

PATH = "#b3a894"
WOOD, WOOD_DARK, WOOD_LIGHT = "#a5703c", "#7a4f2a", "#d9ae72"
TEAL, TEAL_DARK = "#4f9c94", "#3a7570"
ROCK, ROCK_LIGHT, ROCK_DARK = "#4c4e58", "#70737f", "#3d3f49"
FOAM = "#c4ecfa"
SIZE = 1.5
"""How large it stands on the island beside this model: its size in src/sim/catalog.ts."""
SEA = SEA_LEVEL / SIZE
"""The top of the sea, in the units of this model."""
STAIR_TOP = 0.045
"""The top of the staircase's planks, where penguins walk in."""
FIRE, FIRE_SCALE = (-1.4, 0.1), 1.3
LOGS = ((-0.72, 0.4, 50, 1.05), (0.6, 0.66, -32, 1.05), (-0.16, -0.7, 12, 1.05))
"""Where each log lies from the fire, its turn and its length."""
LOG = 0.085
"""How thick the logs are, from the middle: penguins sit on top, at twice this."""
HUT, HUT_SCALE, CHAIR = (0.25, 2.12), 1.6, (-0.86, 1.95, 10)
DECK, DECK_RADIUS, DECK_FLOOR = (1.85, -1.0), 1.15, 0.1
"""The round deck, and the height of its boards: penguins walk up to it on the boardwalk."""
TABLE, DECK_CHAIRS, DECK_SEAT = (2.1, -0.75), 0.6, 0.18
"""The deck's table, how far each of its chairs is from that, to the left and to the right, and the height of a seat."""
RAIL = 0.27
DECK_RAILS = tuple(
    tuple((DECK[0] + 1.08 * math.cos(a), DECK[1] + 1.08 * math.sin(a)) for a in map(math.radians, side))
    for side in ((178, 205, 232), (300, 325, 350))
)
"""Where the posts of the rope round the deck stand. It is open at the front, to sit there with one's feet over the sea."""
WALLS = (
    # Behind, from the right of the staircase to the right-hand corner and forward from there.
    (-0.82, 2.72, 0.62, 0.5, 0.85),
    (1.3, 2.72, 0.7, 0.5, 1.05),
    (1.95, 2.66, 0.8, 0.62, 1.45),
    (2.58, 2.5, 0.78, 0.8, 1.15),
    (2.72, 1.86, 0.5, 0.7, 0.72),
    (-2.6, 2.62, 0.74, 0.7, 0.8),
    (-2.8, 1.98, 0.36, 0.62, 0.42),
)
"""The rocks behind the beach, and two on the left of the staircase: x, y, width, depth and height."""
PINES = ((-2.62, 2.64, 0.68, 0.72), (2.6, 2.5, 0.72, 1.05), (-2.6, 0.1, 0.78, 0), (-2.62, -0.95, 0.62, 0))
"""On the rocks, and down the left: x, y, size, and how high each stands."""
LIGHTS_POST = (2.8, 0.75, 1.5)
"""The post beside the Surf Shop that the hut's string of coloured lights hangs to, and its height."""
PATH_X = -1.6
"""The middle of the staircase in from the back."""
STAIRS = (1.85, 2.96)
"""Where the staircase starts, by the beach, and where it ends, at the back."""
FLAT = 0.008
"""How high things lying flat on the beach stand: over the island's snow at 0, by enough not to flicker from far away."""
UMBRELLA = (-2.24, 1.16)
"""Out at the side by the chest, where from the front and from the side it hides neither the fire nor the staircase."""
TOWELS = ((0.05, 0.0, 4, ("#9a4ab0", "#d88ad8")), (0.58, -0.02, 12, ("#2fa85a", "#8fe8c0")))
"""Where each towel lies on the beach, its turn and its colours."""


def blob(m, points, z, color):
    m.loft([[(x, y, h) for x, y in points] for h in (0, z)], color)


def rounded(points):
    """A smooth outline through the points."""
    return [(x, y) for x, y, _ in curve([(x, y, 0) for x, y in [*points, points[0]]], len(points) * 3 + 1)[:-1]]


def rock(m, r):
    m.lathe(
        [(r, 0), (r * 1.05, r * 0.5), (r * 0.72, r * 0.92), (0, r)],
        lambda f: ROCK_LIGHT if f.normal.z > 0.6 else ROCK,
        sides=6,
        smooth=False,
    )


def log(m, length):
    with m.at(0, 0, LOG):
        m.tube([(-length / 2, 0, 0), (length / 2, 0, 0)], LOG, WOOD_DARK, sides=8)
        for s in (-1, 1):
            with m.at(s * length / 2, lean=s * 90):
                m.cyl(LOG * 0.8, 0.01, WOOD_LIGHT, sides=8)


def fire(m):
    for k in range(9):
        a = math.tau * k / 9
        with m.at(0.24 * math.cos(a), 0.24 * math.sin(a), turn=math.degrees(a)):
            m.box(0.09, 0.14, 0.08, ("#7d7f88", "#6b6d76")[k % 2], top=(0.7, 0.8))
    for k in range(4):
        a = math.tau * k / 4 + 0.4
        m.tube([(0.17 * math.cos(a), 0.17 * math.sin(a), 0.03), (0, 0, 0.14)], 0.03, WOOD_DARK)
    flame(m, 0.12, 0.42, "#ffd84a", 0, 0)
    for k in range(3):
        with m.at(0.08 * math.cos(2.1 * k), 0.08 * math.sin(2.1 * k)):
            flame(m, 0.07, 0.3, "#f5841f", 8, 120 * k)


def hut(m):
    """On short legs, open at the front, with a red roof and a map on its back wall."""
    for x in (-0.42, 0.42):
        for y in (-0.3, 0.3):
            with m.at(x, y):
                m.box(0.08, 0.08, 0.2, TEAL)
    with m.at(z=0.16):
        m.box(1.04, 0.82, 0.05, WOOD)
        for x in (-0.3, -0.1, 0.1, 0.3):  # the gaps between its boards
            m.sheet([[(x - 0.006, y, 0.052), (x + 0.006, y, 0.052)] for y in (-0.41, 0.3)], WOOD_DARK)
    with m.at(0, 0.33, 0.21):
        m.box(0.96, 0.06, 0.8, "#8a8a3a")
        with m.at(-0.08, -0.035, 0.14):
            m.box(0.5, 0.02, 0.36, "#6fc4e4")
            for x, z, r in ((-0.1, 0.2, 0.1), (0.1, 0.14, 0.08)):
                with m.at(x, -0.012, z):
                    m.ball(r, "#f4f9ff", scale=(1.2, 0.1, 0.7), sides=8)
            with m.at(0, -0.024):  # its red grid
                for x in (-0.12, 0.12):
                    m.sheet([[(x - 0.004, 0, z), (x + 0.004, 0, z)] for z in (0, 0.36)], "#d9626a")
                for z in (0.12, 0.24):
                    m.sheet([[(-0.25, 0, z + h), (0.25, 0, z + h)] for h in (-0.004, 0.004)], "#d9626a")
    for x in (-0.45, 0.45):
        m.tube([(x, -0.34, 0.2), (x * 1.04, -0.16, 1.0)], 0.04, TEAL, sides=4)
        with m.at(x, 0, 0.21):
            m.box(0.05, 0.6, 0.2, TEAL_DARK)
    with m.at(0.2, 0.05, 0.21):  # a desk with a radio and a first-aid box
        m.box(0.38, 0.24, 0.17, TEAL_DARK)
        with m.at(0.06, 0, 0.17):
            m.box(0.15, 0.1, 0.1, "#f2f2ea")
            with m.at(0, -0.053, 0.05):
                for w, h in ((0.06, 0.02), (0.02, 0.06)):
                    with m.at(z=-h / 2):
                        m.box(w, 0.004, h, "#d9323a")
    with m.at(-0.22, 0.05, 0.21):
        m.box(0.24, 0.2, 0.1, WOOD_DARK)
        with m.at(z=0.1):
            m.box(0.22, 0.14, 0.14, "#5f5a44")
            for x, w, color in ((-0.05, 0.08, "#5fe06a"), (0.03, 0.03, "#f0922e"), (0.08, 0.03, "#d9323a")):
                with m.at(x, -0.072, 0.07):
                    m.box(w, 0.01, 0.035, color)
    m.loft(
        [
            [(sx * x, 0.14 + sy * x * 0.66, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for x, z in ((0.58, 0.98), (0.4, 1.18), (0.16, 1.32))
        ],
        "#a8383c",
    )
    for z, x in ((1.05, 1.05), (1.13, 0.9), (1.21, 0.72)):
        with m.at(0, 0.14, z):
            m.box(x, x * 0.66, 0.016, "#7f282e")
    for k in range(2):  # steps
        with m.at(0.12, -0.46 - k * 0.1, 0.1 - k * 0.07):
            m.box(0.36, 0.1, 0.03, TEAL)
    for s in (-1, 1):
        m.tube([(0.12 + s * 0.2, -0.42, 0.2), (0.12 + s * 0.2, -0.64, 0.02)], 0.03, TEAL_DARK, sides=4)
    with m.at(0.49, -0.36, 0.66, tilt=84):  # the sign on its front post
        m.cyl(0.13, 0.04, "#f2ead0", sides=14)
        for w, h in ((0.15, 0.045), (0.045, 0.15)):
            with m.at(z=0.04):
                m.box(w, h, 0.006, "#d9323a")


def chair(m):
    """The lifeguard's, high up, with a ring leaning on it."""
    white = "#f2efe2"
    for x in (-0.2, 0.2):
        m.tube([(x * 1.15, -0.25, 0), (x, -0.13, 0.52)], 0.035, white, sides=4)
        m.tube([(x * 1.15, 0.22, 0), (x, 0.13, 0.52)], 0.035, white, sides=4)
        with m.at(x * 1.2, -0.02, 0.66):
            m.box(0.09, 0.36, 0.035, white)
        with m.at(x * 1.2, -0.16, 0.54):
            m.box(0.04, 0.04, 0.12, white)
    for z in (0.16, 0.34):
        with m.at(0, -0.21 + z * 0.23, z):
            m.box(0.42, 0.07, 0.03, white)
    with m.at(z=0.5):
        m.box(0.46, 0.36, 0.04, white)
    for k in range(4):
        with m.at(-0.165 + k * 0.11, 0.15, 0.53, tilt=-12):
            m.box(0.1, 0.03, 0.47 if k in (1, 2) else 0.42, white)
    with m.at(0, -0.31, 0.2), m.at(tilt=72):  # leaning on its front
        m.ring(
            0.155,
            0.052,
            lambda f: "#d9323a" if math.atan2(f.calc_center_median().y, f.calc_center_median().x) % (math.pi / 2) < 0.8 else "#f6f2ea",
        )


def lamp(m):
    """A lantern hanging from a tall post that curves over toward -X at the top."""
    steel = "#5c606a"
    bend = [(-0.09 + 0.09 * math.cos(a), 0, 0.93 + 0.09 * math.sin(a)) for a in (math.pi * k / 4 for k in range(5))]
    m.tube([(0, 0, 0), *bend, (-0.18, 0, 0.89)], 0.018, steel, sides=4)
    with m.at(-0.18, 0, 0.83):
        m.cyl(0.08, 0.05, steel, top=0.02, sides=7)
        with m.at(z=-0.045):
            m.ball(0.065, "#ffe89a", sides=7, material="glow")
        with m.at(z=-0.13):
            m.cyl(0.035, 0.03, steel, sides=5)


def staircase(m):
    """The way in at the back: low planks between side boards, with a handrail
    on posts down each side, rising toward the back, and tall lamps along its right. Its planks are only a little over
    the snow, so penguins walk in on the level."""
    front, back = STAIRS
    step = (back - front) / 9
    for k in range(9):
        with m.at(PATH_X + 0.012 * (-1) ** k, front + (k + 0.5) * step):
            m.box(0.62, step * 0.92, STAIR_TOP, ("#b98350", "#a5703c")[k % 2])
    for s in (-1, 1):
        with m.at(PATH_X + s * 0.34, (front + back) / 2):  # no higher than the planks, for penguins to step past their ends
            m.box(0.06, back - front, STAIR_TOP, WOOD_DARK)
        x = PATH_X + s * 0.38
        rail = [(x, y, 0.32 + 0.09 * k) for k, y in enumerate((front + 0.05, (front + back) / 2, back - 0.04))]
        for px, py, pz in rail:
            with m.at(px, py):
                m.box(0.08, 0.08, pz, WOOD)
        m.tube([(px, py, pz + 0.02) for px, py, pz in rail], 0.045, WOOD_LIGHT, sides=4)
    for k in range(3):
        with m.at(PATH_X + 0.45, front + 0.1 + k * 0.46):
            lamp(m)


def umbrella(m):
    with m.at(tilt=-6, lean=-5):
        m.cyl(0.018, 1.0, "#c4c8d0", sides=5)
        with m.at(z=0.82):
            for k in range(8):
                a, b = math.tau * k / 8, math.tau * (k + 1) / 8
                m.loft(
                    [[(0.46 * math.cos(t), 0.46 * math.sin(t), 0) for t in (a, b)] + [(0, 0, 0.14)], [(0, 0, 0.22)]],
                    ("#e0382c", "#f2c23a")[k % 2],
                )


def surfboard(m, color, stripe, length):
    """Lies flat, pointing along X."""
    edge = [
        (length / 2 * math.cos(a), length * 0.165 * math.sin(a) * (1 - 0.2 * math.cos(a))) for a in (math.tau * k / 12 for k in range(12))
    ]
    blob(m, edge, 0.04, color)
    with m.at(z=0.041):
        m.sheet([[(-length * 0.4, y, 0), (length * 0.4, y, 0)] for y in (-length * 0.028, length * 0.028)], stripe)


def chest(m):
    m.box(0.62, 0.38, 0.26, "#6f9440")
    with m.at(z=0.26):
        m.box(0.52, 0.28, 0.04, "#f2c23a")
        for x in (-0.14, 0.05, 0.17):
            with m.at(x, 0, 0.05):
                m.ball(0.07, "#f2c23a", sides=6)
    with m.at(0, 0.17, 0.26, tilt=-60):
        m.box(0.64, 0.08, 0.35, "#587a30")


def slate(face):
    return ROCK_LIGHT if face.normal.z > 0.5 else ROCK_DARK if face.normal.x > 0.55 else ROCK


def walls(m):
    """Snow-capped rocks round the beach, with ice hanging down the tallest."""
    for k, (x, y, w, d, h) in enumerate(WALLS):
        with m.at(x, y):
            boulder.rock(m, w, d, h, seed=k + 21, sides=6, color=slate)
    for k, (x, y, long) in enumerate(((1.66, 2.33, 0.62), (1.8, 2.31, 0.95), (1.95, 2.3, 0.74), (2.1, 2.31, 0.44))):
        with m.at(x, y, 1.3 - long):
            m.cyl(0.015, long, ("#c9ecf8", "#a9d9ee")[k % 2], top=0.075, sides=5)


def deck(m):
    """Its boards are laid like the slices of a cake, round a smooth floor before the Surf Shop's counter. Its front
    stands over the sea on posts."""
    r = DECK_RADIUS
    foot = SEA - 0.2
    for a in (math.radians(a) for a in (205, 235, 270, 305, 335)):
        with m.at(0.86 * r * math.cos(a), 0.86 * r * math.sin(a), foot):
            m.cyl(0.075, DECK_FLOOR - 0.07 - foot, WOOD_DARK, sides=6)
    m.lathe([(r, DECK_FLOOR - 0.09), (r, DECK_FLOOR - 0.012), (0, DECK_FLOOR - 0.012)], "#7d4a2a", sides=26, smooth=False)

    def board(face):
        middle = face.calc_center_median()
        return ("#b0723f", "#92562c")[int(math.degrees(math.atan2(middle.y - DECK[1], middle.x - DECK[0])) % 360 / 360 * 26) % 2]

    m.lathe([(r * 0.96, DECK_FLOOR - 0.012), (r * 0.96, DECK_FLOOR), (0, DECK_FLOOR)], board, sides=26, smooth=False)
    with m.at(0.46, 0.4, DECK_FLOOR):
        m.cyl(0.5, 0.006, "#3f8d92", sides=18)


def deck_things(m):
    """A rope round the deck with straw-topped tubs by it, and a table with two red chairs and a drink."""
    for side in DECK_RAILS:
        for x, y in side:
            with m.at(x, y, DECK_FLOOR):
                m.cyl(0.03, RAIL, "#6a6e78", sides=5)
        for (x1, y1), (x2, y2) in itertools.pairwise(side):
            high = DECK_FLOOR + RAIL - 0.03
            m.tube([(x1, y1, high), ((x1 + x2) / 2, (y1 + y2) / 2, high - 0.09), (x2, y2, high)], 0.02, "#d9b878", sides=3)
    for a in (340, 312):
        with m.at(DECK[0] + 0.93 * math.cos(math.radians(a)), DECK[1] + 0.93 * math.sin(math.radians(a)), DECK_FLOOR):
            m.cyl(0.08, 0.14, WOOD_DARK, top=0.095, sides=7)
            with m.at(z=0.12):
                m.cyl(0.15, 0.13, "#dcc07a", top=0.03, sides=8)
    with m.at(*TABLE, DECK_FLOOR):
        m.cyl(0.09, 0.26, WOOD_DARK, sides=6)
        with m.at(z=0.26):
            m.box(0.42, 0.52, 0.04, "#e6d49a")
            with m.at(-0.09, 0.04, 0.11):
                m.ball(0.08, "#5fa83a", sides=8)
            with m.at(0.1, -0.06, 0.04):
                m.cyl(0.03, 0.15, "#3fb4a4", top=0.055, sides=8)
        for s in (-1, 1):
            with m.at(s * DECK_CHAIRS, 0, turn=s * -90):
                for x in (-0.16, 0.16):  # set back, clear of a penguin on the seat
                    with m.at(x, 0.2):
                        m.cyl(0.028, 0.55, "#d9c27a", sides=6)
                with m.at(0, 0.03, DECK_SEAT - 0.05):
                    m.box(0.33, 0.33, 0.05, "#c23a3a")
                with m.at(0, 0.2, 0.34):
                    m.box(0.29, 0.035, 0.16, "#c23a3a")


def wave_sign(m):
    """A board on a post in the water, with a wave on it, for where to surf."""
    m.cyl(0.035, 0.62, WOOD_DARK, sides=5)
    with m.at(0, -0.045, 0.3, lean=-8):
        m.box(0.36, 0.035, 0.3, WOOD_LIGHT)
        with m.at(y=-0.02):
            m.slab(
                [(-0.15, 0.04), (0.15, 0.04), (0.15, 0.1), (0.06, 0.12), (0.03, 0.2), (-0.03, 0.22), (-0.1, 0.13), (-0.15, 0.1)],
                0.01,
                "#2f8fd8",
            )


def build(m):
    path = [(-2.15, 1.42), (-1.1, 1.05), (0.2, 0.86), (0.85, 0.92), (0.75, 1.2), (-0.2, 1.42), (-0.95, 1.66), (-1.95, 1.8)]
    blob(m, loop(path, 28), FLAT, PATH)
    # A rope of floats across the mouth of the bay, a board floating before the deck, and rocks at the water's edge.
    floats = curve([(-1.6, -2.74, 0), (-0.3, -2.9, 0), (1.1, -2.92, 0), (2.5, -2.86, 0)], 11)
    floats = [(x, y, SEA + 0.02) for x, y, _ in floats]
    m.tube(floats, 0.018, "#e8e4d8", sides=3)
    for k, (x, y, z) in enumerate(floats):
        with m.at(x, y, z):
            m.ball(0.065, ("#f4f4f0", "#2f62c8")[k % 2], sides=6)
    with m.at(2.2, -2.52, SEA - 0.01, turn=-20):
        surfboard(m, "#f2e23a", "#d9323a", 1.2)
    for x, y, r in ((-2.2, -2.05, 0.62), (-2.64, -1.6, 0.34), (2.68, -2.1, 0.28)):
        with m.at(x, y, SEA - 0.1):
            rock(m, r)

    with m.at(*FIRE):
        with m.at(scale=FIRE_SCALE):
            fire(m)
        for x, y, turn, length in LOGS:
            with m.at(x, y, turn=turn):
                log(m, length)
    with m.at(*HUT, scale=HUT_SCALE):
        hut(m)
    with m.at(*CHAIR[:2], turn=CHAIR[2]):
        chair(m)
    with m.at(*UMBRELLA, scale=1.13):
        umbrella(m)
    with m.at(-2.26, 1.72, turn=12):
        chest(m)
    for x, y, turn, colors in TOWELS:
        with m.at(x, y, FLAT, turn=turn):
            m.sheet([[(-0.21, v, 0), (0.21, v, 0)] for v in (-0.4, 0.4)], colors[0])
            for k in range(3):
                with m.at(-0.075 + 0.12 * (k % 2), -0.27 + k * 0.27, 0.004):
                    m.cyl(0.085, 0.002, colors[1], sides=9)
    # Boards standing in the snow, in colours of their own, not the Surf Shop's; a boardwalk up to the deck; and
    # lights on a string from the hut to a post beside the Surf Shop.
    for x, y, color, stripe in ((1.4, 2.12, "#2f8fd8", "#ffffff"), (1.7, 2.18, "#3fb48a", "#f2e23a")):
        with m.at(x, y, 0.45, tilt=80), m.at(turn=90):
            surfboard(m, color, stripe, 0.95)
    for k in range(3):
        with m.at(0.88 + k * 0.2, 0.64 - 0.2 * k, 0, turn=3 * (-1) ** k - 45):
            m.box(0.265, 0.5, 0.035 + 0.03 * k, (WOOD, "#8f6030")[k % 2])
    with m.at(*DECK):
        deck(m)
    deck_things(m)
    with m.at(1.0, -2.1, SEA - 0.1):
        wave_sign(m)
    with m.at(-2.62, -0.45):
        m.bush(0.5, 0.3, 0.18, color="#4f8a5e", light="#eef6f4", seed=7)
    walls(m)
    px, py, high = LIGHTS_POST
    with m.at(px, py):
        m.cyl(0.04, high, WOOD_DARK, sides=5)
    sx, sy, sz = HUT[0] + 0.93, HUT[1] - 0.36, 1.58  # the front corner of the hut's roof
    wire = [(sx + (px - sx) * t, sy + (py - sy) * t, sz + (high - 0.03 - sz) * t - 0.7 * t * (1 - t)) for t in (k / 6 for k in range(7))]
    m.tube(wire, 0.014, "#2c2c34", sides=3)
    for k, (x, y, z) in enumerate(wire[1:-1]):
        with m.at(x, y, z - 0.07):
            m.ball(0.065, ("#f04ab0", "#c8f03a", "#3fe0d0", "#a04af0")[k % 4], sides=7, material="glow")
    staircase(m)
    for x, y, size, up in PINES:
        with m.at(x, y, up, scale=size):
            pineTree.build(m)
    with m.at(-0.62, -0.62, FLAT):  # a starfish
        for k in range(5):
            with m.at(turn=k * 72), m.at(0.06):
                m.box(0.12, 0.06, 0.025, "#f09a3a", top=(0.6, 0.6))
    with m.at(0.62, -0.66, FLAT):  # a shell
        fan = [(0.11 * math.cos(a), 0.11 * math.sin(a)) for a in (math.pi * k / 5 for k in range(6))]
        for k, (p, q) in enumerate(itertools.pairwise(fan)):
            blob(m, [(0, -0.05), p, q], 0.03, ("#f6ded0", "#e0b8a4")[k % 2])
