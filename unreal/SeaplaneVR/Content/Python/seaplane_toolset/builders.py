"""Fixed reviewed entry points; no caller-supplied code, script paths or environment.

Builder success is evidence for that operation, not visual/gameplay acceptance.
Cleanup and build require separate editor lifetimes. This module never exits the editor,
changes tool sandbox settings, or saves anything beyond the named builder's own behavior.
"""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import runpy
from datetime import datetime, timezone

import unreal
import toolset_registry
from . import _STATE

PROJECT = Path(__file__).resolve().parents[3]
ROOT = PROJECT.parents[1]
RUNS = ROOT / "gates" / "mcp"
SCRIPT_ROOT = ROOT / "scripts" / "game"
MAP = "/Game/SeaplaneVR/Maps/L_Island"
FOLIAGE_ROLLOUT = ("preflight_foliage_rollout", "import_foliage_rollout", "audit_foliage_rollout", "recover_foliage_rollout")
FOLIAGE_PLACEMENT = ("preflight_foliage_placement", "apply_foliage_placement", "audit_foliage_placement")


def _require(condition, message):
    if not condition:
        raise RuntimeError(message)


def _identifier(value):
    _require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", value),
             "Expected a 1-80 character ASCII identifier (letters, digits, underscore, hyphen)")
    return value


def _inside(path, root, exists=True):
    path = path.resolve(strict=exists)
    _require(path.is_relative_to(root.resolve()) and path != root.resolve(), "Path escaped its fixed root")
    return path


