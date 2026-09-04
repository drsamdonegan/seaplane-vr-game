import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
veg=[a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Veg_Cliff_")]
out={"count":len(veg)}
for a in veg[:4]:
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    b=a.get_actor_bounds(False)
    out.setdefault("samples",[]).append({
      "label":a.get_actor_label(),
      "loc_m":[round(v/100,1) for v in (a.get_actor_location().x,a.get_actor_location().y,a.get_actor_location().z)],
      "scale":round(a.get_actor_scale3d().x,2),
      "mesh":c.static_mesh.get_name() if c and c.static_mesh else None,
      "mats":[m.get_name() if m else None for m in c.get_materials()] if c else [],
      "hidden":bool(a.get_editor_property("hidden")),
      "visible":bool(c.get_editor_property("visible")) if c else None,
      "extent_m":[round(v/100,2) for v in (b[1].x,b[1].y,b[1].z)]})
# where are they in Z?
zs=sorted(round(a.get_actor_location().z/100,1) for a in veg)
if zs: out["z_min"],out["z_med"],out["z_max"]=zs[0],zs[len(zs)//2],zs[-1]
open(os.path.join(SP,"out","verify_veg.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
