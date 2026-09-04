"""Import the scripted S.21 (GAME-RUNBOOK P0.G1 step 3) and write gates/aircraft_import.json.

Run under run_ue.ps1 (commandlet, -NullRHI fine). Idempotent: re-imports over the same assets.
One static mesh per Blender object (combine off) so hinged parts and the prop hub are their own
components; UCX_* boxes become simple collision by the FBX convention; SOCKET_/PROBE_ empties do
not become FBX sockets -- their offsets come from exports/aircraft/S21_L0.json (origins_m), which
the aircraft data asset carries. The gate: every required part imported, span 1050 uu +-1%.
"""
import json
import os

import unreal

G = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FBX = os.path.join(G, "exports", "aircraft", "S21_L0.fbx")
REPORT = os.path.join(G, "exports", "aircraft", "S21_L0.json")
DEST = "/Game/SeaplaneVR/Aircraft/S21"
OUT = os.path.join(G, "gates", "aircraft_import.json")

rep = json.load(open(REPORT))

task = unreal.AssetImportTask()
task.filename = FBX
task.destination_path = DEST
task.replace_existing = True
task.automated = True
task.save = True
ui = unreal.FbxImportUI()
ui.import_mesh = True
ui.import_as_skeletal = False
ui.import_materials = True
ui.import_textures = False
ui.import_animations = False
smd = ui.static_mesh_import_data
smd.combine_meshes = False
smd.generate_lightmap_u_vs = False
smd.auto_generate_collision = False          # UCX_ boxes are the collision; no auto-hulls
smd.import_uniform_scale = 1.0               # Blender exported with apply_unit_scale: metres -> cm
smd.convert_scene = True
smd.force_front_x_axis = False
task.options = ui
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

imported = [str(p) for p in (task.imported_object_paths or [])]
meshes = {}
for path in imported:
    asset = unreal.EditorAssetLibrary.load_asset(path)
    if isinstance(asset, unreal.StaticMesh):
        b = asset.get_bounding_box()
        meshes[asset.get_name()] = {
            "path": path,
            "extent_cm": [round(b.max.x - b.min.x, 1), round(b.max.y - b.min.y, 1), round(b.max.z - b.min.z, 1)],
            "num_lods": asset.get_num_lods(),
            "simple_collision": asset.get_num_sections(0) >= 0 and unreal.EditorStaticMeshLibrary.get_simple_collision_count(asset) if hasattr(unreal, "EditorStaticMeshLibrary") else None,
        }

required = [n for n in rep["required"] if not (n.startswith("SOCKET_") or n.startswith("PROBE_") or n.startswith("UCX_"))]
missing = [n for n in required if n not in meshes]
wing = meshes.get("Wing", {}).get("extent_cm", [0, 0, 0])
span_cm = max(wing) if wing else 0.0
span_ok = abs(span_cm - rep["span_m"] * 100.0) <= rep["span_m"] * 100.0 * 0.01

gate = {
    "fbx": FBX,
    "imported": len(imported),
    "static_meshes": len(meshes),
    "missing_required": missing,
    "wing_span_cm": span_cm,
    "span_expected_cm": rep["span_m"] * 100.0,
    "gate_span_1pct": span_ok,
    "gate_all_required": len(missing) == 0,
    "origins_m": rep.get("origins_m", {}),
    "meshes": meshes,
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as fh:
    json.dump(gate, fh, indent=1)
print("S21_IMPORT meshes=%d missing=%s span_cm=%.1f span_ok=%s -> %s"
      % (len(meshes), missing, span_cm, span_ok, OUT))
