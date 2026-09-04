"""Lock exposure.

PPV_Island_Cinematic runs histogram auto-exposure over a 0.03..8.0 range, so any change
to an albedo is compensated away: darkening the rock by 25% left it looking identical.
Every material measurement this project has taken was against a moving target.

It is also wrong for the headset -- auto-exposure pumps brightness as the player turns,
which is a well-known comfort problem in VR. Clamping min == max gives fixed exposure.
"""
import unreal, os, json
SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
LOCK = float(os.environ.get("SEAPLANE_EXPOSURE", "1.0"))
BIAS = float(os.environ.get("SEAPLANE_EXPBIAS", "-0.9"))
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
out = {}
for a in eas.get_all_level_actors():
    if not isinstance(a, unreal.PostProcessVolume):
        continue
    s = a.get_editor_property("settings")
    s.set_editor_property("override_auto_exposure_method", True)
    s.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    s.set_editor_property("override_auto_exposure_min_brightness", True)
    s.set_editor_property("auto_exposure_min_brightness", LOCK)
    s.set_editor_property("override_auto_exposure_max_brightness", True)
    s.set_editor_property("auto_exposure_max_brightness", LOCK)
    s.set_editor_property("override_auto_exposure_bias", True)
    s.set_editor_property("auto_exposure_bias", BIAS)
    a.set_editor_property("settings", s)
    out[a.get_actor_label()] = {"method": "MANUAL", "lock": LOCK, "bias": BIAS}
out["saved"] = str(les.save_current_level())
open(os.path.join(SP, "out", "lock_exposure.json"), "w").write(json.dumps(out, indent=1))
unreal.SystemLibrary.quit_editor()
