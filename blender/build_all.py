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
    """Every script: those in models/ by file name, and those in rooms/ as "rooms/<file name>"."""
    rooms = [f"rooms/{path.stem}" for path in (HERE / "rooms").glob("*.py")]
    return sorted([path.stem for path in (HERE / "models").glob("*.py")] + rooms)


ROOM_SCALE = 1.55
"""How much rooms are enlarged after they are built, so that penguins look as small beside doors and furniture as in
the original. A script's own SCALE replaces this where penguins were drawn larger or smaller."""


def build(name, quality):
    """Builds one model in an empty scene, so the export holds nothing else."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model = Model(quality)
    is_room = name.startswith("rooms/")
    script = importlib.import_module(name.replace("/", ".") if is_room else f"models.{name}")
    with model.at(scale=getattr(script, "SCALE", ROOM_SCALE) if is_room else 1):
        script.build(model)
    return model.finish(name)


def triangles():
    """How many there are in the scene."""
    return sum(len(p.vertices) - 2 for mesh in bpy.data.meshes for p in mesh.polygons)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    quality = "full" if "--full" in names else "web"
    for name in [name for name in names if name != "--full"] or model_names():
        build(name, quality)
        path = OUTPUT[quality] / f"{name}.glb"
        path.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(
            filepath=str(path),
            export_format="GLB",
            export_yup=True,
            export_texcoords=False,
            export_vertex_color="MATERIAL",
        )
        print(f"MODEL {name}: {triangles()} triangles")
