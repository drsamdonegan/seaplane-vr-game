import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
MEL=unreal.MaterialEditingLibrary; M="/Game/SeaplaneVR/Environment/Materials/"
out={}
for n,ss,vv in (("MI_Water_Island",["OpacityFlat","OpacityEdge"],["WaterColor"]),
                ("MI_Sand_Island",["SandBrightness"],[]),
                ("MI_Foam_Island",["FoamOpacity","FoamBrightness"],[]),
                ("MI_Leaves_Mid",["LeafBrightness"],[])):
    a=unreal.EditorAssetLibrary.load_asset(M+n); d={}
    for s in ss:
        try: d[s]=round(float(MEL.get_material_instance_scalar_parameter_value(a,s)),4)
        except Exception as e: d[s]="ERR"
    for v in vv:
        try:
            c=MEL.get_material_instance_vector_parameter_value(a,v); d[v]=[round(c.r,4),round(c.g,4),round(c.b,4)]
        except Exception: d[v]="ERR"
    out[n]=d
open(os.path.join(SP,"out","probe_vals.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
