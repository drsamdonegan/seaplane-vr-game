import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
out={"actors":[]}
n=0
for a in eas.get_all_level_actors():
    if not a.get_actor_label().startswith("VegHISM_"): continue
    n+=1
    if len(out["actors"])>=6: continue
    comps=a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    for c in comps:
        sm=c.static_mesh
        out["actors"].append({
          "label":a.get_actor_label(),
          "mesh":sm.get_name() if sm else None,
          "instances":c.get_instance_count(),
          "num_materials":c.get_num_materials(),
          "materials":[m.get_name() if m else None for m in c.get_materials()],
          "mesh_default_mats":[x.material_interface.get_name() if x.material_interface else None
                               for x in sm.get_editor_property("static_materials")] if sm else []})
out["total_veghism_actors"]=n
open(os.path.join(SP,"out","check_hism_mats.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
