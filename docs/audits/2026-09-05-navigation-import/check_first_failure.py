"""Actual failed native bytes versus a labelled mathematical rotation counterfactual."""
import argparse
import json
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/game"))
import navigation_import_profile as C
import verify_navigation_import as V


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle", required=True, type=Path)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    C.require(not args.output.exists(), "preserve prior analysis")
    profile = C.load(ROOT / "scripts/game/navigation_profiles/island_nav_runtime_v1.json")
    C.validate(args.bundle, profile)
    plan = C.load(ROOT / "scripts/game/navigation_profiles/nav_first_2_recovery.json")
    target = profile["assets"][plan["asset_name"]]["lods"][0]
    binary = args.archive / "SM_NAV_EntranceCliffs_LOD0.bin"
    for path, expected in plan["archive_sha256"].items():
        C.require(C.sha(args.archive / Path(path).name) == expected, "failure archive mismatch")
    arrays = np.load(args.bundle / target["arrays"])
    normals = np.load(args.bundle / target["fbx_normals"])["corner_normals"]
    results = {}
    for stage, (actual, uvs) in zip(("source", "render"), V.read_binary(binary)):
        bounds = [actual[:, :, :3].reshape(-1, 3).min(0).tolist(), actual[:, :, :3].reshape(-1, 3).max(0).tolist()]
        C.require(bounds == plan["bad_bounds_cm"], "wrong failed-rotation bounds")
        try:
            V.compare(arrays, actual, uvs, stage, 2, normals)
        except ValueError as error:
            original_error = str(error)
        else:
            raise AssertionError("uncorrected failed geometry was accepted")
        # This changes only a temporary NumPy array. It is not an asset repair or
        # measured result of the corrected import pipeline.
        predicted = actual.copy()
        for offset in (0, 3):
            predicted[:, :, offset] = -actual[:, :, offset + 1]
            predicted[:, :, offset + 1] = actual[:, :, offset]
        comparison = V.compare(arrays, predicted, uvs, stage, 2, normals)
        try:
            V.compare(arrays, predicted[:, [0, 2, 1]], uvs, stage, 2, normals)
        except ValueError as error:
            C.require("winding" in str(error), "actual reverse failed for another reason")
        else:
            raise AssertionError("actual reversed winding was accepted")
        results[stage] = {"observed_failed_bounds_cm": bounds, "observed_failure": original_error,
                          "analytical_plus_90_degree_yaw": comparison, "actual_reversed_winding_rejected": True}
    result = {"status": "PASS_HOST_DIAGNOSIS_ONLY", "acceptance_eligible": False,
              "native_binary_sha256": C.sha(binary), "recovery_plan_sha256": C.sha(ROOT / "scripts/game/navigation_profiles/nav_first_2_recovery.json"),
              "source_fbx_sha256": target["sha256"], "results": results,
              "engine_or_asset_mutation_executed": False,
              "limit": "Baking flags are a source-supported next import candidate; the rotation here is analytical, not an Unreal correction PASS."}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(C.encoded(result))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
