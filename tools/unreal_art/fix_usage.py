"""A material lacking bUsedWithInstancedStaticMeshes silently falls back to the DEFAULT
grey material when applied to an ISM/HISM. Applying it via the editor UI sets the flag
automatically; setting it from Python does not."""
import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
PKG="/Game/SeaplaneVR/Environment/Materials/"
out={}
for name in ("M_Leaves_Island","M_Bark_Island","M_Rock_Island","M_Sand_Island",
             "M_Foam_Island","M_Water_Island"):
    m=unreal.EditorAssetLibrary.load_asset(PKG+name)
    if not m: out[name]="MISSING"; continue
    res={}
    for prop in ("used_with_instanced_static_meshes","used_with_static_lighting",
                 "used_with_nanite","used_with_skeletal_mesh"):
        try:
            before=str(m.get_editor_property(prop))
            if prop=="used_with_instanced_static_meshes":
                m.set_editor_property(prop,True)
            res[prop]=before+" -> "+str(m.get_editor_property(prop))
        except Exception as e:
            res[prop]="ERR "+str(e)[:50]
    unreal.MaterialEditingLibrary.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(PKG+name)
    out[name]=res
open(os.path.join(SP,"out","fix_usage.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
