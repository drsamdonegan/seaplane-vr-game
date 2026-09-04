import unreal, math, json, os

SPEC = json.load(open(os.environ["SEAPLANE_SPEC"]))
MAP  = "/Game/SeaplaneVR/Maps/L_Island"
PKG  = "/Game/SeaplaneVR/Cinematics"
NAME = SPEC["name"]; FPS = SPEC.get("fps", 30)
INTERP = SPEC.get("interp", "auto")
HOLD = SPEC.get("hold", 15)

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level(MAP)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

def look_rot(p, t):
    d = (t[0]-p[0], t[1]-p[1], t[2]-p[2])
    return math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), math.degrees(math.atan2(d[1], d[0]))

keys = []; prev = None
for i, w in enumerate(SPEC["poses"]):
    p, t = w["pos"], w["look"]
    f = int(round(w["t"]*FPS)) if "t" in w else i*HOLD
    pitch, yaw = look_rot(p, t)
    if prev is not None:
        while yaw - prev > 180.0:  yaw -= 360.0
        while yaw - prev < -180.0: yaw += 360.0
    prev = yaw
    keys.append((f, [p[0]*100.0, p[1]*100.0, p[2]*100.0], [0.0, pitch, yaw]))
end = keys[-1][0] + (HOLD if INTERP == "constant" else 0)

cam = eas.spawn_actor_from_class(unreal.CineCameraActor, unreal.Vector(0,0,0))
cc = cam.camera_component
fb = cc.filmback; fb.sensor_width = 36.0; fb.sensor_height = 20.25
if "sensor_width" in SPEC:
    fb.sensor_width = float(SPEC["sensor_width"])
    fb.sensor_height = fb.sensor_width * 9.0 / 16.0
cc.set_editor_property("filmback", fb)
cc.set_editor_property("current_focal_length", SPEC.get("focal", 20.0))
cc.set_editor_property("current_aperture", float(SPEC.get("aperture_fstop", 8.0)))
fs = cc.focus_settings; fs.focus_method = unreal.CameraFocusMethod.DISABLE
cc.set_editor_property("focus_settings", fs)

tools = unreal.AssetToolsHelpers.get_asset_tools()
path = "%s/%s" % (PKG, NAME)
if unreal.EditorAssetLibrary.does_asset_exist(path):
    if not unreal.EditorAssetLibrary.delete_asset(path):
        raise RuntimeError("could not replace existing sequence: %s" % path)
seq = tools.create_asset(NAME, PKG, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
if seq is None:
    raise RuntimeError("could not create sequence: %s" % path)
seq.set_display_rate(unreal.FrameRate(FPS, 1))
seq.set_playback_start(0); seq.set_playback_end(end)

binding = seq.add_spawnable_from_instance(cam); eas.destroy_actor(cam)
track = binding.add_track(unreal.MovieScene3DTransformTrack)
sec = track.add_section(); sec.set_range(0, end)
ch = sec.get_all_channels()
KI = unreal.MovieSceneKeyInterpolation.CONSTANT if INTERP == "constant" else unreal.MovieSceneKeyInterpolation.AUTO
for (f, loc, rot) in keys:
    fn = unreal.FrameNumber(f)
    for j in range(3): ch[j].add_key(fn, loc[j], interpolation=KI)
    for j in range(3): ch[3+j].add_key(fn, rot[j], interpolation=KI)

hide = set(SPEC.get("hide", []))
if hide:
    found = [a for a in eas.get_all_level_actors() if a.get_actor_label() in hide]
    for a in found:
        b = seq.add_possessable(a)
        vt = b.add_track(unreal.MovieSceneVisibilityTrack)
        vs = vt.add_section(); vs.set_range(0, end)
        vs.get_all_channels()[0].set_default(True)   # bHidden = True
    print("HIDE_APPLIED %d/%d" % (len(found), len(hide)))

cut = seq.add_track(unreal.MovieSceneCameraCutTrack)
cs = cut.add_section(); cs.set_range(0, end)
try: bid = unreal.MovieSceneSequenceExtensions.make_binding_id(seq, binding)
except Exception:
    bid = unreal.MovieSceneObjectBindingID(); bid.set_editor_property("guid", binding.get_id())
cs.set_camera_binding_id(bid)

saved = unreal.EditorAssetLibrary.save_asset(path)
if not saved or not unreal.EditorAssetLibrary.does_asset_exist(path):
    raise RuntimeError("sequence did not save: %s" % path)
unreal.log("SEQ_OK %s end=%d dur=%.2fs" % (path, end, end/float(FPS)))
unreal.SystemLibrary.quit_editor()
