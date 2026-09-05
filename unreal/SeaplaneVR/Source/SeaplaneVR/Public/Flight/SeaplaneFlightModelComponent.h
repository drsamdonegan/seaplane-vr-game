#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "PhysicsEngine/BodyInstance.h"
#include "SeaplaneFlightModelComponent.generated.h"

class UPrimitiveComponent;
class USeaplaneAircraftDataAsset;
class UFlightInputRouterComponent;
class USeaplaneHydrodynamicsComponent;
class UWaterSurfaceSubsystem;

// Telemetry the game thread can read after each frame (tests, HUD, the scripted pilot).
USTRUCT(BlueprintType)
struct FSeaplaneFlightTelemetry
{
    GENERATED_BODY()
    UPROPERTY(BlueprintReadOnly, Category = "Flight") float AirspeedMps = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") float AltitudeM = 0.0f;       // Z of the CG, metres
    UPROPERTY(BlueprintReadOnly, Category = "Flight") float AlphaDeg = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") float BetaDeg = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") float PitchDeg = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") float RollDeg = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") float HeadingDeg = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") float ThrustN = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") float LiftN = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Water") float BuoyancyN = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Water") float PlaningLiftN = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Water") float WaterFormAndSkinDragN = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Water") float DisplacedVolumeM3 = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Water") float WettedAreaM2 = 0.0f;
    UPROPERTY(BlueprintReadOnly, Category = "Flight|Water") int32 ClampedWaterPanels = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") int32 WetProbes = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") int32 Substeps = 0;
    UPROPERTY(BlueprintReadOnly, Category = "Flight") bool bSawNonFinite = false;
};

// The aircraft's physics, Pass 0 (GAME-RUNBOOK P0.H1): one lifting surface with a linear CL,
// quadratic drag, rate damping and static stability in all three axes, thrust along the nose,
// and the hydrodynamics component's probes -- summed into exactly ONE force and ONE torque per
// current callback. The 2026-09-05 source audit found that AddCustomPhysics is immediate here;
// this component still requires the measured integration adapter, POD publication and fence.
// The independent regression-probe bridge does not establish this component's safety.
UCLASS(ClassGroup = (Seaplane), meta = (BlueprintSpawnableComponent))
class SEAPLANEVR_API USeaplaneFlightModelComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    USeaplaneFlightModelComponent();

    void Configure(UPrimitiveComponent* InBody, USeaplaneAircraftDataAsset* InData,
        UFlightInputRouterComponent* InInput, USeaplaneHydrodynamicsComponent* InHydro);

    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

    UFUNCTION(BlueprintPure, Category = "Flight")
    const FSeaplaneFlightTelemetry& GetTelemetry() const { return Telemetry; }

private:
    void CalculateCustomPhysics(float DeltaTime, FBodyInstance* BodyInstance);

    UPROPERTY() TObjectPtr<UPrimitiveComponent> Body;
    UPROPERTY() TObjectPtr<USeaplaneAircraftDataAsset> Data;
    UPROPERTY() TObjectPtr<UFlightInputRouterComponent> Input;
    UPROPERTY() TObjectPtr<USeaplaneHydrodynamicsComponent> Hydro;
    UPROPERTY() TObjectPtr<UWaterSurfaceSubsystem> Water;

    FCalculateCustomPhysics CustomPhysics;
    FSeaplaneFlightTelemetry Telemetry;

    // written on the physics thread, read on the game thread after the step
    struct FSubstepInputs
    {
        float Pitch = 0.0f, Roll = 0.0f, Yaw = 0.0f, Throttle = 0.0f;
        bool bEngine = false;
        double WorldTime = 0.0;
    } SubstepInputs;
    TAtomic<bool> bActive{true};
    TAtomic<int32> SubstepCount{0};
    TAtomic<bool> bNonFinite{false};
    float LastThrustN = 0.0f;
    float LastLiftN = 0.0f;
    float LastAlphaRad = 0.0f;
    float LastBetaRad = 0.0f;
    float LastAirspeed = 0.0f;
    float LastBuoyancyN = 0.0f;
    float LastPlaningLiftN = 0.0f;
    float LastWaterDragN = 0.0f;
    float LastDisplacedVolumeM3 = 0.0f;
    float LastWettedAreaM2 = 0.0f;
    int32 LastClampedWaterPanels = 0;
    int32 LastWetProbes = 0;
};
