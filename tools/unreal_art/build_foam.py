"""Bright shoreline surf so the waterline reads like the references."""
import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
PKG="/Game/SeaplaneVR/Environment"; MEL=unreal.MaterialEditingLibrary
tools=unreal.AssetToolsHelpers.get_asset_tools(); info={}
p=PKG+"/Materials/M_Foam_Island"
if unreal.EditorAssetLibrary.does_asset_exist(p): unreal.EditorAssetLibrary.delete_asset(p)
m=tools.create_asset("M_Foam_Island",PKG+"/Materials",unreal.Material,unreal.MaterialFactoryNew())
m.set_editor_property("blend_mode",unreal.BlendMode.BLEND_TRANSLUCENT)
m.set_editor_property("shading_model",unreal.MaterialShadingModel.MSM_UNLIT)
m.set_editor_property("two_sided",True)
def X(c,x,y): return MEL.create_material_expression(m,c,x,y)
def S(n,v,x,y):
    e=X(unreal.MaterialExpressionScalarParameter,x,y)
    e.set_editor_property("parameter_name",n); e.set_editor_property("default_value",v); return e
def V(n,c,x,y):
    e=X(unreal.MaterialExpressionVectorParameter,x,y)
    e.set_editor_property("parameter_name",n); e.set_editor_property("default_value",unreal.LinearColor(*c)); return e
noise=unreal.EditorAssetLibrary.load_asset(PKG+"/Textures/T_Noise")
uv=X(unreal.MaterialExpressionTextureCoordinate,-1200,0)
tl=S("FoamTiling",26.0,-1200,140)
tu=X(unreal.MaterialExpressionMultiply,-1000,40)
MEL.connect_material_expressions(uv,"",tu,"A"); MEL.connect_material_expressions(tl,"",tu,"B")
tm=X(unreal.MaterialExpressionTime,-1200,300)
pan=X(unreal.MaterialExpressionPanner,-820,60)
pan.set_editor_property("speed_x",0.02); pan.set_editor_property("speed_y",0.013)
MEL.connect_material_expressions(tu,"",pan,"Coordinate"); MEL.connect_material_expressions(tm,"",pan,"Time")
s=X(unreal.MaterialExpressionTextureSampleParameter2D,-600,60)
s.set_editor_property("parameter_name","FoamNoise"); s.set_editor_property("texture",noise)
MEL.connect_material_expressions(pan,"",s,"UVs")
col=V("FoamColor",(1.0,1.0,1.0,1.0),-600,-160)
br=X(unreal.MaterialExpressionMultiply,-360,-100)
MEL.connect_material_expressions(col,"",br,"A")
MEL.connect_material_expressions(S("FoamBrightness",1.0,-600,-40),"",br,"B")
MEL.connect_material_property(br,"",unreal.MaterialProperty.MP_EMISSIVE_COLOR)
# opacity = noise * strength, so the ribbon breaks up instead of reading as a hard band
op=X(unreal.MaterialExpressionMultiply,-360,120)
MEL.connect_material_expressions(s,"R",op,"A")
MEL.connect_material_expressions(S("FoamOpacity",0.85,-600,240),"",op,"B")
MEL.connect_material_property(op,"",unreal.MaterialProperty.MP_OPACITY)
MEL.recompile_material(m); unreal.EditorAssetLibrary.save_asset(p)
ip=PKG+"/Materials/MI_Foam_Island"
if unreal.EditorAssetLibrary.does_asset_exist(ip): unreal.EditorAssetLibrary.delete_asset(ip)
mi=tools.create_asset("MI_Foam_Island",PKG+"/Materials",unreal.MaterialInstanceConstant,
                      unreal.MaterialInstanceConstantFactoryNew())
MEL.set_material_instance_parent(mi,m); unreal.EditorAssetLibrary.save_asset(ip)
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n=0
for a in eas.get_all_level_actors():
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    if not c or not c.static_mesh: continue
    if "SurfFoam" in c.static_mesh.get_name():
        for i in range(c.get_num_materials()): c.set_material(i,mi)
        n+=1
info["foam_actors"]=n
info["saved"]=str(les.save_current_level())
open(os.path.join(SP,"out","build_foam.json"),"w").write(json.dumps(info,indent=1))
unreal.SystemLibrary.quit_editor()
