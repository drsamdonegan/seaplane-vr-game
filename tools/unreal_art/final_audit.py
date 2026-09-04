"""Audit the finished scene: actor counts, instance counts, triangle budget."""
import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
out={"actors_total":0,"hism_actors":0,"hism_instances":0,"static_mesh_actors":0,
     "renderable_tris":0,"per_group":{}}
for a in eas.get_all_level_actors():
    out["actors_total"]+=1
    hs=a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
    if hs:
        out["hism_actors"]+=1
        for c in hs:
            n=c.get_instance_count(); out["hism_instances"]+=n
            g=a.get_actor_label().split("_")[1] if "_" in a.get_actor_label() else "?"
            out["per_group"][g]=out["per_group"].get(g,0)+n
        continue
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    if c and c.static_mesh:
        out["static_mesh_actors"]+=1
        if not a.get_editor_property("hidden"):
            try: out["renderable_tris"]+=c.static_mesh.get_num_triangles(0)
            except Exception: pass
open(os.path.join(SP,"out","final_audit.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
