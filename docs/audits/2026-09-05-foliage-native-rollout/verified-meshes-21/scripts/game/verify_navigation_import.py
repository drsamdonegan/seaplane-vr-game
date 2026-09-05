"""Host comparison of native source/render corner readback against frozen NPZs.

Uses NumPy/SciPy on the host; no engine startup, asset mutation or gate promotion.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import struct
import numpy as np
from scipy.spatial import cKDTree
import navigation_import_profile as contract


def read_binary(path):
    raw = Path(path).read_bytes()
    contract.require(raw[:8] == b"NAVRDB01" and len(raw) >= 24, "unknown native binary format")
    st, su, rt, ru = struct.unpack_from("<4I", raw, 8)
    contract.require(0 < st == rt <= 1000000 and su <= 8 and ru <= 8, "invalid native stream counts")
    offset, result = 24, []
    for triangles, uvs in ((st, su), (rt, ru)):
        count = triangles * 3 * (10 + 2 * uvs)
        value = np.frombuffer(raw, "<f4", count, offset).reshape(triangles, 3, 10 + 2 * uvs)
        contract.require(np.isfinite(value).all(), "nonfinite native corner data")
        result.append((value, uvs))
        offset += count * 4
    contract.require(offset == len(raw), "trailing/truncated native data")
    return result


def canonical(ids, values):
    order = np.argsort(ids, axis=1)
    sorted_ids = np.take_along_axis(ids, order, 1)
    order3 = np.lexsort(sorted_ids.T[::-1])
    corners = np.take_along_axis(values, order[:, :, None], 1)
    return sorted_ids[order3], corners[order3]


def match_duplicate_pairs(keys, wanted, observed, expected_winding, actual_winding, source_uv_count, uv_count, stage):
    """Keep both faces of reviewed opposite-winding pairs, with a unique bijection."""
    starts = np.r_[0, np.flatnonzero(np.any(keys[1:] != keys[:-1], axis=1)) + 1, len(keys)]
    count = 0
    for begin, end in zip(starts[:-1], starts[1:]):
        if end - begin == 1:
            continue
        contract.require(end - begin == 2, "unreviewed duplicate source multiplicity")
        contract.require(np.dot(expected_winding[begin, 0], expected_winding[begin + 1, 0]) < 0,
                         "unreviewed same-winding duplicate source triangles")
        contract.require(source_uv_count == uv_count, "duplicate pair UV channel count differs")
        matches = []
        for permutation in ((0, 1), (1, 0)):
            indices = begin + np.array(permutation)
            delta = np.abs(wanted[begin:end] - observed[indices])
            normal_limit = .004 if stage == "source" else .02
            qualifies = (np.max(delta[:, :, :3]) <= .02 and np.max(delta[:, :, 3:6]) <= normal_limit
                and (not source_uv_count or np.max(delta[:, :, 6:-4]) <= 2e-6)
                and np.max(delta[:, :, -4:]) <= 2e-5
                and np.all(np.sum(expected_winding[begin:end, 0] * actual_winding[indices, 0], axis=1) > 0))
            if qualifies:
                matches.append(indices)
        contract.require(len(matches) == 1, stage + " duplicate pair lacks a unique attribute/winding bijection")
        indices = matches[0]
        observed[begin:end] = observed[indices].copy()
        actual_winding[begin:end] = actual_winding[indices].copy()
        count += 1
    return count


def compare(data, actual, uv_count, stage, source_uv_count, source_normals=None):
    # Export copies store float32 centimetres before FBX, avoiding a second scale.
    points = (data["verts"] * np.float32(100)).astype(np.float64) * [1, -1, 1]
    unique, vertex_ids = np.unique(points, axis=0, return_inverse=True)
    distances, ids = cKDTree(unique).query(actual[:, :, :3].reshape(-1, 3))
    contract.require(distances.max() <= 0.02, stage + " wrong axes/units/vertices")
    ids = ids.reshape(-1, 3)
    # Every actual triangle must retain its three expected vertices, including
    # multiplicity. Nearest-neighbour bounds alone cannot satisfy this check.
    faces = data["faces"]
    contract.require(actual.shape[0] == len(faces), stage + " changed triangle count")
    source_ids = vertex_ids[faces]
    expected = np.zeros((len(faces), 3, 10 + 2 * source_uv_count), dtype=float)
    expected[:, :, :3] = points[faces]
    if source_normals is not None:
        expected[:, :, 3:6] = source_normals.reshape(-1, 3, 3) * [1, -1, 1]
    contract.require(np.array_equal(data["loop_vertices"], faces.reshape(-1)), "source corner order not triangulated")
    for channel in range(source_uv_count):
        uv = data["uv" + str(channel)].reshape(-1, 3, 2).astype(np.float32).copy()
        uv[:, :, 1] = np.float32(1) - uv[:, :, 1]  # UE FBX's documented DirectX V flip.
        expected[:, :, 6 + 2 * channel:8 + 2 * channel] = uv
    masks = data["masks"][faces].astype(float) if "masks" in data else np.ones((len(faces), 3, 4))
    byte_values = np.floor(np.clip(masks, 0, 1) * 255 + 1e-8) / 255
    if stage == "source":
        # Both FBX parsers store decoded RGB in MeshDescription. Alpha is linear.
        color = byte_values.copy()
        rgb = color[:, :, :3]
        color[:, :, :3] = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    else:
        # MeshBuilder ToFColor(true) reconstructs GPU UNORM mask bytes. A stays sand.
        color = byte_values
    expected[:, :, -4:] = color
    wanted_keys, wanted = canonical(source_ids, expected)
    actual_keys, observed = canonical(ids, actual)
    contract.require(np.array_equal(actual_keys, wanted_keys), stage + " triangle topology/multiplicity differs")
    # UE FbxConvert flips positions/normals Y while FbxMesh CreateTriangle keeps
    # the serialized corner order. Do not impose an extra right-handed reversal
    # on UE's left-handed front-face convention. Reversing actual indices fails.
    wanted_cross = np.cross(points[faces[:, 1]] - points[faces[:, 0]], points[faces[:, 2]] - points[faces[:, 0]])
    actual_cross = np.cross(actual[:, 1, :3] - actual[:, 0, :3], actual[:, 2, :3] - actual[:, 0, :3])
    _, expected_winding = canonical(source_ids, np.repeat(wanted_cross[:, None, :], 3, axis=1))
    _, actual_winding = canonical(ids, np.repeat(actual_cross[:, None, :], 3, axis=1))
    duplicate_pairs = 0
    if len(wanted_keys) > 1 and np.any(np.all(wanted_keys[1:] == wanted_keys[:-1], axis=1)):
        contract.require(source_normals is not None, "duplicate source triangles require serialized corner normals")
        duplicate_pairs = match_duplicate_pairs(wanted_keys, wanted, observed, expected_winding,
                                                 actual_winding, source_uv_count, uv_count, stage)
    contract.require(np.all(np.sum(expected_winding[:, 0] * actual_winding[:, 0], axis=1) > 0),
                     stage + " degenerate/reversed triangle winding")
    contract.require(np.max(np.abs(observed[:, :, :3] - wanted[:, :, :3])) <= 0.02, stage + " corner position mismatch")
    if source_normals is not None:
        limit = 0.004 if stage == "source" else 0.02
        contract.require(np.max(np.abs(observed[:, :, 3:6] - wanted[:, :, 3:6])) <= limit, stage + " corner normal mismatch")
    if source_uv_count:
        contract.require(uv_count == source_uv_count, stage + " changed UV channel count")
        contract.require(np.max(np.abs(observed[:, :, 6:-4] - wanted[:, :, 6:-4])) <= 2e-6,
                         stage + " corner UV mismatch/full precision lost")
    else:
        # Engine may supply a zero UV placeholder for material-free colliders.
        contract.require(uv_count <= 1 and (not uv_count or np.max(np.abs(observed[:, :, 6:-4])) <= 1e-6),
                         stage + " unexpected collider UV data")
    color_error = float(np.max(np.abs(observed[:, :, -4:] - wanted[:, :, -4:])))
    contract.require(color_error <= 2e-5, stage + " MASKS/default corner colors differ")
    result = {"triangles": len(faces), "max_position_error_cm": float(distances.max()),
            "max_color_error": color_error, "uv_channels": uv_count,
            "serialized_fbx_corner_normals_compared": source_normals is not None}
    if duplicate_pairs:
        result.update(duplicate_position_pairs_matched=duplicate_pairs, source_overlap_quality_accepted=False)
    return result


def verify(bundle, profile, receipt):
    contract.validate(bundle, profile)
    contract.require(receipt["status"] == "SCOPED_NATIVE_READBACK_COLLECTED_HOST_VERIFICATION_PENDING"
                     and set(receipt["requested_assets"]) == set(receipt["assets"]), "native import scope incomplete/failed")
    contract.require(receipt["profile_sha256"] == contract.sha(receipt["profile_file"]), "receipt profile changed")
    contract.require(contract.load(receipt["profile_file"]) == profile, "receipt names another profile")
    require = contract.require
    project = Path(receipt["profile_file"]).resolve().parents[3]
    for path, expected in receipt["source_hashes"].items():
        require(contract.sha(contract.relative_file(project, path.replace("\\", "/"))) == expected,
                "import/readback source changed: " + path)
    rows = {}
    for name, row in receipt["assets"].items():
        wanted = profile["assets"][name]
        require(len(row["readbacks"]) == len(wanted["lods"]), name + " incomplete LOD readback")
        require(contract.sha(row["package_file"]) == row["package_sha256"], name + " package changed since native readback")
        lods = []
        for target, facts in zip(wanted["lods"], row["readbacks"]):
            require(facts["ok"] and facts["lod"] == target["level"]
                    and facts["mesh"] == contract.DESTINATION + "/" + name + "." + name, "wrong native readback identity")
            require(contract.sha(facts["file"]) == facts["sha256"], "native readback bytes changed")
            if wanted["role"] == "render":
                require(facts["full_precision_uvs"] and not facts["generate_lightmap_uvs"], "authored UV build contract changed")
            normals = None
            if target.get("fbx_normals"):
                with np.load(Path(bundle) / target["fbx_normals"]) as values:
                    normals = values["corner_normals"].copy()
            with np.load(Path(bundle) / target["arrays"]) as arrays:
                stages = read_binary(facts["file"])
                lods.append({stage: compare(arrays, stream, uv_count, stage, target["source_uv_channels"], normals)
                             for stage, (stream, uv_count) in zip(("source", "render"), stages)})
        rows[name] = lods
    require(rows, "empty readback receipt")
    return {"status": "PASS_SCOPED_IMPORT_CORRESPONDENCE", "acceptance_eligible": False,
            "receipt_sha256": contract.sha(receipt["receipt_file"]), "assets": rows,
            "complete_107_asset_inventory": set(rows) == set(profile["assets"]),
            "limits": ["Standalone asset/LOD source correspondence only; no component collision channels, level, navigation or VR proof",
                       "GPU mask quantization is measured separately from MeshDescription color space; alpha remains sediment/sand"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle", required=True, type=Path)
    parser.add_argument("--profile", required=True, type=Path)
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    contract.require(not args.output.exists(), "preserve existing verification")
    receipt = contract.load(args.receipt)
    receipt["receipt_file"] = str(args.receipt.resolve())
    result = verify(args.bundle, contract.load(args.profile), receipt)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(contract.encoded(result))
    print(json.dumps({"status": result["status"], "assets": len(result["assets"]), "acceptance_eligible": False}))
