#include "Diagnostics/SeaplaneNullModeSubsystem.h"

#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PrimitiveComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Flight/SeaplaneAircraft.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Misc/SecureHash.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "TimerManager.h"
#include "UObject/StrongObjectPtr.h"
#include "Water/FlatWaterProvider.h"
#include "Water/WaterSurfaceSubsystem.h"

THIRD_PARTY_INCLUDES_START
#include <openssl/sha.h>
THIRD_PARTY_INCLUDES_END

DEFINE_LOG_CATEGORY_STATIC(LogSeaplaneNullModes, Log, All);

namespace
{
using FJson = TSharedRef<FJsonObject>;
const TCHAR* DefaultWaterMPC = TEXT("/Game/SeaplaneVR/Water/MPC_Water.MPC_Water");

bool ObjectPath(const FString& Path)
{
    int32 Dot = INDEX_NONE;
    if (!Path.FindChar('.', Dot) || Dot <= 0 || Dot + 1 >= Path.Len()) { return false; }
    return Path.StartsWith(TEXT("/Game/")) && !Path.Contains(TEXT(":"))
        && FPackageName::IsValidObjectPath(Path);
}

bool ReadCount(const FJson& Json, const TCHAR* Key, int32& Out, FString& Error)
{
    double Number = 0.0;
    if (!Json->TryGetNumberField(Key, Number) || !FMath::IsFinite(Number) || Number < 0.0
        || Number > MAX_int32 || FMath::FloorToDouble(Number) != Number)
    {
        Error = FString::Printf(TEXT("%s must be a nonnegative integer"), Key);
        return false;
    }
    Out = static_cast<int32>(Number);
    return true;
}

bool ReadPaths(const FJson& Json, const TCHAR* Key, bool bRequired, TArray<FString>& Out, FString& Error)
{
    const TArray<TSharedPtr<FJsonValue>>* Values = nullptr;
    if (!Json->TryGetArrayField(Key, Values))
    {
        if (!bRequired && !Json->HasField(Key)) { return true; }
        Error = FString::Printf(TEXT("%s must be an array"), Key);
        return false;
    }
    for (const TSharedPtr<FJsonValue>& Value : *Values)
    {
        FString Path;
        if (!Value.IsValid() || !Value->TryGetString(Path) || !ObjectPath(Path) || Out.Contains(Path))
        {
            Error = FString::Printf(TEXT("%s contains a malformed or duplicate UObject path"), Key);
            return false;
        }
        Out.Add(Path);
    }
    if (bRequired && Out.IsEmpty())
    {
        Error = FString::Printf(TEXT("%s must not be empty"), Key);
        return false;
    }
    return true;
}

TArray<TSharedPtr<FJsonValue>> Strings(const TArray<FString>& Values)
{
    TArray<TSharedPtr<FJsonValue>> Result;
    for (const FString& Value : Values) { Result.Add(MakeShared<FJsonValueString>(Value)); }
    return Result;
}

FString JsonLine(const FJson& Json)
{
    FString Text;
    const TSharedRef<TJsonWriter<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>> Writer =
        TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&Text);
    FJsonSerializer::Serialize(Json, Writer);
    return Text;
}

struct FComponentObservation
{
    TWeakObjectPtr<UPrimitiveComponent> Component;
    FString Path;
    FString MeshPath;
    TArray<FString> Materials;
    bool bVisible = false;
    bool bHidden = false;
    bool bOwnerHidden = false;
    bool bMainPass = false;
    bool bRegistered = false;
    bool bSimulating = false;
    int32 Collision = 0;
    int32 Instances = 0;

    bool IsRendered() const { return bRegistered && bVisible && !bHidden && !bOwnerHidden && bMainPass; }

    FJson Json() const
    {
        FJson Row = MakeShared<FJsonObject>();
        Row->SetBoolField(TEXT("visible"), bVisible);
        Row->SetBoolField(TEXT("hidden_in_game"), bHidden);
        Row->SetBoolField(TEXT("owner_hidden"), bOwnerHidden);
        Row->SetBoolField(TEXT("render_in_main_pass"), bMainPass);
        Row->SetBoolField(TEXT("registered"), bRegistered);
        Row->SetBoolField(TEXT("simulating_physics"), bSimulating);
        Row->SetNumberField(TEXT("collision_enabled"), Collision);
        Row->SetStringField(TEXT("mesh_path"), MeshPath);
        Row->SetNumberField(TEXT("instance_count"), Instances);
        Row->SetArrayField(TEXT("material_paths"), Strings(Materials));
        return Row;
    }

