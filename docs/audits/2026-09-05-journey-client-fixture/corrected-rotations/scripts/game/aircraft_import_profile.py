"""Host-only, deterministic import contract for the protected recovered L1 source.

The saved Blender signatures were independently compared with the binary FBX in the
pinned 157-check recovery audit. This reads those immutable bytes; it runs no engine.
No generated report is allowed to redefine the accepted source or destination.
"""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
import math
import shutil
from pathlib import Path

PROFILE_ID = "S21-L1-recovered-12234a1-v1"
DESTINATION = "/Game/SeaplaneVR/Aircraft/S21_L1"
RECOVERY_RELATIVE = "docs/audits/2026-09-05-aircraft-recovery"
PINS = {
    "S21_L1_cockpit_recovered.fbx": "5f23a659f5fc6727c83fbb3a16496a31d657ae83c444fdc12d2b999d04d04db7",
    "S21_L1_cockpit_recovered.blend": "64df3e8b44f4c0255daa853a2388f3b4dfdbb2e1d1bd9a5d46b146e7892e7e56",
    "S21_L1_cockpit_recovered.json": "011aa7e83e517a339b115c4902b1c77b87208e56a3f028b2f08bf6517a575ef0",
    "source-signatures.json": "f70e741e75d6c1a528dcd6ade85a4e88b9e1a100de0a2e29d29797d30cd27364",
    "reopened-signatures.json": "f70e741e75d6c1a528dcd6ade85a4e88b9e1a100de0a2e29d29797d30cd27364",
    "export-verification.json": "5bec1292eb63e7eddd249bdf1c8b01d8d32a72b8e93a74ad187daa026dfe4635",
    "verify_recovery.py": "9aae83e4549f64409a00ba7f4014f3e005e3cee889307a08da0ee12da49afbe7",
}
RENDER = set("AileronL AileronR CockpitWell Elevator Fin FloatL FloatR FloatStrutL FloatStrutR Hull Nacelle Panel PropDisc PropHub Pylon Rudder Seat Stabiliser Stick StrutL1 StrutL2 StrutL3 StrutR1 StrutR2 StrutR3 Throttle Windscreen Wing".split())
UCX = {name: "UCX_" + name for name in ("Hull", "Wing", "FloatL", "FloatR", "Nacelle")}
MARKERS = {"SOCKET_" + name for name in "Exhaust Eye Mooring Prop Seat Stick Throttle".split()} | {"PROBE_" + name for name in "Bow Stern FloatL FloatR".split()}
MATERIALS = ["M_S21_" + name for name in ("Glass", "Metal", "Paint", "Wood")]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def unreal_cm(source_cm):
    require(len(source_cm) == 3 and all(math.isfinite(x) for x in source_cm), "nonfinite coordinate")
    return [float(source_cm[0]), -float(source_cm[1]), float(source_cm[2])]


def bounds(vertices):
    require(bool(vertices), "empty mesh")
    return {"min": [min(v[a] for v in vertices) for a in range(3)],
            "max": [max(v[a] for v in vertices) for a in range(3)]}


