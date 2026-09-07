"""Fixed read-only editor probe of the retained repaired fixture's spawn capsule.

Two measurements only: authored position and +2cm. No actor movement/save or gate edit.
"""
from pathlib import Path
import hashlib
import json
import os
import re
import traceback

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "unreal/SeaplaneVR"
MAP = "/Game/SeaplaneVR/Maps/L_JourneyClientFixture"
AUDIT = ROOT / "gates/mcp/p1j-repaired-fixture-fresh-audit-1/builder.json"
AUDIT_SHA = "86e5332c0ac8489c6202f555646f30bfc8a46996721e107bc061de8b1cbb1ff8"
MAP_SHA = "b5837cf3d802f423183484ee77339d58ca4cb58b9c1bec2fcda64c6dd0cf868d"


def require(ok, message):
    if not ok: raise ValueError(message)


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def obj(value):
    return value.get_path_name() if value else None


def xyz(value):
    return [float(value.x),float(value.y),float(value.z)]


def source_geometry(profile, radius=30., halfheight=88.):
    query = [r for r in profile["supports"] if r["role"]=="query"]
    require(len(query)==1 and query[0]["world_pose"]["rotation_deg"]==[0,0,0],"Exact unrotated source Crossarm required")
    q=query[0]
    low,high=[[a+b for a,b in zip(v,q["world_pose"]["location_cm"])] for v in q["bounds_cm"]]
    position=profile["player_start_world"]["location_cm"]
    return {"kind":"ANALYTICAL_SOURCE_PREDICTION_NOT_CLIENT_QUERY", "support_asset":q["asset"],"support_world_bounds_cm":[low,high],
        "capsule_floor_gap_cm":position[2]-halfheight-high[2],
        "minimum_deck_edge_margin_xy_cm":min(min(position[i]-low[i],high[i]-position[i]) for i in (0,1)),
        "radius_cm":radius,"original_query_branch_from_existing_log":"UNKNOWN_SHORT_CIRCUITED_COMBINED_REFUSAL"}


def hit_record(unreal, value):
    # PyGenUtil.cpp PackReturnValues converts bool+OutHit to HitResult or None;
    # it does not return (bool, hit). BreakHitResult is void with18 outputs.
    if value is None: return {"blocking_hit":False,"hit":None}
    require(isinstance(value,unreal.HitResult),"Unexpected native trace result wrapper")
    # HasNativeBreak routes the struct's Python to_tuple() through the native
    # BreakHitResult UFUNCTION; it is not separately exported on GameplayStatics.
    parts = value.to_tuple()
    require(isinstance(parts,tuple) and len(parts)==18,"Installed18-field BreakHitResult contract differs")
    keys = ("blocking_hit","initial_overlap","time","distance_cm","location_cm","impact_point_cm","normal","impact_normal",
            "physical_material","actor","component","hit_bone_name","bone_name","item","element_index","face_index","trace_start_cm","trace_end_cm")
    row = dict(zip(keys,parts))
    for key in ("location_cm","impact_point_cm","normal","impact_normal","trace_start_cm","trace_end_cm"): row[key]=xyz(row[key])
    for key in ("physical_material","actor","component"): row[key]=obj(row[key])
    for key in ("hit_bone_name","bone_name"): row[key]=str(row[key])
    row["serialized_hit_result"] = value.export_text()
    return row


