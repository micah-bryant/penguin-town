"""The dojo's gate at Christmas: big bulbs hung under its lower beam and a wreath in the middle."""

from holiday.kit import bulbs_along, light_wreath


def build(m):
    for side in (-1, 1):
        bulbs_along(m, [(side * 0.7, -0.05, 1.14), (side * 0.14, -0.06, 1.14)], droop=0.05, spacing=m.q(0.11, 0.14), start=side + 1)
    with m.at(0, -0.09, 1.3):
        light_wreath(m, 0.12)
