"""Host negative controls over the real archived scene; never starts Unreal."""
import argparse
from copy import deepcopy
import math
from pathlib import Path
import tempfile
import unittest
import navigation_scene_contract as C


class SceneContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report, cls.bindings = C.archive(ROOT)
        cls.observed = cls.report["observation"]
        cls.start = [7965.000152587891,-19000.,211.09999465942383,0.,0.,math.sqrt(.5),math.sqrt(.5),1.,1.,1.]

    def test_exact_actual_inventory(self):
        retired = C.selection(self.observed)
        self.assertEqual(len(retired),137)
        self.assertIn(C.HERO,retired)
        self.assertNotIn(C.START,retired)
        self.assertEqual(300-137+101+1+1,266)

    def test_wrong_retirement_identity(self):
        value = deepcopy(self.observed)
        value["retirement_proposal"]["actor_paths"][0] = C.START
        with self.assertRaisesRegex(ValueError,"measured actor roles"): C.selection(value)

    def test_duplicated_retirement(self):
        value = deepcopy(self.observed)
        rows = value["retirement_proposal"]["actor_paths"]
        rows[0] = rows[1]
        with self.assertRaises(ValueError): C.selection(value)

    def test_renamed_old_aircraft(self):
        value = deepcopy(self.observed)
        value["actors"][C.HERO]["label"] = "OtherHero"
        with self.assertRaises(ValueError): C.selection(value)

    def test_second_player_start(self):
        value = deepcopy(self.observed)
        value["actors"][C.HERO]["class"] = "/Script/Engine.PlayerStart"
        with self.assertRaises(ValueError): C.selection(value)

    def test_only_exact_world_prefix_remapped(self):
        samples = {"world":C.SOURCE_WORLD,"actor":C.START,"asset":C.SOURCE,"other":C.SOURCE_WORLD+"Extra:Actor"}
        actual = C.remap(samples)
        self.assertEqual(actual["asset"],C.SOURCE)
        self.assertEqual(actual["other"],samples["other"])
        self.assertEqual(actual["actor"],C.DEST_WORLD+":PersistentLevel.PlayerStart_0")

    def test_copy_retains_every_observed_component(self):
        value = C.expected_observation(self.observed)
        self.assertEqual(len(value["actors"]),307)
        self.assertEqual(len(value["components"]),495)
        C.equal(value,C.remap({key:self.observed[key] for key in ("actors","components")}))

    def test_only_start_pose_and_settings_tag_change(self):
        value = C.expected_observation(self.observed,True,self.start,"a"*64)
        self.assertEqual(len(value["actors"]),170)
        self.assertEqual(value["actors"][C.remap(C.START)]["world_transform"],self.start)
        for path,actor in value["actors"].items():
            original = C.remap(self.observed["actors"])[path]
            if path == C.remap(C.START):
                original["world_transform"] = self.start
            if path == C.remap(C.SETTINGS):
                original["tags"] = ["navscene-authored:"+"a"*64]
            C.equal(actor,original)
        self.assertNotIn(C.remap(C.HERO),value["actors"])

    def test_existing_start_child_scale_preserved(self):
        value = C.expected_observation(self.observed,True,self.start,"a"*64)
        keys = value["actors"][C.remap(C.START)]["components"]
        for key in keys:
            component = value["components"][key]
            C.equal(component["world_transform"][:3],self.start[:3])
            source = self.observed["components"][key.replace(C.DEST_WORLD,C.SOURCE_WORLD)]
            C.equal(component["world_transform"][7:],source["world_transform"][7:])

    def test_quaternion_composition_has_independent_known_result(self):
        parent = [10,20,30,0,0,math.sqrt(.5),math.sqrt(.5),1,1,1]
        child = [2,0,3,0,0,0,1,.5,.5,.5]
        C.equal(C.compose(parent,child),[10,22,33,0,0,math.sqrt(.5),math.sqrt(.5),.5,.5,.5])

    def test_preservation_rejects_material_and_visibility_edits(self):
        values = {key:deepcopy(self.observed[key]) for key in ("actors","components")}
        key = next(k for k,v in values["components"].items() if v.get("materials") and "StaticMeshActor_146." in k)
        changed = deepcopy(values)
        changed["components"][key]["materials"][0] = "/Game/Other.Other"
        with self.assertRaises(ValueError): C.equal(changed,values)
        changed = deepcopy(values)
        changed["components"][key]["visible"] = False
        with self.assertRaises(ValueError): C.equal(changed,values)

    def test_preservation_rejects_instance_change(self):
        row = next(v for v in self.observed["components"].values() if v.get("instance_count",0)>0)
        changed = deepcopy(row)
        changed["instance_local_transforms"][0][0] += .1
        with self.assertRaises(ValueError): C.equal(changed,row)

    def test_preservation_rejects_unknown_field_or_nonfinite(self):
        with self.assertRaises(ValueError): C.equal({"new":1},{})
        with self.assertRaises(ValueError): C.equal([float("nan")],[0.])
        with self.assertRaises(ValueError): C.equal(True,1)

    def test_predecessor_binds_scope_stage_and_current_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root/"gates/mcp/copy-1/builder.json"
            path.parent.mkdir(parents=True)
            row = {"schema":"navigation-scene-recipe-v1","ok":True,"result":"PASS","stage":"COPY","run_id":"copy-1",
                "destination":C.DEST,"acceptance_eligible":False,"authored_sha256":"a"*64,"map_sha256":"b"*64}
            path.write_bytes(C.encoded(row))
            C.previous(root,"copy-1",{"COPY"},"b"*64,"a"*64)
            for key,value in (("stage","AUDIT"),("destination",C.SOURCE),("map_sha256","c"*64),("authored_sha256","c"*64),("acceptance_eligible",True)):
                changed = {**row,key:value}
                path.write_bytes(C.encoded(changed))
                with self.assertRaises(ValueError): C.previous(root,"copy-1",{"COPY"},"b"*64,"a"*64)

    def test_unsafe_run_ids(self):
        for value in ("", "../copy", "x/y", "C:temp", "a"*81, None):
            with self.assertRaises(ValueError): C.safe_id(value)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    ROOT = args.root.resolve()
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(SceneContract))
    raise SystemExit(0 if result.wasSuccessful() else 1)
