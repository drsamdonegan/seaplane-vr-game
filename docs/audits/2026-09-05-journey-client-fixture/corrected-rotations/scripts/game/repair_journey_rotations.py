"""Fixed in-place migration of two archived pitch90-as-yaw90 map defects.

Fixture Start also gains the independently measured 2cm contact margin.
No spawning, retirement, import, data/Blueprint edit or runtime PASS.
"""
from copy import deepcopy
from pathlib import Path
import importlib.util
import os
import traceback

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
FIXTURE = "/Game/SeaplaneVR/Maps/L_JourneyClientFixture"
PRODUCTION = "/Game/SeaplaneVR/Maps/L_IslandJourney_V1"
BAD_MAP = {"FIXTURE": "b5837cf3d802f423183484ee77339d58ca4cb58b9c1bec2fcda64c6dd0cf868d",
           "PRODUCTION": "a79d9cf598b0cda3265b6681d7f1c7f396b0d4582bfd46eef59016855391c8dc"}
ARCHIVES = {
    "FIXTURE": ("docs/audits/2026-09-05-journey-client-fixture/repaired-save-reopen",
        "61adb66f5bd2c979c3bc6f05e2d30d9f238cdf457364398093f573da297b0d59",
        "gates/mcp/p1j-repaired-fixture-fresh-audit-1/builder.json"),
    "PRODUCTION": ("docs/audits/2026-09-05-navigation-scene/failed-assembly-1",
        "31c2cf27926bc168cf16251df4a33d5ab6d176783623d99ad2b9f98789cea1fd",
        "gates/mcp/navigation-world-assemble-1/builder.json")}


def module(name):
    spec = importlib.util.spec_from_file_location("_rotation_repair_" + name, HERE / (name + ".py"))
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


C = module("navigation_scene_contract")
M = module("journey_pose_math")


def archive(root, target):
    """Check every immutable archived byte, including the saved bad map."""
    folder_name, digest, builder_name = ARCHIVES[target]
    folder = (Path(root) / folder_name).resolve()
    path = folder / "manifest.json"
    C.require(C.sha(path) == digest, "Exact rotation failure archive manifest differs")
    manifest = C.load(path)
    C.require(manifest["acceptance_eligible"] is False, "Archive cannot claim game acceptance")
    bindings, payloads = {str(path): digest}, {}
    for row in manifest["payloads"]:
        file = (folder / row["archive"]).resolve()
        C.require(file.is_relative_to(folder) and row["source"] not in payloads, "Archive path/identity differs")
        C.require(file.stat().st_size == row["bytes"] and C.sha(file) == row["sha256"], "Archived payload changed")
        bindings[str(file)] = row["sha256"]
        payloads[row["source"]] = file
    map_name = FIXTURE if target == "FIXTURE" else PRODUCTION
    map_relative = "unreal/SeaplaneVR/Content/" + map_name[6:] + ".umap"
    C.require(C.sha(payloads[map_relative]) == BAD_MAP[target], "Archive is not the exact saved bad map")
    builder = C.load(payloads[builder_name])
    if target == "PRODUCTION":
        C.require(builder["ok"] is False and builder["stage"] == "ASSEMBLE"
            and builder["mutation_started"] is True and len(builder["retired_actor_paths"]) == 137
            and "PlayerStart_0.world_transform[4]" in builder["error"], "Wrong saved production failure")
    else:
        C.require(builder["ok"] is True and builder["mode"] == "AUDIT"
            and builder["map_sha256"] == BAD_MAP[target], "Wrong historical fixture archive")
    return builder, bindings


def legacy_profile(profile):
    """Only the demonstrated permutation of two semantic yaw90 poses is admitted."""
    value = deepcopy(profile)
    margin = value.pop("player_start_clearance", None)
    if margin is not None:
        C.require(margin["runtime_offset_cm"] == [0.,0.,2.], "Only the measured fixture margin can migrate")
        value["player_start_world"]["location_cm"] = list(margin["source_location_cm"])
    for field in ("aircraft_world", "player_start_world"):
        C.require(profile[field]["rotation_deg"] == [0, 90, 0], "Only the exact yaw90 defect is migratable")
        value[field]["rotation_deg"] = [90, 0, 0]
    return value


