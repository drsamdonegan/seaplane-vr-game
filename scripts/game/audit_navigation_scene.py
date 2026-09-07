"""Fixed read-only MCP inventory before designing the separate navigation map.

No import, actor/asset mutation, save, level switch or native geometry rerun.
Historical full107 geometry proof and current execution-module identity are distinct.
"""
from pathlib import Path
from collections import Counter
import hashlib
import importlib.util
import json
import math
import os
import re
import traceback

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "unreal/SeaplaneVR"
MAP = "/Game/SeaplaneVR/Maps/L_Island"
NAV_ID = "island-nav-900x30-runtime-v1"
NAV_DEST = "/Game/SeaplaneVR/Island/NavRuntime_V1"
ARCHIVE = "docs/audits/2026-09-05-navigation-import/complete"
ARCHIVE_SHA = "0e0d75f0b6061cf6318df0c0914973e880f3f13ad423a16233d9dc732379aac6"
AGGREGATE_SHA = "9253c4bdf86aafa90f734e3eba1f7368399facd6178b23fce6a1a340acd2d99b"
PROFILE = "scripts/game/navigation_profiles/island_nav_runtime_v1.json"
RETIRE = {"gen:sector": 22, "gen:prop": 26, "gen:colq": 44, "gen:colv": 3, "gen:veg": 41}


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def historical_navigation(root=ROOT):
    """Rebind unchanged source/packages to the accepted archive, not today's DLL."""
    folder = root / ARCHIVE
    manifest, aggregate = folder / "manifest.json", folder / "gates/navigation-full-correspondence.json"
    require(sha(manifest) == ARCHIVE_SHA and sha(aggregate) == AGGREGATE_SHA, "Historical navigation archive identity changed")
    index = load(manifest)
    rows = [r for r in index["payloads"] if r["source"] == "gates/navigation-full-correspondence.json"]
    require(len(rows) == 1 and rows[0]["sha256"] == AGGREGATE_SHA
            and rows[0]["archive"] == "gates/navigation-full-correspondence.json"
            and aggregate.stat().st_size == rows[0]["bytes"], "Archived aggregate binding differs")
    proof, profile = load(aggregate), load(root / PROFILE)
    require(proof["status"] == "PASS_FULL_107_ASSET_CORRESPONDENCE_AND_FRESH_REOPEN"
            and proof["acceptance_eligible"] is False and profile["destination"] == NAV_DEST
            and len(profile["assets"]) == 107 and sha(root / PROFILE) == proof["profile_sha256"], "Wrong fixed107 historical proof")
    historical = {p.replace("\\", "/"): h for p, h in proof["current_bound_file_sha256"].items()}
    current = {str(manifest): ARCHIVE_SHA, str(aggregate): AGGREGATE_SHA, str(root / PROFILE): proof["profile_sha256"]}
    source_marker = "/artifacts/navigation/" + NAV_ID + "/"
    for path, digest in historical.items():
        if source_marker in path:
            relative = "artifacts/navigation/" + NAV_ID + "/" + path.split(source_marker, 1)[1]
            current[str(root / relative)] = digest
    require(sum(source_marker in p for p in historical) == 889, "Historical source inventory differs")
    for relative in ("Private/Audit/SeaplaneNavigationAuditLibrary.cpp", "Public/Audit/SeaplaneNavigationAuditLibrary.h"):
        suffix = "/unreal/SeaplaneVR/Source/SeaplaneVRTests/" + relative
        matches = [h for p, h in historical.items() if p.endswith(suffix)]
        require(len(matches) == 1, "Historical native helper source missing/ambiguous")
        current[str(root / suffix.lstrip("/"))] = matches[0]
    phases = {}
    for phase in ("initial_import", "fresh_reopen"):
        hashes = {}
        for receipt in proof["phases"][phase]["receipts"]:
            require(set(receipt["assets"]) == set(receipt["package_hashes"]), "Historical receipt package names differ")
            for name, digest in receipt["package_hashes"].items():
                require(name not in hashes, "Historical receipt repeats a navigation asset")
                hashes[name] = digest
        require(set(hashes) == set(profile["assets"]), "Historical receipt inventory differs from fixed107")
        phases[phase] = hashes
    require(phases["initial_import"] == phases["fresh_reopen"], "Historical initial/reopen package bytes differ")
    for name, digest in phases["fresh_reopen"].items():
        current[str(root / "unreal/SeaplaneVR/Content/SeaplaneVR/Island/NavRuntime_V1" / (name + ".uasset"))] = digest
    for path, digest in current.items():
        require(sha(path) == digest, "Navigation source/package/helper changed: " + path)
    dll = [(p, h) for p, h in historical.items() if p.endswith("/UnrealEditor-SeaplaneVRTests.dll")]
    require(len(dll) == 1, "Historical geometry module binding differs")
    return {"status": proof["status"], "archive_manifest_sha256": ARCHIVE_SHA, "aggregate_sha256": AGGREGATE_SHA,
            "profile_sha256": proof["profile_sha256"], "bundle_profile_sha256": proof["bundle_profile_sha256"],
            "current_package_sha256": phases["fresh_reopen"], "historical_geometry_module": {"file": dll[0][0], "sha256": dll[0][1]},
            "fresh_reopen_runs": [{k: r[k] for k in ("run_id", "pid", "session_id", "completed_utc")}
                                  for r in proof["phases"]["fresh_reopen"]["receipts"]],
            "unchanged_native_helper_source": True, "geometry_rerun": False}, current


