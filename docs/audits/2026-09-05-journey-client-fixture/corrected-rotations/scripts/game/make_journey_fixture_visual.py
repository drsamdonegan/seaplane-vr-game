"""MCP-only derivative visual BP in Hull frame, preserving baseline/imported assets."""
from pathlib import Path
import hashlib
import importlib.util
import json
import os
import traceback
import unreal

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE="/Game/SeaplaneVR/Aircraft/Journey/BP_S21_Journey"
DEST="/Game/SeaplaneVR/Fixtures/Journey/BP_S21_JourneyFixture"
HULL="/Game/SeaplaneVR/Aircraft/Journey/SM_S21_JourneyHull"
EVIDENCE=Path(os.environ.get("SEAPLANE_JOURNEY_FIXTURE_VISUAL_EVIDENCE",ROOT/"gates/journey_fixture_visual.json"))
MODE=os.environ.get("SEAPLANE_JOURNEY_FIXTURE_VISUAL_MODE","APPLY").upper()


def module(name,file):
    spec=importlib.util.spec_from_file_location(name,HERE/file)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result


def file(package):
    return ROOT/"unreal/SeaplaneVR/Content"/(package[6:]+".uasset")


def verify(subsystem,bp,visual,profile,runtime,meshes,hull):
    require=visual.require
    require(bp.get_blueprint_parent_class()==unreal.SeaplaneJourneyAircraft.static_class(),"fixture must copy the native-parent visual Blueprint")
    parts=visual.tagged_components(subsystem,bp)
    require(set(parts)==set(profile["meshes"]),"expected28 derivative visuals")
    roots=[obj for _,_,obj in visual.subobjects(subsystem,bp) if obj and obj.get_name()=="PhysicsBody"]
    require(len(roots)==1,"one native physics root required")
    presenters=[obj for _,_,obj in visual.subobjects(subsystem,bp) if isinstance(obj,unreal.SeaplaneAircraftPresentationComponent)]
    require(len(presenters)==1,"one presentation component required")
    locations=contract.visual_locations(runtime,profile)
    library=unreal.SubobjectDataBlueprintFunctionLibrary
    rows={}
    for name,(_,data,c) in parts.items():
        require(c.get_editor_property("static_mesh")== (hull if name=="Hull" else meshes[name]),name+" mesh differs")
        loc=c.get_editor_property("relative_location")
        require(max(abs(a-b) for a,b in zip((loc.x,loc.y,loc.z),locations[name]))<.001,name+" converted pivot differs")
        rot=c.get_editor_property("relative_rotation");scale=c.get_editor_property("relative_scale3d")
        require(max(abs(rot.pitch),abs(rot.yaw),abs(rot.roll))<.001 and [scale.x,scale.y,scale.z]==[1,1,1],name+" rotation/scale differs")
        parent_name=profile["identities"][name]["parent"]
        parent=parts[parent_name][2] if parent_name in parts else roots[0]
        require(library.get_object_for_blueprint(library.get_data(library.get_parent_handle(data)),bp)==parent,name+" parent differs")
        require(c.get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION
                and not c.get_editor_property("body_instance").get_editor_property("simulate_physics")
                and not c.get_editor_property("body_instance").get_editor_property("auto_weld"),name+" visual physics enabled")
        require(c.get_editor_property("mobility")==unreal.ComponentMobility.MOVABLE
                and not c.get_editor_property("generate_overlap_events"),name+" mobility/overlap differs")
        require(bool(c.get_editor_property("visible"))==(name!="PropDisc")
                and bool(c.get_editor_property("hidden_in_game"))==(name=="PropDisc"),name+" visibility differs")
        rows[name]={"asset":c.get_editor_property("static_mesh").get_path_name(),"relative_cm":locations[name],"parent":parent_name}
    socket=hull.find_socket(unreal.Name("MooringSocket"))
    require(socket is not None and socket.get_outer()==hull,"actual derivative Hull socket missing")
    loc=socket.get_editor_property("relative_location")
    require(max(abs(a-b) for a,b in zip((loc.x,loc.y,loc.z),runtime["bow_mooring"]["translation_in_physics_cm"]))<.001,
            "Hull-frame bow socket differs from frozen source")
    return rows


contract=module("fixture_visual_boarding_contract","journey_boarding_profile.py")


