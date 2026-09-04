"""Give the sky material a per-CHANNEL tint.

Sky brightness was a scalar, so lifting sky blue meant lifting it globally via the
post-process gain -- which also lifted the water, and the two want opposite corrections.
A vector tint decouples them.
"""
import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
PKG="/Game/SeaplaneVR/Environment"; MEL=unreal.MaterialEditingLibrary
tools=unreal.AssetToolsHelpers.get_asset_tools(); info={}
tex=unreal.EditorAssetLibrary.load_asset(PKG+"/Textures/T_Sky_Island")
p=PKG+"/Materials/M_Sky_Island"
if unreal.EditorAssetLibrary.does_asset_exist(p): unreal.EditorAssetLibrary.delete_asset(p)
m=tools.create_asset("M_Sky_Island",PKG+"/Materials",unreal.Material,unreal.MaterialFactoryNew())
m.set_editor_property("shading_model",unreal.MaterialShadingModel.MSM_UNLIT)
m.set_editor_property("two_sided",True)
try: m.set_editor_property("used_with_instanced_static_meshes",True)
except Exception: pass
def X(c,x,y): return MEL.create_material_expression(m,c,x,y)
uv=X(unreal.MaterialExpressionTextureCoordinate,-900,0)
samp=X(unreal.MaterialExpressionTextureSampleParameter2D,-620,0)
samp.set_editor_property("parameter_name","SkyTex"); samp.set_editor_property("texture",tex)
MEL.connect_material_expressions(uv,"",samp,"UVs")
tint=X(unreal.MaterialExpressionVectorParameter,-620,240)
tint.set_editor_property("parameter_name","SkyTint")
tint.set_editor_property("default_value",unreal.LinearColor(1.0,1.0,1.0,1.0))
mul1=X(unreal.MaterialExpressionMultiply,-380,60)
MEL.connect_material_expressions(samp,"RGB",mul1,"A")
MEL.connect_material_expressions(tint,"",mul1,"B")
br=X(unreal.MaterialExpressionScalarParameter,-620,400)
br.set_editor_property("parameter_name","SkyBrightness"); br.set_editor_property("default_value",1.45)
mul2=X(unreal.MaterialExpressionMultiply,-180,120)
MEL.connect_material_expressions(mul1,"",mul2,"A")
MEL.connect_material_expressions(br,"",mul2,"B")
MEL.connect_material_property(mul2,"",unreal.MaterialProperty.MP_EMISSIVE_COLOR)
MEL.recompile_material(m); unreal.EditorAssetLibrary.save_asset(p)
ip=PKG+"/Materials/MI_Sky_Island"
if unreal.EditorAssetLibrary.does_asset_exist(ip): unreal.EditorAssetLibrary.delete_asset(ip)
mi=tools.create_asset("MI_Sky_Island",PKG+"/Materials",unreal.MaterialInstanceConstant,
                      unreal.MaterialInstanceConstantFactoryNew())
MEL.set_material_instance_parent(mi,m); unreal.EditorAssetLibrary.save_asset(ip)
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label()=="ENV_SkySphere":
        a.static_mesh_component.set_material(0,mi); info["assigned"]=True
info["saved"]=str(les.save_current_level())
open(os.path.join(SP,"out","sky_tint.json"),"w").write(json.dumps(info,indent=1))
unreal.SystemLibrary.quit_editor()
