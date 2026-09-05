"""Host-only binding of the frozen navigation runtime bundle; no Unreal imports."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from pathlib import Path, PurePosixPath

PROFILE_ID = "island-nav-900x30-runtime-v1"
DESTINATION = "/Game/SeaplaneVR/Island/NavRuntime_V1"
COUNTS = {"render": 36, "traversal_query": 36, "aircraft_safety": 35}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def relative_file(root, name):
    path = PurePosixPath(name)
    require(not path.is_absolute() and path.parts and not any(p in ("..", ".") for p in path.parts)
            and ":" not in name and "\\" not in name, "unsafe bundle path: " + name)
    resolved = (Path(root) / path).resolve()
    require(resolved.is_relative_to(Path(root).resolve()), "bundle symlink escapes root")
    return resolved


def bounds_ue(bounds):
    low, high = bounds
    return [[100 * low[0], -100 * high[1], 100 * low[2]],
            [100 * high[0], -100 * low[1], 100 * high[2]]]


def build(bundle):
    bundle = Path(bundle).resolve()
    runtime = load(bundle / "runtime-profile.json")
    require(runtime["schema_version"] == 1 and runtime["world_profile_id"] == PROFILE_ID
            and runtime["candidate_revision"] == "uv2-normalfix2"
            and runtime["status"] == "SOURCE_BUNDLE_VERIFIED_UNREAL_INTEGRATION_PENDING",
            "only the completed uv2 navigation source profile is supported")
    require(runtime["acceptance_eligible"] is False, "source profile cannot promote game acceptance")
    axis = runtime["source_axis_contract"]
    require(axis["unreal_cm_matrix"] == [[100, 0, 0], [0, -100, 0], [0, 0, 100]]
            and axis["fbx_vertex_units"] == "centimetres" and axis["fbx_unit_scale_factor"] == 1
            and axis["fbx_object_transform"] == "identity", "unreviewed export units/transform")
    require(runtime["counts"]["total_static_mesh_assets"] == 107
            and runtime["counts"]["total_fbx_files"] == 176
            and runtime["counts"]["explicit_lod_files"] == 69
            and runtime["counts"]["render_terrain_sectors"] == 23
            and runtime["counts"]["render_props"] == 13, "unexpected new-profile inventory")
    pins = {}

    def bind(name, expected=None):
        path = relative_file(bundle, name)
        require(path.is_file(), "missing source file: " + name)
        actual = sha(path)
        require(expected is None or expected == actual, "stale source file: " + name)
        require(name not in pins or pins[name] == actual, "conflicting source file: " + name)
        pins[name] = actual

    bind("runtime-profile.json")
    bind("saved-readback.json")
    bind("source-profile.json")
    saved = load(bundle / "saved-readback.json")
    bind(runtime["source_blend"]["path"], runtime["source_blend"]["sha256"])
    require(saved["sha256"] == runtime["source_blend"]["sha256"], "saved scene identity mismatch")
    for entry in [*runtime["verification"].values(), runtime["source_repair"], runtime["normal_repair"]]:
        bind(entry["path"], entry["sha256"])
    export_check = load(bundle / "export-verification.json")
    require(export_check["status"] == "PASS_SOURCE_EXPORT_ONLY"
            and export_check["saved_scene_sha256"] == saved["sha256"], "unverified final FBX export")
    require(load(bundle / "uv1-overlap-verification.json")["status"] == "PASS", "UV overlap evidence not passed")
    require(load(bundle / "navigation-verification.json")["status"] == "PASS_SAMPLED_SAVED_SOURCE_ROUTE",
            "saved navigation source survey not passed")
    checked = {e["file"]: e for e in export_check["exports"]}
    require(len(checked) == 176, "incomplete independent FBX evidence")
    assets = {}
    for row in runtime["assets"]:
        name, role = row["mesh_name"], row["role"]
        require(name not in assets and re.fullmatch(r"[A-Za-z0-9_]+", name) and role in COUNTS,
                "duplicate/unsafe/unrecognized asset")
        expected_role = "traversal_query" if name.startswith("COLQ_") else "aircraft_safety" if name.startswith("COLV_") else "render"
        require(role == expected_role, "canonical collision prefix/role mismatch")
        require(row["geometry_name"] == name and row["nanite"] is False, "unreviewed mesh identity/Nanite")
        lods = row.get("lods", [{"level": 0, **row["lod0"]}])
        require([lod["level"] for lod in lods] in ([0], [0, 1, 2, 3]), "explicit complete LOD chain required")
        require(role == "render" or len(lods) == 1, "collision meshes must have only LOD0")
        records = []
        for lod in lods:
            level = lod["level"]
            source_name = name + ("_LOD" + str(level) if level else "")
            entry_name = "exports/" + source_name + ".json"
            bind(entry_name)
            entry = load(bundle / entry_name)
            require(entry["source_object"] == source_name and entry["canonical_model_and_geometry"] == name
                    and entry["lod"] == level and entry["file"] == lod["path"]
                    and entry["sha256"] == lod["sha256"], "LOD/export manifest identity mismatch")
            bind(lod["path"], lod["sha256"])
            evidence = checked[lod["path"]]
            require(evidence["sha256"] == lod["sha256"] and evidence["model"] == evidence["geometry"] == name
                    and abs(evidence["unit_scale_factor"] - 1) <= 1e-6, "independent FBX identity/units mismatch")
            source = entry["source_mesh"]
            require(source["npz_sha256"] == saved["records"][source_name]["npz_sha256"], "final saved arrays differ")
            array_name = "persisted/" + source_name + ".npz"
            bind(array_name, source["npz_sha256"])
            normals = lod.get("source_normal_data", row["source_normal_data"])
            require(normals["path"] == "normals/" + source_name + ".npz", "wrong source normal identity")
            bind(normals["path"], normals["sha256"])
            fbx_normals = lod.get("serialized_normal_data", row["serialized_normal_data"])
            require(fbx_normals["path"] == "fbx-normals/" + source_name + ".npz", "wrong serialized normal identity")
            require(fbx_normals == evidence["serialized_normal_data"], "serialized normals differ from independent FBX readback")
            bind(fbx_normals["path"], fbx_normals["sha256"])
            require(source["triangles"] == evidence["triangles"] and source["triangles"] > 0, "source triangle mismatch")
            require(source["materials"] == row["material_slots"], "LOD material roles differ")
            require(source["uv_layers"] == (["UV0WorldPlanar", "UV1Lightmap"] if role == "render" else []),
                    "unexpected UV channel contract")
            require(evidence["uv_channels"] == (2 if role == "render" else 0), "serialized UV channel count differs")
            require(evidence["mask_channels"] == (1 if role == "render" and row["material_slots"] != ["MAT_Dock_Wood"] else 0),
                    "serialized mask channel count differs")
            records.append({"level": level, "screen_size": lod.get("screen_size", 1.0),
                "file": lod["path"], "sha256": lod["sha256"], "arrays": array_name, "normals": normals["path"],
                "triangles": source["triangles"], "bounds_unreal_cm": bounds_ue(source["bounds_local_m"]),
                "source_uv_channels": evidence["uv_channels"], "source_mask_layers": evidence["mask_channels"],
                "fbx_normals": fbx_normals["path"]})
        assets[name] = {"role": role, "lods": records, "material_slots": row["material_slots"],
            "placement_unreal_cm": row["placement_unreal_cm"], "moving_with_gangway": row["moving_with_gangway"],
            "collision_contract": row.get("collision_contract", {"enabled": "NoCollision"})}
    require(len(assets) == 107 and {r: sum(v["role"] == r for v in assets.values()) for r in COUNTS} == COUNTS,
            "exact role inventory differs")
    require(sum(len(v["lods"]) for v in assets.values()) == 176, "FBX/LOD inventory differs")
    require(sum(len(v["lods"]) == 4 for v in assets.values()) == 23, "exact 23 terrain LOD chains required")
    return {"schema_version": 1, "profile_id": PROFILE_ID, "destination": DESTINATION,
        "bundle_profile_sha256": pins["runtime-profile.json"], "source_pins": pins, "assets": assets,
        "source_axis_contract": axis, "materials": runtime["materials"],
        "acceptance_eligible": False, "component_collision_and_navigation_pending": True}


def validate(bundle, profile):
    actual = build(bundle)
    require(actual == profile, "import profile is stale or differs from verified source bundle")
    return actual


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = build(args.bundle)
    if args.output.exists():
        require(args.output.read_bytes() == encoded(result), "preserve different existing import profile")
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(encoded(result))
    print(json.dumps({"profile_sha256": sha(args.output), "assets": len(result["assets"]),
                      "bound_files": len(result["source_pins"]), "acceptance_eligible": False}))
