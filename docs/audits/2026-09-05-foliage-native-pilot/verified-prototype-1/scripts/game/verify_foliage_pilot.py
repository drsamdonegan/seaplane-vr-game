"""Host-only pilot correspondence using the existing native corner verifier."""
from pathlib import Path
import argparse
import json
import struct
import numpy as np
from scipy.spatial import cKDTree
import foliage_pilot_profile as c
import verify_navigation_import as nav


def read_membership(path, source_count, render_count, slots):
    raw = Path(path).read_bytes()
    c.require(len(raw) >= 20 and raw[:8] == b"FLGMAT01", "wrong material stream format")
    a, b, n = struct.unpack_from("<3I", raw, 8)
    c.require((a, b, n) == (source_count, render_count, len(slots)) and a > 0,
              "material stream scope/count mismatch")
    c.require(len(raw) == 20 + (a + b) * 4, "truncated/trailing material stream")
    indices = np.frombuffer(raw, "<u4", a + b, 20)
    c.require(np.all(indices < n), "invalid material stream slot index")
    names = [r["imported_slot_name"] for r in slots]
    c.require(len(names) == len(set(names)) and all(names), "ambiguous material stream slot names")
    return indices[:a], indices[a:], names


def oriented_key(ids):
    a = tuple(int(v) for v in ids)
    return min(a, a[1:] + a[:1], a[2:] + a[:2])


def compare_membership(data, actual, indices, names, expected_slots):
    """Bind material to each corresponding oriented triangle, not aggregate counts."""
    points = data["vertices_cm"] * [1, -1, 1]
    unique, aliases = np.unique(points, axis=0, return_inverse=True)
    distances, actual_ids = cKDTree(unique).query(actual[:, :, :3].reshape(-1, 3))
    c.require(distances.max() <= .02, "material correspondence has wrong positions")
    wanted = {}
    for face, material in zip(data["faces"], data["material_indices"]):
        key = oriented_key(aliases[face])
        c.require(key not in wanted, "ambiguous same-winding source material triangle")
        wanted[key] = expected_slots[int(material)]
    observed = {}
    for face, material in zip(actual_ids.reshape(-1, 3), indices):
        key = oriented_key(face)
        c.require(key not in observed, "duplicate native oriented triangle")
        observed[key] = names[int(material)]
    c.require(wanted == observed, "per-triangle bark/leaf material assignment differs")
    return {"oriented_triangles_compared": len(wanted), "material_membership_equal": True}


def preserved_lod0(a, b):
    c.require(a["sha256"] == b["sha256"] and a["material_sha256"] == b["material_sha256"], "native LOD0 streams changed")
    fields = ("imported_slot_name", "slot_name")
    c.require([[r[k] for k in fields] for r in a["material_slots"]]
              == [[r[k] for k in fields] for r in b["material_slots"]], "native LOD0 slot identities changed")
    c.require(a["render_sections"] == b["render_sections"], "LOD0 section ranges/collision changed")


