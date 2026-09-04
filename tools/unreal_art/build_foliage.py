import unreal, os, json
SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
PKG="/Game/SeaplaneVR/Environment"; MEL=unreal.MaterialEditingLibrary
tools=unreal.AssetToolsHelpers.get_asset_tools(); info={}
t=unreal.AssetImportTask(); t.filename=os.path.join(SP,"T_Noise.png")
t.destination_path=PKG+"/Textures"; t.destination_name="T_Noise"
t.automated=True; t.replace_existing=True; t.save=True
tools.import_asset_tasks([t])
noise=unreal.EditorAssetLibrary.load_asset(PKG+"/Textures/T_Noise")
if noise:
    noise.set_editor_property("srgb", False)
    unreal.EditorAssetLibrary.save_asset(PKG+"/Textures/T_Noise")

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
# per-tree variation from the instance's world position
op=X(unreal.MaterialExpressionObjectPositionWS,-1500,400)
msk=X(unreal.MaterialExpressionComponentMask,-1320,400)
msk.set_editor_property("r",True); msk.set_editor_property("g",True)
msk.set_editor_property("b",False); msk.set_editor_property("a",False)
MEL.connect_material_expressions(op,"",msk,"")
sc=X(unreal.MaterialExpressionMultiply,-1150,400)
MEL.connect_material_expressions(msk,"",sc,"A")
MEL.connect_material_expressions(S("VarScale",0.0012,-1320,520),"",sc,"B")
ns=X(unreal.MaterialExpressionTextureSampleParameter2D,-950,400)
ns.set_editor_property("parameter_name","VarNoise"); ns.set_editor_property("texture",noise)
MEL.connect_material_expressions(sc,"",ns,"UVs")
ca=V("LeafDark",(0.020,0.058,0.020,1.0),-950,0)
cb=V("LeafLight",(0.075,0.150,0.048,1.0),-950,160)
lp=X(unreal.MaterialExpressionLinearInterpolate,-700,60)
MEL.connect_material_expressions(ca,"",lp,"A")
MEL.connect_material_expressions(cb,"",lp,"B")
MEL.connect_material_expressions(ns,"R",lp,"Alpha")
br=X(unreal.MaterialExpressionMultiply,-500,60)
MEL.connect_material_expressions(lp,"",br,"A")
MEL.connect_material_expressions(S("LeafBrightness",1.0,-700,220),"",br,"B")
MEL.connect_material_property(br,"",unreal.MaterialProperty.MP_BASE_COLOR)
MEL.connect_material_property(V("LeafSubsurface",(0.055,0.115,0.030,1.0),-500,300),"",
                              unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
MEL.connect_material_property(S("LeafRough",0.78,-500,420),"",unreal.MaterialProperty.MP_ROUGHNESS)
MEL.connect_material_property(S("LeafSpec",0.22,-500,500),"",unreal.MaterialProperty.MP_SPECULAR)
MEL.recompile_material(m); unreal.EditorAssetLibrary.save_asset(p)

variants={"MI_Leaves_Deep":0.45,"MI_Leaves_Mid":0.75,"MI_Leaves_Sunlit":1.10}
made={}
for n,b in variants.items():
    ip=PKG+"/Materials/"+n
    if unreal.EditorAssetLibrary.does_asset_exist(ip): unreal.EditorAssetLibrary.delete_asset(ip)
    mi=tools.create_asset(n,PKG+"/Materials",unreal.MaterialInstanceConstant,
                          unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi,m)
    MEL.set_material_instance_scalar_parameter_value(mi,"LeafBrightness",b)
    unreal.EditorAssetLibrary.save_asset(ip); made[n]=mi

MAP={"M_TropicalLeaves_Real_Deep":"MI_Leaves_Deep",
     "M_TropicalLeaves_Real":"MI_Leaves_Mid",
     "M_TropicalLeaves_Real_Sunlit":"MI_Leaves_Sunlit"}
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n=0
for a in eas.get_all_level_actors():
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    if not c: continue
    for i,mm in enumerate(c.get_materials()):
        if mm and mm.get_name() in MAP:
            c.set_material(i,made[MAP[mm.get_name()]]); n+=1
info["leaf_slots"]=n
les.save_current_level()
open(os.path.join(SP,"build_foliage.json"),"w").write(json.dumps(info,indent=1))
unreal.SystemLibrary.quit_editor()
