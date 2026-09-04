"""Leaf material for INSTANCED foliage.

ObjectPositionWS is constant across HISM instances, so the previous material sampled one
noise value for every plant and rendered them all at the darkest end. Variation now comes
from absolute world position (varies per pixel and per plant) mixed with PerInstanceRandom.
"""
import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
PKG="/Game/SeaplaneVR/Environment"; MEL=unreal.MaterialEditingLibrary
tools=unreal.AssetToolsHelpers.get_asset_tools(); info={}
noise=unreal.EditorAssetLibrary.load_asset(PKG+"/Textures/T_Noise")
p=PKG+"/Materials/M_Leaves_Island"
if unreal.EditorAssetLibrary.does_asset_exist(p): unreal.EditorAssetLibrary.delete_asset(p)
m=tools.create_asset("M_Leaves_Island",PKG+"/Materials",unreal.Material,unreal.MaterialFactoryNew())
m.set_editor_property("two_sided",True)
m.set_editor_property("shading_model",unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
def X(c,x,y): return MEL.create_material_expression(m,c,x,y)
def S(n,v,x,y):
    e=X(unreal.MaterialExpressionScalarParameter,x,y)
    e.set_editor_property("parameter_name",n); e.set_editor_property("default_value",v); return e
def V(n,c,x,y):
    e=X(unreal.MaterialExpressionVectorParameter,x,y)
    e.set_editor_property("parameter_name",n); e.set_editor_property("default_value",unreal.LinearColor(*c)); return e
wp=X(unreal.MaterialExpressionWorldPosition,-1700,420)
msk=X(unreal.MaterialExpressionComponentMask,-1520,420)
msk.set_editor_property("r",True); msk.set_editor_property("g",True)
msk.set_editor_property("b",False); msk.set_editor_property("a",False)
MEL.connect_material_expressions(wp,"",msk,"")
sc=X(unreal.MaterialExpressionMultiply,-1340,420)
MEL.connect_material_expressions(msk,"",sc,"A")
MEL.connect_material_expressions(S("VarScale",0.00035,-1520,540),"",sc,"B")
ns=X(unreal.MaterialExpressionTextureSampleParameter2D,-1140,420)
ns.set_editor_property("parameter_name","VarNoise"); ns.set_editor_property("texture",noise)
MEL.connect_material_expressions(sc,"",ns,"UVs")
try:
    pir=X(unreal.MaterialExpressionPerInstanceRandom,-1340,620)
    mixa=X(unreal.MaterialExpressionAdd,-940,520)
    MEL.connect_material_expressions(ns,"R",mixa,"A")
    MEL.connect_material_expressions(pir,"",mixa,"B")
    half=X(unreal.MaterialExpressionMultiply,-800,520)
    MEL.connect_material_expressions(mixa,"",half,"A")
    MEL.connect_material_expressions(S("VarMix",0.5,-940,640),"",half,"B")
    varsrc=half; info["per_instance_random"]=True
except Exception as e:
    varsrc=ns; info["per_instance_random"]="ERR "+str(e)[:60]
ca=V("LeafDark",(0.030,0.072,0.026,1.0),-940,0)
cb=V("LeafLight",(0.105,0.205,0.070,1.0),-940,170)
lp=X(unreal.MaterialExpressionLinearInterpolate,-660,80)
MEL.connect_material_expressions(ca,"",lp,"A")
MEL.connect_material_expressions(cb,"",lp,"B")
MEL.connect_material_expressions(varsrc,"R" if varsrc is ns else "",lp,"Alpha")
br=X(unreal.MaterialExpressionMultiply,-460,80)
MEL.connect_material_expressions(lp,"",br,"A")
MEL.connect_material_expressions(S("LeafBrightness",1.0,-660,240),"",br,"B")
MEL.connect_material_property(br,"",unreal.MaterialProperty.MP_BASE_COLOR)
MEL.connect_material_property(V("LeafSubsurface",(0.075,0.150,0.045,1.0),-460,320),"",
                              unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
MEL.connect_material_property(S("LeafRough",0.76,-460,430),"",unreal.MaterialProperty.MP_ROUGHNESS)
MEL.connect_material_property(S("LeafSpec",0.20,-460,510),"",unreal.MaterialProperty.MP_SPECULAR)
MEL.recompile_material(m); unreal.EditorAssetLibrary.save_asset(p)
for n,b in (("MI_Leaves_Deep",0.62),("MI_Leaves_Mid",1.0),("MI_Leaves_Sunlit",1.35)):
    ip=PKG+"/Materials/"+n
    if unreal.EditorAssetLibrary.does_asset_exist(ip): unreal.EditorAssetLibrary.delete_asset(ip)
    mi=tools.create_asset(n,PKG+"/Materials",unreal.MaterialInstanceConstant,
                          unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi,m)
    MEL.set_material_instance_scalar_parameter_value(mi,"LeafBrightness",b)
    unreal.EditorAssetLibrary.save_asset(ip)
info["ok"]=True
open(os.path.join(SP,"out","build_leaves2.json"),"w").write(json.dumps(info,indent=1))
unreal.SystemLibrary.quit_editor()