def object_path(value):
    return value.get_path_name() if value else None


def vector(value):
    return [float(value.x), float(value.y), float(value.z)]


def transform(value):
    q = value.rotation
    row = vector(value.translation) + [float(q.x), float(q.y), float(q.z), float(q.w)] + vector(value.scale3d)
    require(all(math.isfinite(v) for v in row), "Nonfinite scene transform")
    return row  # translation cm, quaternion XYZW, dimensionless scale XYZ


def partition(actors, editor_paths):
    require(len(editor_paths) == 300, "Expected exact current300 editor actor inventory")
    proposed, counts, sea = [], Counter(), []
    for path, row in actors.items():
        generated = [t for t in row["tags"] if t.startswith("gen:")]
        require(len(generated) <= 1, "Ambiguous generated tags: " + path)
        if generated and generated[0] in RETIRE:
            require(path in editor_paths, "Noneditable generated retirement candidate")
            proposed.append(path)
            counts[generated[0]] += 1
        if "gen:sea" in generated:
            sea.append(path)
    require(dict(counts) == RETIRE and len(proposed) == 136 and len(sea) == 2, "Current retirement/sea inventory differs")
    return {"status": "PROPOSED_RETIREMENT_IDENTITIES_ONLY", "actor_paths": sorted(proposed),
            "tag_counts": dict(counts), "protected_actor_paths": sorted(set(actors) - set(proposed)),
            "protected_sea_actor_paths": sorted(sea), "mutation_authorized": False}


