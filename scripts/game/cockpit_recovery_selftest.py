"""Host controls against actual crash archive; no Unreal import or mutation."""
import argparse
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import unittest
import weakref
import recover_production_cockpit as R


class Controls(unittest.TestCase):
    def test_actual_crash_archive_and_fresh_pid(self):
        record,pins=R.archive(ROOT,999999)
        self.assertEqual(record["saved_map_sha256"],R.CANDIDATE_SHA)
        self.assertEqual(len(pins),9)

    def test_same_failed_pid_refused(self):
        with self.assertRaises(ValueError): R.archive(ROOT,34840)

    def test_wrong_manifest_refused(self):
        with patch.object(R.P,"sha",return_value="0"*64):
            with self.assertRaises(ValueError): R.archive(ROOT,999999)

    def test_forged_successful_wrapper_refused(self):
        native_load=R.P.load
        def altered(path):
            result=native_load(path)
            if str(path).endswith("cockpit-instance-assign-2\\receipt.json") or str(path).endswith("cockpit-instance-assign-2/receipt.json"):
                result["status"]="PASS"
            return result
        with patch.object(R.P,"load",side_effect=altered):
            with self.assertRaises(ValueError): R.archive(ROOT,999999)

    def test_recovery_cannot_be_apply_predecessor(self):
        record={"schema":R.SCHEMA,"mode":"RECOVERY_AUDIT","ok":True,"result":"RETAINED_CANDIDATE_NATIVE_CONTRACTS_VERIFIED",
            "acceptance_eligible":False,"map":R.P.MAP,"map_sha256":R.CANDIDATE_SHA,"pid":123,"protected_unchanged":True}
        with self.assertRaises(ValueError): R.A.check_assignment(record,"plan","rotation",R.CANDIDATE_SHA,456)

    def test_dirty_helper_does_not_retain_packages_across_reload(self):
        held=[]
        class Package:
            def get_path_name(self): return R.P.MAP
        def dirty():
            package=Package();held.append(weakref.ref(package));return [package]
        native=SimpleNamespace(EditorLoadingAndSavingUtils=SimpleNamespace(
            get_dirty_map_packages=dirty,get_dirty_content_packages=lambda:[]))
        names=R.A.dirty_package_names(native)
        self.assertEqual(names,[R.P.MAP])
        self.assertTrue(all(reference() is None for reference in held))
        self.assertTrue(all(isinstance(name,str) for name in names))

    def test_only_process_specific_diagnostic_hash_is_exempt(self):
        before={"preserved":{"observable_state_sha256":"1"*64,"actor_count":170},"aircraft":{"anchor":[90,0,90]}}
        after={"preserved":{"observable_state_sha256":"2"*64,"actor_count":170},"aircraft":{"anchor":[90,0,90]}}
        self.assertEqual(R.scene_semantics(before),R.scene_semantics(after))
        after["aircraft"]["anchor"][2]=105
        self.assertNotEqual(R.scene_semantics(before),R.scene_semantics(after))


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--root",type=Path,required=True)
    args,rest=parser.parse_known_args();ROOT=args.root.resolve()
    unittest.main(argv=[__file__,*rest])
