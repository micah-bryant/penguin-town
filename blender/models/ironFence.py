"""A length of black spiked railing on a low stone wall under snow, after the one round the original's school, 1.5 long. Its ends are plain cuts and its bars half a step from them, so
that sections put end to end make one even fence."""

LENGTH = 1.5
BARS = 6
RAIL = "#2e2f36"
RAIL_LIGHT = "#4a4b55"
STONES = ("#d9bf97", "#cbb088", "#e2caa4", "#c0a47c")


def build(m):
    m.box(LENGTH, 0.15, 0.15, "#a98f6b")
    # Two courses of stones, a little proud of the mortar.
    for z, widths in ((0.008, (0.34, 0.24, 0.4, 0.28, 0.24)), (0.082, (0.2, 0.36, 0.26, 0.42, 0.26))):
        x = -LENGTH / 2
        for k, w in enumerate(widths):
            with m.at(x + w / 2, 0, z):
                m.box(w - 0.016, 0.172, 0.064, STONES[(k * 3 + round(z * 100)) % 4], bevel=0.01)
            x += w
    with m.at(z=0.15):
        m.box(LENGTH, 0.2, 0.03, "#e6d3b2")
    with m.at(z=0.18):
        m.box(LENGTH, 0.18, 0.03, "#f6faff", top=(1, 0.55))
    for z in (0.27, 0.5):
        with m.at(z=z):
            m.box(LENGTH, 0.022, 0.026, RAIL)
    step = LENGTH / BARS
    for k in range(BARS):
        post = k == BARS // 2
        with m.at(-LENGTH / 2 + step * (k + 0.5), 0, 0.17):
            wide, tall = (0.042, 0.46) if post else (0.02, 0.38)
            m.box(wide, wide, tall, RAIL)
            with m.at(z=tall):
                r = 0.05 if post else 0.042
                m.lathe([(0, -r), (r, 0), (0, r * 2.4)], RAIL_LIGHT, sides=m.q(16, 4))
