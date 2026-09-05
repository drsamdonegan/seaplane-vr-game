"""Pure Python import-provenance regressions. No Unreal, assets, or files are mutated.

Run: python -B scripts/game/import_result_resolution_selftest.py
Fixtures intentionally include stale inventory and contradictory path diagnostics. The
adapter checks execute only the builder's import_fbx function with local test doubles;
they do not import or execute the builder's main/cleanup/build phases.
"""
from __future__ import annotations

import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
from types import SimpleNamespace
import unittest

from import_result_resolution import ImportResultResolutionError, resolve_import_task


HERE = Path(__file__).resolve().parent
ROOT = "/Game/Generated/Island/Props"
STEM = "Lagoon_Props"


class FakeObject:
    def __init__(self, name, root=ROOT, path=None):
        self.name = name
        self.path = path if path is not None else root + "/" + name + "." + name

    def get_name(self):
        return self.name

    def get_path_name(self):
        return self.path


class FakeStaticMesh(FakeObject):
    pass


class FakeTask:
    def __init__(self, returned, diagnostic_paths=(), error=None):
        self.returned = returned
        self.diagnostic_paths = diagnostic_paths
        self.error = error
        self.get_objects_calls = 0
        self.properties = {}

    def get_objects(self):
        self.get_objects_calls += 1
        if self.error:
            raise self.error
        return self.returned

    def get_editor_property(self, name):
        if name != "imported_object_paths":
            raise AssertionError("unexpected property read: " + name)
        if isinstance(self.diagnostic_paths, Exception):
            raise self.diagnostic_paths
        return self.diagnostic_paths

    def set_editor_property(self, name, value):
        self.properties[name] = value