    bool SameExcept(const FComponentObservation& Other, bool bAllowVisibility,
        bool bAllowPhysics, const TArray<int32>& AllowedSlots) const
    {
        if (MeshPath != Other.MeshPath || Instances != Other.Instances || Collision != Other.Collision
            || bHidden != Other.bHidden || bOwnerHidden != Other.bOwnerHidden || bMainPass != Other.bMainPass
            || bRegistered != Other.bRegistered || (!bAllowVisibility && bVisible != Other.bVisible)
            || (!bAllowPhysics && bSimulating != Other.bSimulating) || Materials.Num() != Other.Materials.Num())
        {
            return false;
        }
        for (int32 Index = 0; Index < Materials.Num(); ++Index)
        {
            if (!AllowedSlots.Contains(Index) && Materials[Index] != Other.Materials[Index]) { return false; }
        }
        return true;
    }
};

struct FWorldObservation
{
    TMap<FString, FComponentObservation> Components;
    FString ProviderPath;
    TArray<FWaterSurfaceSample> WaterSamples;
    bool bMPCPresent = false;
    bool bAmplitudePresent = false;
    float Amplitude = 0.0f;

    FJson WaterJson() const
    {
        FJson Row = MakeShared<FJsonObject>();
        Row->SetStringField(TEXT("provider"), ProviderPath);
        Row->SetBoolField(TEXT("mpc_present"), bMPCPresent);
        Row->SetBoolField(TEXT("wave_amplitude_present"), bAmplitudePresent);
        if (bAmplitudePresent) { Row->SetNumberField(TEXT("wave_amplitude"), Amplitude); }
        TArray<TSharedPtr<FJsonValue>> Samples;
        for (const FWaterSurfaceSample& Sample : WaterSamples)
        {
            FJson Point = MakeShared<FJsonObject>();
            Point->SetNumberField(TEXT("z_cm"), Sample.Z);
            Point->SetStringField(TEXT("normal"), Sample.Normal.ToString());
            Point->SetStringField(TEXT("velocity_cm_s"), Sample.Velocity.ToString());
            Samples.Add(MakeShared<FJsonValueObject>(Point));
        }
        Row->SetArrayField(TEXT("samples"), Samples);
        return Row;
    }
};

FWorldObservation Observe(UWorld& World, UMaterialParameterCollection* MPC)
{
    FWorldObservation Out;
    for (TActorIterator<AActor> It(&World); It; ++It)
    {
        TArray<UPrimitiveComponent*> Components;
        It->GetComponents(Components);
        for (UPrimitiveComponent* Component : Components)
        {
            if (!IsValid(Component)) { continue; }
            FComponentObservation Row;
            Row.Component = Component;
            Row.Path = Component->GetPathName();
            Row.bVisible = Component->GetVisibleFlag();
            Row.bHidden = Component->bHiddenInGame;
            Row.bOwnerHidden = It->IsHidden();
            Row.bMainPass = Component->bRenderInMainPass;
            Row.bRegistered = Component->IsRegistered();
            Row.bSimulating = Component->IsSimulatingPhysics();
            Row.Collision = static_cast<int32>(Component->GetCollisionEnabled());
            if (const UStaticMeshComponent* Mesh = Cast<UStaticMeshComponent>(Component))
            {
                if (Mesh->GetStaticMesh()) { Row.MeshPath = Mesh->GetStaticMesh()->GetPathName(); }
            }
            if (const UInstancedStaticMeshComponent* ISM = Cast<UInstancedStaticMeshComponent>(Component))
            {
                Row.Instances = ISM->GetInstanceCount();
            }
            for (int32 Slot = 0; Slot < Component->GetNumMaterials(); ++Slot)
            {
                UMaterialInterface* Material = Component->GetMaterial(Slot);
                Row.Materials.Add(Material ? Material->GetPathName() : FString());
            }
            Out.Components.Add(Row.Path, MoveTemp(Row));
        }
    }
    const UWaterSurfaceSubsystem* Water = World.GetSubsystem<UWaterSurfaceSubsystem>();
    const IWaterSurfaceProvider* Provider = Water ? Water->GetProvider() : nullptr;
    const UObject* ProviderObject = Provider ? Cast<UObject>(Provider) : nullptr;
    Out.ProviderPath = ProviderObject ? ProviderObject->GetPathName() : FString();
    if (Provider)
    {
        for (const FVector2D Point : {FVector2D(0.0, 0.0), FVector2D(1000.0, -500.0), FVector2D(-5000.0, 2500.0)})
        {
            // A fixed sample time makes an immediate before/after provider comparison meaningful.
            Out.WaterSamples.Add(Provider->SampleSurface(Point, 0.0));
        }
    }
    if (MPC)
    {
        if (UMaterialParameterCollectionInstance* Instance = World.GetParameterCollectionInstance(MPC))
        {
            Out.bMPCPresent = true;
            Out.bAmplitudePresent = Instance->GetScalarParameterValue(TEXT("WaveAmplitude"), Out.Amplitude);
        }
    }
    return Out;
}

