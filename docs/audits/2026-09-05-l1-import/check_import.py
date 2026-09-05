"""Focused host contract controls; mocked Unreal readback is not engine acceptance."""
from pathlib import Path
import argparse
import ast
import copy
import importlib.util
import json
import os
import sys
import subprocess
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GAME = ROOT / "scripts/game"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Properties:
    def __init__(self, **values):
        self.values = values

    def get_editor_property(self, name):
        return self.values[name]


def run(asset_root):
    contract = load_module("profile_host", GAME / "aircraft_import_profile.py")
    source = asset_root / contract.RECOVERY_RELATIVE
    profile_path = GAME / "aircraft_profiles/s21_l1_recovered.json"
    profile = contract.validated_profile(source, profile_path)
    checks = []
    def check(name, condition):
        checks.append({"name": name, "result": "PASS" if condition else "FAIL"})
        assert condition, name
    def rejected(name, function):
        try:
            function()
        except (ValueError, RuntimeError):
            check(name, True)
        else:
            check(name, False)
    check("profile_regenerates_exact_bytes", profile_path.read_bytes() == contract.encoded(profile))
    check("exact_render_ucx_marker_inventory", len(profile["meshes"]) == 28 and len(profile["identities"]) == 45
          and sum(m["collision"] is not None for m in profile["meshes"].values()) == 5)
    check("cockpit_sections_2_2_3", [profile["meshes"][n]["sections"] for n in ("CockpitWell", "Seat", "Panel")] == [2, 2, 3])
    check("render_triangles_47840", sum(m["triangles"] for m in profile["meshes"].values()) == 47840)
    # Independent installed Blender parser, following raw OO links rather than suffix rules.
    reference = load_module("reference_fbx", asset_root / "scripts/aircraft/verify_secondary_fbx.py")
    tree, _ = reference._parser().parse(str(source / profile["fbx"]))
    objects = {e.props[0]: e for e in reference._child(tree, "Objects").elems}
    reference_names = {}
    for link in reference._child(tree, "Connections").elems:
        if link.id != b"C" or link.props[0] != b"OO": continue
        _, src, dst = link.props
        if src in objects and dst in objects and objects[src].id == b"Geometry" and objects[dst].id == b"Model":
            reference_names[reference._name(objects[dst])] = reference._name(objects[src])
    check("geometry_names_match_independent_binary_parser", profile["asset_names"] ==
          {name: reference_names[name] for name in sorted(contract.RENDER)})
    check("prop_local_and_world_pivot_distinct", profile["identities"]["PropDisc"]["local_origin_cm"] == [-10., 0., 0.]
          and profile["identities"]["PropDisc"]["world_origin_cm"][0] == -105.)
    with tempfile.TemporaryDirectory(prefix="seaplane-l1-import-") as tmp:
        altered = copy.deepcopy(profile)
        altered["meshes"]["Panel"]["sections"] = 1
        candidate = Path(tmp) / "forged.json"
        candidate.write_bytes(contract.encoded(altered))
        rejected("altered_generated_profile_rejected", lambda: contract.validated_profile(source, candidate))
        command = [sys.executable, str(GAME / "aircraft_import_profile.py"), "--asset-root", str(asset_root),
                   "--output", str(profile_path), "--check", "--stage-root", tmp]
        result = subprocess.run(command, capture_output=True, text=True)
        staged = Path(tmp) / "artifacts/aircraft" / contract.PROFILE_ID
        check("stage_copies_only_exact_pinned_files", result.returncode == 0 and set(p.name for p in staged.iterdir()) == set(contract.PINS)
              and all(contract.sha(staged / name) == expected for name, expected in contract.PINS.items()))
        (staged / profile["sidecar"]).write_text("corrupted staged copy", encoding="utf-8")
        result = subprocess.run(command, capture_output=True, text=True)
        check("staging_refuses_existing_conflicting_bytes", result.returncode != 0 and "different bytes" in result.stderr)
    original_sha = contract.sha
    with patch.object(contract, "sha", lambda path: "0" * 64 if Path(path).suffix == ".fbx" else original_sha(path)):
        rejected("changed_fbx_pin_rejected", lambda: contract.build_from_folder(source))
    signatures, sidecar = contract.load(source / "source-signatures.json"), contract.load(source / profile["sidecar"])
    changed = copy.deepcopy(signatures)
    changed["Hull"]["vertices_cm"][0][0] = -411.
    hypothetical = contract.derive(changed, sidecar)
    check("ucx_derived_independently_of_render_bounds", hypothetical["meshes"]["Hull"]["collision"] == profile["meshes"]["Hull"]["collision"]
          and hypothetical["meshes"]["Hull"]["local_bounds_cm"] != profile["meshes"]["Hull"]["local_bounds_cm"])
    wrong = copy.deepcopy(signatures)
    wrong["PropDisc"]["parent"] = "S21_Root"
    rejected("prop_parent_change_rejected", lambda: contract.derive(wrong, sidecar))
    wrong = copy.deepcopy(signatures)
    wrong["Hull"]["vertices_cm"][0][0] = float("nan")
    rejected("nonfinite_source_geometry_rejected", lambda: contract.derive(wrong, sidecar))
    # Verify the P0 invocation contract for both historical CLI and current MCP runpy.
    guard = ast.Module(body=[ast.parse((GAME / "import_s21.py").read_text()).body[-1]], type_ignores=[])
    for name, expected in (("__main__", 1), ("__seaplane_mcp_builder__", 1), ("reusable_import", 0)):
        called = []
        exec(compile(guard, "P0-main-guard", "exec"), {"__name__": name, "main": lambda: called.append(True)})
        check("p0_entry_" + name, len(called) == expected)

    fake_editor = SimpleNamespace(get_lod_material_slot=lambda mesh, lod, section: mesh.sections[section])
    fake_unreal = SimpleNamespace(StaticMeshEditorSubsystem=object, get_editor_subsystem=lambda cls: fake_editor)
    with patch.dict(sys.modules, unreal=fake_unreal):
        importer = load_module("l1_host_readback", GAME / "import_s21_l1.py")
    common = importer.common
    common.mesh_bounds = lambda m: m.bounds
    common.collision_facts = lambda m: m.collision
    common.material_slots = lambda m: m.materials
    common.import_sources = lambda m: m.sources
    common.object_path = lambda m: m.path
    common.mesh_has_current_metadata = lambda m, metadata: m.metadata_current

    class Mesh(Properties):
        def get_num_sections(self, lod): return len(self.sections)
        def get_num_lods(self): return 1
        def get_num_triangles(self, lod): return self.triangles

    def fixture():
        meshes, assets = {}, []
        for name, target in profile["meshes"].items():
            vertices = target["collision"]["vertices_cm"] if target["collision"] else []
            block = "VertexData=(" + ",".join("(X=%r,Y=%r,Z=%r)" % tuple(v) for v in vertices) + "),IndexData=()"
            element = SimpleNamespace(text=block)
            element.export_text = lambda elem=element: elem.text
            mesh = Mesh(nanite_settings=Properties(enabled=False), body_setup=Properties(
                agg_geom=Properties(convex_elems=[element] if vertices else [])))
            mesh.element = element
            mesh.bounds = {"min_cm": target["local_bounds_cm"]["min"][:], "max_cm": target["local_bounds_cm"]["max"][:]}
            c = target["collision"]
            mesh.collision = {"simple_count": int(bool(c)), "convex_count": int(bool(c)), "complexity": "CTF_UseDefault",
                              "convex_bounds": [{"min_cm": c["bounds_cm"]["min"][:], "max_cm": c["bounds_cm"]["max"][:]}] if c else []}
            asset_name = profile["asset_names"][name]
            mesh.path = common.DEST + "/" + asset_name + "." + asset_name
            mesh.sources = [os.path.normcase(os.path.abspath(common.FBX))]
            mesh.materials = [{"slot_name": role, "material": common.DEST + "/" + role + "." + role} for role in target["source_material_slots"]]
            mesh.sections = [target["source_material_slots"].index(role) for role in target["material_triangles"]]
            mesh.triangles, mesh.metadata_current = target["triangles"], True
            meshes[name] = mesh
            assets.append({"name": name, "class": "StaticMesh"})
        assets += [{"name": name, "class": "Material"} for name in profile["materials"]]
        return meshes, assets
    meshes, assets = fixture()
    verified = importer.verify(meshes, assets, profile, {})
    check("mocked_valid_import_readback", verified["render_triangles"] == 47840)
    raw = {profile["asset_names"][name]: mesh for name, mesh in meshes.items()}
    check("canonical_identity_resolves_exact_geometry_name", importer.canonical_meshes(raw, profile) == meshes)
    rejected("canonical_name_substitution_refused", lambda: importer.canonical_meshes(meshes, profile))
    old = contract.load(importer.RECOVERY)
    old_assets = [{"name": row["relative"]} for row in old["post_files"]]
    check("exact_first_failure_recovery", importer.recovery_proof(old["post_files"], old_assets, old["source_hashes"])["exact_saved_packages"] == 32)
    changed = copy.deepcopy(old["post_files"])
    changed[0]["sha256"] = "0" * 64
    rejected("modified_partial_package_refused", lambda: importer.recovery_proof(changed, old_assets, old["source_hashes"]))
    rejected("incomplete_partial_import_refused", lambda: importer.recovery_proof(old["post_files"][:-1], old_assets, old["source_hashes"]))
    mutations = {
        "legacy_single_section_rejected": lambda m, a: setattr(m["Panel"], "sections", [0]),
        "wrong_section_material_rejected": lambda m, a: m["Panel"].sections.__setitem__(0, 3),
        "dropped_triangles_rejected": lambda m, a: setattr(m["Hull"], "triangles", m["Hull"].triangles - 1),
        "shifted_local_bounds_rejected": lambda m, a: m["Hull"].bounds["min_cm"].__setitem__(0, -500.),
        "shifted_ucx_bounds_rejected": lambda m, a: m["Hull"].collision["convex_bounds"][0]["min_cm"].__setitem__(0, -500.),
        "missing_ucx_vertex_rejected": lambda m, a: setattr(m["Hull"].element, "text", "VertexData=(),IndexData=()"),
        "complex_as_simple_rejected": lambda m, a: m["Hull"].collision.__setitem__("complexity", "CTF_USE_COMPLEX_AS_SIMPLE"),
        "stale_metadata_rejected": lambda m, a: setattr(m["Hull"], "metadata_current", False),
        "wrong_import_path_rejected": lambda m, a: setattr(m["Hull"], "sources", ["S21_L0.fbx"]),
        "wrong_geometry_asset_name_rejected": lambda m, a: setattr(m["Hull"], "path", common.DEST + "/Hull.Hull"),
        "helper_asset_rejected": lambda m, a: a.append({"name": "UCX_Hull", "class": "StaticMesh"}),
    }
    for name, mutation in mutations.items():
        meshes, assets = fixture()
        mutation(meshes, assets)
        rejected(name, lambda: importer.verify(meshes, assets, profile, {}))
    paths = [Path(__file__), GAME / "aircraft_import_profile.py", GAME / "aircraft_fbx_names.py", GAME / "import_s21.py", GAME / "import_s21_l1.py", profile_path, HERE / "builders.patch", importer.RECOVERY]
    return {"result": "PASS", "acceptance_eligible": False, "checks": checks,
            "passed": len(checks), "failed": 0, "source_pins": contract.PINS,
            "bindings": {str(p.relative_to(ROOT)): contract.sha(p) for p in paths},
            "engine_called": False, "limits": ["Mock readback proves refusal logic only; no import/save/reopen occurred.",
               "Actual UE Interchange handedness, triangulation, sections, UCX cooking and byte-stable reopen remain unverified."]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asset-root", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.asset_root.resolve())
    (HERE / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("result", "passed", "failed", "engine_called", "acceptance_eligible")}))
