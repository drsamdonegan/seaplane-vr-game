"""Sectors draw nothing but were casting shadows over the whole island; revert them.
Also re-hide the T3 seabed component, which was component-hidden in the original level."""
import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n=0; log=[]
for a in eas.get_all_level_actors():
    lbl=a.get_actor_label()
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    if not c: continue
    if lbl.startswith("A_Island_Sectors_SM_Island_"):
        a.set_editor_property("hidden",True)
        c.set_editor_property("visible",False)
        c.set_editor_property("hidden_in_game",True)
        c.set_editor_property("cast_shadow",False)
        n+=1
    elif lbl=="T3_Reference_Seabed":
        c.set_editor_property("visible",False)
        c.set_editor_property("hidden_in_game",True)
        log.append("T3_Reference_Seabed component hidden")
log.append("sectors reverted: %d"%n)
log.append("saved="+str(les.save_current_level()))
open(os.path.join(SP,"out","fix_sectors.json"),"w").write(json.dumps(log,indent=1))
unreal.SystemLibrary.quit_editor()