bool SameWater(const FWorldObservation& Before, const FWorldObservation& After)
{
    if (Before.ProviderPath != After.ProviderPath || Before.bMPCPresent != After.bMPCPresent
        || Before.bAmplitudePresent != After.bAmplitudePresent || Before.Amplitude != After.Amplitude
        || Before.WaterSamples.Num() != After.WaterSamples.Num()) { return false; }
    for (int32 Index = 0; Index < Before.WaterSamples.Num(); ++Index)
    {
        const FWaterSurfaceSample& A = Before.WaterSamples[Index];
        const FWaterSurfaceSample& B = After.WaterSamples[Index];
        if (A.Z != B.Z || A.Normal != B.Normal || A.Velocity != B.Velocity) { return false; }
    }
    return true;
}
}

bool SeaplaneNullModes::ParseConfigJson(const FString& Json, FSeaplaneNullModeConfig& Out, FString& Error)
{
    Out = FSeaplaneNullModeConfig();
    Error.Reset();
    TSharedPtr<FJsonObject> Parsed;
    if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json), Parsed) || !Parsed.IsValid())
    {
        Error = TEXT("invalid null-mode JSON"); return false;
    }
    const FJson Root = Parsed.ToSharedRef();
    double Schema = 0.0;
    if (!Root->TryGetNumberField(TEXT("schema_version"), Schema) || Schema != 1.0
        || !Root->TryGetStringField(TEXT("mode"), Out.ModeName))
    {
        Error = TEXT("schema_version=1 and explicit mode are required"); return false;
    }
    const TMap<FString, ESeaplaneNullMode> Modes = {
        {TEXT("disabled"), ESeaplaneNullMode::Disabled}, {TEXT("water_hidden"), ESeaplaneNullMode::WaterHidden},
        {TEXT("vegetation_hidden"), ESeaplaneNullMode::VegetationHidden}, {TEXT("rock_unlit"), ESeaplaneNullMode::RockUnlit},
        {TEXT("flat_water"), ESeaplaneNullMode::FlatWater}, {TEXT("physics_kinematic"), ESeaplaneNullMode::PhysicsKinematic}};
    const ESeaplaneNullMode* Mode = Modes.Find(Out.ModeName);
    if (!Mode) { Error = TEXT("unknown null mode"); return false; }
    Out.Mode = *Mode;
    if (!Root->TryGetStringField(TEXT("expected_map"), Out.ExpectedMap)
        || !Out.ExpectedMap.StartsWith(TEXT("/Game/")) || !FPackageName::IsValidLongPackageName(Out.ExpectedMap))
    {
        Error = TEXT("expected_map must be an exact /Game package path"); return false;
    }
    if (!ReadCount(Root, TEXT("expected_components"), Out.ExpectedComponents, Error)
        || !ReadCount(Root, TEXT("expected_instances"), Out.ExpectedInstances, Error)) { return false; }
    const bool bVegetation = Out.Mode == ESeaplaneNullMode::VegetationHidden;
    const bool bMaterials = Out.Mode == ESeaplaneNullMode::WaterHidden || Out.Mode == ESeaplaneNullMode::RockUnlit
        || Out.Mode == ESeaplaneNullMode::FlatWater;
    if (!ReadPaths(Root, TEXT("material_paths"), bMaterials, Out.MaterialPaths, Error)
        || !ReadPaths(Root, TEXT("mesh_paths"), bVegetation, Out.MeshPaths, Error)) { return false; }
    if ((!bMaterials && !Out.MaterialPaths.IsEmpty()) || (!bVegetation && !Out.MeshPaths.IsEmpty()))
    {
        Error = TEXT("scope arrays for another mode must be empty"); return false;
    }
    for (const FString& Mesh : Out.MeshPaths)
    {
        if (Mesh.Contains(TEXT("ShoreRock"), ESearchCase::IgnoreCase) || Mesh.Contains(TEXT("driftwood"), ESearchCase::IgnoreCase))
        {
            Error = TEXT("vegetation scope must exclude shore rocks and driftwood"); return false;
        }
    }
    if ((Out.Mode == ESeaplaneNullMode::Disabled && (Out.ExpectedComponents != 0 || Out.ExpectedInstances != 0))
        || (Out.Mode != ESeaplaneNullMode::Disabled && Out.ExpectedComponents <= 0)
        || (bVegetation ? Out.ExpectedInstances <= 0 : Out.ExpectedInstances != 0))
    {
        Error = TEXT("disabled requires zero counts; active modes require nonempty exact scope; only vegetation counts instances");
        return false;
    }
    if (Out.Mode == ESeaplaneNullMode::RockUnlit || Out.Mode == ESeaplaneNullMode::FlatWater)
    {
        if (!Root->TryGetStringField(TEXT("replacement_material"), Out.ReplacementMaterial)
            || !ObjectPath(Out.ReplacementMaterial) || Out.MaterialPaths.Contains(Out.ReplacementMaterial))
        {
            Error = TEXT("replacement_material must be a different exact /Game UObject path"); return false;
        }
    }
    if (Out.Mode == ESeaplaneNullMode::FlatWater)
    {
        double Level = 0.0;
        if (!Root->TryGetStringField(TEXT("water_mpc"), Out.WaterMPC) || !ObjectPath(Out.WaterMPC)
            || !Root->TryGetNumberField(TEXT("sea_level_cm"), Level) || !FMath::IsFinite(Level)
            || Level != 0.0)
        {
            Error = TEXT("flat_water requires water_mpc and the authored sea_level_cm=0; displaced water is unsupported"); return false;
        }
        Out.SeaLevelCm = static_cast<float>(Level);
    }
    return true;
}

