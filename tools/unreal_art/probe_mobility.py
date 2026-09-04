import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
out={}
for a in eas.get_all_level_actors():
    l=a.get_actor_label()
    for cls,kind in ((unreal.DirectionalLightComponent,"sun"),(unreal.SkyLightComponent,"sky")):
        c=a.get_component_by_class(cls)
        if c:
            try: mob=str(c.get_editor_property("mobility"))
            except Exception as e: mob="ERR"
            out[l]={"kind":kind,"mobility":mob}
# does anything have static lighting enabled?
stat=0; tot=0
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        tot+=1
        try:
            if str(c.get_editor_property("mobility"))=="ComponentMobility.STATIC": stat+=1
        except Exception: pass
out["_static_mesh_components"]={"static":stat,"total":tot}
proj=unreal.SystemLibrary.get_project_directory()
out["_allow_static_lighting"]=None
open(os.path.join(SP,"out","probe_mobility.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