def _hash(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _hashes(paths):
    return {str(path.relative_to(ROOT)): _hash(path) for path in sorted(set(paths))}


def _write(path, payload):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(path)


def _snapshot():
    _require(unreal.is_editor(), "An interactive editor is required")
    actual = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).resolve()
    _require(actual == PROJECT, "Loaded project does not match this toolset")
    editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    _require(editor is not None and editor.get_game_world() is None, "Stop PIE/game before calling this tool")
    world = editor.get_editor_world()
    _require(world is not None, "No editor world is loaded")
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    dirty = (list(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages())
             + list(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
    return {"project": str(PROJECT), "world": world.get_path_name(),
            "map": world.get_outermost().get_path_name(),
            "actor_count": len(actors.get_all_level_actors()),
            "selected_actors": sorted(actor.get_path_name() for actor in actors.get_selected_level_actors()),
            "dirty_packages": sorted({package.get_path_name() for package in dirty})}


def _instrument_assets(mode, run_id, scene=False):
    _identifier(run_id)
    _require(not _STATE['busy'], 'Another builder is active')
    _snapshot()
    path = SCRIPT_ROOT / 'instruments' / ('unreal_scene.py' if scene else 'unreal_assets.py')
    _STATE['busy'] = True
    try:
        spec = importlib.util.spec_from_file_location('_fixed_instrument_assets', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.main(mode, run_id)
    finally:
        _STATE['busy'] = False


def _inputs(operation, bundle_id):
    source = [Path(__file__).resolve(), Path(__file__).with_name("__init__.py").resolve(),
              PROJECT / "Content" / "Python" / "init_unreal.py"]
    inputs, environment, bundle = [], {}, None
    if operation == "inspect_editor":
        return None, source, inputs, environment, bundle
    if operation in FOLIAGE_ROLLOUT + FOLIAGE_PLACEMENT:
        placement = operation in FOLIAGE_PLACEMENT
        script = SCRIPT_ROOT / ("place_foliage_rollout.py" if placement else "import_foliage_rollout.py")
        profile_path = SCRIPT_ROOT / "foliage_rollout_profile.py"
        spec = importlib.util.spec_from_file_location("fixed_foliage_rollout_profile", profile_path)
        contract = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(contract)
        profile = contract.profile(ROOT)
        source.extend(SCRIPT_ROOT / (name + ".py") for name in (
            "foliage_rollout_profile", "import_foliage_rollout", "verify_foliage_rollout", "foliage_rollout_selftest",
            "foliage_rollout_recovery", "make_foliage_triangle_bounds",
            "foliage_pilot_profile", "import_foliage_pilot", "verify_foliage_pilot", "verify_navigation_import",
            "import_s21", "assign_production_cockpit", "cockpit_production_plan", "make_navigation_scene",
            "navigation_scene_contract", "audit_navigation_scene"))
        source.extend(ROOT / path for path in contract.native_source_bindings(ROOT))
        inputs = [ROOT / path for path in {**profile["input_hashes"], **profile["protected_hashes"], **profile["pilot_hashes"]}]
        if placement:
            inputs.append(SCRIPT_ROOT / "game_tunables.json")
        prefix = "SEAPLANE_FOLIAGE_PLACEMENT" if placement else "SEAPLANE_FOLIAGE_ROLLOUT"
        environment[prefix + "_MODE"] = ("RECOVER" if operation == "recover_foliage_rollout" else "PREFLIGHT" if operation.startswith("preflight_") else
                                         "AUDIT" if operation.startswith("audit_") else "APPLY" if placement else "IMPORT")
    elif operation in ("preflight_foliage_pilot", "import_foliage_pilot", "audit_foliage_pilot"):
        script = SCRIPT_ROOT / "import_foliage_pilot.py"
        profile_path = SCRIPT_ROOT / "foliage_pilot_profile.py"
        spec = importlib.util.spec_from_file_location("fixed_foliage_pilot_profile", profile_path)
        contract = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(contract)
        profile = contract.profile(ROOT)
        native_sources = contract.native_source_bindings(ROOT)
        source.extend([profile_path, SCRIPT_ROOT / "verify_foliage_pilot.py", SCRIPT_ROOT / "foliage_pilot_selftest.py",
                       SCRIPT_ROOT / "import_s21.py", PROJECT / "Source/SeaplaneVRTests/SeaplaneVRTests.Build.cs"])
        source.extend(ROOT / path for path in native_sources)
        inputs = [ROOT / path for path in {**profile["input_hashes"], **profile["protected_hashes"]}]
        inputs.append(ROOT / contract.NATIVE)
        environment = {"SEAPLANE_FOLIAGE_PILOT_MODE": {"preflight_foliage_pilot": "PREFLIGHT",
                       "import_foliage_pilot": "IMPORT", "audit_foliage_pilot": "AUDIT"}[operation]}
    elif operation == "import_navigation_runtime":
        script = SCRIPT_ROOT / "import_navigation_runtime.py"
        native = PROJECT / "Source" / "SeaplaneVRTests"
        source.extend([SCRIPT_ROOT / "navigation_import_profile.py", SCRIPT_ROOT / "import_s21.py",
                       native / "Private/Audit/SeaplaneNavigationAuditLibrary.cpp",
                       native / "Public/Audit/SeaplaneNavigationAuditLibrary.h",
                       native / "SeaplaneVRTests.Build.cs"])
        profile = SCRIPT_ROOT / "navigation_profiles/island_nav_runtime_v1.json"
        _require(_hash(profile) == "80609458f2186afdeadc361b0d5e57240cb8a3424464083d422b9ea7104bf42d",
                 "Navigation import profile changed")
        data = json.loads(profile.read_text(encoding="utf-8"))
        folder = ROOT / "artifacts/navigation/island-nav-900x30-runtime-v1"
        inputs = [profile]
        recovery = SCRIPT_ROOT / "navigation_profiles/nav_first_2_recovery.json"
        _require(_hash(recovery) == "41217b552e01a9838bc2f339aaac9cbda9d5eb2401bebbdfb8737ec6d752c80d",
                 "Reviewed navigation recovery plan changed")
        inputs.append(recovery)
        for name, expected in json.loads(recovery.read_text(encoding="utf-8"))["archive_sha256"].items():
            path = _inside(ROOT / name, ROOT)
            _require(_hash(path) == expected, "Archived failed navigation evidence changed")
            inputs.append(path)
        for name, expected in data["source_pins"].items():
            path = _inside(folder / name, folder)
            _require(_hash(path) == expected, "Frozen navigation input changed: " + name)
            inputs.append(path)
    elif operation in ("repair_journey_rotations", "audit_journey_rotations"):
        script = SCRIPT_ROOT / "repair_journey_rotations.py"
        _, fixture_source, fixture_inputs, _, _ = _inputs("audit_journey_client_fixture", "")
        source.extend(fixture_source)
        source.extend(SCRIPT_ROOT / name for name in ("journey_pose_math.py", "journey_spawn_clearance.py", "make_navigation_scene.py",
                      "navigation_scene_contract.py", "navigation_scene_profile.py", "audit_navigation_scene.py"))
        inputs = fixture_inputs
        environment = {"SEAPLANE_ROTATION_MODE": "REPAIR" if operation == "repair_journey_rotations" else "AUDIT"}
    elif operation == "probe_journey_spawn":
        script = SCRIPT_ROOT / "probe_journey_spawn.py"
        inputs = [ROOT / "gates/mcp/p1j-repaired-fixture-fresh-audit-1/builder.json"]
    elif operation in ("make_journey_client_fixture", "audit_journey_client_fixture", "repair_journey_fixture_render"):
        script = SCRIPT_ROOT / "make_journey_client_fixture.py"
        source.extend(SCRIPT_ROOT / name for name in ("journey_boarding_profile.py", "journey_fixture_identity.py", "make_journey_fixture_visual.py",
                      "make_journey_mooring_socket.py", "import_journey_traversal.py", "make_journey_aircraft_visual.py",
                      "import_s21.py", "import_s21_l1.py", "aircraft_import_profile.py", "aircraft_fbx_names.py"))
        profile = ROOT / "gates/journey-fixture-bindings-v2.json"
        inputs = [profile, SCRIPT_ROOT / "aircraft_profiles/s21_boarding_traversal_v1.json",
                  SCRIPT_ROOT / "aircraft_profiles/s21_l1_recovered.json"]
        environment = {"SEAPLANE_JOURNEY_FIXTURE_MODE": "REPAIR_RENDER" if operation == "repair_journey_fixture_render" else "AUDIT" if operation.startswith("audit_") else "APPLY",
                       "SEAPLANE_JOURNEY_FIXTURE_PROFILE": str(profile)}
    elif operation in ("import_journey_traversal", "audit_journey_traversal", "make_journey_fixture_visual", "audit_journey_fixture_visual"):
        visual = operation in ("make_journey_fixture_visual", "audit_journey_fixture_visual")
        script = SCRIPT_ROOT / ("make_journey_fixture_visual.py" if visual else "import_journey_traversal.py")
        source.extend([SCRIPT_ROOT / "journey_boarding_profile.py", SCRIPT_ROOT / "import_s21.py"])
        profile = SCRIPT_ROOT / "aircraft_profiles/s21_boarding_traversal_v1.json"
        runtime = ROOT / "artifacts/aircraft/s21-runtime-boarding-source-v1/runtime-profile.json"
        data = json.loads(runtime.read_text(encoding="utf-8"))
        rows = [data[k] for k in ("source_blend", "source_profile", "traversal_fbx")]
        rows += [data["clearance"]["report"], *data["evidence"].values()]
        inputs = [profile, runtime]
        for row in rows:
            path = _inside(runtime.parent / row["path"], runtime.parent)
            _require(_hash(path) == row["sha256"], "Frozen boarding source changed")
            inputs.append(path)
        if visual:
            source.extend([SCRIPT_ROOT / name for name in ("make_journey_aircraft_visual.py", "make_journey_mooring_socket.py",
                          "import_s21_l1.py", "aircraft_import_profile.py", "aircraft_fbx_names.py")])
            l1_profile = SCRIPT_ROOT / "aircraft_profiles/s21_l1_recovered.json"
            inputs.append(l1_profile)
            folder = ROOT / "artifacts/aircraft/S21-L1-recovered-12234a1-v1"
            for name, expected in json.loads(l1_profile.read_text(encoding="utf-8"))["source_pins"].items():
                path = _inside(folder / name, folder)
                _require(_hash(path) == expected, "Protected L1 input changed")
                inputs.append(path)
        mode_key = "SEAPLANE_JOURNEY_FIXTURE_VISUAL_MODE" if visual else "SEAPLANE_JOURNEY_TRAVERSAL_MODE"
        environment = {mode_key: "AUDIT" if operation.startswith("audit_") else "APPLY"}
    elif operation in ("author_aircraft_surfaces", "apply_aircraft_surfaces", "audit_aircraft_surfaces"):
        script = SCRIPT_ROOT / "author_production_aircraft_surfaces.py"
        source.extend(SCRIPT_ROOT / name for name in ("aircraft_surface_materials.py", "assign_production_cockpit.py",
                      "recover_production_cockpit.py", "cockpit_production_plan.py", "make_navigation_scene.py"))
        inputs = [ROOT / "gates/mcp/cockpit-instance-recovery-1/builder.json",
                  ROOT / "docs/vr/cockpit_production_plan.json", SCRIPT_ROOT / "aircraft_profiles/s21_l1_recovered.json"]
        environment = {"SEAPLANE_AIRCRAFT_SURFACES_MODE": {"author_aircraft_surfaces": "AUTHOR",
                       "apply_aircraft_surfaces": "APPLY", "audit_aircraft_surfaces": "AUDIT"}[operation]}
    elif operation == "recover_production_cockpit":
        script = SCRIPT_ROOT / "recover_production_cockpit.py"
        source.extend(SCRIPT_ROOT / name for name in ("assign_production_cockpit.py", "cockpit_production_plan.py",
                      "make_navigation_scene.py", "make_journey_client_fixture.py"))
        inputs = [ROOT / "docs/vr/cockpit_production_plan.json",
                  ROOT / "docs/audits/2026-09-05-cockpit-close-visual/assignment-crash-2/manifest.json"]
    elif operation in ("assign_production_cockpit", "audit_production_cockpit"):
        script = SCRIPT_ROOT / "assign_production_cockpit.py"
        source.extend(SCRIPT_ROOT / name for name in ("cockpit_production_plan.py", "import_cockpit_close.py",
                      "cockpit_close_profile.py", "make_navigation_scene.py", "make_journey_client_fixture.py"))
        inputs = [ROOT / "docs/vr/cockpit_production_plan.json"]
        environment = {"SEAPLANE_COCKPIT_INSTANCE_MODE": "APPLY" if operation == "assign_production_cockpit" else "AUDIT"}
    elif operation in ("preflight_cockpit_close", "import_cockpit_close", "audit_cockpit_close"):
        script = SCRIPT_ROOT / "import_cockpit_close.py"
        contract_path = SCRIPT_ROOT / "cockpit_close_profile.py"
        source.extend([contract_path, SCRIPT_ROOT / "import_s21.py"])
        spec = importlib.util.spec_from_file_location("fixed_cockpit_close_profile", contract_path)
        contract = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(contract)
        profile = contract.validate(ROOT)
        _require(contract.identity(profile) == "e606efa5e713dd51559f8fbbd97b3b842bc498e877e7509a4692001f1ae7e071",
                 "Reviewed cockpit source profile changed")
        inputs = [_inside(ROOT / name, ROOT) for name in profile["source_pins"]]
        environment = {"SEAPLANE_COCKPIT_CLOSE_MODE": {"preflight_cockpit_close": "PREFLIGHT",
                       "import_cockpit_close": "APPLY", "audit_cockpit_close": "AUDIT"}[operation]}
    elif operation in ("copy_navigation_world", "assemble_navigation_world", "audit_navigation_world"):
        script = SCRIPT_ROOT / "make_navigation_scene.py"
        _, fixture_source, fixture_inputs, _, _ = _inputs("audit_journey_client_fixture", "")
        source.extend(fixture_source)
        source.extend(SCRIPT_ROOT / name for name in ("navigation_scene_contract.py", "navigation_scene_profile.py",
                      "navigation_import_profile.py", "audit_navigation_scene.py", "foliage_material_slots.py", "build_island_level.py"))
        inputs = fixture_inputs + [ROOT / "gates/mcp/p1j-repaired-fixture-fresh-audit-1/builder.json",
                                  SCRIPT_ROOT / "navigation_profiles/island_nav_runtime_v1.json"]
        environment = {"SEAPLANE_NAV_WORLD_STAGE": {"copy_navigation_world": "COPY",
                       "assemble_navigation_world": "ASSEMBLE", "audit_navigation_world": "AUDIT"}[operation],
                       "SEAPLANE_NAV_WORLD_FIXTURE_RUN_ID": "p1j-repaired-fixture-fresh-audit-1"}
    elif operation in ("preflight_dock_wood", "import_dock_wood", "audit_dock_wood"):
        script = SCRIPT_ROOT / "import_dock_wood.py"
        contract_path = SCRIPT_ROOT / "dock_wood_profile.py"
        source.append(contract_path)
        spec = importlib.util.spec_from_file_location("fixed_dock_wood_profile", contract_path)
        contract = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(contract)
        profile = contract.validate(ROOT)
        _require(contract.identity(profile) == "607016bca7ae827aff6b42cf315234bcea4aaca6c35880969dad9543d568bcd5",
                 "Reviewed dock wood source profile changed")
        inputs = [_inside(ROOT / name, ROOT) for name in profile["source_pins"]]
        environment = {"SEAPLANE_DOCK_WOOD_MODE": {"preflight_dock_wood": "PREFLIGHT",
                       "import_dock_wood": "APPLY", "audit_dock_wood": "AUDIT"}[operation]}
    elif operation == "audit_navigation_scene":
        script = SCRIPT_ROOT / "audit_navigation_scene.py"
        source.extend(SCRIPT_ROOT / name for name in ("foliage_material_slots.py", "build_island_level.py"))
        inputs = [SCRIPT_ROOT / "game_tunables.json", SCRIPT_ROOT / "foliage_source_slots.json",
                  SCRIPT_ROOT / "navigation_profiles/island_nav_runtime_v1.json",
                  ROOT / "docs/audits/2026-09-05-navigation-import/complete/manifest.json",
                  ROOT / "docs/audits/2026-09-05-navigation-import/complete/gates/navigation-full-correspondence.json"]
    elif operation == "water_grazing_experiment":
        script = SCRIPT_ROOT / "water_grazing_experiment.py"
        source.extend(SCRIPT_ROOT / name for name in ("water_grazing_experiment_selftest.py", "probe_production_water.py",
                      "audit_water_scope.py", "assign_production_cockpit.py", "make_navigation_scene.py"))
        inputs = [ROOT / "gates/mcp/production-water-native-probe-1/builder.json",
                  SCRIPT_ROOT / "game_tunables.json", PROJECT / "Config/DefaultEngine.ini"]
    elif operation == "probe_production_water":
        script = SCRIPT_ROOT / "probe_production_water.py"
        source.extend(SCRIPT_ROOT / name for name in ("probe_production_water_selftest.py", "audit_water_scope.py"))
        inputs = [SCRIPT_ROOT / "game_tunables.json", PROJECT / "Config/DefaultEngine.ini"]
    elif operation == "audit_water_scope":
        script = SCRIPT_ROOT / "audit_water_scope.py"
        config = SCRIPT_ROOT / "game_tunables.json"
        diagnostics = json.loads(config.read_text(encoding="utf-8"))["diagnostics"]["null_modes"]
        source.append(PROJECT / "Source/SeaplaneVR/Private/Diagnostics/SeaplaneNullModeSubsystem.cpp")
        inputs = [config, PROJECT / "Content/SeaplaneVR/Maps/L_Island.umap",
                  _inside(ROOT / diagnostics["scope_audit"], ROOT)]
    elif operation == "import_s21_l0":
        script = SCRIPT_ROOT / "import_s21.py"
        source.append(ROOT / "scripts" / "aircraft" / "build_s21.py")
        inputs = [ROOT / "exports" / "aircraft" / name for name in ("S21_L0.fbx", "S21_L0.json")]
        inputs.append(ROOT / "scripts" / "aircraft" / "s21_params.json")
    elif operation in ("make_journey_input", "audit_journey_input"):
        script = SCRIPT_ROOT / "make_journey_input.py"
        source.append(SCRIPT_ROOT / "journey_input_profile.py")
        environment = {"SEAPLANE_JOURNEY_INPUT_MODE": "APPLY" if operation == "make_journey_input" else "AUDIT"}
    elif operation in ("import_s21_l1", "make_journey_aircraft_visual", "make_journey_mooring_socket", "audit_journey_mooring_socket"):
        script = SCRIPT_ROOT / (("make_journey_mooring_socket" if operation == "audit_journey_mooring_socket" else operation) + ".py")
        source.extend([SCRIPT_ROOT / "import_s21.py", SCRIPT_ROOT / "aircraft_import_profile.py", SCRIPT_ROOT / "aircraft_fbx_names.py"])
        if operation != "import_s21_l1":
            source.append(SCRIPT_ROOT / "import_s21_l1.py")
        if operation in ("make_journey_mooring_socket", "audit_journey_mooring_socket"):
            environment = {"SEAPLANE_JOURNEY_MOORING_MODE": "AUDIT" if operation.startswith("audit_") else "APPLY"}
        profile = SCRIPT_ROOT / "aircraft_profiles" / "s21_l1_recovered.json"
        data = json.loads(profile.read_text(encoding="utf-8"))
        _require(data.get("profile_id") == "S21-L1-recovered-12234a1-v1", "Unexpected L1 profile")
        folder = ROOT / "artifacts" / "aircraft" / "S21-L1-recovered-12234a1-v1"
        inputs = [profile]
        inputs.append(ROOT / "docs/audits/2026-09-05-l1-import/first-import-builder.json")
        for name, expected in data["source_pins"].items():
            path = _inside(folder / name, folder)
            _require(_hash(path) == expected, "Protected L1 input changed: " + name)
            inputs.append(path)
    elif operation == "restore_lighting":
        script = SCRIPT_ROOT / "apply_lighting.py"
        source.append(ROOT / "scripts" / "unity_bridge" / "sun_math.py")
        inputs = [SCRIPT_ROOT / "game_tunables.json"]
        environment = {"SEAPLANE_LIGHTING_TUNABLES": str(inputs[0]),
                       "SEAPLANE_LIGHTING_BEARING_OVERRIDE": ""}
    else:
        script = SCRIPT_ROOT / "build_island_level.py"
        bundle = _inside(ROOT / "artifacts" / "island" / _identifier(bundle_id), ROOT / "artifacts" / "island")
        manifest = bundle / "manifest.json"
        inputs = [manifest, bundle / "SHA256SUMS"]
        data = json.loads(manifest.read_text(encoding="utf-8"))
        _require(data.get("build_id") == bundle_id, "Bundle ID does not match its manifest")
        for relative, expected in data["artifact_hashes"].items():
            artifact = _inside(bundle / relative, bundle)
            _require(_hash(artifact) == expected, "Bundle artifact hash mismatch: " + relative)
            inputs.append(artifact)
        resolver = SCRIPT_ROOT / "import_result_resolution.py"
        if resolver.exists():
            source.append(resolver)
        foliage_slots = SCRIPT_ROOT / "foliage_material_slots.py"
        if foliage_slots.exists():
            source.append(foliage_slots)
            inputs.append(SCRIPT_ROOT / "foliage_source_slots.json")
        environment = {"SEAPLANE_WORLD_PHASE": operation.removesuffix("_island"),
                       "SEAPLANE_ISLAND_BUNDLE": str(bundle)}
    source.append(script)
    return script, [_inside(path, ROOT) for path in source], [_inside(path, ROOT) for path in inputs], environment, bundle


def _cleanup_receipt(run_id, expected_hash, source_hashes, input_hashes, bundle_id):
    _require(re.fullmatch(r"[a-fA-F0-9]{64}", expected_hash), "Expected cleanup receipt SHA256")
    path = _inside(RUNS / _identifier(run_id) / "receipt.json", RUNS)
    _require(_hash(path) == expected_hash.lower(), "Cleanup receipt hash mismatch")
    receipt = json.loads(path.read_text(encoding="utf-8"))
    _require(receipt.get("status") == "PASS" and receipt.get("operation") == "cleanup_island"
             and receipt.get("run_id") == run_id, "A successful matching cleanup receipt is required")
    _require(receipt.get("pid") != os.getpid() and receipt.get("session_id") != _STATE["session_id"],
             "Build requires a fresh editor process after cleanup")
    _require(receipt.get("source_hashes") == source_hashes and receipt.get("input_hashes") == input_hashes
             and receipt.get("bundle_id") == bundle_id, "Builder/bundle changed since cleanup")
    raw = _inside(path.parent / "builder.json", path.parent)
    _require(_hash(raw) == receipt.get("builder_result_sha256"), "Cleanup builder evidence changed")
    return {"run_id": run_id, "receipt_sha256": expected_hash.lower()}


def _dock_wood_result(result, mode, input_hashes):
    """Validate this operation's fresh receipt and saved bytes, never material assignment."""
    destination = "/Game/SeaplaneVR/Materials/DockWood_V1"
    names = {"T_DockWood_BaseColor", "T_DockWood_Normal", "T_DockWood_ARM",
             "M_DockWood_V1", "MI_DockWood_Gangway"}
    allowed = {"PREFLIGHT": ["PREFLIGHT_ONLY"],
               "APPLY": ["ASSETS_SAVED_GRAPH_VERIFIED", "AUDIT_NOOP_GRAPH_VERIFIED"],
               "AUDIT": ["AUDIT_NOOP_GRAPH_VERIFIED"]}[mode]
    profile = result.get("authored_profile", {})
    profile_sha = hashlib.sha256(json.dumps(profile, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    _require(result.get("ok") is True and result.get("result") in allowed
             and result.get("mode") == mode and result.get("editor_pid") == os.getpid()
             and result.get("schema") == "dock-wood-local-projection-v1"
             and result.get("authored_sha256") == profile_sha
             == "607016bca7ae827aff6b42cf315234bcea4aaca6c35880969dad9543d568bcd5"
             and profile.get("destination") == destination, "Dock wood result identity/status mismatch")
    _require(result.get("acceptance_eligible") is False and result.get("scene_assignment_performed") is False
             and result.get("source_inputs_unchanged") is True and result.get("dirty_after") == []
             and result.get("protected_before") and result.get("protected_after") == result["protected_before"],
             "Dock wood changed protected content, assigned materials or left incomplete evidence")
    normalized_inputs = {name.replace("\\", "/"): digest for name, digest in input_hashes.items()}
    _require(profile.get("source_pins") == normalized_inputs
             and all(result.get("source_hashes", {}).get(name) == digest for name, digest in normalized_inputs.items()),
             "Dock wood source bindings differ from this operation")
    # Independently rehash every script/native dependency recorded by the fixed recipe.
    # DLLs may resolve through the project's established Binaries storage junction.
    for name, digest in result.get("source_hashes", {}).items():
        path = ROOT / name
        _require(not Path(name).is_absolute() and ".." not in Path(name).parts
                 and path.is_file() and _hash(path) == digest, "Dock wood dependency changed: " + name)
    _require("unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll" in result.get("source_hashes", {}),
             "Dock wood native runtime binding is missing")
    final, registry, previous = result.get("final_files", {}), result.get("final_registry", []), result.get("pre_files")
    directory = PROJECT / "Content/SeaplaneVR/Materials/DockWood_V1"
    actual = {p.relative_to(directory).as_posix(): _hash(p) for p in directory.rglob("*") if p.is_file()}
    _require(final == actual and len(registry) == len(set(registry)), "Dock wood saved-byte readback differs")
    expected_files, expected_registry = {n + ".uasset" for n in names}, {destination + "/" + n for n in names}
    if mode == "PREFLIGHT":
        _require(result.get("mutation_started") is False and final == previous
                 and ((not final and not registry) or (set(final) == expected_files and set(registry) == expected_registry)),
                 "Dock wood preflight mutated assets or has an unexpected destination")
    else:
        _require(set(final) == expected_files and set(registry) == expected_registry,
                 "Dock wood requires exactly the three textures, master and gangway instance")
        created = result["result"] == "ASSETS_SAVED_GRAPH_VERIFIED"
        _require((created and mode == "APPLY" and previous == {} and result.get("mutation_started") is True)
                 or (not created and result.get("mutation_started") is False and previous == final),
                 "Dock wood save/no-op behavior does not match the requested mode")
        _require(set(result.get("textures", {})) == {"BaseColor", "Normal", "ARM"}
                 and all(row.get("size") == [4096, 4096] for row in result["textures"].values())
                 and result.get("material", {}).get("tangent_space_normal") is False
                 and result.get("material", {}).get("absolute_world_projection") is False
                 and result.get("gangway_instance", {}).get("parent") == destination + "/M_DockWood_V1.M_DockWood_V1"
                 and result.get("gangway_instance", {}).get("DeckGrainAlongX") == 0.0,
                 "Dock wood native texture/space/instance readback is missing or differs")


def _run(operation, run_id, bundle_id="", cleanup_run_id="", cleanup_receipt_sha256="", navigation_assets_json="", navigation_previous_run_id="",
         rotation_target="", rotation_previous_run_id="", rotation_fixture_run_id="",
         cockpit_previous_run_id="", cockpit_previous_sha256="", foliage_previous_run_id="",
         foliage_mesh_audit_run_id="", foliage_scene_audit_run_id="", foliage_scene_audit_sha256="", water_grazing_mode=""):
    _identifier(run_id)
    _require(not _STATE["busy"], "A Seaplane tool call is already running")
    _require(operation != "build_island" or not _STATE["cleanup_started"],
             "Restart the editor after cleanup before building")
    before = _snapshot()
    _require(operation == "inspect_editor" or not before["dirty_packages"],
             "Save or explicitly resolve dirty packages before running a builder")
    script, source, inputs, environment, bundle = _inputs(operation, bundle_id)
    names = None
    if operation == "water_grazing_experiment":
        _require(water_grazing_mode in ("AUTHOR", "APPLY", "AUDIT", "ROLLBACK"), "Fixed water experiment mode required")
        has_previous = water_grazing_mode != "AUTHOR"
        _require(bool(cockpit_previous_run_id) == has_previous and bool(cockpit_previous_sha256) == has_previous,
                 "Water scene/audit stages require exact successful predecessor")
        if has_previous:
            _identifier(cockpit_previous_run_id)
            _require(re.fullmatch(r"[0-9a-f]{64}", cockpit_previous_sha256) is not None, "Exact predecessor SHA256 required")
        environment.update(SEAPLANE_WATER_GRAZING_MODE=water_grazing_mode, SEAPLANE_WATER_GRAZING_RUN_ID=run_id,
                           SEAPLANE_WATER_GRAZING_PREVIOUS_RUN_ID=cockpit_previous_run_id,
                           SEAPLANE_WATER_GRAZING_PREVIOUS_SHA256=cockpit_previous_sha256)
    if operation in FOLIAGE_ROLLOUT + FOLIAGE_PLACEMENT:
        _require(len(run_id) <= 40 and bool(foliage_previous_run_id) == (not operation.startswith("preflight_")),
                 "Foliage rollout ID length/prior stage mismatch")
        if foliage_previous_run_id:
            _identifier(foliage_previous_run_id)
            _require(len(foliage_previous_run_id) <= 40, "Foliage predecessor ID too long")
        prefix = "SEAPLANE_FOLIAGE_PLACEMENT" if operation in FOLIAGE_PLACEMENT else "SEAPLANE_FOLIAGE_ROLLOUT"
        environment.update({prefix + "_RUN_ID": run_id, prefix + "_PREVIOUS_RUN_ID": foliage_previous_run_id})
        if operation in FOLIAGE_PLACEMENT:
            for value in (foliage_mesh_audit_run_id, foliage_scene_audit_run_id):
                _identifier(value)
                _require(len(value) <= 40, "Foliage checkpoint ID too long")
            _require(re.fullmatch(r"[0-9a-f]{64}", foliage_scene_audit_sha256) is not None, "Exact fresh surface SHA256 required")
            environment.update(SEAPLANE_FOLIAGE_PLACEMENT_MESH_AUDIT_RUN_ID=foliage_mesh_audit_run_id,
                               SEAPLANE_FOLIAGE_PLACEMENT_SCENE_AUDIT_RUN_ID=foliage_scene_audit_run_id,
                               SEAPLANE_FOLIAGE_PLACEMENT_SCENE_AUDIT_SHA256=foliage_scene_audit_sha256)
    if operation in ("author_aircraft_surfaces", "apply_aircraft_surfaces", "audit_aircraft_surfaces"):
        has_previous = operation != "author_aircraft_surfaces"
        _require(bool(cockpit_previous_run_id) == has_previous and bool(cockpit_previous_sha256) == has_previous,
                 "Surface APPLY/AUDIT require exact successful predecessor")
        if has_previous:
            _identifier(cockpit_previous_run_id)
            _require(re.fullmatch(r"[0-9a-f]{64}", cockpit_previous_sha256) is not None, "Exact predecessor SHA256 required")
        environment.update(SEAPLANE_AIRCRAFT_SURFACES_RUN_ID=run_id,
                           SEAPLANE_AIRCRAFT_SURFACES_PREVIOUS_RUN_ID=cockpit_previous_run_id,
                           SEAPLANE_AIRCRAFT_SURFACES_PREVIOUS_SHA256=cockpit_previous_sha256)
    if operation in ("preflight_foliage_pilot", "import_foliage_pilot", "audit_foliage_pilot"):
        _require(len(run_id) <= 40 and bool(foliage_previous_run_id) == (operation != "preflight_foliage_pilot"),
                 "Foliage pilot ID length/prior stage mismatch")
        if foliage_previous_run_id:
            _identifier(foliage_previous_run_id)
            _require(len(foliage_previous_run_id) <= 40, "Foliage predecessor ID too long")
        environment.update(SEAPLANE_FOLIAGE_PILOT_RUN_ID=run_id,
                           SEAPLANE_FOLIAGE_PILOT_PREVIOUS_RUN_ID=foliage_previous_run_id)
    if operation == "recover_production_cockpit":
        environment["SEAPLANE_COCKPIT_RECOVERY_RUN_ID"] = run_id
    if operation in ("assign_production_cockpit", "audit_production_cockpit"):
        auditing = operation == "audit_production_cockpit"
        _require(bool(cockpit_previous_run_id) == auditing and bool(cockpit_previous_sha256) == auditing,
                 "Only cockpit AUDIT requires an exact APPLY predecessor")
        if auditing:
            _identifier(cockpit_previous_run_id)
            _require(re.fullmatch(r"[0-9a-f]{64}", cockpit_previous_sha256) is not None, "Exact predecessor SHA256 required")
        environment.update(SEAPLANE_COCKPIT_INSTANCE_RUN_ID=run_id,
                           SEAPLANE_COCKPIT_INSTANCE_PREVIOUS_RUN_ID=cockpit_previous_run_id,
                           SEAPLANE_COCKPIT_INSTANCE_PREVIOUS_SHA256=cockpit_previous_sha256)
    if operation == "audit_water_scope":
        environment["SEAPLANE_WATER_SCOPE_RUN_ID"] = run_id
    if operation == "probe_production_water":
        environment["SEAPLANE_WATER_VISUAL_RUN_ID"] = run_id
    if operation == "audit_navigation_scene":
        environment["SEAPLANE_NAV_SCENE_RUN_ID"] = run_id
    if operation == "probe_journey_spawn":
        environment["SEAPLANE_JOURNEY_SPAWN_PROBE_RUN_ID"] = run_id
    if operation in ("repair_journey_rotations", "audit_journey_rotations"):
        _require(rotation_target in ("FIXTURE", "PRODUCTION"), "Explicit fixed rotation target required")
        _require(bool(rotation_previous_run_id) if operation == "audit_journey_rotations" else not rotation_previous_run_id,
                 "Fresh AUDIT requires predecessor; REPAIR uses only the fixed archived failed maps")
        _require(bool(rotation_fixture_run_id) if rotation_target == "PRODUCTION" else not rotation_fixture_run_id,
                 "Production rotation repair/audit requires corrected fixture evidence")
        environment.update(SEAPLANE_ROTATION_TARGET=rotation_target, SEAPLANE_ROTATION_RUN_ID=run_id,
                           SEAPLANE_ROTATION_PREVIOUS_RUN_ID=_identifier(rotation_previous_run_id) if rotation_previous_run_id else "",
                           SEAPLANE_ROTATION_FIXTURE_RUN_ID=_identifier(rotation_fixture_run_id) if rotation_fixture_run_id else "")
    if operation in ("copy_navigation_world", "assemble_navigation_world", "audit_navigation_world"):
        _require(not navigation_previous_run_id if operation == "copy_navigation_world" else bool(navigation_previous_run_id),
                 "COPY has no predecessor; ASSEMBLE/AUDIT require one")
        environment.update(SEAPLANE_NAV_WORLD_RUN_ID=run_id,
                           SEAPLANE_NAV_WORLD_PREVIOUS_RUN_ID=_identifier(navigation_previous_run_id) if navigation_previous_run_id else "")
    if operation == "import_navigation_runtime":
        names = json.loads(navigation_assets_json)
        profile = json.loads((SCRIPT_ROOT / "navigation_profiles/island_nav_runtime_v1.json").read_text(encoding="utf-8"))
        _require(isinstance(names, list) and 1 <= len(names) <= 8
                 and all(isinstance(name, str) and name in profile["assets"] for name in names)
                 and len(set(names)) == len(names), "Expected 1-8 unique canonical navigation asset names")
        environment.update(SEAPLANE_NAV_IMPORT_ASSETS_JSON=json.dumps(names), SEAPLANE_NAV_IMPORT_RUN_ID=run_id)
    source_hashes, input_hashes = _hashes(source), _hashes(inputs)
    # Binaries is an established storage junction outside the checkout. Bind this
    # exact project's DLL separately without relaxing source/bundle containment.
    native_path = PROJECT / "Binaries/Win64/UnrealEditor-SeaplaneVRTests.dll" if names is not None or operation in FOLIAGE_ROLLOUT + FOLIAGE_PLACEMENT + ("preflight_foliage_pilot", "import_foliage_pilot", "audit_foliage_pilot") else None
    native_binding = ({"logical_path": str(native_path), "resolved_path": str(native_path.resolve(strict=True)),
                       "sha256": _hash(native_path)} if native_path else None)
    cleanup = (_cleanup_receipt(cleanup_run_id, cleanup_receipt_sha256, source_hashes, input_hashes, bundle_id)
               if operation == "build_island" else None)
    directory = _inside(RUNS / run_id, ROOT, exists=False)
    directory.mkdir(parents=True, exist_ok=False)
    receipt_path, raw = directory / "receipt.json", directory / "builder.json"
    if operation in FOLIAGE_ROLLOUT + FOLIAGE_PLACEMENT:
        raw = ROOT / "gates" / ("foliage-placement" if operation in FOLIAGE_PLACEMENT else "foliage-rollout") / run_id / "receipt.json"
        _require(not raw.parent.exists(), "Preserve existing foliage rollout evidence")
    if operation in ("preflight_foliage_pilot", "import_foliage_pilot", "audit_foliage_pilot"):
        raw = ROOT / "gates/foliage-pilot" / run_id / "receipt.json"
        _require(not raw.parent.exists(), "Preserve existing foliage pilot evidence")
    receipt = {"schema_version": 1, "operation": operation, "run_id": run_id,
               "pid": os.getpid(), "session_id": _STATE["session_id"], "status": "RUNNING",
               "started_utc": datetime.now(timezone.utc).isoformat(), "acceptance_eligible": False,
               "bundle_id": bundle_id, "bundle_path": str(bundle) if bundle else None,
               "source_hashes": source_hashes, "input_hashes": input_hashes, "before": before,
               "compiled_native": native_binding,
               "cleanup": cleanup, "receipt_path": str(receipt_path)}
    _write(receipt_path, receipt)
    if script:
        evidence_key = ("SEAPLANE_AIRCRAFT_IMPORT_EVIDENCE" if operation in ("import_s21_l0", "import_s21_l1")
                        else "SEAPLANE_NAV_IMPORT_EVIDENCE" if operation == "import_navigation_runtime"
                        else "SEAPLANE_WATER_SCOPE_EVIDENCE" if operation == "audit_water_scope"
                        else "SEAPLANE_WATER_VISUAL_EVIDENCE" if operation == "probe_production_water"
                        else "SEAPLANE_NAV_SCENE_EVIDENCE" if operation == "audit_navigation_scene"
                        else "SEAPLANE_JOURNEY_SPAWN_PROBE_EVIDENCE" if operation == "probe_journey_spawn"
                        else "SEAPLANE_ROTATION_EVIDENCE" if operation in ("repair_journey_rotations", "audit_journey_rotations")
                        else "SEAPLANE_NAV_WORLD_EVIDENCE" if operation in ("copy_navigation_world", "assemble_navigation_world", "audit_navigation_world")
                        else "SEAPLANE_COCKPIT_CLOSE_EVIDENCE" if operation in ("preflight_cockpit_close", "import_cockpit_close", "audit_cockpit_close")
                        else "SEAPLANE_DOCK_WOOD_EVIDENCE" if operation in ("preflight_dock_wood", "import_dock_wood", "audit_dock_wood")
                        else "SEAPLANE_JOURNEY_TRAVERSAL_EVIDENCE" if operation in ("import_journey_traversal", "audit_journey_traversal")
                        else "SEAPLANE_JOURNEY_FIXTURE_VISUAL_EVIDENCE" if operation in ("make_journey_fixture_visual", "audit_journey_fixture_visual")
                        else "SEAPLANE_JOURNEY_FIXTURE_EVIDENCE" if operation in ("make_journey_client_fixture", "audit_journey_client_fixture", "repair_journey_fixture_render")
                        else "SEAPLANE_JOURNEY_VISUAL_EVIDENCE" if operation == "make_journey_aircraft_visual"
                        else "SEAPLANE_JOURNEY_MOORING_EVIDENCE" if operation in ("make_journey_mooring_socket", "audit_journey_mooring_socket")
                        else "SEAPLANE_JOURNEY_INPUT_EVIDENCE" if operation in ("make_journey_input", "audit_journey_input")
                        else "SEAPLANE_LIGHTING_EVIDENCE" if operation == "restore_lighting"
                        else "SEAPLANE_WORLD_EVIDENCE")
        environment[evidence_key] = str(raw)
    previous = {key: os.environ.get(key) for key in environment}
    _STATE["busy"] = True
    try:
        if operation == "cleanup_island":
            _STATE["cleanup_started"] = True  # Failed/partial cleanup also requires restart.
        os.environ.update(environment)
        if script:
            runpy.run_path(str(script), run_name="__seaplane_mcp_builder__")
            result = json.loads(raw.read_text(encoding="utf-8"))
            if operation in FOLIAGE_ROLLOUT + FOLIAGE_PLACEMENT:
                placement = operation in FOLIAGE_PLACEMENT
                prefix = "SEAPLANE_FOLIAGE_PLACEMENT" if placement else "SEAPLANE_FOLIAGE_ROLLOUT"
                mode = environment[prefix + "_MODE"]
                expected = ({"PREFLIGHT": "PREFLIGHT_ONLY", "APPLY": "SAVED_PLACEMENT_VERIFIED", "AUDIT": "FRESH_PLACEMENT_VERIFIED"}
                            if placement else {"PREFLIGHT": "PREFLIGHT_ONLY", "IMPORT": "NATIVE_COLLECTED_HOST_PENDING", "RECOVER": "NATIVE_COLLECTED_HOST_PENDING", "AUDIT": "FRESH_NATIVE_COLLECTED_HOST_PENDING"})[mode]
                _require(result.get("ok") is True and result.get("status") == expected
                         and result.get("schema") == ("foliage-placement-v1" if placement else "foliage-rollout-v1")
                         and result.get("acceptance_eligible") is False and result.get("mode") == mode
                         and result.get("run_id") == run_id and result.get("previous_run_id") == foliage_previous_run_id
                         and result.get("editor_pid") == os.getpid(), "Fixed foliage rollout operation did not complete")
                if not placement:
                    _require(len(result.get("rows", {})) == 21 and result["after"]["dirty"] == [], "Incomplete foliage mesh inventory")
                elif mode != "PREFLIGHT":
                    _require(len(result.get("rows", [])) == 21 and result.get("instance_count") == 18367,
                             "Incomplete foliage placement inventory")
                receipt.update(native_result_path=str(raw), native_result_sha256=_hash(raw),
                               native_readback_status=expected, host_verification_required=not placement and mode != "PREFLIGHT")
            elif operation in ("preflight_foliage_pilot", "import_foliage_pilot", "audit_foliage_pilot"):
                expected = {"PREFLIGHT": "PREFLIGHT_ONLY", "IMPORT": "NATIVE_COLLECTED_HOST_PENDING",
                            "AUDIT": "FRESH_NATIVE_COLLECTED_HOST_PENDING"}[environment["SEAPLANE_FOLIAGE_PILOT_MODE"]]
                _require(result.get("ok") is True and result.get("status") == expected
                         and result.get("schema") == "foliage-single-pilot-v1" and result.get("acceptance_eligible") is False
                         and result.get("mode") == environment["SEAPLANE_FOLIAGE_PILOT_MODE"]
                         and result.get("run_id") == run_id and result.get("previous_run_id") == foliage_previous_run_id
                         and result.get("editor_pid") == os.getpid() and result["after"]["dirty"] == [],
                         "Fixed foliage pilot native operation did not complete")
                receipt.update(native_result_path=str(raw), native_result_sha256=_hash(raw),
                               native_readback_status=expected, host_verification_required=operation != "preflight_foliage_pilot")
            elif operation == "water_grazing_experiment":
                expected = {"AUTHOR": "WATER_EDGE_MIC_SAVED", "APPLY": "WATER_EDGE_SLOT_SAVED",
                            "AUDIT": "WATER_EDGE_SLOT_FRESH_READBACK", "ROLLBACK": "WATER_EDGE_SLOT_RESTORED"}[water_grazing_mode]
                _require(result.get("schema") == "water-grazing-control-v1" and result.get("run_id") == run_id
                         and result.get("mode") == water_grazing_mode and result.get("pid") == os.getpid()
                         and result.get("ok") is True and result.get("result") == expected
                         and result.get("acceptance_eligible") is False and result.get("native_scope_pass") is None
                         and result.get("protected_unchanged") is True and result.get("source_inputs_unchanged") is True,
                         "Fixed water experiment stage did not verify")
                if water_grazing_mode == "AUDIT":
                    _require(result.get("fresh_process_audit") is True, "Water audit reused assignment process")
                if water_grazing_mode == "ROLLBACK":
                    _require(result.get("rollback_semantics_verified") is True, "Water rollback did not restore original world semantics")
            elif operation == "probe_production_water":
                _require(result.get("schema") == "production-water-visual-probe-v1" and result.get("run_id") == run_id
                         and result.get("ok") is True and result.get("result") == "READ_ONLY_OBSERVATIONS_COLLECTED"
                         and result.get("status") in ("PARTIAL", "COMPLETE_EXPOSED_FIELDS")
                         and result.get("acceptance_eligible") is False and result.get("native_scope_pass") is None,
                         "Fixed read-only water/render collection did not complete")
            elif operation == "import_navigation_runtime":
                _require(result.get("status") == "SCOPED_NATIVE_READBACK_COLLECTED_HOST_VERIFICATION_PENDING",
                         "Navigation native readback did not complete")
                _require(result.get("acceptance_eligible") is False and result.get("run_id") == run_id
                         and result.get("destination") == "/Game/SeaplaneVR/Island/NavRuntime_V1"
                         and result.get("requested_assets") == names and set(result.get("assets", {})) == set(names),
                         "Navigation result identity/scope mismatch")
                receipt.update(native_readback_status=result["status"], host_verification_required=True,
                               requested_assets=names)
            elif operation in ("author_aircraft_surfaces", "apply_aircraft_surfaces", "audit_aircraft_surfaces"):
                expected = {"AUTHOR": "MATERIALS_SAVED_SHADER_VERIFIED", "APPLY": "SAVED_TEN_OVERRIDES_VERIFIED",
                            "AUDIT": "FRESH_TEN_OVERRIDES_VERIFIED"}[environment["SEAPLANE_AIRCRAFT_SURFACES_MODE"]]
                _require(result.get("schema") == "production-aircraft-surfaces-v1" and result.get("run_id") == run_id
                         and result.get("mode") == environment["SEAPLANE_AIRCRAFT_SURFACES_MODE"]
                         and result.get("pid") == os.getpid() and result.get("ok") is True
                         and result.get("result") == expected and result.get("acceptance_eligible") is False
                         and result.get("map") == "/Game/SeaplaneVR/Maps/L_IslandJourney_V1"
                         and result.get("protected_unchanged") is True and result.get("source_inputs_unchanged") is True
                         and len(result.get("component_paths", {})) == 10 and len(result.get("material_files", {})) == 2,
                         "Fixed aircraft surfaces operation did not verify")
            elif operation == "recover_production_cockpit":
                _require(result.get("schema") == "production-cockpit-crash-recovery-v1" and result.get("run_id") == run_id
                         and result.get("mode") == "RECOVERY_AUDIT" and result.get("pid") == os.getpid()
                         and result.get("ok") is True and result.get("result") == "RETAINED_CANDIDATE_NATIVE_CONTRACTS_VERIFIED"
                         and result.get("acceptance_eligible") is False and result.get("mutation_started") is False
                         and result.get("predecessor_success") is False and result.get("fresh_process_audit") is True
                         and result.get("level_reload_performed") is False and result.get("protected_unchanged") is True
                         and result.get("source_inputs_unchanged") is True,
                         "Retained cockpit candidate recovery did not verify")
            elif operation in ("assign_production_cockpit", "audit_production_cockpit"):
                expected_result = "SAVED_FIVE_REFERENCES_VERIFIED" if operation == "assign_production_cockpit" else "FRESH_FIVE_REFERENCES_VERIFIED"
                _require(result.get("ok") is True and result.get("result") == expected_result
                         and result.get("schema") == "production-cockpit-instance-v1" and result.get("run_id") == run_id
                         and result.get("pid") == os.getpid() and result.get("acceptance_eligible") is False
                         and result.get("mode") == environment["SEAPLANE_COCKPIT_INSTANCE_MODE"]
                         and result.get("map") == "/Game/SeaplaneVR/Maps/L_IslandJourney_V1"
                         and result.get("protected_unchanged") is True and result.get("source_inputs_unchanged") is True,
                         "Fixed production cockpit assignment did not complete")
            elif operation in ("preflight_cockpit_close", "import_cockpit_close", "audit_cockpit_close"):
                allowed = {"PREFLIGHT": ["PREFLIGHT_ONLY"], "APPLY": ["ASSETS_SAVED_SUMMARY_VERIFIED", "AUDIT_NOOP_SUMMARY_VERIFIED"],
                           "AUDIT": ["AUDIT_NOOP_SUMMARY_VERIFIED"]}[environment["SEAPLANE_COCKPIT_CLOSE_MODE"]]
                _require(result.get("ok") is True and result.get("result") in allowed
                         and result.get("acceptance_eligible") is False
                         and result.get("mode") == environment["SEAPLANE_COCKPIT_CLOSE_MODE"]
                         and result.get("destination") == "/Game/SeaplaneVR/Aircraft/CockpitClose_V1",
                         "Cockpit close source/native summary operation did not complete")
            elif operation in ("preflight_dock_wood", "import_dock_wood", "audit_dock_wood"):
                _dock_wood_result(result, environment["SEAPLANE_DOCK_WOOD_MODE"], input_hashes)
            else:
                _require(result.get("ok") is True and result.get("result") == "PASS", "Builder did not report PASS")
            if bundle:
                _require(result.get("phase") == environment["SEAPLANE_WORLD_PHASE"]
                         and result.get("bundle", {}).get("build_id") == bundle_id, "Builder result identity mismatch")
        receipt["after"] = _snapshot()
        if operation in ("probe_production_water", "water_grazing_experiment"):
            _require(receipt["after"] == before, "Read-only water/render probe changed editor state")
        if operation in FOLIAGE_ROLLOUT + FOLIAGE_PLACEMENT:
            expected_snapshot = dict(before)
            if operation == "apply_foliage_placement":
                expected_snapshot["actor_count"] += 21
            _require(receipt["after"] == expected_snapshot
                     and receipt["after"]["map"] == "/Game/SeaplaneVR/Maps/L_IslandJourney_V1",
                     "Foliage operation changed unexpected editor state or left unsaved packages")
        if operation in ("author_aircraft_surfaces", "apply_aircraft_surfaces", "audit_aircraft_surfaces"):
            _require(receipt["after"] == before and receipt["after"]["map"] == result["map"],
                     "Aircraft surfaces changed scene inventory/selection or left unsaved packages")
            if operation == "audit_aircraft_surfaces":
                _require(result.get("fresh_process_audit") is True, "Surface audit reused its assignment process")
        if operation in ("preflight_foliage_pilot", "import_foliage_pilot", "audit_foliage_pilot"):
            _require(receipt["after"] == before, "Foliage prototype import changed scene or left unsaved packages")
        if operation == "recover_production_cockpit":
            _require(receipt["after"] == before and receipt["after"]["map"] == "/Game/SeaplaneVR/Maps/L_IslandJourney_V1",
                     "Read-only cockpit recovery changed editor state")
        if operation in ("assign_production_cockpit", "audit_production_cockpit"):
            _require(receipt["after"] == before and receipt["after"]["map"] == result["map"],
                     "Cockpit reference assignment changed scene inventory/selection or left unsaved packages")
            if operation == "audit_production_cockpit":
                _require(result.get("fresh_process_audit") is True, "Cockpit audit reused its assignment process")
        if operation in ("repair_journey_rotations", "audit_journey_rotations"):
            target_map = "/Game/SeaplaneVR/Maps/" + ("L_JourneyClientFixture" if rotation_target == "FIXTURE" else "L_IslandJourney_V1")
            _require(result.get("schema") == "journey-rotation-repair-v1" and result.get("run_id") == run_id
                     and result.get("target") == rotation_target and result.get("mode") == environment["SEAPLANE_ROTATION_MODE"]
                     and result.get("pid") == os.getpid() and result.get("map") == target_map
                     and result.get("status") == "SAVED_WORLD_ROTATIONS_VERIFIED_RUNTIME_PENDING"
                     and result.get("acceptance_eligible") is False and result.get("created_or_retired_actors") == 0
                     and receipt["after"]["map"] == target_map and not receipt["after"]["dirty_packages"],
                     "Fixed rotation repair result identity/state mismatch")
            if operation == "audit_journey_rotations":
                _require(result.get("fresh_process_audit") is True
                         and result.get("repair_predecessor_run_id") == rotation_previous_run_id
                         and receipt["after"] == before, "Rotation audit requires fresh process and unchanged editor state")
        if operation == "probe_journey_spawn":
            _require(result.get("schema") == "journey-spawn-editor-probe-v1" and result.get("run_id") == run_id
                     and result.get("status") == "EDITOR_SPAWN_QUERY_OBSERVATIONS_COLLECTED"
                     and result.get("mutation") is False and result.get("original_predicate_changed") is False
                     and result.get("acceptance_eligible") is False and receipt["after"] == before,
                     "Read-only fixture spawn probe identity/state mismatch")
        if operation in ("copy_navigation_world", "assemble_navigation_world", "audit_navigation_world"):
            expected_status = "SAVED_EXACT_COPY_VERIFIED" if operation == "copy_navigation_world" else "SAVED_NAVIGATION_COMPOSITION_VERIFIED_RUNTIME_PENDING"
            _require(result.get("schema") == "navigation-scene-recipe-v1" and result.get("run_id") == run_id
                     and result.get("stage") == environment["SEAPLANE_NAV_WORLD_STAGE"]
                     and result.get("previous_run_id") == navigation_previous_run_id
                     and result.get("fixture_audit_run_id") == environment["SEAPLANE_NAV_WORLD_FIXTURE_RUN_ID"]
                     and result.get("status") == expected_status and result.get("acceptance_eligible") is False
                     and result.get("destination") == "/Game/SeaplaneVR/Maps/L_IslandJourney_V1"
                     and receipt["after"]["map"] == result["destination"] and not receipt["after"]["dirty_packages"],
                     "Fixed navigation world result identity/state mismatch")
            if operation == "audit_navigation_world":
                _require(result.get("fresh_process_from_predecessor") is True and receipt["after"] == before,
                         "Read-only navigation world audit changed editor state or reused predecessor process")
        if operation in ("preflight_cockpit_close", "import_cockpit_close", "audit_cockpit_close"):
            _require(receipt["after"] == before, "Cockpit asset operation changed the scene or left unsaved packages")
        if operation in ("preflight_dock_wood", "import_dock_wood", "audit_dock_wood"):
            _require(receipt["after"] == before, "Dock wood asset operation changed the scene or left unsaved packages")
        if operation == "audit_navigation_scene":
            _require(result.get("status") == "OBSERVABLE_NAVIGATION_SCENE_AUDIT_COMPLETE"
                     and result.get("acceptance_eligible") is False and result.get("run_id") == run_id,
                     "Navigation scene audit identity/status mismatch")
            _require(receipt["after"] == before, "Read-only navigation audit changed the editor scene")
        if operation in ("import_journey_traversal", "audit_journey_traversal", "make_journey_fixture_visual", "audit_journey_fixture_visual", "audit_water_scope", "import_navigation_runtime", "import_s21_l1", "make_journey_aircraft_visual", "make_journey_mooring_socket", "audit_journey_mooring_socket"):
            _require(all(receipt["after"][key] == before[key] for key in
                         ("world", "map", "actor_count", "selected_actors", "dirty_packages")),
                     "L1 asset import changed the editor scene or left unsaved packages")
        _require(_hashes(source) == source_hashes and _hashes(inputs) == input_hashes,
                 "Source or input files changed during the operation")
        if native_path:
            _require(str(native_path.resolve(strict=True)) == native_binding["resolved_path"]
                     and _hash(native_path) == native_binding["sha256"], "Compiled native library changed during operation")
        if bundle or operation == "restore_lighting":
            _require(receipt["after"]["map"] == MAP, "Builder did not leave L_Island loaded")
        if operation in ("make_journey_client_fixture", "audit_journey_client_fixture", "repair_journey_fixture_render"):
            _require(receipt["after"]["map"] == "/Game/SeaplaneVR/Maps/L_JourneyClientFixture"
                     and not receipt["after"]["dirty_packages"], "Fixture must leave its dedicated map loaded and saved")
        receipt["status"] = ("SCOPED_NATIVE_READBACK_COLLECTED_HOST_VERIFICATION_PENDING"
                             if operation == "import_navigation_runtime" else "PASS")
    except Exception as error:
        receipt.update(status="FAIL", error=f"{type(error).__name__}: {error}")
        raise RuntimeError(f"{error}; evidence: {receipt_path}") from error
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        _STATE["busy"] = False
        if raw.is_file():
            receipt.update(builder_result_path=str(raw), builder_result_sha256=_hash(raw))
        receipt["completed_utc"] = datetime.now(timezone.utc).isoformat()
        _write(receipt_path, receipt)
    return json.dumps({"receipt": receipt, "receipt_sha256": _hash(receipt_path)}, sort_keys=True)


@unreal.uclass()
class SeaplaneBuilderTools(unreal.ToolsetDefinition):
    @toolset_registry.tool_call
    @staticmethod
    def audit_departure_lane(run_id: str) -> str:
        """Read-only native hull/visual runway sweeps and depth samples; no taxi or flight acceptance."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_departure_lane', SCRIPT_ROOT / 'audit_departure_lane.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def audit_cockpit_grip_binding(run_id: str) -> str:
        """Read-only saved throttle/grip/travel binding and full-world preservation; no tracked-hand acceptance."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_cockpit_grip_binding', SCRIPT_ROOT / 'audit_cockpit_grip_binding.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def audit_aircraft_balance(run_id: str) -> str:
        """Read-only actual production simulation mass, COM, inertia and force-design inputs; no writes."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_aircraft_balance', SCRIPT_ROOT / 'audit_aircraft_balance.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def aircraft_mass(mode: str, run_id: str) -> str:
        """Inspect/apply/audit the pinned full mass model on the one production aircraft DataAsset."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_aircraft_mass', SCRIPT_ROOT / 'mass_properties' / 'unreal_mass.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def aircraft_float_volume(mode: str, run_id: str) -> str:
        """Inspect/apply/audit only the two measured float volumes on the saved aircraft data."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_aircraft_floats', SCRIPT_ROOT / 'hydrostatics' / 'unreal_floats.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def audit_instrument_binding(run_id: str) -> str:
        """Read-only actual production panel/needles/data binding; no asset or scene changes."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_instrument_binding', SCRIPT_ROOT / 'audit_instrument_binding.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def audit_gangway_pose_fixture(run_id: str) -> str:
        """Read-only current production/retained gangway fixture and clear-start audit; no save or runtime acceptance."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_gangway_pose_fixture', SCRIPT_ROOT / 'audit_gangway_pose_fixture.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def dock_access(mode: str, run_id: str) -> str:
        """Inspect/save/audit fixed dock floor anchors, or query native exits in the live production world."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_dock_access', SCRIPT_ROOT / 'dock_route' / 'unreal_access.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def aircraft_collision(mode: str, run_id: str) -> str:
        """Inspect/save/audit only the cooked contact mesh reference after native geometry tests pass."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_aircraft_collision', SCRIPT_ROOT / 'collision' / 'unreal_binding.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def probe_aircraft_collision(run_id: str) -> str:
        """Observe the changed compound body at the production berth, with all step collision enabled; transient SIE, StopPIE afterwards."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _require(_STATE.get('compound_collision_probe') is None, 'One compound probe per editor')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_compound_collision_probe', SCRIPT_ROOT / 'collision' / 'probe.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            _STATE['compound_collision_probe'] = module
            return module.start(run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def probe_settled_berth(run_id: str) -> str:
        """Observe20 solved seconds after releasing only the transient SIE rigid fixture; no asset saves. StopPIE afterwards."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        prior = _STATE.get('settled_berth_probe')
        _require(prior is None or prior.STATE.get('report', {}).get('result') != 'RUNNING', 'A berth observation is still running')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_settled_berth_probe', SCRIPT_ROOT / 'probe_settled_berth.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            _STATE['settled_berth_probe'] = module
            return module.start(run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def probe_berth_clearance(run_id: str, mode: str = "production") -> str:
        """Observe20 unpowered solved seconds with native contacts/sleep; mode production or explicit step-null collision diagnostic. Transient SIE only; StopPIE afterwards."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        prior = _STATE.get('berth_clearance_probe')
        _require(prior is None or not prior.STATE.get('base') or prior.STATE['base'].STATE.get('report', {}).get('result') != 'RUNNING', 'A berth clearance observation is still running')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_berth_clearance_probe', SCRIPT_ROOT / 'probe_berth_clearance.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            _STATE['berth_clearance_probe'] = module
            return module.start(run_id, mode)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def aircraft_buoyancy_geometry(mode: str, run_id: str) -> str:
        """Inspect/apply/audit the measured closed hull buoyancy boundary on the shared aircraft data."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_aircraft_buoyancy', SCRIPT_ROOT / 'hydrostatics' / 'unreal_geometry.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def aircraft_panel_datum(mode: str, run_id: str) -> str:
        """Inspect/apply/audit the measured source-to-body translation of ten dynamic water stations."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_aircraft_panel_datum', SCRIPT_ROOT / 'hydrostatics' / 'unreal_panel_datum.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def aircraft_keel_pressure(mode: str, run_id: str) -> str:
        """Inspect/apply/audit measured local longitudinal pressure normals on the saved aircraft."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_aircraft_keel_pressure', SCRIPT_ROOT / 'hydrostatics' / 'unreal_keel_pressure.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def canopy_normals_scene(mode: str, run_id: str) -> str:
        """Fixed21 HISM normal derivative BEGIN/APPLY/CHECK/RESTORE/SAVE/AUDIT/FINISH; full-scene and cluster readback."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_canopy_normals_scene', SCRIPT_ROOT / 'apply_canopy_normals.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def canopy_normals_import(mode: str, run_id: str, start: int = 0, count: int = 1) -> str:
        """Fixed saved canopy-normal derivative PREFLIGHT/IMPORT/AUDIT, source/render readback; no scene assignment."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_canopy_normals_import', SCRIPT_ROOT / 'import_canopy_normals.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id, start, count)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def canopy_lod_probe(mode: str, run_id: str) -> str:
        """Temporary full-detail foliage BEGIN/FORCE/RESTORE/FINISH diagnostic, no asset or map saves."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_canopy_lod_probe', SCRIPT_ROOT / 'canopy_lod_probe.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def canopy_palette(mode: str, run_id: str) -> str:
        """Fixed leaf-role palette BEGIN/CREATE/APPLY/RESTORE/SAVE/AUDIT/FINISH; preserves geometry and other scene state."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_canopy_palette', SCRIPT_ROOT / 'canopy_palette.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def canopy_distance(mode: str, run_id: str) -> str:
        """Fixed21 HISM BEGIN/NULL/RESTORE/EXTEND/SAVE/AUDIT/FINISH distance control, all other scene state preserved."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_canopy_distance', SCRIPT_ROOT / 'canopy_distance.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def environment_cliff_finish(mode: str, run_id: str) -> str:
        """Fixed IMPORT/PREVIEW/SAVE/AUDIT/RESTORE of five Blender-authored limestone cliff sections."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_environment_cliff_finish', SCRIPT_ROOT / 'environment_cliff_finish.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def environment_pine_derivative(mode: str, run_id: str) -> str:
        """Import and review the licensed pine canopy derivative through MCP."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_environment_pine_derivative', SCRIPT_ROOT / 'environment_pine_derivative.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def environment_canopy_coverage(mode: str, run_id: str) -> str:
        """Inspect and prepare larger varied canopy crowns through MCP."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_environment_canopy_coverage', SCRIPT_ROOT / 'environment_canopy_coverage.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def environment_lighting_finish(mode: str, run_id: str) -> str:
        """Inspect and prepare the global daylight rig through MCP."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_environment_lighting_finish', SCRIPT_ROOT / 'environment_lighting_finish.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def environment_lagoon_reshape(mode: str, run_id: str) -> str:
        """Inspect and prepare the fixed coherent lagoon terrain derivative through MCP."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_environment_lagoon_reshape', SCRIPT_ROOT / 'environment_lagoon_reshape.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def environment_pier_finish(mode: str, run_id: str) -> str:
        """Inspect and prepare the fixed pier render finish through MCP."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_environment_pier_finish', SCRIPT_ROOT / 'environment_pier_finish.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def environment_beach_surface(mode: str, run_id: str) -> str:
        """Inspect and prepare the fixed production beach surface through MCP."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_environment_beach_surface', SCRIPT_ROOT / 'environment_beach_surface.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def environment_coastal_trees(mode: str, run_id: str) -> str:
        """Import, survey, preview, save and audit the fixed coastal vegetation candidate."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_environment_coastal_trees', SCRIPT_ROOT / 'environment_coastal_trees.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def environment_scanned_cliffs(mode: str, run_id: str) -> str:
        """Fixed IMPORT/PREVIEW/SAVE/AUDIT/RESTORE of three Blender-authored scanned rock sections."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_environment_scanned_cliffs', SCRIPT_ROOT / 'environment_scanned_cliffs.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def water_backing_grid(mode: str, run_id: str) -> str:
        """Fixed backing grid PREFLIGHT/IMPORT/BEGIN/APPLY/RESTORE/SAVE/AUDIT/FINISH; explicit native geometry, scene and saved-content checks."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_water_backing_grid', SCRIPT_ROOT / 'water_backing_grid.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def water_backing_probe(mode: str, run_id: str) -> str:
        """BEGIN/MATCH/RESTORE/FINISH fixed unsaved backing material control; native Game View and complete world checks. No save or runtime acceptance."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_water_backing_probe', SCRIPT_ROOT / 'water_backing_probe.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def dock_wood_scene(mode: str, run_id: str) -> str:
        """PREFLIGHT/APPLY/fresh AUDIT13 dock render materials; RESTORE_VIEW restores the preflight viewport flag. Preserve other scene/content."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_dock_wood_scene', SCRIPT_ROOT / 'dock_wood_scene.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def recovery_scene(mode: str, run_id: str) -> str:
        """PREFLIGHT/APPLY/fresh AUDIT one shore recovery marker and a separate populated fixture; preserve all other actors/assets."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_recovery_scene', SCRIPT_ROOT / 'recovery_scene.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def teleport_assets(mode: str, run_id: str) -> str:
        """PREFLIGHT/APPLY/AUDIT six on-foot teleport mappings and the single preview material; all other packages preserved."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_teleport_assets', SCRIPT_ROOT / 'teleport_assets.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def gangway_clearance(mode: str, run_id: str) -> str:
        """Fixed three-mesh clearance IMPORT, two-map APPLY or fresh AUDIT; preserve all other world state."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_gangway_clearance', SCRIPT_ROOT / 'unreal_gangway_clearance.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def probe_gangway_clearance(run_id: str) -> str:
        """Read actual moored PIE physics-box and gangway geometry in the dedicated fixture; never mutates or saves."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_probe_gangway_clearance', SCRIPT_ROOT / 'probe_gangway_clearance.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def journey_gangway_fixture(mode: str, run_id: str) -> str:
        """PREFLIGHT, CREATE or fresh AUDIT of a separate populated gangway fixture; production map stays unchanged."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_journey_gangway_fixture', SCRIPT_ROOT / 'journey_gangway_fixture.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def instrument_tachometer(mode: str, run_id: str) -> str:
        """Inspect, import or migrate the fixed RPM panel and needle, preserving unrelated saved world state."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            path = SCRIPT_ROOT / 'instruments' / 'unreal_tachometer.py'
            spec = importlib.util.spec_from_file_location('_instrument_tachometer', path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def instrument_lettering(mode: str, run_id: str) -> str:
        """Fixed Panel lettering derivative: inspect/import, apply, fresh audit or explicit rollback; preserves other scene state."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            path = SCRIPT_ROOT / 'instruments' / 'unreal_lettering.py'
            spec = importlib.util.spec_from_file_location('_instrument_lettering', path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def probe_instrument_render(mode: str, run_id: str) -> str:
        """Production PIE only: bounded visual/occlusion nulls and explicit restores, or capability inspection. Never saves assets."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        path = SCRIPT_ROOT / 'instruments' / 'probe_render.py'
        spec = importlib.util.spec_from_file_location('_instrument_render_probe', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.main(mode, run_id)

    @toolset_registry.tool_call
    @staticmethod
    def observe_runtime_instruments(run_id: str) -> str:
        """Read actual PIE completed telemetry, gauge readings, needle rotations and DATA flag visibility."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        path = SCRIPT_ROOT / 'instruments' / 'observe_runtime.py'
        spec = importlib.util.spec_from_file_location('_instrument_runtime_observer', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.main(run_id)

    @toolset_registry.tool_call
    @staticmethod
    def preflight_instrument_scene(run_id: str) -> str:
        """Read-only production aircraft and instrument assets inspection before attachment."""
        return _instrument_assets("PREFLIGHT", run_id, True)

    @toolset_registry.tool_call
    @staticmethod
    def apply_instrument_scene(run_id: str) -> str:
        """Add six noncolliding dial visuals and one presenter to the production aircraft; save the map explicitly."""
        return _instrument_assets("APPLY", run_id, True)

    @toolset_registry.tool_call
    @staticmethod
    def audit_instrument_scene(run_id: str) -> str:
        """Read-only saved production instrument attachment audit. Runtime/stereo acceptance remains separate."""
        return _instrument_assets("AUDIT", run_id, True)

    @toolset_registry.tool_call
    @staticmethod
    def import_instrument_assets(run_id: str) -> str:
        """Import seven fixed noncolliding instrument meshes into a new derivative folder; no scene changes."""
        return _instrument_assets("IMPORT", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def audit_instrument_assets(run_id: str) -> str:
        """Read-only saved seven-mesh instrument asset audit; no runtime or visual acceptance."""
        return _instrument_assets("AUDIT", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def water_grazing_experiment(mode: str, run_id: str, previous_run_id: str = "", previous_sha256: str = "") -> str:
        """One fixed water OpacityEdge child-material control: AUTHOR, APPLY, fresh AUDIT or exact semantic ROLLBACK."""
        return _run("water_grazing_experiment", run_id, water_grazing_mode=mode,
                    cockpit_previous_run_id=previous_run_id, cockpit_previous_sha256=previous_sha256)

    @toolset_registry.tool_call
    @staticmethod
    def recover_foliage_rollout(run_id: str, previous_run_id: str) -> str:
        """Revalidate exact saved16 from preserved cycle1, then create only five absent trees; fresh editor required."""
        return _run("recover_foliage_rollout", run_id, foliage_previous_run_id=previous_run_id)

    @toolset_registry.tool_call
    @staticmethod
    def probe_production_water(run_id: str) -> str:
        """Read fixed production water graphs, material parameters and renderer CVars; unavailable fields stay explicit."""
        return _run("probe_production_water", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def preflight_foliage_rollout(run_id: str) -> str:
        """Read all21 fixed tree sources and verify the accepted pilot; no persistent mutation."""
        return _run("preflight_foliage_rollout", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def import_foliage_rollout(run_id: str, previous_run_id: str) -> str:
        """Create remaining20 reviewed tree derivatives and collect all21 for host correspondence."""
        return _run("import_foliage_rollout", run_id, foliage_previous_run_id=previous_run_id)

    @toolset_registry.tool_call
    @staticmethod
    def audit_foliage_rollout(run_id: str, previous_run_id: str) -> str:
        """Read all21 saved derivatives in a fresh editor; host verification follows."""
        return _run("audit_foliage_rollout", run_id, foliage_previous_run_id=previous_run_id)

    @toolset_registry.tool_call
    @staticmethod
    def preflight_foliage_placement(run_id: str, mesh_audit_run_id: str, scene_audit_run_id: str, scene_audit_sha256: str) -> str:
        """Validate fixed foliage placement against fresh mesh and aircraft-surface evidence; no mutation."""
        return _run("preflight_foliage_placement", run_id, foliage_mesh_audit_run_id=mesh_audit_run_id,
                    foliage_scene_audit_run_id=scene_audit_run_id, foliage_scene_audit_sha256=scene_audit_sha256)

    @toolset_registry.tool_call
    @staticmethod
    def apply_foliage_placement(run_id: str, previous_run_id: str, mesh_audit_run_id: str, scene_audit_run_id: str, scene_audit_sha256: str) -> str:
        """Add21 fixed HISM actors and18367 reviewed instances; preserve existing scene and save only production map."""
        return _run("apply_foliage_placement", run_id, foliage_previous_run_id=previous_run_id,
                    foliage_mesh_audit_run_id=mesh_audit_run_id, foliage_scene_audit_run_id=scene_audit_run_id,
                    foliage_scene_audit_sha256=scene_audit_sha256)

    @toolset_registry.tool_call
    @staticmethod
    def audit_foliage_placement(run_id: str, previous_run_id: str, mesh_audit_run_id: str, scene_audit_run_id: str, scene_audit_sha256: str) -> str:
        """Read all18367 saved foliage poses and completed native HISM bounds in a fresh editor."""
        return _run("audit_foliage_placement", run_id, foliage_previous_run_id=previous_run_id,
                    foliage_mesh_audit_run_id=mesh_audit_run_id, foliage_scene_audit_run_id=scene_audit_run_id,
                    foliage_scene_audit_sha256=scene_audit_sha256)

    @toolset_registry.tool_call
    @staticmethod
    def set_review_game_view(enabled: bool) -> str:
        """Toggle only the active editor viewport's Game View; verify native state and preserve assets/scene."""
        _require(not _STATE["busy"], "A Seaplane tool call is already running")
        before = _snapshot()
        editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        previous = editor.editor_get_game_view()
        editor.editor_set_game_view(enabled)
        current = editor.editor_get_game_view()
        _require(current == enabled and _snapshot() == before, "Game View toggle changed scene or did not apply")
        return json.dumps({"map": before["map"], "previous_game_view": previous,
                           "game_view": current, "scene_unchanged": True, "acceptance_eligible": False})

    @toolset_registry.tool_call
    @staticmethod
    def preflight_foliage_pilot(run_id: str) -> str:
        """Read the first fixed tree prototype and validate transient import settings; no persistent mutation."""
        return _run("preflight_foliage_pilot", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def import_foliage_pilot(run_id: str, previous_run_id: str) -> str:
        """Import three LODs into one new fixed tree derivative; collect native data for host verification."""
        return _run("import_foliage_pilot", run_id, foliage_previous_run_id=previous_run_id)

    @toolset_registry.tool_call
    @staticmethod
    def audit_foliage_pilot(run_id: str, previous_run_id: str) -> str:
        """Collect the exact saved tree derivative in a fresh editor process; no scene placement."""
        return _run("audit_foliage_pilot", run_id, foliage_previous_run_id=previous_run_id)

    """Fixed SeaplaneVR builders with source-bound receipts; inspect before mutation."""

    @toolset_registry.tool_call
    @staticmethod
    def inspect_editor(run_id: str) -> str:
        """Read current map, selected actor paths and dirty packages into a fresh run receipt."""
        return _run("inspect_editor", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def repair_foliage_materials(mode: str, run_id: str, expected_map_sha256: str) -> str:
        """Fixed named-slot material repair: preflight/apply/verify; verify requires a new editor PID. No imports."""
        _require(not _STATE["busy"], "A Seaplane tool call is already running")
        _snapshot()
        _STATE["busy"] = True
        try:
            path = _inside(SCRIPT_ROOT / "repair_foliage_materials.py", ROOT)
            spec = importlib.util.spec_from_file_location("seaplane_foliage_material_repair", path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            result = module.run(mode, run_id, expected_map_sha256)
            return json.dumps({"result": result["result"], "mode": mode,
                               "receipt": str(ROOT / "gates" / "foliage-materials" / run_id / (mode + ".json")),
                               "map_sha256_after": result["map_sha256_after"],
                               "components_needing_change": len(result["components_needing_change"])})
        finally:
            _STATE["busy"] = False

    @toolset_registry.tool_call
    @staticmethod
    def repair_collision_island(run_id: str, bundle_id: str) -> str:
        """Repair NoCollision profiles on exactly 91 existing generated render actors, save/reopen; no imports/spawns."""
        return _run("repair_collision_island", run_id, bundle_id)

    @toolset_registry.tool_call
    @staticmethod
    def restore_lighting(run_id: str) -> str:
        """Reapply the canonical shared lighting rig from fixed game tunables, save/reopen; no per-shot overrides."""
        return _run("restore_lighting", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def preflight_island(run_id: str, bundle_id: str) -> str:
        """Run the reviewed island preflight for a checked-in bundle ID; return receipt JSON."""
        return _run("preflight_island", run_id, bundle_id)

    @toolset_registry.tool_call
    @staticmethod
    def cleanup_island(run_id: str, bundle_id: str) -> str:
        """Run reviewed generated-actor cleanup. Restart the editor before building afterward."""
        return _run("cleanup_island", run_id, bundle_id)

    @toolset_registry.tool_call
    @staticmethod
    def build_island(run_id: str, bundle_id: str, cleanup_run_id: str, cleanup_receipt_sha256: str) -> str:
        """Build the same bundle using a hash-bound cleanup receipt from a different editor process."""
        return _run("build_island", run_id, bundle_id, cleanup_run_id, cleanup_receipt_sha256)

    @toolset_registry.tool_call
    @staticmethod
    def import_s21_l1(run_id: str) -> str:
        """Import the fixed recovered L1 profile into S21_L1; source proof only. Restart and repeat for no-op verification."""
        return _run("import_s21_l1", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def import_navigation_runtime(run_id: str, asset_names_json: str) -> str:
        """Import/audit 1-8 fixed-profile navigation meshes; independent host comparison remains required."""
        return _run("import_navigation_runtime", run_id, navigation_assets_json=asset_names_json)

    @toolset_registry.tool_call
    @staticmethod
    def audit_water_scope(run_id: str) -> str:
        """Collect current observable water scope without mutation; native registration remains unverified."""
        return _run("audit_water_scope", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def audit_navigation_scene(run_id: str) -> str:
        """Read current L_Island actors, material consumers and foliage transforms; no mutations or geometry rerun."""
        return _run("audit_navigation_scene", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def probe_journey_spawn(run_id: str) -> str:
        """Read native editor capsule queries at the exact saved start and +2cm; no movement or runtime acceptance."""
        return _run("probe_journey_spawn", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def repair_journey_rotations(target: str, run_id: str, fixture_run_id: str = "") -> str:
        """Repair only the exact archived fixture/production transforms using independent axis verification."""
        return _run("repair_journey_rotations", run_id, rotation_target=target, rotation_fixture_run_id=fixture_run_id)

    @toolset_registry.tool_call
    @staticmethod
    def audit_journey_rotations(target: str, run_id: str, previous_run_id: str, fixture_run_id: str = "") -> str:
        """Verify the exact repaired map in a distinct editor process without mutation."""
        return _run("audit_journey_rotations", run_id, rotation_target=target,
                    rotation_previous_run_id=previous_run_id, rotation_fixture_run_id=fixture_run_id)

    @toolset_registry.tool_call
    @staticmethod
    def copy_navigation_world(run_id: str) -> str:
        """Copy the exact observed L_Island into the absent fixed journey candidate; preserve source packages."""
        return _run("copy_navigation_world", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def assemble_navigation_world(run_id: str, previous_run_id: str) -> str:
        """Assemble the fixed navigation/gangway/aircraft scene only from the exact completed COPY checkpoint."""
        return _run("assemble_navigation_world", run_id, navigation_previous_run_id=previous_run_id)

    @toolset_registry.tool_call
    @staticmethod
    def audit_navigation_world(run_id: str, previous_run_id: str) -> str:
        """Fresh-process read-only verification of the exact completed journey candidate checkpoint."""
        return _run("audit_navigation_world", run_id, navigation_previous_run_id=previous_run_id)

    @toolset_registry.tool_call
    @staticmethod
    def preflight_cockpit_close(run_id: str) -> str:
        """Exercise fixed cockpit import/material APIs on transient objects; no persistent asset creation."""
        return _run("preflight_cockpit_close", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def assign_production_cockpit(run_id: str) -> str:
        """Assign five imported close-cockpit meshes to the fixed production aircraft's existing components."""
        return _run("assign_production_cockpit", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def author_aircraft_surfaces(run_id: str) -> str:
        """Create and compile exactly two derivative paint/glass materials; preserve the recovered production world."""
        return _run("author_aircraft_surfaces", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def apply_aircraft_surfaces(run_id: str, previous_run_id: str, previous_sha256: str) -> str:
        """Apply exactly ten material overrides to the recovered production aircraft, save and reload."""
        return _run("apply_aircraft_surfaces", run_id,
                    cockpit_previous_run_id=previous_run_id, cockpit_previous_sha256=previous_sha256)

    @toolset_registry.tool_call
    @staticmethod
    def audit_aircraft_surfaces(run_id: str, previous_run_id: str, previous_sha256: str) -> str:
        """Verify the exact saved ten surface overrides and protected world in a fresh editor."""
        return _run("audit_aircraft_surfaces", run_id,
                    cockpit_previous_run_id=previous_run_id, cockpit_previous_sha256=previous_sha256)

    @toolset_registry.tool_call
    @staticmethod
    def recover_production_cockpit(run_id: str) -> str:
        """Verify only the exact saved cockpit candidate after its archived reload crash; no reload or mutation."""
        return _run("recover_production_cockpit", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def audit_production_cockpit(run_id: str, previous_run_id: str, previous_sha256: str) -> str:
        """Read-only fresh-process verification of five saved production mesh references."""
        return _run("audit_production_cockpit", run_id,
                    cockpit_previous_run_id=previous_run_id, cockpit_previous_sha256=previous_sha256)

    @toolset_registry.tool_call
    @staticmethod
    def import_cockpit_close(run_id: str) -> str:
        """Import five close-cockpit meshes and eight PBR materials into a dedicated derivative folder."""
        return _run("import_cockpit_close", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def audit_cockpit_close(run_id: str) -> str:
        """Read saved close-cockpit mesh and material summaries; full native corner correspondence remains open."""
        return _run("audit_cockpit_close", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def preflight_dock_wood(run_id: str) -> str:
        """Exercise the fixed five-package wood recipe on transient objects; no imports or scene assignment."""
        return _run("preflight_dock_wood", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def import_dock_wood(run_id: str) -> str:
        """Import three pinned 4K textures, local-projection master and gangway instance; no scene assignment."""
        return _run("import_dock_wood", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def audit_dock_wood(run_id: str) -> str:
        """Verify the five saved wood packages and native graph. Compare receipts across a fresh editor restart."""
        return _run("audit_dock_wood", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def import_journey_traversal(run_id: str) -> str:
        """Import the frozen open-cockpit query mesh and its 26 source convex pieces; no scene changes."""
        return _run("import_journey_traversal", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def audit_journey_traversal(run_id: str) -> str:
        """Read-only saved cockpit query mesh verification; no component collision or journey acceptance."""
        return _run("audit_journey_traversal", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def make_journey_fixture_visual(run_id: str) -> str:
        """Create the separate Hull-relative visual derivative with pinned left-throttle placement."""
        return _run("make_journey_fixture_visual", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def audit_journey_fixture_visual(run_id: str) -> str:
        """Read-only saved visual derivative verification; no map or boarding clearance flags."""
        return _run("audit_journey_fixture_visual", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def make_journey_client_fixture(run_id: str) -> str:
        """Author the dedicated boarding fixture from fixed verified source and native receipt selections."""
        return _run("make_journey_client_fixture", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def audit_journey_client_fixture(run_id: str) -> str:
        """Audit the dedicated saved boarding fixture; actual client execution remains required."""
        return _run("audit_journey_client_fixture", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def repair_journey_fixture_render(run_id: str) -> str:
        """Repair only the exact archived fixture render-profile defect and migrate its verified authored identity tag."""
        return _run("repair_journey_fixture_render", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def make_journey_aircraft_visual(run_id: str) -> str:
        """Create or audit the recovered L1 visual Blueprint; no scene, collision or boarding authorization changes."""
        return _run("make_journey_aircraft_visual", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def make_journey_mooring_socket(run_id: str) -> str:
        """Create the fixed Hull socket derivative; no original mesh, Blueprint or map changes."""
        return _run("make_journey_mooring_socket", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def audit_journey_mooring_socket(run_id: str) -> str:
        """Read-only verification of the fixed Hull socket derivative and original source assets."""
        return _run("audit_journey_mooring_socket", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def import_s21_l0(run_id: str) -> str:
        """Import/verify the fixed S21_L0 source. Fresh-process no-op verification remains required."""
        return _run("import_s21_l0", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def make_journey_input(run_id: str) -> str:
        """Create the fixed journey input asset set or audit an already complete set; device acceptance is separate."""
        return _run("make_journey_input", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def audit_journey_input(run_id: str) -> str:
        """Read-only verification of the fixed journey actions, contexts, modifiers and config references."""
        return _run("audit_journey_input", run_id)

    @toolset_registry.tool_call
    @staticmethod
    def island_audio(mode: str, run_id: str) -> str:
        """PREFLIGHT/IMPORT/AUDIT six fixed sounds; RUNTIME observes PIE; RECORD_START/RECORD_STOP capture its mix. Never saves maps."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_island_audio', SCRIPT_ROOT / 'audio' / 'unreal_audio.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def shore_rocks(mode: str, run_id: str) -> str:
        """Inspect/import/preview/save/audit the fixed source-bound coastal rock set; preserves existing world."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_shore_rocks', SCRIPT_ROOT / 'environment_shore_rocks.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def groundcover_assets(mode: str, run_id: str) -> str:
        """Inspect/import/audit five source-aware grass assets; never edits the production scene."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_groundcover_assets', SCRIPT_ROOT / 'import_groundcover.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False

    @toolset_registry.tool_call
    @staticmethod
    def groundcover_scene(mode: str, run_id: str) -> str:
        """Inspect/preview/save/audit/restore five bounded shoreline grass groups; preserves existing world."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_groundcover_scene', SCRIPT_ROOT / 'place_groundcover.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False


    @toolset_registry.tool_call
    @staticmethod
    def cliff_transition(mode: str, run_id: str) -> str:
        """Inspect the current EF3 cliff transition candidate and backing material; fixed reviewed operations only."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_cliff_transition', SCRIPT_ROOT / 'environment_cliff_transition.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False


    @toolset_registry.tool_call
    @staticmethod
    def pine_material_parity(mode: str, run_id: str) -> str:
        """Inspect source-aware pine material preparation without changing the production scene."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_pine_material_native', SCRIPT_ROOT / 'pine_material_native.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False


    @toolset_registry.tool_call
    @staticmethod
    def prepare_pine_material_assets(mode: str, run_id: str) -> str:
        """Prepare and audit unassigned pine assets; never change production actor bindings."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_pine_material_preparation', SCRIPT_ROOT / 'pine_material_preparation.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False


    @toolset_registry.tool_call
    @staticmethod
    def preview_pine_on_island(mode: str, run_id: str) -> str:
        """Inspect saved trees or compare one temporary pine under island lighting."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_pine_island_preview', SCRIPT_ROOT / 'pine_island_preview.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False


    @toolset_registry.tool_call
    @staticmethod
    def review_corrected_pine_forest(mode: str, run_id: str) -> str:
        """Inspect and review a bounded forest section using the repaired pine."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_pine_forest_trial', SCRIPT_ROOT / 'pine_forest_trial.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False


    @toolset_registry.tool_call
    @staticmethod
    def diagnose_pine_forest_motion(mode: str, run_id: str) -> str:
        """Inspect or run reversible editor forest motion and rendering diagnostics."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_pine_forest_motion', SCRIPT_ROOT / 'pine_forest_motion.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False


    @toolset_registry.tool_call
    @staticmethod
    def prepare_pine_cluster_assets(mode: str, run_id: str) -> str:
        """Prepare unassigned five-role distant pine assets; never alter scene bindings."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_pine_cluster_native', SCRIPT_ROOT / 'pine_cluster_native.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False


    @toolset_registry.tool_call
    @staticmethod
    def review_pine_forest_final(mode: str, run_id: str) -> str:
        """Run the existing64tree trial's final third cycle with the prepared five-role pine."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_pine_forest_final', SCRIPT_ROOT / 'pine_forest_final.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False


    @toolset_registry.tool_call
    @staticmethod
    def review_pier_structure(mode: str, run_id: str) -> str:
        """Inspect/import/review under-deck construction in existing EF6 cycle2."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_pier_structure_native', SCRIPT_ROOT / 'pier_structure_native.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False


    @toolset_registry.tool_call
    @staticmethod
    def review_aircraft_exterior(mode: str, run_id: str) -> str:
        """Inspect and review nine render-only aircraft exterior surfaces."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_aircraft_exterior_native', SCRIPT_ROOT / 'aircraft_exterior_native.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False


    @toolset_registry.tool_call
    @staticmethod
    def review_aircraft_fittings(mode: str, run_id: str) -> str:
        """Inspect and review thirteen render-only aircraft fittings."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_aircraft_fittings_native', SCRIPT_ROOT / 'aircraft_fittings_native.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False


    @toolset_registry.tool_call
    @staticmethod
    def review_water_discontinuity(mode: str, run_id: str) -> str:
        """Inspect and diagnose water colour discontinuities on the current saved scene."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_water_discontinuity', SCRIPT_ROOT / 'water_discontinuity.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False


    @toolset_registry.tool_call
    @staticmethod
    def review_shore_cost(mode: str, run_id: str) -> str:
        """Inspect and run bounded reversible substrate cost/motion diagnostics."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_shore_cost_motion', SCRIPT_ROOT / 'shore_cost_motion.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False


    @toolset_registry.tool_call
    @staticmethod
    def review_shadow_attribution(mode: str, run_id: str) -> str:
        """Inspect native shadow policy and run bounded reversible attribution."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_shadow_attribution', SCRIPT_ROOT / 'shadow_attribution.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False


    @toolset_registry.tool_call
    @staticmethod
    def review_broadleaf_crown(mode: str, run_id: str) -> str:
        """Prepare the inspected coastal crown source without changing the level."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_broadleaf_native', SCRIPT_ROOT / 'broadleaf_native.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False


    @toolset_registry.tool_call
    @staticmethod
    def review_broadleaf_forest(mode: str, run_id: str) -> str:
        """Inspect and preview at most 64 prepared coastal crowns; preserve routes and unrelated scene state."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_broadleaf_trial', SCRIPT_ROOT / 'broadleaf_trial.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False


    @toolset_registry.tool_call
    @staticmethod
    def review_forest_floor(mode: str, run_id: str) -> str:
        """Inspect and review scoped forest floor and trunk contact materials."""
        _identifier(run_id)
        _require(not _STATE["busy"], "Another builder is active")
        _STATE["busy"] = True
        try:
            spec = importlib.util.spec_from_file_location("_forest_floor_native", SCRIPT_ROOT / "forest_floor_native.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE["busy"] = False


    @toolset_registry.tool_call
    @staticmethod
    def review_understory(mode: str, run_id: str) -> str:
        """Inspect and prepare bounded source-reviewed low shrubs and ferns."""
        _identifier(run_id)
        _require(not _STATE["busy"], "Another builder is active")
        _STATE["busy"] = True
        try:
            spec = importlib.util.spec_from_file_location("_understory_native", SCRIPT_ROOT / "understory_native.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE["busy"] = False


    @toolset_registry.tool_call
    @staticmethod
    def review_beach_detail(mode: str, run_id: str) -> str:
        """Inspect and refine beach-level ground surfaces with scoped restoration."""
        _identifier(run_id)
        _require(not _STATE["busy"], "Another builder is active")
        _STATE["busy"] = True
        try:
            spec = importlib.util.spec_from_file_location("_beach_detail_native", SCRIPT_ROOT / "beach_detail_native.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE["busy"] = False


    @toolset_registry.tool_call
    @staticmethod
    def review_cliff_projection(mode: str, run_id: str) -> str:
        """Inspect and correct projection on the existing lagoon cliff surface."""
        _identifier(run_id)
        _require(not _STATE["busy"], "Another builder is active")
        _STATE["busy"] = True
        try:
            spec = importlib.util.spec_from_file_location("_cliff_projection_native", SCRIPT_ROOT / "cliff_projection_native.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE["busy"] = False

    @toolset_registry.tool_call
    @staticmethod
    def review_beach_gravel_extension(mode: str, run_id: str) -> str:
        """Extend the existing gravel coverage to the saved cliff-foot rocks."""
        _identifier(run_id)
        _require(not _STATE["busy"], "Another builder is active")
        _STATE["busy"] = True
        try:
            spec = importlib.util.spec_from_file_location("_beach_gravel_extension", SCRIPT_ROOT / "beach_gravel_extension.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE["busy"] = False

    @toolset_registry.tool_call
    @staticmethod
    def review_beach_talus(mode: str, run_id: str) -> str:
        """Inspect and preview the existing shore-rock campaign's landward banks."""
        _identifier(run_id)
        _require(not _STATE["busy"], "Another builder is active")
        _STATE["busy"] = True
        try:
            spec = importlib.util.spec_from_file_location("_beach_talus_native", SCRIPT_ROOT / "beach_talus_native.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE["busy"] = False

    @toolset_registry.tool_call
    @staticmethod
    def review_beach_stone(mode: str, run_id: str) -> str:
        """Inspect the saved beach and source-reviewed coastal stone pilot."""
        _identifier(run_id)
        _require(not _STATE["busy"], "Another builder is active")
        _STATE["busy"] = True
        try:
            spec = importlib.util.spec_from_file_location("_beach_stone_native", SCRIPT_ROOT / "beach_stone_native.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE["busy"] = False

    @toolset_registry.tool_call
    @staticmethod
    def inspect_beach_contact(mode: str, run_id: str) -> str:
        """Read current shoreline materials/geometry or close the unchanged editor."""
        _identifier(run_id)
        _require(not _STATE["busy"], "Another builder is active")
        _STATE["busy"] = True
        try:
            spec = importlib.util.spec_from_file_location("_beach_contact_native", SCRIPT_ROOT / "beach_contact_native.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE["busy"] = False

    @toolset_registry.tool_call
    @staticmethod
    def review_reference_aircraft(mode: str, run_id: str) -> str:
        """Inspect/import/bind the fixed reference floatplane and its matching contact data."""
        _identifier(run_id)
        _require(not _STATE['busy'], 'Another builder is active')
        _STATE['busy'] = True
        try:
            spec = importlib.util.spec_from_file_location('_reference_aircraft_native', SCRIPT_ROOT / 'reference_aircraft_native.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE['busy'] = False