bool SeaplaneNullModes::VerifyConfigHash(const TArray<uint8>& Bytes, const FString& ExpectedHash,
    FString& ActualHash, FString& Error)
{
    ActualHash.Reset();
    Error.Reset();
    if (ExpectedHash.Len() != SHA256_DIGEST_LENGTH * 2)
    {
        Error = TEXT("config hash must contain 64 hexadecimal characters"); return false;
    }
    for (const TCHAR Character : ExpectedHash)
    {
        if (!FChar::IsHexDigit(Character)) { Error = TEXT("config hash is not hexadecimal"); return false; }
    }
    uint8 Digest[SHA256_DIGEST_LENGTH];
    if (!SHA256(Bytes.GetData(), static_cast<size_t>(Bytes.Num()), Digest))
    {
        Error = TEXT("SHA256 calculation failed"); return false;
    }
    ActualHash = BytesToHex(Digest, SHA256_DIGEST_LENGTH).ToLower();
    if (!ActualHash.Equals(ExpectedHash, ESearchCase::IgnoreCase))
    {
        Error = TEXT("config SHA256 does not match the launch request"); return false;
    }
    return true;
}

bool SeaplaneNullModes::ValidateRunId(const FString& RunId)
{
    if (RunId.IsEmpty() || RunId.Len() > 80) { return false; }
    for (const TCHAR C : RunId)
    {
        if (!((C >= 'a' && C <= 'z') || (C >= 'A' && C <= 'Z') || (C >= '0' && C <= '9') || C == '-' || C == '_'))
        {
            return false;
        }
    }
    return true;
}

bool SeaplaneNullModes::ValidateScopeCounts(const FSeaplaneNullModeConfig& Config,
    int32 Components, int32 Instances, FString& Error)
{
    if (Components != Config.ExpectedComponents || Instances != Config.ExpectedInstances
        || (Config.Mode != ESeaplaneNullMode::Disabled && Components <= 0))
    {
        Error = FString::Printf(TEXT("scope mismatch: components=%d/%d instances=%d/%d"),
            Components, Config.ExpectedComponents, Instances, Config.ExpectedInstances);
        return false;
    }
    return true;
}

bool SeaplaneNullModes::MatchesScope(const FSeaplaneNullModeConfig& Config,
    const FString& MeshPath, const TArray<FString>& MaterialPaths)
{
    if (Config.Mode == ESeaplaneNullMode::VegetationHidden) { return Config.MeshPaths.Contains(MeshPath); }
    if (Config.Mode == ESeaplaneNullMode::WaterHidden || Config.Mode == ESeaplaneNullMode::RockUnlit
        || Config.Mode == ESeaplaneNullMode::FlatWater)
    {
        for (const FString& Path : MaterialPaths) { if (Config.MaterialPaths.Contains(Path)) { return true; } }
    }
    return false;
}

struct FSeaplaneNullRuntimeState
{
    FSeaplaneNullModeConfig Config;
    FString RunId;
    FString Hash;
    FString ConfigPath;
    FString Error;
    bool bStarted = false;
    bool bAcknowledged = false;
    int32 AppliedInstances = 0;
    int32 Comparisons = 0;
    int32 UnselectedComparisons = 0;
    int32 OutOfScopeChanges = 0;
    int32 ComparisonBatches = 0;
    TMap<FString, TWeakObjectPtr<UPrimitiveComponent>> Applied;
    TStrongObjectPtr<UMaterialParameterCollection> MPC;
    TSharedPtr<FJsonObject> WaterBefore;
    TSharedPtr<FJsonObject> WaterAfter;
    FTimerHandle PhysicsTimer;
};

