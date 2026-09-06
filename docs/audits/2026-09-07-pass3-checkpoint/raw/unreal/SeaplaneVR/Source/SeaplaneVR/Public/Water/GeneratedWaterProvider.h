#pragma once
#include "CoreMinimal.h"
#include "Water/WaterSurfaceProvider.h"
#include "Water/WaveRenderSnapshot.h"
#include "GeneratedWaterProvider.generated.h"

// Game-thread facade only. Physics owns a copied FWaterWaveSnapshot and never this UObject.
UCLASS()
class SEAPLANEVR_API UGeneratedWaterProvider : public UObject, public IWaterSurfaceProvider
{
    GENERATED_BODY()
public:
    bool ConfigureOnGameThread(const SeaplaneWaterWaves::FWaterWaveSnapshot& InSnapshot);
    bool BuildPhysicsSnapshot(SeaplaneWaterWaves::FWaterWaveSnapshot& Out) const;
    bool TrySampleSurfaceOnGameThread(const FVector2D& XYcm, double SimulationTimeSeconds, FWaterSurfaceSample& Out) const;
    virtual FWaterSurfaceSample SampleSurface(const FVector2D& XYcm, double SimulationTimeSeconds) const override;
private:
    SeaplaneWaterWaves::FWaterWaveSnapshot Snapshot{};
    bool bConfigured=false;
};
