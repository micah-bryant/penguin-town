"""The dojo at Christmas, after the original's party of 2008: blue-green garland with icy blue lights along the walls,
white snowflakes hanging high over the back, the little tree by the gate strung with blue lights, and wreaths over
the doors of fire and snow."""

import itertools
import math
from random import Random

from holiday.kit import bulb_at, sag, wreath
from mathutils import Vector
from plants import OLD_PINE
from rooms.dojo import BACK, BAND, SIDE_DOOR, SIDE_LENGTH, on_side, side_at

FIR_DARK, FIRS = "#2f6670", ("#3f7f86", "#5b9fa4", "#4a8c90", "#84bcbe")
"""The garland's frosty blue-green."""
ICY = ("#4fd6f4", "#eaf8ff", "#2fa8e8")
FLAKE = "#f4f9ff"


def lights(m, points, droop=0.05, spacing=0.15, r=0.028, colors=ICY, start=0):
    """Bulbs in the given colors hanging from a garland through `points`, evenly spread over each span. The garland
    carries them, so they need no wire of their own."""
    k = start
    for a, b in itertools.pairwise(points):
        a, b = Vector(a), Vector(b)
        count = max(1, round((b - a).length / spacing))
        for i in range(count):
            t = (i + 0.5) / count
            p = a.lerp(b, t)
            k += 1
            with m.at(p.x, p.y, p.z - droop * 4 * t * (1 - t) - r * 1.1):
                bulb_at(m, r, colors[k % len(colors)])


def garland(m, points, r=0.05, droop=0.09, spacing=0.2):
    """A rope of frosty fir with needles all around it, sagging between `points`, with icy bulbs hanging under it."""
    path, luck = [Vector(p) for p in sag(points, droop, m.q(8, 5))], Random(3)
    m.tube(path, r * 0.62, FIR_DARK, sides=m.q(8, 5))
    needles = []
    for a, b in itertools.pairwise(path):
        along = (b - a).normalized()
        frame = along.to_track_quat("Z", "Y")
        for k in range(count := max(4, round((b - a).length / 0.0075))):
            turn = k * 2.4
            out = frame @ Vector((math.cos(turn), math.sin(turn), 0))
            if out.y > 0.5:  # toward the wall
                continue
            foot, side = a.lerp(b, k / count) + out * r * 0.45, out.cross(along) * 0.008
            tip = foot + (out + along * 0.7) * r * luck.uniform(0.75, 1.1)
            if side.cross(tip - foot).dot((0, -1, 1)) < 0:  # each is seen from one side only: from above and in front
                side = -side
            needles.append(((foot - side, foot + side, tip), FIRS[k % len(FIRS)]))
    m.flakes(needles)
    lights(m, [(x, y, z - r * 0.8) for x, y, z in points], droop, spacing, r * 0.6)


LINTEL = 0.9
"""How far to either side the lintel over a door goes, with a bit to spare."""


def hang(m, start, end):
    """Garland in three spans along the beam of a wall that faces -Y."""
    garland(m, [(start + (end - start) * k / 3, -0.17, BAND + 0.1) for k in range(4)])


def snowflake(m, r):
    """Six spokes with little branches, standing up and facing -Y, centered on the origin."""
    thick = r * 0.16
    for k in range(3):
        with m.at(lean=60 * k), m.at(z=-r):
            m.box(thick, thick * 0.6, 2 * r, FLAKE)
    for k in range(6):
        with m.at(lean=60 * k), m.at(z=r * 0.5):
            for s in (-1, 1):
                with m.at(lean=s * 50):
                    m.box(thick * 0.8, thick * 0.5, r * 0.38, FLAKE)


def build(m):
    # Garland along the beams under the high windows, on both sides of each door, and a wreath over those of fire and snow.
    for s in (-1, 1):
        with m.at(0, BACK):
            hang(m, s * LINTEL, s * (side_at(BACK) - 0.12))
        with on_side(m, s):
            door = -s * SIDE_DOOR
            for end in (-1, 1):
                hang(m, door + end * LINTEL, end * (SIDE_LENGTH / 2 - 0.1))
            with m.at(door, -0.4, 1.64, tilt=-8):
                wreath(m, 0.15, twisted=True)

    # Snowflakes that hang on threads from the beam at the back, on both sides of its door.
    for x, z, r in ((-2.15, 1.42, 0.13), (-1.5, 1.33, 0.1), (-0.72, 1.4, 0.09), (0.72, 1.38, 0.1), (1.5, 1.4, 0.12), (2.15, 1.32, 0.1)):
        with m.at(x, BACK - 0.45, z):
            snowflake(m, r)
        m.tube([(x, BACK - 0.45, z + r), (x, BACK - 0.16, BAND)], 0.004, "#c9d6e6", sides=3)

    # Icy blue lights in the old pine: see `platform` in rooms/dojo.py.
    with m.at(0.74, 0.74, 0.085, scale=1.25):
        for k, ((x, y, z), (w, d, _)) in enumerate(OLD_PINE):
            for i in range(5):
                t = math.tau * (i + 0.3 * k) / 5
                with m.at(x + 0.47 * w * math.cos(t), y + 0.47 * d * math.sin(t), z + 0.005):
                    bulb_at(m, 0.014, ICY[(i + k) % 3])