def collect(unreal, world, foliage):
    editor = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    editable = {a.get_path_name(): a for a in editor.get_all_level_actors()}
    objects = {a.get_path_name(): a for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)}
    objects.update(editable)
    actors, components, meshes, referenced, prototypes = {}, {}, {}, {}, {}

    def reference(obj):
        if obj:
            referenced[obj.get_path_name()] = obj.get_outermost().get_path_name()
        return object_path(obj)

    def optional(row, name, getter):
        try:
            return getter()
        except Exception as error:
            row.setdefault("observation_errors", []).append(name + ": " + str(error))
            return None

    for path, actor in sorted(objects.items()):
        row = {"label": actor.get_actor_label(), "class": reference(actor.get_class()),
               "tags": sorted(str(t) for t in actor.get_editor_property("tags")),
               "world_transform": transform(actor.get_actor_transform()), "hidden": bool(actor.get_editor_property("hidden")),
               "in_get_all_level_actors": path in editable, "components": []}
        actors[path] = row
        for c in actor.get_components_by_class(unreal.ActorComponent):
            key = c.get_path_name()
            if key in components:
                require(components[key]["actor"] == path, "Component path aliases another actor")
                continue  # SDS can repeat handles; exact UObject identity is canonical.
            item = {"actor": path, "class": reference(c.get_class()),
                    "tags": sorted(str(t) for t in c.get_editor_property("component_tags"))}
            components[key] = item
            row["components"].append(key)
            if isinstance(c, unreal.SceneComponent):
                item.update(relative_transform=transform(c.get_relative_transform()), world_transform=transform(c.get_world_transform()),
                            attach_parent=object_path(c.get_attach_parent()), attach_socket=str(c.get_attach_socket_name()),
                            mobility=str(c.get_editor_property("mobility")), visible=bool(c.get_editor_property("visible")),
                            hidden_in_game=bool(c.get_editor_property("hidden_in_game")))
            if isinstance(c, unreal.PrimitiveComponent):
                item.update(render_in_main_pass=bool(c.get_editor_property("render_in_main_pass")),
                    cast_shadow=bool(c.get_editor_property("cast_shadow")), simulating_physics=bool(c.is_simulating_physics()),
                    collision_enabled=str(c.get_collision_enabled()), collision_profile=str(c.get_collision_profile_name()),
                    collision_object_type=str(c.get_collision_object_type()), registered=None,
                    collision_responses=c.get_editor_property("body_instance").get_editor_property("collision_responses").export_text(),
                    materials=[reference(c.get_material(i)) for i in range(c.get_num_materials())])
                item["observable_render_eligible"] = item["visible"] and not item["hidden_in_game"] and not row["hidden"] and item["render_in_main_pass"]
            if isinstance(c, unreal.StaticMeshComponent):
                mesh = c.get_editor_property("static_mesh")
                item["mesh"] = reference(mesh)
                if mesh and item["mesh"] not in meshes:
                    record = {"material_slots": [{"index": i, "imported_slot_name": str(s.get_editor_property("imported_material_slot_name")),
                        "slot_name": str(s.get_editor_property("material_slot_name")), "default_material": reference(s.get_editor_property("material_interface"))}
                        for i, s in enumerate(mesh.get_editor_property("static_materials"))],
                        "lod_count": int(mesh.get_num_lods()), "metadata": {str(k): str(v) for k, v in unreal.EditorAssetLibrary.get_metadata_tag_values(mesh).items()}}
                    record["lod_triangles"] = [int(mesh.get_num_triangles(i)) for i in range(record["lod_count"])]
                    def imports():
                        data = mesh.get_editor_property("asset_import_data")
                        return sorted(str(p) for p in data.extract_filenames()) if data else []
                    record["import_source_files"] = optional(record, "import_source_files", imports)
                    meshes[item["mesh"]] = record
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                count = int(c.get_instance_count())
                instances = [transform(c.get_instance_transform(i, False)) for i in range(count)]
                item.update(instance_count=count, instance_local_transforms=instances,
                            instance_transforms_sha256=hashlib.sha256(encoded(instances)).hexdigest(),
                            instance_settings={name: str(c.get_editor_property(name)) for name in ("num_custom_data_floats", "instancing_random_seed",
                                "instance_lod_distance_scale", "instance_start_cull_distance", "instance_end_cull_distance")})
                custom = [float(v) for v in c.get_editor_property("per_instance_sm_custom_data")]
                item["instance_custom_data_sha256"] = hashlib.sha256(encoded(custom)).hexdigest()
                if "gen:veg" in row["tags"]:
                    name = mesh.get_name().removeprefix("Foliage_Sources_")
                    require(name in foliage._EXPECTED_NAMES and name not in prototypes and count > 0
                            and isinstance(c, unreal.HierarchicalInstancedStaticMeshComponent), "Generated foliage identity differs")
                    require(item["mesh"] == "/Game/Generated/Island/Foliage/" + mesh.get_name() + "." + mesh.get_name(), "Generated foliage package differs")
                    prototypes[name] = {"actor": path, "component": key, "mesh": item["mesh"], "instance_count": count,
                                        "material_plan_from_source_slots": foliage.mesh_slot_plan(name, mesh)}
            # Optional readable settings supplement immutable map/package bindings.
            # Missing API fields stay explicit and cannot authorize an edit.
            settings = ()
            if isinstance(c, unreal.LightComponentBase):
                settings += ("intensity", "light_color", "cast_shadows", "indirect_lighting_intensity", "volumetric_scattering_intensity")
            if isinstance(c, unreal.SkyLightComponent):
                settings += ("real_time_capture", "source_type", "cubemap", "sky_distance_threshold", "lower_hemisphere_color")
            if isinstance(c, unreal.DirectionalLightComponent):
                settings += ("atmosphere_sun_light", "atmosphere_sun_light_index", "light_source_angle", "use_temperature", "temperature")
            if isinstance(c, unreal.SkyAtmosphereComponent):
                settings += ("ground_albedo", "rayleigh_scattering_scale", "mie_scattering_scale", "sky_luminance_factor")
            if isinstance(c, unreal.ExponentialHeightFogComponent):
                settings += ("fog_density", "fog_height_falloff", "fog_inscattering_luminance", "volumetric_fog")
            if isinstance(c, unreal.VolumetricCloudComponent):
                settings += ("material", "layer_bottom_altitude", "layer_height")
            if settings:
                def setting(name):
                    value = c.get_editor_property(name)
                    return reference(value) if isinstance(value, unreal.Object) else str(value)
                item["lighting_settings"] = {name: optional(item, name, lambda name=name: setting(name)) for name in settings}
        row["components"].sort()
    require(set(prototypes) == foliage._EXPECTED_NAMES, "Expected exact41 generated foliage prototypes")
    retirement = partition(actors, editable)
    materials = sorted({m for c in components.values() for m in c.get("materials", []) if m})
    return {"editor_actor_paths": sorted(editable), "all_observed_actor_paths": sorted(actors), "actors": actors, "components": components,
            "meshes": meshes, "referenced_object_packages": referenced, "retirement_proposal": retirement, "foliage_prototypes": prototypes,
            "material_consumers": {m: sorted(k for k, c in components.items() if m in c.get("materials", [])) for m in materials},
            "registered_state_verified": False}


