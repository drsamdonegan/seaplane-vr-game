import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
PKG="/Game/SeaplaneVR/Environment"
t=unreal.AssetImportTask(); t.filename=os.path.join(SP,"T_Water_Normal.png")
t.destination_path=PKG+"/Textures"; t.destination_name="T_Water_Normal"
t.automated=True; t.replace_existing=True; t.save=True
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
a=unreal.EditorAssetLibrary.load_asset(PKG+"/Textures/T_Water_Normal")
out={}
if a:
    a.set_editor_property("srgb",False)
    a.set_editor_property("compression_settings",unreal.TextureCompressionSettings.TC_NORMALMAP)
    unreal.EditorAssetLibrary.save_asset(PKG+"/Textures/T_Water_Normal")
    out["size"]=[a.blueprint_get_size_x(),a.blueprint_get_size_y()]
open(os.path.join(SP,"out","reimport_water_n.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
