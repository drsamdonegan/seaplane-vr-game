"""Replace the historical shared-helper patch with two NEW dedicated source files."""
from pathlib import Path
import difflib
import hashlib
import json

HERE = Path(__file__).resolve().parent
source = HERE / "native/SeaplaneNavigationAuditLibrary.cpp"
pins = json.loads((HERE / "native-patch-profile.json").read_text())
expected = next(v["candidate_sha256"] for k, v in pins["files"].items() if k.endswith(".cpp"))
if hashlib.sha256(source.read_bytes()).hexdigest() != expected:
    raise ValueError("historical candidate changed")
cpp = source.read_text().replace('"Audit/SeaplaneNavigationAuditLibrary.h"', '"Audit/SeaplaneFoliagePilotAuditLibrary.h"')
cpp = cpp.replace('''FString USeaplaneNavigationAuditLibrary::ExportNavigationMeshReadback(
    UStaticMesh* Mesh, int32 LodIndex, const FString& RunId)
{
    return ExportMeshReadback(Mesh, LodIndex, RunId, false);
}

''', '')
cpp = cpp.replace("USeaplaneNavigationAuditLibrary::ExportFoliagePilotMeshReadback", "USeaplaneFoliagePilotAuditLibrary::ExportFoliagePilotMeshReadback")
cpp = cpp.replace("const FString& RunId, bool bFoliagePilot)", "const FString& RunId)")
cpp = cpp.replace("    check(IsInGameThread());", "    check(IsInGameThread());\n    constexpr bool bFoliagePilot = true;")
cpp = cpp.replace("ExportMeshReadback(Mesh, LodIndex, RunId, true)", "ExportMeshReadback(Mesh, LodIndex, RunId)")
cpp = cpp.replace('if (bFoliagePilot ? !(bOriginal || bDerivative) : !MeshPath.StartsWith(TEXT("/Game/SeaplaneVR/Island/NavRuntime_V1/")))',
                  'if (!(bOriginal || bDerivative))')
cpp = cpp.replace('/ (bFoliagePilot ? TEXT("FoliagePilot") : TEXT("NavigationImport")) / RunId);', '/ TEXT("FoliagePilot") / RunId);')
header = '''#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "SeaplaneFoliagePilotAuditLibrary.generated.h"

class UStaticMesh;

// Dedicated read-only collector; existing107 navigation import proof is unchanged.
UCLASS()
class SEAPLANEVRTESTS_API USeaplaneFoliagePilotAuditLibrary final : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()
public:
    // Exactly broadleaf_a_00 original LOD0 or FoliageRuntime_V1 clone LOD0..3.
    // Writes fresh corner and per-triangle material evidence below Saved/FoliagePilot.
    UFUNCTION(BlueprintCallable, Category="SeaplaneVR|Audit")
    static FString ExportFoliagePilotMeshReadback(UStaticMesh* Mesh, int32 LodIndex, const FString& RunId);
};
'''
if "USeaplaneNavigationAuditLibrary" in cpp or "NavRuntime_V1" in cpp:
    raise ValueError("historical shared entry point leaked into dedicated source")
folder = HERE / "dedicated"
folder.mkdir(exist_ok=True)
patches, files = [], {}
for directory, name, text in [("Public", "SeaplaneFoliagePilotAuditLibrary.h", header),
                               ("Private", "SeaplaneFoliagePilotAuditLibrary.cpp", cpp)]:
    path = f"unreal/SeaplaneVR/Source/SeaplaneVRTests/{directory}/Audit/{name}"
    (folder / name).write_bytes(text.encode())
    patches.extend(difflib.unified_diff([], text.splitlines(True), "/dev/null", "b/" + path))
    files[path] = {"candidate_file": name, "sha256": hashlib.sha256(text.encode()).hexdigest()}
patch = folder / "foliage-pilot-dedicated.patch"
patch.write_bytes("".join(patches).encode())
profile = {"schema": 1, "status": "UNBUILT_DEDICATED_NATIVE_SOURCE_CANDIDATE", "acceptance_eligible": False,
           "supersedes_do_not_apply": "../foliage-pilot-native.patch", "existing_navigation_files": "UNCHANGED",
           "patch_sha256": hashlib.sha256(patch.read_bytes()).hexdigest(), "files": files}
(folder / "native-patch-profile.json").write_bytes((json.dumps(profile, indent=2) + "\n").encode())
print(json.dumps({"new_files": len(files), "patch_sha256": profile["patch_sha256"]}))
