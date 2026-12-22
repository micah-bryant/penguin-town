"""One of the original's blue signs: a square board with a white arrow, pointing to the right as you look at its front, on
a short wooden post with snow at its foot."""

from lib import inset

POST, BLUE, BLUE_DARK, WHITE = "#8a5a3a", "#1f93d8", "#1670ab", "#ffffff"


def build(m):
    m.snow(0.3, 0.26, 0.05, drip=0.0, seed=6, corner=0.5, detail=0.7)
    m.box(0.07, 0.05, 0.3, POST, bevel=0.008)
    board = [(-0.19, -0.13), (0.19, -0.1), (0.2, 0.16), (-0.19, 0.13)]
    with m.at(0, -0.03, 0.34):
        m.slab(inset(board, -0.012), 0.05, BLUE_DARK, back_face=True)
        with m.at(y=-0.006):
            m.slab(board, 0.02, BLUE)
        arrow = [(-0.13, -0.022), (0.01, -0.016), (0.01, -0.07), (0.14, 0.018), (0.01, 0.1), (0.01, 0.05), (-0.13, 0.044)]
        with m.at(y=-0.012):
            m.slab(arrow, 0.012, WHITE)
