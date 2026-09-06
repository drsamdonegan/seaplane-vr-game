#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "Water/WaterSurfaceProvider.h"
#include "Water/SeaplaneWaterClock.h"
#include "Water/WaveRenderSnapshot.h"
#include "WaterSurfaceSubsystem.generated.h"

class UGeneratedWaterProvider;
class UMaterialParameterCollection;

// The one place the world's water surface is looked up. Defaults to the flat provider; a
// Gerstner provider (or anything implementing IWaterSurfaceProvider) is installed with
// SetProvider. Callers never hold the provider -- they ask the subsystem each time, so a swap
// mid-session (a null test with flat water, say) reaches every hull and every material at once.
UCLASS()
class SEAPLANEVR_API UWaterSurfaceSubsystem : public UWorldSubsystem
{
    GENERATED_BODY()

public:
    virtual void Initialize(FSubsystemCollectionBase& Collection) override;

    const IWaterSurfaceProvider* GetProvider() const;

    // Read the active object, not a similarly named inactive/default provider.
    // Editor fixtures and client diagnostics use this without changing selection.
    UFUNCTION(BlueprintPure, Category = "Water")
    UObject* GetActiveProviderObject() const { return ProviderObject.Get(); }

    // ProviderObject must implement IWaterSurfaceProvider; anything else is refused and logged.
    void SetProvider(UObject* InProviderObject);

    // Convenience: sample at the world's current time.
    FWaterSurfaceSample Sample(const FVector2D& XYcm) const;

    // Explicit -SeaplaneWaveV1 plus a root-authored versioned MPC are required.
    // Prepare while physics is retired; then copy/register the pure snapshot.
    // The provider/material become active only at the first completed publication.
    bool PrepareWaveV1Run(const SeaplaneWaterWaves::FWaterWaveSnapshot& Source,
        uint64 BodyGeneration, uint64 Epoch, double ExplicitRunOriginSeconds,
        UMaterialParameterCollection* Collection, FString& Error);
    bool BuildPhysicsSnapshot(SeaplaneWaterWaves::FWaterWaveSnapshot& Out, FString& Error) const;
    bool PublishCompletedWaveStep(const SeaplaneWaterSync::FCompletedPhysicsStep& Step,
        double AnchorWorldXM, double AnchorWorldYM, FString& Error);
    bool EndWaveV1Run(bool bRetirementFenceObserved, FString& Error);
    const SeaplaneWaterSync::FWaterClock& GetWaveClockOnGameThread() const { check(IsInGameThread()); return WaveClock; }

private:
    UPROPERTY()
    TObjectPtr<UObject> ProviderObject;
    UPROPERTY()
    TObjectPtr<UGeneratedWaterProvider> PreparedWaveProvider;
    UPROPERTY()
    TObjectPtr<UMaterialParameterCollection> WaveCollection;
    SeaplaneWaterSync::FWaterClock WaveClock{};
    bool bWaveV1Requested=false;
    float FlatSeaLevelBeforeWaveCm=0;
};
