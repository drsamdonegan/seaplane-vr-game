"""Exact source-slot mapping for the pinned island foliage; no Unreal dependency.

The FBX deduplicates leaf materials and Unreal prunes unused material slots.
Never infer a material role from its numeric slot or the word 'rim'. All current
rim prototypes are broadleaf meshes. This repair deliberately uses the existing
mid leaf material for all three source tones; tonal/shader quality is a later gate.
"""
from __future__ import annotations

import json
from pathlib import Path

BUNDLE_ID = "island-6a94452fb58f8072"
MANIFEST_SHA256 = "9d1cf418f373f8f6630a8f61fb94535032c0489ddbb1e346736d147b74125559"
FOLIAGE_FBX_SHA256 = "c375180e56a1e935f7ef82ee5e4e4e3de07b202aa5bd1773ff4748707ecc06a9"
MATERIAL_ROOT = "/Game/SeaplaneVR/Environment/Materials/"
SOURCE_TO_TARGET = {
    "MAT_Leaf_Broadleaf": MATERIAL_ROOT + "MI_Leaves_Mid.MI_Leaves_Mid",
    "MAT_Leaf_Broadleaf_Mid": MATERIAL_ROOT + "MI_Leaves_Mid.MI_Leaves_Mid",
    "MAT_Leaf_Broadleaf_Dark": MATERIAL_ROOT + "MI_Leaves_Mid.MI_Leaves_Mid",
    "MAT_Bark": MATERIAL_ROOT + "MI_Bark_Island.MI_Bark_Island",
    "MAT_Rock_Shore": MATERIAL_ROOT + "MI_Rock_Island.MI_Rock_Island",
}
VARIANTS = {"broadleaf_a": 6, "broadleaf_b": 6, "broadleaf_rim": 6,
            "small_tree": 3, "shrub": 3, "fern": 3, "vine": 3,
            "groundcover": 2, "moss": 2, "driftwood": 2}
SOURCE_SLOTS_PATH = Path(__file__).with_name("foliage_source_slots.json")
_SOURCE = json.loads(SOURCE_SLOTS_PATH.read_text(encoding="utf-8"))
_EXPECTED_NAMES = {"SM_Veg_%s_%02d" % (family, i)
                   for family, count in VARIANTS.items() for i in range(count)}
_EXPECTED_NAMES.update("SM_ShoreRock_%02d" % i for i in range(5))
if (_SOURCE["source_sha256"] != FOLIAGE_FBX_SHA256
        or set(_SOURCE["meshes"]) != _EXPECTED_NAMES):
    raise ValueError("Foliage slot audit does not match the pinned source")
for _name, _row in _SOURCE["meshes"].items():
    if (_row["used_slots"] != [_row["declared"][i] for i in _row["used_indices"]]
            or not _row["used_slots"]
            or any(v not in SOURCE_TO_TARGET for v in _row["used_slots"])):
        raise ValueError("Invalid used material audit: " + _name)


def expected_source_slots(mesh_name: str) -> list[str]:
    """Material identities actually used by polygons in the pinned binary FBX."""
    if mesh_name not in _SOURCE["meshes"]:
        raise ValueError("Unknown pinned foliage prototype: " + mesh_name)
    return list(_SOURCE["meshes"][mesh_name]["used_slots"])


def resolve_slots(mesh_name: str, imported_slot_names: list[str]) -> list[str]:
    """Return targets in the observed UE slot order, rejecting missing/extra names.

    ImportedMaterialSlotName is the identity. A missing name is an error; do not
    substitute a numeric index, display slot name, existing override or asset name.
    Imported order may differ from FBX order without changing material semantics.
    """
    expected = expected_source_slots(mesh_name)
    if (not isinstance(imported_slot_names, list)
            or any(not isinstance(name, str) or name not in SOURCE_TO_TARGET
                   for name in imported_slot_names)
            or len(imported_slot_names) != len(expected)
            or len(set(imported_slot_names)) != len(imported_slot_names)
            or set(imported_slot_names) != set(expected)):
        raise ValueError("Source slot mismatch for %s: expected %r, observed %r" %
                         (mesh_name, expected, imported_slot_names))
    return [SOURCE_TO_TARGET[name] for name in imported_slot_names]


def mesh_slot_plan(mesh_name: str, mesh) -> list[dict]:
    """Read the reflected FStaticMaterial fields without changing the mesh."""
    rows = [{"index": i,
             "imported_slot_name": str(slot.get_editor_property("imported_material_slot_name")),
             "slot_name": str(slot.get_editor_property("material_slot_name"))}
            for i, slot in enumerate(mesh.get_editor_property("static_materials"))]
    targets = resolve_slots(mesh_name, [row["imported_slot_name"] for row in rows])
    return [{**row, "target": target} for row, target in zip(rows, targets)]
