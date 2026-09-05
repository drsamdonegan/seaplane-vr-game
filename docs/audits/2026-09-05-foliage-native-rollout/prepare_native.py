"""Prepare the dedicated collector extension only; never applies it to a project."""
from pathlib import Path
import difflib
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = HERE.parent / "2026-09-05-foliage-native-pilot/dedicated"
plan = json.loads((HERE.parent / "2026-09-05-navigation-foliage-native-plan/native-contract.json").read_text())
names = [r["prototype"] for r in plan["prototypes"]]
assert len(names) == len(set(names)) == 21
header = (OLD / "SeaplaneFoliagePilotAuditLibrary.h").read_text()
cpp = (OLD / "SeaplaneFoliagePilotAuditLibrary.cpp").read_text()
new_header = header.replace("class UStaticMesh;", "class UStaticMesh;\nclass UHierarchicalInstancedStaticMeshComponent;")
new_header = new_header.replace("// Exactly broadleaf_a_00 original LOD0 or FoliageRuntime_V1 clone LOD0..3.",
                                "// Exactly 21 frozen originals LOD0 or their 21 FoliageRuntime_V1 derivatives LOD0..3.")
new_header = new_header.replace("\n};", """
    // Read-only completed-tree facts for the 21 exact production foliage actors.
    // Does not force a tree build, change instances, register components or save.
    UFUNCTION(BlueprintCallable, Category="SeaplaneVR|Audit")
    static FString InspectFoliageHism(UHierarchicalInstancedStaticMeshComponent* Component);
};""")
declaration = "static const TCHAR* FoliageNames[]{\n" + "".join('    TEXT("' + n + '"),\n' for n in names) + "};\n"
declaration += "static const int32 FoliageCounts[]{" + ", ".join(str(r["instance_count"]) for r in plan["prototypes"]) + "};\n"
declaration += """
static int32 FoliageIndex(const FString& Name)
{
    for (int32 I = 0; I < UE_ARRAY_COUNT(FoliageNames); ++I)
        if (Name == FoliageNames[I]) return I;
    return INDEX_NONE;
}
"""
cpp = cpp.replace('#include "Engine/StaticMesh.h"', '#include "Engine/StaticMesh.h"\n#include "Components/HierarchicalInstancedStaticMeshComponent.h"\n#include "Engine/World.h"\n#include "GameFramework/Actor.h"')
cpp = cpp.replace("static FString ExportMeshReadback(", declaration + "\nstatic FString ExportMeshReadback(")
start = cpp.index("    const bool bOriginal = MeshPath")
end = cpp.index("    if (!(bOriginal || bDerivative))", start)
cpp = cpp[:start] + """    const FString PrototypeName = Mesh->GetName();
    if (FoliageIndex(PrototypeName) == INDEX_NONE) return Fail(TEXT("unknown frozen prototype"));
    const bool bOriginal = MeshPath == TEXT("/Game/Generated/Island/Foliage/") + PrototypeName + TEXT(".") + PrototypeName;
    const bool bDerivative = MeshPath == TEXT("/Game/SeaplaneVR/Island/FoliageRuntime_V1/") + PrototypeName + TEXT(".") + PrototypeName;
""" + cpp[end:]
cpp += """
FString USeaplaneFoliagePilotAuditLibrary::InspectFoliageHism(UHierarchicalInstancedStaticMeshComponent* Component)
{
    check(IsInGameThread());
    const TSharedRef<FJsonObject> Facts = MakeShared<FJsonObject>();
    Facts->SetBoolField(TEXT("ok"), false);
    Facts->SetBoolField(TEXT("acceptance_eligible"), false);
    Facts->SetStringField(TEXT("schema"), TEXT("foliage-hism-native-v1"));
    auto Fail = [&](const TCHAR* Error) { Facts->SetStringField(TEXT("error"), Error); return Json(Facts); };
#if WITH_EDITOR
    if (!Component || !Component->GetOwner() || !Component->GetWorld() || Component->GetWorld()->WorldType != EWorldType::Editor)
        return Fail(TEXT("editor component required"));
    UStaticMesh* Mesh = Component->GetStaticMesh();
    if (!Mesh || FoliageIndex(Mesh->GetName()) == INDEX_NONE) return Fail(TEXT("unknown frozen prototype"));
    const FString Name = Mesh->GetName();
    const int32 Index = FoliageIndex(Name);
    if (Mesh->GetPathName() != TEXT("/Game/SeaplaneVR/Island/FoliageRuntime_V1/") + Name + TEXT(".") + Name
        || Component->GetWorld()->GetPathName() != TEXT("/Game/SeaplaneVR/Maps/L_IslandJourney_V1.L_IslandJourney_V1")
        || Component->GetOwner()->Tags.Num() != 1
        || !Component->GetOwner()->ActorHasTag(FName(*(TEXT("navruntime:foliage:") + Name))))
        return Fail(TEXT("component outside fixed production foliage scope"));
    Facts->SetStringField(TEXT("component"), Component->GetPathName());
    Facts->SetStringField(TEXT("mesh"), Mesh->GetPathName());
    Facts->SetNumberField(TEXT("instances"), Component->GetInstanceCount());
    Facts->SetNumberField(TEXT("built_instances"), Component->NumBuiltInstances);
    Facts->SetNumberField(TEXT("built_render_instances"), Component->NumBuiltRenderInstances);
    Facts->SetBoolField(TEXT("registered"), Component->IsRegistered());
    Facts->SetBoolField(TEXT("async_building"), Component->IsAsyncBuilding());
    Facts->SetBoolField(TEXT("tree_fully_built"), Component->IsTreeFullyBuilt());
    if (Mesh->IsCompiling() || Component->IsAsyncBuilding() || !Component->IsTreeFullyBuilt()
        || !Component->ClusterTreePtr.IsValid() || !Component->IsRegistered())
        return Fail(TEXT("mesh/component/tree not ready; inspect again after editor work completes"));
    const int32 Count = Component->GetInstanceCount();
    if (Count != FoliageCounts[Index] || Component->NumBuiltInstances != Count || Component->NumBuiltRenderInstances != Count)
        return Fail(TEXT("fixed instance or built-render count differs"));
    TArray<FClusterNode> Tree;
    Component->GetTree(Tree);
    if (Tree.IsEmpty()) return Fail(TEXT("nonempty completed tree required"));
    // Same top-node + translated-origin calculation as the protected UE helper.
    const FVector Offset = Component->TranslatedInstanceSpaceOrigin;
    const FBox ClusterLocal(Offset + FVector(Tree[0].BoundMin), Offset + FVector(Tree[0].BoundMax));
    const FBox ClusterWorld = ClusterLocal.TransformBy(Component->GetComponentTransform());
    const FBox ComponentWorld = Component->GetBounds().GetBox();
    FBox ExpectedWorld(ForceInit);
    const FBox MeshLocal = Mesh->GetBounds().GetBox();
    for (int32 I = 0; I < Count; ++I)
    {
        FTransform Pose;
        if (!Component->GetInstanceTransform(I, Pose, true) || Pose.ContainsNaN())
            return Fail(TEXT("invalid native instance transform"));
        ExpectedWorld += MeshLocal.TransformBy(Pose);
    }
    auto Valid = [](const FBox& Box) { return Box.IsValid && !Box.Min.ContainsNaN() && !Box.Max.ContainsNaN(); };
    auto Contains = [](const FBox& Outer, const FBox& Inner) {
        for (int32 Axis = 0; Axis < 3; ++Axis)
            if (Outer.Min[Axis] > Inner.Min[Axis] + .1 || Outer.Max[Axis] < Inner.Max[Axis] - .1) return false;
        return true;
    };
    if (!Valid(ExpectedWorld) || !Valid(ClusterWorld) || !Valid(ComponentWorld)
        || !Contains(ClusterWorld, ExpectedWorld) || !Contains(ComponentWorld, ExpectedWorld))
        return Fail(TEXT("completed cluster/component bounds miss transformed mesh extended bounds"));
    auto BoxJson = [](const FBox& Box) {
        TArray<TSharedPtr<FJsonValue>> Result;
        for (const FVector& P : {Box.Min, Box.Max})
        {
            TArray<TSharedPtr<FJsonValue>> V;
            for (double X : {P.X, P.Y, P.Z}) V.Add(MakeShared<FJsonValueNumber>(X));
            Result.Add(MakeShared<FJsonValueArray>(V));
        }
        return Result;
    };
    Facts->SetArrayField(TEXT("cluster_world_bounds_cm"), BoxJson(ClusterWorld));
    Facts->SetArrayField(TEXT("component_world_bounds_cm"), BoxJson(ComponentWorld));
    Facts->SetArrayField(TEXT("expected_extended_world_bounds_cm"), BoxJson(ExpectedWorld));
    Facts->SetNumberField(TEXT("bounds_tolerance_cm"), .1);
    Facts->SetNumberField(TEXT("tree_nodes"), Tree.Num());
    Facts->SetBoolField(TEXT("ok"), true);
    return Json(Facts);
#else
    return Fail(TEXT("editor build required"));
#endif
}
"""
out = HERE / "native"
out.mkdir(exist_ok=True)
patch, files = [], {}
for directory, name, text in [("Public", "SeaplaneFoliagePilotAuditLibrary.h", new_header), ("Private", "SeaplaneFoliagePilotAuditLibrary.cpp", cpp)]:
    relative = f"unreal/SeaplaneVR/Source/SeaplaneVRTests/{directory}/Audit/{name}"
    original = (OLD / name).read_text()
    (out / name).write_bytes(text.encode())
    patch += difflib.unified_diff(original.splitlines(True), text.splitlines(True), "a/" + relative, "b/" + relative)
    files[relative] = {"sha256": hashlib.sha256(text.encode()).hexdigest(), "base_lf_sha256": hashlib.sha256(original.encode()).hexdigest()}
raw = "".join(patch).encode()
(out / "foliage-rollout.patch").write_bytes(raw)
profile = {"schema": 1, "status": "UNBUILT_SOURCE_ONLY", "acceptance_eligible": False,
    "existing_navigation_files": "UNCHANGED", "files": files, "patch_sha256": hashlib.sha256(raw).hexdigest(),
    "names": names, "exact_mesh_paths": [p + n + "." + n for n in names for p in
        ("/Game/Generated/Island/Foliage/", "/Game/SeaplaneVR/Island/FoliageRuntime_V1/")],
    "mesh_stream_formats": ["NAVRDB01", "FLGMAT01"], "hism_read_only": True}
(out / "native-profile.json").write_bytes((json.dumps(profile, indent=2) + "\n").encode())
print(json.dumps({"files": len(files), "exact_paths": 42, "patch_sha256": profile["patch_sha256"]}))
