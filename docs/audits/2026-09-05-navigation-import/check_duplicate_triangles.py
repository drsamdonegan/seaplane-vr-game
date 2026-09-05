"""Read-only classification of duplicate-position triangles in an explicit receipt."""
import argparse
import itertools
import json
from pathlib import Path
import sys
import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/game"))
import navigation_import_profile as C
import verify_navigation_import as V


def source_inventory(project):
    bundle = project / "artifacts/navigation/island-nav-900x30-runtime-v1"
    profile_path = project / "scripts/game/navigation_profiles/island_nav_runtime_v1.json"
    profile = C.load(profile_path)
    rows = []
    for name, asset in profile["assets"].items():
        for target in asset["lods"]:
            path = bundle / target["arrays"]
            with np.load(path) as data:
                points = (data["verts"] * np.float32(100)).astype(float) * [1, -1, 1]
                _, vertex_ids = np.unique(points, axis=0, return_inverse=True)
                keys = np.sort(vertex_ids[data["faces"]], axis=1)
                _, inverse, counts = np.unique(keys, axis=0, return_inverse=True, return_counts=True)
                groups = [np.where(inverse == k)[0].tolist() for k in np.where(counts > 1)[0]]
                if groups:
                    rows.append({"asset": name, "lod": target["level"], "groups": groups,
                                 "source_array": str(path), "sha256": C.sha(path)})
    return {"assets_scanned": len(profile["assets"]), "lods_scanned": sum(len(a["lods"]) for a in profile["assets"].values()),
            "profile_sha256": C.sha(profile_path), "groups": rows, "acceptance_eligible": False}