namespace
{
void AddIdentity(const FSeaplaneNullRuntimeState& State, const FJson& Row)
{
    Row->SetNumberField(TEXT("schema_version"), 1);
    Row->SetStringField(TEXT("mode"), State.Config.ModeName);
    Row->SetStringField(TEXT("run_id"), State.RunId);
    Row->SetStringField(TEXT("config_sha256"), State.Hash);
}

bool CompareWorlds(FSeaplaneNullRuntimeState& State, const FWorldObservation& Before,
    const FWorldObservation& After, const TMap<FString, TArray<int32>>& Selected)
{
    const bool bHide = State.Config.Mode == ESeaplaneNullMode::WaterHidden || State.Config.Mode == ESeaplaneNullMode::VegetationHidden;
    const bool bPhysics = State.Config.Mode == ESeaplaneNullMode::PhysicsKinematic;
    bool bExpectedEffects = true;
    ++State.ComparisonBatches;
    State.WaterBefore = Before.WaterJson();
    State.WaterAfter = After.WaterJson();
    TArray<FString> Paths;
    Before.Components.GenerateKeyArray(Paths);
    Paths.Sort();
    for (const FString& Path : Paths)
    {
        ++State.Comparisons;
        const FComponentObservation& A = Before.Components[Path];
        const FComponentObservation* B = After.Components.Find(Path);
        const TArray<int32>* Slots = Selected.Find(Path);
        const TArray<int32> Empty;
        if (!Slots) { ++State.UnselectedComparisons; }
        if (!B || !A.SameExcept(*B, Slots && bHide, Slots && bPhysics, Slots ? *Slots : Empty))
        {
            ++State.OutOfScopeChanges;
            UE_LOG(LogSeaplaneNullModes, Error, TEXT("SEAPLANE_NULL_OUT_OF_SCOPE component=%s"), *Path);
        }
        if (!Slots || !B) { continue; }
        if ((bHide && (B->bVisible || !A.bVisible)) || (bPhysics && (B->bSimulating || !A.bSimulating)))
        {
            bExpectedEffects = false;
        }
        if (!bHide && !bPhysics)
        {
            for (const int32 Slot : *Slots)
            {
                if (!B->Materials.IsValidIndex(Slot) || B->Materials[Slot] != State.Config.ReplacementMaterial)
                {
                    bExpectedEffects = false;
                }
            }
        }
        FJson Record = MakeShared<FJsonObject>();
        AddIdentity(State, Record);
        Record->SetStringField(TEXT("component"), Path);
        TArray<TSharedPtr<FJsonValue>> SlotValues;
        for (const int32 Slot : *Slots) { SlotValues.Add(MakeShared<FJsonValueNumber>(Slot)); }
        Record->SetArrayField(TEXT("selected_material_slots"), SlotValues);
        Record->SetObjectField(TEXT("before"), A.Json());
        Record->SetObjectField(TEXT("after"), B->Json());
        UE_LOG(LogSeaplaneNullModes, Log, TEXT("SEAPLANE_NULL_COMPONENT %s"), *JsonLine(Record));
        State.Applied.Add(Path, B->Component);
        if (State.Config.Mode == ESeaplaneNullMode::VegetationHidden) { State.AppliedInstances += B->Instances; }
    }
    for (const auto& Pair : After.Components)
    {
        if (!Before.Components.Contains(Pair.Key)) { ++State.OutOfScopeChanges; }
    }
    if (State.Config.Mode != ESeaplaneNullMode::FlatWater && !SameWater(Before, After)) { ++State.OutOfScopeChanges; }
    return bExpectedEffects && State.OutOfScopeChanges == 0;
}
}

USeaplaneNullModeSubsystem::USeaplaneNullModeSubsystem() = default;
USeaplaneNullModeSubsystem::~USeaplaneNullModeSubsystem() = default;

