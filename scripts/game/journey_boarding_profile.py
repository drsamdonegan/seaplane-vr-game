"""Pinned boarding source and frame conversion; no engine dependencies.

--stage copies the exact source receipts/export into this checkout's artifact folder.
It never overwrites different bytes. Unreal recipes consume only that staged bundle.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROFILE_ID = "s21-runtime-boarding-source-v1"
SOURCE = ROOT / "artifacts/aircraft" / PROFILE_ID
RUNTIME_SHA = "eaa86b9dbcd8765bc68b90d6f83e28e8c328b37dccd105110098c444b1c41d46"
EXPECTATIONS = HERE / "aircraft_profiles/s21_boarding_traversal_v1.json"
EXPECTATIONS_SHA = "07c7bdc57df9abd5e130099fe16cd784d8f5f6416889f6e333ef17b8fe5a78a9"
DESTINATION = "/Game/SeaplaneVR/Aircraft/Journey/Traversal_V1"
NAME = "SM_S21_CockpitTraversal"
ASSET = DESTINATION + "/" + NAME


def require(value, message):
    if not value:
        raise RuntimeError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def pin_rows(runtime):
    rows = [{"path": "runtime-profile.json", "sha256": RUNTIME_SHA}]
    rows += [runtime[k] for k in ("source_blend", "source_profile", "traversal_fbx")]
    rows += [runtime["clearance"]["report"], *runtime["evidence"].values()]
    return rows


def validate(folder=SOURCE):
    folder = Path(folder).resolve()
    require(sha(folder / "runtime-profile.json") == RUNTIME_SHA, "boarding runtime profile bytes differ")
    runtime = load(folder / "runtime-profile.json")
    require(runtime["profile_id"] == PROFILE_ID and runtime["acceptance_eligible"] is False, "wrong source profile")
    pins = {}
    for row in pin_rows(runtime):
        target = (folder / row["path"]).resolve()
        require(target.is_relative_to(folder), "source path escapes pinned bundle")
        require(sha(target) == row["sha256"], "source hash differs: " + row["path"])
        if "bytes" in row:
            require(target.stat().st_size == row["bytes"], "source size differs: " + row["path"])
        pins[row["path"]] = row["sha256"]
    require(sha(EXPECTATIONS) == EXPECTATIONS_SHA, "native import expectation bytes differ")
    expected = load(EXPECTATIONS)
    require(expected["runtime_profile_sha256"] == RUNTIME_SHA
            and expected["source_fbx_sha256"] == runtime["traversal_fbx"]["sha256"], "expectation source mismatch")
    require(expected["owner"]["name"] == NAME and expected["owner"]["triangle_count"] == 1140
            and expected["ucx_count"] == len(expected["ucx"]) == 26, "wrong source inventory")
    require([r["name"] for r in expected["ucx"]] == runtime["traversal"]["expected_ucx_names"], "UCX identities differ")
    clearance = load(folder / runtime["clearance"]["report"]["path"])
    require(clearance["head_nominal"]["clear"] is True and clearance["head_nominal_radius_cm"] == 10
            and clearance["hands_radius_cm"] == 4 and len(clearance["hands"]) == 4,
            "nominal head/hand measurement missing")
    require(all(row["hand_sphere"]["clear"] and row["target_sphere"]["clear"]
                and not row["camera_segment_hits"] for row in clearance["hands"]), "source hand/reach obstruction")
    require(len(clearance["exits"]) == 2 and all(r["supported"] and r["aircraft_capsule"]["clear"]
                for r in clearance["exits"]), "source dock exit clearance missing")
    require(not runtime["clearance"]["full_seat_adjustment_envelope_clear"]
            and not clearance["standing_cockpit_capsule"]["clear"], "known source limitations must stay explicit")
    return runtime, expected, pins


def visual_locations(runtime, l1):
    """Convert only root-attached visuals; nested PropDisc retains its local offset."""
    source_origin = runtime["traversal"]["physics_reference"]["origin_source_root_cm"]
    origin = [source_origin[0], -source_origin[1], source_origin[2]]
    require(origin == l1["identities"]["Hull"]["world_origin_cm"], "Hull frame differs from recovered L1")
    result = {}
    for name in l1["meshes"]:
        identity = l1["identities"][name]
        require(identity["rotation_deg"] == [0, 0, 0] and identity["scale"] == [1, 1, 1], "unsupported source transform")
        nested = identity["parent"] in l1["meshes"]
        result[name] = list(identity["local_origin_cm"]) if nested else [identity["world_origin_cm"][i] - origin[i] for i in range(3)]
        if name == runtime["throttle_runtime_override"]["component_source_name"]:
            require(not nested, "throttle no longer attaches directly to physics root")
            result[name] = [result[name][i] + runtime["throttle_runtime_override"]["unreal_translation_delta_cm"][i] for i in range(3)]
    require(result["Hull"] == [0, 0, 0], "Hull must have identity translation in its own frame")
    require(max(abs(a-b) for a,b in zip(result["Throttle"], runtime["throttle_runtime_override"]["translation_in_physics_cm"])) < 0.001,
            "left-throttle conversion disagrees with persisted source")
    return result


def pose_from_record(record):
    require(record["quaternion_xyzw"] == [0, 0, 0, 1] and record.get("scale", [1, 1, 1]) == [1, 1, 1],
            "authored anchor must remain rigid/unrotated")
    xyz = record["translation_cm"]
    require(len(xyz) == 3 and all(math.isfinite(v) for v in xyz), "invalid authored anchor")
    return {"location_cm": xyz, "rotation_deg": [0, 0, 0]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, help="A's exact frozen candidate-v2 directory")
    args = parser.parse_args()
    folder = args.stage.resolve() if args.stage else SOURCE
    runtime, expected, pins = validate(folder)
    if args.stage:
        for relative, digest in pins.items():
            target = SOURCE / relative
            if target.exists():
                require(sha(target) == digest, "refusing to overwrite staged input: " + relative)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(folder / relative, target)
            require(sha(target) == digest, "staged copy hash differs")
        validate()
    print(json.dumps({"result": "PASS_SOURCE_ONLY", "bundle": str(SOURCE if args.stage else folder),
                      "files": len(pins), "ucx": 26, "triangles": 1140, "acceptance_eligible": False}))
