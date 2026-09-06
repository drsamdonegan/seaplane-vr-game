#pragma once

#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "Water/WaterSurfaceProvider.h"
#include "FlatWaterProvider.generated.h"

// Pass 0's water: a plane at sea level. Exists so that the contract, the subsystem and the
// buoyancy probes are wired from day one; the Gerstner provider replaces it in Pass 1 without
// touching a caller.
UCLASS()
class SEAPLANEVR_API UFlatWaterProvider : public UObject, public IWaterSurfaceProvider
{
    GENERATED_BODY()

public:
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Water")
    float SeaLevelCm = 0.0f;

    virtual FWaterSurfaceSample SampleSurface(const FVector2D& XYcm, double TimeSeconds) const override;
};
