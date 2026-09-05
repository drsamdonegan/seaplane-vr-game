"""Host fixtures only; synthetic native streams never count as an Unreal pass."""
from pathlib import Path
import argparse
import ast
import copy
import json
import struct
import sys
import tempfile
import types
import numpy as np

parser = argparse.ArgumentParser()
parser.add_argument("--support-root", type=Path)
args = parser.parse_args()
ROOT = Path(__file__).resolve().parents[2]
SUPPORT = args.support_root.resolve() if args.support_root else ROOT
sys.path.append(str(SUPPORT / "scripts/game"))
import foliage_pilot_profile as c
import verify_foliage_pilot as v

CHECKS = []


def check(name, result):
    if not result:
        raise AssertionError(name)
    CHECKS.append(name)


def reject(name, fn):
    try:
        fn()
    except (ValueError, KeyError):
        CHECKS.append(name)
    else:
        raise AssertionError("negative accepted: " + name)


contract = c.profile(SUPPORT)
check("exact single pilot geometry pins", [r["triangles"] for r in contract["row"]["lods"]] == [5814, 2396, 1572, 330])
check("seven pilot payload bindings plus plan", len(contract["input_hashes"]) == 8)
check("protected original/BP/material pins", len(contract["protected_hashes"]) == 24)
check("safe explicit run", c.safe_run("foliage-pilot-1") == "foliage-pilot-1")
for name in ("", "../pilot", "x/evil", "a" * 41, "x y"):
    reject("unsafe run ID " + repr(name), lambda name=name: c.safe_run(name))
reject("outside bound source root", lambda: c.inside(SUPPORT, "../outside"))
reject("failed native receipt", lambda: v.verify(SUPPORT, {"ok": False}))

native_plan = json.loads((SUPPORT / c.PLAN).read_text())
helper_pin = next(r["sha256"] for r in native_plan["reviewed_helper_sources"] if r["file"] == "scripts/game/verify_navigation_import.py")
check("reused actual navigation correspondence helper", c.sha(Path(v.nav.__file__)) == helper_pin)
check("dedicated native profile pin", c.sha(ROOT / c.NATIVE) == c.NATIVE_SHA)
native_profile = json.loads((ROOT / c.NATIVE).read_text())
for target, binding in native_profile["files"].items():
    check("dedicated source pin " + Path(target).name,
          c.sha((ROOT / c.NATIVE).parent / binding["candidate_file"]) == binding["sha256"])
nav_file = "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Audit/SeaplaneNavigationAuditLibrary.cpp"
nav_pin = next(r["sha256"] for r in native_plan["reviewed_helper_sources"] if r["file"] == nav_file)
check("existing navigation collector source unchanged", c.sha(SUPPORT / nav_file) == nav_pin)
check("fixed compiled module junction accepted", c.bound_source(SUPPORT, c.MODULE).resolve() == (SUPPORT / c.MODULE).resolve())