def main():
    report={"schema":"journey-fixture-visual-v1","result":"FAIL","ok":False,"acceptance_eligible":False,
            "mode":MODE,"destination":DEST,"mutation_started":False,
            "limits":["Derivative visual transforms only; no data, anchors, traversal, level or boarding flags authored.",
                      "Fresh-editor audit, source-bound scene queries, client boarding and PSVR2 remain required."]}
    require=contract.require
    try:
        require(MODE in("APPLY","AUDIT"),"invalid mode")
        require(Path(unreal.Paths.project_dir()).resolve()==(ROOT/"unreal/SeaplaneVR").resolve(),"wrong project")
        require(not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(),"end PIE first")
        require(not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
                and not unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages(),"clean editor required")
        runtime,_,pins=contract.validate()
        visual=module("fixture_baseline_visual","make_journey_aircraft_visual.py")
        importer=visual.load_importer();profile=importer.contract.validated_profile(importer.SOURCE,importer.PROFILE)
        raw,inventory=importer.common.asset_inventory();meshes=importer.canonical_meshes(raw,profile)
        source_metadata={"SeaplaneVR.ImportSchema":importer.contract.PROFILE_ID,
            "SeaplaneVR.ImportContractSha256":contract.sha(importer.PROFILE),
            "SeaplaneVR.SourceFbxSha256":contract.sha(importer.common.FBX),
            "SeaplaneVR.SourceReportSha256":contract.sha(importer.SOURCE/profile["sidecar"])}
        report["original_mesh_readback"]=importer.verify(meshes,inventory,profile,source_metadata)
        base=unreal.load_asset(BASE);hull=unreal.load_asset(HULL)
        require(isinstance(base,unreal.Blueprint) and isinstance(hull,unreal.StaticMesh),"saved base Blueprint and socket Hull required")
        subsystem=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        baseline=visual.verify(subsystem,base,profile,meshes)
        socket_recipe=module("fixture_socket_readback","make_journey_mooring_socket.py")
        require(socket_recipe.mesh_readback(hull,importer.common)==socket_recipe.mesh_readback(meshes["Hull"],importer.common),
                "Hull derivative geometry/material/UCX differs")
        expected=socket_recipe.derive_socket(profile)
        sockets=socket_recipe.socket_rows(hull)
        require(len(sockets)==1 and sockets[0]["name"]==expected["name"] and sockets[0]["tag"]==expected["tag"],"source-derived socket inventory missing")
        for key in ("location_cm","rotation_deg","scale"):
            require(max(abs(a-b) for a,b in zip(sockets[0][key],expected[key]))<.00001,"socket transform differs")
        protected={str(p.relative_to(ROOT)):contract.sha(p) for p in [file(BASE),file(HULL)]}
        production=ROOT/"unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_Island.umap"
        if production.is_file():protected[str(production.relative_to(ROOT))]=contract.sha(production)
        old_l1=importer.common.file_inventory();require(len(old_l1)==32,"expected32 savedL1packages")
        paths=[Path(__file__),HERE/"journey_boarding_profile.py",HERE/"make_journey_aircraft_visual.py",HERE/"make_journey_mooring_socket.py",importer.PROFILE,contract.EXPECTATIONS]
        sources={str(p.relative_to(ROOT)):contract.sha(p) for p in paths}
        sources.update({str((contract.SOURCE/p).relative_to(ROOT)):v for p,v in pins.items()})
        metadata={"SeaplaneVR.FixtureVisualSchema":"journey-fixture-visual-v1","SeaplaneVR.FixtureVisualRuntimeProfileSha256":contract.RUNTIME_SHA,
                  "SeaplaneVR.FixtureVisualInputsSha256":hashlib.sha256(json.dumps(sources,sort_keys=True).encode()).hexdigest(),
                  "SeaplaneVR.FixtureVisualBasePackageSha256":contract.sha(file(BASE))}
        existed=unreal.EditorAssetLibrary.does_asset_exist(DEST)
        require(existed==file(DEST).is_file(),"partial derivative registry/disk mismatch")
        before=contract.sha(file(DEST)) if existed else None
        report.update(source_hashes=sources,protected_before=protected,original_l1_before=old_l1,
                      runtime_profile_sha256=contract.RUNTIME_SHA,visual_relative_cm=contract.visual_locations(runtime,profile))
        if existed:
            bp=unreal.load_asset(DEST)
            require(importer.common.mesh_has_current_metadata(bp,metadata),"existing derivative provenance differs")
        else:
            require(MODE=="APPLY","fixture derivative absent in AUDIT")
            report["mutation_started"]=True
            bp=unreal.EditorAssetLibrary.duplicate_asset(BASE,DEST)
            require(isinstance(bp,unreal.Blueprint),"Blueprint copy failed")
            locations=contract.visual_locations(runtime,profile)
            for name,(_,_,component) in visual.tagged_components(subsystem,bp).items():
                require(component.get_path_name().startswith(DEST),"refusing to modify an inherited/original component template")
                component.set_editor_property("relative_location",unreal.Vector(*locations[name]))
                if name=="Hull":require(component.set_static_mesh(hull),"socketHull assignment failed")
            require(unreal.BlueprintEditorLibrary.compile_blueprint(bp),"fixture derivative compile failed")
            verify(subsystem,bp,visual,profile,runtime,meshes,hull)
            for key,value in metadata.items():unreal.EditorAssetLibrary.set_metadata_tag(bp,key,value)
            require(unreal.EditorAssetLibrary.save_loaded_asset(bp,False),"fixture derivative save failed")
        report["components"]=verify(subsystem,bp,visual,profile,runtime,meshes,hull)
        require(visual.verify(subsystem,base,profile,meshes)==baseline,"original Blueprint readback changed")
        require(importer.common.file_inventory()==old_l1 and protected=={p:contract.sha(ROOT/p) for p in protected},"protected original bytes changed")
        require(sources=={p:contract.sha(ROOT/p) for p in sources},"source changed during operation")
        require(not existed or contract.sha(file(DEST))==before,"AUDIT changed derivative bytes")
        require(not unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
                and not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages(),"unexpected dirty packages remain")
        report.update(result="PASS",ok=True,idempotent_noop=existed,package_sha256=contract.sha(file(DEST)))
    except Exception as error:
        report.update(error=str(error),traceback=traceback.format_exc());raise
    finally:
        EVIDENCE.parent.mkdir(parents=True,exist_ok=True)
        EVIDENCE.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")


if __name__ in("__main__","__seaplane_mcp_builder__"):main()
