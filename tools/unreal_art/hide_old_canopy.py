"""Hide the T3-authored canopy so a fresh one can be scattered onto the sector island.
Hidden, not destroyed, so switching back to the T3 island stays possible."""
import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
ON=os.environ.get("SEAPLANE_OLD_CANOPY","hide")=="hide"
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n=0
for a in eas.get_all_level_actors():
    lbl=a.get_actor_label()
    if lbl.startswith("Veg_Plateau_"): continue
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    if not c or not c.static_mesh: continue
    if "Pine" in c.static_mesh.get_name():
        a.set_editor_property("hidden", ON)
        c.set_editor_property("visible", not ON)
        c.set_editor_property("hidden_in_game", ON)
        n+=1
out={"old_canopy_hidden" if ON else "old_canopy_shown": n, "saved":str(les.save_current_level())}
open(os.path.join(SP,"out","hide_old_canopy.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
