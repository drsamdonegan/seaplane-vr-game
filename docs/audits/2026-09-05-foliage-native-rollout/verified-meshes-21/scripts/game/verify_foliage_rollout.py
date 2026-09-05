"""Host all21 native correspondence; no Unreal imports or scene mutations."""
from pathlib import Path
import argparse
import json
import numpy as np
import foliage_rollout_profile as c
import verify_foliage_pilot as pilot
import foliage_rollout_recovery as recovery


def verify_row(root, spec, row, expected_mode, native_id):
    c.require(row.get("prototype") == spec["prototype"] and row.get("mode") == expected_mode
        and row.get("native_run_id") == native_id and row.get("status") == "NATIVE_COLLECTED_HOST_PENDING", "row stage/identity differs")
    expected = {"original": ("original", 0, "original"), "original_after": ("original", 0, "original-after")}
    if expected_mode == "IMPORT":
        expected["clone_before"] = ("derivative", 0, "clone")
        for lod in (1, 2, 3):
            expected["import_lod"+str(lod)] = ("derivative", lod, "lod"+str(lod))
            expected["lod0_after"+str(lod)] = ("derivative", 0, "keep"+str(lod))
    c.require(set(row["readbacks"]) == set(expected), "missing/extra staged native evidence")
    for key, (role, lod, suffix) in expected.items():
        actual = row["readbacks"][key]
        c.require((actual["role"], actual["lod"], actual["run_id"]) == (role, lod, native_id+"-"+suffix), "wrong staged native scope")
    c.require([r["lod"] for r in row["final"]] == [0, 1, 2, 3] and all(
        r["mesh"] == spec["derivative_mesh_proposed"] and r["run_id"] == native_id+"-final" for r in row["final"]), "wrong final native inventory")
    rows = list(row["readbacks"].values()) + row["final"]
    for actual in rows:
        expected_path = spec["source_mesh"] if actual["role"] == "original" else spec["derivative_mesh_proposed"]
        c.require(actual["mesh"] == expected_path, "cross-prototype native substitution")
        for kind in ("file", "material_file"):
            c.native_file(root, actual, actual["run_id"], kind)
        if actual["lod"] == 0:
            pilot.preserved_lod0(row["readbacks"]["original"], actual)
    c.require(c.sha(c.package(root, spec["prototype"])) == row["package_sha256"], "saved prototype bytes changed")
    facts = []
    for lod, actual in zip(spec["lods"][1:], row["final"][1:]):
        with np.load(c.inside(root, lod["serialized_arrays"]["file"]), allow_pickle=False) as source:
            data = {k: source[k].copy() for k in source.files}
        adapted = {"verts": data["vertices_cm"]/100, "faces": data["faces"], "loop_vertices": data["faces"].reshape(-1)}
        streams = pilot.nav.read_binary(actual["file"])
        a, b, names = pilot.read_membership(actual["material_file"], actual["source_triangles"], actual["render_triangles"], actual["material_slots"])
        c.require(set(names) == set(lod["material_slots"]), "native material identity differs")
        stages = []
        for stage, (array, uv), membership in zip(("source", "render"), streams, (a, b)):
            stages.append({"stage": stage,
                **pilot.nav.compare(adapted, array, uv, stage, 0, data["corner_normals"]),
                **pilot.compare_membership(data, array, membership, names, lod["material_slots"])})
        facts.append({"lod": lod["lod"], "stages": stages})
    return {"prototype": spec["prototype"], "package_sha256": row["package_sha256"], "lower_lods": facts,
            "lod0_preservation_comparisons": sum(r["lod"] == 0 for r in rows)-1}


