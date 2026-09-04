import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n=0
for a in list(eas.get_all_level_actors()):
    if a.get_actor_label().startswith("Veg_Plateau_"):
        eas.destroy_actor(a); n+=1
out={"sector_canopy_removed":n,"saved":str(les.save_current_level())}
open(os.path.join(SP,"out","kill_plateau.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
