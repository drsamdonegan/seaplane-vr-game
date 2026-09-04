"""Put a LevelSequenceActor in L_Island that auto-plays the flythrough, for perf_probe.ps1 -Mode sequence.

Run once in the editor (run_ue.ps1 -Script scripts/game/make_perf_actor.py, or via the full
editor if the commandlet cannot save). Idempotent: a previous gen:perf actor is removed first.
The sequence itself is built by tools/unreal_art/mkseq.py from spec_fly.json
(LS_IslandFlythrough, a closed 60 s route); this actor loops it for long captures.
"""
import hashlib
import json
import os

import unreal

MAP = "/Game/SeaplaneVR/Maps/L_Island"
SEQ = "/Game/SeaplaneVR/Cinematics/LS_IslandFlythrough.LS_IslandFlythrough"
TAG = "gen:perf"


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level(MAP)

for a in eas.get_all_level_actors():
    if TAG in [str(t) for t in a.tags]:
        eas.destroy_actor(a)

seq = unreal.EditorAssetLibrary.load_asset(SEQ)
if seq is None:
    raise SystemExit("sequence missing: %s -- build it with tools/unreal_art/mkseq.py + spec_fly.json first" % SEQ)
display_rate = seq.get_display_rate()
rate_numerator = int(display_rate.get_editor_property("numerator"))
rate_denominator = int(display_rate.get_editor_property("denominator"))
duration_frames = int(seq.get_playback_end())
duration_seconds = duration_frames * rate_denominator / float(rate_numerator)

actor = eas.spawn_actor_from_class(unreal.LevelSequenceActor, unreal.Vector(0, 0, 0))
actor.set_sequence(seq)
ps = actor.get_editor_property("playback_settings")
ps.set_editor_property("auto_play", True)
ps.set_editor_property("loop_count", unreal.MovieSceneSequenceLoopCount(value=-1))
actor.set_editor_property("playback_settings", ps)
actor.tags = [unreal.Name(TAG)]
actor.set_actor_label("PerfFlythrough")

ok = les.save_current_level()
# a True here has lied before (project lock held by an orphaned commandlet); verify by reloading
les.load_level(MAP)
persisted = [a for a in eas.get_all_level_actors() if TAG in [str(t) for t in a.tags]]
details = []
for saved_actor in persisted:
    saved_sequence = saved_actor.get_sequence()
    saved_settings = saved_actor.get_editor_property("playback_settings")
    saved_loop = saved_settings.get_editor_property("loop_count")
    loop_value = int(saved_loop.get_editor_property("value"))
    details.append({
        "label": saved_actor.get_actor_label(),
        "sequence": saved_sequence.get_path_name() if saved_sequence else None,
        "auto_play": bool(saved_settings.get_editor_property("auto_play")),
        "loop_count": loop_value,
    })

verified = (
    len(persisted) == 1
    and details[0]["label"] == "PerfFlythrough"
    and details[0]["sequence"] == SEQ
    and details[0]["auto_play"]
    and details[0]["loop_count"] == -1
)
content_dir = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())
map_file = os.path.join(content_dir, "SeaplaneVR", "Maps", "L_Island.umap")
sequence_file = os.path.join(content_dir, "SeaplaneVR", "Cinematics", "LS_IslandFlythrough.uasset")
game_root = os.path.abspath(os.path.join(unreal.Paths.project_dir(), "..", ".."))
spec_file = os.path.join(game_root, "tools", "unreal_art", "spec_fly.json")
result = {
    "ok": bool(ok and verified and abs(duration_seconds - 60.0) < 0.001),
    "save_returned": bool(ok),
    "verified_count": len(persisted),
    "level_actor_count": len(eas.get_all_level_actors()),
    "expected_sequence": SEQ,
    "sequence_timing": {
        "duration_frames": duration_frames,
        "display_rate_numerator": rate_numerator,
        "display_rate_denominator": rate_denominator,
        "duration_seconds": duration_seconds,
    },
    "actors": details,
    "artifacts": {
        "map": {"path": os.path.abspath(map_file), "sha256": sha256(map_file)},
        "sequence": {"path": os.path.abspath(sequence_file), "sha256": sha256(sequence_file)},
        "spec": {"path": os.path.abspath(spec_file), "sha256": sha256(spec_file)},
    },
}
result_path = os.path.abspath(os.path.join(unreal.Paths.project_dir(), "..", "..", "gates", "perf_actor.json"))
os.makedirs(os.path.dirname(result_path), exist_ok=True)
with open(result_path, "w", encoding="utf-8") as handle:
    json.dump(result, handle, indent=2, sort_keys=True)
unreal.log("PERF_ACTOR %s" % json.dumps(result, sort_keys=True))
if not result["ok"]:
    raise SystemExit("perf actor did not persist -- is another UnrealEditor holding the project?")
