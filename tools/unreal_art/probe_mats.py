import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
MATS="/Game/SeaplaneVR/Environment/Materials/"
MEL=unreal.MaterialEditingLibrary; out={}
for n in ("M_Bark_Island","MI_Leaves_Mid","M_Leaves_Island","MI_Rock_Island"):
    a=unreal.EditorAssetLibrary.load_asset(MATS+n)
    if not a: out[n]="MISSING"; continue
    d={"class":a.get_class().get_name()}
    try:
        d["scalars"]={p.parameter_info.name:round(float(MEL.get_material_default_scalar_parameter_value(a,p.parameter_info.name)),4)
                      for p in MEL.get_scalar_parameter_names(a)} if hasattr(MEL,"get_scalar_parameter_names") else {}
    except Exception as e: d["scalars"]=str(e)[:90]
    for getter,key in ((MEL.get_material_instance_scalar_parameter_value,"mi_scalars"),):
        pass
    try:
        names=[str(x) for x in unreal.MaterialEditingLibrary.get_scalar_parameter_names(a)]
        d["scalar_names"]=names
    except Exception as e: d["scalar_names"]=str(e)[:90]
    try:
        d["vector_names"]=[str(x) for x in unreal.MaterialEditingLibrary.get_vector_parameter_names(a)]
    except Exception as e: d["vector_names"]=str(e)[:90]
    out[n]=d
open(os.path.join(SP,"out","probe_mats.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