bool USeaplaneNullModeSubsystem::DoesSupportWorldType(EWorldType::Type WorldType) const
{
    return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

void USeaplaneNullModeSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
    Super::Initialize(Collection);
    Collection.InitializeDependency<UWaterSurfaceSubsystem>();
    State = MakeShared<FSeaplaneNullRuntimeState>();
    FString ExpectedHash;
    const bool bConfig = FParse::Value(FCommandLine::Get(), TEXT("SeaplaneNullConfig="), State->ConfigPath);
    const bool bRunId = FParse::Value(FCommandLine::Get(), TEXT("SeaplaneNullRunId="), State->RunId);
    const bool bHash = FParse::Value(FCommandLine::Get(), TEXT("SeaplaneNullConfigHash="), ExpectedHash);
    if (!bConfig && !bRunId && !bHash && !FString(FCommandLine::Get()).Contains(TEXT("SeaplaneNull"))) { return; }
    if (!bConfig || !bRunId || !bHash || !SeaplaneNullModes::ValidateRunId(State->RunId)
        || State->ConfigPath.IsEmpty() || FPaths::IsRelative(State->ConfigPath))
    {
        State->Error = TEXT("null diagnostics require absolute config path, safe run ID and exact SHA256"); return;
    }
    TArray<uint8> Bytes;
    if (!FFileHelper::LoadFileToArray(Bytes, *State->ConfigPath) || Bytes.IsEmpty() || Bytes.Num() > 4 * 1024 * 1024)
    {
        State->Error = TEXT("null config missing, empty or larger than 4 MiB"); return;
    }
    if (!SeaplaneNullModes::VerifyConfigHash(Bytes, ExpectedHash, State->Hash, State->Error)) { return; }
    FString Json;
    FFileHelper::BufferToString(Json, Bytes.GetData(), Bytes.Num());
    SeaplaneNullModes::ParseConfigJson(Json, State->Config, State->Error);
}

void USeaplaneNullModeSubsystem::Deinitialize()
{
    if (State && GetWorld()) { GetWorld()->GetTimerManager().ClearTimer(State->PhysicsTimer); }
    State.Reset();
    Super::Deinitialize();
}

void USeaplaneNullModeSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
    Super::OnWorldBeginPlay(InWorld);
    State->bStarted = true;
    if (!State->Error.IsEmpty()) { Acknowledge(State->Error); return; }
    const FString Map = UWorld::RemovePIEPrefix(InWorld.GetOutermost()->GetName());
    if (!State->Config.ExpectedMap.IsEmpty() && Map != State->Config.ExpectedMap)
    {
        Acknowledge(TEXT("loaded map does not equal expected_map")); return;
    }
    State->MPC.Reset(FindObject<UMaterialParameterCollection>(nullptr, DefaultWaterMPC));
    if (State->Config.Mode == ESeaplaneNullMode::PhysicsKinematic)
    {
        // Pawn creation can occur after this callback. Its BeginPlay hook applies the same
        // operation; the first game tick closes the non-vacuous scope check.
        for (TActorIterator<ASeaplaneAircraft> It(&InWorld); It; ++It) { ApplyToAircraft(**It); }
        if (!State->bAcknowledged)
        {
            State->PhysicsTimer = InWorld.GetTimerManager().SetTimerForNextTick(this, &USeaplaneNullModeSubsystem::FinishPhysicsMode);
        }
        return;
    }
    ApplyVisualMode();
}

