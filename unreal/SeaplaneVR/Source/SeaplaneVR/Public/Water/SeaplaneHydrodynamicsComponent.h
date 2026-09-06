#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "SeaplaneHydrodynamicsComponent.generated.h"

class USeaplaneAircraftDataAsset;
class UWaterSurfaceSubsystem;
struct FBodyInstance;

// Geometry-aware displacement panels with continuous wetting, dissipative bottom pressure,
// skin/form drag and lateral resistance. Hydrostatic support is never switched off by speed.
// This is a source candidate, not the complete P1.H wave/slam/steering model.
//
// It never applies forces itself. The flight model calls Accumulate() inside its substep
// callback and adds the result to the ONE total force/torque per substep (spec section 7.3).
UCLASS(ClassGroup = (Seaplane), meta = (BlueprintSpawnableComponent))
class SEAPLANEVR_API USeaplaneHydrodynamicsComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    struct FProbeReport
    {
        int32 WetProbes = 0;
        float MaxImmersion = 0.0f;   // 0..1
        // Component magnitudes before the emergency per-panel clamp. ClampedPanels must
        // be zero before using these totals as a measured physical force budget.
        float BuoyancyN = 0.0f;
        float PlaningLiftN = 0.0f;
        float DragN = 0.0f; // form + skin; excludes the pressure's backward component
        float DisplacedVolumeM3 = 0.0f;
        float WettedAreaM2 = 0.0f;
        int32 ClampedPanels = 0;
        FVector ForceN = FVector::ZeroVector;
        FVector TorqueNm = FVector::ZeroVector;
    };

    // Existing adapter still reads UObjects: migrate this calculation to the approved POD
    // integration bridge before treating results as thread-safe or substep-invariant.
    FProbeReport Accumulate(const FBodyInstance* Body, const USeaplaneAircraftDataAsset& Data,
        const UWaterSurfaceSubsystem* Water, double WorldTime) const;

    // last report, copied out on the game thread for tests and HUDs
    UPROPERTY(VisibleAnywhere, Category = "Water") int32 LastWetProbes = 0;
    UPROPERTY(VisibleAnywhere, Category = "Water") float LastMaxImmersion = 0.0f;
};
