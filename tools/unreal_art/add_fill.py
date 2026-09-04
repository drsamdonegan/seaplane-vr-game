"""Cheap bounce approximation for forward shading.

The references' shadowed bowl walls are lifted by GI bounce, which Lumen would provide --
but Lumen and ray tracing are disabled by design for 90 Hz PSVR2. A second directional
light, opposite the key and with shadow casting OFF, reproduces most of that fill for the
cost of one extra light and no shadow pass.
"""
import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
CFG=json.load(open(os.environ["SEAPLANE_FILL"]))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
log={}
for a in list(eas.get_all_level_actors()):
    if a.get_actor_label() in ("L_Fill","L_Fill2"):
        eas.destroy_actor(a)
made=[]
for spec in CFG.get("fills", []):
    act=eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0,0,5000))
    act.set_actor_label(spec["name"])
    act.set_actor_rotation(unreal.Rotator(0.0, spec["pitch"], spec["yaw"]), False)
    c=act.get_component_by_class(unreal.DirectionalLightComponent)
    # unbuilt Stationary/Static lights contribute nothing; force Movable
    try: c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    except Exception as e: log.setdefault("mobility_err",str(e)[:60])
    c.set_editor_property("intensity", spec["intensity"])
    c.set_editor_property("light_color", unreal.Color(*spec["color"]))
    c.set_editor_property("cast_shadows", False)
    c.set_editor_property("cast_volumetric_shadow", False)
    c.set_editor_property("atmosphere_sun_light", False)
    try: c.set_editor_property("cast_static_shadows", False)
    except Exception: pass
    try: c.set_editor_property("cast_dynamic_shadows", False)
    except Exception: pass
    made.append("%s %.2f lux pitch %.0f yaw %.0f"%(spec["name"],spec["intensity"],spec["pitch"],spec["yaw"]))
log["fills"]=made
log["mobility"]=[str(unreal.EditorAssetLibrary and "MOVABLE")]
log["saved"]=str(les.save_current_level())
open(os.path.join(SP,"out","add_fill.json"),"w").write(json.dumps(log,indent=1))
unreal.SystemLibrary.quit_editor()
