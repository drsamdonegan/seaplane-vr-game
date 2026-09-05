"""Host policy controls only; synthetic receipts never establish Unreal acceptance."""
from pathlib import Path
import unittest
import aggregate_navigation_import as A


class CollectionPolicy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.names = sorted(A.C.load(Path(__file__).with_name("navigation_profiles") /
                                     "island_nav_runtime_v1.json")["assets"])
        assert len(cls.names) == 107

    def phases(self):
        def phase(pid, session, start, end):
            result = {}
            for offset in range(0, len(self.names), 8):
                names = self.names[offset:offset + 8]
                row = {"pid": pid, "session_id": session, "started_utc": start,
                       "completed_utc": end, "package_hashes": {n: "a" * 64 for n in names}}
                A.assign_assets(result, names, row, self.names)
            return result
        return (phase(100, "initial", "2026-09-05T00:00:00Z", "2026-09-05T00:01:00Z"),
                phase(200, "reopened", "2026-09-05T00:02:00Z", "2026-09-05T00:03:00Z"))

    def test_full_107_partition(self):
        initial, _ = self.phases()
        A.complete_inventory(initial, self.names)

    def test_missing_asset(self):
        initial, _ = self.phases()
        del initial[self.names[0]]
        with self.assertRaises(ValueError): A.complete_inventory(initial, self.names)

    def test_shadowed_asset(self):
        initial, _ = self.phases()
        with self.assertRaises(ValueError): A.assign_assets(initial, [self.names[0]], {}, self.names)

    def test_unknown_asset(self):
        with self.assertRaises(ValueError): A.assign_assets({}, ["SM_NAV_Unknown"], {}, self.names)

    def test_nine_asset_scope(self):
        with self.assertRaises(ValueError): A.assign_assets({}, self.names[:9], {}, self.names)

    def test_empty_scope(self):
        with self.assertRaises(ValueError): A.assign_assets({}, [], {}, self.names)

    def test_duplicate_in_scope(self):
        with self.assertRaises(ValueError): A.assign_assets({}, [self.names[0]] * 2, {}, self.names)

    def test_duplicate_receipt_path(self):
        seen = set()
        A.unique(seen, "receipt path", "same.json")
        with self.assertRaises(ValueError): A.unique(seen, "receipt path", "same.json")

    def test_shadowed_receipt_bytes(self):
        seen = set()
        A.unique(seen, "recipe bytes", "a" * 64)
        with self.assertRaises(ValueError): A.unique(seen, "recipe bytes", "a" * 64)

    def test_duplicate_run_id(self):
        seen = set()
        A.unique(seen, "run ID", "audit-1")
        with self.assertRaises(ValueError): A.unique(seen, "run ID", "audit-1")

    def test_fresh_process_and_unchanged_packages(self):
        A.check_reopen(*self.phases())

    def test_reused_pid(self):
        initial, reopened = self.phases()
        reopened[self.names[0]]["pid"] = 100
        with self.assertRaises(ValueError): A.check_reopen(initial, reopened)

    def test_reused_session(self):
        initial, reopened = self.phases()
        reopened[self.names[0]]["session_id"] = "initial"
        with self.assertRaises(ValueError): A.check_reopen(initial, reopened)

    def test_reopen_before_last_initial_completion(self):
        initial, reopened = self.phases()
        initial[self.names[-1]]["completed_utc"] = "2026-09-05T00:02:01Z"
        with self.assertRaises(ValueError): A.check_reopen(initial, reopened)

    def test_package_changed_after_import(self):
        initial, reopened = self.phases()
        reopened[self.names[0]]["package_hashes"][self.names[0]] = "b" * 64
        with self.assertRaises(ValueError): A.check_reopen(initial, reopened)

    def test_missing_reopen_asset(self):
        initial, reopened = self.phases()
        del reopened[self.names[-1]]
        with self.assertRaises(ValueError): A.check_reopen(initial, reopened)

    def test_timestamp_needs_offset(self):
        with self.assertRaises(ValueError): A.timestamp("2026-09-05T00:00:00")


if __name__ == "__main__":
    unittest.main()
