"""Why do line traces miss the island? Report collision setup and try test traces."""
import unreal, os, json

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
out = {"actors": {}, "traces": {}}

want = ("A_Island_Sectors_SM_Island_Plateau_R", "A_Island_Sectors_COLQ_SM_Island_Plateau_R",
        "A_Island_Sectors_COLV_IslandMass", "A_Island_Sectors_SM_Island_InteriorCliff_01",
        "A_Island_Sectors_COLQ_SM_Island_InteriorCliff_01")
for act in eas.get_all_level_actors():
    lbl = act.get_actor_label()
    if lbl not in want:
        continue
    c = act.get_component_by_class(unreal.StaticMeshComponent)
    d = {}
    if c:
        for p in ("collision_enabled", "collision_object_type", "collision_profile_name",
                  "can_character_step_up_on", "visible"):
            try:
                d[p] = str(c.get_editor_property(p))
            except Exception as e:
                d[p] = "ERR"
        sm = c.static_mesh
        if sm:
            d["mesh"] = sm.get_name()
            try:
                bs = sm.get_editor_property("body_setup")
                d["has_body_setup"] = bool(bs)
                if bs:
                    d["collision_trace_flag"] = str(bs.get_editor_property("collision_trace_flag"))
                    d["agg_convex"] = len(bs.get_editor_property("agg_geom").convex_elems)
            except Exception as e:
                d["body_setup_err"] = str(e)[:60]
    out["actors"][lbl] = d

TT = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
tests = {
    "down_centre": (unreal.Vector(0, 0, 30000), unreal.Vector(0, 0, -6000)),
    "down_plateau_R": (unreal.Vector(5000, -6000, 30000), unreal.Vector(5000, -6000, -6000)),
    "inward_north": (unreal.Vector(0, 21000, 2000), unreal.Vector(0, 0, 2000)),
}
for name, (a, b) in tests.items():
    r = {}
    h = unreal.SystemLibrary.line_trace_single(world, a, b, TT, True, [],
                                               unreal.DrawDebugTrace.NONE, True)
    r["visibility_complex"] = str(h.location) if h else "MISS"
    h2 = unreal.SystemLibrary.line_trace_single(world, a, b, TT, False, [],
                                                unreal.DrawDebugTrace.NONE, True)
    r["visibility_simple"] = str(h2.location) if h2 else "MISS"
    try:
        h3 = unreal.SystemLibrary.line_trace_single_by_profile(
            world, a, b, "BlockAll", True, [], unreal.DrawDebugTrace.NONE, True)
        r["profile_blockall"] = str(h3.location) if h3 else "MISS"
    except Exception as e:
        r["profile_blockall"] = "ERR " + str(e)[:60]
    out["traces"][name] = r

open(os.path.join(SP, "out", "collision_probe.json"), "w").write(json.dumps(out, indent=1))
unreal.SystemLibrary.quit_editor()
