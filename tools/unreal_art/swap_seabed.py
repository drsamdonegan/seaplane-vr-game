import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
PKG="/Game/SeaplaneVR/Environment"
tools=unreal.AssetToolsHelpers.get_asset_tools(); info={}
t=unreal.AssetImportTask(); t.filename=os.environ["SEAPLANE_SEABED_FBX"]
t.destination_path=PKG+"/Island"; t.automated=True; t.replace_existing=True; t.save=True
o=unreal.FbxImportUI()
o.set_editor_property("import_mesh",True); o.set_editor_property("import_materials",False)
o.set_editor_property("import_textures",False); o.set_editor_property("import_as_skeletal",False)
o.static_mesh_import_data.set_editor_property("combine_meshes",True)
o.static_mesh_import_data.set_editor_property("generate_lightmap_u_vs",False)
o.static_mesh_import_data.set_editor_property("import_uniform_scale",1.0)
o.static_mesh_import_data.set_editor_property("vertex_color_import_option",
                                              unreal.VertexColorImportOption.REPLACE)
t.options=o
tools.import_asset_tasks([t])
sb=unreal.EditorAssetLibrary.load_asset(PKG+"/Island/SM_Seabed_T3_Hi")
info["imported"]=bool(sb)
if sb: info["tris"]=sb.get_num_triangles(0)
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sand=unreal.EditorAssetLibrary.load_asset(PKG+"/Materials/MI_Sand_Island")
for a in eas.get_all_level_actors():
    if a.get_actor_label()!="T3_Reference_Seabed": continue
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    c.set_static_mesh(sb)
    for i in range(c.get_num_materials()): c.set_material(i,sand)
    a.set_editor_property("hidden",False)
    c.set_editor_property("visible",True); c.set_editor_property("hidden_in_game",False)
    c.set_editor_property("cast_shadow",False)
    b=a.get_actor_bounds(False)
    info["extent_m"]=[round(b[1].x/100,1),round(b[1].y/100,1),round(b[1].z/100,1)]
    info["swapped"]=True
info["saved"]=str(les.save_current_level())
open(os.path.join(SP,"out","swap_seabed.json"),"w").write(json.dumps(info,indent=1))
unreal.SystemLibrary.quit_editor()
