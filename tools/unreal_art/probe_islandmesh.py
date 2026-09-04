import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
out={}
for a in eas.get_all_level_actors():
    if a.get_actor_label()!="A_Island_T3_Reference_UV": continue
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    m=c.get_editor_property("static_mesh")
    out["component_mesh"]=m.get_name() if m else None
    out["component_mesh_path"]=m.get_path_name() if m else None
    out["tris"]=m.get_num_triangles(0) if m else None
    b=m.get_bounds().box_extent
    out["extent_m"]=[round(b.x/100,2),round(b.y/100,2),round(b.z/100,2)]
asset=unreal.EditorAssetLibrary.load_asset("/Game/SeaplaneVR/Environment/Island/SM_Island_T3_Hi")
if asset:
    b=asset.get_bounds().box_extent
    out["asset_tris"]=asset.get_num_triangles(0)
    out["asset_extent_m"]=[round(b.x/100,2),round(b.y/100,2),round(b.z/100,2)]
open(os.path.join(SP,"out","probe_islandmesh.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
