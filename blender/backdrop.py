"""What is seen around a room in the open air: a sky painted on a wall that curves round behind it, clouds and the sea. All of it
shines, so that it keeps its colors in any light and nothing shades it."""

import itertools
import math

from rough import mixed


def sky(m, r, low, colors):
    """A wall `r` away on all sides but the front, where the room is looked at from and its light comes from. `colors` are
    (height, color) from its foot, which is at `low`, up to its top. Toward its ends it takes on the color of its top, which is that of
    all behind it, so that no edge shows."""

    def color(p):
        beside = abs(math.degrees(math.atan2(p.x, p.y)))
        return mixed(at_height(p), colors[-1][1], (beside - 105) / 33)

    def at_height(p):
        for (z1, a), (z2, b) in itertools.pairwise(((low, colors[0][1]), *colors)):
            if p.z <= z2:
                return mixed(a, b, (p.z - z1) / (z2 - z1 or 1))
        return colors[-1][1]

    around = [math.radians(230 - 280 * k / 56) for k in range(57)]
    heights = sorted({low, *(z for z, _ in colors)})
    m.sheet([[(r * math.cos(a), r * math.sin(a), z) for a in around] for z in heights], color, blend=True, material="glow")


def sea(m, r, z, bands):
    """The sea as far as the sky at `r`, and farther where that is open. `bands` are (how far each goes, color) from the middle."""
    around = [math.tau * k / 72 for k in range(73)]

    def ring(far):
        rows = ((far * (1 + 3 * max(0.0, -math.sin(a) - 0.766) * far / r), a) for a in around)
        return [(each * math.cos(a), each * math.sin(a), z) for each, a in rows]

    for (low, _), (high, color) in itertools.pairwise(((0.01, ""), *bands)):
        m.sheet([ring(high), ring(low)], color, material="glow")


def cloud(m, width, puffs, is_far=False):
    """White above and gray below, flat, facing -Y. `puffs` are (how far to the side, how high, how large), for a cloud 1 wide. One that
    `is_far` has no back."""
    shade = [mixed("#b4bfcb", "#ffffff", k / 8) for k in range(9)]
    with m.at(scale=width):
        for i, (x, z, r) in enumerate(puffs):

            def color(p, z=z):
                return shade[max(0, min(8, round((z + p.z + 0.05) / 0.16 * 8)))]

            with m.at(x, 0.02 * (i % 3), z):
                if is_far:
                    ways, heights = ([math.pi * (k / n - 0.5) for k in range(n + 1)] for n in (6, 14))
                    half = [
                        [(r * math.sin(a) * math.cos(b), -0.4 * r * math.cos(a) * math.cos(b), 0.88 * r * math.sin(b)) for a in ways]
                        for b in heights
                    ]
                    m.sheet(half, color, blend=True, smooth=True, material="glow")
                    continue
                m.ball(
                    r,
                    color,
                    scale=(1, 0.4, 0.88),
                    sides=18,
                    blend=True,
                    material="glow",
                )
