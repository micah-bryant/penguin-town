"""A telephone's receiver, and what stands beside a telephone on a desk. All face -Y. The telephone itself is in gear.py."""

import math

from drawn import arc, dot, turns


def receiver(m, size, color, flat: float = 1, dark=None):
    """A telephone receiver standing on end and facing -Y, its two cups toward the right: our own sign."""
    spine = arc(0.6, 0, 0.74, 0.6, 122, 238, 16)
    rings = []
    for k, (x, z, _) in enumerate(spine):
        t = k / 8 - 1  # from one end to the other
        r = 0.105 + 0.07 * t * t
        a = math.radians(122 + 116 * k / 16)
        rings.append([(x + r * math.cos(b) * math.cos(a), flat * r * math.sin(b), z + r * math.cos(b) * math.sin(a)) for b in turns(14)])
    m.loft([[(x * size, y * size, z * size) for x, y, z in ring] for ring in rings], color)
    cup = [(0, -0.15), (0.13, -0.14), (0.2, -0.08), (0.235, 0), (0.24, 0.1), (0.21, 0.135), (0.17, 0.135), (0.155, 0.11), (0, 0.11)]
    for s in (-1, 1):
        with m.at(0.25 * size, 0, s * 0.505 * size, lean=90 + s * 14):
            m.lathe(
                [(r * size, h * size) for r, h in cup],
                lambda face: dark if dark and face.calc_center_median().z > 0.105 * size else color,
                sides=20,
                squash=flat,
            )


def monitor(m, w=0.32, h=0.22, seed=0, cable=0.0, sticker=""):
    """A computer screen facing -Y, with a picture and something written on it, and a back that swells, with slits. It can have a `cable`
    that goes so far back and over the edge of the desk, and a sticker on its back in some color."""
    body, dark, light = "#434857", "#2a2e39", "#7fd2f0"
    m.box(0.16, 0.12, 0.014, body, bevel=0.005)
    m.box(0.045, 0.035, 0.09, body)
    with m.at(z=0.065, tilt=-6):
        m.box(w, 0.045, h, body, bevel=0.012)

        def back(k, y, r=0.022):
            corners = ((1, -1, 270), (1, 1, 0), (-1, 1, 90), (-1, -1, 180))
            turns = [(sx * (w / 2 * k - r), sz * (h / 2 * k - r), math.radians(a + step)) for sx, sz, a in corners for step in (0, 45, 90)]
            return [(x + r * math.cos(a), y, h / 2 + z + r * math.sin(a)) for x, z, a in turns]

        shell = [(0.9, 0.02), (0.88, 0.03), (0.76, 0.04), (0.55, 0.0465)]
        m.loft([back(k, y) for k, y in shell][::-1], "#3b404e", open_ends=(False, True))
        for row in range(2):
            for k in range(6):
                with m.at((k - 2.5) * w * 0.085, 0.0465, h * (0.56 + 0.1 * row)):
                    m.box(w * 0.07, 0.002, 0.004, dark)
        if sticker:
            with m.at(-w * 0.17, 0.0475, h * 0.24, lean=8):
                m.box(0.05, 0.002, 0.05, sticker)
                for k in range(3):
                    with m.at(0, 0.001, 0.012 + 0.011 * k):
                        m.box(0.032, 0.002, 0.003, dark)
        with m.at(0, -0.021, 0.02):
            m.box(w - 0.04, 0.006, h - 0.04, light, material="glow")
            with m.at(0, -0.004):
                (island_page, chart_page, list_page)[seed % 3](m, w - 0.04, h - 0.04)
    if cable:
        way = [(0.03, 0.05, 0.11), (0.034, 0.075, 0.09), (0.04, 0.08, 0.02), (0.05, 0.095, 0.006)]
        m.tube([*way, (0.06, cable - 0.006, 0.006), (0.062, cable + 0.006, 0), (0.062, cable + 0.008, -0.05)], 0.005, dark, sides=5)


