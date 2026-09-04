import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
ON=os.environ.get("SEAPLANE_VEG_SHADOW","off")=="on"
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n=0
for a in eas.get_all_level_actors():
    lbl=a.get_actor_label()
    if not lbl.startswith("VegHISM_"): continue
    only=os.environ.get("SEAPLANE_VEG_SHADOW_ONLY","")
    if only and only not in lbl: continue
    for c in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
        c.set_editor_property("cast_shadow", ON)
        try: c.set_editor_property("cast_dynamic_shadow", ON)
        except Exception: pass
        n+=1
out={"components":n,"cast_shadow":ON,"saved":str(les.save_current_level())}
open(os.path.join(SP,"out","veg_shadow.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
