#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "SeaplaneIslandAudioSubsystem.generated.h"

class UAudioComponent;
class USeaplaneEngineSynthComponent;
class ASeaplaneJourneyAircraft;

// Presentation only: observes the listener and completed engine telemetry.
// Automatically enabled on the production island; no saved map/physics edits.
UCLASS(Config=Game)
class SEAPLANEVR_API USeaplaneIslandAudioSubsystem : public UTickableWorldSubsystem
{
    GENERATED_BODY()
public:
    virtual bool DoesSupportWorldType(EWorldType::Type Type) const override;
    virtual void OnWorldBeginPlay(UWorld& InWorld) override;
    virtual void Tick(float DeltaTime) override;
    virtual TStatId GetStatId() const override;
    virtual void Deinitialize() override;

    UPROPERTY(Config) bool bEnabled = true;
    UPROPERTY(Config) TArray<FString> Maps;
    // Independent edge pairs sampled from the accepted beach's waterline.
    UPROPERTY(Config) TArray<FVector> ShoreSegments;
    UPROPERTY(Config) float WavesVolume = .28f;
    UPROPERTY(Config) float BreezeVolume = .09f;
    UPROPERTY(Config) float LeavesVolume = .45f;
    UPROPERTY(Config) float BirdVolume = .45f;
    UPROPERTY(Config) float EngineVolume = .65f;
    // 0 = clean; 1 = worn cylinder/valvetrain character. Does not affect physics.
    UPROPERTY(Config) float EngineWear = .65f;
    UPROPERTY(Config) float ShoreRangeCm = 5500;
    UPROPERTY(Config) float TreeRangeCm = 2800;
    UPROPERTY(Config) float BirdRangeCm = 6500;
    UPROPERTY(Config) float BreezeRangeCm = 80000;
    UPROPERTY(Config) float BreezeMinQuietSeconds = 18;
    UPROPERTY(Config) float BreezeMaxQuietSeconds = 35;
    UPROPERTY(Config) float BreezeMinGustSeconds = 6;
    UPROPERTY(Config) float BreezeMaxGustSeconds = 10;
    UPROPERTY(Config) int32 BreezeSeed = 92731;
    UPROPERTY(Config) float BirdMinSeconds = 16;
    UPROPERTY(Config) float BirdMaxSeconds = 35;
    UPROPERTY(Config) int32 BirdSeed = 42731;

    int32 GetSourceCount() const { return Sources.Num(); }
    int32 GetTreePointCount() const { return TreePoints.Num(); }
    int32 GetStartupCount() const { return StartupCount; }
    int32 GetBirdCount() const { return BirdCount; }
    UAudioComponent* GetSource(int32 Index) const;

private:
    friend class FSeaplaneIslandAudioTest;
    enum ESource { Waves, Breeze, Leaves, Bird, EngineStart, EngineRun, SourceCount };
    UPROPERTY(Transient) TArray<TObjectPtr<UAudioComponent>> Sources;
    UPROPERTY(Transient) TObjectPtr<USeaplaneEngineSynthComponent> EngineDrone;
    TWeakObjectPtr<ASeaplaneJourneyAircraft> Aircraft;
    TArray<FVector> TreePoints;
    FRandomStream BirdRandom;
    // Independent random stream preserves the existing bird timing and variation.
    FRandomStream BreezeRandom;
    float BreezeCountdown = 0, BreezeDuration = 0, BreezePeak = 1;
    bool bBreezeGusting = false;
    float Accumulated = 0, BirdCountdown = 0;
    bool bActive = false, bWasStarting = false, bRunPlaying = false;
    int32 StartupCount = 0, BirdCount = 0;
    void GatherTrees();
    float AdvanceBreeze(float DeltaSeconds);
    void UpdateEngine(float DeltaSeconds);
};
