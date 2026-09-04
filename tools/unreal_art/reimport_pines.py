import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
PKG="/Game/SeaplaneVR/Environment"
t=unreal.AssetImportTask(); t.filename=os.environ["SEAPLANE_PINES"]
t.destination_path=PKG+"/Trees"; t.automated=True; t.replace_existing=True; t.save=True
o=unreal.FbxImportUI()
o.set_editor_property("import_mesh",True); o.set_editor_property("import_textures",False)
o.set_editor_property("import_materials",False); o.set_editor_property("import_as_skeletal",False)
o.static_mesh_import_data.set_editor_property("combine_meshes",False)
o.static_mesh_import_data.set_editor_property("generate_lightmap_u_vs",True)
o.static_mesh_import_data.set_editor_property("import_uniform_scale",1.0)
t.options=o
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
out={}
for n in ("A","B","C","D"):
    m=unreal.EditorAssetLibrary.load_asset(PKG+"/Trees/SM_Pine_"+n)
    if m:
        b=m.get_bounds().box_extent
        out["SM_Pine_"+n]={"tris":m.get_num_triangles(0),
                           "w_over_h":round(max(b.x,b.y)/b.z,2)}
open(os.path.join(SP,"out","reimport_pines.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
