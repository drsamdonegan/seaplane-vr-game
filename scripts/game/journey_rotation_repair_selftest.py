"""Focused host controls against immutable actual failure/probe evidence."""
import argparse
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import patch
import repair_journey_rotations as R
import journey_spawn_clearance as S
import journey_fixture_identity as I


class RepairControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old, _ = R.archive(ROOT, "FIXTURE")
        cls.profile = cls.old["derived_profile"]

    def test_both_exact_retained_archives(self):
        for target in ("FIXTURE","PRODUCTION"):
            report, pins = R.archive(ROOT,target)
            self.assertGreater(len(pins), 8)

    def test_wrong_archive_refused(self):
        with patch.object(R.C,"sha",return_value="0"*64):
            with self.assertRaises(ValueError): R.archive(ROOT,"FIXTURE")

    def test_measured_margin_preserves_source(self):
        before = deepcopy(self.profile)
        current,_ = S.measured_profile(ROOT,self.profile)
        self.assertEqual(self.profile,before)
        self.assertEqual(current["runtime_profile"],before["runtime_profile"])
        self.assertEqual(current["player_start_world"]["location_cm"],[8525.,-15270.,210.])
        self.assertEqual(current["aircraft_world"],before["aircraft_world"])

    def test_margin_rejects_unmeasured_source_location(self):
        profile = deepcopy(self.profile)
        profile["player_start_world"]["location_cm"][0] += .1
        with self.assertRaises(ValueError): S.measured_profile(ROOT,profile)

    def test_margin_changes_stable_identity(self):
        current,_ = S.measured_profile(ROOT,self.profile)
        self.assertNotEqual(I.digest(I.authored(current,self.old["defaults"])),self.old["profile_sha256"])
        self.assertEqual(I.authored(current,self.old["defaults"])["schema"],"journey-fixture-authored-identity-v2")

    def test_identity_rejects_other_margin(self):
        current,_ = S.measured_profile(ROOT,self.profile)
        current["player_start_clearance"]["runtime_offset_cm"][2] = 3.
        with self.assertRaises(ValueError): I.authored(current,self.old["defaults"])

    def test_explicit_before_profile_only_changes_reviewed_pose(self):
        current,_ = S.measured_profile(ROOT,self.profile)
        old = R.legacy_profile(current)
        for field in ("aircraft_world","player_start_world"):
            self.assertEqual(old[field]["rotation_deg"],[90,0,0])
            old[field]["rotation_deg"] = [0,90,0]
        self.assertEqual(old,self.profile)

    def test_other_rotation_cannot_use_repair(self):
        profile=deepcopy(self.profile)
        profile["aircraft_world"]["rotation_deg"]=[0,45,0]
        with self.assertRaises(ValueError): R.legacy_profile(profile)

    def test_fresh_audit_rejects_same_pid_or_bad_map(self):
        record={"schema":"journey-rotation-repair-v1","ok":True,"result":"PASS","target":"FIXTURE",
            "mode":"REPAIR","rotation_contract":R.M.CONTRACT,"acceptance_eligible":False,
            "map_sha256":"1"*64,"before_map_sha256":R.BAD_MAP["FIXTURE"],"pid":123,"run_id":"repair-control"}
        with patch.object(R.C,"load",return_value=record),patch.object(R.C,"sha",return_value="2"*64):
            R.previous(ROOT,"repair-control","FIXTURE","1"*64,456)
            for map_sha,pid in (("1"*64,123),("3"*64,456)):
                with self.assertRaises(ValueError): R.previous(ROOT,"repair-control","FIXTURE",map_sha,pid)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",type=Path,required=True)
    args,rest=parser.parse_known_args()
    ROOT=args.root.resolve()
    unittest.main(argv=[__file__,*rest])
