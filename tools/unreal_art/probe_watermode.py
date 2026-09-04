import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
m=unreal.EditorAssetLibrary.load_asset("/Game/SeaplaneVR/Environment/Materials/M_Water_Island")
out={}
for k in ("blend_mode","shading_model","translucency_lighting_mode","two_sided",
          "used_with_static_lighting","allow_translucent_custom_depth_writes"):
    try: out[k]=str(m.get_editor_property(k))
    except Exception as e: out[k]="ERR "+str(e)[:60]
open(os.path.join(SP,"out","probe_watermode.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
