import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
h=unreal.SystemLibrary.line_trace_single(world,unreal.Vector(0,0,30000),unreal.Vector(0,0,-6000),
    unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[],unreal.DrawDebugTrace.NONE,True)
out={"hit_type":str(type(h)),"truthy":bool(h)}
out["dir"]=[a for a in dir(h) if not a.startswith("_")][:80]
for p in ("location","impact_point","impact_normal","normal","distance","time","hit_actor"):
    try: out["prop_"+p]=str(h.get_editor_property(p))
    except Exception as e: out["prop_"+p]="ERR "+str(e)[:60]
open(os.path.join(SP,"out","hit_api.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
