"""Read the pinned world's binary FBX unit metadata; no engine or asset mutation."""
import hashlib
import importlib
import json
from pathlib import Path
import sys
import types

ROOT = Path(__file__).resolve().parents[2]
PARSER = Path("C:/Program Files/Blender Foundation/Blender 5.2/5.2/scripts/addons_core/io_scene_fbx")
package = types.ModuleType("_world_fbx_readonly")
package.__path__ = [str(PARSER)]
sys.modules[package.__name__] = package
parser = importlib.import_module(package.__name__ + ".parse_fbx")


def child(element, name):
    return next(item for item in element.elems if item.id == name)


def properties(element):
    return {item.props[0].decode(): list(item.props[4:])
            for item in child(element, b"Properties70").elems}


rows = []
for relative in ("geometry/Island_Sectors.fbx", "props/Lagoon_Props.fbx",
                 "foliage_meshes/Foliage_Sources.fbx"):
    path = ROOT / "artifacts/island/island-6a94452fb58f8072" / relative
    data, version = parser.parse(str(path))
    settings = properties(child(data, b"GlobalSettings"))
    settings = {key: value for key, value in settings.items() if "Unit" in key or "Axis" in key}
    models = [item for item in child(data, b"Objects").elems if item.id == b"Model"]
    scales = {}
    for model in models:
        scale = properties(model).get("Lcl Scaling", [1, 1, 1])
        assert all(abs(value - 100) < .0001 for value in scale), (relative, scale)
        key = str(scale)
        scales[key] = scales.get(key, 0) + 1
    assert settings["UnitScaleFactor"] == [1.0], settings
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    rows.append({"file": relative, "sha256": digest, "fbx_version": version,
                 "model_count": len(models), "settings": settings, "scale_counts": scales})

output = Path(__file__).with_suffix(".json")
output.write_text(json.dumps({"result": "PASS", "files": rows,
    "interpretation": "Centimetre FBX metadata with ~100 model scale already converts metre vertices; Interchange offset must be identity. Manifest/CSV values still require 100 cm/metre."}, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"result": "PASS", "models": [row["model_count"] for row in rows], "report": str(output)}))