void USeaplaneNullModeSubsystem::ApplyVisualMode()
{
    UWorld& World = *GetWorld();
    const FSeaplaneNullModeConfig& Config = State->Config;
    UMaterialInterface* Replacement = nullptr;
    UMaterialParameterCollectionInstance* MPCInstance = nullptr;
    if (Config.Mode == ESeaplaneNullMode::RockUnlit || Config.Mode == ESeaplaneNullMode::FlatWater)
    {
        Replacement = LoadObject<UMaterialInterface>(nullptr, *Config.ReplacementMaterial);
        if (!Replacement || Replacement->GetPathName() != Config.ReplacementMaterial)
        {
            Acknowledge(TEXT("exact diagnostic replacement material is unavailable")); return;
        }
        if (Config.Mode == ESeaplaneNullMode::RockUnlit && !Replacement->GetShadingModels().HasShadingModel(MSM_Unlit))
        {
            Acknowledge(TEXT("rock diagnostic replacement is not unlit")); return;
        }
    }
    if (Config.Mode == ESeaplaneNullMode::FlatWater)
    {
        State->MPC.Reset(LoadObject<UMaterialParameterCollection>(nullptr, *Config.WaterMPC));
        MPCInstance = State->MPC.IsValid() ? World.GetParameterCollectionInstance(State->MPC.Get()) : nullptr;
        float CurrentAmplitude = 0.0f;
        if (!MPCInstance || !MPCInstance->GetScalarParameterValue(TEXT("WaveAmplitude"), CurrentAmplitude))
        {
            Acknowledge(TEXT("flat-water MPC WaveAmplitude is unavailable")); return;
        }
    }
    const FWorldObservation Before = Observe(World, State->MPC.Get());
    TMap<FString, TArray<int32>> Selected;
    TSet<FString> SeenMaterials;
    TSet<FString> SeenMeshes;
    int32 Instances = 0;
    for (const auto& Pair : Before.Components)
    {
        const FComponentObservation& Row = Pair.Value;
        if (!Row.IsRendered() || !SeaplaneNullModes::MatchesScope(Config, Row.MeshPath, Row.Materials)) { continue; }
        if (Config.Mode == ESeaplaneNullMode::VegetationHidden)
        {
            if (!Cast<UInstancedStaticMeshComponent>(Row.Component.Get()) || Row.Instances <= 0)
            {
                Acknowledge(TEXT("vegetation scope includes a non-instanced or empty component")); return;
            }
            Instances += Row.Instances;
            SeenMeshes.Add(Row.MeshPath);
        }
        TArray<int32> Slots;
        for (int32 Index = 0; Index < Row.Materials.Num(); ++Index)
        {
            if (Config.MaterialPaths.Contains(Row.Materials[Index]))
            {
                SeenMaterials.Add(Row.Materials[Index]);
                if (Replacement) { Slots.Add(Index); }
            }
            else if (Config.Mode == ESeaplaneNullMode::WaterHidden && !Row.Materials[Index].IsEmpty())
            {
                Acknowledge(TEXT("water hiding would hide an out-of-scope material slot")); return;
            }
        }
        Selected.Add(Pair.Key, MoveTemp(Slots));
    }
    FString Error;
    if (!SeaplaneNullModes::ValidateScopeCounts(Config, Selected.Num(), Instances, Error)) { Acknowledge(Error); return; }
    if (SeenMaterials.Num() != Config.MaterialPaths.Num() || SeenMeshes.Num() != Config.MeshPaths.Num())
    {
        Acknowledge(TEXT("one or more configured exact scope paths has no rendered consumer")); return;
    }
    for (const auto& Pair : Selected)
    {
        UPrimitiveComponent* Component = Before.Components[Pair.Key].Component.Get();
        if (Config.Mode == ESeaplaneNullMode::WaterHidden || Config.Mode == ESeaplaneNullMode::VegetationHidden)
        {
            Component->SetVisibility(false, false);
        }
        else
        {
            for (const int32 Slot : Pair.Value) { Component->SetMaterial(Slot, Replacement); }
        }
    }
    if (Config.Mode == ESeaplaneNullMode::FlatWater)
    {
        UWaterSurfaceSubsystem* Water = World.GetSubsystem<UWaterSurfaceSubsystem>();
        UFlatWaterProvider* Provider = NewObject<UFlatWaterProvider>(Water, TEXT("DiagnosticFlatWater"));
        Provider->SeaLevelCm = Config.SeaLevelCm;
        Water->SetProvider(Provider);
        if (!MPCInstance->SetScalarParameterValue(TEXT("WaveAmplitude"), 0.0f))
        {
            Acknowledge(TEXT("flat-water WaveAmplitude override failed")); return;
        }
    }
    const FWorldObservation After = Observe(World, State->MPC.Get());
    if (!CompareWorlds(*State, Before, After, Selected))
    {
        Acknowledge(TEXT("null effect readback failed or out-of-scope state changed")); return;
    }
    if (Config.Mode == ESeaplaneNullMode::FlatWater)
    {
        const UWaterSurfaceSubsystem* Water = World.GetSubsystem<UWaterSurfaceSubsystem>();
        const UObject* Provider = Cast<UObject>(Water->GetProvider());
        bool bFlat = Provider && Provider->IsA<UFlatWaterProvider>() && After.bAmplitudePresent && After.Amplitude == 0.0f;
        for (const FWaterSurfaceSample& Sample : After.WaterSamples)
        {
            bFlat &= Sample.Z == Config.SeaLevelCm && Sample.Normal == FVector::UpVector && Sample.Velocity == FVector::ZeroVector;
        }
        if (!bFlat || After.WaterSamples.Num() != 3) { Acknowledge(TEXT("flat-water provider/MPC readback failed")); return; }
    }
    Acknowledge();
}