def previous(root, run_id, target, map_sha, pid):
    path = Path(root) / "gates/mcp" / C.safe_id(run_id) / "builder.json"
    value = C.load(path)
    C.require(value.get("schema") == "journey-rotation-repair-v1" and value.get("ok") is True
        and value.get("result") == "PASS" and value.get("target") == target and value.get("mode") == "REPAIR"
        and value.get("rotation_contract") == M.CONTRACT and value.get("acceptance_eligible") is False
        and value.get("map_sha256") == map_sha and value.get("before_map_sha256") == BAD_MAP[target]
        and value.get("pid") != pid and value.get("run_id") == run_id, "Exact successful repair and fresh PID required")
    return value, {str(path): C.sha(path)}


def preserved_state(unreal, N, selected, margin_start, identity_tags):
    """All actors/components persist; ignore only the two intentional rigid rotations.

    The selected roots' translation/scale and every child local transform remain
    measured. Other world transforms, materials, collision and actual lights remain.
    Full fixture/production validators additionally prove semantic runtime fields.
    """
    all_actors, editable = N.actors(unreal)
    result = {}
    for path, actor in all_actors.items():
        parts = N.components(actor)
        row = {"label": actor.get_actor_label(), "class": actor.get_class().get_path_name(),
            "tags": sorted(str(v) for v in actor.get_editor_property("tags")), "hidden": bool(actor.get_editor_property("hidden")),
            "editable": path in editable, "transform": N.A.transform(actor.get_actor_transform()), "components": {}}
        if path in selected: row["transform"][3:7] = ["intentional_rotation"] * 4
        if path == margin_start: row["transform"][2] = "intentional_measured_2cm_margin"
        row["tags"] = ["intentional_authored_identity" if t in identity_tags else t for t in row["tags"]]
        for key, component in parts.items():
            expectation = {"instance_settings": {}}
            if isinstance(component, unreal.LightComponent):
                expectation["lighting_settings"] = ["intensity", "light_color"]
            value = N.observe_component(unreal, component, {"hidden": row["hidden"]}, expectation)
            if path in selected and isinstance(component, unreal.SceneComponent):
                # World translations of descendants rotate with their owner.
                value.pop("world_transform", None)
                if component.get_attach_parent() is None:
                    value["relative_transform"][3:7] = ["intentional_rotation"] * 4
                    if path == margin_start: value["relative_transform"][2] = "intentional_measured_2cm_margin"
            row["components"][key] = value
        result[path] = row
    return result


