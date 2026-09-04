#pragma once

#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "SeaplaneAircraftDataAsset.generated.h"

// Every number the aircraft's physics reads. SI units throughout (metres, kilograms, newtons,
// seconds); the components convert to Unreal's centimetres exactly once at the boundary
// (D-008). Pass 0 defaults are the S.21's design values from scripts/aircraft/s21_params.json
// and s21_flight.json; make_data_asset.py writes DA_S21 from those files -- the defaults here
// are what a test gets when no asset is assigned, and must match the JSON.
UCLASS(BlueprintType)
class SEAPLANEVR_API USeaplaneAircraftDataAsset : public UPrimaryDataAsset
{
    GENERATED_BODY()

public:
    // ---- mass and geometry ----------------------------------------------------------------
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mass") float MassKg = 1400.0f;
    // physics body box (the hull) half-extents, metres, centred on the CG
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Mass") FVector HullHalfExtentM = FVector(4.1f, 0.6f, 0.7f);
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Wing") float WingAreaM2 = 17.85f;   // 10.5 x 1.7
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Wing") float WingSpanM = 10.5f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Wing") float WingChordM = 1.7f;

    // ---- aerodynamics (Pass 0: one lifting surface, linear CL, quadratic drag) ------------
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero") float AirDensity = 1.225f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero") float CLAlphaPerRad = 5.0f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero") float CLMax = 1.4f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero") float CL0 = 0.2f;       // camber: lift at zero alpha
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero") float CD0 = 0.035f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero") float InducedK = 0.06f;   // CD = CD0 + k CL^2
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero") float CYBeta = -0.5f;     // side force per rad of sideslip

    // moments, non-dimensional, "nose-up / roll-right / yaw-right positive"
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float Cm0 = 0.02f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float CmAlpha = -0.8f;    // static pitch stability
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float CmQ = -12.0f;       // pitch rate damping
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float CmDeltaE = 0.9f;    // elevator power
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float ClBeta = -0.08f;    // dihedral effect
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float ClP = -0.45f;       // roll damping
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float ClDeltaA = 0.16f;   // aileron power
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float CnBeta = 0.09f;     // weathervane
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float CnR = -0.14f;       // yaw damping
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float CnDeltaR = 0.08f;   // rudder power

    // Torque axis signs: +1 or -1 so that "nose-up / roll-right / yaw-right positive" maps onto
    // Unreal's body axes. Measured by the flight smoke test, never assumed (GAME-RUNBOOK P0.H1).
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float PitchTorqueSign = 1.0f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float RollTorqueSign = 1.0f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Aero|Moments") float YawTorqueSign = 1.0f;

    // ---- engine (Pass 0: thrust = throttle * Tmax * (1 - ThrustFalloff * V / VRef)) --------
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Engine") float ThrustMaxN = 8000.0f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Engine") float ThrustFalloff = 0.5f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Engine") float ThrustVRefMps = 90.0f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Engine") float PropRpmMax = 1900.0f;

    // ---- hydrodynamics (Pass 0: four buoyancy probes) ----------------------------------------
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") float WaterDensity = 1000.0f;
    // probe offsets in AIRCRAFT space, metres, X forward / Y right / Z up (Unreal handedness)
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") TArray<FVector> ProbeOffsetsM = {
        FVector(3.6f, 0.0f, -0.55f), FVector(-3.0f, 0.0f, -0.55f),
        FVector(0.1f, -4.4f, -0.55f), FVector(0.1f, 4.4f, -0.55f)};
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") float ProbeVolumeM3 = 0.6f;      // each; 4 x 0.6 = 2.4 m3 displacement
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") float ProbeHeightM = 1.0f;       // depth at which a probe is fully immersed
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") float ProbeDampingNsPerM = 2500.0f;
    // per wet probe, horizontal. 400 capped the takeoff run at 7.5 m/s under full thrust (smoke
    // test cycle 1, 2026-09-04: 4 x 400 x 7.5 x 0.58 immersion ~ 7 kN = thrust); a hull's linear
    // (viscous) term is small next to the quadratic one, so 40.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") float WaterLinearDragNsPerM = 40.0f;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") float WaterQuadDragCdA = 0.01f;       // per wet probe: 0.5 rho CdA v^2
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Water") float MaxProbeForceN = 60000.0f;      // clamp, keeps a bad frame from launching the hull

    // ---- limits --------------------------------------------------------------------------------
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Limits") float MaxControlDeflectionDeg = 20.0f;
};