void USeaplaneNullModeSubsystem::ApplyToAircraft(ASeaplaneAircraft& Aircraft)
{
    if (!State || !State->bStarted || !State->Error.IsEmpty()
        || State->Config.Mode != ESeaplaneNullMode::PhysicsKinematic) { return; }
    UBoxComponent* Body = Aircraft.GetPhysicsBody();
    if (!Body || !Body->IsRegistered()) { Acknowledge(TEXT("aircraft physics body is unavailable")); return; }
    const FString Path = Body->GetPathName();
    if (State->Applied.Contains(Path)) { return; }
    if (State->bAcknowledged)
    {
        // Keep an explicitly diagnostic late spawn kinematic, but invalidate the earlier
        // fixed-scope proof. Launchers reject this marker and the extra component record.
        const FWorldObservation Before = Observe(*GetWorld(), State->MPC.Get());
        Body->SetSimulatePhysics(false);
        const FWorldObservation After = Observe(*GetWorld(), State->MPC.Get());
        TMap<FString, TArray<int32>> Selected;
        Selected.Add(Path, TArray<int32>());
        CompareWorlds(*State, Before, After, Selected);
        State->Error = TEXT("an extra aircraft appeared after the fixed physics scope acknowledgment");
        UE_LOG(LogSeaplaneNullModes, Error, TEXT("SEAPLANE_NULL_FAILED %s"), *State->Error);
        return;
    }
    if (State->Applied.Num() >= State->Config.ExpectedComponents || !Body->IsSimulatingPhysics())
    {
        Acknowledge(TEXT("physics scope is extra or already non-simulating")); return;
    }
    const FWorldObservation Before = Observe(*GetWorld(), State->MPC.Get());
    if (!Before.Components.Contains(Path)) { Acknowledge(TEXT("aircraft body absent from world inventory")); return; }
    Body->SetSimulatePhysics(false);
    const FWorldObservation After = Observe(*GetWorld(), State->MPC.Get());
    TMap<FString, TArray<int32>> Selected;
    Selected.Add(Path, TArray<int32>());
    if (!CompareWorlds(*State, Before, After, Selected))
    {
        Acknowledge(TEXT("kinematic body readback failed or out-of-scope state changed"));
    }
}

void USeaplaneNullModeSubsystem::FinishPhysicsMode()
{
    if (State->bAcknowledged) { return; }
    for (const auto& Pair : State->Applied)
    {
        if (!Pair.Value.IsValid() || Pair.Value->IsSimulatingPhysics())
        {
            Acknowledge(TEXT("kinematic state did not persist to the first game tick")); return;
        }
    }
    Acknowledge();
}

void USeaplaneNullModeSubsystem::Acknowledge(const FString& Error)
{
    if (!State || State->bAcknowledged) { return; }
    State->bAcknowledged = true;
    if (!Error.IsEmpty()) { State->Error = Error; }
    FString ScopeError;
    if (State->Error.IsEmpty() && !SeaplaneNullModes::ValidateScopeCounts(State->Config, State->Applied.Num(), State->AppliedInstances, ScopeError))
    {
        State->Error = ScopeError;
    }
    if (State->Error.IsEmpty() && State->ComparisonBatches == 0) { State->Error = TEXT("no before/after scope comparison was completed"); }
    FJson Ack = MakeShared<FJsonObject>();
    AddIdentity(*State, Ack);
    Ack->SetStringField(TEXT("map"), UWorld::RemovePIEPrefix(GetWorld()->GetOutermost()->GetName()));
    Ack->SetStringField(TEXT("status"), State->Error.IsEmpty() ? TEXT("PASS") : TEXT("FAIL"));
    Ack->SetStringField(TEXT("error"), State->Error);
    Ack->SetBoolField(TEXT("acceptance_eligible"), State->ConfigPath.IsEmpty()
        && State->Config.Mode == ESeaplaneNullMode::Disabled && State->Error.IsEmpty());
    Ack->SetNumberField(TEXT("expected_components"), State->Config.ExpectedComponents);
    Ack->SetNumberField(TEXT("applied_components"), State->Applied.Num());
    Ack->SetNumberField(TEXT("component_records"), State->Applied.Num());
    Ack->SetNumberField(TEXT("expected_instances"), State->Config.ExpectedInstances);
    Ack->SetNumberField(TEXT("applied_instances"), State->AppliedInstances);
    Ack->SetNumberField(TEXT("comparison_batches"), State->ComparisonBatches);
    Ack->SetNumberField(TEXT("component_comparisons"), State->Comparisons);
    Ack->SetNumberField(TEXT("unselected_component_comparisons"), State->UnselectedComparisons);
    // -1 is unavailable, never a fabricated zero after a preflight failure.
    Ack->SetNumberField(TEXT("out_of_scope_changes"), State->ComparisonBatches ? State->OutOfScopeChanges : -1);
    Ack->SetStringField(TEXT("observable_fields"), TEXT("visible,hidden_in_game,owner_hidden,render_in_main_pass,registered,collision_enabled,simulating_physics,mesh_path,instance_count,material_paths,provider_identity,three_fixed_time_provider_samples,mpc_wave_amplitude"));
    if (State->WaterBefore) { Ack->SetObjectField(TEXT("water_before"), State->WaterBefore.ToSharedRef()); }
    if (State->WaterAfter) { Ack->SetObjectField(TEXT("water_after"), State->WaterAfter.ToSharedRef()); }
    UE_LOG(LogSeaplaneNullModes, Log, TEXT("SEAPLANE_NULL_ACK %s"), *JsonLine(Ack));
    if (!State->Error.IsEmpty()) { UE_LOG(LogSeaplaneNullModes, Error, TEXT("SEAPLANE_NULL_FAILED %s"), *State->Error); }
}
