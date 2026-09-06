#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "WaterSurfaceProvider.generated.h"

// One sample of the water surface at a world XY. Units are Unreal's: centimetres and cm/s.
// The picture and the physics both read this -- that is the whole reason the interface exists
// (GAME-PLAN D-G4): a hull that floats on one surface while the eye sees another is the
// defect this prevents by construction.
USTRUCT(BlueprintType)
struct SEAPLANEVR_API FWaterSurfaceSample
{
    GENERATED_BODY()

    UPROPERTY(BlueprintReadOnly, Category = "Water")
    float Z = 0.0f;

    UPROPERTY(BlueprintReadOnly, Category = "Water")
    FVector Normal = FVector::UpVector;

    UPROPERTY(BlueprintReadOnly, Category = "Water")
    FVector Velocity = FVector::ZeroVector;
};

UINTERFACE(MinimalAPI, Blueprintable)
class UWaterSurfaceProvider : public UInterface
{
    GENERATED_BODY()
};

class SEAPLANEVR_API IWaterSurfaceProvider
{
    GENERATED_BODY()

public:
    // XY in world centimetres; TimeSeconds is world time. Pure: the same inputs always give
    // the same sample, so tests and the material-parity gate (GAME-RUNBOOK P1.E) can compare.
    virtual FWaterSurfaceSample SampleSurface(const FVector2D& XYcm, double TimeSeconds) const = 0;
};
