"""Focused host controls, including independent saved-scene comparisons; no engine."""
import copy
import csv
import hashlib
import json
from pathlib import Path
import tempfile
import numpy as np
import make_contract as m

checks = []


def check(name, value):
    if not value:
        raise AssertionError(name)
    checks.append(name)


def reject(name, fn):
    try:
        fn()
    except (ValueError, KeyError):
        checks.append(name)
    else:
        raise AssertionError("negative control accepted: " + name)


game = m.A.parent / "seaplane-vr-game"
result = m.build(game)
existing = json.loads((m.HERE / "native-contract.json").read_text())
check("deterministic regenerated contract", result == existing)
check("exact fixed actor additions", len({r["actor_tag_proposed"] for r in result["prototypes"]}) == 21
      and result["production_checkpoint"]["editable_after_proposed"] - result["production_checkpoint"]["editable_before"] == 21)
check("all saved placement rows checked", sum(r["instance_count"] for r in result["prototypes"]) == 18367)
check("63 exact lower LOD files checked", sum(len(r["lods"]) - 1 for r in result["prototypes"]) == 63)
check("uniform LOD costs independently summed", result["triangle_instances_if_uniform_lod"] == [98803764, 40647119, 26213522, 5645172])
check("no runtime acceptance", result["acceptance_eligible"] is False and "PENDING" in result["status"])
check("21 original and 3 referenced native package hashes checked", len(result["current_readonly_package_checks"]) == 24)

saved = json.loads((m.P / "persisted-instances.json").read_text())["instances"]
saved_by_id = {r["id"]: r for r in saved}
with (m.P / "batches/SM_Veg_broadleaf_a_00.csv").open(newline="") as stream:
    row = next(csv.DictReader(stream))
actual = saved_by_id[row["instance_id"]]
for label, key, value in [("nonfinite pose", "x_m", "nan"), ("wrong unit", "x_m", str(float(row["x_m"]) * 100)),
                          ("wrong reflection", "y_m", str(-float(row["y_m"]))), ("enlarged trees", "sx", "2"),
                          ("zero quaternion", "qz", "0"), ("unknown instance", "instance_id", "missing")]:
    bad = {**row, key: value}
    reject(label, lambda bad=bad: m.pose(bad, actual, actual["prototype_id"]))
bad_saved = copy.deepcopy(actual)
bad_saved["quaternion_unreal_xyzw"][2] *= -1
reject("double quaternion reflection", lambda: m.pose(row, bad_saved, actual["prototype_id"]))
reject("wrong prototype route", lambda: m.pose(row, actual, "SM_Veg_small_tree_00"))
reject("input escapes source root", lambda: m.bind(m.P, "../../../../outside.json", "0" * 64))
reject("bad pinned bytes", lambda: m.bind(m.P, "runtime-profile.json", "0" * 64))

lod = result["prototypes"][0]["lods"][1]
path = m.A / lod["serialized_arrays"]["file"]
with np.load(path, allow_pickle=False) as source:
    arrays = {k: source[k].copy() for k in source.files}
with tempfile.TemporaryDirectory(prefix="fixture-", dir=m.HERE) as folder:
    fixture = Path(folder) / "negative.npz"
    bad = {**arrays, "material_indices": np.full_like(arrays["material_indices"], 99)}
    np.savez(fixture, **bad)
    reject("unknown polygon material index", lambda: m.array_facts(fixture, lod["material_slots"], lod["triangles"], True))
    bad = {**arrays, "corner_normals": np.zeros_like(arrays["corner_normals"])}
    np.savez(fixture, **bad)
    reject("zero serialized normals", lambda: m.array_facts(fixture, lod["material_slots"], lod["triangles"], True))
    np.savez(fixture, **arrays, uv=np.zeros((1, 2)))
    reject("unexpected channel", lambda: m.array_facts(fixture, lod["material_slots"], lod["triangles"], True))
reject("unknown source slot", lambda: m.array_facts(path, ["UNKNOWN"] * len(lod["material_slots"]), lod["triangles"], True))
reject("wrong triangle count", lambda: m.array_facts(path, lod["material_slots"], lod["triangles"] - 1, True))
report = {"status": "HOST_SOURCE_CONTROLS_PASS", "acceptance_eligible": False, "checks": checks, "count": len(checks),
          "contract_sha256": m.sha(m.HERE / "native-contract.json"), "selftest_sha256": m.sha(Path(__file__)),
          "limits": "No Unreal import, native geometry, bounds, HISM, save/reopen, visuals or performance tested."}
(m.HERE / "host-verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({"status": report["status"], "count": len(checks), "contract_sha256": report["contract_sha256"]}))
