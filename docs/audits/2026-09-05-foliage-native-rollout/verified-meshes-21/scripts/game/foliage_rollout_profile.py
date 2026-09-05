"""Fixed 21-prototype rollout and 18,367-placement contract; pure host code."""
from pathlib import Path
import csv
import hashlib
import importlib.util
import json
import math
_spec = importlib.util.spec_from_file_location("_rollout_pilot_profile", Path(__file__).with_name("foliage_pilot_profile.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)
require, sha, encoded, safe_run, inside, bound_source = (_base.require, _base.sha, _base.encoded, _base.safe_run, _base.inside, _base.bound_source)
MODULE, PLAN, PLAN_SHA = _base.MODULE, _base.PLAN, _base.PLAN_SHA

ROOT = Path(__file__).resolve().parents[2]
NAMES = tuple(f"SM_Veg_{family}_{i:02d}" for family, count in
              (("broadleaf_a", 6), ("broadleaf_b", 6), ("broadleaf_rim", 6), ("small_tree", 3)) for i in range(count))
DESTINATION = "/Game/SeaplaneVR/Island/FoliageRuntime_V1"
MAP = "/Game/SeaplaneVR/Maps/L_IslandJourney_V1"
WORLD = MAP + ".L_IslandJourney_V1"
BP = "/Game/SeaplaneVR/Environment/Blueprints/BP_VegHISM"
NATIVE = "docs/audits/2026-09-05-foliage-native-rollout/native/native-profile.json"
NATIVE_SHA = "e5e1c53dc2e22b2d5fde1231fc7ca4c90e0604791bf4e14b96713e01636313de"
PILOT_SHA = "d7fd195aee6a172a9d521d8e862b80196c154d8eb0f48714dee61b363ffecf8f"
TRIANGLE_BOUNDS = "docs/audits/2026-09-05-foliage-native-rollout/cycle-2/triangle-bounds.json"
TRIANGLE_BOUNDS_SHA = "30e73a6c3e8e82059730e9bb35a8eb0748d3a7a1f0bd6ef9f15b61d923ca63d5"
PILOT_INPUTS = dict(zip((f"gates/foliage-pilot/foliage-pilot-{run}/{file}.json" for run in
    ("import-1", "fresh-audit-1") for file in ("receipt", "host-verification")), (
    "4e0b341851734009da202d63e33ffb748404f9f9c4cbfd6e8cb844ae7382c56a",
    "8c20a2825a41dbc8ca4e85a2cbb869170079b86f5551547031d4dbfa3a6cb3b6",
    "1a47961d49f29a555392a1122ea705b8e5973d159d8adfdd027de7450769abab",
    "4225d078ec8ff271457032bbe67ff3285b434a8f1b73530ddf5c8af091ee97eb")))


def package(root, name):
    require(name in NAMES, "unknown exact prototype")
    return root / "unreal/SeaplaneVR/Content/SeaplaneVR/Island/FoliageRuntime_V1" / (name + ".uasset")


def unchanged(root, bindings):
    for file, digest in bindings.items():
        require(sha(bound_source(root, file)) == digest, "bound bytes changed: " + file)


def native_source_bindings(root):
    require(sha(root / NATIVE) == NATIVE_SHA, "rollout native profile changed")
    profile = json.loads((root / NATIVE).read_text())
    require(profile["existing_navigation_files"] == "UNCHANGED" and tuple(profile["names"]) == NAMES
            and len(profile["files"]) == 2, "wrong native rollout scope")
    result = {NATIVE: NATIVE_SHA}
    for path, row in profile["files"].items():
        raw = inside(root, path).read_bytes()
        require(hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest() == row["sha256"], "native rollout source differs")
        result[path] = hashlib.sha256(raw).hexdigest()
    return result


def profile(root=ROOT, package_root=None):
    """package_root supports A host preparation only; editor supplies no override."""
    package_root = package_root or root
    require(sha(root / PLAN) == PLAN_SHA, "frozen 21-prototype plan changed")
    plan = json.loads((root / PLAN).read_text())
    require(tuple(row["prototype"] for row in plan["prototypes"]) == NAMES and plan["instance_count"] == 18367,
            "fixed prototype/instance inventory differs")
    require(sha(root / TRIANGLE_BOUNDS) == TRIANGLE_BOUNDS_SHA, "triangle bounds supplement changed")
    supplemental = json.loads((root / TRIANGLE_BOUNDS).read_text())
    require(supplemental.get("schema") == "foliage-triangle-bounds-v1" and supplemental["plan_sha256"] == PLAN_SHA
            and set(supplemental["prototypes"]) == set(NAMES), "wrong triangle bounds scope")
    inputs = {PLAN: PLAN_SHA, TRIANGLE_BOUNDS: TRIANGLE_BOUNDS_SHA}
    for row in plan["prototypes"]:
        name = row["prototype"]
        require(row["source_mesh"] == "/Game/Generated/Island/Foliage/" + name + "." + name
                and row["derivative_mesh_proposed"] == DESTINATION + "/" + name + "." + name,
                "prototype path mapping differs")
        for binding in [row["csv"]] + [lod[k] for lod in row["lods"] for k in ("source_arrays", "fbx", "serialized_arrays") if k in lod]:
            require(sha(inside(root, binding["file"])) == binding["sha256"], "frozen foliage payload changed")
            inputs[binding["file"]] = binding["sha256"]
        require(set(supplemental["prototypes"][name]) == {"1", "2", "3"}, "missing triangle bounds LOD")
        for lod in row["lods"][1:]:
            measured = supplemental["prototypes"][name][str(lod["lod"])]
            require(measured["serialized_arrays"] == lod["serialized_arrays"] and measured["fbx"] == lod["fbx"]
                and measured["triangles"] == lod["triangles"]
                and measured["all_control_point_bounds_unreal_cm"] == lod["bounds_unreal_cm"], "triangle bounds source differs")
            lod["triangle_bounds_unreal_cm"] = measured["triangle_bounds_unreal_cm"]
    protected = {row["file"]: row["sha256"] for row in plan["current_readonly_package_checks"].values()}
    unchanged(package_root, protected)
    unchanged(package_root, PILOT_INPUTS)
    require(sha(package(package_root, NAMES[0])) == PILOT_SHA, "accepted first prototype changed")
    return {"plan": plan, "input_hashes": inputs, "protected_hashes": protected,
            "pilot_hashes": PILOT_INPUTS, "screen_sizes": plan["runtime_policy_proposed"]["screen_sizes"]}


def check_triangle_bounds(actual, expected):
    wanted = expected.get("triangle_bounds_unreal_cm", expected["bounds_unreal_cm"])
    require(len(actual) == 2 and all(len(row) == 3 for row in actual)
        and all(math.isfinite(value) for row in actual for value in row), "invalid native bounds")
    require(max(abs(x-y) for a,b in zip(actual, wanted) for x,y in zip(a,b)) <= .02,
            "native bound/units/axes differ")


def native_file(root, row, run_id, kind="file"):
    require(row.get("ok") is True and row.get("schema") == "foliage-pilot-native-v1"
            and row.get("acceptance_eligible") is False and row.get("run_id") == run_id, "unbound native readback")
    name = row.get("mesh", "").rsplit(".", 1)[-1]
    require(name in NAMES and row.get("role") in ("original", "derivative"), "wrong native identity")
    prefix = "/Game/Generated/Island/Foliage" if row["role"] == "original" else DESTINATION
    require(row["mesh"] == prefix + "/" + name + "." + name, "outside exact native scope")
    require(type(row.get("lod")) is int and 0 <= row["lod"] <= (0 if row["role"] == "original" else 3), "wrong native LOD")
    require(kind in ("file", "material_file") and 1 <= len(run_id) <= 80 and all(x.isascii() and (x.isalnum() or x in "-_") for x in run_id), "unsafe native file")
    suffix = ".bin" if kind == "file" else ".materials.bin"
    expected = (root / "unreal/SeaplaneVR/Saved/FoliagePilot" / run_id / f"{row['role']}_{name}_LOD{row['lod']}{suffix}").resolve()
    require(Path(row[kind]).resolve() == expected and expected.is_file(), "native evidence path differs")
    require(sha(expected) == row["sha256" if kind == "file" else "material_sha256"], "native evidence bytes changed")
    return expected


def poses(root, row):
    binding = row["csv"]
    require(sha(inside(root, binding["file"])) == binding["sha256"], "placement CSV changed")
    with (root / binding["file"]).open(newline="") as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == "instance_id,x_m,y_m,z_m,qx,qy,qz,qw,sx,sy,sz".split(","), "CSV schema differs")
        result = []
        for item in reader:
            v = [float(item[k]) for k in reader.fieldnames[1:]]
            require(all(math.isfinite(x) for x in v) and v[7:] == [1, 1, 1]
                    and abs(sum(x*x for x in v[3:7]) - 1) <= 4e-6, "nonfinite/scale/quaternion placement defect")
            result.append([item["instance_id"], [v[0]*100, -v[1]*100, v[2]*100],
                           [-v[3], v[4], -v[5], v[6]], [1., 1., 1.]])
    require(len(result) == row["instance_count"] and len({r[0] for r in result}) == len(result), "instance count/identity differs")
    require(hashlib.sha256(encoded(result)).hexdigest() == row["expected_world_poses_digest"], "world pose digest differs")
    return result


def verify_pose(actual, expected):
    """Native position/xyzw/scale versus source; sign-equivalent quaternions allowed."""
    require(len(actual) == 10 and all(math.isfinite(x) for x in actual), "invalid native pose")
    position, quat, scale = actual[:3], actual[3:7], actual[7:]
    require(max(abs(a-b) for a,b in zip(position, expected[1])) <= .02, "position differs")
    require(max(abs(x-1) for x in scale) <= 1e-6, "native tree scale differs")
    norm = math.sqrt(sum(x*x for x in quat))
    expected_norm = math.sqrt(sum(x*x for x in expected[2]))
    require(abs(norm-1) <= 2e-6, "native quaternion not unit")
    dot = min(1., abs(sum(a*b for a,b in zip(quat, expected[2])) / (norm * expected_norm)))
    require(math.degrees(2*math.acos(dot)) <= .001, "native orientation differs")


def validate_surface_checkpoint(record, run_id, map_sha=None):
    require(record.get("schema") == "production-aircraft-surfaces-v1" and record.get("mode") == "AUDIT"
        and record.get("run_id") == run_id and record.get("map") == MAP and record.get("ok") is True
        and record.get("result") == "FRESH_TEN_OVERRIDES_VERIFIED" and record.get("acceptance_eligible") is False
        and record.get("fresh_process_audit") is True and record.get("protected_unchanged") is True
        and record.get("source_inputs_unchanged") is True and len(record.get("component_paths", {})) == 10
        and len(set(record["component_paths"].values())) == 10, "successful fresh ten-override surface baseline required")
    require(map_sha is None or record.get("map_sha256") == map_sha, "saved surface baseline map differs")
