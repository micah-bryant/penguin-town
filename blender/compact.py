"""Rounds the numbers in finished models, so that they download quicker: with fewer different digits the files compress
better. What is left is far finer than anybody can see. build_all.py does this to each model it builds."""

import json
import struct
from array import array

STEPS = {"POSITION": 16384, "NORMAL": 128, "COLOR_0": 4096}
"""Positions are rounded to 1/16384 of a tile, normals to 1/128 and colors to 1/4096."""
NUMBERS = {"VEC3": 3, "VEC4": 4}


def compact(path):
    """Rounds the numbers in one .glb file, which is a header, a description of what is where, and the numbers."""
    file = bytearray(path.read_bytes())
    (length,) = struct.unpack_from("<I", file, 12)
    description = json.loads(file[20 : 20 + length])
    numbers = 28 + length
    names = {i: name for mesh in description["meshes"] for part in mesh["primitives"] for name, i in part["attributes"].items()}
    for i, name in names.items():
        accessor = description["accessors"][i]
        start = numbers + description["bufferViews"][accessor["bufferView"]].get("byteOffset", 0)
        end = start + 4 * accessor["count"] * NUMBERS[accessor["type"]]
        steps = STEPS[name]
        # Adding nothing makes the two zeros, plain and negative, one.
        file[start:end] = array("f", [round(value * steps) / steps + 0.0 for value in array("f", bytes(file[start:end]))]).tobytes()
    path.write_bytes(file)
