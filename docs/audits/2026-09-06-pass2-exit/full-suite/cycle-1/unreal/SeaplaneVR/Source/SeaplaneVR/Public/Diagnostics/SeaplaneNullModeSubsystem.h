#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "SeaplaneNullModeSubsystem.generated.h"

class ASeaplaneAircraft;
struct FSeaplaneNullRuntimeState;

// Launch-owned diagnostics only. A normal launch has Disabled and performs no mutations.
enum class ESeaplaneNullMode : uint8
{
    Disabled, WaterHidden, VegetationHidden, RockUnlit, FlatWater, PhysicsKinematic
};

struct SEAPLANEVR_API FSeaplaneNullModeConfig
{
    ESeaplaneNullMode Mode = ESeaplaneNullMode::Disabled;
    FString ModeName = TEXT("disabled");
    FString ExpectedMap;
    int32 ExpectedComponents = 0;
    int32 ExpectedInstances = 0;
    TArray<FString> MaterialPaths;
    TArray<FString> MeshPaths;
    FString ReplacementMaterial;
    FString WaterMPC;
    float SeaLevelCm = 0.0f;
};

// These pure contract helpers are shared with the focused automation tests.
namespace SeaplaneNullModes
{
    SEAPLANEVR_API bool ParseConfigJson(const FString& Json, FSeaplaneNullModeConfig& Out, FString& Error);
    SEAPLANEVR_API bool VerifyConfigHash(const TArray<uint8>& Bytes, const FString& ExpectedHash,
        FString& ActualHash, FString& Error);
    SEAPLANEVR_API bool ValidateRunId(const FString& RunId);
    SEAPLANEVR_API bool ValidateScopeCounts(const FSeaplaneNullModeConfig& Config,
        int32 Components, int32 Instances, FString& Error);
    SEAPLANEVR_API bool MatchesScope(const FSeaplaneNullModeConfig& Config,
        const FString& MeshPath, const TArray<FString>& MaterialPaths);
}

/** Transient single-mode diagnostics for game/PIE worlds, including the inert capture mode.
 * CLI: -SeaplaneNullConfig=<absolute JSON> -SeaplaneNullRunId=<id>
 *      -SeaplaneNullConfigHash=<SHA256 of exact file bytes>
 * No asset is saved. Configuration/effect failures emit a bound FAIL acknowledgment.
 */
UCLASS()
class SEAPLANEVR_API USeaplaneNullModeSubsystem : public UWorldSubsystem
{
    GENERATED_BODY()

public:
    USeaplaneNullModeSubsystem();
    virtual ~USeaplaneNullModeSubsystem() override;
    virtual void Initialize(FSubsystemCollectionBase& Collection) override;
    virtual void Deinitialize() override;
    virtual void OnWorldBeginPlay(UWorld& InWorld) override;

    // Called after the aircraft configures its body, before its first physics tick.
    void ApplyToAircraft(ASeaplaneAircraft& Aircraft);

protected:
    virtual bool DoesSupportWorldType(EWorldType::Type WorldType) const override;

private:
    // Shared control-block deletion is instantiated in the .cpp where State is complete.
    // Unreal's generated vtable-helper constructor also needs a valid member destructor.
    TSharedPtr<FSeaplaneNullRuntimeState> State;
    void ApplyVisualMode();
    void FinishPhysicsMode();
    void Acknowledge(const FString& Error = FString());
};
