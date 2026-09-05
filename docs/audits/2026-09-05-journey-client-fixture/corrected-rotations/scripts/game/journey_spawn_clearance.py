"""Measured runtime fixture margin; frozen Blender near-approach stays unchanged."""
from copy import deepcopy
from pathlib import Path
import hashlib
import json

PROBE = "gates/mcp/journey-spawn-probe-2/builder.json"
PROBE_SHA = "ba1ba8fa49c190b4dba1a1c3984a61658493d4dd9b6bdb9018cc8ddbde3bb9f6"
OFFSET_CM = 2.0


def require(ok, message):
    if not ok: raise ValueError(message)


def measured_profile(root, profile):
    path = Path(root) / PROBE
    require(hashlib.sha256(path.read_bytes()).hexdigest() == PROBE_SHA, "Exact measured spawn probe changed")
    proof = json.loads(path.read_text(encoding="utf-8-sig"))
    require(proof["ok"] is True and proof["result"] == "PASS" and proof["mutation"] is False
        and proof["map"] == profile["map"] and proof["acceptance_eligible"] is False, "Wrong nonmutating fixture probe")
    original, raised = proof["measurements"]
    source = profile["runtime_profile"]["berth"]["near_approach_capsule_center_unreal_cm"]
    require(source == profile["player_start_world"]["location_cm"] == original["location_cm"]
        and original["offset_z_cm"] == 0 and original["single_sweep"]["initial_overlap"] is True
        and original["pawn_blocking_object_overlap"] is True, "Exact source contact defect differs")
    require(raised["offset_z_cm"] == OFFSET_CM and raised["location_cm"] == [source[0],source[1],source[2]+OFFSET_CM]
        and raised["single_sweep"]["blocking_hit"] is True and raised["single_sweep"]["initial_overlap"] is False
        and raised["single_sweep"]["impact_normal"] == [0.,0.,1.]
        and 1.99 < raised["single_sweep"]["distance_cm"] < 2.01
        and raised["pawn_blocking_object_overlap"] is False and not raised["object_overlap_components"], "Measured raised support/clearance differs")
    value = deepcopy(profile)
    value["player_start_world"]["location_cm"] = list(raised["location_cm"])
    value["player_start_clearance"] = {"schema":"fixture-spawn-clearance-v1", "source_location_cm":list(source),
        "runtime_offset_cm":[0.,0.,OFFSET_CM], "editor_probe_sha256":PROBE_SHA,
        "client_spawn_acceptance":False}
    return value, path
