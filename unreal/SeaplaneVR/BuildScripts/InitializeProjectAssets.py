"""One-time UE 5.8 editor bootstrap for maps after VR Template content exists.

Run through InitializeProjectAssets.ps1. The source VR Template map is duplicated
once and never edited; all other maps are blank project-owned shells.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import unreal


TEMPLATE_MAP_CANDIDATES = (
    # UE 5.8.2 and newer installed VR Template layout.
    "/Game/XRFramework/Levels/L_XRTemplate",
    # Compatibility with early UE 5.8 installations and migrated projects.
    "/Game/VRTemplate/Maps/VRTemplateMap",
)
BASELINE_MAP = "/Game/SeaplaneVR/Maps/L_VRTemplateBaseline"
BLANK_MAPS = (
    "/Game/SeaplaneVR/Maps/L_Boot",
    "/Game/SeaplaneVR/Maps/L_VRDiagnostics",
    "/Game/SeaplaneVR/Maps/L_IslandTraversal",
    "/Game/SeaplaneVR/Maps/L_FlightTest",
    "/Game/SeaplaneVR/Maps/L_WaterTest",
    "/Game/SeaplaneVR/Maps/L_IntegratedTest",
    "/Game/SeaplaneVR/Maps/L_Island",
)


def fail(message: str) -> None:
    unreal.log_error(message)
    raise RuntimeError(message)


assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
template_map = next(
    (path for path in TEMPLATE_MAP_CANDIDATES if assets.does_asset_exist(path)),
    None,
)
if template_map is None:
    fail(
        "The untouched UE 5.8 VR Template content is missing. Create a temporary "
        "Blueprint VR Template project with the selected engine and migrate all of "
        "its template-owned Content folders into this project before running this script."
    )

created: list[str] = []
if not assets.does_asset_exist(BASELINE_MAP):
    duplicated_baseline = assets.duplicate_asset(template_map, BASELINE_MAP)
    if duplicated_baseline is None:
        fail(f"Could not duplicate {template_map} to {BASELINE_MAP}")
    if not assets.save_asset(BASELINE_MAP, False):
        fail(f"Could not save immutable baseline package {BASELINE_MAP}")
    created.append(BASELINE_MAP)

for map_path in BLANK_MAPS:
    if assets.does_asset_exist(map_path):
        continue
    world = unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
    if world is None:
        fail(f"Could not create blank world for {map_path}")
    world_settings = world.get_world_settings()
    world_settings.set_editor_property("world_to_meters", 100.0)
    if not unreal.EditorLoadingAndSavingUtils.save_map(world, map_path):
        fail(f"Could not save {map_path}")
    created.append(map_path)

missing = [
    path for path in (BASELINE_MAP, *BLANK_MAPS)
    if not assets.does_asset_exist(path)
]
if missing:
    fail("Required maps still missing: " + ", ".join(missing))

content_dir = Path(unreal.Paths.convert_relative_path_to_full(
    unreal.Paths.project_content_dir()))
template_file = content_dir / (template_map.removeprefix("/Game/") + ".umap")
baseline_file = content_dir / "SeaplaneVR" / "Maps" / "L_VRTemplateBaseline.umap"
if not template_file.is_file() or not baseline_file.is_file():
    fail("Template or immutable baseline package is missing on disk after bootstrap")
template_hash = hashlib.sha256(template_file.read_bytes()).hexdigest()
baseline_hash = hashlib.sha256(baseline_file.read_bytes()).hexdigest()
report_dir = Path(unreal.Paths.convert_relative_path_to_full(
    unreal.Paths.project_saved_dir())) / "Bootstrap"
report_dir.mkdir(parents=True, exist_ok=True)
report_file = report_dir / "project_assets.json"
if report_file.is_file():
    previous = json.loads(report_file.read_text(encoding="utf-8"))
    if previous.get("template_sha256") != template_hash:
        fail("Migrated VR Template source changed after the first bootstrap")
    if previous.get("baseline_sha256") != baseline_hash:
        fail("Immutable L_VRTemplateBaseline changed after the first bootstrap")

report_file.write_text(json.dumps({
    "template_source": template_map,
    "template_sha256": template_hash,
    "baseline_map": BASELINE_MAP,
    "baseline_sha256": baseline_hash,
    "world_to_meters": 100.0,
    "created": created,
    "required_maps": [BASELINE_MAP, *BLANK_MAPS],
}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
unreal.log(
    "PROJECT_ASSETS_INITIALIZED "
    f"template_sha256={template_hash} baseline_sha256={baseline_hash}"
)