def main(run_id=None):
    import unreal
    run_id = run_id or os.environ.get("SEAPLANE_JOURNEY_SPAWN_PROBE_RUN_ID","")
    require(isinstance(run_id,str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}",run_id),"Explicit safe run ID required")
    output = Path(os.environ.get("SEAPLANE_JOURNEY_SPAWN_PROBE_EVIDENCE", str(ROOT/"gates/mcp"/run_id/"builder.json"))).resolve()
    require(output == (ROOT/"gates/mcp"/run_id/"builder.json").resolve() and not output.exists(),"Fresh fixed receipt required")
    report = {"schema":"journey-spawn-editor-probe-v1","run_id":run_id,"ok":False,"result":"FAIL","acceptance_eligible":False,
        "map":MAP,"pid":os.getpid(),"mutation":False,"original_predicate_changed":False}
    try:
        require(Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).resolve()==PROJECT.resolve(),"Wrong project")
        editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
        world = editor.get_editor_world()
        require(world and world.get_outermost().get_path_name()==MAP and editor.get_game_world() is None,"Load the exact saved fixture, no PIE")
        def clean():
            require(not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
                    and not unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages(),"Read-only probe requires clean editor")
        clean()
        require(sha(AUDIT)==AUDIT_SHA,"Frozen repaired fixture AUDIT changed")
        audit = json.loads(AUDIT.read_text(encoding="utf-8-sig"))
        require(audit["ok"] is True and audit["result"]=="PASS" and audit["mode"]=="AUDIT" and audit["idempotent_noop"] is True,"Fresh saved AUDIT required")
        profile = audit["derived_profile"]
        map_file = PROJECT/"Content/SeaplaneVR/Maps/L_JourneyClientFixture.umap"
        require(sha(map_file)==MAP_SHA==audit["map_sha256"],"Saved fixture changed")
        sources = [Path(__file__),AUDIT,map_file,PROJECT/"Config/DefaultEngine.ini",PROJECT/"Binaries/Win64/UnrealEditor-SeaplaneVR.dll",
            PROJECT/"Source/SeaplaneVR/Private/Journey/SeaplaneJourneyGameMode.cpp",
            PROJECT/"Source/SeaplaneVR/Private/Journey/VRExplorerCharacter.cpp"]
        bindings={str(p):sha(p) for p in sources}
        for package,expected in profile["frozen_assets"].items():
            file=PROJECT/"Content"/(package[6:]+".uasset")
            require(sha(file)==expected,"Fixture input package differs")
            bindings[str(file)]=expected
        aircraft_data=PROJECT/"Content/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.uasset"
        require(sha(aircraft_data)==audit["data_sha256"],"Fixture aircraft data differs")
        bindings[str(aircraft_data)]=audit["data_sha256"]
        actors={a.get_path_name():a for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.Actor)}
        starts=[a for a in actors.values() if isinstance(a,unreal.PlayerStart)]
        require(len(starts)==1 and obj(starts[0])==audit["scene"]["player_start"],"Exact actual PlayerStart required")
        start=starts[0]
        require(xyz(start.get_actor_location())==profile["player_start_world"]["location_cm"],"Authored spawn pose changed")
        defaults=unreal.get_default_object(unreal.VRExplorerCharacter)
        capsule=defaults.get_editor_property("capsule_component")
        movement=defaults.get_editor_property("character_movement")
        radius=float(capsule.get_unscaled_capsule_radius())
        halfheight=float(capsule.get_unscaled_capsule_half_height())
        walkable=float(movement.get_walkable_floor_z())
        require(radius==30 and halfheight==88 and str(capsule.get_collision_profile_name())=="Pawn"
                and capsule.get_collision_object_type()==unreal.CollisionChannel.ECC_PAWN,"Actual default Pawn/capsule differs")
        # EngineTypes' converters are not UFUNCTION. Pawn is an object channel,
        # not necessarily present in TraceTypeMapping. Use the native by-profile
        # sweep and prove its extra response filter is Block for every actual
        # queryable object's channel in this fixed fixture before probing.
        names=("WORLD_STATIC","WORLD_DYNAMIC","PHYSICS_BODY","PAWN")
        channel_types={getattr(unreal.CollisionChannel,"ECC_"+name):getattr(unreal.ObjectTypeQuery,"ECC_"+name) for name in names}
        for channel in channel_types:
            require(capsule.get_collision_response_to_channel(channel)==unreal.CollisionResponseType.ECR_BLOCK,
                    "Pawn profile cannot reproduce all-block source query filter for observed object type")
        def snapshot():
            rows={}
            for actor in actors.values():
                for c in actor.get_components_by_class(unreal.PrimitiveComponent):
                    row={"actor":obj(actor),"component":obj(c),"transform":c.get_world_transform().export_text(),
                        "enabled":str(c.get_collision_enabled()),"object_type":str(c.get_collision_object_type()),
                        "profile":str(c.get_collision_profile_name()),"pawn_response":str(c.get_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN)),
                        "simulate_physics":bool(c.is_simulating_physics()),"body_instance":c.get_editor_property("body_instance").export_text()}
                    if isinstance(c,unreal.StaticMeshComponent): row["mesh"]=obj(c.get_editor_property("static_mesh"))
                    rows[obj(c)]=row
                    if actor!=start and c.get_collision_enabled() not in (unreal.CollisionEnabled.NO_COLLISION,unreal.CollisionEnabled.PHYSICS_ONLY):
                        require(c.get_collision_object_type() in channel_types,"Queryable primitive has unproved profile-filter equivalence: "+obj(c))
            return rows
        before=snapshot()
        report.update(defaults={"radius_cm":radius,"half_height_cm":halfheight,"walkable_floor_z":walkable},
            initial_component_inventory=before,input_sha256=bindings,measurements=[],
            source_geometry_prediction=source_geometry(profile,radius,halfheight),
            sweep_filter_equivalence="Pawn profile object channel is ECC_Pawn and blocks every observed queryable object's channel; authored query uses all-block defaults",
            overlap_scope="Object-query capsule overlaps over every observed queryable object type; live Pawn responses filter supporting blockers. Not a direct UWorld OverlapBlockingTestByChannel invocation.")
        for offset in (0.,2.):
            location=start.get_actor_location()+unreal.Vector(0,0,offset)
            end=location-unreal.Vector(0,0,15)
            hit=unreal.SystemLibrary.capsule_trace_single_by_profile(world,location,end,radius,halfheight,unreal.Name("Pawn"),False,[start],unreal.DrawDebugTrace.NONE,False)
            multiple=unreal.SystemLibrary.capsule_trace_multi_by_profile(world,location,end,radius,halfheight,unreal.Name("Pawn"),False,[start],unreal.DrawDebugTrace.NONE,False)
            overlapping=unreal.SystemLibrary.capsule_overlap_components(world,location,radius,halfheight,list(channel_types.values()),unreal.PrimitiveComponent,[start])
            overlap_rows=[]
            for c in overlapping or []:
                require(obj(c) in before,"Overlap returned an unobserved component")
                overlap_rows.append({"component":obj(c),"actor":obj(c.get_owner()),"pawn_response":str(c.get_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN)),
                    "blocks_pawn":c.get_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN)==unreal.CollisionResponseType.ECR_BLOCK})
            hit_row=hit_record(unreal,hit)
            floor_ok=bool(hit_row["blocking_hit"] and not hit_row["initial_overlap"] and hit_row["impact_normal"][2]>=walkable)
            report["measurements"].append({"offset_z_cm":offset,"location_cm":xyz(location),"capsule_bottom_cm":location.z-halfheight,
                "single_sweep":hit_row,"multi_sweep":[hit_record(unreal,h) for h in multiple or []],
                "object_overlap_components":overlap_rows,"pawn_blocking_object_overlap":any(r["blocks_pawn"] for r in overlap_rows),
                "floor_sweep_meets_original_requirements":floor_ok,
                "editor_supported_clear_candidate":floor_ok and not any(r["blocks_pawn"] for r in overlap_rows)})
        require(before==snapshot() and editor.get_editor_world()==world
                and set(actors)=={a.get_path_name() for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.Actor)},
                "Read-only query changed actor/component/world state")
        clean()
        require(all(sha(p)==h for p,h in bindings.items()),"Bound source/assets changed during query")
        report.update(ok=True,result="PASS",status="EDITOR_SPAWN_QUERY_OBSERVATIONS_COLLECTED",limitations=[
            "This observes current editor scene collision, not the failed client's frame-zero predicate; no runtime spawn pass follows from it.",
            "Only the by-profile sweep's filtering equivalence is checked here. Object overlap data supports classification but does not directly call the production channel overlap test.",
            "Python does not attest native body registration; missing editor collision must not be interpreted as clear runtime geometry.",
            "No actor moved, map saved, default spawn offset changed or acceptance threshold weakened."])
    except Exception as error:
        report.update(error=str(error),traceback=traceback.format_exc())
        raise
    finally:
        output.parent.mkdir(parents=True,exist_ok=True)
        output.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    return report


if __name__ in ("__main__","__seaplane_mcp_builder__"):
    main()
