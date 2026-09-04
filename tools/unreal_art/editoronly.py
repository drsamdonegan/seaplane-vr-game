import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
out={"actors":[]}
for a in eas.get_all_level_actors():
    lbl=a.get_actor_label()
    if not (lbl.startswith("A_Island_Sectors_SM_Island_") or lbl=="A_Island_T3_Reference_UV"
            or lbl=="Hero_Seaplane"):
        continue
    d={"label":lbl}
    for p in ("is_editor_only","is_temporarily_hidden_in_editor","actor_enable_collision"):
        try: d[p]=str(a.get_editor_property(p))
        except Exception as e: d[p]="ERR "+str(e)[:40]
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    if c:
        for p in ("is_editor_only","render_in_main_pass","render_in_depth_pass",
                  "receives_decals","bounds_scale","visible_in_scene_capture_only"):
            try: d["c_"+p]=str(c.get_editor_property(p))
            except Exception as e: d["c_"+p]="ERR"
    out["actors"].append(d)
open(os.path.join(SP,"out","editoronly.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
