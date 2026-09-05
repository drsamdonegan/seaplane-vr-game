"""Derive corner-visible bounds from frozen serialized arrays; no geometry edits."""
from pathlib import Path
import hashlib
import json
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
PLAN = "docs/audits/2026-09-05-navigation-foliage-native-plan/native-contract.json"
OUTPUT = "docs/audits/2026-09-05-foliage-native-rollout/cycle-2/triangle-bounds.json"


def facts(vertices, faces):
    vertices, faces = np.asarray(vertices), np.asarray(faces)
    if vertices.ndim != 2 or vertices.shape[1] != 3 or not np.isfinite(vertices).all():
        raise ValueError("invalid serialized vertices")
    if faces.ndim != 2 or faces.shape[1] != 3 or not len(faces) or faces.dtype.kind not in "iu" \
            or faces.min() < 0 or faces.max() >= len(vertices):
        raise ValueError("invalid serialized triangles")
    used = np.unique(faces)
    points = vertices.astype(float) * [1, -1, 1]
    return {"control_point_count": len(vertices), "referenced_control_point_count": len(used),
        "unused_control_point_count": len(vertices)-len(used), "triangles": len(faces),
        "all_control_point_bounds_unreal_cm": [points.min(0).tolist(), points.max(0).tolist()],
        "triangle_bounds_unreal_cm": [points[used].min(0).tolist(), points[used].max(0).tolist()],
        "faces_i32le_sha256": hashlib.sha256(faces.astype("<i4").tobytes()).hexdigest()}


def build():
    plan = json.loads((ROOT / PLAN).read_text())
    rows = {}
    for spec in plan["prototypes"]:
        rows[spec["prototype"]] = {}
        for lod in spec["lods"][1:]:
            binding = lod["serialized_arrays"]
            path = ROOT / binding["file"]
            if hashlib.sha256(path.read_bytes()).hexdigest() != binding["sha256"]:
                raise ValueError("frozen serialized source changed")
            with np.load(path, allow_pickle=False) as source:
                row = facts(source["vertices_cm"], source["faces"])
            if row["all_control_point_bounds_unreal_cm"] != lod["bounds_unreal_cm"] or row["triangles"] != lod["triangles"]:
                raise ValueError("historical measurement/source differs")
            rows[spec["prototype"]][str(lod["lod"])] = {"serialized_arrays": binding, "fbx": lod["fbx"], **row}
    return {"schema": "foliage-triangle-bounds-v1", "acceptance_eligible": False,
        "plan_sha256": hashlib.sha256((ROOT / PLAN).read_bytes()).hexdigest(),
        "generator_sha256": hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
        "generator_hash_newline_policy": "LF",
        "policy": "Native corner AABB uses triangle-referenced vertices; original all-control-point union remains conservative.",
        "prototypes": rows}


if __name__ == "__main__":
    path = ROOT / OUTPUT
    if path.exists():
        raise ValueError("preserve prior supplemental contract")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(build(), indent=2, allow_nan=False) + "\n").encode())
    print(hashlib.sha256(path.read_bytes()).hexdigest())
