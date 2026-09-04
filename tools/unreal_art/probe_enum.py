import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
vals=[n for n in dir(unreal.TranslucencyLightingMode) if not n.startswith("_")]
open(os.path.join(SP,"out","probe_enum.json"),"w").write(json.dumps(vals,indent=1))
unreal.SystemLibrary.quit_editor()
