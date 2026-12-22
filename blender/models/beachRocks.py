"""Sea-worn grey rocks for the water's edge, finished down to below the water so they can stand partly in it."""

import math

LOW = -0.36
GREY = "#8d97a3"
GREY_LIGHT = "#b3bcc6"
WET = "#66717f"
WEED = "#5f8a68"


def pebble(m, w, d, h, seed):
    """A round, slightly lopsided rock from LOW up to `h`, darker where the water reaches it."""
    n = m.q(20, 9)

    def ring(share, z):
        return [
            (
                w / 2 * share * (1 + 0.09 * math.sin(2 * a + seed)) * math.cos(a),
                d / 2 * share * (1 + 0.08 * math.sin(3 * a + seed * 2)) * math.sin(a),
                z,
            )
            for a in (math.tau * k / n for k in range(n))
        ]

    rows = [(0.93, LOW), (1.03, -0.22), (1.0, h * 0.2), (0.86, h * 0.62), (0.52, h * 0.93)]
    lean = 0.04 * math.sin(seed)
    rings = [ring(share, z) for share, z in rows] + [[(lean, lean, h)]]

    def paint(face):
        z = face.calc_center_median().z
        return (
            (WEED if math.sin(face.calc_center_median().x * 11 + seed) > 0.3 else WET)
            if z < -0.06
            else GREY_LIGHT
            if face.normal.z > 0.6
            else GREY
        )

    m.loft(rings, paint, open_ends=(True, False), smooth=True)


def build(m):
    for x, y, w, d, h, seed in (
        (-0.32, 0.1, 0.78, 0.66, 0.36, 1.0),
        (0.3, 0.16, 0.62, 0.56, 0.25, 2.6),
        (0.04, -0.24, 0.5, 0.42, 0.15, 4.1),
        (0.6, -0.1, 0.36, 0.34, 0.1, 5.3),
        (-0.62, -0.22, 0.3, 0.28, 0.06, 0.4),
    ):
        with m.at(x, y, turn=seed * 40):
            pebble(m, w, d, h, seed)