def collect(project, run_id):
    bundle = project / "artifacts/navigation/island-nav-900x30-runtime-v1"
    profile_path = project / "scripts/game/navigation_profiles/island_nav_runtime_v1.json"
    receipt_path = project / "gates/mcp" / run_id / "builder.json"
    profile, receipt = C.load(profile_path), C.load(receipt_path)
    pins = {str(p): C.sha(p) for p in (profile_path, receipt_path, Path(__file__), Path(V.__file__))}
    rows = []
    for name, row in receipt["assets"].items():
        for target, facts in zip(profile["assets"][name]["lods"], row["readbacks"]):
            array_path = bundle / target["arrays"]
            normal_path = bundle / target["fbx_normals"]
            for path in (array_path, normal_path, Path(facts["file"])):
                pins[str(path)] = C.sha(path)
            C.require(pins[str(Path(facts["file"]))] == facts["sha256"], "native bytes changed")
            with np.load(array_path) as data, np.load(normal_path) as normal_data:
                points = (data["verts"] * np.float32(100)).astype(float) * [1, -1, 1]
                faces = data["faces"]
                positions, vertex_ids = np.unique(points, axis=0, return_inverse=True)
                ids = vertex_ids[faces]
                keys = np.sort(ids, axis=1)
                _, inverse, counts = np.unique(keys, axis=0, return_inverse=True, return_counts=True)
                groups = [np.where(inverse == k)[0] for k in np.where(counts > 1)[0]]
                if not groups:
                    continue
                uvs = [data["uv" + str(i)].reshape(-1, 3, 2).astype(np.float32).copy()
                       for i in range(target["source_uv_channels"])]
                for uv in uvs: uv[:, :, 1] = np.float32(1) - uv[:, :, 1]
                normals = normal_data["corner_normals"].reshape(-1, 3, 3) * [1, -1, 1]
                colors = np.floor(np.clip(data["masks"][faces], 0, 1) * 255 + 1e-8) / 255
                expected = np.concatenate([points[faces], normals, *uvs, colors], axis=2)
                source_cross = np.cross(points[faces[:, 1]] - points[faces[:, 0]], points[faces[:, 2]] - points[faces[:, 0]])
                for group in groups:
                    expected_group = np.take_along_axis(expected[group], np.argsort(ids[group], axis=1)[:, :, None], 1)
                    evidence = {"asset": name, "lod": target["level"], "source_triangles": group.tolist(),
                        "source_vertex_indices": faces[group].tolist(),
                        "areas_m2": (np.linalg.norm(source_cross[group], axis=1) / 20000).tolist(),
                        "source_winding_cosine": float(np.dot(source_cross[group[0]], source_cross[group[1]]) /
                            np.prod(np.linalg.norm(source_cross[group], axis=1))),
                        "source_corner_uv_max_difference": float(np.max(np.abs(expected_group[0, :, 6:-4] - expected_group[1, :, 6:-4]))),
                        "serialized_normal_max_difference": float(np.max(np.abs(expected_group[0, :, 3:6] - expected_group[1, :, 3:6]))),
                        "stages": {}}
                    for stage, (actual, uv_count) in zip(("source", "render"), V.read_binary(facts["file"])):
                        _, actual_ids = cKDTree(positions).query(actual[:, :, :3].reshape(-1, 3))
                        actual_ids = actual_ids.reshape(-1, 3)
                        native_group = np.where(np.all(np.sort(actual_ids, axis=1) == keys[group[0]], axis=1))[0]
                        observed = np.take_along_axis(actual[native_group], np.argsort(actual_ids[native_group], axis=1)[:, :, None], 1)
                        wanted = expected_group.copy()
                        if stage == "source":
                            rgb = wanted[:, :, -4:-1]
                            wanted[:, :, -4:-1] = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
                        actual_cross = np.cross(actual[native_group, 1, :3] - actual[native_group, 0, :3],
                                                actual[native_group, 2, :3] - actual[native_group, 0, :3])
                        matrix = []
                        for i, expected_face in enumerate(wanted):
                            line = []
                            for j, observed_face in enumerate(observed):
                                errors = {"position_cm": float(np.max(np.abs(expected_face[:, :3] - observed_face[:, :3]))),
                                    "normal": float(np.max(np.abs(expected_face[:, 3:6] - observed_face[:, 3:6]))),
                                    "uv": float(np.max(np.abs(expected_face[:, 6:-4] - observed_face[:, 6:-4]))),
                                    "color": float(np.max(np.abs(expected_face[:, -4:] - observed_face[:, -4:]))),
                                    "winding_dot": float(np.dot(source_cross[group[i]], actual_cross[j]))}
                                errors["qualifies"] = errors["position_cm"] <= .02 and errors["normal"] <= (.004 if stage == "source" else .02) \
                                    and errors["uv"] <= 2e-6 and errors["color"] <= 2e-5 and errors["winding_dot"] > 0
                                line.append(errors)
                            matrix.append(line)
                        assignments = [list(p) for p in itertools.permutations(range(len(native_group)))
                                       if len(native_group) == len(group) and all(matrix[i][j]["qualifies"] for i, j in enumerate(p))]
                        evidence["stages"][stage] = {"native_triangles": native_group.tolist(), "candidate_matrix": matrix,
                            "one_to_one_assignments": assignments}
                    rows.append(evidence)
    return {"status": "DUPLICATE_SOURCE_TRIANGLE_CLASSIFICATION_ONLY", "acceptance_eligible": False,
            "groups": rows, "group_count": len(rows), "source_sha256": pins}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--run-id", help="Explicit actual MCP run, or omit to scan all frozen source LODs")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    C.require(not args.output.exists(), "preserve prior diagnostic")
    result = collect(args.project, args.run_id) if args.run_id else source_inventory(args.project)
    args.output.write_bytes(C.encoded(result))
    if not args.run_id:
        print(json.dumps({"assets_scanned": result["assets_scanned"], "lods_scanned": result["lods_scanned"],
                          "duplicate_pairs": sum(len(row["groups"]) for row in result["groups"])}))
        sys.exit(0)
    print(json.dumps({"groups": result["group_count"], "unique_matches_both_stages": all(
        len(stage["one_to_one_assignments"]) == 1 for row in result["groups"] for stage in row["stages"].values()),
        "opposite_winding_groups": sum(row["source_winding_cosine"] < -.99 for row in result["groups"])}))
