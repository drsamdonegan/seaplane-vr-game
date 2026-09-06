#include "Audit/SeaplaneFoliagePilotAuditLibrary.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInterface.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#endif

#if WITH_EDITOR
#include "MeshDescription.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshResources.h"
#include "StaticMeshCompiler.h"
#include "Serialization/BufferArchive.h"
#endif

namespace
{
FString Json(const TSharedRef<FJsonObject>& Object)
{
    FString Text;
    const TSharedRef<TJsonWriter<>> Writer = TJsonWriterFactory<>::Create(&Text);
    FJsonSerializer::Serialize(Object, Writer);
    return Text;
}
}

static const TCHAR* FoliageNames[]{
    TEXT("SM_Veg_broadleaf_a_00"),
    TEXT("SM_Veg_broadleaf_a_01"),
    TEXT("SM_Veg_broadleaf_a_02"),
    TEXT("SM_Veg_broadleaf_a_03"),
    TEXT("SM_Veg_broadleaf_a_04"),
    TEXT("SM_Veg_broadleaf_a_05"),
    TEXT("SM_Veg_broadleaf_b_00"),
    TEXT("SM_Veg_broadleaf_b_01"),
    TEXT("SM_Veg_broadleaf_b_02"),
    TEXT("SM_Veg_broadleaf_b_03"),
    TEXT("SM_Veg_broadleaf_b_04"),
    TEXT("SM_Veg_broadleaf_b_05"),
    TEXT("SM_Veg_broadleaf_rim_00"),
    TEXT("SM_Veg_broadleaf_rim_01"),
    TEXT("SM_Veg_broadleaf_rim_02"),
    TEXT("SM_Veg_broadleaf_rim_03"),
    TEXT("SM_Veg_broadleaf_rim_04"),
    TEXT("SM_Veg_broadleaf_rim_05"),
    TEXT("SM_Veg_small_tree_00"),
    TEXT("SM_Veg_small_tree_01"),
    TEXT("SM_Veg_small_tree_02"),
};
static const int32 FoliageCounts[]{1241, 1311, 1294, 1301, 1314, 1327, 1117, 1118, 1150, 1111, 1110, 1079, 437, 436, 424, 429, 459, 445, 419, 440, 405};

static int32 FoliageIndex(const FString& Name)
{
    for (int32 I = 0; I < UE_ARRAY_COUNT(FoliageNames); ++I)
        if (Name == FoliageNames[I]) return I;
    return INDEX_NONE;
}

enum class EFoliageReadbackScope { Invalid, Original, Runtime, CanopyNormals };

static EFoliageReadbackScope FoliageReadbackScope(const FString& Path, const FString& Name)
{
    if (FoliageIndex(Name) == INDEX_NONE) return EFoliageReadbackScope::Invalid;
    const FString Suffix = Name + TEXT(".") + Name;
    if (Path == TEXT("/Game/Generated/Island/Foliage/") + Suffix) return EFoliageReadbackScope::Original;
    if (Path == TEXT("/Game/SeaplaneVR/Island/FoliageRuntime_V1/") + Suffix) return EFoliageReadbackScope::Runtime;
    if (Path == TEXT("/Game/SeaplaneVR/Island/CanopyNormals_V1/") + Suffix) return EFoliageReadbackScope::CanopyNormals;
    return EFoliageReadbackScope::Invalid;
}

#if WITH_DEV_AUTOMATION_TESTS
// Tool-only coverage; the mandatory SeaplaneVR product test inventory is unchanged.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSeaplaneFoliageCollectorScope,
    "SeaplaneTools.FoliageCollectorScope", EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)
