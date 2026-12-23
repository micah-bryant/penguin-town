"""Builds the game's models into src/models and packs the rooms, or builds detailed versions to look at into blender/full.

blender --background --factory-startup --python-exit-code 1 --python blender/build_all.py -- [--full] [name ...]
"""

import importlib
import subprocess
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

from compact import compact  # noqa: E402
from lib import Model  # noqa: E402

OUTPUT = {"web": HERE.parent / "src" / "models", "full": HERE / "full"}

PIECES = {"holiday/kit", "stonePet", "torii", "holiday/torii", "waterfallCliff"}
"""Scripts that others build with, whose own models the game doesn't use."""


def model_names():
    """Every script: those in models/ by file name, those in rooms/ as "rooms/<file name>", and the Christmas
    decorations for either in holiday/ as "holiday/<its name>". Without those that are only pieces of others."""
    rooms = [f"rooms/{path.stem}" for path in (HERE / "rooms").glob("*.py")]
    holiday = [f"holiday/{path.relative_to(HERE / 'holiday').with_suffix('').as_posix()}" for path in (HERE / "holiday").rglob("*.py")]
    models = [path.stem for path in (HERE / "models").glob("*.py")]
    return sorted(name for name in models + rooms + holiday if name not in PIECES)


ROOM_SCALE = 1.55
"""How much rooms are enlarged after they are built, so that penguins look as small beside doors and furniture as in
the original. A script's own SCALE replaces this where penguins were drawn larger or smaller."""


def script_of(name):
    """The script that builds a model: holiday/<name> is the decoration that the game adds to <name> at Christmas."""
    if name.startswith("holiday/"):
        return importlib.import_module(name.replace("/", "."))
    return importlib.import_module(name.replace("/", ".") if name.startswith("rooms/") else f"models.{name}")


def build(name, quality):
    """Builds one model in an empty scene, so the export holds nothing else. A decoration gets the scale of the model
    it decorates, so the two line up."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model = Model(quality)
    decorated = name.removeprefix("holiday/")
    model.is_room = decorated.startswith("rooms/")
    scale = getattr(script_of(decorated), "SCALE", ROOM_SCALE) if decorated.startswith("rooms/") else 1
    with model.at(scale=scale):
        script_of(name).build(model)
    return model.finish(name)


def triangles():
    """How many there are in the scene."""
    return sum(len(p.vertices) - 2 for mesh in bpy.data.meshes for p in mesh.polygons)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    quality = "full" if "--full" in names else "web"
    built = [name for name in names if name != "--full"] or model_names()
    for name in built:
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
        compact(path)
        print(f"MODEL {name}: {triangles()} triangles")
    if quality == "web" and any("rooms/" in name for name in built):
        subprocess.run([HERE.parent / "scripts" / "box.sh", "npm", "run", "--silent", "pack:rooms"], check=True)
