"""Prepare a reviewable native patch from exact pinned G sources; never apply it."""
from pathlib import Path
import difflib
import hashlib
import json

HERE = Path(__file__).resolve().parent
G = HERE.parents[2].parent / "seaplane-vr-game"
BASE = "unreal/SeaplaneVR/Source/SeaplaneVRTests/"
FILES = {"Public/Audit/SeaplaneNavigationAuditLibrary.h": "06d02ef29975c846e7332f866376d6ec13a927fe0239ebb136341a021e511db2",
         "Private/Audit/SeaplaneNavigationAuditLibrary.cpp": "533d1746816944cde33533755338e4e0902356b77139aab0c92993883f2566a6"}


def change(text, old, new):
    if text.count(old) != 1:
        raise ValueError("native patch anchor changed: " + old[:60])
    return text.replace(old, new)


MATERIALS = r'''
    FBufferArchive Membership;
    TArray<TSharedPtr<FJsonValue>> SlotFacts, SectionFacts;
    if (bFoliagePilot)
    {
        const auto SlotNames = Attributes.GetPolygonGroupMaterialSlotNames();
        if (!SlotNames.IsValid()) return Fail(TEXT("source material group names unavailable"));
        TMap<FName, uint32> NameToSlot;
        const TArray<FStaticMaterial>& Slots = Mesh->GetStaticMaterials();
        for (int32 Index = 0; Index < Slots.Num(); ++Index)
        {
            const FStaticMaterial& Slot = Slots[Index];
            if (Slot.ImportedMaterialSlotName.IsNone() || NameToSlot.Contains(Slot.ImportedMaterialSlotName))
                return Fail(TEXT("empty or duplicate imported material identity"));
            NameToSlot.Add(Slot.ImportedMaterialSlotName, Index);
            const TSharedRef<FJsonObject> Row = MakeShared<FJsonObject>();
            Row->SetNumberField(TEXT("index"), Index);
            Row->SetStringField(TEXT("imported_slot_name"), Slot.ImportedMaterialSlotName.ToString());
            Row->SetStringField(TEXT("slot_name"), Slot.MaterialSlotName.ToString());
            Row->SetStringField(TEXT("material"), Slot.MaterialInterface ? Slot.MaterialInterface->GetPathName() : FString());
            SlotFacts.Add(MakeShared<FJsonValueObject>(Row));
        }
        // Separate little-endian stream: magic8, source/render triangle counts,
        // slot count; uint32 source slot per source triangle, then render slot per
        // render triangle. Orders exactly match NAVRDB01, never sorted here.
        const ANSICHAR MatMagic[8]{'F','L','G','M','A','T','0','1'};
        Membership.Serialize(const_cast<ANSICHAR*>(MatMagic), 8);
        uint32 SlotCount = Slots.Num();
        for (uint32 Value : {SourceTriangles, RenderTriangles, SlotCount}) Membership << Value;
        for (const FTriangleID Triangle : Description->Triangles().GetElementIDs())
        {
            const FName Name = SlotNames[Description->GetTrianglePolygonGroup(Triangle)];
            const uint32* Slot = NameToSlot.Find(Name);
            if (!Slot) return Fail(TEXT("source polygon group has no unique imported material slot"));
            uint32 Value = *Slot; Membership << Value;
        }
        TArray<int32> RenderSlots; RenderSlots.Init(INDEX_NONE, RenderTriangles);
        for (int32 SectionIndex = 0; SectionIndex < Lod.Sections.Num(); ++SectionIndex)
        {
            const FStaticMeshSection& Section = Lod.Sections[SectionIndex];
            const uint64 EndIndex = uint64(Section.FirstIndex) + uint64(Section.NumTriangles) * 3;
            if (Section.FirstIndex % 3 || EndIndex > uint64(Indices.Num()) || !Slots.IsValidIndex(Section.MaterialIndex))
                return Fail(TEXT("invalid native render section range/material"));
            for (uint32 I = 0; I < Section.NumTriangles; ++I)
            {
                int32& Value = RenderSlots[Section.FirstIndex / 3 + I];
                if (Value != INDEX_NONE) return Fail(TEXT("overlapping render sections"));
                Value = Section.MaterialIndex;
            }
            const TSharedRef<FJsonObject> Row = MakeShared<FJsonObject>();
            Row->SetNumberField(TEXT("index"), SectionIndex);
            Row->SetNumberField(TEXT("first_triangle"), Section.FirstIndex / 3);
            Row->SetNumberField(TEXT("triangles"), Section.NumTriangles);
            Row->SetNumberField(TEXT("material_index"), Section.MaterialIndex);
            Row->SetBoolField(TEXT("collision_enabled"), Mesh->GetSectionInfoMap().Get(LodIndex, SectionIndex).bEnableCollision);
            SectionFacts.Add(MakeShared<FJsonValueObject>(Row));
        }
        for (int32 Slot : RenderSlots)
        {
            if (Slot == INDEX_NONE) return Fail(TEXT("render triangle missing section membership"));
            uint32 Value = Slot; Membership << Value;
        }
    }
'''


