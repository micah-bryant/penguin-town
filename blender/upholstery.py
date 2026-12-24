"""Seats covered with cloth: cushions with seams between them, and printed plaid."""

import itertools
import math
from typing import NamedTuple

import furniture as f


class Plaid(NamedTuple):
    """The colors of a cloth: its ground, its dark and pale stripes, where two pale ones cross, and its seams."""

    ground: str
    dark: str
    pale: str
    cross: str
    seam: str


def ticks(length, seams):
    """Where to cut cloth so that each stripe and each seam has faces of its own: along `length`, which has some seams."""
    cuts = {0.0, length}
    for k in range(math.ceil(length / 0.09)):
        cuts |= {k * 0.09 + at for at in (0.0, 0.018, 0.048, 0.061)}
    cuts = {cut for cut in cuts if cut <= length and all(abs(cut - seam) > 0.034 for seam in seams)}
    return sorted(cuts | {seam + at for seam in seams for at in (-0.03, -0.018, -0.007, 0, 0.007, 0.018, 0.03) if 0 <= seam + at <= length})


def upholstery(m, w, line, columns, seams, cloth, bend=0.0, slants=(0.0, 0.0)):
    """Flat cushions of a printed `Plaid`, `w` wide, that go up and over a seat along a line of points (y, z) from its front edge.
    `seams` are the points of the line where one cushion ends. `bend` rounds a back, and `slants` cut the ends for a corner."""
    parts = [math.dist(a, b) for a, b in itertools.pairwise(line)]
    along = [sum(parts[:k]) for k in range(len(line))]
    across_seams, along_seams = [w * k / columns for k in range(columns + 1)], [along[k] for k in seams]

    def at(far):
        k = max(k for k in range(len(parts)) if along[k] <= far + 1e-9)
        (y1, z1), (y2, z2) = line[k : k + 2]
        t = (far - along[k]) / parts[k]
        return y1 + (y2 - y1) * t, z1 + (z2 - z1) * t

    def height(far, cuts):
        """Flat, but down at the seams."""
        near = min(abs(far - cut) for cut in cuts)
        return math.sin(math.pi / 2 * min(1, near / 0.03))

    lengths, sides = ticks(along[-1], along_seams), ticks(w, across_seams)

    def place(i, far):
        (y, z), (y1, z1), (y2, z2) = at(far), at(max(0, far - 0.02)), at(min(along[-1], far + 0.02))
        long = math.dist((y1, z1), (y2, z2))
        out = 0.014 * height(i, across_seams) * height(far, along_seams)
        y, z = y - (z2 - z1) / long * out, z + (y2 - y1) / long * out
        left, right = -w / 2 - slants[0] * y, w / 2 + slants[1] * y
        x = left + (right - left) * i / w
        return x, y - bend * (2 * x / w) ** 2 * max(0, z - f.SEAT), z

    def print_at(far, cuts):
        """What is printed there: a seam, a dark or a pale stripe or nothing."""
        if min(abs(far - cut) for cut in cuts) < 0.007:
            return "seam"
        return {0: "dark", 2: "pale"}.get(next(k for k, end in enumerate((0.018, 0.048, 0.061, 0.0901)) if far % 0.09 < end), "")

    colors = {}
    rows = [[place(i, far) for i in sides] for far in lengths]
    for (far1, far2), (low, high) in zip(itertools.pairwise(lengths), itertools.pairwise(rows)):
        for k, (i1, i2) in enumerate(itertools.pairwise(sides)):
            prints = (print_at((i1 + i2) / 2, across_seams), print_at((far1 + far2) / 2, along_seams))
            if "seam" in prints:
                color = cloth.seam
            elif prints == ("pale", "pale"):
                color = cloth.cross
            else:
                color = cloth.dark if "dark" in prints else cloth.pale if "pale" in prints else cloth.ground
            colors.setdefault(color, []).append([[low[k], low[k + 1]], [high[k], high[k + 1]]])
    for color, faces in colors.items():
        for face in faces:
            m.sheet(face, color)
