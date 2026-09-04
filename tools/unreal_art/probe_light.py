import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
out={}
for a in eas.get_all_level_actors():
    l=a.get_actor_label()
    c=a.get_component_by_class(unreal.DirectionalLightComponent)
    if c:
        r=a.get_actor_rotation(); col=c.get_editor_property("light_color")
        out[l]={"type":"sun","intensity":c.get_editor_property("intensity"),
                "pitch":round(r.pitch,1),"yaw":round(r.yaw,1),
                "color":[col.r,col.g,col.b]}
    c=a.get_component_by_class(unreal.SkyLightComponent)
    if c:
        col=c.get_editor_property("light_color")
        out[l]={"type":"skylight","intensity":c.get_editor_property("intensity"),
                "color":[col.r,col.g,col.b],
                "realtime":bool(c.get_editor_property("real_time_capture")),
                "source":str(c.get_editor_property("source_type"))}
    c=a.get_component_by_class(unreal.ExponentialHeightFogComponent)
    if c:
        out[l]={"type":"fog","density":c.get_editor_property("fog_density"),
                "max_opacity":c.get_editor_property("fog_max_opacity"),
                "start":c.get_editor_property("start_distance")}
open(os.path.join(SP,"out","probe_light.json"),"w").write(json.dumps(out,indent=1))
unreal.SystemLibrary.quit_editor()
