"""Host-only regression fixtures; never imports Unreal or opens an engine."""
from __future__ import annotations

import copy
import importlib.util
from pathlib import Path
import types
import unittest

import foliage_material_slots as slots

spec = importlib.util.spec_from_file_location("_repair_fixture", Path(__file__).with_name("repair_foliage_materials.py"))
repair = importlib.util.module_from_spec(spec)
spec.loader.exec_module(repair)

LEAF = slots.MATERIAL_ROOT + "MI_Leaves_Mid.MI_Leaves_Mid"
BARK = slots.MATERIAL_ROOT + "MI_Bark_Island.MI_Bark_Island"
ROCK = slots.MATERIAL_ROOT + "MI_Rock_Island.MI_Rock_Island"


class Mesh:
    def __init__(self, name, names):
        self.name, self.names = name, names

    def get_name(self):
        return self.name

    def get_editor_property(self, name):
        assert name == "static_materials"
        return [types.SimpleNamespace(get_editor_property=lambda key, n=n:
                n if key == "imported_material_slot_name" else "Display_" + n) for n in self.names]


class HISM:
    def __init__(self, mesh):
        self.mesh = mesh

    def get_editor_property(self, name):
        assert name == "static_mesh"
        return self.mesh


class SlotTests(unittest.TestCase):
    def test_two_slot_dark_crown_and_trunk(self):
        self.assertEqual(slots.resolve_slots("SM_Veg_broadleaf_a_02",
                         ["MAT_Leaf_Broadleaf_Dark", "MAT_Bark"]), [LEAF, BARK])

    def test_four_slots_have_three_leaf_roles(self):
        self.assertEqual(slots.resolve_slots("SM_Veg_broadleaf_a_00", [
            "MAT_Leaf_Broadleaf", "MAT_Bark", "MAT_Leaf_Broadleaf_Mid", "MAT_Leaf_Broadleaf_Dark"]),
            [LEAF, BARK, LEAF, LEAF])

    def test_imported_order_is_not_assumed(self):
        self.assertEqual(slots.resolve_slots("SM_Veg_broadleaf_a_02",
                         ["MAT_Bark", "MAT_Leaf_Broadleaf_Dark"]), [BARK, LEAF])

    def test_rim_is_broadleaf(self):
        self.assertEqual(slots.resolve_slots("SM_Veg_broadleaf_rim_05",
                         ["MAT_Leaf_Broadleaf_Dark", "MAT_Bark"]), [LEAF, BARK])

    def test_rock_and_driftwood(self):
        self.assertEqual(slots.resolve_slots("SM_ShoreRock_00", ["MAT_Rock_Shore"]), [ROCK])
        self.assertEqual(slots.resolve_slots("SM_Veg_driftwood_01", ["MAT_Bark"]), [BARK])

    def test_unused_slots_are_pruned_by_import(self):
        self.assertEqual(slots.resolve_slots("SM_Veg_fern_00", ["MAT_Leaf_Broadleaf"]), [LEAF])
        self.assertEqual(slots.resolve_slots("SM_Veg_moss_01", ["MAT_Leaf_Broadleaf_Mid"]), [LEAF])
        self.assertEqual(slots.resolve_slots("SM_Veg_shrub_01", [
            "MAT_Leaf_Broadleaf_Mid", "MAT_Leaf_Broadleaf_Dark"]), [LEAF, LEAF])
        self.assertEqual(slots.resolve_slots("SM_Veg_vine_00", [
            "MAT_Leaf_Broadleaf", "MAT_Bark"]), [LEAF, BARK])
        with self.assertRaises(ValueError):
            slots.resolve_slots("SM_Veg_fern_00", ["MAT_Leaf_Broadleaf", "MAT_Bark"])

    def test_unknown_missing_extra_duplicate_names_reject(self):
        for names in ([], ["MAT_Bark"], ["Material_0", "MAT_Bark"],
                      ["MAT_Leaf_Broadleaf_Dark", "None"], ["MAT_Bark", "MAT_Bark"],
                      ["MAT_Leaf_Broadleaf_Dark", "MAT_Bark", "MAT_Leaf_Broadleaf"]):
            with self.subTest(names=names), self.assertRaises(ValueError):
                slots.resolve_slots("SM_Veg_small_tree_02", names)

    def test_unknown_prototype_rejects(self):
        for name in ("SM_Veg_pine_00", "SM_Veg_small_tree_03", "SM_ShoreRock_05", "SM_Veg_broadleaf_a_99"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                slots.expected_source_slots(name)

    def test_imported_name_is_identity_not_display_name(self):
        mesh = Mesh("SM_Veg_small_tree_02", ["MAT_Bark", "MAT_Leaf_Broadleaf_Dark"])
        plan = slots.mesh_slot_plan(mesh.name, mesh)
        self.assertEqual([row["target"] for row in plan], [BARK, LEAF])
        self.assertEqual(plan[0]["slot_name"], "Display_MAT_Bark")

    def test_component_scope_and_counts(self):
        names = ["SM_Veg_%s_%02d" % (family, i) for family, count in slots.VARIANTS.items() for i in range(count)]
        names += ["SM_ShoreRock_%02d" % i for i in range(5)]
        placements = {family: {"source_prefix": "SM_Veg_%s_" % family, "count": count}
                      for family, count in slots.VARIANTS.items()}
        placements["shore_rocks"] = {"source_prefix": "SM_ShoreRock_", "count": 5}
        manifest = {"foliage_sources": {"objects": names}, "placements": placements}
        before, refs = {}, {}
        for name in names:
            family = next(k for k, p in placements.items() if name.startswith(p["source_prefix"]))
            mesh = Mesh(name, slots.expected_source_slots(name))
            refs[name] = (None, HISM(mesh))
            before[name] = {"actor_tags": ["gen:veg"], "label": "GEN_Veg_%s_%s" % (family, name),
                            "mesh": "/Game/Generated/Island/Foliage/%s.%s" % (name, name),
                            "instance_count": 1, "materials": [None] * len(mesh.names)}
        unreal = types.SimpleNamespace(HierarchicalInstancedStaticMeshComponent=HISM)
        self.assertEqual(len(repair.plan(unreal, manifest, before, refs)), 41)
        key = names[0]
        bad = copy.deepcopy(before)
        bad[key]["instance_count"] = 2
        with self.assertRaisesRegex(RuntimeError, "counts"):
            repair.plan(unreal, manifest, bad, refs)
        bad = copy.deepcopy(before)
        del bad[key]
        with self.assertRaisesRegex(RuntimeError, "41"):
            repair.plan(unreal, manifest, bad, refs)
        bad = copy.deepcopy(before)
        bad[key]["mesh"] = "/Game/Legacy/" + key + "." + key
        with self.assertRaisesRegex(RuntimeError, "destination"):
            repair.plan(unreal, manifest, bad, refs)

    def test_only_selected_materials_may_change(self):
        before = {"tree": {"materials": [BARK, LEAF], "instance_count": 10,
                            "collision_profile": "NoCollision", "transform": [1, 2, 3]},
                  "other": {"materials": [ROCK], "transform": [4, 5, 6]}}
        after = copy.deepcopy(before)
        after["tree"]["materials"] = [LEAF, BARK]
        repair.preserved(before, after, {"tree"})
        for owner, field, value in (("tree", "instance_count", 11),
                                   ("tree", "collision_profile", "BlockAll"),
                                   ("tree", "transform", [0, 0, 0]),
                                   ("other", "materials", [LEAF])):
            changed = copy.deepcopy(after)
            changed[owner][field] = value
            with self.subTest(owner=owner, field=field), self.assertRaises(RuntimeError):
                repair.preserved(before, changed, {"tree"})

    def test_instance_digest_detects_small_changes_and_nonfinite(self):
        self.assertNotEqual(repair.number_hash([1, 2, 3]), repair.number_hash([1, 2, 3 + 1e-10]))
        with self.assertRaises(RuntimeError):
            repair.number_hash([float("nan")])


if __name__ == "__main__":
    unittest.main(verbosity=2)
