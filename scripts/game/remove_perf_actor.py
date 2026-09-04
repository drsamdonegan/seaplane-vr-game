"""Remove only the temporary gen:perf camera actor from L_Island and prove it stayed gone."""
import hashlib
import json
import os

import unreal


MAP = "/Game/SeaplaneVR/Maps/L_Island"
TAG = "gen:perf"


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
level.load_level(MAP)
removed = 0
for actor in actors.get_all_level_actors():
    if TAG in [str(tag) for tag in actor.tags]:
        actors.destroy_actor(actor)
        removed += 1

saved = level.save_current_level()
level.load_level(MAP)
remaining = [
    actor.get_actor_label()
    for actor in actors.get_all_level_actors()
    if TAG in [str(tag) for tag in actor.tags]
]
map_file = os.path.join(
    unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()),
    "SeaplaneVR", "Maps", "L_Island.umap",
)
result = {
    "ok": bool(saved and not remaining),
    "removed_count": removed,
    "remaining": remaining,
    "save_returned": bool(saved),
    "level_actor_count": len(actors.get_all_level_actors()),
    "map": {"path": os.path.abspath(map_file), "sha256": sha256(map_file)},
}
result_path = os.path.abspath(
    os.path.join(unreal.Paths.project_dir(), "..", "..", "gates", "perf_actor_removed.json")
)
os.makedirs(os.path.dirname(result_path), exist_ok=True)
with open(result_path, "w", encoding="utf-8") as handle:
    json.dump(result, handle, indent=2, sort_keys=True)
unreal.log("PERF_ACTOR_REMOVED %s" % json.dumps(result, sort_keys=True))
if not result["ok"]:
    raise SystemExit("temporary perf actor did not stay removed")
