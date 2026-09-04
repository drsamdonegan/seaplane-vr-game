"""Pier collision sits ~12 m in -X from the visible planks; snap each COLQ actor
onto its visible counterpart."""
import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
A={a.get_actor_label():a for a in eas.get_all_level_actors()}
log=[]; moved=0
for lbl,act in list(A.items()):
    if "COLQ_SM_Pier" not in lbl and "COLV_LagoonPier" not in lbl:
        continue
    vis_lbl = lbl.replace("COLQ_SM_Pier","SM_Pier").replace("COLV_LagoonPier","SM_Pier_Plank_00")
    tgt = A.get(vis_lbl)
    if not tgt:
        log.append("no counterpart for "+lbl); continue
    before = act.get_actor_location()
    act.set_actor_location(tgt.get_actor_location(), False, False)
    act.set_actor_rotation(tgt.get_actor_rotation(), False)
    act.set_actor_scale3d(tgt.get_actor_scale3d())
    d = tgt.get_actor_location().x - before.x
    log.append("%s moved dX=%.1f m"%(lbl, d/100.0)); moved+=1
log.append("moved=%d"%moved)
log.append("saved="+str(les.save_current_level()))
open(os.path.join(SP,"out","fix_pier.json"),"w").write(json.dumps(log,indent=1))
unreal.SystemLibrary.quit_editor()
