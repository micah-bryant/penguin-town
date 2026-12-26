"""Clothes on hangers and other things to wear, for shops. They face -Y."""

import itertools
import math

from goods import hoop
from lib import curve
from mathutils import Vector
from rough import mixed
from shapes import ellipse


def tapered(m, points, thick, color, sides=8):
    """A round limb through some points that gets thinner or thicker evenly, from one size to the other."""
    path = [Vector(p) for p in curve(points, 5)]
    rings = []
    for k, p in enumerate(path):
        frame = (path[min(k + 1, 4)] - path[max(k - 1, 0)]).to_track_quat("Z", "Y").to_matrix()
        r = thick[0] + (thick[1] - thick[0]) * k / 4
        rings.append([p + frame @ Vector((x, y, 0)) for x, y in ellipse(r, r, sides)])
    m.loft(rings, color, smooth=True)


def garment(m, color, kind="hoodie", trim=None):
    """Hangs down from the origin on a hanger and faces -Y, round and in folds: a "hoodie", "tee", "dress" or "vest", or one in "plaid"
    or "stripes"."""
    trim = trim or mixed(color, "#1a1420", 0.3)
    long = {"dress": 0.4, "tee": 0.27, "vest": 0.3}.get(kind, 0.34)
    m.tube([(0, 0, -0.05), (0, 0, -0.01), (0.018, 0, 0.012), (0, 0, 0.03), (-0.018, 0, 0.014)], 0.006, "#d8d0d0", sides=4)
    flare = 1.45 if kind == "dress" else 1.0
    shape = (
        (1, 0.092 * flare, 0.036),
        (0.88, 0.095 * flare, 0.043),
        (0.5, 0.078, 0.045),
        (0.16, 0.088, 0.042),
        (0.04, 0.066, 0.034),
        (0, 0.034, 0.026),
    )

    def cloth(face):
        middle = face.calc_center_median()
        down = (-0.045 - middle.z) / long
        if down > 0.9 or down < 0.03 or (kind == "vest" and abs(middle.x) < 0.03 and middle.y < 0):
            return trim
        if kind == "stripes":
            return trim if math.floor(down * 7) % 2 else color
        if kind == "plaid":
            return (color, trim, mixed(color, trim, 0.5))[(math.floor(down * 6) + math.floor(middle.x * 30)) % 3]
        return color

    if kind in ("stripes", "plaid"):  # with a row of faces for each stripe
        shape = [(d, *(_between(shape, d, i) for i in (1, 2))) for d in (1, 0.857, 0.714, 0.571, 0.429, 0.286, 0.143, 0.04, 0)]
    m.loft([[(x, y, -0.045 - long * down) for x, y in ellipse(half, deep, 10)] for down, half, deep in shape], cloth, smooth=True)
    reach = {"tee": 0.5, "dress": 0.45, "vest": 0}.get(kind, 1.0)
    for s in (-1, 1) if reach else ():
        arm = [(s * 0.045, 0, -0.082), (s * 0.095, 0, -0.115), (s * (0.112 + 0.026 * reach), -0.014, -0.12 - 0.2 * reach)]
        tapered(m, arm, (0.044, 0.03), color)
        with m.at(arm[2][0], arm[2][1], arm[2][2] - 0.008):
            hoop(m, [(0.028, 0), (0.034, 0.002), (0.03, 0.028)], trim, sides=8)
    if kind == "hoodie":
        with m.at(0, 0.022, -0.07, tilt=-20):
            m.ball(0.058, trim, scale=(1.05, 0.62, 0.72), sides=8)
        with m.at(0, -0.045, -0.045 - long * 0.68):
            m.box(0.1, 0.012, 0.055, trim, top=(0.7, 1))


def _between(rows, at, column):
    """What a column of rows, whose first goes down, is at some value of that."""
    for high, low in itertools.pairwise(rows):
        if low[0] <= at:
            return low[column] + (high[column] - low[column]) * (at - low[0]) / (high[0] - low[0])
    return rows[-1][column]


def scarf(m, one="#3f7a3a", other="#c8382e"):
    """Wound around a post, in stripes, one end hanging down."""
    m.cyl(0.03, 0.24, "#5a4a5a", sides=10)
    for k, (z, r) in enumerate(((0.045, 0.08), (0.095, 0.072), (0.145, 0.08), (0.195, 0.068))):
        path = [(x, y, z + 0.012 * math.sin(3 * i + k)) for i, (x, y) in enumerate(ellipse(r, r * 0.8, 10))]
        for i in range(10):
            m.tube([path[i], path[(i + 1) % 10]], 0.03, (one, other)[(i + k) % 2], sides=7, open_ends=(True, True))
    for k in range(4):
        with m.at(0.07, -0.075, 0.14 - k * 0.032):
            m.box(0.055, 0.02, 0.034, (one, other)[k % 2], bevel=0.005)


def party_hat(m, colors=("#f0d040", "#c844a0", "#f4ecdc")):
    """A striped cone on a stand."""
    m.lathe([(0.07, 0), (0.07, 0.012), (0.018, 0.022), (0.018, 0.08)], "#e8e2d8", sides=14)
    with m.at(z=0.07):
        for k in range(5):
            hoop(m, [(0.085 * (1 - k / 5), k * 0.042), (max(0.003, 0.085 * (1 - (k + 1) / 5)), (k + 1) * 0.042)], colors[k % 3])
        with m.at(z=0.215):
            m.ball(0.024, colors[0], sides=10)


def flower_ring(m, colors=("#e86a5a", "#f4e8d8", "#f0a03c", "#e87aa8")):
    """To wear around the neck. It leans back."""
    with m.at(0, -0.02, 0.135, tilt=-12):
        for k, (x, z) in enumerate(ellipse(0.105, 0.105, 14)):
            with m.at(x, -0.012 * (k % 2), z):
                m.ball(0.036, colors[k % len(colors)], scale=(1, 0.7, 1), sides=6)
                with m.at(0, -0.026):
                    m.ball(0.012, "#ffe27a", sides=6)


def handbag(m, color="#c93478", dark="#8a2050"):
    m.box(0.21, 0.08, 0.13, color, bevel=0.022, top=(0.84, 0.8))
    with m.at(0, -0.038, 0.05):
        m.box(0.19, 0.02, 0.07, dark, bevel=0.012, top=(0.9, 1))
        with m.at(0, -0.014, 0.004):
            m.ball(0.014, "#f2c84a", sides=8)
    m.tube(curve([(-0.07, 0, 0.12), (-0.055, 0, 0.2), (0.055, 0, 0.2), (0.07, 0, 0.12)], 11), 0.01, dark, sides=6)


def spectacles(m, rim, lens, w=0.17, square=False):
    """Centered between their two glasses."""
    r = w * 0.24
    shape = [(-r, -r * 0.6), (r * 0.9, -r * 0.75), (r * 1.1, r * 0.7), (-r, r * 0.65)] if square else ellipse(r * 1.1, r * 0.85, 10)
    for s in (-1, 1):
        with m.at(s * w * 0.27):
            m.tube([(x, 0, z) for x, z in [*shape, shape[0]]], w * 0.032, rim, sides=5)
            with m.at(0, -0.002):
                m.slab(shape, 0.004, lens)
        m.tube([(s * w * 0.52, 0, r * 0.3), (s * w * 0.54, w * 0.22, r * 0.3), (s * w * 0.52, w * 0.5, 0)], w * 0.026, rim, sides=5)
    m.tube([(-w * 0.06, 0, r * 0.25), (0, -0.004, r * 0.42), (w * 0.06, 0, r * 0.25)], w * 0.032, rim, sides=5)
