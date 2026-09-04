#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "SeaplaneHydrodynamicsComponent.generated.h"

class USeaplaneAircraftDataAsset;
class UWaterSurfaceSubsystem;
struct FBodyInstance;

// Pass 0 hydrodynamics: four buoyancy probes against the world's IWaterSurfaceProvider.
// Per probe, when below the surface: hydrostatic lift proportional to immersion, vertical
// damping on the probe's own velocity, and a horizontal water drag (linear + quadratic) that
// scales with immersion -- so a hull that lifts as it accelerates sheds drag, which is the
// crude hump. No planing lift, no step: those are Pass 1 (GAME-RUNBOOK P1.H).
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
        FVector ForceN = FVector::ZeroVector;
        FVector TorqueNm = FVector::ZeroVector;
    };

    // Physics-thread safe: reads the body's locked state and the water subsystem (which is
    // pure). WorldTime is passed in because GetWorld()->GetTimeSeconds() is game-thread only.
    FProbeReport Accumulate(const FBodyInstance* Body, const USeaplaneAircraftDataAsset& Data,
        const UWaterSurfaceSubsystem* Water, double WorldTime) const;

    // last report, copied out on the game thread for tests and HUDs
    UPROPERTY(VisibleAnywhere, Category = "Water") int32 LastWetProbes = 0;
    UPROPERTY(VisibleAnywhere, Category = "Water") float LastMaxImmersion = 0.0f;
};