class ResolverTests(unittest.TestCase):
    def resolve(self, objects, expected=("SM_BeachTent",), root=ROOT, stem=STEM):
        task = FakeTask(objects)
        result = resolve_import_task(task, root, stem, list(expected), FakeStaticMesh)
        self.assertEqual(task.get_objects_calls, 1)
        json.dumps(result[1], sort_keys=True)
        return result

    def reject(self, objects, expected=("SM_BeachTent",), **kwargs):
        with self.assertRaises(ImportResultResolutionError) as raised:
            self.resolve(objects, expected, **kwargs)
        json.dumps(raised.exception.facts, sort_keys=True)
        return raised.exception.facts

    def test_current_exact_reference_is_preserved(self):
        current = FakeStaticMesh("SM_BeachTent")
        result, facts = self.resolve([current])
        self.assertIs(result["SM_BeachTent"][1], current)
        self.assertEqual(facts["resolved"], {"SM_BeachTent": current.path})

    def test_one_known_prefix_is_allowed(self):
        current = FakeStaticMesh("Lagoon_Props_SM_BeachTent")
        result, _ = self.resolve([current])
        self.assertIs(result["SM_BeachTent"][1], current)

    def test_same_full_path_is_deduplicated(self):
        current = FakeStaticMesh("SM_BeachTent")
        other_wrapper = FakeStaticMesh("SM_BeachTent")
        result, facts = self.resolve([current, current, other_wrapper])
        self.assertIs(result["SM_BeachTent"][1], current)
        self.assertEqual(facts["static_mesh_count"], 1)
        self.assertEqual(facts["duplicate_object_paths"], [{"path": current.path, "occurrences": 3}])

    def test_two_current_aliases_are_ambiguous(self):
        facts = self.reject([FakeStaticMesh("SM_BeachTent"), FakeStaticMesh("Lagoon_Props_SM_BeachTent")])
        self.assertEqual(facts["missing"], [])
        self.assertEqual([row["name"] for row in facts["ambiguous"]], ["SM_BeachTent"])
        self.assertEqual(facts["resolved"], {})

    def test_arbitrary_suffix_is_rejected(self):
        facts = self.reject([FakeStaticMesh("Old_Source_SM_BeachTent")])
        self.assertEqual(facts["missing"], ["SM_BeachTent"])
        self.assertEqual(len(facts["unexpected"]), 1)

    def test_prefix_is_removed_only_once(self):
        facts = self.reject([FakeStaticMesh("Lagoon_Props_Lagoon_Props_SM_BeachTent")])
        self.assertEqual(len(facts["unexpected"]), 1)

    def test_partial_current_result_cannot_succeed(self):
        facts = self.reject([FakeStaticMesh("SM_BeachTent")], ("SM_BeachTent", "COLV_LagoonPier"))
        self.assertEqual(facts["missing"], ["COLV_LagoonPier"])

    def test_empty_and_none_results_cannot_succeed(self):
        for returned in ([], None):
            with self.subTest(returned=returned):
                facts = self.reject(returned)
                self.assertEqual(facts["returned_object_count"], 0)
                self.assertEqual(facts["static_mesh_count"], 0)

    def test_get_objects_failure_has_no_path_fallback(self):
        task = FakeTask([], [FakeStaticMesh("SM_BeachTent").path], RuntimeError("current import failed"))
        with self.assertRaises(ImportResultResolutionError) as raised:
            resolve_import_task(task, ROOT, STEM, ["SM_BeachTent"], FakeStaticMesh)
        self.assertEqual(task.get_objects_calls, 1)
        self.assertIsNone(raised.exception.facts["returned_object_count"])
        self.assertIn("current import failed", raised.exception.facts["get_objects_error"])

    def test_non_mesh_result_cannot_satisfy_mesh_name(self):
        facts = self.reject([FakeObject("SM_BeachTent")])
        self.assertEqual(facts["returned_objects"][0]["class"], "FakeObject")
        self.assertFalse(facts["returned_objects"][0]["static_mesh"])

    def test_non_mesh_result_is_recorded_separately(self):
        _, facts = self.resolve([FakeStaticMesh("SM_BeachTent"), FakeObject("ImportMetadata")])
        self.assertEqual(facts["returned_object_count"], 2)
        self.assertEqual(facts["static_mesh_count"], 1)

    def test_complete_set_plus_unexpected_mesh_fails(self):
        facts = self.reject([FakeStaticMesh("SM_BeachTent"), FakeStaticMesh("SM_NotInManifest")])
        self.assertEqual(facts["missing"], [])
        self.assertEqual(facts["unexpected"][0]["name"], "SM_NotInManifest")

    def test_complete_set_plus_nested_result_fails(self):
        facts = self.reject([FakeStaticMesh("SM_BeachTent"), FakeStaticMesh("SM_BeachTent", ROOT + "/Old")])
        self.assertEqual(facts["missing"], [])
        self.assertEqual(facts["out_of_destination"][0]["package_parent"], ROOT + "/Old")

    def test_outside_and_sibling_prefix_destinations_fail(self):
        for destination in (ROOT + "Extra", "/Game/Elsewhere"):
            with self.subTest(destination=destination):
                facts = self.reject([FakeStaticMesh("SM_BeachTent", destination)])
                self.assertEqual(len(facts["out_of_destination"]), 1)

    def test_malformed_or_subobject_mesh_path_fails(self):
        for path in (ROOT + "/SM_BeachTent", ROOT + "/SM_BeachTent.SM_BeachTent:Child",
                     ROOT + "/OtherPackage.SM_BeachTent",
                     ROOT + "/../Props/SM_BeachTent.SM_BeachTent"):
            with self.subTest(path=path):
                facts = self.reject([FakeStaticMesh("SM_BeachTent", path=path)])
                self.assertEqual(len(facts["invalid_returned_objects"]), 1)

    def test_null_object_fails_even_with_complete_set(self):
        facts = self.reject([FakeStaticMesh("SM_BeachTent"), None])
        self.assertEqual(len(facts["invalid_returned_objects"]), 1)

    def test_conflicting_class_for_same_path_fails(self):
        facts = self.reject([FakeStaticMesh("SM_BeachTent"), FakeObject("SM_BeachTent")])
        self.assertEqual(len(facts["invalid_returned_objects"]), 1)

    def test_one_object_cannot_fill_two_expected_names(self):
        facts = self.reject([FakeStaticMesh("Lagoon_Props_SM_BeachTent")],
                            ("SM_BeachTent", "Lagoon_Props_SM_BeachTent"))
        self.assertEqual(len(facts["alias_conflicts"]), 1)
        self.assertEqual(facts["resolved"], {})

    def test_duplicate_expected_names_fail(self):
        with self.assertRaisesRegex(ValueError, "must be unique"):
            self.resolve([FakeStaticMesh("SM_BeachTent")], ("SM_BeachTent", "SM_BeachTent"))

    def test_order_does_not_change_mapping_or_facts(self):
        objects = [FakeStaticMesh("SM_BeachTent"), FakeStaticMesh("Lagoon_Props_COLV_LagoonPier")]
        one, one_facts = self.resolve(objects, ("SM_BeachTent", "COLV_LagoonPier"))
        two, two_facts = self.resolve(list(reversed(objects)), ("COLV_LagoonPier", "SM_BeachTent"))
        self.assertEqual(one, two)
        self.assertEqual(one_facts, two_facts)

    def test_three_imports_remain_task_scoped(self):
        fixtures = (
            ("Sectors", "Island_Sectors", ["SM_Island_00", "COLQ_Island_00"]),
            ("Props", "Lagoon_Props", ["SM_BeachTent", "COLV_LagoonPier"]),
            ("Foliage", "Foliage_Sources", ["SM_Pine_00", "SM_Shrub_00"]),
        )
        for folder, stem, names in fixtures:
            with self.subTest(folder=folder):
                root = "/Game/Generated/Island/" + folder
                objects = [FakeStaticMesh(stem + "_" + name, root) for name in names]
                result, facts = self.resolve(objects, names, root, stem)
                self.assertEqual(set(result), set(names))
                self.assertEqual(facts["destination"], root)


