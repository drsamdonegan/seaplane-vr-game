"""Host controls for saved-fixture identity migration; no Unreal or source mutations."""
import argparse
import copy
from pathlib import Path
import unittest
from unittest.mock import patch
import journey_fixture_identity as identity

ROOT = Path(__file__).resolve().parents[2]


class FixtureIdentityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old, cls.files = identity.legacy_archive(ROOT)

    def setUp(self):
        self.profile = copy.deepcopy(self.old["derived_profile"])
        self.defaults = copy.deepcopy(self.old["defaults"])
        self.tags = ["journey-profile:" + identity.LEGACY_PROFILE_SHA]

    def verify(self):
        return identity.verify_legacy(ROOT, self.profile, self.defaults, self.tags)

    def test_exact_saved_full_scene(self):
        result = self.verify()
        self.assertFalse(result["retagged_or_saved"])
        self.assertTrue(result["live_scene_checks_required"])
        self.assertEqual(len(self.files), 8)

    def test_execution_bindings_do_not_redefine_authored_scene(self):
        expected = self.verify()["authored_identity_sha256"]
        self.profile["frozen_files"] = {"rebuilt-runtime.dll": "new", "corrected-recipe.py": "new"}
        self.profile["mooring"]["reload_receipt"] = "different receipt location"
        self.profile["clearance_receipt"] = "different receipt location"
        self.profile["supports"].reverse()
        self.assertEqual(self.verify()["authored_identity_sha256"], expected)

    def test_anchor_change_refused(self):
        next(iter(self.profile["anchors"].values()))["location_cm"][0] += .1
        with self.assertRaises(ValueError): self.verify()

    def test_asset_change_refused(self):
        self.profile["frozen_assets"][next(iter(self.profile["frozen_assets"]))] = "0" * 64
        with self.assertRaises(ValueError): self.verify()

    def test_collision_change_refused(self):
        self.profile["traversal"]["collision_readback"]["facts"]["simple_count"] += 1
        with self.assertRaises(ValueError): self.verify()

    def test_socket_change_refused(self):
        self.profile["mooring"]["socket_name"] = "OtherSocket"
        with self.assertRaises(ValueError): self.verify()

    def test_compiled_default_change_refused(self):
        self.defaults["mass_kg"] += 1
        with self.assertRaises(ValueError): self.verify()

    def test_ambiguous_tag_refused(self):
        self.tags.append("journey-authored:other")
        with self.assertRaises(ValueError): self.verify()

    def test_unknown_profile_field_refused(self):
        self.profile["new_geometry_contract"] = True
        with self.assertRaises(ValueError): self.verify()

    def test_modified_saved_map_refused(self):
        original = identity.sha
        with patch.object(identity, "sha", lambda p: "0" * 64 if Path(p) == ROOT / identity.MAP_REL else original(p)):
            with self.assertRaisesRegex(ValueError, "exact saved full fixture"): self.verify()

    def test_modified_saved_data_refused(self):
        original = identity.sha
        with patch.object(identity, "sha", lambda p: "0" * 64 if Path(p) == ROOT / identity.DATA_REL else original(p)):
            with self.assertRaisesRegex(ValueError, "exact saved full fixture"): self.verify()

    def test_modified_archive_refused(self):
        with patch.object(identity, "sha", return_value="0" * 64):
            with self.assertRaisesRegex(ValueError, "archive manifest"): self.verify()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    args, remaining = parser.parse_known_args()
    ROOT = args.root.resolve()
    unittest.main(argv=[__file__, *remaining])