scratch = ROOT / "docs/audits/2026-09-05-foliage-native-pilot"
with tempfile.TemporaryDirectory(prefix="host-fixture-", dir=scratch) as folder:
    folder = Path(folder)
    for lod in contract["row"]["lods"][1:]:
        with np.load(SUPPORT / lod["serialized_arrays"]["file"], allow_pickle=False) as source:
            data = {k: source[k].copy() for k in source.files}
        triangles = lod["triangles"]
        actual = np.ones((triangles, 3, 10), dtype=np.float32)
        actual[:, :, :3] = (data["vertices_cm"] * [1, -1, 1])[data["faces"]]
        actual[:, :, 3:6] = (data["corner_normals"] * [1, -1, 1]).reshape(-1, 3, 3)
        adapted = {"verts": data["vertices_cm"] / 100, "faces": data["faces"], "loop_vertices": data["faces"].reshape(-1)}
        slots = [{"imported_slot_name": s} for s in lod["material_slots"]]
        ids = data["material_indices"].astype("<u4")
        raw = b"FLGMAT01" + struct.pack("<3I", triangles, triangles, len(slots)) + ids.tobytes() * 2
        material_file = folder / "materials.bin"
        material_file.write_bytes(raw)
        a, b, names = v.read_membership(material_file, triangles, triangles, slots)
        check(f"LOD{lod['lod']} material stream roundtrip", np.array_equal(a, ids) and np.array_equal(b, ids))
        for stage in ("source", "render"):
            facts = v.nav.compare(adapted, actual, 0, stage, 0, data["corner_normals"])
            check(f"LOD{lod['lod']} synthetic {stage} corner correspondence", facts["triangles"] == triangles)
        check(f"LOD{lod['lod']} oriented triangle material correspondence",
              v.compare_membership(data, actual, a, names, lod["material_slots"])["material_membership_equal"])
        swapped = a.copy()
        first = 0
        second = int(np.flatnonzero(a != a[first])[0])
        swapped[first], swapped[second] = swapped[second], swapped[first]
        reject(f"LOD{lod['lod']} swapped bark/leaf triangles with unchanged aggregate counts",
               lambda: v.compare_membership(data, actual, swapped, names, lod["material_slots"]))
        bad = actual.copy(); bad[:, :, 0] *= 100
        reject(f"LOD{lod['lod']} double centimetre scaling", lambda: v.nav.compare(adapted, bad, 0, "source", 0, data["corner_normals"]))
        bad = actual.copy(); bad[:, :, 1] *= -1
        reject(f"LOD{lod['lod']} missing Y reflection", lambda: v.nav.compare(adapted, bad, 0, "source", 0, data["corner_normals"]))
        bad = actual[:, ::-1].copy()
        reject(f"LOD{lod['lod']} reversed winding", lambda: v.nav.compare(adapted, bad, 0, "source", 0, data["corner_normals"]))
        bad = actual.copy(); bad[:, :, 3:6] = 0
        reject(f"LOD{lod['lod']} zero normals", lambda: v.nav.compare(adapted, bad, 0, "source", 0, data["corner_normals"]))
        bad = actual.copy(); bad[:, :, -4:] = .4
        reject(f"LOD{lod['lod']} unexpected color layer", lambda: v.nav.compare(adapted, bad, 0, "render", 0, data["corner_normals"]))
    for label, payload in [("wrong material magic", b"BADMAGIC" + raw[8:]),
                           ("trailing material bytes", raw + b"x"), ("truncated material bytes", raw[:-4]),
                           ("out of range material index", raw[:20] + struct.pack("<I", 999) + raw[24:])]:
        material_file.write_bytes(payload)
        reject(label, lambda: v.read_membership(material_file, triangles, triangles, slots))
    material_file.write_bytes(raw)
    reject("duplicate imported material names", lambda: v.read_membership(material_file, triangles, triangles, [slots[0]] * len(slots)))
    native_run = "a" * 40 + "-original-after"
    fake_file = folder / "unreal/SeaplaneVR/Saved/FoliagePilot" / native_run / ("original_" + c.NAME + "_LOD0.bin")
    fake_file.parent.mkdir(parents=True)
    fake_file.write_bytes(b"host identity fixture")
    native_row = {"ok": True, "schema": "foliage-pilot-native-v1", "acceptance_eligible": False,
                  "run_id": native_run, "role": "original", "mesh": c.SOURCE, "lod": 0,
                  "file": str(fake_file), "sha256": c.sha(fake_file)}
    check("40-character user run with native suffix accepted", c.native_file(folder, native_row, native_run) == fake_file.resolve())
    reject("native wrong prototype", lambda: c.native_file(folder, {**native_row, "mesh": c.SOURCE.replace("_00", "_01")}, native_run))
    reject("native wrong original LOD", lambda: c.native_file(folder, {**native_row, "lod": 1}, native_run))
    reject("native stale content hash", lambda: c.native_file(folder, {**native_row, "sha256": "0" * 64}, native_run))
    reject("native wrong run identity", lambda: c.native_file(folder, native_row, "another-run"))

base = {"sha256": "a", "material_sha256": "b", "material_slots": [{"slot_name": "Bark", "imported_slot_name": "Bark"}],
        "render_sections": [{"index": 0, "first_triangle": 0, "triangles": 1, "material_index": 0, "collision_enabled": False}]}
v.preserved_lod0(base, copy.deepcopy(base)); CHECKS.append("LOD0 identical streams accepted")
for name, mutation in [("LOD0 geometry changed", {"sha256": "x"}), ("LOD0 membership changed", {"material_sha256": "x"}),
                       ("LOD0 slot renamed", {"material_slots": [{"slot_name": "X", "imported_slot_name": "X"}]}),
                       ("LOD0 section collision changed", {"render_sections": [{"collision_enabled": True}]})]:
    reject(name, lambda mutation=mutation: v.preserved_lod0(base, {**base, **mutation}))

# Import-only stub validates the recipe's pure guard; no unreal API is supplied.
sys.modules["unreal"] = types.ModuleType("unreal")
import import_foliage_pilot as recipe
recipe.equal_lod0(base, copy.deepcopy(base)); CHECKS.append("recipe LOD0 guard agrees with host guard")
reject("recipe rejects changed LOD0 sections", lambda: recipe.equal_lod0(base, {**base, "render_sections": []}))
for file in ("foliage_pilot_profile.py", "import_foliage_pilot.py", "verify_foliage_pilot.py", "foliage_pilot_selftest.py"):
    ast.parse(Path(__file__).with_name(file).read_text()); CHECKS.append("static parse " + file)

report = {"schema": 1, "status": "HOST_PILOT_FIXTURES_PASS", "acceptance_eligible": False,
          "checks": CHECKS, "count": len(CHECKS), "source_plan_sha256": c.PLAN_SHA,
          "reused_correspondence_sha256": helper_pin,
          "script_hashes": {f: c.sha(Path(__file__).with_name(f)) for f in
              ("foliage_pilot_profile.py", "import_foliage_pilot.py", "verify_foliage_pilot.py", "foliage_pilot_selftest.py")},
          "limits": "Synthetic host fixtures from actual serialized source arrays. No Unreal API/build/import/save/reopen/scene/visual/performance pass."}
(scratch / "python-host-controls.json").write_bytes((json.dumps(report, indent=2) + "\n").encode())
print(json.dumps({"status": report["status"], "checks": len(CHECKS)}))
