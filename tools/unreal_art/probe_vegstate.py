import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
vis=0; hid=0; inst=0
for a in eas.get_all_level_actors():
    if not a.get_actor_label().startswith("VegHISM_"): continue
    for c in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
        inst+=c.get_instance_count()
        if c.is_visible(): vis+=1
        else: hid+=1
out={"components_visible":vis,"components_hidden":hid,"instances":inst}
open(os.path.join(SP,"out","probe_vegstate.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
