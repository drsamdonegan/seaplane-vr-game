"""Pure receipt/scope rejection controls; no Unreal imports, files or mutation."""
from copy import deepcopy
import unittest
import assign_production_cockpit as A


class Controls(unittest.TestCase):
    def setUp(self):
        self.plan = {"map": A.P.MAP, "required_production_pose_binding": {
            "required_schema": "journey-rotation-repair-v1", "rotation_contract": "verified-axes",
            "audit_run_id": "rotation", "map_sha256": "map"}}
        self.rotation = {"schema": "journey-rotation-repair-v1", "target": "PRODUCTION", "mode": "AUDIT",
            "ok": True, "result": "PASS", "acceptance_eligible": False, "fresh_process_audit": True,
            "rotation_contract": "verified-axes", "map": A.P.MAP, "orientation_readback": {"aircraft": {}, "start": {}}}
        self.rotation.update(run_id="rotation", map_sha256="map")
        self.assignment = {"schema": A.SCHEMA, "mode": "APPLY", "ok": True, "result": "SAVED_FIVE_REFERENCES_VERIFIED",
            "acceptance_eligible": False, "map": A.P.MAP, "map_sha256": "map", "plan_sha256": "plan",
            "rotation_audit_sha256": "rotation", "pid": 100, "protected_unchanged": True}
        self.state = {"actors": {"plane": {"components": {str(i): {"mesh": "old", "materials": ["old"],
            "parent": "PhysicsBody", "relative_transform": [0,0,0], "override_materials": []} for i in range(6)},
            "anchor": [90,0,90]}, "start": {"components": {}, "transform": [1,2,3]}}}
        self.allowed = [str(i) for i in range(5)]

    def test_actual_scope_positive(self):
        A.check_rotation(self.rotation, self.plan)
        A.check_assignment(self.assignment, "plan", "rotation", "map", 101)

    def test_rotation_failures(self):
        for key, value in (("target","FIXTURE"),("mode","REPAIR"),("ok",False),("result","FAIL"),
            ("acceptance_eligible",True),("fresh_process_audit",False),("rotation_contract","old-constructor"),
            ("map","/Game/Other"),("run_id","other"),("map_sha256","old"),("orientation_readback",{"aircraft":{}})):
            with self.subTest(key=key):
                item=deepcopy(self.rotation); item[key]=value
                with self.assertRaises(ValueError): A.check_rotation(item,self.plan)

    def test_assignment_failures(self):
        for key,value in (("schema","other"),("mode","AUDIT"),("ok",False),("result","FAIL"),
            ("acceptance_eligible",True),("map","/Game/Other"),("map_sha256","old"),
            ("plan_sha256","old"),("rotation_audit_sha256","old"),("pid",101),("protected_unchanged",False)):
            with self.subTest(key=key):
                item=deepcopy(self.assignment);item[key]=value
                with self.assertRaises(ValueError): A.check_assignment(item,"plan","rotation","map",101)

    def test_only_five_meshes_and_inherited_materials_are_exempt(self):
        after=deepcopy(self.state)
        for key in self.allowed:
            after["actors"]["plane"]["components"][key].update(mesh="new",materials=["new"])
        self.assertEqual(A.invariant(after,self.allowed),A.invariant(self.state,self.allowed))
        self.assertEqual(self.state["actors"]["plane"]["components"]["0"]["mesh"],"old")

    def test_sixth_mesh_is_not_exempt(self):
        after=deepcopy(self.state);after["actors"]["plane"]["components"]["5"]["mesh"]="new"
        self.assertNotEqual(A.invariant(after,self.allowed),A.invariant(self.state,self.allowed))

    def test_control_pose_parent_and_override_changes_are_not_exempt(self):
        for key,value in (("relative_transform",[0,-90,0]),("parent","DecorationRoot"),("override_materials",["Other"])):
            with self.subTest(key=key):
                after=deepcopy(self.state);after["actors"]["plane"]["components"]["0"][key]=value
                self.assertNotEqual(A.invariant(after,self.allowed),A.invariant(self.state,self.allowed))

    def test_anchor_and_other_actor_are_not_exempt(self):
        for actor,key,value in (("plane","anchor",[90,0,105]),("start","transform",[1,2,5])):
            with self.subTest(key=key):
                after=deepcopy(self.state);after["actors"][actor][key]=value
                self.assertNotEqual(A.invariant(after,self.allowed),A.invariant(self.state,self.allowed))

    def test_missing_or_recreated_component_refused(self):
        after=deepcopy(self.state);after["actors"]["plane"]["components"]["new-object"]=after["actors"]["plane"]["components"].pop("0")
        with self.assertRaises(ValueError): A.invariant(after,self.allowed)

    def test_duplicate_component_identity_refused(self):
        after=deepcopy(self.state);after["actors"]["start"]["components"]["0"]=deepcopy(after["actors"]["plane"]["components"]["0"])
        with self.assertRaises(ValueError): A.invariant(after,self.allowed)

    def test_output_path_escape_refused(self):
        for value in ("../other","a/b","",None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError): A.safe_id(value)


if __name__ == "__main__": unittest.main()
