"""MCP-only authoring of the recovered L1 visual Blueprint for the Journey actor.

This creates a visual assembly, preserving source pivots and parenting. It does not
authorize boarding, change the map, assign collision, or claim runtime acceptance.
"""
from pathlib import Path
import hashlib
import importlib.util
import json
import os
import traceback
import unreal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEST = "/Game/SeaplaneVR/Aircraft/Journey"
NAME = "BP_S21_Journey"
PATH = DEST + "/" + NAME
EVIDENCE = Path(os.environ.get("SEAPLANE_JOURNEY_VISUAL_EVIDENCE", ROOT / "gates/journey_visual.json"))
TAG = "seaplane-part:"


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def load_importer():
    spec = importlib.util.spec_from_file_location("journey_l1_readback", HERE / "import_s21_l1.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def subobjects(subsystem, blueprint):
    library = unreal.SubobjectDataBlueprintFunctionLibrary
    rows = []
    seen_objects = set()
    for handle in subsystem.k2_gather_subobject_data_for_blueprint(blueprint):
        data = library.get_data(handle)
        obj = library.get_object_for_blueprint(data, blueprint)
        # UE's ActorTools uses the same deduplication: SDS can expose more than
        # one handle for the same component template after Blueprint compilation.
        # Distinct components with duplicate canonical tags are still rejected.
        if obj:
            identity = obj.get_path_name()
            if identity in seen_objects:
                continue
            seen_objects.add(identity)
        rows.append((handle, data, obj))
    return rows


def tagged_components(subsystem, blueprint):
    result = {}
    for handle, data, obj in subobjects(subsystem, blueprint):
        if not isinstance(obj, unreal.StaticMeshComponent):
            continue
        tags = [str(t) for t in obj.get_editor_property("component_tags") if str(t).startswith(TAG)]
        if not tags:
            continue
        require(len(tags) == 1 and tags[0][len(TAG):] not in result, "ambiguous visual part tags")
        result[tags[0][len(TAG):]] = (handle, data, obj)
    return result


def expected_location(profile, name):
    identity = profile["identities"][name]
    return identity["local_origin_cm"] if identity["parent"] in profile["meshes"] else identity["world_origin_cm"]


def verify(subsystem, blueprint, profile, assets):
    require(isinstance(blueprint, unreal.Blueprint) and blueprint.get_blueprint_parent_class()
            == unreal.SeaplaneJourneyAircraft.static_class(), "wrong Journey Blueprint parent")
    parts = tagged_components(subsystem, blueprint)
    require(set(parts) == set(profile["meshes"]), "expected exact 28 tagged visual components")
    rows = {}
    library = unreal.SubobjectDataBlueprintFunctionLibrary
    roots = [(handle, obj) for handle, data, obj in subobjects(subsystem, blueprint)
             if obj and obj.get_name() == "PhysicsBody"]
    require(len(roots) == 1, "expected one native PhysicsBody")
    presenters = [obj for handle, data, obj in subobjects(subsystem, blueprint)
                  if isinstance(obj, unreal.SeaplaneAircraftPresentationComponent)]
    require(len(presenters) == 1, "expected one native aircraft presentation component")
    require(presenters[0].get_editor_property("stick_travel_cm") == 12.0
            and presenters[0].get_editor_property("throttle_travel_cm") == 18.0,
            "presentation and hand travel contracts differ")
    for name, (handle, data, component) in parts.items():
        require(component.get_editor_property("static_mesh") == assets[name], name + " wrong mesh")
        require(component.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION, name + " visual collision enabled")
        require(not component.get_editor_property("body_instance").get_editor_property("auto_weld"), name + " visual auto-weld enabled")
        require(not component.get_editor_property("body_instance").get_editor_property("simulate_physics"), name + " visual simulation enabled")
        require(component.get_editor_property("mobility") == unreal.ComponentMobility.MOVABLE, name + " visual not movable")
        require(not component.get_editor_property("generate_overlap_events"), name + " visual overlaps enabled")
        location = component.get_editor_property("relative_location")
        actual = [location.x, location.y, location.z]
        require(max(abs(a-b) for a,b in zip(actual, expected_location(profile, name))) < 0.001, name + " pivot changed")
        scale = component.get_editor_property("relative_scale3d")
        require([scale.x, scale.y, scale.z] == [1,1,1], name + " nonunit visual scale")
        rotation = component.get_editor_property("relative_rotation")
        require(max(abs(rotation.pitch), abs(rotation.yaw), abs(rotation.roll)) < 0.001, name + " rest rotation changed")
        parent_name = profile["identities"][name]["parent"]
        parent = parts[parent_name][2] if parent_name in parts else roots[0][1]
        parent_data = library.get_data(library.get_parent_handle(data))
        actual_parent = library.get_object_for_blueprint(parent_data, blueprint)
        require(actual_parent == parent, name + " source parent changed")
        require(bool(component.get_editor_property("visible")) == (name != "PropDisc"), name + " unexpected visibility")
        require(bool(component.get_editor_property("hidden_in_game")) == (name == "PropDisc"), name + " unexpected game visibility")
        rows[name] = {"asset": assets[name].get_path_name(), "location_cm": actual, "parent": parent_name,
                      "collision": "NoCollision", "prop_disc_hidden": name == "PropDisc"}
    return rows


def main():
    evidence = {"ok": False, "result": "FAIL", "acceptance_eligible": False, "blueprint": PATH,
                "limits": ["Visual assembly and opt-in presentation only; traversal collider, reviewed anchors, data and scene remain separate.",
                           "No boarding, draw-call, flight, PSVR2 or visual-quality acceptance."]}
    try:
        importer = load_importer()
        contract = importer.contract
        profile = contract.validated_profile(importer.SOURCE, importer.PROFILE)
        raw_assets, inventory = importer.common.asset_inventory()
        assets = importer.canonical_meshes(raw_assets, profile)
        required_metadata = {"SeaplaneVR.ImportSchema": contract.PROFILE_ID,
                             "SeaplaneVR.ImportContractSha256": contract.sha(importer.PROFILE),
                             "SeaplaneVR.SourceFbxSha256": contract.sha(importer.common.FBX),
                             "SeaplaneVR.SourceReportSha256": contract.sha(importer.SOURCE / profile["sidecar"])}
        evidence["source_verification"] = importer.verify(assets, inventory, profile, required_metadata)
        subsystem = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        require(subsystem is not None, "SubobjectDataSubsystem unavailable")
        exists = unreal.EditorAssetLibrary.does_asset_exist(PATH)
        if exists:
            blueprint = unreal.load_asset(PATH)
            evidence["action"] = "audit_existing"
        else:
            require(hasattr(unreal, "SeaplaneJourneyAircraft"), "Build the integrated Journey runtime first")
            require(hasattr(unreal, "SeaplaneAircraftPresentationComponent"), "Build the integrated presentation component first")
            factory = unreal.BlueprintFactory()
            factory.set_editor_property("parent_class", unreal.SeaplaneJourneyAircraft)
            blueprint = unreal.AssetToolsHelpers.get_asset_tools().create_asset(NAME, DEST, unreal.Blueprint, factory)
            require(blueprint is not None, "Blueprint creation failed")
            roots = [(handle, obj) for handle, data, obj in subobjects(subsystem, blueprint)
                     if obj and obj.get_name() == "PhysicsBody"]
            require(len(roots) == 1, "new Blueprint has no unique native PhysicsBody")
            handles = {}
            pending = set(profile["meshes"])
            while pending:
                ready = sorted(name for name in pending if profile["identities"][name]["parent"] not in pending)
                require(ready, "cyclic visual parent graph")
                for name in ready:
                    parent_name = profile["identities"][name]["parent"]
                    parameters = unreal.AddNewSubobjectParams(parent_handle=handles.get(parent_name, roots[0][0]),
                        new_class=unreal.StaticMeshComponent, blueprint_context=blueprint)
                    handle, error = subsystem.add_new_subobject(parameters)
                    require(unreal.SubobjectDataBlueprintFunctionLibrary.is_handle_valid(handle), name + " add failed: " + str(error))
                    require(subsystem.rename_subobject(handle, name), name + " rename failed")
                    data = unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle)
                    component = unreal.SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint(data, blueprint)
                    require(isinstance(component, unreal.StaticMeshComponent), name + " template unavailable")
                    require(component.set_static_mesh(assets[name]), name + " mesh assignment failed")
                    component.set_editor_property("component_tags", [unreal.Name(TAG + name)])
                    component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
                    component.set_editor_property("relative_location", unreal.Vector(*expected_location(profile, name)))
                    component.set_editor_property("relative_rotation", unreal.Rotator(0,0,0))
                    component.set_editor_property("relative_scale3d", unreal.Vector(1,1,1))
                    component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
                    body = component.get_editor_property("body_instance")
                    body.set_editor_property("auto_weld", False)
                    body.set_editor_property("simulate_physics", False)
                    component.set_editor_property("body_instance", body)
                    component.set_editor_property("generate_overlap_events", False)
                    component.set_editor_property("visible", name != "PropDisc")
                    component.set_editor_property("hidden_in_game", name == "PropDisc")
                    handles[name] = handle
                    pending.remove(name)
            parameters = unreal.AddNewSubobjectParams(parent_handle=roots[0][0],
                new_class=unreal.SeaplaneAircraftPresentationComponent, blueprint_context=blueprint)
            presenter_handle, presenter_error = subsystem.add_new_subobject(parameters)
            require(unreal.SubobjectDataBlueprintFunctionLibrary.is_handle_valid(presenter_handle),
                    "Presentation add failed: " + str(presenter_error))
            require(subsystem.rename_subobject(presenter_handle, "AircraftPresentation"), "Presentation rename failed")
            require(unreal.BlueprintEditorLibrary.compile_blueprint(blueprint), "Journey visual Blueprint compile failed")
            evidence["action"] = "created"
        evidence["components"] = verify(subsystem, blueprint, profile, assets)
        if not exists:
            require(unreal.EditorAssetLibrary.save_loaded_asset(blueprint, False), "Blueprint save failed")
        package = ROOT / "unreal/SeaplaneVR/Content/SeaplaneVR/Aircraft/Journey" / (NAME + ".uasset")
        require(package.is_file(), "Blueprint package was not persisted")
        evidence.update(ok=True, result="PASS", package_sha256=hashlib.sha256(package.read_bytes()).hexdigest())
    except Exception as error:
        evidence.update(error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
        EVIDENCE.write_bytes((json.dumps(evidence, indent=2) + "\n").encode())


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
