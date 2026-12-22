"""The speedboat of the Dock, in white with a red stripe: two seats behind a windscreen and a bench of cushions at the
stern, in a cockpit sunk into its hull. The game draws it, beside the pier or out on the sea. Its keel is at 0."""

import math

from models.dock import IRON, STRIPE, hoop

HULL, HULL_SHADE, SEAT, SEAT_DARK, COCKPIT = "#f7f7f4", "#d6dbe4", "#d8262e", "#a51d23", "#3f434c"
GUNWALE, FLOOR, RIM = 0.34, 0.225, 0.045
"""The top of the hull and the floor of the cockpit sunk into it, over the keel, and how thick its sides are."""
CUSHION = 0.12
"""How high the boat's seats are over its floor."""
FRONT_SEATS, BACK_SEAT, WINDSCREEN = -0.045, -0.675, 0.53
"""How far along the boat its seats and the foot of its windscreen are, from its middle toward the bow. Penguins come
aboard over its side, by the gap before the front seats or the one behind them: a penguin's width and a little."""
WINDSCREEN_TILT, WINDSCREEN_HEIGHT, WINDSCREEN_WIDTH = 30, 0.21, 0.56
"""It leans back toward the stern by the tilt, in degrees."""
CLEATS = ((0.375, -0.075), (0.2, 0.6))
"""On the boat's right side: one between the two ways aboard, one on the bow."""


def hull_ring(y, half, keel, sunk):
    """A cross section of the hull, so far along it, half as wide as `half` and with its keel at `keel`: from the right
    gunwale round under the keel to the left one, and back over the deck, or over the floor of the cockpit if `sunk`."""
    rise = 0.04 * max(0, y)  # the deck comes up a little toward the bow
    top, stripe = GUNWALE + rise, 0.195 + rise / 2
    side = [(half, top), (half, stripe + 0.055), (half, stripe), (half * 0.9, max(0.105, keel + 0.03)), (half * 0.35, keel + 0.015)]
    if sunk:
        side = [(half - RIM, FLOOR), (half - RIM, top), *side]
    return [(x, y, z) for x, z in [*side, (0, keel), *[(-x, z) for x, z in reversed(side)]]]


def boat(m):
    """A speedboat in white with a red stripe: two seats behind a windscreen and a bench of cushions at the stern, in a
    cockpit sunk into its hull."""
    dash = (0.46, 0.33, 0.03)
    cockpit = [(-0.85, 0.34, 0.045), (-0.3, 0.4, 0.0), (0.2, 0.395, 0.0), dash]
    bow = [dash, (0.64, 0.225, 0.07), (0.78, 0.105, 0.125), (0.87, 0.012, 0.16)]

    def paint(face):
        middle, normal = face.calc_center_median(), face.normal
        if abs(normal.y) < 0.95 and 0.2 < middle.z < 0.275 and abs(normal.z) < 0.6:
            return STRIPE
        if normal.z > 0.9 and middle.z < FLOOR + 0.01:
            return COCKPIT
        return HULL if normal.z > -0.2 else HULL_SHADE

    m.loft([hull_ring(*station, sunk=True) for station in cockpit], paint, open_ends=(False, True))
    m.loft([hull_ring(*station, sunk=False) for station in bow], paint)
    with m.at(0, -0.825, FLOOR):  # the stern's side of the cockpit
        m.box(0.6, 0.05, GUNWALE - FLOOR, HULL)
    # The two seats at the front, with backs leaning back, so a penguin sits on the front of the cushion clear of them.
    for x in (-0.17, 0.17):
        with m.at(x, FRONT_SEATS, FLOOR):
            m.box(0.27, 0.21, CUSHION - 0.05, SEAT_DARK)
            with m.at(z=CUSHION - 0.05):
                m.box(0.3, 0.25, 0.05, SEAT, bevel=0.018)
            with m.at(0, -0.105, CUSHION - 0.015, tilt=12):
                m.box(0.3, 0.045, 0.2, SEAT, bevel=0.018)
    with m.at(0, BACK_SEAT, FLOOR):  # the bench at the stern: three cushions and their backs on a dark frame
        m.box(0.6, 0.23, CUSHION - 0.05, SEAT_DARK)
        for k in (-1, 0, 1):
            with m.at(k * 0.2, 0, CUSHION - 0.05):
                m.box(0.185, 0.25, 0.05, SEAT, bevel=0.025)
            with m.at(k * 0.19, -0.1, CUSHION - 0.015, tilt=14):
                m.box(0.175, 0.045, 0.16, SEAT, bevel=0.02)
    # A dashboard with a wheel, under the windscreen, which leans back over it.
    half = WINDSCREEN_WIDTH / 2
    with m.at(0, WINDSCREEN - 0.055, GUNWALE):
        m.box(WINDSCREEN_WIDTH - 0.03, 0.11, 0.1, HULL)
        with m.at(-0.17, -0.03, 0.15, tilt=60):
            hoop(m, 0.052, 0.011, IRON, sides=m.q(28, 10))
    with m.at(0, WINDSCREEN, GUNWALE + 0.02):
        with m.at(tilt=WINDSCREEN_TILT):
            m.box(WINDSCREEN_WIDTH, 0.018, WINDSCREEN_HEIGHT, "#a6d8ee")
            with m.at(z=WINDSCREEN_HEIGHT):
                m.tube([(-half - 0.015, 0, 0), (half + 0.015, 0, 0)], 0.016, HULL, sides=m.q(8, 4))
        lean = math.radians(WINDSCREEN_TILT)
        top = (-WINDSCREEN_HEIGHT * math.sin(lean), WINDSCREEN_HEIGHT * math.cos(lean))
        for s in (-1, 1):  # struts up its sides to the top
            m.tube([(s * half, 0.03, 0), (s * half, *top)], 0.016, HULL, sides=m.q(8, 4))
    # A green light on the bow, and cleats for the ropes on the side.
    with m.at(0, 0.78, GUNWALE + 0.055):
        m.ball(0.032, "#3fd06a", sides=m.q(10, 6), material="glow")
    for x, y in CLEATS:
        with m.at(x, y, GUNWALE):
            m.box(0.04, 0.11, 0.04, "#b8bcc4")


def build(m):
    with m.at(turn=180):  # the bow is its front
        boat(m)