def main():
    patches, pins = [], {}
    for relative, expected in FILES.items():
        path = BASE + relative
        raw = (G / path).read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError("native baseline changed; do not patch: " + path)
        old = raw.decode().replace("\r\n", "\n")
        new = old
        if relative.endswith(".h"):
            new = change(new, "};\n", """
    // Read-only pilot: exactly broadleaf_a_00 original or FoliageRuntime_V1 clone.
    // Adds per-triangle material membership alongside the unchanged corner format.
    UFUNCTION(BlueprintCallable, Category="SeaplaneVR|Audit")
    static FString ExportFoliagePilotMeshReadback(UStaticMesh* Mesh, int32 LodIndex, const FString& RunId);
};
""")
        else:
            new = change(new, '#include "Engine/StaticMesh.h"', '#include "Engine/StaticMesh.h"\n#include "Materials/MaterialInterface.h"')
            new = change(new, "FString USeaplaneNavigationAuditLibrary::ExportNavigationMeshReadback(\n    UStaticMesh* Mesh, int32 LodIndex, const FString& RunId)",
                         "static FString ExportMeshReadback(\n    UStaticMesh* Mesh, int32 LodIndex, const FString& RunId, bool bFoliagePilot)")
            new = change(new, '''    if (!bSafeRun || !Mesh || !Mesh->GetPathName().StartsWith(TEXT("/Game/SeaplaneVR/Island/NavRuntime_V1/")))
        return Fail(TEXT("explicit navigation destination and safe run ID required"));''', '''    if (!bSafeRun || !Mesh) return Fail(TEXT("safe run ID and mesh required"));
    const FString MeshPath = Mesh->GetPathName();
    const bool bOriginal = MeshPath == TEXT("/Game/Generated/Island/Foliage/SM_Veg_broadleaf_a_00.SM_Veg_broadleaf_a_00");
    const bool bDerivative = MeshPath == TEXT("/Game/SeaplaneVR/Island/FoliageRuntime_V1/SM_Veg_broadleaf_a_00.SM_Veg_broadleaf_a_00");
    if (bFoliagePilot ? !(bOriginal || bDerivative) : !MeshPath.StartsWith(TEXT("/Game/SeaplaneVR/Island/NavRuntime_V1/")))
        return Fail(TEXT("mesh outside explicit collector scope"));
    if (bFoliagePilot && (LodIndex < 0 || LodIndex > (bOriginal ? 0 : 3)))
        return Fail(TEXT("LOD outside fixed foliage pilot scope"));''')
            new = change(new, "    FBufferArchive Binary;", MATERIALS + "\n    FBufferArchive Binary;")
            new = change(new, '''        / TEXT("NavigationImport") / RunId);
    const FString File = Directory / FString::Printf(TEXT("%s_LOD%d.bin"), *Mesh->GetName(), LodIndex);
    if (IFileManager::Get().FileExists(*File)) return Fail(TEXT("preserve prior native readback; use a new run ID"));''', '''        / (bFoliagePilot ? TEXT("FoliagePilot") : TEXT("NavigationImport")) / RunId);
    const FString Prefix = bFoliagePilot ? (bOriginal ? TEXT("original_") : TEXT("derivative_")) : TEXT("");
    const FString Stem = Prefix + FString::Printf(TEXT("%s_LOD%d"), *Mesh->GetName(), LodIndex);
    const FString File = Directory / (Stem + TEXT(".bin"));
    const FString MaterialFile = Directory / (Stem + TEXT(".materials.bin"));
    if (IFileManager::Get().FileExists(*File) || (bFoliagePilot && IFileManager::Get().FileExists(*MaterialFile)))
        return Fail(TEXT("preserve prior native readback; use a new run ID"));''')
            new = change(new, "    auto Bounds = [](const FBox& Box)", '''    if (bFoliagePilot && !FFileHelper::SaveArrayToFile(Membership, *MaterialFile))
        return Fail(TEXT("could not persist material membership readback; partial corner file retained"));
    auto Bounds = [](const FBox& Box)''')
            new = change(new, '    Facts->SetBoolField(TEXT("ok"), true);', '''    if (bFoliagePilot)
    {
        Facts->SetStringField(TEXT("schema"), TEXT("foliage-pilot-native-v1"));
        Facts->SetStringField(TEXT("run_id"), RunId);
        Facts->SetStringField(TEXT("role"), bOriginal ? TEXT("original") : TEXT("derivative"));
        Facts->SetStringField(TEXT("material_file"), MaterialFile);
        Facts->SetArrayField(TEXT("material_slots"), SlotFacts);
        Facts->SetArrayField(TEXT("render_sections"), SectionFacts);
        Facts->SetArrayField(TEXT("render_data_bounds_cm"), Bounds(Render->Bounds.GetBox()));
        Facts->SetArrayField(TEXT("extended_bounds_cm"), Bounds(Mesh->GetBounds().GetBox()));
        const FVector Negative = Mesh->GetNegativeBoundsExtension(), Positive = Mesh->GetPositiveBoundsExtension();
        Facts->SetArrayField(TEXT("negative_bounds_extension_cm"), {MakeShared<FJsonValueNumber>(Negative.X), MakeShared<FJsonValueNumber>(Negative.Y), MakeShared<FJsonValueNumber>(Negative.Z)});
        Facts->SetArrayField(TEXT("positive_bounds_extension_cm"), {MakeShared<FJsonValueNumber>(Positive.X), MakeShared<FJsonValueNumber>(Positive.Y), MakeShared<FJsonValueNumber>(Positive.Z)});
        Facts->SetBoolField(TEXT("recompute_normals"), Mesh->GetSourceModel(LodIndex).BuildSettings.bRecomputeNormals);
        Facts->SetBoolField(TEXT("recompute_tangents"), Mesh->GetSourceModel(LodIndex).BuildSettings.bRecomputeTangents);
        Facts->SetStringField(TEXT("source_import_filename"), Mesh->GetSourceModel(LodIndex).SourceImportFilename);
    }
    Facts->SetBoolField(TEXT("ok"), true);''')
            new += '''
FString USeaplaneNavigationAuditLibrary::ExportNavigationMeshReadback(
    UStaticMesh* Mesh, int32 LodIndex, const FString& RunId)
{
    return ExportMeshReadback(Mesh, LodIndex, RunId, false);
}

FString USeaplaneNavigationAuditLibrary::ExportFoliagePilotMeshReadback(
    UStaticMesh* Mesh, int32 LodIndex, const FString& RunId)
{
    return ExportMeshReadback(Mesh, LodIndex, RunId, true);
}
'''
        out = HERE / "native" / Path(relative).name
        out.parent.mkdir(exist_ok=True)
        out.write_bytes(new.encode())
        patches.extend(difflib.unified_diff(old.splitlines(True), new.splitlines(True), "a/" + path, "b/" + path))
        pins[path] = {"base_sha256": expected, "base_lf_sha256": hashlib.sha256(old.encode()).hexdigest(),
                      "candidate_file": out.relative_to(HERE).as_posix(), "candidate_sha256": hashlib.sha256(new.encode()).hexdigest()}
    patch = HERE / "foliage-pilot-native.patch"
    patch.write_bytes("".join(patches).encode())
    (HERE / "native-patch-profile.json").write_bytes((json.dumps({"schema": 1, "status": "UNBUILT_NATIVE_SOURCE_CANDIDATE",
        "acceptance_eligible": False, "patch_sha256": hashlib.sha256(patch.read_bytes()).hexdigest(), "files": pins}, indent=2) + "\n").encode())
    print(json.dumps({"files": len(pins), "patch_sha256": hashlib.sha256(patch.read_bytes()).hexdigest(), "status": "UNBUILT_NATIVE_SOURCE_CANDIDATE"}))


if __name__ == "__main__":
    main()
