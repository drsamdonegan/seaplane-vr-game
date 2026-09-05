"""Host-only controls using the fixed completed native receipt, no Unreal import."""
from copy import deepcopy
from pathlib import Path
import importlib.util
import json
import unittest
from types import SimpleNamespace

spec = importlib.util.spec_from_file_location("water_control", Path(__file__).with_name("water_grazing_experiment.py"))
P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
G = Path("C:/Users/User/Desktop/seaplane-vr-game")


class Controls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import hashlib
        data = (G / "gates/mcp" / P.PROBE / "builder.json").read_bytes()
        assert hashlib.sha256(data).hexdigest() == P.PROBE_SHA
        cls.native = json.loads(data)

    def test_native_preconditions_are_present(self): P.eligible(self.native)

    def test_old_lighting_mode_refuses(self):
        q = deepcopy(self.native); q["graphs"][P.PARENT]["settings"]["translucency_lighting_mode"] = "TLM_VOLUMETRIC_NON_DIRECTIONAL"
        with self.assertRaises(ValueError): P.eligible(q)

    def test_reversed_opacity_input_refuses(self):
        q = deepcopy(self.native); graph = q["graphs"][P.PARENT]
        n = next(n for n in graph["nodes"] if n["node"] == graph["outputs"]["MP_OPACITY"]["node"])
        n["input_nodes_in_native_order"][0:2] = reversed(n["input_nodes_in_native_order"][0:2])
        with self.assertRaises(ValueError): P.eligible(q)

    def test_flat_water_cannot_silently_become_waves(self):
        q = deepcopy(self.native); q["mpc"]["world_values"]["WaveAmplitude"] = .01
        with self.assertRaises(ValueError): P.eligible(q)

    def test_unknown_readback_is_not_eligible(self):
        q = deepcopy(self.native); q["observation_errors"] = ["unknown"]
        with self.assertRaises(ValueError): P.eligible(q)

    def state(self):
        return {"actors": {"sea": {"components": {P.TARGET: {"materials": [P.SOURCE], "override_materials": [P.SOURCE], "collision": "NoCollision"}}},
            "foliage": {"components": {"hism": {"instances": [[1,2,3]], "mesh": "retained", "count": 18367}}}}}

    def test_only_single_slot_is_masked(self):
        before = self.state(); after = deepcopy(before)
        part = after["actors"]["sea"]["components"][P.TARGET]
        part.update(materials=[P.NEW], override_materials=[P.NEW])
        self.assertEqual(P.invariant(before), P.invariant(after))
        part["collision"] = "QueryAndPhysics"
        self.assertNotEqual(P.invariant(before), P.invariant(after))

    def test_foliage_change_is_not_masked(self):
        before = self.state(); after = deepcopy(before)
        after["actors"]["foliage"]["components"]["hism"]["instances"][0][0] += .1
        self.assertNotEqual(P.invariant(before), P.invariant(after))

    def test_extra_material_slot_refuses(self):
        q = self.state(); q["actors"]["sea"]["components"][P.TARGET]["materials"].append(P.NEW)
        with self.assertRaises(ValueError): P.invariant(q)

    def scalar_api(self, applied, returned):
        class Record:
            def __init__(self, **values): self.values = values
            def get_editor_property(self, name): return self.values[name]
        scalar = Record(parameter_info=Record(name="OpacityEdge"), parameter_value=.94)
        mic = Record(scalar_parameter_values=[scalar])
        def setter(obj, name, value):
            if applied: scalar.values["parameter_value"] = value
            return returned
        api = SimpleNamespace(MaterialEditingLibrary=SimpleNamespace(
            set_material_instance_scalar_parameter_value=setter,
            get_material_instance_scalar_parameter_value=lambda obj,name: scalar.values["parameter_value"]))
        return api,mic

    def test_native_false_return_with_applied_value_passes(self):
        P.write_edge(*self.scalar_api(applied=True, returned=False))

    def test_false_return_without_application_refuses(self):
        with self.assertRaises(ValueError): P.write_edge(*self.scalar_api(applied=False, returned=False))

    def test_true_return_without_application_refuses(self):
        with self.assertRaises(ValueError): P.write_edge(*self.scalar_api(applied=False, returned=True))


if __name__ == "__main__": unittest.main()