def derive(signatures, sidecar):
    require(set(signatures) == RENDER | set(UCX.values()) | MARKERS | {"S21_Root"}, "45 exact identities")
    require(set(sidecar["origins_m"]) == set(signatures), "sidecar identity mismatch")
    origins = {}
    def origin(name, chain=()):
        require(name not in chain, "cyclic hierarchy")
        obj = signatures[name]
        require(obj["scale"] == [1, 1, 1] and obj["rotation_rad"] == [0, 0, 0], "unsupported source transform")
        parent = obj["parent"]
        base = origin(parent, chain + (name,)) if parent else [0, 0, 0]
        local = unreal_cm(obj["location_cm"])
        return [base[i] + local[i] for i in range(3)]
    identities = {}
    for name, obj in sorted(signatures.items()):
        origins[name] = origin(name)
        expected = unreal_cm([v * 100 for v in sidecar["origins_m"][name]])
        # Historical sidecar rounds metres to four decimals (at most 0.005 cm).
        # Retain the full saved transform precision in the actual import contract.
        require(max(abs(a - b) for a, b in zip(origins[name], expected)) < 0.0051, name + " world pivot mismatch")
        identities[name] = {"type": obj["type"], "parent": obj["parent"],
                            "local_origin_cm": unreal_cm(obj["location_cm"]),
                            "world_origin_cm": origins[name], "rotation_deg": [0, 0, 0], "scale": [1, 1, 1]}
    meshes = {}
    assembled = []
    for name in sorted(RENDER):
        obj = signatures[name]
        require(obj["type"] == "MESH", name + " is not a mesh")
        verts = [unreal_cm(v) for v in obj["vertices_cm"]]
        faces, indices = obj["faces"], obj["material_indices"]
        require(len(faces) == len(indices) == len(obj["smooth"]), name + " face metadata mismatch")
        totals = {}
        for face, index in zip(faces, indices):
            require(len(face) >= 3 and all(0 <= i < len(verts) for i in face), name + " invalid polygon")
            require(0 <= index < len(obj["material_names"]), name + " invalid material index")
            role = obj["material_names"][index]
            require(role in MATERIALS, name + " unexpected material role")
            totals[role] = totals.get(role, 0) + len(face) - 2
        collision = None
        if name in UCX:
            helper = UCX[name]
            offset = [origins[helper][i] - origins[name][i] for i in range(3)]
            cverts = [[v[i] + offset[i] for i in range(3)] for v in map(unreal_cm, signatures[helper]["vertices_cm"])]
            collision = {"helper": helper, "bounds_cm": bounds(cverts), "vertices_cm": sorted(cverts),
                         "simple_count": 1, "convex_count": 1}
        meshes[name] = {"local_bounds_cm": bounds(verts), "triangles": sum(totals.values()),
                        "sections": len(totals), "material_triangles": dict(sorted(totals.items())),
                        "source_material_slots": obj["material_names"], "collision": collision}
        assembled += [[v[i] + origins[name][i] for i in range(3)] for v in verts]
    require(sum(v["triangles"] for v in meshes.values()) == 47840, "render triangle inventory changed")
    require(identities["PropDisc"]["parent"] == "PropHub" and identities["PropDisc"]["local_origin_cm"] == [-10, 0, 0], "prop hierarchy changed")
    return {"schema_version": 1, "profile_id": PROFILE_ID, "source_commit": "12234a1",
            "source_directory": RECOVERY_RELATIVE, "source_pins": PINS,
            "destination": DESTINATION, "fbx": "S21_L1_cockpit_recovered.fbx",
            "sidecar": "S21_L1_cockpit_recovered.json", "source_unit_cm": 1,
            "handedness": "source cm (x,y,z) to Unreal cm (x,-y,z)",
            "render_triangles": 47840, "materials": MATERIALS, "identities": identities,
            "meshes": meshes, "assembled_bounds_cm": bounds(assembled), "acceptance_eligible": False,
            "limitations": ["New recovered binary identity; original lost FBX is not claimed.",
                            "UCX_Hull remains a solid primitive volume through the cockpit opening.",
                            "Runtime body-box clearance, assembly selection, visuals and device acceptance remain unverified.",
                            "Source polygon smoothing and material assignments are verified; imported normals need engine inspection."]}


def build_from_folder(folder):
    folder = Path(folder).resolve()
    for name, expected in PINS.items():
        require(sha(folder / name) == expected, "protected source hash mismatch: " + name)
    audit = load(folder / "export-verification.json")
    require(audit["result"] == "PASS" and audit["passed"] == 157 and audit["failed"] == 0,
            "independent persisted source audit did not pass")
    require(len(audit["checks"]) == 157 and all(c["result"] == "PASS" for c in audit["checks"]), "incomplete recovery checks")
    require(load(folder / "source-signatures.json") == load(folder / "reopened-signatures.json"), "reopen mismatch")
    result = derive(load(folder / "source-signatures.json"), load(folder / "S21_L1_cockpit_recovered.json"))
    spec = importlib.util.spec_from_file_location("seaplane_fbx_names", Path(__file__).with_name("aircraft_fbx_names.py"))
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    names = reader.geometry_names(folder / result["fbx"])
    require(set(names) == RENDER | set(UCX.values()), "FBX Geometry/Model identities differ from signatures")
    result["asset_names"] = {name: names[name] for name in sorted(RENDER)}
    result["asset_naming"] = "Unbaked Interchange meshes use connected FBX Geometry names; runtime identities remain Model names."
    return result


def build_profile(asset_root):
    return build_from_folder(Path(asset_root).resolve() / RECOVERY_RELATIVE)


def validated_profile(source_folder, profile_path):
    actual = build_from_folder(source_folder)
    require(load(profile_path) == actual, "profile does not match freshly derived pinned source")
    return actual


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asset-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--stage-root", type=Path, help="Copy only pinned source files under this checkout's fixed artifact folder")
    args = parser.parse_args()
    data = encoded(build_profile(args.asset_root))
    if args.stage_root:
        target = args.stage_root.resolve() / "artifacts" / "aircraft" / PROFILE_ID
        target.mkdir(parents=True, exist_ok=True)
        for name, expected in PINS.items():
            path = target / name
            if path.exists():
                require(sha(path) == expected, "staged source already exists with different bytes: " + name)
            else:
                shutil.copyfile(args.asset_root / RECOVERY_RELATIVE / name, path)
            require(sha(path) == expected, "staging hash mismatch: " + name)
    if args.check:
        require(args.output.read_bytes() == data, "profile regeneration differs")
    elif not args.output.exists() or args.output.read_bytes() != data:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(data)
    print(json.dumps({"result": "PASS", "profile": PROFILE_ID, "sha256": sha(args.output), "acceptance_eligible": False}))
