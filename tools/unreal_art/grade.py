"""One-stop look pass: sun, skylight, fog, post-process and material-instance params."""
import unreal, os, json

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
MATS = "/Game/SeaplaneVR/Environment/Materials/"
MEL = unreal.MaterialEditingLibrary
CFG = json.load(open(os.environ["SEAPLANE_GRADE"]))
log = []

# ---------------- material instance params ----------------
for inst, params in CFG.get("materials", {}).items():
    mi = unreal.EditorAssetLibrary.load_asset(MATS + inst)
    if not mi:
        log.append("MISSING " + inst)
        continue
    for k, v in params.items():
        if isinstance(v, list):
            MEL.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v))
        else:
            MEL.set_material_instance_scalar_parameter_value(mi, k, float(v))
    unreal.EditorAssetLibrary.save_asset(MATS + inst)
    log.append("params %s (%d)" % (inst, len(params)))

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}

s = CFG.get("sun")
if s and "L_Sun" in A:
    sun = A["L_Sun"]
    c = sun.get_component_by_class(unreal.DirectionalLightComponent)
    c.set_editor_property("intensity", s["intensity"])
    c.set_editor_property("light_color", unreal.Color(*s["color"]))
    c.set_editor_property("atmosphere_sun_light", True)
    if "source_angle" in s:
        c.set_editor_property("light_source_angle", s["source_angle"])
    sun.set_actor_rotation(unreal.Rotator(0.0, s["pitch"], s["yaw"]), False)
    log.append("sun %.1f lux pitch %.0f yaw %.0f" % (s["intensity"], s["pitch"], s["yaw"]))

k = CFG.get("skylight")
if k and "L_Sky" in A:
    c = A["L_Sky"].get_component_by_class(unreal.SkyLightComponent)
    mode = k.get("source", "capture")
    if mode == "cubemap":
        # Decouples AMBIENT from the sky texture: with real-time capture, brightening the
        # sky also brightens every surface (and the water most of all). A specified-cubemap
        # skylight with no cubemap uses light_color as flat ambient instead.
        c.set_editor_property("real_time_capture", False)
        c.set_editor_property("source_type",
                              unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
        c.set_editor_property("cubemap", None)
    else:
        c.set_editor_property("real_time_capture", True)
        c.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_CAPTURED_SCENE)
    c.set_editor_property("intensity", k["intensity"])
    if "threshold" in k:
        c.set_editor_property("sky_distance_threshold", k["threshold"])
    if "color" in k:
        # warm tint approximates limestone bounce; a neutral skylight lifts blue fastest,
        # but the reference shadows are deficient in RED, not blue
        c.set_editor_property("light_color", unreal.Color(*k["color"]))
    if "occlusion" in k:
        c.set_editor_property("occlusion_max_distance", k["occlusion"])
    log.append("skylight %.2f" % k["intensity"])

f = CFG.get("fog")
if f and "ENV_HeightFog" in A:
    c = A["ENV_HeightFog"].get_component_by_class(unreal.ExponentialHeightFogComponent)
    for prop, key in (("fog_density", "density"), ("fog_height_falloff", "falloff"),
                      ("fog_max_opacity", "max_opacity"), ("start_distance", "start_distance")):
        if key in f:
            c.set_editor_property(prop, f[key])
    if "inscatter" in f:
        c.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(*f["inscatter"]))
    log.append("fog density %.4f" % f.get("density", -1))

p = CFG.get("post")
if p and "PPV_Island_Cinematic" in A:
    pv = A["PPV_Island_Cinematic"]
    st = pv.get_editor_property("settings")
    def setp(over, name, val):
        st.set_editor_property(over, True)
        st.set_editor_property(name, val)
    if "exposure_bias" in p:
        setp("override_auto_exposure_bias", "auto_exposure_bias", p["exposure_bias"])
    if "min_brightness" in p:
        setp("override_auto_exposure_min_brightness", "auto_exposure_min_brightness", p["min_brightness"])
    if "max_brightness" in p:
        setp("override_auto_exposure_max_brightness", "auto_exposure_max_brightness", p["max_brightness"])
    if "saturation" in p:
        setp("override_color_saturation", "color_saturation", unreal.Vector4(*p["saturation"]))
    if "contrast" in p:
        setp("override_color_contrast", "color_contrast", unreal.Vector4(*p["contrast"]))
    if "gamma" in p:
        setp("override_color_gamma", "color_gamma", unreal.Vector4(*p["gamma"]))
    if "gain" in p:
        setp("override_color_gain", "color_gain", unreal.Vector4(*p["gain"]))
    if "bloom" in p:
        setp("override_bloom_intensity", "bloom_intensity", p["bloom"])
    # Per-RANGE grading. The sky sits in highlights and the water in midtones, so these
    # decouple a trade that whole-image `gain` cannot: lifting sky blue via global gain
    # also lifts the water, which does not want it.
    for key, over, name in (
            ("gain_highlights", "override_color_gain_highlights", "color_gain_highlights"),
            ("gain_midtones", "override_color_gain_midtones", "color_gain_midtones"),
            ("gain_shadows", "override_color_gain_shadows", "color_gain_shadows"),
            ("sat_highlights", "override_color_saturation_highlights", "color_saturation_highlights"),
            ("sat_midtones", "override_color_saturation_midtones", "color_saturation_midtones")):
        if key in p:
            setp(over, name, unreal.Vector4(*p[key]))
    if "highlights_min" in p:
        setp("override_color_correction_highlights_min", "color_correction_highlights_min",
             p["highlights_min"])
    if "shadows_max" in p:
        setp("override_color_correction_shadows_max", "color_correction_shadows_max",
             p["shadows_max"])
    # film curve: the shoulder is what compresses bright sky
    for key, over, name in (("film_slope", "override_film_slope", "film_slope"),
                            ("film_toe", "override_film_toe", "film_toe"),
                            ("film_shoulder", "override_film_shoulder", "film_shoulder"),
                            ("film_white_clip", "override_film_white_clip", "film_white_clip")):
        if key in p:
            setp(over, name, p[key])
    pv.set_editor_property("settings", st)
    log.append("post " + ", ".join(p.keys()))

for lbl in CFG.get("hide", []):
    if lbl in A:
        A[lbl].set_editor_property("hidden", True)
        log.append("hide " + lbl)
for lbl in CFG.get("show", []):
    if lbl in A:
        A[lbl].set_editor_property("hidden", False)
        log.append("show " + lbl)

les.save_current_level()
open(os.path.join(SP, "grade_log.json"), "w").write(json.dumps(log, indent=1))
unreal.SystemLibrary.quit_editor()
