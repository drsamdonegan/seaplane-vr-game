"""Put a LevelSequenceActor in L_Island that auto-plays the flythrough, for perf_probe.ps1 -Mode sequence.

Run once in the editor (run_ue.ps1 -Script scripts/game/make_perf_actor.py, or via the full
editor if the commandlet cannot save). Idempotent: a previous gen:perf actor is removed first.
The sequence itself is built by tools/unreal_art/mkseq.py from spec_fly.json
(LS_IslandFlythrough, 14.8 s); this actor loops it so a 60 s capture sees ~4 laps.
"""
import unreal

MAP = "/Game/SeaplaneVR/Maps/L_Island"
SEQ = "/Game/SeaplaneVR/Cinematics/LS_IslandFlythrough.LS_IslandFlythrough"
TAG = "gen:perf"

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level(MAP)

for a in eas.get_all_level_actors():
    if TAG in [str(t) for t in a.tags]:
        eas.destroy_actor(a)

seq = unreal.EditorAssetLibrary.load_asset(SEQ)
if seq is None:
    raise SystemExit("sequence missing: %s -- build it with tools/unreal_art/mkseq.py + spec_fly.json first" % SEQ)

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
n = sum(1 for a in eas.get_all_level_actors() if TAG in [str(t) for t in a.tags])
print("PERF_ACTOR save=%s verified_count=%d" % (ok, n))
if n != 1:
    raise SystemExit("perf actor did not persist -- is another UnrealEditor holding the project?")