def main(run_id=None):
    import unreal
    run_id = run_id or os.environ.get("SEAPLANE_NAV_SCENE_RUN_ID", "")
    require(isinstance(run_id, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", run_id), "Explicit safe run ID required")
    output = Path(os.environ.get("SEAPLANE_NAV_SCENE_EVIDENCE", str(ROOT / "gates" / ("navigation-scene-" + run_id + ".json")))).resolve()
    require(output.is_relative_to((ROOT / "gates").resolve()) and not output.exists(), "Fresh receipt beneath gates required")
    evidence = {"schema": "navigation-scene-observation-v1", "ok": False, "result": "FAIL", "acceptance_eligible": False, "run_id": run_id}
    try:
        require(unreal.is_editor() and Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).resolve() == PROJECT.resolve(), "Wrong project/editor")
        subsystem = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
        require(subsystem.get_game_world() is None, "Stop PIE before scene audit")
        world = subsystem.get_editor_world()
        require(world and world.get_outermost().get_path_name() == MAP, "Fixed L_Island must already be loaded")
        def scene():
            dirty = list(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()) + list(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages())
            return {"world": object_path(subsystem.get_editor_world()), "dirty_packages": sorted(p.get_path_name() for p in dirty),
                    "selected_actors": sorted(a.get_path_name() for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_selected_level_actors())}
        before = scene()
        require(not before["dirty_packages"], "Saved-map audit requires clean editor state")
        proof, bindings = historical_navigation()
        inputs = [Path(__file__), ROOT / "scripts/game/foliage_material_slots.py", ROOT / "scripts/game/foliage_source_slots.json",
                  ROOT / "scripts/game/game_tunables.json", ROOT / "scripts/game/build_island_level.py",
                  PROJECT / "Content/SeaplaneVR/Maps/L_Island.umap", PROJECT / "Config/DefaultEngine.ini"]
        module_file = PROJECT / "Binaries/Win64/UnrealEditor-SeaplaneVRTests.dll"
        inputs.append(module_file)
        bindings.update({str(p): sha(p) for p in inputs})
        spec = importlib.util.spec_from_file_location("_nav_scene_foliage_slots", ROOT / "scripts/game/foliage_material_slots.py")
        foliage = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(foliage)
        observation = collect(unreal, world, foliage)
        packages = {}
        for package in sorted(set(observation["referenced_object_packages"].values())):
            if package.startswith("/Game/"):
                file = PROJECT / "Content" / (package[6:] + (".umap" if package == MAP else ".uasset"))
                require(file.is_file(), "Referenced project package not saved: " + package)
                bindings[str(file)] = sha(file)
                packages[package] = {"file": str(file), "sha256": bindings[str(file)]}
        require(observation == collect(unreal, world, foliage) and before == scene(), "Scene observation changed during read-only audit")
        require(all(sha(p) == h for p, h in bindings.items()), "Bound source/package/module bytes changed during audit")
        evidence.update(ok=True, result="PASS", status="OBSERVABLE_NAVIGATION_SCENE_AUDIT_COMPLETE", before=before, after=scene(),
            engine_version=str(unreal.SystemLibrary.get_engine_version()), pid=os.getpid(), navigation_geometry_proof=proof,
            current_execution_module={"logical_file": str(module_file), "resolved_file": str(module_file.resolve()), "sha256": bindings[str(module_file)]},
            input_sha256=bindings, observation=observation, current_referenced_package_sha256=packages,
            transform_array_layout="translation_cm XYZ, quaternion XYZW, dimensionless scale XYZ; instances local to component",
            limitations=["Read-only observations and proposed retirement identities; no level mutation or gameplay/graphics acceptance.",
                         "GetAllLevelActors editor300 is supplemented by the world actor query; noneditable actors remain protected.",
                         "IsRegistered and unexposed settings remain unknown. Native runtime collision/visibility validation remains separate.",
                         "Build7 full107 geometry proof is historical; current unchanged source/package hashes bind it without rerunning unrelated DLL tests.",
                         "Referenced project mesh/material/Blueprint packages and map are bound; this is not a transitive texture/shader dependency audit."])
    except Exception as error:
        evidence.update(error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(encoded(evidence) + b"\n")
    return evidence


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