bool FSeaplaneFoliageCollectorScope::RunTest(const FString& Parameters)
{
    const TCHAR* Roots[]{TEXT("/Game/Generated/Island/Foliage/"),
        TEXT("/Game/SeaplaneVR/Island/FoliageRuntime_V1/"), TEXT("/Game/SeaplaneVR/Island/CanopyNormals_V1/")};
    const EFoliageReadbackScope Scopes[]{EFoliageReadbackScope::Original, EFoliageReadbackScope::Runtime, EFoliageReadbackScope::CanopyNormals};
    for (const TCHAR* Prototype : FoliageNames)
    {
        const FString Name(Prototype);
        for (int32 I = 0; I < UE_ARRAY_COUNT(Roots); ++I)
        {
            const FString Path = FString(Roots[I]) + Name + TEXT(".") + Name;
            TestTrue(TEXT("Exact known asset accepted in its distinct scope"), FoliageReadbackScope(Path, Name) == Scopes[I]);
            TestTrue(TEXT("Forged object identity refused"), FoliageReadbackScope(Path, Name + TEXT("_OTHER")) == EFoliageReadbackScope::Invalid);
            TestTrue(TEXT("Subobject refused"), FoliageReadbackScope(Path + TEXT(":Other"), Name) == EFoliageReadbackScope::Invalid);
            TestTrue(TEXT("Subfolder refused"), FoliageReadbackScope(FString(Roots[I]) + TEXT("Other/") + Name + TEXT(".") + Name, Name) == EFoliageReadbackScope::Invalid);
        }
    }
    TestTrue(TEXT("Unknown matching name refused"), FoliageReadbackScope(TEXT("/Game/SeaplaneVR/Island/CanopyNormals_V1/OTHER.OTHER"), TEXT("OTHER")) == EFoliageReadbackScope::Invalid);
    TestTrue(TEXT("Empty identity refused"), FoliageReadbackScope(TEXT(""), TEXT("")) == EFoliageReadbackScope::Invalid);
    return true;
}
#endif

