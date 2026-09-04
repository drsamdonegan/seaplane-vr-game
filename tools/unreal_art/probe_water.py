import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
info={"water":[], "island":[]}
for a in eas.get_all_level_actors():
    lbl=a.get_actor_label(); L=lbl.lower()
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    mn=c.static_mesh.get_name() if (c and c.static_mesh) else ""
    if "water" in L or "ocean" in L or "sea" in L.replace("seaplane",""):
        o=a.get_actor_location(); s=a.get_actor_scale3d()
        b=a.get_actor_bounds(False)
        info["water"].append({"label":lbl,"mesh":mn,"z_m":round(o.z/100,3),
                              "scale":[s.x,s.y,s.z],
                              "bounds_z_m":[round((b[0].z-b[1].z)/100,2),round((b[0].z+b[1].z)/100,2)],
                              "hidden":bool(a.is_temporarily_hidden_in_editor())})
    if "island" in L or "seabed" in L:
        o=a.get_actor_location(); s=a.get_actor_scale3d()
        info["island"].append({"label":lbl,"mesh":mn,"loc_m":[round(o.x/100,2),round(o.y/100,2),round(o.z/100,2)],
                               "scale":[s.x,s.y,s.z]})
open(os.path.join(SP,"out","probe_water.json"),"w").write(json.dumps(info,indent=1))
unreal.SystemLibrary.quit_editor()
