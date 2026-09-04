import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
MEL=unreal.MaterialEditingLibrary
mi=unreal.EditorAssetLibrary.load_asset("/Game/SeaplaneVR/Environment/Materials/MI_Rock_Island")
out={}
for n in ("RockWorldScale","RockEps","RockBrightness","RockCavityAmount","RockCavityCurve",
          "RockZSRockAbsorbDepth","RockAbsorbDepth","RockZSRockDeepDepth","RockDeepDepth",
          "RockDeepCurve","RockNormalStrength","RockRoughScale","RockSpecular"):
    try: out[n]=round(float(MEL.get_material_instance_scalar_parameter_value(mi,n)),6)
    except Exception as e: out[n]="ERR"
for n in ("RockTint","RockAbsorbColor","RockDeepColor"):
    try:
        c=MEL.get_material_instance_vector_parameter_value(mi,n)
        out[n]=[round(c.r,4),round(c.g,4),round(c.b,4)]
    except Exception: out[n]="ERR"
open(os.path.join(SP,"out","probe_rockdepth.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
