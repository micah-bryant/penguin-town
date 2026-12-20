"""Builds the game's models into src/models.

    blender --background --factory-startup --python-exit-code 1 --python blender/build_all.py -- [name ...]
"""

import importlib
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

from lib import Model  # noqa: E402

OUTPUT = HERE.parent / "src" / "models"


def model_names():
    return sorted(path.stem for path in (HERE / "models").glob("*.py"))


def build(name, quality):
    """Leaves just this model in the scene."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model = Model(quality)
    importlib.import_module(f"models.{name}").build(model)
    return model.finish(name)


def triangles(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    for name in names or model_names():
        obj = build(name, "web")
        bpy.ops.export_scene.gltf(
            filepath=str(OUTPUT / f"{name}.glb"),
            export_format="GLB",
            export_yup=True,
            export_texcoords=False,
            export_vertex_color="MATERIAL",
        )
        print(f"MODEL {name}: {triangles(obj)} triangles")
