"""Fixed read-only MCP water inventory. Native null-mode validation remains authoritative."""
from pathlib import Path
import hashlib
import json
import os
import re
import traceback

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "unreal/SeaplaneVR"
MAP = "/Game/SeaplaneVR/Maps/L_Island"
CONFIG = ROOT / "scripts/game/game_tunables.json"
RUNTIME = ROOT / "unreal/SeaplaneVR/Source/SeaplaneVR/Private/Diagnostics/SeaplaneNullModeSubsystem.cpp"


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def observable_eligibility(row):
    """Matches four accessible IsRendered terms; registration is deliberately absent."""
    values = {"visible": True, "hidden_in_game": False, "owner_hidden": False,
              "render_in_main_pass": True}
    excluded = [key for key, wanted in values.items() if row.get(key) is not None and row[key] != wanted]
    unknown = [key for key in values if row.get(key) is None]
    return (False if excluded else None if unknown else True), excluded, unknown


def scope_summary(rows, mode):
    paths = mode["material_paths"]
    require(len(paths) == len(set(paths)) and paths, "exact unique nonempty material scope required")
    candidates, excluded, uncertain, mixed, seen = [], [], [], [], set()
    for row in rows:
        materials = row["material_paths"]
        matching = [i for i, path in enumerate(materials) if path in paths]
        if not matching:
            if None in materials:
                uncertain.append(row["component"])
            continue
        eligible, _, unknown = observable_eligibility(row)
        if eligible is False:
            excluded.append(row["component"])
        elif eligible is None or None in materials:
            uncertain.append(row["component"])
        else:
            candidates.append(row["component"])
            seen.update(materials[i] for i in matching)
            if any(path and path not in paths for path in materials):
                mixed.append(row["component"])
    return {"configured_expected_components": mode["expected_components"],
            "configured_material_paths": paths, "observable_candidate_components": candidates,
            "observable_candidate_count": len(candidates), "known_excluded_components": excluded,
            "unknown_observable_components": sorted(set(uncertain)),
            "candidate_material_paths": sorted(seen), "paths_without_observable_candidate": sorted(set(paths) - seen),
            "water_hide_mixed_material_components": mixed, "registration_verified": False,
            "native_scope_pass": None}


def collect(unreal, world):
    editor = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    editor_actors = list(editor.get_all_level_actors())
    editor_paths = {actor.get_path_name() for actor in editor_actors}
    # GetAllLevelActors filters out noneditable/outliner-hidden/transient actors.
    # Supplement it with the exposed native TActorIterator-based gameplay query.
    enumeration_errors = []
    actors = {actor.get_path_name(): actor for actor in editor_actors}
    try:
        iterator_actors = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)
        actors.update({actor.get_path_name(): actor for actor in iterator_actors})
    except Exception as error:
        enumeration_errors.append("runtime actor-query supplement unavailable: " + str(error))
    rows = {}
    for actor_path, actor in sorted(actors.items()):
        try:
            components = actor.get_components_by_class(unreal.PrimitiveComponent)
        except Exception as error:
            enumeration_errors.append(actor_path + ": " + str(error))
            continue
        for component in components:
            if not unreal.SystemLibrary.is_valid(component):
                continue
            errors = []

            def read(name, getter):
                try:
                    return getter()
                except Exception as error:
                    errors.append(name + ": " + str(error))
                    return None

            row = {"actor": actor_path, "actor_label": read("actor_label", actor.get_actor_label),
                   "component": component.get_path_name(), "component_class": component.get_class().get_name(),
                   "in_get_all_level_actors": actor_path in editor_paths,
                   "visible": read("visible", lambda: bool(component.get_editor_property("visible"))),
                   "hidden_in_game": read("hidden_in_game", lambda: bool(component.get_editor_property("hidden_in_game"))),
                   "owner_hidden": read("owner_hidden", lambda: bool(actor.get_editor_property("hidden"))),
                   "render_in_main_pass": read("render_in_main_pass", lambda: bool(component.get_editor_property("render_in_main_pass"))),
                   "registered": None, "registration_observation": "not exposed to Python; native diagnostic validates",
                   "simulating_physics": read("simulating_physics", component.is_simulating_physics),
                   "collision_enabled": read("collision_enabled", lambda: str(component.get_collision_enabled())),
                   "mesh_path": "", "instance_count": 0}
            if isinstance(component, unreal.StaticMeshComponent):
                mesh = read("static_mesh", lambda: component.get_editor_property("static_mesh"))
                row["mesh_path"] = mesh.get_path_name() if mesh else ""
            if isinstance(component, unreal.InstancedStaticMeshComponent):
                row["instance_count"] = read("instance_count", component.get_instance_count)
            count = read("material_count", component.get_num_materials)
            materials = []
            for slot in range(count or 0):
                material = read("material_" + str(slot), lambda: component.get_material(slot))
                materials.append(material.get_path_name() if material else None if errors and errors[-1].startswith("material_" + str(slot) + ":") else "")
            row["material_paths"] = materials if count is not None else [None]
            eligible, excluded, unknown = observable_eligibility(row)
            row.update(observable_render_eligible=eligible, known_exclusion_fields=excluded,
                       unknown_predicate_fields=unknown + ["registered"], observation_errors=errors)
            previous = rows.get(row["component"])
            require(previous is None or previous == row, "duplicate component path disagrees")
            rows[row["component"]] = row
    return {"editor_actor_paths": sorted(editor_paths), "all_observed_actor_paths": sorted(actors),
            "enumeration_errors": enumeration_errors, "components": [rows[key] for key in sorted(rows)]}


