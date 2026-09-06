#include "Audit/SeaplaneNavigationAuditLibrary.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"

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

FString USeaplaneNavigationAuditLibrary::ExportNavigationMeshReadback(
    UStaticMesh* Mesh, int32 LodIndex, const FString& RunId)
{
    check(IsInGameThread());
    const TSharedRef<FJsonObject> Facts = MakeShared<FJsonObject>();
    Facts->SetBoolField(TEXT("ok"), false);
    auto Fail = [&](const TCHAR* Error) { Facts->SetStringField(TEXT("error"), Error); return Json(Facts); };
#if WITH_EDITOR
    bool bSafeRun = !RunId.IsEmpty() && RunId.Len() <= 80;
    for (TCHAR C : RunId) bSafeRun &= (C >= 'a' && C <= 'z') || (C >= 'A' && C <= 'Z')
        || (C >= '0' && C <= '9') || C == '-' || C == '_';
    const FString MeshPath=Mesh?Mesh->GetPathName():FString();
    const bool bClearanceStep=MeshPath==TEXT("/Game/SeaplaneVR/Island/GangwayClearance_V1/SM_NAV_Dock_BoardingStep_Proposed.SM_NAV_Dock_BoardingStep_Proposed")
        ||MeshPath==TEXT("/Game/SeaplaneVR/Island/GangwayClearance_V1/COLQ_SM_NAV_Dock_BoardingStep_Proposed.COLQ_SM_NAV_Dock_BoardingStep_Proposed")
        ||MeshPath==TEXT("/Game/SeaplaneVR/Island/GangwayClearance_V1/COLV_SM_NAV_Dock_BoardingStep_Proposed.COLV_SM_NAV_Dock_BoardingStep_Proposed");
    if (!bSafeRun || !Mesh || (!MeshPath.StartsWith(TEXT("/Game/SeaplaneVR/Island/NavRuntime_V1/"))&&!bClearanceStep))
        return Fail(TEXT("explicit navigation destination and safe run ID required"));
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
        / TEXT("NavigationImport") / RunId);
    const FString File = Directory / FString::Printf(TEXT("%s_LOD%d.bin"), *Mesh->GetName(), LodIndex);
    if (IFileManager::Get().FileExists(*File)) return Fail(TEXT("preserve prior native readback; use a new run ID"));
    if (!IFileManager::Get().MakeDirectory(*Directory, true) || !FFileHelper::SaveArrayToFile(Binary, *File))
        return Fail(TEXT("could not persist native readback"));
    auto Bounds = [](const FBox& Box)
    {
        TArray<TSharedPtr<FJsonValue>> Rows;
        for (const FVector P : {Box.Min, Box.Max})
            Rows.Add(MakeShared<FJsonValueArray>(TArray<TSharedPtr<FJsonValue>>{
                MakeShared<FJsonValueNumber>(P.X), MakeShared<FJsonValueNumber>(P.Y), MakeShared<FJsonValueNumber>(P.Z)}));
        return Rows;
    };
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
