import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
PKG="/Game/SeaplaneVR/Environment"
t=unreal.AssetImportTask(); t.filename=os.environ["SEAPLANE_FOAMFBX"]
t.destination_path=PKG+"/Meshes"; t.automated=True; t.replace_existing=True; t.save=True
o=unreal.FbxImportUI()
o.set_editor_property("import_mesh",True); o.set_editor_property("import_materials",False)
o.set_editor_property("import_textures",False); o.set_editor_property("import_as_skeletal",False)
o.static_mesh_import_data.set_editor_property("combine_meshes",True)
o.static_mesh_import_data.set_editor_property("import_uniform_scale",1.0)
o.static_mesh_import_data.set_editor_property("generate_lightmap_u_vs",False)
t.options=o
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
info={}
mesh=unreal.EditorAssetLibrary.load_asset(PKG+"/Meshes/SM_T3_SurfBand")
info["mesh"]=bool(mesh); info["tris"]=mesh.get_num_triangles(0) if mesh else 0
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
# retire the detached ribbon foam
old=0
for a in list(eas.get_all_level_actors()):
    l=a.get_actor_label()
    if "SurfFoam" in l or l=="A_T3_SurfBand":
        eas.destroy_actor(a); old+=1
info["removed_old_foam"]=old
foam=unreal.EditorAssetLibrary.load_asset(PKG+"/Materials/MI_Foam_Island")
act=eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0,0,0))
act.set_actor_label("A_T3_SurfBand")
c=act.static_mesh_component
c.set_static_mesh(mesh); c.set_material(0, foam)
c.set_editor_property("cast_shadow", False)
try: c.set_editor_property("collision_enabled", unreal.CollisionEnabled.NO_COLLISION)
except Exception: pass
info["spawned"]=True
info["saved"]=str(les.save_current_level())
open(os.path.join(SP,"out","add_foam_band.json"),"w").write(json.dumps(info,indent=1))
unreal.SystemLibrary.quit_editor()