def page(m, x, z, w, h, color, y=0.0):
    """Something flat and square on a screen facing -Y, by its bottom middle."""
    m.sheet([[(x + s * w / 2, y, z + up) for s in (-1, 1)] for up in (0, h)], color, material="glow")


def island_page(m, w, h):
    """The island on the sea, with something written beside it."""
    m.sheet(
        [
            [(sx * 0.2 * w * math.cos(t) - 0.2 * w, 0, 0.5 * h + 0.3 * h * math.sin(t)) for sx in (-1, 1)]
            for t in (-1.2, -0.7, -0.2, 0.3, 0.8, 1.3)
        ],
        "#8fd07a",
        material="glow",
    )
    page(m, 0.24 * w, 0.18 * h, 0.4 * w, 0.64 * h, "#e6f7fc")
    for k in range(3):
        page(m, 0.24 * w, (0.3 + 0.17 * k) * h, 0.3 * w, 0.07 * h, ("#4f8fd0", "#f0a040", "#4f8fd0")[k], -0.002)


def chart_page(m, w, h):
    """How many calls there were, day by day."""
    page(m, 0, 0.08 * h, 0.88 * w, 0.84 * h, "#f2fbfd")
    page(m, 0, 0.8 * h, 0.88 * w, 0.12 * h, "#3f78b8", -0.001)
    for k, tall in enumerate((0.22, 0.36, 0.3, 0.5, 0.42, 0.62)):
        page(m, (-0.33 + 0.132 * k) * w, 0.14 * h, 0.085 * w, tall * h, ("#58b0a8", "#f0a040", "#d86a68")[k % 3], -0.002)


def list_page(m, w, h):
    """Who has to be called back."""
    page(m, 0, 0.06 * h, 0.9 * w, 0.88 * h, "#2f5f8c")
    for k in range(5):
        page(m, -0.36 * w, (0.14 + 0.16 * k) * h, 0.09 * w, 0.1 * h, "#f3c94a" if k % 3 else "#e8746e", -0.002)
        page(m, (0.06 - 0.03 * (k % 2)) * w, (0.16 + 0.16 * k) * h, (0.6 - 0.06 * (k % 2)) * w, 0.06 * h, "#dff2fa", -0.002)


def alarm_clock(m):
    """Round, with two bells and thin legs, facing -Y."""
    blue = "#5fc4e6"
    for x in (-0.045, 0.045):
        m.tube([(x, 0, 0.04), (x * 1.5, 0, 0.006)], 0.011, "#e0a040", sides=6)
        with m.at(x * 1.15, 0, 0.178, lean=x * 600):
            m.lathe([(0.038, 0), (0.036, 0.015), (0.022, 0.03), (0, 0.034)], "#f2c043", sides=14)
    m.tube([(-0.02, 0, 0.17), (-0.02, 0, 0.215), (0.02, 0, 0.215), (0.02, 0, 0.17)], 0.006, "#e0a040", sides=5)
    with m.at(0, 0.03, 0.105), m.at(tilt=90):
        m.lathe(
            [(0.07, 0), (0.084, 0.012), (0.084, 0.055), (0.072, 0.066), (0.068, 0.058), (0, 0.058)],
            lambda face: "#fbfdfb" if face.normal.z > 0.9 and math.hypot(*face.calc_center_median()[:2]) < 0.06 else blue,
            sides=28,
        )
    with m.at(0, -0.0295, 0.105):
        clock_face(m, 0.06, -52, 48)


def clock_face(m, r, hour=None, minute=None):
    """Dots for the hours and two hands, each so many degrees on, facing -Y. Without those, the game shows the time."""
    for k, a in enumerate(turns(12)):
        with m.at(0.93 * r * math.cos(a), 0, 0.93 * r * math.sin(a)):
            dot(m, r * (0.08 if k % 3 else 0.13), "#33404c")
    for lean, long in ((hour, 0.57), (minute, 0.78)):
        if lean is not None:
            with m.at(0, -0.002, 0, lean=lean):
                m.box(r * 0.13, 0.003, r * long, "#33404c")
    with m.at(y=-0.007 if hour is None else -0.004):
        dot(m, r * 0.15, "#c8383a")
