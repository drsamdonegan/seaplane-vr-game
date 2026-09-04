import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
PKG="/Game/SeaplaneVR/Environment"
tools=unreal.AssetToolsHelpers.get_asset_tools()
t=unreal.AssetImportTask(); t.filename=os.path.join(SP,"T_Sky_Island.png")
t.destination_path=PKG+"/Textures"; t.destination_name="T_Sky_Island"
t.automated=True; t.replace_existing=True; t.save=True
tools.import_asset_tasks([t])
a=unreal.EditorAssetLibrary.load_asset(PKG+"/Textures/T_Sky_Island")
if a:
    a.set_editor_property("srgb",True); a.set_editor_property("never_stream",True)
    a.set_editor_property("lod_group",unreal.TextureGroup.TEXTUREGROUP_SKYBOX)
    unreal.EditorAssetLibrary.save_asset(PKG+"/Textures/T_Sky_Island")
open(os.path.join(SP,"out","reimport_sky.json"),"w").write(json.dumps({"ok":bool(a)}))
unreal.SystemLibrary.quit_editor()
