"""Fixed first-prototype import contract; no Unreal dependency or arbitrary paths."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[2]
NAME = "SM_Veg_broadleaf_a_00"
SOURCE = "/Game/Generated/Island/Foliage/" + NAME + "." + NAME
DESTINATION = "/Game/SeaplaneVR/Island/FoliageRuntime_V1"
TARGET = DESTINATION + "/" + NAME + "." + NAME
PLAN = "docs/audits/2026-09-05-navigation-foliage-native-plan/native-contract.json"
PLAN_SHA = "8f6f37e54a2f49141164ec57b94a68dd667d16fb6ebd6ada723b19752ecb6150"
NATIVE = "docs/audits/2026-09-05-foliage-native-pilot/dedicated/native-patch-profile.json"
NATIVE_SHA = "c5b39d80f7894b93c1f056d71267220cb87347ee66d1b91485246ce78c7eabdb"
MODULE = "unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVRTests.dll"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def safe_run(run_id):
    require(isinstance(run_id, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,40}", run_id), "explicit safe run ID required (1..40 characters)")
    return run_id


def inside(root, relative):
    require(isinstance(relative, str) and relative and not Path(relative).is_absolute() and ".." not in Path(relative).parts,
            "relative source identity required")
    path = (root / relative).resolve()
    require(path.is_relative_to(root.resolve()) and path.is_file(), "missing/outside source file: " + relative)
    return path


def profile(root=ROOT):
    require(sha(root / PLAN) == PLAN_SHA, "frozen foliage plan changed")
    plan = json.loads((root / PLAN).read_text())
    require(plan["acceptance_eligible"] is False and len(plan["prototypes"]) == 21, "unexpected plan scope")
    row = plan["prototypes"][0]
    require(row["prototype"] == NAME and row["source_mesh"] == SOURCE and row["derivative_mesh_proposed"] == TARGET
            and [r["lod"] for r in row["lods"]] == [0, 1, 2, 3], "single prototype identity mismatch")
    require([r["triangles"] for r in row["lods"]] == [5814, 2396, 1572, 330], "pilot geometry counts changed")
    inputs = {PLAN: PLAN_SHA}
    for level in row["lods"]:
        for key in ("source_arrays", "fbx", "serialized_arrays"):
            if key in level:
                binding = level[key]
                require(sha(inside(root, binding["file"])) == binding["sha256"], "frozen pilot payload changed")
                inputs[binding["file"]] = binding["sha256"]
    originals = plan["current_readonly_package_checks"]
    protected = {v["file"]: v["sha256"] for v in originals.values()}
    for file, expected in protected.items():
        require(sha(inside(root, file)) == expected, "protected package changed: " + file)
    return {"schema": "foliage-single-pilot-v1", "name": NAME, "source": SOURCE, "target": TARGET,
            "row": row, "input_hashes": inputs, "protected_hashes": protected,
            "screen_sizes": plan["runtime_policy_proposed"]["screen_sizes"], "acceptance_eligible": False}


def require_inputs_unchanged(root, contract):
    for file, digest in {**contract["input_hashes"], **contract["protected_hashes"]}.items():
        require(sha(inside(root, file)) == digest, "bound input changed: " + file)


def native_source_bindings(root=ROOT):
    """Require the dedicated candidate implementation, allowing checkout newline style."""
    require(sha(root / NATIVE) == NATIVE_SHA, "dedicated native patch profile changed")
    candidate = json.loads((root / NATIVE).read_text())
    require(candidate["existing_navigation_files"] == "UNCHANGED" and len(candidate["files"]) == 2, "wrong native candidate")
    result = {}
    for relative, binding in candidate["files"].items():
        raw = inside(root, relative).read_bytes()
        require(hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest() == binding["sha256"], "native source differs from dedicated candidate")
        result[relative] = hashlib.sha256(raw).hexdigest()
    return result


def bound_source(root, relative):
    # This one fixed compiled module uses the project's established Binaries
    # storage junction. Payload paths keep the stricter in-root resolver.
    if relative == MODULE:
        path = root / MODULE
        require(path.is_file(), "compiled native module missing")
        return path
    return inside(root, relative)


def native_file(root, row, run_id, kind="file"):
    require(isinstance(run_id, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,80}", run_id), "safe native run ID required")
    require(kind in ("file", "material_file"), "unknown native stream kind")
    require(row.get("ok") is True and row.get("schema") == "foliage-pilot-native-v1"
            and row.get("acceptance_eligible") is False and row.get("run_id") == run_id, "unbound native readback")
    role = row.get("role")
    require((role, row.get("mesh")) in (("original", SOURCE), ("derivative", TARGET)), "wrong native object scope")
    lod = row.get("lod")
    require(type(lod) is int and 0 <= lod <= (0 if role == "original" else 3), "wrong native LOD scope")
    suffix = ".bin" if kind == "file" else ".materials.bin"
    expected = (root / "unreal/SeaplaneVR/Saved/FoliagePilot" / run_id / f"{role}_{NAME}_LOD{lod}{suffix}").resolve()
    actual = Path(row[kind]).resolve()
    require(actual == expected and actual.is_file(), "native evidence escaped fixed per-run path")
    hash_key = "sha256" if kind == "file" else "material_sha256"
    require(sha(actual) == row[hash_key], "native evidence bytes changed")
    return actual
