"""Host receipt-consumer controls; no Unreal import, shader or asset acceptance."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import tempfile


def run(root):
    here = Path(__file__).resolve().parent
    path = here.parents[1] / "unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    functions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ("_require", "_dock_wood_result")]
    assert len(functions) == 2
    spec = importlib.util.spec_from_file_location("dock_registration_contract", here / "dock_wood_profile.py")
    contract = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(contract)
    profile = contract.validate(root)
    inputs = profile["source_pins"]
    sources = dict(inputs)
    dll = "unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll"
    sources[dll] = contract.sha(root / dll)
    # Source bytes have just been validated once. Cache only these fixed dependencies;
    # the saved-package controls below always hash their actual temporary files.
    cache = {str(root / name): digest for name, digest in sources.items()}
    checked = 0
    with tempfile.TemporaryDirectory(prefix="dock-registration-") as tmp:
        project = Path(tmp)
        directory = project / "Content/SeaplaneVR/Materials/DockWood_V1"
        directory.mkdir(parents=True)
        context = {"hashlib": hashlib, "json": json, "os": os, "Path": Path, "ROOT": root, "PROJECT": project,
                   "_hash": lambda p: cache[str(p)] if str(p) in cache else contract.sha(p)}
        exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec"), context)
        validate = context["_dock_wood_result"]
        names = ["T_DockWood_BaseColor", "T_DockWood_Normal", "T_DockWood_ARM", "M_DockWood_V1", "MI_DockWood_Gangway"]
        row = dict(schema=contract.SCHEMA, mode="PREFLIGHT", editor_pid=os.getpid(), ok=True, result="PREFLIGHT_ONLY",
                   authored_profile=profile, authored_sha256=contract.identity(profile), source_hashes=sources,
                   protected_before={"example.umap": "historical-fixture-hash"}, protected_after={"example.umap": "historical-fixture-hash"},
                   acceptance_eligible=False, scene_assignment_performed=False, source_inputs_unchanged=True,
                   dirty_after=[], pre_files={}, final_files={}, final_registry=[], mutation_started=False)

        def accept(candidate, mode):
            nonlocal checked
            validate(candidate, mode, inputs)
            checked += 1

        def reject(candidate, mode):
            nonlocal checked
            try:
                validate(candidate, mode, inputs)
            except RuntimeError:
                checked += 1
            else:
                raise AssertionError("Tampered receipt accepted")

        accept(row, "PREFLIGHT")
        for key, value in (("mode", "AUDIT"), ("editor_pid", os.getpid()+1), ("result", "PASS"),
                           ("acceptance_eligible", True), ("scene_assignment_performed", True),
                           ("source_inputs_unchanged", False), ("dirty_after", ["unsaved"]),
                           ("protected_after", {}), ("mutation_started", True), ("authored_sha256", "0"*64)):
            bad = copy.deepcopy(row); bad[key] = value; reject(bad, "PREFLIGHT")
        for name in names:
            (directory / (name + ".uasset")).write_bytes(("host fixture " + name).encode())
        files = {p.name: contract.sha(p) for p in directory.iterdir()}
        row.update(mode="APPLY", result="ASSETS_SAVED_GRAPH_VERIFIED", mutation_started=True,
                   final_files=files, final_registry=sorted(contract.DEST + "/" + n for n in names),
                   textures={role:{"size":[4096,4096]} for role in ("BaseColor", "Normal", "ARM")},
                   material={"tangent_space_normal":False,"absolute_world_projection":False},
                   gangway_instance={"parent":contract.DEST+"/M_DockWood_V1.M_DockWood_V1","DeckGrainAlongX":0.0})
        accept(row, "APPLY")
        for key, value in (("final_files", {}), ("final_registry", row["final_registry"][:-1]),
                           ("final_registry", row["final_registry"] + row["final_registry"][:1]),
                           ("textures", {}), ("mutation_started", False), ("material", {}), ("gangway_instance", {})):
            bad = copy.deepcopy(row); bad[key] = value; reject(bad, "APPLY")
        bad = copy.deepcopy(row); bad["source_hashes"].pop(dll); reject(bad, "APPLY")
        bad = copy.deepcopy(row); bad["source_hashes"][next(iter(inputs))] = "0"*64; reject(bad, "APPLY")
        row.update(mode="AUDIT", result="AUDIT_NOOP_GRAPH_VERIFIED", mutation_started=False, pre_files=files)
        accept(row, "AUDIT")
        bad = copy.deepcopy(row); bad["pre_files"] = {}; reject(bad, "AUDIT")
        changed = directory / (names[0]+".uasset")
        original = changed.read_bytes(); changed.write_bytes(b"changed after receipt")
        reject(row, "AUDIT"); changed.write_bytes(original)
        (directory / "unexpected.uasset").write_bytes(b"unexpected")
        reject(row, "AUDIT")
    print(json.dumps({"checks":checked,"result":"PASS","scope":"host receipt consumer only; no engine/shader acceptance"}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    run(parser.parse_args().root.resolve())
