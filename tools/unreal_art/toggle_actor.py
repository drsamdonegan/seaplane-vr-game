import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
NAME=os.environ["SEAPLANE_ACTOR"]; SHOW=os.environ.get("SEAPLANE_SHOW","on")=="on"
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n=0
for a in eas.get_all_level_actors():
    if NAME not in a.get_actor_label(): continue
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        c.set_visibility(SHOW,True)
        try: c.set_editor_property("hidden_in_game", not SHOW)
        except Exception: pass
        n+=1
open(os.path.join(SP,"out","toggle_actor.json"),"w").write(json.dumps({"actor":NAME,"show":SHOW,"comps":n,"saved":str(les.save_current_level())},indent=1))
unreal.SystemLibrary.quit_editor()