def main(run_id=None):
    import unreal
    run_id = run_id or os.environ.get("SEAPLANE_WATER_SCOPE_RUN_ID", "")
    require(isinstance(run_id, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", run_id), "explicit safe run ID required")
    output = Path(os.environ.get("SEAPLANE_WATER_SCOPE_EVIDENCE", str(ROOT / "gates" / ("water-scope-" + run_id + ".json")))).resolve()
    require(output.is_relative_to((ROOT / "gates").resolve()) and not output.exists(), "fresh receipt beneath gates required")
    evidence = {"ok": False, "result": "FAIL", "status": "FAIL", "acceptance_eligible": False, "run_id": run_id}
    try:
        require(unreal.is_editor(), "editor required")
        actual = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).resolve()
        require(actual == PROJECT.resolve(), "wrong loaded project")
        subsystem = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
        require(subsystem.get_game_world() is None, "stop PIE before scope audit")
        world = subsystem.get_editor_world()
        require(world and world.get_outermost().get_path_name() == MAP, "fixed L_Island must already be loaded")

        def scene():
            dirty = list(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()) + list(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
            actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
            return {"world": world.get_path_name(), "map": world.get_outermost().get_path_name(),
                    "dirty_packages": sorted({p.get_path_name() for p in dirty}),
                    "selected_actors": sorted(a.get_path_name() for a in actors.get_selected_level_actors())}

        before = scene()
        require(not before["dirty_packages"], "resolve dirty packages before binding saved-map scope")
        config = load(CONFIG)["diagnostics"]["null_modes"]
        require(config["expected_map"] == MAP, "diagnostic map contract differs")
        audit = (ROOT / config["scope_audit"]).resolve()
        require(audit.is_relative_to(ROOT.resolve()) and audit.is_file(), "referenced scope audit unavailable")
        sources = [Path(__file__), CONFIG, RUNTIME, PROJECT / "Content/SeaplaneVR/Maps/L_Island.umap", audit]
        paths = sorted(set(config["modes"]["water_hidden"]["material_paths"] + config["modes"]["flat_water"]["material_paths"]))
        for path in paths:
            require(re.fullmatch(r"/Game/[A-Za-z0-9_/]+\.[A-Za-z0-9_]+", path), "unsafe material identity")
            sources.append(PROJECT / "Content" / (path.split(".")[0].removeprefix("/Game/") + ".uasset"))
        hashes = {str(path.relative_to(ROOT)): sha(path) for path in sources}
        observed = collect(unreal, world)
        summaries = {mode: scope_summary(observed["components"], config["modes"][mode]) for mode in ("water_hidden", "flat_water")}
        materials = sorted({p for row in observed["components"] for p in row["material_paths"] if p})
        # The complete index lets reviewers find additional consumers without
        # treating substring/name heuristics as authorization for a null effect.
        index = {p: [row["component"] for row in observed["components"] if p in row["material_paths"]] for p in materials}
        after = scene()
        require(before == after and observed == collect(unreal, world), "world observations changed during read-only audit")
        require(hashes == {str(path.relative_to(ROOT)): sha(path) for path in sources}, "bound source/config/map/material bytes changed")
        evidence.update(ok=True, result="PASS", status="OBSERVABLE_WATER_SCOPE_AUDIT_COMPLETE", expected_map=MAP,
                        engine_version=str(unreal.SystemLibrary.get_engine_version()), before=before, after=after,
                        input_sha256=hashes, configured_scope_audit_sha256=config["scope_audit_sha256"],
                        configured_scope_audit_hash_matches=sha(audit).lower() == config["scope_audit_sha256"].lower(),
                        observation=observed, scopes=summaries, material_consumer_index=index,
                        registration_verified=False, native_scope_pass=None,
                        limitations=["Only exposed predicate fields are observed; IsRegistered remains unknown.",
                                     "Collection PASS does not assert configured scope PASS or authorize a count change.",
                                     "Next native NullModeSubsystem capture must validate exact counts, material coverage and effects before mutation."])
    except Exception as error:
        evidence.update(error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes((json.dumps(evidence, indent=2, sort_keys=True, allow_nan=False) + "\n").encode())
    return evidence


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
