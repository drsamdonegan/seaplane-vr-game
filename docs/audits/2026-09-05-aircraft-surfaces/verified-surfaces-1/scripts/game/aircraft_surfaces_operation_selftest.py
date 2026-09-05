"""Pure scope/predecessor controls; no Unreal imports or writes."""
from copy import deepcopy
import unittest
import author_production_aircraft_surfaces as S


class Controls(unittest.TestCase):
    def setUp(self):
        self.state={"actors":{"plane":{"components":{str(i):{"materials":["old"],"override_materials":[],
            "mesh":"protected-mesh","relative_transform":[0,0,0],"parent":"PhysicsBody","collision":"disabled"}
            for i in range(11)},"anchor":[90,0,90]},"dock":{"components":{},"pose":[80,-150,1]}}}
        self.paths=[str(i) for i in range(10)]
        self.prior={"schema":S.H.SCHEMA,"mode":"AUTHOR","result":"MATERIALS_SAVED_SHADER_VERIFIED","ok":True,
            "acceptance_eligible":False,"map":S.H.MAP,"map_sha256":"map","authored_sha256":S.H.identity(),
            "protected_unchanged":True,"source_inputs_unchanged":True}

    def test_exact_author_and_apply_predecessors(self):
        S.check_previous(self.prior,"APPLY","map")
        self.prior.update(mode="APPLY",result="SAVED_TEN_OVERRIDES_VERIFIED")
        S.check_previous(self.prior,"AUDIT","map")

    def test_failed_stale_wrong_scope_predecessors_refused(self):
        for key,value in (("schema","other"),("mode","APPLY"),("result","FAIL"),("ok",False),
            ("acceptance_eligible",True),("map","/Game/Other"),("map_sha256","old"),("authored_sha256","old"),
            ("protected_unchanged",False),("source_inputs_unchanged",False)):
            with self.subTest(key=key):
                row=deepcopy(self.prior);row[key]=value
                with self.assertRaises(ValueError): S.check_previous(row,"APPLY","map")

    def test_exact_ten_material_changes_allowed(self):
        other=deepcopy(self.state)
        for path in self.paths:other["actors"]["plane"]["components"][path].update(materials=["new"],override_materials=["new"])
        self.assertEqual(S.material_invariant(other,self.paths),S.material_invariant(self.state,self.paths))

    def test_eleven_or_duplicate_targets_refused(self):
        for paths in (self.paths+["10"],self.paths[:-1],self.paths[:-1]+["0"]):
            with self.assertRaises(ValueError): S.material_invariant(self.state,paths)

    def test_mesh_pose_parent_collision_preserved(self):
        for key,value in (("mesh","other"),("relative_transform",[0,-90,0]),("parent","Other"),("collision","enabled")):
            with self.subTest(key=key):
                other=deepcopy(self.state);other["actors"]["plane"]["components"]["0"][key]=value
                self.assertNotEqual(S.material_invariant(other,self.paths),S.material_invariant(self.state,self.paths))

    def test_protected_cockpit_material_not_exempt(self):
        other=deepcopy(self.state);other["actors"]["plane"]["components"]["10"]["materials"]=["new"]
        self.assertNotEqual(S.material_invariant(other,self.paths),S.material_invariant(self.state,self.paths))

    def test_anchor_and_dock_not_exempt(self):
        for actor,key,value in (("plane","anchor",[90,0,100]),("dock","pose",[81,-150,1])):
            other=deepcopy(self.state);other["actors"][actor][key]=value
            self.assertNotEqual(S.material_invariant(other,self.paths),S.material_invariant(self.state,self.paths))

    def test_missing_component_refused(self):
        self.state["actors"]["plane"]["components"].pop("0")
        with self.assertRaises(ValueError): S.material_invariant(self.state,self.paths)

    def test_only_two_owned_files(self):
        paths={str(S.ROOT/"unreal/SeaplaneVR/Content"/(S.H.material_path(role)[6:]+".uasset")):"hash" for role in S.H.MATERIALS}
        S.require_material_files(paths)
        paths["unexpected.uasset"]="hash"
        with self.assertRaises(ValueError): S.require_material_files(paths)


if __name__=="__main__":unittest.main()