def main(target=None, mode=None, run_id=None, previous_run_id=None, fixture_run_id=None):
    import unreal
    target = target or os.environ.get("SEAPLANE_ROTATION_TARGET", "")
    mode = mode or os.environ.get("SEAPLANE_ROTATION_MODE", "")
    run_id = C.safe_id(run_id or os.environ.get("SEAPLANE_ROTATION_RUN_ID", ""))
    previous_run_id = previous_run_id or os.environ.get("SEAPLANE_ROTATION_PREVIOUS_RUN_ID", "")
    fixture_run_id = fixture_run_id or os.environ.get("SEAPLANE_ROTATION_FIXTURE_RUN_ID", "")
    C.require(target in BAD_MAP and mode in ("REPAIR", "AUDIT"), "Explicit fixed target/mode required")
    C.require((mode == "AUDIT") == bool(previous_run_id), "Only AUDIT requires a repair predecessor")
    C.require((target == "PRODUCTION") == bool(fixture_run_id), "Only production requires the corrected fixture audit")
    output = Path(os.environ.get("SEAPLANE_ROTATION_EVIDENCE", str(ROOT / "gates/mcp" / run_id / "builder.json"))).resolve()
    C.require(output == (ROOT / "gates/mcp" / run_id / "builder.json").resolve() and not output.exists(), "Fresh fixed receipt required")
    destination = FIXTURE if target == "FIXTURE" else PRODUCTION
    report = {"schema": "journey-rotation-repair-v1", "target": target, "mode": mode, "run_id": run_id,
        "pid": os.getpid(), "ok": False, "result": "FAIL", "acceptance_eligible": False, "mutation_started": False,
        "rotation_contract": M.CONTRACT, "map": destination, "created_or_retired_actors": 0,
        "limits": ["Only archived pose repair and editor persistence; no client contact, boarding, flight, PSVR2 or visual acceptance.",
                   "Fixture Start alone gains the measured2cm margin; production shore/light/other positions remain unchanged."]}
    try:
        N = module("make_navigation_scene")
        N.clean(unreal)
        C.require(N.world(unreal).get_outermost().get_path_name() == destination, "Load the exact clean target map first")
        C.require(Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).resolve() == N.PROJECT.resolve(), "Wrong project")
        original, bindings = archive(ROOT, target)
        map_file = C.package_file(ROOT, destination)
        before_map = C.sha(map_file)
        report["before_map_sha256"] = before_map
        if mode == "REPAIR": C.require(before_map == BAD_MAP[target], "Only the exact archived saved bad map may be repaired")
        else:
            prior, pins = previous(ROOT, previous_run_id, target, before_map, os.getpid())
            bindings.update(pins)
            N.verify_source_bytes(prior["input_sha256"])
            report["repair_predecessor_run_id"] = previous_run_id
        F = N.module("make_journey_client_fixture")
        F.PROFILE, F.MODE = ROOT / "gates/journey-fixture-bindings-v2.json", "AUDIT"
        if target == "FIXTURE":
            report["fixture_prerequisites"] = {}
            p, level, _, _, _ = F.preflight(report["fixture_prerequisites"])
            report["authored_sha256"] = report["fixture_prerequisites"]["profile_sha256"]
            intended_legacy = legacy_profile(p)
            for field in ("aircraft_world","player_start_world"): intended_legacy[field]["rotation_deg"] = [0,90,0]
            C.equal(F.identity.authored(intended_legacy, report["fixture_prerequisites"]["defaults"]),
                    F.identity.authored(original["derived_profile"], original["defaults"]), "Retained fixture intended semantics")
            old_identity, prefix = original["profile_sha256"], "journey-authored:"
            bindings.update(p["frozen_files"])
            bindings.update({str(C.package_file(ROOT, n)): h for n,h in p["frozen_assets"].items()})
            def verify(profile, before=False):
                evidence = deepcopy(report["fixture_prerequisites"])
                if before: evidence["profile_sha256"] = old_identity
                F.verify_scene(profile, evidence)
                evidence["legacy_rotation_precondition_only"] = before
                return evidence
        else:
            observed, plan, F, p, _, traversal, data, meshes, materials, inputs = N.preflight(unreal, fixture_run_id, report)
            bindings.update(inputs)
            expected_identity = deepcopy(original["authored_identity"])
            expected_identity["fixture_authored_sha256"] = report["fixture_prerequisites"]["profile_sha256"]
            C.equal(report["authored_identity"], expected_identity, "Only the corrected prerequisite fixture identity may advance")
            old_identity, prefix = original["authored_sha256"], "navscene-authored:"
            level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
            def verify(profile, before=False):
                start = [*plan["shore_spawn"]["capsule_center_cm"], *M.quaternion([90,0,0]), 1.,1.,1.] if before else None
                return N.verify_assembled(unreal, observed, plan, F, profile, data, meshes, materials, traversal,
                    old_identity if before else report["authored_sha256"], original["supplemental_preservation"], expected_start_transform=start)
        data_sha = C.sha(C.package_file(ROOT,F.DATA))
        C.require(data_sha == "d4530e1e456abdb29bd7ca310c7543ba85f52968739b30ea4a92f4ce4a17e8a9", "Exact retained aircraft data bytes changed")
        bindings[str(C.package_file(ROOT, F.DATA))] = data_sha
        bindings[str(F.PROFILE)] = C.sha(F.PROFILE)
        for name in ("repair_journey_rotations", "journey_pose_math", "make_navigation_scene", "navigation_scene_contract", "audit_navigation_scene"):
            file = HERE / (name + ".py")
            bindings[str(file)] = C.sha(file)
        for package in (C.SOURCE, FIXTURE, PRODUCTION):
            if package != destination:
                file = C.package_file(ROOT, package)
                bindings[str(file)] = C.sha(file)
        report["input_sha256"] = bindings
        all_actors, editable = N.actors(unreal)
        planes = [a for a in all_actors.values() if isinstance(a, unreal.SeaplaneJourneyAircraft)]
        starts = [a for a in all_actors.values() if isinstance(a, unreal.PlayerStart)]
        C.require(len(planes) == len(starts) == 1, "Exact existing one aircraft and one Start required")
        aircraft, start = planes[0], starts[0]
        selected = {aircraft.get_path_name(), start.get_path_name()}
        if target == "FIXTURE":
            C.require(len(editable) == 6 and aircraft.get_actor_label() == "JourneyClientAircraft"
                      and start.get_actor_label() == "JourneyClientStart", "Exact six-actor fixture scope required")
        else:
            C.require(start.get_path_name() == C.remap(C.START) and str(aircraft.get_editor_property("tags")[0]) == "navruntime:aircraft",
                      "Exact production target identities required")
        desired = {aircraft.get_path_name(): p["aircraft_world"], start.get_path_name(): p["player_start_world"]}
        if target == "PRODUCTION":
            desired[start.get_path_name()] = {"location_cm": plan["shore_spawn"]["capsule_center_cm"], "rotation_deg": [0,plan["shore_spawn"]["yaw_deg"],0]}
        margin_start = start.get_path_name() if target == "FIXTURE" else None
        identity_tags = {prefix+old_identity, prefix+report["authored_sha256"]}
        frozen_state = preserved_state(unreal, N, selected, margin_start, identity_tags)
        report["preserved_observable_state_sha256"] = C.digest(frozen_state)
        if mode == "REPAIR":
            report["before_scene"] = verify(legacy_profile(p), True)
            before_desired = deepcopy(desired)
            if target == "FIXTURE": before_desired[start.get_path_name()]["location_cm"] = list(p["player_start_clearance"]["source_location_cm"])
            report["before_orientation"] = {a.get_path_name(): F.require_pose(a.get_actor_transform(),
                {"location_cm":before_desired[a.get_path_name()]["location_cm"],"rotation_deg":[90,0,0]}, "Exact archived bad actor") for a in (aircraft,start)}
            N.clean(unreal)
            N.verify_source_bytes(bindings)
            C.require(C.sha(map_file) == BAD_MAP[target], "Target map changed before mutation")
            report["mutation_started"] = True
            for actor in (aircraft, start):
                # Do not set actor editor properties or reconstruct SCS; only its
                # rigid rotation changes. Location and scale are checked below.
                C.require(actor.set_actor_rotation(unreal.Rotator(pitch=0, yaw=90, roll=0), True), "Actor rotation setter failed")
            if target == "FIXTURE":
                C.require(start.set_actor_transform(F.pose(desired[start.get_path_name()]), False, True), "Measured fixture Start margin setter failed")
            settings = N.world(unreal).get_world_settings()
            tags = [str(t) for t in settings.get_editor_property("tags")]
            C.require([t for t in tags if t.startswith(prefix)] == [prefix+old_identity], "Exact old authored identity tag required")
            settings.set_editor_property("tags", [unreal.Name(prefix+report["authored_sha256"] if t == prefix+old_identity else t) for t in tags])
            report["identity_migration"] = {"before":prefix+old_identity,"after":prefix+report["authored_sha256"]}
            report["before_save_scene"] = verify(p)
            C.equal(preserved_state(unreal,N,selected,margin_start,identity_tags), frozen_state, "Out-of-scope repair state")
            N.verify_source_bytes(bindings)
            C.require(level.save_current_level(), "Corrected existing map save failed")
        C.require(level.load_level(destination), "Corrected saved map reload failed")
        report["scene"] = verify(p)
        current, _ = N.actors(unreal)
        C.require(selected <= current.keys(), "Saved actor identities changed")
        report["orientation_readback"] = {path:F.require_pose(current[path].get_actor_transform(),pose,"Corrected saved actor") for path,pose in desired.items()}
        C.equal(preserved_state(unreal,N,selected,margin_start,identity_tags), frozen_state, "Saved out-of-scope repair state")
        N.clean(unreal)
        N.verify_source_bytes(bindings)
        if mode == "AUDIT": C.require(C.sha(map_file) == before_map, "Read-only AUDIT changed saved bytes")
        report.update(ok=True,result="PASS",map_sha256=C.sha(map_file),
            status="SAVED_WORLD_ROTATIONS_VERIFIED_RUNTIME_PENDING",fresh_process_audit=mode=="AUDIT")
    except Exception as error:
        report.update(error=str(error),traceback=traceback.format_exc(),partial_work_requires_inspection=report["mutation_started"])
        raise
    finally:
        output.parent.mkdir(parents=True,exist_ok=True)
        output.write_bytes(C.encoded(report)+b"\n")
    return report


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