static FString ExportMeshReadback(
    UStaticMesh* Mesh, int32 LodIndex, const FString& RunId)
{
    check(IsInGameThread());
    constexpr bool bFoliagePilot = true;
    const TSharedRef<FJsonObject> Facts = MakeShared<FJsonObject>();
    Facts->SetBoolField(TEXT("ok"), false);
    auto Fail = [&](const TCHAR* Error) { Facts->SetStringField(TEXT("error"), Error); return Json(Facts); };
#if WITH_EDITOR
    bool bSafeRun = !RunId.IsEmpty() && RunId.Len() <= 80;
    for (TCHAR C : RunId) bSafeRun &= (C >= 'a' && C <= 'z') || (C >= 'A' && C <= 'Z')
        || (C >= '0' && C <= '9') || C == '-' || C == '_';
    if (!bSafeRun || !Mesh) return Fail(TEXT("safe run ID and mesh required"));
    const FString MeshPath = Mesh->GetPathName();
    const FString PrototypeName = Mesh->GetName();
    if (FoliageIndex(PrototypeName) == INDEX_NONE) return Fail(TEXT("unknown frozen prototype"));
    const EFoliageReadbackScope Scope = FoliageReadbackScope(MeshPath, PrototypeName);
    const bool bOriginal = Scope == EFoliageReadbackScope::Original;
    const bool bCanopyNormals = Scope == EFoliageReadbackScope::CanopyNormals;
    if (Scope == EFoliageReadbackScope::Invalid)
        return Fail(TEXT("mesh outside explicit collector scope"));
    if (bFoliagePilot && (LodIndex < 0 || LodIndex > (bOriginal ? 0 : 3)))
        return Fail(TEXT("LOD outside fixed foliage pilot scope"));
    UStaticMesh* Pending[]{Mesh};
    FStaticMeshCompilingManager::Get().FinishCompilation(Pending);
    if (LodIndex < 0 || LodIndex >= Mesh->GetNumSourceModels()) return Fail(TEXT("missing imported source LOD"));
    const FMeshDescription* Description = Mesh->GetMeshDescription(LodIndex);
    const FStaticMeshRenderData* Render = Mesh->GetRenderData();
    if (!Description || !Render || !Render->LODResources.IsValidIndex(LodIndex))
        return Fail(TEXT("source or completed render data unavailable"));
    const FStaticMeshLODResources& Lod = Render->LODResources[LodIndex];
    const FStaticMeshConstAttributes Attributes(*Description);
    const auto Positions = Attributes.GetVertexPositions();
    const auto UVs = Attributes.GetVertexInstanceUVs();
    const auto Colors = Attributes.GetVertexInstanceColors();
    const auto Normals = Attributes.GetVertexInstanceNormals();
    if (!Positions.IsValid() || !UVs.IsValid() || !Colors.IsValid() || !Normals.IsValid())
        return Fail(TEXT("required native attributes unavailable"));
    const auto Indices = Lod.IndexBuffer.GetArrayView();
    const auto& RenderPositions = Lod.VertexBuffers.PositionVertexBuffer;
    const auto& RenderVertices = Lod.VertexBuffers.StaticMeshVertexBuffer;
    const auto& RenderColors = Lod.VertexBuffers.ColorVertexBuffer;
    const uint32 SourceTriangles = Description->Triangles().Num(), SourceUVs = UVs.GetNumChannels();
    const uint32 RenderTriangles = Indices.Num() / 3, RenderUVs = RenderVertices.GetNumTexCoords();
    if (!SourceTriangles || SourceTriangles > 1000000 || SourceUVs > 8 || RenderUVs > 8
        || Indices.Num() % 3 || SourceTriangles != RenderTriangles || !RenderPositions.GetNumVertices()
        || RenderVertices.GetNumVertices() != RenderPositions.GetNumVertices()
        || (RenderColors.GetNumVertices() && RenderColors.GetNumVertices() != RenderPositions.GetNumVertices()))
        return Fail(TEXT("incomplete or unsupported native corner streams"));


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

    FBufferArchive Binary;
    // Little-endian Win64 format: magic8 + uint32 triangle/UV counts for source and
    // render. Each triangle has3 corners of float32 position3, normal3, UV2 per channel,
    // color4. Source colors are MeshDescription linear-light; render colors are
    // actual stored GPU RGBA UNORM bytes divided by255, including linear alpha.
    const ANSICHAR Magic[8]{'N','A','V','R','D','B','0','1'};
    Binary.Serialize(const_cast<ANSICHAR*>(Magic), 8);
    for (uint32 Value : {SourceTriangles, SourceUVs, RenderTriangles, RenderUVs}) Binary << Value;
    bool bFinite = true;
    auto Write = [&](float Value) { bFinite &= FMath::IsFinite(Value); Binary << Value; };
    FBox SourceBounds(ForceInit), RenderBounds(ForceInit);
    double MinSourceNormal = TNumericLimits<double>::Max(), MaxSourceNormal = 0;
    for (const FTriangleID Triangle : Description->Triangles().GetElementIDs())
        for (const FVertexInstanceID Corner : Description->GetTriangleVertexInstances(Triangle))
        {
            const FVector3f P = Positions[Description->GetVertexInstanceVertex(Corner)];
            SourceBounds += FVector(P);
            Write(P.X); Write(P.Y); Write(P.Z);
            const FVector3f Normal = Normals[Corner];
            Write(Normal.X); Write(Normal.Y); Write(Normal.Z);
            for (uint32 UV = 0; UV < SourceUVs; ++UV) { const FVector2f V = UVs.Get(Corner, UV); Write(V.X); Write(V.Y); }
            const FVector4f Color = Colors[Corner]; Write(Color.X); Write(Color.Y); Write(Color.Z); Write(Color.W);
            const double Length = Normal.Size(); bFinite &= !Normal.ContainsNaN() && FMath::IsFinite(Length);
            MinSourceNormal = FMath::Min(MinSourceNormal, Length); MaxSourceNormal = FMath::Max(MaxSourceNormal, Length);
        }
    for (int32 Index = 0; Index < Indices.Num(); ++Index)
    {
        const uint32 Vertex = Indices[Index];
        if (Vertex >= RenderPositions.GetNumVertices()) return Fail(TEXT("invalid render index"));
        const FVector3f P = RenderPositions.VertexPosition(Vertex);
        RenderBounds += FVector(P);
        Write(P.X); Write(P.Y); Write(P.Z);
        const auto Normal = RenderVertices.VertexTangentZ(Vertex);
        Write(Normal.X); Write(Normal.Y); Write(Normal.Z);
        for (uint32 UV = 0; UV < RenderUVs; ++UV) { const FVector2f V = RenderVertices.GetVertexUV(Vertex, UV); Write(V.X); Write(V.Y); }
        const FColor Color = RenderColors.GetNumVertices() ? RenderColors.VertexColor(Vertex) : FColor::White;
        Write(Color.R / 255.0f); Write(Color.G / 255.0f); Write(Color.B / 255.0f); Write(Color.A / 255.0f);
    }
    if (!bFinite || MinSourceNormal < 0.998 || MaxSourceNormal > 1.002)
        return Fail(TEXT("nonfinite attributes or non-unit imported normals"));
    const FString Directory = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()
        / TEXT("FoliagePilot") / RunId);
    const FString Prefix = bOriginal ? TEXT("original_") : bCanopyNormals ? TEXT("normals_") : TEXT("derivative_");
    const FString Stem = Prefix + FString::Printf(TEXT("%s_LOD%d"), *Mesh->GetName(), LodIndex);
    const FString File = Directory / (Stem + TEXT(".bin"));
    const FString MaterialFile = Directory / (Stem + TEXT(".materials.bin"));
    if (IFileManager::Get().FileExists(*File) || (bFoliagePilot && IFileManager::Get().FileExists(*MaterialFile)))
        return Fail(TEXT("preserve prior native readback; use a new run ID"));
    if (!IFileManager::Get().MakeDirectory(*Directory, true) || !FFileHelper::SaveArrayToFile(Binary, *File))
        return Fail(TEXT("could not persist native readback"));
    if (bFoliagePilot && !FFileHelper::SaveArrayToFile(Membership, *MaterialFile))
        return Fail(TEXT("could not persist material membership readback; partial corner file retained"));
    auto Bounds = [](const FBox& Box)
    {
        TArray<TSharedPtr<FJsonValue>> Rows;
        for (const FVector P : {Box.Min, Box.Max})
            Rows.Add(MakeShared<FJsonValueArray>(TArray<TSharedPtr<FJsonValue>>{
                MakeShared<FJsonValueNumber>(P.X), MakeShared<FJsonValueNumber>(P.Y), MakeShared<FJsonValueNumber>(P.Z)}));
        return Rows;
    };
    if (bFoliagePilot)
    {
        Facts->SetStringField(TEXT("schema"), TEXT("foliage-pilot-native-v1"));
        Facts->SetStringField(TEXT("run_id"), RunId);
        Facts->SetStringField(TEXT("role"), bOriginal ? TEXT("original") : bCanopyNormals ? TEXT("normals_derivative") : TEXT("derivative"));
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
    Facts->SetBoolField(TEXT("ok"), true);
    Facts->SetStringField(TEXT("mesh"), Mesh->GetPathName());
    Facts->SetStringField(TEXT("file"), File);
    Facts->SetNumberField(TEXT("lod"), LodIndex);
    Facts->SetNumberField(TEXT("source_triangles"), SourceTriangles);
    Facts->SetNumberField(TEXT("render_triangles"), RenderTriangles);
    Facts->SetNumberField(TEXT("source_uv_channels"), SourceUVs);
    Facts->SetNumberField(TEXT("render_uv_channels"), RenderUVs);
    Facts->SetNumberField(TEXT("source_normal_min_length"), MinSourceNormal);
    Facts->SetNumberField(TEXT("source_normal_max_length"), MaxSourceNormal);
    Facts->SetArrayField(TEXT("source_bounds_cm"), Bounds(SourceBounds));
    Facts->SetArrayField(TEXT("render_bounds_cm"), Bounds(RenderBounds));
    Facts->SetBoolField(TEXT("full_precision_uvs"), Mesh->GetSourceModel(LodIndex).BuildSettings.bUseFullPrecisionUVs);
    Facts->SetBoolField(TEXT("generate_lightmap_uvs"), Mesh->GetSourceModel(LodIndex).BuildSettings.bGenerateLightmapUVs);
    Facts->SetBoolField(TEXT("acceptance_eligible"), false);
    return Json(Facts);
#else
    return Fail(TEXT("editor source data required"));
#endif
}

FString USeaplaneFoliagePilotAuditLibrary::ExportFoliagePilotMeshReadback(
    UStaticMesh* Mesh, int32 LodIndex, const FString& RunId)
{
    return ExportMeshReadback(Mesh, LodIndex, RunId);
}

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
    const EFoliageReadbackScope Scope = FoliageReadbackScope(Mesh->GetPathName(), Name);
    if ((Scope != EFoliageReadbackScope::Runtime && Scope != EFoliageReadbackScope::CanopyNormals)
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
