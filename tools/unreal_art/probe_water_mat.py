import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
MATS="/Game/SeaplaneVR/Environment/Materials/"
MEL=unreal.MaterialEditingLibrary; out={}
ar=unreal.AssetRegistryHelpers.get_asset_registry()
names=[str(a.asset_name) for a in ar.get_assets_by_path("/Game/SeaplaneVR/Environment/Materials",recursive=True)]
out["all_materials"]=sorted(names)
for n in names:
    if "ater" not in n and "cean" not in n and "oam" not in n: continue
    a=unreal.EditorAssetLibrary.load_asset(MATS+n)
    if not a: continue
    d={"class":a.get_class().get_name()}
    try: d["scalars"]=[str(x) for x in MEL.get_scalar_parameter_names(a)]
    except Exception as e: d["scalars"]=str(e)[:60]
    try: d["vectors"]=[str(x) for x in MEL.get_vector_parameter_names(a)]
    except Exception as e: d["vectors"]=str(e)[:60]
    if d["class"]=="MaterialInstanceConstant":
        vals={}
        for s in d.get("scalars",[]):
            try: vals[s]=round(float(MEL.get_material_instance_scalar_parameter_value(a,s)),5)
            except Exception: pass
        for v in d.get("vectors",[]):
            try:
                c=MEL.get_material_instance_vector_parameter_value(a,v); vals[v]=[round(c.r,4),round(c.g,4),round(c.b,4),round(c.a,4)]
            except Exception: pass
        d["values"]=vals
    out[n]=d
open(os.path.join(SP,"out","probe_water_mat.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
