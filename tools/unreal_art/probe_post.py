import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
out={}
for a in eas.get_all_level_actors():
    if not isinstance(a, unreal.PostProcessVolume): continue
    s=a.get_editor_property("settings"); d={}
    for k in ("auto_exposure_method","auto_exposure_bias","auto_exposure_min_brightness",
              "auto_exposure_max_brightness","override_auto_exposure_method",
              "override_auto_exposure_bias","override_auto_exposure_min_brightness",
              "override_auto_exposure_max_brightness","override_auto_exposure_apply_physical_camera_exposure"):
        try: d[k]=str(s.get_editor_property(k))
        except Exception: d[k]="?"
    d["unbound"]=bool(a.get_editor_property("unbound"))
    d["priority"]=a.get_editor_property("priority")
    d["enabled"]=bool(a.get_editor_property("enabled"))
    out[a.get_actor_label()]=d
open(os.path.join(SP,"out","probe_post.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
