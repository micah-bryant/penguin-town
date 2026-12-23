"""The face of the black pets, who are never amused. It goes on the body of blender/models/pet.py."""

from models.pet import grumpy, looking_up


def build(m):
    with looking_up(m):
        grumpy(m)