def verify(root, receipt):
    contract = c.profile(root)
    c.require(receipt.get("ok") is True and receipt.get("schema") == "foliage-single-pilot-v1"
              and receipt.get("acceptance_eligible") is False and receipt.get("status") in
              ("NATIVE_COLLECTED_HOST_PENDING", "FRESH_NATIVE_COLLECTED_HOST_PENDING"), "incomplete/wrong pilot receipt")
    c.require((receipt.get("mode"), receipt.get("status")) in (("IMPORT", "NATIVE_COLLECTED_HOST_PENDING"),
              ("AUDIT", "FRESH_NATIVE_COLLECTED_HOST_PENDING")), "wrong pilot operation/status pair")
    c.require(receipt["contract_sha256"] == c.PLAN_SHA and receipt["input_hashes"] == contract["input_hashes"], "receipt source bindings differ")
    c.safe_run(receipt["run_id"])
    expected = {"original": ("original", 0, "original"), "original_after": ("original", 0, "original-after")}
    if receipt["mode"] == "IMPORT":
        expected["clone_before"] = ("derivative", 0, "clone")
        for lod in (1, 2, 3):
            expected["import_lod" + str(lod)] = ("derivative", lod, "lod" + str(lod))
            expected["lod0_after" + str(lod)] = ("derivative", 0, "keep" + str(lod))
    c.require(set(receipt["readbacks"]) == set(expected), "missing/extra staged native readbacks")
    for key, (role, lod, suffix) in expected.items():
        row = receipt["readbacks"][key]
        c.require((row["role"], row["lod"], row["run_id"]) == (role, lod, receipt["run_id"] + "-" + suffix), "wrong staged native identity")
    for field in ("source_hashes", "protected_hashes"):
        c.require(bool(receipt[field]), "empty source/protected binding")
        for file, digest in receipt[field].items():
            c.require(c.sha(c.bound_source(root, file)) == digest, "bound source or protected bytes changed")
    module = receipt["native_module"]
    c.require(module["logical_file"] == c.MODULE and module["resolved_file"] == str((root / c.MODULE).resolve())
              and module["sha256"] == receipt["source_hashes"][c.MODULE], "compiled module identity changed")
    c.require(all(receipt["source_hashes"].get(k) == value for k, value in c.native_source_bindings(root).items()),
              "receipt omits or changes dedicated native source binding")
    current = root / "unreal/SeaplaneVR/Content/SeaplaneVR/Island/FoliageRuntime_V1" / (c.NAME + ".uasset")
    c.require(c.sha(current) == receipt["package_sha256"], "saved derivative bytes differ")
    rows = list(receipt["readbacks"].values()) + receipt["final"]
    for row in rows:
        c.native_file(root, row, row["run_id"])
        c.native_file(root, row, row["run_id"], "material_file")
        c.require(row["run_id"].startswith(receipt["run_id"] + "-"), "readback belongs to another run")
    source0 = receipt["readbacks"]["original"]
    for row in rows:
        if row["lod"] == 0:
            preserved_lod0(source0, row)
    c.require([r["lod"] for r in receipt["final"]] == [0, 1, 2, 3]
              and all(r["mesh"] == c.TARGET and r["run_id"] == receipt["run_id"] + "-final" for r in receipt["final"]), "final native inventory differs")
    facts = []
    for lod, row in zip(contract["row"]["lods"][1:], receipt["final"][1:]):
        with np.load(c.inside(root, lod["serialized_arrays"]["file"]), allow_pickle=False) as source:
            data = {k: source[k].copy() for k in source.files}
        # Existing verifier accepts metres. Float64 division here reverses its
        # one scale conversion without changing the pinned serialized cm source.
        adapted = {"verts": data["vertices_cm"] / 100, "faces": data["faces"],
                   "loop_vertices": data["faces"].reshape(-1)}
        streams = nav.read_binary(row["file"])
        a, b, names = read_membership(row["material_file"], row["source_triangles"], row["render_triangles"], row["material_slots"])
        c.require(set(names) == set(lod["material_slots"]), "native material identity set changed")
        stages = []
        for stage, (actual, uv_count), material in zip(("source", "render"), streams, (a, b)):
            stages.append({"stage": stage,
                **nav.compare(adapted, actual, uv_count, stage, 0, data["corner_normals"]),
                **compare_membership(data, actual, material, names, lod["material_slots"])})
        facts.append({"lod": lod["lod"], "stages": stages})
    return {"schema": "foliage-pilot-host-verification-v1", "status": "HOST_NATIVE_CORRESPONDENCE_PASS",
            "acceptance_eligible": False, "run_id": receipt["run_id"], "mode": receipt["mode"],
            "lod0_preservation_comparisons": sum(r["lod"] == 0 for r in rows) - 1, "lower_lods": facts,
            "limits": "One mesh source correspondence only; no HISM/scene/collision performance/visual/headset acceptance."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument("--root", type=Path, default=c.ROOT)
    args = parser.parse_args()
    receipt = json.loads(args.receipt.read_text())
    result = verify(args.root.resolve(), receipt)
    result["receipt_sha256"] = c.sha(args.receipt)
    result["verifier_sha256"] = c.sha(Path(__file__))
    output = args.receipt.with_name("host-verification.json")
    c.require(not output.exists(), "preserve previous host evidence")
    output.write_bytes(c.encoded(result))
    print(json.dumps({"status": result["status"], "output": str(output)}))