class BuilderAdapterTests(unittest.TestCase):
    def make_adapter(self, task):
        # Read/compile just the actual import adapter. Executing the whole module would run
        # Unreal and is deliberately prohibited here.
        tree = ast.parse((HERE / "build_island_level.py").read_text(encoding="utf-8-sig"))
        function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "import_fbx")
        calls = []

        def no_inventory(*args, **kwargs):
            self.fail("destination-wide asset inventory/load must never be queried")

        def import_tasks(tasks):
            self.assertEqual(tasks, [task])
            calls.append("import")

        unreal = SimpleNamespace(
            StaticMesh=FakeStaticMesh,
            AssetImportTask=lambda: task,
            EditorAssetLibrary=SimpleNamespace(does_directory_exist=lambda root: True,
                list_assets=no_inventory, load_asset=no_inventory),
            AssetToolsHelpers=SimpleNamespace(get_asset_tools=lambda: SimpleNamespace(import_asset_tasks=import_tasks)),
            InterchangeManager=SimpleNamespace(get_interchange_manager_scripted=lambda:
                SimpleNamespace(wait_until_all_tasks_done=lambda value: calls.append(("wait", value)))),
        )

        def fail(message):
            raise RuntimeError(message)

        namespace = {"os": os, "importlib": importlib, "unreal": unreal,
            "BUNDLE": str(HERE), "IMPORT_RESOLVER_PATH": str(HERE / "import_result_resolution.py"),
            "IMPORT_RUNS": [], "fail": fail, "FBX_IMPORT_OFFSET_SCALE": 1.0,
            "get_fbx_pipeline": lambda source: ("pipeline-object", {"fixture": "pipeline preserved"}),
            "sha256_file": lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()}
        exec(compile(ast.Module(body=[function], type_ignores=[]), "<world-import-adapter-only>", "exec"), namespace)
        return namespace["import_fbx"], namespace["IMPORT_RUNS"], calls

    def test_49_current_props_ignore_49_stale_aliases(self):
        # Cardinality matches the retained failure: 26 render props + 23 collision meshes.
        # These synthetic identifiers are independent fixtures, not a replayed manifest.
        names = ["SM_Prop_%02d" % i for i in range(26)] + ["COLQ_Prop_%02d" % i for i in range(22)] + ["COLV_LagoonPier"]
        current = [FakeStaticMesh(name) for name in names]
        stale_inventory = [FakeStaticMesh(STEM + "_" + name) for name in names]
        # Diagnostic paths can include every stale alias. Only get_objects may select meshes.
        task = FakeTask(current, [mesh.path for mesh in current + stale_inventory])
        adapter, runs, calls = self.make_adapter(task)
        facts, resolved = adapter("import_result_resolution.py", ROOT, STEM, names)
        self.assertEqual(len(resolved), 49)
        self.assertEqual(len(facts["imported_object_paths"]), 98)
        self.assertEqual(facts["resolution"]["static_mesh_count"], 49)
        for obj in current:
            self.assertIs(resolved[obj.name][1], obj)
        self.assertEqual(task.get_objects_calls, 1)
        self.assertFalse(task.properties["async_"])
        self.assertTrue(task.properties["save"])
        self.assertTrue(task.properties["replace_existing"])
        self.assertEqual(task.properties["options"], "pipeline-object")
        self.assertEqual(calls, ["import", ("wait", False)])
        self.assertEqual(runs, [facts])
        json.dumps(runs)

    def test_valid_objects_succeed_with_empty_diagnostic_paths(self):
        task = FakeTask([FakeStaticMesh("SM_BeachTent")])
        adapter, runs, _ = self.make_adapter(task)
        facts, _ = adapter("import_result_resolution.py", ROOT, STEM, ["SM_BeachTent"])
        self.assertEqual(facts["imported_object_paths"], [])
        self.assertEqual(len(runs), 1)

    def test_diagnostic_property_failure_does_not_replace_current_objects(self):
        task = FakeTask([FakeStaticMesh("SM_BeachTent")], RuntimeError("diagnostics unavailable"))
        adapter, _, _ = self.make_adapter(task)
        facts, result = adapter("import_result_resolution.py", ROOT, STEM, ["SM_BeachTent"])
        self.assertEqual(len(result), 1)
        self.assertIn("diagnostics unavailable", facts["imported_object_paths_error"])

    def test_empty_current_result_fails_despite_valid_path_diagnostics(self):
        task = FakeTask([], [FakeStaticMesh("SM_BeachTent").path])
        adapter, runs, _ = self.make_adapter(task)
        with self.assertRaisesRegex(RuntimeError, "imported mesh resolution failed"):
            adapter("import_result_resolution.py", ROOT, STEM, ["SM_BeachTent"])
        self.assertEqual(runs[0]["resolution"]["returned_object_count"], 0)
        self.assertEqual(runs[0]["resolution"]["missing"], ["SM_BeachTent"])
        json.dumps(runs)

    def test_current_task_exception_is_retained_in_failed_run(self):
        task = FakeTask([], [FakeStaticMesh("SM_BeachTent").path], RuntimeError("no current result"))
        adapter, runs, _ = self.make_adapter(task)
        with self.assertRaisesRegex(RuntimeError, "no current result"):
            adapter("import_result_resolution.py", ROOT, STEM, ["SM_BeachTent"])
        self.assertIn("no current result", runs[0]["resolution"]["get_objects_error"])
        json.dumps(runs)

    def test_later_failure_retains_prior_import_facts(self):
        task = FakeTask([FakeStaticMesh("SM_BeachTent")])
        adapter, runs, _ = self.make_adapter(task)
        adapter("import_result_resolution.py", ROOT, STEM, ["SM_BeachTent"])
        task.returned = []
        with self.assertRaisesRegex(RuntimeError, "imported mesh resolution failed"):
            adapter("import_result_resolution.py", ROOT, STEM, ["SM_BeachTent"])
        self.assertEqual(len(runs), 2)
        self.assertEqual(runs[0]["resolution"]["missing"], [])
        self.assertEqual(runs[1]["resolution"]["missing"], ["SM_BeachTent"])
        json.dumps(runs)


if __name__ == "__main__":
    unittest.main(verbosity=2)
