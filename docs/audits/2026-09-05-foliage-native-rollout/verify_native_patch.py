"""Host patch integrity controls only. Does not compile or call Unreal."""
from pathlib import Path
import hashlib
import json
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
profile = json.loads((HERE / "native/native-profile.json").read_text())
assert len(profile["exact_mesh_paths"]) == len(set(profile["exact_mesh_paths"])) == 42
assert len(profile["names"]) == 21 and len(profile["files"]) == 2
assert all("SeaplaneFoliagePilotAuditLibrary" in p and "SeaplaneNavigationAuditLibrary" not in p for p in profile["files"])
patch = HERE / "native/foliage-rollout.patch"
assert hashlib.sha256(patch.read_bytes()).hexdigest() == profile["patch_sha256"]
with tempfile.TemporaryDirectory(prefix="patch-fixture-", dir=HERE) as directory:
    fixture = Path(directory)
    subprocess.run(["git", "init", "--quiet", str(fixture)], check=True)
    for path, row in profile["files"].items():
        old = (HERE.parent / "2026-09-05-foliage-native-pilot/dedicated" / Path(path).name).read_text().encode()
        assert hashlib.sha256(old).hexdigest() == row["base_lf_sha256"]
        target = fixture / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(old)
    subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "--check", str(patch)], cwd=fixture, check=True)
    subprocess.run(["git", "-c", "core.autocrlf=false", "apply", str(patch)], cwd=fixture, check=True)
    for path, row in profile["files"].items():
        actual = (fixture / path).read_bytes()
        assert hashlib.sha256(actual).hexdigest() == row["sha256"]
        assert actual == (HERE / "native" / Path(path).name).read_bytes()
result = {"schema": 1, "status": "HOST_PATCH_INTEGRITY_PASS", "acceptance_eligible": False,
    "exact_mesh_paths": 42, "modified_native_files": 2, "historical_navigation_helper_modified": False,
    "patch_sha256": profile["patch_sha256"], "engine_build_or_calls": False,
    "limits": "Text/patch application only; C++ compile, mesh calls and HISM readiness/bounds are untested."}
(HERE / "native/host-check.json").write_bytes((json.dumps(result, indent=2) + "\n").encode())
print(json.dumps(result))
