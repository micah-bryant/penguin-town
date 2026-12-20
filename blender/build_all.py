"""Builds the game's models into src/models, or detailed versions to look at into blender/full.

blender --background --factory-startup --python-exit-code 1 --python blender/build_all.py -- [--full] [name ...]
"""

import importlib
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

from lib import Model  # noqa: E402

OUTPUT = {"web": HERE.parent / "src" / "models", "full": HERE / "full"}


def model_names():
    return sorted(path.stem for path in (HERE / "models").glob("*.py"))


def build(name, quality):
    """Builds one model in an empty scene, so the export holds nothing else."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model = Model(quality)
    importlib.import_module(f"models.{name}").build(model)
    return model.finish(name)


def triangles(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    quality = "full" if "--full" in names else "web"
    for name in [name for name in names if name != "--full"] or model_names():
        obj = build(name, quality)
        bpy.ops.export_scene.gltf(
            filepath=str(OUTPUT[quality] / f"{name}.glb"),
            export_format="GLB",
            export_yup=True,
            export_texcoords=False,
            export_vertex_color="MATERIAL",
        )
        print(f"MODEL {name}: {triangles(obj)} triangles")
