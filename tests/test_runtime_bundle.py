from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "lib"))

from runtime_bundle import (  # noqa: E402
    BundleValidationError,
    count_csv_rows,
    validate_manifest_shape,
)


def valid_manifest() -> dict:
    return {
        "schema_version": 1,
        "build_id": "island-0123456789abcdef",
        "git_commit": "b0547a4ec791be68fc1c6187b7ed3a28e1e23a4f",
        "dirty_worktree": True,
        "seed": 74219,
        "blender_version": "5.2.0 LTS",
        "python_version": "3.13.13",
        "units": "metres",
        "up_axis": "Z",
        "island_entrance_direction": "-Y",
        "sea_level_m": 0.0,
        "bounds_m": [[-1.0, -2.0, -3.0], [4.0, 5.0, 6.0]],
        "render_sector_count": 1,
        "render_triangle_count": 100,
        "collision_triangle_count": 30,
        "foliage_counts": {"tree": 1},
        "prop_counts": {"pier_meshes": 1},
        "source_hashes": {"source": "0" * 64},
        "artifact_hashes": {"artifact": "1" * 64},
        "camera_specific_content": False,
        "contact_sheet": "runtime_single_world_island-0123456789abcdef.png",
        "render_sectors": {
            "SM_Test": {
                "triangles": 100,
                "traversal_collision": "COLQ_SM_Test",
            }
        },
        "collision": [
            {
                "object": "COLQ_SM_Test",
                "collision_layer": "TraversalQuery",
                "triangles": 20,
                "bounds_m": [[-1, -1, -1], [1, 1, 1]],
            },
            {
                "object": "COLV_Test",
                "collision_layer": "AircraftSafety",
                "triangles": 10,
                "bounds_m": [[-1, -1, -1], [1, 1, 1]],
            },
        ],
        "placements": {
            "tree": {
                "count": 1,
                "csv": "foliage/tree.csv",
                "source_prefix": "SM_Tree_",
            }
        },
    }


class RuntimeManifestTests(unittest.TestCase):
    def test_formal_schema_is_valid_json(self) -> None:
        schema = json.loads((ROOT / "schemas" / "runtime_manifest.schema.json").read_text())
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertIn("collision", schema["$defs"])

    def test_minimal_manifest_passes_contract(self) -> None:
        self.assertEqual(validate_manifest_shape(valid_manifest()), [])

    def test_legacy_collision_prefix_fails(self) -> None:
        manifest = valid_manifest()
        manifest["collision"][0]["object"] = "COL_SM_Test"
        errors = validate_manifest_shape(manifest)
        self.assertTrue(any("legacy ambiguous prefix" in error for error in errors))

    def test_camera_specific_content_cannot_pass(self) -> None:
        manifest = valid_manifest()
        manifest["camera_specific_content"] = True
        self.assertIn("camera_specific_content must be false",
                      validate_manifest_shape(manifest))

    def test_collision_count_must_equal_records(self) -> None:
        manifest = valid_manifest()
        manifest["collision_triangle_count"] += 1
        self.assertIn("collision_triangle_count disagrees with collision sum",
                      validate_manifest_shape(manifest))

    def test_csv_count_and_finite_values(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tree.csv"
            path.write_text(
                "x,y,z,yaw_deg,tilt_deg,tilt_dir_deg,scale\n"
                "1,2,3,45,0,0,1\n-1,-2,0,90,5,2,0.75\n",
                encoding="utf-8")
            self.assertEqual(count_csv_rows(path), 2)

    def test_csv_rejects_nan(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tree.csv"
            path.write_text(
                "x,y,z,yaw_deg,tilt_deg,tilt_dir_deg,scale\n"
                "nan,2,3,45,0,0,1\n",
                encoding="utf-8")
            with self.assertRaises(BundleValidationError):
                count_csv_rows(path)


if __name__ == "__main__":
    unittest.main()
