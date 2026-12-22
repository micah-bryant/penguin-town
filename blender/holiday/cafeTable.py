"""The Coffee Shop's table at Christmas: a red bow on the back of each chair, and a candle in a ring of fir on the cloth."""

from holiday.kit import GOLD, GREEN, RED, WHITE, light_bow
from models.cafeTable import CHAIR, SEAT, TABLE


def build(m):
    x, y, turn = CHAIR
    for side in (-1, 1):
        with m.at(side * x, y, turn=-side * turn), m.at(0, 0.21, SEAT + 0.17, turn=180, tilt=14):
            light_bow(m, 0.18)
    with m.at(-0.01, 0.09, TABLE):
        with m.at(z=-0.004):
            m.ring(0.045, 0.018, GREEN)
        m.cyl(0.018, 0.07, RED, sides=m.q(14, 6))
        with m.at(z=0.088):
            m.lathe([(0, -0.02), (0.01, 0), (0, 0.025)], GOLD, sides=m.q(10, 4), material="glow")
        for dx in (-0.045, 0.045):
            with m.at(dx, -0.01, 0.034):
                m.lathe([(0, -0.012), (0.012, 0), (0, 0.012)], RED if dx > 0 else WHITE, sides=m.q(10, 4))