def verify(root, receipt):
    contract = c.profile(root)
    c.require(receipt.get("schema") == "foliage-rollout-v1" and receipt.get("ok") is True and receipt.get("acceptance_eligible") is False
        and (receipt.get("mode"), receipt.get("status")) in (("IMPORT", "NATIVE_COLLECTED_HOST_PENDING"), ("RECOVER", "NATIVE_COLLECTED_HOST_PENDING"),
            ("AUDIT", "FRESH_NATIVE_COLLECTED_HOST_PENDING")), "incomplete/wrong rollout receipt")
    c.safe_run(receipt["run_id"])
    c.require(receipt.get("contract_sha256") == c.PLAN_SHA and receipt["input_hashes"] == {**contract["input_hashes"], **contract["pilot_hashes"]}, "rollout source bindings differ")
    c.require(set(receipt["rows"]) == set(c.NAMES), "all21 individual native rows required")
    for key in ("input_hashes", "source_hashes", "protected_hashes"):
        c.require(bool(receipt[key]), "empty bound source/protected scope")
        c.unchanged(root, receipt[key])
    c.require(all(receipt["source_hashes"].get(path) == digest for path,digest in c.native_source_bindings(root).items()), "dedicated native binding missing")
    if receipt["mode"] == "RECOVER" or "recovery_bindings" in receipt:
        recovered = recovery.evidence(root, host_required=True)
        c.require(receipt.get("recovery_bindings") == recovered["bindings"]
            and receipt.get("recovery_saved") == recovered["saved"], "unbound recovery evidence")
        c.unchanged(root, receipt["recovery_bindings"])
    rows = []
    for index, spec in enumerate(contract["plan"]["prototypes"]):
        mode = "AUDIT" if receipt["mode"] == "AUDIT" or index == 0 or (receipt["mode"] == "RECOVER" and index < 16) else "IMPORT"
        rows.append(verify_row(root, spec, receipt["rows"][spec["prototype"]], mode, receipt["run_id"]+f"-{index:02d}"))
    c.require(receipt["destination_after"] == {row["prototype"]+".uasset": row["package_sha256"] for row in rows}, "saved destination inventory differs")
    return {"schema": "foliage-rollout-host-v1", "status": "HOST_NATIVE_CORRESPONDENCE_PASS", "acceptance_eligible": False,
        "run_id": receipt["run_id"], "mode": receipt["mode"], "prototype_count": 21, "rows": rows,
        "limits": "Native source correspondence only; placement, visibility/LOD transition, collision and VR performance remain separate."}


def verify_partial(root):
    preserved = recovery.evidence(root)
    contract, receipt = c.profile(root), preserved["receipt"]
    historical_inputs = {key:value for key,value in contract["input_hashes"].items() if key != c.TRIANGLE_BOUNDS}
    c.require(receipt["input_hashes"] == {**historical_inputs, **contract["pilot_hashes"]}
        and receipt["contract_sha256"] == c.PLAN_SHA, "partial source contract differs")
    rows = [verify_row(root, spec, receipt["rows"][spec["prototype"]], "AUDIT" if index == 0 else "IMPORT",
                       recovery.FAILED_RUN+f"-{index:02d}") for index,spec in enumerate(contract["plan"]["prototypes"][:16])]
    return {"schema": "foliage-partial-host-v1", "status": "HOST_SAVED_PREFIX_CORRESPONDENCE_PASS",
        "acceptance_eligible": False, "receipt_sha256": recovery.FAILED_SHA,
        "archive_manifest_sha256": recovery.ARCHIVE_SHA, "prototype_count": 16, "rows": rows,
        "verifier_sha256": c.sha(Path(__file__)), "recovery_sha256": c.sha(Path(recovery.__file__)),
        "limits": "Saved16 correspondence only; original batch remains FAIL, five absent derivatives and fresh native audit pending."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument("--root", type=Path, default=c.ROOT)
    parser.add_argument("--partial", action="store_true", help="verify only exact preserved cycle1 saved16; never promote failed batch")
    args = parser.parse_args()
    if args.partial:
        c.require(args.receipt.resolve() == (args.root / recovery.FAILED_RECEIPT).resolve(), "partial receipt is fixed")
    result = verify_partial(args.root.resolve()) if args.partial else verify(args.root.resolve(), json.loads(args.receipt.read_text()))
    result.update(receipt_sha256=c.sha(args.receipt), verifier_sha256=c.sha(Path(__file__)))
    output = args.receipt.with_name("partial-host-verification.json" if args.partial else "host-verification.json")
    c.require(not output.exists(), "preserve previous host result")
    output.write_bytes(c.encoded(result))
    print(json.dumps({"status": result["status"], "prototype_count": result["prototype_count"], "output": str(output)}))
