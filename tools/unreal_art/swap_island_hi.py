"""Swap the 15k island proxy for the 892k re-export of the same silhouette."""
import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
PKG="/Game/SeaplaneVR/Environment"
tools=unreal.AssetToolsHelpers.get_asset_tools(); info={}
FBX=os.environ.get("SEAPLANE_ISLAND_FBX")
task=unreal.AssetImportTask()
task.filename=FBX; task.destination_path=PKG+"/Island"
task.automated=True; task.replace_existing=True; task.save=True
o=unreal.FbxImportUI()
o.set_editor_property("import_mesh",True); o.set_editor_property("import_materials",False)
o.set_editor_property("import_textures",False); o.set_editor_property("import_as_skeletal",False)
o.static_mesh_import_data.set_editor_property("combine_meshes",True)
o.static_mesh_import_data.set_editor_property("generate_lightmap_u_vs",False)
o.static_mesh_import_data.set_editor_property("import_uniform_scale",1.0)
o.static_mesh_import_data.set_editor_property("vertex_color_import_option",
                                              unreal.VertexColorImportOption.REPLACE)
task.options=o
tools.import_asset_tasks([task])

ar=unreal.AssetRegistryHelpers.get_asset_registry()
hi=None
for a in ar.get_assets_by_path(PKG+"/Island",recursive=True):
    if str(a.asset_class_path.asset_name)=="StaticMesh":
        m=unreal.EditorAssetLibrary.load_asset(str(a.package_name))
        # exact name: SM_Seabed_T3_Hi also lives here and also contains "Hi",
        # and the loop keeps the LAST match -- which swapped the island for the seabed
        if m and m.get_name()==os.environ.get("SEAPLANE_ISLAND_NAME","SM_Island_T3_Hi"): hi=m
info["imported"]=hi.get_name() if hi else None
if not hi:
    open(os.path.join(SP,"out","swap_island_hi.json"),"w").write(json.dumps(info,indent=1))
    unreal.SystemLibrary.quit_editor(); raise SystemExit
b=hi.get_bounds()
info["hi_extent_uu"]=[round(b.box_extent.x,0),round(b.box_extent.y,0),round(b.box_extent.z,0)]
info["hi_tris"]=hi.get_num_triangles(0)

les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rock=unreal.EditorAssetLibrary.load_asset(PKG+"/Materials/MI_Rock_Island")
for a in eas.get_all_level_actors():
    if a.get_actor_label()!="A_Island_T3_Reference_UV": continue
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    old=c.static_mesh
    ob=old.get_bounds()
    info["old_extent_uu"]=[round(ob.box_extent.x,0),round(ob.box_extent.y,0),round(ob.box_extent.z,0)]
    info["old_tris"]=old.get_num_triangles(0)
    c.set_static_mesh(hi)
    for i in range(c.get_num_materials()): c.set_material(i,rock)
    ab=a.get_actor_bounds(False)
    info["new_actor_extent_m"]=[round(ab[1].x/100,1),round(ab[1].y/100,1),round(ab[1].z/100,1)]
    info["swapped"]=True
info["saved"]=str(les.save_current_level())
open(os.path.join(SP,"out","swap_island_hi.json"),"w").write(json.dumps(info,indent=1))
unreal.SystemLibrary.quit_editor()
