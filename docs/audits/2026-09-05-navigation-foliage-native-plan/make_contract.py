"""Host-only foliage handoff; reads frozen sources and writes this directory only."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
A = HERE.parents[2]
P = A / "docs/audits/2026-09-05-navigation-foliage"
L = A / "docs/audits/2026-09-05-navigation-foliage-lods"
P_SHA = "04af09063cc57c1de7de95e0381dd1d598ad003a919c9ae85eead6797ba943e1"
L_SHA = "ddb3cd3ac541a0088567b67a667eb86701a72f987e9ec8dbe56099984f37211c"
AUDIT_SHA = "c58dd0212593b2bc8ef1a8ea615df48bf02835790ec821ec53319aa895428a86"
NAMES = tuple(f"SM_Veg_{family}_{i:02d}" for family, count in
              (("broadleaf_a", 6), ("broadleaf_b", 6), ("broadleaf_rim", 6), ("small_tree", 3)) for i in range(count))
OLD = "/Game/Generated/Island/Foliage/"
NEW = "/Game/SeaplaneVR/Island/FoliageRuntime_V1/"
MAT = "/Game/SeaplaneVR/Environment/Materials/"
ROLES = {"MAT_Bark": MAT + "MI_Bark_Island.MI_Bark_Island", **{
    name: MAT + "MI_Leaves_Mid.MI_Leaves_Mid" for name in
    ("MAT_Leaf_Broadleaf", "MAT_Leaf_Broadleaf_Mid", "MAT_Leaf_Broadleaf_Dark")}}
HEADER = "instance_id,x_m,y_m,z_m,qx,qy,qz,qw,sx,sy,sz".split(",")


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def bind(root, relative, expected):
    path = (root / relative).resolve()
    require(path.is_relative_to(root.resolve()), "input outside frozen source root")
    require(sha(path) == expected, "input hash mismatch: " + relative)
    return {"file": path.relative_to(A).as_posix(), "sha256": expected}


def pose(row, saved, name):
    require(set(row) == set(HEADER), "CSV columns changed")
    require(row["instance_id"] == saved["id"] and saved["prototype_id"] == name
            and saved["batch_id"] == "navveg:" + name, "instance identity mismatch")
    values = np.array([float(row[key]) for key in HEADER[1:]], dtype=float)
    require(np.isfinite(values).all(), "nonfinite instance")
    pos, quat, scale = values[:3], values[3:7], values[7:]
    require(np.array_equal(scale, [1, 1, 1]), "prototype scale changed")
    require(abs(np.linalg.norm(quat) - 1) <= 2e-6, "non-unit instance quaternion")
    require(np.array_equal(pos, saved["position_source_m"])
            and np.array_equal(quat, saved["quaternion_source_xyzw"])
            and np.array_equal(scale, saved["scale"]), "CSV differs from saved Blender readback")
    ue_pos, ue_quat = pos * [100, -100, 100], quat * [-1, 1, -1, 1]
    require(np.array_equal(ue_pos, saved["position_unreal_cm"])
            and np.array_equal(ue_quat, saved["quaternion_unreal_xyzw"]), "saved Unreal conversion mismatch")
    return [saved["id"], ue_pos.tolist(), ue_quat.tolist(), scale.tolist()]


def array_facts(path, slots, triangles, lower):
    with np.load(path, allow_pickle=False) as data:
        expected = {"vertices_cm", "faces", "material_indices", "corner_normals"} if lower else {
            "vertices", "faces", "material_indices", "corner_normals", "smooth"}
        require(set(data.files) == expected, "unexpected source channels")
        verts = data["vertices_cm"] if lower else data["vertices"].astype(float) * 100
        faces, material, normals = data["faces"], data["material_indices"], data["corner_normals"]
        require(verts.ndim == 2 and verts.shape[1] == 3 and np.isfinite(verts).all(), "invalid vertices")
        require(faces.shape == (triangles, 3) and faces.min() >= 0 and faces.max() < len(verts), "invalid topology/count")
        require(material.shape == (triangles,) and material.min() >= 0 and material.max() < len(slots), "invalid material membership")
        require(normals.ndim == 2 and normals.shape[1] == 3 and (not lower or normals.shape[0] == triangles * 3) and np.isfinite(normals).all()
                and np.max(np.abs(np.linalg.norm(normals, axis=1) - 1)) < .002, "invalid corner normals")
        require(len(slots) == len(set(slots)) and set(slots) <= ROLES.keys(), "unknown/duplicate material role")
        points = verts * [1, -1, 1]
        return {"bounds_unreal_cm": [points.min(0).tolist(), points.max(0).tolist()],
                "triangles": triangles, "material_slots": slots,
                "normal_layout": "serialized triangle corners" if lower else "original polygon loops; use native original-to-clone preservation for LOD0 normals",
                "triangles_by_imported_slot": {s: int(np.count_nonzero(material == i)) for i, s in enumerate(slots)},
                "material_indices_i32le_sha256": hashlib.sha256(material.astype("<i4").tobytes()).hexdigest(),
                "serialized_space": "source-local centimetres; native XYZ=(X,-Y,Z), normals=(Nx,-Ny,Nz)"}


def build(game):
    inputs = {"placement_profile": bind(P, "runtime-profile.json", P_SHA),
              "lod_profile": bind(L, "runtime-profile.json", L_SHA)}
    placement = json.loads((P / "runtime-profile.json").read_text())
    lods = json.loads((L / "runtime-profile.json").read_text())
    inputs["instances"] = bind(P, placement["persisted_instances"], placement["persisted_instances_sha256"])
    inputs["prototype_inventory"] = bind(P, placement["prototype_inventory"], placement["prototype_inventory_sha256"])
    inventory = {r["id"]: r for r in json.loads((P / placement["prototype_inventory"]).read_text())["prototypes"]}
    saved_rows = json.loads((P / placement["persisted_instances"]).read_text())["instances"]
    saved = {r["id"]: r for r in saved_rows}
    require(len(saved) == len(saved_rows) == placement["instance_count"] == 18367, "saved instance scope mismatch")
    audit_path = game / "gates/mcp/navigation-scene-audit-1/builder.json"
    require(sha(audit_path) == AUDIT_SHA, "historical native observation changed")
    audit = json.loads(audit_path.read_text())
    batches = {r["prototype_id"]: r for r in placement["batches"]}
    require(tuple(batches) == tuple(r["id"] for r in lods["prototypes"]) == NAMES, "exact 21 prototype order/scope mismatch")
    rows, used, native_packages = [], set(), {}
    for record in lods["prototypes"]:
        name = record["id"]
        batch, source = batches[name], inventory[name]
        original = OLD + name + "." + name
        require(batch["mesh"] == source["unreal_mesh"] == record["existing_native_mesh"] == original, "prototype package mismatch")
        require(batch["mesh_sha256"] == source["uasset_sha256"] == record["existing_package_sha256_before_lod_import"], "prototype pin mismatch")
        native = audit["observation"]["foliage_prototypes"][name]
        require(native["mesh"] == original, "historical mesh mapping mismatch")
        mapping = {r["imported_slot_name"]: r["target"] for r in native["material_plan_from_source_slots"]}
        require(mapping == record["material_mapping"] == batch["material_mapping"] == source["material_mapping"], "named material mapping mismatch")
        require(mapping == {s: ROLES[s] for s in source["source_slots"]}, "source material roles differ")
        package_file = game / "unreal/SeaplaneVR/Content/Generated/Island/Foliage" / (name + ".uasset")
        require(sha(package_file) == batch["mesh_sha256"], "current original package changed: " + name)
        native_packages[original.split(".")[0]] = {"file": package_file.relative_to(game).as_posix(), "sha256": batch["mesh_sha256"]}
        csv_binding = bind(P, batch["csv"], batch["csv_sha256"])
        with (P / batch["csv"]).open(newline="") as stream:
            reader = csv.DictReader(stream)
            require(reader.fieldnames == HEADER, "CSV header/order changed")
            transforms = []
            for row in reader:
                key = row["instance_id"]
                require(key in saved and key not in used, "missing/duplicate instance ID")
                used.add(key)
                transforms.append(pose(row, saved[key], name))
        require(len(transforms) == batch["count"] == record["placement_count"], "batch count mismatch")
        source0 = bind(L, record["source_lod0_arrays"], record["source_lod0_arrays_sha256"])
        levels = [{"lod": 0, "native_policy": "duplicate existing native LOD0; no LOD0 import",
                   "source_arrays": source0, **array_facts(A / source0["file"], source["source_slots"], record["lod0_triangles"], False)}]
        require([l["lod"] for l in record["lods"]] == [1, 2, 3], "missing/repeated lower LOD")
        for lod in record["lods"]:
            require(lod["canonical_model_geometry"] == name and lod["model_transform"] == "identity"
                    and lod["uv_channels"] == 0 and lod["collision"] is None and lod["nanite"] is False, "lower LOD import contract changed")
            array = bind(L, lod["serialized_arrays"], lod["serialized_arrays_sha256"])
            facts = array_facts(A / array["file"], lod["material_slots"], lod["triangles"], True)
            require(np.allclose(facts["bounds_unreal_cm"], lod["bounds_unreal_cm"], atol=.0001, rtol=0), "lower LOD bounds mismatch")
            levels.append({"lod": lod["lod"], "fbx": bind(L, lod["fbx"], lod["fbx_sha256"]),
                           "serialized_arrays": array, **facts})
        all_bounds = np.array([r["bounds_unreal_cm"] for r in levels])
        union = [all_bounds[:, 0].min(0).tolist(), all_bounds[:, 1].max(0).tolist()]
        require(np.allclose(union, record["all_lod_union_bounds_unreal_cm"], atol=.0001, rtol=0), "all-LOD bounds mismatch")
        rows.append({"prototype": name, "source_mesh": original, "source_package_sha256": batch["mesh_sha256"],
                     "derivative_mesh_proposed": NEW + name + "." + name,
                     "actor_label_proposed": "NAV_Veg_" + name, "actor_tag_proposed": "navruntime:foliage:" + name,
                     "batch_id": batch["id"], "instance_count": len(transforms), "csv": csv_binding,
                     "expected_world_poses_digest": hashlib.sha256(encoded(transforms)).hexdigest(),
                     "pose_digest_format": "canonical sorted-key compact JSON array in CSV order: [id,UE position cm,UE quaternion xyzw,scale]",
                     "material_mapping": mapping, "all_lod_union_bounds_unreal_cm": union, "lods": levels})
    require(used == set(saved), "not all frozen instances consumed")
    for package in ["/Game/SeaplaneVR/Environment/Blueprints/BP_VegHISM", MAT + "MI_Bark_Island", MAT + "MI_Leaves_Mid"]:
        observed = audit["current_referenced_package_sha256"][package]
        path = game / "unreal/SeaplaneVR/Content" / (package.removeprefix("/Game/") + ".uasset")
        require(sha(path) == observed["sha256"], "referenced BP/material package changed")
        native_packages[package] = {"file": path.relative_to(game).as_posix(), "sha256": observed["sha256"]}
    helper_files = ["scripts/game/import_navigation_runtime.py", "scripts/game/verify_navigation_import.py",
                    "scripts/game/foliage_material_slots.py", "scripts/game/foliage_source_slots.json",
                    "scripts/game/build_island_level.py", "scripts/game/import_cockpit_close.py",
                    "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Audit/SeaplaneNavigationAuditLibrary.cpp"]
    return {"schema": 1, "status": "SOURCE_CONTRACT_ONLY_NATIVE_IMPLEMENTATION_PENDING", "acceptance_eligible": False,
            "generator_sha256": sha(Path(__file__)),
            "reviewed_helper_sources": [{"file": name, "sha256": sha(game / name)} for name in helper_files],
            "source_inputs": inputs, "historical_native_audit": {"file": audit_path.relative_to(game).as_posix(), "sha256": AUDIT_SHA},
            "current_readonly_package_checks": native_packages, "prototype_count": 21, "instance_count": len(used),
            "lower_lod_files": 63, "production_map_proposed": "/Game/SeaplaneVR/Maps/L_IslandJourney_V1",
            "production_checkpoint": {"status": "REQUIRES_FRESH_ASSEMBLED_AUDIT", "editable_before": 266,
                                      "supplemental_before": 7, "editable_after_proposed": 287, "supplemental_after": 7},
            "runtime_policy_proposed": {"status": "UNTESTED_STARTING_VALUES_REVIEW_REQUIRED", "screen_sizes": [1, .15, .05, .01],
                "start_cull_distance_cm": 0, "end_cull_distance_cm": 150000, "fade_supported": False,
                "collision_profile": "NoCollision", "cast_shadow": True, "scale": [1, 1, 1],
                "instancing_seed": 42173, "notes": "Bind in game_tunables before MCP; no fade claim; compare end=0 control; no performance acceptance."},
            "triangle_instances_if_uniform_lod": [sum(r["instance_count"] * r["lods"][i]["triangles"] for r in rows) for i in range(4)],
            "native_prerequisites": ["Exact foliage readback allowlist; current NAVRDB01 endpoint rejects this namespace",
                "Per-triangle material membership readback; NAVRDB01 currently omits it",
                "Read base/extended mesh and rebuilt HISM bounds; verify all-LOD containment",
                "Read actual lower-LOD importer pipelines/offsets before invoking import_lod",
                "Fresh source-bound production checkpoint and stage-specific exact actor inventory"], "prototypes": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--game-root", type=Path, default=A.parent / "seaplane-vr-game")
    args = parser.parse_args()
    result = build(args.game_root.resolve())
    (HERE / "native-contract.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": result["status"], "prototypes": result["prototype_count"], "instances": result["instance_count"],
                      "native_contract_sha256": sha(HERE / "native-contract.json")}))
