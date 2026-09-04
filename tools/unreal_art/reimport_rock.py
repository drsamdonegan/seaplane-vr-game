import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
PKG="/Game/SeaplaneVR/Environment"
tools=unreal.AssetToolsHelpers.get_asset_tools(); out={}
for png,name,srgb,nrm in (("T_Rock_Base.png","T_Rock_Base",True,False),
                          ("T_Rock_Normal.png","T_Rock_Normal",False,True),
                          ("T_Rock_Rough.png","T_Rock_Rough",False,False)):
    t=unreal.AssetImportTask(); t.filename=os.path.join(SP,png)
    t.destination_path=PKG+"/Textures"; t.destination_name=name
    t.automated=True; t.replace_existing=True; t.save=True
    tools.import_asset_tasks([t])
    a=unreal.EditorAssetLibrary.load_asset(PKG+"/Textures/"+name)
    if a:
        a.set_editor_property("srgb",srgb)
        if nrm: a.set_editor_property("compression_settings",unreal.TextureCompressionSettings.TC_NORMALMAP)
        unreal.EditorAssetLibrary.save_asset(PKG+"/Textures/"+name)
        out[name]=[a.blueprint_get_size_x(),a.blueprint_get_size_y()]
mi=unreal.EditorAssetLibrary.load_asset(PKG+"/Materials/MI_Rock_Island")
if mi:
    got={}
    for n in ("RockWorldScale","RockBrightness","SandWorldScale","SandBrightness"):
        try: got[n]=round(float(unreal.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(mi,n)),5)
        except Exception as e: got[n]="?"
    out["mi_params"]=got
open(os.path.join(SP,"out","reimport_rock.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
