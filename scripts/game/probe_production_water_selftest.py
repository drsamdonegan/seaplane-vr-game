"""Small host-only controls for diagnostic unknowns; does not import Unreal."""
from pathlib import Path
from types import SimpleNamespace
import ast
import importlib.util
import unittest

FILE = Path(__file__).with_name("probe_production_water.py")
spec = importlib.util.spec_from_file_location("water_probe", FILE)
P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)


class ProbeControls(unittest.TestCase):
    def fake(self, missing=None, mismatch=False, nonfinite=False):
        self.typed = []
        def raw(name): return "" if name == missing else "nan" if nonfinite else "100" if name == "r.ScreenPercentage" else "4"
        def typed(name):
            self.typed.append(name)
            return 0 if mismatch else 100 if name == "r.ScreenPercentage" else 4
        return SimpleNamespace(SystemLibrary=SimpleNamespace(get_console_variable_string_value=raw,
            get_console_variable_int_value=typed, get_console_variable_float_value=typed))

    def test_exact_five_valid_reads(self):
        errors = []; values = P.cvars(self.fake(), errors)
        self.assertEqual(len(values), 5); self.assertFalse(errors)
        self.assertTrue(all(v["verified_numeric_read"] for v in values.values()))

    def test_missing_cvar_is_unknown_not_zero(self):
        errors = []; values = P.cvars(self.fake(missing="r.ForwardShading"), errors)
        self.assertIsNone(values["r.ForwardShading"]["value"])
        self.assertNotIn("r.ForwardShading", self.typed); self.assertEqual(len(errors), 1)

    def test_changed_typed_read_is_unknown(self):
        errors = []; values = P.cvars(self.fake(mismatch=True), errors)
        self.assertTrue(all(v["value"] is None for v in values.values())); self.assertEqual(len(errors), 5)

    def test_nonfinite_cvar_is_unknown(self):
        errors = []; values = P.cvars(self.fake(nonfinite=True), errors)
        self.assertTrue(all(v["value"] is None for v in values.values())); self.assertFalse(self.typed)

    def test_unavailable_property_is_retained(self):
        errors = []
        value = P.attempt(errors, "native.hidden", lambda: (_ for _ in ()).throw(AttributeError("hidden")))
        self.assertIsNone(value); self.assertEqual(errors, [{"field": "native.hidden", "error": "hidden"}])

    def test_nonfinite_property_cannot_claim_readback(self):
        errors = []; self.assertIsNone(P.attempt(errors, "value", lambda: float("nan"))); self.assertTrue(errors)

    def test_no_native_mutation_calls_or_hidden_material_enums(self):
        tree = ast.parse(FILE.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                name = node.func.attr
                self.assertFalse(name.startswith(("set_", "save_", "create_material", "delete_", "spawn_", "recompile_", "execute_console", "load_level")), name)
        self.assertNotIn("MP_PIXEL_DEPTH_OFFSET", P.OUTPUTS)
        self.assertEqual(P.MAP, "/Game/SeaplaneVR/Maps/L_IslandJourney_V1")


if __name__ == "__main__": unittest.main()
