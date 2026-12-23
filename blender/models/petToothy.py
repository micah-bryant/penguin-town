"""The face of the orange pets, with its two teeth. It goes on the body of blender/models/pet.py."""

from models.pet import looking_up, toothy


def build(m):
    with looking_up(m):
        toothy(m)
